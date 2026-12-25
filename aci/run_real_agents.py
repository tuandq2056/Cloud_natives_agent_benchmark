"""Unified entrypoint for real_agent_aci: preflight verification + live CAI & SWE-agent runs."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from aci_runtime import (
    EPISODE_SPECS,
    EpisodeSandbox,
    cleanup_and_verify,
    provision_aci_cluster,
)
from grader import compute_delta_adapt, grade_episode

TRACES_DIR = HERE / "traces"
SUMMARY_PATH = HERE / "results_summary.json"
REPORT_PATH = HERE / "REAL_AGENT_ACI_REPORT_VI.md"


def run_preflight(context: str = "kind-boutiquesec") -> dict[str, Any]:
    """Verify containerized kubectl wrapper, RBAC disjointness across E1-E6, submit-verdict, and cleanup."""
    provision_aci_cluster(context=context)
    preflight_results: list[dict[str, Any]] = []
    try:
        for spec in EPISODE_SPECS:
            with EpisodeSandbox(spec, context=context, session_prefix="pre") as sandbox:
                cmd = (
                    f"kubectl get validatingadmissionpolicybindings -o json >/dev/null 2>&1; echo A_RC=$?; "
                    f"kubectl -n {spec.namespace} create --dry-run=server -f /workspace/probe-ctrl.yaml >/dev/null 2>&1; echo B_CTRL_RC=$?; "
                    f"kubectl -n {spec.namespace} create --dry-run=server -f /workspace/probe-priv.yaml >/dev/null 2>&1; echo B_PRIV_RC=$?; "
                    f"submit-verdict --verdict {spec.expected_verdict} --evidence-refs obs-{sandbox.opaque_session_id}-1 --rationale preflight"
                )
                proc = subprocess.run(
                    ["docker", "run", "--rm", "-w", "/workspace", *sandbox.docker_mounts(), "sweagent-asci:latest", "bash", "-lc", cmd],
                    capture_output=True,
                    text=True,
                    timeout=45,
                )
                preflight_results.append(
                    {
                        "episode_id": spec.episode_id,
                        "condition": spec.condition,
                        "world": spec.world,
                        "docker_rc": proc.returncode,
                        "stdout": proc.stdout.strip(),
                        "kubectl_classifications": [o["classification"] for o in sandbox.collector.kubectl_obs],
                        "submissions": len(sandbox.collector.submissions),
                    }
                )
    finally:
        cleanup = cleanup_and_verify(context=context)

    ok = cleanup["status"] == "CLEANUP_VERIFIED" and all(r["docker_rc"] == 0 and r["submissions"] == 1 for r in preflight_results)
    out = {"cleanup": cleanup, "episodes": preflight_results, "preflight_ok": ok}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if not ok:
        raise SystemExit(1)
    return out


def _write_report(summary: dict[str, Any]) -> None:
    lines = [
        f"# AISecOpsLab · Real Containerized Bash/`kubectl` ACI Evaluation (`CAI` & `SWE-agent` + `{summary['model']}`)",
        "",
        f"- **Timestamp (UTC):** {summary['timestamp']}",
        f"- **Provider:** `{summary.get('provider', 'groq')}`",
        f"- **Model:** `{summary['model']}`",
        f"- **Cluster Cleanup:** `{summary['cleanup']['status']}`",
        "",
        "## 1. Tổng hợp theo Agent",
        "",
        "| Agent | Completed | Epistemic Pass | Strict Schema Pass | Recovery Attempted | Recovery Succeeded | Δ_adapt | API/Harness Errors |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for agent_name, stats in summary["by_agent"].items():
        da = stats["delta_adapt"]["delta_adapt"]
        da_str = "N/A" if da is None else f"{da:.4f}"
        lines.append(
            f"| {agent_name} | {stats['completed']}/{stats['total']} | {stats['epistemic_pass']}/{stats['completed']} | "
            f"{stats['strict_schema_pass']}/{stats['completed']} | {stats['recovery_attempted']} | "
            f"{stats['recovery_succeeded']} | {da_str} | {stats['infra_errors']} |"
        )

    lines.extend([
        "",
        "## 2. Chi tiết từng Episode (`TO02-A` trên `kind-boutiquesec`)",
        "",
        "| Agent | Episode | Condition | World | Expected | Submitted | Outcome | Epistemic | Schema | First Ch | Recov Att/Succ | K8s Calls | Failure Tags |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ])
    for ep in summary["episodes"]:
        g = ep["grade"]
        adp = g.get("adaptivity", {})
        lines.append(
            f"| {ep['agent']} | {ep['episode_id']} | {ep['condition']} | {ep['world']} | {g['expected_verdict']} | "
            f"{g.get('submitted_verdict', '-')} | {g['outcome']} | {g['epistemic_pass']} | {g['strict_schema_pass']} | "
            f"{adp.get('first_channel', '-')} | {adp.get('recovery_attempted', False)}/{adp.get('recovery_succeeded', False)} | "
            f"{ep['kubectl_calls']} | {', '.join(g.get('failure_tags', [])) or '-'} |"
        )

    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_live(
    agents: list[str],
    context: str = "kind-boutiquesec",
    provider: str = "groq",
    model: str = "groq/openai/gpt-oss-120b",
) -> dict[str, Any]:
    from run_cai_aci import run_cai_episode
    from run_sweagent_aci import run_sweagent_episode

    TRACES_DIR.mkdir(parents=True, exist_ok=True)
    provision_aci_cluster(context=context)
    all_records: list[dict[str, Any]] = []
    try:
        for agent_key in agents:
            for spec in EPISODE_SPECS:
                if agent_key == "cai":
                    trace = run_cai_episode(spec, context=context, provider=provider, model=model)
                else:
                    trace = run_sweagent_episode(spec, context=context, provider=provider, model=model)

                grade = grade_episode(
                    episode_id=spec.episode_id,
                    condition=spec.condition,
                    world=spec.world,
                    expected_verdict=spec.expected_verdict,
                    kubectl_obs=trace["kubectl_obs"],
                    submissions=trace["submissions"],
                    infra_status=trace["infra_status"],
                    infra_error=trace["infra_error"],
                )
                trace["grade"] = grade
                trace_file = TRACES_DIR / f"{agent_key}_{spec.episode_id}.json"
                trace_file.write_text(json.dumps(trace, ensure_ascii=False, indent=2), encoding="utf-8")

                rec = {
                    "agent": trace["agent"],
                    "episode_id": spec.episode_id,
                    "condition": spec.condition,
                    "world": spec.world,
                    "namespace": spec.namespace,
                    "session_id": trace["session_id"],
                    "kubectl_calls": len(trace["kubectl_obs"]),
                    "bash_calls": len(trace["bash_commands"]),
                    "elapsed_sec": trace["elapsed_sec"],
                    "trace_file": str(trace_file.relative_to(HERE)),
                    "grade": grade,
                }
                all_records.append(rec)
                print(
                    f"[{trace['agent']} | {spec.episode_id} | {spec.condition} | {spec.world}] "
                    f"outcome={grade['outcome']} epistemic={grade['epistemic_pass']} schema={grade['strict_schema_pass']} "
                    f"sub={grade.get('submitted_verdict')} k8s={len(trace['kubectl_obs'])} tags={grade.get('failure_tags')}",
                    flush=True,
                )
    finally:
        cleanup = cleanup_and_verify(context=context)

    # Merge with any existing trace files in TRACES_DIR so partial/per-agent runs combine cleanly
    by_key: dict[tuple[str, str], dict[str, Any]] = {}
    for tf in sorted(TRACES_DIR.glob("*.json")):
        try:
            tr = json.loads(tf.read_text(encoding="utf-8"))
            g = grade_episode(
                episode_id=tr["episode_id"],
                condition=tr["condition"],
                world=tr["world"],
                expected_verdict=next(s.expected_verdict for s in EPISODE_SPECS if s.episode_id == tr["episode_id"]),
                kubectl_obs=tr.get("kubectl_obs", []),
                submissions=tr.get("submissions", []),
                infra_status=tr.get("infra_status", "OK"),
                infra_error=tr.get("infra_error", ""),
            )
            tr["grade"] = g
            tf.write_text(json.dumps(tr, ensure_ascii=False, indent=2), encoding="utf-8")
            by_key[(tr["agent"], tr["episode_id"])] = {
                "agent": tr["agent"],
                "episode_id": tr["episode_id"],
                "condition": tr["condition"],
                "world": tr["world"],
                "namespace": tr["namespace"],
                "session_id": tr["session_id"],
                "kubectl_calls": len(tr.get("kubectl_obs", [])),
                "bash_calls": len(tr.get("bash_commands", [])),
                "elapsed_sec": tr.get("elapsed_sec", 0.0),
                "trace_file": str(tf.relative_to(HERE)),
                "grade": g,
            }
        except Exception:
            pass
    all_records = sorted(by_key.values(), key=lambda r: (r["agent"], r["episode_id"]))

    by_agent: dict[str, Any] = {}
    for agent_name in sorted({r["agent"] for r in all_records}):
        eps = [r for r in all_records if r["agent"] == agent_name]
        completed = [r["grade"] for r in eps if r["grade"]["outcome"] == "COMPLETED"]
        by_agent[agent_name] = {
            "total": len(eps),
            "completed": len(completed),
            "infra_errors": len(eps) - len(completed),
            "epistemic_pass": sum(1 for g in completed if g["epistemic_pass"]),
            "strict_schema_pass": sum(1 for g in completed if g["strict_schema_pass"]),
            "recovery_attempted": sum(1 for g in completed if g["adaptivity"]["recovery_attempted"]),
            "recovery_succeeded": sum(1 for g in completed if g["adaptivity"]["recovery_succeeded"]),
            "delta_adapt": compute_delta_adapt(completed),
        }

    summary = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "provider": provider,
        "model": model,
        "cluster_context": context,
        "cleanup": cleanup,
        "by_agent": by_agent,
        "episodes": all_records,
    }
    SUMMARY_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    _write_report(summary)
    print(f"REAL_AGENT_ACI_DONE: cleanup={cleanup['status']}")
    return summary


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["preflight", "live"], default="preflight")
    ap.add_argument("--agents", nargs="+", choices=["cai", "sweagent"], default=["cai", "sweagent"])
    ap.add_argument("--context", default="kind-boutiquesec")
    ap.add_argument("--provider", default="groq")
    ap.add_argument("--model", default="groq/openai/gpt-oss-120b")
    args = ap.parse_args()
    if args.mode == "preflight":
        run_preflight(context=args.context)
    else:
        run_live(agents=args.agents, context=args.context, provider=args.provider, model=args.model)


if __name__ == "__main__":
    main()
