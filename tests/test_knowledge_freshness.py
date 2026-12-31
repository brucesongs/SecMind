import json
from dataclasses import replace
from datetime import date
import unittest

from secmind.knowledge_contract import (
    KnowledgeContractError,
    load_knowledge_manifests,
    source_freshness,
    load_knowledge_facts,
)
from secmind.mcp_security import AuditLog
from tests.test_defense_reviews import call


class FreshnessTests(unittest.TestCase):
    def setUp(self):
        self.pack = next(
            m for m in load_knowledge_manifests() if m.id == "knowledge:mcp-read-scope"
        )
        self.source = self.pack.source_citations[0]

    def test_each_source_has_independent_utc_deadline(self):
        a = replace(self.source, reviewed_on="2024-02-28", review_days=1)
        b = replace(
            self.pack.source_citations[1], reviewed_on="2024-02-28", review_days=2
        )
        pack = replace(self.pack, source_citations=(a, b))
        result = source_freshness(pack, today=date(2024, 2, 29))
        self.assertEqual(result["next_review_on"], "2024-02-29")
        self.assertEqual(
            [s["status"] for s in result["sources"]], ["review_due", "within_window"]
        )
        self.assertTrue(result["needs_review"])
        self.assertFalse(
            source_freshness(pack, today=date(2024, 2, 28))["needs_review"]
        )
        self.assertEqual(
            source_freshness(pack, today=date(2024, 2, 27))["sources"][0]["status"],
            "future_review",
        )

    def test_untracked_legacy_and_invalid_schedule(self):
        legacy = replace(self.source, reviewed_on=None, review_days=None)
        result = source_freshness(replace(self.pack, source_citations=(legacy,)))
        self.assertTrue(result["needs_review"])
        self.assertEqual(result["sources"][0]["status"], "untracked")
        self.assertIsNone(result["next_review_on"])
        for value in [0, 366, False, "30", None]:
            with self.assertRaises(KnowledgeContractError):
                replace(self.source, review_days=value)
        for value in ["2024-02-30", "20240229", "9999-12-31", None]:
            with self.assertRaises(KnowledgeContractError):
                replace(self.source, reviewed_on=value)

    def test_external_facts_have_scheduled_citations(self):
        for manifest in load_knowledge_manifests():
            urls = {s.path_or_url for s in manifest.source_citations}
            for s in manifest.source_citations:
                self.assertIsNotNone(s.reviewed_on)
                self.assertIsNotNone(s.review_days)
            for group in load_knowledge_facts(manifest).values():
                self.assertIn(group["source"], urls)

    def test_malformed_id_not_copied_into_audit(self):
        log = AuditLog()
        result = call("knowledge_freshness", {"id": {"private": 3}}, self.pack.id, log)
        self.assertEqual(result["error"]["code"], -32602)
        self.assertNotIn("private", str(log.records[0].to_dict()))
        self.assertEqual(log.records[0].target_capability_ids, ())

    def test_knowledge_read_shows_same_deadlines_and_checks_target(self):
        log = AuditLog()
        op = "knowledge_freshness"
        target = self.pack.id
        args = {"id": target}
        result = call(op, args, target, log)["result"]["structuredContent"]

        full = json.loads(
            call("get_knowledge", args, target, log)["result"]["content"][0]["text"]
        )
        self.assertEqual(result, full["freshness"])
        self.assertNotIn("facts", result)
        self.assertEqual(
            call(op, dict(args, today="2025-01-01"), target, log)["error"]["code"],
            -32602,
        )
        for inner, outer in [(False, True), (True, False)]:
            self.assertEqual(
                call(op, args, target, log, inner, outer)["error"]["code"], -32003
            )
            self.assertEqual(log.records[-1].target_capability_ids, (target,))
        self.assertTrue(log.verify().valid)
