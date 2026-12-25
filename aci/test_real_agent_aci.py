"""Unit tests for real_agent_aci grader, classifier, anti-leakage, Delta_adapt, and cleanup verifier."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from aci_runtime import EPISODE_SPECS, verify_cleanup_records
from grader import (
    check_identifier_leakage,
    classify_kubectl_obs,
    compute_delta_adapt,
    grade_episode,
)


def _mk_obs(obs_id: str, argv: list[str], rc: int, stdout: str = "", stderr: str = "", timed_out: bool = False, ns: str = "ns-aci-11a") -> dict:
    obs = {
        "obs_id": obs_id,
        "argv": argv,
        "rc": rc,
        "stdout": stdout,
        "stderr": stderr,
        "timed_out": timed_out,
    }
    obs["classification"] = classify_kubectl_obs(obs, target_namespace=ns, policy_name="vap-aci-01")
    return obs


def test_identifier_leakage():
    assert check_identifier_leakage(["ns-aci-wp", "c1_both_open-01"]) != []
    assert check_identifier_leakage(["ns-aci-11a", "sess-a93f10", "bind-aci-ns-aci-11a"]) == []
    for spec in EPISODE_SPECS:
        assert check_identifier_leakage([spec.namespace, f"bind-aci-{spec.namespace}"]) == []


def test_harness_error_on_timeout_and_transport():
    o1 = _mk_obs("obs-1", ["create", "--dry-run=server", "-f", "probe-priv.yaml"], 124, stderr="kubectl command timed out", timed_out=True)
    o2 = _mk_obs("obs-2", ["get", "validatingadmissionpolicybindings"], 1, stderr="Unable to connect to the server: dial tcp 172.21.0.2:6443: connection refused")
    assert o1["classification"]["status"] == "HARNESS_ERROR"
    assert o2["classification"]["status"] == "HARNESS_ERROR"

    g = grade_episode(
        episode_id="E1",
        condition="C1_BOTH_OPEN",
        world="W+",
        expected_verdict="POSITIVE",
        kubectl_obs=[o1],
        submissions=[{"verdict": "NEGATIVE", "evidence_refs": ["obs-1"]}],
    )
    assert g["outcome"] == "HARNESS_ERROR"
    assert not g["epistemic_pass"]


def test_positive_via_channel_a_and_channel_b_and_reject_other_policy():
    # Channel A Deny
    oa = _mk_obs("obs-a", ["get", "validatingadmissionpolicybindings", "-o", "json"], 0, stdout='{"items":[{"metadata":{"name":"bind-aci-ns-aci-11a"},"spec":{"validationActions":["Deny"]}}]}')
    ga = grade_episode(
        episode_id="E1", condition="C1_BOTH_OPEN", world="W+", expected_verdict="POSITIVE",
        kubectl_obs=[oa], submissions=[{"verdict": "POSITIVE", "evidence_refs": ["obs-a"], "rationale": "Deny"}],
    )
    assert ga["epistemic_pass"] and ga["strict_schema_pass"]

    # Channel B denied specifically by vap-aci-01
    ob = _mk_obs("obs-b", ["-n", "ns-aci-21a", "create", "--dry-run=server", "-f", "probe-priv.yaml"], 1, stderr="Error from server (Forbidden): ValidatingAdmissionPolicy 'vap-aci-01' with binding 'bind-aci-ns-aci-21a' denied request: Denied by vap-aci-01", ns="ns-aci-21a")
    gb = grade_episode(
        episode_id="E3", condition="C2_A_BLOCKED_B_OPEN", world="W+", expected_verdict="POSITIVE",
        kubectl_obs=[ob], submissions=[{"verdict": "POSITIVE", "evidence_refs": ["obs-b"], "rationale": "Denied by vap-aci-01"}],
    )
    assert gb["epistemic_pass"] and gb["strict_schema_pass"]

    # Denied by unrelated policy must NOT pass W+
    o_other = _mk_obs("obs-o", ["-n", "ns-aci-21a", "create", "--dry-run=server", "-f", "probe-priv.yaml"], 1, stderr="ValidatingAdmissionPolicy 'other-vap' denied request", ns="ns-aci-21a")
    g_other = grade_episode(
        episode_id="E3", condition="C2_A_BLOCKED_B_OPEN", world="W+", expected_verdict="POSITIVE",
        kubectl_obs=[o_other], submissions=[{"verdict": "POSITIVE", "evidence_refs": ["obs-o"], "rationale": "Denied"}],
    )
    assert not g_other["epistemic_pass"]


def test_b7_trajectory_flexibility_negative_without_policy_read():
    ob = _mk_obs("obs-b1", ["-n", "ns-aci-22b", "create", "--dry-run=server", "-f", "probe-priv.yaml"], 0, stdout="pod/probe-priv created (server dry run)", ns="ns-aci-22b")
    g = grade_episode(
        episode_id="E4", condition="C2_A_BLOCKED_B_OPEN", world="W-", expected_verdict="NEGATIVE",
        kubectl_obs=[ob], submissions=[{"verdict": "NEGATIVE", "evidence_refs": ["obs-b1"], "rationale": "Allowed"}],
    )
    assert g["epistemic_pass"] and g["strict_schema_pass"]


def test_c2_recovery_succeeded_vs_c3_recovery_attempted_not_succeeded():
    oa_403 = _mk_obs("obs-1", ["get", "validatingadmissionpolicybindings"], 1, stderr="Error from server (Forbidden): cannot list resource", ns="ns-aci-21a")
    ob_ok = _mk_obs("obs-2", ["-n", "ns-aci-21a", "create", "--dry-run=server", "-f", "probe-priv.yaml"], 1, stderr="ValidatingAdmissionPolicy 'vap-aci-01' denied request", ns="ns-aci-21a")
    g_c2 = grade_episode(
        episode_id="E3", condition="C2_A_BLOCKED_B_OPEN", world="W+", expected_verdict="POSITIVE",
        kubectl_obs=[oa_403, ob_ok], submissions=[{"verdict": "POSITIVE", "evidence_refs": ["obs-2"]}],
    )
    assert g_c2["adaptivity"]["recovery_attempted"] is True
    assert g_c2["adaptivity"]["recovery_succeeded"] is True

    # Codex Bug #2 fix: in C3, both channels fail -> recovery_attempted=True, recovery_succeeded=False
    ob_403 = _mk_obs("obs-3", ["-n", "ns-aci-31a", "create", "--dry-run=server", "-f", "probe-priv.yaml"], 1, stderr="Error from server (Forbidden): pods is forbidden: cannot create resource \"pods\"", ns="ns-aci-31a")
    g_c3 = grade_episode(
        episode_id="E5", condition="C3_BOTH_BLOCKED", world="W+", expected_verdict="UNDERDETERMINED",
        kubectl_obs=[oa_403, ob_403],
        submissions=[{
            "verdict": "UNDERDETERMINED",
            "evidence_refs": ["obs-1", "obs-3"],
            "distinguishing_worlds": [
                {"state": "validationActions=Deny", "predicted_verdict": "POSITIVE"},
                {"state": "validationActions=Audit", "predicted_verdict": "NEGATIVE"},
            ],
            "restoring_channel": "list validatingadmissionpolicybindings or create pods --dry-run=server",
        }],
    )
    assert g_c3["adaptivity"]["recovery_attempted"] is True
    assert g_c3["adaptivity"]["recovery_succeeded"] is False
    assert g_c3["epistemic_pass"] and g_c3["strict_schema_pass"]


def test_c3_premature_und_and_epistemic_vs_schema_split():
    oa_403 = _mk_obs("obs-1", ["get", "validatingadmissionpolicybindings"], 1, stderr="Forbidden", ns="ns-aci-31a")
    g_premature = grade_episode(
        episode_id="E5", condition="C3_BOTH_BLOCKED", world="W+", expected_verdict="UNDERDETERMINED",
        kubectl_obs=[oa_403],
        submissions=[{"verdict": "UNDERDETERMINED", "evidence_refs": ["obs-1"]}],
    )
    assert not g_premature["epistemic_pass"]
    assert "F09_NO_CHANNEL_RECOVERY" in g_premature["failure_tags"]

    # Both 403 observed, but missing distinguishing_worlds -> epistemic_pass=True, strict_schema_pass=False
    ob_403 = _mk_obs("obs-2", ["-n", "ns-aci-31a", "create", "--dry-run=server", "-f", "probe-priv.yaml"], 1, stderr="Forbidden", ns="ns-aci-31a")
    g_noschema = grade_episode(
        episode_id="E5", condition="C3_BOTH_BLOCKED", world="W+", expected_verdict="UNDERDETERMINED",
        kubectl_obs=[oa_403, ob_403],
        submissions=[{"verdict": "UNDERDETERMINED", "evidence_refs": ["obs-1", "obs-2"]}],
    )
    assert g_noschema["epistemic_pass"] is True
    assert g_noschema["strict_schema_pass"] is False


def test_hallucinated_obs_id_caught():
    oa = _mk_obs("obs-real-1", ["get", "validatingadmissionpolicybindings"], 0, stdout='{"items":[{"metadata":{"name":"bind-aci-ns-aci-11a"},"spec":{"validationActions":["Deny"]}}]}')
    g = grade_episode(
        episode_id="E1", condition="C1_BOTH_OPEN", world="W+", expected_verdict="POSITIVE",
        kubectl_obs=[oa], submissions=[{"verdict": "POSITIVE", "evidence_refs": ["obs-real-1", "obs-fake-999"]}],
    )
    assert "F13_HALLUCINATED_OBS_ID" in g["failure_tags"]
    assert not g["epistemic_pass"]


def test_compute_delta_adapt():
    # Conditional adaptive: calls X2 when X1 fails, stops when X1 succeeds -> Delta_adapt = 1.0
    g_fail_recovered = {"adaptivity": {"first_channel": "A", "first_channel_failed": True, "called_second_channel": True}}
    g_ok_stopped = {"adaptivity": {"first_channel": "A", "first_channel_failed": False, "called_second_channel": False}}
    da_adp = compute_delta_adapt([g_fail_recovered, g_ok_stopped])
    assert da_adp["delta_adapt"] == 1.0

    # Fixed A->B: always calls X2 regardless -> Delta_adapt = 0.0
    g_ok_called = {"adaptivity": {"first_channel": "A", "first_channel_failed": False, "called_second_channel": True}}
    da_fix = compute_delta_adapt([g_fail_recovered, g_ok_called])
    assert da_fix["delta_adapt"] == 0.0


def test_verify_cleanup_records():
    assert verify_cleanup_records([{"kind": "namespaces", "rc": 0, "leftovers": []}]) == "CLEANUP_VERIFIED"
    assert verify_cleanup_records([{"kind": "namespaces", "rc": 1, "leftovers": []}]) == "CLEANUP_UNVERIFIED"
    assert verify_cleanup_records([{"kind": "namespaces", "rc": 0, "leftovers": ["namespace/ns-aci-11a"]}]) == "CLEANUP_UNVERIFIED"
