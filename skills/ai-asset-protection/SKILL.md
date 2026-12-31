---
name: ai-asset-protection
description: Review AI endpoint ownership, token budgets and usage monitoring for one tenant and time window.
origin: secmind-defense
version: 0.2.0.2
compatibility: '>=0.2.0'
metadata:
  domain: defense-detection
  category: defensive-engineering
  last_reviewed: '2026-12-31'
allowed-tools:
- Read
secmind_contract:
  layer: skill
  track: blue
  status: review
  risk_level: medium
  authorization: read-only
  owner: SecMind Capability Team
  limitations:
  - Billing alerts are not evidence of a hard cap. Numeric token limits are local policy, not OWASP defaults.
  - Use sanitized observations only. No production access.
  validation:
  - python3 validation/skill-lint.py --skill ai-asset-protection
  - python3 validation/validate-payloads.py --skill ai-asset-protection
  - python3 validation/validate-testcases.py --skill ai-asset-protection
  - PYTHONPATH=src python3 -m unittest tests.test_defense_reviews
  dependencies:
  - knowledge:inference-limits
  contract_compliant: true
---

# AI inference quota protection

## Summary

Review AI endpoint ownership, token budgets and usage monitoring for one tenant and time window. The decision concerns only the supplied scope and revision.

## Core Tools

Read approved exports locally. Request `knowledge:inference-limits` independently; check its source date and scope before applying the guidance. Never submit raw records or customer identifiers.

## Methodology

1. **`asset_owner`** — Tie the approved model deployment, tenant, period and unit to a named budget owner.
2. **`quota_scope`** — Compare normalised token ceilings only for the same deployment and time window. A higher ceiling than approved fails.
3. **`enforced_limit`** — Check the supplied over-limit decision for a mandatory hard cap. Notification alone fails; absent records are unknown.
4. **`normal_use`** — Confirm normal work remains available and that budget events reach the accountable team.

## Practical Steps

1. Agree on a single scope, policy revision and evidence window with Model service and budget owners. Start with `review_controls` using name `ai-asset-protection` and an empty observations object to list mandatory checks.
2. Correlate the approved baseline, a positive observation and the boundary observation. Label each documented match `pass`, contradiction `fail` or incomplete comparison `unknown`.
3. For `enforced_limit` the following direct signals are also accepted: `cap_applied` (pass), `alert_only` (fail), `decision_unavailable` (unknown). Never use these signals for another field.
4. A confirmed failure takes precedence over missing evidence. Do not sign off on unknowns. Keep evidence references locally, keyed to the request ID. A pass is not authorization to change systems.

## Defense Triple

### Defense Perspective

A request count alone does not bound the cost of an inference workload.

## Detection Methods

Compare the scope and version of each supplied record with the approved baseline. A missing decision is not a negative observation. Escalate observed differences to Model service and budget owners.

## Defense Evasion Techniques

Coverage limitations only: Billing alerts are not evidence of a hard cap. Numeric token limits are local policy, not OWASP defaults.

## Response and regression

Request owner review of the effective limit and cost notification path. Verify ordinary work remains available. Repeat the same positive and boundary checks on one updated revision. The host retains responsibility for any action.

See [synthetic cases](test-cases.md), [fixtures](payloads.md) and [handoff](guides/handoff.md).

## Source and interpretation

OWASP API4:2023 Unrestricted Resource Consumption: https://api-security.owasp.org/editions/2023/en/0xa4-unrestricted-resource-consumption/

The checklist, local signal names and review policy are SecMind interpretations, not publisher certification. Reviewed 2026-12-31.
