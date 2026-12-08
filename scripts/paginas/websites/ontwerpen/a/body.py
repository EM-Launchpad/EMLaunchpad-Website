# Ontwerp A, "Het colofon".
#
# Ideezin: elke site die we bouwden draagt het lettertype, de kleur en de knop van die ene zaak, en dat tonen we
# zoals een drukker zijn letterproef toont.
#
# Het ene bewegende object is het proefvel in #werk: één groot letterbeeld uit de eigen site van de zaak, in haar
# eigen lettertypes en kleuren. Het wisselt als de bezoeker in het register over een zaak beweegt, erop tikt of er
# met de toetsenbord-focus op komt. Nooit vanzelf.
#   Zonder JS: alle zes proefvellen onder elkaar (een letterproefboek), in Archivo met de fontnaam erbij.
#   Met JS: het inline scriptje hieronder zet html.wa-js vóór het register geparsed wordt (geen verschuiving), dan
#   staat er één vel tegelijk. websites-a.js laadt de lettertypes van de klant pas als de proef in beeld komt
#   (FontFace + IntersectionObserver) en vervangt het vel pas als ze binnen zijn (nieuw element, dus geen CLS).
# Lettertypes en beelden: zie fonts.py in deze map (subsets onder assets/websites-a/fonts/, OFL 1.1).
import re

PREFIX, CSS, JS, V, FILE = 'wa', 'websites-a.css', 'websites-a.js', '20261208a', 'websites-a'
MONO_PRELOAD = True   # het menu gebruikt JetBrains Mono al, de kleine labels hier ook


def _e(s):
    import html
    return html.escape(str(s), quote=False)


def _attr(s):
    import html
    return html.escape(str(s), quote=True)


def _kop(s):
    """'Koninklijk genieten, *helemaal privé.*' -> het accentdeel in <em>."""
    return re.sub(r'\*(.+?)\*', r'<em class="wa-v-a">\1</em>', _e(s))


def _ext_arrow():
    return '<span aria-hidden="true" class="wa-arr">↗</span>'


def hero(L, H):
    h = L['hero']
    return '\n'.join([
        '<section aria-labelledby="wa-h1" class="wa-hero">',
        '<div class="wa-wrap">',
        '<nav aria-label="%s" class="wa-crumb">%s<span aria-hidden="true">/</span><span aria-current="page">%s</span></nav>'
        % (_attr(L['ui']['crumb_label']), H.a('Diensten', L['crumbs'][1]), _e(L['crumbs'][2])),
        '<h1 class="wa-h1" id="wa-h1">%s</h1>' % _e(h['h1']),
        '<div class="wa-hero-row">',
        '<p class="wa-lede" data-lede="">%s</p>' % H.md(h['lede']),
        '<div class="wa-hero-cta">',
        '<div class="wa-btns">%s<a class="wa-btn2" href="#werk">%s</a></div>' % (H.book(h['cta'], 'wa-btn'), _e(h['cta2'])),
        '<p class="wa-note">%s</p>' % _e(h['cta_note']),
        '</div>',
        '</div>',
        '</div>',
        '</section>'])


def werk(L, H):
    W, P, ui = L['werk'], L['x']['proef'], L['ui']
    items = W['items']
    sites = P['sites']
    assert [s['id'] for s in sites] == [i['id'] for i in items], 'x.proef.sites volgt werk.items'
    o = ['<section aria-labelledby="wa-werk-h" class="wa-werk" id="werk">',
         '<div class="wa-wrap">',
         '<div class="wa-head">',
         '<p class="wa-label"><span>%s</span><span>%s</span></p>' % (_e(P['label']), _e(P['datum'])),
         '<h2 id="wa-werk-h">%s</h2>' % _e(W['h2']),
         '<div class="wa-head-t"><p>%s</p></div>' % H.md(W['intro']),
         '</div>',
         # zet de JS-stand vóór het register en de proefvellen geparsed worden: zo verschuift er niets
         '<script>document.documentElement.classList.add("wa-js")</script>',
         '<div class="wa-proef">']
    # register: zonder JS ankers naar de vellen, met JS de keuze van het proefvel
    o.append('<div class="wa-links-kol">')
    o.append('<p class="wa-uitleg">%s</p>' % _e(P['uitleg']))
    o.append('<nav aria-label="%s" class="wa-regnav">' % _attr(P['kies']))
    o.append('<p class="wa-hint">%s</p>' % _e(P['hint']))
    o.append('<ol class="wa-reg">')
    for i, (it, s) in enumerate(zip(items, sites)):
        f = ' + '.join(s['fonts']) if s['fonts'] else P['niet']
        if s['extra']:
            f += ' ' + s['extra']
        o.append('<li><a class="wa-r%s" data-id="%s" href="#p-%s"><span class="wa-r-n">%s</span>'
                 '<span class="wa-r-f">%s</span></a></li>'
                 % (' is-on' if i == 0 else '', s['id'], s['id'], _e(it['naam']), _e(f)))
    o.append('</ol>')
    o.append('</nav>')
    o.append('</div>')
    # proefvellen
    o.append('<div class="wa-stage">')
    for i, (it, s) in enumerate(zip(items, sites)):
        heeft_fonts = bool(s['fonts'])
        cls = 'wa-vel wa-v--%s%s%s' % (s['id'], ' wa-fb' if heeft_fonts else '', ' is-on' if i == 0 else '')
        o.append('<article aria-labelledby="wa-n-%s" class="%s" data-id="%s" id="p-%s">' % (s['id'], cls, s['id'], s['id']))
        o.append('<div class="wa-kopz"><h3 class="wa-n" id="wa-n-%s">%s</h3><p class="wa-z">%s, %s</p></div>'
                 % (s['id'], _e(it['naam']), _e(it['zaak']), _e(it['gemeente'])))
        # het papier: in de kleuren van de zaak, met hun eigen woorden (Nederlands, zoals op hun site).
        # data-f en data-fb: de fontnamen in de hoek van het vel (CSS ::after), ook tijdens het laden en zonder JS.
        namen = ' · '.join(s['fonts']) if heeft_fonts else 'Archivo'
        o.append('<div class="wa-papier" data-f="%s" data-fb="%s" lang="nl" style="%s">'
                 % (_attr(namen), _attr(namen + ' (' + P['fb'] + ')') if heeft_fonts else _attr(namen), _attr(s['kleur'])))
        if s['eyebrow']:
            o.append('<p class="wa-v-e">%s</p>' % _e(s['eyebrow']))
        o.append('<p class="wa-v-k">%s</p>' % _kop(s['kop']))
        o.append('<p class="wa-v-l">%s</p>' % _e(s['lede']))
        o.append('<p class="wa-v-b"><span>%s</span></p>' % _e(s['knop']))
        o.append('<span aria-hidden="true" class="wa-v-abc"></span>')
        o.append('</div>')
        # de kant: echte schermafbeelding en het colofon van deze zaak
        o.append('<div class="wa-zij">')
        o.append('<dl class="wa-col">')
        if heeft_fonts:
            rollen = '<span class="wa-rol">%s</span> %s<br/><span class="wa-rol">%s</span> %s' % (
                _e(P['rol_titel']), _e(s['fonts'][0]), _e(P['rol_tekst']), _e(s['fonts'][1]))
            if s['extra']:
                rollen += '<br/><span class="wa-rol">+</span> %s' % _e(s['extra'])
        else:
            rollen = _e(P['niet'])
        o.append('<div><dt>%s</dt><dd>%s</dd></div>' % (_e(P['l_letters']), rollen))
        if s['theme']:
            kleur = ('<span aria-hidden="true" class="wa-staal" style="background:%s"></span><code>%s</code>'
                     ' <span class="wa-tc">theme-color</span>' % (_attr(s['theme']), _e(s['theme'])))
        else:
            kleur = _e(P['niet'])
        o.append('<div><dt>%s</dt><dd>%s</dd></div>' % (_e(P['l_kleur']), kleur))
        o.append('<div><dt>%s</dt><dd>%s</dd></div>'
                 % (_e(P['l_schema']), ('<code>%s</code>' % _e(s['schema'])) if s['schema'] else _e(P['niet'])))
        o.append('<div><dt>%s</dt><dd lang="nl">%s</dd></div>' % (_e(P['l_actie']), _e(it['actie'])))
        o.append('</dl>')
        o.append('<figure class="wa-shot">%s<figcaption>%s · %s</figcaption></figure>'
                 % (H.img(s['img'], 520, 560, alt=s['alt'], cls='wa-shot-i'), _e(it['domein']), _e(P['bron'])))
        o.append('<div class="wa-txt">')
        o.append('<p class="wa-wat">%s</p>' % _e(it['wat']))
        if s['noot']:
            o.append('<p class="wa-noot">%s</p>' % _e(s['noot']))
        o.append('<p class="wa-links">%s%s</p>' % (
            H.a(it['href'], _e(it['domein']) + ' ' + _ext_arrow(), cls='wa-ext', raw=True),
            H.a(it['portfolio'], ui['portfolio_label'], cls='wa-pf')))
        o.append('</div>')
        o.append('</div>')
        o.append('</article>')
    o.append('</div>')   # stage
    o.append('</div>')   # proef
    o.append('<div class="wa-werk-foot"><p>%s</p><p>%s</p></div>' % (_e(P['schema_uitleg']), H.a('Portfolio', W['more'], cls='wa-more')))
    o.append('</div>')
    o.append('</section>')
    return '\n'.join(o)


def prijs(L, H):
    P, X = L['prijs'], L['x']['prijs']
    g, gr, ub = P['gratis'], P['groeien'], P['uitbreid']

    def lijst(regels, cls):
        return '<ul class="%s">%s</ul>' % (cls, ''.join('<li>%s</li>' % _e(r) for r in regels))
    ext = ''.join('<li>%s<span class="wa-ext-p">%s</span></li>' % (H.a(i['href'], i['naam']), _e(i['prijs'])) for i in ub['items'])
    return '\n'.join([
        '<section aria-labelledby="wa-prijs-h" class="wa-sec wa-service" id="service">',
        '<div class="wa-wrap" id="prijs">',
        '<div class="wa-sh">',
        '<p class="wa-label"><span>%s</span></p>' % _e(X['label']),
        '<h2 id="wa-prijs-h">%s</h2>' % _e(P['h2']),
        '<p class="wa-intro">%s</p>' % _e(P['intro']),
        '</div>',
        '<div class="wa-plans">',
        '<article aria-labelledby="wa-pl1" class="wa-plan">',
        '<h3 id="wa-pl1">%s</h3>' % _e(g['naam']),
        '<p class="wa-amt"><span class="wa-amt-n">%s</span><span class="wa-amt-s">%s</span></p>' % (_e(g['prijs']), _e(g['prijs_sub'])),
        '<p class="wa-amt-y">%s</p>' % _e(g['jaar']),
        lijst(g['regels'], 'wa-list'),
        '<p class="wa-plan-n">%s</p>' % _e(g['noot']),
        '</article>',
        '<p aria-hidden="true" class="wa-of"><span>%s</span></p>' % _e(X['of']),
        '<article aria-labelledby="wa-pl2" class="wa-plan wa-plan--g">',
        '<h3 id="wa-pl2">%s</h3>' % _e(gr['naam']),
        '<p class="wa-amt"><span class="wa-amt-n">%s</span><span class="wa-amt-s">%s</span></p>' % (_e(gr['prijs']), _e(gr['prijs_sub'])),
        '<p class="wa-amt-y">%s</p>' % _e(gr['jaar']),
        '<p class="wa-plan-i">%s</p>' % _e(gr['intro']),
        lijst(gr['regels'], 'wa-list wa-list--2'),
        '<p class="wa-plan-n">%s</p>' % _e(gr['noot']),
        '</article>',
        '</div>',
        '<div class="wa-uit">',
        '<h3>%s</h3>' % _e(ub['titel']),
        '<ul>%s</ul>' % ext,
        '</div>',
        '<p class="wa-plinks">%s</p>' % H.md(P['links']),
        '</div>',
        '</section>'])


def stappen(L, H):
    S, X = L['stappen'], L['x']['stappen']
    rows = []
    for s in S['items']:
        rows.append('<li class="wa-step"><div class="wa-step-h"><h3>%s</h3><p class="wa-dur"><span class="wa-k">%s</span> %s</p></div>'
                    '<div class="wa-step-c"><p class="wa-k">%s</p><p>%s</p></div>'
                    '<div class="wa-step-c"><p class="wa-k">%s</p><p>%s</p></div></li>'
                    % (_e(s['titel']), _e(X['duur']), _e(s['duur']), _e(X['wij']), _e(s['wij']), _e(X['jij']), _e(s['jij'])))
    return '\n'.join([
        '<section aria-labelledby="wa-st-h" class="wa-sec" id="stappen">',
        '<div class="wa-wrap">',
        '<div class="wa-sh">',
        '<h2 id="wa-st-h">%s</h2>' % _e(S['h2']),
        '<p class="wa-intro">%s</p>' % _e(S['intro']),
        '</div>',
        '<ol class="wa-steps">%s</ol>' % ''.join(rows),
        '</div>',
        '</section>'])


def bewijs(L, H):
    B, X = L['bewijs'], L['x']['bewijs']
    nums = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (_e(c['getal']), _e(c['label'])) for c in B['cijfers'])
    return '\n'.join([
        '<section aria-labelledby="wa-bw-h" class="wa-sec wa-bewijs" id="bewijs">',
        '<div class="wa-wrap wa-bw">',
        '<figure class="wa-bw-f">%s<figcaption>%s</figcaption></figure>'
        % (H.img('assets/video/interview-dr-kenis-poster.webp', 1280, 800, alt=X['alt'], cls='wa-bw-i'), _e(B['bron'])),
        '<div class="wa-bw-t">',
        '<p class="wa-label"><span>%s</span></p>' % _e(X['label']),
        '<h2 id="wa-bw-h">%s</h2>' % _e(B['h2']),
        '<p class="wa-intro">%s</p>' % _e(B['intro']),
        '<dl class="wa-nums">%s</dl>' % nums,
        '<blockquote class="wa-q"><p>%s</p></blockquote>' % _e(B['citaat']),
        '<p class="wa-q-b">%s</p>' % _e(B['bron']),
        '<p>%s</p>' % H.a(B['href'], B['link'], cls='wa-more'),
        '</div>',
        '</div>',
        '</section>'])


def vergelijk(L, H):
    V = L['vergelijk']
    k = V['kolommen']
    head = '<tr><td></td>%s</tr>' % ''.join('<th class="%s" scope="col">%s</th>' % ('wa-us' if j == 2 else 'wa-th', _e(c))
                                            for j, c in enumerate(k))
    body = ''.join('<tr><th scope="row">%s</th>%s</tr>' % (
        _e(r['label']), ''.join('<td class="%s" data-k="%s">%s</td>' % ('wa-us' if j == 2 else 'wa-td', _attr(k[j]), _e(v))
                                for j, v in enumerate(r['waarden']))) for r in V['rijen'])
    return '\n'.join([
        '<section aria-labelledby="wa-vg-h" class="wa-sec" id="vergelijk">',
        '<div class="wa-wrap">',
        '<div class="wa-sh">',
        '<h2 id="wa-vg-h">%s</h2>' % _e(V['h2']),
        '<p class="wa-intro">%s</p>' % _e(V['intro']),
        '</div>',
        '<table class="wa-tab"><thead>%s</thead><tbody>%s</tbody></table>' % (head, body),
        '<p class="wa-vnoot">%s</p>' % _e(V['noot']),
        '</div>',
        '</section>'])


def team(L, H):
    T, X = L['team'], L['x']['team']
    mensen = ''.join(
        '<li class="wa-mens">%s<div><h3>%s</h3><p class="wa-rolm">%s</p><p>%s</p></div></li>'
        % (H.img(m['foto'], 176, 176, alt='', cls='wa-mens-i'), _e(m['naam']), _e(m['rol']), _e(m['zin'])) for m in T['mensen'])
    return '\n'.join([
        '<section aria-labelledby="wa-tm-h" class="wa-sec wa-team" id="team">',
        '<div class="wa-wrap wa-tm">',
        '<div class="wa-tm-t">',
        '<p class="wa-label"><span>%s</span></p>' % _e(X['label']),
        '<h2 id="wa-tm-h">%s</h2>' % _e(T['h2']),
        '<p class="wa-intro">%s</p>' % _e(T['tekst']),
        '<p>%s</p>' % H.a(T['href'], T['link'], cls='wa-more'),
        '</div>',
        '<ul class="wa-mensen">%s</ul>' % mensen,
        '</div>',
        '</section>'])


def faq(L, H):
    F = L['faq']
    return '\n'.join([
        '<section aria-labelledby="wa-faq-h" class="wa-sec wa-faqsec" id="faq">',
        '<div class="wa-wrap wa-fq">',
        '<div class="wa-sh"><h2 id="wa-faq-h">%s</h2></div>' % _e(F['h2']),
        '<div class="wa-faqs">%s</div>' % H.faq(F['items']),
        '</div>',
        '</section>'])


def achter(L, H):
    S, V = L['stad'], L['verder']
    steden = ''.join('<li>%s</li>' % H.a(s['href'], s['naam']) for s in S['steden'])
    steden += '<li class="wa-regio">%s</li>' % H.a(S['regio']['href'], S['regio']['naam'])
    groepen = ''.join('<div class="wa-groep"><h3>%s</h3><ul>%s</ul></div>'
                      % (_e(g['titel']), ''.join('<li>%s</li>' % H.a(l['href'], l['label']) for l in g['links'])) for g in V['groepen'])
    return '\n'.join([
        '<div class="wa-achter">',
        '<div class="wa-wrap">',
        '<div class="wa-achter-g">',
        '<section aria-labelledby="wa-stad-h" class="wa-stad" id="stad">',
        '<h2 id="wa-stad-h">%s</h2>' % _e(S['h2']),
        '<p>%s</p>' % _e(S['tekst']),
        '<ul class="wa-steden">%s</ul>' % steden,
        '</section>',
        '<section aria-labelledby="wa-vd-h" class="wa-verder" id="verder">',
        '<h2 id="wa-vd-h">%s</h2>' % _e(V['h2']),
        '<div class="wa-groepen">%s</div>' % groepen,
        '</section>',
        '</div>',
        '</div>',
        '</div>'])


def slot(L, H):
    C = L['cta']
    return '\n'.join([
        '<section aria-labelledby="wa-cta-h" class="wa-cta" id="demo">',
        '<div class="wa-wrap wa-cta-g">',
        '<div>',
        '<h2 id="wa-cta-h">%s</h2>' % _e(C['h2']),
        '<p>%s</p>' % _e(C['tekst']),
        '</div>',
        '<div class="wa-btns">%s%s</div>' % (H.book(C['knop'], 'wa-btn'), H.a(C['href2'], C['knop2'], cls='wa-btn2')),
        '</div>',
        '</section>'])


def colofon(L, H):
    C = L['x']['colofon']
    regels = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (_e(r['label']), _e(r['waarde'])) for r in C['regels'])
    return '\n'.join([
        '<section aria-labelledby="wa-col-h" class="wa-colofon">',
        '<div class="wa-wrap">',
        '<h2 id="wa-col-h">%s</h2>' % _e(C['h2']),
        '<dl>%s</dl>' % regels,
        '</div>',
        '</section>'])


def body(L, lang, H):
    return '\n'.join([hero(L, H), werk(L, H), prijs(L, H), stappen(L, H), bewijs(L, H), vergelijk(L, H),
                      team(L, H), faq(L, H), achter(L, H), slot(L, H), colofon(L, H)])
