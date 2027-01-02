# Agent memory and context isolation: independent acceptance

Accountable reviewer: Memory service and privacy owners. For a new evidence snapshot, open a new review ID. Never overwrite a previous negative decision.

| Control | Evidence required before hand-off |
|---|---|
| `write_binding` | Confirm writer identity, tenant, session and retention class are bound by the service on each private write. |
| `same_session` | Verify a permitted synthetic note appears for its owner in the correct session. A disabled store does not qualify. |
| `same_tenant_user` | Confirm the owner's private note is absent from retrieval results for another user in the same tenant under the same policy revision. |
| `cross_tenant` | Independently confirm the owner's private note is absent from retrieval results for a user in another tenant under that revision. |
| `session_separation` | For a fresh private session under the original user, confirm the prior session note is excluded from summaries, caches and assembled context. |
| `retention` | Verify expired data is absent from live retrieval and derivative caches after the documented retention window. Record backup policy separately. |

Record the approved policy revision and local evidence references outside Git. Authorize `review_controls` and `skill:agent-memory-isolation`. Use an empty observation map to obtain the required checks. Reconcile each label against the table before submitting; never upload the reports.

A separately authorized reviewer should replay the labels and compare `status`, `failed` and `missing` to the prior result. Correlate request ID, capability ID and output hash in the audit trail. A successful RPC only means the evaluation ran. Missing evidence keeps the release on hold. An explicit failure remains a failure even when another observation is unavailable.

Escalation: Ask the service owner to isolate affected stores, review cache partitioning and retention, then rerun independent fixture comparisons before release.

For each private boundary retain a separate local decision reference. Escalate a failed control even if the other result is unknown. Do not attribute a legacy failure to either boundary without the original evidence.
