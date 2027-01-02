# Changelog

Older kali-claw and pre-reposition history remains available in Git history. This file now records SecMind product releases only.

## Unreleased — 0.3.0a1

- Separate same-tenant user and cross-tenant evidence in private memory reviews. Legacy aggregate passes require revalidation, aggregate failures remain blocking, and mixed forms are rejected. See the defensive review guide before upgrading.

- Add a read-only Kubernetes network isolation evidence review and a separate source-backed Knowledge pack. Reuse existing MCP operations. Neither a policy declaration nor a timeout is positive evidence of enforcement.

## 2026-12-31 — SecMind 0.2.0

> Version: `0.2.0`

- Introduce bounded full-text access for eight defensive profiles via `load_skill`, optional bilingual discovery terms, and caller-aware `loadable_only` filtering. The other catalog entries remain metadata, not executable instructions.
- Add four blue profiles, four sourced Knowledge packs, two in-memory comparators and three governance metadata reviews. Add wheel packaging, five synthetic examples and two SDK adapters.
- Align stdio initialization with protocol 2025-11-25, suppress notification replies, expose authorized tools and map knowledge inventory to the knowledge layer. List operations keep legacy text arrays; structured outputs use an `items` object.

### Also included since 0.1.0a4

- Add four read-only blue skills covering MCP data scope, delegated identity, memory isolation and release governance. `review_controls` evaluates sanitized observations against the selected profile.
- Add `tool:mcp-permission-check` for offline exact policy comparisons via stdin or `check_mcp_permissions`. Subprocess execution stays limited to the existing skill linter.
- Add memory and release provenance knowledge packs. `knowledge_freshness` and `get_knowledge` report per-source UTC deadlines; missing schedules require review.
- Add the three MCP operations to the default registry. Operators using explicit allow-lists must grant the new operations and corresponding capability IDs separately.

- Add `knowledge:mcp-read-scope`, a blue-team Knowledge pack on the difference between read-only annotations and effective data access. Includes scoped MCP and OWASP references, review questions and examples for missing evidence.
- Cover discovery, authorized retrieval, denial and audit attribution through the existing MCP registry.

## 2026-12-29 — Knowledge Layer, Capability Authorization, Tool Runner, and Audit Chain

> Version: `0.1.0a4`

### Added

- Knowledge layer contract and typed validation in `src/secmind/knowledge_contract.py`.
- First Knowledge pack: `knowledge:capability-contract`, with structured facts, source citations, confidence, freshness, applicability, and counterexamples.
- MCP Knowledge tools:
  - `knowledge_inventory`
  - `list_knowledge`
  - `get_knowledge`
  - `search_knowledge`
- Second batch of ten reviewed high-value imported skills:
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
- First executable read-only Tool wrapper, `src/secmind/tool_runner.py`, for `tool:skill-lint`.
- MCP `run_tool` operation for the approved read-only Tool manifest.
- Capability-level authorization in `src/secmind/capability_authorization.py`, using exact capability IDs or glob patterns.
- Tamper-evident audit persistence with schema v2, target capability IDs, previous-record hashes, and record hashes in a forward SHA-256 chain.
- Dependency-resolution support for Knowledge capabilities.
- Hardened Knowledge source-path validation against `file://`, Windows absolute paths, and traversal paths.
- Tool runner argument validation for enumerated values and numeric bounds.
- MCP `run_tool` output schema now includes the executed command array.
- Empty MCP and capability allow-list environment values are rejected instead of silently denying everything.

### Changed

- Contract-complete skills increased from 9 to 19; imported skills still awaiting review decreased from 144 to 134.
- The capability graph now contains 156 records: 153 skills, one Tool, one Knowledge pack, and one MCP capability.
- MCP now exposes ten read-only tools and enforces both the outer tool allow-list and the inner capability allow-list.
- MCP argument validation now runs before capability-target authorization so missing required fields are reported as validation errors rather than permission denials.
- MCP passes its resolved capability policy into the Tool runner, preventing an environment-policy mismatch for the same request.
- The version advanced to `0.1.0a4`.
- Product documentation, generated skill documents, capability inventory, and CI now reflect the new layers and counts.

### Validation

- SecMind unit tests: 69/69 OK.
- Skill lint: 153 skills; 0 errors; 0 warnings.
- Payload validation: 153 skills; 0 errors; 44 skills with warnings.
- Test-case validation: 2,091 cases; 0 errors; 16 skills with warnings.
- Knowledge contract: 1/1 pack valid.
- Tool contract: 1/1 manifest valid.
- Controlled Tool runner: `tool:skill-lint` completed with exit code 0.
- Capability graph: 156 records, 42 dependency edges, 0 errors, 78 review warnings.
- Ruff checks passed for the targeted Python paths.

### Known Limitations

- The Tool runner is a controlled read-only wrapper, not an OS-level sandbox.
- The runner and registry currently assume a repository checkout; root-level Tool and Knowledge manifests are not yet packaged for wheel distribution.
- The audit chain detects JSONL modification but is not a digital signature and does not identify an attacker.
- The Knowledge seed pack is internal normative material, not external research evidence.
- Dependency resolution does not verify artifact provenance or runtime installability.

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
