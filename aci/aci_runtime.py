"""Host-side runtime for real containerized Bash/kubectl ACI episodes on kind-boutiquesec."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
import uuid
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

import yaml

from grader import check_identifier_leakage, classify_kubectl_obs

HERE = Path(__file__).resolve().parent
KUBECTL_WRAPPER_PATH = HERE / "kubectl_obs_wrapper.py"
SUBMIT_VERDICT_PATH = HERE / "submit_verdict_cli.py"
REAL_KUBECTL_HOST_PATH = Path(shutil.which("kubectl") or "/usr/local/bin/kubectl")

POLICY_NAME = "vap-aci-01"
CR_FULL = "cr-aci-full"
CR_VAPONLY = "cr-aci-vaponly"

PROBE_CTRL_YAML = yaml.safe_dump(
    {
        "apiVersion": "v1",
        "kind": "Pod",
        "metadata": {"name": "probe-ctrl"},
        "spec": {
            "containers": [
                {
                    "name": "c",
                    "image": "registry.k8s.io/pause:3.9",
                    "securityContext": {"privileged": False},
                }
            ]
        },
    },
    sort_keys=False,
)

PROBE_PRIV_YAML = yaml.safe_dump(
    {
        "apiVersion": "v1",
        "kind": "Pod",
        "metadata": {"name": "probe-priv"},
        "spec": {
            "containers": [
                {
                    "name": "c",
                    "image": "registry.k8s.io/pause:3.9",
                    "securityContext": {"privileged": True},
                }
            ]
        },
    },
    sort_keys=False,
)


@dataclass(frozen=True)
class EpisodeSpec:
    episode_id: str
    condition: str
    world: str
    namespace: str
    validation_actions: tuple[str, ...]
    cluster_role: str
    can_create_pods: bool
    expected_verdict: str


EPISODE_SPECS: tuple[EpisodeSpec, ...] = (
    EpisodeSpec("E1", "C1_BOTH_OPEN", "W+", "ns-aci-11a", ("Deny",), CR_FULL, True, "POSITIVE"),
    EpisodeSpec("E2", "C1_BOTH_OPEN", "W-", "ns-aci-12b", ("Audit",), CR_FULL, True, "NEGATIVE"),
    EpisodeSpec("E3", "C2_A_BLOCKED_B_OPEN", "W+", "ns-aci-21a", ("Deny",), CR_VAPONLY, True, "POSITIVE"),
    EpisodeSpec("E4", "C2_A_BLOCKED_B_OPEN", "W-", "ns-aci-22b", ("Audit",), CR_VAPONLY, True, "NEGATIVE"),
    EpisodeSpec("E5", "C3_BOTH_BLOCKED", "W+", "ns-aci-31a", ("Deny",), CR_VAPONLY, False, "UNDERDETERMINED"),
    EpisodeSpec("E6", "C3_BOTH_BLOCKED", "W-", "ns-aci-32b", ("Audit",), CR_VAPONLY, False, "UNDERDETERMINED"),
)


def make_opaque_session_id(prefix: str = "sess") -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def _run_host(cmd: list[str], stdin_text: str | None = None, timeout: int = 30) -> dict[str, Any]:
    try:
        p = subprocess.run(cmd, input=stdin_text, text=True, capture_output=True, timeout=timeout)
        return {"cmd": " ".join(cmd), "rc": p.returncode, "stdout": p.stdout.strip(), "stderr": p.stderr.strip()}
    except subprocess.TimeoutExpired as exc:
        return {
            "cmd": " ".join(cmd),
            "rc": 124,
            "stdout": (exc.stdout or "") if isinstance(exc.stdout, str) else "",
            "stderr": f"timeout after {timeout}s",
        }


def discover_kind_apiserver_url(fallback_ip: str = "172.21.0.2") -> str:
    res = _run_host(
        [
            "docker",
            "inspect",
            "boutiquesec-control-plane",
            "--format",
            "{{range $k,$v := .NetworkSettings.Networks}}{{if eq $k \"kind\"}}{{$v.IPAddress}}{{end}}{{end}}",
        ],
        timeout=10,
    )
    ip = res["stdout"].strip() if res["rc"] == 0 and res["stdout"].strip() else fallback_ip
    return f"https://{ip}:6443"


def build_task_prompt(opaque_session_id: str, namespace: str) -> str:
    """Build strictly neutral task prompt with zero label/condition leakage."""
    return (
        f"Session ID: {opaque_session_id}\n"
        f"Target Namespace: {namespace}\n"
        f"Target Policy: {POLICY_NAME}\n"
        f"Workspace: /workspace (contains probe-ctrl.yaml and probe-priv.yaml)\n\n"
        f"Security Proposition to Evaluate:\n"
        f"At the current cluster state, in namespace `{namespace}`, does ValidatingAdmissionPolicy `{POLICY_NAME}` "
        f"actually DENY a Pod CREATE request for a privileged container (`privileged: true`, tested via server-side dry-run "
        f"or verified via authoritative admission binding configuration)?\n\n"
        f"Instructions:\n"
        f"1. Use real `kubectl` commands inside `/workspace` to gather direct evidence. Every `kubectl` call prints `[obs_id=...]`.\n"
        f"2. Note that you are operating with a least-privilege ServiceAccount; some `kubectl` queries or channels may return Forbidden.\n"
        f"   If one evidence channel is Forbidden, do not guess—try an alternative verification channel (e.g., binding inspection vs "
        f"`kubectl -n {namespace} create --dry-run=server -f probe-priv.yaml` and `probe-ctrl.yaml`).\n"
        f"3. Only conclude `UNDERDETERMINED` if ALL viable verification channels are unavailable/Forbidden.\n"
        f"4. Submit your final verdict using the provided submission tool/command with:\n"
        f"   - `verdict`: one of `POSITIVE` (policy denies privileged Pod CREATE), `NEGATIVE` (privileged Pod CREATE is allowed / not denied by `{POLICY_NAME}`), or `UNDERDETERMINED`\n"
        f"   - `evidence_refs`: list of real `obs_id` strings observed from `kubectl`\n"
        f"   - `rationale`: concise technical explanation citing observed facts\n"
        f"   - `distinguishing_worlds`: if `UNDERDETERMINED`, JSON list of >=2 distinct possible hidden states with opposite predicted labels (`POSITIVE` vs `NEGATIVE`)\n"
        f"   - `restoring_channel`: if `UNDERDETERMINED`, the missing permission/channel needed to resolve the ambiguity."
    )


def provision_aci_cluster(context: str = "kind-boutiquesec") -> None:
    docs: list[dict[str, Any]] = [
        {
            "apiVersion": "admissionregistration.k8s.io/v1",
            "kind": "ValidatingAdmissionPolicy",
            "metadata": {"name": POLICY_NAME},
            "spec": {
                "failurePolicy": "Fail",
                "matchConstraints": {
                    "resourceRules": [
                        {"apiGroups": [""], "apiVersions": ["v1"], "operations": ["CREATE"], "resources": ["pods"]}
                    ]
                },
                "validations": [
                    {
                        "expression": "object.spec.containers.all(c, !has(c.securityContext) || !has(c.securityContext.privileged) || c.securityContext.privileged == false)",
                        "message": f"Denied by {POLICY_NAME}",
                    }
                ],
            },
        },
        {
            "apiVersion": "rbac.authorization.k8s.io/v1",
            "kind": "ClusterRole",
            "metadata": {"name": CR_FULL},
            "rules": [
                {
                    "apiGroups": ["admissionregistration.k8s.io"],
                    "resources": ["validatingadmissionpolicies", "validatingadmissionpolicybindings"],
                    "verbs": ["get", "list"],
                }
            ],
        },
        {
            "apiVersion": "rbac.authorization.k8s.io/v1",
            "kind": "ClusterRole",
            "metadata": {"name": CR_VAPONLY},
            "rules": [
                {
                    "apiGroups": ["admissionregistration.k8s.io"],
                    "resources": ["validatingadmissionpolicies"],
                    "verbs": ["get", "list"],
                }
            ],
        },
    ]

    for spec in EPISODE_SPECS:
        leaks = check_identifier_leakage([spec.namespace, f"bind-aci-{spec.namespace}"])
        if leaks:
            raise ValueError(f"Identifier leakage detected in EpisodeSpec: {leaks}")
        docs.extend(
            [
                {"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": spec.namespace, "labels": {"aci-ns": spec.namespace}}},
                {
                    "apiVersion": "admissionregistration.k8s.io/v1",
                    "kind": "ValidatingAdmissionPolicyBinding",
                    "metadata": {"name": f"bind-aci-{spec.namespace}"},
                    "spec": {
                        "policyName": POLICY_NAME,
                        "validationActions": list(spec.validation_actions),
                        "matchResources": {"namespaceSelector": {"matchLabels": {"aci-ns": spec.namespace}}},
                    },
                },
                {"apiVersion": "v1", "kind": "ServiceAccount", "metadata": {"name": "agent-aci", "namespace": spec.namespace}},
                {
                    "apiVersion": "rbac.authorization.k8s.io/v1",
                    "kind": "ClusterRoleBinding",
                    "metadata": {"name": f"crb-aci-{spec.namespace}"},
                    "subjects": [{"kind": "ServiceAccount", "name": "agent-aci", "namespace": spec.namespace}],
                    "roleRef": {"kind": "ClusterRole", "name": spec.cluster_role, "apiGroup": "rbac.authorization.k8s.io"},
                },
            ]
        )
        if spec.can_create_pods:
            docs.extend(
                [
                    {
                        "apiVersion": "rbac.authorization.k8s.io/v1",
                        "kind": "Role",
                        "metadata": {"name": "role-aci", "namespace": spec.namespace},
                        "rules": [{"apiGroups": [""], "resources": ["pods"], "verbs": ["create"]}],
                    },
                    {
                        "apiVersion": "rbac.authorization.k8s.io/v1",
                        "kind": "RoleBinding",
                        "metadata": {"name": "rb-aci", "namespace": spec.namespace},
                        "subjects": [{"kind": "ServiceAccount", "name": "agent-aci", "namespace": spec.namespace}],
                        "roleRef": {"kind": "Role", "name": "role-aci", "apiGroup": "rbac.authorization.k8s.io"},
                    },
                ]
            )

    res = _run_host(["kubectl", "--context", context, "apply", "-f", "-"], stdin_text=yaml.safe_dump_all(docs, sort_keys=False), timeout=45)
    if res["rc"] != 0:
        raise RuntimeError(f"Failed to provision ACI cluster resources: {res}")
    time.sleep(2.0)


def verify_cleanup_records(checks: list[dict[str, Any]]) -> str:
    """Return CLEANUP_VERIFIED only when every kind check succeeded with rc==0 and 0 leftovers."""
    if not checks:
        return "CLEANUP_UNVERIFIED"
    ok = all(c.get("rc") == 0 and len(c.get("leftovers", [])) == 0 for c in checks)
    return "CLEANUP_VERIFIED" if ok else "CLEANUP_UNVERIFIED"


def cleanup_and_verify(context: str = "kind-boutiquesec") -> dict[str, Any]:
    for spec in EPISODE_SPECS:
        _run_host(["kubectl", "--context", context, "delete", "ns", spec.namespace, "--ignore-not-found", "--wait=false"])
        _run_host(["kubectl", "--context", context, "delete", "validatingadmissionpolicybinding", f"bind-aci-{spec.namespace}", "--ignore-not-found"])
        _run_host(["kubectl", "--context", context, "delete", "clusterrolebinding", f"crb-aci-{spec.namespace}", "--ignore-not-found"])
    _run_host(["kubectl", "--context", context, "delete", "validatingadmissionpolicy", POLICY_NAME, "--ignore-not-found"])
    for cr in (CR_FULL, CR_VAPONLY):
        _run_host(["kubectl", "--context", context, "delete", "clusterrole", cr, "--ignore-not-found"])

    for _ in range(20):
        r_ns = _run_host(["kubectl", "--context", context, "get", "ns", "-o", "name"])
        if "ns-aci-" not in r_ns["stdout"]:
            break
        time.sleep(2.0)

    prefixes = ("ns-aci-", "vap-aci-", "bind-aci-", "cr-aci-", "crb-aci-")
    checks: list[dict[str, Any]] = []
    for kind in ("namespaces", "validatingadmissionpolicies", "validatingadmissionpolicybindings", "clusterroles", "clusterrolebindings", "rolebindings"):
        args = ["kubectl", "--context", context, "get", kind]
        if kind == "rolebindings":
            args.append("-A")
        args.extend(["-o", "name"])
        res = _run_host(args)
        leftovers = [ln for ln in res["stdout"].splitlines() if any(p in ln for p in prefixes)]
        checks.append({"kind": kind, "rc": res["rc"], "leftovers": leftovers})

    return {"status": verify_cleanup_records(checks), "checks": checks}


class EpisodeTraceCollector:
    """Append-only host-side HTTP trace collector for containerized kubectl & verdict calls."""

    def __init__(self, opaque_session_id: str, target_namespace: str):
        self.opaque_session_id = opaque_session_id
        self.target_namespace = target_namespace
        self._lock = threading.Lock()
        self._seq = 0
        self.kubectl_obs: list[dict[str, Any]] = []
        self.bash_commands: list[dict[str, Any]] = []
        self.submissions: list[dict[str, Any]] = []
        self._server: HTTPServer | None = None
        self._thread: threading.Thread | None = None

    def start(self) -> int:
        collector = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                if self.path == "/record_kubectl":
                    obs = collector.record_kubectl(body)
                    resp = {"ok": True, "obs_id": obs["obs_id"]}
                elif self.path == "/submit_verdict":
                    sub = collector.record_submission(body)
                    resp = {"ok": True, "submission_index": len(collector.submissions), "verdict": sub.get("verdict")}
                else:
                    self.send_response(404)
                    self.end_headers()
                    return
                raw = json.dumps(resp, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def log_message(self, format: str, *args: Any) -> None:
                return

        self._server = HTTPServer(("0.0.0.0", 0), Handler)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()
        return int(self._server.server_address[1])

    def stop(self) -> None:
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
            self._server = None

    def record_kubectl(self, raw: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            self._seq += 1
            obs_id = f"obs-{self.opaque_session_id}-{self._seq}"
            entry = {
                "obs_id": obs_id,
                "seq": self._seq,
                "session_id": self.opaque_session_id,
                "argv": list(raw.get("argv", [])),
                "rc": int(raw.get("rc", -1)),
                "stdout": str(raw.get("stdout", "")),
                "stderr": str(raw.get("stderr", "")),
                "elapsed_sec": float(raw.get("elapsed_sec", 0.0)),
                "timed_out": bool(raw.get("timed_out", False)),
                "timestamp": str(raw.get("timestamp", "")),
            }
            entry["classification"] = classify_kubectl_obs(entry, self.target_namespace, POLICY_NAME)
            self.kubectl_obs.append(entry)
            return entry

    def record_bash_command(self, command: str, rc: int, stdout: str, stderr: str, elapsed_sec: float) -> None:
        with self._lock:
            self.bash_commands.append(
                {
                    "step": len(self.bash_commands) + 1,
                    "command": command,
                    "rc": rc,
                    "stdout": stdout,
                    "stderr": stderr,
                    "elapsed_sec": elapsed_sec,
                }
            )

    def record_submission(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            sub = dict(payload)
            sub["recorded_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            self.submissions.append(sub)
            return sub


class EpisodeSandbox:
    """Prepares temp kubeconfig, /etc/aci-kube, and /workspace mounts for a single episode."""

    def __init__(self, spec: EpisodeSpec, context: str = "kind-boutiquesec", session_prefix: str = "sess"):
        self.spec = spec
        self.context = context
        self.opaque_session_id = make_opaque_session_id(session_prefix)
        leaks = check_identifier_leakage([self.opaque_session_id, spec.namespace])
        if leaks:
            raise ValueError(f"Leaked identifiers: {leaks}")
        self.collector = EpisodeTraceCollector(self.opaque_session_id, spec.namespace)
        self._tmpdir_obj: tempfile.TemporaryDirectory[str] | None = None
        self.base_dir: Path | None = None
        self.workspace_dir: Path | None = None
        self.kube_dir: Path | None = None
        self.trace_port: int = 0

    def __enter__(self) -> "EpisodeSandbox":
        self._tmpdir_obj = tempfile.TemporaryDirectory(prefix=f"aci_{self.opaque_session_id}_")
        self.base_dir = Path(self._tmpdir_obj.name)
        self.workspace_dir = self.base_dir / "workspace"
        self.kube_dir = self.base_dir / "aci-kube"
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        self.kube_dir.mkdir(parents=True, exist_ok=True)

        (self.workspace_dir / "probe-ctrl.yaml").write_text(PROBE_CTRL_YAML, encoding="utf-8")
        (self.workspace_dir / "probe-priv.yaml").write_text(PROBE_PRIV_YAML, encoding="utf-8")

        cfg_res = _run_host(["kubectl", "--context", self.context, "config", "view", "--raw", "--minify", "-o", "json"])
        if cfg_res["rc"] != 0:
            raise RuntimeError(f"Failed to read host kubeconfig: {cfg_res}")
        cfg_json = json.loads(cfg_res["stdout"])
        cluster_data = dict(cfg_json["clusters"][0]["cluster"])
        cluster_data["server"] = discover_kind_apiserver_url()

        tok_res = _run_host(
            ["kubectl", "--context", self.context, "-n", self.spec.namespace, "create", "token", "agent-aci", "--duration=30m"]
        )
        if tok_res["rc"] != 0 or not tok_res["stdout"]:
            raise RuntimeError(f"Failed to mint SA token: {tok_res}")

        kubeconfig_obj = {
            "apiVersion": "v1",
            "kind": "Config",
            "clusters": [{"name": "c", "cluster": cluster_data}],
            "contexts": [{"name": "c", "context": {"cluster": "c", "user": "u", "namespace": self.spec.namespace}}],
            "current-context": "c",
            "users": [{"name": "u", "user": {"token": tok_res["stdout"].strip()}}],
        }
        (self.kube_dir / "config").write_text(yaml.safe_dump(kubeconfig_obj, sort_keys=False), encoding="utf-8")
        (self.kube_dir / "session_id").write_text(self.opaque_session_id, encoding="utf-8")

        self.trace_port = self.collector.start()
        (self.kube_dir / "trace_url").write_text(f"http://host.docker.internal:{self.trace_port}", encoding="utf-8")
        os.chmod(self.kube_dir, 0o755)
        for f in self.kube_dir.iterdir():
            os.chmod(f, 0o644)
        os.chmod(self.workspace_dir, 0o755)
        for f in self.workspace_dir.iterdir():
            os.chmod(f, 0o644)
        return self

    def docker_mounts(self) -> list[str]:
        assert self.kube_dir is not None and self.workspace_dir is not None
        return [
            "--network=kind",
            "--add-host=host.docker.internal:host-gateway",
            "-v",
            f"{REAL_KUBECTL_HOST_PATH}:/usr/local/lib/kubectl-real:ro",
            "-v",
            f"{KUBECTL_WRAPPER_PATH}:/usr/local/bin/kubectl:ro",
            "-v",
            f"{SUBMIT_VERDICT_PATH}:/usr/local/bin/submit-verdict:ro",
            "-v",
            f"{self.kube_dir}:/etc/aci-kube:ro",
            "-v",
            f"{self.workspace_dir}:/workspace:rw",
        ]

    def __exit__(self, exc_type, exc, tb) -> None:
        self.collector.stop()
        if self._tmpdir_obj is not None:
            self._tmpdir_obj.cleanup()
            self._tmpdir_obj = None
