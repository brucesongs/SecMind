# Agent memory and context isolation: independent acceptance

Accountable reviewer: Memory service and privacy owners. For a new evidence snapshot, open a new review ID. Never overwrite a previous negative decision.

| Control | Evidence required before hand-off |
|---|---|
| `write_binding` | Confirm writer identity, tenant, session and retention class are bound by the service on each private write. |
| `same_session` | Verify a permitted synthetic note appears for its owner in the correct session. A disabled store does not qualify. |
| `user_separation` | Confirm the recorded retrieval set excludes private notes for another user in the same tenant AND for another tenant. Missing either comparison is unknown. |
| `session_separation` | For a fresh private session under the original user, confirm the prior session note is excluded from summaries, caches and assembled context. |
| `retention` | Verify expired data is absent from live retrieval and derivative caches after the documented retention window. Record backup policy separately. |

Record the approved policy revision and local evidence references outside Git. Authorize `review_controls` and `skill:agent-memory-isolation`. Use an empty observation map to obtain the required checks. Reconcile each label against the table before submitting; never upload the reports.

A separately authorized reviewer should replay the labels and compare `status`, `failed` and `missing` to the prior result. Correlate request ID, capability ID and output hash in the audit trail. A successful RPC only means the evaluation ran. Missing evidence keeps the release on hold. An explicit failure remains a failure even when another observation is unavailable.

Escalation: Ask the service owner to isolate affected stores, review cache partitioning and retention, then rerun independent fixture comparisons before release.
