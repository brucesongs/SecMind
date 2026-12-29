# API Abuse Detection Payloads

## 1. Required Log Fields

```text
timestamp | correlation_id | caller_id | tenant_id | route | method | status
token_id | auth_decision | authz_decision | rate_limit_decision | latency_ms
request_size | response_size | error_code
```

## 2. Credential Stuffing Signal

```text
group by caller_id, source_network, target_account, 5m
condition: failed_auth >= 10 and distinct_target_account >= 5
disposition: investigate, do not auto-block shared infrastructure sources without review
```

## 3. Token Replay Signal

```text
group by token_id, 5m
condition: distinct_network_context >= 3 or impossible_travel == true
disposition: revoke token and investigate token issuance
```

## 4. Object Authorization Abuse Signal

```text
group by caller_id, tenant_id, object_prefix, 5m
condition: denied_or_not_found >= 50 and object_id_sequence == increasing
disposition: validate against authorization test cases and client behavior
```

## 5. GraphQL Complexity Signal

```text
group by caller_id, query_hash, 5m
condition: query_depth > policy_depth or resolver_count > policy_resolver_count
disposition: reject query and record schema hash
```

## 6. Detection Test Record

```text
rule_id | attack_reference | positive_sample | negative_sample | threshold | owner | status
```

## 7. Rule Deployment Record

```text
Rule ID:         <rule-id>
Rule version:    <semver>
Owner:           <owner>
Positive sample: <sample id>
Negative sample: <sample id>
Deployment:      <monitor | alert | block>
Review cadence:  <interval>
```

## 8. Response Checklist

```text
[ ] Caller identity is confirmed
[ ] Tenant context is confirmed
[ ] False-positive review is completed
[ ] Token or session action is recorded
[ ] Downstream impact is correlated
```
