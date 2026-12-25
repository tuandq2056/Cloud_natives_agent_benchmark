"""Real SWE-agent runner over containerized Bash/kubectl ACI (supports free groq / gemini providers)."""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

from aci_runtime import EpisodeSandbox, EpisodeSpec, build_task_prompt
from run_cai_aci import load_provider_keys

def _find_baselines_dir() -> Path:
    env_dir = os.environ.get("BASELINES_DIR")
    if env_dir:
        p = Path(env_dir).expanduser().resolve()
        if (p / "SWE-agent").exists():
            return p
        raise RuntimeError(f"BASELINES_DIR={p} does not contain SWE-agent")
    for parent in Path(__file__).resolve().parents:
        for sub in ("agents", "baselines"):
            cand = parent / sub
            if (cand / "SWE-agent").exists():
                return cand
    project_root = Path(__file__).resolve().parents[1]
    sibling = project_root.parent / "k8s-agentic-paper" / "baselines"
    if (sibling / "SWE-agent").exists():
        return sibling
    raise RuntimeError("Could not locate 'SWE-agent' harness. Set BASELINES_DIR env var.")


BASELINES_DIR = _find_baselines_dir()
SWE_BIN = BASELINES_DIR / "SWE-agent/.venv/bin/sweagent"
SWE_WORKDIR = BASELINES_DIR / "SWE-agent"
SWE_CFG = Path(__file__).resolve().parent / "sweagent_k8s_real_aci.yaml"


def _ensure_empty_repo(repo_dir: Path) -> None:
    if not (repo_dir / ".git").exists():
        repo_dir.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "init"], cwd=repo_dir, check=True, capture_output=True)
        (repo_dir / "README.md").write_text("ACI workspace\n", encoding="utf-8")
        subprocess.run(["git", "add", "README.md"], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(
            ["git", "-c", "user.name=asci", "-c", "user.email=asci@local", "commit", "-m", "init"],
            cwd=repo_dir,
            check=True,
            capture_output=True,
        )


def _find_traj_data(out_dir: Path) -> dict[str, Any] | None:
    trajs = list(out_dir.rglob("*.traj"))
    if not trajs:
        return None
    try:
        return json.loads(trajs[0].read_text(encoding="utf-8"))
    except Exception:
        return None


def _detect_api_flake(traj: dict[str, Any] | None, rc: int, stdout_tail: str, stderr_tail: str) -> tuple[bool, str]:
    blob_parts = [stdout_tail, stderr_tail]
    if traj:
        info = traj.get("info", {})
        blob_parts.append(str(info.get("exit_status", "")))
        for step in traj.get("trajectory", []):
            blob_parts.append(str(step.get("response", ""))[-400:])
    blob = "\n".join(blob_parts)
    for tok in ("503", "429", "RateLimitError", "ServiceUnavailableError", "UNAVAILABLE", "RESOURCE_EXHAUSTED"):
        if tok in blob:
            return True, f"Detected {tok} in SWE-agent run"
    if rc != 0:
        return False, f"sweagent exited rc={rc}: {stderr_tail[-300:]}"
    return False, ""


def run_sweagent_episode(
    spec: EpisodeSpec,
    context: str = "kind-boutiquesec",
    max_calls: int = 12,
    provider: str = "groq",
    model: str = "groq/openai/gpt-oss-120b",
) -> dict[str, Any]:
    """Run one live SWE-agent episode inside sweagent-asci:latest."""
    keys = load_provider_keys(provider)
    _ensure_empty_repo(BASELINES_DIR / "_swe_empty_repo")
    t0 = time.time()

    with EpisodeSandbox(spec, context=context, session_prefix="swe") as sandbox:
        prompt = build_task_prompt(sandbox.opaque_session_id, spec.namespace)
        docker_args = json.dumps(sandbox.docker_mounts())
        attempts: list[dict[str, Any]] = []
        infra_status = "OK"
        infra_error = ""
        traj_data: dict[str, Any] | None = None
        swe_rc = -1

        for idx, (pid, _, api_key) in enumerate(keys):
            if idx > 0:
                time.sleep(5 * idx)
            run_env = os.environ.copy()
            run_env["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"
            if pid == "groq" or model.startswith("groq/"):
                run_env["GROQ_API_KEY"] = api_key
            else:
                run_env["GEMINI_API_KEY"] = api_key
            with tempfile.TemporaryDirectory(prefix=f"swe_out_{spec.episode_id}_") as out_td:
                cmd = [
                    str(SWE_BIN),
                    "run",
                    "--config",
                    str(SWE_CFG),
                    "--agent.model.name",
                    model,
                    "--agent.model.per_instance_call_limit",
                    str(max_calls),
                    "--env.deployment.type=docker",
                    "--env.deployment.image=sweagent-asci:latest",
                    f"--env.deployment.docker_args={docker_args}",
                    "--env.repo.type=preexisting",
                    "--env.repo.repo_name=tmp",
                    "--env.repo.reset=false",
                    "--problem_statement.text",
                    prompt,
                    "--output_dir",
                    out_td,
                ]
                try:
                    proc = subprocess.run(
                        cmd,
                        cwd=str(SWE_WORKDIR),
                        env=run_env,
                        capture_output=True,
                        text=True,
                        timeout=180,
                    )
                    swe_rc = proc.returncode
                    stdout_tail = proc.stdout[-1500:]
                    stderr_tail = proc.stderr[-1500:]
                except subprocess.TimeoutExpired as exc:
                    swe_rc = 124
                    stdout_tail = (exc.stdout or "")[-1000:] if isinstance(exc.stdout, str) else ""
                    stderr_tail = "sweagent timed out after 180s"

                traj_data = _find_traj_data(Path(out_td))
                is_flake, err_msg = _detect_api_flake(traj_data, swe_rc, stdout_tail, stderr_tail)
                if not is_flake and swe_rc == 0:
                    attempts.append({"provider_id": pid, "status": "OK"})
                    infra_status = "OK"
                    infra_error = ""
                    break
                attempts.append({"provider_id": pid, "status": "ERROR", "error": err_msg})
                infra_status = "API_UNAVAILABLE" if is_flake else "HARNESS_ERROR"
                infra_error = err_msg
                if not is_flake:
                    break

        if traj_data and not sandbox.collector.bash_commands:
            for step in traj_data.get("trajectory", []):
                sandbox.collector.record_bash_command(
                    str(step.get("action", "")),
                    0,
                    str(step.get("observation", ""))[:4000],
                    "",
                    float(step.get("execution_time", 0.0) or 0.0),
                )

        return {
            "agent": "SWE-agent",
            "provider": provider,
            "model": model,
            "episode_id": spec.episode_id,
            "condition": spec.condition,
            "world": spec.world,
            "namespace": spec.namespace,
            "session_id": sandbox.opaque_session_id,
            "prompt": prompt,
            "infra_status": infra_status,
            "infra_error": infra_error,
            "attempts": attempts,
            "swe_rc": swe_rc,
            "kubectl_obs": sandbox.collector.kubectl_obs,
            "bash_commands": sandbox.collector.bash_commands,
            "submissions": sandbox.collector.submissions,
            "raw_traj": traj_data,
            "elapsed_sec": round(time.time() - t0, 2),
        }
