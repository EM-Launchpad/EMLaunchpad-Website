# Bouwt Projecten.html (+ en/, fr/) uit <taal>.json en body.py. De <head> (laadscript, #business-blok, favicons) komt
# uit het bestaande bestand; bestaat dat nog niet, dan uit Portfolio.html van dezelfde taal.
# Gebruik: python3 scripts/paginas/projecten/build_projecten.py [nl en fr], daarna node scripts/crawl-fallback.mjs
import io, re, json, html, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '..', '..', '..')) + os.sep
V = '20261221a'               # projecten.css en projecten.js
SITE = 'https://emlaunchpad.com/'
FILE = 'Projecten.html'
SKY = [{'p': 0, 'ax': 74, 'ay': 30, 'bx': 14, 'by': 92, 'ao': 1, 'bo': .55}, {'p': 1, 'ax': 30, 'ay': 60, 'bx': 78, 'by': 70, 'ao': 1, 'bo': .8}]
sys.path.insert(0, HERE)
import body as B

esc = lambda s: html.escape(str(s), quote=False)
attr = lambda s: html.escape(str(s), quote=True)


def head(L, lang, pre, s):
    a = s.index('<div id="nav-mount"></div>') + len('<div id="nav-mount"></div>\n')
    hd, m = s[:a], L['meta']
    tl = '' if lang == 'nl' else lang + '/'
    base = SITE + tl + 'Projecten'

    def zet(patroon, nieuw):
        nonlocal hd
        hd, n = re.subn(patroon, lambda _: nieuw, hd)
        assert n == 1, patroon
    zet(r'<title>[^<]*</title>', '<title>%s</title>' % esc(m['title']))
    for at in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        zet(r'<meta content="[^"]*" %s/>' % re.escape(at), '<meta content="%s" %s/>' % (attr(m['desc']), at))
    for at in ('property="og:title"', 'name="twitter:title"'):
        zet(r'<meta content="[^"]*" %s/>' % re.escape(at), '<meta content="%s" %s/>' % (attr(m['ogtitle']), at))
    zet(r'<meta content="[^"]*" property="og:url"/>', '<meta content="%s" property="og:url"/>' % base)
    hd = re.sub(r'(<link href="https://emlaunchpad\.com/(?:en/|fr/)?)Portfolio(")', r'\1Projecten\2', hd)
    zet(r'<link href="[^"]*(?:portfolio|projecten)\.css\?v=[0-9a-z]+" rel="stylesheet"/>', '<link href="%sprojecten.css?v=%s" rel="stylesheet"/>' % (pre, V))
    hd = re.sub(r'\n<div aria-hidden="true" class="sky"[^>]*>.*?</div>', '', hd)
    zet(r'<body[^>]*>', '<body data-page="projecten" data-skin="v2" data-tone="blauw">\n<div aria-hidden="true" class="sky" data-keys="%s" data-sky=""><i class="sky-a"></i><i class="sky-b"></i></div>' % attr(json.dumps(SKY, separators=(',', ':'))))
    mm = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', hd, re.S)
    g = [x for x in json.loads(mm.group(2))['@graph'] if x.get('@id') == SITE + '#business']
    assert len(g) == 1
    werk = [{'@type': 'WebSite', 'name': n, 'url': 'https://' + d, 'creator': {'@id': SITE + '#business'}} for _, n, d, _ in B.CASES]
    werk.append({'@type': 'SoftwareApplication', '@id': SITE + 'roostr#app', 'name': 'Roostr', 'url': SITE + 'roostr',
                 'applicationCategory': 'EducationalApplication', 'creator': {'@id': SITE + '#business'}})
    g += [{'@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + tl},
              {'@type': 'ListItem', 'position': 2, 'name': m['naam'], 'item': base}]},
          {'@type': 'CollectionPage', '@id': base + '#webpage', 'url': base, 'name': m['title'], 'description': m['desc'], 'inLanguage': lang,
           'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(werk), 'itemListElement': [
               {'@type': 'ListItem', 'position': i + 1, 'item': w} for i, w in enumerate(werk)]}}]
    data = {'@context': 'https://schema.org', '@graph': g}
    return hd[:mm.start(2)] + json.dumps(data, ensure_ascii=False) + hd[mm.end(2):]


def build(lang):
    L = json.load(io.open(os.path.join(HERE, lang + '.json'), encoding='utf-8'))
    pre, tl = ('', '') if lang == 'nl' else ('../', lang + '/')
    path = R + tl + FILE
    s = io.open(path if os.path.exists(path) else R + tl + 'Portfolio.html', encoding='utf-8').read()
    fm = re.search(r'<div id="footer-mount">.*?</div>(?=\s*<script)', s, re.S).group(0)
    out = head(L, lang, pre, s) + B.body(L, lang, pre) + f'''{fm}
<script src="{pre}i18n.js?v=20261130a"></script>
<script src="{pre}site.js?v=20261221b"></script>
<script src="{pre}fx.js?v=20261106a"></script>
<script src="{pre}projecten.js?v={V}"></script>
</body>
</html>
'''
    vis = re.sub(r'<(script|style)\b.*?</\1>', '', out[out.index('<main'):], flags=re.S)
    assert vis.count('<h1') == 1 and '—' not in vis and '–' not in vis
    assert len(L['meta']['title']) <= 62 and len(L['meta']['desc']) <= 160, (len(L['meta']['title']), len(L['meta']['desc']))
    io.open(path, 'w', encoding='utf-8', newline='').write(out)
    print(tl + FILE, 'ok', len(out))


if __name__ == '__main__':
    for lang in (sys.argv[1:] or ['nl', 'en', 'fr']):
        build(lang)
