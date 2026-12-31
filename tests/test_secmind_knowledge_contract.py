import json
import tempfile
import unittest
from pathlib import Path

from secmind.knowledge_contract import (
    KnowledgeContract,
    KnowledgeContractError,
    get_knowledge,
    knowledge_inventory,
    load_knowledge_facts,
    load_knowledge_manifests,
    search_knowledge,
)

SEED_MANIFEST = (
    Path(__file__).resolve().parents[1]
    / "knowledge"
    / "manifests"
    / "capability-contract.json"
)


class KnowledgeContractTests(unittest.TestCase):
    def test_seed_pack_satisfies_the_knowledge_layer_contract(self):
        manifests = load_knowledge_manifests()
        manifest = next(m for m in manifests if m.id == "knowledge:capability-contract")
        self.assertEqual(manifest.id, "knowledge:capability-contract")
        self.assertEqual(manifest.layer, "knowledge")
        self.assertEqual(manifest.track, "governance")
        self.assertEqual(manifest.status, "review")
        self.assertEqual(manifest.authorization, "read-only")
        self.assertTrue(manifest.contract_compliant)
        self.assertEqual(manifest.confidence, "high")
        self.assertTrue(manifest.source_citations)
        self.assertTrue(manifest.applicability)
        self.assertTrue(manifest.counterexamples)
        facts = load_knowledge_facts(manifest)
        self.assertIsInstance(facts, dict)
        self.assertTrue(facts)
        self.assertIn("layers", facts)

    def test_inventory_and_exact_lookup(self):
        inventory = knowledge_inventory()
        self.assertEqual(inventory["total"], 8)
        self.assertEqual(inventory["by_track"]["governance"], 1)
        self.assertEqual(inventory["contract_compliant"], 8)
        record = get_knowledge("knowledge:capability-contract")
        self.assertIsNotNone(record)
        assert record is not None
        self.assertEqual(record["layer"], "knowledge")
        self.assertIsNone(get_knowledge("knowledge:not-present"))

    def test_search_knowledge_matches_applicability(self):
        records = search_knowledge(query="capability metadata", limit=10)
        self.assertIn(
            "knowledge:capability-contract", {record["id"] for record in records}
        )

    def test_read_scope_facts_are_traceable_to_reviewed_sources(self):
        pack = next(m for m in load_knowledge_manifests() if m.id == "knowledge:mcp-read-scope")
        self.assertEqual(pack.track, "blue")
        self.assertEqual(pack.authorization, "read-only")
        self.assertEqual(pack.status, "review")
        sources = {citation.path_or_url for citation in pack.source_citations}
        self.assertEqual(len(sources), 2)
        self.assertTrue(all(url.startswith("https://") for url in sources))
        facts = load_knowledge_facts(pack)
        self.assertEqual({fact["source"] for fact in facts.values()}, sources)
        for fact in facts.values():
            self.assertTrue(fact["applicability"])
            self.assertTrue(fact["review_question"])
        self.assertIs(facts["annotation_semantics"]["value"]["default"], False)
        examples = facts["caller_scope"]["secmind_review_examples"]
        self.assertEqual(
            {case["expected"] for case in examples}, {"allow", "deny", "insufficient_evidence"}
        )

    def test_layer_must_be_knowledge(self):
        raw = json.loads(SEED_MANIFEST.read_text(encoding="utf-8"))
        raw["id"] = "knowledge:layer-test"
        raw["layer"] = "skill"
        with self.assertRaisesRegex(KnowledgeContractError, "layer must be knowledge"):
            KnowledgeContract.from_mapping(raw)

    def test_absolute_source_path_is_rejected(self):
        raw = json.loads(SEED_MANIFEST.read_text(encoding="utf-8"))
        raw["id"] = "knowledge:absolute-path-test"
        raw["source_citations"][0]["path_or_url"] = "/Users/example/source.md"
        with self.assertRaisesRegex(
            KnowledgeContractError, "absolute local path"
        ):
            KnowledgeContract.from_mapping(raw)

    def test_counterexamples_are_required(self):
        raw = json.loads(SEED_MANIFEST.read_text(encoding="utf-8"))
        raw["id"] = "knowledge:counterexample-test"
        raw["counterexamples"] = []
        with self.assertRaisesRegex(
            KnowledgeContractError, "counterexamples must be a non-empty list"
        ):
            KnowledgeContract.from_mapping(raw)

    def test_file_url_source_is_rejected(self):
        raw = json.loads(SEED_MANIFEST.read_text(encoding="utf-8"))
        raw["id"] = "knowledge:file-url-test"
        raw["source_citations"][0]["path_or_url"] = "file:///docs/source.md"
        with self.assertRaisesRegex(
            KnowledgeContractError, "absolute local path"
        ):
            KnowledgeContract.from_mapping(raw)

    def test_non_http_url_scheme_is_rejected(self):
        raw = json.loads(SEED_MANIFEST.read_text(encoding="utf-8"))
        raw["id"] = "knowledge:ftp-url-test"
        raw["source_citations"][0]["path_or_url"] = "ftp://example.com/source.md"
        with self.assertRaisesRegex(
            KnowledgeContractError, r"HTTP\(S\) URL or relative repository path"
        ):
            KnowledgeContract.from_mapping(raw)

    def test_traversal_source_path_is_rejected(self):
        raw = json.loads(SEED_MANIFEST.read_text(encoding="utf-8"))
        raw["id"] = "knowledge:traversal-test"
        raw["source_citations"][0]["path_or_url"] = "../docs/source.md"
        with self.assertRaisesRegex(
            KnowledgeContractError, "traverse outside the repository"
        ):
            KnowledgeContract.from_mapping(raw)

    def test_missing_facts_file_is_rejected(self):
        raw = json.loads(SEED_MANIFEST.read_text(encoding="utf-8"))
        raw["id"] = "knowledge:missing-facts-test"
        raw["facts_file"] = "knowledge/packs/not-present/facts.json"
        manifest = KnowledgeContract.from_mapping(raw)
        with (
            tempfile.TemporaryDirectory() as directory,
            self.assertRaises(KnowledgeContractError),
        ):
            load_knowledge_facts(manifest, root=directory)


if __name__ == "__main__":
    unittest.main()
