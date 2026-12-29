---
name: api-abuse-detection
description: Defensive engineering skill for detecting API authentication abuse, authorization abuse, token replay, credential stuffing, rate-limit evasion, GraphQL complexity abuse, and abnormal service-to-service API traffic using structured logs, identity context, and regression-tested detections.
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
  mitre: "T1078 Valid Accounts; T1528 Steal Application Access Token; T1110 Brute Force; T1499 Endpoint Denial of Service"
  last_reviewed: "2026-12-29"
secmind_contract:
  layer: skill
  track: blue
  status: review
  risk_level: medium
  authorization: read-only
  owner: SecMind Capability Team
  limitations:
    - "Detection quality depends on complete API identity, tenant, route, and status logging."
    - "Rate and volume thresholds must be tuned per API and client population."
    - "Encrypted or externally terminated traffic can reduce available telemetry."
  validation:
    - "PYTHONPATH=src python3 -m unittest tests.test_secmind_capability_registry"
    - "python3 validation/skill-lint.py --skill api-abuse-detection"
  dependencies:
    - "skill:api-security"
    - "skill:api-auth-signing-bypass"
  contract_compliant: true
---

# API Abuse Detection

## Summary

This skill detects abusive API behavior while distinguishing it from legitimate high-volume automation. It uses identity, tenant, route, status, latency, token, and request-shape context to build detections that are specific enough to be actionable.

The skill is paired with offensive API security testing. Every detection should identify the paired attack technique it is intended to observe and the evidence needed to confirm or reject the hypothesis.

## Core Tools

- API gateway and reverse proxy logs
- Identity provider and token issuer logs
- Application audit logs
- SIEM or streaming analytics
- Schema and complexity validation telemetry
- Rate limit and quota telemetry
- Request tracing and correlation IDs

## Methodology

1. **Define normal API behavior.** Identify legitimate clients, authentication methods, route ownership, expected methods, status codes, and volume baselines.
2. **Attach identity context.** Every request should carry caller identity, tenant, token identifier, source network context, and route.
3. **Classify abuse signals.** Separate authentication abuse, authorization abuse, token abuse, request-shape abuse, and availability abuse.
4. **Build paired detections.** Each detection must have a positive sample, a negative sample, and an owner.
5. **Tune before enforcement.** Start with monitoring, then alerting, then blocking.
6. **Retain evidence.** Preserve request metadata, correlation ID, decision, and downstream impact.
7. **Review false positives.** A detection that cannot be explained to an application owner is not production-ready.

## Practical Steps

1. Inventory public and internal APIs, including generated clients and service-to-service endpoints.
2. Confirm that authentication failure, authorization failure, token validation, and rate-limit decisions are logged.
3. Baseline request rate, status rate, latency, payload size, and route distribution by client identity.
4. Detect repeated authentication failures by identity, source, and target account.
5. Detect token replay by token identifier, device or network context, and concurrent use.
6. Detect object-level authorization abuse through repeated denied object identifiers, cross-tenant identifiers, or tenant mismatch.
7. Detect GraphQL complexity abuse through query depth, resolver count, field duplication, and response size.
8. Detect rate-limit evasion through distributed source patterns, credential rotation, and slow request patterns.
9. Correlate API abuse with downstream service errors or resource exhaustion.
10. Convert confirmed abuse patterns into versioned detection rules with tests.

## Defense Triple

### Defense Perspective

The defensive objective is to protect API availability and data integrity without treating every high-volume client as malicious. Identity and tenant context are mandatory for accurate decisions.

## Detection Methods

- Authentication abuse: repeated failures, success after failure burst, and account spread from one source
- Token abuse: replay, scope mismatch, expiry anomaly, and impossible concurrency
- Authorization abuse: repeated object not found or forbidden responses, cross-tenant access attempts, and enumeration patterns
- Request-shape abuse: excessive GraphQL depth, duplicated fields, oversized payloads, and unusual method usage
- Availability abuse: queue growth, latency increase, downstream timeout, and error-rate spikes

## Defense Evasion Techniques

Attackers may distribute traffic across sources, rotate tokens, use legitimate client identifiers, slow requests, or abuse routes without obvious rate spikes. Correlating identity, route, object, and downstream impact reduces these blind spots.

## Evidence Requirements

- Correlation ID and timestamp
- Caller identity and tenant
- Route, method, and status
- Token identifier or authentication decision reference
- Detection rule version
- Human or automated disposition
- Downstream impact measurement

## Limitations

This skill does not replace API design review or authorization testing. Missing tenant context, external token issuance, or insufficient retention can make otherwise useful signals unusable.
