# Ontwerp F: "In de hand" (ronde 2, duwt ontwerp B "Op duimhoogte" veel verder).
#
# Ideezin: je klant boekt op de gsm, met zijn duim; hier houd je de sites die we bouwden zelf in je hand,
# met de boekknop op de plaats waar we hem gemeten hebben.
#
# Het ene bewegende object is één reusachtige gsm in CSS 3D in het eerste scherm (op de computer groter dan
# het venster), zwevend in diepte met een echte schaduw. Hij draait mee met de muis en op een gsm met slepen.
# Op het scherm staat het eerste scherm van een echte klantensite (390 x 844, 6/11/2026), met de gemeten
# boekknop omkaderd en de meting in een klein label dat boven het scherm zweeft. De bezoeker tikt of veegt om
# van zaak te wisselen; de kleur van die zaak kleurt het licht in de scène. Het scherm scrolt nooit vanzelf.
# Zonder JS en met minder beweging: de gsm staat stil in zijn eindstand, met Amakhosi en de meting erop.
import html, io, json, os

PREFIX, CSS, JS, V, FILE = 'wf', 'websites-f.css', 'websites-f.js', '20261208f', 'websites-f'
MONO_PRELOAD = True          # koppen en labels in JetBrains Mono

HERE = os.path.dirname(os.path.abspath(__file__))
SITES = os.path.join(HERE, '..', '..', 'sites.json')

# De drie gemeten sites op de gsm (geen 't Kleinhof: daar kan je sinds 7/11 niet meer online reserveren).
GEMETEN = ('amakhosi', 'clinic3d', 'bambine')
TWEEDE = {'clinic3d': 0}     # tweede boekknop in de balk bovenaan (index in de knoppen van sites.json)
VERWACHT = {'amakhosi': 64.5, 'clinic3d': 44.18, 'bambine': 56.38}
GSM_W, GSM_H = 390, 844
# Licht in de scène, uit de huisstijl van elke zaak (gedempt): amber, room, oudroze.
LICHT = {'amakhosi': '#c2541c', 'clinic3d': '#c9a675', 'bambine': '#b0807a'}
# Licht achter de gsm's in #werk, idem.
KLEUR = {'amakhosi': '#b4561a', 'clinic3d': '#b89464', 'bambine': '#a8807a', 'madelyn': '#b3261e',
         'kleinhof': '#77864a', 'mett-u': '#4f9d4d'}
RANDEN = 3                   # lagen die samen de zijkant van de gsm vormen


def shot(sid):
    """Het eerste scherm van 6/11/2026 (assets/werk/websites/), met een tussenmaat van 560 px (assets/websites-f/)."""
    b = 'assets/werk/websites/%s-gsm-' % sid
    return b + '780.webp', [(b + '390.webp', '390w'), ('assets/websites-f/%s-scherm-560.webp' % sid, '560w'), (b + '780.webp', '780w')]


SIZES = '(max-width: 560px) 232px, (max-width: 980px) 290px, 460px'


def preload(L, lang, pre):
    """Het eerste scherm van Amakhosi op de grote gsm is het LCP-beeld."""
    src, ss = shot('amakhosi')
    return ('<link as="image" fetchpriority="high" href="%s%s" imagesizes="%s" imagesrcset="%s" rel="preload" type="image/webp"/>'
            % (pre, src, SIZES, ', '.join('%s%s %s' % (pre, s, d) for s, d in ss)))


def esc(s):
    return html.escape(str(s), quote=False)


def attr(s):
    return html.escape(str(s), quote=True)


def getal(v, lang, dec=1):
    s = ('%.' + str(dec) + 'f') % v
    return s if lang == 'en' else s.replace('.', ',')


def pct(v, lang):
    return getal(v, lang) + (' %' if lang == 'fr' else '%')


def meting(lang):
    """Leest de gemeten vakken uit sites.json en geeft per site de boekknop (en een eventuele tweede)."""
    S = json.load(io.open(SITES, encoding='utf-8'))['sites']
    out = []
    for sid in GEMETEN:
        s = S[sid]
        assert s['at'] == '2026-11-06', 'sites.json: %s is niet de meting van 6/11/2026' % sid
        gsm = s['gsm']
        bar = next(b for b in gsm if b['k'] == 'bar')
        knoppen = [b for b in gsm if b['k'] == 'knop']
        k = next(b for b in knoppen if b['y'] >= bar['y'] + bar['h'])   # eerste knop onder de balk
        assert abs(k['y'] - VERWACHT[sid]) < 0.01, 'sites.json: boekknop van %s staat niet meer op %s' % (sid, VERWACHT[sid])
        k2 = knoppen[TWEEDE[sid]] if sid in TWEEDE else None
        if k2:
            assert k2['y'] < bar['y'] + bar['h'], 'tweede knop van %s ligt niet in de balk' % sid
        out.append({'id': sid, 'k': k, 'k2': k2, 'pct': pct(k['y'], lang), 'px': '%d px' % round(k['y'] * GSM_H / 100)})
    return out


def vak(b, pre='--'):
    return '%sx:%s;%sy:%s;%sw:%s;%sh:%s' % (pre, b['x'], pre, b['y'], pre, b['w'], pre, b['h'])


def gsm_kader(inhoud, cls):
    """Eenvoudige gsm (zonder diepte) voor de kleinere toestellen lager op de pagina."""
    return '<div class="wf-mini %s"><div class="wf-mini-scherm">%s</div></div>' % (cls, inhoud)


def body(L, lang, H):
    X = L['x']
    G, M = X['gsm'], X['meet']
    md = H.md
    pre = H.pre
    items = {w['id']: w for w in L['werk']['items']}
    meet = meting(lang)
    hero = L['hero']
    o = []

    def lees(m):
        n = items[m['id']]['naam']
        return G['lees'].replace('{naam}', n).replace('{px}', m['px']).replace('{pct}', m['pct']) + ' ' + G['waar'][m['id']]

    # ================================================================ 1. het eerste scherm: de gsm in de hand
    eerst = meet[0]
    w0 = items[eerst['id']]
    src, srcset = shot(eerst['id'])
    o.append('<section aria-labelledby="wf-h1" class="wf-hero" data-hero="" style="--licht:%s">' % LICHT[eerst['id']])

    o.append('<div class="wf-eerste"><div class="wf-links">')
    # ---- de tekst: rustig, linksonder op de computer, onder de gsm op een gsm
    o.append('<div class="wf-tekst">')
    o.append('<nav aria-label="%s" class="wf-kruimel">%s<span aria-hidden="true" class="wf-schuin">/</span>'
             '<span aria-current="page">%s</span></nav>'
             % (attr(L['ui']['crumb_label']), H.a('Diensten', L['crumbs'][1]), esc(L['crumbs'][2])))
    o.append('<h1 class="wf-h1" id="wf-h1">%s</h1>' % esc(hero['h1']))
    # de prijs meteen in het eerste scherm (uit de gedeelde teksten van de gratis website)
    gw = L['prijs']['gratis']
    o.append('<p class="wf-prijsregel"><b>%s</b> %s, %s</p>' % (esc(gw['prijs']), esc(gw['prijs_sub']), esc(gw['jaar'])))
    o.append('<div class="wf-acties">%s<a class="wf-btn wf-btn-twee" href="#werk">%s</a></div>'
             % (H.book(hero['cta'], 'wf-btn wf-btn-hoofd'), esc(hero['cta2'])))
    o.append('<p class="wf-noot">%s</p>' % esc(hero['cta_note']))
    o.append('</div>')

    # ---- kiezen: zonder JS verborgen (de gsm staat dan stil op Amakhosi)
    o.append('<div class="wf-bediening" hidden="">')
    o.append('<p class="wf-op">%s</p>' % esc(G['op']))
    o.append('<div aria-label="%s" class="wf-kies" role="group">' % attr(G['kies']))
    for i, m in enumerate(meet):
        w = items[m['id']]
        s, ss = shot(m['id'])
        data = {'id': m['id'], 'src': pre + s, 'srcset': ', '.join('%s%s %s' % (pre, a, d) for a, d in ss),
                'alt': G['alt'].replace('{naam}', w['naam']), 'naam': w['naam'], 'plaats': w['zaak'] + ', ' + w['gemeente'],
                'k': [m['k'][c] for c in 'xywh'], 'k2': [m['k2'][c] for c in 'xywh'] if m['k2'] else None,
                'klein': pre + ss[0][0], 'pct': m['pct'], 'licht': LICHT[m['id']], 'lees': lees(m)}
        o.append('<button aria-pressed="%s" class="wf-kies-b" data-m="%s" type="button">'
                 '<span class="wf-kies-naam">%s</span><span class="wf-kies-pct">%s</span></button>'
                 % ('true' if i == 0 else 'false', attr(json.dumps(data, ensure_ascii=False, separators=(',', ':'))),
                    esc(w['naam']), esc(m['pct'])))
    o.append('</div>')
    o.append('<button aria-pressed="false" class="wf-pauze" data-pauze="%s" data-speel="%s" hidden="" type="button">'
             '<i aria-hidden="true" class="wf-pauze-i"></i><span class="wf-pauze-t">%s</span></button>'
             % (attr(L['ui']['pause']), attr(L['ui']['play']), esc(L['ui']['pause'])))
    o.append('<p class="wf-hint">%s</p>' % esc(G['hint']))
    o.append('</div>')
    o.append('</div>')   # .wf-links
    # ---- de scène: licht, twee gsm's in de diepte, de grote gsm
    o.append('<figure class="wf-scene" data-gsm="" style="%s">' % vak(eerst['k']))
    o.append('<div class="wf-buhne">')
    o.append('<i aria-hidden="true" class="wf-licht"></i>')
    for i in (1, 2):
        o.append('<div aria-hidden="true" class="wf-ver wf-ver-%d" hidden=""><div class="wf-ver-gsm"><div class="wf-ver-scherm"></div></div></div>' % i)
    o.append('<div class="wf-toestel"><div class="wf-gsm">')
    o.append('<i aria-hidden="true" class="wf-schaduw"></i><i aria-hidden="true" class="wf-rug"></i>')
    o.append(''.join('<i aria-hidden="true" class="wf-rand" style="--i:%d"></i>' % i for i in range(1, RANDEN + 1)))
    o.append('<div class="wf-voor"><div class="wf-scherm">')
    o.append(H.img(src, GSM_W, GSM_H, alt=G['alt'].replace('{naam}', w0['naam']), cls='wf-shot', eager=True,
                   srcset=srcset, sizes=SIZES))
    # duimzone: een benadering, geen meting (rechterduim, draaipunt net onder de rechterbenedenhoek)
    o.append('<svg aria-hidden="true" class="wf-zone" focusable="false" preserveAspectRatio="none" viewBox="0 0 390 844">'
             '<defs><pattern height="10" id="wf-arcering" patternTransform="rotate(40)" patternUnits="userSpaceOnUse" width="10">'
             '<line class="wf-arc-lijn" x1="0" x2="0" y1="0" y2="10"></line></pattern></defs>'
             '<path class="wf-zone-vlak" d="M-128 900a500 500 0 1 0 1000 0a500 500 0 1 0 -1000 0zM252 900a120 120 0 1 0 240 0a120 120 0 1 0 -240 0z" fill-rule="evenodd"></path>'
             '<circle class="wf-zone-rand" cx="372" cy="900" r="500"></circle></svg>')
    k2 = eerst['k2']
    o.append('<i aria-hidden="true" class="wf-vak"></i>')
    o.append('<i aria-hidden="true" class="wf-vak wf-vak-2"%s style="%s"></i>'
             % ('' if k2 else ' hidden=""', vak(k2, '--k') if k2 else '--kx:0;--ky:0;--kw:0;--kh:0'))
    o.append('<i aria-hidden="true" class="wf-glans"></i>')
    o.append('</div></div>')
    # de meetlijn op de hoogte van de knop, en het label dat boven het scherm zweeft
    o.append('<i aria-hidden="true" class="wf-lijn"></i><i aria-hidden="true" class="wf-poot"></i>')
    o.append('<p aria-hidden="true" class="wf-label"><span class="wf-label-k">%s</span><span class="wf-label-pct">%s</span>'
             '<span class="wf-label-van">%s</span></p>' % (esc(G['knop']), esc(eerst['pct']), esc(G['van'])))
    o.append('</div></div>')   # .wf-gsm, .wf-toestel
    o.append('</div>')         # .wf-buhne
    # legende: welke zaak, wat de zone is, wanneer gemeten
    o.append('<figcaption class="wf-legende"><span class="wf-sr">%s. </span>'
             '<span class="wf-leg-zaak"><b class="wf-leg-naam">%s</b> <span class="wf-leg-plaats">%s, %s</span></span>'
             '<span class="wf-leg-r wf-leg-knop">%s</span>'
             '<span class="wf-leg-r wf-leg-2"%s>%s</span>'
             '<span class="wf-leg-r wf-leg-zone">%s</span>'
             '<span class="wf-leg-r wf-leg-maat">%s</span>'
             '<span aria-live="polite" class="wf-sr wf-lees">%s</span></figcaption>'
             % (esc(G['titel']), esc(w0['naam']), esc(w0['zaak']), esc(w0['gemeente']),
                esc(G['knop']), '' if k2 else ' hidden=""', esc(G['knop2']), esc(G['zone']), esc(G['maat']), esc(lees(eerst))))
    o.append('</figure>')

    o.append('</div>')   # .wf-eerste
    # ---- de lede: net onder het eerste scherm, groot en rustig
    o.append('<div class="wf-w wf-lede-band"><p class="wf-lede" data-lede="">%s</p></div>' % md(hero['lede']))
    o.append('</section>')

    # ================================================================ 2. op duimhoogte: drie grote cijfers
    o.append('<section aria-labelledby="wf-duim-h" class="wf-sec wf-duim" id="duim"><div class="wf-w">')
    o.append('<div class="wf-kop"><h2 class="wf-h2" id="wf-duim-h">%s</h2><p class="wf-p">%s</p></div>' % (esc(M['h2']), md(M['kort'])))
    o.append('<ol class="wf-drie">')
    for m in meet:
        w = items[m['id']]
        s, ss = shot(m['id'])
        o.append('<li class="wf-cijfer" style="%s;--licht:%s">' % (vak(m['k']), LICHT[m['id']]))
        o.append('<div aria-hidden="true" class="wf-cijfer-gsm"><div class="wf-cijfer-scherm">%s<i class="wf-cijfer-vak"></i></div>'
                 '<i class="wf-cijfer-lijn"></i></div>'
                 % H.img(s, GSM_W, GSM_H, alt='', cls='wf-cijfer-img', srcset=ss, sizes='150px'))
        o.append('<p class="wf-cijfer-t"><span class="wf-cijfer-n">%s</span><span class="wf-cijfer-l">%s</span>'
                 '<span class="wf-cijfer-zaak"><b>%s</b>, %s, %s</span></p>'
                 % (esc(m['pct']), esc(M['onder']), esc(w['naam']), esc(w['zaak']), esc(w['gemeente'])))
        o.append('</li>')
    o.append('</ol>')
    o.append('<details class="wf-meer"><summary class="wf-meer-s">%s</summary><div class="wf-meer-in">'
             '<p class="wf-p">%s</p><p class="wf-p">%s %s</p><p class="wf-p">%s</p>'
             '<h3 class="wf-h3">%s</h3><p class="wf-p">%s</p></div></details>'
             % (esc(M['meer']), md(M['tekst']), esc(M['noot']), esc(M['tweede']), md(M['zone']), esc(M['duim_h3']), md(M['duim'])))
    o.append('</div></section>')

    # ================================================================ 3. werk: zes gsm's, groot
    W = L['werk']
    o.append('<section aria-labelledby="wf-werk-h" class="wf-sec wf-werk" id="werk"><div class="wf-w">')
    o.append('<div class="wf-kop"><h2 class="wf-h2" id="wf-werk-h">%s</h2><p class="wf-p">%s</p></div>' % (esc(W['h2']), md(W['intro'])))
    o.append('</div><ul class="wf-rij">')
    for i, w in enumerate(W['items']):
        b = 'assets/websites-f/%s-gsm-' % w['id']
        img = H.img(b + '560.webp', 560, 1212, alt=w['naam'] + ', ' + w['domein'], cls='wf-rij-img',
                    srcset=[(b + '300.webp', '300w'), (b + '560.webp', '560w')],
                    sizes='(max-width: 560px) 62vw, (max-width: 980px) 40vw, 250px')
        o.append('<li class="wf-site" style="--kleur:%s">%s<div class="wf-site-t"><h3 class="wf-site-h">%s</h3>'
                 '<p class="wf-site-plaats">%s, %s</p><p class="wf-site-wat">%s</p><p class="wf-site-links">%s%s</p></div></li>'
                 % (KLEUR[w['id']], gsm_kader(img, 'wf-site-gsm'), esc(w['naam']), esc(w['zaak']), esc(w['gemeente']), md(w['wat']),
                    H.a(w['href'], w['domein'], cls='wf-link'),
                    H.a(w['portfolio'], L['ui']['portfolio_label'], cls='wf-link wf-link-stil')))
    o.append('</ul><div class="wf-w"><div class="wf-acties">%s</div></div></section>' % H.a('Portfolio', W['more'], cls='wf-btn wf-btn-twee'))

    # ================================================================ 4. wat je krijgt en wat het kost
    P = L['prijs']
    g, gr = P['gratis'], P['groeien']
    o.append('<section aria-labelledby="wf-prijs-h" class="wf-sec wf-prijs" id="service"><div class="wf-w" id="prijs">')
    o.append('<div class="wf-kop"><h2 class="wf-h2" id="wf-prijs-h">%s</h2><p class="wf-p">%s</p></div>' % (esc(P['h2']), md(P['intro'])))
    o.append('<div class="wf-twee">')
    o.append('<div class="wf-plan"><h3 class="wf-plan-h">%s</h3><p class="wf-bedrag"><span class="wf-bedrag-n">%s</span>'
             '<span class="wf-bedrag-s">%s</span></p><p class="wf-plan-jaar">%s</p><ul class="wf-vink">%s</ul>'
             '<p class="wf-plan-noot">%s</p></div>'
             % (esc(g['naam']), esc(g['prijs']), esc(g['prijs_sub']), esc(g['jaar']),
                ''.join('<li>%s</li>' % esc(r) for r in g['regels']), esc(g['noot'])))
    o.append('<p aria-hidden="true" class="wf-of"><span>%s</span></p>' % esc(X['prijs']['of']))
    o.append('<div class="wf-plan wf-plan-groei"><h3 class="wf-plan-h">%s</h3><p class="wf-bedrag"><span class="wf-bedrag-n">%s</span>'
             '<span class="wf-bedrag-s">%s</span></p><p class="wf-plan-jaar">%s</p><p class="wf-plan-intro">%s</p>'
             '<p class="wf-twaalf-t">%s</p><ul class="wf-twaalf">%s</ul><p class="wf-plan-noot">%s</p></div>'
             % (esc(gr['naam']), esc(gr['prijs']), esc(gr['prijs_sub']), esc(gr['jaar']), esc(gr['intro']), esc(X['prijs']['twaalf']),
                ''.join('<li>%s</li>' % esc(r) for r in gr['regels']), esc(gr['noot'])))
    o.append('</div>')
    U = P['uitbreid']
    o.append('<div class="wf-uit"><h3 class="wf-h3">%s</h3><ul class="wf-uit-l">%s</ul></div>'
             % (esc(U['titel']), ''.join('<li>%s<span class="wf-uit-p">%s</span></li>'
                                         % (H.a(u['href'], u['naam']), esc(u['prijs'])) for u in U['items'])))
    o.append('<p class="wf-p wf-klein-p">%s</p>' % md(P['links']))
    o.append('<div class="wf-acties">%s</div>' % H.book(hero['cta'], 'wf-btn wf-btn-hoofd'))
    o.append('</div></section>')

    # ================================================================ 5. stappen
    S = L['stappen']
    SL = X['stappen']
    o.append('<section aria-labelledby="wf-stap-h" class="wf-sec wf-stappen" id="stappen"><div class="wf-w">')
    o.append('<div class="wf-kop"><h2 class="wf-h2" id="wf-stap-h">%s</h2><p class="wf-p">%s</p></div>' % (esc(S['h2']), md(S['intro'])))
    o.append('<ol class="wf-lijnstap">%s</ol>' % ''.join(
        '<li class="wf-stap"><i aria-hidden="true" class="wf-stap-punt"></i><h3 class="wf-stap-h">%s</h3>'
        '<p class="wf-stap-duur"><span class="wf-sr">%s: </span>%s</p></li>' % (esc(s['titel']), esc(SL['duur']), esc(s['duur']))
        for s in S['items']))
    o.append('<details class="wf-meer"><summary class="wf-meer-s">%s</summary><div class="wf-meer-in wf-stap-detail">' % esc(SL['meer']))
    for s in S['items']:
        o.append('<div class="wf-stap-blok"><p class="wf-stap-blok-h">%s <span>%s</span></p><dl class="wf-stap-dl">'
                 '<div><dt>%s</dt><dd>%s</dd></div><div><dt>%s</dt><dd>%s</dd></div></dl></div>'
                 % (esc(s['titel']), esc(s['duur']), esc(SL['wij']), md(s['wij']), esc(SL['jij']), md(s['jij'])))
    o.append('</div></details></div></section>')

    # ================================================================ 6. bewijs: Clinic3D, de cijfers groot in goud
    B = L['bewijs']
    o.append('<section aria-labelledby="wf-bewijs-h" class="wf-sec wf-bewijs" id="bewijs"><div class="wf-w">')
    o.append('<div class="wf-kop"><h2 class="wf-h2" id="wf-bewijs-h">%s</h2><p class="wf-p">%s</p></div>' % (esc(B['h2']), md(B['intro'])))
    o.append('<div class="wf-bewijs-in">')
    o.append('<figure class="wf-citaat">%s<blockquote class="wf-citaat-q"><p>%s</p></blockquote>'
             '<figcaption class="wf-citaat-b">%s</figcaption></figure>'
             % (H.img('assets/video/interview-dr-kenis-poster.webp', 1280, 800, alt=X['bewijs']['alt'], cls='wf-citaat-img',
                      srcset=[('assets/websites-f/kenis-800.webp', '800w'), ('assets/video/interview-dr-kenis-poster.webp', '1280w')],
                      sizes='(max-width: 980px) 100vw, 640px'),
                esc(B['citaat']), esc(B['bron'])))
    o.append('<ul class="wf-goud">%s</ul>' % ''.join(
        '<li><span class="wf-goud-n">%s</span><span class="wf-goud-l">%s</span></li>' % (esc(c['getal']), esc(c['label']))
        for c in B['cijfers']))
    o.append('</div><div class="wf-acties">%s</div>' % H.a(B['href'], B['link'], cls='wf-btn wf-btn-twee'))
    o.append('</div></section>')

    # ================================================================ 7. vergelijk (de details klappen open)
    VG = L['vergelijk']
    kol = VG['kolommen']
    o.append('<section aria-labelledby="wf-verg-h" class="wf-sec wf-verg" id="vergelijk"><div class="wf-w">')
    o.append('<div class="wf-kop"><h2 class="wf-h2" id="wf-verg-h">%s</h2><p class="wf-p">%s</p><p class="wf-p wf-verg-noot">%s</p></div>'
             % (esc(VG['h2']), md(VG['intro']), md(VG['noot'])))
    o.append('<details class="wf-meer"><summary class="wf-meer-s">%s</summary><div class="wf-meer-in wf-verg-in">' % esc(X['vergelijk']['meer']))
    for i, c in enumerate(kol):
        o.append('<div class="wf-keuze%s"><p class="wf-keuze-h">%s</p><dl class="wf-keuze-dl">%s</dl></div>'
                 % (' wf-keuze-wij' if i == 2 else '', esc(c),
                    ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(r['label']), esc(r['waarden'][i])) for r in VG['rijen'])))
    o.append('</div></details></div></section>')

    # ================================================================ 8. team
    T = L['team']
    o.append('<section aria-labelledby="wf-team-h" class="wf-sec wf-team" id="team"><div class="wf-w wf-team-in">')
    o.append('<ul class="wf-mensen">%s</ul>' % ''.join(
        '<li class="wf-mens">%s<div><h3 class="wf-mens-h">%s</h3><p class="wf-mens-rol">%s</p><p class="wf-mens-zin">%s</p></div></li>'
        % (H.img(p['foto'], 176, 176, alt=X['team']['alt'].replace('{naam}', p['naam']), cls='wf-mens-img'),
           esc(p['naam']), esc(p['rol']), esc(p['zin'])) for p in T['mensen']))
    o.append('<div class="wf-team-t"><h2 class="wf-h2" id="wf-team-h">%s</h2><p class="wf-p">%s</p><div class="wf-acties">%s</div></div>'
             % (esc(T['h2']), md(T['tekst']), H.a(T['href'], T['link'], cls='wf-btn wf-btn-twee')))
    o.append('</div></section>')

    # ================================================================ 9. faq
    F = L['faq']
    o.append('<section aria-labelledby="wf-faq-h" class="wf-sec wf-faqsec" id="faq"><div class="wf-w">')
    o.append('<h2 class="wf-h2" id="wf-faq-h">%s</h2><div class="wf-faq-l">%s</div>' % (esc(F['h2']), H.faq(F['items'])))
    o.append('</div></section>')

    # ================================================================ 10. per stad en verder
    ST = L['stad']
    o.append('<section aria-labelledby="wf-stad-h" class="wf-sec wf-stad" id="stad"><div class="wf-w">')
    o.append('<h2 class="wf-h2" id="wf-stad-h">%s</h2><p class="wf-p">%s</p>' % (esc(ST['h2']), md(ST['tekst'])))
    o.append('<ul class="wf-steden">%s</ul>' % ''.join('<li>%s</li>' % H.a(s['href'], s['naam'], cls='wf-stad-a') for s in ST['steden']))
    o.append('<p class="wf-regio">%s</p>' % H.a(ST['regio']['href'], ST['regio']['naam'], cls='wf-link'))
    o.append('</div></section>')

    VD = L['verder']
    o.append('<section aria-labelledby="wf-verder-h" class="wf-sec wf-verder" id="verder"><div class="wf-w">')
    o.append('<h2 class="wf-h2" id="wf-verder-h">%s</h2><div class="wf-groepen">' % esc(VD['h2']))
    for gr_ in VD['groepen']:
        o.append('<div class="wf-groep"><h3 class="wf-h3">%s</h3><ul class="wf-groep-l">%s</ul></div>'
                 % (esc(gr_['titel']), ''.join('<li>%s</li>' % H.a(l['href'], l['label']) for l in gr_['links'])))
    o.append('</div></div></section>')

    # ================================================================ 11. slot: drie gsm's, de knop omkaderd
    C = L['cta']
    o.append('<section aria-labelledby="wf-cta-h" class="wf-sec wf-slot" id="contact"><div class="wf-w wf-slot-in">')
    o.append('<div class="wf-slot-t"><h2 class="wf-h2 wf-slot-h" id="wf-cta-h">%s</h2><p class="wf-p">%s</p>'
             '<div class="wf-acties">%s%s</div></div>'
             % (esc(C['h2']), md(C['tekst']), H.book(C['knop'], 'wf-btn wf-btn-hoofd'), H.a(C['href2'], C['knop2'], cls='wf-btn wf-btn-twee')))
    o.append('<div aria-hidden="true" class="wf-waaier">')
    for i, m in enumerate(meet):
        s, ss = shot(m['id'])
        o.append(gsm_kader(H.img(s, GSM_W, GSM_H, alt='', cls='wf-waaier-img', srcset=ss, sizes='(max-width: 560px) 34vw, 210px')
                           + '<i class="wf-waaier-vak" style="%s"></i>' % vak(m['k']), 'wf-waaier-gsm wf-waaier-%d' % (i + 1)))
    o.append('</div></div></section>')
    return '\n'.join(o)
