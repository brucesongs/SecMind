import json
import unittest
from pathlib import Path

from secmind.tools_contract import (
    ToolContract,
    ToolContractError,
    load_tool_manifests,
)


SEED_MANIFEST = Path(__file__).resolve().parents[1] / "tools" / "manifests" / "skill-lint.json"


class ToolsContractTests(unittest.TestCase):
    def test_seed_manifest_satisfies_the_tools_layer_contract(self):
        manifests = load_tool_manifests()
        self.assertEqual(len(manifests), 2)
        manifest = next(m for m in manifests if m.id == "tool:skill-lint")
        self.assertEqual(manifest.id, "tool:skill-lint")
        self.assertEqual(manifest.layer, "tool")
        self.assertEqual(manifest.track, "governance")
        self.assertEqual(manifest.status, "review")
        self.assertEqual(manifest.authorization, "read-only")
        self.assertTrue(manifest.contract_compliant)
        self.assertFalse(manifest.side_effects)
        self.assertEqual(manifest.retry_policy, "no-retry")
        self.assertGreater(manifest.timeout_seconds, 0)
        self.assertEqual(manifest.compatibility["secmind"], ">=0.1.0a3")
        self.assertIn("runtime", manifest.compatibility)
        self.assertFalse(manifest.environment_variables[0].secret)

    def test_side_effecting_tool_requires_rollback_and_cleanup(self):
        raw = json.loads(SEED_MANIFEST.read_text(encoding="utf-8"))
        raw["id"] = "tool:side-effect-test"
        raw["execution"]["side_effects"] = True
        with self.assertRaisesRegex(ToolContractError, "rollback and cleanup"):
            ToolContract.from_mapping(raw)

    def test_argument_contract_must_reject_unknown_properties(self):
        raw = json.loads(SEED_MANIFEST.read_text(encoding="utf-8"))
        raw["id"] = "tool:open-arguments-test"
        raw["executable"]["argument_contract"]["additionalProperties"] = True
        with self.assertRaisesRegex(ToolContractError, "unknown properties"):
            ToolContract.from_mapping(raw)

    def test_secret_environment_variable_cannot_have_example_value(self):
        raw = json.loads(SEED_MANIFEST.read_text(encoding="utf-8"))
        raw["id"] = "tool:secret-example-test"
        raw["environment"]["variables"][0]["secret"] = True
        with self.assertRaisesRegex(ToolContractError, "example value"):
            ToolContract.from_mapping(raw)

    def test_layer_must_be_tool(self):
        raw = json.loads(SEED_MANIFEST.read_text(encoding="utf-8"))
        raw["id"] = "tool:layer-test"
        raw["layer"] = "mcp"
        with self.assertRaisesRegex(ToolContractError, "layer must be tool"):
            ToolContract.from_mapping(raw)

    def test_compatibility_must_declare_secmind_and_runtime(self):
        raw = json.loads(SEED_MANIFEST.read_text(encoding="utf-8"))
        raw["id"] = "tool:compatibility-test"
        del raw["compatibility"]["runtime"]
        with self.assertRaisesRegex(ToolContractError, "runtime"):
            ToolContract.from_mapping(raw)


if __name__ == "__main__":
    unittest.main()
