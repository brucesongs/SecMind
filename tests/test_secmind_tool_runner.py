import unittest
from types import SimpleNamespace

from secmind.tool_runner import (
    ToolRunner,
    ToolRunnerError,
    _build_command,
    _validate_arguments,
)
from secmind.tools_contract import get_tool_manifest


class ToolRunnerTests(unittest.TestCase):
    def test_skill_lint_wrapper_executes_approved_read_only_tool(self):
        result = ToolRunner().run(
            "tool:skill-lint",
            {"skill": "cloud-posture-hardening"},
        )
        self.assertEqual(result.status, "ok")
        self.assertEqual(result.exit_code, 0)
        self.assertFalse(result.timed_out)
        self.assertIn("SecMind skill-lint report", result.stdout)
        self.assertIn("cloud-posture-hardening", result.command)
        self.assertEqual(len(result.output_hash), 64)

    def test_unknown_tool_is_rejected(self):
        with self.assertRaisesRegex(ToolRunnerError, "unknown tool"):
            ToolRunner().run("tool:not-present")

    def test_unknown_argument_is_rejected(self):
        manifest = get_tool_manifest("tool:skill-lint")
        with self.assertRaisesRegex(ToolRunnerError, "unknown arguments"):
            _validate_arguments(manifest, {"unexpected": True})

    def test_boolean_argument_does_not_take_a_value(self):
        manifest = get_tool_manifest("tool:skill-lint")
        command = _build_command(manifest, {"skill": "web-sqli", "json": True})
        self.assertIn("--skill", command)
        self.assertIn("web-sqli", command)
        self.assertIn("--json", command)
        self.assertNotIn("True", command)

    def test_enumerated_argument_is_validated(self):
        schema = dict(get_tool_manifest("tool:skill-lint").argument_contract)
        schema["properties"] = dict(schema["properties"])
        schema["properties"]["skill"] = {
            **schema["properties"]["skill"],
            "enum": ["cloud-posture-hardening"],
        }
        manifest = SimpleNamespace(argument_contract=schema)
        _validate_arguments(manifest, {"skill": "cloud-posture-hardening"})
        with self.assertRaisesRegex(ToolRunnerError, "skill must be one of"):
            _validate_arguments(manifest, {"skill": "web-sqli"})

    def test_numeric_argument_bounds_are_validated(self):
        schema = {
            "type": "object",
            "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 10}},
            "required": [],
            "additionalProperties": False,
        }
        manifest = SimpleNamespace(argument_contract=schema)
        _validate_arguments(manifest, {"limit": 10})
        with self.assertRaisesRegex(ToolRunnerError, "limit must be >= 1"):
            _validate_arguments(manifest, {"limit": 0})
        with self.assertRaisesRegex(ToolRunnerError, "limit must be <= 10"):
            _validate_arguments(manifest, {"limit": 11})

    def test_argument_type_is_validated(self):
        manifest = get_tool_manifest("tool:skill-lint")
        with self.assertRaisesRegex(ToolRunnerError, "skill must be a string"):
            _validate_arguments(manifest, {"skill": 12})


if __name__ == "__main__":
    unittest.main()
