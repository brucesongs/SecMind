# SecMind Tools

This directory holds tool manifests. A manifest is a contract, not an executable wrapper implementation.

## Layout

```text
tools/manifests/*.json    Machine-readable tool contracts
```

## Rules

1. Do not store secret values or local absolute paths.
2. Do not manually execute a manifest outside its declared scope.
3. Validate every manifest with `src/secmind/tools_contract.py`.
4. High-risk tools require `operator-approval` and explicit scope restrictions.
5. Side-effecting tools require rollback or cleanup behavior.
