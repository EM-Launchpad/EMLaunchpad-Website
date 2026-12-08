# Gedeelde bouwstenen voor de vier ontwerpen van de Websites-pagina (A tot D).
# Eén vaste head-basis (niet het opnieuw opgemaakte Websites.html), helpers voor links en beelden,
# de FAQ in <details> en de structured data voor de definitieve pagina.
#
# Twee standen:
#   voorvertoning: <meta name="robots" content="noindex">, geen JSON-LD, canonical, og:url of hreflang.
#   definitief:    index, follow + canonical, hreflang (nl, en, fr, x-default = nl), og:url en JSON-LD
#                  (#business ongewijzigd, BreadcrumbList, Service met twee Offers, FAQPage = zichtbare FAQ).
import html, io, json, os, re, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..')).replace(os.sep, '/') + '/'
SITE = 'https://emlaunchpad.com/'
SLUG = 'Websites'
LOCALE = {'nl': 'nl_BE', 'en': 'en_GB', 'fr': 'fr_BE'}

# gedeelde bestanden, zelfde versies als op de rest van de site (8/12/2026)
V_HOME, V_SKIN = '20261126a', '20260925a'      # home.css, home-redesign.css
V_I18N, V_SITE, V_FX = '20261130a', '20261204a', '20261106a'


def esc(s):
    return html.escape(str(s), quote=False)


def attr(s):
    return html.escape(str(s), quote=True)


def plain(s):
    """Tekst zoals een lezer ze ziet: [label](href) wordt label, **x** wordt x."""
    s = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', s)
    return s.replace('**', '')


def rd(path):
    return io.open(os.path.join(HERE, path), encoding='utf-8').read()


class Helpers:
    """Alles wat een ontwerp nodig heeft om links, beelden en de FAQ in de juiste taal te maken."""

    def __init__(self, L, lang, prefix):
        self.L, self.lang, self.p = L, lang, prefix
        self.pre = '' if lang == 'nl' else '../'
        self.ui = L['ui']

    # -- links ---------------------------------------------------------------------------------
    def nl_only(self, href):
        """Bestaat deze pagina alleen in het Nederlands? (dan linken we vanuit EN/FR naar de NL-pagina)"""
        if self.lang == 'nl':
            return False
        page = urllib.parse.unquote(href.split('#')[0].split('?')[0])
        if page in ('', './'):
            return False
        if page.endswith('/'):
            return not os.path.exists(R + self.lang + '/' + page + 'index.html')
        return not os.path.exists(R + self.lang + '/' + page + '.html')

    def href(self, href):
        if re.match(r'^(https?:|mailto:|tel:|#)', href):
            return href
        if self.lang != 'nl' and self.nl_only(href):
            return '../' + href
        return href

    def a(self, href, label, cls=None, extra='', raw=False):
        """Link in nette vorm. Extern: nieuw venster met sr-only melding. NL-only vanuit EN/FR: hreflang + (in Dutch)."""
        lab = label if raw else esc(label)
        c = ' class="%s"' % cls if cls else ''
        if re.match(r'^https?:', href):
            return ('<a%s href="%s" rel="noopener" target="_blank"%s>%s<span class="%s-sr"> %s</span></a>'
                    % (c, attr(href), extra, lab, self.p, esc(self.ui['new_window'])))
        if self.lang != 'nl' and not href.startswith('#') and self.nl_only(href):
            return '<a%s href="%s" hreflang="nl" lang="nl"%s>%s %s</a>' % (c, attr(self.href(href)), extra, lab, esc(self.ui['in_dutch']))
        return '<a%s href="%s"%s>%s</a>' % (c, attr(self.href(href)), extra, lab)

    def book(self, label, cls, arrow=''):
        """Hoofdknop: opent de boekingspopup (site.js), zonder JS gewoon naar Contact. Nooit echt boeken in een test."""
        return '<a class="%s" data-book="" href="Contact">%s%s</a>' % (cls, esc(label), arrow)

    def md(self, s):
        """Lopende tekst met [label](href) en **vet**."""
        out, pos = [], 0
        for m in re.finditer(r'\[([^\]]+)\]\(([^)]+)\)', s):
            out.append(self._b(esc(s[pos:m.start()])))
            out.append(self.a(m.group(2), m.group(1)))
            pos = m.end()
        out.append(self._b(esc(s[pos:])))
        return ''.join(out)

    @staticmethod
    def _b(t):
        return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)

    # -- beelden -------------------------------------------------------------------------------
    def img(self, src, w, h, alt='', cls=None, eager=False, srcset=None, sizes=None, extra=''):
        """Zelf gehoste webp met width en height. src relatief aan de hoofdmap (assets/...)."""
        parts = ['<img alt="%s"' % attr(alt)]
        if cls:
            parts.append(' class="%s"' % cls)
        parts.append(' decoding="async"')
        parts.append(' fetchpriority="high"' if eager else ' loading="lazy"')
        parts.append(' height="%d"' % h)
        if sizes:
            parts.append(' sizes="%s"' % sizes)
        parts.append(' src="%s%s"' % (self.pre, src))
        if srcset:
            parts.append(' srcset="%s"' % ', '.join('%s%s %s' % (self.pre, s, d) for s, d in srcset))
        parts.append(' width="%d"%s/>' % (w, extra))
        return ''.join(parts)

    # -- FAQ ------------------------------------------------------------------------------------
    def faq(self, items, cls=None, open_first=True):
        """Zichtbare FAQ in <details> (leesbaar en crawlbaar zonder JS). data-faq telt mee in check_talen.py."""
        c = cls or self.p + '-faq'
        out = []
        for i, q in enumerate(items):
            out.append('<details class="%s" data-faq=""%s><summary>%s</summary><div class="%s-a"><p>%s</p></div></details>'
                       % (c, ' open=""' if (open_first and i == 0) else '', esc(q['q']), c, self.md(q['a'])))
        return '\n'.join(out)


# ---------------------------------------------------------------------------------------------
# head en staart
# ---------------------------------------------------------------------------------------------

def page_url(lang, file):
    return SITE + ('' if lang == 'nl' else lang + '/') + file


def plain_lang(s, H):
    """Zoals plain(), maar met de vermelding (in Dutch) / (en néerlandais) achter een link naar een NL-pagina,
    precies zoals Helpers.a() ze zichtbaar maakt. Zo is de FAQPage letterlijk de zichtbare tekst."""
    def lab(m):
        if H.lang != 'nl' and not re.match(r'^(https?:|#)', m.group(2)) and H.nl_only(m.group(2)):
            return m.group(1) + ' ' + H.ui['in_dutch']
        return m.group(1)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lab, s).replace('**', '')


def schema(L, lang):
    """JSON-LD van de definitieve pagina. #business komt ongewijzigd uit basis/business-<taal>.json."""
    m = L['meta']
    home = SITE + ('' if lang == 'nl' else lang + '/')
    base = home + SLUG
    biz = json.loads(rd('basis/business-%s.json' % lang))
    bc = L['crumbs']
    H = Helpers(L, lang, 'x')
    g = [biz,
         {'@type': 'BreadcrumbList', 'itemListElement': [
             {'@type': 'ListItem', 'position': 1, 'name': bc[0], 'item': home},
             {'@type': 'ListItem', 'position': 2, 'name': bc[1], 'item': home + 'Diensten'},
             {'@type': 'ListItem', 'position': 3, 'name': bc[2], 'item': base}]},
         {'@type': 'Service', '@id': base + '#service', 'name': m['service'], 'serviceType': 'Web design', 'url': base,
          'description': m['desc'], 'provider': {'@id': SITE + '#business'},
          'areaServed': {'@type': 'Country', 'name': 'Belgium'},
          'offers': [{'@type': 'Offer', 'name': m['offer_free'], 'description': m['offer_free_desc'], 'url': base + '#prijs',
                      'price': '0', 'priceCurrency': 'EUR', 'eligibleRegion': {'@type': 'Country', 'name': 'BE'},
                      'priceSpecification': [
                          {'@type': 'UnitPriceSpecification', 'name': m['offer_free_setup'], 'price': '0', 'priceCurrency': 'EUR',
                           'valueAddedTaxIncluded': False},
                          {'@type': 'UnitPriceSpecification', 'name': m['offer_free_year'], 'price': '100', 'priceCurrency': 'EUR',
                           'unitCode': 'ANN', 'valueAddedTaxIncluded': False}]},
                     {'@type': 'Offer', 'name': m['offer'], 'url': base + '#prijs', 'price': '200', 'priceCurrency': 'EUR',
                      'eligibleRegion': {'@type': 'Country', 'name': 'BE'},
                      'priceSpecification': {'@type': 'UnitPriceSpecification', 'price': '200', 'priceCurrency': 'EUR',
                                             'unitCode': 'MON', 'valueAddedTaxIncluded': False}}]},
         {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q['q'],
                                              'acceptedAnswer': {'@type': 'Answer', 'text': plain_lang(q['a'], H)}}
                                             for q in L['faq']['items']]}]
    return {'@context': 'https://schema.org', '@graph': g}


def head(L, lang, D, definitief):
    """Vaste head-basis. D = module van het ontwerp (CSS, PREFIX, V, preload())."""
    pre = '' if lang == 'nl' else '../'
    m = L['meta']
    file = SLUG if definitief else D.FILE
    own = page_url(lang, file)
    t, d, ot = esc(m['title']), attr(m['desc']), attr(m['ogtitle'])
    o = ['<!DOCTYPE html>', '<html lang="%s">' % lang, '<head>',
         '<meta charset="utf-8"/>',
         '<meta content="width=device-width, initial-scale=1.0" name="viewport"/>',
         '<title>%s</title>' % t,
         '<meta content="%s" name="description"/>' % d,
         '<meta content="EM Launchpad" name="author"/>',
         '<meta content="%s" name="robots"/>' % ('index, follow' if definitief else 'noindex'),
         '<meta content="#0b1526" name="theme-color"/>',
         '<link href="%ssite.webmanifest" rel="manifest"/>' % pre]
    if definitief:
        o.append('<link href="%s" rel="canonical"/>' % own)
        for hl, u in (('x-default', page_url('nl', SLUG)), ('nl', page_url('nl', SLUG)),
                      ('en', page_url('en', SLUG)), ('fr', page_url('fr', SLUG))):
            o.append('<link href="%s" hreflang="%s" rel="alternate"/>' % (u, hl))
    o += ['<link href="%sassets/favicon.ico" rel="icon" sizes="any"/>' % pre,
          '<link href="%sassets/favicon-32.png" rel="icon" sizes="32x32" type="image/png"/>' % pre,
          '<link href="%sassets/favicon-16.png" rel="icon" sizes="16x16" type="image/png"/>' % pre,
          '<link href="%sassets/apple-touch-icon.png" rel="apple-touch-icon"/>' % pre,
          '<meta content="website" property="og:type"/>',
          '<meta content="EM Launchpad" property="og:site_name"/>',
          '<meta content="%s" property="og:locale"/>' % LOCALE[lang],
          '<meta content="%s" property="og:title"/>' % ot,
          '<meta content="%s" property="og:description"/>' % d]
    if definitief:
        o.append('<meta content="%s" property="og:url"/>' % own)
    o += ['<meta content="https://emlaunchpad.com/assets/og-image.png" property="og:image"/>',
          '<meta content="1200" property="og:image:width"/>',
          '<meta content="630" property="og:image:height"/>',
          '<meta content="summary_large_image" name="twitter:card"/>',
          '<meta content="%s" name="twitter:title"/>' % ot,
          '<meta content="%s" name="twitter:description"/>' % d,
          '<meta content="https://emlaunchpad.com/assets/og-image.png" name="twitter:image"/>',
          '<link as="font" crossorigin="" href="/assets/fonts/archivo-latin.woff2" rel="preload" type="font/woff2"/>']
    if getattr(D, 'MONO_PRELOAD', True):
        o.append('<link as="font" crossorigin="" href="/assets/fonts/jetbrainsmono-latin.woff2" rel="preload" type="font/woff2"/>')
    extra = D.preload(L, lang, pre) if hasattr(D, 'preload') else ''
    if extra:
        o.append(extra)
    o += ['<link href="%shome.css?v=%s" rel="stylesheet"/>' % (pre, V_HOME),
          '<link href="%shome-redesign.css?v=%s" rel="stylesheet"/>' % (pre, V_SKIN),
          '<link href="%s%s?v=%s" rel="stylesheet"/>' % (pre, D.CSS, D.V)]
    if definitief:
        o.append('<script type="application/ld+json">%s</script>'
                 % json.dumps(schema(L, lang), ensure_ascii=False).replace('</', '<\\/'))
    o.append('</head>')
    keys = attr(json.dumps(json.loads(rd('basis/sky-keys.json')), separators=(',', ':')))
    o += ['<body data-page="diensten" data-skin="v2" data-tone="blauw">',
          '<div aria-hidden="true" class="sky" data-keys="%s" data-sky=""><i class="sky-a"></i><i class="sky-b"></i></div>' % keys,
          '<a class="skip-link" href="#main">%s</a>' % esc(L['ui']['skip']),
          '<div id="nav-mount"></div>']
    return '\n'.join(o) + '\n'


def tail(L, lang, D):
    pre = '' if lang == 'nl' else '../'
    return (rd('basis/footer-%s.html' % lang) +
            '<script src="%si18n.js?v=%s"></script>\n' % (pre, V_I18N) +
            '<script src="%ssite.js?v=%s"></script>\n' % (pre, V_SITE) +
            '<script src="%sfx.js?v=%s"></script>\n' % (pre, V_FX) +
            '<script src="%s%s?v=%s"></script>\n' % (pre, D.JS, D.V) +
            '</body>\n</html>\n')
