import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from secmind.mcp_security import (
    GENESIS_RECORD_HASH,
    AuditChainError,
    AuditLog,
    build_audit_record,
    verify_audit_chain,
)


def record(request_id: str, target: str):
    return build_audit_record(
        request_id=request_id,
        jsonrpc_id=request_id,
        caller_id="local-agent",
        capability_id="mcp:secmind-capability-registry",
        capability_version="0.1.0a3",
        tool_name="get_skill",
        input_arguments={"name": target.removeprefix("skill:")},
        authorization_decision="allow",
        authorization_reason="all target capabilities are in the allow-list",
        started_at="2026-12-29T00:00:00.000+00:00",
        ended_at="2026-12-29T00:00:01.000+00:00",
        result_status="ok",
        output={"ok": True},
        error=None,
        target_capability_ids=(target,),
    )


class AuditChainTests(unittest.TestCase):
    def test_jsonl_records_form_a_forward_hash_chain(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audit.jsonl"
            audit_log = AuditLog(path=path)
            audit_log.append(record("1", "skill:web-sqli"))
            audit_log.append(record("2", "skill:web-xss"))

            verification = verify_audit_chain(path)
            self.assertTrue(verification.valid)
            self.assertEqual(verification.record_count, 2)
            self.assertNotEqual(verification.last_record_hash, GENESIS_RECORD_HASH)

            first, second = audit_log.records
            self.assertEqual(first.previous_record_hash, GENESIS_RECORD_HASH)
            self.assertEqual(second.previous_record_hash, first.record_hash)
            self.assertEqual(second.target_capability_ids, ("skill:web-xss",))

    def test_tampered_jsonl_record_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audit.jsonl"
            audit_log = AuditLog(path=path)
            audit_log.append(record("1", "skill:web-sqli"))
            lines = path.read_text(encoding="utf-8").splitlines()
            payload = json.loads(lines[0])
            payload["result_status"] = "tampered"
            lines[0] = json.dumps(payload, sort_keys=True, separators=(",", ":"))
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")

            verification = verify_audit_chain(path)
            self.assertFalse(verification.valid)
            self.assertIn("record hash mismatch", verification.error)

            with self.assertRaises(AuditChainError):
                audit_log.append(record("2", "skill:web-xss"))

    def test_in_memory_chain_is_verified(self):
        audit_log = AuditLog()
        audit_log.append(record("1", "skill:web-sqli"))
        audit_log.append(record("2", "skill:web-xss"))
        verification = audit_log.verify()
        self.assertTrue(verification.valid)
        self.assertEqual(verification.record_count, 2)
        self.assertNotEqual(
            audit_log.records[0].record_hash, audit_log.records[1].record_hash
        )

    def test_failed_persistence_does_not_advance_in_memory_chain(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audit.jsonl"
            audit_log = AuditLog(path=path)
            audit_log.append(record("1", "skill:web-sqli"))
            original_open = Path.open

            def fail_append(target, mode="r", *args, **kwargs):
                if target == path and mode == "a":
                    raise PermissionError("simulated read-only audit destination")
                return original_open(target, mode, *args, **kwargs)

            with patch.object(Path, "open", fail_append):
                with self.assertRaisesRegex(
                    AuditChainError, "could not persist audit record"
                ):
                    audit_log.append(record("2", "skill:web-xss"))

            self.assertEqual(len(audit_log.records), 1)
            verification = audit_log.verify()
            self.assertTrue(verification.valid)
            self.assertEqual(verification.record_count, 1)

            audit_log.append(record("2", "skill:web-xss"))
            retry_verification = audit_log.verify()
            self.assertTrue(retry_verification.valid)
            self.assertEqual(retry_verification.record_count, 2)
            self.assertEqual(
                audit_log.records[1].previous_record_hash,
                audit_log.records[0].record_hash,
            )


if __name__ == "__main__":
    unittest.main()
