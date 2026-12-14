#!/usr/bin/env python3
"""International PDR Championship emblem (hand-built vector, not AI).

Gold laurel wreath, gold trophy with glow, navy medallion, white
"INTERNATIONAL", chrome "PDR", red ribbon with gold "CHAMPIONSHIP",
three gold stars on a red base.

Usage:
  python3 tools/gen_emblem.py site              # inject inline SVG into index.html
  python3 tools/gen_emblem.py preview OUT.svg   # standalone file for review

Site mode inlines the SVG (between the emblem:start/end markers) so the
lettering uses the page's own Oswald web font and renders the same on every
device. All ids are prefixed "em-" to avoid clashes with other inline SVG.
"""
import math
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

CX, CY, R = 320, 330, 212
FONT = "'Oswald', 'Arial Narrow', sans-serif"
# x of "PDR" (tuned by measuring the rendered glyph box so the word sits
# centred on the medallion).
PDR_X = 310
# Crop around the artwork: x, y, w, h
VB = (52, 12, 536, 556)

LEAF = "M0,0 C9,-11 27,-12.5 41,0 C27,12.5 9,11 0,0 Z"
RIB = "M4,0 L35,0"
P = "em-"


def f(v):
    return f"{v:.2f}"


def pt(theta):
    t = math.radians(theta)
    return CX + R * math.cos(t), CY + R * math.sin(t)


def branch(start, end):
    step = 1 if end > start else -1
    pts = [pt(start + (end - start) * i / 80) for i in range(81)]
    d = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
    stem = f'<path d="{d}" fill="none" stroke="url(#{P}stem)" stroke-width="7" stroke-linecap="round"/>'
    n = 19
    inner, outer = [], []
    for i in range(n):
        fr = i / (n - 1)
        th = start + (end - start) * (0.06 + 0.88 * fr)
        x, y = pt(th)
        tang = th + 90 * step
        s = 1.18 - 0.46 * fr
        for ang, sc, bucket in ((tang + 42 * step, s * 0.86, inner), (tang - 40 * step, s, outer)):
            bucket.append(f'<use href="#{P}lfg" transform="translate({f(x)},{f(y)}) rotate({f(ang)}) scale({f(sc)})"/>')
    x, y = pt(end)
    outer.append(f'<use href="#{P}lf" transform="translate({f(x)},{f(y)}) rotate({f(end + 90 * step)}) scale(.72)"/>')
    return "".join(inner) + stem + "".join(outer)


def star(cx, cy, r, rot=-90):
    p = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = math.radians(rot + i * 36)
        p.append(f"{f(cx + rr * math.cos(a))},{f(cy + rr * math.sin(a))}")
    return "M" + " L".join(p) + " Z"


def sparkle(cx, cy, r):
    k = r * 0.16
    return (f"M{f(cx)},{f(cy - r)} Q{f(cx + k)},{f(cy - k)} {f(cx + r)},{f(cy)} "
            f"Q{f(cx + k)},{f(cy + k)} {f(cx)},{f(cy + r)} Q{f(cx - k)},{f(cy + k)} {f(cx - r)},{f(cy)} "
            f"Q{f(cx - k)},{f(cy - k)} {f(cx)},{f(cy - r)} Z")


def build(mode):
    vb = " ".join(str(v) for v in VB)
    if mode == "site":
        head = f'<svg class="feat-emblem" xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="International PDR Championship">'
    else:
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{VB[2]}" height="{VB[3]}" '
                f'role="img" aria-label="International PDR Championship">')
    txt = f'font-family="{FONT}" font-weight="700" font-style="italic"'
    return f'''{head}
<defs>
  <radialGradient id="{P}disc" cx="50%" cy="42%" r="60%"><stop offset="0" stop-color="#1b3a86"/><stop offset=".55" stop-color="#0c1c4a"/><stop offset="1" stop-color="#050b22"/></radialGradient>
  <radialGradient id="{P}glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffd86b" stop-opacity=".85"/><stop offset=".45" stop-color="#ffb627" stop-opacity=".28"/><stop offset="1" stop-color="#ff9d00" stop-opacity="0"/></radialGradient>
  <linearGradient id="{P}leaf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6c8"/><stop offset=".32" stop-color="#ffd54f"/><stop offset=".62" stop-color="#d99a12"/><stop offset="1" stop-color="#7d5004"/></linearGradient>
  <linearGradient id="{P}stem" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe27a"/><stop offset=".5" stop-color="#c58a0d"/><stop offset="1" stop-color="#ffd24d"/></linearGradient>
  <linearGradient id="{P}gold" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a5a06"/><stop offset=".18" stop-color="#e0a51c"/><stop offset=".38" stop-color="#fff4c2"/><stop offset=".55" stop-color="#ffd24a"/><stop offset=".8" stop-color="#c98e10"/><stop offset="1" stop-color="#6e4603"/></linearGradient>
  <linearGradient id="{P}goldV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff3b8"/><stop offset=".45" stop-color="#ffcf3f"/><stop offset=".55" stop-color="#e3a414"/><stop offset="1" stop-color="#9a6405"/></linearGradient>
  <linearGradient id="{P}chrome" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".3" stop-color="#e8edf4"/><stop offset=".47" stop-color="#a3afc0"/><stop offset=".53" stop-color="#5a6679"/><stop offset=".72" stop-color="#d9e0ea"/><stop offset="1" stop-color="#ffffff"/></linearGradient>
  <linearGradient id="{P}red" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff4557"/><stop offset=".45" stop-color="#e01c2f"/><stop offset="1" stop-color="#8e0c19"/></linearGradient>
  <linearGradient id="{P}redDark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b3141f"/><stop offset="1" stop-color="#5e0710"/></linearGradient>
  <linearGradient id="{P}champ" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffbe0"/><stop offset=".42" stop-color="#ffd84d"/><stop offset=".58" stop-color="#f0ae16"/><stop offset="1" stop-color="#b87700"/></linearGradient>
  <filter id="{P}shadow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#000" flood-opacity=".55"/></filter>
  <filter id="{P}soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
  <path id="{P}lf" d="{LEAF}" fill="url(#{P}leaf)" stroke="#5e3b00" stroke-width="1.3" vector-effect="non-scaling-stroke"/>
  <g id="{P}lfg"><use href="#{P}lf"/><path d="{RIB}" fill="none" stroke="#8a5a06" stroke-opacity=".55" stroke-width=".9" vector-effect="non-scaling-stroke"/></g>
  <path id="{P}ribbonText" d="M140,441 Q320,459 500,441"/>
</defs>
<circle cx="{CX}" cy="{CY}" r="186" fill="url(#{P}disc)"/>
<circle cx="{CX}" cy="{CY}" r="186" fill="none" stroke="#ffd54f" stroke-opacity=".35" stroke-width="2"/>
<circle cx="320" cy="108" r="92" fill="url(#{P}glow)"/>
<g filter="url(#{P}shadow)">
  {branch(97, 240)}
  {branch(83, -60)}
  <circle cx="320" cy="541" r="10" fill="url(#{P}goldV)" stroke="#5e3b00" stroke-width="1.5"/>
</g>
<g filter="url(#{P}shadow)">
  <path d="M264,66 C228,64 226,108 263,118" fill="none" stroke="url(#{P}goldV)" stroke-width="10" stroke-linecap="round"/>
  <path d="M376,66 C412,64 414,108 377,118" fill="none" stroke="url(#{P}goldV)" stroke-width="10" stroke-linecap="round"/>
  <path d="M260,56 H380 C380,118 357,150 320,156 C283,150 260,118 260,56 Z" fill="url(#{P}gold)" stroke="#6b4300" stroke-width="2"/>
  <path d="M282,68 C284,104 296,130 309,142" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="5" stroke-linecap="round"/>
  <path d="{star(320, 100, 15)}" fill="#fff6cc" stroke="#9a6405" stroke-width="1.5" opacity=".95"/>
  <ellipse cx="320" cy="56" rx="60" ry="10" fill="url(#{P}goldV)" stroke="#6b4300" stroke-width="2"/>
  <ellipse cx="320" cy="56" rx="50" ry="5.5" fill="#6b4300" opacity=".55"/>
  <path d="M311,154 H329 L327,176 H313 Z" fill="url(#{P}gold)" stroke="#6b4300" stroke-width="1.5"/>
  <ellipse cx="320" cy="178" rx="15" ry="5.5" fill="url(#{P}goldV)" stroke="#6b4300" stroke-width="1.5"/>
  <path d="M297,182 H343 L352,200 H288 Z" fill="url(#{P}gold)" stroke="#6b4300" stroke-width="1.5"/>
  <rect x="278" y="200" width="84" height="15" rx="3" fill="url(#{P}gold)" stroke="#6b4300" stroke-width="1.5"/>
</g>
<path d="{sparkle(372, 44, 22)}" fill="#fff" filter="url(#{P}soft)" opacity=".9"/>
<path d="{sparkle(372, 44, 18)}" fill="#fff"/>
<path d="{sparkle(268, 76, 9)}" fill="#fff" opacity=".9"/>
<text id="{P}intl" x="320" y="262" text-anchor="middle" {txt} font-size="42" letter-spacing="1.5" fill="#fff" stroke="#07102e" stroke-width="6" stroke-linejoin="round" paint-order="stroke" filter="url(#{P}shadow)">INTERNATIONAL</text>
<g id="{P}pdr">
<text x="{PDR_X}" y="376" text-anchor="middle" {txt} font-size="136" fill="none" stroke="#dfe6f0" stroke-width="16" stroke-linejoin="round" filter="url(#{P}shadow)">PDR</text>
<text x="{PDR_X}" y="376" text-anchor="middle" {txt} font-size="136" fill="url(#{P}chrome)" stroke="#0a1233" stroke-width="7" stroke-linejoin="round" paint-order="stroke">PDR</text>
</g>
<g filter="url(#{P}shadow)">
  <path d="M206,452 C226,528 414,528 434,452 Z" fill="url(#{P}redDark)" stroke="#ffcf3f" stroke-width="3"/>
  <path d="{star(284, 487, 13)}" fill="url(#{P}goldV)" stroke="#6b4300" stroke-width="1.2"/>
  <path d="{star(320, 491, 17)}" fill="url(#{P}goldV)" stroke="#6b4300" stroke-width="1.2"/>
  <path d="{star(356, 487, 13)}" fill="url(#{P}goldV)" stroke="#6b4300" stroke-width="1.2"/>
</g>
<g filter="url(#{P}shadow)">
  <path d="M140,398 L60,402 L86,434 L58,466 L140,470 Z" fill="url(#{P}redDark)" stroke="#ffcf3f" stroke-width="3" stroke-linejoin="round"/>
  <path d="M500,398 L580,402 L554,434 L582,466 L500,470 Z" fill="url(#{P}redDark)" stroke="#ffcf3f" stroke-width="3" stroke-linejoin="round"/>
  <path d="M118,455 L140,470 L140,452 Z" fill="#4a050c"/>
  <path d="M522,455 L500,470 L500,452 Z" fill="#4a050c"/>
  <path d="M118,388 Q320,406 522,388 L522,455 Q320,473 118,455 Z" fill="url(#{P}red)" stroke="#ffcf3f" stroke-width="3.5" stroke-linejoin="round"/>
  <path d="M126,396 Q320,413 514,396" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width="2"/>
</g>
<text {txt} font-size="50" letter-spacing="1.5" fill="url(#{P}champ)" stroke="#4a0a0a" stroke-width="5" stroke-linejoin="round" paint-order="stroke"><textPath href="#{P}ribbonText" startOffset="50%" text-anchor="middle">CHAMPIONSHIP</textPath></text>
</svg>'''


def inject_site():
    idx = ROOT / "index.html"
    html = idx.read_text(encoding="utf-8")
    block = "<!-- emblem:start (generated by tools/gen_emblem.py) -->\n" + build("site") + "\n<!-- emblem:end -->"
    pat = re.compile(r"<!-- emblem:start.*?<!-- emblem:end -->", re.DOTALL)
    if not pat.search(html):
        sys.exit("emblem markers not found in index.html")
    idx.write_text(pat.sub(lambda m: block, html, count=1), encoding="utf-8")
    print("injected emblem into", idx, f"({len(block)} bytes)")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "site":
        inject_site()
    elif len(sys.argv) >= 3 and sys.argv[1] == "preview":
        pathlib.Path(sys.argv[2]).write_text(build("preview"), encoding="utf-8")
        print("wrote", sys.argv[2])
    else:
        sys.exit(__doc__)
