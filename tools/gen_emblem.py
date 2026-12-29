#!/usr/bin/env python3
"""Feature-row emblems for the PDB Expo home page (hand-built vector, not AI).

Championship matches the poster's emblem: gold trophy with a soft gleam,
glossy gold laurel wreath, white top line, big silver word, arched red ribbon
with gold lettering, three gold stars.

Two emblems: championship (laurel) and networking (crimson hexagon). The
other feature-row items keep their simple line icons.

Usage:
  python3 tools/gen_emblem.py png        # render assets/emblems/*.png (needs Google Chrome)
  python3 tools/gen_emblem.py svg OUTDIR # write the source SVGs for review

The PNGs are what the site uses: lettering is baked in, so the emblems look
identical in every browser (no web-font or text-rendering differences).
Rendering uses headless Chrome with a throwaway profile and loads Montserrat
Black Italic from Google Fonts.
"""
import math
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "emblems"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FONT = "'Montserrat', 'Arial Black', sans-serif"
VB = (8, 4, 984, 986)          # crop: x, y, w, h (top room for the gleam)
PNG_W = 300                     # output width (3x the ~100px display size)

# wreath
WX, WY, WR = 497, 578, 392
LEAF = "M0,0 C18,-34 74,-38 112,0 C74,38 18,34 0,0 Z"          # almond leaf, points along +x
LEAF_HI = "M10,-4 C30,-26 72,-28 102,-2 C72,-12 34,-12 10,-4 Z"    # glossy highlight on upper half

# Light rays for the gleam: (angle deg, length, base width, opacity)
RAYS = [(-90, 96, 7, .8), (-62, 84, 5, .6), (-118, 84, 5, .6), (-38, 70, 4, .45),
        (-142, 70, 4, .45), (-14, 104, 5, .55), (-166, 104, 5, .55), (-76, 58, 3, .4),
        (-104, 58, 3, .4), (-26, 48, 3, .35), (-154, 48, 3, .35), (-50, 40, 2.5, .3),
        (-130, 40, 2.5, .3)]

# What each emblem says. sub/big: (text, font-size, textLength)
EMBLEMS = {
    "championship": dict(icon="trophy", sub=("INTERNATIONAL", 84, 556), big=("PDR", 196, 540),
                         ribbon=("CHAMPIONSHIP", 128, 826), label="International PDR Championship"),
    "networking": dict(icon="people", sub=("NETWORKING WITH", 80, 600), big=("INDUSTRY", 156, 620),
                       ribbon=("LEADERS", 128, 600), label="Networking With Industry Leaders"),
}


def f(v):
    return f"{v:.1f}"


def wpt(theta, r=WR):
    t = math.radians(theta)
    return WX + r * math.cos(t), WY + r * math.sin(t)


def leaf(x, y, ang, sc):
    return f'<use href="#leaf" transform="translate({f(x)},{f(y)}) rotate({f(ang)}) scale({sc:.3f})"/>'


def branch(start, end):
    """Laurel branch along the wreath circle from start to end angle (deg)."""
    step = 1 if end > start else -1
    pts = [wpt(start + (end - start) * i / 90) for i in range(91)]
    d = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
    stem = f'<path d="{d}" fill="none" stroke="url(#gold)" stroke-width="9" stroke-linecap="round"/>'
    n = 13
    inner, outer = [], []
    for i in range(n):
        fr = i / (n - 1)
        th = start + (end - start) * (0.03 + 0.93 * fr)
        tang = th + 90 * step                       # direction toward the tip
        s_out = 1.08 - 0.14 * fr
        s_in = 0.92 - 0.14 * fr
        xo, yo = wpt(th, WR + 2)
        outer.append(leaf(xo, yo, tang - 34 * step, s_out))
        if i < n - 1:
            xi, yi = wpt(th + (end - start) * 0.04, WR - 2)
            inner.append(leaf(xi, yi, tang + 38 * step, s_in))
    tx, ty = wpt(end)
    outer.append(leaf(tx, ty, end + 90 * step - 8 * step, 0.82))
    return "".join(inner) + stem + "".join(outer)


def star(cx, cy, r, rot=-90):
    p = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.44
        a = math.radians(rot + i * 36)
        p.append(f"{f(cx + rr * math.cos(a))},{f(cy + rr * math.sin(a))}")
    return "M" + " L".join(p) + " Z"


def rays(cx, cy, scale=1.0):
    out = []
    for ang, ln, w, op in RAYS:
        a = math.radians(ang)
        ln *= scale
        px, py = -math.sin(a) * w / 2, math.cos(a) * w / 2
        tx, ty = cx + math.cos(a) * ln, cy + math.sin(a) * ln
        out.append(f'<path d="M{f(cx + px)},{f(cy + py)} L{f(tx)},{f(ty)} L{f(cx - px)},{f(cy - py)} Z" fill="#fff8de" opacity="{op}"/>')
    return "".join(out)


def gleam(cx, cy, scale=1.0):
    """Soft bloom with fine rays (the poster's trophy light)."""
    return (f'<g filter="url(#blurR)">{rays(cx, cy, scale)}</g>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{98 * scale:.0f}" ry="{80 * scale:.0f}" fill="url(#core)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{12 * scale:.0f}" fill="#ffffff" filter="url(#blurS)"/>')


# ---------------------------------------------------------------- top icons
# Each icon sits in roughly x 330-670, y 40-390 and returns (under, over):
# "under" is drawn with a drop shadow, "over" (gleam/shine) on top of it.

def icon_trophy():
    under = '''
  <path d="M410,112 C352,96 322,112 330,150 C338,196 384,236 436,262" fill="none" stroke="url(#goldH)" stroke-width="15" stroke-linecap="round"/>
  <path d="M590,112 C648,96 678,112 670,150 C662,196 616,236 564,262" fill="none" stroke="url(#goldH)" stroke-width="15" stroke-linecap="round"/>
  <circle cx="438" cy="266" r="8" fill="url(#gold)"/>
  <circle cx="562" cy="266" r="8" fill="url(#gold)"/>
  <path d="M400,100 H600 C600,196 560,254 500,264 C440,254 400,196 400,100 Z" fill="url(#goldH)" stroke="#8f5000" stroke-width="2"/>
  <ellipse cx="500" cy="100" rx="100" ry="15" fill="url(#gold)" stroke="#8f5000" stroke-width="2"/>
  <ellipse cx="500" cy="101" rx="88" ry="8" fill="#9a5a00" opacity=".55"/>
  <path d="M486,262 H514 L510,298 H490 Z" fill="url(#goldH)"/>
  <ellipse cx="500" cy="300" rx="24" ry="9" fill="url(#gold)" stroke="#8f5000" stroke-width="1.5"/>
  <path d="M484,306 H516 C520,326 538,338 562,344 H438 C462,338 480,326 484,306 Z" fill="url(#goldH)" stroke="#8f5000" stroke-width="1.5"/>
  <rect x="424" y="344" width="152" height="40" rx="5" fill="url(#goldH)" stroke="#8f5000" stroke-width="2"/>
  <rect x="424" y="344" width="152" height="9" rx="4" fill="#fff0a0" opacity=".5"/>'''
    over = ('<path d="M450,116 C447,172 462,218 490,246" fill="none" stroke="#fffbe6" stroke-width="15" '
            'stroke-linecap="round" opacity=".5" filter="url(#blurS)"/>'
            '<path d="M404,106 Q500,124 596,106" fill="none" stroke="#fff6c8" stroke-width="3" opacity=".7"/>'
            + gleam(500, 94))
    return under, over, (500, 96)


def person(cx, top, s, grad="goldH"):
    """Head + rounded shoulders; top = top of head, s = scale."""
    hr = 46 * s
    hy = top + hr
    by = hy + hr + 14 * s            # gap between head and shoulders
    w = 84 * s
    h = 104 * s
    ry = h * .78                      # rounded, dome-shaped shoulders
    body = (f"M{f(cx - w)},{f(by + h)} L{f(cx - w)},{f(by + ry)} "
            f"A{f(w)},{f(ry)} 0 0 1 {f(cx + w)},{f(by + ry)} L{f(cx + w)},{f(by + h)} Z")
    return (f'<path d="{body}" fill="url(#{grad})" stroke="#8f5000" stroke-width="2.5"/>'
            f'<circle cx="{f(cx)}" cy="{f(hy)}" r="{f(hr)}" fill="url(#{grad})" stroke="#8f5000" stroke-width="2.5"/>')


ICONS = {"trophy": icon_trophy}


def build(spec):
    vb = " ".join(str(v) for v in VB)
    txt = f'font-family="{FONT}" font-weight="900" font-style="italic"'
    under, over, (hx, hy) = ICONS[spec["icon"]]()
    sub, sub_size, sub_len = spec["sub"]
    big, big_size, big_len = spec["big"]
    rib, rib_size, rib_len = spec["ribbon"]
    sub_x = 501 + (10 if sub.endswith("&") else 0)
    big_y = 640 if len(big) <= 4 else 628
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{VB[2]}" height="{VB[3]}" role="img" aria-label="{spec["label"]}">
<defs>
  <radialGradient id="bg" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#0a1a4a" stop-opacity=".95"/><stop offset=".75" stop-color="#071236" stop-opacity=".8"/><stop offset="1" stop-color="#050c26" stop-opacity="0"/></radialGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff2a6"/><stop offset=".35" stop-color="#ffd23c"/><stop offset=".7" stop-color="#e79b06"/><stop offset="1" stop-color="#a45c00"/></linearGradient>
  <linearGradient id="goldH" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#a86200"/><stop offset=".16" stop-color="#f0ac12"/><stop offset=".36" stop-color="#fff0a0"/><stop offset=".52" stop-color="#ffd43e"/><stop offset=".78" stop-color="#e49706"/><stop offset="1" stop-color="#8f5000"/></linearGradient>
  <linearGradient id="goldDim" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a4e00"/><stop offset=".3" stop-color="#d99410"/><stop offset=".55" stop-color="#f2c040"/><stop offset="1" stop-color="#7a4400"/></linearGradient>
  <radialGradient id="globe" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#fff4b4"/><stop offset=".35" stop-color="#ffd23c"/><stop offset=".75" stop-color="#e09206"/><stop offset="1" stop-color="#9a5600"/></radialGradient>
  <radialGradient id="navy" cx="50%" cy="40%" r="70%"><stop offset="0" stop-color="#1c3a8a"/><stop offset="1" stop-color="#07123a"/></radialGradient>
  <linearGradient id="leafG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4b0"/><stop offset=".38" stop-color="#ffd23a"/><stop offset=".72" stop-color="#eaa008"/><stop offset="1" stop-color="#a85e00"/></linearGradient>
  <linearGradient id="silver" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".46" stop-color="#f2f4f8"/><stop offset=".56" stop-color="#bcc3cf"/><stop offset=".8" stop-color="#d3d8e0"/><stop offset="1" stop-color="#9aa3b2"/></linearGradient>
  <linearGradient id="white" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#dfe7f7"/></linearGradient>
  <linearGradient id="red" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff3b30"/><stop offset=".5" stop-color="#e3101c"/><stop offset="1" stop-color="#a00611"/></linearGradient>
  <linearGradient id="redDark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9c0a12"/><stop offset="1" stop-color="#55030a"/></linearGradient>
  <linearGradient id="champ" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffbd0"/><stop offset=".4" stop-color="#ffe14a"/><stop offset=".7" stop-color="#ffc400"/><stop offset="1" stop-color="#f08f00"/></linearGradient>
  <radialGradient id="halo" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffd36a" stop-opacity=".85"/><stop offset=".35" stop-color="#ffa51f" stop-opacity=".45"/><stop offset=".7" stop-color="#ff8a00" stop-opacity=".1"/><stop offset="1" stop-color="#ff8a00" stop-opacity="0"/></radialGradient>
  <radialGradient id="core" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffffff" stop-opacity="1"/><stop offset=".18" stop-color="#fffbe6" stop-opacity=".95"/><stop offset=".45" stop-color="#ffe08a" stop-opacity=".5"/><stop offset=".75" stop-color="#ffb43a" stop-opacity=".15"/><stop offset="1" stop-color="#ffa000" stop-opacity="0"/></radialGradient>
  <filter id="sh" filterUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000"><feDropShadow dx="0" dy="6" stdDeviation="5" flood-color="#000" flood-opacity=".6"/></filter>
  <filter id="blurS" filterUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000"><feGaussianBlur stdDeviation="2.5"/></filter>
  <filter id="blurR" filterUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000"><feGaussianBlur stdDeviation="1.4"/></filter>
  <g id="leaf"><path d="{LEAF}" fill="url(#leafG)" stroke="#9a5600" stroke-width="2.2" stroke-opacity=".7"/><path d="{LEAF_HI}" fill="#fffbe0" opacity=".55"/></g>
  <path id="ribPath" d="M88,812 Q500,756 912,812"/>
</defs>
<circle cx="500" cy="560" r="360" fill="url(#bg)"/>
<g filter="url(#sh)">{branch(97, 236)}{branch(83, -56)}</g>
<ellipse cx="{hx}" cy="{hy}" rx="185" ry="135" fill="url(#halo)"/>
<g filter="url(#sh)">{under}
</g>
{over}
<g filter="url(#sh)">
  <text x="{sub_x}" y="470" text-anchor="middle" {txt} font-size="{sub_size}" textLength="{sub_len}" lengthAdjust="spacingAndGlyphs" fill="url(#white)">{sub.replace("&", "&amp;")}</text>
</g>
<g filter="url(#sh)">
  <text x="499" y="{big_y}" text-anchor="middle" {txt} font-size="{big_size}" textLength="{big_len}" lengthAdjust="spacingAndGlyphs" fill="url(#silver)" stroke="#5b6475" stroke-width="2" paint-order="stroke">{big}</text>
</g>
<g filter="url(#sh)">
  <path d="{star(400, 884, 40)}" fill="url(#gold)" stroke="#9a5600" stroke-width="2"/>
  <path d="{star(498, 884, 40)}" fill="url(#gold)" stroke="#9a5600" stroke-width="2"/>
  <path d="{star(596, 884, 40)}" fill="url(#gold)" stroke="#9a5600" stroke-width="2"/>
</g>
<g filter="url(#sh)">
  <path d="M74,748 L22,742 L46,804 L20,872 L92,866 Z" fill="url(#redDark)" stroke="url(#gold)" stroke-width="6" stroke-linejoin="round"/>
  <path d="M926,748 L978,742 L954,804 L980,872 L908,866 Z" fill="url(#redDark)" stroke="url(#gold)" stroke-width="6" stroke-linejoin="round"/>
  <path d="M52,700 Q500,640 948,700 L960,858 Q500,800 40,858 Z" fill="url(#red)" stroke="url(#gold)" stroke-width="10" stroke-linejoin="round"/>
  <path d="M66,712 Q500,654 934,712" fill="none" stroke="#ff8a7a" stroke-opacity=".55" stroke-width="3"/>
</g>
<g filter="url(#sh)">
  <text {txt} font-size="{rib_size}" fill="url(#champ)" stroke="#7a1a00" stroke-width="3" paint-order="stroke"><textPath href="#ribPath" startOffset="50%" text-anchor="middle" textLength="{rib_len}" lengthAdjust="spacingAndGlyphs">{rib}</textPath></text>
</g>
</svg>'''


# ------------------------------------------------------------------ distinct designs
# Championship keeps the laurel look; the others each get their own shape and colour.

SHARED_DEFS = """
  <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff2a6"/><stop offset=".35" stop-color="#ffd23c"/><stop offset=".7" stop-color="#e79b06"/><stop offset="1" stop-color="#a45c00"/></linearGradient>
  <linearGradient id="goldH" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#a86200"/><stop offset=".16" stop-color="#f0ac12"/><stop offset=".36" stop-color="#fff0a0"/><stop offset=".52" stop-color="#ffd43e"/><stop offset=".78" stop-color="#e49706"/><stop offset="1" stop-color="#8f5000"/></linearGradient>
  <linearGradient id="goldDim" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a4e00"/><stop offset=".3" stop-color="#d99410"/><stop offset=".55" stop-color="#f2c040"/><stop offset="1" stop-color="#7a4400"/></linearGradient>
  <linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".3" stop-color="#dfe5ee"/><stop offset=".5" stop-color="#8c97a8"/><stop offset=".56" stop-color="#5d687b"/><stop offset=".8" stop-color="#d6dce6"/><stop offset="1" stop-color="#f4f6fa"/></linearGradient>
  <linearGradient id="chromeH" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f7f9fc"/><stop offset=".35" stop-color="#9aa5b6"/><stop offset=".55" stop-color="#e9edf3"/><stop offset=".8" stop-color="#6f7a8d"/><stop offset="1" stop-color="#d9dfe8"/></linearGradient>
  <linearGradient id="silver" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".46" stop-color="#f2f4f8"/><stop offset=".56" stop-color="#bcc3cf"/><stop offset=".8" stop-color="#d3d8e0"/><stop offset="1" stop-color="#9aa3b2"/></linearGradient>
  <radialGradient id="navy" cx="50%" cy="35%" r="75%"><stop offset="0" stop-color="#1d3f96"/><stop offset=".6" stop-color="#0b1c52"/><stop offset="1" stop-color="#050d2c"/></radialGradient>
  <radialGradient id="core" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffffff" stop-opacity="1"/><stop offset=".18" stop-color="#fffbe6" stop-opacity=".95"/><stop offset=".45" stop-color="#ffe08a" stop-opacity=".5"/><stop offset=".75" stop-color="#ffb43a" stop-opacity=".15"/><stop offset="1" stop-color="#ffa000" stop-opacity="0"/></radialGradient>
  <filter id="sh" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1200" height="1200"><feDropShadow dx="0" dy="7" stdDeviation="6" flood-color="#000" flood-opacity=".6"/></filter>
  <filter id="blurS" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1200" height="1200"><feGaussianBlur stdDeviation="2.5"/></filter>
  <filter id="blurR" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1200" height="1200"><feGaussianBlur stdDeviation="1.4"/></filter>
  <filter id="glow" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1200" height="1200"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
"""

TXT = f'font-family="{FONT}" font-weight="900" font-style="italic"'


def wrap(label, defs, body):
    vb = " ".join(str(v) for v in VB)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{VB[2]}" height="{VB[3]}" '
            f'role="img" aria-label="{label}"><defs>{SHARED_DEFS}{defs}</defs>{body}</svg>')


def hexagon(cx, cy, r):
    return "M" + " L".join(f"{f(cx + r * math.cos(math.radians(a)))},{f(cy + r * math.sin(math.radians(a)))}"
                           for a in range(0, 360, 60)) + " Z"


def build_networking():
    """Crimson hexagon with chrome frame: gold network of connected people."""
    defs = ('<radialGradient id="crimson" cx="50%" cy="35%" r="70%"><stop offset="0" stop-color="#e3233a"/>'
            '<stop offset=".55" stop-color="#a40d22"/><stop offset="1" stop-color="#560611"/></radialGradient>')
    top, left, right = (500, 268), (322, 452), (678, 452)       # head centres
    sats = [(190, 300), (810, 300), (200, 600), (800, 600), (500, 120)]
    lines = "".join(f'<path d="M{a[0]},{a[1]} L{b[0]},{b[1]}" stroke="url(#gold)" stroke-width="9" stroke-linecap="round"/>'
                    for a, b in [(top, left), (top, right), (left, right)])
    faint = "".join(f'<path d="M{a[0]},{a[1]} L{b[0]},{b[1]}" stroke="#ffd86a" stroke-width="4" opacity=".45"/>'
                    for a, b in [(sats[0], left), (sats[0], top), (sats[1], right), (sats[1], top),
                                 (sats[2], left), (sats[3], right), (sats[4], top)])
    nodes = "".join(f'<circle cx="{x}" cy="{y}" r="13" fill="url(#gold)" stroke="#8f5000" stroke-width="2"/>' for x, y in sats)
    body = (
        f'<g filter="url(#sh)"><path d="{hexagon(500, 500, 452)}" fill="url(#crimson)" stroke="url(#chrome)" stroke-width="34" stroke-linejoin="round"/></g>'
        f'<path d="{hexagon(500, 500, 404)}" fill="none" stroke="url(#gold)" stroke-width="5" stroke-linejoin="round" opacity=".9"/>'
        f'<g>{faint}{nodes}</g>'
        f'<g filter="url(#glow)" opacity=".95">{lines}</g>'
        '<g filter="url(#sh)">'
        + person(left[0], left[1] - 38, .82, "goldDim") + person(right[0], right[1] - 38, .82, "goldDim")
        + person(top[0], top[1] - 44, .95) + '</g>'
        '<path d="M474,250 C476,236 486,228 498,226" fill="none" stroke="#fffbe6" stroke-width="8" stroke-linecap="round" opacity=".6" filter="url(#blurS)"/>'
        + gleam(548, 226, .65) +
        f'<text x="500" y="748" text-anchor="middle" {TXT} font-size="96" textLength="520" lengthAdjust="spacingAndGlyphs" fill="url(#silver)" stroke="#4a0610" stroke-width="3" paint-order="stroke" filter="url(#sh)">NETWORKING</text>'
        f'<text x="500" y="822" text-anchor="middle" {TXT} font-size="48" textLength="390" lengthAdjust="spacingAndGlyphs" fill="url(#gold)" filter="url(#sh)">INDUSTRY LEADERS</text>')
    return wrap(EMBLEMS["networking"]["label"], defs, body)


BUILDERS = {
    "championship": lambda: build(EMBLEMS["championship"]),
    "networking": build_networking,
}


FONT_CSS = "https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@1,900&display=block"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

PAGE = '''<!DOCTYPE html><html><head><meta charset="utf-8">
<style>@font-face{{font-family:'Montserrat';font-style:italic;font-weight:900;src:url("{font}") format("woff2")}}
html,body{{margin:0;background:transparent}}svg{{display:block;width:{w}px;height:{h}px}}</style>
</head><body>{svg}</body></html>'''


def fetch_font(workdir):
    """Download Montserrat Black Italic (latin) so the render never races the font load."""
    import re
    css = subprocess.run(["curl", "-sf", "-A", UA, FONT_CSS], check=True, capture_output=True, text=True).stdout
    # the latin block is the one whose unicode-range starts at U+0000
    m = re.search(r"src: url\((https://[^)]+\.woff2)\)[^}]*unicode-range: U\+0000-00FF", css)
    if not m:
        sys.exit("could not find the latin Montserrat font in Google Fonts CSS")
    dest = workdir / "montserrat-900-italic.woff2"
    subprocess.run(["curl", "-sf", "-o", str(dest), m.group(1)], check=True)
    return dest


def render_png(name, svg, workdir, font, out_dir=OUT_DIR):
    from PIL import Image  # pillow, for the downscale
    w, h = VB[2], VB[3]
    html = workdir / f"{name}.html"
    import base64
    font_uri = "data:font/woff2;base64," + base64.b64encode(font.read_bytes()).decode()
    html.write_text(PAGE.format(svg=svg, w=w, h=h, font=font_uri), encoding="utf-8")
    shot = workdir / f"{name}-full.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--user-data-dir={workdir / 'profile'}", "--no-first-run",
                    "--default-background-color=00000000", f"--window-size={w},{h}",
                    "--virtual-time-budget=8000", f"--screenshot={shot}", html.as_uri()],
                   check=True, capture_output=True, timeout=120)
    im = Image.open(shot).convert("RGBA").crop((0, 0, w, h))
    out_h = round(PNG_W * h / w)
    im = im.resize((PNG_W, out_h), Image.LANCZOS)
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / f"{name}.png"
    im.save(dest, optimize=True)
    print("wrote", dest, f"{PNG_W}x{out_h}", f"{dest.stat().st_size // 1024} KB")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "png":
        out_dir = pathlib.Path(sys.argv[2]) if len(sys.argv) >= 3 else OUT_DIR
        work = pathlib.Path(tempfile.mkdtemp(prefix="emblems-"))
        try:
            font = fetch_font(work)
            for name, make in BUILDERS.items():
                render_png(name, make(), work, font, out_dir)
        finally:
            shutil.rmtree(work, ignore_errors=True)
    elif len(sys.argv) >= 3 and sys.argv[1] == "svg":
        out = pathlib.Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
        for name, make in BUILDERS.items():
            (out / f"{name}.svg").write_text(make(), encoding="utf-8")
            print("wrote", out / f"{name}.svg")
    else:
        sys.exit(__doc__)
