# Incident response handoff review: synthetic observations

Only inert JSON labels for review_controls.

## 1. Positive report

```json
{
  "name": "incident-response-orchestration",
  "observations": {
    "scope": "pass",
    "response": "pass",
    "recovery": "baseline_verified",
    "follow_up": "pass"
  }
}
```

Expected: `pass`.

## 2. Explicit discrepancy

```json
{
  "name": "incident-response-orchestration",
  "observations": {
    "scope": "pass",
    "response": "pass",
    "recovery": "health_regressed",
    "follow_up": "pass"
  }
}
```

Expected: `fail`.

## 3. Evidence gap

```json
{
  "name": "incident-response-orchestration",
  "observations": {
    "scope": "pass",
    "response": "pass",
    "recovery": "ticket_only",
    "follow_up": "pass"
  }
}
```

Expected: `insufficient_evidence`.

## 4. Missing decision

```json
{
  "name": "incident-response-orchestration",
  "observations": {
    "scope": "pass",
    "response": "pass",
    "follow_up": "pass"
  }
}
```

Expected: `insufficient_evidence`.

## 5. Conflicting evidence

```json
{
  "name": "incident-response-orchestration",
  "observations": {
    "scope": "unknown",
    "response": "pass",
    "recovery": "health_regressed",
    "follow_up": "pass"
  }
}
```

Expected: `fail`.

## 6. Wrong field

```json
{
  "name": "incident-response-orchestration",
  "observations": {
    "scope": "baseline_verified",
    "response": "pass",
    "recovery": "pass",
    "follow_up": "pass"
  }
}
```

Expected: `invalid`.

## 7. No evidence

```json
{
  "name": "incident-response-orchestration",
  "observations": {}
}
```

Expected: `insufficient_evidence`.
