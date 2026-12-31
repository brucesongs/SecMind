---
name: software-supply-chain-governance
description: Review a release candidate against an approved component inventory, independent provenance verification and promotion policy.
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
  - Review existing trusted verifier reports only. This does not validate signatures itself, certify SLSA levels or establish software safety.
  - Requires sanitized reports from the approved scope; this is not a live assessment.
  validation:
  - python3 validation/skill-lint.py --skill software-supply-chain-governance
  - python3 validation/validate-payloads.py --skill software-supply-chain-governance
  - python3 validation/validate-testcases.py --skill software-supply-chain-governance
  - PYTHONPATH=src python3 -m unittest tests.test_defense_reviews
  dependencies:
  - knowledge:release-provenance
  contract_compliant: true
---

# Software supply chain governance

## Summary

Review a release candidate against an approved component inventory, independent provenance verification and promotion policy. Use this at an approval gate or after a policy change.

## Core Tools

Read sanitized policy snapshots, test decisions and approval records supplied by the owner. No live queries or changes. `review_controls` evaluates the checklist in `review.json`; it does not collect evidence.

## Methodology

1. **`inventory`** — Match selected package identity, resolved dependency versions and source to the approved lockfile and change record. Reconcile each deviation.
2. **`subject_match`** — Confirm the trusted verifier bound the provenance subject to the exact candidate digest, not merely a version label.
3. **`trusted_builder`** — Require a successful independent verification of the envelope signature, provenance type and signer-builder pair against maintained trust policy. Missing verifier output is unknown.
4. **`build_inputs`** — Compare the canonical source, build type and external build parameters to release expectations. Reject unexplained inputs.
5. **`release_gate`** — Check the approved fixture passed and a mismatched fixture was held by the promotion gate; an advisory-only report is not enforcement.

## Practical Steps

1. Agree on one intended boundary and one release revision with **Release engineering and dependency owners**. Use only approved synthetic fixture reports. Exclude raw identifiers, tokens and customer content.
2. Mark each check `pass` only for direct, current evidence, `fail` for a confirmed mismatch, `unknown` for ambiguous or missing observations. Keep the evidence references with the reviewer, not in the request.
3. Supply the skill name and the check map as `observations` to `review_controls`. Missing checks never pass. If any fail, hold; otherwise incomplete evidence needs review. A complete pass applies only to the selected snapshot.
4. Record scope, policy revision, sanitized evidence references, decision, reviewer and next review date in the approved local change record. Do not release solely on an automated verdict.

## Recorded outcome

For `subject_match` the evaluator also accepts these local observation codes: `verified_digest_match` (pass), `different_digest` (fail), `no_verifier_report` (unknown). Supply one code instead of a label, never raw evidence. The rule applies only to this field.

## Defense Triple

### Defense Perspective

An unapproved build or dependency enters a release despite a familiar package name.

## Detection Methods

Compare the control decisions above against the previous approved revision. Escalate any newly failing control. A missing report is a coverage gap, not proof of a violation.

## Defense Evasion Techniques

Coverage limitations only: Review existing trusted verifier reports only. This does not validate signatures itself, certify SLSA levels or establish software safety.

## Interpretation boundary

A version matches but the verification report names a different artifact digest. Mark subject_match as fail.

## Response and regression

Recommend holding promotion, obtaining a corrected inventory and independent verifier verdict, and retaining the last approved artifact pending a new review. Preserve the last accepted baseline and require the owner to approve any actual changes. See [fixtures](payloads.md) and [review cases](test-cases.md) and [handoff](guides/handoff.md).

## Source boundaries

Read `knowledge:release-provenance` separately under its own authorization. These checks are a local decision aid, not normative certification criteria. Source review: 2026-12-31.

- https://slsa.dev/spec/v1.2/verifying-artifacts
