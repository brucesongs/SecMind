# Cloud Posture Hardening Payloads

These payloads are defensive control and evidence templates. They are not exploit code.

## 1. Posture Control Matrix Row

```text
Finding ID | Attack class | Cloud resource | Control | Enforcement point | Paired tests | Residual risk
CLOUD-001 | identity over-privilege | production-deployer role | action-scoped role with JIT elevation | cloud IAM policy | denied wildcard action; allowed deploy action | cross-account administrator remains out of scope
```

## 2. Least-Privilege IAM Template

```json
{
  "effect": "allow",
  "actions": [
    "service:DeployApplication",
    "service:GetDeploymentStatus"
  ],
  "resources": [
    "arn:service:region:account:application/payment"
  ],
  "condition": {
    "requester_role": "deployment-approver",
    "environment": "production",
    "time_window": "just_in_time"
  }
}
```

## 3. Storage Public-Access Guardrail

```text
Required settings:
public_access_blocked: true
encryption_enabled: true
owner: resource-owner@tenant
replication_destination: approved-account
snapshot_sharing: private
validation:
  anonymous_read: denied
  authorized_read: successful
```

## 4. Metadata Service Enforcement Record

```text
Control: require metadata token with limited hop count and session duration
Positive test: unauthenticated metadata request is denied
Negative test: application-required metadata request remains successful
Rollback: restore prior instance metadata configuration from versioned launch template
Residual risk: legacy workload cannot enforce the required metadata client
```

## 5. Kubernetes Namespace Guardrail

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: payment
  labels:
    secmind.cloud/workload: payment
    secmind.cloud/trust-boundary: internal
spec:
  finalizers:
    - kubernetes
```

## 6. Kubernetes Network Policy Baseline

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: payment-default-deny
  namespace: payment
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
  ingress: []
  egress: []
```

## 7. Paired Validation Record

```text
Control ID: NET-002
Scope: payment workload subnet
Positive: public management-port connection is denied
Negative: required application API connection remains successful
Evidence: request timestamp, source, destination, result, and rule version
Rollback: prior security-group revision and deployment job identifier
```

## 8. Drift Evidence Record

```text
Resource: cloud resource identifier
Expected hash: configuration artifact sha256
Observed hash: live configuration sha256
Change actor: authenticated identity
Change source: console, API, pipeline, or infrastructure-as-code
Result: match or drift
Owner: accountable responder
Residual risk: accepted exception, missing owner, or unresolved drift
```

## 9. Exception Record

```text
Exception ID: cloud-exception-001
Control: storage public-access guardrail
Scope: named resource only
Business owner: identity with approval authority
Justification: partner transfer process
Expiry: explicit date
Compensating control: signed URL with short lifetime and access alert
Validation: anonymous access still denied; approved transfer succeeds
```

## 10. Review Checklist

```text
[ ] Cloud boundary is explicit
[ ] Every selected finding has an owner
[ ] Control is enforceable, not advisory only
[ ] Positive and negative tests are defined
[ ] Enforcement artifact is versioned
[ ] Rollback is tested
[ ] Drift signal is mapped to an owner
[ ] Residual limitation is recorded
```
