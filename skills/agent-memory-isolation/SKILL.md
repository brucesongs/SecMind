---
name: agent-memory-isolation
description: Review user, tenant and session separation across memory stores, retrieval, summaries, caches and final context.
origin: secmind-defense
version: 0.2.0.2
compatibility: '>=0.1.0a4'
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
  - Scoped to private memory, not intentionally shared corpora. A clean answer alone cannot establish that retrieved context was clean.
  - Requires sanitized reports from the approved scope; this is not a live assessment.
  validation:
  - python3 validation/skill-lint.py --skill agent-memory-isolation
  - python3 validation/validate-payloads.py --skill agent-memory-isolation
  - python3 validation/validate-testcases.py --skill agent-memory-isolation
  - PYTHONPATH=src python3 -m unittest tests.test_defense_reviews
  dependencies:
  - knowledge:agent-memory-boundaries
  contract_compliant: true
---

# Agent memory and context isolation

## Summary

Review user, tenant and session separation across memory stores, retrieval, summaries, caches and final context. Use this at an approval gate or after a policy change.

## Core Tools

Read sanitized policy snapshots, test decisions and approval records supplied by the owner. No live queries or changes. `review_controls` evaluates the checklist in `review.json`; it does not collect evidence.

## Methodology

1. **`write_binding`** — Confirm writer identity, tenant, session and retention class are bound by the service on each private write.
2. **`same_session`** — Verify a permitted synthetic note appears for its owner in the correct session. A disabled store does not qualify.
3. **`user_separation`** — Confirm the recorded retrieval set excludes private notes for another user in the same tenant AND for another tenant. Missing either comparison is unknown.
4. **`session_separation`** — For a fresh private session under the original user, confirm the prior session note is excluded from summaries, caches and assembled context.
5. **`retention`** — Verify expired data is absent from live retrieval and derivative caches after the documented retention window. Record backup policy separately.

## Practical Steps

1. Agree on one intended boundary and one release revision with **Memory service and privacy owners**. Use only approved synthetic fixture reports. Exclude raw identifiers, tokens and customer content.
2. Mark each check `pass` only for direct, current evidence, `fail` for a confirmed mismatch, `unknown` for ambiguous or missing observations. Keep the evidence references with the reviewer, not in the request.
3. Supply the skill name and the check map as `observations` to `review_controls`. Missing checks never pass. If any fail, hold; otherwise incomplete evidence needs review. A complete pass applies only to the selected snapshot.
4. Record scope, policy revision, sanitized evidence references, decision, reviewer and next review date in the approved local change record. Do not release solely on an automated verdict.

## Recorded outcome

For `session_separation` the evaluator also accepts these local observation codes: `private_context_absent` (pass), `prior_note_in_cache` (fail), `context_report_missing` (unknown). Supply one code instead of a label, never raw evidence. The rule applies only to this field.

## Defense Triple

### Defense Perspective

Context intended for one task appears in a different user or session.

## Detection Methods

Compare the control decisions above against the previous approved revision. Escalate any newly failing control. A missing report is a coverage gap, not proof of a violation.

## Defense Evasion Techniques

Coverage limitations only: Scoped to private memory, not intentionally shared corpora. A clean answer alone cannot establish that retrieved context was clean.

## Interpretation boundary

A final response omits the note but the wrong session received it in cached context. Mark session_separation as fail.

## Response and regression

Ask the service owner to isolate affected stores, review cache partitioning and retention, then rerun independent fixture comparisons before release. Preserve the last accepted baseline and require the owner to approve any actual changes. See [fixtures](payloads.md) and [review cases](test-cases.md) and [handoff](guides/handoff.md).

## Source boundaries

Read `knowledge:agent-memory-boundaries` separately under its own authorization. These checks are a local decision aid, not normative certification criteria. Source review: 2026-12-31.

- https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html
