# Identity Governance Hardening Test Cases

## TC-IGH-001: Validate Identity Inventory

**Arrange:** Export identities from the authoritative directory.
**Act:** Classify each identity by class, owner, and lifecycle state.
**Assert:** Every identity has a class, owner, and lifecycle state.
**Limitation:** External identities may require federation data.

## TC-IGH-002: Validate MFA Policy

**Arrange:** Configure the required MFA policy for administrators.
**Act:** Attempt administrator login without the required MFA method.
**Assert:** Access is denied and the decision is logged.
**Limitation:** Recovery paths must also be governed.

## TC-IGH-003: Validate Just-in-Time Privilege

**Arrange:** Configure an approvable privileged role.
**Act:** Request elevation through the approved workflow.
**Assert:** Privilege is time-bound, scoped, and audited.
**Limitation:** Emergency paths require separate testing.

## TC-IGH-004: Validate Privileged Revocation

**Arrange:** Grant one time-bound elevation.
**Act:** Let the elevation expire or revoke it early.
**Assert:** Access no longer works and revocation is logged.
**Limitation:** Existing sessions may require forced termination.

## TC-IGH-005: Validate Dormant Account Policy

**Arrange:** Create or identify an unused test account beyond policy.
**Act:** Apply the dormancy policy.
**Assert:** The account moves to dormant and later disabled.
**Limitation:** Business exceptions need owner review.

## TC-IGH-006: Validate Service Account Control

**Arrange:** Configure a service account with no interactive login.
**Act:** Attempt interactive login with the service account.
**Assert:** Interactive login is denied.
**Limitation:** Some legacy systems require exceptions.

## TC-IGH-007: Validate Certificate Template Hardening

**Arrange:** Restrict enrollment permissions on a test certificate template.
**Act:** Attempt enrollment as an unauthorized requester.
**Assert:** The request is denied and the decision is logged.
**Limitation:** Existing issued certificates must be reviewed.

## TC-IGH-008: Validate Delegation Scope

**Arrange:** Record the minimum required OAuth or service scope.
**Act:** Request a workload token beyond the required scope.
**Assert:** The scope is reduced or denied.
**Limitation:** Existing grants require migration.

## TC-IGH-009: Validate Emergency Access

**Arrange:** Configure a monitored break-glass identity.
**Act:** Use the identity under controlled conditions.
**Assert:** Access works, is alerted, and requires review.
**Limitation:** The account must remain separate from routine administration.

## TC-IGH-010: Validate Audit Correlation

**Arrange:** Make one identity change and one later resource access.
**Act:** Correlate the change, approval, and access records.
**Assert:** All records are linked by synchronized identifiers.
**Limitation:** This requires synchronized clocks and identifiers.
