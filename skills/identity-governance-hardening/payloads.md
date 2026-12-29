# Identity Governance Hardening Payloads

## 1. Identity Inventory Fields

```text
identity_id | class | owner | environment | lifecycle_state | MFA | privilege_model
last_authentication | credential_type | certificate_template | delegation_scope
```

## 2. Privileged Elevation Record

```text
requester | approver | role | target_scope | start_time | end_time | result
session_recording_reference | rollback_or_revocation_reference
```

## 3. Dormant Account Policy

```text
condition: last_authentication < now()-90d and lifecycle_state == "active"
action: move to "dormant"
review: owner confirmation
disable: automatic after 30 additional days without use
```

## 4. Dangerous Certificate Template Check

```text
condition: enrollment_permission_is_broad or key_exportable or EKU_is_overbroad
action: restrict enrollment, require manager approval, and record template hash
```

## 5. Service Account Hardening Check

```text
condition: interactive_login_allowed or credential_age > rotation_policy
action: deny interactive login and plan migration to short-lived credential
```

## 6. Access Review Record

```text
identity | resource | current_access | business_justification | owner_decision
review_date | next_review_date | removal_date
```

## 7. Identity Review Record

```text
Review ID:     <review-id>
Identity set:  <class and environment>
Owner:         <owner>
Access changes: <count removed | count retained>
Evidence:      <review artifact>
Next review:   <date>
```

## 8. Lifecycle Checklist

```text
[ ] Owner is assigned
[ ] Lifecycle state is current
[ ] Authentication policy is applied
[ ] Privilege is time-bound
[ ] Revocation is tested
[ ] Audit correlation is verified
```
