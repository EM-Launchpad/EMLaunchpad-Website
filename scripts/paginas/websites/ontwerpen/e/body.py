# Ontwerp E: "De wand".
#
# Ideezin: zes zaken, zes websites en geen twee die op elkaar lijken: je staat er middenin.
# Bewijst: echt werk, geen sjabloon.
#
# Het ene bewegende object is de wand in de hero: twaalf schermafbeeldingen van de zes echte klantensites
# (computer en gsm, 6/11/2026) die in 3D op verschillende afstanden hangen en het volle eerste scherm vullen.
# De wand kantelt en verschuift mee met de muis (parallax), op de gsm sleep je hem opzij; op een Android-gsm
# kantelt hij ook mee met het toestel (alleen als dat zonder toestemmingsvraag kan). Niets draait vanzelf.
# Bij het scrollen schuift de wand uit elkaar en kom je in #werk, waar elke site groot hangt met een bordje.
# Zonder JS en met minder beweging: dezelfde wand, stil, in de eindstand. De zes beelden die op de gsm niet
# meteen in beeld zijn, laadt websites-e.js pas na `load` (zonder JS via <noscript>).
import html, os

PREFIX, CSS, JS, V, FILE = 'we', 'websites-e.css', 'websites-e.js', '20261208e', 'websites-e'
MONO_PRELOAD = True          # koppen en bordjes in JetBrains Mono

# De wand. Eenheden: 1 = 1/1500 van de breedte van het scherm (of 1/950 van de hoogte, wat groter is; zie CSS).
# sx, sy = waar het midden van het beeld op het scherm komt (ten opzichte van het midden van de wand, in rust);
# z = diepte (positief = dichterbij); w = breedte; a = eigen draaiing (graden); k = hoe snel het beeld naar je
# toe komt bij het scrollen; vroeg = laadt meteen (de andere laadt de JS na `load`).
# De echte x en y volgen uit sx, sy en z met het perspectief P (zelfde waarde als in websites-e.css).
P = 1150
TEGELS = [
    # id,        soort, computer: sx, sy, z, w, a               gsm: sx, sy, z, w, a                k,   vroeg
    ('amakhosi', 'd', (-290, -128,   40, 500,   6),  (   0,  -60,   40, 470,   0),  .9, True),
    ('kleinhof', 'g', (  50, -105,  210, 168,  -8),  ( 180,   25,  230, 150, -12), 1.3, True),
    ('madelyn',  'd', ( 340, -255, -170, 420,  -8),  ( 350, -240, -200, 380, -20),  .7, False),
    ('clinic3d', 'd', ( 430,  190,   20, 440, -12),  (-560,  130,   60, 420,  30), 1.0, False),
    ('bambine',  'g', ( 705,  -45,  230, 176, -26),  ( 560,   90,   90, 160, -30), 1.2, False),
    ('kleinhof', 'd', (-720, -250,  150, 400,  30),  ( 800, -140,    0, 400, -34),  .9, False),
    ('bambine',  'd', (  60,  195, -380, 380,  -2),  (-350, -230, -220, 380,  20),  .5, False),
    ('madelyn',  'g', ( 700,  330,  110, 160, -24),  (-790,  -60,    0, 160,  34),  .9, False),
    ('mett-u',   'd', ( -40, -440, -580, 420,   0),  (   0, -360, -620, 380,   0),  .4, False),
    ('clinic3d', 'g', (-980,   70,   60, 170,  30),  (-210,    5,  140, 150,  14),  .8, True),
    ('amakhosi', 'g', (1000, -250,   30, 170, -30),  (  10,  330, -320, 150,   0),  .7, False),
    ('mett-u',   'g', (-1240, -160, -60, 170,  34),  (1020,   60,  -60, 160, -36),  .6, False),
]
KLEUR = {'amakhosi': ('#452619', '#3e1e0f'), 'clinic3d': ('#ddd5c9', '#e5dacb'), 'bambine': ('#756861', '#76655b'),
         'madelyn': ('#68644f', '#6c6156'), 'kleinhof': ('#c0be9b', '#c4c1a0'), 'mett-u': ('#88a585', '#70966b')}
# lichtvlek van het scherm op de muur achter elke site in #werk (gedempte kleur uit de site zelf)
LICHT = {'amakhosi': '199,92,38', 'clinic3d': '214,196,168', 'bambine': '196,160,120', 'madelyn': '200,60,48',
         'kleinhof': '150,190,80', 'mett-u': '110,170,110'}
# gebouwd in de paginabouwer van ons platform (de andere met de hand)
PLATFORM = ('mett-u',)
SIZES_D = '(max-width: 560px) 300px, 32vw'
SIZES_G = '(max-width: 560px) 120px, 12vw'


def preload(L, lang, pre):
    """Het grootste beeld in het eerste scherm: de computer van Amakhosi, in de maat die de browser kiest."""
    return ('<link as="image" fetchpriority="high" href="%sassets/websites-e/amakhosi-desk-480.webp" imagesizes="%s" '
            'imagesrcset="%sassets/websites-e/amakhosi-desk-480.webp 480w, %sassets/websites-e/amakhosi-desk-720.webp 720w, '
            '%sassets/werk/websites/kaart-amakhosi2-960.webp 960w" rel="preload" type="image/webp"/>' % (pre, SIZES_D, pre, pre, pre))


def esc(s):
    return html.escape(str(s), quote=False)


def attr(s):
    return html.escape(str(s), quote=True)


def n(v):
    return ('%.2f' % v).rstrip('0').rstrip('.')


def desk_src(sid):
    kaart = {'amakhosi': 'amakhosi2', 'clinic3d': 'clinic3d2', 'kleinhof': 'kleinhof2', 'mett-u': 'mettu'}.get(sid, sid)
    return 'assets/websites-e/%s-desk-480.webp' % sid, 'assets/werk/websites/kaart-%s-960.webp' % kaart


def plaats(v, pre):
    """CSS-variabelen voor één stand (computer of gsm): echte x en y uit de plaats op het scherm en de diepte."""
    sx, sy, z, w, a = v
    x, y = round(sx * (P - z) / P), round(sy * (P - z) / P)
    f = max(0.0, min(0.6, -z / 650.0))            # mist: verder weg is donkerder
    b = 1 if abs(a) <= 15 and z > -300 else 0     # bordje alleen bij beelden die naar je toe staan
    return ('--%sx:%s;--%sy:%s;--%sz:%s;--%sw:%s;--%sa:%s;--%sf:%s;--%sb:%s'
            % (pre, x, pre, y, pre, z, pre, w, pre, a, pre, n(f), pre, b))


def tegel(H, t, items, i):
    sid, soort, cv, gv, k, vroeg = t
    item = items[sid]
    c = KLEUR[sid][0 if soort == 'd' else 1]
    st = '%s;%s;--k:%s;--c:%s' % (plaats(cv, ''), plaats(gv, 'm'), n(k), c)
    if soort == 'd':
        a480, a960 = desk_src(sid)
        srcset = [(a480, '480w'), (a480.replace('-480', '-720'), '720w'), (a960, '960w')]
        src, ww, hh, sizes = a480, 480, 300, SIZES_D
    else:
        b = 'assets/websites-e/%s-gsm-' % sid
        srcset = [(b + '280.webp', '280w'), (b + '560.webp', '560w')]
        src, ww, hh, sizes = b + '280.webp', 280, 606, SIZES_G
    ss = ', '.join('%s%s %s' % (H.pre, s_, d) for s_, d in srcset)
    if vroeg:
        img = ('<img alt="" class="we-t-img" decoding="async"%s height="%d" sizes="%s" src="%s%s" srcset="%s" width="%d"/>'
               % (' fetchpriority="high"' if i == 0 else '', hh, sizes, H.pre, src, ss, ww))
    else:
        # zonder src: websites-e.js zet het beeld na `load`; zonder JS toont <noscript> het meteen
        img = ('<img alt="" class="we-t-img" data-sizes="%s" data-src="%s%s" data-srcset="%s" decoding="async" height="%d" width="%d"/>'
               '<noscript><img alt="" class="we-t-img" decoding="async" height="%d" sizes="%s" src="%s%s" srcset="%s" width="%d"/></noscript>'
               % (sizes, H.pre, src, ss, hh, ww, hh, sizes, H.pre, src, ss, ww))
    if soort == 'd':
        bar = '<span class="we-t-bar">%s</span>' % esc(item['domein'])
        bord = ('<span class="we-t-bord"><b>%s</b><span>%s, %s</span></span>'
                % (esc(item['naam']), esc(item['zaak']), esc(item['gemeente'])))
        return ('<div class="we-t we-t-d" data-id="%s" style="%s"><div class="we-t-vlak">%s<span class="we-t-beeld">%s</span></div>%s</div>'
                % (sid, st, bar, img, bord))
    return ('<div class="we-t we-t-g" data-id="%s" style="%s"><div class="we-t-vlak"><span class="we-t-beeld">%s</span></div></div>'
            % (sid, st, img))


def body(L, lang, H):
    X = L['x']
    md = H.md
    items = {w['id']: w for w in L['werk']['items']}
    o = []

    # ---------------------------------------------------------------- hero: de wand
    hero = L['hero']
    o.append('<section aria-labelledby="we-h1" class="we-hero" data-hero="">')
    o.append('<div aria-hidden="true" class="we-zaal" data-wand="">')
    o.append('<div class="we-vloer"></div>')
    o.append('<div class="we-wand">')
    for i, t in enumerate(TEGELS):
        o.append(tegel(H, t, items, i))
    o.append('</div></div>')
    o.append('<div aria-hidden="true" class="we-laag"></div>')
    o.append('<div class="we-w we-hero-in">')
    o.append('<div class="we-tekst">')
    o.append('<nav aria-label="%s" class="we-kruimel">%s<span aria-hidden="true" class="we-schuin">/</span>'
             '<span aria-current="page">%s</span></nav>'
             % (attr(L['ui']['crumb_label']), H.a('Diensten', L['crumbs'][1]), esc(L['crumbs'][2])))
    o.append('<h1 class="we-h1" id="we-h1">%s</h1>' % esc(hero['h1']))
    o.append('<p class="we-lede" data-lede="">%s</p>' % md(hero['lede']))
    o.append('<div class="we-acties">%s<a class="we-btn we-btn-twee" href="#werk">%s</a></div>'
             % (H.book(hero['cta'], 'we-btn we-btn-hoofd'), esc(hero['cta2'])))
    o.append('<p class="we-noot">%s</p>' % esc(hero['cta_note']))
    o.append('</div>')
    o.append('<p aria-hidden="true" class="we-hint" hidden=""><span class="we-hint-muis">%s</span><span class="we-hint-sleep">%s</span></p>'
             % (esc(X['wand']['hint_muis']), esc(X['wand']['hint_sleep'])))
    o.append('</div></section>')

    # ---------------------------------------------------------------- werk: de zes sites, elk groot met een bordje
    W, XW = L['werk'], X['werk']
    o.append('<section aria-labelledby="we-werk-h" class="we-werk" id="werk">')
    o.append('<div class="we-w we-kop"><h2 class="we-h2 we-h2-groot" id="we-werk-h">%s</h2><p class="we-p we-p-groot">%s</p></div>'
             % (esc(W['h2']), md(W['intro'])))
    o.append('<ul class="we-zalen">')
    for j, w in enumerate(W['items']):
        sid = w['id']
        _, a960 = desk_src(sid)
        g = 'assets/websites-e/%s-gsm-' % sid
        kant = ' we-zaal-r' if j % 2 else ''
        o.append('<li class="we-zaal-i%s" id="werk-%s" style="--l:%s">' % (kant, sid, LICHT[sid]))
        o.append('<div class="we-plaat">')
        o.append('<div class="we-p-desk"><span aria-hidden="true" class="we-t-bar">%s</span>%s</div>'
                 % (esc(w['domein']), H.img(a960, 960, 600, alt=XW['alt_desk'].replace('{naam}', w['naam']), cls='we-p-img',
                                            sizes='(max-width: 760px) 92vw, 62vw')))
        o.append('<div class="we-p-gsm">%s</div>'
                 % H.img(g + '560.webp', 560, 1212, alt=XW['alt_gsm'].replace('{naam}', w['naam']), cls='we-p-img',
                         srcset=[(g + '280.webp', '280w'), (g + '560.webp', '560w')], sizes='(max-width: 760px) 34vw, 15vw'))
        o.append('</div>')
        o.append('<div class="we-bordje"><h3 class="we-bordje-h">%s</h3><p class="we-bordje-plaats">%s, %s</p>'
                 '<p class="we-bordje-wat">%s</p>'
                 '<p class="we-bordje-knop"><span class="we-bordje-l">%s</span><span class="we-knopje" lang="nl">%s</span></p>'
                 '<p class="we-bordje-bouw">%s</p><p class="we-bordje-links">%s%s</p></div>'
                 % (esc(w['naam']), esc(w['zaak']), esc(w['gemeente']), md(w['wat']), esc(XW['knop']), esc(w['actie']),
                    esc(XW['bouw']['platform' if sid in PLATFORM else 'hand']),
                    H.a(w['href'], w['domein'], cls='we-link'),
                    H.a(w['portfolio'], L['ui']['portfolio_label'], cls='we-link we-link-stil')))
        o.append('</li>')
    o.append('</ul>')
    o.append('<div class="we-w we-werk-na">')
    o.append('<details class="we-uitklap"><summary>%s</summary><div class="we-uitklap-in">%s</div></details>'
             % (esc(XW['meer_titel']), ''.join('<p class="we-p">%s</p>' % md(p) for p in XW['meer'])))
    o.append('<div class="we-acties">%s</div>' % H.a('Portfolio', W['more'], cls='we-btn we-btn-twee'))
    o.append('</div></section>')

    # ---------------------------------------------------------------- service en prijs
    P = L['prijs']
    g, gr = P['gratis'], P['groeien']
    o.append('<section aria-labelledby="we-prijs-h" class="we-sec we-prijs-sec" id="service">')
    o.append('<div class="we-w" id="prijs">')
    o.append('<h2 class="we-h2" id="we-prijs-h">%s</h2><p class="we-p">%s</p>' % (esc(P['h2']), md(P['intro'])))
    o.append('<div class="we-plannen">')
    o.append('<div class="we-plan"><h3 class="we-plan-h">%s</h3><p class="we-bedrag"><span class="we-bedrag-n">%s</span>'
             '<span class="we-bedrag-s">%s</span></p><p class="we-plan-jaar">%s</p><ul class="we-vink">%s</ul>'
             '<p class="we-plan-noot">%s</p></div>'
             % (esc(g['naam']), esc(g['prijs']), esc(g['prijs_sub']), esc(g['jaar']),
                ''.join('<li>%s</li>' % esc(r) for r in g['regels']), esc(g['noot'])))
    o.append('<p aria-hidden="true" class="we-of"><span>%s</span></p>' % esc(X['prijs']['of']))
    o.append('<div class="we-plan we-plan-groei"><h3 class="we-plan-h">%s</h3><p class="we-bedrag"><span class="we-bedrag-n">%s</span>'
             '<span class="we-bedrag-s">%s</span></p><p class="we-plan-jaar">%s</p><p class="we-plan-intro">%s</p>'
             '<ul class="we-tags">%s</ul><p class="we-plan-noot">%s</p></div>'
             % (esc(gr['naam']), esc(gr['prijs']), esc(gr['prijs_sub']), esc(gr['jaar']), esc(gr['intro']),
                ''.join('<li>%s</li>' % esc(r) for r in gr['regels']), esc(gr['noot'])))
    o.append('</div>')
    U = P['uitbreid']
    o.append('<div class="we-uit"><h3 class="we-h3">%s</h3><ul class="we-uit-l">%s</ul></div>'
             % (esc(U['titel']), ''.join('<li>%s<span class="we-uit-p">%s</span></li>'
                                         % (H.a(u['href'], u['naam']), esc(u['prijs'])) for u in U['items'])))
    o.append('<p class="we-p we-klein-p">%s</p>' % md(P['links']))
    o.append('<div class="we-acties">%s</div>' % H.book(hero['cta'], 'we-btn we-btn-hoofd'))
    o.append('</div></section>')

    # ---------------------------------------------------------------- bewijs: Clinic3D
    B = L['bewijs']
    o.append('<section aria-labelledby="we-bewijs-h" class="we-sec we-bewijs-sec" id="bewijs"><div class="we-w">')
    o.append('<h2 class="we-h2" id="we-bewijs-h">%s</h2><p class="we-p">%s</p>' % (esc(B['h2']), md(B['intro'])))
    o.append('<figure class="we-citaat"><div class="we-citaat-beeld">%s</div><div class="we-citaat-tekst">'
             '<blockquote class="we-citaat-q"><p>%s</p></blockquote><figcaption class="we-citaat-b">%s</figcaption></div></figure>'
             % (H.img('assets/video/interview-dr-kenis-poster.webp', 1280, 800, alt=X['bewijs']['alt'], cls='we-citaat-img',
                      sizes='(max-width: 760px) 92vw, 60vw'),
                esc(B['citaat']), esc(B['bron'])))
    o.append('<ul class="we-cijfers">%s</ul>'
             % ''.join('<li><span class="we-cijfer">%s</span><span class="we-cijfer-l">%s</span></li>'
                       % (esc(c['getal']), esc(c['label'])) for c in B['cijfers']))
    o.append('<div class="we-acties">%s</div>' % H.a(B['href'], B['link'], cls='we-btn we-btn-twee'))
    o.append('</div></section>')

    # ---------------------------------------------------------------- stappen
    S, XS = L['stappen'], X['stappen']
    o.append('<section aria-labelledby="we-stap-h" class="we-sec we-stap-sec" id="stappen"><div class="we-w">')
    o.append('<h2 class="we-h2" id="we-stap-h">%s</h2><p class="we-p">%s</p>' % (esc(S['h2']), md(S['intro'])))
    o.append('<ol class="we-stappen">%s</ol>'
             % ''.join('<li class="we-stap"><span class="we-stap-duur">%s</span><h3 class="we-stap-h">%s</h3></li>'
                       % (esc(s['duur']), esc(s['titel'])) for s in S['items']))
    o.append('<details class="we-uitklap"><summary>%s</summary><div class="we-uitklap-in"><dl class="we-detail">%s</dl></div></details>'
             % (esc(XS['open']), ''.join(
                 '<div class="we-detail-i"><dt>%s</dt><dd><span class="we-wie">%s</span>%s</dd><dd><span class="we-wie">%s</span>%s</dd></div>'
                 % (esc(s['titel']), esc(XS['wij']), md(s['wij']), esc(XS['jij']), md(s['jij'])) for s in S['items'])))
    o.append('</div></section>')

    # ---------------------------------------------------------------- team
    T = L['team']
    o.append('<section aria-labelledby="we-team-h" class="we-sec we-team-sec" id="team"><div class="we-w we-team">')
    o.append('<div class="we-team-tekst"><h2 class="we-h2" id="we-team-h">%s</h2><p class="we-p">%s</p>'
             '<div class="we-acties">%s</div></div>'
             % (esc(T['h2']), md(T['tekst']), H.a(T['href'], T['link'], cls='we-btn we-btn-twee')))
    o.append('<ul class="we-mensen">%s</ul>' % ''.join(
        '<li class="we-mens">%s<h3 class="we-mens-h">%s</h3><p class="we-mens-rol">%s</p><p class="we-mens-zin">%s</p></li>'
        % (H.img(p['foto'], 176, 176, alt=X['team']['alt'].replace('{naam}', p['naam']), cls='we-mens-img'),
           esc(p['naam']), esc(p['rol']), esc(p['zin'])) for p in T['mensen']))
    o.append('</div></section>')

    # ---------------------------------------------------------------- vergelijk: kort in beeld, de tabel uitklapbaar
    VG = L['vergelijk']
    o.append('<section aria-labelledby="we-verg-h" class="we-sec we-verg-sec" id="vergelijk"><div class="we-w">')
    o.append('<h2 class="we-h2" id="we-verg-h">%s</h2><p class="we-p">%s</p><p class="we-eerlijk">%s</p>'
             % (esc(VG['h2']), md(VG['intro']), md(VG['noot'])))
    kol = VG['kolommen']
    rijen = ''.join('<tr><th scope="row">%s</th>%s</tr>'
                    % (esc(r['label']), ''.join('<td class="%s" data-k="%s">%s</td>'
                                                 % ('we-wij' if i == 2 else 'we-zij', attr(kol[i]), esc(v))
                                                 for i, v in enumerate(r['waarden']))) for r in VG['rijen'])
    o.append('<details class="we-uitklap"><summary>%s</summary><div class="we-uitklap-in">'
             '<table class="we-tabel"><thead><tr><td></td>%s</tr></thead><tbody>%s</tbody></table></div></details>'
             % (esc(X['vergelijk']['open']),
                ''.join('<th class="%s" scope="col">%s</th>' % ('we-wij' if i == 2 else 'we-zij', esc(c)) for i, c in enumerate(kol)),
                rijen))
    o.append('</div></section>')

    # ---------------------------------------------------------------- faq
    F = L['faq']
    o.append('<section aria-labelledby="we-faq-h" class="we-sec we-faq-sec" id="faq"><div class="we-w">')
    o.append('<h2 class="we-h2" id="we-faq-h">%s</h2><div class="we-faq-l">%s</div>' % (esc(F['h2']), H.faq(F['items'])))
    o.append('</div></section>')

    # ---------------------------------------------------------------- per stad en verder lezen
    ST = L['stad']
    o.append('<section aria-labelledby="we-stad-h" class="we-sec we-stad-sec" id="stad"><div class="we-w">')
    o.append('<h2 class="we-h2" id="we-stad-h">%s</h2><p class="we-p">%s</p>' % (esc(ST['h2']), md(ST['tekst'])))
    o.append('<ul class="we-steden">%s<li>%s</li></ul>'
             % (''.join('<li>%s</li>' % H.a(s['href'], s['naam'], cls='we-stad') for s in ST['steden']),
                H.a(ST['regio']['href'], ST['regio']['naam'], cls='we-stad we-stad-alle')))
    o.append('</div></section>')

    VD = L['verder']
    o.append('<section aria-labelledby="we-verder-h" class="we-sec we-verder-sec" id="verder"><div class="we-w">')
    o.append('<h2 class="we-h2" id="we-verder-h">%s</h2><div class="we-verder">' % esc(VD['h2']))
    for gr_ in VD['groepen']:
        o.append('<div class="we-groep"><h3 class="we-h3">%s</h3><ul class="we-groep-l">%s</ul></div>'
                 % (esc(gr_['titel']), ''.join('<li>%s</li>' % H.a(l['href'], l['label']) for l in gr_['links'])))
    o.append('</div></div></section>')

    # ---------------------------------------------------------------- slot: de zes op een rij, en een plek voor jouw zaak
    C = L['cta']
    o.append('<section aria-labelledby="we-cta-h" class="we-slot" id="contact">')
    o.append('<div aria-hidden="true" class="we-rij">')
    for w in W['items']:
        g = 'assets/websites-e/%s-gsm-280.webp' % w['id']
        o.append('<span class="we-rij-g">%s</span>' % H.img(g, 280, 606, cls='we-rij-img'))
    o.append('<span class="we-rij-g we-rij-leeg"><b>%s</b><span>%s</span></span>' % (esc(X['slot']['leeg']), esc(X['slot']['leeg_sub'])))
    o.append('</div>')
    o.append('<div class="we-w we-slot-in"><h2 class="we-h2 we-h2-groot" id="we-cta-h">%s</h2><p class="we-p we-p-groot">%s</p>'
             % (esc(C['h2']), md(C['tekst'])))
    o.append('<div class="we-acties">%s%s</div>'
             % (H.book(C['knop'], 'we-btn we-btn-hoofd'), H.a(C['href2'], C['knop2'], cls='we-btn we-btn-twee')))
    o.append('</div></section>')
    return '\n'.join(o)
