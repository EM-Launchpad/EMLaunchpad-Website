# Ontwerp C: "Uit elkaar".
#
# Ideezin: we nemen de echte startpagina van een klant (Clinic3D) uit elkaar, laag per laag, en zetten bij
# elke laag of ze in de gratis website zit of in Online groeien.
#
# Het ene bewegende object: de startpagina van clinic3d.be (schermafbeelding van 6/11/2026) die de bezoeker
# zelf uit elkaar schuift (schuifregelaar, duim of pijltjestoetsen) tot een exploded view van negen lagen
# met dunne leidlijnen naar hun labels. Tekst, beelden, logo, menu en knoppen zijn uitsneden van de echte
# schermafbeelding, met de gemeten vakken uit sites.json (zie lagen.py). Agenda, Google-profiel en e-mails
# zijn zichtbaar gemarkeerd als Voorbeeld. Zonder JS en met minder beweging staat de tekening uit elkaar.
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lagen import VAKKEN, PAD  # noqa: E402

PREFIX, CSS, JS, V, FILE = 'wc', 'websites-c.css', 'websites-c.js', '20261208c', 'websites-c'
MONO_PRELOAD = True   # de laaglabels en kleine technische labels staan in JetBrains Mono

LAGEN = ('beheer', 'ontwerp', 'beelden', 'tekst', 'merk', 'knop', 'agenda', 'google', 'mails')
IMG = {
    'desk': ('assets/werk/websites/clinic3d-desk-960.webp', 'assets/werk/websites/clinic3d-desk-1440.webp'),
    'gsm': ('assets/werk/websites/clinic3d-gsm-390.webp', 'assets/werk/websites/clinic3d-gsm-780.webp'),
    'desk_o': ('assets/websites-c/clinic3d-ontwerp-desk-960.webp', 'assets/websites-c/clinic3d-ontwerp-desk-1440.webp'),
    'gsm_o': ('assets/websites-c/clinic3d-ontwerp-gsm-390.webp', 'assets/websites-c/clinic3d-ontwerp-gsm-780.webp'),
}
GSM_MQ = '(max-width: 699px)'
ARR = ('<svg aria-hidden="true" fill="none" height="14" viewBox="0 0 16 16" width="14"><path d="M3 8h10M9 4l4 4-4 4" '
       'stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.6"/></svg>')


def preload(L, lang, pre):
    """De twee beelden van de tekening in de hero (schermafbeelding + ontwerplaag), alleen de variant die past."""
    o = []
    for kind, mq in (('gsm', GSM_MQ), ('desk', '(min-width: 700px)')):
        for k in (kind, kind + '_o'):
            a, b = IMG[k]
            o.append('<link as="image" fetchpriority="high" href="%s%s" imagesrcset="%s%s 1x, %s%s 2x" media="%s" rel="preload"/>'
                     % (pre, b, pre, a, pre, b, mq))
    return '\n'.join(o)


def esc(s):
    import html
    return html.escape(str(s), quote=False)


def attr(s):
    import html
    return html.escape(str(s), quote=True)


def num(v):
    return ('%.2f' % v).rstrip('0').rstrip('.')


def crop(v, kind):
    """Uitsnede van de echte schermafbeelding: een vak in procent, met een kleine marge."""
    p = PAD[kind]
    x, y = max(0.0, v['x'] - p), max(0.0, v['y'] - p)
    w, h = min(100.0 - x, v['w'] + 2 * p), min(100.0 - y, v['h'] + 2 * p)
    return '<i class="wc-c" style="--x:%s;--y:%s;--w:%s;--h:%s"></i>' % (num(x), num(y), num(w), num(h))


def onderlijn(h1, lang):
    """Zet de dunne onderlijning (2 px, blauw naar groen) onder het zoekwoord in de H1."""
    kw = {'nl': 'website laten maken', 'en': 'website design', 'fr': 'création de site web'}[lang]
    m = re.search(re.escape(kw), h1, re.I)
    if not m:
        return esc(h1)
    return esc(h1[:m.start()]) + '<span class="wc-u">' + esc(m.group(0)) + '</span>' + esc(h1[m.end():])


def marker(pakket):
    return '<i aria-hidden="true" class="wc-m wc-m--%s"></i>' % pakket


# ---------------------------------------------------------------------------------------------
# de tekening
# ---------------------------------------------------------------------------------------------

def laag_inhoud(lid, L, H):
    X, ui = L['x'], L['ui']
    K = X['kaart']
    vb = '<span class="wc-vb">%s</span>' % esc(ui['example'])
    if lid in ('ontwerp',):
        return '<i class="wc-o"></i>'
    if lid in ('beelden', 'tekst', 'merk', 'knop'):
        o = []
        for kind in ('desk', 'gsm'):
            o.append('<span class="wc-v wc-v--%s">%s</span>' % (kind, ''.join(crop(v, kind) for v in VAKKEN[kind] if v['laag'] == lid)))
        return ''.join(o)
    if lid == 'beheer':
        return ('<span class="wc-plaat">%s</span>'
                % ''.join('<span>%s</span>' % esc(t) for t in K['beheer']))
    if lid == 'agenda':
        dagen = ''.join('<span class="wc-dag"><b>%s</b><i></i><i class="%s"></i><i></i></span>'
                        % (esc(d), 'wc-kies-1' if i == 2 else '') for i, d in enumerate(K['dagen']))
        return ('<span class="wc-kaart wc-kaart--agenda">%s<span class="wc-kt">%s</span><span class="wc-dagen">%s</span></span>'
                % (vb, esc(K['agenda_titel']), dagen))
    if lid == 'google':
        c = L['werk']['items'][1]
        acties = ''.join('<span>%s</span>' % esc(a) for a in K['google_acties'])
        return ('<span class="wc-kaart wc-kaart--google">%s<span class="wc-kt">%s</span><span class="wc-ks">%s, %s</span>'
                '<span class="wc-acties">%s</span></span>' % (vb, esc(c['naam']), esc(c['zaak']), esc(c['gemeente']), acties))
    if lid == 'mails':
        rijen = ''.join('<span class="wc-mail"><i></i>%s</span>' % esc(m) for m in K['mails'])
        return '<span class="wc-kaart wc-kaart--mails">%s%s</span>' % (vb, rijen)
    return ''


def tekening(L, lang, H):
    X, P = L['x'], L['prijs']
    S = X['stage']
    lagen = {l['id']: l for l in X['lagen']}
    assert tuple(lagen) == LAGEN, 'lagen in de json moeten in de vaste volgorde staan'
    naam = {'gratis': P['gratis']['naam'], 'groeien': P['groeien']['naam']}
    o = ['<figure class="wc-fig">',
         '<figcaption class="wc-capk">%s<span>%s</span></figcaption>' % (esc(S['kop']), esc(S['wat']))]
    # de stapel (alleen beeld) en de labels (tekst)
    o.append('<div class="wc-stage" data-wc-stage="">')
    o.append('<div aria-hidden="true" class="wc-stapel">')
    for i, lid in enumerate(LAGEN):
        l = lagen[lid]
        o.append('<div class="wc-l wc-l--%s wc-p--%s" data-l="%s" style="--i:%d">%s</div>'
                 % (lid, l['pakket'], lid, i - 4, laag_inhoud(lid, L, H)))
    o.append('</div>')
    o.append('<ul class="wc-labels">')
    for i, lid in enumerate(LAGEN):
        l = lagen[lid]
        vb = ' <span class="wc-lvb">%s</span>' % esc(L['ui']['example']) if l['pakket'] == 'groeien' else ''
        o.append('<li class="wc-lab wc-p--%s" data-l="%s" style="--i:%d"><span class="wc-ln">%s</span>'
                 '<span class="wc-lp">%s<span class="wc-lpt">%s</span>%s</span></li>'
                 % (l['pakket'], lid, i - 4, esc(l['naam']), marker(l['pakket']), esc(naam[l['pakket']]), vb))
    o.append('</ul>')
    o.append('</div>')
    o.append('<div class="wc-schuif" hidden=""><label for="wc-t">%s</label><div class="wc-sr2">'
             '<span aria-hidden="true" class="wc-st">%s</span>'
             '<input id="wc-t" max="100" min="0" step="1" type="range" value="100"/>'
             '<span aria-hidden="true" class="wc-st">%s</span></div></div>' % (esc(S['schuif']), esc(S['samen']), esc(S['uit'])))
    o.append('</figure>')
    return '\n'.join(o)


def bediening(L, lang, H):
    """Uitleg, schuif (alleen met JS) en de keuze van het pakket (werkt ook zonder JS, met :has)."""
    S, P = L['x']['stage'], L['prijs']
    o = ['<div class="wc-ctl">',
         '<p class="wc-capt">%s %s</p>' % (esc(S['bijschrift']), H.a(L['werk']['items'][1]['href'], S['bron']))]
    o.append('<fieldset class="wc-kies"><legend>%s</legend>' % esc(S['kies']))
    for p in ('gratis', 'groeien'):
        pr = P[p]
        sub = pr['jaar'] if p == 'gratis' else pr['prijs_sub']
        o.append('<label class="wc-keuze wc-p--%s"><input name="wc-pakket" type="radio" value="%s"/>%s'
                 '<span class="wc-kn">%s</span><span class="wc-kp"><b>%s</b> %s</span></label>'
                 % (p, p, marker(p), esc(pr['naam']), esc(pr['prijs']), esc(sub)))
    o.append('</fieldset>')
    o.append('</div>')
    return '\n'.join(o)


# ---------------------------------------------------------------------------------------------
# secties
# ---------------------------------------------------------------------------------------------

def hero(L, lang, H):
    h, ui = L['hero'], L['ui']
    o = ['<section class="wc-hero">', '<div class="wc-w">',
         '<nav aria-label="%s" class="wc-crumb">%s<span aria-hidden="true">/</span><span aria-current="page">%s</span></nav>'
         % (attr(ui['crumb_label']), H.a('Diensten', L['crumbs'][1]), esc(L['crumbs'][2])),
         '<h1 class="wc-h1">%s</h1>' % onderlijn(h['h1'], lang),
         '<div class="wc-hgrid">',
         '<div class="wc-intro">',
         '<p class="wc-lede" data-lede="">%s</p>' % H.md(h['lede']),
         '<div class="wc-cta">%s<a class="wc-btn2" href="#werk">%s</a></div>' % (H.book(h['cta'], 'wc-btn', ARR), esc(h['cta2'])),
         '<p class="wc-note">%s</p>' % esc(h['cta_note']),
         '</div>',
         tekening(L, lang, H),
         bediening(L, lang, H),
         '</div>', '</div>', '</section>']
    return '\n'.join(o)


def service(L, lang, H):
    X, P = L['x'], L['prijs']
    S = X['service']
    lagen = list(reversed(X['lagen']))   # van boven naar onder, zoals je de stapel ziet
    o = ['<section class="wc-sec wc-service" id="service">', '<div class="wc-w">',
         '<div class="wc-kop"><h2>%s</h2><p>%s</p></div>' % (esc(S['h2']), esc(S['intro'])),
         '<div class="wc-zij">',
         '<p aria-hidden="true" class="wc-zijk">%s</p>' % esc(S['zij']),
         '<ul class="wc-zl">']
    for l in lagen:
        o.append('<li class="wc-zr wc-p--%s" data-l="%s"><span class="wc-zn">%s%s</span><span class="wc-zz">%s</span></li>'
                 % (l['pakket'], l['id'], marker(l['pakket']), esc(l['naam']), esc(l['zin'])))
    o.append('</ul>')
    # maatlijnen: Online groeien over alle negen lagen, de gratis website over de onderste zes
    for p, m in (('groeien', S['maat_groeien']), ('gratis', S['maat_gratis'])):
        pr = P[p]
        sub = pr['jaar'] if p == 'gratis' else pr['prijs_sub']
        o.append('<p class="wc-maat wc-maat--%s"><span class="wc-mk">%s%s</span><span class="wc-mp"><b>%s</b> %s</span>'
                 '<span class="wc-mm">%s</span></p>' % (p, marker(p), esc(pr['naam']), esc(pr['prijs']), esc(sub), esc(m)))
    o.append('</div>')
    # de agenda-laag: de echte boekingspopup van ons platform (nooit echt boeken in een test)
    o.append('<p class="wc-agenda">%s %s</p>' % (esc(X['stage']['agenda_vraag']), H.book(X['stage']['agenda_knop'], 'wc-btn2 wc-btn2--s')))
    o.append(prijs(L, lang, H))
    o += ['</div>', '</section>']
    return '\n'.join(o)


def prijs(L, lang, H):
    P, X = L['prijs'], L['x']
    g, r, u = P['gratis'], P['groeien'], P['uitbreid']
    ook = {0, 1, 2}   # ontwerp, website, hosting en beheer: ook in de gratis website
    o = ['<div class="wc-prijs" id="prijs">',
         '<div class="wc-kop"><h2>%s</h2><p>%s</p></div>' % (esc(P['h2']), esc(P['intro'])),
         '<div class="wc-pk">',
         '<div class="wc-pkol wc-p--gratis"><h3>%s%s</h3>' % (marker('gratis'), esc(g['naam'])),
         '<p class="wc-bedrag"><b>%s</b> <span>%s</span></p><p class="wc-jaar">%s</p>' % (esc(g['prijs']), esc(g['prijs_sub']), esc(g['jaar'])),
         '<ul class="wc-pl">%s</ul>' % ''.join('<li>%s</li>' % esc(t) for t in g['regels']),
         '<p class="wc-pn">%s</p>' % esc(g['noot']), '</div>',
         '<div class="wc-pkol wc-p--groeien"><h3>%s%s</h3>' % (marker('groeien'), esc(r['naam'])),
         '<p class="wc-bedrag"><b>%s</b> <span>%s</span></p><p class="wc-jaar">%s</p>' % (esc(r['prijs']), esc(r['prijs_sub']), esc(r['jaar'])),
         '<p class="wc-pi">%s</p>' % esc(r['intro']),
         '<ul class="wc-pl wc-pl--12">%s</ul>' % ''.join(
             '<li class="wc-p--%s">%s%s</li>' % ('gratis' if i in ook else 'groeien', marker('gratis' if i in ook else 'groeien'), esc(t))
             for i, t in enumerate(r['regels'])),
         '<p class="wc-leg"><span>%s%s</span><span>%s%s</span></p>' % (marker('gratis'), esc(X['prijs']['ook']), marker('groeien'), esc(X['prijs']['erbij'])),
         '<p class="wc-pn">%s</p>' % esc(r['noot']), '</div>',
         '</div>',
         '<div class="wc-uit"><h3>%s</h3><ul>%s</ul></div>' % (esc(u['titel']), ''.join(
             '<li>%s<span>%s</span></li>' % (H.a(i['href'], i['naam']), esc(i['prijs'])) for i in u['items'])),
         '<p class="wc-plinks">%s</p>' % H.md(P['links']),
         '</div>']
    return '\n'.join(o)


def werk(L, lang, H):
    W, ui, X = L['werk'], L['ui'], L['x']
    o = ['<section class="wc-sec wc-werk" id="werk">', '<div class="wc-w">',
         '<div class="wc-kop"><h2>%s</h2><p>%s</p></div>' % (esc(W['h2']), esc(W['intro'])),
         '<ul class="wc-sites">']
    for s in W['items']:
        o.append('<li class="wc-site">%s<div class="wc-sb"><h3>%s</h3><p class="wc-sz">%s, %s</p><p>%s</p>'
                 '<p class="wc-sl">%s%s</p></div></li>'
                 % (H.img(s['kaart'], 960, 600, '%s %s' % (X['werk']['alt'], s['naam']), 'wc-simg',
                          sizes='(max-width: 699px) 100vw, (max-width: 979px) 50vw, 360px'),
                    esc(s['naam']), esc(s['zaak']), esc(s['gemeente']), esc(s['wat']),
                    H.a(s['href'], '%s %s' % (ui['visit'], s['domein'])), H.a(s['portfolio'], ui['portfolio_label'])))
    o += ['</ul>', '<p class="wc-more">%s</p>' % H.a('Portfolio', W['more'], 'wc-btn2'), '</div>', '</section>']
    return '\n'.join(o)


def bewijs(L, lang, H):
    B, X = L['bewijs'], L['x']
    cijfers = ''.join('<li><b>%s</b><span>%s</span></li>' % (esc(c['getal']), esc(c['label'])) for c in B['cijfers'])
    return '\n'.join([
        '<section class="wc-sec wc-bewijs">', '<div class="wc-w">',
        '<div class="wc-kop"><h2>%s</h2><p>%s</p></div>' % (esc(B['h2']), esc(B['intro'])),
        '<div class="wc-bg">',
        '<figure class="wc-quote">%s<blockquote><p>%s</p></blockquote><figcaption>%s</figcaption></figure>'
        % (H.img('assets/video/interview-dr-kenis-poster.webp', 1280, 800, X['bewijs']['alt'], 'wc-qimg',
                 sizes='(max-width: 699px) 100vw, 520px'), esc(B['citaat']), esc(B['bron'])),
        '<div class="wc-cijf"><ul>%s</ul><p>%s</p></div>' % (cijfers, H.a(B['href'], B['link'], 'wc-btn2')),
        '</div>', '</div>', '</section>'])


def stappen(L, lang, H):
    S, X = L['stappen'], L['x']
    o = ['<section class="wc-sec wc-stappen">', '<div class="wc-w">',
         '<div class="wc-kop"><h2>%s</h2><p>%s</p></div>' % (esc(S['h2']), esc(S['intro'])),
         '<ol class="wc-stap">']
    for s in S['items']:
        o.append('<li><p class="wc-duur">%s</p><h3>%s</h3><dl><dt>%s</dt><dd>%s</dd><dt>%s</dt><dd>%s</dd></dl></li>'
                 % (esc(s['duur']), esc(s['titel']), esc(X['stappen']['wij']), esc(s['wij']), esc(X['stappen']['jij']), esc(s['jij'])))
    o += ['</ol>', '</div>', '</section>']
    return '\n'.join(o)


def vergelijk(L, lang, H):
    V = L['vergelijk']
    head = ''.join('<th scope="col"%s>%s</th>' % (' class="wc-wij"' if i == 2 else '', esc(k)) for i, k in enumerate(V['kolommen']))
    rows = ''.join('<tr><th scope="row">%s</th>%s</tr>' % (esc(r['label']), ''.join(
        '<td%s data-k="%s">%s</td>' % (' class="wc-wij"' if i == 2 else '', attr(V['kolommen'][i]), esc(w))
        for i, w in enumerate(r['waarden']))) for r in V['rijen'])
    return '\n'.join([
        '<section class="wc-sec wc-verg">', '<div class="wc-w">',
        '<div class="wc-kop"><h2>%s</h2><p>%s</p></div>' % (esc(V['h2']), esc(V['intro'])),
        '<div class="wc-tabel"><table><thead><tr><td></td>%s</tr></thead><tbody>%s</tbody></table></div>' % (head, rows),
        '<p class="wc-vnoot">%s</p>' % esc(V['noot']),
        '</div>', '</section>'])


def team(L, lang, H):
    T = L['team']
    mensen = ''.join('<li>%s<div><h3>%s</h3><p class="wc-rol">%s</p><p>%s</p></div></li>'
                     % (H.img(m['foto'], 176, 176, m['naam'], 'wc-foto'), esc(m['naam']), esc(m['rol']), esc(m['zin']))
                     for m in T['mensen'])
    return '\n'.join([
        '<section class="wc-sec wc-team">', '<div class="wc-w wc-tg">',
        '<div class="wc-kop"><h2>%s</h2><p>%s</p><p>%s</p></div>' % (esc(T['h2']), esc(T['tekst']), H.a(T['href'], T['link'], 'wc-pijl')),
        '<ul class="wc-mensen">%s</ul>' % mensen,
        '</div>', '</section>'])


def faq(L, lang, H):
    F = L['faq']
    return '\n'.join([
        '<section class="wc-sec wc-faqs" id="faq">', '<div class="wc-w wc-fg">',
        '<div class="wc-kop"><h2>%s</h2></div>' % esc(F['h2']),
        '<div class="wc-fl">%s</div>' % H.faq(F['items']),
        '</div>', '</section>'])


def links(L, lang, H):
    S, V = L['stad'], L['verder']
    steden = ''.join('<li>%s</li>' % H.a(s['href'], s['naam']) for s in S['steden'])
    groepen = ''.join('<div><h3>%s</h3><ul>%s</ul></div>' % (esc(g['titel']), ''.join('<li>%s</li>' % H.a(l['href'], l['label']) for l in g['links']))
                      for g in V['groepen'])
    return '\n'.join([
        '<section class="wc-sec wc-links">', '<div class="wc-w wc-lg">',
        '<div class="wc-stad"><h2>%s</h2><p>%s</p><ul class="wc-steden">%s</ul><p>%s</p></div>'
        % (esc(S['h2']), esc(S['tekst']), steden, H.a(S['regio']['href'], S['regio']['naam'], 'wc-pijl')),
        '<div class="wc-verder"><h2>%s</h2><div class="wc-vg">%s</div></div>' % (esc(V['h2']), groepen),
        '</div>', '</section>'])


def cta(L, lang, H):
    C = L['cta']
    return '\n'.join([
        '<section class="wc-sec wc-slot">', '<div class="wc-w">',
        '<h2>%s</h2><p>%s</p>' % (esc(C['h2']), esc(C['tekst'])),
        '<div class="wc-cta">%s%s</div>' % (H.book(C['knop'], 'wc-btn', ARR), H.a(C['href2'], C['knop2'], 'wc-btn2')),
        '</div>', '</section>'])


def body(L, lang, H):
    return '\n'.join([hero(L, lang, H), service(L, lang, H), werk(L, lang, H), bewijs(L, lang, H), stappen(L, lang, H),
                      vergelijk(L, lang, H), team(L, lang, H), faq(L, lang, H), links(L, lang, H), cta(L, lang, H)])
