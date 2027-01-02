# SecMind Capability Contract Implementation

> Status: first implementation | Date: 2026-12-29

## 1. Implemented Modules

| Module | Responsibility |
|---|---|
| `src/secmind/capability_contract.py` | Typed common contract and validation |
| `src/secmind/capability_registry.py` | Contract-aware capability inventory |
| `src/secmind/mcp_server.py` | MCP input/output schemas, permissions, and audit |
| `src/secmind/mcp_security.py` | Permission policy and audit records |
| `src/secmind/tools_contract.py` | Typed Tools layer manifest contract |
| `src/secmind/knowledge_contract.py` | Typed Knowledge layer manifest and facts contract |
| `src/secmind/capability_authorization.py` | Capability-level authorization policy |
| `src/secmind/tool_runner.py` | Controlled read-only Tool wrapper |
| `src/secmind/dependency_resolution.py` | Capability graph, compatibility, and load-order resolution |

## 2. Contract Fields

Every explicit SecMind capability contract contains:

- `status`
- `risk_level`
- `authorization`
- `owner`
- `limitations`
- `validation`
- `dependencies`
- `contract_compliant`

The capability record also carries the common base metadata:

- `id`
- `name`
- `layer`
- `track`
- `domain`
- `category`
- `version`
- `compatibility`
- `description`
- `last_reviewed`

## 3. Current Contract State

| Metric | Count |
|---|---:|
| Total skills | 162 |
| Explicit contract-complete skills | 31 |
| Legacy imported skills with derived draft contracts | 131 |
| Validated Tool manifests | 4 |
| Knowledge packs | 9 |
| MCP capabilities | 1 |
| Total capability-graph records | 176 |

The contract-complete skills are:

- `web-appsec-hardening`
- `api-abuse-detection`
- `network-detection-engineering`
- `identity-governance-hardening`
- `cloud-posture-hardening`
- `cloud-security`
- `container-security`
- `mcp-plugin-integrity-audit`
- `kubernetes-attack`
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
- `mcp-tool-access-review`
- `agent-identity-isolation`
- `agent-memory-isolation`
- `software-supply-chain-governance`
- `kubernetes-hardening`
- `kubernetes-network-isolation`
- `ai-asset-protection`
- `data-protection-engineering`
- `incident-response-orchestration`
- `article-writing` (metadata only)
- `chronicle` (metadata only)
- `knowledge-ops` (metadata only)

The first five are defensive P0 skills. The next four cover cloud, container, agent-plugin integrity, and Kubernetes attack paths. The next ten are the second review batch: they are direct dependencies of the P0 defensive skills, so reviewing them reduces real dependency warnings instead of randomly sampling the corpus.

The nine defense profiles are workflows using `review_controls` with separate permissions for their knowledge sources.

Legacy imported skills are not silently marked compliant. They receive a deterministic draft contract and an explicit limitation stating that their full contract metadata has not yet been reviewed.

## 4. Validation Rules

The contract implementation rejects:

- Unsupported status values
- Unsupported risk levels
- Unsupported authorization modes
- Empty owner fields
- Empty limitations
- Empty validation commands
- Invalid dependency lists

## 5. MCP Integration

The MCP registry now returns contract metadata through `get_skill`, inventory statistics through `capability_inventory`, and graph compatibility findings through `dependency_check`. Tool definitions expose both input and output schemas.

## 6. Dependency Resolution

`src/secmind/dependency_resolution.py` builds a local capability graph from:

- 162 SKILL records
- 4 validated Tool manifests
- 9 Knowledge packs
- 1 built-in MCP capability

The current graph has 176 records and 57 dependency edges. It has 0 errors and 78 review warnings; the warnings identify incomplete imported dependencies, approval-boundary composition, higher-risk dependencies, and unreviewed compatibility hints.

It resolves dependency references into a deterministic load order and reports:

| Severity | Code | Meaning |
|---|---|---|
| error | `missing_capability` | Dependency does not resolve to a known capability |
| error | `invalid_reference` | Dependency is not a valid capability ID |
| error | `dependency_cycle` | Graph contains a cycle |
| error | `deprecated_dependency` | Dependency is deprecated |
| error | `incompatible_version` | Reviewed capability does not satisfy its compatibility constraint |
| error | `invalid_compatibility_requirement` | Compatibility syntax is unsupported |
| warning | `contract_incomplete` | Dependency is imported but not contract-complete |
| warning | `approval_boundary` | Read-only capability references an operator-approval dependency |
| warning | `risk_composition_review` | Lower-risk capability depends on a higher-risk capability |
| warning | `unreviewed_compatibility` | Imported compatibility hint has not been reviewed |

The resolver does not install packages, fetch remote metadata, or prove runtime availability. Those are later marketplace and provenance milestones.

## 7. Limitations

1. Four Tool manifests exist; the Tools layer is not yet a broad tool registry.
2. The Tool wrapper executes only the repository-local `tool:skill-lint` manifest and does not provide an OS-level sandbox.
3. Dependency resolution checks references, cycles, contract state, and version compatibility; it does not install packages or verify artifact provenance.
4. Legacy skills still need individual contract and execution review.
5. Contract compliance is metadata-based and does not replace execution testing.
6. The audit chain is a SHA-256 forward hash chain, not a digital signature.

## 8. Validation Commands

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
PYTHONPATH=src python3 scripts/build_capability_inventory.py
PYTHONPATH=src python3 -m secmind.knowledge_contract
PYTHONPATH=src python3 -m secmind.tools_contract
PYTHONPATH=src python3 -m secmind.tool_runner tool:skill-lint --skill cloud-posture-hardening
PYTHONPATH=src python3 validation/validate-contracts.py
python3 validation/skill-lint.py
ruff check src/secmind scripts/build_capability_inventory.py tests validation/gen-skill-handbook.py validation/skill-lint.py validation/validate-payloads.py validation/validate-testcases.py validation/validate-contracts.py
```
