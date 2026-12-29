import unittest

from secmind.capability_registry import (
    TRACKS,
    build_capabilities,
    capability_inventory,
    classify_skill,
    get_capability,
    search_capabilities,
)


class CapabilityRegistryTests(unittest.TestCase):
    def test_inventory_has_all_imported_skills(self):
        inventory = capability_inventory()
        self.assertEqual(inventory["total"], 148)
        self.assertEqual(sum(inventory["by_track"].values()), 148)
        self.assertEqual(set(inventory["by_track"]), set(TRACKS))

    def test_classification_is_deterministic_and_covers_all_tracks(self):
        capabilities = build_capabilities()
        tracks = {capability.track for capability in capabilities}
        self.assertEqual(tracks, set(TRACKS))
        self.assertEqual(
            classify_skill({"name": "agentic-offensive-framework-detection", "domain": "defense-detection"}),
            "blue",
        )
        self.assertEqual(
            classify_skill({"name": "agentic-identity-trust-abuse", "domain": "ai-security"}),
            "red",
        )

    def test_search_filters_by_track_domain_and_query(self):
        blue = search_capabilities(track="blue", limit=500)
        self.assertTrue(blue)
        self.assertTrue(all(record["track"] == "blue" for record in blue))

        cloud = search_capabilities(domain="cloud-container", limit=500)
        self.assertTrue(cloud)
        self.assertTrue(all(record["domain"] == "cloud-container" for record in cloud))

        memory = search_capabilities(query="memory", limit=10)
        self.assertIn("agent-memory-context-poisoning", {record["name"] for record in memory})

    def test_get_capability_returns_exact_match(self):
        capability = get_capability("mcp-plugin-integrity-audit")
        self.assertIsNotNone(capability)
        assert capability is not None
        self.assertEqual(capability["track"], "blue")
        self.assertEqual(capability["layer"], "skill")
        self.assertIsNone(get_capability("does-not-exist"))


if __name__ == "__main__":
    unittest.main()
