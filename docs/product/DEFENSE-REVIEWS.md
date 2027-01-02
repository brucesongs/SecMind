# Defensive reviews: operator guide

Scope: review existing approved, sanitized evidence, not a live assessment. The actual data owner makes release decisions. These operations neither grant access nor change a deployment. Use synthetic IDs only; never send customer records, keys or access tokens.

[Four additional profiles, resources and two independent comparison tools](ACCESS-020.md) use the same least-privilege model.

### 0.3.0a1 development: network evidence

`kubernetes-network-isolation` is independent of `kubernetes-hardening` (admission). Ask `review_controls` for the new profile with empty observations first. Grant `skill:kubernetes-network-isolation` for the review and `knowledge:network-policy-scope` separately for the cited rationale. `manifest_only` and `timeout_only` do not demonstrate enforcement. The host supplies approved summaries only; this profile does not contact a cluster. See [the handoff](../../skills/kubernetes-network-isolation/guides/handoff.md).

### 0.3.0a1 development: private memory migration

In `agent-memory-isolation`, submit `same_tenant_user` and `cross_tenant` separately for a single evidence revision. An absent result remains `missing` even if the other is `failed`. Re-read criteria with `{}` before migration. Legacy `user_separation` pass or unknown is not evidence for either new check. Legacy failure remains `failed: ["user_separation"]` when no other checks fail, with both granular checks missing. Mixed forms are invalid. An existing 0.2.0 server still uses the old field; do not send the new shape until the server advertises both checks.

## 1. Authorize and evaluate a single profile

Enable the operation and its **exact** target. Examples for a dedicated reviewer:

```bash
SECMIND_MCP_ALLOWED_TOOLS=review_controls,get_knowledge,knowledge_freshness \
SECMIND_ALLOWED_CAPABILITIES=skill:mcp-tool-access-review,knowledge:mcp-read-scope \
PYTHONPATH=src python3 -m secmind.mcp_server
```

| Skill name for `review_controls` | Knowledge ID (separate grant) | Evidence boundary |
|---|---|---|
| `mcp-tool-access-review` | `knowledge:mcp-read-scope` | A timeout cannot stand in for explicit denial. |
| `agent-identity-isolation` | `knowledge:mcp-read-scope` | Record the principal at each hand-off and the decision after revocation. |
| `agent-memory-isolation` | `knowledge:agent-memory-boundaries` | Check context, cache and retention, not only visible text. |
| `software-supply-chain-governance` | `knowledge:release-provenance` | Use an independent verifier's report for the exact release digest. |

Pass an empty `observations` object first to obtain criteria and accepted domain-specific `signals`. Then provide `pass`, `fail`, `unknown`, or a listed signal for its own field. For example, the following synthetic case returns `insufficient_evidence` with `excluded_read` missing. Substituting `denied_no_content` yields `pass`; `returned_content` yields `fail`.

```json
{"name":"mcp-tool-access-review","observations":{"effective_scope":"pass","authorized_read":"pass","excluded_read":"timeout","version_match":"pass"}}
```

A confirmed failure dominates missing information; all missing checks remain visible. Reject unrecognized keys and states. A pass describes supplied observations only. Compare evidence using `skills/<name>/guides/handoff.md`. Keep raw reports outside the registry. Review outcomes are not automatic approval. The JSON examples in each `payloads.md` are synthetic fixtures exercised by unit tests.

## 2. Compare permission snapshots

Use `check_mcp_permissions` with `tool:mcp-permission-check`, or send one JSON object to `PYTHONPATH=src python3 -m secmind.permission_check` via stdin. On the CLI the size bound is 64 KiB. Normalize both snapshots to explicit arrays of exact MCP names and capability IDs, at most 128 distinct values per list. No patterns, credentials, environment defaults or paths. The caller owns the baseline. See [MCP authorization](MCP-AUDIT-AND-PERMISSIONS.md) and `knowledge:mcp-read-scope` for why checking one layer alone is insufficient.

```json
{"approved":{"tools":["get_knowledge"],"capabilities":["knowledge:mcp-read-scope"]},"configured":{"tools":["get_knowledge","list_knowledge"],"capabilities":["layer:knowledge"]}}
```

Expect `mismatch`: `list_knowledge` and `layer:knowledge` are extra, `knowledge:mcp-read-scope` is missing. Compare both directions. Equal sets with an empty dimension yield `insufficient_evidence`. CLI exit codes: 0 exact nonempty match, 1 mismatch or incomplete, 2 invalid. Matching is not proof of policy correctness or enforcement. The local CLI does not traverse the MCP permission or audit stack. `run_tool` remains linter-only. The MCP comparison uses bounded in-process computation, not a child process or timeout service.

## 3. Recheck knowledge before reuse

Call `knowledge_freshness` with an exact knowledge ID, for example `{"id":"knowledge:mcp-read-scope"}`. `get_knowledge` includes the same `freshness` data. `reviewed_on` records the source review date; `review_days` is a local 1–365 day interval. Current initial policy: 30 days for OWASP web guidance, 90 days for pinned specifications and internal references. These are **SecMind choices**, not publisher guarantees. The pack owner should also recheck immediately on a related source, policy or applicability change. The [NIST AI RMF Playbook](https://airc.nist.gov/airmf-resources/playbook/) informs the monitoring approach, not these intervals.

- `within_window`: not due by calendar. This does not verify external content, URL availability or applicability.
- `review_due`: UTC calendar date is on or after `reviewed_on + review_days`.
- `future_review`: inconsistent date. `untracked`: legacy citation without a schedule. Both require human review.

`next_review_on` is the earliest known deadline, possibly already past. Any exception sets `needs_review`; callers should defer automatic reliance until the owner rechecks the cited edition, facts and counterexamples. No network fetch, silent renewal, scheduler or automatic withdrawal. Update the actual citation after review and rerun the contract and regression suite. Calendar status does not override relevance or event-driven review.

## 4. Validate before hand-off

The registry defaults to broad read access. Configure both allow-lists explicitly. For each operation check positive and denied requests with different policies. Check the operation status separately from the structured review result. Correlate request ID, target, authorization, result hash and chain continuity. Hashes are not signatures. No customer evidence belongs in version control.
