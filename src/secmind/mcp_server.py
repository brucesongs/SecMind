"""Minimal MCP server exposing the SecMind capability registry.

The server uses the Model Context Protocol's stdio transport and JSON-RPC 2.0.
The registry uses the standard library. The optional skill lint operation needs PyYAML.
"""

from __future__ import annotations

import json
import os
import re
import sys
import uuid
from collections.abc import Mapping
from typing import Any

from . import __version__, baselines
from .capability_authorization import (
    CapabilityAuthorizationPolicy,
    target_capabilities_for_tool,
)
from .capability_registry import (
    TRACKS,
    capability_inventory,
    get_capability,
    search_capabilities,
)
from .defense_reviews import PROFILES, review_controls
from .dependency_resolution import dependency_report
from .knowledge_contract import (
    KnowledgeContract,
    get_knowledge,
    knowledge_inventory,
    load_knowledge_facts,
    search_knowledge,
    source_freshness,
)
from .mcp_security import (
    AuditLog,
    PermissionPolicy,
    build_audit_record,
    utc_now,
)
from .permission_check import INPUT_SCHEMA, OUTPUT_SCHEMA, check_permissions
from .skill_content import DOCUMENTS, available, load_document
from .tool_runner import ToolRunner

PROTOCOL_VERSION = "2025-11-25"
SERVER_NAME = "secmind-capability-registry"
SERVER_VERSION = __version__
CAPABILITY_ID = "mcp:secmind-capability-registry"
DEFAULT_CALLER_ID = "local-agent"


_READ_ONLY = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}
_LIST_OUTPUT = baselines.schema(
    {"items": {"type": "array", "items": {"type": "object"}}}
)
_TOOLS: list[dict[str, Any]] = [
    {
        "name": "load_skill",
        "description": "Load one reviewed blue skill document as data. No instructions are executed. Use search_skills with loadable_only to discover names.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "enum": list(PROFILES)},
                "resource": {
                    "type": "string",
                    "enum": list(DOCUMENTS),
                    "default": "instructions",
                },
            },
            "required": ["name"],
            "additionalProperties": False,
        },
        "outputSchema": baselines.schema(
            {
                **{
                    k: {"type": "string"}
                    for k in ("id", "version", "content", "resource", "sha256")
                },
                "resources": {"type": "array", "items": {"type": "string"}},
            }
        ),
        "annotations": _READ_ONLY,
    },
    *[
        {
            "name": op,
            "description": desc,
            "inputSchema": baselines.INPUTS[op],
            "outputSchema": baselines.OUTPUTS[op],
            "annotations": _READ_ONLY,
        }
        for op, desc in (
            (
                "check_inference_quota",
                "Compare explicit limits for the same deployment. Different units or windows are incomparable.",
            ),
            (
                "check_export_fields",
                "Compare sanitized field names only. No event values or raw logs.",
            ),
        )
    ],
    {
        "name": "check_mcp_permissions",
        "description": "Compare sanitized exact approved and configured allow-lists; no live execution.",
        "inputSchema": INPUT_SCHEMA,
        "outputSchema": OUTPUT_SCHEMA,
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "knowledge_freshness",
        "description": "Report per-source review deadlines as of the server UTC date. Does not contact the publisher.",
        "inputSchema": {
            "type": "object",
            "properties": {"id": {"type": "string", "minLength": 1}},
            "required": ["id"],
            "additionalProperties": False,
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "as_of_utc": {"type": "string"},
                "owner": {"type": "string"},
                "next_review_on": {"type": ["string", "null"]},
                "needs_review": {"type": "boolean"},
                "sources": {"type": "array", "items": {"type": "object"}},
            },
            "required": [
                "id",
                "as_of_utc",
                "owner",
                "next_review_on",
                "needs_review",
                "sources",
            ],
            "additionalProperties": False,
        },
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "review_controls",
        "description": "Assess supplied labels or per-check signal codes for a blue review. Send empty observations for criteria. No live action.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "enum": list(PROFILES)},
                "observations": {
                    "type": "object",
                    "additionalProperties": {"type": "string", "maxLength": 64},
                },
            },
            "required": ["name", "observations"],
            "additionalProperties": False,
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "status": {"enum": ["pass", "fail", "insufficient_evidence"]},
                "failed": {"type": "array", "items": {"type": "string"}},
                "missing": {"type": "array", "items": {"type": "string"}},
                "criteria": {"type": "object"},
                "signals": {"type": "object"},
                "owner": {"type": "string"},
                "scope": {"type": "string"},
                "next_step": {"type": "string"},
            },
            "required": [
                "id",
                "status",
                "failed",
                "missing",
                "criteria",
                "signals",
                "owner",
                "scope",
                "next_step",
            ],
            "additionalProperties": False,
        },
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "capability_inventory",
        "description": "Return SecMind capability totals by Red/Blue/Purple/Governance track and domain.",
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "total": {"type": "integer", "minimum": 0},
                "by_track": {"type": "object"},
                "by_domain": {"type": "object"},
                "by_status": {"type": "object"},
                "by_risk_level": {"type": "object"},
                "contract_compliant": {"type": "integer", "minimum": 0},
            },
            "required": ["total", "by_track", "by_domain", "contract_compliant"],
            "additionalProperties": False,
        },
        "annotations": {
            "title": "Capability inventory",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "list_skills",
        "description": "List imported security skills, optionally filtered by track and domain.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "track": {"type": "string", "enum": list(TRACKS)},
                "domain": {"type": "string"},
                "loadable_only": {
                    "type": "boolean",
                    "description": "Only approved documents this caller can load.",
                },
                "limit": {"type": "integer", "minimum": 1, "maximum": 500},
            },
            "additionalProperties": False,
        },
        "outputSchema": _LIST_OUTPUT,
        "annotations": {
            "title": "List skills",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "get_skill",
        "description": "Return one SecMind skill capability by exact skill name.",
        "inputSchema": {
            "type": "object",
            "properties": {"name": {"type": "string", "minLength": 1}},
            "required": ["name"],
            "additionalProperties": False,
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "name": {"type": "string"},
                "layer": {"type": "string"},
                "track": {"type": "string"},
                "contract": {"type": "object"},
            },
            "required": ["id", "name", "layer", "track", "contract"],
            "additionalProperties": True,
        },
        "annotations": {
            "title": "Get skill",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "search_skills",
        "description": "Search imported security skills by free text, track, and domain.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "track": {"type": "string", "enum": list(TRACKS)},
                "domain": {"type": "string"},
                "loadable_only": {
                    "type": "boolean",
                    "description": "Only approved documents this caller can load.",
                },
                "limit": {"type": "integer", "minimum": 1, "maximum": 500},
            },
            "additionalProperties": False,
        },
        "outputSchema": _LIST_OUTPUT,
        "annotations": {
            "title": "Search skills",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "dependency_check",
        "description": "Resolve SecMind capability dependencies and return deterministic compatibility findings.",
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "total_capabilities": {"type": "integer", "minimum": 0},
                "total_dependencies": {"type": "integer", "minimum": 0},
                "resolved_order": {"type": "array", "items": {"type": "string"}},
                "issue_count": {"type": "integer", "minimum": 0},
                "by_severity": {"type": "object"},
                "ok": {"type": "boolean"},
                "issues": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "capability_id": {"type": "string"},
                            "dependency": {"type": "string"},
                            "code": {"type": "string"},
                            "severity": {"type": "string"},
                            "message": {"type": "string"},
                        },
                        "required": [
                            "capability_id",
                            "dependency",
                            "code",
                            "severity",
                            "message",
                        ],
                        "additionalProperties": False,
                    },
                },
            },
            "required": [
                "total_capabilities",
                "total_dependencies",
                "resolved_order",
                "issue_count",
                "by_severity",
                "ok",
                "issues",
            ],
            "additionalProperties": False,
        },
        "annotations": {
            "title": "Dependency check",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "knowledge_inventory",
        "description": "Return SecMind Knowledge pack totals by track, status, and confidence.",
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "total": {"type": "integer", "minimum": 0},
                "by_track": {"type": "object"},
                "by_status": {"type": "object"},
                "by_confidence": {"type": "object"},
                "contract_compliant": {"type": "integer", "minimum": 0},
            },
            "required": [
                "total",
                "by_track",
                "by_status",
                "by_confidence",
                "contract_compliant",
            ],
            "additionalProperties": False,
        },
        "annotations": {
            "title": "Knowledge inventory",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "list_knowledge",
        "description": "List SecMind Knowledge packs, optionally filtered by track.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "track": {"type": "string", "enum": list(TRACKS)},
                "limit": {"type": "integer", "minimum": 1, "maximum": 500},
            },
            "additionalProperties": False,
        },
        "outputSchema": _LIST_OUTPUT,
        "annotations": {
            "title": "List knowledge",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "get_knowledge",
        "description": "Return a Knowledge pack, structured facts and source review deadlines by exact ID.",
        "inputSchema": {
            "type": "object",
            "properties": {"id": {"type": "string", "minLength": 1}},
            "required": ["id"],
            "additionalProperties": False,
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "layer": {"type": "string"},
                "facts": {"type": "object"},
                "freshness": {"type": "object"},
            },
            "required": ["id", "layer", "facts", "freshness"],
            "additionalProperties": True,
        },
        "annotations": {
            "title": "Get knowledge",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "search_knowledge",
        "description": "Search SecMind Knowledge packs by free text and track.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "track": {"type": "string", "enum": list(TRACKS)},
                "limit": {"type": "integer", "minimum": 1, "maximum": 500},
            },
            "additionalProperties": False,
        },
        "outputSchema": _LIST_OUTPUT,
        "annotations": {
            "title": "Search knowledge",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    {
        "name": "run_tool",
        "description": "Execute one approved read-only SecMind Tool manifest with a bounded timeout.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tool_id": {"type": "string", "enum": ["tool:skill-lint"]},
                "skill": {"type": "string", "minLength": 1},
                "json": {"type": "boolean"},
            },
            "required": ["tool_id", "skill"],
            "additionalProperties": False,
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "tool_id": {"type": "string"},
                "command": {"type": "array", "items": {"type": "string"}},
                "exit_code": {"type": ["integer", "null"]},
                "stdout": {"type": "string"},
                "stderr": {"type": "string"},
                "timed_out": {"type": "boolean"},
                "duration_ms": {"type": "integer"},
                "output_hash": {"type": "string"},
                "status": {"type": "string"},
            },
            "required": [
                "tool_id",
                "command",
                "exit_code",
                "stdout",
                "stderr",
                "timed_out",
                "duration_ms",
                "output_hash",
                "status",
            ],
            "additionalProperties": False,
        },
        "annotations": {
            "title": "Run approved read-only tool",
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
]

_TOOL_NAMES = frozenset(tool["name"] for tool in _TOOLS)
_AUDIT_LOG = AuditLog()


class MCPError(ValueError):
    """Raised when an MCP request cannot be processed."""

    def __init__(self, message: str, code: int = -32602):
        super().__init__(message)
        self.code = code


class MCPPermissionError(MCPError):
    """Raised when a tool is not allowed by the MCP permission policy."""

    def __init__(self, message: str):
        super().__init__(message, code=-32003)


def get_audit_log() -> AuditLog:
    """Return the default in-process audit log."""

    return _AUDIT_LOG


def _text_content(payload: Any) -> list[dict[str, str]]:
    return [
        {
            "type": "text",
            "text": json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True),
        }
    ]


def _initialize_result() -> dict[str, Any]:
    return {
        "protocolVersion": PROTOCOL_VERSION,
        "capabilities": {"tools": {"listChanged": False}},
        "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
    }


def _caller_id() -> str:
    return (
        os.getenv("SECMIND_CALLER_ID", DEFAULT_CALLER_ID).strip() or DEFAULT_CALLER_ID
    )


def _request_id(jsonrpc_id: Any) -> str:
    if isinstance(jsonrpc_id, (str, int)) and not isinstance(jsonrpc_id, bool):
        return str(jsonrpc_id)
    return uuid.uuid4().hex


def _validate_argument_type(value: Any, schema: Mapping[str, Any], field: str) -> None:
    expected = schema.get("type")
    valid = True
    if expected == "string":
        valid = isinstance(value, str)
    elif expected == "integer":
        valid = isinstance(value, int) and not isinstance(value, bool)
    elif expected == "number":
        valid = isinstance(value, (int, float)) and not isinstance(value, bool)
    elif expected == "boolean":
        valid = isinstance(value, bool)
    elif expected == "object":
        valid = isinstance(value, Mapping)
    elif expected == "array":
        valid = isinstance(value, list)
    if not valid:
        raise MCPError(f"{field} must be of type {expected}")


def _validate_arguments(tool: Mapping[str, Any], arguments: Mapping[str, Any]) -> None:
    schema = tool["inputSchema"]
    properties = schema.get("properties", {})
    required = set(schema.get("required", []))
    if schema.get("additionalProperties", True) is False:
        unknown = set(arguments) - set(properties)
        if unknown:
            raise MCPError(f"unknown arguments: {', '.join(sorted(unknown))}")
    for field in required:
        if field not in arguments:
            raise MCPError(f"missing required argument: {field}")
    for field, value in arguments.items():
        field_schema = properties.get(field)
        if field_schema is None:
            continue
        _validate_argument_type(value, field_schema, field)
        enum_values = field_schema.get("enum")
        if enum_values is not None and value not in enum_values:
            raise MCPError(
                f"{field} must be one of: {', '.join(map(str, enum_values))}"
            )
        if isinstance(value, str):
            minimum_length = field_schema.get("minLength")
            if minimum_length is not None and len(value) < minimum_length:
                raise MCPError(
                    f"{field} must have at least {minimum_length} characters"
                )
        if isinstance(value, int) and not isinstance(value, bool):
            minimum = field_schema.get("minimum")
            maximum = field_schema.get("maximum")
            if minimum is not None and value < minimum:
                raise MCPError(f"{field} must be >= {minimum}")
            if maximum is not None and value > maximum:
                raise MCPError(f"{field} must be <= {maximum}")


def _invoke_tool(
    tool_name: str,
    arguments: Mapping[str, Any],
    capability_policy: CapabilityAuthorizationPolicy | None = None,
) -> tuple[Any, str]:
    if tool_name == "load_skill":
        try:
            return load_document(**arguments), "ok"
        except (OSError, ValueError, RuntimeError) as exc:
            raise MCPError("approved document unavailable") from exc
    if tool_name in baselines.OPERATIONS:
        try:
            return baselines.compare(tool_name, arguments), "ok"
        except ValueError as exc:
            raise MCPError("invalid comparison input") from exc
    if tool_name == "review_controls":
        try:
            return review_controls(arguments["name"], arguments["observations"]), "ok"
        except (OSError, ValueError, TypeError, KeyError) as exc:
            raise MCPError(
                "invalid review observations or unavailable profile"
            ) from exc
    if tool_name == "capability_inventory":
        inventory = capability_inventory()
        payload = {
            "total": inventory["total"],
            "by_track": inventory["by_track"],
            "by_domain": inventory["by_domain"],
            "by_status": inventory["by_status"],
            "by_risk_level": inventory["by_risk_level"],
            "contract_compliant": inventory["contract_compliant"],
        }
        return payload, "ok"

    if tool_name in {"list_skills", "search_skills"}:
        selected = dict(arguments)
        restricted = selected.pop("loadable_only", False)
        if restricted:
            requested = selected.pop("limit", 50)
            selected["limit"] = len(PROFILES)
            policy = (
                capability_policy or CapabilityAuthorizationPolicy.from_environment()
            )
            selected["permitted_names"] = frozenset(
                name for name in PROFILES if policy.allows(f"skill:{name}")
            )
        records = search_capabilities(**selected)
        if restricted:
            records = [item for item in records if available(item)][:requested]
        return records, "ok"

    if tool_name == "get_skill":
        name = str(arguments.get("name", ""))
        capability = get_capability(name)
        if capability is None:
            return {"error": f"skill not found: {name}"}, "not_found"
        return capability, "ok"

    if tool_name == "dependency_check":
        return dependency_report().to_dict(), "ok"

    if tool_name == "knowledge_inventory":
        inventory = knowledge_inventory()
        return {
            "total": inventory["total"],
            "by_track": inventory["by_track"],
            "by_status": inventory["by_status"],
            "by_confidence": inventory["by_confidence"],
            "contract_compliant": inventory["contract_compliant"],
        }, "ok"

    if tool_name == "list_knowledge":
        track = arguments.get("track")
        limit = int(arguments.get("limit", 50))
        return search_knowledge(track=track, limit=limit), "ok"

    if tool_name == "check_mcp_permissions":
        try:
            return check_permissions(**arguments), "ok"
        except ValueError as exc:
            raise MCPError(str(exc)) from exc
    if tool_name in {"get_knowledge", "knowledge_freshness"}:
        knowledge_id = str(arguments.get("id", ""))
        try:
            payload = get_knowledge(knowledge_id)
        except ValueError as exc:
            raise MCPError("knowledge manifest unavailable or invalid") from exc
        if payload is None:
            return {"error": f"knowledge not found: {knowledge_id}"}, "not_found"
        manifest = KnowledgeContract.from_mapping(payload)
        freshness = source_freshness(manifest)
        if tool_name == "knowledge_freshness":
            return freshness, "ok"
        try:
            facts = load_knowledge_facts(manifest)
        except ValueError as exc:
            raise MCPError("knowledge facts unavailable or invalid") from exc
        return {**payload, "facts": facts, "freshness": freshness}, "ok"

    if tool_name == "search_knowledge":
        query = str(arguments.get("query", ""))
        track = arguments.get("track")
        limit = int(arguments.get("limit", 50))
        return search_knowledge(query=query, track=track, limit=limit), "ok"

    if tool_name == "run_tool":
        tool_id = str(arguments.get("tool_id", ""))
        runner_arguments: dict[str, Any] = {
            "skill": str(arguments.get("skill", "")),
        }
        if "json" in arguments:
            runner_arguments["json"] = bool(arguments["json"])
        try:
            result = ToolRunner(authorization_policy=capability_policy).run(
                tool_id, runner_arguments
            )
        except ValueError as exc:
            return {"error": str(exc)}, "error"
        return result.to_dict(), "ok" if result.status == "ok" else "error"

    raise MCPError("unsupported operation")


def _call_tool(
    arguments: Mapping[str, Any] | None,
    *,
    jsonrpc_id: Any = None,
    audit_log: AuditLog | None = None,
    permission_policy: PermissionPolicy | None = None,
    capability_policy: CapabilityAuthorizationPolicy | None = None,
) -> dict[str, Any]:
    args = dict(arguments or {})
    tool_name = str(args.get("name", ""))
    started_at = utc_now()
    request_id = _request_id(jsonrpc_id)
    target_capability_ids: tuple[str, ...] = ()
    try:
        policy = permission_policy or PermissionPolicy.from_environment(_TOOL_NAMES)
    except ValueError as exc:
        error = f"invalid permission policy: {exc}"
        audit_target = audit_log or _AUDIT_LOG
        audit_target.append(
            build_audit_record(
                request_id=request_id,
                jsonrpc_id=jsonrpc_id,
                caller_id=_caller_id(),
                capability_id=CAPABILITY_ID,
                capability_version=SERVER_VERSION,
                tool_name=tool_name,
                input_arguments={},
                authorization_decision="deny",
                authorization_reason="permission policy configuration is invalid",
                started_at=started_at,
                ended_at=utc_now(),
                result_status="error",
                output={"error": error},
                error=error,
            )
        )
        raise MCPError(error, code=-32003) from exc
    decision = policy.authorize(tool_name)

    if not tool_name:
        error = "tools/call requires name"
        audit_target = audit_log or _AUDIT_LOG
        audit_target.append(
            build_audit_record(
                request_id=request_id,
                jsonrpc_id=jsonrpc_id,
                caller_id=_caller_id(),
                capability_id=CAPABILITY_ID,
                capability_version=SERVER_VERSION,
                tool_name=tool_name,
                input_arguments={},
                authorization_decision="deny",
                authorization_reason=decision.reason,
                started_at=started_at,
                ended_at=utc_now(),
                result_status="error",
                output={"error": error},
                error=error,
            )
        )
        raise MCPError(error)

    if tool_name not in _TOOL_NAMES:
        error = f"unknown tool: {tool_name}"
        audit_target = audit_log or _AUDIT_LOG
        audit_target.append(
            build_audit_record(
                request_id=request_id,
                jsonrpc_id=jsonrpc_id,
                caller_id=_caller_id(),
                capability_id=CAPABILITY_ID,
                capability_version=SERVER_VERSION,
                tool_name=tool_name,
                input_arguments={},
                authorization_decision="deny" if not decision.allowed else "allow",
                authorization_reason=decision.reason,
                started_at=started_at,
                ended_at=utc_now(),
                result_status="error",
                output={"error": error},
                error=error,
            )
        )
        raise MCPError(error, code=-32601)

    tool = next(tool for tool in _TOOLS if tool["name"] == tool_name)
    raw_tool_args = args.get("arguments", {})
    if not isinstance(raw_tool_args, dict):
        error = "tools/call arguments must be an object"
        target_capability_ids = target_capabilities_for_tool(tool_name, {})
        audit_target = audit_log or _AUDIT_LOG
        audit_target.append(
            build_audit_record(
                request_id=request_id,
                jsonrpc_id=jsonrpc_id,
                caller_id=_caller_id(),
                capability_id=CAPABILITY_ID,
                capability_version=SERVER_VERSION,
                tool_name=tool_name,
                input_arguments={},
                authorization_decision="allow" if decision.allowed else "deny",
                authorization_reason=decision.reason,
                started_at=started_at,
                ended_at=utc_now(),
                result_status="error",
                output={"error": error},
                error=error,
                target_capability_ids=target_capability_ids,
            )
        )
        raise MCPError(error)
    tool_args = raw_tool_args
    # Preserve attribution without retaining evidence labels or policy contents.
    audit_args = (
        {}
        if tool_name in {"check_mcp_permissions", "knowledge_freshness"}
        else tool_args
    )
    if tool_name in baselines.OPERATIONS:
        audit_args = {}
    if tool_name in {"review_controls", "load_skill"}:
        audit_args = {
            "name": tool_args.get("name") if tool_args.get("name") in PROFILES else None
        }

    resource = tool_args.get("resource", "instructions")
    if (
        tool_name == "load_skill"
        and isinstance(resource, str)
        and resource in DOCUMENTS
    ):
        audit_args["resource"] = resource
    target_capability_ids = target_capabilities_for_tool(
        tool_name,
        audit_args if tool_name in {"review_controls", "load_skill"} else tool_args,
    )
    try:
        if tool_name in baselines.OPERATIONS and set(tool_args) != set(
            tool["inputSchema"]["required"]
        ):
            raise MCPError("invalid comparison arguments")
        if tool_name == "load_skill" and (
            set(tool_args) - {"name", "resource"}
            or tool_args.get("name") not in PROFILES
        ):
            raise MCPError("unsupported skill document")
        if tool_name == "review_controls" and set(tool_args) != {
            "name",
            "observations",
        }:
            raise MCPError("invalid review arguments")
        if tool_name == "knowledge_freshness" and (
            set(tool_args) != {"id"}
            or not isinstance(tool_args["id"], str)
            or not re.fullmatch(r"knowledge:[a-z0-9][a-z0-9._-]{0,95}", tool_args["id"])
        ):
            target_capability_ids = ()
            raise MCPError("expected only a knowledge ID")
        if tool_name == "check_mcp_permissions" and set(tool_args) != {
            "approved",
            "configured",
        }:
            raise MCPError("invalid permission arguments")
        _validate_arguments(tool, tool_args)
        selected_capability_policy = (
            capability_policy or CapabilityAuthorizationPolicy.from_environment()
        )
        capability_decision = selected_capability_policy.authorize_tool_call(
            tool_name, tool_args
        )
    except MCPError as exc:
        error = str(exc)
        audit_target = audit_log or _AUDIT_LOG
        audit_target.append(
            build_audit_record(
                request_id=request_id,
                jsonrpc_id=jsonrpc_id,
                caller_id=_caller_id(),
                capability_id=CAPABILITY_ID,
                capability_version=SERVER_VERSION,
                tool_name=tool_name,
                input_arguments=audit_args,
                authorization_decision="allow" if decision.allowed else "deny",
                authorization_reason=decision.reason,
                started_at=started_at,
                ended_at=utc_now(),
                result_status="error",
                output={"error": error},
                error=error,
                target_capability_ids=target_capability_ids,
            )
        )
        raise
    except ValueError as exc:
        error = f"invalid capability authorization policy: {exc}"
        target_capability_ids = target_capabilities_for_tool(tool_name, tool_args)
        audit_target = audit_log or _AUDIT_LOG
        audit_target.append(
            build_audit_record(
                request_id=request_id,
                jsonrpc_id=jsonrpc_id,
                caller_id=_caller_id(),
                capability_id=CAPABILITY_ID,
                capability_version=SERVER_VERSION,
                tool_name=tool_name,
                input_arguments=audit_args,
                authorization_decision="deny",
                authorization_reason="capability authorization policy configuration is invalid",
                started_at=started_at,
                ended_at=utc_now(),
                result_status="error",
                output={"error": error},
                error=error,
                target_capability_ids=target_capability_ids,
            )
        )
        raise MCPError(error, code=-32003) from exc

    target_capability_ids = capability_decision.target_capability_ids
    authorization_allowed = decision.allowed and capability_decision.allowed
    authorization_reason = (
        decision.reason if not decision.allowed else capability_decision.reason
    )

    try:
        if not decision.allowed:
            raise MCPPermissionError(decision.reason)
        if not capability_decision.allowed:
            raise MCPPermissionError(capability_decision.reason)
        if (
            tool_name in {"list_skills", "search_skills"}
            and tool_args.get("loadable_only")
            and not policy.authorize("load_skill").allowed
        ):
            payload, status = [], "ok"
        else:
            payload, status = _invoke_tool(
                tool_name, tool_args, selected_capability_policy
            )
        is_error = status != "ok"
        result = {
            "content": _text_content(payload),
            "isError": is_error,
        }
        if not is_error:
            result["structuredContent"] = (
                {"items": payload} if isinstance(payload, list) else payload
            )
        error = None if status == "ok" else str(payload.get("error", status))
    except MCPError as exc:
        status = "denied" if isinstance(exc, MCPPermissionError) else "error"
        payload = {"error": str(exc)}
        result = {
            "content": _text_content(payload),
            "isError": True,
        }
        error = str(exc)

    audit_target = audit_log or _AUDIT_LOG
    audit_target.append(
        build_audit_record(
            request_id=request_id,
            jsonrpc_id=jsonrpc_id,
            caller_id=_caller_id(),
            capability_id=CAPABILITY_ID,
            capability_version=SERVER_VERSION,
            tool_name=tool_name,
            input_arguments=audit_args,
            authorization_decision="allow" if authorization_allowed else "deny",
            authorization_reason=authorization_reason,
            started_at=started_at,
            ended_at=utc_now(),
            result_status=status,
            output=payload,
            error=error,
            target_capability_ids=target_capability_ids,
        )
    )

    if isinstance(error, str) and status == "denied":
        raise MCPPermissionError(error)
    if isinstance(error, str) and status == "error":
        raise MCPError(error)
    return result


def handle_request(
    request: Mapping[str, Any],
    *,
    audit_log: AuditLog | None = None,
    permission_policy: PermissionPolicy | None = None,
    capability_policy: CapabilityAuthorizationPolicy | None = None,
) -> dict[str, Any]:
    """Handle one decoded JSON-RPC request and return a response object."""

    request_id = request.get("id")
    method = str(request.get("method", ""))
    params = request.get("params") or {}

    if not method:
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": -32600, "message": "missing method"},
        }

    try:
        if method == "initialize":
            return {"jsonrpc": "2.0", "id": request_id, "result": _initialize_result()}
        if method == "ping":
            return {"jsonrpc": "2.0", "id": request_id, "result": {}}
        if method == "tools/list":
            policy = permission_policy or PermissionPolicy.from_environment(_TOOL_NAMES)
            visible = [t for t in _TOOLS if policy.authorize(t["name"]).allowed]
            return {"jsonrpc": "2.0", "id": request_id, "result": {"tools": visible}}
        if method == "tools/call":
            if not isinstance(params, Mapping):
                raise MCPError("tools/call params must be an object")
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": _call_tool(
                    params,
                    jsonrpc_id=request_id,
                    audit_log=audit_log,
                    permission_policy=permission_policy,
                    capability_policy=capability_policy,
                ),
            }
        raise MCPError(f"unknown method: {method}", code=-32601)
    except MCPError as exc:
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": exc.code, "message": str(exc)},
        }
    except (TypeError, ValueError) as exc:
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {"code": -32000, "message": str(exc)},
        }


def serve(stream_in: Any = None, stream_out: Any = None) -> None:
    """Run the stdio JSON-RPC loop."""

    reader = stream_in if stream_in is not None else sys.stdin
    writer = stream_out if stream_out is not None else sys.stdout
    audit_log = AuditLog.from_environment()
    for line in reader:
        if not line.strip():
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            request = {"id": None, "method": ""}
            response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": "invalid JSON"},
            }
        else:
            if not isinstance(request, dict):
                response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32600, "message": "expected a JSON-RPC object"},
                }
            elif "id" not in request and isinstance(request.get("method"), str):
                continue
            else:
                response = handle_request(request, audit_log=audit_log)
        writer.write(
            json.dumps(response, ensure_ascii=False, separators=(",", ":")) + "\n"
        )
        writer.flush()


def main() -> None:
    serve()


if __name__ == "__main__":
    main()
