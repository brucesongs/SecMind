# SecMind Knowledge

This directory contains structured knowledge packs.

## Layout

```text
knowledge/manifests/*.json     Machine-readable knowledge contracts
knowledge/packs/<slug>/*.json  Structured facts
```

## Rules

1. Do not store secret values or local absolute paths.
2. Every pack must cite at least one source.
3. Every pack must state confidence, freshness, applicability, and counterexamples.
4. Facts must be structured JSON, not unbounded prose.
5. Validate packs with `src/secmind/knowledge_contract.py`.
