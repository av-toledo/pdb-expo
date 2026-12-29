#!/usr/bin/env python3
"""Build the translated copies of the site (zh-hans/, zh-hant/, ja/) from the English pages.

    python3 tools/build_i18n.py            write the translated pages
    python3 tools/build_i18n.py --keys     list every English string as JSON
    python3 tools/build_i18n.py --check    report strings with no translation

The English pages at the top level are the only ones to edit by hand. Translations live in
i18n/<lang>.json as {"English": "translation"}. Inline tags appear as <1>...</1> or <1/>, and a
translation may reorder them but must keep each one. Untranslated strings stay in English.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = 'https://pdbexpo.com/'
LANGS = {'zh-hans': 'zh-Hans', 'zh-hant': 'zh-Hant', 'ja': 'ja'}
# folder, html lang, name in the menu, short label on the button
MENU = [('', 'en', 'English', 'EN'), ('zh-hans', 'zh-Hans', '简体中文', '简体'),
        ('zh-hant', 'zh-Hant', '繁體中文', '繁體'), ('ja', 'ja', '日本語', '日本語')]
SWITCH = re.compile(r'\n *<!-- lang-switch -->.*?<!-- /lang-switch -->', re.S)
ALTS = re.compile(r'\n<!-- alternates -->.*?<!-- /alternates -->', re.S)
INLINE = {'span', 'b', 'i', 'em', 'strong', 'a', 'small', 'br', 'sup'}
TOKEN = re.compile(r'<!--.*?-->|<(script|style|svg)\b.*?</\1>|<[^>]+>|[^<]+', re.S)
TAGNAME = re.compile(r'</?([a-zA-Z0-9]+)')
ATTR = re.compile(r'\b(alt|placeholder|aria-label|content)="([^"]*)"')
WORDY = re.compile(r'[A-Za-z]{2}')


def is_inline(tok):
    if not tok.startswith('<') or tok.startswith('<!'):
        return False
    m = TAGNAME.match(tok)
    return bool(m) and m.group(1).lower() in INLINE


def wordy(toks):
    return any(not t.startswith('<') and WORDY.search(re.sub(r'&\w+;', '', t)) for t in toks)


def peel(run):
    """Split a run into (before, core, after), dropping wrappers and empty tags at both ends."""
    a, b = 0, len(run)
    def match(i):
        depth = 0
        for j in range(i, b):
            t = run[j]
            if t.startswith('<') and not t.startswith('<!') and not t.lower().startswith(('<br', '<svg')):
                depth += -1 if t.startswith('</') else 1
                if depth == 0:
                    return j
        return None
    changed = True
    while changed and a < b:
        changed = False
        if not run[a].startswith('<'):
            if not run[a].strip():
                a += 1; changed = True; continue
        elif not run[a].startswith('</'):
            if run[a].lower().startswith(('<br', '<svg', '<!')):
                a += 1; changed = True; continue
            j = match(a)
            if j is not None and not wordy(run[a:j + 1]):
                a = j + 1; changed = True; continue
            if j is not None and not wordy(run[j + 1:b]):
                b = j; a += 1; changed = True; continue
        if a < b and not run[b - 1].startswith('<') and not run[b - 1].strip():
            b -= 1; changed = True; continue
        if a < b and run[b - 1].startswith('</'):          # trailing empty element, e.g. the arrow
            for k in range(b - 2, a, -1):
                if run[k].startswith('<') and not run[k].startswith('</') and match(k) == b - 1:
                    if not wordy(run[k:b]):
                        b = k; changed = True
                    break
    return run[:a], run[a:b], run[b:]


def encode(core):
    """Tokens -> key text with numbered placeholders, plus the tags they stand for."""
    out, tags, stack, n = [], {}, [], 0
    for t in core:
        if not t.startswith('<'):
            out.append(t)
        elif t.startswith('</'):
            k = stack.pop(); tags['</%d>' % k] = t; out.append('</%d>' % k)
        elif t.lower().startswith(('<br', '<svg', '<!')):
            n += 1; tags['<%d/>' % n] = t; out.append('<%d/>' % n)
        else:
            n += 1; stack.append(n); tags['<%d>' % n] = t; out.append('<%d>' % n)
    return re.sub(r'\s+', ' ', ''.join(out)).strip(), tags


def translate(html, look):
    """look(key) -> translated text or None."""
    toks = [m.group(0) for m in TOKEN.finditer(html)]
    out, run = [], []
    def flush():
        if run and wordy(run):
            pre, core, post = peel(run)
            key, tags = encode(core)
            new = look(key)
            if new is not None:
                missing = [p for p in tags if new.count(p) != 1]
                if missing:
                    raise SystemExit('placeholder %s missing in translation of: %s' % (missing, key))
                for p, t in tags.items():
                    new = new.replace(p, t)
                lead = re.match(r'\s*', core[0]).group(0) if core and not core[0].startswith('<') else ''
                tail = re.search(r'\s*$', core[-1]).group(0) if core and not core[-1].startswith('<') else ''
                out.extend(pre + [lead + new + tail] + post)
            else:
                out.extend(run)
        else:
            out.extend(run)
        run.clear()
    def attrs(tok):
        def rep(m):
            if m.group(1) == 'content' and 'name="description"' not in tok:
                return m.group(0)
            if not WORDY.search(m.group(2)):
                return m.group(0)
            new = look(m.group(2))
            return m.group(0) if new is None else '%s="%s"' % (m.group(1), new)
        return ATTR.sub(rep, tok)
    for t in toks:
        if not t.startswith('<') or is_inline(t) or t.startswith('<svg'):
            run.append(attrs(t) if t.startswith('<') and not t.startswith('<svg') else t)
        else:
            flush()
            out.append(t if t.startswith(('<!', '<script', '<style')) else attrs(t))
    flush()
    return ''.join(out)


def pages():
    return sorted(ROOT.glob('*.html'))


def bare(p):
    """English page without the generated language menu."""
    return ALTS.sub('', SWITCH.sub('', p.read_text()))


def public(folder, page):
    """Address the live site answers on, without a redirect."""
    stem = page[:-5]
    return BASE + (folder + '/' if folder else '') + ('' if stem == 'index' else stem)


# Pages left out of the sitemap while pdbexpo.com hides them (the GitHub preview still shows them).
# The page itself is hidden in css/styles.css and js/main.js, and _redirects sends its address home.
HIDDEN = {'championships.html'}


def sitemap():
    rows = []
    for p in pages():
        if p.name in HIDDEN:
            continue
        alts = ''.join('<xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (code, public(f, p.name)) for f, code, _, _ in MENU)
        rows += ['<url><loc>%s</loc>%s</url>' % (public(f, p.name), alts) for f, _, _, _ in MENU]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(rows) + '\n</urlset>\n')


def add_menu(html, folder, page):
    up = '../' if folder else ''
    # the home page is linked as a folder, so it has one address (pdbexpo.com/, not /index.html)
    url = lambda f: (up + (f + '/' if f else '') + ('' if page == 'index.html' else page)) or './'
    short = next(m[3] for m in MENU if m[0] == folder)
    items = ''.join('\n        <a href="%s" lang="%s" hreflang="%s"%s>%s</a>' % (
        url(f), code, code, ' aria-current="true"' if f == folder else '', name) for f, code, name, _ in MENU)
    menu = ('\n    <!-- lang-switch --><details class="lang">'
            '<summary aria-label="Language / 语言 / 語言 / 言語"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/>'
            '<path d="M3 12h18M12 3c2.6 2.6 3.8 5.6 3.8 9s-1.2 6.4-3.8 9c-2.6-2.6-3.8-5.6-3.8-9S9.4 5.6 12 3z"/></svg><span>%s</span></summary>'
            '\n      <div class="lang-menu">%s\n      </div></details><!-- /lang-switch -->' % (short, items))
    title = re.search(r'<title>(.*?)</title>', html).group(1)
    desc = re.search(r'<meta name="description" content="([^"]*)"', html).group(1)
    alts = ('\n<!-- alternates --><link rel="canonical" href="%s">\n' % public(folder, page)
            + ''.join('<link rel="alternate" hreflang="%s" href="%s">\n' % (code, public(f, page)) for f, code, _, _ in MENU)
            + '<link rel="alternate" hreflang="x-default" href="%s">\n' % public('', page)
            + '<meta property="og:type" content="website">\n<meta property="og:site_name" content="PDB Expo">\n'
            + '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n' % (title, desc)
            + '<meta property="og:url" content="%s">\n<meta property="og:image" content="%sassets/share.jpg">\n' % (public(folder, page), BASE)
            + '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            + '<meta name="twitter:card" content="summary_large_image"><!-- /alternates -->')
    html, a = re.subn(r'(\n    <button class="hamburger")', lambda m: menu + m.group(1), html, count=1)
    html, b = re.subn(r'(</title>)', lambda m: m.group(1) + alts, html, count=1)
    assert a == b == 1, page
    return html


def keys():
    found = {}
    for p in pages():
        translate(bare(p), lambda k: found.setdefault(k, []).append(p.stem))
    return found


def localise(html, folder, code):
    html = html.replace('<html lang="en">', '<html lang="%s">' % code)
    html = re.sub(r'\b(href|src)="(css|js|assets)/', r'\1="../\2/', html)
    return html


def main():
    if '--keys' in sys.argv:
        print(json.dumps(keys(), ensure_ascii=False, indent=0)); return
    for folder, code in LANGS.items():
        table = json.loads((ROOT / 'i18n' / (folder + '.json')).read_text())
        missing = [k for k in keys() if k not in table]
        for k in missing:
            print('%s: no translation: %s' % (folder, k))
        if '--check' in sys.argv:
            continue
        (ROOT / folder).mkdir(exist_ok=True)
        for p in pages():
            html = localise(translate(bare(p), table.get), folder, code)
            (ROOT / folder / p.name).write_text(add_menu(html, folder, p.name))
        print('%s: %d pages, %d untranslated' % (folder, len(pages()), len(missing)))
    if '--check' not in sys.argv:
        for p in pages():
            p.write_text(add_menu(bare(p), '', p.name))
        (ROOT / 'sitemap.xml').write_text(sitemap())


if __name__ == '__main__':
    main()
