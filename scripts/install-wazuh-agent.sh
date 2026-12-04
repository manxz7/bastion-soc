#!/usr/bin/env bash
# Install + configure the Wazuh agent on the Ubuntu (WSL) host.
# The agent ships the WAF audit log + Fail2Ban log to the Wazuh manager
# (running in Docker on the same host).
#
# Run with: sudo bash install-wazuh-agent.sh
set -e

MANAGER="127.0.0.1"
AUDIT_LOG="/mnt/c/Users/hilmanxz/Documents/Side project/bastion-soc/docker/waf/logs/audit.log"

echo "[*] 1/4 Adding the Wazuh APT repository..."
curl -s https://packages.wazuh.com/key/GPG-KEY-WAZUH \
  | gpg --no-default-keyring --keyring gnupg-ring:/usr/share/keyrings/wazuh.gpg --import
chmod 644 /usr/share/keyrings/wazuh.gpg
echo "deb [signed-by=/usr/share/keyrings/wazuh.gpg] https://packages.wazuh.com/4.x/apt/ stable main" \
  > /etc/apt/sources.list.d/wazuh.list
apt-get update -q

echo "[*] 2/4 Installing wazuh-agent (manager = $MANAGER)..."
WAZUH_MANAGER="$MANAGER" apt-get install -y wazuh-agent

echo "[*] 3/4 Telling the agent which logs to watch..."
# Wazuh allows multiple <ossec_config> blocks; append ours so upgrades don't clobber it.
if ! grep -q "bastion-soc" /var/ossec/etc/ossec.conf; then
cat >> /var/ossec/etc/ossec.conf <<EOF

<!-- BastionSOC log sources -->
<ossec_config>
  <localfile>
    <log_format>json</log_format>
    <location>$AUDIT_LOG</location>
  </localfile>
  <localfile>
    <log_format>syslog</log_format>
    <location>/var/log/fail2ban.log</location>
  </localfile>
</ossec_config>
EOF
  echo "    added WAF audit log + fail2ban log."
else
  echo "    already configured, skipping."
fi

echo "[*] 4/4 Starting the agent..."
systemctl daemon-reload
systemctl enable wazuh-agent >/dev/null 2>&1 || true
systemctl restart wazuh-agent
sleep 3
systemctl --no-pager status wazuh-agent | head -5

echo
echo "[+] Done. Check the Wazuh dashboard > Agents in ~30s — 'ubuntu' should appear as Active."
