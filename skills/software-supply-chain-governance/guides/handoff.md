# Software supply chain governance: independent acceptance

Accountable reviewer: Release engineering and dependency owners. For a new evidence snapshot, open a new review ID. Never overwrite a previous negative decision.

| Control | Evidence required before hand-off |
|---|---|
| `inventory` | Match selected package identity, resolved dependency versions and source to the approved lockfile and change record. Reconcile each deviation. |
| `subject_match` | Confirm the trusted verifier bound the provenance subject to the exact candidate digest, not merely a version label. |
| `trusted_builder` | Require a successful independent verification of the envelope signature, provenance type and signer-builder pair against maintained trust policy. Missing verifier output is unknown. |
| `build_inputs` | Compare the canonical source, build type and external build parameters to release expectations. Reject unexplained inputs. |
| `release_gate` | Check the approved fixture passed and a mismatched fixture was held by the promotion gate; an advisory-only report is not enforcement. |

Record the approved policy revision and local evidence references outside Git. Authorize `review_controls` and `skill:software-supply-chain-governance`. Use an empty observation map to obtain the required checks. Reconcile each label against the table before submitting; never upload the reports.

A separately authorized reviewer should replay the labels and compare `status`, `failed` and `missing` to the prior result. Correlate request ID, capability ID and output hash in the audit trail. A successful RPC only means the evaluation ran. Missing evidence keeps the release on hold. An explicit failure remains a failure even when another observation is unavailable.

Escalation: Recommend holding promotion, obtaining a corrected inventory and independent verifier verdict, and retaining the last approved artifact pending a new review.
