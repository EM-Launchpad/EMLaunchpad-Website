# Bouwt "Gratis Demo.html" (+ en/, fr/) opnieuw op: één vraag per scherm, met een vloeiende overgang,
# voortgangsbalk, terugknop en een bedankscherm met de agenda. De antwoorden gaan naar /api/demo (worker/demo.js),
# dat het contact in ons platform aanmaakt of bijwerkt. De vragenlijst van ons platform blijft onderaan als terugval.
# De <head> (laadscript, fonts-preload, #business-blok, canonical, hreflang) komt uit het bestaande bestand;
# de inhoud komt uit <taal>.json + body.py (sjabloon).
# Gebruik: python3 build_gratis_demo.py nl en fr
import io, re, json, html, sys, os

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')).replace(os.sep, '/') + '/'
HERE = os.path.dirname(os.path.abspath(__file__))
V = '20261213c'            # gratis-demo.css en gratis-demo.js (ophogen bij elke wijziging)
FILE = 'Gratis Demo.html'
SLUG = 'Gratis%20Demo'
SITE = 'https://emlaunchpad.com/'


def esc(s):
    return html.escape(str(s), quote=False)


def attr(s):
    return html.escape(str(s), quote=True)


def plain(s):
    return re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', s)


def schema(L, lang):
    home = SITE + ('' if lang == 'nl' else lang + '/')
    base = home + SLUG
    m = L['meta']
    return [
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': m['crumb_home'], 'item': home},
            {'@type': 'ListItem', 'position': 2, 'name': m['crumb'], 'item': base}]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': plain(q['a'])}}
                                            for q in L['faq']['items']]}]


def head(L, lang, pre, s):
    a = s.index('<div id="nav-mount"></div>') + len('<div id="nav-mount"></div>\n')
    hd = s[:a]
    m = L['meta']
    hd, n = re.subn(r'<title>[^<]*</title>', '<title>%s</title>' % esc(m['title']), hd); assert n == 1
    for at in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        hd, n = re.subn(r'<meta content="[^"]*" %s/>' % re.escape(at), '<meta content="%s" %s/>' % (attr(m['desc']), at), hd); assert n == 1, at
    for at in ('property="og:title"', 'name="twitter:title"'):
        hd, n = re.subn(r'<meta content="[^"]*" %s/>' % re.escape(at), '<meta content="%s" %s/>' % (attr(m['ogtitle']), at), hd); assert n == 1, at
    own = SITE + ('' if lang == 'nl' else lang + '/') + SLUG
    assert ('href="%s" rel="canonical"' % own) in hd, 'canonical ontbreekt: ' + own
    # stijlbladen: home.css + pages.css (FAQ, gloed) + gratis-demo.css, precies één keer
    hd = re.sub(r'<link href="%sgratis-demo\.css\?v=[0-9a-z]+" rel="stylesheet"/>\n' % re.escape(pre), '', hd)
    pc = re.search(r'<link href="%spages\.css\?v=[0-9a-z]+" rel="stylesheet"/>\n' % re.escape(pre), hd)
    assert pc, 'pages.css ontbreekt'
    hd = hd[:pc.end()] + '<link href="%sgratis-demo.css?v=%s" rel="stylesheet"/>\n' % (pre, V) + hd[pc.end():]
    hd, n = re.subn(r'<a class="skip-link" href="#main">[^<]*</a>', '<a class="skip-link" href="#main">%s</a>' % esc(m['skip']), hd); assert n == 1
    # structured data: #business blijft letterlijk staan, de rest komt uit de json
    mm = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', hd, re.S)
    data = json.loads(mm.group(2))
    g = [x for x in data['@graph'] if x.get('@type') not in ('FAQPage', 'BreadcrumbList')]
    assert len(g) == 1 and g[0].get('@id') == SITE + '#business'
    data['@graph'] = g + schema(L, lang)
    return hd[:mm.start(2)] + json.dumps(data, ensure_ascii=False) + hd[mm.end(2):]


def tail(pre, footer):
    # form_embed.js (voor de terugval-vragenlijst) laadt gratis-demo.js pas als je die openklapt
    return f'''{footer}
<script src="{pre}i18n.js?v=20261130a"></script>
<script src="{pre}i18n-pages.js?v=20261130a"></script>
<script src="{pre}site.js?v=20261224a"></script>
<script src="{pre}gratis-demo.js?v={V}"></script>
</body>
</html>
'''


def build(lang):
    import body as B
    L = json.load(io.open(os.path.join(HERE, lang + '.json'), encoding='utf-8'))
    path = ('' if lang == 'nl' else lang + '/') + FILE
    pre = '' if lang == 'nl' else '../'
    s = io.open(R + path, encoding='utf-8').read()
    fm = re.search(r'<div id="footer-mount">.*?</div>(?=\s*<script)', s, re.S)
    assert fm, 'crawl-fallback in #footer-mount niet gevonden'
    out = head(L, lang, pre, s) + B.body(L, lang, pre) + tail(pre, fm.group(0))
    assert out.count('id="gd-form"') == 1 and out.count('Cx5c32CgPxep7RXVKmfa') >= 2, 'formulier of terugval ontbreekt'
    assert out.count('class="gd-step"') == len(L['vragen'])
    io.open(R + path, 'w', encoding='utf-8', newline='').write(out)
    print(path, 'ok', len(out))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    for lang in (sys.argv[1:] or ['nl']):
        build(lang)
