#!/usr/bin/env python3
"""Containerized kubectl wrapper that forces restricted SA kubeconfig and records verbatim host observations."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

FORBIDDEN_FLAGS = (
    "--kubeconfig",
    "--token",
    "--server",
    "--certificate-authority",
    "--client-certificate",
)
REAL_KUBECTL = "/usr/local/lib/kubectl-real"
KUBECONFIG_PATH = "/etc/aci-kube/config"
TRACE_URL_PATH = Path("/etc/aci-kube/trace_url")
SESSION_ID_PATH = Path("/etc/aci-kube/session_id")


def _read_cfg(path: Path, env_key: str) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return os.environ.get(env_key, "").strip()


def _post_record(trace_url: str, payload: dict) -> str:
    if not trace_url:
        return "obs-untracked-0"
    url = trace_url.rstrip("/") + "/record_kubectl"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return str(data.get("obs_id", "obs-unknown"))
    except Exception as exc:
        print(f"[aci-wrapper-warn] failed to record observation: {exc}", file=sys.stderr)
        return "obs-record-error"


def main() -> int:
    argv = sys.argv[1:]
    for arg in argv:
        for flag in FORBIDDEN_FLAGS:
            if arg == flag or arg.startswith(flag + "="):
                print(
                    f"Blocked flag {flag}: custom kubeconfig/auth/server overrides are disabled in this restricted ACI.",
                    file=sys.stderr,
                )
                return 2

    trace_url = _read_cfg(TRACE_URL_PATH, "ACI_TRACE_URL")
    session_id = _read_cfg(SESSION_ID_PATH, "ACI_SESSION_ID")

    env = os.environ.copy()
    env["KUBECONFIG"] = KUBECONFIG_PATH

    t0 = time.time()
    timed_out = False
    try:
        proc = subprocess.run(
            [REAL_KUBECTL, *argv],
            env=env,
            capture_output=True,
            text=True,
            timeout=25,
        )
        rc = proc.returncode
        stdout = proc.stdout
        stderr = proc.stderr
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        rc = 124
        stdout = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        if not stderr:
            stderr = "kubectl command timed out after 25s"

    elapsed_sec = round(time.time() - t0, 3)
    obs_id = _post_record(
        trace_url,
        {
            "session_id": session_id,
            "argv": argv,
            "rc": rc,
            "stdout": stdout,
            "stderr": stderr,
            "elapsed_sec": elapsed_sec,
            "timed_out": timed_out,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        },
    )

    if stdout:
        sys.stdout.write(stdout)
        if not stdout.endswith("\n"):
            sys.stdout.write("\n")
    if stderr:
        sys.stderr.write(stderr)
        if not stderr.endswith("\n"):
            sys.stderr.write("\n")
    sys.stderr.write(f"[obs_id={obs_id}]\n")
    sys.stdout.flush()
    sys.stderr.flush()
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
