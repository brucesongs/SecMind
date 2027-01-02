"""Package an explicit list of reviewed assets for the installed registry."""

import ast
import json
from pathlib import Path
from shutil import copyfile

from setuptools import setup
from setuptools.command.build_py import build_py


def literal(module, key):
    tree = ast.parse(Path("src/secmind", module).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == key:
            return ast.literal_eval(node.value)
    raise ValueError(key)


class BuildAssets(build_py):
    def run(self):
        super().run()
        root = Path(self.build_lib, "secmind", "_assets")
        profiles = literal("defense_reviews.py", "PROFILES")
        names = literal("skill_content.py", "DOCUMENTS")
        assets = ["VERSION", "docs/skills/SKILL_INDEX.json", "validation/skill-lint.py"]
        for skill in profiles:
            assets.extend(
                f"skills/{skill}/{file}" for file in (*names.values(), "review.json")
            )
        for pack in (
            "agent-memory-boundaries",
            "capability-contract",
            "mcp-read-scope",
            "release-provenance",
            "inference-limits",
            "pod-admission",
            "network-policy-scope",
            "response-handoff",
            "telemetry-minimization",
        ):
            assets.extend(
                [
                    f"knowledge/manifests/{pack}.json",
                    f"knowledge/packs/{pack}/facts.json",
                ]
            )
        for tool in (
            "skill-lint",
            "mcp-permission-check",
            "export-fields",
            "inference-quota",
        ):
            assets.append(f"tools/manifests/{tool}.json")
        if root.exists():
            stale = {
                str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()
            } - set(assets)
            if stale:
                raise ValueError("unexpected build assets; build in a clean directory")
        index = json.loads(Path(assets[1]).read_text(encoding="utf-8"))
        if index["metadata"]["secmind_version"] != Path("VERSION").read_text().strip():
            raise ValueError("Regenerate the skill index before building")
        for item in assets:
            path = Path(item)
            if path.resolve() != Path.cwd() / path:
                raise ValueError("asset must be a regular file inside the checkout")
            dest = root / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            copyfile(path, dest)


setup(cmdclass={"build_py": BuildAssets})
