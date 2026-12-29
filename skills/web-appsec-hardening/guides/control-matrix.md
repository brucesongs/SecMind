# Web Application Hardening Control Matrix

| Exposure | Root control | Layered control | Detection | Validation |
|---|---|---|---|---|
| SQL injection | Parameterized query | Query allow-list | Database error and query anomaly | Paired malicious and benign request |
| XSS | Contextual output encoding | CSP | Script execution attempt logs | Encoded payload remains inert |
| SSRF | Explicit destination allow-list | Egress restriction | Unexpected outbound destination | Internal and allowed destination test |
| Broken object authorization | Centralized object authorization | Tenant isolation | Cross-tenant denial anomaly | Two-account differential test |
| Session fixation | Session rotation | Secure cookie attributes | Token reuse anomaly | Privilege-change reuse test |
| Misconfiguration | Remove unused interface | Deployment baseline scan | Administrative access anomaly | Route and configuration inventory |
