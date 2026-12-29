# SecMind MCP Audit and Permission Model

> Status: implemented for the capability registry MCP | Date: 2026-12-29

## 1. Scope

This document describes the permission and audit model for the first SecMind MCP server:

```bash
PYTHONPATH=src python3 -m secmind.mcp_server
```

The server is read-only. It does not execute security tools and does not write to target systems.

## 2. Permission Model

The MCP capability uses an explicit read-only allow-list:

- `capability_inventory`
- `list_skills`
- `get_skill`
- `search_skills`
- `dependency_check`

All tools are enabled by default. An operator can restrict the exposed subset with:

```bash
SECMIND_MCP_ALLOWED_TOOLS=get_skill,list_skills
```

Unknown tool names in this variable are rejected. If a tool call is outside the allow-list, the server returns a JSON-RPC error with code `-32003`.

## 3. Caller Identity

The default caller identity is `local-agent`. It can be overridden for agent integration:

```bash
SECMIND_CALLER_ID=agent-42
```

This field does not authenticate the caller by itself. It records the identity supplied by the execution environment. Strong caller authentication remains a later MCP contract milestone.

## 4. Audit Record

Every `tools/call` request produces one audit record. Successful calls, not-found results, validation errors, permission denials, and unknown tools are all audited.

Each record contains:

| Field | Purpose |
|---|---|
| `schema_version` | Audit record schema version |
| `request_id` | Stable request identifier |
| `jsonrpc_id` | JSON-RPC request identifier, when present |
| `caller_id` | Caller identity supplied by the environment |
| `capability_id` | MCP capability identifier |
| `capability_version` | MCP server version |
| `tool_name` | Requested tool |
| `input_arguments` | Validated or rejected tool arguments |
| `authorization_decision` | `allow` or `deny` |
| `authorization_reason` | Why the decision was made |
| `started_at` / `ended_at` | UTC timestamps |
| `result_status` | `ok`, `not_found`, `error`, or `denied` |
| `output_hash` | SHA-256 hash of canonical JSON output |
| `error` | Error or refusal reason |

The audit log is retained in memory. Optional JSONL persistence is enabled with:

```bash
SECMIND_AUDIT_PATH=/path/to/secmind-mcp-audit.jsonl
```

## 5. Validation and Error Handling

The MCP server validates:

- Required arguments
- Argument types
- Enumerated values
- String minimum length
- Integer minimum and maximum
- Unknown argument rejection

Invalid requests return a JSON-RPC error and remain auditable.

## 6. Limitations

1. The current audit identity is environment-supplied, not cryptographically authenticated.
2. Audit persistence is optional and is not tamper-evident by itself.
3. The current server exposes only read-only registry and dependency-analysis tools.
4. Permission is a tool allow-list, not a per-capability authorization policy.
5. No remote network transport is provided; only stdio is implemented.

## 7. Validation

```bash
PYTHONPATH=src python3 -m unittest tests.test_secmind_mcp_server
PYTHONPATH=src python3 validation/validate-contracts.py
ruff check src/secmind tests/test_secmind_mcp_server.py
```
