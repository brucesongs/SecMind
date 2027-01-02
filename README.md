# SecMind

> **SecMind is the capability foundation for security agents.**
> It provides verifiable, auditable, and composable **SKILL**, **MCP**, **Tools**, and **Knowledge** assets that agents can load, invoke, and trust.

## SecMind 0.3.0a1 (development) · stable: 0.2.0

[Install, discover and load a reviewed skill](docs/product/ACCESS-020.md) · [Five offline examples](examples/try_secmind.py) · [Python](integrations/python_client.py) / [Node](integrations/node_client.mjs)

The 162-entry catalog is metadata, not 162 runnable tools. Nine defensive profiles expose full guidance and three supporting documents each. The host chooses the task and owns approval. [Download the stable 0.2.0 release (eight profiles)](https://github.com/brucesongs/SecMind/releases/tag/v0.2.0).

## Product Position

SecMind is not another general-purpose agent or standalone security workbench. It supplies the professional capability layer that security agents need:

| Layer | Purpose |
|---|---|
| Knowledge | Explain what a security concept means and where it applies |
| SKILL | Encode repeatable procedures, decision points, and limitations |
| Tools | Execute controlled operations with risk and scope metadata |
| MCP | Expose capabilities to agents through schemas, permissions, and audit |

## Current State

| Metric | Value |
|---|---:|
| Project version | 0.3.0a1 |
| Skills | 162 |
| Red / Blue / Purple / Governance | 96 / 30 / 28 / 8 |
| Contract-complete skills | 31 |
| Imported skills still needing contract review | 131 |
| Knowledge packs | 9 |
| Validated Tool manifests | 4 |
| Capability-graph records | 176 |
| MCP tools | 16 |

Contract-complete defensive skills:

- `web-appsec-hardening`
- `api-abuse-detection`
- `network-detection-engineering`
- `identity-governance-hardening`
- `cloud-posture-hardening`
- `mcp-tool-access-review`
- `agent-identity-isolation`
- `agent-memory-isolation`
- `software-supply-chain-governance`
- `kubernetes-hardening`
- `kubernetes-network-isolation`
- `ai-asset-protection`
- `data-protection-engineering`
- `incident-response-orchestration`

Reviewed high-value imports:

- `cloud-security`
- `container-security`
- `mcp-plugin-integrity-audit`
- `kubernetes-attack`
- `web-sqli`
- `web-xss`
- `web-ssrf`
- `api-security`
- `network-pentest`
- `network-sniffing-mitm`
- `vpn-attack`
- `ad-cs-abuse`
- `identity-provider-attack`
- `pam-privilege-attack`

Three governance contracts (`article-writing`, `chronicle`, `knowledge-ops`) cover metadata only and require operator approval. They are not loadable documents.

The remaining imported skills are intentionally marked `draft` and contract-incomplete until they receive individual review.

## Repository Layout

```text
docs/product/   SecMind product and capability contracts
docs/skills/    Generated skill index, handbook, and domain matrix
skills/         162 security skills
knowledge/      Knowledge manifests and structured fact packs
tools/          Machine-readable Tool layer manifests
src/secmind/    Capability contracts, registry, runner, resolver, and MCP server
tests/          SecMind unit tests
validation/     Skill and generated-document validation
scripts/        Capability inventory generator
```

## MCP Quick Start

```bash
PYTHONPATH=src python3 -m secmind.mcp_server
```

Exposed tools:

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

The MCP tool allow-list remains the outer boundary. A second capability-level policy restricts the concrete skill, knowledge pack, tool, or registry operation selected by a call:

```bash
SECMIND_CALLER_ID=agent-42
SECMIND_MCP_ALLOWED_TOOLS=get_skill,list_skills
SECMIND_ALLOWED_CAPABILITIES=skill:web-sqli,tool:skill-lint
SECMIND_AUDIT_PATH=/path/to/secmind-mcp-audit.jsonl
```

Listing operations authorize `layer:skill` or `layer:knowledge`; include those IDs in the capability allow-list if those calls must remain available.

`run_tool` currently accepts only the approved read-only `tool:skill-lint` manifest. The wrapper applies argument validation and the manifest timeout; it does not provide an OS-level sandbox.

See [MCP Audit and Permissions](docs/product/MCP-AUDIT-AND-PERMISSIONS.md).

## Defensive review workflows

[Run the nine evidence reviews, compare permission snapshots and check source deadlines](docs/product/DEFENSE-REVIEWS.md).
These are local assessments of supplied evidence, not production controls. Configure explicit per-operation and per-capability allow-lists before sharing the server.

## Review the scope of a read-only tool

Use `search_knowledge` with `{"query":"readOnlyHint","track":"blue"}`, then
`get_knowledge` with `{"id":"knowledge:mcp-read-scope"}`. Discovery requires
`layer:knowledge`; reading facts requires the pack ID when using an explicit
allow-list. The pack distinguishes metadata from effective access and includes
review questions, sources, and examples. It does not inspect a live service.

## Controlled Tool Runner

```bash
PYTHONPATH=src python3 -m secmind.tool_runner tool:skill-lint --skill cloud-posture-hardening
```

The runner executes only manifests under `tools/manifests`, rejects side-effecting and non-read-only tools, validates arguments, uses the manifest timeout, and records the output hash. It is not an OS sandbox.

## Validation

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
python3 validation/skill-lint.py
python3 validation/validate-payloads.py
python3 validation/validate-testcases.py
PYTHONPATH=src python3 -m secmind.knowledge_contract
PYTHONPATH=src python3 -m secmind.tools_contract
PYTHONPATH=src python3 validation/validate-contracts.py
PYTHONPATH=src python3 -m secmind.tool_runner tool:skill-lint --skill cloud-posture-hardening
python3 validation/gen-skill-handbook.py --check
ruff check src/secmind scripts/build_capability_inventory.py tests validation/gen-skill-handbook.py validation/skill-lint.py validation/validate-payloads.py validation/validate-testcases.py validation/validate-contracts.py
```

## Documentation

- [Product Charter](docs/product/SEC-MIND-CHARTER.md)
- [Capability Contract](docs/product/CAPABILITY-CONTRACT.md)
- [Capability Contract Implementation](docs/product/CAPABILITY-CONTRACT-IMPLEMENTATION.md)
- [Knowledge Layer Contract](docs/product/KNOWLEDGE-LAYER-CONTRACT.md)
- [Tools Layer Contract](docs/product/TOOLS-LAYER-CONTRACT.md)
- [Capability Inventory](docs/product/CAPABILITY-INVENTORY.md)
- [Defense Gap Analysis](docs/product/DEFENSE-GAP-ANALYSIS.md)
- [MCP Audit and Permissions](docs/product/MCP-AUDIT-AND-PERMISSIONS.md)

## Next Priorities

1. Extend external defensive knowledge with source-level review and bounded examples.
2. Continue high-value imported-skill contract review in bounded batches.
3. Extend the read-only Tool wrapper beyond the repository linter without claiming OS sandbox isolation.
4. Add operator-facing audit-chain verification and retention policy.
5. Extend dependency resolution to installability and artifact provenance.

## License

See [LICENSE](LICENSE).
