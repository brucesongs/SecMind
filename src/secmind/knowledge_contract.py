"""Typed contract and registry for SecMind Knowledge layer packs."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping

from .capability_contract import (
    AUTHORIZATION_MODES,
    RISK_LEVELS,
    STATUSES,
    TRACKS,
)


DEFAULT_MANIFEST_DIR = Path(__file__).resolve().parents[2] / "knowledge" / "manifests"
DEFAULT_ROOT = Path(__file__).resolve().parents[2]

_KNOWLEDGE_ID_RE = re.compile(r"^knowledge:[a-z0-9][a-z0-9._-]*$")
_CITATION_STRENGTHS = ("strong", "medium", "weak")
_WINDOWS_ABSOLUTE_PATH_RE = re.compile(r"^[A-Za-z]:[\\/]")
_CONFIDENCE_LEVELS = ("low", "medium", "high")


class KnowledgeContractError(ValueError):
    """Raised when a Knowledge manifest violates the layer contract."""


def _require_mapping(value: Any, field: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise KnowledgeContractError(f"{field} must be an object")
    return value


def _require_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise KnowledgeContractError(f"{field} must be a non-empty string")
    return value.strip()


def _required_string_tuple(value: Any, field: str) -> tuple[str, ...]:
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, (list, tuple)) or not value:
        raise KnowledgeContractError(f"{field} must be a non-empty list")
    result: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise KnowledgeContractError(f"{field} contains an empty entry")
        result.append(item.strip())
    return tuple(result)


def _optional_string_tuple(value: Any, field: str) -> tuple[str, ...]:
    if value is None:
        return ()
    if not isinstance(value, (list, tuple)):
        raise KnowledgeContractError(f"{field} must be a list")
    return tuple(
        _require_text(item, f"{field} entry") for item in value
    )


def _require_bool(value: Any, field: str) -> bool:
    if not isinstance(value, bool):
        raise KnowledgeContractError(f"{field} must be boolean")
    return value


def _validate_date(value: str, field: str) -> None:
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise KnowledgeContractError(f"{field} must be an ISO-8601 date") from exc


def _validate_relative_path(value: str, field: str) -> None:
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or not path.suffix == ".json":
        raise KnowledgeContractError(f"{field} must be a relative JSON path")


def _validate_source_path(value: str) -> None:
    """Reject local absolute and traversal paths while permitting URLs."""

    if value.startswith("file://") or value.startswith("/") or _WINDOWS_ABSOLUTE_PATH_RE.match(value):
        raise KnowledgeContractError(
            "source citation path_or_url must not be an absolute local path"
        )
    if value.startswith(("http://", "https://")):
        return
    if "://" in value:
        raise KnowledgeContractError(
            "source citation path_or_url must be an HTTP(S) URL or relative repository path"
        )
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise KnowledgeContractError(
            "source citation path_or_url must not traverse outside the repository"
        )


@dataclass(frozen=True)
class SourceCitation:
    """One cited source for a knowledge pack."""

    title: str
    source_type: str
    path_or_url: str
    citation_strength: str

    reviewed_on: str | None = None
    review_days: int | None = None

    def __post_init__(self) -> None:
        if self.reviewed_on is None and self.review_days is None:
            return  # legacy source: explicitly reported as untracked
        if not isinstance(self.reviewed_on, str) or not re.fullmatch(
            r"[0-9]{4}-[0-9]{2}-[0-9]{2}", self.reviewed_on
        ):
            raise KnowledgeContractError("source reviewed_on must be YYYY-MM-DD")
        _validate_date(self.reviewed_on, "source reviewed_on")
        if type(self.review_days) is not int or not 1 <= self.review_days <= 365:
            raise KnowledgeContractError(
                "source review_days must be an integer from 1 to 365"
            )
        if date.fromisoformat(self.reviewed_on) > date.max - timedelta(
            days=self.review_days
        ):
            raise KnowledgeContractError("source review date overflow")

    def to_dict(self) -> dict[str, Any]:
        schedule = (
            {}
            if self.reviewed_on is None
            else {"reviewed_on": self.reviewed_on, "review_days": self.review_days}
        )
        return {
            **schedule,
            "title": self.title,
            "source_type": self.source_type,
            "path_or_url": self.path_or_url,
            "citation_strength": self.citation_strength,
        }


@dataclass(frozen=True)
class KnowledgeContract:
    """One validated SecMind Knowledge layer manifest."""

    id: str
    name: str
    layer: str
    track: str
    version: str
    status: str
    risk_level: str
    authorization: str
    description: str
    owner: str
    last_reviewed: str
    source_citations: tuple[SourceCitation, ...]
    facts_file: str
    confidence: str
    freshness_date: str
    applicability: tuple[str, ...]
    counterexamples: tuple[str, ...]
    dependencies: tuple[str, ...]
    validation: tuple[str, ...]
    limitations: tuple[str, ...]
    contract_compliant: bool

    def __post_init__(self) -> None:
        if not _KNOWLEDGE_ID_RE.fullmatch(self.id):
            raise KnowledgeContractError("id must use knowledge:<slug> format")
        if self.layer != "knowledge":
            raise KnowledgeContractError("layer must be knowledge")
        if self.track not in TRACKS:
            raise KnowledgeContractError(f"unsupported track: {self.track}")
        if self.status not in STATUSES:
            raise KnowledgeContractError(f"unsupported status: {self.status}")
        if self.risk_level not in RISK_LEVELS:
            raise KnowledgeContractError(f"unsupported risk level: {self.risk_level}")
        if self.authorization not in AUTHORIZATION_MODES:
            raise KnowledgeContractError(
                f"unsupported authorization: {self.authorization}"
            )
        if not self.source_citations:
            raise KnowledgeContractError("source_citations must not be empty")
        for citation in self.source_citations:
            if citation.citation_strength not in _CITATION_STRENGTHS:
                raise KnowledgeContractError(
                    f"unsupported citation strength: {citation.citation_strength}"
                )
        if self.confidence not in _CONFIDENCE_LEVELS:
            raise KnowledgeContractError(f"unsupported confidence: {self.confidence}")
        if not self.applicability:
            raise KnowledgeContractError("applicability must not be empty")
        if not self.counterexamples:
            raise KnowledgeContractError("counterexamples must not be empty")
        if not self.validation:
            raise KnowledgeContractError("validation must not be empty")
        if not self.limitations:
            raise KnowledgeContractError("limitations must not be empty")
        _validate_relative_path(self.facts_file, "facts_file")
        _validate_date(self.last_reviewed, "last_reviewed")
        _validate_date(self.freshness_date, "freshness_date")

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any]) -> "KnowledgeContract":
        if not isinstance(data, Mapping):
            raise KnowledgeContractError("knowledge manifest must be an object")

        raw_citations = data.get("source_citations")
        if not isinstance(raw_citations, (list, tuple)) or not raw_citations:
            raise KnowledgeContractError("source_citations must be a non-empty list")
        citations: list[SourceCitation] = []
        for index, raw in enumerate(raw_citations):
            item = _require_mapping(raw, f"source_citations[{index}]")
            path_or_url = _require_text(
                item.get("path_or_url"), "source citation path_or_url"
            )
            _validate_source_path(path_or_url)
            citations.append(
                SourceCitation(
                    reviewed_on=item.get("reviewed_on"),
                    review_days=item.get("review_days"),
                    title=_require_text(item.get("title"), "source citation title"),
                    source_type=_require_text(
                        item.get("source_type"), "source citation source_type"
                    ),
                    path_or_url=path_or_url,
                    citation_strength=_require_text(
                        item.get("citation_strength"), "source citation strength"
                    ),
                )
            )

        return cls(
            id=_require_text(data.get("id"), "id"),
            name=_require_text(data.get("name"), "name"),
            layer=_require_text(data.get("layer"), "layer"),
            track=_require_text(data.get("track"), "track"),
            version=_require_text(data.get("version"), "version"),
            status=_require_text(data.get("status"), "status"),
            risk_level=_require_text(data.get("risk_level"), "risk_level"),
            authorization=_require_text(data.get("authorization"), "authorization"),
            description=_require_text(data.get("description"), "description"),
            owner=_require_text(data.get("owner"), "owner"),
            last_reviewed=_require_text(data.get("last_reviewed"), "last_reviewed"),
            source_citations=tuple(citations),
            facts_file=_require_text(data.get("facts_file"), "facts_file"),
            confidence=_require_text(data.get("confidence"), "confidence"),
            freshness_date=_require_text(data.get("freshness_date"), "freshness_date"),
            applicability=_required_string_tuple(
                data.get("applicability"), "applicability"
            ),
            counterexamples=_required_string_tuple(
                data.get("counterexamples"), "counterexamples"
            ),
            dependencies=_optional_string_tuple(
                data.get("dependencies"), "dependencies"
            ),
            validation=_required_string_tuple(data.get("validation"), "validation"),
            limitations=_required_string_tuple(data.get("limitations"), "limitations"),
            contract_compliant=_require_bool(
                data.get("contract_compliant"), "contract_compliant"
            ),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "layer": self.layer,
            "track": self.track,
            "version": self.version,
            "status": self.status,
            "risk_level": self.risk_level,
            "authorization": self.authorization,
            "description": self.description,
            "owner": self.owner,
            "last_reviewed": self.last_reviewed,
            "source_citations": [
                citation.to_dict() for citation in self.source_citations
            ],
            "facts_file": self.facts_file,
            "confidence": self.confidence,
            "freshness_date": self.freshness_date,
            "applicability": list(self.applicability),
            "counterexamples": list(self.counterexamples),
            "dependencies": list(self.dependencies),
            "validation": list(self.validation),
            "limitations": list(self.limitations),
            "contract_compliant": self.contract_compliant,
        }


def load_knowledge_manifests(
    path: str | Path = DEFAULT_MANIFEST_DIR,
) -> tuple[KnowledgeContract, ...]:
    """Load and validate all Knowledge manifests under a directory."""

    manifest_dir = Path(path)
    if not manifest_dir.exists() or not manifest_dir.is_dir():
        raise KnowledgeContractError(
            f"knowledge manifest directory not found: {manifest_dir}"
        )
    manifests: list[KnowledgeContract] = []
    seen_ids: set[str] = set()
    for manifest_path in sorted(manifest_dir.glob("*.json")):
        try:
            raw = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise KnowledgeContractError(
                f"could not load knowledge manifest {manifest_path.name}: {exc}"
            ) from exc
        manifest = KnowledgeContract.from_mapping(raw)
        if manifest.id in seen_ids:
            raise KnowledgeContractError(f"duplicate knowledge id: {manifest.id}")
        seen_ids.add(manifest.id)
        manifests.append(manifest)
    if not manifests:
        raise KnowledgeContractError("knowledge manifest directory is empty")
    return tuple(manifests)


def load_knowledge_facts(
    manifest: KnowledgeContract,
    root: str | Path = DEFAULT_ROOT,
) -> dict[str, Any]:
    """Load and validate the structured facts object for one pack."""

    facts_path = Path(root) / manifest.facts_file
    try:
        raw = json.loads(facts_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise KnowledgeContractError(
            f"could not load knowledge facts for {manifest.id}: {exc}"
        ) from exc
    if not isinstance(raw, dict) or not raw:
        raise KnowledgeContractError(
            f"knowledge facts for {manifest.id} must be a non-empty object"
        )
    return raw


def knowledge_inventory(
    manifests: Iterable[KnowledgeContract] | None = None,
) -> dict[str, Any]:
    """Return summary counts for Knowledge capabilities."""

    selected = (
        tuple(load_knowledge_manifests()) if manifests is None else tuple(manifests)
    )
    by_track = {track: 0 for track in TRACKS}
    by_status: dict[str, int] = {}
    by_confidence: dict[str, int] = {}
    contract_compliant = 0
    for manifest in selected:
        by_track[manifest.track] += 1
        by_status[manifest.status] = by_status.get(manifest.status, 0) + 1
        by_confidence[manifest.confidence] = (
            by_confidence.get(manifest.confidence, 0) + 1
        )
        if manifest.contract_compliant:
            contract_compliant += 1
    return {
        "total": len(selected),
        "by_track": by_track,
        "by_status": dict(sorted(by_status.items())),
        "by_confidence": dict(sorted(by_confidence.items())),
        "contract_compliant": contract_compliant,
        "capabilities": [manifest.to_dict() for manifest in selected],
    }


def search_knowledge(
    *,
    query: str = "",
    track: str | None = None,
    limit: int = 50,
    manifests: Iterable[KnowledgeContract] | None = None,
) -> list[dict[str, Any]]:
    """Search knowledge packs by free text, track, and confidence."""

    selected = (
        tuple(load_knowledge_manifests()) if manifests is None else tuple(manifests)
    )
    normalized_query = " ".join(query.lower().split())
    results: list[dict[str, Any]] = []
    for manifest in selected:
        if track is not None and manifest.track != track:
            continue
        if normalized_query:
            haystack = " ".join(
                (
                    manifest.name,
                    manifest.description,
                    manifest.track,
                    " ".join(manifest.applicability),
                    " ".join(manifest.counterexamples),
                )
            ).lower()
            if normalized_query not in haystack:
                continue
        results.append(manifest.to_dict())
        if len(results) >= max(1, limit):
            break
    return results


def get_knowledge(
    knowledge_id: str,
    manifests: Iterable[KnowledgeContract] | None = None,
) -> dict[str, Any] | None:
    """Return one knowledge capability by exact ID."""

    normalized = knowledge_id.strip()
    selected = (
        tuple(load_knowledge_manifests()) if manifests is None else tuple(manifests)
    )
    for manifest in selected:
        if manifest.id == normalized:
            return manifest.to_dict()
    return None


def source_freshness(
    manifest: KnowledgeContract, *, today: date | None = None
) -> dict[str, Any]:
    """Calculate independent review deadlines. No remote fetch or automatic renewal."""
    day = today or datetime.now(timezone.utc).date()
    rows = []
    for source in manifest.source_citations:
        due = None
        status = "untracked"
        if source.reviewed_on is not None and source.review_days is not None:
            reviewed = date.fromisoformat(source.reviewed_on)
            due = reviewed + timedelta(days=source.review_days)
            if reviewed > day:
                status = "future_review"
            elif day >= due:
                status = "review_due"
            else:
                status = "within_window"
        rows.append(
            {
                "source": source.path_or_url,
                "reviewed_on": source.reviewed_on,
                "review_days": source.review_days,
                "due_on": due.isoformat() if due else None,
                "status": status,
            }
        )
    return {
        "id": manifest.id,
        "as_of_utc": day.isoformat(),
        "owner": manifest.owner,
        "next_review_on": min(
            (row["due_on"] for row in rows if row["due_on"]), default=None
        ),
        "needs_review": any(row["status"] != "within_window" for row in rows),
        "sources": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        help="Validate one JSON manifest instead of the manifest directory",
    )
    args = parser.parse_args()
    if args.manifest is not None:
        try:
            raw = json.loads(args.manifest.read_text(encoding="utf-8"))
            manifest = KnowledgeContract.from_mapping(raw)
            load_knowledge_facts(manifest)
        except (OSError, json.JSONDecodeError, KnowledgeContractError) as exc:
            parser.error(str(exc))
        print(f"OK: {manifest.id} satisfies the SecMind Knowledge layer contract")
        return
    manifests = load_knowledge_manifests()
    for manifest in manifests:
        load_knowledge_facts(manifest)
        print(f"OK: {manifest.id} satisfies the SecMind Knowledge layer contract")


if __name__ == "__main__":
    main()
