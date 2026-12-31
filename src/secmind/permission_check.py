"""Compare sanitized, exact SecMind allow-list snapshots. No files or network."""

import json
import re
import sys

TOOL_ID = "tool:mcp-permission-check"
FIELDS = ("tools", "capabilities")
_ID = re.compile(r"(?:skill|tool|knowledge|mcp|layer):[a-z0-9][a-z0-9._-]{0,95}")
_NAME = re.compile(r"[a-z][a-z0-9_]{0,63}")
SET_SCHEMA = {
    "type": "object",
    "properties": {
        k: {
            "type": "array",
            "items": {
                "type": "string",
                "pattern": "^" + (_NAME if k == "tools" else _ID).pattern + "$",
            },
            "maxItems": 128,
            "uniqueItems": True,
        }
        for k in FIELDS
    },
    "required": list(FIELDS),
    "additionalProperties": False,
}
INPUT_SCHEMA = {
    "type": "object",
    "properties": {"approved": SET_SCHEMA, "configured": SET_SCHEMA},
    "required": ["approved", "configured"],
    "additionalProperties": False,
}
OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "status": {"enum": ["match", "mismatch", "insufficient_evidence"]},
        "extra": SET_SCHEMA,
        "missing": SET_SCHEMA,
        "scope": {"type": "string"},
    },
    "required": ["status", "extra", "missing", "scope"],
    "additionalProperties": False,
}


def _snapshot(data):
    if not isinstance(data, dict) or set(data) != set(FIELDS):
        raise ValueError("expected tools and capabilities")
    result = {}
    for key, pattern in [("tools", _NAME), ("capabilities", _ID)]:
        values = data[key]
        if (
            not isinstance(values, list)
            or len(values) > 128
            or not all(isinstance(v, str) and pattern.fullmatch(v) for v in values)
        ):
            raise ValueError(
                "use at most 128 exact, sanitized IDs per list; patterns are not supported"
            )
        result[key] = set(values)
        if len(values) != len(result[key]):
            raise ValueError("duplicate ID")
    return result


def check_permissions(approved, configured):
    expected = _snapshot(approved)
    current = _snapshot(configured)
    extra = {k: sorted(current[k] - expected[k]) for k in FIELDS}
    missing = {k: sorted(expected[k] - current[k]) for k in FIELDS}
    status = "match"
    if any(extra.values()) or any(missing.values()):
        status = "mismatch"
    elif not all(expected.values()):
        status = "insufficient_evidence"
    return {
        "status": status,
        "extra": extra,
        "missing": missing,
        "scope": "Exact allow-list comparison only; not runtime authorization or proof of downstream access.",
    }


def _unique_keys(entries):
    result = {}
    for field, value in entries:
        if field in result:
            raise ValueError("duplicate snapshot field")
        result[field] = value
    return result


def main():
    try:
        data = sys.stdin.buffer.read(65537)
        if len(data) > 65536:
            raise ValueError("snapshot too large")
        request = json.loads(data, object_pairs_hook=_unique_keys)
        if not isinstance(request, dict) or set(request) != {"approved", "configured"}:
            raise ValueError("invalid input")
        result = check_permissions(**request)
    except (ValueError, RecursionError):
        print("invalid permission snapshot", file=sys.stderr)
        raise SystemExit(2)
    print(json.dumps(result, sort_keys=True))
    if result["status"] != "match":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
