# Wazuh (SIEM) — deployment notes

Wazuh runs from the **official single-node Docker deployment**, kept separate from the WAF stack
so it can be started/stopped on its own (it's the heaviest part).

## 1. Deploy Wazuh (single-node)

```bash
git clone https://github.com/wazuh/wazuh-docker.git -b v4.9.0
cd wazuh-docker/single-node
# generate the self-signed certs once:
docker compose -f generate-indexer-certs.yml run --rm generator
docker compose up -d
```

Dashboard: `https://<ubuntu-vm-ip>:443` (default login `admin` / `SecretPassword` — **change it**).

> **RAM:** the indexer (OpenSearch) is memory-hungry. On a tight host, lower its heap in the
> compose file: `OPENSEARCH_JAVA_OPTS=-Xms1g -Xmx1g`. See `../docs/lab-setup.md`.

## 2. Install the Wazuh agent on the Ubuntu host

The agent ships local logs to the manager. Install it on the same Ubuntu box (or wherever the WAF
logs live), register it to the manager, then tell it to watch our logs — see
`agent-ossec.conf.snippet`.

## 3. Teach Wazuh to read ModSecurity + Fail2Ban

- `custom-decoders/local_decoder.xml` → how to parse the log lines
- `custom-rules/local_rules.xml` → which parsed events become alerts, with severity + MITRE id

Copy both into the **manager**:
```bash
# inside the wazuh-manager container, or via a mounted volume:
/var/ossec/etc/decoders/local_decoder.xml
/var/ossec/etc/rules/local_rules.xml
# then restart the manager
```

## Files here
| File | Purpose |
|---|---|
| `custom-rules/local_rules.xml` | Alert rules for WAF blocks + Fail2Ban bans |
| `custom-decoders/local_decoder.xml` | Decoder for the ModSecurity JSON audit log |
| `agent-ossec.conf.snippet` | `<localfile>` blocks to add to the agent config |
