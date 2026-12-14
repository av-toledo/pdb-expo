#!/usr/bin/env python3
"""International PDR Championship emblem (hand-built vector, not AI).

Matches the PDB Expo poster emblem: gold trophy on top, glossy gold laurel
wreath, white "INTERNATIONAL", big silver "PDR", arched red ribbon with gold
"CHAMPIONSHIP", three gold stars. No sparkle/gleam effects.

Coordinates are a 1000-unit grid laid over the poster emblem.

Usage:
  python3 tools/gen_emblem.py site              # inject inline SVG into index.html
  python3 tools/gen_emblem.py preview OUT.svg   # standalone file for review

Site mode inlines the SVG (between the emblem:start/end markers) so the
lettering uses the page's web fonts (Montserrat Black Italic, loaded in
index.html with only the letters needed). All ids are prefixed "em-".
"""
import math
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
P = "em-"
FONT = "'Montserrat', 'Arial Black', sans-serif"
VB = (8, 4, 984, 986)          # crop: x, y, w, h (top room for the trophy gleam)

# wreath
WX, WY, WR = 497, 578, 392
LEAF = "M0,0 C18,-34 74,-38 112,0 C74,38 18,34 0,0 Z"          # almond leaf, points along +x
LEAF_HI = "M10,-4 C30,-26 72,-28 102,-2 C72,-12 34,-12 10,-4 Z"    # glossy highlight on upper half


def f(v):
    return f"{v:.1f}"


def wpt(theta, r=WR):
    t = math.radians(theta)
    return WX + r * math.cos(t), WY + r * math.sin(t)


def branch(start, end):
    """Laurel branch along the wreath circle from start to end angle (deg)."""
    step = 1 if end > start else -1
    pts = [wpt(start + (end - start) * i / 90) for i in range(91)]
    d = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
    stem = f'<path d="{d}" fill="none" stroke="url(#{P}gold)" stroke-width="9" stroke-linecap="round"/>'
    n = 13
    inner, outer = [], []
    for i in range(n):
        fr = i / (n - 1)
        th = start + (end - start) * (0.03 + 0.93 * fr)
        tang = th + 90 * step                       # direction toward the tip
        x, y = wpt(th)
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


def leaf(x, y, ang, sc):
    return (f'<use href="#{P}leaf" transform="translate({f(x)},{f(y)}) rotate({f(ang)}) scale({sc:.3f})"/>')


def star(cx, cy, r, rot=-90):
    p = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.44
        a = math.radians(rot + i * 36)
        p.append(f"{f(cx + rr * math.cos(a))},{f(cy + rr * math.sin(a))}")
    return "M" + " L".join(p) + " Z"


# Light rays fanning out of the trophy cup: (angle deg, length, base width, opacity)
RAYS = [(-90, 96, 7, .8), (-62, 84, 5, .6), (-118, 84, 5, .6), (-38, 70, 4, .45),
        (-142, 70, 4, .45), (-14, 104, 5, .55), (-166, 104, 5, .55), (-76, 58, 3, .4),
        (-104, 58, 3, .4), (-26, 48, 3, .35), (-154, 48, 3, .35), (-50, 40, 2.5, .3),
        (-130, 40, 2.5, .3)]


def rays(cx, cy):
    """Thin tapered rays from cx,cy (soft lens-flare look)."""
    out = []
    for ang, ln, w, op in RAYS:
        a = math.radians(ang)
        px, py = -math.sin(a) * w / 2, math.cos(a) * w / 2
        tx, ty = cx + math.cos(a) * ln, cy + math.sin(a) * ln
        out.append(f'<path d="M{f(cx + px)},{f(cy + py)} L{f(tx)},{f(ty)} L{f(cx - px)},{f(cy - py)} Z" fill="#fff8de" opacity="{op}"/>')
    return "".join(out)


def build(mode):
    vb = " ".join(str(v) for v in VB)
    cls = ' class="feat-emblem"' if mode == "site" else f' width="{VB[2]}" height="{VB[3]}"'
    txt = f'font-family="{FONT}" font-weight="900" font-style="italic"'
    return f'''<svg{cls} xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="International PDR Championship">
<defs>
  <radialGradient id="{P}bg" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#0a1a4a" stop-opacity=".95"/><stop offset=".75" stop-color="#071236" stop-opacity=".8"/><stop offset="1" stop-color="#050c26" stop-opacity="0"/></radialGradient>
  <linearGradient id="{P}gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff2a6"/><stop offset=".35" stop-color="#ffd23c"/><stop offset=".7" stop-color="#e79b06"/><stop offset="1" stop-color="#a45c00"/></linearGradient>
  <linearGradient id="{P}goldH" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#a86200"/><stop offset=".16" stop-color="#f0ac12"/><stop offset=".36" stop-color="#fff0a0"/><stop offset=".52" stop-color="#ffd43e"/><stop offset=".78" stop-color="#e49706"/><stop offset="1" stop-color="#8f5000"/></linearGradient>
  <linearGradient id="{P}leafG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4b0"/><stop offset=".38" stop-color="#ffd23a"/><stop offset=".72" stop-color="#eaa008"/><stop offset="1" stop-color="#a85e00"/></linearGradient>
  <linearGradient id="{P}silver" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".46" stop-color="#f2f4f8"/><stop offset=".56" stop-color="#bcc3cf"/><stop offset=".8" stop-color="#d3d8e0"/><stop offset="1" stop-color="#9aa3b2"/></linearGradient>
  <linearGradient id="{P}white" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#dfe7f7"/></linearGradient>
  <linearGradient id="{P}red" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff3b30"/><stop offset=".5" stop-color="#e3101c"/><stop offset="1" stop-color="#a00611"/></linearGradient>
  <linearGradient id="{P}redDark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9c0a12"/><stop offset="1" stop-color="#55030a"/></linearGradient>
  <linearGradient id="{P}champ" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fffbd0"/><stop offset=".4" stop-color="#ffe14a"/><stop offset=".7" stop-color="#ffc400"/><stop offset="1" stop-color="#f08f00"/></linearGradient>
  <filter id="{P}sh" filterUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000"><feDropShadow dx="0" dy="6" stdDeviation="5" flood-color="#000" flood-opacity=".6"/></filter>
  <radialGradient id="{P}halo" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffd36a" stop-opacity=".85"/><stop offset=".35" stop-color="#ffa51f" stop-opacity=".45"/><stop offset=".7" stop-color="#ff8a00" stop-opacity=".1"/><stop offset="1" stop-color="#ff8a00" stop-opacity="0"/></radialGradient>
  <radialGradient id="{P}core" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffffff" stop-opacity="1"/><stop offset=".18" stop-color="#fffbe6" stop-opacity=".95"/><stop offset=".45" stop-color="#ffe08a" stop-opacity=".5"/><stop offset=".75" stop-color="#ffb43a" stop-opacity=".15"/><stop offset="1" stop-color="#ffa000" stop-opacity="0"/></radialGradient>
  <filter id="{P}blurR" filterUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000"><feGaussianBlur stdDeviation="1.4"/></filter>
  <filter id="{P}blur" filterUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="{P}blurS" filterUnits="userSpaceOnUse" x="0" y="0" width="1000" height="1000"><feGaussianBlur stdDeviation="2.5"/></filter>
  <g id="{P}leaf"><path d="{LEAF}" fill="url(#{P}leafG)" stroke="#9a5600" stroke-width="2.2" stroke-opacity=".7"/><path d="{LEAF_HI}" fill="#fffbe0" opacity=".55"/></g>
  <path id="{P}champPath" d="M88,812 Q500,756 912,812"/>
</defs>

<circle cx="500" cy="560" r="360" fill="url(#{P}bg)"/>

<!-- laurel wreath -->
<g filter="url(#{P}sh)">
  {branch(97, 236)}
  {branch(83, -56)}
</g>

<!-- trophy gleam: warm light behind the cup -->
<ellipse cx="500" cy="96" rx="185" ry="135" fill="url(#{P}halo)"/>
<!-- trophy -->
<g filter="url(#{P}sh)">
  <path d="M410,112 C352,96 322,112 330,150 C338,196 384,236 436,262" fill="none" stroke="url(#{P}goldH)" stroke-width="15" stroke-linecap="round"/>
  <path d="M590,112 C648,96 678,112 670,150 C662,196 616,236 564,262" fill="none" stroke="url(#{P}goldH)" stroke-width="15" stroke-linecap="round"/>
  <circle cx="438" cy="266" r="8" fill="url(#{P}gold)"/>
  <circle cx="562" cy="266" r="8" fill="url(#{P}gold)"/>
  <path d="M400,100 H600 C600,196 560,254 500,264 C440,254 400,196 400,100 Z" fill="url(#{P}goldH)" stroke="#8f5000" stroke-width="2"/>
  <ellipse cx="500" cy="100" rx="100" ry="15" fill="url(#{P}gold)" stroke="#8f5000" stroke-width="2"/>
  <ellipse cx="500" cy="101" rx="88" ry="8" fill="#9a5a00" opacity=".55"/>
  <path d="M486,262 H514 L510,298 H490 Z" fill="url(#{P}goldH)"/>
  <ellipse cx="500" cy="300" rx="24" ry="9" fill="url(#{P}gold)" stroke="#8f5000" stroke-width="1.5"/>
  <path d="M484,306 H516 C520,326 538,338 562,344 H438 C462,338 480,326 484,306 Z" fill="url(#{P}goldH)" stroke="#8f5000" stroke-width="1.5"/>
  <rect x="424" y="344" width="152" height="40" rx="5" fill="url(#{P}goldH)" stroke="#8f5000" stroke-width="2"/>
  <rect x="424" y="344" width="152" height="9" rx="4" fill="#fff0a0" opacity=".5"/>
</g>

<!-- trophy gleam: shine on the cup, light glowing out of its mouth -->
<path d="M450,116 C447,172 462,218 490,246" fill="none" stroke="#fffbe6" stroke-width="15" stroke-linecap="round" opacity=".5" filter="url(#{P}blurS)"/>
<path d="M404,106 Q500,124 596,106" fill="none" stroke="#fff6c8" stroke-width="3" opacity=".7"/>
<g filter="url(#{P}blurR)">{rays(500, 94)}</g>
<ellipse cx="500" cy="92" rx="98" ry="80" fill="url(#{P}core)"/>
<circle cx="500" cy="94" r="12" fill="#ffffff" filter="url(#{P}blurS)"/>
<!-- INTERNATIONAL -->
<g filter="url(#{P}sh)">
  <text x="501" y="470" text-anchor="middle" {txt} font-size="84" textLength="556" lengthAdjust="spacingAndGlyphs" fill="url(#{P}white)">INTERNATIONAL</text>
</g>

<!-- PDR -->
<g filter="url(#{P}sh)">
  <text x="499" y="640" text-anchor="middle" {txt} font-size="196" textLength="540" lengthAdjust="spacingAndGlyphs" fill="url(#{P}silver)" stroke="#5b6475" stroke-width="2" paint-order="stroke">PDR</text>
</g>

<!-- stars -->
<g filter="url(#{P}sh)">
  <path d="{star(400, 884, 40)}" fill="url(#{P}gold)" stroke="#9a5600" stroke-width="2"/>
  <path d="{star(498, 884, 40)}" fill="url(#{P}gold)" stroke="#9a5600" stroke-width="2"/>
  <path d="{star(596, 884, 40)}" fill="url(#{P}gold)" stroke="#9a5600" stroke-width="2"/>
</g>

<!-- ribbon -->
<g filter="url(#{P}sh)">
  <path d="M74,748 L22,742 L46,804 L20,872 L92,866 Z" fill="url(#{P}redDark)" stroke="url(#{P}gold)" stroke-width="6" stroke-linejoin="round"/>
  <path d="M926,748 L978,742 L954,804 L980,872 L908,866 Z" fill="url(#{P}redDark)" stroke="url(#{P}gold)" stroke-width="6" stroke-linejoin="round"/>
  <path d="M52,700 Q500,640 948,700 L960,858 Q500,800 40,858 Z" fill="url(#{P}red)" stroke="url(#{P}gold)" stroke-width="10" stroke-linejoin="round"/>
  <path d="M66,712 Q500,654 934,712" fill="none" stroke="#ff8a7a" stroke-opacity=".55" stroke-width="3"/>
</g>
<g filter="url(#{P}sh)">
  <text {txt} font-size="128" fill="url(#{P}champ)" stroke="#7a1a00" stroke-width="3" paint-order="stroke"><textPath href="#{P}champPath" startOffset="50%" text-anchor="middle" textLength="826" lengthAdjust="spacingAndGlyphs">CHAMPIONSHIP</textPath></text>
</g>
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
