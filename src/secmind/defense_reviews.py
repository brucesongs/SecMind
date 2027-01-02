"""Local, read-only review of sanitized control observations, never live access."""

import json

from .assets import ROOT

SKILLS = ROOT / "skills"
PROFILES = (
    "mcp-tool-access-review",
    "agent-identity-isolation",
    "agent-memory-isolation",
    "software-supply-chain-governance",
    "kubernetes-hardening",
    "kubernetes-network-isolation",
    "ai-asset-protection",
    "data-protection-engineering",
    "incident-response-orchestration",
)


def review_controls(name: str, observations: dict) -> dict:
    if name not in PROFILES:
        raise ValueError("unsupported review profile")
    profile = json.loads((SKILLS / name / "review.json").read_text(encoding="utf-8"))
    if not isinstance(profile, dict) or not isinstance(profile.get("checks"), dict):
        raise TypeError("invalid profile")
    rules = profile["checks"]
    # An older aggregate cannot attest two boundaries. Never invent the failing one.
    legacy_failure = False
    if (
        name == "agent-memory-isolation"
        and isinstance(observations, dict)
        and "user_separation" in observations
    ):
        if {"same_tenant_user", "cross_tenant"}.intersection(observations):
            raise ValueError("conflicting memory review formats")
        observations = observations.copy()
        previous = observations.pop("user_separation")
        if previous not in ("pass", "fail", "unknown"):
            raise ValueError("invalid legacy observation")
        legacy_failure = previous == "fail"
    if (
        not isinstance(observations, dict)
        or not rules
        or observations.keys() - rules.keys()
    ):
        raise ValueError("invalid review fields")
    checks = {}
    signals = profile["signals"]
    for key in rules:
        raw = observations.get(key, "unknown")
        if not isinstance(raw, str):
            raise TypeError("invalid observation type")
        label = signals.get(key, {}).get(raw, raw)
        if label not in ("pass", "fail", "unknown"):
            raise ValueError("invalid observation")
        checks[key] = label
    failed = [k for k, v in checks.items() if v == "fail"]
    missing = [k for k, v in checks.items() if v == "unknown"]
    if legacy_failure:
        failed.append("user_separation")
    return {
        "id": f"skill:{name}",
        "status": "fail" if failed else "insufficient_evidence" if missing else "pass",
        "failed": failed,
        "missing": missing,
        "criteria": rules,
        "signals": signals,
        "owner": profile["owner"],
        "next_step": profile["response"]
        if failed
        else (
            "Collect missing evidence for this revision."
            if missing
            else "Have the owner sign off on the assessed snapshot only."
        ),
        "scope": "Supplied observations only; no live verification or authorization.",
    }
