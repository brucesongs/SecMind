"""Run five offline, synthetic examples against the installed stdio service."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from secmind.mcp_security import verify_audit_chain


def main():
    name = "ai-asset-protection"
    quota = {"unit": "tokens", "window_seconds": 60, "limit": 1000}
    calls = [
        ("search_skills", {"query": "quota", "loadable_only": True}),
        ("load_skill", {"name": name}),
        ("load_skill", {"name": name, "resource": "handoff"}),
        ("get_knowledge", {"id": "knowledge:inference-limits"}),
        (
            "check_inference_quota",
            {"approved": quota, "configured": dict(quota, limit=1200)},
        ),
        (
            "check_export_fields",
            {
                "permitted": ["event", "time"],
                "required": ["time"],
                "observed": ["event", "note"],
            },
        ),
        (
            "review_controls",
            {
                "name": name,
                "observations": {
                    "asset_owner": "pass",
                    "quota_scope": "pass",
                    "enforced_limit": "alert_only",
                    "normal_use": "pass",
                },
            },
        ),
        ("review_controls", {"name": name, "observations": {}}),
        ("load_skill", {"name": "kubernetes-hardening"}),
    ]
    messages = [
        {
            "jsonrpc": "2.0",
            "id": 0,
            "method": "initialize",
            "params": {
                "protocolVersion": "2025-11-25",
                "capabilities": {},
                "clientInfo": {"name": "secmind-sample", "version": "1"},
            },
        },
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
    ]
    messages.extend(
        {
            "jsonrpc": "2.0",
            "id": i,
            "method": "tools/call",
            "params": {"name": op, "arguments": args},
        }
        for i, (op, args) in enumerate(calls, 1)
    )
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "demo.jsonl"
        env = dict(
            os.environ,
            SECMIND_MCP_ALLOWED_TOOLS=",".join(sorted({op for op, _ in calls})),
            SECMIND_ALLOWED_CAPABILITIES="layer:skill,skill:ai-asset-protection,knowledge:inference-limits,tool:inference-quota,tool:export-fields",
            SECMIND_AUDIT_PATH=str(path),
            SECMIND_CALLER_ID="local-demo",
        )
        proc = subprocess.run(
            [sys.executable, "-m", "secmind.mcp_server"],
            env=env,
            input="".join(json.dumps(r) + "\n" for r in messages),
            capture_output=True,
            text=True,
            timeout=15,
            check=True,
        )
        replies = list(map(json.loads, proc.stdout.splitlines()))
        if [r["id"] for r in replies] != list(range(len(calls) + 1)):
            raise RuntimeError("incomplete responses")
        search, doc, hand, pack, budget, fields, negative, incomplete = [
            r["result"]["structuredContent"] for r in replies[1:-1]
        ]
        verified = verify_audit_chain(path)
        outcomes = {
            "1. Authorized discovery and full guidance": [
                r["name"] for r in search["items"]
            ]
            == [name]
            and "## Methodology" in doc["content"]
            and hand["resource"] == "handoff",
            "2. Source and review dates": bool(
                pack["source_citations"] and pack["freshness"]["next_review_on"]
            ),
            "3. Quota delta +200": budget
            == {"status": "over_limit", "difference": 200},
            "4. Field difference": fields
            == {"status": "mismatch", "unexpected": ["note"], "missing": ["time"]},
            "5. Alert only / missing evidence": negative["failed"] == ["enforced_limit"]
            and incomplete["status"] == "insufficient_evidence",
            "Negative control and nine audited calls": replies[-1]["error"]["code"]
            == -32003
            and verified.valid
            and verified.record_count == len(calls),
        }
        for step, ok in outcomes.items():
            if not ok:
                raise RuntimeError(step)
            print("OK:", step)
        print("Knowledge needs review:", pack["freshness"]["needs_review"])
        print("Synthetic examples only. No remote system was evaluated.")


if __name__ == "__main__":
    main()
