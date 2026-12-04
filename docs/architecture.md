# BastionSOC — Architecture & the *why* behind each layer

> Nota "lecturer" — kenapa setiap komponen wujud, bukan setakat apa. Faham bahagian ni = awak boleh jawab soalan interview pasal SOC dengan yakin.

## Gambaran besar

Kita bina rantaian **Detection & Response** lengkap untuk serangan web:

```
Penyerang → [WAF: halang + log] → [Juice Shop]
                   │
                   ├─► Fail2Ban  (baca log → ban IP berulang)
                   └─► Wazuh      (kumpul log → analisa → alert → dashboard)
```

Setiap lapisan ada peranan berbeza. Interviewer suka tanya "kenapa perlu WAF kalau dah ada Fail2Ban?" — jawapannya di bawah.

## Lapisan 1 — WAF (ModSecurity + OWASP CRS)

**Apa:** Nginx reverse proxy dengan enjin ModSecurity + **OWASP Core Rule Set (CRS)**. Semua request masuk port 80 → WAF periksa dulu → kalau selamat baru hantar ke Juice Shop (port 3000, tak didedah terus).

**Kenapa:**
- WAF = pertahanan **inline / preventive**. Ia *halang* serangan masa ia berlaku (SQLi, XSS, path traversal) sebelum sampai ke aplikasi.
- OWASP CRS = set peraturan standard industri — detect OWASP Top 10. Kita tak reinvent; kita guna & *tune*.
- **Paranoia level** = seberapa agresif CRS. PL1 = sikit false positive; PL4 = sangat ketat (banyak false positive). Tuning ni = skill sebenar (balance security vs usability).
- WAF tulis **JSON audit log** → jadi makanan untuk Fail2Ban & Wazuh.

**Konsep IV:** *virtual patching* — guna WAF untuk tampung kelemahan aplikasi yang belum boleh patch dalam kod.

## Lapisan 2 — Fail2Ban (active response)

**Apa:** Daemon yang baca log (audit WAF / nginx) dan **ban IP** (via iptables/nftables) bila nampak corak jahat berulang — contoh 5 request yang CRS halang dalam 60 saat.

**Kenapa:**
- WAF halang setiap request satu-satu, tapi penyerang boleh cuba 1,000 kali. Fail2Ban **putuskan terus** IP tu untuk tempoh tertentu → kurangkan noise & beban.
- Ni perbezaan **preventive (WAF)** vs **responsive (Fail2Ban)** — point bagus untuk IV.
- Contoh jelas: **brute force login** — WAF tak semestinya halang (login sah), tapi Fail2Ban nampak 20 kali gagal → ban.

## Lapisan 3 — Wazuh (SIEM / detection & visibility)

**Apa:** Platform SIEM open-source. Komponen: **Wazuh manager** (otak — analisa log, apply rules), **Indexer** (OpenSearch — simpan & cari), **Dashboard** (UI). **Wazuh agent** dipasang atas host → hantar log ke manager.

**Kenapa:**
- WAF & Fail2Ban bertindak, tapi **siapa yang tengok?** SIEM = mata SOC. Ia pusatkan semua log, correlate, dan beri **alert + dashboard**.
- Wazuh ada **custom rules & decoders** → kita ajar ia faham log ModSecurity → hasilkan alert bermakna dengan **severity** + **MITRE ATT&CK** mapping.
- Ni yang buat projek nampak "SOC sebenar": analyst tengok dashboard, triage alert, buat threat hunting.

**Konsep IV:** beza antara **log** (data mentah), **alert** (event penting), dan **incident** (perlu siasat). Wazuh naikkan log → alert; analyst tentukan incident.

## Kenapa ketiga-tiga, bukan satu?

| Soalan IV | Jawapan ringkas |
|---|---|
| WAF vs Fail2Ban? | WAF halang *kandungan* request jahat (apa dalam request); Fail2Ban ban *sumber* berdasarkan corak (siapa, berapa kali). |
| Kenapa perlu SIEM kalau WAF dah halang? | WAF halang tapi tak bagi *gambaran besar* / sejarah / correlation / alerting berpusat. SIEM = visibility + investigation. |
| Defence in depth? | Ya — berlapis. Satu lapisan terlepas, lapisan lain tangkap. |

## Pemetaan MITRE ATT&CK (sebut masa IV)

| Serangan | Teknik MITRE |
|---|---|
| SQL injection | T1190 — Exploit Public-Facing Application |
| Brute force login | T1110 — Brute Force |
| Scanning (nikto) | T1595 — Active Scanning |
| XSS | T1059 — (sering dikaitkan dgn eksekusi skrip sisi klien) |

## Topologi lab (lihat lab-setup.md)

Satu Ubuntu VM menjalankan semua kontena Docker (WAF + Juice Shop + Wazuh single-node). Serangan dari mesin host (Windows). Sebab RAM terhad (8GB), kita **tidak** guna VM Kali berasingan yang berat — lihat `docs/lab-setup.md` bahagian "RAM & topologi".
