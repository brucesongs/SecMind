# Cloud Posture Control Matrix Guide

This guide defines the minimum row structure used by `cloud-posture-hardening`.

## Required Fields

| Field | Requirement | Example |
|---|---|---|
| Finding ID | Stable local identifier | `CLOUD-001` |
| Attack class | One of identity, data, network, metadata, Kubernetes, or drift | `identity over-privilege` |
| Resource | Cloud provider resource identifier | named role, bucket, subnet, namespace, or node pool |
| Control | Enforceable setting or policy | action-scoped role, public-access block, admission rule |
| Enforcement point | Where the control is applied | IAM, storage service, firewall, API server admission |
| Positive test | Attack path that must fail | wildcard action denied |
| Negative test | Legitimate operation that must pass | named deploy action succeeds |
| Rollback | Prior artifact and restoration path | previous policy version and deployment job |
| Residual risk | What remains outside the control | cross-account trust not reviewed |

## Usage Rules

1. One finding can have more than one control, but each control needs its own row.
2. Do not mark a row closed when only an alert exists.
3. Do not apply a control without a negative test that proves required business behavior.
4. Do not accept an exception without owner, scope, justification, expiry, and compensating control.
5. Store the final artifact hash with the evidence record.
