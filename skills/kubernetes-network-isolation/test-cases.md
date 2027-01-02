# Network isolation acceptance

## TC-01: Paired decisions

- Arrange: select synthetic fixture 1.
- Act: call `review_controls` for `kubernetes-network-isolation`.
- Assert: `pass`; verify target and redaction in audit.

## TC-02: Unexpected delivery

- Arrange: select synthetic fixture 2.
- Act: call `review_controls` for `kubernetes-network-isolation`.
- Assert: `fail`; verify target and redaction in audit.

## TC-03: Timeout without attribution

- Arrange: select synthetic fixture 3.
- Act: call `review_controls` for `kubernetes-network-isolation`.
- Assert: `insufficient_evidence`; verify target and redaction in audit.

## TC-04: Only a policy declaration

- Arrange: select synthetic fixture 4.
- Act: call `review_controls` for `kubernetes-network-isolation`.
- Assert: `insufficient_evidence`; verify target and redaction in audit.

## TC-05: Evidence from different revisions

- Arrange: select synthetic fixture 5.
- Act: call `review_controls` for `kubernetes-network-isolation`.
- Assert: `insufficient_evidence`; verify target and redaction in audit.

## TC-06: Failure and unresolved ingress

- Arrange: select synthetic fixture 6.
- Act: call `review_controls` for `kubernetes-network-isolation`.
- Assert: `fail`; verify target and redaction in audit.

## TC-07: Signal applied to wrong direction

- Arrange: select synthetic fixture 7.
- Act: call `review_controls` for `kubernetes-network-isolation`.
- Assert: `invalid`; verify target and redaction in audit.
