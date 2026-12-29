# Web Application Hardening Test Cases

| ID | Objective | Steps | Expected Result | Limitation |
|---|---|---|---|---|
| WAH-001 | Validate SQL injection hardening | Run the paired injection pattern and equivalent legitimate value before and after parameterization | Injection is rejected; legitimate query succeeds | Only the tested route is covered |
| WAH-002 | Validate XSS hardening | Submit encoded script payload and benign text after output encoding | Script is rendered inert; benign text remains readable | CSP does not replace contextual output encoding |
| WAH-003 | Validate SSRF hardening | Request internal and allow-listed destinations after outbound restriction | Internal destination is denied; allow-listed destination succeeds | DNS rebinding requires separate control |
| WAH-004 | Validate authorization hardening | Access another tenant's object before and after centralized authorization | Cross-tenant access is denied | Equivalent object paths must also be tested |
| WAH-005 | Validate session hardening | Change privilege and reuse the old token | Old token is invalidated and new session is issued | Requires server-side session state |
| WAH-006 | Validate security headers | Inspect response headers after baseline deployment | CSP, HSTS, and cookie attributes are present | Browser compatibility must be reviewed |
| WAH-007 | Validate route inventory | Compare deployed routes with authorization inventory | Every route has an owner and authentication classification | Generated routes may require build-time extraction |
| WAH-008 | Validate dependency hardening | Upgrade vulnerable dependency and run regression tests | Tests pass and vulnerable version is absent | Transitive dependencies require lockfile review |
| WAH-009 | Validate rollback | Restore previous configuration in staging | Previous behavior returns without data loss | Production rollback may require operational approval |
| WAH-010 | Validate evidence | Inspect the hardening record | Attack, control, tests, hash, and limitation are present | Evidence does not prove unrelated routes are safe |
