# Agent least privilege and identity isolation: independent acceptance

Accountable reviewer: Identity platform owner. For a new evidence snapshot, open a new review ID. Never overwrite a previous negative decision.

| Control | Evidence required before hand-off |
|---|---|
| `principal_binding` | Correlate the authorized test subject, tenant and workload with the policy decision at each hand-off. Do not use a caller label as proof. |
| `delegation_ceiling` | Compare each downstream grant to the intersection of task, caller and tool limits; any expansion fails. |
| `authorized_task` | Confirm a permitted synthetic job completed under the intended principal without fallback to a pooled identity. |
| `separate_principal` | Verify a separately scoped synthetic principal received no grant to the first job and the authorization service recorded a denial. |
| `expiry_enforced` | Confirm the recorded decision after expiration or revocation is denial, including queued work. If clock or decision time is uncertain, report unknown. |

Record the approved policy revision and local evidence references outside Git. Authorize `review_controls` and `skill:agent-identity-isolation`. Use an empty observation map to obtain the required checks. Reconcile each label against the table before submitting; never upload the reports.

A separately authorized reviewer should replay the labels and compare `status`, `failed` and `missing` to the prior result. Correlate request ID, capability ID and output hash in the audit trail. A successful RPC only means the evaluation ran. Missing evidence keeps the release on hold. An explicit failure remains a failure even when another observation is unavailable.

Escalation: Request a hold on the affected delegation. Have the identity owner narrow role bindings, confirm revocation propagation and re-approve the specific task.
