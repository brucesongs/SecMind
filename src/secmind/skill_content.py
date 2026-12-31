"""Release-scoped, read-only skill documents. No client-supplied paths."""

from hashlib import sha256

from .assets import ROOT
from .capability_registry import get_capability
from .defense_reviews import PROFILES

DOCUMENTS = {
    "instructions": "SKILL.md",
    "handoff": "guides/handoff.md",
    "cases": "test-cases.md",
    "examples": "payloads.md",
}
MAX_BYTES = 65536


def available(record):
    contract = record["contract"]
    return (
        record["name"] in PROFILES
        and record["track"] == "blue"
        and contract["status"] in {"review", "stable"}
        and contract["authorization"] == "read-only"
        and contract["contract_compliant"] is True
    )


def load_document(name, resource="instructions"):
    if (
        name not in PROFILES
        or not isinstance(resource, str)
        or resource not in DOCUMENTS
    ):
        raise ValueError("skill document not available")
    record = get_capability(name)
    if not record or not available(record):
        raise ValueError("skill document not approved")
    folder = ROOT / "skills" / name
    path = folder / DOCUMENTS[resource]
    if path.resolve() != path or not path.is_file():
        raise ValueError("skill document unavailable")
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if not data.strip() or len(data) > MAX_BYTES:
        raise ValueError("skill document size outside limits")
    return {
        "id": record["id"],
        "version": record["version"],
        "resource": resource,
        "content": data.decode("utf-8"),
        "sha256": sha256(data).hexdigest(),
        "resources": list(DOCUMENTS),
    }
