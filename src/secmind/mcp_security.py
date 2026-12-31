"""Permission, audit, and tamper-evident persistence primitives."""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, TextIO

AUDIT_SCHEMA_VERSION = 2
GENESIS_RECORD_HASH = "0" * 64


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def output_hash(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def _record_hash(record: Mapping[str, Any]) -> str:
    payload = dict(record)
    payload.pop("record_hash", None)
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def _is_hash(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(char in "0123456789abcdef" for char in value)
    )


@dataclass(frozen=True)
class PermissionDecision:
    allowed: bool
    reason: str


class PermissionPolicy:
    """Allow-list policy for read-only MCP tools."""

    def __init__(self, allowed_tools: set[str] | frozenset[str] | None = None):
        self.allowed_tools = frozenset(allowed_tools or ())

    @classmethod
    def from_environment(cls, default_tools: set[str] | frozenset[str]) -> PermissionPolicy:
        raw = os.getenv("SECMIND_MCP_ALLOWED_TOOLS")
        if raw is None:
            return cls(default_tools)
        requested = {item.strip() for item in raw.split(",") if item.strip()}
        if not requested:
            raise ValueError("SECMIND_MCP_ALLOWED_TOOLS must not be empty")
        unknown = requested - set(default_tools)
        if unknown:
            raise ValueError(
                "SECMIND_MCP_ALLOWED_TOOLS contains unknown tools: "
                + ", ".join(sorted(unknown))
            )
        return cls(requested)

    def authorize(self, tool_name: str) -> PermissionDecision:
        if tool_name in self.allowed_tools:
            return PermissionDecision(True, "tool is in the read-only allow-list")
        return PermissionDecision(False, "tool is not in the read-only allow-list")


@dataclass(frozen=True)
class AuditRecord:
    """One auditable and chain-linked MCP tool invocation."""

    request_id: str
    jsonrpc_id: Any
    caller_id: str
    capability_id: str
    capability_version: str
    tool_name: str
    input_arguments: dict[str, Any]
    authorization_decision: str
    authorization_reason: str
    started_at: str
    ended_at: str
    result_status: str
    output_hash: str
    error: str | None
    target_capability_ids: tuple[str, ...] = ()
    previous_record_hash: str = GENESIS_RECORD_HASH
    record_hash: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": AUDIT_SCHEMA_VERSION,
            "request_id": self.request_id,
            "jsonrpc_id": self.jsonrpc_id,
            "caller_id": self.caller_id,
            "capability_id": self.capability_id,
            "capability_version": self.capability_version,
            "tool_name": self.tool_name,
            "input_arguments": self.input_arguments,
            "authorization_decision": self.authorization_decision,
            "authorization_reason": self.authorization_reason,
            "target_capability_ids": list(self.target_capability_ids),
            "started_at": self.started_at,
            "ended_at": self.ended_at,
            "result_status": self.result_status,
            "output_hash": self.output_hash,
            "error": self.error,
            "previous_record_hash": self.previous_record_hash,
            "record_hash": self.record_hash,
        }


@dataclass(frozen=True)
class AuditChainVerification:
    """Result of verifying one persisted audit chain."""

    valid: bool
    record_count: int
    last_record_hash: str
    error: str | None = None


class AuditChainError(ValueError):
    """Raised when an audit chain is invalid or cannot be extended."""


def verify_audit_chain(path: str | Path) -> AuditChainVerification:
    """Verify a JSONL audit file as a forward hash chain."""

    audit_path = Path(path)
    try:
        lines = audit_path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        return AuditChainVerification(
            valid=False,
            record_count=0,
            last_record_hash=GENESIS_RECORD_HASH,
            error=f"could not read audit chain: {exc}",
        )

    previous = GENESIS_RECORD_HASH
    count = 0
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            return AuditChainVerification(
                valid=False,
                record_count=count,
                last_record_hash=previous,
                error=f"invalid JSON at line {line_number}: {exc}",
            )
        if not isinstance(record, dict):
            return AuditChainVerification(
                valid=False,
                record_count=count,
                last_record_hash=previous,
                error=f"line {line_number} is not an audit object",
            )
        recorded_previous = record.get("previous_record_hash")
        recorded_hash = record.get("record_hash")
        if recorded_previous != previous:
            return AuditChainVerification(
                valid=False,
                record_count=count,
                last_record_hash=previous,
                error=(
                    f"broken previous hash at line {line_number}: "
                    f"expected {previous}, found {recorded_previous}"
                ),
            )
        if not _is_hash(recorded_hash):
            return AuditChainVerification(
                valid=False,
                record_count=count,
                last_record_hash=previous,
                error=f"invalid record hash at line {line_number}",
            )
        expected_hash = _record_hash(record)
        if recorded_hash != expected_hash:
            return AuditChainVerification(
                valid=False,
                record_count=count,
                last_record_hash=previous,
                error=(
                    f"record hash mismatch at line {line_number}: "
                    f"expected {expected_hash}, found {recorded_hash}"
                ),
            )
        previous = recorded_hash
        count += 1
    return AuditChainVerification(
        valid=True,
        record_count=count,
        last_record_hash=previous,
        error=None,
    )


class AuditLog:
    """In-memory audit log with tamper-evident JSONL persistence."""

    def __init__(self, sink: TextIO | None = None, path: str | Path | None = None):
        self._records: list[AuditRecord] = []
        self._sink = sink
        self._path = Path(path) if path is not None else None
        if self._path is not None:
            self._path.parent.mkdir(parents=True, exist_ok=True)

    @classmethod
    def from_environment(cls, sink: TextIO | None = None) -> AuditLog:
        path = os.getenv("SECMIND_AUDIT_PATH")
        return cls(sink=sink, path=path)

    def _chain_head(self) -> str:
        if self._path is not None and self._path.exists():
            verification = verify_audit_chain(self._path)
            if not verification.valid:
                raise AuditChainError(verification.error or "audit chain is invalid")
            if self._records and self._records[-1].record_hash != verification.last_record_hash:
                raise AuditChainError("in-memory audit head does not match persisted chain")
            return verification.last_record_hash
        if self._records:
            return self._records[-1].record_hash
        return GENESIS_RECORD_HASH

    def append(self, record: AuditRecord) -> None:
        previous = self._chain_head()
        record_dict = record.to_dict()
        record_dict["previous_record_hash"] = previous
        record_hash = _record_hash(record_dict)
        record_dict["record_hash"] = record_hash
        chained = replace(
            record,
            target_capability_ids=tuple(record_dict["target_capability_ids"]),
            previous_record_hash=previous,
            record_hash=record_hash,
        )
        line = canonical_json(record_dict) + "\n"
        if self._path is not None:
            try:
                with self._path.open("a", encoding="utf-8") as handle:
                    handle.write(line)
                    handle.flush()
            except OSError as exc:
                raise AuditChainError(f"could not persist audit record: {exc}") from exc
        self._records.append(chained)
        if self._sink is not None:
            self._sink.write(line)
            self._sink.flush()

    def verify(self) -> AuditChainVerification:
        """Verify the active persisted chain, or the in-memory chain."""

        if self._path is not None:
            return verify_audit_chain(self._path)
        previous = GENESIS_RECORD_HASH
        for index, record in enumerate(self._records, start=1):
            record_dict = record.to_dict()
            if record_dict["previous_record_hash"] != previous:
                return AuditChainVerification(
                    valid=False,
                    record_count=index - 1,
                    last_record_hash=previous,
                    error=f"broken in-memory chain at record {index}",
                )
            expected_hash = _record_hash(record_dict)
            if record_dict["record_hash"] != expected_hash:
                return AuditChainVerification(
                    valid=False,
                    record_count=index - 1,
                    last_record_hash=previous,
                    error=f"in-memory record hash mismatch at record {index}",
                )
            previous = record_dict["record_hash"]
        return AuditChainVerification(
            valid=True,
            record_count=len(self._records),
            last_record_hash=previous,
            error=None,
        )

    @property
    def records(self) -> tuple[AuditRecord, ...]:
        return tuple(self._records)


def build_audit_record(
    *,
    request_id: str,
    jsonrpc_id: Any,
    caller_id: str,
    capability_id: str,
    capability_version: str,
    tool_name: str,
    input_arguments: Mapping[str, Any],
    authorization_decision: str,
    authorization_reason: str,
    started_at: str,
    ended_at: str,
    result_status: str,
    output: Any,
    error: str | None = None,
    target_capability_ids: Iterable[str] | None = None,
) -> AuditRecord:
    payload = output if error is None else {"error": error}
    return AuditRecord(
        request_id=request_id,
        jsonrpc_id=jsonrpc_id,
        caller_id=caller_id,
        capability_id=capability_id,
        capability_version=capability_version,
        tool_name=tool_name,
        input_arguments=dict(input_arguments),
        authorization_decision=authorization_decision,
        authorization_reason=authorization_reason,
        started_at=started_at,
        ended_at=ended_at,
        result_status=result_status,
        output_hash=output_hash(payload),
        error=error,
        target_capability_ids=tuple(target_capability_ids or ()),
    )
