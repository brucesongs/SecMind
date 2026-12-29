# API Abuse Detection Test Cases

| ID | Objective | Steps | Expected Result | Limitation |
|---|---|---|---|---|
| AAD-001 | Validate authentication telemetry | Generate failed and successful authentication requests | Both outcomes are logged with identity and decision | Token issuer must be integrated |
| AAD-002 | Validate credential stuffing detection | Replay a controlled failure burst across test accounts | Detection fires only for the abuse pattern | Shared source false positives require review |
| AAD-003 | Validate token replay detection | Use one test token from distinct network contexts | Replay signal fires and token can be revoked | Network context may be unavailable for some clients |
| AAD-004 | Validate object authorization detection | Request sequential denied object identifiers | Enumeration signal fires | Object naming pattern must be present |
| AAD-005 | Validate GraphQL complexity control | Submit deep and shallow test queries | Deep query is rejected; shallow query succeeds | Resolver cost requires schema-specific policy |
| AAD-006 | Validate rate-limit evasion detection | Distribute a controlled request pattern across sources | Correlated abuse is detected | Source attribution depends on proxy header trust |
| AAD-007 | Validate false-positive review | Run the negative sample for one week | No action is taken on legitimate clients | Baseline must be representative |
| AAD-008 | Validate evidence completeness | Trigger one detection and inspect the record | All required fields and rule version are present | Sensitive payloads should not be stored |
| AAD-009 | Validate response action | Revoke a test token after detection | Token becomes unusable and action is audited | Emergency revocation may affect production clients |
| AAD-010 | Validate regression | Change a threshold and rerun positive and negative tests | Rule behavior changes only for the intended class | Historical data may need reprocessing |
