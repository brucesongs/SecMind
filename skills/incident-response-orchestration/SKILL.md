---
name: incident-response-orchestration
description: Assess a sanitized incident handoff for scope, ownership, recovery verification and follow-up. No workflow execution.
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
  - A closed ticket is not a service health signal. This profile never sends notifications or performs containment.
  - Use sanitized observations only. No production access.
  validation:
  - python3 validation/skill-lint.py --skill incident-response-orchestration
  - python3 validation/validate-payloads.py --skill incident-response-orchestration
  - python3 validation/validate-testcases.py --skill incident-response-orchestration
  - PYTHONPATH=src python3 -m unittest tests.test_defense_reviews
  dependencies:
  - knowledge:response-handoff
  contract_compliant: true
---

# Incident response handoff review

## Summary

Assess a sanitized incident handoff for scope, ownership, recovery verification and follow-up. No workflow execution. The decision concerns only the supplied scope and revision.

## Core Tools

Read approved exports locally. Request `knowledge:response-handoff` independently; check its source date and scope before applying the guidance. Never submit raw records or customer identifiers.

## Methodology

1. **`scope`** — Confirm affected service, decision owner, time range and approved record references.
2. **`response`** — Compare the documented response with the authorized plan and check any residual risk has a named owner.
3. **`recovery`** — Confirm restored business behavior and monitoring against the agreed baseline. Ticket status alone is insufficient.
4. **`follow_up`** — Check who accepted remaining work, when to revisit it and the conditions for reopening.

## Practical Steps

1. Agree on a single scope, policy revision and evidence window with Incident lead and service owner. Start with `review_controls` using name `incident-response-orchestration` and an empty observations object to list mandatory checks.
2. Correlate the approved baseline, a positive observation and the boundary observation. Label each documented match `pass`, contradiction `fail` or incomplete comparison `unknown`.
3. For `recovery` the following direct signals are also accepted: `baseline_verified` (pass), `health_regressed` (fail), `ticket_only` (unknown). Never use these signals for another field.
4. A confirmed failure takes precedence over missing evidence. Do not sign off on unknowns. Keep evidence references locally, keyed to the request ID. A pass is not authorization to change systems.

## Defense Triple

### Defense Perspective

An administrative closure can precede validated service recovery.

## Detection Methods

Compare the scope and version of each supplied record with the approved baseline. A missing decision is not a negative observation. Escalate observed differences to Incident lead and service owner.

## Defense Evasion Techniques

Coverage limitations only: A closed ticket is not a service health signal. This profile never sends notifications or performs containment.

## Response and regression

Refer missing decisions to the incident lead; request an independent service health comparison before closure. Repeat the same positive and boundary checks on one updated revision. The host retains responsibility for any action.

See [synthetic cases](test-cases.md), [fixtures](payloads.md) and [handoff](guides/handoff.md).

## Source and interpretation

NIST SP 800-61 Rev. 3 (April 2025): https://csrc.nist.gov/pubs/sp/800/61/r3/final

The checklist, local signal names and review policy are SecMind interpretations, not publisher certification. Reviewed 2026-12-31.
