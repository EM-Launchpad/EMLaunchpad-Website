# Controle: NL, EN en FR van de Websites-pagina zijn dezelfde pagina.
#
#   python3 scripts/paginas/websites/check_talen.py                          de live pagina's in de hoofdmap (= g --definitief .)
#   python3 scripts/paginas/websites/check_talen.py g --definitief /tmp/def  een definitieve bouw elders (bouw.py g --definitief)
#   python3 scripts/paginas/websites/check_talen.py g --voorvertoning        de voorvertoning websites-g.html (na bouw.py g)
#
# Het gekozen ontwerp is g ("Uit elkaar"); de live pagina's Websites.html, en/ en fr/ bouw je met
#   python3 scripts/paginas/websites/ontwerpen/bouw.py g --definitief --uit .
#
# Stopt met een fout (exitcode 1) als:
#   - de json's van de drie talen niet dezelfde sleutelboom, dezelfde soorten waarden en even lange lijsten hebben
#     (op de benoemde uitzonderingen in UITZONDERINGEN na), of taalvrije waarden (links, beelden, maten) verschillen;
#   - de drie gebouwde HTML's niet hetzelfde skelet hebben (zelfde reeks tags, id's en classes, zonder tekst);
#   - het aantal zichtbare FAQ-vragen niet gelijk is aan het aantal in de json, of (definitief) in de FAQPage,
#     of de FAQPage-tekst niet letterlijk de zichtbare tekst is;
#   - een voorvertoning geen noindex heeft, of wel JSON-LD, canonical, og:url of hreflang;
#   - de definitieve pagina canonical, og:url, hreflang (nl, en, fr, x-default) of #business mist;
#   - SEO- en huisregels gebroken worden: één H1 met het zoekwoord, zoekwoord in de eerste zin van de lede en in
#     minstens twee H2's, geen kopsprongen, title <= 60 en description <= 155 tekens, geen "Limburg" in title,
#     description, H1 of H2, ankers #prijs en #service, <main id="main">, interne links zonder .html,
#     geen verboden woorden, Franse harde spaties.
# Waarschuwt (geen fout) als het aantal woorden buiten 2.000 tot 2.700 valt.
import argparse, html, io, json, os, re, sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
O = os.path.join(HERE, 'ontwerpen')
R = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
TALEN = ('nl', 'en', 'fr')

# Bewuste uitzonderingen op "zelfde sleutelboom": pad (met * voor elke index) -> reden.
UITZONDERINGEN = {
    'lang': 'de taalcode zelf',
}
# Sleutels waarvan de waarde in de drie talen gelijk moet zijn (geen tekst: links, beelden, maten, id's).
TAALVRIJ = {'href', 'src', 'id', 'w', 'h', 'img', 'gsm', 'desk', 'kaart', 'domein', 'anchor', 'portfolio', 'foto',
            'theme', 'schema', 'fonts', 'kleur', 'x', 'y', 'pct', 'url', 'icon', 'lettertypes'}

ZOEKWOORD = {'nl': 'website laten maken', 'en': 'website design', 'fr': 'création de site web'}
VERBODEN = [
    (r'GoHighLevel|\bGHL\b', 'zeg "ons platform"'),
    (r'geen contract|no contract|sans contrat|sans engagement', 'zeg "maandelijks opzegbaar"'),
    (r'lokale bedrijven|local businesses|entreprises locales', 'niet "lokale bedrijven"'),
    (r'—', 'geen gedachtestreepje (em-dash)'),
    (r' – ', 'geen gedachtestreepje (en-dash als streepje)'),
    (r'\bSpoor\b|\bspoor\b', 'botst met de metafoor van Advertenties'),
    (r'\bsms\b|\bSMS\b', 'geen sms beloven'),
    (r'100\s?%|\baltijd\b|\balways\b|\btoujours\b|garantie|guarantee', 'geen garanties of absolute beloftes'),
    (r'no-show', 'nooit een cijfer over no-shows'),
    (r'AI Consulting|AI-consulting', 'AI Consulting niet in de ontwerpen (open vraag)'),
]

fouten, waarschuwingen = [], []


def fout(msg):
    fouten.append(msg)


# ------------------------------------------------------------------------------------------------
# 1. json: sleutelboom
# ------------------------------------------------------------------------------------------------

def boom(v, pad=''):
    """(pad, soort) voor elke waarde; lijsten tellen mee met hun lengte."""
    out = []
    if isinstance(v, dict):
        out.append((pad, 'dict'))
        for k in sorted(v):
            out += boom(v[k], (pad + '.' if pad else '') + k)
    elif isinstance(v, list):
        out.append((pad, 'list[%d]' % len(v)))
        for i, x in enumerate(v):
            out += boom(x, '%s[%d]' % (pad, i))
    else:
        out.append((pad, type(v).__name__))
    return out


def norm(p):
    return re.sub(r'\[\d+\]', '[*]', p)


def uitgezonderd(p):
    n = norm(p)
    return any(n == u or n.startswith(u + '.') or n.startswith(u + '[') for u in UITZONDERINGEN)


def waarden(v, pad=''):
    if isinstance(v, dict):
        for k in v:
            yield from waarden(v[k], (pad + '.' if pad else '') + k)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from waarden(x, '%s[%d]' % (pad, i))
    else:
        yield pad, v


def check_json(map_, naam):
    J = {}
    for l in TALEN:
        p = os.path.join(map_, l + '.json')
        if not os.path.exists(p):
            if l == 'nl':
                return
            fout('%s: %s.json ontbreekt' % (naam, l)); continue
        try:
            J[l] = json.load(io.open(p, encoding='utf-8'))
        except Exception as e:
            fout('%s/%s.json: geen geldige json (%s)' % (naam, l, e)); return
    if len(J) < 3:
        return
    B = {l: dict(x for x in boom(J[l]) if not uitgezonderd(x[0])) for l in J}
    for l in ('en', 'fr'):
        for k in sorted(set(B['nl']) | set(B[l])):
            a, b = B['nl'].get(k), B[l].get(k)
            if a != b:
                fout('%s: sleutel %r: nl=%s, %s=%s' % (naam, k, a, l, b))
    # taalvrije waarden gelijk
    V = {l: dict(waarden(J[l])) for l in J}
    for k, v in V['nl'].items():
        last = re.sub(r'\[\d+\]$', '', k).split('.')[-1]
        if last in TAALVRIJ:
            for l in ('en', 'fr'):
                if k in V[l] and V[l][k] != v:
                    fout('%s: taalvrije waarde %r verschilt: nl=%r, %s=%r' % (naam, k, v, l, V[l][k]))
    # tekstregels per taal
    for l in TALEN:
        for k, v in V[l].items():
            if not isinstance(v, str):
                continue
            for pat, why in VERBODEN:
                if re.search(pat, v):
                    fout('%s/%s.json %s: %r (%s)' % (naam, l, k, re.search(pat, v).group(0), why))
            if l == 'fr':
                t = re.sub(r'\]\([^)]*\)', ']', v)          # links niet meetellen
                t = re.sub(r'https?://\S+', '', t)
                for m in re.finditer(r'(.)([:;?!])(?=\s|$)', t):
                    if m.group(1) not in '  ' and not re.match(r'\d', m.group(1)):
                        fout('fr: harde spatie ontbreekt voor %r in %s: ...%s...' % (m.group(2), k, t[max(0, m.start() - 20):m.end() + 5]))
                for m in re.finditer(r'(\S)(\s?)€', t):
                    if m.group(2) != ' ':
                        fout('fr: harde spatie (U+00A0) ontbreekt voor € in %s: ...%s...' % (k, t[max(0, m.start() - 15):m.end() + 3]))
                if re.search(r'€\s?\d', t):
                    fout('fr: bedrag hoort als "100 €" in %s' % k)
                for m in re.finditer(r'\d[ .]\d{3}\b', t):
                    fout('fr: duizendtal met dunne harde spatie (U+202F) in %s: %r' % (k, m.group(0)))
                if re.search(r'«[^  ]|[^  ]»', t):
                    fout('fr: harde spatie binnen « » in %s' % k)


# ------------------------------------------------------------------------------------------------
# 2. HTML
# ------------------------------------------------------------------------------------------------

class Ontleed(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skelet, self.koppen, self.links, self.ids = [], [], [], []
        self.faq_zichtbaar, self.lede, self.ldjson, self.meta, self.linktags = [], None, [], {}, []
        self.title, self.tekst, self.h1 = '', [], []
        self._stack, self._in, self._buf = [], [], {}
        self._skip = 0
        self._details = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id') == 'footer-mount' and not hasattr(self, 'footer_index'):
            self.footer_index = len(self.skelet)
        self.skelet.append((tag, a.get('id') or '', ' '.join(sorted((a.get('class') or '').split()))))
        if a.get('id'):
            self.ids.append(a['id'])
        if tag in ('script', 'style', 'svg', 'noscript') or 'aria-hidden' in a and a.get('aria-hidden') == 'true':
            if tag not in self.VOID:
                self._skip += 1
                self._stack.append(('skip', tag))
                return
        if tag == 'script' and a.get('type') == 'application/ld+json':
            pass
        if tag == 'meta':
            k = a.get('name') or a.get('property')
            if k:
                self.meta[k] = a.get('content', '')
        if tag == 'link':
            self.linktags.append(a)
        if tag == 'a' and a.get('href'):
            self.links.append(a)
        if tag in self.VOID:
            return
        self._stack.append(('t', tag))
        if re.match(r'h[1-6]$', tag):
            self._in.append(('h', tag, []))
        if tag == 'details':
            self._details.append('data-faq' in a)
        if tag == 'summary' and self._details and self._details[-1]:
            self._in.append(('faq', tag, []))
        if 'data-lede' in a:
            self._in.append(('lede', tag, []))
        if tag == 'title':
            self._in.append(('title', tag, []))

    def _in_details(self):
        return any(t == ('t', 'details') for t in self._stack)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.VOID and self._stack:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if not self._stack:
            return
        kind, t = self._stack.pop()
        if kind == 't' and t == 'details' and self._details:
            self._details.pop()
        if kind == 'skip':
            self._skip -= 1
            return
        for i in range(len(self._in) - 1, -1, -1):
            k, tg, buf = self._in[i]
            if tg == tag:
                txt = re.sub(r'\s+', ' ', ''.join(buf)).strip()
                if k == 'h':
                    self.koppen.append((tag, txt))
                elif k == 'faq':
                    self.faq_zichtbaar.append(txt)
                elif k == 'lede' and self.lede is None:
                    self.lede = txt
                elif k == 'title':
                    self.title = txt
                del self._in[i]
                break

    def handle_data(self, data):
        if self._stack and self._stack[-1] == ('skip', 'script'):
            if self._ld:
                self.ldjson.append(data)
        if self._skip:
            return
        self.tekst.append(data)
        for k, tg, buf in self._in:
            buf.append(data)

    _ld = False

    def feed_doc(self, s):
        # JSON-LD apart opvangen
        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
            self.ldjson.append(m.group(1))
        self.feed(s)


def ontleed(path):
    s = io.open(path, encoding='utf-8').read()
    P = Ontleed()
    P.feed_doc(s)
    P.bron = s
    return P


def faq_antwoorden(s):
    out = []
    for m in re.finditer(r'<details[^>]*data-faq[^>]*>.*?<summary>(.*?)</summary>(.*?)</details>', s, re.S):
        q = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip(' \t\r\n')
        a = re.sub(r'<span class="[a-z]+-sr">.*?</span>', '', m.group(2))
        a = html.unescape(re.sub(r'[ \t\r\n]+', ' ', re.sub(r'<[^>]+>', '', a))).strip(' \t\r\n')
        out.append((q, a))
    return out


def check_html(x, lang, path, definitief, faq_json):
    naam = os.path.relpath(path, R) if path.startswith(R) else path
    if not os.path.exists(path):
        fout('%s ontbreekt (eerst bouwen)' % naam); return None
    P = ontleed(path)
    s = P.bron
    robots = P.meta.get('robots', '')
    canon = [l for l in P.linktags if l.get('rel') == 'canonical']
    hrefl = [l for l in P.linktags if l.get('hreflang')]
    if definitief:
        if 'noindex' in robots:
            fout('%s: definitieve pagina heeft noindex' % naam)
        own = 'https://emlaunchpad.com/' + ('' if lang == 'nl' else lang + '/') + 'Websites'
        if [c.get('href') for c in canon] != [own]:
            fout('%s: canonical moet %s zijn' % (naam, own))
        if P.meta.get('og:url') != own:
            fout('%s: og:url moet %s zijn' % (naam, own))
        want = {('x-default', 'https://emlaunchpad.com/Websites'), ('nl', 'https://emlaunchpad.com/Websites'),
                ('en', 'https://emlaunchpad.com/en/Websites'), ('fr', 'https://emlaunchpad.com/fr/Websites')}
        if {(l['hreflang'], l['href']) for l in hrefl} != want:
            fout('%s: hreflang klopt niet' % naam)
        if len(P.ldjson) != 1:
            fout('%s: precies één JSON-LD-blok verwacht' % naam)
        else:
            d = json.loads(P.ldjson[0])
            types = [g.get('@type') for g in d['@graph']]
            if not any(g.get('@id') == 'https://emlaunchpad.com/#business' for g in d['@graph']):
                fout('%s: #business ontbreekt' % naam)
            for t in ('BreadcrumbList', 'Service', 'FAQPage'):
                if t not in types:
                    fout('%s: %s ontbreekt in JSON-LD' % (naam, t))
            if 'AggregateRating' in P.ldjson[0] or '"Review"' in P.ldjson[0]:
                fout('%s: geen AggregateRating of Review' % naam)
            fp = [g for g in d['@graph'] if g.get('@type') == 'FAQPage']
            if fp:
                ld = [(q['name'], q['acceptedAnswer']['text']) for q in fp[0]['mainEntity']]
                zicht = faq_antwoorden(s)
                if len(ld) != len(zicht):
                    fout('%s: FAQPage heeft %d vragen, zichtbaar %d' % (naam, len(ld), len(zicht)))
                for (q1, a1), (q2, a2) in zip(ld, zicht):
                    if q1 != q2 or a1 != a2:
                        fout('%s: FAQPage wijkt af van de zichtbare tekst bij %r' % (naam, q1[:50]))
    else:
        if 'noindex' not in robots:
            fout('%s: voorvertoning zonder noindex' % naam)
        if canon:
            fout('%s: voorvertoning met canonical' % naam)
        if hrefl:
            fout('%s: voorvertoning met hreflang' % naam)
        if 'og:url' in P.meta:
            fout('%s: voorvertoning met og:url' % naam)
        if P.ldjson:
            fout('%s: voorvertoning met JSON-LD' % naam)
    # FAQ zichtbaar = json
    if len(P.faq_zichtbaar) != faq_json:
        fout('%s: %d zichtbare FAQ-vragen, json heeft er %d' % (naam, len(P.faq_zichtbaar), faq_json))
    if not 10 <= len(P.faq_zichtbaar) <= 14:
        fout('%s: 10 tot 14 FAQ-vragen verwacht, %d gevonden' % (naam, len(P.faq_zichtbaar)))
    # main, ankers
    if not re.search(r'<main id="main"', s):
        fout('%s: <main id="main"> ontbreekt' % naam)
    if s.count('id="main"') != 1:
        fout('%s: id="main" moet precies één keer voorkomen' % naam)
    for anker in ('prijs', 'service'):
        if anker not in P.ids:
            fout('%s: anker #%s ontbreekt' % (naam, anker))
    # #prijs hoort binnen #service (wat je krijgt), zoals de Offers onder de Service in de JSON-LD
    ms = re.search(r'<(\w+)[^>]*\sid="service"', s)
    if ms and 'id="prijs"' in s:
        tag = ms.group(1)
        diepte, i = 0, ms.start()
        for m in re.finditer(r'<(/?)%s\b[^>]*>' % tag, s[ms.start():]):
            diepte += -1 if m.group(1) else 1
            if diepte == 0:
                eind = ms.start() + m.end(); break
        else:
            eind = len(s)
        if not (ms.start() < s.index('id="prijs"') < eind):
            fout('%s: #prijs staat niet binnen #service' % naam)
    dub = {i for i in P.ids if P.ids.count(i) > 1}
    if dub:
        fout('%s: dubbele id\'s %s' % (naam, sorted(dub)))
    # koppen
    h1 = [t for h, t in P.koppen if h == 'h1']
    kw = ZOEKWOORD[lang]
    if len(h1) != 1:
        fout('%s: %d H1 (precies 1 verwacht)' % (naam, len(h1)))
    elif kw not in h1[0].lower():
        fout('%s: zoekwoord %r niet in de H1 (%r)' % (naam, kw, h1[0]))
    h2 = [t for h, t in P.koppen if h == 'h2']
    if sum(kw in t.lower() for t in h2) < 2:
        fout('%s: zoekwoord %r in minder dan twee H2\'s' % (naam, kw))
    vorig = 0
    for h, t in P.koppen:
        n = int(h[1])
        if n > vorig + 1:
            fout('%s: kopsprong naar %s (%r)' % (naam, h, t[:40]))
        vorig = n
    for h, t in P.koppen:
        if h in ('h1', 'h2') and re.search(r'Limburg|Limbourg', t):
            fout('%s: "Limburg" in %s' % (naam, h))
    # lede
    if not P.lede:
        fout('%s: geen element met data-lede' % naam)
    else:
        eerste = re.split(r'(?<=[.!?])\s', P.lede, maxsplit=1)[0]
        if kw not in eerste.lower():
            fout('%s: zoekwoord niet in de eerste zin van de lede: %r' % (naam, eerste))
    # title en description
    t, d = html.unescape(P.title), html.unescape(P.meta.get('description', ''))
    if len(t) > 60:
        fout('%s: title %d tekens (max 60)' % (naam, len(t)))
    if len(d) > 155:
        fout('%s: description %d tekens (max 155)' % (naam, len(d)))
    if re.search('Limburg|Limbourg', t + d):
        fout('%s: "Limburg" in title of description' % naam)
    # links
    for a in P.links:
        h = a['href']
        if re.match(r'^(https?:|mailto:|tel:|#|/)', h):
            if re.match(r'^https?://emlaunchpad\.com/.*\.html', h):
                fout('%s: link met .html: %s' % (naam, h))
            if h.startswith('http') and 'emlaunchpad.com' not in h and a.get('target') != '_blank':
                fout('%s: externe link zonder nieuw venster: %s' % (naam, h))
            continue
        if re.search(r'\.html(#|$)', h):
            fout('%s: interne link met .html: %s' % (naam, h))
        if re.search(r'websites-[a-h]', h, re.I):
            fout('%s: link naar een voorvertoning: %s' % (naam, h))
    # zichtbare tekst: verboden woorden en woorden tellen
    zicht = html.unescape(' '.join(P.tekst))
    zicht = re.sub(r'\s+', ' ', zicht)
    hoofd = zicht
    for pat, why in VERBODEN:
        if pat.startswith('100') :
            continue
        m = re.search(pat, hoofd)
        if m:
            fout('%s: %r in de zichtbare tekst (%s)' % (naam, m.group(0), why))
    # woorden in <main>
    mm = re.search(r'<main id="main"[^>]*>(.*)</main>', s, re.S)
    if mm:
        body = re.sub(r'<(script|style|svg)[^>]*>.*?</\1>', ' ', mm.group(1), flags=re.S)
        body = re.sub(r'<[^>]+aria-hidden="true"[^>]*>', ' ', body)
        woorden = len(re.findall(r'\w+', html.unescape(re.sub(r'<[^>]+>', ' ', body))))
        if not 2000 <= woorden <= 2700:
            waarschuwingen.append('%s: %d woorden in <main> (richt 2.000 tot 2.700)' % (naam, woorden))
        P.woorden = woorden
    return P


def check_ontwerp(x, definitief, uit):
    PS = {}
    for lang in TALEN:
        if definitief:
            p = os.path.join(uit, '' if lang == 'nl' else lang, 'Websites.html')
        else:
            p = os.path.join(R, '' if lang == 'nl' else lang, 'websites-%s.html' % x)
        L = json.load(io.open(os.path.join(O, 'tekst', lang + '.json'), encoding='utf-8'))
        PS[lang] = check_html(x, lang, p, definitief, len(L['faq']['items']))
    if not all(PS.values()):
        return
    # skelet van de pagina zelf: head en <main>. De crawl-linklijst in #footer-mount komt uit de bestaande
    # pagina's (basis/footer-<taal>.html) en wordt door site.js vervangen: die telt niet mee.
    sk = {l: PS[l].skelet[:PS[l].footer_index] for l in TALEN}
    for l in ('en', 'fr'):
        if sk[l] != sk['nl']:
            # eerste verschil tonen
            for i, (a, b) in enumerate(zip(sk['nl'], sk[l])):
                if a != b:
                    fout('ontwerp %s: skelet %s wijkt af van nl op element %d: nl=%s, %s=%s' % (x, l, i, a, l, b))
                    break
            else:
                fout('ontwerp %s: skelet %s heeft %d elementen, nl %d' % (x, l, len(sk[l]), len(sk['nl'])))
    return {l: getattr(PS[l], 'woorden', 0) for l in TALEN}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ontwerpen', nargs='*', default=['g'])
    ap.add_argument('--definitief', metavar='MAP', default=R, help='map met de definitieve pagina\'s (standaard de hoofdmap)')
    ap.add_argument('--voorvertoning', action='store_true', help='de voorvertoning websites-<x>.html controleren')
    a = ap.parse_args()
    if a.voorvertoning:
        a.definitief = None
    check_json(os.path.join(O, 'tekst'), 'tekst')
    stats = {}
    for x in a.ontwerpen:
        check_json(os.path.join(O, x), 'ontwerp ' + x)
        stats[x] = check_ontwerp(x, bool(a.definitief), a.definitief)
    for x, st in stats.items():
        if st:
            print('ontwerp %s: woorden in <main> nl %d, en %d, fr %d' % (x, st['nl'], st['en'], st['fr']))
    for w in waarschuwingen:
        print('let op:', w)
    if fouten:
        for f in fouten:
            print('FOUT:', f)
        print('%d fout(en)' % len(fouten))
        sys.exit(1)
    print('ok: talen gelijk, %s' % ('definitief' if a.definitief else 'voorvertoningen') + ' ' + ' '.join(a.ontwerpen))


if __name__ == '__main__':
    main()
