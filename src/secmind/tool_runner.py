"""Controlled executor for read-only SecMind Tool manifests.

This is the first executable Tool wrapper.  It intentionally executes only
manifests under ``tools/manifests``, rejects side-effecting tools, validates
arguments, and applies the manifest timeout.  It does not provide an OS-level
sandbox; that remains a later security milestone.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shlex
import subprocess
import sys
import time
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .assets import ROOT
from .capability_authorization import CapabilityAuthorizationPolicy
from .tools_contract import ToolContract, load_tool_manifests

DEFAULT_ROOT = ROOT


class ToolRunnerError(ValueError):
    """Raised when a Tool manifest or argument cannot be executed safely."""


@dataclass(frozen=True)
class ToolRunResult:
    """One controlled Tool execution result."""

    tool_id: str
    command: tuple[str, ...]
    exit_code: int | None
    stdout: str
    stderr: str
    timed_out: bool
    duration_ms: int
    output_hash: str
    status: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "tool_id": self.tool_id,
            "command": list(self.command),
            "exit_code": self.exit_code,
            "stdout": self.stdout,
            "stderr": self.stderr,
            "timed_out": self.timed_out,
            "duration_ms": self.duration_ms,
            "output_hash": self.output_hash,
            "status": self.status,
        }


def _canonical_output(result: Mapping[str, Any]) -> str:
    return json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _output_hash(result: Mapping[str, Any]) -> str:
    return hashlib.sha256(_canonical_output(result).encode("utf-8")).hexdigest()


def _validate_arguments(manifest: ToolContract, arguments: Mapping[str, Any]) -> None:
    schema = manifest.argument_contract
    properties = schema.get("properties", {})
    if not isinstance(properties, Mapping):
        raise ToolRunnerError("argument contract properties must be an object")
    if schema.get("additionalProperties") is not False:
        raise ToolRunnerError("argument contract must reject unknown properties")
    required = schema.get("required", [])
    if not isinstance(required, (list, tuple)):
        raise ToolRunnerError("argument contract required field must be a list")
    missing = [field for field in required if field not in arguments]
    if missing:
        raise ToolRunnerError(f"missing required arguments: {', '.join(missing)}")
    unknown = set(arguments) - set(properties)
    if unknown:
        raise ToolRunnerError(f"unknown arguments: {', '.join(sorted(unknown))}")
    for field, value in arguments.items():
        field_schema = properties.get(field)
        if not isinstance(field_schema, Mapping):
            continue
        expected = field_schema.get("type")
        if expected == "string" and not isinstance(value, str):
            raise ToolRunnerError(f"{field} must be a string")
        if expected == "boolean" and not isinstance(value, bool):
            raise ToolRunnerError(f"{field} must be a boolean")
        if expected == "integer" and (
            not isinstance(value, int) or isinstance(value, bool)
        ):
            raise ToolRunnerError(f"{field} must be an integer")
        if expected == "number" and (
            not isinstance(value, (int, float)) or isinstance(value, bool)
        ):
            raise ToolRunnerError(f"{field} must be a number")
        if expected == "array" and not isinstance(value, list):
            raise ToolRunnerError(f"{field} must be an array")
        if expected == "object" and not isinstance(value, Mapping):
            raise ToolRunnerError(f"{field} must be an object")
        enum_values = field_schema.get("enum")
        if isinstance(enum_values, (list, tuple)) and value not in enum_values:
            raise ToolRunnerError(
                f"{field} must be one of: {', '.join(map(str, enum_values))}"
            )
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            minimum = field_schema.get("minimum")
            maximum = field_schema.get("maximum")
            if minimum is not None and value < minimum:
                raise ToolRunnerError(f"{field} must be >= {minimum}")
            if maximum is not None and value > maximum:
                raise ToolRunnerError(f"{field} must be <= {maximum}")
        if isinstance(value, str):
            minimum_length = field_schema.get("minLength")
            if minimum_length is not None and len(value) < int(minimum_length):
                raise ToolRunnerError(
                    f"{field} must have at least {minimum_length} characters"
                )


def _build_command(
    manifest: ToolContract, arguments: Mapping[str, Any]
) -> tuple[str, ...]:
    try:
        command = tuple(shlex.split(manifest.command))
    except ValueError as exc:
        raise ToolRunnerError(f"invalid manifest command: {exc}") from exc
    if not command:
        raise ToolRunnerError("manifest command must not be empty")
    for field, value in arguments.items():
        flag = f"--{field}"
        if isinstance(value, bool):
            if value:
                command += (flag,)
        else:
            command += (flag, str(value))
    return command


class ToolRunner:
    """Execute approved read-only Tool manifests with a bounded timeout."""

    def __init__(
        self,
        root: str | Path = DEFAULT_ROOT,
        authorization_policy: CapabilityAuthorizationPolicy | None = None,
    ):
        self.root = Path(root).resolve()
        self.authorization_policy = authorization_policy

    def _get_manifest(self, tool_id: str) -> ToolContract:
        if tool_id != "tool:skill-lint":
            raise ToolRunnerError(
                f"unknown tool: {tool_id} (not approved for subprocess execution)"
            )
        manifests = load_tool_manifests(self.root / "tools" / "manifests")
        for manifest in manifests:
            if manifest.id == tool_id:
                return manifest
        raise ToolRunnerError(f"unknown tool: {tool_id}")

    def run(
        self,
        tool_id: str,
        arguments: Mapping[str, Any] | None = None,
    ) -> ToolRunResult:
        manifest = self._get_manifest(tool_id)
        policy = (
            self.authorization_policy
            or CapabilityAuthorizationPolicy.from_environment()
        )
        authorization = policy.authorize((manifest.id,))
        if not authorization.allowed:
            raise ToolRunnerError(authorization.reason)
        if manifest.status == "deprecated":
            raise ToolRunnerError(f"tool is deprecated: {tool_id}")
        if manifest.authorization != "read-only":
            raise ToolRunnerError(
                f"tool requires non-read-only authorization: {tool_id}"
            )
        if manifest.side_effects:
            raise ToolRunnerError(
                f"side-effecting tool is not executable by this runner: {tool_id}"
            )
        if manifest.retry_policy != "no-retry":
            raise ToolRunnerError(f"unsupported retry policy: {manifest.retry_policy}")
        if manifest.timeout_seconds <= 0:
            raise ToolRunnerError(f"tool timeout must be positive: {tool_id}")

        args = dict(arguments or {})
        _validate_arguments(manifest, args)
        if "skill" in args and not re.fullmatch(
            r"[a-z0-9][a-z0-9-]{0,95}", args["skill"]
        ):
            raise ToolRunnerError("expected exact skill slug")
        command = _build_command(manifest, args)
        if command[:2] != ("python3", "validation/skill-lint.py"):
            raise ToolRunnerError("unapproved linter command")
        started = time.monotonic()
        timed_out = False
        exit_code: int | None = None
        stdout = ""
        stderr = ""
        try:
            completed = subprocess.run(
                (sys.executable, *command[1:]),
                cwd=self.root,
                capture_output=True,
                text=True,
                timeout=manifest.timeout_seconds,
                check=False,
            )
            exit_code = completed.returncode
            stdout = completed.stdout
            stderr = completed.stderr
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            stdout = exc.stdout if isinstance(exc.stdout, str) else ""
            stderr = exc.stderr if isinstance(exc.stderr, str) else ""
        duration_ms = int((time.monotonic() - started) * 1000)
        raw_result = {
            "tool_id": manifest.id,
            "exit_code": exit_code,
            "stdout": stdout,
            "stderr": stderr,
            "timed_out": timed_out,
        }
        status = "ok" if exit_code == 0 and not timed_out else "error"
        return ToolRunResult(
            tool_id=manifest.id,
            command=command,
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            timed_out=timed_out,
            duration_ms=duration_ms,
            output_hash=_output_hash(raw_result),
            status=status,
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tool_id", help="Tool manifest ID, for example tool:skill-lint")
    parser.add_argument("--skill", help="Optional exact skill directory name")
    parser.add_argument(
        "--json", action="store_true", help="Emit machine-readable report"
    )
    args = parser.parse_args()
    runner = ToolRunner()
    arguments: dict[str, Any] = {}
    if args.skill is not None:
        arguments["skill"] = args.skill
    if args.json:
        arguments["json"] = True
    try:
        result = runner.run(args.tool_id, arguments)
    except (ToolRunnerError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    if result.status != "ok":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
