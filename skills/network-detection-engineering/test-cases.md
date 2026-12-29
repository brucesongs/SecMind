# Network Detection Engineering Test Cases

| ID | Objective | Steps | Expected Result | Limitation |
|---|---|---|---|---|
| NDE-001 | Validate sensor coverage | Send controlled traffic through each monitored boundary | Traffic appears in the expected sensor | Out-of-band paths may not be visible |
| NDE-002 | Validate zone enrichment | Classify a controlled flow by source and destination zone | Zone fields are correct | Requires accurate asset inventory |
| NDE-003 | Validate discovery detection | Run controlled port enumeration in a test network | Rule fires and includes source asset context | Thresholds must be tuned to environment |
| NDE-004 | Validate lateral movement detection | Attempt management protocol from user zone | Rule fires and identifies protocol and zone | Approved administrative use must be labeled |
| NDE-005 | Validate segmentation control | Attempt a denied zone crossing in staging | Flow is blocked and logged | Production rollback must be tested |
| NDE-006 | Validate exfiltration detection | Transfer a controlled high-volume dataset to a test destination | Metadata signal fires | Encrypted payload remains uninspected |
| NDE-007 | Validate VPN detection | Generate two geographically implausible logins | Session is challenged or revoked | Geolocation is approximate |
| NDE-008 | Validate benign baseline | Run representative normal workload | No high-severity alert fires | Baseline must cover change windows |
| NDE-009 | Validate rule lifecycle | Change threshold and deploy through CI | Rule version and tests are updated | Historical alerts may need reprocessing |
| NDE-010 | Validate response path | Trigger a test rule and follow the runbook | Owner receives alert and records disposition | Requires on-call integration |
