#!/usr/bin/env python3
"""International PDR Championship emblem (hand-built vector, not AI).

Premium "seal" style: brushed-gold laurel and trophy, fine gold rings,
chrome "PDR", deep crimson ribbon, three gold stars.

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

CX, CY, R = 320, 330, 210
LEAF = "M0,0 C11,-7.5 29,-8.5 45,0 C29,8.5 11,7.5 0,0 Z"
RIB = "M5,0 L38,0"

STYLES = {
    # font stack, INTERNATIONAL (size, spacing), PDR (size, spacing, baseline), CHAMPIONSHIP (size, spacing)
    "site": dict(font="'Oswald', 'Arial Narrow', sans-serif", intl=(34, 5), pdr=(132, 8, 380), champ=(33, 4)),
    "preview": dict(font="'DIN Condensed', 'Oswald', 'Arial Narrow', sans-serif", intl=(40, 7), pdr=(158, 10, 382), champ=(40, 6)),
}


def f(v):
    return f"{v:.2f}"


def pt(theta, r=R):
    t = math.radians(theta)
    return CX + r * math.cos(t), CY + r * math.sin(t)


def branch(P, start, end):
    step = 1 if end > start else -1
    pts = [pt(start + (end - start) * i / 80) for i in range(81)]
    d = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
    stem = f'<path d="{d}" fill="none" stroke="url(#{P}stem)" stroke-width="3.6" stroke-linecap="round"/>'
    n = 23
    inner, outer = [], []
    for i in range(n):
        fr = i / (n - 1)
        th = start + (end - start) * (0.05 + 0.9 * fr)
        x, y = pt(th)
        tang = th + 90 * step
        s = 1.06 - 0.44 * fr
        for ang, sc, bucket in ((tang + 38 * step, s * 0.84, inner), (tang - 36 * step, s, outer)):
            bucket.append(f'<use href="#{P}lfg" transform="translate({f(x)},{f(y)}) rotate({f(ang)}) scale({f(sc)})"/>')
    x, y = pt(end)
    outer.append(f'<use href="#{P}lf" transform="translate({f(x)},{f(y)}) rotate({f(end + 90 * step)}) scale(.66)"/>')
    return "".join(inner) + stem + "".join(outer)


def star(cx, cy, r, rot=-90):
    p = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.42
        a = math.radians(rot + i * 36)
        p.append(f"{f(cx + rr * math.cos(a))},{f(cy + rr * math.sin(a))}")
    return "M" + " L".join(p) + " Z"


def build(mode):
    st = STYLES[mode]
    P = "em-"
    font = st["font"]
    isz, isp = st["intl"]
    psz, psp, pby = st["pdr"]
    csz, csp = st["champ"]
    # tight crop around the artwork (trophy top .. laurel bottom)
    vb = "74 28 492 534"
    head = (f'<svg class="feat-emblem" xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" '
            f'aria-label="International PDR Championship">' if mode == "site" else
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="492" height="534" role="img" '
            f'aria-label="International PDR Championship">')
    return f'''{head}
<defs>
  <radialGradient id="{P}disc" cx="50%" cy="40%" r="62%"><stop offset="0" stop-color="#16306e"/><stop offset=".55" stop-color="#0b1a42"/><stop offset="1" stop-color="#050b1f"/></radialGradient>
  <radialGradient id="{P}glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#f3d27a" stop-opacity=".42"/><stop offset=".5" stop-color="#d9a640" stop-opacity=".12"/><stop offset="1" stop-color="#d9a640" stop-opacity="0"/></radialGradient>
  <linearGradient id="{P}leaf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbeec0"/><stop offset=".3" stop-color="#e3bd5c"/><stop offset=".62" stop-color="#b08423"/><stop offset="1" stop-color="#5f420c"/></linearGradient>
  <linearGradient id="{P}stem" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e9cd7a"/><stop offset=".5" stop-color="#9c7219"/><stop offset="1" stop-color="#e0bc5e"/></linearGradient>
  <linearGradient id="{P}gold" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5c3d07"/><stop offset=".12" stop-color="#b38722"/><stop offset=".3" stop-color="#f6e2a2"/><stop offset=".45" stop-color="#d4a63c"/><stop offset=".6" stop-color="#8d6415"/><stop offset=".78" stop-color="#e5c46a"/><stop offset="1" stop-color="#644509"/></linearGradient>
  <linearGradient id="{P}goldV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f8e6ad"/><stop offset=".5" stop-color="#cf9f36"/><stop offset="1" stop-color="#7a5510"/></linearGradient>
  <linearGradient id="{P}ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f3dc95"/><stop offset=".35" stop-color="#a77b1e"/><stop offset=".65" stop-color="#e8c873"/><stop offset="1" stop-color="#7d5812"/></linearGradient>
  <linearGradient id="{P}chrome" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbfcfe"/><stop offset=".36" stop-color="#d6dce6"/><stop offset=".5" stop-color="#8e99aa"/><stop offset=".52" stop-color="#4c566a"/><stop offset=".76" stop-color="#c4ccd8"/><stop offset="1" stop-color="#eef1f6"/></linearGradient>
  <linearGradient id="{P}crimson" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c41f31"/><stop offset=".5" stop-color="#931322"/><stop offset="1" stop-color="#5a0a14"/></linearGradient>
  <linearGradient id="{P}crimsonDark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7f101c"/><stop offset="1" stop-color="#3e050c"/></linearGradient>
  <linearGradient id="{P}champ" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbefc4"/><stop offset=".5" stop-color="#e3bb57"/><stop offset="1" stop-color="#a87b1c"/></linearGradient>
  <linearGradient id="{P}base" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2f3a"/><stop offset="1" stop-color="#0c0e13"/></linearGradient>
  <filter id="{P}shadow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#000" flood-opacity=".45"/></filter>
  <path id="{P}lf" d="{LEAF}" fill="url(#{P}leaf)" stroke="#4d3406" stroke-opacity=".55" stroke-width=".7" vector-effect="non-scaling-stroke"/>
  <g id="{P}lfg"><use href="#{P}lf"/><path d="{RIB}" fill="none" stroke="#7a5410" stroke-opacity=".5" stroke-width=".6" vector-effect="non-scaling-stroke"/></g>
  <path id="{P}ribbonText" d="M150,440 Q320,452 490,440"/>
</defs>
<circle cx="{CX}" cy="{CY}" r="184" fill="url(#{P}disc)"/>
<circle cx="{CX}" cy="{CY}" r="184" fill="none" stroke="url(#{P}ring)" stroke-width="3"/>
<circle cx="{CX}" cy="{CY}" r="174" fill="none" stroke="url(#{P}ring)" stroke-width="1" stroke-opacity=".6"/>
<circle cx="320" cy="112" r="110" fill="url(#{P}glow)"/>
<g filter="url(#{P}shadow)">
  {branch(P, 97, 240)}
  {branch(P, 83, -60)}
  <ellipse cx="320" cy="540" rx="9" ry="6" fill="url(#{P}goldV)" stroke="#4d3406" stroke-opacity=".6" stroke-width=".8"/>
</g>
<g filter="url(#{P}shadow)">
  <path d="M269,68 C240,66 238,104 268,114" fill="none" stroke="url(#{P}goldV)" stroke-width="6" stroke-linecap="round"/>
  <path d="M371,68 C400,66 402,104 372,114" fill="none" stroke="url(#{P}goldV)" stroke-width="6" stroke-linecap="round"/>
  <path d="M266,58 H374 C374,114 353,144 320,150 C287,144 266,114 266,58 Z" fill="url(#{P}gold)" stroke="#4d3406" stroke-opacity=".7" stroke-width="1"/>
  <path d="M286,70 C288,104 298,128 310,139" fill="none" stroke="#fff8dc" stroke-opacity=".35" stroke-width="3" stroke-linecap="round"/>
  <ellipse cx="320" cy="58" rx="55" ry="8" fill="url(#{P}goldV)" stroke="#4d3406" stroke-opacity=".7" stroke-width="1"/>
  <ellipse cx="320" cy="58" rx="47" ry="4.5" fill="#4d3406" opacity=".5"/>
  <path d="M313,149 H327 L325,170 H315 Z" fill="url(#{P}gold)"/>
  <ellipse cx="320" cy="172" rx="13" ry="4.5" fill="url(#{P}goldV)"/>
  <path d="M302,175 H338 L344,188 H296 Z" fill="url(#{P}gold)"/>
  <rect x="286" y="188" width="68" height="22" rx="2" fill="url(#{P}base)"/>
  <rect x="300" y="195" width="40" height="8" rx="1" fill="url(#{P}gold)" opacity=".9"/>
</g>
<text x="320" y="258" text-anchor="middle" font-family="{font}" font-weight="700" font-size="{isz}" letter-spacing="{isp}" fill="#eef1f7" stroke="none" filter="url(#{P}shadow)">INTERNATIONAL</text>
<text x="{320 + psp / 2}" y="{pby}" text-anchor="middle" font-family="{font}" font-weight="700" font-size="{psz}" letter-spacing="{psp}" fill="url(#{P}chrome)" stroke="#0a1330" stroke-width="2" paint-order="stroke" filter="url(#{P}shadow)">PDR</text>
<path d="{star(290, 486, 9)}" fill="url(#{P}goldV)"/>
<path d="{star(320, 488, 11.5)}" fill="url(#{P}goldV)"/>
<path d="{star(350, 486, 9)}" fill="url(#{P}goldV)"/>
<g filter="url(#{P}shadow)">
  <path d="M146,404 L82,407 L101,431 L80,456 L146,459 Z" fill="url(#{P}crimsonDark)" stroke="#d4a63c" stroke-width="1.4" stroke-linejoin="round"/>
  <path d="M494,404 L558,407 L539,431 L560,456 L494,459 Z" fill="url(#{P}crimsonDark)" stroke="#d4a63c" stroke-width="1.4" stroke-linejoin="round"/>
  <path d="M128,448 L146,459 L146,446 Z" fill="#2c0307"/>
  <path d="M512,448 L494,459 L494,446 Z" fill="#2c0307"/>
  <path d="M128,398 Q320,412 512,398 L512,448 Q320,462 128,448 Z" fill="url(#{P}crimson)" stroke="#d4a63c" stroke-width="1.6" stroke-linejoin="round"/>
  <path d="M134,403 Q320,416 506,403" fill="none" stroke="#e8c873" stroke-opacity=".5" stroke-width=".8"/>
  <path d="M134,443 Q320,457 506,443" fill="none" stroke="#e8c873" stroke-opacity=".5" stroke-width=".8"/>
</g>
<text font-family="{font}" font-weight="700" font-size="{csz}" letter-spacing="{csp}" fill="url(#{P}champ)" stroke="none"><textPath href="#{P}ribbonText" startOffset="50%" text-anchor="middle">CHAMPIONSHIP</textPath></text>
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
