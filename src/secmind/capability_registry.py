"""Deterministic capability inventory for the SecMind skill corpus.

The registry intentionally keeps classification rules local and explicit. It
does not infer meaning from prose descriptions, because the resulting track
assignment must stay stable for packaging and audit.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping

from .capability_contract import CapabilityContract, legacy_contract


DEFAULT_SKILL_INDEX = Path(__file__).resolve().parents[2] / "docs" / "skills" / "SKILL_INDEX.json"

TRACKS = ("red", "blue", "purple", "governance")

_RED_DOMAINS = frozenset(
    {
        "web-appsec",
        "network-attack",
        "cloud-container",
        "exploit-development",
        "post-exploit-evasion",
        "red-team-ops",
        "identity-attack",
        "data-attack",
        "supply-chain-attack",
        "fintech-blockchain",
        "mobility-vehicle",
        "wireless-telecom",
        "hardware-ot",
        "platform-attack",
        "crypto-attack",
    }
)
_BLUE_DOMAINS = frozenset({"defense-detection", "forensics"})
_PURPLE_DOMAINS = frozenset({"assessment-workflow", "agent-meta"})
_GOVERNANCE_DOMAINS = frozenset({"research-meta"})

_TRACK_OVERRIDES: dict[str, str] = {
    "agentic-attack-forensics": "blue",
    "agentic-offensive-framework-detection": "blue",
    "ai-agent-security": "blue",
    "ai-security": "blue",
    "cloud-security": "blue",
    "container-security": "blue",
    "edge-computing-security": "blue",
    "gitops-security": "blue",
    "mcp-plugin-integrity-audit": "blue",
    "agentic-identity-trust-abuse": "red",
    "agent-memory-context-poisoning": "red",
    "agentic-pentest": "red",
    "ai-agent-framework-attack": "red",
    "ai-agent-supply-chain-attack": "red",
    "ai-safety-redteam-advanced": "red",
    "inter-agent-protocol-abuse": "red",
    "llm-red-team": "red",
    "llmjacking-ai-asset-abuse": "red",
    "ai-fuzzing": "purple",
    "cloud-native-vuln-research": "purple",
    "eu-ai-act-compliance-redteam": "governance",
}


@dataclass(frozen=True)
class Capability:
    """One exported capability in the SecMind registry."""

    id: str
    name: str
    layer: str
    track: str
    domain: str
    category: str
    version: str
    compatibility: Any
    description: str
    last_reviewed: str
    contract: CapabilityContract

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "layer": self.layer,
            "track": self.track,
            "domain": self.domain,
            "category": self.category,
            "version": self.version,
            "compatibility": self.compatibility,
            "description": self.description,
            "last_reviewed": self.last_reviewed,
            "contract": self.contract.to_dict(),
        }


def load_skill_index(path: str | Path = DEFAULT_SKILL_INDEX) -> dict[str, Any]:
    """Load and minimally validate ``docs/skills/SKILL_INDEX.json``."""

    index_path = Path(path)
    try:
        document = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"could not load skill index: {index_path}") from exc
    skills = document.get("skills") if isinstance(document, dict) else None
    if not isinstance(skills, dict) or not skills:
        raise ValueError("skill index must contain a non-empty skills object")
    return document


def classify_skill(skill: Mapping[str, Any]) -> str:
    """Return the primary Red/Blue/Purple/Governance track for a skill."""

    name = str(skill.get("name", "")).strip()
    if name in _TRACK_OVERRIDES:
        return _TRACK_OVERRIDES[name]
    domain = str(skill.get("domain", "")).strip()
    if domain in _RED_DOMAINS:
        return "red"
    if domain in _BLUE_DOMAINS:
        return "blue"
    if domain in _PURPLE_DOMAINS:
        return "purple"
    if domain in _GOVERNANCE_DOMAINS:
        return "governance"
    return "purple"


def _contract_for_skill(skill: Mapping[str, Any], track: str) -> CapabilityContract:
    raw_contract = skill.get("secmind_contract")
    if isinstance(raw_contract, Mapping) and raw_contract:
        return CapabilityContract.from_mapping(raw_contract)
    return legacy_contract(track)


def build_capabilities(index: Mapping[str, Any] | None = None) -> list[Capability]:
    """Build the deterministic capability list from a skill index."""

    source = load_skill_index() if index is None else index
    skills = source.get("skills", {})
    capabilities: list[Capability] = []
    for name, skill in sorted(skills.items()):
        track = classify_skill(skill)
        capabilities.append(
            Capability(
                id=f"skill:{name}",
                name=name,
                layer="skill",
                track=track,
                domain=str(skill.get("domain", "")),
                category=str(skill.get("category", "")),
                version=str(skill.get("version", "")),
                compatibility=skill.get("compatibility", ""),
                description=str(skill.get("description", "")),
                last_reviewed=str(skill.get("last_reviewed", "")),
                contract=_contract_for_skill(skill, track),
            )
        )
    return capabilities


def capability_inventory(index: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """Return summary counts and records for all capabilities."""

    capabilities = build_capabilities(index)
    by_track: dict[str, int] = {track: 0 for track in TRACKS}
    by_domain: dict[str, int] = {}
    by_status: dict[str, int] = {}
    by_risk_level: dict[str, int] = {}
    contract_compliant = 0
    for capability in capabilities:
        by_track[capability.track] += 1
        by_domain[capability.domain] = by_domain.get(capability.domain, 0) + 1
        by_status[capability.contract.status] = (
            by_status.get(capability.contract.status, 0) + 1
        )
        by_risk_level[capability.contract.risk_level] = (
            by_risk_level.get(capability.contract.risk_level, 0) + 1
        )
        if capability.contract.contract_compliant:
            contract_compliant += 1
    return {
        "total": len(capabilities),
        "by_track": by_track,
        "by_domain": dict(sorted(by_domain.items())),
        "by_status": dict(sorted(by_status.items())),
        "by_risk_level": dict(sorted(by_risk_level.items())),
        "contract_compliant": contract_compliant,
        "capabilities": [capability.to_dict() for capability in capabilities],
    }


def search_capabilities(
    *,
    query: str = "",
    track: str | None = None,
    domain: str | None = None,
    layer: str = "skill",
    limit: int = 50,
    index: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Search capabilities by free text, track, domain, and layer."""

    normalized_query = " ".join(query.lower().split())
    selected: list[Capability] = []
    for capability in build_capabilities(index):
        if capability.layer != layer:
            continue
        if track is not None and capability.track != track:
            continue
        if domain is not None and capability.domain != domain:
            continue
        if normalized_query:
            haystack = " ".join(
                (
                    capability.name,
                    capability.description,
                    capability.domain,
                    capability.category,
                )
            ).lower()
            if normalized_query not in haystack:
                continue
        selected.append(capability)
        if len(selected) >= max(1, limit):
            break
    return [capability.to_dict() for capability in selected]


def get_capability(name: str, index: Mapping[str, Any] | None = None) -> dict[str, Any] | None:
    """Return one capability by skill name."""

    normalized = name.strip()
    for capability in build_capabilities(index):
        if capability.name == normalized:
            return capability.to_dict()
    return None


def iter_track_names(capabilities: Iterable[Capability]) -> dict[str, list[str]]:
    """Group capability names by track."""

    grouped: dict[str, list[str]] = {track: [] for track in TRACKS}
    for capability in capabilities:
        grouped[capability.track].append(capability.name)
    return grouped
