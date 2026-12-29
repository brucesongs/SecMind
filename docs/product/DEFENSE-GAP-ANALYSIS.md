# SecMind Defense Gap Analysis

> Date: 2026-12-29 | Source: `CAPABILITY-INVENTORY.json`

## 1. Current Balance

The imported corpus is heavily red-team weighted:

| Track | Count | Share |
|---|---:|---:|
| Red | 96 | 64.9% |
| Purple | 28 | 18.9% |
| Blue | 16 | 10.8% |
| Governance | 8 | 5.4% |
| **Total** | **148** | **100%** |

This is useful for offensive research, but it is not enough for a security-agent
capability foundation. SecMind must become useful to defenders as well as
attackers.

## 2. Primary Finding

The corpus has strong attack coverage and some defensive anchors, but many
defensive capabilities are either missing, too shallow, or not paired with the
corresponding offensive skill.

Existing defensive anchors include:

- `agentic-attack-forensics`
- `agentic-offensive-framework-detection`
- `ai-agent-security`
- `cloud-security`
- `container-security`
- `deception-honeypot`
- `detection-engineering`
- `digital-forensics`
- `logging-monitoring`
- `threat-hunting`

The next version should add defensive capabilities in pairs with offensive
skills, rather than creating an unrelated defensive-only list.

## 3. Gap Matrix

| Area | Existing red examples | Existing blue examples | Missing defensive capability | Proposed skill | Priority |
|---|---|---|---|---|---|
| Web application | `web-sqli`, `web-xss`, `web-ssrf` | `security-misconfiguration` is currently red-side | Hardening and detection pairing | `web-appsec-hardening` | P0 |
| API security | `api-security`, `api-auth-signing-bypass` | — | Gateway abuse and signed API anomaly detection | `api-abuse-detection` | P0 |
| Network | `network-pentest`, `dns-attacks`, `vpn-attack` | — | Network detection and segmentation hardening | `network-detection-engineering` | P0 |
| Identity | `ad-cs-abuse`, `identity-provider-attack`, `pam-privilege-attack` | — | Identity governance and privileged-access hardening | `identity-governance-hardening` | P0 |
| Cloud | `cloud-identity-attack`, `sase-sse-attack` | `cloud-security` | Cloud posture and identity governance depth | `cloud-posture-hardening` | P0 |
| Kubernetes | `kubernetes-attack` | `container-security` | Kubernetes policy and runtime hardening | `kubernetes-hardening` | P1 |
| Supply chain | `ci-cd-supply-chain-attack`, `ai-agent-supply-chain-attack` | — | Dependency and build integrity governance | `software-supply-chain-governance` | P1 |
| Agent security | `agent-memory-context-poisoning`, `inter-agent-protocol-abuse` | `mcp-plugin-integrity-audit` | Agent guardrails and memory isolation | `agent-guardrail-engineering` | P1 |
| AI assets | `llmjacking-ai-asset-abuse` | — | Quota monitoring and AI asset protection | `ai-asset-protection` | P1 |
| Data protection | `data-exfiltration-attack`, `data-loss-prevention-bypass` | — | Data protection and DLP detection engineering | `data-protection-engineering` | P1 |
| OT / hardware | `ics-fieldbus-attack`, `cps-attack` | — | OT monitoring and hardening | `ot-monitoring-hardening` | P2 |
| Incident response | `post-exploitation` | `digital-forensics`, `agentic-attack-forensics` | Response orchestration and containment | `incident-response-orchestration` | P2 |
| Governance | — | `eu-ai-act-compliance-redteam` | Security risk and audit governance | `security-risk-governance` | P2 |

## 4. Recommended P0 Batch

Create these four defensive skills first:

1. `web-appsec-hardening`
2. `api-abuse-detection`
3. `network-detection-engineering`
4. `identity-governance-hardening`

Each should be paired with at least one existing red skill and one purple
validation path.

## 5. Pairing Rule

Every new defensive skill should follow this structure:

1. **Attack reference** — which red skill it counters
2. **Detection** — how the attack is observed
3. **Hardening** — how the exposure is reduced
4. **Response** — what happens when detection fires
5. **Validation** — how the defensive control is tested
6. **Limitations** — where the control fails

## 6. Acceptance

The defense gap is closed when:

1. Blue count is no longer below 30% of red count
2. Every P0 red domain has a paired blue skill
3. Every new blue skill has a purple validation path
4. Defensive skills include detection, hardening, response, and limitations
5. The MCP registry exposes both red and blue capabilities for agent selection

