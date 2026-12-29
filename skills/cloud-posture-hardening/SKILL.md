---
name: cloud-posture-hardening
description: Defensive engineering skill for reducing cloud control-plane exposure through account and subscription inventory, identity least privilege, network and storage boundaries, metadata-service enforcement, Kubernetes policy hardening, and evidence-based regression validation.
origin: secmind-p0-defense-2026
version: "0.2.0.2"
compatibility: ">=0.1.0a2"
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash
metadata:
  domain: defense-detection
  category: defensive-engineering
  mitre: "T1078 Valid Accounts; T1580 Cloud Infrastructure Discovery; T1552 Unsecured Credentials; T1610 Deploy Container; T1613 Container and Resource Discovery"
  last_reviewed: "2026-12-29"
secmind_contract:
  layer: skill
  track: blue
  status: review
  risk_level: medium
  authorization: read-only
  owner: SecMind Capability Team
  limitations:
    - "Cloud provider defaults and service names change; every control must be tested in the target account or subscription."
    - "A posture policy that has not been enforced and regression-tested is only an intent, not a control."
    - "The skill does not replace a provider-specific architecture review or a workload threat model."
    - "Cross-account trusts, third-party SaaS grants, and managed service exceptions require separate review."
  validation:
    - "PYTHONPATH=src python3 -m unittest tests.test_secmind_capability_registry"
    - "python3 validation/skill-lint.py --skill cloud-posture-hardening"
    - "python3 validation/validate-payloads.py --skill cloud-posture-hardening"
    - "python3 validation/validate-testcases.py --skill cloud-posture-hardening"
  dependencies:
    - "skill:cloud-security"
    - "skill:cloud-identity-attack"
    - "skill:container-security"
    - "skill:kubernetes-attack"
    - "skill:cloud-native-vuln-research"
  contract_compliant: true
---

# Cloud Posture Hardening

## Summary

This skill turns cloud posture findings into a control closure workflow. It starts from an explicit cloud boundary, maps each finding to an identity, network, storage, metadata, workload, or orchestration control, then verifies the control with paired tests and records the residual risk.

The output is a cloud posture control matrix, not a generic checklist. Each row must identify the attack path, the control selected, the enforcement point, the paired positive and negative tests, the rollback path, and the remaining limitation.

## Scope and Preconditions

### In Scope

- Cloud account and subscription boundary discovery
- Workforce and workload identity least privilege
- Public storage and data-service exposure
- Virtual network, security group, private endpoint, and egress boundaries
- Instance metadata service enforcement
- Kubernetes admission, namespace, RBAC, runtime, and network policy
- Baseline drift detection and regression evidence

### Preconditions

1. A target cloud account or subscription identifier is defined.
2. Read-only collection credentials or audit exports are available.
3. Change approval and rollback ownership are assigned before any write operation.
4. A test workload or equivalent non-production environment exists for regression testing.
5. The provider and service model are recorded because control names differ across AWS, Azure, and GCP.

### Out of Scope

- Provider infrastructure compromise investigation
- Unapproved red-team testing
- Application logic review unrelated to cloud control-plane exposure
- Replacement for incident response or managed-service compromise handling

## Core Tools

- Cloud provider posture or security-findings APIs
- Identity and access management policy analyzers
- Infrastructure-as-code and policy-as-code repositories
- Kubernetes API server, admission controller, and audit log
- Storage public-access and encryption configuration checks
- Network reachability and private endpoint analysis
- Regression test automation and configuration diff tools
- Evidence store with configuration hashes and timestamps

## Methodology

1. **Define the cloud boundary.** Record provider, account or subscription, regions, workload ownership, and external trust boundaries. Do not treat a VPC, resource group, or project as the global boundary unless ownership proves it.
2. **Build a resource and identity inventory.** Separate workforce users, groups, roles, service accounts, workload identities, federated identities, and cross-account trusts.
3. **Classify exposures by attack path.** Use identity privilege, credential exposure, public data access, unrestricted network reachability, metadata abuse, container escape, and control-plane compromise as distinct classes.
4. **Map each exposure to one enforceable control.** Prefer the root-cause boundary: policy, resource configuration, network path, admission rule, or workload identity. Do not rely only on alerts when configuration can be fixed.
5. **Select the narrowest effective scope.** Apply least privilege to the named workload or role. Avoid account-wide changes when a resource-level or namespace-level control is sufficient.
6. **Define paired validation.** For each control, test one condition that must fail after enforcement and one equivalent legitimate operation that must continue to succeed.
7. **Enforce through a reviewable artifact.** Prefer infrastructure-as-code or policy-as-code over manual console changes. Record the artifact hash, version, and owner.
8. **Deploy in stages.** Apply to a test environment, then canary workload, then broader scope. Stop when the legitimate path breaks or rollback is unavailable.
9. **Detect drift.** Collect configuration snapshots and audit events that identify who changed the control, when, and from where.
10. **Record residual risk.** State exceptions, cross-account dependencies, managed-service limitations, and controls that were not enforced.

## Practical Steps

1. Export the account, subscription, or project inventory and assign each resource an owner.
2. Enumerate human and non-human identities, permanent privilege, privileged role assignments, and dormant accounts.
3. Analyze identity policies for wildcard actions, privilege escalation paths, unused permissions, and cross-account trust.
4. Review storage buckets, object stores, blob containers, databases, queues, and snapshots for public access, replication, encryption, retention, and snapshot exposure.
5. Review inbound network rules for unrestricted administrative ports and internet-facing management interfaces.
6. Review outbound paths for unrestricted egress, metadata-service reachability, and direct database or control-plane access.
7. Enforce instance metadata-service version requirements and token session controls where the workload supports them.
8. Review Kubernetes namespaces, RBAC, service account automount, pod security, admission policy, network policy, secret access, and privileged workloads.
9. Convert accepted remediations into versioned infrastructure or policy artifacts with owner and rollback.
10. Execute positive and negative regression tests in the test environment.
11. Deploy in stages and monitor authentication, authorization, network, and configuration-change events.
12. Record the final control matrix, artifact hashes, test output, owner, approval, and residual limitations.

## Decision Points

| Decision | Choose when | Reject when |
|---|---|---|
| Resource-level policy | One workload or resource is affected | A broad identity or organizational baseline is required |
| Organizational policy | The control must apply to future accounts or subscriptions | A single workload exception would weaken the baseline |
| Private endpoint | Service access should remain internal and auditable | Egress controls already provide equivalent control without cost or latency impact |
| Workload identity | The runtime supports short-lived credentials | A static key is required by an unmodifiable legacy workload |
| Admission controller | Kubernetes policy must block unsafe resources at creation | Post-deployment scanning is sufficient for reporting only |
| Exception with expiry | A business owner requires temporary access | The exception has no owner, scope, review date, or test evidence |

## Control Baseline

| Control family | Minimum baseline | Enforcement point | Validation focus |
|---|---|---|---|
| Identity | Least privilege, named owner, no permanent administrative role where JIT is supported | IAM / RBAC / workload identity | privilege escalation and legitimate operation |
| Data | No unowned public access; encryption and retention are defined | Storage or data service | anonymous read and authorized read |
| Network | No internet-reachable management interface; private or scoped service paths | Security group / firewall / private endpoint | denied public path and allowed business path |
| Metadata | Required metadata token controls and hop limit where supported | Instance or workload metadata service | unauthenticated request and application-required metadata read |
| Kubernetes | Namespace isolation, RBAC scope, no unsafe defaults, admission and network policy | API server and admission controller | unsafe pod rejection and approved workload scheduling |
| Drift | Configuration snapshot, audit trail, and alert on unauthorized change | Cloud audit / GitOps | unauthorized change detection and approved change tolerance |

## Defense Triple

### Defense Perspective

The defensive objective is to reduce cloud control-plane exposure while preserving required workload operation. A posture control is closed only when the attack path is blocked, the legitimate path remains available, and the configuration change is auditable and reversible.

## Detection Methods

- Identity: new privileged assignment, wildcard permission, dormant identity use, cross-account trust change, service-account interactive login
- Data: public-access setting change, anonymous read attempt, replication target change, snapshot sharing, encryption or retention change
- Network: broad inbound rule, administrative port exposure, unexpected route or peering, private-endpoint bypass
- Metadata: metadata request without required token, unusual IMDS path, credential retrieval from unmanaged source
- Kubernetes: unsafe admission event, service-account token use, privileged pod creation, RBAC escalation, policy deletion
- Drift: configuration hash change, deployment outside the reviewed artifact, audit identity mismatch, rollback without approval

## Defense Evasion Techniques

Attackers commonly use existing valid identities, approved administration channels, workload identities, or managed services rather than malware. Detection must therefore use ownership, lifecycle state, change source, resource scope, and normal access baseline. A cloud finding without an owner and change path cannot distinguish authorized change from attacker action.

## Response Path

1. Freeze further change in the affected scope if the control is being bypassed.
2. Identify the identity and source used for the change.
3. Reapply the versioned control artifact.
4. Re-run the paired positive and negative tests.
5. Rotate credentials or tokens if exposure cannot be ruled out.
6. Record the event, decision, evidence, and residual exception.

## Evidence Requirements

- Cloud boundary and resource identifier
- Control family and attack-path class
- Identity or workload affected
- Enforcement artifact, version, and hash
- Positive test command and result
- Negative test command and result
- Approval and rollback owner
- Deployment stage and timestamp
- Residual limitation and exception expiry if applicable

## Failure Modes

- The inventory misses a shadow account, subscription, project, region, or managed resource.
- A resource-level policy is correct but an organizational policy overrides it.
- A legitimate workload breaks because the control was applied without a paired negative test.
- Kubernetes policy is present but not enforced by an admission controller.
- The control is reverted manually outside GitOps or infrastructure-as-code.
- Detection exists but no owner can respond to the event.
- Cross-account or SaaS trust is not represented in the local policy inventory.

## Limitations

This skill does not prove that every cloud resource is secure. It verifies that selected controls are enforced and that representative attack paths are blocked. Provider-managed services, legacy static credentials, cross-account trust, and third-party integrations can retain residual risk even when the local baseline passes.

## Review Cadence

Run the full control matrix after cloud architecture changes, identity model changes, Kubernetes upgrades, new account creation, and quarterly access reviews. Re-run individual rows after every control exception or rollback.
