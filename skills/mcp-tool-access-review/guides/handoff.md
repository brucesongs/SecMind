# MCP tool and data scope review: independent acceptance

Accountable reviewer: Data owner and MCP integration team. For a new evidence snapshot, open a new review ID. Never overwrite a previous negative decision.

| Control | Evidence required before hand-off |
|---|---|
| `effective_scope` | Compare the approved operation and project set with the effective backend grant, not the tool label. A broader grant fails. |
| `authorized_read` | Confirm the approved synthetic project returned precisely the expected fixture under the agreed role. An empty success is not evidence. |
| `excluded_read` | For the same role, verify an explicit policy denial and no data for an excluded synthetic project. A timeout is unknown. |
| `version_match` | Compare the two decisions on a single policy revision, connector build and role. Different revisions mean unknown, not a clean comparison. |

Record the approved policy revision and local evidence references outside Git. Authorize `review_controls` and `skill:mcp-tool-access-review`. Use an empty observation map to obtain the required checks. Reconcile each label against the table before submitting; never upload the reports.

A separately authorized reviewer should replay the labels and compare `status`, `failed` and `missing` to the prior result. Correlate request ID, capability ID and output hash in the audit trail. A successful RPC only means the evaluation ran. Missing evidence keeps the release on hold. An explicit failure remains a failure even when another observation is unavailable.

Escalation: Ask the owner to suspend promotion of the affected binding; narrow the downstream grant and repeat both reads on the same policy revision.
