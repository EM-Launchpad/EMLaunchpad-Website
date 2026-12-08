# Ontwerp G: "Uit elkaar, over het volle scherm".
#
# Ideezin: we nemen de echte startpagina van Clinic3D uit elkaar, over je hele scherm, en bij elke laag zie je of ze
# in de gratis website zit of in Online groeien; daarna schuiven de lagen samen tot de twee prijzen.
#
# Het ene bewegende object: de startpagina van clinic3d.be (schermafbeelding van 6/11/2026, op de gsm de gsm-versie),
# groot over het volle scherm en in diepte gekanteld (CSS 3D). Bij de eerste muisbeweging komen de lagen los; bij het
# scrollen valt ze uit elkaar in negen lagen (sticky podium in een hoge buhne, de pagina scrolt gewoon mee), krijgt
# elke laag haar label, en schuiven de lagen samen in twee groepen: gratis website en Online groeien.
# Tekst, beelden, logo en menu en knop zijn uitsneden van de echte schermafbeelding met de vakken uit sites.json
# (lagen.py, overgenomen van ontwerp C); agenda, Google-profiel en e-mails zijn zichtbaar Voorbeeld.
# Zonder JS en met minder beweging: de lagen staan uit elkaar met hun labels, alles daaronder leesbaar onder elkaar.
import html, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lagen import VAKKEN, PAD  # noqa: E402

PREFIX, CSS, JS, V, FILE = 'wg', 'websites-g.css', 'websites-g.js', '20261208g', 'websites-g'
MONO_PRELOAD = False  # mono staat alleen in kleine labels: geen preload, zodat het beeld in de hero eerder binnen is

LAGEN = ('beheer', 'ontwerp', 'beelden', 'tekst', 'merk', 'knop', 'agenda', 'google', 'mails')
GSM_MQ = '(max-width: 699px)'
DESK_MQ = '(min-width: 700px)'
ARR = ('<svg aria-hidden="true" fill="none" height="14" viewBox="0 0 16 16" width="14"><path d="M3 8h10M9 4l4 4-4 4" '
       'stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.6"/></svg>')
PIJL_OMLAAG = ('<svg aria-hidden="true" fill="none" height="16" viewBox="0 0 16 16" width="16"><path d="M8 2v11M4 9l4 4 4-4" '
               'stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.4"/></svg>')


def preload(L, lang, pre):
    """De twee beelden van het object in de hero: de schermafbeelding en de ontwerplaag, alleen de maat die past."""
    o = []
    for href, srcset, mq in (
            ('assets/werk/websites/clinic3d-gsm-780.webp',
             'assets/werk/websites/clinic3d-gsm-390.webp 1x, assets/werk/websites/clinic3d-gsm-780.webp 2x', GSM_MQ),
            ('assets/websites-g/clinic3d-ontwerp-gsm-780.webp',
             'assets/websites-g/clinic3d-ontwerp-gsm-390.webp 1x, assets/websites-g/clinic3d-ontwerp-gsm-780.webp 2x', GSM_MQ),
            ('assets/werk/websites/clinic3d-desk-1440.webp', None, DESK_MQ),
            ('assets/websites-g/clinic3d-ontwerp-desk-1440.webp', None, DESK_MQ)):
        ss = (' imagesrcset="%s"' % ', '.join(pre + p for p in srcset.split(', '))) if srcset else ''
        o.append('<link as="image" fetchpriority="high" href="%s%s"%s media="%s" rel="preload"/>' % (pre, href, ss, mq))
    return '\n'.join(o)


def esc(s):
    return html.escape(str(s), quote=False)


def attr(s):
    return html.escape(str(s), quote=True)


def num(v):
    return ('%.2f' % v).rstrip('0').rstrip('.')


def crop(v, kind):
    """Uitsnede van de echte schermafbeelding: een vak in procent, met een kleine marge."""
    p = PAD[kind]
    x, y = max(0.0, v['x'] - p), max(0.0, v['y'] - p)
    w, h = min(100.0 - x, v['w'] + 2 * p), min(100.0 - y, v['h'] + 2 * p)
    return '<i class="wg-c" style="--x:%s;--y:%s;--w:%s;--h:%s"></i>' % (num(x), num(y), num(w), num(h))


def onderlijn(h1, lang):
    """De dunne onderlijning (2 px, blauw naar groen) onder het zoekwoord in de H1."""
    kw = {'nl': 'website laten maken', 'en': 'website design', 'fr': 'création de site web'}[lang]
    m = re.search(re.escape(kw), h1, re.I)
    if not m:
        return esc(h1)
    return esc(h1[:m.start()]) + '<span class="wg-u">' + esc(m.group(0)) + '</span>' + esc(h1[m.end():])


def marker(pakket):
    return '<i aria-hidden="true" class="wg-m wg-m--%s"></i>' % pakket


# ---------------------------------------------------------------------------------------------
# het object: de startpagina in negen lagen
# ---------------------------------------------------------------------------------------------

def laag_inhoud(lid, L):
    X, ui = L['x'], L['ui']
    K = X['kaart']
    vb = '<span class="wg-vb">%s</span>' % esc(ui['example'])
    if lid == 'ontwerp':
        return '<i class="wg-o"></i>'
    if lid in ('beelden', 'tekst', 'merk', 'knop'):
        return ''.join('<span class="wg-v wg-v--%s">%s</span>' % (kind, ''.join(crop(v, kind) for v in VAKKEN[kind] if v['laag'] == lid))
                       for kind in ('desk', 'gsm'))
    if lid == 'beheer':
        return '<span class="wg-plaat">%s</span>' % ''.join('<span>%s</span>' % esc(t) for t in K['beheer'])
    if lid == 'agenda':
        dagen = ''.join('<span class="wg-dag"><b>%s</b><i></i><i%s></i><i></i></span>'
                        % (esc(d), ' class="wg-kies"' if i == 2 else '') for i, d in enumerate(K['dagen']))
        return ('<span class="wg-kaart wg-kaart--agenda">%s<span class="wg-kt">%s</span><span class="wg-dagen">%s</span></span>'
                % (vb, esc(K['agenda_titel']), dagen))
    if lid == 'google':
        c = L['werk']['items'][1]
        acties = ''.join('<span>%s</span>' % esc(a) for a in K['google_acties'])
        return ('<span class="wg-kaart wg-kaart--google">%s<span class="wg-kt">%s</span><span class="wg-ks">%s, %s</span>'
                '<span class="wg-acties">%s</span></span>' % (vb, esc(c['naam']), esc(c['zaak']), esc(c['gemeente']), acties))
    if lid == 'mails':
        rijen = ''.join('<span class="wg-mail"><i></i>%s</span>' % esc(m) for m in K['mails'])
        return '<span class="wg-kaart wg-kaart--mails">%s%s</span>' % (vb, rijen)
    return ''


def podium(L, lang, H):
    X, P, ui = L['x'], L['prijs'], L['ui']
    S = X['podium']
    lagen = {l['id']: l for l in X['lagen']}
    assert tuple(lagen) == LAGEN, 'lagen in de json moeten in de vaste volgorde staan'
    naam = {'gratis': P['gratis']['naam'], 'groeien': P['groeien']['naam']}
    o = ['<figure aria-label="%s" class="wg-podium" role="group">' % attr(S['label']),
         '<div aria-hidden="true" class="wg-scene"><div class="wg-stack">']
    for i, lid in enumerate(LAGEN):
        l = lagen[lid]
        o.append('<div class="wg-l wg-l--%s wg-p--%s" style="--i:%d">%s</div>'
                 % (lid, l['pakket'], i, laag_inhoud(lid, L)))
    o.append('</div></div>')
    o.append('<ul class="wg-labels">')
    for i, lid in enumerate(LAGEN):
        l = lagen[lid]
        vb = '<span class="wg-lvb">%s</span>' % esc(ui['example']) if l['pakket'] == 'groeien' else ''
        o.append('<li class="wg-lab wg-p--%s" style="--i:%d"><span class="wg-ln">%s</span>'
                 '<span class="wg-lp">%s<span>%s</span>%s</span></li>'
                 % (l['pakket'], i, esc(l['naam']), marker(l['pakket']), esc(naam[l['pakket']]), vb))
    o.append('</ul>')
    # de twee groepen met hun prijs (zelfde tekst als in #prijs, dus voor schermlezers verborgen)
    g, r = P['gratis'], P['groeien']
    o.append('<div aria-hidden="true" class="wg-groepen"><i class="wg-beugel wg-beugel--gratis"></i><i class="wg-beugel wg-beugel--groeien"></i>'
             '<p class="wg-g wg-g--gratis"><span class="wg-gk">%s%s</span><b>%s</b><span class="wg-gs">%s</span></p>'
             '<p class="wg-g wg-g--groeien"><span class="wg-gk">%s%s</span><b>%s</b><span class="wg-gs">%s, %s</span></p></div>'
             % (marker('gratis'), esc(g['naam']), esc(g['prijs']), esc(g['jaar']),
                marker('groeien'), esc(r['naam']), esc(r['prijs']), esc(r['prijs_sub']), esc(X['groep']['erin'])))
    o.append('<figcaption class="wg-meta">%s<span>%s</span></figcaption>' % (esc(S['kop']), esc(S['wat'])))
    o.append('</figure>')
    return '\n'.join(o)


# ---------------------------------------------------------------------------------------------
# secties
# ---------------------------------------------------------------------------------------------

def hero(L, lang, H):
    h, ui, S = L['hero'], L['ui'], L['x']['podium']
    return '\n'.join([
        '<section class="wg-hero">',
        '<div class="wg-intro">',
        '<div class="wg-kb">',
        '<nav aria-label="%s" class="wg-crumb">%s<span aria-hidden="true">/</span><span aria-current="page">%s</span></nav>'
        % (attr(ui['crumb_label']), H.a('Diensten', L['crumbs'][1]), esc(L['crumbs'][2])),
        '<h1 class="wg-h1">%s</h1>' % onderlijn(h['h1'], lang),
        '</div>',
        '<div class="wg-zij">',
        '<p class="wg-lede" data-lede="">%s</p>' % H.md(h['lede']),
        '<div class="wg-cta">%s<a class="wg-btn2" href="#werk">%s</a></div>' % (H.book(h['cta'], 'wg-btn', ARR), esc(h['cta2'])),
        '<p class="wg-note">%s</p>' % esc(h['cta_note']),
        '</div>',
        '</div>',
        '<p class="wg-hint" hidden="">%s%s</p>' % (PIJL_OMLAAG, esc(S['hint'])),
        '</section>'])


def fasen(L, lang, H):
    X = L['x']
    F = X['fasen']
    o = ['<div class="wg-fasen">']
    for i, f in enumerate(F):
        pak = {1: 'gratis', 2: 'groeien'}.get(i)
        k = (marker(pak) if pak else '') + esc(f['k'])
        inner = '<p class="wg-fk">%s</p>' % k
        if i == 0:
            inner += '<h2>%s</h2>' % esc(X['service']['h2'])
        inner += '<p class="wg-ft">%s</p>' % esc(f['t'])
        if i == 0:
            inner += '<p class="wg-fl">%s</p>' % H.a(L['werk']['items'][1]['href'], X['podium']['bron'], 'wg-pijl')
        o.append('<div class="wg-fase" data-f="%d"><div class="wg-fb">%s</div></div>' % (i, inner))
    o.append('</div>')
    return '\n'.join(o)


def prijs(L, lang, H):
    P, X = L['prijs'], L['x']
    g, r, u = P['gratis'], P['groeien'], P['uitbreid']
    ook = {0, 1, 2}   # ontwerp, website, hosting en beheer: ook in de gratis website
    lagen = X['lagen']
    o = ['<div class="wg-prijs" id="prijs">', '<div class="wg-w">',
         '<div class="wg-kop"><h2>%s</h2><p>%s</p></div>' % (esc(P['h2']), esc(P['intro'])),
         '<div class="wg-pk">',
         # gratis website
         '<div class="wg-pkol wg-p--gratis">',
         '<h3>%s%s</h3>' % (marker('gratis'), esc(g['naam'])),
         '<p class="wg-bedrag"><b>%s</b> <span>%s</span></p><p class="wg-jaar">%s</p>' % (esc(g['prijs']), esc(g['prijs_sub']), esc(g['jaar'])),
         '<ul class="wg-pl">%s</ul>' % ''.join('<li>%s</li>' % esc(t) for t in g['regels']),
         '<p class="wg-pn">%s</p>' % esc(g['noot']),
         '</div>',
         # online groeien
         '<div class="wg-pkol wg-p--groeien">',
         '<h3>%s%s</h3>' % (marker('groeien'), esc(r['naam'])),
         '<p class="wg-bedrag"><b>%s</b> <span>%s</span></p><p class="wg-jaar">%s</p>' % (esc(r['prijs']), esc(r['prijs_sub']), esc(r['jaar'])),
         '<p class="wg-pi">%s</p>' % esc(r['intro']),
         '<details class="wg-meer wg-meer--12"><summary>%s</summary>' % esc(X['prijs']['alle12']),
         '<ul class="wg-pl wg-pl--12">%s</ul>' % ''.join(
             '<li class="wg-p--%s">%s%s</li>' % ('gratis' if i in ook else 'groeien', marker('gratis' if i in ook else 'groeien'), esc(t))
             for i, t in enumerate(r['regels'])),
         '<p class="wg-leg"><span>%s%s</span><span>%s%s</span></p>' % (marker('gratis'), esc(X['prijs']['ook']), marker('groeien'), esc(X['prijs']['erbij'])),
         '</details>',
         '<p class="wg-pn">%s</p>' % esc(r['noot']),
         '<p class="wg-agenda">%s %s</p>' % (esc(X['prijs']['agenda_vraag']), H.book(X['prijs']['agenda_knop'], 'wg-btn2 wg-btn2--s')),
         '</div>',
         '</div>',
         '<div class="wg-uit"><h3>%s</h3><ul>%s</ul></div>' % (esc(u['titel']), ''.join(
             '<li>%s<span>%s</span></li>' % (H.a(i['href'], i['naam']), esc(i['prijs'])) for i in u['items'])),
         '<p class="wg-plinks">%s</p>' % H.md(P['links']),
         # de negen lagen in woorden
         '<details class="wg-meer wg-meer--lagen"><summary>%s</summary><ul class="wg-zl">%s</ul></details>' % (
             esc(X['meer']['lagen']), ''.join(
                 '<li class="wg-p--%s"><span class="wg-zn">%s%s</span><span class="wg-zz">%s</span></li>'
                 % (l['pakket'], marker(l['pakket']), esc(l['naam']), esc(l['zin'])) for l in reversed(lagen))),
         '</div>', '</div>']
    return '\n'.join(o)


def buhne(L, lang, H):
    """Hero, podium en #service in één hoge buhne: het podium blijft staan terwijl de pagina gewoon scrolt."""
    return '\n'.join(['<div class="wg-buhne" data-wg="">', hero(L, lang, H), podium(L, lang, H),
                      '<section class="wg-service" id="service">', fasen(L, lang, H), prijs(L, lang, H), '</section>',
                      '</div>'])


def werk(L, lang, H):
    W, ui, X = L['werk'], L['ui'], L['x']
    o = ['<section class="wg-sec wg-werk" id="werk">', '<div class="wg-w">',
         '<div class="wg-kop"><h2>%s</h2><p>%s</p></div>' % (esc(W['h2']), esc(W['intro'])),
         '</div>',
         '<ul class="wg-sites">']
    for i, s in enumerate(W['items']):
        o.append('<li class="wg-site wg-site--%d"><div class="wg-sf">%s</div><div class="wg-sb"><h3>%s</h3>'
                 '<p class="wg-sz">%s, %s</p><p class="wg-sw">%s</p><p class="wg-sl">%s%s</p></div></li>'
                 % (i, H.img(s['kaart'], 960, 600, '%s %s' % (X['werk']['alt'], s['naam']), 'wg-simg',
                             sizes='(max-width: 699px) 92vw, (max-width: 1099px) 46vw, 640px'),
                    esc(s['naam']), esc(s['zaak']), esc(s['gemeente']), esc(s['wat']),
                    H.a(s['href'], '%s %s' % (ui['visit'], s['domein'])), H.a(s['portfolio'], ui['portfolio_label'])))
    o += ['</ul>', '<div class="wg-w"><p class="wg-more">%s</p></div>' % H.a('Portfolio', W['more'], 'wg-btn2'), '</section>']
    return '\n'.join(o)


def bewijs(L, lang, H):
    B, X = L['bewijs'], L['x']
    cijfers = ''.join('<li><b>%s</b><span>%s</span></li>' % (esc(c['getal']), esc(c['label'])) for c in B['cijfers'])
    return '\n'.join([
        '<section class="wg-sec wg-bewijs">',
        '<div class="wg-bbeeld">%s</div>' % H.img('assets/video/interview-dr-kenis-poster.webp', 1280, 800, X['bewijs']['alt'], 'wg-bimg',
                                                   sizes='100vw'),
        '<div class="wg-w">',
        '<div class="wg-kop"><h2>%s</h2><p>%s</p></div>' % (esc(B['h2']), esc(B['intro'])),
        '<figure class="wg-quote"><blockquote><p>%s</p></blockquote><figcaption>%s</figcaption></figure>' % (esc(B['citaat']), esc(B['bron'])),
        '<ul class="wg-cijf">%s</ul>' % cijfers,
        '<p class="wg-blink">%s</p>' % H.a(B['href'], B['link'], 'wg-btn2'),
        '</div>', '</section>'])


def stappen(L, lang, H):
    S, X = L['stappen'], L['x']
    rij = ''.join('<li><p class="wg-duur">%s</p><h3>%s</h3></li>' % (esc(s['duur']), esc(s['titel'])) for s in S['items'])
    detail = ''.join('<div class="wg-sd"><p class="wg-sdt">%s</p><dl><dt>%s</dt><dd>%s</dd><dt>%s</dt><dd>%s</dd></dl></div>'
                     % (esc(s['titel']), esc(X['stappen']['wij']), esc(s['wij']), esc(X['stappen']['jij']), esc(s['jij']))
                     for s in S['items'])
    return '\n'.join([
        '<section class="wg-sec wg-stappen">', '<div class="wg-w">',
        '<div class="wg-kop"><h2>%s</h2><p>%s</p></div>' % (esc(S['h2']), esc(S['intro'])),
        '<ol class="wg-stap">%s</ol>' % rij,
        '<details class="wg-meer"><summary>%s</summary><div class="wg-sdg">%s</div></details>' % (esc(X['meer']['stappen']), detail),
        '</div>', '</section>'])


def vergelijk(L, lang, H):
    V, X = L['vergelijk'], L['x']
    kol = []
    for i, k in enumerate(V['kolommen']):
        rijen = ''.join('<dt>%s</dt><dd>%s</dd>' % (esc(r['label']), esc(r['waarden'][i])) for r in V['rijen'])
        kol.append('<div class="wg-vk%s"><h3>%s</h3><dl>%s</dl></div>' % (' wg-vk--wij' if i == 2 else '', esc(k), rijen))
    return '\n'.join([
        '<section class="wg-sec wg-verg">', '<div class="wg-w">',
        '<div class="wg-kop"><h2>%s</h2><p>%s</p><p class="wg-vnoot">%s</p></div>' % (esc(V['h2']), esc(V['intro']), esc(V['noot'])),
        '<details class="wg-meer"><summary>%s</summary><div class="wg-vg">%s</div></details>' % (esc(X['meer']['vergelijk']), ''.join(kol)),
        '</div>', '</section>'])


def team(L, lang, H):
    T = L['team']
    mensen = ''.join('<li>%s<div><h3>%s</h3><p class="wg-rol">%s</p><p>%s</p></div></li>'
                     % (H.img(m['foto'], 176, 176, m['naam'], 'wg-foto'), esc(m['naam']), esc(m['rol']), esc(m['zin']))
                     for m in T['mensen'])
    return '\n'.join([
        '<section class="wg-sec wg-team">', '<div class="wg-w wg-tg">',
        '<div class="wg-kop"><h2>%s</h2><p>%s</p><p>%s</p></div>' % (esc(T['h2']), esc(T['tekst']), H.a(T['href'], T['link'], 'wg-pijl')),
        '<ul class="wg-mensen">%s</ul>' % mensen,
        '</div>', '</section>'])


def faq(L, lang, H):
    F = L['faq']
    return '\n'.join([
        '<section class="wg-sec wg-faqs" id="faq">', '<div class="wg-w wg-fg">',
        '<div class="wg-kop"><h2>%s</h2></div>' % esc(F['h2']),
        '<div class="wg-fl">%s</div>' % H.faq(F['items']),
        '</div>', '</section>'])


def links(L, lang, H):
    S, V = L['stad'], L['verder']
    steden = ''.join('<li>%s</li>' % H.a(s['href'], s['naam']) for s in S['steden'])
    groepen = ''.join('<div><h3>%s</h3><ul>%s</ul></div>' % (esc(g['titel']), ''.join('<li>%s</li>' % H.a(l['href'], l['label']) for l in g['links']))
                      for g in V['groepen'])
    return '\n'.join([
        '<section class="wg-sec wg-links">', '<div class="wg-w wg-lg">',
        '<div class="wg-stad"><h2>%s</h2><p>%s</p><ul class="wg-steden">%s</ul><p>%s</p></div>'
        % (esc(S['h2']), esc(S['tekst']), steden, H.a(S['regio']['href'], S['regio']['naam'], 'wg-pijl')),
        '<div class="wg-verder"><h2>%s</h2><div class="wg-vgr">%s</div></div>' % (esc(V['h2']), groepen),
        '</div>', '</section>'])


def cta(L, lang, H):
    C, X = L['cta'], L['x']
    return '\n'.join([
        '<section class="wg-sec wg-slot">', '<div class="wg-w wg-sg">',
        '<div class="wg-st"><h2>%s</h2><p>%s</p>' % (esc(C['h2']), esc(C['tekst'])),
        '<div class="wg-cta">%s%s</div></div>' % (H.book(C['knop'], 'wg-btn', ARR), H.a(C['href2'], C['knop2'], 'wg-btn2')),
        '<div class="wg-samen">%s</div>' % H.img('assets/websites-g/clinic3d-samen-desk-960.webp', 960, 600, X['slot']['alt'], 'wg-simg2',
                                                 srcset=[('assets/websites-g/clinic3d-samen-desk-960.webp', '960w'),
                                                         ('assets/websites-g/clinic3d-samen-desk-1440.webp', '1440w')],
                                                 sizes='(max-width: 699px) 88vw, 560px'),
        '</div>', '</section>'])


def body(L, lang, H):
    return '\n'.join([buhne(L, lang, H), werk(L, lang, H), bewijs(L, lang, H), stappen(L, lang, H), vergelijk(L, lang, H),
                      team(L, lang, H), faq(L, lang, H), links(L, lang, H), cta(L, lang, H)])
