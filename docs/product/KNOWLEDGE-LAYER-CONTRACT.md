# SecMind Knowledge Layer Contract

> Status: active, first implementation | Date: 2026-12-29

## 1. Layer Boundary

A **Knowledge** capability is a structured, citable, and bounded fact pack. It answers: *what is known, how confident are we, where did it come from, where does it apply, and where does it fail?*

Knowledge is not free-form prose and not a substitute for execution. It must be consumable by an agent without requiring the agent to guess which claims are authoritative.

| Layer | Responsibility |
|---|---|
| Knowledge | Explain bounded facts, confidence, sources, and applicability |
| SKILL | Decide how to work |
| Tool | Execute a controlled operation |
| MCP | Expose and audit the operation |

## 2. Required Manifest Fields

Every knowledge manifest must provide:

| Field | Required | Description |
|---|---|---|
| `id` | yes | Stable ID in `knowledge:<slug>` form |
| `name` | yes | Human-readable pack name |
| `layer` | yes | Must be `knowledge` |
| `track` | yes | `red`, `blue`, `purple`, or `governance` |
| `version` | yes | Knowledge contract version |
| `status` | yes | `draft`, `review`, `stable`, or `deprecated` |
| `risk_level` | yes | `low`, `medium`, `high`, or `critical` |
| `authorization` | yes | `read-only`, `scope-bound`, or `operator-approval` |
| `description` | yes | What the pack contains and does not contain |
| `owner` | yes | Accountable maintainer or role |
| `last_reviewed` | yes | ISO-8601 date |
| `source_citations` | yes | Non-empty source list |
| `facts_file` | yes | Relative path to structured facts JSON |
| `confidence` | yes | `low`, `medium`, or `high` |
| `freshness_date` | yes | ISO-8601 date |
| `applicability` | yes | Non-empty scope boundaries |
| `counterexamples` | yes | Known exceptions or invalid uses |
| `dependencies` | yes | Capability IDs; empty list is valid |
| `validation` | yes | Deterministic validation commands |
| `limitations` | yes | Known unsupported scenarios |
| `contract_compliant` | yes | Whether the pack satisfies this contract |

## 3. Source Requirements

Every pack must provide at least one source citation. Internal SecMind product documents may be cited as **internal normative sources**, but the pack must say so explicitly; they are not external evidence.

A citation must include:

- Title
- Source type
- Relative path or URL
- Citation strength: `strong`, `medium`, or `weak`

The contract accepts repository-relative paths or HTTP(S) URLs. It rejects `file://` URLs, unsupported URL schemes, Unix and Windows absolute local paths, and paths containing `..`.

For security claims sourced from external standards or advisories, the source URL and accessed date are preferred over secondary summaries.

## 4. Structured Facts

`facts_file` must be a JSON object, not prose. Each top-level fact group should identify:

- Fact name
- Value
- Source reference
- Applicability boundary

The current seed pack uses a simple JSON object and deterministic key names. Later versions may move to fully enumerated fact records while preserving this contract.

## 5. Confidence and Freshness

Confidence applies to the pack as a whole, not to every individual claim. A high-confidence internal normative pack may still have narrow applicability.

Freshness is not the file modification time. It is the reviewed date of the underlying source. A pack must be re-reviewed when:

1. A cited source changes
2. A related capability contract changes
3. Applicability expands
4. A counterexample is discovered
5. The pack is used in a new layer or track

## 6. Counterexamples and Boundaries

Every pack must state at least one known exception, invalid use, or boundary. A pack that claims universal applicability is not compliant.

## 7. Validation

A knowledge pack is publishable only when:

1. Its manifest parses as JSON.
2. It satisfies `src/secmind/knowledge_contract.py`.
3. Its facts file exists and is a JSON object.
4. Source paths or URLs are non-empty.
5. Dependency references resolve in the capability graph.
6. Validation commands have been run.
7. No secret values or local absolute paths are present.

## 8. Current Packs

- `knowledge:capability-contract`

This pack encodes the SecMind capability layers, common metadata, status values, authorization modes, risk levels, composability rules, audit fields, and validation requirements. It is an internal normative knowledge pack, not external research.


### External defensive guidance: `knowledge:mcp-read-scope`

The pack associates each fact with a cited URL and an applicability boundary.
It distinguishes MCP 2025-11-25 annotation semantics from OWASP LLM06:2025
permission guidance. Its review questions and examples are SecMind interpretations,
not certification criteria. The review date is the source access date, not a
claim that these editions are the newest. Recheck when either source changes.

### Additional defensive packs and freshness

`knowledge:agent-memory-boundaries` and `knowledge:release-provenance` contain scoped OWASP and SLSA guidance, respectively. `knowledge:pod-admission`, `knowledge:inference-limits`, `knowledge:telemetry-minimization` and `knowledge:response-handoff` add bounded blue guidance. All eight bundled packs schedule every cited source separately. See [the review guide](DEFENSE-REVIEWS.md) for the UTC deadline and re-review policy. This checks time, not publisher content.

## 9. Current Implementation

| Asset | Value |
|---|---|
| Typed contract | `src/secmind/knowledge_contract.py` |
| Internal manifest | `knowledge/manifests/capability-contract.json` |
| Internal facts | `knowledge/packs/capability-contract/facts.json` |
| External manifest | `knowledge/manifests/mcp-read-scope.json` |
| External facts | `knowledge/packs/mcp-read-scope/facts.json` |
| MCP tools | `knowledge_inventory`, `list_knowledge`, `get_knowledge`, `search_knowledge`, `knowledge_freshness` |

The seed pack is internal normative knowledge: it describes SecMind's own contract and therefore has high confidence only inside this repository. It is not evidence for external vulnerability, threat, or compliance claims.

## 10. Validation

```bash
PYTHONPATH=src python3 -m secmind.knowledge_contract
PYTHONPATH=src python3 -m unittest tests.test_secmind_knowledge_contract
PYTHONPATH=src python3 validation/validate-contracts.py
```
