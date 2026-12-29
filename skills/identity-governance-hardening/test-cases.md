# Identity Governance Hardening Test Cases

| ID | Objective | Steps | Expected Result | Limitation |
|---|---|---|---|---|
| IGH-001 | Validate identity inventory | Export all identities and classify them | Every identity has class, owner, and lifecycle state | External identities may require federation data |
| IGH-002 | Validate MFA policy | Attempt administrator login without required MFA | Access is denied and decision is logged | Recovery paths must also be governed |
| IGH-003 | Validate just-in-time privilege | Request elevation through approved workflow | Privilege is time-bound and audited | Emergency paths require separate testing |
| IGH-004 | Validate privileged revocation | Let an elevation expire or revoke it early | Access no longer works and revocation is logged | Existing sessions may require forced termination |
| IGH-005 | Validate dormant account policy | Simulate an unused account beyond policy | Account moves to dormant and later disabled | Business exceptions need owner review |
| IGH-006 | Validate service account control | Attempt interactive login with a service account | Login is denied | Some legacy systems require exceptions |
| IGH-007 | Validate certificate template hardening | Attempt enrollment with a restricted template | Unauthorized requester is denied | Existing issued certificates must be reviewed |
| IGH-008 | Validate delegation scope | Request a workload token beyond required scope | Scope is reduced or denied | Existing grants require migration |
| IGH-009 | Validate emergency access | Use a break-glass account under monitored conditions | Access works, is alerted, and requires review | Account must remain separate from routine admin |
| IGH-010 | Validate audit correlation | Correlate identity change with later access | Change, approval, and access are linked | Requires synchronized clocks and identifiers |
