---
name: kubernetes-network-isolation
description: Review sanitized Kubernetes NetworkPolicy evidence for required Pod-to-Pod TCP isolation, independently of workload admission.
origin: secmind-defense
version: 0.2.0.2
compatibility: '>=0.3.0a1'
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
  - Only supplied observations for one declared Pod-to-Pod TCP boundary; no live tests or policy changes.
  - Not a decision about node traffic, host networking, service meshes, application identity or all cluster traffic.
  validation:
  - python3 validation/skill-lint.py --skill kubernetes-network-isolation
  - python3 validation/validate-payloads.py --skill kubernetes-network-isolation
  - python3 validation/validate-testcases.py --skill kubernetes-network-isolation
  - PYTHONPATH=src python3 -m unittest tests.test_defense_reviews
  - PYTHONPATH=src python3 -m unittest tests.test_network_isolation
  dependencies:
  - knowledge:network-policy-scope
  contract_compliant: true
---

# Kubernetes network isolation evidence review

## Summary

Review sanitized Kubernetes NetworkPolicy evidence for required Pod-to-Pod TCP isolation, independently of workload admission. Do not infer traffic isolation from a Pod admission decision. Use only an approved evidence snapshot; this profile makes no connections.

## Core Tools

Use `get_knowledge` with a separate `knowledge:network-policy-scope` grant, then `review_controls` for `kubernetes-network-isolation`. Read source deadlines before relying on the guidance. No kubeconfig, addresses, packet contents, raw logs or credentials are inputs.

## Methodology

1. **`scope_match`** — Correlate one approved Pod-to-Pod TCP flow, both endpoint selections and the same settled policy revision. A version mismatch is unknown.
2. **`provider_support`** — Require confirmation that the network implementation enforces NetworkPolicy. A confirmed unsupported implementation fails this required control.
3. **`source_egress`** — Compare effective source egress to the approved boundary, including every applicable policy and the direction’s isolation state.
4. **`destination_ingress`** — Separately compare the destination ingress allowance, including every applicable policy. Never infer ingress from egress.
5. **`allowed_flow`** — Confirm the approved synthetic business flow succeeded in the same scope and observation window.
6. **`excluded_flow`** — Require an exclusion decision attributable to the network control. A timeout, manifest or application refusal alone is inconclusive.

## Practical Steps

1. Agree on the allowed and excluded flows, affected workload, directions, protocol and policy version with the owner. Skip this profile for node or host-network paths.
2. Ask for a redacted summary of the effective policy set on each endpoint and existing decision records. Use the union of applicable permissions per direction. If a direction is unrestricted, compare that fact with the actual requirement rather than assuming an error.
3. Supply `pass`, `fail` or `unknown` for each control. Only `excluded_flow` also accepts `policy_denial`, `unexpected_delivery`, `timeout_only` and `manifest_only`. The last two mean unknown. An unrelated connection failure is not a policy decision.
4. Explicit failures take precedence over unknowns. Keep any missing items open. A pass is limited to this evidence window; it neither changes policy nor authorizes rollout.

## Defense Triple

### Defense Perspective

Workload admission and traffic isolation are separate decisions. Evidence for one cannot stand in for the other.

## Detection Methods

Compare recorded outcomes with the scoped allow and exclusion requirements. Flag unexpected delivery or a failed required business flow. Changing labels or policy revisions invalidates the comparison until rechecked.

## Defense Evasion Techniques

Coverage limits only: this assessment does not reason about non-TCP traffic, provider-specific controls or ongoing connections established before a policy change.

## Response and regression

Hold the affected assessment and request reconciliation of endpoint selections, effective policy sets and same-revision evidence from the network owner. After a policy change require a new snapshot for both outcomes, reviewed by Workload and cluster networking owners. See [handoff](guides/handoff.md), [examples](payloads.md) and [cases](test-cases.md).

## Source

Kubernetes Network Policies: https://kubernetes.io/docs/concepts/services-networking/network-policies/

The evidence rubric and signal vocabulary are local SecMind design choices. Reviewed 2026-12-31.
