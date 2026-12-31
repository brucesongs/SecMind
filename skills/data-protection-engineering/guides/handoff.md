# Data protection for exported telemetry — evidence handoff

Owner: Privacy and observability owners. Record policy revision, observation time, sanitized case IDs and previous review ID locally. Do not transfer source material into the MCP request.

1. **`field_scope`** — Match required and permitted field identifiers to the specific destination and purpose.
2. **`redaction`** — Confirm the approved synthetic redaction report covers nested and free text values. Unmasked sensitive content fails.
3. **`usefulness`** — Confirm that event type and a safe correlation reference survive redaction.
4. **`lifecycle`** — Confirm authorized recipients, transfer protection, retention window and disposal evidence for the export.

`sample_missing` requires additional evidence; `unmasked_fixture` is a confirmed exception. Ask the owner to limit the export, check affected recipients and validate the corrected redaction policy. Before accepting a new observation, compare the same scope and policy version. Verify the request, target and output hash in the audit chain. No automatic closure.
