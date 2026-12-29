# Identity Control Matrix

| Identity class | Primary control | Detection | Validation |
|---|---|---|---|
| Workforce | Phishing-resistant MFA and lifecycle automation | Authentication anomaly | Policy and negative login test |
| Administrator | Just-in-time elevation and approval | Privilege anomaly | Elevation and revocation test |
| Service | Short-lived credential and no interactive login | Credential misuse | Interactive login denial test |
| Machine | Workload identity and least privilege | Token scope anomaly | Scope reduction test |
| Certificate | Restricted template enrollment | Issuance anomaly | Unauthorized enrollment test |
| External | Scoped federation and access review | Trust change anomaly | Access review and expiry test |
| Emergency | Separate break-glass identity with alerting | Emergency use alert | Monitored use test |
