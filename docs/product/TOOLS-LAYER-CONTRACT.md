# SecMind Tools Layer Contract

> Status: active, first implementation | Date: 2026-12-29

## 1. Layer Boundary

A **Tool** is a locally executable operation with a declared contract. It answers: *what can an agent execute, under which scope, with which failure behavior, and what evidence is produced?*

The layer boundary is:

| Layer | Responsibility |
|---|---|
| Knowledge | Explain facts, references, and applicability boundaries |
| SKILL | Decide when and how to work |
| Tool | Execute one controlled operation |
| MCP | Expose the operation to an agent through schema, permission, and audit |

A tool must not silently become an agent, a framework, or a workbench. It receives explicit arguments, returns a bounded result, and reports failure deterministically.

## 2. Required Manifest Fields

Every tool manifest must provide:

| Field | Required | Description |
|---|---|---|
| `id` | yes | Stable identifier in `tool:<slug>` form |
| `name` | yes | Human-readable operation name |
| `layer` | yes | Must be `tool` |
| `track` | yes | `red`, `blue`, `purple`, or `governance` |
| `version` | yes | Tool contract version |
| `status` | yes | `draft`, `review`, `stable`, or `deprecated` |
| `risk_level` | yes | `low`, `medium`, `high`, or `critical` |
| `authorization` | yes | `read-only`, `scope-bound`, or `operator-approval` |
| `description` | yes | What the tool does and does not do |
| `owner` | yes | Accountable maintainer or role |
| `last_reviewed` | yes | ISO-8601 date |
| `executable` | yes | Executable name, command, and argument contract |
| `environment` | yes | Runtime, package, and environment variables |
| `scope` | yes | Allowed and denied operations |
| `execution` | yes | Timeout, retry policy, and side-effect declaration |
| `output` | yes | Format, schema, and success condition |
| `failure` | yes | Failure modes, exit behavior, and diagnostics |
| `safety` | yes | Authorization boundary, rollback, and cleanup |
| `compatibility` | yes | Runtime and SecMind version constraints |
| `dependencies` | yes | Capability IDs; empty list is valid |
| `validation` | yes | Deterministic validation commands |
| `limitations` | yes | Known unsupported scenarios |
| `contract_compliant` | yes | Whether this manifest satisfies the contract |

## 3. Argument Contract

The `executable.argument_contract` must be a JSON Schema-like object.

Rules:

1. Unknown arguments must be rejected.
2. Required arguments must be listed.
3. String arguments should define `minLength` where an empty value is invalid.
4. Enumerated values must be closed lists.
5. Secrets must not be passed as command-line arguments.
6. Unbounded shell strings are not an argument contract.

## 4. Environment Contract

`environment` must declare:

- Runtime name and version range
- Required package and version
- Environment variables
- Whether each variable is required and secret

Secret values are never stored in a manifest. A manifest may name a secret variable only when the value remains outside Git.

## 5. Execution and Safety

`execution` must declare:

- `timeout_seconds`
- `retry_policy`
- `side_effects`

A tool with side effects must also provide a rollback or cleanup path in `safety`. A read-only tool may declare rollback as unnecessary, but it must say so explicitly.

Retry policy must be bounded. Unlimited retries are not allowed.

## 6. Failure Contract

A tool must define:

- Expected failure modes
- Exit-code behavior
- Machine-readable diagnostic location
- Whether partial output can occur
- Whether partial output is safe to consume

A missing dependency, invalid argument, denied authorization, and execution timeout must not be represented as a successful result.

## 7. Compatibility Contract

`compatibility` must include at least:

- SecMind version range
- Runtime version range

Compatibility checks are deterministic. A tool that is not compatible with the installed SecMind version must fail before execution.

## 8. Validation

A tool manifest is publishable only when:

1. It parses as JSON.
2. It satisfies the typed contract in `src/secmind/tools_contract.py`.
3. Its declared validation commands have been run.
4. Dependency references resolve to known capabilities.
5. The compatibility report has no errors.
6. The manifest contains no secret values or local absolute paths.

## 9. Current Seed Manifest

The first seed manifest is:

- `tools/manifests/skill-lint.json`

It wraps the repository's deterministic skill lint operation. It is read-only, bounded by a timeout, and has no side effects.

The manifest is intentionally conservative: it proves the contract shape before SecMind begins wrapping higher-risk external security tools.


## 10. Controlled Read-Only Runner

`src/secmind/tool_runner.py` is the first executable wrapper:

```bash
PYTHONPATH=src python3 -m secmind.tool_runner tool:skill-lint --skill cloud-posture-hardening
```

The runner only accepts a manifest loaded from `tools/manifests`. Before execution it rejects deprecated tools, non-read-only authorization, declared side effects, retry policies other than `no-retry`, invalid timeouts, and invalid arguments. It executes from the repository root and enforces the manifest timeout.

The result records:

- Tool ID
- Executed command
- Exit code
- stdout and stderr
- Timeout flag
- Duration in milliseconds
- SHA-256 output hash
- Status

The MCP `run_tool` operation uses the same runner and is additionally protected by the MCP tool allow-list and capability-level authorization.

The wheel contains the linter and eight reviewed skill directories. Checkout-only skills require a checkout for linting. See [the local installation guide](ACCESS-020.md) for the in-process quota and field comparators.

### Runner Boundary

This is a controlled read-only wrapper, not an OS sandbox. It is appropriate for the repository-local skill linter. Higher-risk external tools require a separate isolation design, operator approval, scope binding, and rollback evidence before they can be admitted.

## MCP permission snapshot comparison

`tool:mcp-permission-check` compares declared sets in memory, using `check_mcp_permissions` or local JSON on stdin. It is not a subprocess target for `run_tool`. See the [review guide](DEFENSE-REVIEWS.md) for its inputs, decisions and limitations.

## 0.2.0 bounded comparisons

The `check_inference_quota` and `check_export_fields` operations use in-process, bounded comparisons on explicit snapshots. No remote access, automatic action or generic subprocess execution. CLI and MCP input formats are in the [access guide](ACCESS-020.md). Their timeout fields describe the caller budget; there is no preemptive in-process timeout.
