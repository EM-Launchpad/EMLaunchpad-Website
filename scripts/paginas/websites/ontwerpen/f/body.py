# Ontwerp F: "De reuzengsm" (ronde 3).
#
# Ideezin: één reusachtige gsm met de website van jouw zaak erop, en het moment waar het om draait: je klant
# tikt met zijn duim op de boekknop, kiest een moment en krijgt de bevestiging.
#
# Het ene bewegende object is één reusachtige gsm in CSS 3D over de volle hoogte van het eerste scherm, zwevend in
# diepte met een echte schaduw. Hij draait mee met de muis en op een gsm met slepen. Op het scherm staat geen
# klantensite maar een fictieve demo, "Jouw zaak", in de huisstijl van EM Launchpad en zichtbaar gemarkeerd als
# "Voorbeeld". Een duim tikt op de boekknop (op duimhoogte), er schuift een kiezer met momenten open, de duim kiest
# een moment en bovenaan verschijnt de bevestiging. Dat speelt traag in een lus (pauzeerbaar); de bezoeker kan zelf
# tikken. Zonder JS en met minder beweging staat de gsm stil in de eindstand: kiezer open, moment gekozen, bevestigd.
#
# Onder de hero: de bescheiden carousel "Echt werk" (#werk). De gemeten boekknop van drie echte klantensites staat
# lager, klein, als bewijs (#duim).
import html, io, json, os

PREFIX, CSS, JS, V, FILE = 'wf', 'websites-f.css', 'websites-f.js', '20261208g', 'websites-f'
MONO_PRELOAD = True          # koppen, labels en de demo in JetBrains Mono

HERE = os.path.dirname(os.path.abspath(__file__))
SITES = os.path.join(HERE, '..', '..', 'sites.json')

# De drie gemeten sites in #duim (geen 't Kleinhof: daar kan je sinds 7/11 niet meer online reserveren).
GEMETEN = ('amakhosi', 'clinic3d', 'bambine')
VERWACHT = {'amakhosi': 64.5, 'clinic3d': 44.18, 'bambine': 56.38}
GSM_W, GSM_H = 390, 844
LICHT = {'amakhosi': '#c2541c', 'clinic3d': '#c9a675', 'bambine': '#b0807a'}
RANDEN = 3                   # lagen die samen de zijkant van de gsm vormen

# De boekknop van de demo, in % van het scherm (390 x 844): zelfde maten als .wf-d-knop in websites-f.css
# (left 20, top 466, width 350, height 56 in schermeenheden).
KNOP = {'x': 5.128, 'y': 55.213, 'w': 89.744, 'h': 6.635}
DAG, UUR = 1, 1              # de eindstand: dinsdag, het tweede moment

KAL = ('<svg aria-hidden="true" class="wf-d-kal" focusable="false" viewBox="0 0 20 20"><rect height="13" rx="2.5" width="15" x="2.5" y="4.5"></rect>'
       '<path d="M2.5 8.5h15M6.5 2.5v4M13.5 2.5v4"></path></svg>')
PIJL = ('<svg aria-hidden="true" class="wf-pijl" focusable="false" viewBox="0 0 16 16"><path d="M3 8h10M9 4l4 4-4 4"></path></svg>')
VINK = '<svg aria-hidden="true" class="wf-d-vink" focusable="false" viewBox="0 0 20 20"><path d="M5 10.5l3.2 3.2L15 6.8"></path></svg>'


def shot(sid):
    """Het eerste scherm van 6/11/2026 (assets/werk/websites/), klein in #duim."""
    b = 'assets/werk/websites/%s-gsm-' % sid
    return b + '390.webp', [(b + '390.webp', '390w'), (b + '780.webp', '780w')]


def esc(s):
    return html.escape(str(s), quote=False)


def attr(s):
    return html.escape(str(s), quote=True)


def getal(v, lang, dec=1):
    s = ('%.' + str(dec) + 'f') % v
    return s if lang == 'en' else s.replace('.', ',')


def pct(v, lang):
    return getal(v, lang) + (' %' if lang == 'fr' else '%')


def meting(lang):
    """Leest de gemeten vakken uit sites.json en geeft per site de boekknop."""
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
        out.append({'id': sid, 'k': k, 'pct': pct(k['y'], lang)})
    return out


def vak(b, pre='--'):
    return '%sx:%s;%sy:%s;%sw:%s;%sh:%s' % (pre, b['x'], pre, b['y'], pre, b['w'], pre, b['h'])


def demo(L):
    """De website van "Jouw zaak" op de grote gsm. Zonder JS: de eindstand (kiezer open, moment gekozen, bevestigd).
    De knoppen zijn spans; websites-f.js maakt er knoppen van (zonder JS doen ze niets en zien ze er niet zo uit)."""
    D, ex = L['x']['demo'], L['ui']['example']
    tag = '<span class="wf-d-tag">%s</span>' % esc(ex)
    wanneer = D['wanneer'].replace('{dag}', D['dagen_lang'][DAG]).replace('{uur}', D['uren'][UUR])
    o = ['<div class="wf-demo" data-demo="" data-lees-kies="%s" data-lees-ok="%s">' % (attr(D['lees_kies']), attr(D['lees_ok']))]
    # ---- de site
    o.append('<div class="wf-d-site">')
    o.append('<div class="wf-d-kop"><i aria-hidden="true" class="wf-d-merk"></i><span class="wf-d-naam">%s</span>%s'
             '<i aria-hidden="true" class="wf-d-menu"></i></div>' % (esc(D['zaak']), tag))
    o.append('<div class="wf-d-beeld"><i aria-hidden="true" class="wf-d-zon"></i><i aria-hidden="true" class="wf-d-heuvel"></i>'
             '<span class="wf-d-beeld-t">%s</span></div>' % esc(D['beeld']))
    o.append('<p class="wf-d-boven">%s</p>' % esc(D['boven']))
    o.append('<p class="wf-d-titel">%s</p>' % esc(D['kop']))
    o.append('<p class="wf-d-tekst">%s</p>' % esc(D['tekst']))
    o.append('<span class="wf-d-knop" data-d-knop="">%s<span>%s</span></span>' % (KAL, esc(D['knop'])))
    o.append('<span class="wf-d-knop2">%s%s</span>' % (esc(D['knop2']), PIJL))
    o.append('<div class="wf-d-wat"><p class="wf-d-wat-h">%s</p><ul class="wf-d-lijst">%s</ul></div>'
             % (esc(D['wat']), ''.join('<li>%s%s</li>' % (esc(d), PIJL) for d in D['diensten'])))
    # duimzone: een benadering, geen meting (rechterduim, draaipunt net onder de rechterbenedenhoek)
    o.append('<svg aria-hidden="true" class="wf-zone" focusable="false" preserveAspectRatio="none" viewBox="0 0 390 844">'
             '<circle class="wf-zone-rand" cx="380" cy="905" r="470"></circle></svg>')
    o.append('</div>')
    o.append('<i aria-hidden="true" class="wf-d-dim" data-d-dicht=""></i>')
    # ---- de kiezer
    o.append('<div class="wf-d-blad">')
    o.append('<i aria-hidden="true" class="wf-d-greep"></i>')
    o.append('<div class="wf-d-blad-kop"><p class="wf-d-kies">%s</p>%s</div>' % (esc(D['kies']), tag))
    o.append('<div class="wf-d-dagen">%s</div>' % ''.join(
        '<span class="wf-d-dag%s" data-d-dag="%s">%s</span>' % (' is-aan' if i == DAG else '', attr(D['dagen_lang'][i]), esc(d))
        for i, d in enumerate(D['dagen'])))
    o.append('<div class="wf-d-uren">%s</div>' % ''.join(
        '<span class="wf-d-uur%s" data-d-uur="">%s</span>' % (' is-aan' if i == UUR else '', esc(u)) for i, u in enumerate(D['uren'])))
    o.append('</div>')
    # ---- de bevestiging
    o.append('<div class="wf-d-toast">%s<div class="wf-d-toast-t"><p class="wf-d-ok">%s</p>'
             '<p class="wf-d-wanneer" data-wanneer="%s">%s</p><p class="wf-d-mail">%s</p></div>%s'
             '<span class="wf-d-opnieuw" data-d-opnieuw="" hidden="">%s</span></div>'
             % (VINK, esc(D['ok']), attr(D['wanneer']), esc(wanneer), esc(D['mail']), tag, esc(D['opnieuw'])))
    # ---- de duim (alleen met JS in beweging)
    o.append('<i aria-hidden="true" class="wf-d-duim"><i class="wf-d-rimpel"></i></i>')
    o.append('<span aria-live="polite" class="wf-sr" data-d-lees=""></span>')
    o.append('</div>')
    return ''.join(o)


def body(L, lang, H):
    X = L['x']
    D, M = X['demo'], X['meet']
    md = H.md
    items = {w['id']: w for w in L['werk']['items']}
    meet = meting(lang)
    hero = L['hero']
    o = []

    # ================================================================ 1. het eerste scherm: de reuzengsm met de demo
    o.append('<section aria-labelledby="wf-h1" class="wf-hero" data-hero="">')
    o.append('<div class="wf-eerste"><div class="wf-links">')
    # ---- de tekst: rustig, linksonder op de computer, onder de gsm op een gsm
    o.append('<div class="wf-tekst">')
    o.append('<nav aria-label="%s" class="wf-kruimel">%s<span aria-hidden="true" class="wf-schuin">/</span>'
             '<span aria-current="page">%s</span></nav>'
             % (attr(L['ui']['crumb_label']), H.a('Diensten', L['crumbs'][1]), esc(L['crumbs'][2])))
    o.append('<h1 class="wf-h1" id="wf-h1">%s</h1>' % esc(hero['h1']))
    gw = L['prijs']['gratis']
    o.append('<p class="wf-prijsregel"><b>%s</b> %s, %s</p>' % (esc(gw['prijs']), esc(gw['prijs_sub']), esc(gw['jaar'])))
    o.append('<div class="wf-acties">%s<a class="wf-btn wf-btn-twee" href="#werk">%s</a></div>'
             % (H.book(hero['cta'], 'wf-btn wf-btn-hoofd'), esc(hero['cta2'])))
    o.append('<p class="wf-noot">%s</p>' % esc(hero['cta_note']))
    o.append('</div>')
    # ---- pauze en uitleg: zonder JS verborgen (de gsm staat dan stil in de eindstand)
    o.append('<div class="wf-bediening" hidden="">')
    o.append('<button aria-pressed="false" class="wf-pauze" data-pauze="%s" data-speel="%s" type="button">'
             '<i aria-hidden="true" class="wf-pauze-i"></i><span class="wf-pauze-t">%s</span></button>'
             % (attr(L['ui']['pause']), attr(L['ui']['play']), esc(L['ui']['pause'])))
    o.append('<p class="wf-hint">%s</p>' % esc(D['hint']))
    o.append('</div>')
    o.append('</div>')   # .wf-links
    # ---- de scène: licht, de grote gsm met de demo
    o.append('<figure class="wf-scene" data-gsm="" style="%s">' % vak(KNOP))
    o.append('<div class="wf-buhne">')
    o.append('<i aria-hidden="true" class="wf-licht"></i>')
    o.append('<div class="wf-toestel"><div class="wf-gsm">')
    o.append('<i aria-hidden="true" class="wf-schaduw"></i><i aria-hidden="true" class="wf-rug"></i>')
    o.append(''.join('<i aria-hidden="true" class="wf-rand" style="--i:%d"></i>' % i for i in range(1, RANDEN + 1)))
    o.append('<div class="wf-voor"><div class="wf-scherm">')
    o.append(demo(L))
    o.append('<i aria-hidden="true" class="wf-glans"></i>')
    o.append('</div></div>')
    # de lijn op de hoogte van de knop, en het label dat naast de gsm zweeft
    o.append('<i aria-hidden="true" class="wf-lijn"></i><i aria-hidden="true" class="wf-poot"></i>')
    o.append('<p aria-hidden="true" class="wf-label"><span class="wf-label-k">%s</span><span class="wf-label-t">%s</span></p>'
             % (esc(D['label_k']), esc(D['label_t'])))
    o.append('</div></div>')   # .wf-gsm, .wf-toestel
    o.append('</div>')         # .wf-buhne
    # legende: dat het een voorbeeld is, de drie momenten, en in welk pakket online afspraken zitten
    o.append('<figcaption class="wf-legende"><p class="wf-leg-kop"><span class="wf-leg-tag">%s</span> <span class="wf-leg-zaak">%s</span></p>'
             '<p class="wf-leg-titel">%s</p><ul class="wf-leg-stappen">%s</ul><p class="wf-leg-pakket">%s</p></figcaption>'
             % (esc(L['ui']['example']), esc(D['zaak']), esc(D['titel']),
                ''.join('<li class="wf-leg-stap"><i aria-hidden="true" class="wf-leg-i wf-leg-i-%d"></i>%s</li>' % (i + 1, esc(s))
                        for i, s in enumerate(D['stappen'])), esc(D['pakket'])))
    o.append('</figure>')
    o.append('</div>')   # .wf-eerste
    # ---- de lede: net onder het eerste scherm, groot en rustig
    o.append('<div class="wf-w wf-lede-band"><p class="wf-lede" data-lede="">%s</p></div>' % md(hero['lede']))
    o.append('</section>')

    # ================================================================ 2. echt werk: de bescheiden carousel
    W = L['werk']
    C = W['carousel']
    o.append('<section aria-labelledby="wf-werk-h" class="wf-car" data-car="" id="werk">')
    o.append('<div class="wf-w wf-car-kop"><div class="wf-car-kop-t"><p class="wf-car-label">%s</p>'
             '<h2 class="wf-h2" id="wf-werk-h">%s</h2><p class="wf-p wf-car-lede">%s</p><p class="wf-p wf-car-intro">%s</p></div>'
             % (esc(C['label']), esc(W['h2']), esc(C['lede']), md(W['intro'])))
    o.append('<div class="wf-car-rechts"><button aria-pressed="false" class="wf-pauze wf-car-pauze" data-pauze="%s" data-speel="%s" hidden="" type="button">'
             '<i aria-hidden="true" class="wf-pauze-i"></i><span class="wf-pauze-t">%s</span></button>%s</div></div>'
             % (attr(L['ui']['pause']), attr(L['ui']['play']), esc(L['ui']['pause']),
                H.a('Portfolio', C['alle'], cls='wf-car-alle')))
    o.append('<div aria-label="%s" class="wf-car-baan" data-car-baan="" role="region" tabindex="0"><ul class="wf-car-rij" data-car-rij="">'
             % attr(X['werk']['rij']))
    for w in W['items']:
        kaart = w['kaart'].replace('assets/werk/websites/', 'assets/websites-f/').replace('-960.webp', '-480.webp')
        gsm = 'assets/websites-f/%s-gsm-300.webp' % w['id']
        o.append('<li class="wf-car-kaart"><div class="wf-car-toestel">'
                 '<span class="wf-car-laptop">%s</span><span class="wf-car-gsm">%s</span></div>'
                 % (H.img(kaart, 480, 300, alt=X['werk']['alt'].replace('{domein}', w['domein']), cls='wf-car-img',
                          srcset=[(kaart, '480w'), (w['kaart'], '960w')], sizes='(max-width: 560px) 54vw, 250px'),
                    H.img(gsm, 300, 649, alt='', cls='wf-car-img')))
        o.append('<div class="wf-car-t"><h3 class="wf-car-naam">%s</h3><p class="wf-car-plaats">%s, %s</p>'
                 '<p class="wf-car-wat">%s</p><p class="wf-car-links">%s%s</p></div></li>'
                 % (esc(w['naam']), esc(w['zaak']), esc(w['gemeente']), esc(' · '.join(w['gebouwd'])),
                    H.a(w['portfolio'], esc(C['case']) + PIJL, cls='wf-car-case', raw=True),
                    H.a(w['href'], w['domein'], cls='wf-car-dom')))
    o.append('</ul></div>')
    o.append('</section>')

    # ================================================================ 3. op duimhoogte: de gemeten boekknop, klein
    o.append('<section aria-labelledby="wf-duim-h" class="wf-sec wf-duim" id="duim"><div class="wf-w">')
    o.append('<div class="wf-kop"><h2 class="wf-h2" id="wf-duim-h">%s</h2><p class="wf-p">%s</p></div>' % (esc(M['h2']), md(M['kort'])))
    o.append('<ol class="wf-drie">')
    for m in meet:
        w = items[m['id']]
        s, ss = shot(m['id'])
        o.append('<li class="wf-cijfer" style="%s;--licht:%s">' % (vak(m['k']), LICHT[m['id']]))
        o.append('<div aria-hidden="true" class="wf-cijfer-gsm"><div class="wf-cijfer-scherm">%s<i class="wf-cijfer-vak"></i></div>'
                 '<i class="wf-cijfer-lijn"></i></div>'
                 % H.img(s, GSM_W, GSM_H, alt='', cls='wf-cijfer-img', srcset=ss, sizes='110px'))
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

    # ================================================================ 6. bewijs: Clinic3D, de cijfers in goud, het portret klein
    B = L['bewijs']
    o.append('<section aria-labelledby="wf-bewijs-h" class="wf-sec wf-bewijs" id="bewijs"><div class="wf-w">')
    o.append('<div class="wf-kop"><h2 class="wf-h2" id="wf-bewijs-h">%s</h2><p class="wf-p">%s</p></div>' % (esc(B['h2']), md(B['intro'])))
    o.append('<div class="wf-bewijs-in">')
    o.append('<figure class="wf-citaat"><blockquote class="wf-citaat-q"><p>%s</p></blockquote>'
             '<figcaption class="wf-citaat-b">%s<span>%s</span></figcaption></figure>'
             % (esc(B['citaat']),
                H.img('assets/websites-f/kenis-240.webp', 240, 240, alt=X['bewijs']['alt'], cls='wf-citaat-img'),
                esc(B['bron'])))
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

    # ================================================================ 11. slot: de bevestiging van de demo, nog eens klein
    CT = L['cta']
    wanneer = D['wanneer'].replace('{dag}', D['dagen_lang'][DAG]).replace('{uur}', D['uren'][UUR])
    o.append('<section aria-labelledby="wf-cta-h" class="wf-sec wf-slot" id="contact"><div class="wf-w wf-slot-in">')
    o.append('<div class="wf-slot-t"><h2 class="wf-h2 wf-slot-h" id="wf-cta-h">%s</h2><p class="wf-p">%s</p>'
             '<div class="wf-acties">%s%s</div></div>'
             % (esc(CT['h2']), md(CT['tekst']), H.book(CT['knop'], 'wf-btn wf-btn-hoofd'), H.a(CT['href2'], CT['knop2'], cls='wf-btn wf-btn-twee')))
    o.append('<div aria-hidden="true" class="wf-slot-toast">%s<div class="wf-d-toast-t"><p class="wf-d-ok">%s</p><p class="wf-d-wanneer">%s</p>'
             '<p class="wf-d-mail">%s</p></div><span class="wf-d-tag">%s</span></div>'
             % (VINK, esc(D['ok']), esc(wanneer), esc(D['mail']), esc(L['ui']['example'])))
    o.append('</div></section>')
    return '\n'.join(o)
