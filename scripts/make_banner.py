"""Generate the BastionSOC cover banner (docs/cover.png). Pure Pillow.
    python scripts/make_banner.py
"""
from __future__ import annotations
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1600, 900
SCALE = 2
CW, CH = W * SCALE, H * SCALE
FONTS = "C:/Windows/Fonts"
def font(name, size): return ImageFont.truetype(f"{FONTS}/{name}", size * SCALE)

f_title   = font("segoeuib.ttf", 120)
f_tag     = font("segoeui.ttf", 37)
f_eyebrow = font("segoeuib.ttf", 22)
f_chip    = font("consolab.ttf", 26)
f_foot    = font("consola.ttf", 25)
f_pill    = font("segoeuib.ttf", 20)

BG_TOP, BG_BOT = (6, 12, 10), (10, 26, 24)
GREEN, GREEN_SOFT = (52, 211, 153), (167, 243, 208)
BLUE, WHITE, MUTED, RED = (56, 189, 248), (237, 242, 247), (148, 163, 184), (248, 113, 113)

img = Image.new("RGB", (CW, CH), BG_TOP)
draw = ImageDraw.Draw(img, "RGBA")
for y in range(CH):
    t = y / CH
    draw.line([(0, y), (CW, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOT)))

# faint brick-wall / bastion grid
random.seed(11)
step = 70 * SCALE
for gy in range(0, CH + step, step):
    off = (step // 2) if (gy // step) % 2 else 0
    for gx in range(-step, CW + step, step):
        draw.rectangle([gx + off, gy, gx + off + step - 4, gy + step - 4], outline=(40, 70, 64, 30), width=1)

# centered green glow behind shield
glow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
cx, cy = CW // 2, int(CH * 0.30)
ImageDraw.Draw(glow).ellipse([cx-300*SCALE, cy-300*SCALE, cx+300*SCALE, cy+300*SCALE], fill=(52, 211, 153, 50))
img = Image.alpha_composite(img.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(70*SCALE)))
draw = ImageDraw.Draw(img, "RGBA")

# shield emblem with check mark
S = 128 * SCALE
sx, sy = cx, cy
top, shoulder = sy - int(S*1.15), sy - int(S*0.75)
mid, tip = sy + int(S*0.15), sy + int(S*1.25)
shield = [(sx, top), (sx+S, shoulder), (sx+S, mid), (sx, tip), (sx-S, mid), (sx-S, shoulder)]
draw.polygon(shield, fill=(14, 40, 34, 190))
for w, col in ((9*SCALE, (10, 30, 26, 255)), (5*SCALE, GREEN)):
    draw.line(shield + [shield[0]], fill=col, width=w, joint="curve")
# check mark
draw.line([(sx-int(S*0.42), sy+int(S*0.02)), (sx-int(S*0.08), sy+int(S*0.42)), (sx+int(S*0.48), sy-int(S*0.40))],
          fill=GREEN_SOFT, width=10*SCALE, joint="curve")

def center_text(d, y, text, fnt, fill):
    w = d.textlength(text, font=fnt); d.text(((CW-w)/2, y), text, font=fnt, fill=fill); return w
def center_spaced(d, y, text, fnt, fill, ls):
    total = sum(d.textlength(c, font=fnt)+ls for c in text)-ls; x=(CW-total)/2
    for c in text: d.text((x, y), c, font=fnt, fill=fill); x += d.textlength(c, font=fnt)+ls

center_spaced(draw, int(CH*0.52), "WEB ATTACK DETECTION & RESPONSE", f_eyebrow, GREEN, 6*SCALE)

ty = int(CH*0.56)
tw = draw.textlength("BastionSOC", font=f_title)
tx0 = (CW-tw)/2
draw.text((tx0, ty), "Bastion", font=f_title, fill=WHITE)
draw.text((tx0+draw.textlength("Bastion", font=f_title), ty), "SOC", font=f_title, fill=GREEN)
title_bottom = draw.textbbox((tx0, ty), "BastionSOC", font=f_title)[3]
uy = title_bottom + 16*SCALE
draw.line([(tx0, uy), (tx0+tw, uy)], fill=(56, 189, 248, 190), width=5*SCALE)

center_text(draw, uy + 26*SCALE, "WAF blocks it · Fail2Ban bans it · Wazuh sees it", f_tag, (203, 213, 225))

chips = ["WAF", "FAIL2BAN", "WAZUH SIEM", "MITRE ATT&CK"]
pad, gap, ch_h = 18*SCALE, 16*SCALE, 48*SCALE
widths = [draw.textlength(c, font=f_chip)+pad*2 for c in chips]
cxp = (CW-(sum(widths)+gap*(len(chips)-1)))/2
cyp = uy + 92*SCALE
for c, w in zip(chips, widths):
    draw.rounded_rectangle([cxp, cyp, cxp+w, cyp+ch_h], radius=11*SCALE, fill=(10, 30, 26, 255), outline=GREEN, width=2*SCALE)
    draw.text((cxp+pad, cyp+11*SCALE), c, font=f_chip, fill=WHITE)
    cxp += w + gap

center_text(draw, cyp + ch_h + 40*SCALE, "ModSecurity  ·  OWASP CRS  ·  Fail2Ban  ·  Wazuh  ·  Docker", f_foot, MUTED)

# "403 BLOCKED" pill top-right
lv = "403 BLOCKED"
lw = draw.textlength(lv, font=f_pill)
lx, ly = CW - lw - 90*SCALE, int(CH*0.08)
draw.rounded_rectangle([lx-46*SCALE, ly-11*SCALE, lx+lw+18*SCALE, ly+34*SCALE], radius=22*SCALE,
                       fill=(248, 113, 113, 24), outline=(248, 113, 113, 170), width=2*SCALE)
draw.ellipse([lx-32*SCALE, ly+4*SCALE, lx-14*SCALE, ly+22*SCALE], fill=RED)
draw.text((lx, ly), lv, font=f_pill, fill=(254, 202, 202))

out = img.convert("RGB").resize((W, H), Image.LANCZOS)
dest = Path(__file__).resolve().parent.parent / "docs" / "cover.png"
dest.parent.mkdir(exist_ok=True)
out.save(dest)
print(f"[+] Wrote {dest} ({W}x{H})")
