# Cloud Posture Hardening Test Cases

## TC-CPH-001: Validate Account Boundary Inventory

**Arrange:** Define one test account or subscription with at least one workload and one cross-account trust.
**Act:** Generate the cloud boundary and resource inventory.
**Assert:** Account identifier, region, resource owner, and external trust are present.
**Limitation:** Shadow accounts not included in the source export remain untested.

## TC-CPH-002: Validate Least-Privilege Enforcement

**Arrange:** Select one over-privileged deployment role and one legitimate deployment operation.
**Act:** Replace the wildcard permission with action-scoped permission.
**Assert:** The wildcard action is denied and the legitimate deployment succeeds.
**Limitation:** Other role assignments require separate review.

## TC-CPH-003: Validate Storage Public-Access Guardrail

**Arrange:** Select one storage resource with a test object and an authorized reader.
**Act:** Block public access at the resource or account boundary.
**Assert:** Anonymous read is denied and authorized read succeeds.
**Limitation:** Replication and snapshot sharing require separate checks.

## TC-CPH-004: Validate Metadata Service Enforcement

**Arrange:** Prepare one workload that requires metadata and one unauthenticated test request.
**Act:** Enable required token controls and hop limits.
**Assert:** The unauthenticated request is denied and the application metadata request succeeds.
**Limitation:** Legacy clients may require a separate migration path.

## TC-CPH-005: Validate Network Boundary Control

**Arrange:** Identify one exposed management port and one required application route.
**Act:** Restrict the management path and preserve the application route.
**Assert:** The management connection is denied and the application route remains successful.
**Limitation:** Shared infrastructure may require flow-log review.

## TC-CPH-006: Validate Kubernetes Admission Control

**Arrange:** Define one unsafe pod specification and one approved pod specification.
**Act:** Enforce the admission policy.
**Assert:** The unsafe pod is rejected and the approved pod schedules successfully.
**Limitation:** Existing pods require admission migration or eviction.

## TC-CPH-007: Validate Kubernetes Network Policy

**Arrange:** Install a default-deny policy in one test namespace and identify an allowed service dependency.
**Act:** Apply a scoped allow policy for that dependency.
**Assert:** unrelated ingress and egress are denied while the allowed dependency remains reachable.
**Limitation:** Network policy behavior depends on the container network interface.

## TC-CPH-008: Validate Drift Detection

**Arrange:** Record the expected configuration hash for one control.
**Act:** Make an approved change and an unapproved local change in separate tests.
**Assert:** The unapproved change is reported as drift with actor and timestamp.
**Limitation:** The audit source must cover the changed resource.

## TC-CPH-009: Validate Rollback

**Arrange:** Save the previous configuration artifact and rollback command.
**Act:** Restore the previous configuration in the test environment.
**Assert:** The previous behavior returns and required data is retained.
**Limitation:** Production rollback may require operational approval.

## TC-CPH-010: Validate Evidence Completeness

**Arrange:** Complete one control change and paired tests.
**Act:** Inspect the stored evidence record.
**Assert:** Boundary, attack class, control, artifact hash, tests, owner, rollback, and limitation are present.
**Limitation:** Evidence does not prove unrelated cloud resources are compliant.

## TC-CPH-011: Validate Exception Governance

**Arrange:** Create one temporary exception with owner, scope, justification, and expiry.
**Act:** Apply the compensating control and run paired tests.
**Assert:** The exception is allowed only for the named scope and expires on the recorded date.
**Limitation:** Exceptions without automated expiry require manual review.
