# BastionSOC — Lab setup runbook

> Kita bina langkah demi langkah (macam SpoofSentry). Jangan rush — faham setiap fasa.

## RAM & topologi (BACA DULU — penting)

Host ada **~7.3GB RAM**. Host untuk lab ni = **WSL2 Ubuntu 24.04** (bukan VMware VM), sebab WSL
kongsi RAM secara dinamik — lebih baik untuk RAM terhad daripada VM yang kunci RAM tetap.

- ✅ **WSL2 Ubuntu** jalankan semua kontena Docker: WAF + Juice Shop + Wazuh single-node.
- ✅ **Serang dari host Windows** (atau terminal Ubuntu kedua) ke IP WSL.
- ✅ Guna **Docker Engine asli** dalam Ubuntu (bukan Docker Desktop) — jimat RAM + lebih "homelab".
- ⚙️ Naikkan RAM WSL ke **5GB + swap** via `%USERPROFILE%\.wslconfig`.
- ⚙️ Kecilkan heap Wazuh indexer ke **1GB** (`OPENSEARCH_JAVA_OPTS=-Xms1g -Xmx1g`).

Kalau masih lag teruk: jalankan Wazuh **berasingan** daripada WAF (start Wazuh bila nak tengok
dashboard sahaja), atau guna fallback ringan (lihat bawah).

> Nota: Projek ni **host** di Linux (WSL2 + Docker), bukan Windows seperti SpoofSentry.

## Fasa 0 — Sediakan WSL2 + Docker

**0a. Bagi WSL lebih RAM.** Cipta/edit fail `%USERPROFILE%\.wslconfig` (di Windows):
```ini
[wsl2]
memory=5GB
processors=4
swap=4GB
```
Kemudian di **PowerShell**: `wsl --shutdown` (tutup semua terminal Ubuntu dulu), buka semula Ubuntu.
Sahkan: `free -h` patut tunjuk ~5GB.

**0b. (Pilihan, disyorkan) Berhenti Docker Desktop** untuk jimat RAM — kita guna Docker asli.

**0c. Pasang Docker Engine dalam Ubuntu:**
```bash
sudo apt update && sudo apt -y upgrade
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER        # kemudian: tutup & buka semula terminal Ubuntu
# WSL2 Ubuntu 24.04 ada systemd, jadi servis Docker auto-start:
sudo systemctl enable --now docker
docker --version && docker compose version
docker run --rm hello-world          # ujian: patut cetak "Hello from Docker!"
```

**0d. Dapatkan IP WSL** (ini `<TARGET>`): `ip a | grep eth0` (contoh `172.23.83.131`).

## Fasa 1 — WAF + Juice Shop
1. Salin folder `bastion-soc/` ke dalam VM (atau `git clone` repo nanti).
2. `cd bastion-soc/docker && docker compose up -d`
3. Uji: layari `http://<TARGET>/` dari host → Juice Shop patut muncul.
4. Uji WAF halang: `curl -i "http://<TARGET>/?q=<script>alert(1)</script>"` → patut **403**.
5. Tengok log: `tail -f waf/logs/audit.log` (JSON setiap request yang disekat).

## Fasa 2 — Fail2Ban
1. `sudo apt -y install fail2ban`
2. Salin `fail2ban/jail.local` → `/etc/fail2ban/jail.local` (betulkan `logpath` & `ignoreip`).
3. Salin `fail2ban/filter.d/modsec-crs.conf` → `/etc/fail2ban/filter.d/`.
4. Uji regex: `fail2ban-regex waf/logs/audit.log /etc/fail2ban/filter.d/modsec-crs.conf`
5. `sudo systemctl restart fail2ban && sudo fail2ban-client status modsec-crs`
6. Lancar serangan berulang → IP dibanned.

## Fasa 3 — Wazuh SIEM
1. Ikut `wazuh/README.md` → deploy single-node, buka dashboard `https://<TARGET>`.
2. Pasang Wazuh **agent** atas VM, daftar ke manager.
3. Tambah blok dari `wazuh/agent-ossec.conf.snippet` ke config agent → restart.
4. Salin custom decoder + rules ke **manager** → restart manager.
5. Lancar serangan → lihat alert naik di dashboard (severity + MITRE).

## Fasa 4 — Jalankan serangan & kumpul bukti
Ikut `attacks/README.md`. Tangkap screenshot: WAF 403, Wazuh alert, Fail2Ban ban.

## Fasa 5 — Dokumentasi & GitHub
- Screenshot → `docs/`
- Siapkan README (cover image macam SpoofSentry)
- `git init` → push ke `manxz7/bastion-soc`

## Checklist bukti (untuk portfolio & IV)
- [ ] Juice Shop berjalan di belakang WAF
- [ ] WAF halang SQLi (403) + entri audit.log
- [ ] Fail2Ban ban IP selepas brute force
- [ ] Wazuh dashboard papar alert + MITRE
- [ ] Screenshot setiap satu
