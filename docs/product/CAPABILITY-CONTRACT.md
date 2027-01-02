# SecMind Capability Contract

> Status: active, first implementation complete | Date: 2026-12-29

## 1. Purpose

This contract defines the minimum metadata and validation requirements for every SecMind capability.

A capability is any reusable asset that a security agent can load, invoke, or reference. SecMind currently recognizes four layers:

- **SKILL**
- **MCP**
- **Tools**
- **Knowledge**

## 2. Common Metadata

Every capability must provide:

| Field | Required | Description |
|---|---|---|
| `id` | yes | Stable identifier, e.g. `skill:web-sqli` |
| `name` | yes | Human-readable capability name |
| `layer` | yes | `skill`, `mcp`, `tool`, or `knowledge` |
| `track` | yes | `red`, `blue`, `purple`, or `governance` |
| `version` | yes | Semantic or PEP 440-style version |
| `compatibility` | yes | Runtime or SecMind version constraint |
| `status` | yes | `draft`, `review`, `stable`, or `deprecated` |
| `risk_level` | yes | `low`, `medium`, `high`, or `critical` |
| `authorization` | yes | `read-only`, `scope-bound`, or `operator-approval` |
| `description` | yes | What the capability does and does not do |
| `limitations` | yes | Known failure modes and unsupported scenarios |
| `owner` | yes | Maintainer or responsible role |
| `last_reviewed` | yes | ISO-8601 date |
| `validation` | yes | Test suite, evidence contract, and expected result |
| `dependencies` | yes | Required tools, MCP servers, knowledge packs, or skills |
| `contract_compliant` | yes | Whether the capability satisfies the current contract |

## 3. Layer Contracts

### 3.1 SKILL

A SKILL must include:

1. Objective
2. Preconditions
3. Procedure
4. Decision points
5. Evidence requirements
6. Failure modes
7. Limitations
8. At least five structured test cases

### 3.2 MCP

An MCP capability must include:

1. Tool name and description
2. JSON input schema
3. JSON output schema
4. Permission model
5. Audit hook
6. Timeout and retry policy
7. Side-effect declaration
8. Rollback or cleanup behavior
9. At least one integration test

The first capability registry MCP implements items 1–5 and is read-only. Timeout, retry, and cleanup are not yet needed because the local registry operation is synchronous and has no side effects.

### 3.3 Tool

A tool capability must include:

1. Executable name and version
2. Argument contract
3. Environment requirements
4. Risk classification
5. Scope restriction
6. Output format and success condition
7. Failure behavior
8. Safety boundary
9. Timeout, retry, and side-effect declaration
10. Rollback or cleanup behavior
11. Version compatibility

First implementation: `src/secmind/tools_contract.py` and `tools/manifests/skill-lint.json`. See [TOOLS-LAYER-CONTRACT.md](TOOLS-LAYER-CONTRACT.md).

### 3.4 Knowledge

A knowledge capability must include:

1. Source citations
2. Structured facts
3. Confidence level
4. Freshness date
5. Applicability boundaries
6. Counterexamples or known exceptions
7. Link to related skills and tools

## 4. Validation Requirements

Every capability must define:

- A deterministic test
- A validation command
- Expected output
- Failure condition
- Evidence artifact
- Review cadence

A capability without validation is not publishable.

## 5. Audit Requirements

Every executable capability must record:

1. Caller identity
2. Request ID
3. Capability ID and version
4. Input arguments
5. Authorization decision
6. Start and end time
7. Result status
8. Output hash
9. Error or refusal reason
10. Concrete target capability IDs
11. Previous record hash and current record hash for persisted audit chains

The first MCP implementation records these fields for every `tools/call`.

## 6. Composability Rules

Capabilities may compose only when:

1. Authorization scopes overlap
2. Risk levels are compatible
3. Output schema of one matches input schema of the next
4. Side effects are declared
5. Failure paths are defined

## 7. Current Implementation

Implemented:

- Module: `src/secmind/capability_contract.py`
- Registry: `src/secmind/capability_registry.py`
- MCP server: `src/secmind/mcp_server.py`
- Permission and audit: `src/secmind/mcp_security.py`
- Tools:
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
- Knowledge: `src/secmind/knowledge_contract.py`
- Capability authorization: `src/secmind/capability_authorization.py`
- Read-only Tool runner: `src/secmind/tool_runner.py`

Current state:

- 162 SKILL records are represented.
- 31 skills have explicit contract-complete metadata.
- 131 imported skills are marked as draft and contract-incomplete.
- 4 Tool manifests are represented. Only skill lint is allowed through the subprocess runner; policy comparison runs in memory.
- 9 Knowledge packs cover internal rules and eight scoped defensive topics.
- The capability graph has 176 records and 57 dependency edges, with 0 errors and 78 review warnings.
- The MCP is read-only, deterministic, protected by tool and capability authorization, audited with a hash chain, and exposes dependency checks.

See [CAPABILITY-CONTRACT-IMPLEMENTATION.md](CAPABILITY-CONTRACT-IMPLEMENTATION.md) and [MCP-AUDIT-AND-PERMISSIONS.md](MCP-AUDIT-AND-PERMISSIONS.md).

## 8. Next Contract Milestones

1. Expand the external Knowledge coverage and recheck citations on source changes.
2. Continue contract review for high-value imported skills.
3. Extend the read-only Tool wrapper beyond the repository linter.
4. Add operator-facing audit-chain verification and retention policy.
5. Extend dependency resolution to runtime installability and artifact provenance.
