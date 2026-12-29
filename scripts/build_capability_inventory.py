#!/usr/bin/env python3
"""Generate SecMind capability inventory documents."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from secmind.capability_registry import (
    TRACKS,
    capability_inventory,
    load_skill_index,
)


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INDEX = ROOT / "docs" / "skills" / "SKILL_INDEX.json"
DEFAULT_JSON = ROOT / "docs" / "product" / "CAPABILITY-INVENTORY.json"
DEFAULT_MD = ROOT / "docs" / "product" / "CAPABILITY-INVENTORY.md"


def _markdown_table(rows: list[tuple[str, Any]]) -> list[str]:
    return ["| Track | Count |", "|---|---:|"] + [f"| {key} | {value} |" for key, value in rows]


def render_markdown(inventory: dict[str, Any]) -> str:
    grouped = {track: [] for track in TRACKS}
    for record in inventory["capabilities"]:
        grouped[record["track"]].append(record["name"])
    total = inventory["total"]
    status_rows = list(inventory["by_status"].items())
    compliant = inventory["contract_compliant"]
    lines = [
        "# SecMind Capability Inventory",
        "",
        "> Generated from `docs/skills/SKILL_INDEX.json`. Classification and contract derivation are deterministic.",
        "",
        "## Summary",
        "",
        "| Track | Count | Share |",
        "|---|---:|---:|",
        *[f"| {track} | {count} | {count / total:.1%} |" for track, count in inventory["by_track"].items()],
        f"| **Total** | **{total}** | **100.0%** |",
        "",
        f"**Contract-complete capabilities**: {compliant} / {total} ({compliant / total:.1%})",
        "",
        "## Contract Status",
        "",
        "| Status | Count |",
        "|---|---:|",
        *[f"| {status} | {count} |" for status, count in status_rows],
        "",
        "## Risk Levels",
        "",
        "| Risk level | Count |",
        "|---|---:|",
        *[f"| {level} | {count} |" for level, count in inventory["by_risk_level"].items()],
        "",
        "## Track Definitions",
        "",
        "| Track | Focus |",
        "|---|---|",
        "| Red | Authorized offensive testing and attack-path research |",
        "| Blue | Detection, hardening, response, and defensive engineering |",
        "| Purple | Validation, regression, evidence, and cross-team testing |",
        "| Governance | Compliance, risk, audit, knowledge, and product management |",
        "",
        "## Capability Lists",
        "",
    ]
    for track in TRACKS:
        names = grouped[track]
        lines.extend([f"### {track.title()} ({len(names)})", "", ", ".join(f"`{name}`" for name in names), ""])
    lines.extend([
        "## Contract-Complete P0 Capabilities",
        "",
        ", ".join(
            f"`{record['name']}`"
            for record in inventory["capabilities"]
            if record["contract"]["contract_compliant"]
        ),
        "",
        "## Machine-Readable Contract",
        "",
        "See [CAPABILITY-INVENTORY.json](CAPABILITY-INVENTORY.json).",
        "",
    ])
    return "\n".join(lines).rstrip() + "\n"


def build_document(index_path: Path) -> dict[str, Any]:
    index = load_skill_index(index_path)
    return capability_inventory(index)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, default=DEFAULT_INDEX)
    parser.add_argument("--json-output", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--markdown-output", type=Path, default=DEFAULT_MD)
    args = parser.parse_args()

    document = build_document(args.index)
    args.json_output.parent.mkdir(parents=True, exist_ok=True)
    args.json_output.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.write_text(render_markdown(document), encoding="utf-8")
    print(f"wrote {args.json_output}")
    print(f"wrote {args.markdown_output}")


if __name__ == "__main__":
    main()
