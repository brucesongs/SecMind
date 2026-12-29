---
name: network-detection-engineering
description: Defensive engineering skill for designing, testing, and operating network detections and segmentation controls using Zeek, Suricata, NetFlow, firewall telemetry, identity context, and purple-team validation across perimeter, east-west, cloud, VPN, and egress boundaries.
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
  mitre: "T1046 Network Service Discovery; T1021 Remote Services; T1071 Application Layer Protocol; T1090 Proxy; T1133 External Remote Services"
  last_reviewed: "2026-12-29"
secmind_contract:
  layer: skill
  track: blue
  status: review
  risk_level: medium
  authorization: read-only
  owner: SecMind Capability Team
  limitations:
    - "Encrypted traffic limits payload-based inspection without controlled TLS termination."
    - "Network telemetry without asset and identity context is often ambiguous."
    - "Segmentation controls require change management and rollback testing."
  validation:
    - "PYTHONPATH=src python3 -m unittest tests.test_secmind_capability_registry"
    - "python3 validation/skill-lint.py --skill network-detection-engineering"
  dependencies:
    - "skill:network-pentest"
    - "skill:network-sniffing-mitm"
    - "skill:vpn-attack"
  contract_compliant: true
---

# Network Detection Engineering

## Summary

This skill converts network attack techniques into tested detections and segmentation controls. It treats network security as an engineering discipline: collect the right telemetry, define normal behavior, write detections as code, validate them against known attack samples, and retire noisy rules.

The skill is paired with network penetration testing and VPN attack techniques. A detection is not complete until it has been exercised against a representative attack path and a representative benign workload.

## Core Tools

- Zeek or equivalent network metadata sensors
- Suricata or equivalent intrusion detection system
- NetFlow or IPFIX collectors
- Firewall and proxy logs
- VPN and remote access logs
- Asset inventory and identity mapping
- Cloud network flow logs
- SIEM or streaming analytics
- Detection-as-code repository and CI

## Methodology

1. **Map network zones.** Define perimeter, user, server, management, out-of-band, cloud, VPN, and egress zones.
2. **Inventory expected flows.** Record source, destination, port, protocol, business owner, and baseline volume.
3. **Attach asset context.** Enrich network telemetry with asset owner, environment, criticality, and identity.
4. **Design detections by attack objective.** Focus on discovery, lateral movement, tunneling, remote access, exfiltration, and protocol misuse.
5. **Prefer metadata over payload.** Flow size, direction, port, protocol, duration, and destination reputation often remain useful when traffic is encrypted.
6. **Write detections as code.** Version rules, schemas, tests, and deployment targets together.
7. **Test positive and negative cases.** Every rule must fire on a controlled attack sample and remain quiet on a benign baseline.
8. **Measure coverage and noise.** Track rule precision, recall where test data exists, and alert burden.
9. **Pair detection with response.** Define the action, owner, and escalation path.
10. **Retire or rewrite stale rules.** Do not leave unowned detections in production.

## Practical Steps

1. Build a zone model and identify traffic that crosses more than one trust boundary.
2. Verify clock synchronization, sensor coverage, and log retention.
3. Baseline internal service discovery and administrative protocols.
4. Detect unexpected service discovery from user or workstation zones.
5. Detect remote service use outside approved administrative paths.
6. Detect long-lived or high-volume connections to uncommon external destinations.
7. Detect tunnel signatures and protocol mismatch where payload inspection is available.
8. Detect VPN logins with impossible travel or unusual device posture.
9. Detect east-west traffic that violates segmentation policy.
10. Correlate network signals with endpoint, identity, and cloud telemetry before response.

## Defense Triple

### Defense Perspective

The defensive objective is to reduce the value of network footholds and slow lateral movement while preserving required business flows. Segmentation and detection must be designed together.

## Detection Methods

- Service discovery: unusual port scanning, protocol probing, and enumeration bursts
- Lateral movement: management protocol use outside approved paths, new east-west flows, and credential reuse patterns
- Tunneling: protocol mismatch, long-lived sessions, and uncommon destination patterns
- Remote access: VPN geography or posture anomaly, new device, and privileged session timing
- Exfiltration: outbound volume, destination rarity, protocol mismatch, and transfer duration
- Segmentation violation: denied flow, unexpected zone crossing, and policy change events

## Defense Evasion Techniques

Attackers may use approved remote services, encrypted channels, low-and-slow transfers, proxy chains, or legitimate cloud destinations. Detection must combine destination context, identity, asset context, and behavioral baselines.

## Evidence Requirements

- Sensor and rule identifiers
- Flow metadata and zone classification
- Asset and identity enrichment
- Positive and negative test results
- Rule version and deployment target
- Alert disposition and response action
- Known blind spots

## Limitations

Network detection cannot prove the absence of attacker activity. Coverage depends on sensor placement, clock accuracy, asset context, encrypted traffic policy, and representative test data.
