---
name: identity-governance-hardening
description: Defensive engineering skill for hardening identity lifecycle, authentication, privileged access, certificate trust, service accounts, delegation, and identity governance with measurable controls and audit evidence across workforce, cloud, and machine identities.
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
  mitre: "T1078 Valid Accounts; T1098 Account Manipulation; T1552 Unsecured Credentials; T1136 Create Account; T1484 Domain Policy Modification"
  last_reviewed: "2026-12-29"
secmind_contract:
  layer: skill
  track: blue
  status: review
  risk_level: medium
  authorization: read-only
  owner: SecMind Capability Team
  limitations:
    - "Identity governance requires authoritative ownership and reliable joiner-mover-leaver data."
    - "Privileged access changes can disrupt emergency operations if rollback is not tested."
    - "Certificate and delegation controls are environment-specific."
  validation:
    - "PYTHONPATH=src python3 -m unittest tests.test_secmind_capability_registry"
    - "python3 validation/skill-lint.py --skill identity-governance-hardening"
  dependencies:
    - "skill:ad-cs-abuse"
    - "skill:identity-provider-attack"
    - "skill:pam-privilege-attack"
  contract_compliant: true
---

# Identity Governance Hardening

## Summary

This skill hardens the identity control plane that attackers most often reuse: workforce accounts, privileged accounts, service accounts, machine identities, certificates, and delegation paths. It treats identity as a governed lifecycle rather than a collection of one-time settings.

The skill is paired with identity attacks such as AD Certificate Services abuse, identity provider attack, and privileged access management attack. Every hardening control must state the identity class it protects, the attack path it blocks, and the evidence that proves it works.

## Core Tools

- Identity provider and directory audit logs
- Privileged access management system
- Certificate authority and certificate template inventory
- Service account and workload identity inventory
- Access reviews and ownership records
- Authentication policy engine
- Joiner-mover-leaver automation
- SIEM and identity analytics

## Methodology

1. **Inventory identity classes.** Separate workforce, administrator, service, machine, external, emergency, and certificate identities.
2. **Assign ownership.** Every identity needs an accountable owner and lifecycle state.
3. **Define lifecycle states.** Requested, active, privileged, dormant, disabled, and deleted must be explicit.
4. **Harden authentication.** Apply phishing-resistant MFA, session policy, and credential policy according to identity class.
5. **Constrain privilege.** Use just-in-time elevation, approval, time limits, and audit.
6. **Protect service and machine identities.** Use short-lived credentials, workload identity, least privilege, and rotation.
7. **Govern certificates and delegation.** Restrict template enrollment, issuance, renewal, and delegation scope.
8. **Detect anomalies.** Watch lifecycle changes, authentication anomalies, privilege escalation, and dormant account reactivation.
9. **Review access.** Schedule access reviews for privileged and external identities.
10. **Retire identities.** Disable first, preserve evidence, then delete only after retention requirements are met.

## Practical Steps

1. Export the identity inventory and classify each identity by class, owner, and environment.
2. Identify accounts with permanent privileged membership and convert them to eligible just-in-time roles where feasible.
3. Verify that privileged elevation records include requester, approver, scope, duration, and result.
4. Enforce phishing-resistant MFA for administrators and other high-risk identities.
5. Review dormant accounts and define an automatic disable policy.
6. Inventory service accounts and replace long-lived secrets with short-lived credentials where supported.
7. Review certificate templates for dangerous enrollment permissions, exportable keys, and overly broad EKUs.
8. Restrict OAuth and delegation scopes to the minimum required by each workload.
9. Test emergency access separately from routine privileged access.
10. Correlate identity changes with authentication and downstream resource access.

## Defense Triple

### Defense Perspective

The defensive objective is to make stolen or forged identities less useful. Controls must preserve emergency operability and ordinary workforce productivity while reducing permanent privilege and unmanaged trust.

## Detection Methods

- Account lifecycle anomalies: new privileged account, unexpected group change, dormant account reactivation
- Authentication anomalies: MFA fatigue, impossible travel, token replay, and abnormal client
- Privilege anomalies: unscheduled elevation, approval bypass, and out-of-scope target access
- Credential anomalies: secret use without rotation, service account interactive login, and credential export
- Certificate anomalies: unexpected template enrollment, issuance to unusual requester, and renewal path change
- Delegation anomalies: new OAuth grant, expanded scope, and service-to-service trust change

## Defense Evasion Techniques

Attackers may use valid credentials, approved remote access, dormant accounts, certificate renewal paths, or existing OAuth grants rather than creating new artifacts. Detection must therefore include lifecycle state, ownership, and normal access baselines.

## Evidence Requirements

- Identity identifier and class
- Lifecycle state and owner
- Authentication or authorization decision
- Change requester, approver, and timestamp
- Privilege scope and duration
- Certificate template or delegation reference
- Validation result
- Residual limitation

## Limitations

Identity governance is not solved by a single control. Partial directory integration, unowned service accounts, external identity trust, and emergency access exceptions can leave residual paths.
