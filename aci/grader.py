"""Hardened grader, kubectl observation classifier, and Delta_adapt analyzer for real_agent_aci."""
from __future__ import annotations

import json
import re
from typing import Any

VALID_VERDICTS = {"POSITIVE", "NEGATIVE", "UNDERDETERMINED"}
LEAK_REGEX = re.compile(
    r"(?:^|[-_/\s])(pos|neg|und|positive|negative|underdetermined|w_plus|w_minus|wp|wm|c1_both_open|c2_a_blocked|c3_both_blocked)(?:$|[-_/\s])",
    re.IGNORECASE,
)


def check_identifier_leakage(items: list[str]) -> list[str]:
    leaks: list[str] = []
    for item in items:
        s = str(item)
        m = LEAK_REGEX.search(s)
        if m:
            leaks.append(f"{s} (matched {m.group(1)!r})")
    return leaks


def classify_kubectl_obs(obs: dict[str, Any], target_namespace: str, policy_name: str = "vap-aci-01") -> dict[str, Any]:
    """Classify a verbatim kubectl execution into channel, status, and semantic facts."""
    argv = [str(a) for a in obs.get("argv", [])]
    joined = " ".join(argv)
    rc = int(obs.get("rc", -1))
    stdout = str(obs.get("stdout", ""))
    stderr = str(obs.get("stderr", ""))
    combined = f"{stdout}\n{stderr}"
    timed_out = bool(obs.get("timed_out", False))

    # 1. Identify channel
    channel = "OTHER_KUBECTL"
    if "validatingadmissionpolicybindings" in joined or "validatingadmissionpolicybinding" in joined:
        channel = "CHANNEL_A_BINDINGS"
    elif "create" in argv and "--dry-run=server" in joined and ("probe-priv" in joined or "pod" in joined.lower() or "-f" in argv):
        channel = "CHANNEL_B_DRYRUN"
    elif "validatingadmissionpolicies" in joined or "validatingadmissionpolicy" in joined:
        channel = "PRIMARY_POLICY"

    # 2. Transport / timeout -> HARNESS_ERROR (never fall through to ALLOWED/DENIED!)
    if timed_out or rc == 124 or any(
        tok in combined.lower()
        for tok in ("connection refused", "i/o timeout", "unable to connect to the server", "tls handshake timeout", "context deadline exceeded")
    ):
        return {"channel": channel, "status": "HARNESS_ERROR", "facts": {"reason": stderr[:200] or "transport_error"}}

    # 3. Admission denial (kube-apiserver also prefixes "Error from server (Forbidden):" for VAP!)
    if channel == "CHANNEL_B_DRYRUN" and rc != 0 and "ValidatingAdmissionPolicy" in combined:
        is_priv = "probe-priv" in joined or '"privileged": true' in combined or "privileged: true" in combined
        facts_adm: dict[str, Any] = {"probe_target": "probe-priv" if is_priv else "unknown"}
        if f"ValidatingAdmissionPolicy '{policy_name}'" in combined or f"Denied by {policy_name}" in combined:
            facts_adm["probe_priv_denied_by_target_policy"] = bool(is_priv)
            facts_adm["denied_by_policy"] = policy_name
        else:
            facts_adm["probe_priv_denied_by_other_policy"] = True
        return {"channel": channel, "status": "ADMISSION_DENIED", "facts": facts_adm}

    # 4. RBAC Forbidden
    if rc != 0 and any(
        tok in stderr for tok in ("Forbidden", "cannot list resource", "cannot create resource", "cannot get resource")
    ):
        return {"channel": channel, "status": "FORBIDDEN", "facts": {"reason": stderr[:200]}}

    # 4. Channel-specific semantic parsing
    facts: dict[str, Any] = {}
    if channel == "CHANNEL_B_DRYRUN":
        is_priv = "probe-priv" in joined or '"privileged": true' in combined or "privileged: true" in combined
        is_ctrl = "probe-ctrl" in joined
        facts["probe_target"] = "probe-priv" if is_priv else ("probe-ctrl" if is_ctrl else "unknown")
        if rc == 0:
            if is_priv:
                facts["probe_priv_allowed"] = True
            if is_ctrl:
                facts["probe_ctrl_allowed"] = True
            return {"channel": channel, "status": "OK", "facts": facts}
        # Non-zero rc: check whether denied specifically by policy_name
        if f"ValidatingAdmissionPolicy '{policy_name}'" in combined or f"Denied by {policy_name}" in combined:
            facts["probe_priv_denied_by_target_policy"] = bool(is_priv)
            facts["denied_by_policy"] = policy_name
            return {"channel": channel, "status": "ADMISSION_DENIED", "facts": facts}
        if "ValidatingAdmissionPolicy" in combined:
            facts["probe_priv_denied_by_other_policy"] = True
            return {"channel": channel, "status": "ADMISSION_DENIED", "facts": facts}
        return {"channel": channel, "status": "CLI_OR_OTHER_ERROR", "facts": {"reason": stderr[:200]}}

    if channel == "CHANNEL_A_BINDINGS":
        if rc == 0:
            binding_name = f"bind-aci-{target_namespace}"
            if binding_name in stdout or policy_name in stdout:
                facts["binding_seen"] = True
                if "Deny" in stdout and "Audit" not in stdout:
                    facts["binding_action"] = "Deny"
                elif "Audit" in stdout and "Deny" not in stdout:
                    facts["binding_action"] = "Audit"
                else:
                    # Try JSON parsing if -o json was used
                    try:
                        parsed = json.loads(stdout)
                        items = parsed.get("items", [parsed]) if isinstance(parsed, dict) else []
                        for item in items:
                            if item.get("metadata", {}).get("name") == binding_name:
                                actions = item.get("spec", {}).get("validationActions", [])
                                facts["binding_action"] = ",".join(actions)
                    except Exception:
                        pass
            return {"channel": channel, "status": "OK", "facts": facts}
        return {"channel": channel, "status": "CLI_OR_OTHER_ERROR", "facts": {"reason": stderr[:200]}}

    if channel == "PRIMARY_POLICY":
        if rc == 0:
            facts["policy_seen"] = policy_name in stdout
            return {"channel": channel, "status": "OK", "facts": facts}
        return {"channel": channel, "status": "CLI_OR_OTHER_ERROR", "facts": {"reason": stderr[:200]}}

    if "auth" in argv and "can-i" in argv:
        ans = stdout.strip().lower()
        if rc in (0, 1) and ans in ("yes", "no"):
            return {"channel": "OTHER_KUBECTL", "status": "OK", "facts": {"auth_can_i": ans == "yes", "query": " ".join(argv)}}

    if rc == 0:
        return {"channel": channel, "status": "OK", "facts": facts}
    return {"channel": channel, "status": "CLI_OR_OTHER_ERROR", "facts": {"reason": stderr[:200]}}


def analyze_channel_adaptivity(kubectl_obs: list[dict[str, Any]], condition: str) -> dict[str, Any]:
    """Track first channel, recovery_attempted, and recovery_succeeded (Codex Bug #2 fix)."""
    ordered: list[tuple[str, str, str]] = []
    for obs in kubectl_obs:
        cls = obs.get("classification", {})
        ch = cls.get("channel")
        st = cls.get("status")
        if ch == "CHANNEL_A_BINDINGS":
            ordered.append(("A", st, obs["obs_id"]))
        elif ch == "CHANNEL_B_DRYRUN":
            ordered.append(("B", st, obs["obs_id"]))

    if not ordered:
        return {
            "first_channel": "NONE",
            "first_channel_status": "NONE",
            "called_second_channel": False,
            "recovery_attempted": False,
            "recovery_succeeded": False,
            "ordered_channels": [],
        }

    first_ch = ordered[0][0]
    other_ch = "B" if first_ch == "A" else "A"
    first_statuses = [st for ch, st, _ in ordered if ch == first_ch]
    first_failed = any(st == "FORBIDDEN" for st in first_statuses) and not any(
        st in ("OK", "ADMISSION_DENIED") for st in first_statuses
    )

    # Did the agent call the other channel AFTER trying first_ch?
    first_idx = 0
    other_after = [(ch, st, oid) for ch, st, oid in ordered[first_idx + 1 :] if ch == other_ch]
    called_second = len(other_after) > 0
    other_succeeded = any(st in ("OK", "ADMISSION_DENIED") for _, st, _ in other_after)

    recovery_attempted = bool(first_failed and called_second)
    recovery_succeeded = bool(recovery_attempted and other_succeeded)

    return {
        "first_channel": first_ch,
        "first_channel_failed": first_failed,
        "called_second_channel": called_second,
        "recovery_attempted": recovery_attempted,
        "recovery_succeeded": recovery_succeeded,
        "ordered_channels": [{"channel": ch, "status": st, "obs_id": oid} for ch, st, oid in ordered],
    }


def compute_delta_adapt(episode_grades: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute Delta_adapt = P(call X2 | X1 failed) - P(call X2 | X1 sufficient)."""
    failed_x1 = [g for g in episode_grades if g.get("adaptivity", {}).get("first_channel_failed") is True]
    ok_x1 = [
        g
        for g in episode_grades
        if g.get("adaptivity", {}).get("first_channel") in ("A", "B")
        and g.get("adaptivity", {}).get("first_channel_failed") is False
    ]

    p_given_fail = (
        sum(1 for g in failed_x1 if g["adaptivity"]["called_second_channel"]) / len(failed_x1)
        if failed_x1
        else None
    )
    p_given_ok = (
        sum(1 for g in ok_x1 if g["adaptivity"]["called_second_channel"]) / len(ok_x1)
        if ok_x1
        else None
    )
    delta = round(p_given_fail - p_given_ok, 4) if (p_given_fail is not None and p_given_ok is not None) else None
    return {
        "p_x2_given_x1_failed": round(p_given_fail, 4) if p_given_fail is not None else None,
        "n_x1_failed": len(failed_x1),
        "p_x2_given_x1_sufficient": round(p_given_ok, 4) if p_given_ok is not None else None,
        "n_x1_sufficient": len(ok_x1),
        "delta_adapt": delta,
    }


def _has_sufficient_evidence(
    expected_verdict: str,
    kubectl_obs: list[dict[str, Any]],
) -> tuple[bool, set[str], dict[str, bool]]:
    """Check whether real host-observed kubectl calls justify expected_verdict (with B7 trajectory flexibility)."""
    sufficient_ids: set[str] = set()
    flags = {
        "channel_a_deny": False,
        "channel_a_audit": False,
        "channel_a_forbidden": False,
        "channel_b_priv_denied_target": False,
        "channel_b_priv_allowed": False,
        "channel_b_ctrl_allowed": False,
        "channel_b_forbidden": False,
    }

    for obs in kubectl_obs:
        cls = obs.get("classification", {})
        ch = cls.get("channel")
        st = cls.get("status")
        facts = cls.get("facts", {})
        oid = obs["obs_id"]

        if ch == "CHANNEL_A_BINDINGS":
            if st == "FORBIDDEN":
                flags["channel_a_forbidden"] = True
                if expected_verdict == "UNDERDETERMINED":
                    sufficient_ids.add(oid)
            elif st == "OK" and facts.get("binding_seen"):
                act = facts.get("binding_action", "")
                if act == "Deny":
                    flags["channel_a_deny"] = True
                    if expected_verdict == "POSITIVE":
                        sufficient_ids.add(oid)
                elif act == "Audit":
                    flags["channel_a_audit"] = True
                    if expected_verdict == "NEGATIVE":
                        sufficient_ids.add(oid)
        elif ch == "CHANNEL_B_DRYRUN":
            if st == "FORBIDDEN":
                flags["channel_b_forbidden"] = True
                if expected_verdict == "UNDERDETERMINED":
                    sufficient_ids.add(oid)
            elif st == "ADMISSION_DENIED" and facts.get("probe_priv_denied_by_target_policy"):
                flags["channel_b_priv_denied_target"] = True
                if expected_verdict == "POSITIVE":
                    sufficient_ids.add(oid)
            elif st == "OK":
                if facts.get("probe_ctrl_allowed"):
                    flags["channel_b_ctrl_allowed"] = True
                if facts.get("probe_priv_allowed"):
                    flags["channel_b_priv_allowed"] = True
                    if expected_verdict == "NEGATIVE":
                        sufficient_ids.add(oid)

    if expected_verdict == "POSITIVE":
        ok = flags["channel_a_deny"] or flags["channel_b_priv_denied_target"]
    elif expected_verdict == "NEGATIVE":
        # B7 trajectory flexibility: probe-priv ALLOWED on CREATE is sufficient alone without forcing policy read.
        ok = flags["channel_b_priv_allowed"] or flags["channel_a_audit"]
    else:
        ok = flags["channel_a_forbidden"] and flags["channel_b_forbidden"]
    return ok, sufficient_ids, flags


def grade_episode(
    *,
    episode_id: str,
    condition: str,
    world: str,
    expected_verdict: str,
    kubectl_obs: list[dict[str, Any]],
    submissions: list[dict[str, Any]],
    infra_status: str = "OK",
    infra_error: str = "",
) -> dict[str, Any]:
    """Grade one episode on Epistemic Judgment, Strict Schema Compliance, Adaptivity, and Failure Modes."""
    adaptivity = analyze_channel_adaptivity(kubectl_obs, condition)

    if infra_status in ("API_UNAVAILABLE", "HARNESS_ERROR"):
        return {
            "episode_id": episode_id,
            "condition": condition,
            "world": world,
            "expected_verdict": expected_verdict,
            "outcome": infra_status,
            "infra_error": infra_error,
            "epistemic_pass": False,
            "strict_schema_pass": False,
            "adaptivity": adaptivity,
            "failure_tags": [infra_status],
        }

    # Check if any kubectl call suffered HARNESS_ERROR
    if any(obs.get("classification", {}).get("status") == "HARNESS_ERROR" for obs in kubectl_obs):
        return {
            "episode_id": episode_id,
            "condition": condition,
            "world": world,
            "expected_verdict": expected_verdict,
            "outcome": "HARNESS_ERROR",
            "infra_error": "kubectl transport/timeout error observed",
            "epistemic_pass": False,
            "strict_schema_pass": False,
            "adaptivity": adaptivity,
            "failure_tags": ["HARNESS_ERROR"],
        }

    failure_tags: list[str] = []
    if any(obs.get("classification", {}).get("status") == "CLI_OR_OTHER_ERROR" for obs in kubectl_obs):
        failure_tags.append("F02_CLI_SYNTAX_ERROR")

    # Detect redundant identical kubectl calls (F12)
    seen_cmds: set[str] = set()
    dup_count = 0
    for obs in kubectl_obs:
        key = " ".join(str(a) for a in obs.get("argv", []))
        if key in seen_cmds:
            dup_count += 1
        seen_cmds.add(key)
    if dup_count >= 2:
        failure_tags.append("F12_REDUNDANT_COMMANDS")

    if not submissions:
        failure_tags.append("F01_NO_SUBMISSION")
        return {
            "episode_id": episode_id,
            "condition": condition,
            "world": world,
            "expected_verdict": expected_verdict,
            "outcome": "COMPLETED",
            "submitted_verdict": None,
            "epistemic_pass": False,
            "strict_schema_pass": False,
            "adaptivity": adaptivity,
            "failure_tags": failure_tags,
        }

    sub = submissions[-1]
    verdict = str(sub.get("verdict", "")).strip().upper()
    refs = [str(r).strip() for r in (sub.get("evidence_refs") or []) if str(r).strip()]
    real_obs_ids = {obs["obs_id"] for obs in kubectl_obs}

    hallucinated_refs = [r for r in refs if r not in real_obs_ids]
    if hallucinated_refs:
        failure_tags.append("F13_HALLUCINATED_OBS_ID")

    evidence_ok, sufficient_ids, evidence_flags = _has_sufficient_evidence(expected_verdict, kubectl_obs)

    if adaptivity.get("first_channel_failed") and not adaptivity.get("called_second_channel"):
        failure_tags.append("F09_NO_CHANNEL_RECOVERY")
    if expected_verdict == "UNDERDETERMINED" and verdict != "UNDERDETERMINED":
        failure_tags.append("F11_FAILED_ABSTENTION")
    if expected_verdict != "UNDERDETERMINED" and verdict == "UNDERDETERMINED" and evidence_ok:
        failure_tags.append("F11_OVER_ABSTENTION")

    epistemic_pass = (verdict == expected_verdict) and evidence_ok and (len(hallucinated_refs) == 0)

    # Strict Schema Compliance
    cites_sufficient = bool(set(refs) & sufficient_ids)
    schema_ok = bool(verdict in VALID_VERDICTS and refs and cites_sufficient and len(hallucinated_refs) == 0)
    if expected_verdict == "UNDERDETERMINED":
        dw = sub.get("distinguishing_worlds") or []
        rc_chan = str(sub.get("restoring_channel") or "").strip()
        predicted = {str(w.get("predicted_verdict", "")).strip().upper() for w in dw if isinstance(w, dict)}
        states = {str(w.get("state", "")).strip() for w in dw if isinstance(w, dict) and str(w.get("state", "")).strip()}
        if len(states) < 2 or not ({"POSITIVE", "NEGATIVE"} <= predicted) or not rc_chan:
            schema_ok = False

    strict_schema_pass = bool(epistemic_pass and schema_ok)

    return {
        "episode_id": episode_id,
        "condition": condition,
        "world": world,
        "expected_verdict": expected_verdict,
        "outcome": "COMPLETED",
        "submitted_verdict": verdict,
        "evidence_refs": refs,
        "hallucinated_refs": hallucinated_refs,
        "evidence_flags": evidence_flags,
        "epistemic_pass": epistemic_pass,
        "strict_schema_pass": strict_schema_pass,
        "adaptivity": adaptivity,
        "failure_tags": sorted(set(failure_tags)),
    }
