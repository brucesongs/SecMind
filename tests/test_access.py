import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from secmind import __version__, baselines
from secmind.assets import ROOT
from secmind.capability_authorization import CapabilityAuthorizationPolicy
from secmind.capability_registry import get_capability
from secmind.defense_reviews import PROFILES
from secmind.mcp_security import AuditLog, PermissionPolicy
from secmind.mcp_server import handle_request, serve
from secmind.skill_content import DOCUMENTS, MAX_BYTES, load_document
from secmind.tools_contract import get_tool_manifest
from tests.test_defense_reviews import call

QUOTA = {"unit": "tokens", "window_seconds": 60, "limit": 100}
FIELDS = {"permitted": ["event", "time"], "required": ["event"], "observed": ["event"]}


class DocumentTests(unittest.TestCase):
    def test_release_and_read_only_resources(self):
        self.assertEqual(__version__, (ROOT / "VERSION").read_text().strip())
        self.assertEqual(len(PROFILES), 9)
        log = AuditLog()
        for name in PROFILES:
            for resource, file in DOCUMENTS.items():
                with self.subTest(skill=name, resource=resource):
                    data = (ROOT / "skills" / name / file).read_bytes()
                    response = call(
                        "load_skill",
                        {"name": name, "resource": resource},
                        "skill:" + name,
                        log,
                    )
                    doc = response["result"]["structuredContent"]
                    self.assertEqual(doc["content"].encode(), data)
                    self.assertEqual(doc["sha256"], hashlib.sha256(data).hexdigest())
                    self.assertEqual(
                        log.records[-1].input_arguments,
                        {"name": name, "resource": resource},
                    )
        self.assertTrue(log.verify().valid)

    def test_ineligible_or_invalid_documents_do_not_return_content(self):
        name = PROFILES[0]
        log = AuditLog()
        for request in [
            {"name": "chronicle"},
            {"name": "unlisted"},
            {"name": name, "resource": "not_a_document"},
            {"name": name, "file": "any"},
            {"name": name, "resource": []},
        ]:
            response = call("load_skill", request, "skill:" + name, log)
            self.assertEqual(response["error"]["code"], -32602)
            self.assertNotIn("result", response)
        for allowed, outer in [(False, True), (True, False)]:
            result = call(
                "load_skill", {"name": name}, "skill:" + name, log, allowed, outer
            )
            self.assertEqual(result["error"]["code"], -32003)
            self.assertEqual(log.records[-1].authorization_decision, "deny")
        self.assertTrue(log.verify().valid)

    def test_invalid_size_missing_and_linked_documents(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch("secmind.skill_content.ROOT", Path(folder).resolve()),
        ):
            name = PROFILES[0]
            dest = Path(folder) / "skills" / name / "SKILL.md"
            dest.parent.mkdir(parents=True)
            with self.assertRaises(ValueError):
                load_document(name)
            dest.write_bytes(b"a" * (MAX_BYTES + 1))
            with self.assertRaises(ValueError):
                load_document(name)
            alias = dest.parent / "test-cases.md"
            alias.symlink_to(dest)
            with self.assertRaises(ValueError):
                load_document(name, "cases")

    def test_discovery_checks_both_grants_before_limit(self):
        name = "software-supply-chain-governance"
        for tools, expected in [
            ({"search_skills", "load_skill"}, [name]),
            ({"search_skills"}, []),
        ]:
            response = handle_request(
                {
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": "search_skills",
                        "arguments": {
                            "track": "blue",
                            "limit": 1,
                            "loadable_only": True,
                        },
                    },
                },
                permission_policy=PermissionPolicy(tools),
                capability_policy=CapabilityAuthorizationPolicy(
                    {"layer:skill", "skill:" + name}
                ),
                audit_log=AuditLog(),
            )
            result = response["result"]
            rows = result["structuredContent"]["items"]
            self.assertEqual(json.loads(result["content"][0]["text"]), rows)
            self.assertEqual([r["name"] for r in rows], expected)

    def test_quota_discovery_in_both_languages(self):
        log = AuditLog()
        for query in ("配额", "quota"):
            result = call("search_skills", {"query": query}, "layer:skill", log)
            names = {x["name"] for x in result["result"]["structuredContent"]["items"]}
            self.assertIn("ai-asset-protection", names)

    def test_inventory_requires_knowledge_layer(self):
        log = AuditLog()
        self.assertEqual(
            call("knowledge_inventory", {}, "layer:knowledge", log)["result"][
                "structuredContent"
            ]["total"],
            9,
        )
        self.assertEqual(
            call("knowledge_inventory", {}, "knowledge:pod-admission", log)["error"][
                "code"
            ],
            -32003,
        )

    def test_discovery_and_content_are_separate(self):
        log = AuditLog()
        name = PROFILES[0]
        self.assertEqual(
            call("load_skill", {"name": name}, "layer:skill", log)["error"]["code"],
            -32003,
        )
        self.assertEqual(
            call(
                "get_knowledge",
                {"id": "knowledge:mcp-read-scope"},
                "skill:" + name,
                log,
            )["error"]["code"],
            -32003,
        )
        self.assertNotIn(
            "content",
            call("get_skill", {"name": name}, "skill:" + name, log)["result"][
                "structuredContent"
            ],
        )
        self.assertTrue(log.verify().valid)

    def test_three_imported_contracts_do_not_open_documents(self):
        for name in ("article-writing", "chronicle", "knowledge-ops"):
            contract = get_capability(name)["contract"]
            self.assertTrue(contract["contract_compliant"])
            self.assertEqual(contract["authorization"], "operator-approval")
            self.assertNotIn(name, PROFILES)
            with self.assertRaises(ValueError):
                load_document(name)

    def test_stdio_notification_has_no_reply(self):
        reader = io.StringIO(
            "\n".join(
                json.dumps(q)
                for q in [
                    {"jsonrpc": "2.0", "method": "initialize", "id": 1},
                    {"jsonrpc": "2.0", "method": "notifications/initialized"},
                    {"jsonrpc": "2.0", "method": "ping", "id": 2},
                ]
            )
        )
        writer = io.StringIO()
        serve(reader, writer)
        self.assertEqual(
            [json.loads(row)["id"] for row in writer.getvalue().splitlines()], [1, 2]
        )


class ComparisonTests(unittest.TestCase):
    def test_quota_boundaries(self):
        def check(**kw):
            return baselines.compare(
                "check_inference_quota",
                {"approved": QUOTA, "configured": {**QUOTA, **kw}},
            )

        self.assertEqual(check(limit=0)["difference"], -100)
        self.assertEqual(check(limit=100)["status"], "within_limit")
        self.assertEqual(check(limit=101)["status"], "over_limit")
        self.assertEqual(check(window_seconds=3600)["status"], "incomparable")
        self.assertIsNone(check(unit="requests")["difference"])
        for value in (True, -1, 1.5, 10**12 + 1):
            with self.assertRaises(ValueError):
                check(limit=value)

    def test_export_boundaries(self):
        def check(**kw):
            return baselines.compare("check_export_fields", {**FIELDS, **kw})

        self.assertEqual(check()["status"], "match")
        self.assertEqual(
            check(observed=["new"]),
            {"unexpected": ["new"], "missing": ["event"], "status": "mismatch"},
        )
        self.assertEqual(
            check(required=[], observed=[])["status"], "insufficient_evidence"
        )
        for bad in (["a", "a"], ["raw value"], [1], ["a"] * 129, {"event": "value"}):
            with self.assertRaises(ValueError):
                check(observed=bad)
        with self.assertRaises(ValueError):
            check(required=["other"])

    def test_cli_mcp_parity_and_denials(self):
        for op, target in baselines.OPERATIONS.items():
            manifest = get_tool_manifest(target)
            log = AuditLog()
            self.assertEqual(manifest.argument_contract, baselines.INPUTS[op])
            self.assertEqual(manifest.output_schema, baselines.OUTPUTS[op])
            good = (
                {"approved": QUOTA, "configured": QUOTA}
                if op == "check_inference_quota"
                else FIELDS
            )
            mismatch = (
                {**good, "configured": dict(QUOTA, limit=200)}
                if op == "check_inference_quota"
                else {**FIELDS, "observed": []}
            )
            for args, code in (
                (good, 0),
                (mismatch, 1),
                ({**good, "private": "not_logged"}, 2),
            ):
                proc = subprocess.run(
                    [sys.executable, "-m", "secmind.baselines", op],
                    text=True,
                    input=json.dumps(args),
                    capture_output=True,
                    timeout=5,
                    check=False,
                )
                self.assertEqual(proc.returncode, code)
                reply = call(op, args, target, log)
                if code == 2:
                    self.assertEqual(reply["error"]["code"], -32602)
                else:
                    self.assertEqual(
                        reply["result"]["structuredContent"], json.loads(proc.stdout)
                    )
            for inner, outer in ((False, True), (True, False)):
                self.assertEqual(
                    call(op, good, target, log, inner, outer)["error"]["code"], -32003
                )
            for event in log.records:
                self.assertEqual(event.target_capability_ids, (target,))
                self.assertEqual(event.input_arguments, {})
                self.assertNotIn("not_logged", str(event))
            self.assertTrue(log.verify().valid)
