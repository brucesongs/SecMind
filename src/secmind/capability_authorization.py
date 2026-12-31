"""Capability-level authorization for SecMind operations.

MCP tool allow-lists remain the outer boundary.  This module adds a second,
finer boundary based on the actual capability ID selected by a request.
"""

from __future__ import annotations

import os
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from fnmatch import fnmatchcase
from typing import Any

from .baselines import OPERATIONS
from .permission_check import TOOL_ID as PERMISSION_CHECK_ID

DEFAULT_ALLOWED_PATTERNS = frozenset({"*"})
MCP_REGISTRY_CAPABILITY_ID = "mcp:secmind-capability-registry"


@dataclass(frozen=True)
class CapabilityAuthorizationDecision:
    """Result of authorizing one or more capability IDs."""

    allowed: bool
    reason: str
    target_capability_ids: tuple[str, ...]


class CapabilityAuthorizationPolicy:
    """Allow-list exact capability IDs or glob patterns."""

    def __init__(self, allowed_patterns: Iterable[str] | None = None):
        patterns = set(
            DEFAULT_ALLOWED_PATTERNS if allowed_patterns is None else allowed_patterns
        )
        if not patterns or any(not pattern.strip() for pattern in patterns):
            raise ValueError("allowed capability patterns must not be empty")
        self.allowed_patterns = frozenset(pattern.strip() for pattern in patterns)

    @classmethod
    def from_environment(cls) -> CapabilityAuthorizationPolicy:
        raw = os.getenv("SECMIND_ALLOWED_CAPABILITIES")
        if raw is None:
            return cls(DEFAULT_ALLOWED_PATTERNS)
        patterns = {item.strip() for item in raw.split(",") if item.strip()}
        if not patterns:
            raise ValueError("SECMIND_ALLOWED_CAPABILITIES must not be empty")
        return cls(patterns)

    def allows(self, capability_id: str) -> bool:
        return any(
            fnmatchcase(capability_id, pattern) for pattern in self.allowed_patterns
        )

    def authorize(
        self,
        capability_ids: Iterable[str],
    ) -> CapabilityAuthorizationDecision:
        targets = tuple(
            dict.fromkeys(capability_id.strip() for capability_id in capability_ids)
        )
        if not targets:
            return CapabilityAuthorizationDecision(
                allowed=False,
                reason="no target capability was selected",
                target_capability_ids=(),
            )
        denied = [target for target in targets if not self.allows(target)]
        if denied:
            return CapabilityAuthorizationDecision(
                allowed=False,
                reason="capability is not in the allow-list: " + ", ".join(denied),
                target_capability_ids=targets,
            )
        return CapabilityAuthorizationDecision(
            allowed=True,
            reason="all target capabilities are in the allow-list",
            target_capability_ids=targets,
        )

    def authorize_tool_call(
        self,
        tool_name: str,
        arguments: Mapping[str, Any] | None = None,
    ) -> CapabilityAuthorizationDecision:
        args = dict(arguments or {})
        targets = target_capabilities_for_tool(tool_name, args)
        return self.authorize(targets)

    def filter_records(
        self,
        records: Iterable[Mapping[str, Any]],
        *,
        id_field: str = "id",
    ) -> tuple[Mapping[str, Any], ...]:
        """Return only records whose capability IDs are allowed."""

        return tuple(
            record for record in records if self.allows(str(record.get(id_field, "")))
        )


def target_capabilities_for_tool(
    tool_name: str,
    arguments: Mapping[str, Any] | None = None,
) -> tuple[str, ...]:
    """Map an MCP operation and arguments to concrete capability IDs."""

    args = dict(arguments or {})
    if tool_name in {"review_controls", "load_skill"} and not isinstance(
        args.get("name"), str
    ):
        return ()
    if tool_name in {"get_skill", "review_controls", "load_skill"}:
        name = str(args.get("name", "")).strip()
        return (f"skill:{name}",) if name else ()
    if tool_name in {"list_skills", "search_skills"}:
        return ("layer:skill",)
    if tool_name in OPERATIONS:
        return (OPERATIONS[tool_name],)
    if tool_name == "check_mcp_permissions":
        return (PERMISSION_CHECK_ID,)
    if tool_name in {"get_knowledge", "knowledge_freshness"}:
        knowledge_id = str(args.get("id", "")).strip()
        return (knowledge_id,) if knowledge_id else ()
    if tool_name in {"list_knowledge", "search_knowledge", "knowledge_inventory"}:
        return ("layer:knowledge",)
    if tool_name in {"capability_inventory", "dependency_check"}:
        return (MCP_REGISTRY_CAPABILITY_ID,)
    if tool_name == "run_tool":
        tool_id = str(args.get("tool_id", "")).strip()
        return (tool_id,) if tool_id else ()
    return ()
