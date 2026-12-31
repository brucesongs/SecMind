"""Typed implementation of the SecMind capability contract.

The contract is intentionally small and dependency-free.  It validates the
metadata that every capability must expose before it can be selected by an
agent or published by SecMind.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

LAYERS = ("skill", "mcp", "tool", "knowledge")
TRACKS = ("red", "blue", "purple", "governance")
STATUSES = ("draft", "review", "stable", "deprecated")
RISK_LEVELS = ("low", "medium", "high", "critical")
AUTHORIZATION_MODES = ("read-only", "scope-bound", "operator-approval")

_REQUIRED_FIELDS = (
    "status",
    "risk_level",
    "authorization",
    "owner",
    "limitations",
    "validation",
)


class CapabilityContractError(ValueError):
    """Raised when a capability contract is incomplete or invalid."""


def _required_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise CapabilityContractError(f"{field} must be a non-empty string")
    return value.strip()


def _required_string_tuple(value: Any, field: str) -> tuple[str, ...]:
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, (list, tuple)) or not value:
        raise CapabilityContractError(f"{field} must be a non-empty list")
    result: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise CapabilityContractError(f"{field} contains an empty entry")
        result.append(item.strip())
    return tuple(result)


def _optional_string_tuple(value: Any, field: str) -> tuple[str, ...]:
    if value is None:
        return ()
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, (list, tuple)):
        raise CapabilityContractError(f"{field} must be a list")
    result: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item.strip():
            raise CapabilityContractError(f"{field} contains an empty entry")
        result.append(item.strip())
    return tuple(result)


@dataclass(frozen=True)
class CapabilityContract:
    """Common publishable metadata for a SecMind capability."""

    status: str
    risk_level: str
    authorization: str
    owner: str
    limitations: tuple[str, ...]
    validation: tuple[str, ...]
    dependencies: tuple[str, ...] = ()
    contract_compliant: bool = False

    def __post_init__(self) -> None:
        if self.status not in STATUSES:
            raise CapabilityContractError(f"unsupported status: {self.status}")
        if self.risk_level not in RISK_LEVELS:
            raise CapabilityContractError(f"unsupported risk level: {self.risk_level}")
        if self.authorization not in AUTHORIZATION_MODES:
            raise CapabilityContractError(
                f"unsupported authorization mode: {self.authorization}"
            )
        if not self.owner.strip():
            raise CapabilityContractError("owner must not be empty")
        if not self.limitations:
            raise CapabilityContractError("limitations must not be empty")
        if not self.validation:
            raise CapabilityContractError("validation must not be empty")
        if not isinstance(self.contract_compliant, bool):
            raise CapabilityContractError("contract_compliant must be boolean")

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any]) -> CapabilityContract:
        """Parse and validate a contract mapping."""

        if not isinstance(data, Mapping):
            raise CapabilityContractError("contract must be a mapping")
        missing = [field for field in _REQUIRED_FIELDS if field not in data]
        if missing:
            raise CapabilityContractError(f"missing contract fields: {', '.join(missing)}")
        return cls(
            status=_required_text(data["status"], "status"),
            risk_level=_required_text(data["risk_level"], "risk_level"),
            authorization=_required_text(data["authorization"], "authorization"),
            owner=_required_text(data["owner"], "owner"),
            limitations=_required_string_tuple(data["limitations"], "limitations"),
            validation=_required_string_tuple(data["validation"], "validation"),
            dependencies=_optional_string_tuple(data.get("dependencies"), "dependencies"),
            contract_compliant=bool(data.get("contract_compliant", True)),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "risk_level": self.risk_level,
            "authorization": self.authorization,
            "owner": self.owner,
            "limitations": list(self.limitations),
            "validation": list(self.validation),
            "dependencies": list(self.dependencies),
            "contract_compliant": self.contract_compliant,
        }


def legacy_contract(track: str) -> CapabilityContract:
    """Return the explicit non-compliant contract used for imported skills.

    Imported legacy skills are valuable source material, but most of them do
    not yet carry the full SecMind contract.  Representing them as incomplete
    is more truthful than silently treating derived metadata as reviewed.
    """

    if track not in TRACKS:
        raise CapabilityContractError(f"unsupported track: {track}")
    risk_level = {
        "red": "high",
        "blue": "medium",
        "purple": "medium",
        "governance": "low",
    }[track]
    return CapabilityContract(
        status="draft",
        risk_level=risk_level,
        authorization="read-only",
        owner="SecMind Capability Team",
        limitations=(
            "Imported legacy skill; full SecMind contract metadata has not been reviewed.",
        ),
        validation=("SecMind capability registry inventory check",),
        dependencies=(),
        contract_compliant=False,
    )
