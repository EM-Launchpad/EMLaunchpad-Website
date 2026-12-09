# Ontwerp G: "Uit elkaar" (definitieve uitwerking, 8/12/2026; bijsturing 9/12/2026: paars voor Online groeien,
# ritme onderaan, kortere hero-tekst, Clinic3D als bewijs van Online groeien).
#
# Ideezin: we halen een website voor jouw zaak voor je ogen uit elkaar, en de lagen vallen in drie groepen: vier in de
# gratis website (€0, daarna €100 per jaar), drie erbovenop in Online groeien (€200 per maand), de domeinnaam apart.
#
# Het ene bewegende object: een verzonnen website "Jouw zaak" (zichtbaar Voorbeeld), in de huisstijl van EM Launchpad,
# volledig in HTML/CSS getekend (geen beelden, geen klantensite), in CSS 3D. Met JS bouwt ze zich op, valt ze uit elkaar in
# drie groepen, licht ze rustig één groep na de andere uit (met het label erbij) en gaat ze weer dicht (websites-lagen.js).
# Pauzeknop; stil buiten beeld en in een verborgen tabblad. Minder beweging en zonder JS: stil uit elkaar, met alle labels.
#
# De lagen komen terug: bij de prijzen (#prijs) staan de gratis website en Online groeien als twee stapels naast elkaar
# (dezelfde lagen, stil), bij de stappen groeit een kleine stapel per stap, en de slot-CTA toont de site weer in één stuk.
# Daartussen de carousel "Echt werk" (#werk).
# Kleuren: Online groeien = paars (vol vierkant, gestreepte rand), de gratis website = ijsblauw (open vierkant, volle rand),
# de domeinnaam = grijs gestreept; groen is alleen voor knoppen en links. Paars is één keer een vlak: de Clinic3D-band.
import html, re

PREFIX, CSS, JS, V, FILE = 'wg', 'websites-lagen.css', 'websites-lagen.js', '20261209a', 'websites-g'
MONO_PRELOAD = True  # mono staat in de labels, het kruimelpad en de noot van het eerste scherm: vroeg laden, anders wacht de LCP erop

# lagen van onder naar boven (de volgorde in de json)
LAGEN = ('domein', 'hosting', 'ontwerp', 'fotos', 'teksten', 'knop', 'google', 'mails')
ARR = ('<svg aria-hidden="true" fill="none" height="14" viewBox="0 0 16 16" width="14"><path d="M3 8h10M9 4l4 4-4 4" '
       'stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.6"/></svg>')
PAUZE = ('<svg aria-hidden="true" class="wg-ip" height="12" viewBox="0 0 12 12" width="12"><path d="M3 2v8M9 2v8" '
         'stroke="currentColor" stroke-linecap="round" stroke-width="2"/></svg>'
         '<svg aria-hidden="true" class="wg-is" height="12" viewBox="0 0 12 12" width="12"><path d="M3 1.8v8.4L10 6z" '
         'fill="currentColor"/></svg>')


def preload(L, lang, pre):
    """Het eerste scherm heeft geen beelden: niets te preloaden."""
    return ''


def esc(s):
    return html.escape(str(s), quote=False)


def attr(s):
    return html.escape(str(s), quote=True)


def onderlijn(h1, lang):
    """De dunne onderlijning (2 px, blauw naar groen) onder het zoekwoord in de H1."""
    kw = {'nl': 'website laten maken', 'en': 'website design', 'fr': 'création de site web'}[lang]
    m = re.search(re.escape(kw), h1, re.I)
    if not m:
        return esc(h1)
    return esc(h1[:m.start()]) + '<span class="wg-u">' + esc(m.group(0)) + '</span>' + esc(h1[m.end():])


def marker(pakket):
    return '<i aria-hidden="true" class="wg-m wg-m--%s"></i>' % pakket


def pakket_naam(L, pakket):
    return {'gratis': L['prijs']['gratis']['naam'], 'groeien': L['prijs']['groeien']['naam'], 'apart': L['x']['apart']}[pakket]


def groep_prijs(L, pakket):
    """De prijs van een groep, één keer, letterlijk uit de gedeelde teksten (prijs.*)."""
    g, r = L['prijs']['gratis'], L['prijs']['groeien']
    if pakket == 'groeien':
        return ['%s %s' % (r['prijs'], r['prijs_sub']), L['x']['podium']['erin']]
    if pakket == 'gratis':
        return ['%s %s' % (g['prijs'], g['prijs_sub']), g['jaar_kort']]
    return [g['noot']]


def groepen(L):
    """{pakket: [laag-ids van onder naar boven]} in de vaste volgorde van LAGEN."""
    pk = {l['id']: l['pakket'] for l in L['x']['lagen']}
    out = {}
    for lid in LAGEN:
        out.setdefault(pk[lid], []).append(lid)
    return out


# ---------------------------------------------------------------------------------------------
# het object: de website van jouw zaak in acht lagen (alles getekend, geen beelden)
# ---------------------------------------------------------------------------------------------

def laag_inhoud(lid, L):
    S, ui = L['x']['site'], L['ui']
    vb = '<span class="wg-vb">%s</span>' % esc(ui['example'])
    if lid == 'domein':
        return ('<span class="wg-adres"><i class="wg-slot-i"></i>%s</span>' % esc(S['adres']))
    if lid == 'hosting':
        kaartjes = ''.join('<span class="wg-pg wg-pg--%d">%s</span>' % (i + 1, esc(m)) for i, m in enumerate(S['menu']))
        return ('<span class="wg-boom"><span class="wg-pg wg-pg--0">%s</span>%s<i class="wg-tak"></i></span>'
                '<span class="wg-beheer">%s</span>' % (esc(S['home']), kaartjes, ''.join('<span>%s</span>' % esc(b) for b in S['beheer'])))
    if lid == 'ontwerp':
        return ('<i class="wg-o-bar"></i><i class="wg-o-boog"></i><i class="wg-o-raam wg-o-raam--1"></i><i class="wg-o-raam wg-o-raam--2"></i>'
                '<i class="wg-o-raam wg-o-raam--3"></i><i class="wg-o-raam wg-o-raam--4"></i><i class="wg-o-lijn"></i>'
                '<span class="wg-o-kleur"><i></i><i></i><i></i><i></i></span><span class="wg-o-aa">Aa</span>')
    if lid == 'fotos':
        return ('<i class="wg-f wg-f--1"></i><i class="wg-f wg-f--2"></i><i class="wg-f wg-f--3"></i><i class="wg-f wg-f--4"></i>')
    if lid == 'teksten':
        menu = ''.join('<span>%s</span>' % esc(m) for m in S['menu'])
        return ('<span class="wg-t-logo"><i></i>%s</span><span class="wg-t-menu">%s</span>'
                '<span class="wg-t-eb">%s</span><span class="wg-t-kop">%s</span>'
                '<span class="wg-t-reg"><i></i><i></i><i></i></span><span class="wg-t-voet"><i></i><i></i><i></i></span>'
                % (esc(S['naam']), menu, esc(S['eyebrow']), esc(S['kop'])))
    if lid == 'knop':
        dagen = ''.join('<span class="wg-dag"><b>%s</b><i></i><i%s></i><i></i></span>'
                        % (esc(d), ' class="wg-kies"' if i == 2 else '') for i, d in enumerate(S['dagen']))
        return ('<span class="wg-knop">%s</span><span class="wg-kaart wg-kaart--agenda">%s<span class="wg-kt">%s</span>'
                '<span class="wg-dagen">%s</span></span>' % (esc(S['knop']), vb, esc(S['agenda']), dagen))
    if lid == 'google':
        acties = ''.join('<span>%s</span>' % esc(a) for a in S['acties'])
        return ('<span class="wg-kaart wg-kaart--google">%s<span class="wg-kg">G</span><span class="wg-kt">%s</span>'
                '<span class="wg-ks">%s</span><span class="wg-acties">%s</span></span>' % (vb, esc(S['naam']), esc(S['google']), acties))
    if lid == 'mails':
        rijen = ''.join('<span class="wg-mail"><i></i>%s</span>' % esc(m) for m in S['mails'])
        return '<span class="wg-kaart wg-kaart--mails">%s%s</span>' % (vb, rijen)
    return ''


def stapel(L, ids, cls='', mid=None):
    """De lagen als stapel (CSS 3D). In de hero beweegt ze; bij de prijzen en in de slot-CTA staat ze stil."""
    lagen = {l['id']: l for l in L['x']['lagen']}
    o = ['<div class="wg-stack%s">' % (' ' + cls if cls else '')]
    for i, lid in enumerate(ids):
        o.append('<div class="wg-l wg-l--%s wg-p--%s" style="--i:%d">%s</div>' % (lid, lagen[lid]['pakket'], i, laag_inhoud(lid, L)))
    o.append('</div>')
    return ''.join(o)


def pauze(L, wat, cls=''):
    """Pauzeknop (verborgen tot websites-lagen.js hem toont). Zichtbaar: Pauzeer / Speel af; aria-label: wat er pauzeert."""
    ui, A = L['ui'], L['x']['aria']
    return ('<button aria-label="%s" class="wg-pauze%s" data-pa="%s" data-sa="%s" data-p="%s" data-s="%s" %shidden="" type="button">%s<span>%s</span></button>'
            % (attr(A[wat + '_p']), cls, attr(A[wat + '_p']), attr(A[wat + '_s']), attr(ui['pause']), attr(ui['play']),
               'data-pauze="" ' if wat == 'obj' else 'data-car-pauze="" ', PAUZE, esc(ui['pause'])))


def podium(L, lang, H):
    X, ui = L['x'], L['ui']
    lagen = {l['id']: l for l in X['lagen']}
    assert tuple(lagen) == LAGEN, 'lagen in de json moeten in de vaste volgorde staan'
    G = groepen(L)
    o = ['<figure aria-label="%s" class="wg-podium" data-wg="">' % attr(X['podium']['label']),
         '<div aria-hidden="true" class="wg-scene">%s</div>' % stapel(L, LAGEN)]
    # de labels, van boven naar onder (zoals je ze leest), per groep met een band: de prijs staat één keer, bij de bovenste laag
    o.append('<ul class="wg-labels">')
    for i in reversed(range(len(LAGEN))):
        lid = LAGEN[i]
        pk = lagen[lid]['pakket']
        lid_g = G[pk]
        top, bot = lid == lid_g[-1], lid == lid_g[0]
        if pk == 'apart':
            # de domeinnaam: een groep van één, naam en prijsregel samen
            inner = ('<span class="wg-gk wg-gk--in"><span class="wg-gn">%s%s</span>%s</span>'
                     % (marker(pk), esc(lagen[lid]['naam']), ''.join('<span class="wg-gp">%s</span>' % esc(p) for p in groep_prijs(L, pk))))
        else:
            inner = ''
            if top:
                inner += ('<span class="wg-gk"><span class="wg-gn">%s%s</span>%s</span>'
                          % (marker(pk), esc(pakket_naam(L, pk)), ''.join('<span class="wg-gp">%s</span>' % esc(p) for p in groep_prijs(L, pk))))
            inner += '<span class="wg-ln">%s</span>' % esc(lagen[lid]['naam'])
            if not bot:
                inner += '<i aria-hidden="true" class="wg-band"></i>'
        o.append('<li class="wg-lab wg-lab--%s wg-p--%s%s" style="--i:%d">%s</li>' % (lid, pk, ' wg-top' if top else '', i, inner))
    o.append('</ul>')
    o.append('<figcaption class="wg-meta"><span class="wg-vb2">%s</span><span>%s</span>%s</figcaption>'
             % (esc(ui['example']), esc(X['podium']['naam']), pauze(L, 'obj')))
    o.append('</figure>')
    return '\n'.join(o)


# ---------------------------------------------------------------------------------------------
# secties
# ---------------------------------------------------------------------------------------------

def hero(L, lang, H):
    h, ui = L['hero'], L['ui']
    return '\n'.join([
        '<section class="wg-hero">',
        '<div class="wg-intro">',
        '<nav aria-label="%s" class="wg-crumb">%s<span aria-hidden="true">/</span><span aria-current="page">%s</span></nav>'
        % (attr(ui['crumb_label']), H.a('Diensten', L['crumbs'][1]), esc(L['crumbs'][2])),
        '<h1 class="wg-h1">%s</h1>' % onderlijn(h['h1'], lang),
        '<p class="wg-lede" data-lede="">%s</p>' % H.md(h['lede']),
        '<div class="wg-cta">%s<a class="wg-btn2" href="#werk">%s</a></div>' % (H.book(h['cta'], 'wg-btn', ARR), esc(h['cta2'])),
        '<p class="wg-note">%s</p>' % esc(h['cta_note']),
        '</div>',
        podium(L, lang, H),
        '</section>'])


def gsm_klein(src):
    """De gsm-schermafbeelding in de carousel: een kleine afgeleide (assets/websites-lagen/, maak_car.py)."""
    naam = src.rsplit('/', 1)[1].replace('-780.webp', '')
    return 'assets/websites-lagen/car-%s-200.webp' % naam


def laptop_klein(src):
    """De laptop in de carousel: 480 px breed (assets/websites-lagen/, maak_car.py); de 960 van de kaart voor scherpe schermen."""
    return 'assets/websites-lagen/car-%s-480.webp' % src.rsplit('/', 1)[1].replace('kaart-', '').replace('-960.webp', '')


def werk(L, lang, H):
    W, ui, X = L['werk'], L['ui'], L['x']
    C = W['carousel']
    o = ['<section class="wg-car" data-car="" id="werk">', '<div class="wg-w wg-car-kop">',
         # de inleiding blijft kort (hoogstens twee zinnen): alleen werk.carousel.lede
         '<div><p class="wg-car-label">%s</p><h2>%s</h2><p class="wg-car-lede">%s</p></div>'
         % (esc(C['label']), esc(W['h2']), esc(C['lede'])),
         '<div class="wg-car-acties">%s%s</div>' % (pauze(L, 'car', ' wg-pauze--car'), H.a('Portfolio', C['alle'], 'wg-car-alle')),
         '</div>',
         '<div class="wg-car-baan" data-car-baan="">', '<ul class="wg-car-rij" data-car-rij="">']
    for s in W['items']:
        o.append(
            '<li class="wg-car-k">'
            '<div class="wg-car-v"><span class="wg-car-laptop">%s</span><span class="wg-car-gsm">%s</span></div>'
            '<div class="wg-car-t"><p class="wg-car-z">%s, %s</p><h3>%s</h3><p class="wg-car-g">%s</p>'
            '<p class="wg-car-l">%s%s</p></div>'
            '</li>'
            % (H.img(laptop_klein(s['kaart']), 480, 300, '%s %s' % (X['werk']['alt'], s['domein']), 'wg-car-img',
                     srcset=[(laptop_klein(s['kaart']), '480w'), (s['kaart'], '960w')], sizes='(max-width: 699px) 58vw, 250px', extra=' draggable="false"'),
               H.img(gsm_klein(s['gsm']), 200, 433, '', 'wg-car-img', extra=' draggable="false"'),
               esc(s['zaak']), esc(s['gemeente']), esc(s['naam']), esc(' · '.join(s['gebouwd'])),
               H.a(s['portfolio'], C['case'], 'wg-car-case'), H.a(s['href'], s['domein'], 'wg-car-dom')))
    o += ['</ul>', '</div>', '</section>']
    return '\n'.join(o)


def service(L, lang, H):
    """#service met daarin #prijs: de twee pakketten als twee stapels van dezelfde lagen."""
    return '\n'.join(['<section class="wg-service" id="service">', prijs(L, lang, H), '</section>'])


VIER = (3, 4, 5, 6)   # van de 12 van Online groeien zichtbaar bij de prijs: afspraken, betalen, Google-profiel, reviewverzoek


def prijs(L, lang, H):
    P, X, ui = L['prijs'], L['x'], L['ui']
    g, r, u = P['gratis'], P['groeien'], P['uitbreid']
    ook = {0, 1, 2}   # ontwerp, website, hosting en beheer: ook in de gratis website
    alle_ids = list(LAGEN)
    lagen = X['lagen']
    uitleg = ''.join('<li class="wg-p--%s"><p class="wg-zn">%s%s<span>%s</span></p><p>%s</p></li>'
                     % (l['pakket'], marker(l['pakket']), esc(l['naam']), esc(pakket_naam(L, l['pakket'])), esc(l['zin']))
                     for l in reversed(lagen))
    o = ['<div class="wg-prijs" id="prijs">', '<div class="wg-w">',
         '<div class="wg-kop"><h2>%s</h2><p>%s</p></div>' % (esc(P['h2']), esc(P['intro'])),
         '<div class="wg-pk">',
         # gratis website: vier lagen op de domeinnaam; de drie van Online groeien staan er als vage paarse stippellijn bij
         '<div class="wg-pkol wg-p--gratis">',
         '<div aria-hidden="true" class="wg-mini wg-mini--gratis">%s</div>' % stapel(L, alle_ids),
         '<div class="wg-pt">',
         '<h3>%s%s</h3>' % (marker('gratis'), esc(g['naam'])),
         '<p class="wg-bedrag"><b>%s</b> <span>%s</span></p><p class="wg-jaar">%s</p>' % (esc(g['prijs']), esc(g['prijs_sub']), esc(g['jaar'])),
         '<ul class="wg-pl">%s</ul>' % ''.join('<li>%s</li>' % esc(t) for t in g['regels']),
         '<p class="wg-pn">%s</p>' % esc(g['noot']),
         '</div></div>',
         # Online groeien: dezelfde stapel, met drie lagen erbovenop; vier onderdelen zichtbaar, de 12 in de uitklapper
         '<div class="wg-pkol wg-p--groeien">',
         '<div aria-hidden="true" class="wg-mini wg-mini--groeien">%s</div>' % stapel(L, alle_ids),
         '<div class="wg-pt">',
         '<h3>%s%s</h3>' % (marker('groeien'), esc(r['naam'])),
         '<p class="wg-bedrag"><b>%s</b> <span>%s</span></p><p class="wg-jaar">%s</p>' % (esc(r['prijs']), esc(r['prijs_sub']), esc(r['jaar'])),
         '<p class="wg-pi">%s</p>' % esc(r['intro']),
         '<ul class="wg-pl wg-pl--4">%s</ul>' % ''.join('<li>%s</li>' % esc(r['regels'][i]) for i in VIER),
         '<details class="wg-meer wg-meer--12"><summary>%s</summary>' % esc(X['prijs']['alle12']),
         '<ul class="wg-pl wg-pl--12">%s</ul>' % ''.join(
             '<li class="wg-p--%s">%s%s</li>' % ('gratis' if i in ook else 'groeien', marker('gratis' if i in ook else 'groeien'), esc(t))
             for i, t in enumerate(r['regels'])),
         '<p class="wg-leg"><span>%s%s</span><span>%s%s</span></p>' % (marker('gratis'), esc(X['prijs']['ook']), marker('groeien'), esc(X['prijs']['erbij'])),
         '</details>',
         '<p class="wg-pn">%s</p>' % esc(r['noot']),
         '<p class="wg-agenda">%s %s</p>' % (esc(X['prijs']['agenda_vraag']), H.book(X['prijs']['agenda_knop'], 'wg-btn2 wg-btn2--s')),
         '</div></div>',
         '</div>',
         '<p class="wg-cap"><span class="wg-vb2">%s</span>%s</p>' % (esc(ui['example']), esc(X['service']['intro'])),
         # wat er in elke laag zit: zonder JS (dan staat het object stil, zonder uitleg per laag); met JS tonen de labels het
         '<div class="wg-zonderjs"><p class="wg-zjt">%s</p><ul class="wg-zl">%s</ul></div>' % (esc(X['meer']['lagen']), uitleg),
         '<div class="wg-uit"><h3>%s</h3><ul>%s</ul></div>' % (esc(u['titel']), ''.join(
             '<li>%s<span>%s</span></li>' % (H.a(i['href'], i['naam']), esc(i['prijs'])) for i in u['items'])),
         '<p class="wg-plinks">%s</p>' % H.md(P['links']),
         '</div>', '</div>']
    return '\n'.join(o)


# per stap een kleine stapel die groeit: de domeinnaam, dan ontwerp en teksten, dan de volledige gratis site, dan dicht (beheer)
STAP_LAGEN = (('domein',), ('domein', 'ontwerp', 'teksten'), ('domein', 'hosting', 'ontwerp', 'fotos', 'teksten'),
              ('domein', 'hosting', 'ontwerp', 'fotos', 'teksten'))


def stappen(L, lang, H):
    S, X = L['stappen'], L['x']
    assert len(S['items']) == len(STAP_LAGEN)
    rij = ''.join(
        '<li><div aria-hidden="true" class="wg-mini wg-mini--stap wg-mini--s%d">%s</div>'
        '<div class="wg-stt"><p class="wg-duur">%s</p><h3>%s</h3></div>'
        '<dl class="wg-wj"><div><dt>%s</dt><dd>%s</dd></div><div><dt>%s</dt><dd>%s</dd></div></dl></li>'
        % (n + 1, stapel(L, STAP_LAGEN[n]), esc(s['duur']), esc(s['titel']),
           esc(X['stappen']['wij']), esc(s['wij']), esc(X['stappen']['jij']), esc(s['jij']))
        for n, s in enumerate(S['items']))
    return '\n'.join([
        '<section class="wg-sec wg-stappen">', '<div class="wg-w">',
        '<div class="wg-stkop"><div class="wg-kop"><h2>%s</h2><p>%s</p></div>'
        '<p class="wg-14"><span>%s</span><b>%s</b></p></div>' % (esc(S['h2']), esc(S['intro']), esc(X['stappen']['dagen_l']), esc(X['stappen']['dagen'])),
        '<ol class="wg-stap" data-stap="">%s</ol>' % rij,
        '</div>', '</section>'])


def bewijs(L, lang, H):
    """Clinic3D: het bewijs van Online groeien, op de enige paarse band van de pagina. Het hoofdcijfer groot in goud."""
    B, X = L['bewijs'], L['x']
    cijfers = ''.join('<li%s><b>%s</b><span>%s</span></li>' % (' class="wg-c1"' if i == 0 else '', esc(c['getal']), esc(c['label']))
                      for i, c in enumerate(B['cijfers']))
    return '\n'.join([
        '<section class="wg-sec wg-bewijs">', '<div class="wg-w">',
        '<div class="wg-kop"><p class="wg-mk">%s%s</p><h2>%s</h2><p>%s</p></div>'
        % (marker('groeien'), esc(L['prijs']['groeien']['naam']), esc(B['h2']), esc(B['intro'])),
        '<div class="wg-bg">',
        '<ul class="wg-cijf">%s</ul>' % cijfers,
        '<div class="wg-bq"><figure class="wg-quote"><blockquote><p>%s</p></blockquote><figcaption>%s<span>%s</span></figcaption></figure>'
        % (esc(B['citaat']), H.img('assets/websites-lagen/clinic3d-kenis-128.webp', 128, 80, X['bewijs']['alt'], 'wg-bimg'), esc(B['bron'])),
        '<p class="wg-blink">%s</p></div>' % H.a(B['href'], B['link'], 'wg-pijl'),
        '<figure class="wg-bgsm"><span class="wg-bgsm-f">%s</span><figcaption>%s</figcaption></figure>'
        % (H.img('assets/websites-lagen/clinic3d-boeken-gsm-164.webp', 164, 358, X['bewijs']['gsm_alt'], 'wg-bgsm-img',
                 srcset=[('assets/websites-lagen/clinic3d-boeken-gsm-164.webp', '164w'), ('assets/websites-lagen/clinic3d-boeken-gsm-326.webp', '326w')],
                 sizes='(max-width: 699px) 120px, 150px'), esc(X['bewijs']['gsm_cap'])),
        '</div>',
        '</div>', '</section>'])


def vergelijk(L, lang, H):
    """Zelf doen, een bureau of wij: drie open kaarten. De kaart van ons krijgt een neutrale ijsblauwe rand."""
    V = L['vergelijk']
    kol = []
    for i, k in enumerate(V['kolommen']):
        rijen = ''.join('<dt>%s</dt><dd>%s</dd>' % (esc(r['label']), esc(r['waarden'][i])) for r in V['rijen'])
        kol.append('<div class="wg-vk%s"><h3>%s</h3><dl>%s</dl></div>' % (' wg-vk--wij' if i == len(V['kolommen']) - 1 else '', esc(k), rijen))
    return '\n'.join([
        '<section class="wg-sec wg-verg">', '<div class="wg-w">',
        '<div class="wg-kop"><h2>%s</h2><p>%s</p></div>' % (esc(V['h2']), esc(V['intro'])),
        '<div class="wg-vg">%s</div>' % ''.join(kol),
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
    C, X, ui = L['cta'], L['x'], L['ui']
    return '\n'.join([
        '<section class="wg-sec wg-slot">', '<div class="wg-w wg-sg">',
        '<div class="wg-st"><h2>%s</h2><p>%s</p>' % (esc(C['h2']), esc(C['tekst'])),
        '<div class="wg-cta">%s%s</div></div>' % (H.book(C['knop'], 'wg-btn', ARR), H.a(C['href2'], C['knop2'], 'wg-btn2')),
        # de lagen weer in één stuk: de site van jouw zaak (stil)
        '<div class="wg-dicht"><div aria-hidden="true" class="wg-mini wg-mini--dicht">%s</div>'
        '<p class="wg-meta2"><span class="wg-vb2">%s</span><span>%s</span></p></div>'
        % (stapel(L, LAGEN), esc(ui['example']), esc(X['podium']['naam'])),
        '</div>', '</section>'])


def body(L, lang, H):
    return '\n'.join([hero(L, lang, H), werk(L, lang, H), service(L, lang, H), stappen(L, lang, H), bewijs(L, lang, H),
                      vergelijk(L, lang, H), team(L, lang, H), faq(L, lang, H), links(L, lang, H), cta(L, lang, H)])
