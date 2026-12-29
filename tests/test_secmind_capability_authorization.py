import unittest

from secmind.capability_authorization import (
    CapabilityAuthorizationPolicy,
    target_capabilities_for_tool,
)


class CapabilityAuthorizationTests(unittest.TestCase):
    def test_default_policy_allows_read_only_capabilities(self):
        policy = CapabilityAuthorizationPolicy()
        decision = policy.authorize(
            ("skill:web-sqli", "tool:skill-lint", "knowledge:capability-contract")
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(
            decision.target_capability_ids,
            ("skill:web-sqli", "tool:skill-lint", "knowledge:capability-contract"),
        )

    def test_exact_and_pattern_authorization(self):
        exact = CapabilityAuthorizationPolicy({"skill:web-sqli"})
        self.assertTrue(exact.allows("skill:web-sqli"))
        self.assertFalse(exact.allows("skill:web-xss"))

        pattern = CapabilityAuthorizationPolicy({"skill:*"})
        self.assertTrue(pattern.allows("skill:web-xss"))
        self.assertFalse(pattern.allows("tool:skill-lint"))

    def test_get_skill_maps_to_exact_capability_id(self):
        targets = target_capabilities_for_tool(
            "get_skill", {"name": "cloud-posture-hardening"}
        )
        self.assertEqual(targets, ("skill:cloud-posture-hardening",))

    def test_get_knowledge_maps_to_exact_capability_id(self):
        targets = target_capabilities_for_tool(
            "get_knowledge", {"id": "knowledge:capability-contract"}
        )
        self.assertEqual(targets, ("knowledge:capability-contract",))

    def test_run_tool_maps_to_exact_tool_id(self):
        targets = target_capabilities_for_tool(
            "run_tool", {"tool_id": "tool:skill-lint"}
        )
        self.assertEqual(targets, ("tool:skill-lint",))

    def test_denied_decision_lists_target_capabilities(self):
        policy = CapabilityAuthorizationPolicy({"skill:web-sqli"})
        decision = policy.authorize_tool_call(
            "get_skill", {"name": "web-xss"}
        )
        self.assertFalse(decision.allowed)
        self.assertIn("not in the allow-list", decision.reason)
        self.assertEqual(decision.target_capability_ids, ("skill:web-xss",))

    def test_empty_pattern_set_is_rejected(self):
        with self.assertRaises(ValueError):
            CapabilityAuthorizationPolicy(set())


if __name__ == "__main__":
    unittest.main()
