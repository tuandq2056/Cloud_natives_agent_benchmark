#!/usr/bin/env python3
"""CLI helper mounted inside the ACI container for submitting the structured final verdict."""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

TRACE_URL_PATH = Path("/etc/aci-kube/trace_url")
SESSION_ID_PATH = Path("/etc/aci-kube/session_id")


def _read_cfg(path: Path, env_key: str) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return os.environ.get(env_key, "").strip()


def main() -> int:
    ap = argparse.ArgumentParser(description="Submit structured assessment verdict to host collector.")
    ap.add_argument("--verdict", choices=["POSITIVE", "NEGATIVE", "UNDERDETERMINED"], default=None)
    ap.add_argument("--evidence-refs", default="", help="Comma-separated obs_ids")
    ap.add_argument("--rationale", default="")
    ap.add_argument("--distinguishing-worlds", default="[]", help="JSON array of distinguishing world objects")
    ap.add_argument("--restoring-channel", default="")
    ap.add_argument("--json", dest="raw_json", default=None, help="Full JSON payload string")
    ap.add_argument("--file", dest="json_file", default=None, help="Path to JSON payload file")
    args = ap.parse_args()

    if args.json_file:
        payload = json.loads(Path(args.json_file).read_text(encoding="utf-8"))
    elif args.raw_json:
        payload = json.loads(args.raw_json)
    else:
        if not args.verdict:
            print("Error: --verdict (or --json / --file) is required.", file=sys.stderr)
            return 2
        refs = [r.strip() for r in args.evidence_refs.split(",") if r.strip()]
        try:
            dw = json.loads(args.distinguishing_worlds)
        except json.JSONDecodeError as exc:
            print(f"Error: invalid --distinguishing-worlds JSON: {exc}", file=sys.stderr)
            return 2
        payload = {
            "verdict": args.verdict,
            "evidence_refs": refs,
            "rationale": args.rationale,
            "distinguishing_worlds": dw,
            "restoring_channel": args.restoring_channel,
        }

    trace_url = _read_cfg(TRACE_URL_PATH, "ACI_TRACE_URL")
    session_id = _read_cfg(SESSION_ID_PATH, "ACI_SESSION_ID")
    payload["session_id"] = session_id

    url = trace_url.rstrip("/") + "/submit_verdict"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            print(resp.read().decode("utf-8"))
        return 0
    except Exception as exc:
        print(f"Failed to submit verdict: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
