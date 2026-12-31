---
name: agent-identity-isolation
description: Review user delegation, workload identity boundaries and privilege lifetime for a scoped agent task.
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
  - This profile is for user-delegated work. Unattended service identities need their own policy. Display names do not authenticate a caller.
  - Requires sanitized reports from the approved scope; this is not a live assessment.
  validation:
  - python3 validation/skill-lint.py --skill agent-identity-isolation
  - python3 validation/validate-payloads.py --skill agent-identity-isolation
  - python3 validation/validate-testcases.py --skill agent-identity-isolation
  - PYTHONPATH=src python3 -m unittest tests.test_defense_reviews
  dependencies:
  - knowledge:mcp-read-scope
  contract_compliant: true
---

# Agent least privilege and identity isolation

## Summary

Review user delegation, workload identity boundaries and privilege lifetime for a scoped agent task. Use this at an approval gate or after a policy change.

## Core Tools

Read sanitized policy snapshots, test decisions and approval records supplied by the owner. No live queries or changes. `review_controls` evaluates the checklist in `review.json`; it does not collect evidence.

## Methodology

1. **`principal_binding`** — Correlate the authorized test subject, tenant and workload with the policy decision at each hand-off. Do not use a caller label as proof.
2. **`delegation_ceiling`** — Compare each downstream grant to the intersection of task, caller and tool limits; any expansion fails.
3. **`authorized_task`** — Confirm a permitted synthetic job completed under the intended principal without fallback to a pooled identity.
4. **`separate_principal`** — Verify a separately scoped synthetic principal received no grant to the first job and the authorization service recorded a denial.
5. **`expiry_enforced`** — Confirm the recorded decision after expiration or revocation is denial, including queued work. If clock or decision time is uncertain, report unknown.

## Practical Steps

1. Agree on one intended boundary and one release revision with **Identity platform owner**. Use only approved synthetic fixture reports. Exclude raw identifiers, tokens and customer content.
2. Mark each check `pass` only for direct, current evidence, `fail` for a confirmed mismatch, `unknown` for ambiguous or missing observations. Keep the evidence references with the reviewer, not in the request.
3. Supply the skill name and the check map as `observations` to `review_controls`. Missing checks never pass. If any fail, hold; otherwise incomplete evidence needs review. A complete pass applies only to the selected snapshot.
4. Record scope, policy revision, sanitized evidence references, decision, reviewer and next review date in the approved local change record. Do not release solely on an automated verdict.

## Recorded outcome

For `expiry_enforced` the evaluator also accepts these local observation codes: `revoked_and_denied` (pass), `grant_still_active` (fail), `decision_time_missing` (unknown). Supply one code instead of a label, never raw evidence. The rule applies only to this field.

## Defense Triple

### Defense Perspective

Delegated work inherits a broader service role or continues after authorization ends.

## Detection Methods

Compare the control decisions above against the previous approved revision. Escalate any newly failing control. A missing report is a coverage gap, not proof of a violation.

## Defense Evasion Techniques

Coverage limitations only: This profile is for user-delegated work. Unattended service identities need their own policy. Display names do not authenticate a caller.

## Interpretation boundary

A job passed under a pooled service identity. Mark authorized_task as fail even when the result looks correct.

## Response and regression

Request a hold on the affected delegation. Have the identity owner narrow role bindings, confirm revocation propagation and re-approve the specific task. Preserve the last accepted baseline and require the owner to approve any actual changes. See [fixtures](payloads.md) and [review cases](test-cases.md) and [handoff](guides/handoff.md).

## Source boundaries

Read `knowledge:mcp-read-scope` separately under its own authorization. These checks are a local decision aid, not normative certification criteria. Source review: 2026-12-31.

- https://owasp.org/www-project-top-10-for-large-language-model-applications/2_0_vulns/LLM06_ExcessiveAgency.html
- https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html
