import json
import unittest

from secmind.mcp_server import PROTOCOL_VERSION, SERVER_NAME, handle_request


class SecMindMCPServerTests(unittest.TestCase):
    def test_initialize_returns_protocol_and_server_info(self):
        response = handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        result = response["result"]
        self.assertEqual(result["protocolVersion"], PROTOCOL_VERSION)
        self.assertEqual(result["serverInfo"]["name"], SERVER_NAME)
        self.assertIn("tools", result["capabilities"])

    def test_tools_list_exposes_four_registry_tools(self):
        response = handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        tools = response["result"]["tools"]
        self.assertEqual(
            {tool["name"] for tool in tools},
            {"capability_inventory", "list_skills", "get_skill", "search_skills"},
        )
        for tool in tools:
            self.assertIn("inputSchema", tool)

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
        self.assertEqual(payload["total"], 148)
        self.assertEqual(set(payload["by_track"]), {"red", "blue", "purple", "governance"})

    def test_get_skill_tool_call(self):
        response = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "get_skill", "arguments": {"name": "mcp-plugin-integrity-audit"}},
            }
        )
        result = response["result"]
        self.assertFalse(result["isError"])
        payload = json.loads(result["content"][0]["text"])
        self.assertEqual(payload["track"], "blue")

    def test_unknown_tool_returns_error(self):
        response = handle_request(
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {"name": "does-not-exist", "arguments": {}},
            }
        )
        self.assertEqual(response["error"]["code"], -32601)

    def test_unknown_method_returns_error(self):
        response = handle_request({"jsonrpc": "2.0", "id": 6, "method": "not-a-method"})
        self.assertEqual(response["error"]["code"], -32601)


if __name__ == "__main__":
    unittest.main()
