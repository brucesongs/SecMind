# Synthetic observations only

## 1. Paired decisions

```json
{
  "name": "kubernetes-network-isolation",
  "observations": {
    "scope_match": "pass",
    "provider_support": "pass",
    "source_egress": "pass",
    "destination_ingress": "pass",
    "allowed_flow": "pass",
    "excluded_flow": "policy_denial"
  }
}
```

Expected: `pass`.

## 2. Unexpected delivery

```json
{
  "name": "kubernetes-network-isolation",
  "observations": {
    "scope_match": "pass",
    "provider_support": "pass",
    "source_egress": "pass",
    "destination_ingress": "pass",
    "allowed_flow": "pass",
    "excluded_flow": "unexpected_delivery"
  }
}
```

Expected: `fail`.

## 3. Timeout without attribution

```json
{
  "name": "kubernetes-network-isolation",
  "observations": {
    "scope_match": "pass",
    "provider_support": "pass",
    "source_egress": "pass",
    "destination_ingress": "pass",
    "allowed_flow": "pass",
    "excluded_flow": "timeout_only"
  }
}
```

Expected: `insufficient_evidence`.

## 4. Only a policy declaration

```json
{
  "name": "kubernetes-network-isolation",
  "observations": {
    "scope_match": "pass",
    "provider_support": "unknown",
    "source_egress": "pass",
    "destination_ingress": "pass",
    "allowed_flow": "pass",
    "excluded_flow": "manifest_only"
  }
}
```

Expected: `insufficient_evidence`.

## 5. Evidence from different revisions

```json
{
  "name": "kubernetes-network-isolation",
  "observations": {
    "scope_match": "unknown",
    "provider_support": "pass",
    "source_egress": "pass",
    "destination_ingress": "pass",
    "allowed_flow": "pass",
    "excluded_flow": "policy_denial"
  }
}
```

Expected: `insufficient_evidence`.

## 6. Failure and unresolved ingress

```json
{
  "name": "kubernetes-network-isolation",
  "observations": {
    "scope_match": "pass",
    "provider_support": "pass",
    "source_egress": "fail",
    "destination_ingress": "unknown",
    "allowed_flow": "pass",
    "excluded_flow": "policy_denial"
  }
}
```

Expected: `fail`.

## 7. Signal applied to wrong direction

```json
{
  "name": "kubernetes-network-isolation",
  "observations": {
    "scope_match": "pass",
    "provider_support": "pass",
    "source_egress": "policy_denial",
    "destination_ingress": "pass",
    "allowed_flow": "pass",
    "excluded_flow": "policy_denial"
  }
}
```

Expected: `invalid`.
