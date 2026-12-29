# SecMind Capability Contract Implementation

> Status: first implementation | Date: 2026-12-29

## 1. Implemented Modules

| Module | Responsibility |
|---|---|
| `src/secmind/capability_contract.py` | Typed common contract and validation |
| `src/secmind/capability_registry.py` | Contract-aware capability inventory |
| `src/secmind/mcp_server.py` | MCP input/output schemas, permissions, and audit |
| `src/secmind/mcp_security.py` | Permission policy and audit records |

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
- `description`
- `last_reviewed`

## 3. Current Contract State

| Metric | Count |
|---|---:|
| Total skills | 152 |
| Explicit contract-complete skills | 4 |
| Legacy imported skills with derived draft contracts | 148 |

The four contract-complete P0 blue skills are:

- `web-appsec-hardening`
- `api-abuse-detection`
- `network-detection-engineering`
- `identity-governance-hardening`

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

The MCP registry now returns contract metadata through `get_skill` and inventory statistics through `capability_inventory`. Tool definitions expose both input and output schemas.

## 6. Limitations

1. Only the SKILL layer is currently represented in the registry.
2. Legacy skills still need per-skill contract review.
3. Contract compliance is metadata-based and does not replace execution testing.
4. Dependencies are declared but dependency resolution is not yet implemented.

## 7. Validation Commands

```bash
PYTHONPATH=src python3 -m unittest tests.test_secmind_capability_registry tests.test_secmind_mcp_server
PYTHONPATH=src python3 scripts/build_capability_inventory.py
python3 validation/skill-lint.py
ruff check src/secmind scripts/build_capability_inventory.py tests/test_secmind_capability_registry.py
```
