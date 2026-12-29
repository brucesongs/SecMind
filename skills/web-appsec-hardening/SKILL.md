---
name: web-appsec-hardening
description: Defensive engineering skill for reducing exploitable web application exposure through control mapping, secure configuration, regression testing, and evidence-based hardening across authentication, authorization, input handling, session management, and deployment boundaries.
origin: secmind-p0-defense-2026
version: "0.2.0.2"
compatibility: ">=0.1.0a2"
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash
metadata:
  domain: defense-detection
  category: defensive-engineering
  mitre: "T1190 Exploit Public-Facing Application; T1189 Drive-by Compromise; T1539 Steal Web Session Cookie"
  last_reviewed: "2026-12-29"
secmind_contract:
  layer: skill
  track: blue
  status: review
  risk_level: medium
  authorization: read-only
  owner: SecMind Capability Team
  limitations:
    - "Does not replace a context-specific application threat model."
    - "Control recommendations must be reviewed against business availability and browser compatibility before deployment."
    - "Static hardening checklists do not prove that all authorization paths are covered."
  validation:
    - "PYTHONPATH=src python3 -m unittest tests.test_secmind_capability_registry"
    - "python3 validation/skill-lint.py --skill web-appsec-hardening"
  dependencies:
    - "skill:web-sqli"
    - "skill:web-xss"
    - "skill:web-ssrf"
    - "skill:api-security"
  contract_compliant: true
---

# Web Application Hardening

## Summary

This skill turns web application security findings into a repeatable hardening workflow. It maps each finding to a control objective, selects a measurable mitigation, validates the mitigation with positive and negative tests, and records the residual risk. The skill is paired with offensive web skills such as SQL injection, cross-site scripting, server-side request forgery, and API testing.

The primary output is not a generic checklist. It is a control matrix that links each exposure to:

1. The attack technique it must resist
2. The hardening control selected
3. The validation evidence
4. The rollback or degradation plan
5. The residual limitation

## Core Tools

- Static analysis and dependency analysis
- Web application firewall and reverse proxy configuration
- Content Security Policy and security header evaluation
- Authentication and session policy review
- Automated regression test suite
- Deployment and rollback tooling
- Audit log and incident telemetry

## Methodology

1. **Define the trust boundary.** Identify the public entry point, authentication boundary, authorization boundary, service-to-service boundary, and data boundary.
2. **Map the exposure to an attack class.** Do not combine unrelated issues into one generic hardening action.
3. **Select the narrowest effective control.** Prefer fixing the root cause in code, then layer platform controls, then add monitoring.
4. **Make the control measurable.** Define one positive test that should fail before the change and pass after it, and one negative test that proves legitimate behavior still works.
5. **Deploy in stages.** Apply the change to a test environment, then a canary group, then the full deployment.
6. **Preserve rollback capability.** Record configuration hashes, previous settings, and rollback commands before applying changes.
7. **Capture evidence.** Store request and response samples, configuration diffs, test output, and timestamps.
8. **Review residual risk.** Explicitly state what the control does not protect against.

## Practical Steps

1. Build an application inventory that includes routes, authentication requirements, authorization requirements, data classes, and dependent services.
2. Classify each exposure against the attack skills listed in the dependencies.
3. For input-driven flaws, replace unsafe query construction, template reflection, or URL fetching with typed APIs and explicit allow-lists.
4. For authorization flaws, centralize object-level and function-level authorization checks; do not rely on client-side route hiding.
5. For session flaws, enforce server-side session invalidation, rotation after privilege change, secure cookie attributes, and short-lived tokens.
6. For deployment flaws, disable unused administrative interfaces, enforce TLS, isolate outbound network access, and apply least-privilege file permissions.
7. Add regression tests for each fixed path and each equivalent unaffected path.
8. Record the hardening result in the evidence store with a hash of the final configuration.
9. Monitor for bypass attempts after deployment.
10. Review the control matrix after each dependency, architecture, or deployment change.

## Defense Triple

### Defense Perspective

The defensive objective is to reduce exploitable conditions before an attacker reaches them, while preserving the application's intended behavior. Hardening is successful only when the attack path is blocked and legitimate traffic remains available.

## Detection Methods

- Authentication anomalies: impossible travel, repeated failed login, token replay, and privilege-change anomalies
- Authorization anomalies: object identifier enumeration, cross-tenant access attempts, and denied-but-repeated access
- Input handling anomalies: rejected malformed input, encoding anomalies, and repeated error responses
- Session anomalies: concurrent session bursts, token reuse, and logout failure
- Outbound request anomalies: unexpected destination hosts, internal address access, and unusual request frequency

## Defense Evasion Techniques

Attackers may bypass incomplete controls by using alternate routes, encodings, HTTP methods, proxy behavior, second-order storage, or trusted service-to-service calls. Detection must therefore cover the full route table and not only the originally reported endpoint.

## Evidence Requirements

For each hardening change, record:

- Finding identifier and paired attack technique
- Affected route, component, and trust boundary
- Configuration or code change
- Positive and negative test results
- Deployment timestamp and operator
- Rollback plan
- Residual limitation

## Limitations

This skill does not prove absence of vulnerability. It verifies that specific controls resist specific paired techniques. Architecture changes, new routes, and dependency updates can invalidate prior conclusions.
