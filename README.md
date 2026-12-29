# SecMind

> **SecMind is the capability foundation for security agents.**
> It provides verifiable, auditable, and composable **SKILL**, **MCP**, **Tools**, and **Knowledge** assets that agents can load, invoke, and trust.

## Product Position

SecMind is not another general-purpose agent or standalone security workbench. It supplies the professional capability layer that security agents need:

| Layer | Purpose |
|---|---|
| Knowledge | Explain what a security concept means and where it applies |
| SKILL | Encode repeatable procedures, decision points, and limitations |
| Tools | Execute controlled operations with risk and scope metadata |
| MCP | Expose capabilities to agents through schemas, permissions, and audit |

## Current State

| Metric | Count |
|---|---:|
| Skills | 152 |
| Red / Blue / Purple / Governance | 96 / 20 / 28 / 8 |
| Contract-complete P0 skills | 4 |

Contract-complete defensive skills:

- `web-appsec-hardening`
- `api-abuse-detection`
- `network-detection-engineering`
- `identity-governance-hardening`

The remaining imported skills are intentionally marked `draft` and contract-incomplete until they receive individual review.

## Repository Layout

```text
docs/product/   SecMind product and capability contracts
docs/skills/    Generated skill index, handbook, and domain matrix
skills/         152 security skills
src/secmind/    Capability registry, contract, and MCP server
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

Optional environment variables:

```bash
SECMIND_CALLER_ID=agent-42
SECMIND_MCP_ALLOWED_TOOLS=get_skill,list_skills
SECMIND_AUDIT_PATH=/path/to/secmind-mcp-audit.jsonl
```

See [MCP Audit and Permissions](docs/product/MCP-AUDIT-AND-PERMISSIONS.md).

## Validation

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
python3 validation/skill-lint.py
python3 validation/validate-payloads.py
python3 validation/validate-testcases.py
python3 validation/gen-skill-handbook.py --check
ruff check src/secmind scripts/build_capability_inventory.py tests validation/gen-skill-handbook.py validation/skill-lint.py validation/validate-payloads.py validation/validate-testcases.py
```

## Documentation

- [Product Charter](docs/product/SEC-MIND-CHARTER.md)
- [Capability Contract](docs/product/CAPABILITY-CONTRACT.md)
- [Capability Contract Implementation](docs/product/CAPABILITY-CONTRACT-IMPLEMENTATION.md)
- [Capability Inventory](docs/product/CAPABILITY-INVENTORY.md)
- [Defense Gap Analysis](docs/product/DEFENSE-GAP-ANALYSIS.md)
- [MCP Audit and Permissions](docs/product/MCP-AUDIT-AND-PERMISSIONS.md)

## Next Priorities

1. Add `cloud-posture-hardening`
2. Review high-value imported skills against the capability contract
3. Define the Tools layer contract
4. Add dependency resolution and compatibility checks
5. Define the Knowledge layer contract

## License

See [LICENSE](LICENSE).
