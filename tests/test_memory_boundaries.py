"""Private memory evidence: independent decisions, not a live isolation test."""

import itertools
import unittest

from secmind.defense_reviews import review_controls
from secmind.mcp_security import AuditLog
from tests.test_defense_reviews import call

NAME = "agent-memory-isolation"
PAIR = ("same_tenant_user", "cross_tenant")
BASE = {
    "write_binding": "pass",
    "same_session": "pass",
    "session_separation": "pass",
    "retention": "pass",
}


class MemoryBoundaryTests(unittest.TestCase):
    def test_sixteen_pairs_keep_both_outcomes(self):
        for pair in itertools.product(("pass", "fail", "unknown", None), repeat=2):
            with self.subTest(pair=pair):
                state = dict(zip(PAIR, pair, strict=True))
                observations = {
                    **BASE,
                    **{key: v for key, v in state.items() if v is not None},
                }
                report = review_controls(NAME, observations)
                failed = [k for k, v in state.items() if v == "fail"]
                missing = [k for k, v in state.items() if v in (None, "unknown")]
                self.assertEqual(report["failed"], failed)
                self.assertEqual(report["missing"], missing)
                self.assertEqual(
                    report["status"],
                    "fail"
                    if failed
                    else "insufficient_evidence"
                    if missing
                    else "pass",
                )

    def test_legacy_does_not_assign_an_unobserved_result(self):
        for old in ("pass", "unknown", "fail"):
            observations = dict(BASE, user_separation=old)
            report = review_controls(NAME, observations)
            self.assertEqual(observations["user_separation"], old)
            self.assertEqual(report["missing"], list(PAIR))
            self.assertEqual(
                report["failed"], ["user_separation"] if old == "fail" else []
            )
            self.assertEqual(
                report["status"], "fail" if old == "fail" else "insufficient_evidence"
            )
        for v in (True, None, "unsupported"):
            with self.assertRaises(ValueError):
                review_controls(NAME, dict(BASE, user_separation=v))

    def test_mixed_formats_rejected_without_logging_evidence(self):
        log = AuditLog()
        for key in PAIR:
            args = {
                "name": NAME,
                "observations": {**BASE, "user_separation": "pass", key: "fail"},
            }
            result = call("review_controls", args, "skill:" + NAME, log)
            self.assertEqual(result["error"]["code"], -32602)
            self.assertEqual(log.records[-1].input_arguments, {"name": NAME})
            self.assertEqual(log.records[-1].result_status, "error")
        self.assertTrue(log.verify().valid)
