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
| Total skills | 153 |
| Explicit contract-complete skills | 9 |
| Legacy imported skills with derived draft contracts | 144 |
| Validated Tool manifests | 1 |
| MCP capabilities | 1 |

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

The first five are defensive P0 skills. The remaining four are reviewed high-value imports selected to cover cloud, container, agent-plugin integrity, and Kubernetes attack paths.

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

- 153 SKILL records
- 1 validated Tool manifest
- 1 built-in MCP capability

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

1. Only one Tool manifest exists; the Tools layer is not yet a broad tool registry.
2. The Tool contract validates a manifest, but the MCP server does not execute or sandbox the declared command.
3. Dependency resolution checks references, cycles, contract state, and version compatibility; it does not install packages or verify artifact provenance.
4. Legacy skills still need individual contract and execution review.
5. Contract compliance is metadata-based and does not replace execution testing.

## 8. Validation Commands

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
PYTHONPATH=src python3 scripts/build_capability_inventory.py
PYTHONPATH=src python3 validation/validate-contracts.py
python3 validation/skill-lint.py
ruff check src/secmind scripts/build_capability_inventory.py tests validation/gen-skill-handbook.py validation/skill-lint.py validation/validate-payloads.py validation/validate-testcases.py validation/validate-contracts.py
```
