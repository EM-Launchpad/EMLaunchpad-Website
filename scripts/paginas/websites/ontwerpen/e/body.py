# Ontwerp E: "Op elk scherm".
#
# Ideezin: wij maken jouw website, en je ziet hem hier voor je ogen werken op een computer, een tablet en een gsm.
# Bewijst: één site die zich echt herschikt (geen drie losse ontwerpen), met de boekknop die op de gsm onder je duim komt.
#
# Het ene bewegende object is het toestel in de hero: een levend voorbeeld van de website van "Jouw zaak" (een fictieve
# zaak, zichtbaar gemarkeerd met ui.example), in de huisstijl van EM Launchpad. Het is echte HTML met een echte
# responsive lay-out (container queries op de breedte van de site). Je sleept aan de greep (of kiest Computer, Tablet,
# Gsm) en de site herschikt zich live; het toestel kantelt licht mee. Zonder interactie wisselt het traag tussen de drie
# formaten, met een pauzeknop; buiten beeld en in een verborgen tabblad staat het stil.
# Zonder JS: het toestel staat stil als computer (de bediening is verborgen). Minder beweging: geen autoplay en geen
# kanteling; slepen en de drie knoppen werken wel.
# CLS: het toestel verandert alleen van breedte en hoogte vanuit een vaste linkerbovenhoek; alles wat daarbinnen van plaats
# verandert, glijdt via een transform (websites-e.js), zodat geen element meer dan 2,4 px per beeld verspringt.
#
# Daaronder #werk: de bescheiden carousel "Echt werk" met de zes echte sites (klein, beelden pas na `load`).
import html

PREFIX, CSS, JS, V, FILE = 'we', 'websites-e.css', 'websites-e.js', '20261208k', 'websites-e'
MONO_PRELOAD = True          # H1, labels en het voorbeeld in JetBrains Mono

# beelden voor de carousel: kleine afgeleiden in assets/websites-e/ (maak_beelden.py)
DESK = 'assets/websites-e/%s-desk-480.webp'
GSM = 'assets/websites-e/%s-gsm-280.webp'


def preload(L, lang, pre):
    """Geen LCP-beeld: het grootste element in het eerste scherm is tekst (de lede of het voorbeeld)."""
    return ''


def esc(s):
    return html.escape(str(s), quote=False)


def attr(s):
    return html.escape(str(s), quote=True)


def laat(H, src, w, h, alt, cls):
    """Beeld in de carousel: websites-e.js zet src pas na `load` en als de carousel in de buurt komt (budget);
    zonder JS toont <noscript> het gewone beeld."""
    return ('<img alt="" class="%s" data-alt="%s" data-src="%s%s" decoding="async" height="%d" width="%d"/>'
            '<noscript><img alt="%s" class="%s" decoding="async" height="%d" loading="lazy" src="%s%s" width="%d"/></noscript>'
            % (cls, attr(alt), H.pre, src, h, w, attr(alt), cls, h, H.pre, src, w))


PIJL = ('<svg aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" '
        'stroke-width="1.6" viewBox="0 0 16 16"><path d="M3 8h10M9 4l4 4-4 4"></path></svg>')


def hero(L, H):
    X, hr, ui = L['x'], L['hero'], L['ui']
    D = X['demo']
    o = ['<section aria-labelledby="we-h1" class="we-hero" data-hero="">', '<div class="we-hero-in">']
    # tekst links (eerst in de HTML)
    o.append('<div class="we-tekst">')
    o.append('<nav aria-label="%s" class="we-kruimel">%s<span aria-hidden="true" class="we-schuin">/</span>'
             '<span aria-current="page">%s</span></nav>'
             % (attr(ui['crumb_label']), H.a('Diensten', L['crumbs'][1]), esc(L['crumbs'][2])))
    o.append('<h1 class="we-h1" id="we-h1">%s</h1>' % esc(hr['h1']))
    o.append('<p class="we-lede" data-lede="">%s</p>' % H.md(hr['lede']))
    o.append('<div class="we-acties">%s<a class="we-btn we-btn-twee" href="#werk">%s</a></div>'
             % (H.book(hr['cta'], 'we-btn we-btn-hoofd'), esc(hr['cta2'])))
    o.append('<p class="we-noot">%s</p>' % esc(hr['cta_note']))
    o.append('</div>')

    # het toestel
    o.append('<div class="we-podium" data-podium="">')
    o.append('<p class="we-sr" id="we-demo-uitleg">%s</p>' % esc(D['uitleg']))
    o.append('<div class="we-ruimte" data-ruimte="">')
    o.append('<div class="we-draai" data-draai="">')
    o.append('<p aria-hidden="true" class="we-vb"><span class="we-vb-tag">%s</span><span class="we-vb-naam">%s</span></p>'
             % (esc(ui['example']), esc(D['naam'])))
    o.append('<div aria-hidden="true" class="we-schaduw" data-schaduw=""></div>')
    o.append('<div aria-hidden="true" class="we-toestel" data-toestel="">')
    o.append('<div class="we-band"><span class="we-adres">%s</span></div>' % esc(D['naam']))
    o.append('<div class="we-site" data-site="">')
    # elk blok is een kind van .we-site met alleen tekst (geen eigen kinderen): de JS laat de blokken glijden
    o.append('<div class="we-s we-s-logo">%s</div>' % esc(D['naam']))
    o.append('<div class="we-s we-s-nav">%s</div>' % '\u2003\u2003'.join(esc(n) for n in D['nav']))
    o.append('<div class="we-s we-s-burger"></div>')
    o.append('<div class="we-s we-s-titel">%s</div>' % esc(D['titel']))
    o.append('<div class="we-s we-s-tekst">%s</div>' % esc(D['tekst']))
    o.append('<div class="we-s we-s-beeld"></div>')
    o.append('<div class="we-s we-s-foto">%s</div>' % esc(D['beeld']))
    for i, k in enumerate(D['kaarten']):
        o.append('<div class="we-s we-s-k we-s-k%d">%s\n%s</div>' % (i + 1, esc(k['t']), esc(k['s'])))
    o.append('<div class="we-s we-s-knop">%s</div>' % esc(D['knop']))
    o.append('</div></div>')       # site, toestel
    o.append('<div aria-describedby="we-demo-uitleg" aria-label="%s" aria-orientation="horizontal" aria-valuemax="100" '
             'aria-valuemin="0" aria-valuenow="100" aria-valuetext="%s" class="we-greep" data-greep="" hidden="" role="slider" '
             'tabindex="0"><i></i></div>' % (attr(D['greep']), attr(D['formaten'][0])))
    o.append('</div></div>')       # draai, ruimte
    # bediening: zonder JS doet ze niets, dus verborgen tot websites-e.js ze toont
    o.append('<div class="we-bediening" data-bediening="" hidden="">')
    o.append('<div aria-label="%s" class="we-formaten" role="group">%s</div>'
             % (attr(D['groep']), ''.join('<button aria-pressed="%s" class="we-formaat" data-p="%d" type="button">%s</button>'
                                          % ('true' if i == 0 else 'false', i, esc(f)) for i, f in enumerate(D['formaten']))))
    o.append('<button aria-pressed="false" class="we-pauze" data-pauze="%s" data-speel="%s" type="button"><i aria-hidden="true"></i>'
             '<span>%s</span></button>' % (attr(ui['pause']), attr(ui['play']), esc(ui['pause'])))
    o.append('<span aria-hidden="true" class="we-hint">%s</span>' % esc(D['hint']))
    o.append('</div>')
    o.append('</div>')             # podium
    o.append('</div></section>')
    return o


def werk(L, H):
    W, C, X = L['werk'], L['werk']['carousel'], L['x']['werk']
    o = ['<section aria-labelledby="we-werk-h" class="we-werk" data-car="" id="werk">']
    o.append('<div class="we-w we-car-kop"><div class="we-car-tekst">')
    o.append('<p class="we-label">%s</p><h2 class="we-h2" id="we-werk-h">%s</h2><p class="we-p">%s</p><p class="we-car-lede">%s</p>'
             % (esc(C['label']), esc(W['h2']), H.md(W['intro']), esc(C['lede'])))
    o.append('</div><div class="we-car-acties">')
    o.append('<button aria-pressed="false" class="we-car-pauze we-pauze" data-pauze="%s" data-speel="%s" hidden="" type="button"><i aria-hidden="true"></i>'
             '<span>%s</span></button>' % (attr(L['ui']['pause']), attr(L['ui']['play']), esc(L['ui']['pause'])))
    o.append(H.a('Portfolio', C['alle'], cls='we-car-alle'))
    o.append('</div></div>')
    o.append('<div class="we-car-baan" data-baan=""><ul class="we-car-rij" data-rij="">')
    for w in W['items']:
        sid = w['id']
        o.append('<li class="we-kaart">')
        o.append('<p class="we-k-meta">%s <span aria-hidden="true">/</span> %s</p>' % (esc(w['zaak']), esc(w['gemeente'])))
        o.append('<h3 class="we-k-naam">%s</h3>' % esc(w['naam']))
        o.append('<div class="we-k-toestel"><span class="we-k-laptop">%s</span><span class="we-k-gsm">%s</span></div>'
                 % (laat(H, DESK % sid, 480, 300, X['alt_desk'].replace('{naam}', w['naam']), 'we-k-img'),
                    laat(H, GSM % sid, 280, 606, X['alt_gsm'].replace('{naam}', w['naam']), 'we-k-img')))
        o.append('<p class="we-k-wat">%s</p>' % ' · '.join(esc(g) for g in w['gebouwd']))
        o.append('<p class="we-k-links">%s%s</p>'
                 % (H.a(w['href'], w['domein'], cls='we-k-site'),
                    H.a(w['portfolio'], esc(C['case']) + ' ' + PIJL, cls='we-k-case', raw=True)))
        o.append('</li>')
    o.append('</ul></div>')
    o.append('<div class="we-w we-werk-na">')
    o.append('<details class="we-uitklap"><summary>%s</summary><div class="we-uitklap-in">%s</div></details>'
             % (esc(X['meer_titel']), ''.join('<p class="we-p">%s</p>' % H.md(p) for p in X['meer'])))
    o.append('</div></section>')
    return o


def body(L, lang, H):
    X = L['x']
    md = H.md
    hr = L['hero']
    o = hero(L, H) + werk(L, H)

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
    o.append('<div class="we-acties">%s</div>' % H.book(hr['cta'], 'we-btn we-btn-hoofd'))
    o.append('</div></section>')

    # ---------------------------------------------------------------- bewijs: Clinic3D (het beeld klein, de cijfers groot)
    B = L['bewijs']
    o.append('<section aria-labelledby="we-bewijs-h" class="we-sec we-bewijs-sec" id="bewijs"><div class="we-w">')
    o.append('<h2 class="we-h2" id="we-bewijs-h">%s</h2><p class="we-p">%s</p>' % (esc(B['h2']), md(B['intro'])))
    o.append('<figure class="we-citaat"><div class="we-citaat-beeld">%s</div><div class="we-citaat-tekst">'
             '<blockquote class="we-citaat-q"><p>%s</p></blockquote><figcaption class="we-citaat-b">%s</figcaption></div></figure>'
             % (H.img('assets/websites-e/kenis-poster-480.webp', 480, 300, alt=X['bewijs']['alt'], cls='we-citaat-img',
                      sizes='(max-width: 760px) 200px, 240px'),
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

    # ---------------------------------------------------------------- slot: een lege gsm voor jouw zaak
    C = L['cta']
    o.append('<section aria-labelledby="we-cta-h" class="we-slot" id="contact">')
    o.append('<div aria-hidden="true" class="we-leeg"><b>%s</b><span>%s</span></div>' % (esc(X['slot']['leeg']), esc(X['slot']['leeg_sub'])))
    o.append('<div class="we-w we-slot-in"><h2 class="we-h2 we-h2-groot" id="we-cta-h">%s</h2><p class="we-p we-p-groot">%s</p>'
             % (esc(C['h2']), md(C['tekst'])))
    o.append('<div class="we-acties">%s%s</div>'
             % (H.book(C['knop'], 'we-btn we-btn-hoofd'), H.a(C['href2'], C['knop2'], cls='we-btn we-btn-twee')))
    o.append('</div></section>')
    return '\n'.join(o)
