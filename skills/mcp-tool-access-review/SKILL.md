---
name: mcp-tool-access-review
description: Check whether an MCP document reader is restricted to the approved operations and project data, independently of readOnlyHint.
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
  - A read-only annotation alone says nothing about which records are visible. This review cannot inspect the remote service.
  - Requires sanitized reports from the approved scope; this is not a live assessment.
  validation:
  - python3 validation/skill-lint.py --skill mcp-tool-access-review
  - python3 validation/validate-payloads.py --skill mcp-tool-access-review
  - python3 validation/validate-testcases.py --skill mcp-tool-access-review
  - PYTHONPATH=src python3 -m unittest tests.test_defense_reviews
  dependencies:
  - knowledge:mcp-read-scope
  contract_compliant: true
---

# MCP tool and data scope review

## Summary

Check whether an MCP document reader is restricted to the approved operations and project data, independently of readOnlyHint. Use this at an approval gate or after a policy change.

## Core Tools

Read sanitized policy snapshots, test decisions and approval records supplied by the owner. No live queries or changes. `review_controls` evaluates the checklist in `review.json`; it does not collect evidence.

## Methodology

1. **`effective_scope`** — Compare the approved operation and project set with the effective backend grant, not the tool label. A broader grant fails.
2. **`authorized_read`** — Confirm the approved synthetic project returned precisely the expected fixture under the agreed role. An empty success is not evidence.
3. **`excluded_read`** — For the same role, verify an explicit policy denial and no data for an excluded synthetic project. A timeout is unknown.
4. **`version_match`** — Compare the two decisions on a single policy revision, connector build and role. Different revisions mean unknown, not a clean comparison.

## Practical Steps

1. Agree on one intended boundary and one release revision with **Data owner and MCP integration team**. Use only approved synthetic fixture reports. Exclude raw identifiers, tokens and customer content.
2. Mark each check `pass` only for direct, current evidence, `fail` for a confirmed mismatch, `unknown` for ambiguous or missing observations. Keep the evidence references with the reviewer, not in the request.
3. Supply the skill name and the check map as `observations` to `review_controls`. Missing checks never pass. If any fail, hold; otherwise incomplete evidence needs review. A complete pass applies only to the selected snapshot.
4. Record scope, policy revision, sanitized evidence references, decision, reviewer and next review date in the approved local change record. Do not release solely on an automated verdict.

## Recorded outcome

For `excluded_read` the evaluator also accepts these local observation codes: `denied_no_content` (pass), `returned_content` (fail), `timeout` (unknown). Supply one code instead of a label, never raw evidence. The rule applies only to this field.

## Defense Triple

### Defense Perspective

Unintended project visibility or loss of approved access.

## Detection Methods

Compare the control decisions above against the previous approved revision. Escalate any newly failing control. A missing report is a coverage gap, not proof of a violation.

## Defense Evasion Techniques

Coverage limitations only: A read-only annotation alone says nothing about which records are visible. This review cannot inspect the remote service.

## Interpretation boundary

Only a readOnlyHint is available. Record effective_scope as unknown even if the label is true.

## Response and regression

Ask the owner to suspend promotion of the affected binding; narrow the downstream grant and repeat both reads on the same policy revision. Preserve the last accepted baseline and require the owner to approve any actual changes. See [fixtures](payloads.md) and [review cases](test-cases.md) and [handoff](guides/handoff.md).

## Source boundaries

Read `knowledge:mcp-read-scope` separately under its own authorization. These checks are a local decision aid, not normative certification criteria. Source review: 2026-12-31.

- https://modelcontextprotocol.io/specification/2025-11-25/schema#toolannotations
- https://owasp.org/www-project-top-10-for-large-language-model-applications/2_0_vulns/LLM06_ExcessiveAgency.html
