"""Permission and audit primitives for SecMind MCP servers."""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, TextIO


AUDIT_SCHEMA_VERSION = 1


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def output_hash(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


@dataclass(frozen=True)
class PermissionDecision:
    allowed: bool
    reason: str


class PermissionPolicy:
    """Allow-list policy for read-only MCP tools."""

    def __init__(self, allowed_tools: set[str] | frozenset[str] | None = None):
        self.allowed_tools = frozenset(allowed_tools or ())

    @classmethod
    def from_environment(cls, default_tools: set[str] | frozenset[str]) -> "PermissionPolicy":
        raw = os.getenv("SECMIND_MCP_ALLOWED_TOOLS")
        if raw is None:
            return cls(default_tools)
        requested = {item.strip() for item in raw.split(",") if item.strip()}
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
    """One auditable MCP tool invocation."""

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
            "started_at": self.started_at,
            "ended_at": self.ended_at,
            "result_status": self.result_status,
            "output_hash": self.output_hash,
            "error": self.error,
        }


class AuditLog:
    """In-memory audit log with optional JSONL persistence."""

    def __init__(self, sink: TextIO | None = None, path: str | Path | None = None):
        self._records: list[AuditRecord] = []
        self._sink = sink
        self._path = Path(path) if path is not None else None
        if self._path is not None:
            self._path.parent.mkdir(parents=True, exist_ok=True)

    @classmethod
    def from_environment(cls, sink: TextIO | None = None) -> "AuditLog":
        path = os.getenv("SECMIND_AUDIT_PATH")
        return cls(sink=sink, path=path)

    def append(self, record: AuditRecord) -> None:
        self._records.append(record)
        line = canonical_json(record.to_dict()) + "\n"
        if self._sink is not None:
            self._sink.write(line)
            self._sink.flush()
        if self._path is not None:
            with self._path.open("a", encoding="utf-8") as handle:
                handle.write(line)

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
    )
