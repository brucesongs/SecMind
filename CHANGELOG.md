# Changelog

Older kali-claw and pre-reposition history remains available in Git history. This file now records SecMind product releases only.

## 2026-12-29 — Cloud Posture, Tools Contract, and Dependency Resolution

> Version: `0.1.0a3`

### Added

- `cloud-posture-hardening` P0 defensive skill with control matrix, paired validation, drift evidence, exceptions, and 11 test cases.
- Reviewed contracts for four high-value imported skills:
  - `cloud-security`
  - `container-security`
  - `mcp-plugin-integrity-audit`
  - `kubernetes-attack`
- Tools layer contract and typed manifest validation.
- First read-only Tool manifest: `tool:skill-lint`.
- Capability dependency resolver with missing-reference, cycle, deprecated-dependency, contract-state, authorization-boundary, risk-composition, and version-compatibility checks.
- MCP `dependency_check` read-only tool.
- Contract validation gate for Tool manifests and the capability graph.

### Changed

- Skill index now carries the declared compatibility value.
- Capability records expose compatibility metadata.
- MCP tool allow-list includes `dependency_check`.
- Product documentation and CI now reflect the Tools layer and dependency-resolution state.

### Validation

- Current SecMind unit tests: 37/37 OK.
- Skill corpus: 153 skills; skill lint passes with 0 errors and 0 warnings.
- Contract-complete skills: 9.
- Capability graph: 155 records including skills, one Tool manifest, and one MCP capability; 32 dependency edges; 0 dependency errors.
- Contract validation reports 69 warnings for imported contract-incomplete dependencies and unreviewed compatibility hints.

### Known Limitations

- The Tools layer validates manifests but does not yet execute or sandbox declared commands.
- Dependency resolution does not install packages or verify artifact provenance.
- Blue skills remain below 30% of Red skills.

## 2026-12-29 — Capability Contract, P0 Defense Skills, and MCP Audit

### Added

- Typed capability contract with status, risk, authorization, owner, limitations, validation, and dependencies.
- Four contract-complete P0 defensive skills:
  - `web-appsec-hardening`
  - `api-abuse-detection`
  - `network-detection-engineering`
  - `identity-governance-hardening`
- MCP permission policy, caller identity recording, audit records, output hashing, and optional JSONL persistence.
- Contract-aware capability inventory with track, status, risk, and compliance statistics.
- Product documentation for contract implementation and MCP audit behavior.

### Changed

- Repository cleaned to remove the legacy kali-claw workbench, CyberGym runner, historical release documents, local runtime memory, and old verification scripts.
- Skill documents moved to `docs/skills/`.
- CI now runs SecMind tests, targeted lint, skill lint, payload validation, test-case validation, and generated-document drift checks.

- MCP tools now expose input and output schemas and read-only annotations.
- MCP argument validation covers required fields, types, enums, bounds, and unknown fields.
- Skill index, handbook, and domain matrix moved to `docs/skills/`.
- Project structure cleaned to focus on SecMind capability assets.

### Validation

- Current SecMind unit tests: 22/22 OK.
- Skill lint: 152/152, 0 errors / 0 warnings.
- Payload and test-case validation: 152/152.
- Generated-document drift check: no drift.
- Targeted Python lint: passed.

### Known Limitations

- 148 imported skills remain draft and contract-incomplete.
- Blue skills are 20, below 30% of Red skills.
- Caller identity is environment-supplied and not cryptographically authenticated.
- JSONL audit persistence is not tamper-evident.
