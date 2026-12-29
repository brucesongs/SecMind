# SecMind Skill Corpus

This directory contains generated, authoritative skill documents:

- `SKILL_INDEX.json` — machine-readable index generated from `skills/` frontmatter
- `SKILL_HANDBOOK.md` — human-readable skill catalog
- `DOMAIN_MATRIX.md` — domain and defense-triple coverage

The source of truth is each `skills/<skill>/SKILL.md` file. Regenerate these documents with:

```bash
python3 validation/gen-skill-handbook.py
```

Check for drift with:

```bash
python3 validation/gen-skill-handbook.py --check
```
