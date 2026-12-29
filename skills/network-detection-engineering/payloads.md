# Network Detection Engineering Payloads

## 1. Zone Flow Record

```text
source_zone | destination_zone | protocol | port | business_owner | baseline | allowed
user | server | tcp | 443 | app-team | 1000 flows/hour | true
user | management | tcp | 3389 | endpoint-team | 0 flows/hour | false
```

## 2. Discovery Detection

```text
group by source_asset, destination_subnet, 5m
condition: distinct_destination_ports >= 50 or distinct_destination_assets >= 100
disposition: investigate; compare with asset owner and change record
```

## 3. Lateral Movement Detection

```text
condition: source_zone == "user" and destination_zone == "management" and protocol in ["rdp", "ssh", "winrm"]
disposition: verify approved administration and identity
```

## 4. Exfiltration Metadata Signal

```text
group by source_asset, destination_host, 24h
condition: bytes_out > baseline_p99 * 10 and destination_reputation in ["new", "uncommon"]
disposition: correlate with process, user, and cloud audit logs
```

## 5. VPN Anomaly Signal

```text
group by user, 24h
condition: login_country_count >= 3 or device_posture == "noncompliant"
disposition: challenge or revoke session after review
```

## 6. Detection Test Record

```text
rule_id | sensor | attack_reference | positive_sample | negative_sample | threshold | owner | precision
```

## 7. Rule Deployment Record

```text
Rule ID:       <rule-id>
Sensor:        <sensor-id>
Zone model:    <version>
Attack sample: <sample id>
Benign sample: <sample id>
Owner:         <owner>
Review date:   <date>
```

## 8. Sensor Health Checklist

```text
[ ] Sensor clock is synchronized
[ ] Zone mapping is current
[ ] Asset inventory is current
[ ] Rule version is recorded
[ ] Response owner is assigned
```
