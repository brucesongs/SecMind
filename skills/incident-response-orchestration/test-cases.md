# Incident response handoff review: regression criteria

## TC-01: Positive report

- Arrange: use numbered fixture 1 from payloads.md.
- Act: submit to `review_controls` with the exact skill grant.
- Assert: `pass`; verify attribution to `skill:incident-response-orchestration` without raw observations.

## TC-02: Explicit discrepancy

- Arrange: use numbered fixture 2 from payloads.md.
- Act: submit to `review_controls` with the exact skill grant.
- Assert: `fail`; verify attribution to `skill:incident-response-orchestration` without raw observations.

## TC-03: Evidence gap

- Arrange: use numbered fixture 3 from payloads.md.
- Act: submit to `review_controls` with the exact skill grant.
- Assert: `insufficient_evidence`; verify attribution to `skill:incident-response-orchestration` without raw observations.

## TC-04: Missing decision

- Arrange: use numbered fixture 4 from payloads.md.
- Act: submit to `review_controls` with the exact skill grant.
- Assert: `insufficient_evidence`; verify attribution to `skill:incident-response-orchestration` without raw observations.

## TC-05: Conflicting evidence

- Arrange: use numbered fixture 5 from payloads.md.
- Act: submit to `review_controls` with the exact skill grant.
- Assert: `fail`; verify attribution to `skill:incident-response-orchestration` without raw observations.

## TC-06: Wrong field

- Arrange: use numbered fixture 6 from payloads.md.
- Act: submit to `review_controls` with the exact skill grant.
- Assert: `invalid`; verify attribution to `skill:incident-response-orchestration` without raw observations.

## TC-07: No evidence

- Arrange: use numbered fixture 7 from payloads.md.
- Act: submit to `review_controls` with the exact skill grant.
- Assert: `insufficient_evidence`; verify attribution to `skill:incident-response-orchestration` without raw observations.
