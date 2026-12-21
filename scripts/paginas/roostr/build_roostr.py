# Bouwt roostr.html (alleen NL: Roostr zelf is Nederlandstalig en voor Vlaamse scholen) uit nl.json, rooster.json en body.py.
# De <head> (laadscript, #business-blok, favicons) komt uit het bestaande bestand; bestaat dat nog niet, dan uit
# gratis-website-scan.html. Gebruik: python3 build_roostr.py
import io, re, json, html, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '..', '..', '..')) + os.sep
V = '20261221a'               # roostr.css en roostr.js
V_SKIN = '20260925a'          # home-redesign.css
V_SITE = '20261221b'          # site.js
SITE = 'https://emlaunchpad.com/'
TEMPLATE = 'gratis-website-scan.html'
sys.path.insert(0, HERE)
import body as B

esc = lambda s: html.escape(str(s), quote=False)
attr = lambda s: html.escape(str(s), quote=True)


def schema(L):
    m, base = L['meta'], SITE + L['slug']
    return [
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE},
            {'@type': 'ListItem', 'position': 2, 'name': 'Roostr', 'item': base}]},
        {'@type': 'WebPage', '@id': base + '#webpage', 'url': base, 'name': m['title'], 'description': m['desc'], 'inLanguage': 'nl-BE',
         'about': {'@id': base + '#app'}, 'primaryImageOfPage': SITE + m['ogimage']},
        {'@type': 'SoftwareApplication', '@id': base + '#app', 'name': m['app'], 'url': base, 'description': m['appdesc'],
         'applicationCategory': 'EducationalApplication', 'operatingSystem': 'Alle (in de browser)', 'inLanguage': 'nl-BE',
         'featureList': m['features'], 'screenshot': SITE + 'assets/roostr/rooster-scherm.webp', 'image': SITE + m['ogimage'],
         'audience': {'@type': 'EducationalAudience', 'educationalRole': 'roostermaker, directie, leerkracht'},
         'creator': {'@id': SITE + '#business'}, 'provider': {'@id': SITE + '#business'}},
        {'@type': 'FAQPage', '@id': base + '#faq', 'mainEntity': [
            {'@type': 'Question', 'name': q['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': q['a']}} for q in L['faq']]}]


def head(L, s):
    a = s.index('<div id="nav-mount"></div>') + len('<div id="nav-mount"></div>\n')
    hd, m, own = s[:a], L['meta'], SITE + L['slug']

    def zet(patroon, nieuw):
        nonlocal hd
        hd, n = re.subn(patroon, lambda _: nieuw, hd)
        assert n == 1, patroon
    zet(r'<title>[^<]*</title>', '<title>%s</title>' % esc(m['title']))
    for at in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        zet(r'<meta content="[^"]*" %s/>' % re.escape(at), '<meta content="%s" %s/>' % (attr(m['desc']), at))
    for at in ('property="og:title"', 'name="twitter:title"'):
        zet(r'<meta content="[^"]*" %s/>' % re.escape(at), '<meta content="%s" %s/>' % (attr(m['ogtitle']), at))
    for at in ('property="og:image"', 'name="twitter:image"'):
        zet(r'<meta content="[^"]*" %s/>' % re.escape(at), '<meta content="%s" %s/>' % (attr(SITE + m['ogimage']), at))
    zet(r'<link href="[^"]*" rel="canonical"/>(<link href="[^"]*" hreflang="[^"]*" rel="alternate"/>)*',
        '<link href="%s" rel="canonical"/><link href="%s" hreflang="x-default" rel="alternate"/><link href="%s" hreflang="nl" rel="alternate"/>' % (own, own, own))
    zet(r'<meta content="[^"]*" property="og:url"/>', '<meta content="%s" property="og:url"/>' % own)
    hd = re.sub(r'<link href="(home-redesign|website-scan|roostr)\.css\?v=[0-9a-z]+" rel="stylesheet"/>\n', '', hd)
    hd = re.sub(r'<link rel="preload" href="/assets/fonts/lexend[^>]*>\n', '', hd)
    hc = re.search(r'<link href="home\.css\?v=[0-9a-z]+" rel="stylesheet"/>\n', hd)
    hd = (hd[:hc.start()] + '<link rel="preload" href="/assets/fonts/lexend-latin.woff2" as="font" type="font/woff2" crossorigin>\n' + hc.group(0)
          + '<link href="home-redesign.css?v=%s" rel="stylesheet"/>\n<link href="roostr.css?v=%s" rel="stylesheet"/>\n' % (V_SKIN, V) + hd[hc.end():])
    zet(r'<body[^>]*>', '<body class="ro" data-lang-fallback="%s" data-page="roostr" data-skin="v2">' % attr(L['fallback']))
    hd = re.sub(r'\n<div aria-hidden="true" class="sky"[^>]*>.*?</div>', '', hd)
    mm = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', hd, re.S)
    data = json.loads(mm.group(2))
    g = [x for x in data['@graph'] if x.get('@id') == SITE + '#business']
    assert len(g) == 1
    data['@graph'] = g + schema(L)
    return hd[:mm.start(2)] + json.dumps(data, ensure_ascii=False) + hd[mm.end(2):]


def build():
    L = json.load(io.open(os.path.join(HERE, 'nl.json'), encoding='utf-8'))
    D = json.load(io.open(os.path.join(HERE, 'rooster.json'), encoding='utf-8'))
    path = R + L['slug'] + '.html'
    s = io.open(path if os.path.exists(path) else R + TEMPLATE, encoding='utf-8').read()
    fm = re.search(r'<div id="footer-mount">.*?</div>(?=\s*<script)', s, re.S).group(0)
    out = head(L, s) + B.body(L, D) + f'''{fm}
<script src="i18n.js?v=20261130a"></script>
<script src="site.js?v={V_SITE}"></script>
<script src="roostr.js?v={V}"></script>
</body>
</html>
'''
    vis = re.sub(r'<(script|style)\b.*?</\1>', '', out[out.index('<main'):], flags=re.S)
    assert vis.count('<h1') == 1 and '—' not in vis and '–' not in vis
    assert 'gohighlevel' not in out.lower() and 'GHL' not in vis
    assert len(L['meta']['title']) <= 62 and len(L['meta']['desc']) <= 160, (len(L['meta']['title']), len(L['meta']['desc']))
    io.open(path, 'w', encoding='utf-8', newline='').write(out)
    print('roostr.html ok', len(out))


if __name__ == '__main__':
    build()
