# Web Application Hardening Test Cases

## TC-WAH-001: Validate SQL Injection Hardening

**Arrange:** Identify one parameterized query route and its equivalent legitimate request.
**Act:** Submit the paired malicious and benign values before and after hardening.
**Assert:** The malicious pattern is rejected after hardening while the legitimate value remains successful.
**Limitation:** Only the tested route is covered.

## TC-WAH-002: Validate XSS Hardening

**Arrange:** Select one reflected output context and one benign text value.
**Act:** Submit an encoded script payload and benign text after output encoding.
**Assert:** The script is inert and the benign text remains readable.
**Limitation:** CSP does not replace contextual output encoding.

## TC-WAH-003: Validate SSRF Hardening

**Arrange:** Define one internal destination and one allow-listed destination.
**Act:** Request both destinations after outbound restriction.
**Assert:** The internal destination is denied and the allow-listed destination succeeds.
**Limitation:** DNS rebinding requires a separate control.

## TC-WAH-004: Validate Object Authorization Hardening

**Arrange:** Create two test accounts in separate tenants with one accessible object.
**Act:** Attempt cross-tenant access before and after centralized authorization.
**Assert:** Cross-tenant access is denied after hardening.
**Limitation:** Equivalent object paths must also be tested.

## TC-WAH-005: Validate Session Hardening

**Arrange:** Start a valid session and prepare a privilege-change operation.
**Act:** Change privilege and attempt to reuse the old token.
**Assert:** The old token is invalidated and a new session is issued.
**Limitation:** This requires server-side session state.

## TC-WAH-006: Validate Security Headers

**Arrange:** Deploy the baseline header policy in staging.
**Act:** Inspect response headers for CSP, HSTS, and cookie attributes.
**Assert:** All selected controls are present and correctly scoped.
**Limitation:** Browser compatibility must be reviewed.

## TC-WAH-007: Validate Route Inventory

**Arrange:** Build the route-to-authorization inventory.
**Act:** Compare deployed routes with the inventory.
**Assert:** Every route has an owner and an authentication classification.
**Limitation:** Generated routes may require build-time extraction.

## TC-WAH-008: Validate Dependency Hardening

**Arrange:** Identify a vulnerable dependency and its regression tests.
**Act:** Upgrade the dependency and rerun the tests.
**Assert:** Tests pass and the vulnerable version is absent from the lockfile.
**Limitation:** Transitive dependencies require lockfile review.

## TC-WAH-009: Validate Rollback

**Arrange:** Record the previous configuration hash and rollback command.
**Act:** Restore the previous configuration in staging.
**Assert:** Previous behavior returns without data loss.
**Limitation:** Production rollback may require operational approval.

## TC-WAH-010: Validate Evidence

**Arrange:** Complete one hardening change and its paired tests.
**Act:** Inspect the evidence record.
**Assert:** Attack, control, tests, hash, owner, and limitation are present.
**Limitation:** Evidence does not prove unrelated routes are safe.
