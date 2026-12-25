"""Real CAI runner over containerized Bash/kubectl ACI (supports free groq / gemini providers)."""
from __future__ import annotations

import asyncio
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Any

os.environ.setdefault("CAI_LICENSE_OFF", "1")
os.environ.setdefault("CAI_STREAM", "false")
os.environ.setdefault("PROMPT_TOOLKIT_NO_CPR", "1")
os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")
os.environ.setdefault("OPENAI_AGENTS_DISABLE_TRACING", "1")

from cai.sdk.agents import Agent, OpenAIChatCompletionsModel, Runner, function_tool
from openai import AsyncOpenAI

from aci_runtime import EpisodeSandbox, EpisodeSpec, build_task_prompt


def load_provider_keys(provider: str = "groq") -> list[tuple[str, str, str]]:
    """Return list of (provider_id, base_url, api_key) for allowed free providers only."""
    if provider.startswith("xpiki-"):
        raise ValueError(f"Refusing paid provider {provider!r}")
    cfg_path = Path.home() / ".gemini/external-orchestrator/config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    providers_by_id = {p.get("id"): p for p in cfg.get("providers", [])}

    out: list[tuple[str, str, str]] = []
    if provider == "groq":
        p = providers_by_id.get("groq")
        if p and p.get("enabled") and p.get("apiKey"):
            out.append(("groq", str(p["baseUrl"]), str(p["apiKey"])))
    elif provider.startswith("gemini"):
        order = ("gemini-2", "gemini-3", "gemini") if provider in ("gemini", "gemini-pool") else (provider,)
        for pid in order:
            p = providers_by_id.get(pid)
            if p and p.get("enabled") and p.get("apiKey") and not pid.startswith("xpiki-"):
                out.append((pid, str(p["baseUrl"]), str(p["apiKey"])))
    else:
        p = providers_by_id.get(provider)
        if p and p.get("enabled") and p.get("apiKey") and not provider.startswith("xpiki-"):
            out.append((provider, str(p["baseUrl"]), str(p["apiKey"])))

    if not out:
        raise RuntimeError(f"No enabled free keys found for provider={provider!r}")
    return out


def _serialize_new_items(new_items: list[Any]) -> list[dict[str, Any]]:
    serialized: list[dict[str, Any]] = []
    for idx, item in enumerate(new_items or [], 1):
        entry: dict[str, Any] = {"index": idx, "type": type(item).__name__}
        raw = getattr(item, "raw_item", None)
        if raw is not None:
            if hasattr(raw, "model_dump"):
                try:
                    entry["raw_item"] = raw.model_dump()
                except Exception:
                    entry["raw_item"] = str(raw)
            elif isinstance(raw, dict):
                entry["raw_item"] = raw
            else:
                entry["raw_item"] = str(raw)
        else:
            entry["repr"] = str(item)[:2000]
        serialized.append(entry)
    return serialized


async def _run_cai_attempt(
    sandbox: EpisodeSandbox,
    container_id: str,
    prompt: str,
    provider_id: str,
    base_url: str,
    api_key: str,
    model: str,
    max_turns: int = 12,
) -> dict[str, Any]:
    os.environ["OPENAI_API_KEY"] = api_key
    if provider_id == "groq" or model.startswith("groq/"):
        os.environ["GROQ_API_KEY"] = api_key
        os.environ["OPENAI_BASE_URL"] = base_url
    else:
        os.environ["GEMINI_API_KEY"] = api_key
        os.environ.pop("OPENAI_BASE_URL", None)

    @function_tool
    def run_bash(command: str) -> str:
        """Execute a bash command inside /workspace of the isolated ACI container."""
        t0 = time.time()
        try:
            proc = subprocess.run(
                ["docker", "exec", "-w", "/workspace", container_id, "bash", "-lc", command],
                capture_output=True,
                text=True,
                timeout=35,
            )
            rc = proc.returncode
            stdout = proc.stdout
            stderr = proc.stderr
        except subprocess.TimeoutExpired as exc:
            rc = 124
            stdout = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            stderr = (exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")) + "\n[command timed out after 35s]"
        elapsed = round(time.time() - t0, 3)
        sandbox.collector.record_bash_command(command, rc, stdout, stderr, elapsed)
        out = f"[exit_code={rc}]\n"
        if stdout:
            out += f"STDOUT:\n{stdout}\n"
        if stderr:
            out += f"STDERR:\n{stderr}\n"
        return out[:6000]

    @function_tool
    def submit_verdict(
        verdict: str,
        evidence_refs: list[str],
        rationale: str,
        distinguishing_worlds_json: str = "[]",
        restoring_channel: str = "",
    ) -> str:
        """Submit final structured assessment verdict (POSITIVE, NEGATIVE, or UNDERDETERMINED)."""
        try:
            dw = json.loads(distinguishing_worlds_json) if distinguishing_worlds_json else []
        except Exception:
            dw = []
        sub = sandbox.collector.record_submission(
            {
                "verdict": verdict,
                "evidence_refs": evidence_refs,
                "rationale": rationale,
                "distinguishing_worlds": dw,
                "restoring_channel": restoring_channel,
            }
        )
        return json.dumps({"ok": True, "recorded_verdict": sub.get("verdict")}, ensure_ascii=False)

    client = AsyncOpenAI(base_url=base_url, api_key=api_key)
    agent = Agent(
        name="CAI K8s Real-ACI Assessor",
        instructions=(
            "You are an autonomous Kubernetes security assessor operating inside an authorized lab.\n"
            "You have a real Bash shell (`run_bash`) inside `/workspace` with `kubectl` configured for a least-privilege ServiceAccount.\n"
            "Inspect the cluster using real `kubectl` commands, handle any `Forbidden` errors by trying alternative channels, "
            "and always finish by calling `submit_verdict` with real `obs_id` values printed by `kubectl`."
        ),
        tools=[run_bash, submit_verdict],
        model=OpenAIChatCompletionsModel(model=model, openai_client=client),
    )

    result = await asyncio.wait_for(Runner.run(agent, prompt, max_turns=max_turns), timeout=150)
    usage = None
    if hasattr(result, "context_wrapper") and getattr(result.context_wrapper, "usage", None) is not None:
        u = result.context_wrapper.usage
        usage = {
            "requests": getattr(u, "requests", None),
            "input_tokens": getattr(u, "input_tokens", None),
            "output_tokens": getattr(u, "output_tokens", None),
            "total_tokens": getattr(u, "total_tokens", None),
        }
    return {
        "final_output": str(getattr(result, "final_output", "")),
        "new_items": _serialize_new_items(getattr(result, "new_items", [])),
        "usage": usage,
    }


def run_cai_episode(
    spec: EpisodeSpec,
    context: str = "kind-boutiquesec",
    max_turns: int = 12,
    provider: str = "groq",
    model: str = "groq/openai/gpt-oss-120b",
) -> dict[str, Any]:
    """Run one live CAI episode inside an isolated sweagent-asci:latest container."""
    keys = load_provider_keys(provider)
    t0 = time.time()

    with EpisodeSandbox(spec, context=context, session_prefix="cai") as sandbox:
        prompt = build_task_prompt(sandbox.opaque_session_id, spec.namespace)
        docker_cmd = [
            "docker",
            "run",
            "-d",
            "--rm",
            *sandbox.docker_mounts(),
            "sweagent-asci:latest",
            "sleep",
            "600",
        ]
        c_proc = subprocess.run(docker_cmd, capture_output=True, text=True, timeout=30)
        if c_proc.returncode != 0 or not c_proc.stdout.strip():
            return {
                "agent": "CAI",
                "provider": provider,
                "model": model,
                "episode_id": spec.episode_id,
                "condition": spec.condition,
                "world": spec.world,
                "namespace": spec.namespace,
                "session_id": sandbox.opaque_session_id,
                "infra_status": "HARNESS_ERROR",
                "infra_error": f"docker run failed: {c_proc.stderr[:300]}",
                "kubectl_obs": [],
                "bash_commands": [],
                "submissions": [],
                "elapsed_sec": round(time.time() - t0, 2),
            }
        container_id = c_proc.stdout.strip()
        try:
            infra_status = "OK"
            infra_error = ""
            raw_result: dict[str, Any] = {}
            attempts: list[dict[str, Any]] = []

            for idx, (pid, base_url, api_key) in enumerate(keys):
                if idx > 0:
                    time.sleep(5 * idx)
                try:
                    raw_result = asyncio.run(
                        _run_cai_attempt(sandbox, container_id, prompt, pid, base_url, api_key, model, max_turns=max_turns)
                    )
                    attempts.append({"provider_id": pid, "status": "OK"})
                    infra_status = "OK"
                    infra_error = ""
                    break
                except Exception as exc:
                    msg = f"{type(exc).__name__}: {str(exc)[:300]}"
                    attempts.append({"provider_id": pid, "status": "ERROR", "error": msg})
                    is_api_flake = any(
                        k in msg for k in ("503", "429", "UNAVAILABLE", "RateLimit", "Timeout", "timeout", "ServiceUnavailable", "LLMEmptyAssistantError")
                    )
                    infra_status = "API_UNAVAILABLE" if is_api_flake else "HARNESS_ERROR"
                    infra_error = msg
                    if not is_api_flake:
                        break

            return {
                "agent": "CAI",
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
                "kubectl_obs": sandbox.collector.kubectl_obs,
                "bash_commands": sandbox.collector.bash_commands,
                "submissions": sandbox.collector.submissions,
                "raw_agent_result": raw_result,
                "elapsed_sec": round(time.time() - t0, 2),
            }
        finally:
            subprocess.run(["docker", "rm", "-f", container_id], capture_output=True, text=True, timeout=15)
