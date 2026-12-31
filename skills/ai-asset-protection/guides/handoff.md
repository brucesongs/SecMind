# AI inference quota protection — evidence handoff

Owner: Model service and budget owners. Record policy revision, observation time, sanitized case IDs and previous review ID locally. Do not transfer source material into the MCP request.

1. **`asset_owner`** — Tie the approved model deployment, tenant, period and unit to a named budget owner.
2. **`quota_scope`** — Compare normalised token ceilings only for the same deployment and time window. A higher ceiling than approved fails.
3. **`enforced_limit`** — Check the supplied over-limit decision for a mandatory hard cap. Notification alone fails; absent records are unknown.
4. **`normal_use`** — Confirm normal work remains available and that budget events reach the accountable team.

`decision_unavailable` requires additional evidence; `alert_only` is a confirmed exception. Request owner review of the effective limit and cost notification path. Verify ordinary work remains available. Before accepting a new observation, compare the same scope and policy version. Verify the request, target and output hash in the audit chain. No automatic closure.
