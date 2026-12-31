# Kubernetes namespace admission review: synthetic observations

Only inert JSON labels for review_controls.

## 1. Positive report

```json
{
  "name": "kubernetes-hardening",
  "observations": {
    "policy_scope": "pass",
    "enforcement": "pod_rejected",
    "valid_workload": "pass",
    "exceptions": "pass"
  }
}
```

Expected: `pass`.

## 2. Explicit discrepancy

```json
{
  "name": "kubernetes-hardening",
  "observations": {
    "policy_scope": "pass",
    "enforcement": "warning_only",
    "valid_workload": "pass",
    "exceptions": "pass"
  }
}
```

Expected: `fail`.

## 3. Evidence gap

```json
{
  "name": "kubernetes-hardening",
  "observations": {
    "policy_scope": "pass",
    "enforcement": "missing_pod_decision",
    "valid_workload": "pass",
    "exceptions": "pass"
  }
}
```

Expected: `insufficient_evidence`.

## 4. Missing decision

```json
{
  "name": "kubernetes-hardening",
  "observations": {
    "policy_scope": "pass",
    "valid_workload": "pass",
    "exceptions": "pass"
  }
}
```

Expected: `insufficient_evidence`.

## 5. Conflicting evidence

```json
{
  "name": "kubernetes-hardening",
  "observations": {
    "policy_scope": "unknown",
    "enforcement": "warning_only",
    "valid_workload": "pass",
    "exceptions": "pass"
  }
}
```

Expected: `fail`.

## 6. Wrong field

```json
{
  "name": "kubernetes-hardening",
  "observations": {
    "policy_scope": "pod_rejected",
    "enforcement": "pass",
    "valid_workload": "pass",
    "exceptions": "pass"
  }
}
```

Expected: `invalid`.

## 7. No evidence

```json
{
  "name": "kubernetes-hardening",
  "observations": {}
}
```

Expected: `insufficient_evidence`.
