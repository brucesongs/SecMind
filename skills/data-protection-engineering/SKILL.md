---
name: data-protection-engineering
description: Review permitted log fields, minimization, transfer scope and retention for a sanitized telemetry export.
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
  - Approved field names alone do not establish that free text is free of sensitive data. This is not a legal assessment.
  - Use sanitized observations only. No production access.
  validation:
  - python3 validation/skill-lint.py --skill data-protection-engineering
  - python3 validation/validate-payloads.py --skill data-protection-engineering
  - python3 validation/validate-testcases.py --skill data-protection-engineering
  - PYTHONPATH=src python3 -m unittest tests.test_defense_reviews
  dependencies:
  - knowledge:telemetry-minimization
  contract_compliant: true
---

# Data protection for exported telemetry

## Summary

Review permitted log fields, minimization, transfer scope and retention for a sanitized telemetry export. The decision concerns only the supplied scope and revision.

## Core Tools

Read approved exports locally. Request `knowledge:telemetry-minimization` independently; check its source date and scope before applying the guidance. Never submit raw records or customer identifiers.

## Methodology

1. **`field_scope`** — Match required and permitted field identifiers to the specific destination and purpose.
2. **`redaction`** — Confirm the approved synthetic redaction report covers nested and free text values. Unmasked sensitive content fails.
3. **`usefulness`** — Confirm that event type and a safe correlation reference survive redaction.
4. **`lifecycle`** — Confirm authorized recipients, transfer protection, retention window and disposal evidence for the export.

## Practical Steps

1. Agree on a single scope, policy revision and evidence window with Privacy and observability owners. Start with `review_controls` using name `data-protection-engineering` and an empty observations object to list mandatory checks.
2. Correlate the approved baseline, a positive observation and the boundary observation. Label each documented match `pass`, contradiction `fail` or incomplete comparison `unknown`.
3. For `redaction` the following direct signals are also accepted: `masked_fixture` (pass), `unmasked_fixture` (fail), `sample_missing` (unknown). Never use these signals for another field.
4. A confirmed failure takes precedence over missing evidence. Do not sign off on unknowns. Keep evidence references locally, keyed to the request ID. A pass is not authorization to change systems.

## Defense Triple

### Defense Perspective

Sensitive data may reach an unnecessary recipient through operational logs.

## Detection Methods

Compare the scope and version of each supplied record with the approved baseline. A missing decision is not a negative observation. Escalate observed differences to Privacy and observability owners.

## Defense Evasion Techniques

Coverage limitations only: Approved field names alone do not establish that free text is free of sensitive data. This is not a legal assessment.

## Response and regression

Ask the owner to limit the export, check affected recipients and validate the corrected redaction policy. Repeat the same positive and boundary checks on one updated revision. The host retains responsibility for any action.

See [synthetic cases](test-cases.md), [fixtures](payloads.md) and [handoff](guides/handoff.md).

## Source and interpretation

OWASP Logging Cheat Sheet: Data to exclude and protection: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html

The checklist, local signal names and review policy are SecMind interpretations, not publisher certification. Reviewed 2026-12-31.
