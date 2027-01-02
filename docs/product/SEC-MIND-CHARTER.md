# SecMind Product Charter

> Status: active | Date: 2026-12-29

## 1. Positioning

SecMind is the **capability foundation for security agents**.

It is not another standalone workbench and not another general-purpose agent. It provides the professional assets that a security agent needs to perform trustworthy security work:

- **SKILL**
- **MCP**
- **Tools**
- **Knowledge**

The product goal is to become a practical, verifiable, and auditable capability layer that security agents can directly consume.

### Product boundary for version reviews

Help any host agent reuse trusted, testable security capabilities. Before scheduling work, identify the SKILL, MCP, Tools or Knowledge improvement, cross-host reuse, scenario-independent value, responsibilities retained by the host and whether existing composition would suffice. Treat client setup and examples as supporting material, not as a fifth layer. Leave workflow orchestration, case tracking and sign-off to the host.

## 2. Problem

Security agents are becoming more capable, but their value still depends on four missing layers:

1. They need professional security knowledge, not only general reasoning.
2. They need executable tool access with safety boundaries.
3. They need reusable procedures that encode how to test, verify, and report.
4. They need auditable evidence and validation, not only generated conclusions.

SecMind addresses these four layers directly.

## 3. Product Scope

### In Scope

- Security skill library
- MCP server design and implementation
- Tool registry and integration
- Structured security knowledge packs
- Validation, evidence, and audit contracts
- Red / blue / purple / governance capability pairing

### Out of Scope

- Building another general-purpose agent
- Building a large standalone UI workbench
- Replacing existing agent frameworks
- Producing unverified security conclusions

## 4. Capability Model

| Layer | Question Answered | Required Assets |
|---|---|---|
| Knowledge | What is this and why does it matter? | Structured notes, mappings, cases, references |
| SKILL | How should an agent work? | Procedure, decision tree, test path, limitations |
| Tools | What can it execute? | Tool wrapper, version, risk level, permissions |
| MCP | How does an agent call it? | MCP server, schema, audit hook, permission model |

Each capability must be:

1. **Verifiable**
2. **Auditable**
3. **Composable**
4. **Versioned**
5. **Safety-bounded**

## 5. Attack-Defense Pairing

SecMind develops security capabilities in paired tracks:

| Track | Focus |
|---|---|
| Red | Authorized offensive testing |
| Blue | Detection, hardening, response |
| Purple | Validation, regression, evidence |
| Governance | Policy, compliance, audit, risk |

Every offensive skill should eventually have a defensive counterpart and a purple-team validation path.

## 6. Roadmap

### Phase 0 — Capability Inventory

- Import the existing legacy skill corpus
- Classify current skills by red / blue / purple / governance
- Identify missing defensive and governance capabilities

**Status: complete.** 162 skills are classified.

### Phase 1 — Capability Contract

- Define the metadata schema for SKILL, MCP, Tools, and Knowledge
- Define validation and audit requirements
- Define composability rules

**Status: first implementation complete.** Thirty-one skills now have explicit contract-complete metadata: five P0 defensive skills, nine defensive reviews and seventeen reviewed imports (including three metadata-only governance contracts). The remaining 131 imported skills are explicitly marked draft and incomplete.

### Phase 2 — MCP Foundation

- Design the first MCP server
- Implement permission and audit boundaries
- Validate with one security capability

**Status: first implementation complete.** The read-only capability registry MCP exposes sixteen tools, input/output schemas, an MCP tool allow-list, capability-level authorization, audit records, a tamper-evident JSONL hash chain, and dependency compatibility checks. Its `run_tool` operation executes only the approved read-only `tool:skill-lint` wrapper.

### Phase 3 — Capability Marketplace

- Package capabilities for distribution
- Provide installation and update paths
- Enable agents to select capabilities by task

**Status: local packaging only.** The wheel includes scoped review assets. A marketplace, automated installation and update channels are not implemented.

## 7. Success Criteria

SecMind is successful when:

1. Security agents can load a SecMind skill and immediately know how to work.
2. Security agents can call a SecMind MCP tool safely and auditable.
3. Security agents can use SecMind knowledge to explain risk and context.
4. Every capability has tests, evidence, limitations, and version metadata.
5. Red and blue capabilities are paired rather than isolated.

## 8. Current Foundation

This project starts from the completed legacy skill corpus, including:

- 144 imported security skills
- Validation and lint tooling
- Evidence and reporting model
- Authorization, sandbox, and audit foundations
- Agentic AI security capabilities

The imported foundation is now augmented with five SecMind P0 defensive skills and nine evidence reviews. Seventeen imported skills have reviewed contracts; the other imported skills remain explicitly incomplete.

## 9. Next Priority

The registry provides nine packs and per-source review deadlines. See [defensive reviews](DEFENSE-REVIEWS.md) for the limits of static evidence.

1. Extend external Knowledge coverage and revisit confidence and freshness when sources change
2. Continue reviewing high-value imported skills in bounded batches
3. Extend the read-only Tool wrapper without claiming OS sandbox isolation
4. Add operator-facing audit-chain verification and retention policy
5. Extend dependency resolution to installability and artifact provenance
