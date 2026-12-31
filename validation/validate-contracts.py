#!/usr/bin/env python3
"""Validate Tool manifests, capability dependencies, and compatibility.

This gate does not execute the tools.  It validates their contracts and the
deterministic capability graph before an agent is allowed to compose them.
"""

from __future__ import annotations

import argparse
import json
import sys

from secmind.dependency_resolution import dependency_report
from secmind.knowledge_contract import load_knowledge_manifests
from secmind.tools_contract import load_tool_manifests


def build_report() -> dict:
    tool_manifests = load_tool_manifests()
    knowledge_manifests = load_knowledge_manifests()
    report = dependency_report(tool_manifests=tool_manifests)
    document = report.to_dict()
    document["tools"] = {
        "total": len(tool_manifests),
        "ids": [manifest.id for manifest in tool_manifests],
    }
    document["knowledge"] = {
        "total": len(knowledge_manifests),
        "ids": [manifest.id for manifest in knowledge_manifests],
    }
    return document


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args()

    document = build_report()
    if args.json:
        print(json.dumps(document, ensure_ascii=False, indent=2))
    else:
        print(
            "SecMind contract validation: "
            f"{document['total_capabilities']} capabilities, "
            f"{document['total_dependencies']} dependencies"
        )
        print(
            f"Tools: {document['tools']['total']} "
            f"({', '.join(document['tools']['ids'])})"
        )
        print(
            f"Knowledge: {document['knowledge']['total']} "
            f"({', '.join(document['knowledge']['ids'])})"
        )
        print(
            f"Issues: {document['issue_count']} "
            f"({document['by_severity'].get('error', 0)} errors, "
            f"{document['by_severity'].get('warning', 0)} warnings)"
        )
        for issue in document["issues"]:
            prefix = "ERROR" if issue["severity"] == "error" else "WARN"
            print(
                f"  {prefix} {issue['capability_id']} -> {issue['dependency']}: "
                f"{issue['message']}"
            )
    sys.exit(0 if document["ok"] else 1)


if __name__ == "__main__":
    main()
