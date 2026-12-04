#!/usr/bin/env bash
# Install + configure Fail2Ban to auto-ban attackers the WAF blocks.
# Run with: sudo bash install-fail2ban.sh
set -e
REPO="/mnt/c/Users/hilmanxz/Documents/Side project/bastion-soc"
AUDIT="$REPO/docker/waf/logs/audit.log"

echo "[*] 1/4 Installing fail2ban..."
apt-get update -q
apt-get install -y fail2ban

echo "[*] 2/4 Installing jail + filter..."
cp "$REPO/fail2ban/filter.d/modsec-crs.conf" /etc/fail2ban/filter.d/modsec-crs.conf
cp "$REPO/fail2ban/jail.local"                /etc/fail2ban/jail.local

echo "[*] 3/4 Validating the filter against the live WAF log..."
fail2ban-regex "$AUDIT" /etc/fail2ban/filter.d/modsec-crs.conf | grep -E "Lines:|matches|Failregex" || true

echo "[*] 4/4 Starting fail2ban..."
systemctl enable fail2ban >/dev/null 2>&1 || true
systemctl restart fail2ban
sleep 3
fail2ban-client status modsec-crs || true

echo
echo "[+] Done. To DEMO a ban end-to-end (safe TEST-NET IP):"
echo "      sudo fail2ban-client set modsec-crs banip 203.0.113.66"
echo "      sudo fail2ban-client status modsec-crs      # shows it in the banned list"
echo "      sudo fail2ban-client set modsec-crs unbanip 203.0.113.66   # undo"
