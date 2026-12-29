# Sensor and Zone Model

| Zone | Primary risk | Required telemetry | Preferred control |
|---|---|---|---|
| Perimeter | Initial access | Gateway, firewall, proxy flows | Default deny and reputation filtering |
| User | Foothold and discovery | Endpoint, authentication, east-west flow | Workstation-to-management deny |
| Server | Lateral movement | Service flow, process, identity | Microsegmentation |
| Management | Privileged access | Admin protocol, jump host, session logs | Dedicated jump host and MFA |
| Cloud | Identity and egress abuse | Cloud flow, API audit, storage logs | Identity-bound egress policy |
| VPN | Remote access | Authentication, posture, geography | Device posture and session revocation |
