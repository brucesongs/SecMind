"""Minimal MCP server exposing the SecMind capability registry.

The server uses the Model Context Protocol's stdio transport and JSON-RPC 2.0.
It intentionally has no third-party dependency so the capability foundation can
boot in a constrained agent runtime.
"""

from __future__ import annotations

import json
import sys
from typing import Any, Mapping

from .capability_registry import (
    TRACKS,
    capability_inventory,
    get_capability,
    search_capabilities,
)


PROTOCOL_VERSION = "2026-01-28"
SERVER_NAME = "secmind-capability-registry"
SERVER_VERSION = "0.1.0a1"


_TOOLS: list[dict[str, Any]] = [
    {
        "name": "capability_inventory",
        "description": "Return SecMind capability totals by Red/Blue/Purple/Governance track and domain.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "list_skills",
        "description": "List imported security skills, optionally filtered by track and domain.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "track": {
                    "type": "string",
                    "enum": list(TRACKS),
                },
                "domain": {"type": "string"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 500},
            },
            "additionalProperties": False,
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
                "limit": {"type": "integer", "minimum": 1, "maximum": 500},
            },
            "additionalProperties": False,
        },
    },
]


class MCPError(ValueError):
    """Raised when an MCP request cannot be processed."""

    def __init__(self, message: str, code: int = -32602):
        super().__init__(message)
        self.code = code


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


def _call_tool(arguments: Mapping[str, Any] | None) -> dict[str, Any]:
    args = dict(arguments or {})
    tool_name = str(args.get("name", ""))
    if not tool_name:
        raise MCPError("tools/call requires name")
    if tool_name not in {tool["name"] for tool in _TOOLS}:
        raise MCPError(f"unknown tool: {tool_name}", code=-32601)

    tool_args = args.get("arguments") or {}
    if not isinstance(tool_args, dict):
        raise MCPError("tools/call arguments must be an object")

    if tool_name == "capability_inventory":
        inventory = capability_inventory()
        return {
            "content": _text_content(
                {
                    "total": inventory["total"],
                    "by_track": inventory["by_track"],
                    "by_domain": inventory["by_domain"],
                }
            ),
            "isError": False,
        }

    if tool_name == "list_skills":
        track = tool_args.get("track")
        domain = tool_args.get("domain")
        limit = int(tool_args.get("limit", 50))
        records = search_capabilities(track=track, domain=domain, limit=limit)
        return {"content": _text_content(records), "isError": False}

    if tool_name == "get_skill":
        name = str(tool_args.get("name", ""))
        capability = get_capability(name)
        if capability is None:
            return {
                "content": _text_content({"error": f"skill not found: {name}"}),
                "isError": True,
            }
        return {"content": _text_content(capability), "isError": False}

    # search_skills
    query = str(tool_args.get("query", ""))
    track = tool_args.get("track")
    domain = tool_args.get("domain")
    limit = int(tool_args.get("limit", 50))
    records = search_capabilities(
        query=query, track=track, domain=domain, limit=limit
    )
    return {"content": _text_content(records), "isError": False}


def handle_request(request: Mapping[str, Any]) -> dict[str, Any]:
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
            return {"jsonrpc": "2.0", "id": request_id, "result": {"tools": _TOOLS}}
        if method == "tools/call":
            if not isinstance(params, Mapping):
                raise MCPError("tools/call params must be an object")
            return {
                "jsonrpc": "2.0",
                "id": request_id,
                "result": _call_tool(params),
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
            response = handle_request(request)
        writer.write(json.dumps(response, ensure_ascii=False, separators=(",", ":")) + "\n")
        writer.flush()


def main() -> None:
    serve()


if __name__ == "__main__":
    main()
