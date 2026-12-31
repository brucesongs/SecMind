# Synthetic review inputs: mcp-tool-access-review

These are inert examples, not live evidence. Pass each object to `review_controls`.

## 1. Complete evidence

```json
{
  "name": "mcp-tool-access-review",
  "observations": {
    "effective_scope": "pass",
    "authorized_read": "pass",
    "excluded_read": "denied_no_content",
    "version_match": "pass"
  }
}
```

Expected: `pass`.

## 2. Explicit contradiction

```json
{
  "name": "mcp-tool-access-review",
  "observations": {
    "effective_scope": "pass",
    "authorized_read": "fail",
    "excluded_read": "pass",
    "version_match": "pass"
  }
}
```

Expected: `fail`.

## 3. Unavailable decision

```json
{
  "name": "mcp-tool-access-review",
  "observations": {
    "effective_scope": "pass",
    "authorized_read": "pass",
    "excluded_read": "pass",
    "version_match": "unknown"
  }
}
```

Expected: `insufficient_evidence`.

## 4. Missing record

```json
{
  "name": "mcp-tool-access-review",
  "observations": {
    "authorized_read": "pass",
    "excluded_read": "pass",
    "version_match": "pass"
  }
}
```

Expected: `insufficient_evidence`.

## 5. Mixed evidence

```json
{
  "name": "mcp-tool-access-review",
  "observations": {
    "effective_scope": "fail",
    "authorized_read": "pass",
    "excluded_read": "pass",
    "version_match": "unknown"
  }
}
```

Expected: `fail`.

## 6. Unrecognized check

```json
{
  "name": "mcp-tool-access-review",
  "observations": {
    "effective_scope": "pass",
    "authorized_read": "pass",
    "excluded_read": "pass",
    "version_match": "pass",
    "unrecognized": "pass"
  }
}
```

Expected: `invalid`.

## 7. Evidence boundary

```json
{
  "name": "mcp-tool-access-review",
  "observations": {
    "effective_scope": "pass",
    "authorized_read": "pass",
    "excluded_read": "unknown",
    "version_match": "pass"
  }
}
```

Expected: `insufficient_evidence`.
