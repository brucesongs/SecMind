# Incident response handoff review — evidence handoff

Owner: Incident lead and service owner. Record policy revision, observation time, sanitized case IDs and previous review ID locally. Do not transfer source material into the MCP request.

1. **`scope`** — Confirm affected service, decision owner, time range and approved record references.
2. **`response`** — Compare the documented response with the authorized plan and check any residual risk has a named owner.
3. **`recovery`** — Confirm restored business behavior and monitoring against the agreed baseline. Ticket status alone is insufficient.
4. **`follow_up`** — Check who accepted remaining work, when to revisit it and the conditions for reopening.

`ticket_only` requires additional evidence; `health_regressed` is a confirmed exception. Refer missing decisions to the incident lead; request an independent service health comparison before closure. Before accepting a new observation, compare the same scope and policy version. Verify the request, target and output hash in the audit chain. No automatic closure.
