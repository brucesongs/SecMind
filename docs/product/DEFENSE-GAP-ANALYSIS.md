# SecMind Defense Gap Analysis

> Date: 2026-12-31 | Source: `CAPABILITY-INVENTORY.json`

## 1. Current Balance

After the P0 defensive batch, cloud posture addition, and second high-value import review, the corpus remains red-team weighted but has started to move toward a balanced capability foundation:

| Track | Count | Share |
|---|---:|---:|
| Red | 96 | 61.1% |
| Purple | 28 | 17.8% |
| Blue | 25 | 15.9% |
| Governance | 8 | 5.1% |
| **Total** | **157** | **100%** |

The imported corpus is useful for offensive research, but SecMind must continue adding defensive capabilities until blue skills are a practical selection surface for defenders, not a minor appendix.

## 2. P0 Batch Completed

The following five blue skills are implemented with complete SecMind contracts:

1. `web-appsec-hardening`
2. `api-abuse-detection`
3. `network-detection-engineering`
4. `identity-governance-hardening`
5. `cloud-posture-hardening`

Each skill includes:

- Paired offensive references
- Detection methods
- Hardening methodology
- Response or validation path
- Evidence requirements
- Limitations
- Test cases
- Contract metadata

## 3. Remaining Gap Matrix

| Area | Existing red examples | Existing blue examples | Missing defensive capability | Proposed skill | Priority |
|---|---|---|---|---|---|
| Cloud | `cloud-identity-attack`, `sase-sse-attack` | `cloud-security`, `cloud-posture-hardening` | Covered for baseline posture; deeper cloud incident response remains later | — | Covered |
| Kubernetes | `kubernetes-attack` | `container-security` | Kubernetes policy and runtime hardening | `kubernetes-hardening` | P1 |
| Supply chain | `ci-cd-supply-chain-attack`, `ai-agent-supply-chain-attack` | `software-supply-chain-governance` | Release report review covered; live CI enforcement remains external | — | Partial |
| Agent security | `agent-memory-context-poisoning`, `inter-agent-protocol-abuse` | `mcp-plugin-integrity-audit`, `mcp-tool-access-review`, `agent-identity-isolation`, `agent-memory-isolation` | Review profiles available; runtime enforcement remains external | `agent-guardrail-engineering` | P1 |
| AI assets | `llmjacking-ai-asset-abuse` | — | Quota monitoring and AI asset protection | `ai-asset-protection` | P1 |
| Data protection | `data-exfiltration-attack`, `data-loss-prevention-bypass` | — | Data protection and DLP detection engineering | `data-protection-engineering` | P1 |
| OT / hardware | `ics-fieldbus-attack`, `cps-attack` | — | OT monitoring and hardening | `ot-monitoring-hardening` | P2 |
| Incident response | `post-exploitation` | `digital-forensics`, `agentic-attack-forensics` | Response orchestration and containment | `incident-response-orchestration` | P2 |
| Governance | — | `eu-ai-act-compliance-redteam` | Security risk and audit governance | `security-risk-governance` | P2 |

Web, API, network, identity, and cloud rows from the previous P0 matrix are now covered by the five implemented defensive skills. Their high-value offensive dependencies are represented by fourteen reviewed imported skills in total; this improves traceability but does not change the blue-skill count.

Four new blue reviews cover data scope, delegated grants, private memory and release evidence. Their paired regression paths are in each skill’s test cases. See [review boundaries](DEFENSE-REVIEWS.md). At 96 red skills the 30% target requires at least 29 blue skills; four more are needed.

## 4. Pairing Rule

Every new defensive skill should follow this structure:

1. **Attack reference** — which red skill it counters
2. **Detection** — how the attack is observed
3. **Hardening** — how the exposure is reduced
4. **Response** — what happens when detection fires
5. **Validation** — how the defensive control is tested
6. **Limitations** — where the control fails

## 5. Acceptance

The defense gap is closed when:

1. Blue count is no longer below 30% of red count
2. Every P0 red domain has a paired blue skill
3. Every new blue skill has a purple validation path
4. Defensive skills include detection, hardening, response, and limitations
5. The MCP registry exposes both red and blue capabilities for agent selection

Current status: 25 blue skills versus 96 red skills, and 23 of 157 skills have complete contracts. The 30% blue-count target is not yet met. `cloud-posture-hardening` is complete; the next defense priority is P1 Kubernetes and supply-chain depth, while contract review continues in bounded batches.
