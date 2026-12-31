# Kubernetes namespace admission review — evidence handoff

Owner: Cluster policy owner. Record policy revision, observation time, sanitized case IDs and previous review ID locally. Do not transfer source material into the MCP request.

1. **`policy_scope`** — Match namespace, effective policy level and version to the approved baseline. Treat unknown defaults as missing.
2. **`enforcement`** — Where blocking is required, compare the actual Pod admission decision to the expected rejection. A warning alone fails.
3. **`valid_workload`** — Verify the compliant fixture was admitted by that same revision, not merely accepted as a deployment template.
4. **`exceptions`** — Check approved exemption identities, scope and expiry; unexplained exceptions fail.

`missing_pod_decision` requires additional evidence; `warning_only` is a confirmed exception. Ask the owner to reconcile effective namespace policy, exemptions and approved workload requirements before changing enforcement. Before accepting a new observation, compare the same scope and policy version. Verify the request, target and output hash in the audit chain. No automatic closure.
