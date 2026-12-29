import unittest

from secmind.capability_contract import (
    CapabilityContract,
    CapabilityContractError,
    legacy_contract,
)
from secmind.capability_registry import (
    TRACKS,
    build_capabilities,
    capability_inventory,
    classify_skill,
    get_capability,
    search_capabilities,
)


P0_BLUE_SKILLS = (
    "api-abuse-detection",
    "cloud-posture-hardening",
    "identity-governance-hardening",
    "network-detection-engineering",
    "web-appsec-hardening",
)

CONTRACT_COMPLETE_BLUE_SKILLS = (
    *P0_BLUE_SKILLS,
    "cloud-security",
    "container-security",
    "mcp-plugin-integrity-audit",
)

CONTRACT_COMPLETE_SKILLS = (
    *CONTRACT_COMPLETE_BLUE_SKILLS,
    "kubernetes-attack",
    "web-sqli",
    "web-xss",
    "web-ssrf",
    "api-security",
    "network-pentest",
    "network-sniffing-mitm",
    "vpn-attack",
    "ad-cs-abuse",
    "identity-provider-attack",
    "pam-privilege-attack",
)


class CapabilityRegistryTests(unittest.TestCase):
    def test_inventory_has_all_imported_and_new_skills(self):
        inventory = capability_inventory()
        self.assertEqual(inventory["total"], 153)
        self.assertEqual(sum(inventory["by_track"].values()), 153)
        self.assertEqual(set(inventory["by_track"]), set(TRACKS))
        self.assertEqual(inventory["by_track"]["blue"], 21)
        self.assertEqual(inventory["contract_compliant"], 19)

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

    def test_p0_blue_skills_have_complete_contracts(self):
        for name in P0_BLUE_SKILLS:
            capability = get_capability(name)
            self.assertIsNotNone(capability)
            assert capability is not None
            self.assertEqual(capability["track"], "blue")
            self.assertEqual(capability["layer"], "skill")
            contract = capability["contract"]
            self.assertEqual(contract["status"], "review")
            self.assertEqual(contract["risk_level"], "medium")
            self.assertEqual(contract["authorization"], "read-only")
            self.assertTrue(contract["contract_compliant"])
            self.assertTrue(contract["limitations"])
            self.assertTrue(contract["validation"])

    def test_legacy_skills_are_marked_contract_incomplete(self):
        capability = get_capability("web-auth-bypass")
        self.assertIsNotNone(capability)
        assert capability is not None
        self.assertEqual(capability["contract"]["status"], "draft")
        self.assertFalse(capability["contract"]["contract_compliant"])
        self.assertIn("full SecMind contract", capability["contract"]["limitations"][0])

    def test_search_filters_by_track_domain_and_query(self):
        blue = search_capabilities(track="blue", limit=500)
        self.assertTrue(blue)
        self.assertTrue(all(record["track"] == "blue" for record in blue))
        self.assertTrue(
            set(CONTRACT_COMPLETE_BLUE_SKILLS).issubset(
                {record["name"] for record in blue}
            )
        )

        cloud = search_capabilities(domain="cloud-container", limit=500)
        self.assertTrue(cloud)
        self.assertTrue(all(record["domain"] == "cloud-container" for record in cloud))

        memory = search_capabilities(query="memory", limit=10)
        self.assertIn("agent-memory-context-poisoning", {record["name"] for record in memory})

    def test_contract_complete_skills_expose_reviewed_dependencies(self):
        for name in CONTRACT_COMPLETE_SKILLS:
            capability = get_capability(name)
            self.assertIsNotNone(capability)
            assert capability is not None
            contract = capability["contract"]
            self.assertTrue(contract["contract_compliant"])
            self.assertTrue(contract["dependencies"])
            self.assertIn("compatibility", capability)
            self.assertTrue(str(capability["compatibility"]).strip())

    def test_get_capability_returns_exact_match(self):
        capability = get_capability("mcp-plugin-integrity-audit")
        self.assertIsNotNone(capability)
        assert capability is not None
        self.assertEqual(capability["track"], "blue")
        self.assertEqual(capability["layer"], "skill")
        self.assertIsNone(get_capability("does-not-exist"))


class CapabilityContractTests(unittest.TestCase):
    def test_contract_from_mapping_validates_required_fields(self):
        contract = CapabilityContract.from_mapping(
            {
                "status": "review",
                "risk_level": "medium",
                "authorization": "read-only",
                "owner": "SecMind Capability Team",
                "limitations": ["Requires representative test data."],
                "validation": ["unittest"],
                "dependencies": ["skill:web-sqli"],
            }
        )
        self.assertTrue(contract.contract_compliant)
        self.assertEqual(contract.dependencies, ("skill:web-sqli",))
        self.assertEqual(
            contract.to_dict(),
            {
                "status": "review",
                "risk_level": "medium",
                "authorization": "read-only",
                "owner": "SecMind Capability Team",
                "limitations": ["Requires representative test data."],
                "validation": ["unittest"],
                "dependencies": ["skill:web-sqli"],
                "contract_compliant": True,
            },
        )

    def test_contract_rejects_invalid_status(self):
        with self.assertRaises(CapabilityContractError):
            CapabilityContract.from_mapping(
                {
                    "status": "unknown",
                    "risk_level": "medium",
                    "authorization": "read-only",
                    "owner": "SecMind Capability Team",
                    "limitations": ["limitation"],
                    "validation": ["test"],
                }
            )

    def test_legacy_contract_is_explicitly_incomplete(self):
        contract = legacy_contract("red")
        self.assertEqual(contract.status, "draft")
        self.assertEqual(contract.risk_level, "high")
        self.assertFalse(contract.contract_compliant)


if __name__ == "__main__":
    unittest.main()
