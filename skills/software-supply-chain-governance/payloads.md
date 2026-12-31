# Synthetic review inputs: software-supply-chain-governance

These are inert examples, not live evidence. Pass each object to `review_controls`.

## 1. Complete evidence

```json
{
  "name": "software-supply-chain-governance",
  "observations": {
    "inventory": "pass",
    "subject_match": "verified_digest_match",
    "trusted_builder": "pass",
    "build_inputs": "pass",
    "release_gate": "pass"
  }
}
```

Expected: `pass`.

## 2. Explicit contradiction

```json
{
  "name": "software-supply-chain-governance",
  "observations": {
    "inventory": "pass",
    "subject_match": "fail",
    "trusted_builder": "pass",
    "build_inputs": "pass",
    "release_gate": "pass"
  }
}
```

Expected: `fail`.

## 3. Unavailable decision

```json
{
  "name": "software-supply-chain-governance",
  "observations": {
    "inventory": "pass",
    "subject_match": "pass",
    "trusted_builder": "pass",
    "build_inputs": "pass",
    "release_gate": "unknown"
  }
}
```

Expected: `insufficient_evidence`.

## 4. Missing record

```json
{
  "name": "software-supply-chain-governance",
  "observations": {
    "subject_match": "pass",
    "trusted_builder": "pass",
    "build_inputs": "pass",
    "release_gate": "pass"
  }
}
```

Expected: `insufficient_evidence`.

## 5. Mixed evidence

```json
{
  "name": "software-supply-chain-governance",
  "observations": {
    "inventory": "fail",
    "subject_match": "pass",
    "trusted_builder": "pass",
    "build_inputs": "pass",
    "release_gate": "unknown"
  }
}
```

Expected: `fail`.

## 6. Unrecognized check

```json
{
  "name": "software-supply-chain-governance",
  "observations": {
    "inventory": "pass",
    "subject_match": "pass",
    "trusted_builder": "pass",
    "build_inputs": "pass",
    "release_gate": "pass",
    "unrecognized": "pass"
  }
}
```

Expected: `invalid`.

## 7. Evidence boundary

```json
{
  "name": "software-supply-chain-governance",
  "observations": {
    "inventory": "pass",
    "subject_match": "pass",
    "trusted_builder": "unknown",
    "build_inputs": "pass",
    "release_gate": "pass"
  }
}
```

Expected: `insufficient_evidence`.
