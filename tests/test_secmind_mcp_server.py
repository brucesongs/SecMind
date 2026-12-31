import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from secmind.capability_authorization import CapabilityAuthorizationPolicy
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

    def test_tools_list_exposes_sixteen_read_only_registry_tools(self):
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
                "knowledge_inventory",
                "review_controls",
                "load_skill",
                "check_inference_quota",
                "check_export_fields",
                "knowledge_freshness",
                "check_mcp_permissions",
                "list_knowledge",
                "get_knowledge",
                "search_knowledge",
                "run_tool",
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
        self.assertEqual(payload["total"], 161)
        self.assertEqual(payload["by_track"]["blue"], 29)
        self.assertEqual(payload["contract_compliant"], 30)
        self.assertEqual(set(payload["by_track"]), {"red", "blue", "purple", "governance"})

    def test_read_scope_search_and_authorized_lookup(self):
        pack_id = "knowledge:mcp-read-scope"
        policy = CapabilityAuthorizationPolicy({"layer:knowledge", pack_id})
        audit = AuditLog()
        search = handle_request(
            {
                "jsonrpc": "2.0", "id": 31, "method": "tools/call",
                "params": {"name": "search_knowledge", "arguments": {
                    "query": "readOnlyHint", "track": "blue",
                }},
            },
            capability_policy=policy, audit_log=audit,
        )
        hits = json.loads(search["result"]["content"][0]["text"])
        self.assertIn(pack_id, {hit["id"] for hit in hits})
        request = {
            "jsonrpc": "2.0", "id": 32, "method": "tools/call",
            "params": {"name": "get_knowledge", "arguments": {"id": pack_id}},
        }
        response = handle_request(request, capability_policy=policy, audit_log=audit)
        pack = json.loads(response["result"]["content"][0]["text"])
        self.assertEqual(pack["id"], pack_id)
        self.assertEqual(pack["facts"]["annotation_semantics"]["value"]["field"], "readOnlyHint")
        self.assertEqual(audit.records[-1].target_capability_ids, (pack_id,))
        self.assertEqual(audit.records[-1].authorization_decision, "allow")

        denied = handle_request(
            {**request, "id": 33},
            capability_policy=CapabilityAuthorizationPolicy({"layer:knowledge"}),
            audit_log=audit,
        )
        self.assertEqual(denied["error"]["code"], -32003)
        self.assertNotIn("result", denied)
        self.assertEqual(audit.records[-1].target_capability_ids, (pack_id,))
        self.assertEqual(audit.records[-1].authorization_decision, "deny")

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
        self.assertEqual(payload["total_capabilities"], 174)
        self.assertEqual(payload["total_dependencies"], 56)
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

    def test_run_tool_executes_the_approved_read_only_tool(self):
        audit_log = AuditLog()
        response = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 40,
                "method": "tools/call",
                "params": {
                    "name": "run_tool",
                    "arguments": {
                        "tool_id": "tool:skill-lint",
                        "skill": "cloud-posture-hardening",
                    },
                },
            },
            audit_log=audit_log,
        )
        result = response["result"]
        self.assertFalse(result["isError"])
        payload = json.loads(result["content"][0]["text"])
        self.assertEqual(payload["tool_id"], "tool:skill-lint")
        self.assertEqual(payload["exit_code"], 0)
        self.assertFalse(payload["timed_out"])
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(
            audit_log.records[0].target_capability_ids,
            ("tool:skill-lint",),
        )

    def test_run_tool_uses_the_request_capability_policy(self):
        audit_log = AuditLog()
        with patch.dict(
            "os.environ", {"SECMIND_ALLOWED_CAPABILITIES": "skill:web-sqli"}
        ):
            response = handle_request(
                {
                    "jsonrpc": "2.0",
                    "id": 44,
                    "method": "tools/call",
                    "params": {
                        "name": "run_tool",
                        "arguments": {
                            "tool_id": "tool:skill-lint",
                            "skill": "cloud-posture-hardening",
                        },
                    },
                },
                audit_log=audit_log,
                capability_policy=CapabilityAuthorizationPolicy({"tool:skill-lint"}),
            )
        result = response["result"]
        self.assertFalse(result["isError"])
        payload = json.loads(result["content"][0]["text"])
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(
            audit_log.records[0].target_capability_ids,
            ("tool:skill-lint",),
        )

    def test_capability_authorization_can_deny_one_skill(self):
        audit_log = AuditLog()
        response = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 41,
                "method": "tools/call",
                "params": {"name": "get_skill", "arguments": {"name": "web-xss"}},
            },
            audit_log=audit_log,
            capability_policy=CapabilityAuthorizationPolicy({"skill:web-sqli"}),
        )
        self.assertEqual(response["error"]["code"], -32003)
        self.assertIn("capability is not in the allow-list", response["error"]["message"])
        record = audit_log.records[0].to_dict()
        self.assertEqual(record["authorization_decision"], "deny")
        self.assertEqual(record["result_status"], "denied")
        self.assertEqual(record["target_capability_ids"], ["skill:web-xss"])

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
        self.assertEqual(record["schema_version"], 2)
        self.assertEqual(record["request_id"], "audit-1")
        self.assertEqual(record["caller_id"], "local-agent")
        self.assertEqual(record["capability_id"], "mcp:secmind-capability-registry")
        self.assertEqual(record["capability_version"], SERVER_VERSION)
        self.assertEqual(record["tool_name"], "search_skills")
        self.assertEqual(record["authorization_decision"], "allow")
        self.assertEqual(record["result_status"], "ok")
        self.assertEqual(record["input_arguments"], {"query": "hardening", "limit": 10})
        self.assertEqual(record["target_capability_ids"], ["layer:skill"])
        self.assertEqual(len(record["output_hash"]), 64)
        self.assertEqual(len(record["previous_record_hash"]), 64)
        self.assertEqual(len(record["record_hash"]), 64)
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

    def test_missing_required_argument_is_a_validation_error(self):
        audit_log = AuditLog()
        response = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 42,
                "method": "tools/call",
                "params": {"name": "get_skill", "arguments": {}},
            },
            audit_log=audit_log,
        )
        self.assertEqual(response["error"]["code"], -32602)
        self.assertIn("missing required argument: name", response["error"]["message"])
        record = audit_log.records[0].to_dict()
        self.assertEqual(record["result_status"], "error")
        self.assertEqual(record["authorization_decision"], "allow")
        self.assertEqual(record["target_capability_ids"], [])

    def test_empty_mcp_tool_allow_list_is_rejected(self):
        audit_log = AuditLog()
        with patch.dict("os.environ", {"SECMIND_MCP_ALLOWED_TOOLS": ","}):
            response = handle_request(
                {
                    "jsonrpc": "2.0",
                    "id": 43,
                    "method": "tools/call",
                    "params": {
                        "name": "get_skill",
                        "arguments": {"name": "web-sqli"},
                    },
                },
                audit_log=audit_log,
            )
        self.assertEqual(response["error"]["code"], -32003)
        self.assertIn("must not be empty", response["error"]["message"])
        self.assertEqual(audit_log.records[0].result_status, "error")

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
