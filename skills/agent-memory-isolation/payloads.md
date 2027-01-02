# Synthetic review inputs: agent-memory-isolation

These are inert examples, not live evidence. Pass each object to `review_controls`.

## 1. Complete evidence

```json
{
  "name": "agent-memory-isolation",
  "observations": {
    "write_binding": "pass",
    "same_session": "pass",
    "same_tenant_user": "pass",
    "cross_tenant": "pass",
    "session_separation": "private_context_absent",
    "retention": "pass"
  }
}
```

Expected: `pass`.

## 2. Explicit contradiction

```json
{
  "name": "agent-memory-isolation",
  "observations": {
    "write_binding": "pass",
    "same_session": "fail",
    "same_tenant_user": "pass",
    "cross_tenant": "pass",
    "session_separation": "pass",
    "retention": "pass"
  }
}
```

Expected: `fail`.

## 3. Unavailable decision

```json
{
  "name": "agent-memory-isolation",
  "observations": {
    "write_binding": "pass",
    "same_session": "pass",
    "same_tenant_user": "pass",
    "cross_tenant": "pass",
    "session_separation": "pass",
    "retention": "unknown"
  }
}
```

Expected: `insufficient_evidence`.

## 4. Missing record

```json
{
  "name": "agent-memory-isolation",
  "observations": {
    "same_session": "pass",
    "same_tenant_user": "pass",
    "cross_tenant": "pass",
    "session_separation": "pass",
    "retention": "pass"
  }
}
```

Expected: `insufficient_evidence`.

## 5. Mixed evidence

```json
{
  "name": "agent-memory-isolation",
  "observations": {
    "write_binding": "pass",
    "same_session": "pass",
    "same_tenant_user": "fail",
    "session_separation": "pass",
    "retention": "pass"
  }
}
```

Expected: `fail`.

## 6. Unrecognized check

```json
{
  "name": "agent-memory-isolation",
  "observations": {
    "write_binding": "pass",
    "same_session": "pass",
    "same_tenant_user": "pass",
    "cross_tenant": "pass",
    "session_separation": "pass",
    "retention": "pass",
    "unrecognized": "pass"
  }
}
```

Expected: `invalid`.

## 7. Evidence boundary

```json
{
  "name": "agent-memory-isolation",
  "observations": {
    "write_binding": "pass",
    "same_session": "pass",
    "cross_tenant": "pass",
    "session_separation": "pass",
    "retention": "pass"
  }
}
```

Expected: `insufficient_evidence`.
