"""Regression tests for the defensive NetworkPolicy evidence contract."""

import unittest

from secmind.defense_reviews import review_controls
from secmind.mcp_security import AuditLog
from tests.test_defense_reviews import call

NAME = "kubernetes-network-isolation"
PACK = "knowledge:network-policy-scope"


class NetworkIsolationTests(unittest.TestCase):
    def setUp(self):
        self.report = dict.fromkeys(review_controls(NAME, {})["criteria"], "pass")
        self.report["excluded_flow"] = "policy_denial"

    def test_no_policy_verdict_from_an_ambiguous_observation(self):
        for signal in ("timeout_only", "manifest_only"):
            with self.subTest(signal=signal):
                result = review_controls(NAME, dict(self.report, excluded_flow=signal))
                self.assertEqual(result["status"], "insufficient_evidence")
                self.assertEqual(result["missing"], ["excluded_flow"])

    def test_two_directions_and_positive_control_required(self):
        for field in (
            "source_egress",
            "destination_ingress",
            "allowed_flow",
            "provider_support",
        ):
            with self.subTest(field=field):
                result = review_controls(
                    NAME, {**self.report, field: "fail", "scope_match": "unknown"}
                )
                self.assertEqual(result["status"], "fail")
                self.assertEqual(result["failed"], [field])
                self.assertEqual(result["missing"], ["scope_match"])

    def test_admission_grant_is_not_network_review_grant(self):
        log = AuditLog()
        args = {"name": NAME, "observations": self.report}
        self.assertEqual(
            call("review_controls", args, "skill:kubernetes-hardening", log)["error"][
                "code"
            ],
            -32003,
        )
        self.assertEqual(
            call("review_controls", args, "skill:" + NAME, log)["result"][
                "structuredContent"
            ]["status"],
            "pass",
        )
        self.assertEqual(
            call("get_knowledge", {"id": PACK}, "skill:" + NAME, log)["error"]["code"],
            -32003,
        )
        facts = call("get_knowledge", {"id": PACK}, PACK, log)["result"][
            "structuredContent"
        ]["facts"]
        self.assertEqual(set(facts), {"directions", "enforcement", "composition"})
        self.assertTrue(log.verify().valid)
