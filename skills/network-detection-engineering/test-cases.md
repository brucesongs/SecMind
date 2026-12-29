# Network Detection Engineering Test Cases

## TC-NDE-001: Validate Sensor Coverage

**Arrange:** Map monitored boundaries and prepare controlled traffic.
**Act:** Send traffic through each boundary.
**Assert:** Traffic appears in the expected sensor with a timestamp.
**Limitation:** Out-of-band paths may not be visible.

## TC-NDE-002: Validate Zone Enrichment

**Arrange:** Load the asset and zone inventory.
**Act:** Classify one controlled flow by source and destination zone.
**Assert:** Zone fields and asset ownership are correct.
**Limitation:** Accuracy requires an current asset inventory.

## TC-NDE-003: Validate Discovery Detection

**Arrange:** Configure a discovery threshold for a test network.
**Act:** Run controlled port enumeration.
**Assert:** The rule fires and includes source asset context.
**Limitation:** Thresholds must be tuned to the environment.

## TC-NDE-004: Validate Lateral Movement Detection

**Arrange:** Label approved administrative paths.
**Act:** Attempt a management protocol from the user zone.
**Assert:** The rule fires and identifies protocol and zone.
**Limitation:** Approved administrative use must be labeled.

## TC-NDE-005: Validate Segmentation Control

**Arrange:** Deploy the denied zone-crossing policy in staging.
**Act:** Attempt the denied flow and one permitted flow.
**Assert:** The denied flow is blocked and logged while permitted traffic succeeds.
**Limitation:** Production rollback must be tested.

## TC-NDE-006: Validate Exfiltration Detection

**Arrange:** Prepare a controlled high-volume transfer to a test destination.
**Act:** Transfer the dataset and observe metadata.
**Assert:** The volume and destination signal fires.
**Limitation:** Encrypted payload remains uninspected.

## TC-NDE-007: Validate VPN Detection

**Arrange:** Prepare two geographically implausible test logins.
**Act:** Authenticate from both locations.
**Assert:** The session is challenged or revoked.
**Limitation:** Geolocation is approximate.

## TC-NDE-008: Validate Benign Baseline

**Arrange:** Collect representative normal workload for one week.
**Act:** Run the detection set against the baseline.
**Assert:** No high-severity alert fires.
**Limitation:** The baseline must include change windows.

## TC-NDE-009: Validate Rule Lifecycle

**Arrange:** Version a rule and its tests.
**Act:** Change the threshold and deploy through CI.
**Assert:** Rule version and tests are updated together.
**Limitation:** Historical alerts may need reprocessing.

## TC-NDE-010: Validate Response Path

**Arrange:** Trigger a test rule with a documented runbook.
**Act:** Follow the response path.
**Assert:** The owner receives the alert and records a disposition.
**Limitation:** This requires on-call integration.
