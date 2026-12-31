# Data protection for exported telemetry: synthetic observations

Only inert JSON labels for review_controls.

## 1. Positive report

```json
{
  "name": "data-protection-engineering",
  "observations": {
    "field_scope": "pass",
    "redaction": "masked_fixture",
    "usefulness": "pass",
    "lifecycle": "pass"
  }
}
```

Expected: `pass`.

## 2. Explicit discrepancy

```json
{
  "name": "data-protection-engineering",
  "observations": {
    "field_scope": "pass",
    "redaction": "unmasked_fixture",
    "usefulness": "pass",
    "lifecycle": "pass"
  }
}
```

Expected: `fail`.

## 3. Evidence gap

```json
{
  "name": "data-protection-engineering",
  "observations": {
    "field_scope": "pass",
    "redaction": "sample_missing",
    "usefulness": "pass",
    "lifecycle": "pass"
  }
}
```

Expected: `insufficient_evidence`.

## 4. Missing decision

```json
{
  "name": "data-protection-engineering",
  "observations": {
    "field_scope": "pass",
    "usefulness": "pass",
    "lifecycle": "pass"
  }
}
```

Expected: `insufficient_evidence`.

## 5. Conflicting evidence

```json
{
  "name": "data-protection-engineering",
  "observations": {
    "field_scope": "unknown",
    "redaction": "unmasked_fixture",
    "usefulness": "pass",
    "lifecycle": "pass"
  }
}
```

Expected: `fail`.

## 6. Wrong field

```json
{
  "name": "data-protection-engineering",
  "observations": {
    "field_scope": "masked_fixture",
    "redaction": "pass",
    "usefulness": "pass",
    "lifecycle": "pass"
  }
}
```

Expected: `invalid`.

## 7. No evidence

```json
{
  "name": "data-protection-engineering",
  "observations": {}
}
```

Expected: `insufficient_evidence`.
