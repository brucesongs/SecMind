---
name: kubernetes-hardening
description: Assess Pod Security Admission enforcement and exceptions for one namespace from supplied records.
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
  - A workload template warning does not prove a Pod was rejected. This does not evaluate RBAC, runtime or network controls.
  - Use sanitized observations only. No production access.
  validation:
  - python3 validation/skill-lint.py --skill kubernetes-hardening
  - python3 validation/validate-payloads.py --skill kubernetes-hardening
  - python3 validation/validate-testcases.py --skill kubernetes-hardening
  - PYTHONPATH=src python3 -m unittest tests.test_defense_reviews
  dependencies:
  - knowledge:pod-admission
  contract_compliant: true
---

# Kubernetes namespace admission review

## Summary

Assess Pod Security Admission enforcement and exceptions for one namespace from supplied records. The decision concerns only the supplied scope and revision.

## Core Tools

Read approved exports locally. Request `knowledge:pod-admission` independently; check its source date and scope before applying the guidance. Never submit raw records or customer identifiers.

## Methodology

1. **`policy_scope`** — Match namespace, effective policy level and version to the approved baseline. Treat unknown defaults as missing.
2. **`enforcement`** — Where blocking is required, compare the actual Pod admission decision to the expected rejection. A warning alone fails.
3. **`valid_workload`** — Verify the compliant fixture was admitted by that same revision, not merely accepted as a deployment template.
4. **`exceptions`** — Check approved exemption identities, scope and expiry; unexplained exceptions fail.

## Practical Steps

1. Agree on a single scope, policy revision and evidence window with Cluster policy owner. Start with `review_controls` using name `kubernetes-hardening` and an empty observations object to list mandatory checks.
2. Correlate the approved baseline, a positive observation and the boundary observation. Label each documented match `pass`, contradiction `fail` or incomplete comparison `unknown`.
3. For `enforcement` the following direct signals are also accepted: `pod_rejected` (pass), `warning_only` (fail), `missing_pod_decision` (unknown). Never use these signals for another field.
4. A confirmed failure takes precedence over missing evidence. Do not sign off on unknowns. Keep evidence references locally, keyed to the request ID. A pass is not authorization to change systems.

## Defense Triple

### Defense Perspective

Warnings alone can leave a required policy unenforced.

## Detection Methods

Compare the scope and version of each supplied record with the approved baseline. A missing decision is not a negative observation. Escalate observed differences to Cluster policy owner.

## Defense Evasion Techniques

Coverage limitations only: A workload template warning does not prove a Pod was rejected. This does not evaluate RBAC, runtime or network controls.

## Response and regression

Ask the owner to reconcile effective namespace policy, exemptions and approved workload requirements before changing enforcement. Repeat the same positive and boundary checks on one updated revision. The host retains responsibility for any action.

See [synthetic cases](test-cases.md), [fixtures](payloads.md) and [handoff](guides/handoff.md).

## Source and interpretation

Kubernetes: Pod Security Admission (stable since v1.25): https://kubernetes.io/docs/concepts/security/pod-security-admission/

The checklist, local signal names and review policy are SecMind interpretations, not publisher certification. Reviewed 2026-12-31.
