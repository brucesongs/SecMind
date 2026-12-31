"""Offline comparisons on bounded, synthetic or sanitized inputs only."""

import argparse
import json
import re
import sys

from .permission_check import _unique_keys

OPERATIONS = {
    "check_inference_quota": "tool:inference-quota",
    "check_export_fields": "tool:export-fields",
}
LIMIT = 10**12
FIELD = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,63}")


def schema(properties):
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


QUOTA = schema(
    {
        "unit": {"type": "string", "enum": ["tokens", "requests"]},
        "window_seconds": {"type": "integer", "minimum": 1, "maximum": 31536000},
        "limit": {"type": "integer", "minimum": 0, "maximum": LIMIT},
    }
)
FIELDS = {
    "type": "array",
    "items": {"type": "string", "pattern": "^" + FIELD.pattern + "$"},
    "maxItems": 128,
    "uniqueItems": True,
}
INPUTS = {
    "check_inference_quota": schema({"approved": QUOTA, "configured": QUOTA}),
    "check_export_fields": schema(
        dict.fromkeys(["permitted", "required", "observed"], FIELDS)
    ),
}
OUTPUTS = {
    "check_inference_quota": schema(
        {
            "status": {"enum": ["within_limit", "over_limit", "incomparable"]},
            "difference": {"type": ["integer", "null"]},
        }
    ),
    "check_export_fields": schema(
        {
            "status": {"enum": ["match", "mismatch", "insufficient_evidence"]},
            "unexpected": FIELDS,
            "missing": FIELDS,
        }
    ),
}


def _quota(row):
    if (
        not isinstance(row, dict)
        or row.keys() != QUOTA["properties"].keys()
        or row["unit"] not in ("tokens", "requests")
    ):
        raise ValueError("invalid quota")
    for key in ("window_seconds", "limit"):
        rule = QUOTA["properties"][key]
        if (
            type(row[key]) is not int
            or not rule["minimum"] <= row[key] <= rule["maximum"]
        ):
            raise ValueError("invalid quota bounds")
    return row


def _fields(items):
    if (
        not isinstance(items, list)
        or len(items) > 128
        or not all(isinstance(k, str) and FIELD.fullmatch(k) for k in items)
        or len(set(items)) != len(items)
    ):
        raise ValueError("use distinct field names only")
    return set(items)


def compare(operation, args):
    if (
        operation not in OPERATIONS
        or not isinstance(args, dict)
        or args.keys() != INPUTS[operation]["properties"].keys()
    ):
        raise ValueError("invalid comparison input")
    if operation == "check_inference_quota":
        a, b = _quota(args["approved"]), _quota(args["configured"])
        if (a["unit"], a["window_seconds"]) != (b["unit"], b["window_seconds"]):
            return {"status": "incomparable", "difference": None}
        delta = b["limit"] - a["limit"]
        return {
            "status": "over_limit" if delta > 0 else "within_limit",
            "difference": delta,
        }
    allowed, required, seen = (
        _fields(args[k]) for k in ("permitted", "required", "observed")
    )
    if not required <= allowed:
        raise ValueError("required fields must be permitted")
    extra, missing = sorted(seen - allowed), sorted(required - seen)
    status = "mismatch" if extra or missing else "match"
    if not seen and not missing:
        status = "insufficient_evidence"
    return {"status": status, "unexpected": extra, "missing": missing}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=OPERATIONS)
    op = parser.parse_args().operation
    try:
        data = sys.stdin.buffer.read(65537)
        if len(data) > 65536:
            raise ValueError("oversize input")
        result = compare(op, json.loads(data, object_pairs_hook=_unique_keys))
    except (ValueError, RecursionError):
        parser.error("invalid or oversized comparison input")
    print(json.dumps(result, sort_keys=True))
    if result["status"] not in ("match", "within_limit"):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
