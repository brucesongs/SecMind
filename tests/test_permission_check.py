import json
import subprocess
import sys
import unittest

from secmind.mcp_security import AuditLog
from secmind.permission_check import (
    INPUT_SCHEMA,
    OUTPUT_SCHEMA,
    TOOL_ID,
    check_permissions,
)
from secmind.tool_runner import ToolRunner, ToolRunnerError
from secmind.tools_contract import get_tool_manifest
from tests.test_defense_reviews import call

BASE = {"tools": ["get_knowledge"], "capabilities": ["knowledge:mcp-read-scope"]}
OP = "check_mcp_permissions"


class PermissionCheckTests(unittest.TestCase):
    def test_manifest_matches_mcp_contract(self):
        m = get_tool_manifest(TOOL_ID)
        self.assertEqual(m.argument_contract, INPUT_SCHEMA)
        self.assertEqual(m.output_schema, OUTPUT_SCHEMA)
        self.assertFalse(m.side_effects)
        self.assertEqual(m.authorization, "read-only")
        with self.assertRaises(ToolRunnerError):
            ToolRunner().run(TOOL_ID, {"approved": BASE, "configured": BASE})

    def test_drift_is_bidirectional_and_scoped(self):
        current = {
            "tools": ["list_knowledge", "get_knowledge"],
            "capabilities": ["layer:knowledge"],
        }
        result = check_permissions(BASE, current)
        self.assertEqual(result["status"], "mismatch")
        self.assertEqual(
            result["extra"],
            {"tools": ["list_knowledge"], "capabilities": ["layer:knowledge"]},
        )
        self.assertEqual(
            result["missing"],
            {"tools": [], "capabilities": ["knowledge:mcp-read-scope"]},
        )
        self.assertEqual(
            check_permissions(current, dict(current, tools=current["tools"][::-1]))[
                "status"
            ],
            "match",
        )
        empty = {"tools": [], "capabilities": []}
        self.assertEqual(
            check_permissions(empty, empty)["status"], "insufficient_evidence"
        )

    def test_only_bounded_exact_ids(self):
        for values in [
            ["*"],
            ["skill:*"],
            [1],
            ["skill:a", "skill:a"],
            ["skill:a b"],
            ["skill:" + "x" * 97],
            [f"skill:s{i}" for i in range(129)],
            "layer:knowledge",
        ]:
            with self.subTest(values=str(values)[:20]), self.assertRaises(ValueError):
                check_permissions(BASE, dict(BASE, capabilities=values))
        for item in ({}, None, dict(BASE, extra=[])):
            with self.assertRaises(ValueError):
                check_permissions(BASE, item)

    def test_cli_matches_mcp_and_rejects_ambiguous_input(self):
        for snapshot, code in [
            (BASE, 0),
            (dict(BASE, tools=[]), 1),
            (dict(BASE, tools=["*"]), 2),
        ]:
            args = {"approved": BASE, "configured": snapshot}
            proc = self.execute(json.dumps(args))
            self.assertEqual(proc.returncode, code)
            result = call(OP, args, TOOL_ID, AuditLog())
            if code != 2:
                self.assertEqual(
                    json.loads(proc.stdout), result["result"]["structuredContent"]
                )
            else:
                self.assertEqual(result["error"]["code"], -32602)
        for payload in [
            '{"approved":{},' + json.dumps({"approved": BASE, "configured": BASE})[1:],
            " " * 65537,
        ]:
            self.assertEqual(self.execute(payload).returncode, 2)

    @staticmethod
    def execute(body):
        return subprocess.run(
            [sys.executable, "-m", "secmind.permission_check"],
            input=body,
            text=True,
            capture_output=True,
            timeout=5,
            check=False,
        )

    def test_audit_omits_snapshots_on_all_paths(self):
        log = AuditLog()
        args = {"approved": BASE, "configured": BASE}
        for inner, outer in [(False, True), (True, False), (True, True)]:
            response = call(OP, args, TOOL_ID, log, inner, outer)
            if not (inner and outer):
                self.assertEqual(response["error"]["code"], -32003)
        call(OP, dict(args, unexpected="private"), TOOL_ID, log)
        for record in log.records:
            self.assertEqual(record.input_arguments, {})
            self.assertEqual(record.target_capability_ids, (TOOL_ID,))
            self.assertNotIn("private", str(record.to_dict()))
        self.assertTrue(log.verify().valid)
