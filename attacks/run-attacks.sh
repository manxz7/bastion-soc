#!/usr/bin/env bash
# Fire a batch of web attacks at the WAF so Wazuh raises one alert per type.
# Run from the Ubuntu host:  bash run-attacks.sh
# Each malicious request should return 403 (blocked by the WAF).
T="${1:-http://localhost}"
echo "=== Attacking $T ==="
run() { printf "  %-22s -> HTTP %s\n" "$1" "$(curl -s -o /dev/null -w '%{http_code}' "${@:2}")"; }

run "baseline (allowed)"  "$T/"
run "xss"                 "$T/?q=<script>alert(1)</script>"
run "sql-injection"       "$T/rest/products/search?q=test%27%20OR%201=1--"
run "path-traversal"      "$T/?file=../../../../etc/passwd"
run "command-injection"   "$T/?cmd=;cat%20/etc/passwd"
run "scanner (nikto UA)"  -A "Mozilla/5.00 (Nikto/2.1.6)" "$T/"

echo "=== Done. Open Wazuh > Threat Hunting (or Security Events) to see the alerts. ==="
