<p align="center">
  <img src="docs/cover.png" alt="BastionSOC — web attack detection and response homelab" width="100%">
</p>

<h1 align="center">BastionSOC</h1>

<p align="center">
  <b>Web attack detection &amp; response homelab — WAF · Fail2Ban · Wazuh SIEM</b>
  <br>
  Detect, block and investigate real web attacks against a deliberately vulnerable app, end to end.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Wazuh-4.14-005792?logo=wazuh&logoColor=white" alt="Wazuh">
  <img src="https://img.shields.io/badge/ModSecurity-OWASP_CRS_4-blue" alt="ModSecurity">
  <img src="https://img.shields.io/badge/Fail2Ban-active_response-2E7D32" alt="Fail2Ban">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white" alt="Docker">
  <img src="https://img.shields.io/badge/MITRE_ATT%26CK-mapped-C0392B" alt="MITRE ATT&CK">
  <img src="https://img.shields.io/badge/License-MIT-8E75B2" alt="License">
</p>

---

A hands-on **blue-team / SOC homelab** that puts a vulnerable web app (**OWASP Juice Shop**) behind a
**Web Application Firewall** (ModSecurity + OWASP Core Rule Set), auto-bans repeat attackers with
**Fail2Ban**, and ships every event into **Wazuh** (SIEM) where custom detection rules turn raw logs
into alerts mapped to **MITRE ATT&CK**.

The point isn't to install tools — it's to **launch real attacks** (XSS, SQLi, RCE, path traversal,
scanning) and watch the full *block → detect → respond* pipeline react, then investigate the alerts the
way a SOC analyst would.

> Companion to **[SpoofSentry](https://github.com/manxz7/spoofsentry)** (network IDS). SpoofSentry
> watches the *network*; BastionSOC watches the *web app* and the *host*.

## Architecture

```
            Attacker (curl / sqlmap / nikto)
                        │  HTTP
                        ▼
   ┌───────────────────────────────────────────────┐
   │  WAF  —  Nginx + ModSecurity + OWASP CRS        │  :80
   │  • inspects every request (anomaly scoring)     │
   │  • blocks XSS / SQLi / RCE / traversal / scans  │  → 403
   │  • writes a JSON audit log                      │
   └───────────────┬─────────────────┬───────────────┘
        clean traffic │               │ audit log
                      ▼               ▼
         ┌──────────────────┐   ┌───────────────┐   ┌──────────────────────┐
         │ OWASP Juice Shop │   │   Fail2Ban    │   │  Wazuh agent → manager│
         │   (:3000)        │   │  bans repeat  │   │  custom rules + MITRE │
         └──────────────────┘   │  offenders    │   │  → dashboard + alerts │
                                 └───────────────┘   └──────────────────────┘
```

## Detection results (validated live)

Every attack was launched at the WAF, blocked (HTTP 403), shipped to Wazuh by the agent, and raised a
custom alert with a MITRE ATT&CK mapping — visible in the Threat Hunting dashboard.

| Attack | WAF (CRS) | Wazuh rule | Level | MITRE ATT&CK |
|---|---|---|---|---|
| **XSS** | 403 blocked | `100111` WAF blocked XSS attack | 12 | T1059.007 |
| **SQL injection** | 403 blocked | `100112` WAF blocked SQL injection | 12 | T1190 |
| **Remote code execution** | 403 blocked | `100113` WAF blocked RCE attempt | 13 | T1190 |
| **Path traversal** | 403 blocked | `100110`/`100114` WAF blocked request | 8–10 | T1190 |
| **Vulnerability scanner** | 403 blocked | `100115` WAF detected a scanner | 10 | T1595 |

<p align="center">
  <img src="docs/wazuh-alerts.png" alt="Wazuh Threat Hunting showing custom WAF alerts with MITRE mapping" width="100%">
</p>
<p align="center"><i>Custom rules firing in Wazuh — each blocked attack becomes a classified, MITRE-mapped alert.</i></p>

<p align="center">
  <img src="docs/wazuh-dashboard.png" alt="Wazuh Threat Hunting dashboard with MITRE ATT&CK breakdown" width="100%">
</p>
<p align="center"><i>Threat Hunting dashboard — alert levels and the MITRE ATT&CK breakdown of the attacks.</i></p>

### Active response — Fail2Ban

Fail2Ban tails the same WAF audit log and bans repeat offenders at the firewall (iptables):

<p align="center">
  <img src="docs/fail2ban-ban.png" alt="Fail2Ban jail status showing a banned IP" width="70%">
</p>
<p align="center"><i>The <code>modsec-crs</code> jail active and enforcing a ban via iptables.</i></p>

## The three layers (and why)

| Layer | Tool | Role | Blue-team skill |
|---|---|---|---|
| **1. Prevention** | ModSecurity + OWASP CRS | Blocks malicious requests inline (anomaly scoring) | WAF tuning, virtual patching |
| **2. Response** | Fail2Ban | Auto-bans repeat offenders (lightweight SOAR) | Active response |
| **3. Detection / visibility** | Wazuh SIEM | Centralises logs → alerts → dashboard → MITRE | Log analysis, **detection engineering** |

The interesting work is layer 3: Wazuh's built-in JSON decoder parses the ModSecurity audit log, and
**[custom rules](wazuh/custom-rules/local_rules.xml)** I wrote classify each block by its OWASP CRS tag
(`attack-xss`, `attack-sqli`, `attack-rce`, `scanner`) into a severity-rated, MITRE-mapped alert. Built
and verified with `wazuh-logtest`. See **[docs/architecture.md](docs/architecture.md)**.

## Framework alignment (NIST CSF · ISO 27001)

The lab's controls map cleanly to industry frameworks — **Protect** (WAF), **Detect**
(Wazuh SIEM), **Respond** (Fail2Ban):

| Control | NIST CSF 2.0 | ISO/IEC 27001:2022 |
|---|---|---|
| ModSecurity WAF + OWASP CRS | PROTECT | A.8.23 Web filtering · A.8.26 App security |
| Wazuh SIEM + custom rules | DETECT | A.8.16 Monitoring · A.8.15 Logging |
| Fail2Ban active response | RESPOND | A.5.26 Incident response |

Full mapping (NIST CSF 2.0 + ISO/IEC 27001:2022 Annex A): **[docs/compliance-mapping.md](docs/compliance-mapping.md)**.
A formal **Statement of Applicability** (Word, ISO 27001:2022 format) is also included: **[docs/BastionSOC-Statement-of-Applicability.docx](docs/BastionSOC-Statement-of-Applicability.docx)**.

## Reproduce it

Full runbook: **[docs/lab-setup.md](docs/lab-setup.md)**. In short, on a Linux/Docker host:

```bash
# 1. WAF + Juice Shop
cd docker && docker compose up -d

# 2. Wazuh SIEM (single-node)
#    see wazuh/README.md — deploy, then:
sudo bash scripts/install-wazuh-agent.sh     # agent ships WAF/Fail2Ban logs
#    load custom rules into the manager (wazuh/custom-rules/local_rules.xml)

# 3. Fail2Ban
sudo bash scripts/install-fail2ban.sh

# 4. Attack and watch the dashboard light up
bash attacks/run-attacks.sh
#    Wazuh > Threat Hunting > search:  rule.groups:web_attack
```

## Lab notes

- Hosted on **WSL2 (Ubuntu 24.04) + Docker** on a RAM-constrained laptop; Wazuh indexer heap trimmed to
  1 GB. The dashboard is reached from Windows at `https://127.0.0.1` (WSL mirrored networking). Full
  constraints and fixes are in [docs/lab-setup.md](docs/lab-setup.md).
- Attack tools (`curl`, `sqlmap`, `nikto`) run from the host against the WAF.

## Limitations &amp; production notes

- **Client IP behind the proxy:** in this single-host lab the WAF sees the Docker gateway as the client
  IP, so Fail2Ban is configured to ignore local ranges. In production the WAF sits behind a load
  balancer and you'd trust `X-Forwarded-For` / `ngx_http_realip_module` to ban true source IPs — the
  jail and filter are otherwise production-ready.
- Custom Wazuh rules are deployed into the manager; for a permanent setup, mount them as a volume.
- Future: real-client-IP handling, Suricata/NIDS feed, a Shuffle SOAR playbook, DVWA as a second target.

## Ethics

Everything runs in an **isolated lab you own**. OWASP Juice Shop is intentionally vulnerable — never
expose it to the internet. Unauthorised scanning or attacking of systems you don't own is illegal
(e.g. Malaysia's Computer Crimes Act 1997).

## License

MIT
