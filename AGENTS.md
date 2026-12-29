# SecMind Agent Guide

## Product Boundary

SecMind is a capability foundation for security agents. It provides SKILL, MCP, Tools, and Knowledge assets. It is not a general-purpose agent, standalone workbench, or replacement for existing agent frameworks.

## Repository Map

| Path | Purpose |
|---|---|
| `docs/product/` | Product charter, layer contracts, inventory, MCP audit |
| `docs/skills/` | Generated skill index, handbook, and domain matrix |
| `skills/` | Skill source files; the ground truth for generated documents |
| `knowledge/` | Knowledge manifests and structured fact packs |
| `tools/` | Machine-readable Tool layer manifests |
| `src/secmind/` | Capability contracts, registry, runner, resolver, and MCP server |
| `tests/` | SecMind unit tests |
| `validation/` | Skill and generated-document validation |
| `scripts/` | Capability inventory generator |

## Working Rules

1. Treat `skills/<name>/SKILL.md` as the source of truth.
2. Never manually edit generated documents under `docs/skills/`.
3. Every new capability must provide status, risk, authorization, owner, limitations, validation, and dependencies.
4. Every Tool manifest must satisfy `src/secmind/tools_contract.py` and declare timeout, retry, scope, failure, compatibility, and side effects.
5. Every Knowledge manifest must satisfy `src/secmind/knowledge_contract.py`, cite sources, state confidence and freshness, and define applicability plus counterexamples.
6. Imported skills without reviewed contracts remain `draft` and contract-incomplete.
7. High-risk red-team skills use `operator-approval`; do not silently downgrade them.
8. `run_tool` currently permits only the read-only `tool:skill-lint` wrapper. Do not describe the wrapper as an OS sandbox.
9. Do not reintroduce a standalone workbench or legacy product scope.
10. Do not commit runtime evidence, local absolute paths, credentials, or generated artifacts.

## Quality Gates

Before completing work, run:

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
