# Network isolation handoff

Record the scope ID, policy and workload revisions, evidence window, reviewer and sanitized references outside the repository. Distinguish source egress and destination ingress. Keep the approval baseline separate from the observed result.

- Policy status without a matching traffic decision: ask the networking owner for evidence; do not sign off.
- Unexpected delivery: refer the discrepancy to the policy owner, retaining other missing items.
- Missing permitted flow: ask the workload owner for the positive control result.
- Recheck after a policy, label, provider or workload change. Do not combine decisions from different revisions.

Use the MCP request ID to correlate the audit decision and result digest. Raw records stay with the owner. A successful tool call is not evidence that the control passed.
