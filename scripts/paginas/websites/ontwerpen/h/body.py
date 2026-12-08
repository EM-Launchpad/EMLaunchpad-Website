# Ontwerp H, "Jouw naam, groot" (ronde 3). Vroeger "Proefdruk" (de kop van een klant in haar eigen letters);
# sinds ronde 3 staat er in het eerste scherm niets meer van een klant.
#
# Ideezin: het eerste scherm zet de naam van jouw zaak reusachtig neer, in vijf sferen met eigen letters en kleuren,
# en je typt je eigen naam erin.
# Bewijst: een website die op jouw zaak lijkt, begint bij jouw naam; de letters en kleuren kies je niet uit een sjabloon.
#
# Het ene bewegende object is het eerste scherm zelf: "Jouw zaak" over de volle breedte, zo groot als het vlak
# toelaat (container-eenheden, de breedte in em wordt bij de bouw gemeten in Archivo 800). Zonder interactie wisselt
# de naam traag van sfeer (strak, warm, speels, klassiek, stoer: elk een eigen OFL-lettertype en een eigen donker
# kleurveld), met een pauzeknop. De bezoeker typt zijn eigen naam in een gewoon tekstveld met label (geen formulier,
# niets wordt verstuurd of bewaard; getoond met textContent) of kiest zelf een sfeer. Alles is zichtbaar "Voorbeeld".
#   Zonder JS: "Jouw zaak" in Archivo (sfeer strak); het tekstveld, de sferen en de pauzeknop zijn verborgen.
#   Minder beweging: geen automatische wissel en geen veegbeweging; typen en kiezen werken wel (meteen).
# Lettertypes: Archivo en JetBrains Mono van de site; Young Serif, Shrikhand, Instrument Serif (italic) en
# Unbounded 800 als subset onder assets/websites-h/fonts/ (OFL, zie OFL.txt), pas geladen na de load.
# Daaronder de carousel "Echt werk" (#werk): kaarten met de echte site op laptop en gsm (h/beelden.py).
import html
import os

from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

PREFIX, CSS, JS, V, FILE = 'wh', 'websites-h.css', 'websites-h.js', '20261208k', 'websites-h'
MONO_PRELOAD = True   # labels, kruimelpad en sferen staan in JetBrains Mono
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
LS = -0.045           # letter-spacing van de sfeer strak (moet gelijk zijn aan .wh-s-strak in websites-h.css)
_BREEDTE = {}


def _e(s):
    return html.escape(str(s), quote=False)


def _attr(s):
    return html.escape(str(s), quote=True)


def _em(tekst):
    """Breedte van tekst in em, in Archivo 800 met de letter-spacing van de sfeer strak (zonder kerning: iets te
    breed, dus veilig). Zo staat "Jouw zaak" zonder JS al op de juiste maat, en hoeft JS de eerste stand niet te
    herschalen (geen verschuiving)."""
    if 'f' not in _BREEDTE:
        f = instancer.instantiateVariableFont(TTFont(os.path.join(R, 'assets', 'fonts', 'archivo-latin.woff2')), {'wght': 800})
        _BREEDTE['f'] = (f.getBestCmap(), f['hmtx'].metrics, f['head'].unitsPerEm)
    cm, hm, upm = _BREEDTE['f']
    return sum(hm[cm[ord(c)]][0] for c in tekst) / upm + LS * len(tekst)


def preload(L, lang, pre):
    return ''


def _pijl():
    return ('<svg aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" '
            'stroke-width="1.6" viewBox="0 0 16 16"><path d="M3 8h10M9 4l4 4-4 4"></path></svg>')


def _uit():
    return '<span aria-hidden="true" class="wh-arr">↗</span>'


def _pauzeknop(ui, cls):
    # zonder JS verborgen; met JS en zonder "minder beweging" toont de CSS hem al bij de eerste weergave (geen verschuiving)
    return ('<button aria-pressed="false" class="wh-pz %s" data-pauze="%s" data-speel="%s" hidden="" type="button">'
            '<span aria-hidden="true" class="wh-pz-i"></span><span class="wh-pz-t">%s</span></button>'
            % (cls, _attr(ui['pause']), _attr(ui['play']), _e(ui['pause'])))


# ---------------------------------------------------------------------------------------------------- hero
def hero(L, H):
    h, X, ui = L['hero'], L['x'], L['ui']
    XH = X['hero']
    s0 = X['sferen'][0]
    jouw = XH['jouw']
    woorden = jouw.split(' ')
    maat = '--w1:%.3f;--w2:%.3f' % (_em(jouw), max(_em(w) for w in woorden))
    chips = ''.join('<button aria-pressed="%s" class="wh-chip" data-sfeer="%s" data-font="%s" type="button">%s</button>'
                    % ('true' if i == 0 else 'false', s['id'], _attr(s['font']), _e(s['naam']))
                    for i, s in enumerate(X['sferen']))
    return '\n'.join([
        '<section aria-labelledby="wh-h1" class="wh-hero">',
        # JS-stand zetten voor de hero geparsed wordt: tekstveld en pauzeknop staan er dan vanaf de eerste weergave
        '<script>document.documentElement.classList.add("wh-js")</script>',
        '<div aria-hidden="true" class="wh-bgs"><div class="wh-bg wh-s-%s"></div></div>' % s0['id'],
        '<div class="wh-hin">',
        '<div class="wh-top wh-wrap">',
        '<nav aria-label="%s" class="wh-crumb">%s<span aria-hidden="true">/</span><span aria-current="page">%s</span></nav>'
        % (_attr(ui['crumb_label']), H.a('Diensten', L['crumbs'][1]), _e(L['crumbs'][2])),
        '<div class="wh-stand">',
        # naam en lettertype van de sfeer in één span met een vaste minimumbreedte: wisselen verschuift niets
        '<p class="wh-vb"><span class="wh-vb-t">%s</span><span class="wh-sf"><span class="wh-sf-l">%s</span> '
        '<span class="wh-sf-n" data-sf="">%s · %s</span></span></p>'
        % (_e(ui['example']), _e(XH['sfeer']), _e(s0['naam']), _e(s0['font'])),
        _pauzeknop(ui, 'wh-pz-hero'),
        '</div>',
        '</div>',
        '<div aria-hidden="true" class="wh-stage" data-jouw="%s" style="%s">' % (_attr(jouw), maat),
        '<p class="wh-naam wh-s-%s">%s</p>' % (s0['id'], _e(jouw)),
        '</div>',
        '<div class="wh-onder wh-wrap">',
        '<div class="wh-tekst">',
        '<h1 class="wh-h1" id="wh-h1">%s</h1>' % _e(h['h1']),
        '<p class="wh-lede" data-lede="">%s</p>' % H.md(h['lede']),
        '<div class="wh-knop">',
        '<div class="wh-btns">%s<a class="wh-btn2" href="#werk">%s</a></div>' % (H.book(h['cta'], 'wh-btn'), _e(h['cta2'])),
        '<p class="wh-note">%s</p>' % _e(h['cta_note']),
        '</div>',
        '</div>',
        '<div class="wh-paneel" hidden="">',
        '<label class="wh-lab" for="wh-typ">%s</label>' % _e(XH['typ']),
        '<input autocapitalize="words" autocomplete="off" class="wh-in" enterkeyhint="done" id="wh-typ" maxlength="32" '
        'placeholder="%s" spellcheck="false" type="text"/>' % _attr(jouw),
        '<div aria-label="%s" class="wh-chips" role="group">%s</div>' % (_attr(XH['kies']), chips),
        '<p class="wh-priv">%s</p>' % _e(XH['prive']),
        '</div>',
        '</div>',
        '</div>',
        '</section>'])


# ---------------------------------------------------------------------------------------------------- werk: carousel
def werk(L, H):
    W, X, ui = L['werk'], L['x'], L['ui']
    C, XW = W['carousel'], X['werk']
    sites = {s['id']: s for s in X['sites']}
    kaarten = []
    for it in W['items']:
        s = sites[it['id']]
        letters = ' + '.join(s['fonts']) + ((' ' + s['extra']) if s['extra'] else '') if s['fonts'] else XW['niet']
        kaarten.append(''.join([
            '<li class="wh-kaart">',
            '<p class="wh-kaart-m">%s<span aria-hidden="true"> / </span>%s</p>' % (_e(it['zaak']), _e(it['gemeente'])),
            '<h3 class="wh-kaart-n">%s</h3>' % _e(it['naam']),
            '<p class="wh-kaart-l"><span>%s</span> %s</p>' % (_e(XW['letters']), _e(letters)),
            '<div class="wh-kaart-b">%s</div>' % H.img('assets/websites-h/werk-%s.webp' % it['id'], 640, 400,
                                                       alt=XW['alt'].format(domein=it['domein']), cls='wh-kaart-i',
                                                       sizes='(max-width: 560px) 78vw, 400px'),
            '<p class="wh-kaart-g">%s</p>' % _e(' · '.join(it['gebouwd'])),
            '<p class="wh-kaart-a">%s%s</p>' % (
                H.a(it['portfolio'], '<span>%s</span>%s' % (_e(C['case']), _pijl()), cls='wh-case', raw=True),
                H.a(it['href'], _e(it['domein']) + ' ' + _uit(), cls='wh-dom', raw=True)),
            '</li>']))
    return '\n'.join([
        '<section aria-labelledby="wh-werk-h" class="wh-werk" data-car="" id="werk">',
        '<div class="wh-wrap wh-car-kop">',
        '<div class="wh-car-t">',
        '<p class="wh-label"><span>%s</span></p>' % _e(C['label']),
        '<h2 id="wh-werk-h">%s</h2>' % _e(W['h2']),
        '<p class="wh-car-lede">%s</p>' % H.md(W['intro']),
        '<p class="wh-car-noot">%s</p>' % _e(C['lede']),
        '</div>',
        '<div class="wh-car-acties">%s%s</div>' % (_pauzeknop(ui, 'wh-pz-car'),
                                                   H.a('Portfolio', '<span>%s</span>%s' % (_e(C['alle']), _pijl()), cls='wh-alle', raw=True)),
        '</div>',
        '<div aria-label="%s" class="wh-baan" data-baan="" role="region" tabindex="0">' % _attr(XW['baan']),
        '<ul class="wh-rij" data-rij="">',
        '\n'.join(kaarten),
        '</ul>',
        '</div>',
        '</section>'])


def rust(L, H):
    R_ = L['x']['rust']
    return '\n'.join([
        '<div class="wh-rust">',
        '<div class="wh-wrap">',
        '<p class="wh-rust-t">%s</p>' % _e(R_['t']),
        '<p class="wh-rust-t2">%s</p>' % _e(R_['t2']),
        '</div>',
        '</div>'])


# ---------------------------------------------------------------------------------------------------- prijs
def prijs(L, H):
    P, X = L['prijs'], L['x']['prijs']
    g, gr, ub = P['gratis'], P['groeien'], P['uitbreid']

    def lijst(regels, cls):
        return '<ul class="%s">%s</ul>' % (cls, ''.join('<li>%s</li>' % _e(r) for r in regels))
    ext = ''.join('<li>%s<span class="wh-ext-p">%s</span></li>' % (H.a(i['href'], i['naam']), _e(i['prijs'])) for i in ub['items'])
    return '\n'.join([
        '<section aria-labelledby="wh-prijs-h" class="wh-sec wh-service" id="service">',
        '<div class="wh-wrap" id="prijs">',
        '<div class="wh-sh">',
        '<p class="wh-label"><span>%s</span></p>' % _e(X['label']),
        '<h2 id="wh-prijs-h">%s</h2>' % _e(P['h2']),
        '<p class="wh-intro">%s</p>' % _e(P['intro']),
        '</div>',
        '<div class="wh-plans">',
        '<article aria-labelledby="wh-pl1" class="wh-plan">',
        '<h3 id="wh-pl1">%s</h3>' % _e(g['naam']),
        '<p class="wh-amt"><span class="wh-amt-n">%s</span><span class="wh-amt-s">%s</span></p>' % (_e(g['prijs']), _e(g['prijs_sub'])),
        '<p class="wh-amt-y">%s</p>' % _e(g['jaar']),
        lijst(g['regels'], 'wh-list'),
        '<p class="wh-plan-n">%s</p>' % _e(g['noot']),
        '</article>',
        '<p aria-hidden="true" class="wh-of"><span>%s</span></p>' % _e(X['of']),
        '<article aria-labelledby="wh-pl2" class="wh-plan wh-plan--g">',
        '<h3 id="wh-pl2">%s</h3>' % _e(gr['naam']),
        '<p class="wh-amt"><span class="wh-amt-n">%s</span><span class="wh-amt-s">%s</span></p>' % (_e(gr['prijs']), _e(gr['prijs_sub'])),
        '<p class="wh-amt-y">%s</p>' % _e(gr['jaar']),
        '<p class="wh-plan-i">%s</p>' % _e(gr['intro']),
        lijst(gr['regels'], 'wh-list wh-list--2'),
        '<p class="wh-plan-n">%s</p>' % _e(gr['noot']),
        '</article>',
        '</div>',
        '<div class="wh-uit">',
        '<h3>%s</h3>' % _e(ub['titel']),
        '<ul>%s</ul>' % ext,
        '</div>',
        '<p class="wh-plinks">%s</p>' % H.md(P['links']),
        '</div>',
        '</section>'])


def stappen(L, H):
    S, X = L['stappen'], L['x']['stappen']
    rij = ''.join('<li class="wh-step"><p class="wh-dur">%s</p><h3>%s</h3></li>' % (_e(s['duur']), _e(s['titel'])) for s in S['items'])
    detail = ''.join('<div class="wh-sd"><p class="wh-sd-t">%s <span>%s</span></p><dl><div><dt>%s</dt><dd>%s</dd></div>'
                     '<div><dt>%s</dt><dd>%s</dd></div></dl></div>'
                     % (_e(s['titel']), _e(s['duur']), _e(X['wij']), _e(s['wij']), _e(X['jij']), _e(s['jij'])) for s in S['items'])
    return '\n'.join([
        '<section aria-labelledby="wh-st-h" class="wh-sec wh-stappen" id="stappen">',
        '<div class="wh-wrap">',
        '<div class="wh-sh">',
        '<h2 id="wh-st-h">%s</h2>' % _e(S['h2']),
        '<p class="wh-intro">%s</p>' % _e(S['intro']),
        '</div>',
        '<ol class="wh-steps">%s</ol>' % rij,
        '<details class="wh-dt"><summary>%s</summary><div class="wh-dt-in wh-sds">%s</div></details>' % (_e(X['detail']), detail),
        '</div>',
        '</section>'])


def bewijs(L, H):
    """Clinic3D: de cijfers en het citaat, met een klein beeld uit het interview (bewijst, geen blikvanger)."""
    B, X = L['bewijs'], L['x']['bewijs']
    nums = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (_e(c['getal']), _e(c['label'])) for c in B['cijfers'])
    return '\n'.join([
        '<section aria-labelledby="wh-bw-h" class="wh-sec wh-bewijs" id="bewijs">',
        '<div class="wh-wrap wh-bw">',
        '<div class="wh-bw-t">',
        '<p class="wh-label"><span>%s</span></p>' % _e(X['label']),
        '<h2 id="wh-bw-h">%s</h2>' % _e(B['h2']),
        '<figure class="wh-bw-q">',
        '<blockquote class="wh-q"><p>%s</p></blockquote>' % _e(B['citaat']),
        '<figcaption class="wh-q-b">%s%s</figcaption>' % (
            H.img('assets/websites-h/kenis-192.webp', 192, 120, alt=X['alt'], cls='wh-bw-i'),
            '<span>%s</span>' % _e(B['bron'])),
        '</figure>',
        '</div>',
        '<div class="wh-bw-c">',
        '<p class="wh-intro">%s</p>' % _e(B['intro']),
        '<dl class="wh-nums">%s</dl>' % nums,
        '<p>%s</p>' % H.a(B['href'], B['link'], cls='wh-more'),
        '</div>',
        '</div>',
        '</section>'])


def vergelijk(L, H):
    V_, X = L['vergelijk'], L['x']['vergelijk']
    k = V_['kolommen']
    rijen = ''.join('<div class="wh-vg-r"><p class="wh-vg-q">%s</p><dl>%s</dl></div>' % (
        _e(r['label']), ''.join('<div%s><dt>%s</dt><dd>%s</dd></div>' % (' class="wh-us"' if j == 2 else '', _e(k[j]), _e(v))
                                for j, v in enumerate(r['waarden']))) for r in V_['rijen'])
    return '\n'.join([
        '<section aria-labelledby="wh-vg-h" class="wh-sec wh-vergelijk" id="vergelijk">',
        '<div class="wh-wrap wh-vg">',
        '<div class="wh-sh">',
        '<h2 id="wh-vg-h">%s</h2>' % _e(V_['h2']),
        '<p class="wh-intro">%s</p>' % _e(V_['intro']),
        '</div>',
        '<p class="wh-vnoot">%s</p>' % _e(V_['noot']),
        '<details class="wh-dt"><summary>%s</summary><div class="wh-dt-in">%s</div></details>' % (_e(X['open']), rijen),
        '</div>',
        '</section>'])


def team(L, H):
    T, X = L['team'], L['x']['team']
    mensen = ''.join(
        '<li class="wh-mens">%s<div><h3>%s</h3><p class="wh-rolm">%s</p><p>%s</p></div></li>'
        % (H.img(m['foto'], 176, 176, alt='', cls='wh-mens-i'), _e(m['naam']), _e(m['rol']), _e(m['zin'])) for m in T['mensen'])
    return '\n'.join([
        '<section aria-labelledby="wh-tm-h" class="wh-sec wh-team" id="team">',
        '<div class="wh-wrap wh-tm">',
        '<div class="wh-tm-t">',
        '<p class="wh-label"><span>%s</span></p>' % _e(X['label']),
        '<h2 id="wh-tm-h">%s</h2>' % _e(T['h2']),
        '<p class="wh-intro">%s</p>' % _e(T['tekst']),
        '<p>%s</p>' % H.a(T['href'], T['link'], cls='wh-more'),
        '</div>',
        '<ul class="wh-mensen">%s</ul>' % mensen,
        '</div>',
        '</section>'])


def meer(L, H):
    M = L['x']['meer']
    blokken = ''.join('<details class="wh-dt"><summary>%s</summary><div class="wh-dt-in"><p>%s</p></div></details>'
                      % (_e(b['t']), _e(b['p'])) for b in M['blokken'])
    return '\n'.join([
        '<section aria-labelledby="wh-meer-h" class="wh-sec wh-meer" id="meer">',
        '<div class="wh-wrap wh-meer-g">',
        '<div class="wh-sh">',
        '<h2 id="wh-meer-h">%s</h2>' % _e(M['h2']),
        '<p class="wh-intro">%s</p>' % _e(M['intro']),
        '</div>',
        '<div class="wh-dts">%s</div>' % blokken,
        '</div>',
        '</section>'])


def faq(L, H):
    F = L['faq']
    return '\n'.join([
        '<section aria-labelledby="wh-faq-h" class="wh-sec wh-faqsec" id="faq">',
        '<div class="wh-wrap wh-fq">',
        '<div class="wh-sh"><h2 id="wh-faq-h">%s</h2></div>' % _e(F['h2']),
        '<div class="wh-faqs">%s</div>' % H.faq(F['items']),
        '</div>',
        '</section>'])


def achter(L, H):
    S, V_ = L['stad'], L['verder']
    steden = ''.join('<li>%s</li>' % H.a(s['href'], s['naam']) for s in S['steden'])
    steden += '<li class="wh-regio">%s</li>' % H.a(S['regio']['href'], S['regio']['naam'])
    groepen = ''.join('<div class="wh-groep"><h3>%s</h3><ul>%s</ul></div>'
                      % (_e(g['titel']), ''.join('<li>%s</li>' % H.a(l['href'], l['label']) for l in g['links'])) for g in V_['groepen'])
    return '\n'.join([
        '<div class="wh-achter">',
        '<div class="wh-wrap wh-achter-g">',
        '<section aria-labelledby="wh-stad-h" class="wh-stad" id="stad">',
        '<h2 id="wh-stad-h">%s</h2>' % _e(S['h2']),
        '<p>%s</p>' % _e(S['tekst']),
        '<ul class="wh-steden">%s</ul>' % steden,
        '</section>',
        '<section aria-labelledby="wh-vd-h" class="wh-verder" id="verder">',
        '<h2 id="wh-vd-h">%s</h2>' % _e(V_['h2']),
        '<div class="wh-groepen">%s</div>' % groepen,
        '</section>',
        '</div>',
        '</div>'])


def slot(L, H):
    """De slotzin herhaalt de naam uit het eerste scherm (JS zet er de getypte naam in, met textContent)."""
    C, X = L['cta'], L['x']
    voor, _, na = X['slot']['groot'].partition('{naam}')
    return '\n'.join([
        '<section aria-labelledby="wh-cta-h" class="wh-cta" id="demo">',
        '<div class="wh-wrap wh-cta-g">',
        '<p class="wh-cta-groot">%s<span class="wh-cta-naam" data-slotnaam="">%s</span>%s</p>'
        % (_e(voor), _e(X['hero']['jouw']), _e(na)),
        '<div class="wh-cta-t">',
        '<h2 id="wh-cta-h">%s</h2>' % _e(C['h2']),
        '<p>%s</p>' % _e(C['tekst']),
        '<div class="wh-btns">%s%s</div>' % (H.book(C['knop'], 'wh-btn'), H.a(C['href2'], C['knop2'], cls='wh-btn2')),
        '</div>',
        '</div>',
        '</section>'])


def body(L, lang, H):
    assert [s['id'] for s in L['x']['sites']] == [i['id'] for i in L['werk']['items']], 'x.sites volgt werk.items'
    return '\n'.join([hero(L, H), werk(L, H), rust(L, H), prijs(L, H), stappen(L, H), bewijs(L, H), vergelijk(L, H),
                      team(L, H), meer(L, H), faq(L, H), achter(L, H), slot(L, H)])
