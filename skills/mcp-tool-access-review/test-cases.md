# Acceptance cases: mcp-tool-access-review

Use the matching numbered JSON in payloads.md. No live data is required.

## TC-01: Complete evidence

- Arrange: load fixture 1 for `mcp-tool-access-review`.
- Act: submit as an authorized reviewer to `review_controls`.
- Assert: `pass`; verify the returned reasons against the listed checks and confirm the target ID in the audit.

## TC-02: Explicit contradiction

- Arrange: load fixture 2 for `mcp-tool-access-review`.
- Act: submit as an authorized reviewer to `review_controls`.
- Assert: `fail`; verify the returned reasons against the listed checks and confirm the target ID in the audit.

## TC-03: Unavailable decision

- Arrange: load fixture 3 for `mcp-tool-access-review`.
- Act: submit as an authorized reviewer to `review_controls`.
- Assert: `insufficient_evidence`; verify the returned reasons against the listed checks and confirm the target ID in the audit.

## TC-04: Missing record

- Arrange: load fixture 4 for `mcp-tool-access-review`.
- Act: submit as an authorized reviewer to `review_controls`.
- Assert: `insufficient_evidence`; verify the returned reasons against the listed checks and confirm the target ID in the audit.

## TC-05: Mixed evidence

- Arrange: load fixture 5 for `mcp-tool-access-review`.
- Act: submit as an authorized reviewer to `review_controls`.
- Assert: `fail`; verify the returned reasons against the listed checks and confirm the target ID in the audit.

## TC-06: Unrecognized check

- Arrange: load fixture 6 for `mcp-tool-access-review`.
- Act: submit as an authorized reviewer to `review_controls`.
- Assert: `invalid`; reject invalid fields without copying the input.

## TC-07: Evidence boundary

- Arrange: The policy owner certifies the project grant but the negative test timed out. Record excluded_read as unknown.
- Act: evaluate fixture 7 with the other checks passing.
- Assert: `insufficient_evidence` names `excluded_read`; do not sign off.
