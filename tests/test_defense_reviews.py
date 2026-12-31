import json
import re
import tempfile
import unittest
from pathlib import Path

from secmind.capability_authorization import CapabilityAuthorizationPolicy
from secmind.capability_registry import get_capability
from secmind.defense_reviews import PROFILES, SKILLS, review_controls
from secmind.knowledge_contract import get_knowledge
from secmind.mcp_security import AuditLog, PermissionPolicy, verify_audit_chain
from secmind.mcp_server import handle_request


def call(op, args, target, log, allowed=True, outer=True):
    return handle_request(
        {
            "jsonrpc": "2.0",
            "method": "tools/call",
            "id": len(log.records) + 1,
            "params": {"name": op, "arguments": args},
        },
        permission_policy=PermissionPolicy({op} if outer else set()),
        capability_policy=CapabilityAuthorizationPolicy(
            {target if allowed else "layer:skill"}
        ),
        audit_log=log,
    )


class DefenseReviewTests(unittest.TestCase):
    def test_sources_and_evidence_match_each_skill(self):
        for slug in PROFILES:
            with self.subTest(skill=slug):
                folder = SKILLS / slug
                profile = json.loads((folder / "review.json").read_text())
                content = (folder / "SKILL.md").read_text()
                cap = get_capability(slug)
                self.assertEqual(cap["track"], "blue")
                self.assertEqual(cap["contract"]["authorization"], "read-only")
                self.assertTrue(cap["contract"]["contract_compliant"])
                pack = get_knowledge(cap["contract"]["dependencies"][0])
                cited = {c["path_or_url"] for c in pack["source_citations"]}
                self.assertTrue(cited.intersection(profile["sources"]))
                for value in (*profile["sources"], *profile["checks"].values()):
                    self.assertIn(value, content)
                self.assertTrue((folder / "guides" / "handoff.md").is_file())

    def test_each_control_is_required_and_failure_dominates_unknown(self):
        for name in PROFILES:
            checks = review_controls(name, {})["criteria"]
            for key in checks:
                with self.subTest(skill=name, check=key):
                    values = dict.fromkeys(checks, "pass")
                    del values[key]
                    partial = review_controls(name, values)
                    self.assertEqual(partial["status"], "insufficient_evidence")
                    self.assertEqual(partial["missing"], [key])
                    conflict = review_controls(name, {key: "fail"})
                    self.assertEqual(conflict["status"], "fail")
                    self.assertEqual(conflict["failed"], [key])
                    self.assertTrue(conflict["missing"])
                    with self.assertRaises(TypeError):
                        review_controls(name, {key: True})

    def test_domain_signals_map_only_to_their_own_criterion(self):
        for name in PROFILES:
            review = review_controls(name, {})
            self.assertEqual(len(review["signals"]), 1)
            key, mapping = next(iter(review["signals"].items()))
            other = next(k for k in review["criteria"] if k != key)
            base = dict.fromkeys(review["criteria"], "pass")
            self.assertEqual(set(mapping.values()), {"pass", "fail", "unknown"})
            for code, label in mapping.items():
                with self.subTest(name=name, code=code):
                    expected = "insufficient_evidence" if label == "unknown" else label
                    self.assertEqual(
                        review_controls(name, {**base, key: code})["status"], expected
                    )
                    with self.assertRaises(ValueError):
                        review_controls(name, {other: code})

    def test_one_review_grant_cannot_authorize_another_or_its_knowledge(self):
        for i, name in enumerate(PROFILES):
            target = "skill:" + name
            other = PROFILES[i - 1]
            log = AuditLog()
            dependency = get_capability(name)["contract"]["dependencies"][0]
            for operation, args in [
                ("review_controls", {"name": other, "observations": {}}),
                ("get_knowledge", {"id": dependency}),
            ]:
                result = call(operation, args, target, log)
                self.assertEqual(result["error"]["code"], -32003)
                self.assertEqual(log.records[-1].authorization_decision, "deny")
            self.assertTrue(log.verify().valid)

    def test_documented_inputs_audited_through_mcp(self):
        for slug in PROFILES:
            with self.subTest(skill=slug), tempfile.TemporaryDirectory() as td:
                path = Path(td) / "events.jsonl"
                log = AuditLog(path=path)
                target = "skill:" + slug
                raw = (SKILLS / slug / "payloads.md").read_text()
                cases = re.findall(
                    r"```json\n(.*?)\n```\n\nExpected: `([a-z_]+)`", raw, re.DOTALL
                )
                self.assertEqual(len(cases), 7)
                for data, expected in cases:
                    args = json.loads(data)
                    self.assertEqual(args["name"], slug)
                    out = call("review_controls", args, target, log)
                    self.assertEqual(log.records[-1].target_capability_ids, (target,))
                    if expected == "invalid":
                        self.assertEqual(out["error"]["code"], -32602)
                        continue
                    result = out["result"]["structuredContent"]
                    self.assertEqual(result["status"], expected)
                    self.assertEqual(
                        result, json.loads(out["result"]["content"][0]["text"])
                    )
                    self.assertEqual(result["id"], target)
                args = json.loads(cases[0][0])
                for outer in (False, True):
                    out = call(
                        "review_controls",
                        args,
                        target,
                        log,
                        allowed=not outer,
                        outer=outer,
                    )
                    self.assertEqual(out["error"]["code"], -32003)
                    self.assertEqual(log.records[-1].authorization_decision, "deny")
                for line in path.read_text().splitlines():
                    self.assertEqual(
                        json.loads(line)["input_arguments"], {"name": slug}
                    )
                verified = verify_audit_chain(path)
                self.assertTrue(verified.valid)
                self.assertEqual(verified.record_count, 9)
