# Ontwerp H, "Proefdruk" (ronde 2). Duwt ontwerp A ("Het colofon") veel verder.
#
# Ideezin: elke site die we bouwden spreekt met de letters en de kleuren van die ene zaak, en als je ze kiest,
# nemen ze je hele scherm over.
# Bewijst: geen sjabloon, je site lijkt op je zaak.
#
# Het ene bewegende object is het eerste scherm zelf: de echte kop van een klantensite in haar eigen lettertype,
# zo groot dat ze het scherm vult, in lagen (de eigen foto van de zaak diep en wazig erachter, een grote "Aa" in
# omtrek, dan de regels van de kop). De lagen bewegen met de muis en bij het scrollen elk op hun eigen diepte.
# De bezoeker kiest zelf de zaak (de namen onderaan: tik, hover of slepen op de gsm), en het hele scherm gaat over
# naar de letters en kleuren van die zaak. Nooit vanzelf.
#   Zonder JS: een stilstaande proefdruk van Amakhosi in Archivo met de echte foto; de namen zijn ankers naar de
#   zes proefvellen in #werk.
#   Minder beweging: geen parallax en geen overgangen, de zaak wisselt meteen.
# Lettertypes: de OFL-bestanden van ontwerp A (assets/websites-a/fonts/, niet gewijzigd), via FontFace; die van
# de eerste zaak (Playfair Display) worden meteen geladen (preload), de rest pas als je een zaak kiest of als een
# proefvel in beeld komt. Beelden: h/beelden.py (uitsneden van de schermafbeeldingen in assets/werk/).
import html
import json
import re

PREFIX, CSS, JS, V, FILE = 'wh', 'websites-h.css', 'websites-h.js', '20261208h', 'websites-h'
MONO_PRELOAD = True   # labels, kruimelpad en de namen staan in JetBrains Mono
FONTS = '/assets/websites-a/fonts/'


def _e(s):
    return html.escape(str(s), quote=False)


def _attr(s):
    return html.escape(str(s), quote=True)


def preload(L, lang, pre):
    s = L['x']['sites'][0]
    o = ['<link as="font" crossorigin="" href="%s%s.woff2" rel="preload" type="font/woff2"/>' % (FONTS, s['fd'])]
    if s['fi']:
        o.append('<link as="font" crossorigin="" href="%s%s.woff2" rel="preload" type="font/woff2"/>' % (FONTS, s['fi']))
    o.append('<link as="image" fetchpriority="high" href="%s%s-600.webp" imagesizes="(max-width: 760px) 100vw, 56vw" '
             'imagesrcset="%s%s-360.webp 360w, %s%s-600.webp 600w" rel="preload" type="image/webp"/>'
             % (pre, s['img'], pre, s['img'], pre, s['img']))
    return '\n'.join(o)


def _site_items(L):
    items = L['werk']['items']
    sites = L['x']['sites']
    assert [s['id'] for s in sites] == [i['id'] for i in items], 'x.sites volgt werk.items'
    return list(zip(items, sites))


def _woorden(kop):
    """'Koninklijk|genieten,|*helemaal privé.*' -> regels met (woord, accent)."""
    regels, acc = [], False
    for r in kop.split('|'):
        ws = []
        for w in r.split(' '):
            a = acc or w.startswith('*')
            if w.startswith('*'):
                acc = True
            if '*' in w[1:]:
                acc = False
            ws.append((w.strip('*'), a))
        regels.append(ws)
    return regels


def _kop_html(kop, cls):
    out = []
    for ws in _woorden(kop):
        t = ' '.join('<em>%s</em>' % _e(w) if a else _e(w) for w, a in ws)
        t = t.replace('</em> <em>', ' ')
        out.append('<span class="%s-r"><span>%s</span></span>' % (cls, t))
    return ''.join(out)


def _fontnamen(s, X):
    return ' + '.join(s['fonts']) if s['fonts'] else X['hero']['archivo']


def _wie(it):
    return '%s · %s, %s' % (it['naam'], it['zaak'], it['gemeente'])


def _cap(X, it, s):
    return X['hero']['cap'].format(domein=it['domein'], font=_fontnamen(s, X), naam=it['naam'])


def _data(L, H):
    """De gegevens die websites-h.js nodig heeft om van zaak te wisselen (taalvrij, plus het onderschrift)."""
    X = L['x']
    out = []
    for it, s in _site_items(L):
        out.append({'id': s['id'], 'naam': it['naam'], 'wie': _wie(it), 'domein': it['domein'], 'href': it['href'], 'kop': s['kop'],
                    'fd': s['fd'], 'fi': s['fi'], 'ft': s['ft'], 'fam': s['fam'], 'gw': s['gw'], 'tw': s['tw'],
                    'lh': s['lh'], 'ital': s['ital'], 'kleur': s['kleur'],
                    'img': H.pre + s['img'], 'pos': s['pos'], 'fonts': _fontnamen(s, X), 'theme': s['theme'],
                    'schema': s['schema'] or X['werk']['niet'], 'cap': _cap(X, it, s)})
    return json.dumps({'fonts': FONTS, 'fb': X['hero']['fb'], 'sites': out}, ensure_ascii=False,
                      separators=(',', ':')).replace('</', '<\\/')


def _ext_arrow():
    return '<span aria-hidden="true" class="wh-arr">↗</span>'


def _staal(kleur):
    return '<span aria-hidden="true" class="wh-staal" style="background:%s"></span>' % _attr(kleur)


# ---------------------------------------------------------------------------------------------------- hero
def hero(L, H):
    h, X, ui = L['hero'], L['x'], L['ui']
    XH = X['hero']
    it, s = _site_items(L)[0]
    namen = []
    for i, (iw, sw) in enumerate(_site_items(L)):
        namen.append('<li><a class="wh-k" data-id="%s" href="#p-%s"%s><span>%s</span></a></li>'
                     % (sw['id'], sw['id'], ' aria-current="true"' if i == 0 else '', _e(iw['naam'])))
    meta = ('<p class="wh-meta"><span class="wh-meta-l">%s</span>'
            '<span class="wh-meta-n">%s</span>'
            '<span class="wh-meta-d">%s</span>'
            '<span aria-hidden="true" class="wh-meta-br"></span>'
            '<span class="wh-meta-f"><span class="wh-meta-fn">%s</span> <span class="wh-meta-fb">(%s)</span></span>'
            '<span class="wh-meta-c">%s<code class="wh-meta-t">%s</code></span>'
            '<span class="wh-meta-s"><code>%s</code></span></p>'
            % (_e(XH['label']), _e(_wie(it)), H.a(it['href'], _e(it['domein']) + ' ' + _ext_arrow(), cls='wh-meta-a', raw=True),
               _e(_fontnamen(s, X)), _e(XH['fb']), _staal(s['theme'] or '#000'), _e(s['theme'] or X['werk']['niet']),
               _e(s['schema'] or X['werk']['niet'])))
    return '\n'.join([
        '<section aria-labelledby="wh-h1" class="wh-hero" data-id="%s" style="%s">' % (s['id'], _attr(s['kleur'])),
        # JS-stand zetten vóór de proef geparsed wordt (geen verschuiving), zoals in ontwerp A
        '<script>document.documentElement.classList.add("wh-js")</script>',
        '<div aria-hidden="true" class="wh-diep"><img alt="" class="wh-foto" decoding="async" fetchpriority="high" height="750" '
        'sizes="(max-width: 760px) 100vw, 56vw" src="%s%s-600.webp" srcset="%s%s-360.webp 360w, %s%s-600.webp 600w" '
        'style="object-position:%s" width="600"/></div>'
        % (H.pre, s['img'], H.pre, s['img'], H.pre, s['img'], _attr(s['pos'])),
        '<div aria-hidden="true" class="wh-aa"><span class="wh-a0">Aa</span></div>',
        '<div class="wh-hin">',
        '<div class="wh-top wh-wrap">',
        '<nav aria-label="%s" class="wh-crumb">%s<span aria-hidden="true">/</span><span aria-current="page">%s</span></nav>'
        % (_attr(ui['crumb_label']), H.a('Diensten', L['crumbs'][1]), _e(L['crumbs'][2])),
        meta,
        '</div>',
        '<figure class="wh-stage">',
        '<div aria-hidden="true" class="wh-kop wh-k0" lang="nl">%s</div>' % _kop_html(s['kop'], 'wh-kop'),
        '<figcaption class="wh-sr" id="wh-cap">%s</figcaption>' % _e(_cap(X, it, s)),
        '</figure>',
        '<div class="wh-onder wh-wrap">',
        '<div class="wh-tekst">',
        '<h1 class="wh-h1" id="wh-h1">%s</h1>' % _e(h['h1']),
        '<p class="wh-lede" data-lede="">%s</p>' % H.md(h['lede']),
        '<div class="wh-knop">',
        '<div class="wh-btns">%s<a class="wh-btn2" href="#werk">%s</a></div>' % (H.book(h['cta'], 'wh-btn'), _e(h['cta2'])),
        '<p class="wh-note">%s</p>' % _e(h['cta_note']),
        '</div>',
        '</div>',
        '<div class="wh-kies">',
        '<p class="wh-hint">%s</p>' % _e(XH['hint']),
        '<nav aria-label="%s" class="wh-knav"><ol class="wh-ks">%s</ol></nav>' % (_attr(XH['kies']), ''.join(namen)),
        '</div>',
        '</div>',
        '</div>',
        '<script id="wh-data" type="application/json">%s</script>' % _data(L, H),
        '</section>'])


# ---------------------------------------------------------------------------------------------------- werk
def werk(L, H):
    W, X, ui = L['werk'], L['x'], L['ui']
    XW = X['werk']
    o = ['<section aria-labelledby="wh-werk-h" class="wh-werk" id="werk">',
         '<div class="wh-wrap wh-sh">',
         '<p class="wh-label"><span>%s</span></p>' % _e(XW['label']),
         '<h2 id="wh-werk-h">%s</h2>' % _e(W['h2']),
         '<p class="wh-intro">%s</p>' % H.md(W['intro']),
         '</div>',
         '<div class="wh-vellen">']
    for i, (it, s) in enumerate(_site_items(L)):
        heeft = bool(s['fonts'])
        if heeft:
            letters = ('%s <span class="wh-rol">%s</span> + %s <span class="wh-rol">%s</span>'
                       % (_e(s['fonts'][0]), _e(XW['titels']), _e(s['fonts'][1]), _e(XW['tekst'])))
            if s['extra']:
                letters += ' ' + _e(s['extra'])
        else:
            letters = _e(XW['niet'])
        kleur = ('%s<code>%s</code>' % (_staal(s['theme']), _e(s['theme']))) if s['theme'] else _e(XW['niet'])
        schema = ('<code>%s</code>' % _e(s['schema'])) if s['schema'] else _e(XW['niet'])
        o += ['<article aria-labelledby="wh-n-%s" class="wh-vel%s%s" data-id="%s" id="p-%s" style="%s">'
              % (s['id'], ' wh-vel--r' if i % 2 else '', ' wh-fb' if heeft else '', s['id'], s['id'], _attr(s['kleur'])),
              '<div class="wh-vel-in wh-wrap">',
              '<div class="wh-vel-h">',
              '<p class="wh-vel-m"><span>%s</span><span>%s</span></p>' % (_e(it['domein']), _e(it['gemeente'])),
              '<h3 class="wh-vel-n" id="wh-n-%s">%s</h3>' % (s['id'], _e(it['naam'])),
              '</div>',
              '<div class="wh-vel-t">',
              '<p class="wh-vel-z">%s, %s</p>' % (_e(it['zaak']), _e(it['gemeente'])),
              '<p class="wh-vel-w">%s</p>' % _e(it['wat'])]
        if s['noot']:
            o.append('<p class="wh-vel-noot">%s</p>' % _e(s['noot']))
        o += ['<dl class="wh-col">',
              '<div><dt>%s</dt><dd>%s</dd></div>' % (_e(XW['l_letters']), letters),
              '<div><dt>%s</dt><dd>%s</dd></div>' % (_e(XW['l_kleur']), kleur),
              '<div><dt>%s</dt><dd>%s</dd></div>' % (_e(XW['l_schema']), schema),
              '<div><dt>%s</dt><dd><span class="wh-pil" lang="nl">%s</span></dd></div>' % (_e(XW['l_actie']), _e(it['actie'])),
              '</dl>',
              '<p class="wh-vel-l">%s%s</p>' % (
                  H.a(it['href'], _e(it['domein']) + ' ' + _ext_arrow(), cls='wh-ext', raw=True),
                  H.a(it['portfolio'], ui['portfolio_label'], cls='wh-pf')),
              '</div>',
              '<div class="wh-vel-b">',
              '<figure class="wh-desk">%s</figure>' % H.img(s['desk'], 960, 600, alt=XW['alt_desk'].format(domein=it['domein']),
                                                           cls='wh-desk-i', sizes='(max-width: 760px) 92vw, 640px'),
              '<figure class="wh-gsm">%s</figure>' % H.img(s['gsm'], 390, 844, alt=XW['alt_gsm'].format(domein=it['domein']),
                                                          cls='wh-gsm-i'),
              '</div>',
              '</div>',
              '</article>']
    o += ['</div>',
          '<div class="wh-wrap wh-werk-foot"><p>%s</p><p>%s</p></div>' % (_e(XW['datum']), H.a('Portfolio', W['more'], cls='wh-more')),
          '</section>']
    return '\n'.join(o)


def rust(L, H):
    R = L['x']['rust']
    return '\n'.join([
        '<div class="wh-rust">',
        '<div class="wh-wrap">',
        '<p class="wh-rust-t">%s</p>' % _e(R['t']),
        '<p class="wh-rust-t2">%s</p>' % _e(R['t2']),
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
    B, X = L['bewijs'], L['x']['bewijs']
    nums = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (_e(c['getal']), _e(c['label'])) for c in B['cijfers'])
    return '\n'.join([
        '<section aria-labelledby="wh-bw-h" class="wh-bewijs" id="bewijs">',
        '<figure class="wh-bw-f">%s</figure>' % H.img('assets/video/interview-dr-kenis-poster.webp', 1280, 800, alt=X['alt'],
                                                      cls='wh-bw-i', sizes='100vw'),
        '<div class="wh-wrap wh-bw">',
        '<div class="wh-bw-t">',
        '<p class="wh-label"><span>%s</span></p>' % _e(X['label']),
        '<h2 id="wh-bw-h">%s</h2>' % _e(B['h2']),
        '<blockquote class="wh-q"><p>%s</p></blockquote>' % _e(B['citaat']),
        '<p class="wh-q-b">%s</p>' % _e(B['bron']),
        '</div>',
        '<div class="wh-bw-c">',
        '<p class="wh-intro">%s</p>' % _e(B['intro']),
        '<dl class="wh-nums">%s</dl>' % nums,
        '<p>%s</p>' % H.a(B['href'], B['link'], cls='wh-more'),
        '</div>',
        '</div>',
        '</section>'])


def vergelijk(L, H):
    V, X = L['vergelijk'], L['x']['vergelijk']
    k = V['kolommen']
    rijen = ''.join('<div class="wh-vg-r"><p class="wh-vg-q">%s</p><dl>%s</dl></div>' % (
        _e(r['label']), ''.join('<div%s><dt>%s</dt><dd>%s</dd></div>' % (' class="wh-us"' if j == 2 else '', _e(k[j]), _e(v))
                                for j, v in enumerate(r['waarden']))) for r in V['rijen'])
    return '\n'.join([
        '<section aria-labelledby="wh-vg-h" class="wh-sec wh-vergelijk" id="vergelijk">',
        '<div class="wh-wrap wh-vg">',
        '<div class="wh-sh">',
        '<h2 id="wh-vg-h">%s</h2>' % _e(V['h2']),
        '<p class="wh-intro">%s</p>' % _e(V['intro']),
        '</div>',
        '<p class="wh-vnoot">%s</p>' % _e(V['noot']),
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
    S, V = L['stad'], L['verder']
    steden = ''.join('<li>%s</li>' % H.a(s['href'], s['naam']) for s in S['steden'])
    steden += '<li class="wh-regio">%s</li>' % H.a(S['regio']['href'], S['regio']['naam'])
    groepen = ''.join('<div class="wh-groep"><h3>%s</h3><ul>%s</ul></div>'
                      % (_e(g['titel']), ''.join('<li>%s</li>' % H.a(l['href'], l['label']) for l in g['links'])) for g in V['groepen'])
    return '\n'.join([
        '<div class="wh-achter">',
        '<div class="wh-wrap wh-achter-g">',
        '<section aria-labelledby="wh-stad-h" class="wh-stad" id="stad">',
        '<h2 id="wh-stad-h">%s</h2>' % _e(S['h2']),
        '<p>%s</p>' % _e(S['tekst']),
        '<ul class="wh-steden">%s</ul>' % steden,
        '</section>',
        '<section aria-labelledby="wh-vd-h" class="wh-verder" id="verder">',
        '<h2 id="wh-vd-h">%s</h2>' % _e(V['h2']),
        '<div class="wh-groepen">%s</div>' % groepen,
        '</section>',
        '</div>',
        '</div>'])


def slot(L, H):
    C, X = L['cta'], L['x']['slot']
    return '\n'.join([
        '<section aria-labelledby="wh-cta-h" class="wh-cta" id="demo">',
        '<div class="wh-wrap wh-cta-g">',
        '<p class="wh-cta-groot">%s</p>' % _e(X['groot']),
        '<div class="wh-cta-t">',
        '<h2 id="wh-cta-h">%s</h2>' % _e(C['h2']),
        '<p>%s</p>' % _e(C['tekst']),
        '<div class="wh-btns">%s%s</div>' % (H.book(C['knop'], 'wh-btn'), H.a(C['href2'], C['knop2'], cls='wh-btn2')),
        '</div>',
        '</div>',
        '</section>'])


def body(L, lang, H):
    return '\n'.join([hero(L, H), werk(L, H), rust(L, H), prijs(L, H), stappen(L, H), bewijs(L, H), vergelijk(L, H),
                      team(L, H), meer(L, H), faq(L, H), achter(L, H), slot(L, H)])
