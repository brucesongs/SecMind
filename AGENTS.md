# SecMind Agent Guide

## Product Boundary

SecMind is a capability foundation for security agents. It provides SKILL, MCP, Tools, and Knowledge assets. It is not a general-purpose agent, standalone workbench, or replacement for existing agent frameworks.

## Repository Map

| Path | Purpose |
|---|---|
| `docs/product/` | Product charter, capability contract, inventory, MCP audit |
| `docs/skills/` | Generated skill index, handbook, and domain matrix |
| `skills/` | Skill source files; the ground truth for generated documents |
| `src/secmind/` | Capability contract, registry, Tools contract, dependency resolver, and MCP server |
| `tools/` | Machine-readable Tool layer manifests |
| `tests/` | SecMind unit tests |
| `validation/` | Skill and generated-document validation |
| `scripts/` | Capability inventory generator |

## Working Rules

1. Treat `skills/<name>/SKILL.md` as the source of truth.
2. Never manually edit generated documents under `docs/skills/`.
3. Every new capability must provide status, risk, authorization, owner, limitations, validation, and dependencies.
4. Every Tool manifest must satisfy `src/secmind/tools_contract.py` and declare timeout, retry, scope, failure, compatibility, and side effects.
5. Imported skills without reviewed contracts remain `draft` and contract-incomplete.
6. Do not reintroduce a standalone workbench or legacy product scope.
7. Do not commit runtime evidence, local paths, credentials, or generated artifacts.

## Quality Gates

Before completing work, run:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
python3 validation/skill-lint.py
python3 validation/validate-payloads.py
python3 validation/validate-testcases.py
PYTHONPATH=src python3 validation/validate-contracts.py
python3 validation/gen-skill-handbook.py --check
ruff check src/secmind scripts/build_capability_inventory.py tests validation/gen-skill-handbook.py validation/skill-lint.py validation/validate-payloads.py validation/validate-testcases.py validation/validate-contracts.py
```
