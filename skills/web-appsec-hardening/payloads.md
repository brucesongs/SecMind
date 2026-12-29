# Web Application Hardening Payloads

These payloads are defensive control templates. They are not exploit strings.

## 1. Control Matrix Row

```text
Finding ID | Attack technique | Component | Control | Validation | Residual risk
WEB-001 | SQL injection | /search | parameterized query + query allow-list | regression test blocks quote-based payload | does not cover stored procedures outside /search
```

## 2. Content Security Policy Baseline

```http
Content-Security-Policy: default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'
```

## 3. Session Cookie Baseline

```http
Set-Cookie: session=<random>; Secure; HttpOnly; SameSite=Lax; Path=/
```

## 4. Outbound Request Allow-List

```text
Allow destination: https://updates.internal/
Deny destination: 127.0.0.0/8, 169.254.169.254, 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16
```

## 5. Positive and Negative Test Pair

```text
Positive: request the known malicious pattern before and after hardening.
Negative: request the equivalent legitimate value before and after hardening.
Expected: malicious pattern is blocked after hardening; legitimate value remains successful.
```

## 6. Rollback Record

```text
Previous config hash: <sha256>
Current config hash:  <sha256>
Rollback command:     <documented deployment rollback>
Validation command:   <automated regression command>
```

## 7. Deployment Evidence Record

```text
Change ID:       <change-id>
Control owner:   <owner>
Config hash:     <sha256>
Positive test:   <test command and result>
Negative test:   <test command and result>
Rollback:        <documented command>
Residual risk:   <explicit limitation>
```

## 8. Review Checklist

```text
[ ] Attack technique is paired
[ ] Root cause is identified
[ ] Control is measurable
[ ] Positive and negative tests exist
[ ] Rollback is tested
[ ] Residual limitation is recorded
```
