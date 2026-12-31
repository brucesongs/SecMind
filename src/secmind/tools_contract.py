"""Typed contract for SecMind Tool layer manifests.

A tool manifest describes a bounded executable operation.  This module keeps
the first contract local and strict: malformed manifests fail during loading
rather than becoming silently usable capabilities.
"""

from __future__ import annotations

import argparse
import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from .capability_contract import (
    AUTHORIZATION_MODES,
    RISK_LEVELS,
    STATUSES,
    TRACKS,
)

DEFAULT_MANIFEST_DIR = Path(__file__).resolve().parents[2] / "tools" / "manifests"
_TOOL_ID_RE = re.compile(r"^tool:[a-z0-9][a-z0-9._-]*$")
_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")


class ToolContractError(ValueError):
    """Raised when a Tool manifest violates the layer contract."""


def _require_mapping(value: Any, field: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ToolContractError(f"{field} must be an object")
    return value


def _require_text(value: Any, field: str, *, allow_empty: bool = False) -> str:
    if not isinstance(value, str):
        raise ToolContractError(f"{field} must be a string")
    result = value.strip()
    if not result and not allow_empty:
        raise ToolContractError(f"{field} must not be empty")
    return result


def _optional_text(value: Any, field: str) -> str:
    if value is None:
        return ""
    return _require_text(value, field)


def _required_string_tuple(value: Any, field: str) -> tuple[str, ...]:
    if not isinstance(value, (list, tuple)) or not value:
        raise ToolContractError(f"{field} must be a non-empty list")
    result: list[str] = []
    for item in value:
        result.append(_require_text(item, f"{field} entry"))
    return tuple(result)


def _optional_string_tuple(value: Any, field: str) -> tuple[str, ...]:
    if value is None:
        return ()
    if not isinstance(value, (list, tuple)):
        raise ToolContractError(f"{field} must be a list")
    return tuple(_require_text(item, f"{field} entry") for item in value)


def _require_bool(value: Any, field: str) -> bool:
    if not isinstance(value, bool):
        raise ToolContractError(f"{field} must be boolean")
    return value


def _validate_date(value: str, field: str) -> None:
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise ToolContractError(f"{field} must be an ISO-8601 date") from exc


@dataclass(frozen=True)
class EnvironmentVariable:
    """One declared environment variable."""

    name: str
    required: bool
    secret: bool
    example: str = ""

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "name": self.name,
            "required": self.required,
            "secret": self.secret,
        }
        if self.example:
            result["example"] = self.example
        return result


@dataclass(frozen=True)
class ToolContract:
    """One validated SecMind Tool layer manifest."""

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
    executable_name: str
    command: str
    working_directory: str
    argument_contract: Mapping[str, Any]
    runtime: str
    runtime_version: str
    package: str
    environment_variables: tuple[EnvironmentVariable, ...]
    allowed_scope: tuple[str, ...]
    denied_scope: tuple[str, ...]
    timeout_seconds: int
    retry_policy: str
    side_effects: bool
    output_format: str
    output_schema: Mapping[str, Any]
    success_condition: str
    failure_modes: tuple[str, ...]
    exit_code_behavior: str
    diagnostics: str
    partial_output: bool
    authorization_boundary: str
    rollback: str
    cleanup: str
    compatibility: Mapping[str, Any]
    dependencies: tuple[str, ...]
    validation: tuple[str, ...]
    limitations: tuple[str, ...]
    contract_compliant: bool

    def __post_init__(self) -> None:
        if not _TOOL_ID_RE.fullmatch(self.id):
            raise ToolContractError("id must use tool:<slug> format")
        if self.layer != "tool":
            raise ToolContractError("layer must be tool")
        if not _SLUG_RE.fullmatch(self.executable_name):
            raise ToolContractError("executable.name must be a lowercase slug")
        if self.track not in TRACKS:
            raise ToolContractError(f"unsupported track: {self.track}")
        if self.status not in STATUSES:
            raise ToolContractError(f"unsupported status: {self.status}")
        if self.risk_level not in RISK_LEVELS:
            raise ToolContractError(f"unsupported risk level: {self.risk_level}")
        if self.authorization not in AUTHORIZATION_MODES:
            raise ToolContractError(f"unsupported authorization: {self.authorization}")
        if self.timeout_seconds <= 0:
            raise ToolContractError("execution.timeout_seconds must be positive")
        if self.retry_policy not in {"no-retry", "bounded-retry"}:
            raise ToolContractError(
                "execution.retry_policy must be no-retry or bounded-retry"
            )
        if self.side_effects and (
            "not required" in self.rollback.lower()
            or "not required" in self.cleanup.lower()
        ):
            raise ToolContractError(
                "side-effecting tools must declare rollback and cleanup behavior"
            )
        if not isinstance(self.argument_contract, Mapping):
            raise ToolContractError("executable.argument_contract must be an object")
        if self.argument_contract.get("type") != "object":
            raise ToolContractError("executable.argument_contract must be an object schema")
        if self.argument_contract.get("additionalProperties") is not False:
            raise ToolContractError("executable.argument_contract must reject unknown properties")
        if not self.validation:
            raise ToolContractError("validation must not be empty")
        if not self.limitations:
            raise ToolContractError("limitations must not be empty")
        if not self.allowed_scope:
            raise ToolContractError("scope.allowed must not be empty")
        if not self.denied_scope:
            raise ToolContractError("scope.denied must not be empty")
        if not self.failure_modes:
            raise ToolContractError("failure.modes must not be empty")
        _validate_date(self.last_reviewed, "last_reviewed")
        if "secmind" not in self.compatibility:
            raise ToolContractError("compatibility must include secmind")
        if "runtime" not in self.compatibility:
            raise ToolContractError("compatibility must include runtime")

    @classmethod
    def from_mapping(cls, data: Mapping[str, Any]) -> ToolContract:
        """Parse and validate one Tool manifest mapping."""

        if not isinstance(data, Mapping):
            raise ToolContractError("tool manifest must be an object")

        executable = _require_mapping(data.get("executable"), "executable")
        environment = _require_mapping(data.get("environment"), "environment")
        scope = _require_mapping(data.get("scope"), "scope")
        execution = _require_mapping(data.get("execution"), "execution")
        output = _require_mapping(data.get("output"), "output")
        failure = _require_mapping(data.get("failure"), "failure")
        safety = _require_mapping(data.get("safety"), "safety")

        raw_variables = environment.get("variables", [])
        if not isinstance(raw_variables, (list, tuple)):
            raise ToolContractError("environment.variables must be a list")
        variables: list[EnvironmentVariable] = []
        for index, raw in enumerate(raw_variables):
            item = _require_mapping(raw, f"environment.variables[{index}]")
            secret = _require_bool(item.get("secret", False), "environment variable secret")
            example = _optional_text(item.get("example"), "environment variable example")
            if secret and example:
                raise ToolContractError(
                    "secret environment variables must not include an example value"
                )
            variables.append(
                EnvironmentVariable(
                    name=_require_text(item.get("name"), "environment variable name"),
                    required=_require_bool(item.get("required", False), "environment variable required"),
                    secret=secret,
                    example=example,
                )
            )

        timeout = execution.get("timeout_seconds")
        if not isinstance(timeout, int) or isinstance(timeout, bool):
            raise ToolContractError("execution.timeout_seconds must be an integer")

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
            executable_name=_require_text(executable.get("name"), "executable.name"),
            command=_require_text(executable.get("command"), "executable.command"),
            working_directory=_optional_text(
                executable.get("working_directory"), "executable.working_directory"
            ),
            argument_contract=_require_mapping(
                executable.get("argument_contract"), "executable.argument_contract"
            ),
            runtime=_require_text(environment.get("runtime"), "environment.runtime"),
            runtime_version=_require_text(
                environment.get("runtime_version"), "environment.runtime_version"
            ),
            package=_require_text(environment.get("package"), "environment.package"),
            environment_variables=tuple(variables),
            allowed_scope=_required_string_tuple(scope.get("allowed"), "scope.allowed"),
            denied_scope=_required_string_tuple(scope.get("denied"), "scope.denied"),
            timeout_seconds=timeout,
            retry_policy=_require_text(
                execution.get("retry_policy"), "execution.retry_policy"
            ),
            side_effects=_require_bool(
                execution.get("side_effects"), "execution.side_effects"
            ),
            output_format=_require_text(output.get("format"), "output.format"),
            output_schema=_require_mapping(output.get("schema"), "output.schema"),
            success_condition=_require_text(
                output.get("success_condition"), "output.success_condition"
            ),
            failure_modes=_required_string_tuple(failure.get("modes"), "failure.modes"),
            exit_code_behavior=_require_text(
                failure.get("exit_code_behavior"), "failure.exit_code_behavior"
            ),
            diagnostics=_require_text(failure.get("diagnostics"), "failure.diagnostics"),
            partial_output=_require_bool(
                failure.get("partial_output"), "failure.partial_output"
            ),
            authorization_boundary=_require_text(
                safety.get("authorization_boundary"), "safety.authorization_boundary"
            ),
            rollback=_require_text(safety.get("rollback"), "safety.rollback"),
            cleanup=_require_text(safety.get("cleanup"), "safety.cleanup"),
            compatibility=_require_mapping(data.get("compatibility"), "compatibility"),
            dependencies=_optional_string_tuple(data.get("dependencies"), "dependencies"),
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
            "executable": {
                "name": self.executable_name,
                "command": self.command,
                "working_directory": self.working_directory,
                "argument_contract": dict(self.argument_contract),
            },
            "environment": {
                "runtime": self.runtime,
                "runtime_version": self.runtime_version,
                "package": self.package,
                "variables": [item.to_dict() for item in self.environment_variables],
            },
            "scope": {
                "allowed": list(self.allowed_scope),
                "denied": list(self.denied_scope),
            },
            "execution": {
                "timeout_seconds": self.timeout_seconds,
                "retry_policy": self.retry_policy,
                "side_effects": self.side_effects,
            },
            "output": {
                "format": self.output_format,
                "schema": dict(self.output_schema),
                "success_condition": self.success_condition,
            },
            "failure": {
                "modes": list(self.failure_modes),
                "exit_code_behavior": self.exit_code_behavior,
                "diagnostics": self.diagnostics,
                "partial_output": self.partial_output,
            },
            "safety": {
                "authorization_boundary": self.authorization_boundary,
                "rollback": self.rollback,
                "cleanup": self.cleanup,
            },
            "compatibility": dict(self.compatibility),
            "dependencies": list(self.dependencies),
            "validation": list(self.validation),
            "limitations": list(self.limitations),
            "contract_compliant": self.contract_compliant,
        }


def load_tool_manifests(
    path: str | Path = DEFAULT_MANIFEST_DIR,
) -> tuple[ToolContract, ...]:
    """Load and validate all JSON manifests under a directory."""

    manifest_dir = Path(path)
    if not manifest_dir.exists() or not manifest_dir.is_dir():
        raise ToolContractError(f"tool manifest directory not found: {manifest_dir}")
    manifests: list[ToolContract] = []
    seen_ids: set[str] = set()
    for manifest_path in sorted(manifest_dir.glob("*.json")):
        try:
            raw = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ToolContractError(
                f"could not load tool manifest {manifest_path.name}: {exc}"
            ) from exc
        manifest = ToolContract.from_mapping(raw)
        if manifest.id in seen_ids:
            raise ToolContractError(f"duplicate tool id: {manifest.id}")
        seen_ids.add(manifest.id)
        manifests.append(manifest)
    if not manifests:
        raise ToolContractError("tool manifest directory is empty")
    return tuple(manifests)


def get_tool_manifest(
    tool_id: str,
    manifests: Iterable[ToolContract] | None = None,
) -> ToolContract | None:
    """Return one tool manifest by exact ID."""

    selected = tuple(manifests) if manifests is not None else load_tool_manifests()
    for manifest in selected:
        if manifest.id == tool_id:
            return manifest
    return None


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
            manifest = ToolContract.from_mapping(raw)
        except (OSError, json.JSONDecodeError, ToolContractError) as exc:
            parser.error(str(exc))
        print(f"OK: {manifest.id} satisfies the SecMind Tools layer contract")
        return
    manifests = load_tool_manifests()
    for manifest in manifests:
        print(f"OK: {manifest.id} satisfies the SecMind Tools layer contract")


if __name__ == "__main__":
    main()
