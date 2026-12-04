"""Generate the BastionSOC cover banner (docs/cover.png).
A 'SOC console / live alert feed' layout — deliberately different from
SpoofSentry's centered shield. Pure Pillow.
    python scripts/make_banner.py
"""
from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1600, 900
S = 2
CW, CH = W * S, H * S
FONTS = "C:/Windows/Fonts"
def font(n, s): return ImageFont.truetype(f"{FONTS}/{n}", s * S)

f_title   = font("segoeuib.ttf", 92)
f_eyebrow = font("segoeuib.ttf", 21)
f_tag     = font("segoeui.ttf", 32)
f_tool    = font("consolab.ttf", 22)
f_foot    = font("consola.ttf", 22)
f_hdr     = font("segoeuib.ttf", 21)
f_mono    = font("consola.ttf", 20)
f_monob   = font("consolab.ttf", 23)
f_chip    = font("consolab.ttf", 18)

BG1, BG2 = (8, 11, 22), (17, 24, 43)
WHITE, SLATE, DIM = (237, 242, 247), (148, 163, 184), (100, 116, 139)
INDIGO, BLUE = (129, 140, 248), (56, 189, 248)
RED, AMBER, GREEN = (248, 113, 113), (245, 158, 11), (52, 211, 153)

img = Image.new("RGB", (CW, CH), BG1)
d = ImageDraw.Draw(img, "RGBA")
for y in range(CH):
    t = y / CH
    d.line([(0, y), (CW, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(BG1, BG2)))

# soft indigo glow top-left (behind the title)
glow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([-250*S, -150*S, 820*S, 760*S], fill=(99, 102, 241, 55))
img = Image.alpha_composite(img.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(130*S)))
d = ImageDraw.Draw(img, "RGBA")

M = 120 * S

# ---------- LEFT: branding ----------
def spaced(x, y, text, fnt, fill, ls):
    for c in text:
        d.text((x, y), c, font=fnt, fill=fill); x += d.textlength(c, font=fnt) + ls

# accent bar + eyebrow
ey = int(CH * 0.30)
d.rounded_rectangle([M, ey + 4*S, M + 44*S, ey + 10*S], radius=3*S, fill=INDIGO)
spaced(M + 64*S, ey - 6*S, "SECURITY OPERATIONS HOMELAB", f_eyebrow, INDIGO, 4*S)

# title (two-tone, left-aligned)
ty = int(CH * 0.355)
d.text((M, ty), "Bastion", font=f_title, fill=WHITE)
bx = M + d.textlength("Bastion", font=f_title)
d.text((bx, ty), "SOC", font=f_title, fill=INDIGO)

# tagline
tgy = int(CH * 0.52)
d.text((M, tgy), "WAF blocks it.  Fail2Ban bans it.", f_tag, fill=(203, 213, 225)) if False else \
    d.text((M, tgy), "WAF blocks it.  Fail2Ban bans it.", font=f_tag, fill=(203, 213, 225))
d.text((M, tgy + 46*S), "Wazuh sees it.", font=f_tag, fill=(203, 213, 225))

# tool pills (left-aligned row)
tools = ["ModSecurity", "Fail2Ban", "Wazuh SIEM"]
tx = M; tyy = int(CH * 0.68); th = 46*S
for t in tools:
    w = d.textlength(t, font=f_tool) + 34*S
    d.rounded_rectangle([tx, tyy, tx + w, tyy + th], radius=10*S, fill=(20, 27, 46, 255),
                        outline=(71, 85, 120, 255), width=2*S)
    d.text((tx + 17*S, tyy + 11*S), t, font=f_tool, fill=SLATE)
    tx += w + 14*S

# footer tech
d.text((M, int(CH * 0.86)), "Docker  ·  OWASP CRS  ·  MITRE ATT&CK  ·  Linux", font=f_foot, fill=DIM)

# ---------- RIGHT: SOC console / live alert feed ----------
px0, py0 = int(CW * 0.495), int(CH * 0.165)
px1, py1 = CW - M, int(CH * 0.835)
# shadow
sh = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle([px0+6*S, py0+10*S, px1+6*S, py1+10*S], radius=20*S, fill=(0, 0, 0, 150))
img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(18*S)))
d = ImageDraw.Draw(img, "RGBA")
# card
d.rounded_rectangle([px0, py0, px1, py1], radius=20*S, fill=(13, 18, 33, 255), outline=(44, 52, 78, 255), width=2*S)
# header bar
hh = 66*S
d.rounded_rectangle([px0, py0, px1, py0 + hh + 20*S], radius=20*S, fill=(19, 25, 44, 255))
d.rectangle([px0, py0 + hh - 10*S, px1, py0 + hh + 1*S], fill=(13, 18, 33, 255))
for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
    cxx = px0 + 30*S + i * 26*S
    d.ellipse([cxx, py0 + hh//2 - 7*S, cxx + 14*S, py0 + hh//2 + 7*S], fill=c)
d.text((px0 + 140*S, py0 + hh//2 - 13*S), "WAZUH  ·  THREAT HUNTING", font=f_hdr, fill=SLATE)
lv = "LIVE"
lw = d.textlength(lv, font=f_chip)
d.ellipse([px1 - lw - 58*S, py0 + hh//2 - 5*S, px1 - lw - 48*S, py0 + hh//2 + 5*S], fill=RED)
d.text((px1 - lw - 36*S, py0 + hh//2 - 10*S), lv, font=f_chip, fill=RED)

# alert rows
rows = [
    ("CRITICAL", RED,   "WAF blocked RCE attempt",       "T1190"),
    ("HIGH",     AMBER, "WAF blocked SQL injection",     "T1190"),
    ("HIGH",     AMBER, "WAF blocked XSS attack",        "T1059"),
    ("MEDIUM",   BLUE,  "Scanner detected",              "T1595"),
    ("BANNED",   GREEN, "Fail2Ban dropped 203.0.113.66", ""),
]
area_top = py0 + hh + 34*S
area_bot = py1 - 34*S
rowh = (area_bot - area_top) / len(rows)
ry = area_top
for idx, (sev, col, txt, mitre) in enumerate(rows):
    cy = ry + rowh/2
    # status dot (glow)
    d.ellipse([px0 + 34*S, cy - 8*S, px0 + 50*S, cy + 8*S], fill=(col[0], col[1], col[2], 60))
    d.ellipse([px0 + 37*S, cy - 5*S, px0 + 47*S, cy + 5*S], fill=col)
    # severity label (bold, in its colour) — fixed column
    d.text((px0 + 72*S, cy - 16*S), sev, font=f_monob, fill=col)
    # alert text (white) — fixed column
    d.text((px0 + 290*S, cy - 14*S), txt, font=f_mono, fill=WHITE)
    # MITRE technique, right-aligned
    if mitre:
        mw = d.textlength(mitre, font=f_monob)
        d.text((px1 - mw - 34*S, cy - 16*S), mitre, font=f_monob, fill=INDIGO)
    # divider between rows
    if idx < len(rows) - 1:
        d.line([(px0 + 34*S, ry + rowh), (px1 - 34*S, ry + rowh)], fill=(40, 48, 72, 180), width=1*S)
    ry += rowh

out = img.convert("RGB").resize((W, H), Image.LANCZOS)
dest = Path(__file__).resolve().parent.parent / "docs" / "cover.png"
dest.parent.mkdir(exist_ok=True)
out.save(dest)
print(f"[+] Wrote {dest} ({W}x{H})")
