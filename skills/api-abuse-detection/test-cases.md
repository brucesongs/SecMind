# API Abuse Detection Test Cases

## TC-AAD-001: Validate Authentication Telemetry

**Arrange:** Enable authentication decision logging for a test API.
**Act:** Generate one failed and one successful authentication request.
**Assert:** Both outcomes are logged with identity, route, status, and decision.
**Limitation:** Token issuer integration is required.

## TC-AAD-002: Validate Credential Stuffing Detection

**Arrange:** Configure a test threshold for failed authentication by source.
**Act:** Replay a controlled failure burst across test accounts.
**Assert:** The detection fires only for the abuse pattern.
**Limitation:** Shared infrastructure sources require manual review.

## TC-AAD-003: Validate Token Replay Detection

**Arrange:** Issue one test token and record its identifier.
**Act:** Use the token from distinct network contexts.
**Assert:** The replay signal fires and the token can be revoked.
**Limitation:** Network context may be unavailable for some clients.

## TC-AAD-004: Validate Object Authorization Detection

**Arrange:** Create sequential object identifiers with denied access.
**Act:** Request the identifiers from one test caller.
**Assert:** The enumeration signal fires with tenant and caller context.
**Limitation:** Object naming patterns must be present.

## TC-AAD-005: Validate GraphQL Complexity Control

**Arrange:** Define policy limits for query depth and resolver count.
**Act:** Submit one deep query and one shallow query.
**Assert:** The deep query is rejected and the shallow query succeeds.
**Limitation:** Resolver cost requires a schema-specific policy.

## TC-AAD-006: Validate Rate-Limit Evasion Detection

**Arrange:** Distribute a controlled request pattern across test sources.
**Act:** Correlate the pattern by caller identity and route.
**Assert:** The correlated abuse is detected without blocking the benign baseline.
**Limitation:** Source attribution depends on trusted proxy headers.

## TC-AAD-007: Validate False-Positive Review

**Arrange:** Collect one week of representative negative samples.
**Act:** Run the detection against the negative sample set.
**Assert:** No action is taken on legitimate clients.
**Limitation:** The baseline must be representative.

## TC-AAD-008: Validate Evidence Completeness

**Arrange:** Trigger one detection in a test environment.
**Act:** Inspect the stored detection record.
**Assert:** Required fields, rule version, and disposition are present.
**Limitation:** Sensitive payloads should not be stored.

## TC-AAD-009: Validate Response Action

**Arrange:** Issue a test token that can be safely revoked.
**Act:** Revoke the token after detection.
**Assert:** The token becomes unusable and the action is audited.
**Limitation:** Emergency revocation may affect production clients.

## TC-AAD-010: Validate Regression

**Arrange:** Record positive and negative samples for one rule.
**Act:** Change the threshold and rerun both samples.
**Assert:** Rule behavior changes only for the intended class.
**Limitation:** Historical data may need reprocessing.
