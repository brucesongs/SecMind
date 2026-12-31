# SecMind MCP Audit and Permission Model

> Status: implemented for the capability registry MCP | Date: 2026-12-29

## 1. Scope

This document describes the permission and audit model for the first SecMind MCP server:

```bash
PYTHONPATH=src python3 -m secmind.mcp_server
```

The registry is read-only. It does not write to target systems or execute external security tools. Its `run_tool` operation can execute one approved local read-only operation: `tool:skill-lint`.

## 2. Permission Model

The MCP capability uses an explicit read-only tool allow-list:

- `capability_inventory`
- `list_skills`
- `get_skill`
- `search_skills`
- `dependency_check`
- `knowledge_inventory`
- `list_knowledge`
- `get_knowledge`
- `search_knowledge`
- `run_tool`
- `review_controls`
- `load_skill`
- `check_inference_quota`
- `check_export_fields`
- `check_mcp_permissions`
- `knowledge_freshness`

All tools are enabled by default. An operator can restrict the exposed subset with:

```bash
SECMIND_MCP_ALLOWED_TOOLS=get_skill,list_skills
```

Unknown tool names in this variable are rejected. If a tool call is outside the allow-list, the server returns a JSON-RPC error with code `-32003`.

## 3. Capability-Level Authorization

The tool allow-list is the outer boundary. A second policy authorizes the concrete capability selected by the request:

| Operation | Target capability |
|---|---|
| `load_skill` | exact `skill:<name>` in the published defensive subset |
| `check_inference_quota` | `tool:inference-quota` |
| `check_export_fields` | `tool:export-fields` |
| `review_controls` | exact `skill:<name>` for a supported review |
| `check_mcp_permissions` | `tool:mcp-permission-check` |
| `knowledge_freshness` | requested Knowledge ID |
| `get_skill` | `skill:<name>` |
| `list_skills`, `search_skills` | `layer:skill` |
| `get_knowledge` | the requested `knowledge:<id>` |
| `knowledge_inventory`, `list_knowledge`, `search_knowledge` | `layer:knowledge` |
| `run_tool` | the requested `tool:<id>` |
| `capability_inventory`, `dependency_check` | `mcp:secmind-capability-registry` |

The default policy allows all capabilities. Operators can restrict exact IDs or glob patterns:

```bash
SECMIND_ALLOWED_CAPABILITIES=skill:web-sqli,tool:skill-lint
SECMIND_ALLOWED_CAPABILITIES=skill:*
```

A request must pass both the MCP tool allow-list and the capability policy. Denials return JSON-RPC error `-32003` and are audited.

For the [review operations](DEFENSE-REVIEWS.md) the audit log retains the target ID and output digest, not submitted observations or policy snapshots. A successful operation can return a negative review decision. Keep sanitized reports and request IDs under the operator’s evidence policy. Retrieval of the referenced knowledge requires its own authorization.

`load_skill` logs only the validated logical name and resource, not the document. The two new comparison operations omit submitted snapshots. `loadable_only` restricts discovery to the caller’s approved profiles and requires both discovery and load access. An ordinary layer search still reveals catalog metadata. Restrict layer discovery separately when necessary. See [access guide](ACCESS-020.md).

## 4. Caller Identity

The default caller identity is `local-agent`. It can be overridden for agent integration:

```bash
SECMIND_CALLER_ID=agent-42
```

This field does not authenticate the caller by itself. It records the identity supplied by the execution environment. Strong caller authentication remains a later MCP contract milestone.

## 5. Audit Record

Every `tools/call` request produces one audit record. Successful calls, not-found results, validation errors, permission denials, and unknown tools are all audited.

Each schema-v2 record contains:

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
| `target_capability_ids` | Concrete capabilities selected by the request |
| `started_at` / `ended_at` | UTC timestamps |
| `result_status` | `ok`, `not_found`, `error`, or `denied` |
| `output_hash` | SHA-256 hash of canonical JSON output |
| `error` | Error or refusal reason |
| `previous_record_hash` | Hash of the preceding record, or the genesis value |
| `record_hash` | SHA-256 hash of this record excluding its own hash |

## 6. Tamper-Evident Persistence

The audit log is retained in memory. JSONL persistence is enabled with:

```bash
SECMIND_AUDIT_PATH=/path/to/secmind-mcp-audit.jsonl
```

Records form a forward SHA-256 hash chain. Before extending a persisted log, the server verifies the existing chain and refuses to append if a previous-record link or record hash does not match.

This detects accidental or unauthorized modification of the JSONL content. It does not provide a digital signature, does not identify who made the modification, and does not prevent an operator with full file access from replacing the entire file. Keyed signing and external append-only storage remain later milestones.

## 7. Controlled Tool Execution

`run_tool` accepts only `tool:skill-lint` and currently requires a skill argument. The runner:

1. Loads manifests only from `tools/manifests`.
2. Rejects deprecated, side-effecting, and non-read-only tools.
3. Rejects retry policies other than `no-retry`.
4. Validates the argument contract.
5. Runs from the repository root with the manifest timeout.
6. Returns exit code, stdout, stderr, timeout flag, duration, output hash, and status.

The wrapper is not an OS-level sandbox. It is suitable for the current repository-local linter, not for arbitrary external security tools.

## 8. Validation and Error Handling

The MCP server validates:

- Required arguments
- Argument types
- Enumerated values
- String minimum length
- Integer minimum and maximum
- Unknown argument rejection

Invalid requests return a JSON-RPC error and remain auditable.

## 9. Limitations

1. The audit identity is environment-supplied, not cryptographically authenticated.
2. The hash chain detects modification but is not a digital signature.
3. The Tool runner does not provide an OS-level sandbox.
4. No remote network transport is provided; only stdio is implemented.
5. Audit retention, rotation, and external verification tooling are not yet defined.

## 10. Validation

```bash
PYTHONPATH=src python3 -m unittest tests.test_secmind_mcp_server tests.test_secmind_capability_authorization tests.test_secmind_audit_chain
PYTHONPATH=src python3 validation/validate-contracts.py
ruff check src/secmind tests/test_secmind_mcp_server.py
```

## 0.2.0 access additions

`load_skill` targets `skill:<name>` and records only the approved name and resource. `knowledge_inventory` uses `layer:knowledge`. `check_inference_quota` targets `tool:inference-quota`; `check_export_fields` targets `tool:export-fields`. Their input snapshots are omitted from the audit. The output digest covers the original logical payload, not the transport envelope. See [access and compatibility](ACCESS-020.md).
