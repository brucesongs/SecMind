# SecMind Tools

This directory holds tool manifests and is the source of truth for Tool layer contracts.

## Layout

```text
tools/manifests/*.json    Machine-readable tool contracts
```

## Rules

1. Do not store secret values or local absolute paths.
2. Do not manually execute a manifest outside its declared scope.
3. Validate every manifest with `src/secmind/tools_contract.py`.
4. Execute approved read-only tools through `src/secmind/tool_runner.py`.
5. High-risk tools require `operator-approval` and explicit scope restrictions.
6. Side-effecting tools require rollback or cleanup behavior.

The first executable wrapper is `tool:skill-lint`. It is read-only and repository-local; the runner is not an OS sandbox.

## MCP permission snapshot comparison

`tool:mcp-permission-check` compares declared sets in memory, using `check_mcp_permissions` or local JSON on stdin. It is not a subprocess target for `run_tool`. See the [review guide](../docs/product/DEFENSE-REVIEWS.md) for its inputs, decisions and limitations.
