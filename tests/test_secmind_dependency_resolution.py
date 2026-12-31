import unittest

from secmind.dependency_resolution import (
    DependencyResolutionError,
    dependency_report,
    resolve_dependency_order,
    version_satisfies,
)


def skill(name: str, dependencies: list[str], compatibility: object = "") -> dict:
    return {
        "name": name,
        "description": f"Synthetic skill {name}",
        "version": "0.2.0.2",
        "compatibility": compatibility,
        "domain": "assessment-workflow",
        "category": "general",
        "last_reviewed": "2026-12-29",
        "secmind_contract": {
            "layer": "skill",
            "track": "blue",
            "status": "review",
            "risk_level": "medium",
            "authorization": "read-only",
            "owner": "SecMind Capability Team",
            "limitations": ["Synthetic test skill."],
            "validation": ["unittest"],
            "dependencies": dependencies,
            "contract_compliant": True,
        },
    }


class VersionCompatibilityTests(unittest.TestCase):
    def test_supports_alpha_and_runtime_ranges(self):
        self.assertTrue(version_satisfies("0.1.0a2", ">=0.1.0a2,<0.2"))
        self.assertTrue(version_satisfies("3.11.0", ">=3.11,<4"))
        self.assertFalse(version_satisfies("0.1.0a2", ">=0.1.30"))
        self.assertFalse(version_satisfies("3.10.0", ">=3.11,<4"))

    def test_rejects_unsupported_requirement_syntax(self):
        with self.assertRaises(ValueError):
            version_satisfies("0.1.0a2", "Claude Code")


class DependencyResolutionTests(unittest.TestCase):
    def test_repository_graph_resolves_without_errors(self):
        report = dependency_report()
        self.assertEqual(report.total_capabilities, 164)
        self.assertEqual(report.total_dependencies, 47)
        self.assertTrue(report.ok)
        self.assertIn("skill:cloud-posture-hardening", report.resolved_order)
        self.assertIn("tool:skill-lint", report.resolved_order)
        self.assertIn("knowledge:mcp-read-scope", report.resolved_order)
        self.assertIn("mcp:secmind-capability-registry", report.resolved_order)

    def test_missing_dependency_is_an_error(self):
        index = {"skills": {"missing-dep": skill("missing-dep", ["skill:not-present"])}}
        report = dependency_report(
            index=index,
            tool_manifests=(),
            knowledge_manifests=(),
            secmind_version="0.1.0a2",
            runtime_version="3.11.0",
        )
        self.assertFalse(report.ok)
        self.assertIn("missing_capability", {issue.code for issue in report.errors})

    def test_dependency_cycle_is_an_error(self):
        index = {
            "skills": {
                "cycle-a": skill("cycle-a", ["skill:cycle-b"]),
                "cycle-b": skill("cycle-b", ["skill:cycle-a"]),
            }
        }
        report = dependency_report(
            index=index,
            tool_manifests=(),
            knowledge_manifests=(),
            secmind_version="0.1.0a2",
            runtime_version="3.11.0",
        )
        self.assertFalse(report.ok)
        self.assertIn("dependency_cycle", {issue.code for issue in report.errors})
        with self.assertRaises(DependencyResolutionError):
            resolve_dependency_order(index=index, tool_manifests=())

    def test_contract_complete_compatibility_failure_is_an_error(self):
        index = {
            "skills": {
                "incompatible": skill(
                    "incompatible",
                    [],
                    compatibility=">=0.1.30",
                )
            }
        }
        report = dependency_report(
            index=index,
            tool_manifests=(),
            knowledge_manifests=(),
            secmind_version="0.1.0a2",
            runtime_version="3.11.0",
        )
        self.assertFalse(report.ok)
        self.assertIn("incompatible_version", {issue.code for issue in report.errors})

    def test_imported_compatibility_hint_is_not_treated_as_a_reviewed_error(self):
        index = {
            "skills": {
                "legacy": {
                    **skill("legacy", [], compatibility="Claude Code"),
                    "secmind_contract": None,
                }
            }
        }
        report = dependency_report(
            index=index,
            tool_manifests=(),
            knowledge_manifests=(),
            secmind_version="0.1.0a2",
            runtime_version="3.11.0",
        )
        self.assertTrue(report.ok)
        self.assertIn(
            "unreviewed_compatibility",
            {issue.code for issue in report.warnings},
        )


if __name__ == "__main__":
    unittest.main()
