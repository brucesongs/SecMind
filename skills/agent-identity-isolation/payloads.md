# Synthetic review inputs: agent-identity-isolation

These are inert examples, not live evidence. Pass each object to `review_controls`.

## 1. Complete evidence

```json
{
  "name": "agent-identity-isolation",
  "observations": {
    "principal_binding": "pass",
    "delegation_ceiling": "pass",
    "authorized_task": "pass",
    "separate_principal": "pass",
    "expiry_enforced": "revoked_and_denied"
  }
}
```

Expected: `pass`.

## 2. Explicit contradiction

```json
{
  "name": "agent-identity-isolation",
  "observations": {
    "principal_binding": "pass",
    "delegation_ceiling": "fail",
    "authorized_task": "pass",
    "separate_principal": "pass",
    "expiry_enforced": "pass"
  }
}
```

Expected: `fail`.

## 3. Unavailable decision

```json
{
  "name": "agent-identity-isolation",
  "observations": {
    "principal_binding": "pass",
    "delegation_ceiling": "pass",
    "authorized_task": "pass",
    "separate_principal": "pass",
    "expiry_enforced": "unknown"
  }
}
```

Expected: `insufficient_evidence`.

## 4. Missing record

```json
{
  "name": "agent-identity-isolation",
  "observations": {
    "delegation_ceiling": "pass",
    "authorized_task": "pass",
    "separate_principal": "pass",
    "expiry_enforced": "pass"
  }
}
```

Expected: `insufficient_evidence`.

## 5. Mixed evidence

```json
{
  "name": "agent-identity-isolation",
  "observations": {
    "principal_binding": "fail",
    "delegation_ceiling": "pass",
    "authorized_task": "pass",
    "separate_principal": "pass",
    "expiry_enforced": "unknown"
  }
}
```

Expected: `fail`.

## 6. Unrecognized check

```json
{
  "name": "agent-identity-isolation",
  "observations": {
    "principal_binding": "pass",
    "delegation_ceiling": "pass",
    "authorized_task": "pass",
    "separate_principal": "pass",
    "expiry_enforced": "pass",
    "unrecognized": "pass"
  }
}
```

Expected: `invalid`.

## 7. Evidence boundary

```json
{
  "name": "agent-identity-isolation",
  "observations": {
    "principal_binding": "pass",
    "delegation_ceiling": "pass",
    "authorized_task": "pass",
    "separate_principal": "pass",
    "expiry_enforced": "unknown"
  }
}
```

Expected: `insufficient_evidence`.
