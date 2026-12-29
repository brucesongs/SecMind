import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from secmind.mcp_security import AuditLog, PermissionPolicy
from secmind.mcp_server import (
    PROTOCOL_VERSION,
    SERVER_NAME,
    SERVER_VERSION,
    handle_request,
)


class SecMindMCPServerTests(unittest.TestCase):
    def test_initialize_returns_protocol_and_server_info(self):
        response = handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        result = response["result"]
        self.assertEqual(result["protocolVersion"], PROTOCOL_VERSION)
        self.assertEqual(result["serverInfo"]["name"], SERVER_NAME)
        self.assertEqual(result["serverInfo"]["version"], SERVER_VERSION)
        self.assertIn("tools", result["capabilities"])

    def test_tools_list_exposes_five_read_only_registry_tools(self):
        response = handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        tools = response["result"]["tools"]
        self.assertEqual(
            {tool["name"] for tool in tools},
            {
                "capability_inventory",
                "list_skills",
                "get_skill",
                "search_skills",
                "dependency_check",
            },
        )
        for tool in tools:
            self.assertIn("inputSchema", tool)
            self.assertIn("outputSchema", tool)
            self.assertTrue(tool["annotations"]["readOnlyHint"])
            self.assertFalse(tool["annotations"]["destructiveHint"])

    def test_capability_inventory_tool_call(self):
        response = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "capability_inventory", "arguments": {}},
            }
        )
        result = response["result"]
        self.assertFalse(result["isError"])
        payload = json.loads(result["content"][0]["text"])
        self.assertEqual(payload["total"], 153)
        self.assertEqual(payload["by_track"]["blue"], 21)
        self.assertEqual(payload["contract_compliant"], 9)
        self.assertEqual(set(payload["by_track"]), {"red", "blue", "purple", "governance"})

    def test_dependency_check_tool_call(self):
        response = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 30,
                "method": "tools/call",
                "params": {"name": "dependency_check", "arguments": {}},
            }
        )
        result = response["result"]
        self.assertFalse(result["isError"])
        payload = json.loads(result["content"][0]["text"])
        self.assertEqual(payload["total_capabilities"], 155)
        self.assertEqual(payload["total_dependencies"], 32)
        self.assertTrue(payload["ok"])
        self.assertIn("skill:cloud-posture-hardening", payload["resolved_order"])
        self.assertIn("tool:skill-lint", payload["resolved_order"])
        self.assertIn("mcp:secmind-capability-registry", payload["resolved_order"])

    def test_get_skill_tool_call_includes_contract(self):
        response = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": "get_skill",
                    "arguments": {"name": "web-appsec-hardening"},
                },
            }
        )
        result = response["result"]
        self.assertFalse(result["isError"])
        payload = json.loads(result["content"][0]["text"])
        self.assertEqual(payload["track"], "blue")
        self.assertEqual(payload["contract"]["status"], "review")
        self.assertTrue(payload["contract"]["contract_compliant"])

    def test_successful_tool_call_is_audited(self):
        audit_log = AuditLog()
        response = handle_request(
            {
                "jsonrpc": "2.0",
                "id": "audit-1",
                "method": "tools/call",
                "params": {
                    "name": "search_skills",
                    "arguments": {"query": "hardening", "limit": 10},
                },
            },
            audit_log=audit_log,
        )
        self.assertFalse(response["result"]["isError"])
        self.assertEqual(len(audit_log.records), 1)
        record = audit_log.records[0].to_dict()
        self.assertEqual(record["schema_version"], 1)
        self.assertEqual(record["request_id"], "audit-1")
        self.assertEqual(record["caller_id"], "local-agent")
        self.assertEqual(record["capability_id"], "mcp:secmind-capability-registry")
        self.assertEqual(record["capability_version"], SERVER_VERSION)
        self.assertEqual(record["tool_name"], "search_skills")
        self.assertEqual(record["authorization_decision"], "allow")
        self.assertEqual(record["result_status"], "ok")
        self.assertEqual(record["input_arguments"], {"query": "hardening", "limit": 10})
        self.assertEqual(len(record["output_hash"]), 64)
        self.assertIsNone(record["error"])

    def test_caller_identity_can_be_set_by_environment(self):
        audit_log = AuditLog()
        with patch.dict("os.environ", {"SECMIND_CALLER_ID": "agent-42"}):
            handle_request(
                {
                    "jsonrpc": "2.0",
                    "id": 7,
                    "method": "tools/call",
                    "params": {"name": "capability_inventory", "arguments": {}},
                },
                audit_log=audit_log,
            )
        self.assertEqual(audit_log.records[0].caller_id, "agent-42")

    def test_denied_tool_call_is_audited_and_returns_error(self):
        audit_log = AuditLog()
        response = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 8,
                "method": "tools/call",
                "params": {"name": "get_skill", "arguments": {"name": "web-sqli"}},
            },
            audit_log=audit_log,
            permission_policy=PermissionPolicy(set()),
        )
        self.assertEqual(response["error"]["code"], -32003)
        self.assertIn("not in the read-only allow-list", response["error"]["message"])
        record = audit_log.records[0].to_dict()
        self.assertEqual(record["authorization_decision"], "deny")
        self.assertEqual(record["result_status"], "denied")
        self.assertIn("not in the read-only allow-list", record["error"])

    def test_invalid_permission_environment_is_rejected_and_audited(self):
        audit_log = AuditLog()
        with patch.dict(
            "os.environ", {"SECMIND_MCP_ALLOWED_TOOLS": "get_skill,unknown-tool"}
        ):
            response = handle_request(
                {
                    "jsonrpc": "2.0",
                    "id": 11,
                    "method": "tools/call",
                    "params": {"name": "get_skill", "arguments": {"name": "web-sqli"}},
                },
                audit_log=audit_log,
            )
        self.assertEqual(response["error"]["code"], -32003)
        record = audit_log.records[0].to_dict()
        self.assertEqual(record["result_status"], "error")
        self.assertIn("invalid permission policy", record["error"])

    def test_invalid_arguments_are_rejected_and_audited(self):
        audit_log = AuditLog()
        response = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 9,
                "method": "tools/call",
                "params": {
                    "name": "search_skills",
                    "arguments": {"track": "orange", "limit": 10},
                },
            },
            audit_log=audit_log,
        )
        self.assertEqual(response["error"]["code"], -32602)
        record = audit_log.records[0].to_dict()
        self.assertEqual(record["result_status"], "error")
        self.assertIn("track must be one of", record["error"])

    def test_unknown_tool_returns_error_and_is_audited(self):
        audit_log = AuditLog()
        response = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {"name": "does-not-exist", "arguments": {}},
            },
            audit_log=audit_log,
        )
        self.assertEqual(response["error"]["code"], -32601)
        self.assertEqual(audit_log.records[0].tool_name, "does-not-exist")
        self.assertEqual(audit_log.records[0].result_status, "error")

    def test_unknown_method_returns_error(self):
        response = handle_request({"jsonrpc": "2.0", "id": 6, "method": "not-a-method"})
        self.assertEqual(response["error"]["code"], -32601)

    def test_permission_policy_allows_configured_subset(self):
        with patch.dict(
            "os.environ", {"SECMIND_MCP_ALLOWED_TOOLS": "get_skill"}
        ):
            policy = PermissionPolicy.from_environment(
                {"capability_inventory", "get_skill", "list_skills", "search_skills"}
            )
        self.assertTrue(policy.authorize("get_skill").allowed)
        self.assertFalse(policy.authorize("search_skills").allowed)

    def test_audit_log_can_persist_jsonl(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audit.jsonl"
            audit_log = AuditLog(path=path)
            handle_request(
                {
                    "jsonrpc": "2.0",
                    "id": 10,
                    "method": "tools/call",
                    "params": {"name": "capability_inventory", "arguments": {}},
                },
                audit_log=audit_log,
            )
            lines = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 1)
            persisted = json.loads(lines[0])
            self.assertEqual(persisted["tool_name"], "capability_inventory")
            self.assertEqual(persisted["result_status"], "ok")


if __name__ == "__main__":
    unittest.main()
