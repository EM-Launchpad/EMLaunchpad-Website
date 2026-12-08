# Ontwerp B: "Op duimhoogte".
#
# Ideezin: je klant boekt op de gsm met zijn duim; op de sites die we bouwden meten we waar de boekknop
# staat, en hier zie je dat op één echte gsm.
#
# Het ene bewegende object is de gsm in de hero: de schermafbeelding van het eerste scherm van een echte
# klantensite (390 x 844, 6/11/2026), met daarover de duimzone (een benadering, getekend als zone) en het
# gemeten vak van de boekknop (uit sites.json). De bezoeker wisselt zelf van zaak (knoppen onder de gsm of
# vegen over het scherm) en kiest de duim (rechts of links). Het scherm scrolt nooit vanzelf.
# Zonder JS: Amakhosi staat op de gsm in de eindstand, de cijfers van de drie sites staan als tekst in de
# meetstaat ernaast. De knoppen om te wisselen hebben het hidden-attribuut tot websites-b.js ze toont.
import io, json, os

PREFIX, CSS, JS, V, FILE = 'wb', 'websites-b.css', 'websites-b.js', '20261208b', 'websites-b'
MONO_PRELOAD = True          # koppen in JetBrains Mono

HERE = os.path.dirname(os.path.abspath(__file__))
SITES = os.path.join(HERE, '..', '..', 'sites.json')

# De drie gemeten sites op de gsm (geen 't Kleinhof: daar kan je sinds 7/11 niet meer online reserveren).
GEMETEN = ('amakhosi', 'clinic3d', 'bambine')
# Een tweede boekknop in de balk bovenaan (index in de lijst van knoppen van die site in sites.json).
TWEEDE = {'clinic3d': 0}
# Controle: de bovenkant van de boekknop zoals in de opdracht (6/11/2026). Verandert sites.json, dan stopt de bouw.
VERWACHT = {'amakhosi': 64.5, 'clinic3d': 44.18, 'bambine': 56.38}
GSM_W, GSM_H = 390, 844


def preload(L, lang, pre):
    """Het eerste scherm van Amakhosi is het grootste beeld boven de vouw (LCP op de computer)."""
    return ('<link as="image" fetchpriority="high" href="%sassets/werk/websites/amakhosi-gsm-780.webp" '
            'imagesizes="(max-width: 640px) 236px, 296px" '
            'imagesrcset="%sassets/werk/websites/amakhosi-gsm-390.webp 390w, %sassets/werk/websites/amakhosi-gsm-780.webp 780w" '
            'rel="preload" type="image/webp"/>' % (pre, pre, pre))


def esc(s):
    import html
    return html.escape(str(s), quote=False)


def attr(s):
    import html
    return html.escape(str(s), quote=True)


def getal(v, lang, dec=1):
    s = ('%.' + str(dec) + 'f') % v
    return s if lang == 'en' else s.replace('.', ',')


def pct(v, lang):
    return getal(v, lang) + (' %' if lang == 'fr' else '%')


def px(v):
    return '%d px' % round(v)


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
        out.append({
            'id': sid, 'k': k, 'k2': k2,
            'pct': pct(k['y'], lang),
            'px': px(k['y'] * GSM_H / 100),
            'maat': '%d × %d px' % (round(k['w'] * GSM_W / 100), round(k['h'] * GSM_H / 100)),
        })
    return out


def vak(b):
    return '--x:%s;--y:%s;--w:%s;--h:%s' % (b['x'], b['y'], b['w'], b['h'])


def body(L, lang, H):
    X = L['x']
    G, M = X['gsm'], X['meet']
    md = H.md
    items = {w['id']: w for w in L['werk']['items']}
    meet = meting(lang)
    o = []

    def lees(m):
        n = items[m['id']]['naam']
        return G['lees'].replace('{naam}', n).replace('{px}', m['px']).replace('{pct}', m['pct']) + ' ' + G['waar'][m['id']]

    def shot(sid):
        b = 'assets/werk/websites/%s-gsm-' % sid
        return b + '780.webp', [(b + '390.webp', '390w'), (b + '780.webp', '780w')]

    # ---------------------------------------------------------------- hero: uitleg links, gsm rechts
    hero = L['hero']
    o.append('<section aria-labelledby="wb-h1" class="wb-top">')
    o.append('<div class="wb-w wb-top-grid">')
    o.append('<div class="wb-intro">')
    o.append('<nav aria-label="%s" class="wb-kruimel">%s<span aria-hidden="true" class="wb-schuin">/</span>'
             '<span aria-current="page">%s</span></nav>'
             % (attr(L['ui']['crumb_label']), H.a('Diensten', L['crumbs'][1]), esc(L['crumbs'][2])))
    o.append('<h1 class="wb-h1" id="wb-h1">%s</h1>' % esc(hero['h1']))
    o.append('<p class="wb-lede" data-lede="">%s</p>' % md(hero['lede']))
    o.append('<div class="wb-acties">%s<a class="wb-btn wb-btn-twee" href="#werk">%s</a></div>'
             % (H.book(hero['cta'], 'wb-btn wb-btn-hoofd'), esc(hero['cta2'])))
    o.append('<p class="wb-noot">%s</p>' % esc(hero['cta_note']))
    o.append('</div>')

    # ---- de gsm
    eerst = meet[0]
    naam0 = items[eerst['id']]['naam']
    src, srcset = shot(eerst['id'])
    o.append('<figure class="wb-toestel" data-gsm="" id="gsm" style="%s">' % vak(eerst['k']))
    o.append('<div class="wb-gsm">')
    # meetlat naast het scherm: 0 bovenaan, 100 onderaan het eerste scherm; het merk volgt de bovenkant van de knop
    o.append('<div aria-hidden="true" class="wb-lat"><span class="wb-lat-0">0</span><span class="wb-lat-50">50</span>'
             '<span class="wb-lat-100">100%s</span><span class="wb-lat-merk"><b class="wb-lat-pct">%s</b></span></div>'
             % (' %' if lang == 'fr' else '%', esc(eerst['pct'])))
    o.append('<div class="wb-scherm">')
    o.append(H.img(src, GSM_W, GSM_H, alt=G['alt'].replace('{naam}', naam0), cls='wb-shot', eager=True,
                   srcset=srcset, sizes='(max-width: 640px) 236px, 296px'))
    # duimzone: een benadering, geen meting. Rechterduim: draaipunt net onder de rechterbenedenhoek.
    o.append('<svg aria-hidden="true" class="wb-zone" focusable="false" preserveAspectRatio="none" viewBox="0 0 390 844">'
             '<defs><pattern height="9" id="wb-arcering" patternTransform="rotate(40)" patternUnits="userSpaceOnUse" width="9">'
             '<line class="wb-arc-lijn" x1="0" x2="0" y1="0" y2="9"></line></pattern></defs>'
             '<g class="wb-zone-g">'
             '<path class="wb-zone-vlak" d="M-128 900a500 500 0 1 0 1000 0a500 500 0 1 0 -1000 0zM252 900a120 120 0 1 0 240 0a120 120 0 1 0 -240 0z" fill-rule="evenodd"></path>'
             '<circle class="wb-zone-rand" cx="372" cy="900" r="500"></circle>'
             '</g></svg>')
    k2 = eerst['k2']
    o.append('<span aria-hidden="true" class="wb-vak"><span class="wb-vak-tag">%s</span></span>' % esc(G['knop']))
    o.append('<span aria-hidden="true" class="wb-vak wb-vak-2"%s style="%s"><span class="wb-vak-tag">%s</span></span>'
             % ('' if k2 else ' hidden=""', vak(k2) if k2 else '--x:0;--y:0;--w:0;--h:0', esc(G['knop2'])))
    o.append('</div></div>')

    # keuze van de zaak, onder de gsm (binnen duimbereik op een gsm). Zonder JS verborgen.
    o.append('<div aria-label="%s" class="wb-kies" hidden="" role="group">' % attr(G['kies']))
    for i, m in enumerate(meet):
        w = items[m['id']]
        s, ss = shot(m['id'])
        data = {'id': m['id'], 'src': H.pre + s, 'srcset': ', '.join('%s%s %s' % (H.pre, a, d) for a, d in ss),
                'alt': G['alt'].replace('{naam}', w['naam']),
                'k': [m['k'][c] for c in 'xywh'], 'k2': [m['k2'][c] for c in 'xywh'] if m['k2'] else None,
                'pct': m['pct'],
                'lees': lees(m)}
        o.append('<button aria-pressed="%s" class="wb-kies-b" data-m="%s" type="button">'
                 '<span class="wb-kies-naam">%s</span><span class="wb-kies-pct">%s</span></button>'
                 % ('true' if i == 0 else 'false', attr(json.dumps(data, ensure_ascii=False, separators=(',', ':'))),
                    esc(w['naam']), esc(m['pct'])))
    o.append('</div>')
    o.append('<div aria-label="%s" class="wb-hand" hidden="" role="group"><span class="wb-hand-v">%s</span>'
             '<button aria-pressed="true" class="wb-hand-b" data-hand="r" type="button">%s</button>'
             '<button aria-pressed="false" class="wb-hand-b" data-hand="l" type="button">%s</button></div>'
             % (attr(G['hand']), esc(G['hand']), esc(G['rechts']), esc(G['links'])))
    o.append('<p class="wb-hint" hidden="">%s</p>' % esc(G['hint']))
    o.append('<figcaption class="wb-cap"><span class="wb-cap-t">%s</span><span class="wb-cap-m">%s</span>'
             '<span aria-live="polite" class="wb-lees">%s</span>'
             '<span class="wb-legende"><span class="wb-leg wb-leg-zone">%s</span><span class="wb-leg wb-leg-knop">%s</span></span>'
             '<span class="wb-cap-uitleg">%s</span></figcaption>'
             % (esc(G['titel']), esc(G['maat']),
                esc(lees(eerst)),
                esc(G['zone']), esc(G['knop']), esc(G['uitleg'])))
    o.append('</figure>')

    # ---- de meetstaat: de cijfers van de drie sites als gewone tekst
    o.append('<section aria-labelledby="wb-meet-h" class="wb-meet">')
    o.append('<h2 class="wb-h2" id="wb-meet-h">%s</h2>' % esc(M['h2']))
    o.append('<p class="wb-p">%s</p>' % md(M['tekst']))
    o.append('<table class="wb-meetstaat"><thead><tr>%s</tr></thead><tbody>'
             % ''.join('<th scope="col">%s</th>' % esc(c) for c in M['kolommen']))
    for i, m in enumerate(meet):
        w = items[m['id']]
        o.append('<tr class="wb-rij%s" data-id="%s"><th scope="row"><span class="wb-rij-naam">%s</span>'
                 '<span class="wb-rij-zaak">%s, %s</span></th>'
                 '<td><span class="wb-rij-pct">%s</span><span class="wb-rij-px">%s</span></td><td>%s</td></tr>'
                 % (' is-aan' if i == 0 else '', m['id'], esc(w['naam']), esc(w['zaak']), esc(w['gemeente']),
                    esc(m['pct']), esc(m['px']), esc(m['maat'])))
    o.append('</tbody></table>')
    o.append('<p class="wb-klein">%s %s</p>' % (esc(M['noot']), esc(M['tweede'])))
    o.append('<p class="wb-p">%s</p>' % md(M['zone']))
    o.append('<h3 class="wb-h3">%s</h3><p class="wb-p">%s</p>' % (esc(X['duim']['h3']), md(X['duim']['tekst'])))
    o.append('</section>')
    o.append('</div></section>')

    # ---------------------------------------------------------------- werk: zes sites
    W = L['werk']
    gm = {m['id']: m for m in meet}
    o.append('<section aria-labelledby="wb-werk-h" class="wb-sec" id="werk"><div class="wb-w">')
    o.append('<h2 class="wb-h2" id="wb-werk-h">%s</h2><p class="wb-p wb-intro-p">%s</p>' % (esc(W['h2']), md(W['intro'])))
    o.append('<ul class="wb-kaarten">')
    for w in W['items']:
        tag = ''
        if w['id'] in gm:
            tag = '<p class="wb-kaart-meting">%s</p>' % esc(X['werk']['gemeten'].replace('{pct}', gm[w['id']]['pct']))
        # op de gsm het eerste scherm van de site op de gsm (bijgesneden, assets/websites-b/), anders de computer
        pic = ('<picture class="wb-kaart-pic"><source height="320" media="(max-width: 640px)" srcset="%sassets/websites-b/%s-gsm-240.webp" width="240"/>%s</picture>'
               % (H.pre, w['id'], H.img(w['kaart'], 960, 600, alt=w['naam'] + ', ' + w['domein'], cls='wb-kaart-img',
                                        sizes='(max-width: 980px) 45vw, 360px')))
        o.append('<li class="wb-kaart">%s<h3 class="wb-kaart-h">%s</h3><p class="wb-kaart-plaats">%s, %s</p>'
                 '<p class="wb-kaart-wat">%s</p>%s<p class="wb-kaart-links">%s%s</p></li>'
                 % (pic,
                    esc(w['naam']), esc(w['zaak']), esc(w['gemeente']), md(w['wat']), tag,
                    H.a(w['href'], w['domein'], cls='wb-link'),
                    H.a(w['portfolio'], L['ui']['portfolio_label'], cls='wb-link wb-link-stil')))
    o.append('</ul>')
    o.append('<div class="wb-acties wb-acties-onder">%s</div>' % H.a('Portfolio', W['more'], cls='wb-btn wb-btn-twee'))
    o.append('</div></section>')

    # ---------------------------------------------------------------- service en prijs
    P = L['prijs']
    g, gr = P['gratis'], P['groeien']
    o.append('<section aria-labelledby="wb-prijs-h" class="wb-sec" id="service"><div class="wb-w">')
    o.append('<div id="prijs">')
    o.append('<h2 class="wb-h2" id="wb-prijs-h">%s</h2><p class="wb-p wb-intro-p">%s</p>' % (esc(P['h2']), md(P['intro'])))
    o.append('<div class="wb-plannen">')
    o.append('<div class="wb-plan"><h3 class="wb-plan-h">%s</h3><p class="wb-bedrag"><span class="wb-bedrag-n">%s</span>'
             '<span class="wb-bedrag-s">%s</span></p><p class="wb-plan-jaar">%s</p><ul class="wb-vink">%s</ul>'
             '<p class="wb-plan-noot">%s</p></div>'
             % (esc(g['naam']), esc(g['prijs']), esc(g['prijs_sub']), esc(g['jaar']),
                ''.join('<li>%s</li>' % esc(r) for r in g['regels']), esc(g['noot'])))
    o.append('<p aria-hidden="true" class="wb-of">%s</p>' % esc(X['prijs']['of']))
    o.append('<div class="wb-plan wb-plan-groei"><h3 class="wb-plan-h">%s</h3><p class="wb-bedrag"><span class="wb-bedrag-n">%s</span>'
             '<span class="wb-bedrag-s">%s</span></p><p class="wb-plan-jaar">%s</p><p class="wb-plan-intro">%s</p>'
             '<ul class="wb-vink wb-vink-2">%s</ul><p class="wb-plan-noot">%s</p></div>'
             % (esc(gr['naam']), esc(gr['prijs']), esc(gr['prijs_sub']), esc(gr['jaar']), esc(gr['intro']),
                ''.join('<li>%s</li>' % esc(r) for r in gr['regels']), esc(gr['noot'])))
    o.append('</div>')
    U = P['uitbreid']
    o.append('<div class="wb-uit"><h3 class="wb-h3">%s</h3><ul class="wb-uit-l">%s</ul></div>'
             % (esc(U['titel']), ''.join('<li>%s<span class="wb-uit-p">%s</span></li>'
                                         % (H.a(u['href'], u['naam']), esc(u['prijs'])) for u in U['items'])))
    o.append('<p class="wb-p">%s</p>' % md(P['links']))
    o.append('<div class="wb-acties wb-acties-onder">%s</div>' % H.book(hero['cta'], 'wb-btn wb-btn-hoofd'))
    o.append('</div></div></section>')

    # ---------------------------------------------------------------- stappen
    S = L['stappen']
    SL = X['stappen']
    o.append('<section aria-labelledby="wb-stap-h" class="wb-sec" id="stappen"><div class="wb-w">')
    o.append('<h2 class="wb-h2" id="wb-stap-h">%s</h2><p class="wb-p wb-intro-p">%s</p>' % (esc(S['h2']), md(S['intro'])))
    o.append('<ol class="wb-stappen">')
    for s in S['items']:
        o.append('<li class="wb-stap"><div class="wb-stap-kop"><h3 class="wb-stap-h">%s</h3>'
                 '<p class="wb-stap-duur"><span class="wb-sr">%s: </span>%s</p></div>'
                 '<dl class="wb-stap-dl"><div><dt>%s</dt><dd>%s</dd></div><div><dt>%s</dt><dd>%s</dd></div></dl></li>'
                 % (esc(s['titel']), esc(SL['duur']), esc(s['duur']), esc(SL['wij']), md(s['wij']), esc(SL['jij']), md(s['jij'])))
    o.append('</ol></div></section>')

    # ---------------------------------------------------------------- bewijs: Clinic3D
    B = L['bewijs']
    o.append('<section aria-labelledby="wb-bewijs-h" class="wb-sec" id="bewijs"><div class="wb-w">')
    o.append('<h2 class="wb-h2" id="wb-bewijs-h">%s</h2><p class="wb-p wb-intro-p">%s</p>' % (esc(B['h2']), md(B['intro'])))
    o.append('<div class="wb-bewijs">')
    o.append('<figure class="wb-citaat">%s<blockquote class="wb-citaat-q"><p>%s</p></blockquote>'
             '<figcaption class="wb-citaat-b">%s</figcaption></figure>'
             % (H.img('assets/video/interview-dr-kenis-poster.webp', 1280, 800, alt=X['bewijs']['alt'], cls='wb-citaat-img',
                      sizes='(max-width: 980px) 92vw, 540px'),
                esc(B['citaat']), esc(B['bron'])))
    o.append('<div class="wb-cijfers"><ul class="wb-cijfers-l">%s</ul><div class="wb-acties wb-acties-onder">%s</div></div>'
             % (''.join('<li><span class="wb-cijfer">%s</span><span class="wb-cijfer-l">%s</span></li>'
                        % (esc(c['getal']), esc(c['label'])) for c in B['cijfers']),
                H.a(B['href'], B['link'], cls='wb-btn wb-btn-twee')))
    o.append('</div></div></section>')

    # ---------------------------------------------------------------- vergelijk
    VG = L['vergelijk']
    o.append('<section aria-labelledby="wb-verg-h" class="wb-sec" id="vergelijk"><div class="wb-w">')
    o.append('<h2 class="wb-h2" id="wb-verg-h">%s</h2><p class="wb-p wb-intro-p">%s</p>' % (esc(VG['h2']), md(VG['intro'])))
    kol = VG['kolommen']
    o.append('<table class="wb-tabel"><thead><tr><td class="wb-tabel-leeg"></td>%s</tr></thead><tbody>'
             % ''.join('<th class="%s" scope="col">%s</th>' % ('wb-wij' if i == 2 else 'wb-zij', esc(c)) for i, c in enumerate(kol)))
    for r in VG['rijen']:
        o.append('<tr><th scope="row">%s</th>%s</tr>'
                 % (esc(r['label']), ''.join('<td class="%s" data-k="%s">%s</td>'
                                              % ('wb-wij' if i == 2 else 'wb-zij', attr(kol[i]), esc(v))
                                              for i, v in enumerate(r['waarden']))))
    o.append('</tbody></table><p class="wb-p wb-verg-noot">%s</p></div></section>' % md(VG['noot']))

    # ---------------------------------------------------------------- team
    T = L['team']
    o.append('<section aria-labelledby="wb-team-h" class="wb-sec" id="team"><div class="wb-w wb-team">')
    o.append('<div class="wb-team-tekst"><h2 class="wb-h2" id="wb-team-h">%s</h2><p class="wb-p">%s</p>'
             '<div class="wb-acties wb-acties-onder">%s</div></div>'
             % (esc(T['h2']), md(T['tekst']), H.a(T['href'], T['link'], cls='wb-btn wb-btn-twee')))
    o.append('<ul class="wb-mensen">%s</ul>' % ''.join(
        '<li class="wb-mens">%s<div><h3 class="wb-mens-h">%s</h3><p class="wb-mens-rol">%s</p><p class="wb-mens-zin">%s</p></div></li>'
        % (H.img(p['foto'], 176, 176, alt=X['team']['alt'].replace('{naam}', p['naam']), cls='wb-mens-img'),
           esc(p['naam']), esc(p['rol']), esc(p['zin'])) for p in T['mensen']))
    o.append('</div></section>')

    # ---------------------------------------------------------------- faq
    F = L['faq']
    o.append('<section aria-labelledby="wb-faq-h" class="wb-sec" id="faq"><div class="wb-w">')
    o.append('<h2 class="wb-h2" id="wb-faq-h">%s</h2><div class="wb-faq-l">%s</div>' % (esc(F['h2']), H.faq(F['items'])))
    o.append('</div></section>')

    # ---------------------------------------------------------------- per stad
    ST = L['stad']
    o.append('<section aria-labelledby="wb-stad-h" class="wb-sec" id="stad"><div class="wb-w">')
    o.append('<h2 class="wb-h2" id="wb-stad-h">%s</h2><p class="wb-p wb-intro-p">%s</p>' % (esc(ST['h2']), md(ST['tekst'])))
    o.append('<ul class="wb-steden">%s</ul>' % ''.join('<li>%s</li>' % H.a(s['href'], s['naam'], cls='wb-stad')
                                                    for s in ST['steden']))
    o.append('<p class="wb-regio">%s</p>' % H.a(ST['regio']['href'], ST['regio']['naam'], cls='wb-link'))
    o.append('</div></section>')

    # ---------------------------------------------------------------- verder lezen
    VD = L['verder']
    o.append('<section aria-labelledby="wb-verder-h" class="wb-sec" id="verder"><div class="wb-w">')
    o.append('<h2 class="wb-h2" id="wb-verder-h">%s</h2><div class="wb-verder">' % esc(VD['h2']))
    for gr_ in VD['groepen']:
        o.append('<div class="wb-groep"><h3 class="wb-h3">%s</h3><ul class="wb-groep-l">%s</ul></div>'
                 % (esc(gr_['titel']), ''.join('<li>%s</li>' % H.a(l['href'], l['label']) for l in gr_['links'])))
    o.append('</div></div></section>')

    # ---------------------------------------------------------------- slot
    C = L['cta']
    o.append('<section aria-labelledby="wb-cta-h" class="wb-sec wb-slot" id="contact"><div class="wb-w">')
    o.append('<h2 class="wb-h2" id="wb-cta-h">%s</h2><p class="wb-p wb-intro-p">%s</p>' % (esc(C['h2']), md(C['tekst'])))
    o.append('<div class="wb-acties wb-acties-onder">%s%s</div>'
             % (H.book(C['knop'], 'wb-btn wb-btn-hoofd'), H.a(C['href2'], C['knop2'], cls='wb-btn wb-btn-twee')))
    o.append('</div></section>')
    return '\n'.join(o)
