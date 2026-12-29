# SecMind Validation

## Commands

| Command | Purpose |
|---|---|
| `python3 validation/skill-lint.py` | Validate SKILL.md structure, frontmatter, and Defense Triple |
| `python3 validation/validate-payloads.py` | Verify each skill has a non-empty `payloads.md` |
| `python3 validation/validate-testcases.py` | Verify each skill has structured test cases |
| `python3 validation/gen-skill-handbook.py` | Regenerate skill index, handbook, and domain matrix |
| `python3 validation/gen-skill-handbook.py --check` | Detect generated-document drift |

## Unit Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

## Lint

```bash
ruff check src/secmind scripts/build_capability_inventory.py tests validation/gen-skill-handbook.py validation/skill-lint.py validation/validate-payloads.py validation/validate-testcases.py
```

Generated documents under `docs/skills/` must be regenerated rather than manually edited.
