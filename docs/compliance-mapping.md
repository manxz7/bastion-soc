# BastionSOC — Security Control Mapping

> Mapping the technical controls implemented in this homelab to two widely used
> frameworks — the **NIST Cybersecurity Framework (CSF) 2.0** and **ISO/IEC
> 27001:2022 (Annex A)**. The goal is to express hands-on security engineering in
> the governance language a SOC / GRC team uses.
>
> **Scope & honesty note:** this is a *learning and portfolio* exercise that maps
> controls actually built in the lab to framework language. It is **not** a
> certified ISMS audit — there is no formal risk assessment, Statement of
> Applicability, or management system behind it.

---

## Control summary

| # | Control implemented in BastionSOC | What it does | NIST CSF 2.0 | ISO/IEC 27001:2022 |
|---|---|---|---|---|
| 1 | **ModSecurity WAF + OWASP CRS** | Inspects and blocks malicious web requests inline (anomaly scoring) | **PROTECT** — PR.PS (Platform Security) | **A.8.26** Application security requirements · **A.8.23** Web filtering · **A.8.20** Networks security |
| 2 | **WAF JSON audit logging** | Generates a structured record of every blocked/suspicious request | **PROTECT / DETECT** — PR.PS (log records generated) | **A.8.15** Logging |
| 3 | **Wazuh SIEM (agent → manager → dashboard)** | Centralised log collection, correlation, and real-time alerting | **DETECT** — DE.CM (Continuous Monitoring) | **A.8.16** Monitoring activities · **A.8.15** Logging |
| 4 | **Custom detection rules + MITRE ATT&CK mapping** | Classifies blocked attacks into severity-rated, technique-tagged alerts | **DETECT** — DE.AE (Adverse Event Analysis) | **A.8.16** Monitoring activities · **A.5.7** Threat intelligence |
| 5 | **Alert severity levels (triage)** | Ranks events (CRITICAL/HIGH/MEDIUM) so analysts prioritise | **RESPOND** — RS.AN (Incident Analysis) | **A.5.25** Assessment and decision on information security events |
| 6 | **Fail2Ban active response** | Automatically bans repeat offenders at the firewall | **RESPOND** — RS.MI (Incident Mitigation) | **A.5.26** Response to information security incidents |
| 7 | **Network placement / segmentation** (WAF front, app not exposed, Docker bridge) | Limits exposure of the vulnerable app to the WAF only | **PROTECT** — PR.IR (Infrastructure Resilience) | **A.8.20** Networks security · **A.8.21** Security of network services |

---

## NIST CSF 2.0 — function view

- **PROTECT (PR):** the WAF blocks web attacks inline and the app is never exposed directly — only through the WAF. Audit logging is enabled so events are recorded.
- **DETECT (DE):** Wazuh continuously monitors the shipped logs; custom rules analyse them and raise alerts enriched with MITRE ATT&CK techniques and severity.
- **RESPOND (RS):** severity-based triage supports analysis, and Fail2Ban provides an automated mitigation (banning the source).

> Not in scope for this lab: GOVERN, IDENTIFY (asset/risk management), and RECOVER — these are organisational/process functions rather than technical controls.

## ISO/IEC 27001:2022 — Annex A controls addressed

| Control | Title | How BastionSOC addresses it |
|---|---|---|
| **A.5.7** | Threat intelligence | CRS signatures + MITRE ATT&CK technique mapping on alerts |
| **A.5.25** | Assessment and decision on information security events | Wazuh alert severity levels drive triage decisions |
| **A.5.26** | Response to information security incidents | Fail2Ban automated banning of offending sources |
| **A.8.15** | Logging | WAF JSON audit log + Wazuh event storage |
| **A.8.16** | Monitoring activities | Wazuh SIEM continuous monitoring, alerting, dashboard |
| **A.8.20** | Networks security | WAF as a controlled ingress; app isolated on a Docker network |
| **A.8.21** | Security of network services | Only the WAF service is published; backend reachable only internally |
| **A.8.23** | Web filtering | ModSecurity + OWASP CRS filtering of malicious HTTP requests |
| **A.8.26** | Application security requirements | Deliberately vulnerable app protected by a WAF (virtual patching) |

---

## How to talk about this in an interview

> "I mapped the controls I built to NIST CSF and ISO 27001:2022 — for example the
> WAF is a Protect control (ISO A.8.23 / A.8.26), Wazuh is Detect (A.8.16
> Monitoring), and Fail2Ban is Respond (A.5.26). It's a homelab mapping, not a
> certified audit, but it forced me to think about security controls in
> governance terms, not just tooling."
