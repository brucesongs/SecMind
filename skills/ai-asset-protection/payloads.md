# AI inference quota protection: synthetic observations

Only inert JSON labels for review_controls.

## 1. Positive report

```json
{
  "name": "ai-asset-protection",
  "observations": {
    "asset_owner": "pass",
    "quota_scope": "pass",
    "enforced_limit": "cap_applied",
    "normal_use": "pass"
  }
}
```

Expected: `pass`.

## 2. Explicit discrepancy

```json
{
  "name": "ai-asset-protection",
  "observations": {
    "asset_owner": "pass",
    "quota_scope": "pass",
    "enforced_limit": "alert_only",
    "normal_use": "pass"
  }
}
```

Expected: `fail`.

## 3. Evidence gap

```json
{
  "name": "ai-asset-protection",
  "observations": {
    "asset_owner": "pass",
    "quota_scope": "pass",
    "enforced_limit": "decision_unavailable",
    "normal_use": "pass"
  }
}
```

Expected: `insufficient_evidence`.

## 4. Missing decision

```json
{
  "name": "ai-asset-protection",
  "observations": {
    "asset_owner": "pass",
    "quota_scope": "pass",
    "normal_use": "pass"
  }
}
```

Expected: `insufficient_evidence`.

## 5. Conflicting evidence

```json
{
  "name": "ai-asset-protection",
  "observations": {
    "asset_owner": "unknown",
    "quota_scope": "pass",
    "enforced_limit": "alert_only",
    "normal_use": "pass"
  }
}
```

Expected: `fail`.

## 6. Wrong field

```json
{
  "name": "ai-asset-protection",
  "observations": {
    "asset_owner": "cap_applied",
    "quota_scope": "pass",
    "enforced_limit": "pass",
    "normal_use": "pass"
  }
}
```

Expected: `invalid`.

## 7. No evidence

```json
{
  "name": "ai-asset-protection",
  "observations": {}
}
```

Expected: `insufficient_evidence`.
