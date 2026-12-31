"""Dependency resolution and compatibility checks for SecMind capabilities.

The resolver is deliberately deterministic and local.  It does not install
anything and does not inspect the network.  Its job is to answer whether a
capability graph is closed and compatible with the installed foundation.
"""

from __future__ import annotations

import platform
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .capability_registry import build_capabilities
from .knowledge_contract import KnowledgeContract, load_knowledge_manifests
from .tools_contract import ToolContract, load_tool_manifests

DEFAULT_VERSION_FILE = Path(__file__).resolve().parents[2] / "VERSION"
MCP_REGISTRY_CAPABILITY_ID = "mcp:secmind-capability-registry"

_CAPABILITY_ID_RE = re.compile(
    r"^(skill|tool|mcp|knowledge):[a-z0-9][a-z0-9._-]*$"
)
_VERSION_RE = re.compile(
    r"^v?(\d+)(?:\.(\d+))?(?:\.(\d+))?(?:(a|b|rc)(\d+))?(?:\+[0-9A-Za-z.-]+)?$"
)
_REQUIREMENT_RE = re.compile(r"^(>=|<=|==|!=|>|<)\s*(.+)$")


class DependencyResolutionError(ValueError):
    """Raised when dependency input cannot be resolved safely."""


@dataclass(frozen=True)
class DependencyIssue:
    """One deterministic finding from the dependency graph."""

    capability_id: str
    dependency: str
    code: str
    severity: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return {
            "capability_id": self.capability_id,
            "dependency": self.dependency,
            "code": self.code,
            "severity": self.severity,
            "message": self.message,
        }


@dataclass(frozen=True)
class DependencyReport:
    """Result of resolving and checking a capability graph."""

    total_capabilities: int
    total_dependencies: int
    resolved_order: tuple[str, ...]
    issues: tuple[DependencyIssue, ...]

    @property
    def errors(self) -> tuple[DependencyIssue, ...]:
        return tuple(issue for issue in self.issues if issue.severity == "error")

    @property
    def warnings(self) -> tuple[DependencyIssue, ...]:
        return tuple(issue for issue in self.issues if issue.severity == "warning")

    @property
    def ok(self) -> bool:
        return not self.errors

    def to_dict(self) -> dict[str, Any]:
        by_severity: dict[str, int] = {}
        for issue in self.issues:
            by_severity[issue.severity] = by_severity.get(issue.severity, 0) + 1
        return {
            "total_capabilities": self.total_capabilities,
            "total_dependencies": self.total_dependencies,
            "resolved_order": list(self.resolved_order),
            "issue_count": len(self.issues),
            "by_severity": dict(sorted(by_severity.items())),
            "ok": self.ok,
            "issues": [issue.to_dict() for issue in self.issues],
        }


def _parse_version(value: str) -> tuple[tuple[int, int, int], int, int]:
    match = _VERSION_RE.fullmatch(value.strip())
    if match is None:
        raise ValueError(f"unsupported version syntax: {value}")
    major, minor, patch, pre_label, pre_number = match.groups()
    release = (int(major), int(minor or 0), int(patch or 0))
    if pre_label is None:
        pre_rank = 3
        pre_value = 0
    else:
        pre_rank = {"a": 0, "b": 1, "rc": 2}[pre_label]
        pre_value = int(pre_number or 0)
    return release, pre_rank, pre_value


def _compare_versions(left: str, right: str) -> int:
    left_key = _parse_version(left)
    right_key = _parse_version(right)
    if left_key < right_key:
        return -1
    if left_key > right_key:
        return 1
    return 0


def version_satisfies(actual: str, requirement: str) -> bool:
    """Return whether one local version string satisfies a requirement.

    The supported syntax is intentionally small: comma-separated comparisons
    using ``>=``, ``<=``, ``==``, ``!=``, ``>``, and ``<``.  PEP 440-style
    ``a``, ``b``, and ``rc`` pre-release labels are supported for SecMind's
    own alpha versions.
    """

    _parse_version(actual)
    for raw_constraint in requirement.split(","):
        constraint = raw_constraint.strip()
        if not constraint:
            raise ValueError(f"empty version constraint in: {requirement}")
        match = _REQUIREMENT_RE.fullmatch(constraint)
        if match is None:
            raise ValueError(f"unsupported version constraint: {constraint}")
        operator, expected = match.groups()
        result = _compare_versions(actual, expected)
        passed = {
            ">=": result >= 0,
            "<=": result <= 0,
            "==": result == 0,
            "!=": result != 0,
            ">": result > 0,
            "<": result < 0,
        }[operator]
        if not passed:
            return False
    return True


def _secmind_version() -> str:
    try:
        return DEFAULT_VERSION_FILE.read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise DependencyResolutionError("could not read SecMind VERSION") from exc


def _skill_records(index: Mapping[str, Any] | None) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for capability in build_capabilities(index):
        records.append(
            {
                "id": capability.id,
                "name": capability.name,
                "layer": capability.layer,
                "track": capability.track,
                "version": capability.version,
                "status": capability.contract.status,
                "risk_level": capability.contract.risk_level,
                "authorization": capability.contract.authorization,
                "contract_compliant": capability.contract.contract_compliant,
                "dependencies": list(capability.contract.dependencies),
                "compatibility": capability.compatibility,
            }
        )
    return records


def _knowledge_records(manifests: Iterable[KnowledgeContract]) -> list[dict[str, Any]]:
    return [
        {
            "id": manifest.id,
            "name": manifest.name,
            "layer": manifest.layer,
            "track": manifest.track,
            "version": manifest.version,
            "status": manifest.status,
            "risk_level": manifest.risk_level,
            "authorization": manifest.authorization,
            "contract_compliant": manifest.contract_compliant,
            "dependencies": list(manifest.dependencies),
            "compatibility": {
                "secmind": f">={manifest.version}",
            },
        }
        for manifest in manifests
    ]


def _tool_records(manifests: Iterable[ToolContract]) -> list[dict[str, Any]]:
    return [
        {
            "id": manifest.id,
            "name": manifest.name,
            "layer": "tool",
            "track": manifest.track,
            "version": manifest.version,
            "status": manifest.status,
            "risk_level": manifest.risk_level,
            "authorization": manifest.authorization,
            "contract_compliant": manifest.contract_compliant,
            "dependencies": list(manifest.dependencies),
            "compatibility": dict(manifest.compatibility),
        }
        for manifest in manifests
    ]


def _mcp_records(secmind_version: str) -> list[dict[str, Any]]:
    return [
        {
            "id": MCP_REGISTRY_CAPABILITY_ID,
            "name": "SecMind Capability Registry MCP",
            "layer": "mcp",
            "track": "governance",
            "version": secmind_version,
            "status": "review",
            "risk_level": "low",
            "authorization": "read-only",
            "contract_compliant": True,
            "dependencies": [],
            "compatibility": {"secmind": f">={secmind_version}"},
        }
    ]


def _add_issue(
    issues: list[DependencyIssue],
    capability_id: str,
    dependency: str,
    code: str,
    severity: str,
    message: str,
) -> None:
    issues.append(
        DependencyIssue(
            capability_id=capability_id,
            dependency=dependency,
            code=code,
            severity=severity,
            message=message,
        )
    )


def _validate_edges(
    records: Mapping[str, dict[str, Any]],
    issues: list[DependencyIssue],
) -> int:
    edge_count = 0
    risk_order = {"low": 0, "medium": 1, "high": 2, "critical": 3}
    for capability_id, record in sorted(records.items()):
        for dependency in record["dependencies"]:
            edge_count += 1
            if not _CAPABILITY_ID_RE.fullmatch(dependency):
                _add_issue(
                    issues,
                    capability_id,
                    dependency,
                    "invalid_reference",
                    "error",
                    "dependency is not a valid capability ID",
                )
                continue
            dependency_record = records.get(dependency)
            if dependency_record is None:
                _add_issue(
                    issues,
                    capability_id,
                    dependency,
                    "missing_capability",
                    "error",
                    "dependency does not resolve to a known capability",
                )
                continue
            if dependency_record["status"] == "deprecated":
                _add_issue(
                    issues,
                    capability_id,
                    dependency,
                    "deprecated_dependency",
                    "error",
                    "dependency is deprecated",
                )
            if not dependency_record["contract_compliant"]:
                _add_issue(
                    issues,
                    capability_id,
                    dependency,
                    "contract_incomplete",
                    "warning",
                    "dependency is imported but not contract-complete",
                )
            if (
                record["authorization"] == "read-only"
                and dependency_record["authorization"] == "operator-approval"
            ):
                _add_issue(
                    issues,
                    capability_id,
                    dependency,
                    "approval_boundary",
                    "warning",
                    "read-only capability references an operator-approval dependency",
                )
            if risk_order[record["risk_level"]] < risk_order[dependency_record["risk_level"]]:
                _add_issue(
                    issues,
                    capability_id,
                    dependency,
                    "risk_composition_review",
                    "warning",
                    "capability depends on a higher-risk capability and needs composition review",
                )
    return edge_count


def _detect_cycles(
    records: Mapping[str, dict[str, Any]],
    issues: list[DependencyIssue],
) -> tuple[str, ...]:
    state: dict[str, int] = {capability_id: 0 for capability_id in records}
    order: list[str] = []
    stack: list[str] = []

    def visit(capability_id: str) -> None:
        if state[capability_id] == 2:
            return
        if state[capability_id] == 1:
            start = stack.index(capability_id)
            cycle = stack[start:] + [capability_id]
            _add_issue(
                issues,
                capability_id,
                cycle[1],
                "dependency_cycle",
                "error",
                "dependency cycle: " + " -> ".join(cycle),
            )
            return
        state[capability_id] = 1
        stack.append(capability_id)
        for dependency in records[capability_id]["dependencies"]:
            if dependency in records:
                visit(dependency)
        stack.pop()
        state[capability_id] = 2
        order.append(capability_id)

    for capability_id in sorted(records):
        visit(capability_id)
    return tuple(order)


def _check_compatibility(
    records: Mapping[str, dict[str, Any]],
    issues: list[DependencyIssue],
    *,
    secmind_version: str,
    runtime_version: str,
) -> None:
    for capability_id, record in sorted(records.items()):
        compatibility = record["compatibility"]
        if isinstance(compatibility, Mapping):
            requirement = compatibility.get("secmind")
            if isinstance(requirement, str):
                _check_one_requirement(
                    issues,
                    capability_id,
                    "secmind",
                    secmind_version,
                    requirement,
                )
            runtime_requirement = compatibility.get("runtime")
            if isinstance(runtime_requirement, str):
                _check_one_requirement(
                    issues,
                    capability_id,
                    "runtime",
                    runtime_version,
                    runtime_requirement,
                )
        elif isinstance(compatibility, str) and compatibility.strip():
            if not record["contract_compliant"]:
                _add_issue(
                    issues,
                    capability_id,
                    "secmind",
                    "unreviewed_compatibility",
                    "warning",
                    "imported compatibility hint has not been reviewed against the SecMind contract",
                )
            else:
                _check_one_requirement(
                    issues,
                    capability_id,
                    "secmind",
                    secmind_version,
                    compatibility,
                )


def _check_one_requirement(
    issues: list[DependencyIssue],
    capability_id: str,
    dimension: str,
    actual: str,
    requirement: str,
) -> None:
    try:
        compatible = version_satisfies(actual, requirement)
    except ValueError as exc:
        _add_issue(
            issues,
            capability_id,
            dimension,
            "invalid_compatibility_requirement",
            "error",
            str(exc),
        )
        return
    if not compatible:
        _add_issue(
            issues,
            capability_id,
            dimension,
            "incompatible_version",
            "error",
            f"{dimension} {actual} does not satisfy {requirement}",
        )


def dependency_report(
    *,
    index: Mapping[str, Any] | None = None,
    tool_manifests: Iterable[ToolContract] | None = None,
    knowledge_manifests: Iterable[KnowledgeContract] | None = None,
    secmind_version: str | None = None,
    runtime_version: str | None = None,
) -> DependencyReport:
    """Resolve capability dependencies and check deterministic compatibility."""

    selected_version = secmind_version or _secmind_version()
    selected_runtime = runtime_version or platform.python_version()
    selected_tools = (
        tuple(load_tool_manifests()) if tool_manifests is None else tuple(tool_manifests)
    )
    selected_knowledge = (
        tuple(load_knowledge_manifests())
        if knowledge_manifests is None
        else tuple(knowledge_manifests)
    )
    records_list = [
        *_skill_records(index),
        *_tool_records(selected_tools),
        *_knowledge_records(selected_knowledge),
        *_mcp_records(selected_version),
    ]
    records: dict[str, dict[str, Any]] = {}
    for record in records_list:
        if record["id"] in records:
            raise DependencyResolutionError(f"duplicate capability id: {record['id']}")
        records[record["id"]] = record

    issues: list[DependencyIssue] = []
    edge_count = _validate_edges(records, issues)
    resolved_order = _detect_cycles(records, issues)
    _check_compatibility(
        records,
        issues,
        secmind_version=selected_version,
        runtime_version=selected_runtime,
    )
    return DependencyReport(
        total_capabilities=len(records),
        total_dependencies=edge_count,
        resolved_order=resolved_order,
        issues=tuple(issues),
    )


def resolve_dependency_order(
    *,
    index: Mapping[str, Any] | None = None,
    tool_manifests: Iterable[ToolContract] | None = None,
    knowledge_manifests: Iterable[KnowledgeContract] | None = None,
) -> tuple[str, ...]:
    """Return a deterministic load order or raise on graph errors."""

    report = dependency_report(
        index=index,
        tool_manifests=tool_manifests,
        knowledge_manifests=knowledge_manifests,
    )
    if not report.ok:
        messages = "; ".join(issue.message for issue in report.errors)
        raise DependencyResolutionError(messages)
    return report.resolved_order
