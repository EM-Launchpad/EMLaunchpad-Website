# Ontwerp D: "Twee lezers".
#
# Elke website heeft twee lezers, een mens en Google. Met één schakelaar in de hero lees je deze pagina zoals een
# zoekmachine ze leest: websites-d.js haalt de kopniveaus, de adressen van de links, de alt-teksten en de prijs als
# gegevens uit de ECHTE DOM van deze pagina (geen tweede tekst). De gegevens van de Offer komen uit de JSON-LD als die
# er is (definitieve pagina), anders uit de data-attributen op #prijs, die hieronder uit kern.schema() gezet worden,
# zodat ze altijd gelijk zijn aan wat de definitieve pagina als JSON-LD krijgt.
#
# Zonder JS is de schakelaar verborgen (hidden) en is dit gewoon de mensenversie. Broodtekst in JetBrains Mono.
# Hergebruikt van de huidige NL-pagina: de zwarte hero-box (zonder stippen en zonder video).
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.dirname(HERE) not in sys.path:
    sys.path.insert(0, os.path.dirname(HERE))
import kern  # noqa: E402

PREFIX, CSS, JS, V, FILE = 'wd', 'websites-d.css', 'websites-d.js', '20261208a', 'websites-d'
MONO_PRELOAD = True

esc, attr = kern.esc, kern.attr

PIJL = ('<svg aria-hidden="true" class="wd-pijl" fill="none" height="16" stroke="currentColor" stroke-linecap="round" '
        'stroke-linejoin="round" stroke-width="1.7" viewBox="0 0 16 16" width="16"><path d="M3 8h10M9 4l4 4-4 4"/></svg>')
OOG = ('<svg aria-hidden="true" fill="none" height="16" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" '
       'stroke-width="1.5" viewBox="0 0 16 16" width="16"><path d="M1.5 8S4 3.5 8 3.5 14.5 8 14.5 8 12 12.5 8 12.5 1.5 8 1.5 8z"/>'
       '<circle cx="8" cy="8" r="2"/></svg>')
CODE = ('<svg aria-hidden="true" fill="none" height="16" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" '
        'stroke-width="1.5" viewBox="0 0 16 16" width="16"><path d="M5.5 4.5 2 8l3.5 3.5M10.5 4.5 14 8l-3.5 3.5"/></svg>')

KAART_SIZES = '(max-width: 700px) 92vw, (max-width: 1100px) 46vw, 330px'


def offers(L, lang):
    """De twee Offers zoals de definitieve pagina ze als JSON-LD krijgt (kern.schema)."""
    g = kern.schema(L, lang)['@graph']
    svc = [n for n in g if n.get('@type') == 'Service'][0]
    return svc['offers']


def spec_attrs(s):
    a = ' data-wd-spec="%s" data-wd-price="%s"' % (attr(s.get('name', '')), attr(s['price']))
    if s.get('unitCode'):
        a += ' data-wd-unit="%s"' % s['unitCode']
    return a + ' data-wd-btw="%s"' % ('true' if s.get('valueAddedTaxIncluded') else 'false')


def body(L, lang, H):
    X, ui = L['x'], L['ui']
    hero, werk, prijs, st, vg, bw, tm, sd, vd, faq, cta = (L[k] for k in (
        'hero', 'werk', 'prijs', 'stappen', 'vergelijk', 'bewijs', 'team', 'stad', 'verder', 'faq', 'cta'))
    lz, tw = X['lezers'], X['twee']
    o = []

    # ---------------------------------------------------------------- hero (zwarte box, hergebruikt)
    T = dict(X['js'])
    T.update({'label': lz['knop_label'], 'mens': lz['mens'], 'google': lz['google'], 'voorbeeld': ui['example'],
              'excl': ui['excl']})
    am = werk['items'][0]
    o.append('<section class="wd-hero">')
    o.append('<div class="wd-box"><div class="wd-in wd-hero-in">')
    o.append('<nav aria-label="%s" class="wd-crumb">%s<span aria-hidden="true">/</span><span aria-current="page">%s</span></nav>'
             % (attr(ui['crumb_label']), H.a('Diensten', L['crumbs'][1]), esc(L['crumbs'][2])))
    o.append('<h1 class="wd-h1">%s</h1>' % esc(hero['h1']))
    o.append('<div class="wd-hero-rij"><div class="wd-hero-links">')
    o.append('<p class="wd-lede" data-lede="">%s</p>' % H.md(hero['lede']))
    o.append('<div class="wd-acties">%s%s</div>' % (H.book(hero['cta'], 'wd-btn', PIJL), H.a('#werk', hero['cta2'], 'wd-btn2')))
    o.append('<p class="wd-noot">%s</p>' % esc(hero['cta_note']))
    o.append('</div>')
    o.append('<figure class="wd-hero-fig">%s<figcaption>%s</figcaption></figure>'
             % (H.img(am['kaart'], 960, 600, X['alt_werk'][0], 'wd-hero-img', eager=True,
                      sizes='(max-width: 960px) 92vw, 430px'), esc(lz['fig'])))
    o.append('<div class="wd-hero-lezers"><div class="wd-lezers-tekst">')
    o.append('<p class="wd-kicker">%s</p>' % esc(lz['label']))
    o.append('<p class="wd-lezers">%s</p>' % esc(lz['tekst']))
    o.append('</div>')
    o.append('<div class="wd-schakelaar" data-wd-schakelaar="" data-wd-t="%s" hidden="">'
             % attr(json.dumps(T, ensure_ascii=False, separators=(',', ':'))))
    o.append('<p class="wd-zin">%s</p>' % esc(lz['zin']))
    o.append('<div aria-label="%s" class="wd-schakel" role="group"><span aria-hidden="true" class="wd-schakel-lab">%s</span>'
             '<button aria-pressed="true" class="wd-knop" data-wd-stand="mens" type="button">%s<span>%s</span></button>'
             '<button aria-pressed="false" class="wd-knop" data-wd-stand="google" type="button">%s<span>%s</span></button></div>'
             % (attr(lz['knop_label']), esc(lz['knop_label']), OOG, esc(lz['mens']), CODE, esc(lz['google'])))
    o.append('</div>')
    o.append('<p aria-live="polite" class="wd-sr" data-wd-live=""></p>')
    o.append('</div>')
    o.append('</div>')
    o.append('</div></div>')
    o.append('</section>')

    # ---------------------------------------------------------------- echt werk
    o.append('<section class="wd-sec" id="werk"><div class="wd-in">')
    o.append('<h2 class="wd-h2">%s</h2>' % esc(werk['h2']))
    o.append('<p class="wd-intro">%s</p>' % H.md(werk['intro']))
    o.append('<ul class="wd-werk">')
    for i, s in enumerate(werk['items']):
        o.append('<li class="wd-site">')
        o.append('<figure class="wd-fig">%s</figure>' % H.img(s['kaart'], 960, 600, X['alt_werk'][i], sizes=KAART_SIZES))
        o.append('<h3 class="wd-h3">%s</h3>' % esc(s['naam']))
        o.append('<p class="wd-meta">%s<span aria-hidden="true"> / </span>%s</p>' % (esc(s['zaak']), esc(s['gemeente'])))
        o.append('<p class="wd-wat">%s</p>' % esc(s['wat']))
        o.append('<p class="wd-actie"><span class="wd-actie-lab">%s</span><span class="wd-actie-knop">%s</span></p>'
                 % (esc(X['actie']), esc(s['actie'])))
        o.append('<p class="wd-site-links">%s%s</p>' % (H.a(s['href'], s['domein'], 'wd-ext'), H.a(s['portfolio'], ui['portfolio_label'])))
        o.append('</li>')
    o.append('</ul>')
    o.append('<p class="wd-meer">%s</p>' % H.a('Portfolio', werk['more'], 'wd-lnk'))
    o.append('</div></section>')

    # ---------------------------------------------------------------- twee lezers
    o.append('<section class="wd-sec" id="twee-lezers"><div class="wd-in">')
    o.append('<h2 class="wd-h2">%s</h2>' % esc(tw['h2']))
    o.append('<p class="wd-intro">%s</p>' % esc(tw['intro']))
    k1, k2 = tw['kolommen']
    o.append('<table class="wd-tabel wd-tabel-twee"><thead><tr><th scope="col">%s</th><th scope="col">%s</th></tr></thead><tbody>'
             % (esc(k1), esc(k2)))
    for r in tw['rijen']:
        o.append('<tr><td data-k="%s">%s</td><td data-k="%s">%s</td></tr>' % (attr(k1), esc(r['klant']), attr(k2), esc(r['google'])))
    o.append('</tbody></table>')
    o.append('<p class="wd-uitleg">%s</p>' % esc(tw['uitleg']))
    o.append('<p class="wd-slot">%s</p>' % esc(tw['slot']))
    o.append('</div></section>')

    # ---------------------------------------------------------------- wat je krijgt + prijs
    of_free, of_groei = offers(L, lang)
    sp_free = of_free['priceSpecification']
    sp_groei = of_groei['priceSpecification']
    g, gr = prijs['gratis'], prijs['groeien']
    o.append('<section class="wd-sec" id="service"><div class="wd-in"><div class="wd-prijs" id="prijs">')
    o.append('<h2 class="wd-h2">%s</h2>' % esc(prijs['h2']))
    o.append('<p class="wd-intro">%s</p>' % H.md(prijs['intro']))
    o.append('<div class="wd-plannen">')
    o.append('<article class="wd-plan wd-plan-gratis" data-wd-cur="%s" data-wd-offer="%s" data-wd-price="%s">'
             % (of_free['priceCurrency'], attr(of_free['name']), of_free['price']))
    o.append('<h3 class="wd-h3">%s</h3>' % esc(g['naam']))
    o.append('<p class="wd-bedrag"%s><b>%s</b> <span>%s</span></p>' % (spec_attrs(sp_free[0]), esc(g['prijs']), esc(g['prijs_sub'])))
    o.append('<p class="wd-jaar"%s>%s</p>' % (spec_attrs(sp_free[1]), esc(g['jaar'])))
    o.append('<ul class="wd-lijst">%s</ul>' % ''.join('<li>%s</li>' % esc(r) for r in g['regels']))
    o.append('<p class="wd-plan-noot">%s</p>' % esc(g['noot']))
    o.append('</article>')
    o.append('<p aria-hidden="true" class="wd-of">%s</p>' % esc(X['of']))
    o.append('<article class="wd-plan wd-plan-groei" data-wd-cur="%s" data-wd-offer="%s" data-wd-price="%s">'
             % (of_groei['priceCurrency'], attr(of_groei['name']), of_groei['price']))
    o.append('<h3 class="wd-h3">%s</h3>' % esc(gr['naam']))
    o.append('<p class="wd-bedrag"%s><b>%s</b> <span>%s</span></p>' % (spec_attrs(sp_groei), esc(gr['prijs']), esc(gr['prijs_sub'])))
    o.append('<p class="wd-jaar">%s</p>' % esc(gr['jaar']))
    o.append('<p class="wd-plan-intro">%s</p>' % esc(gr['intro']))
    o.append('<ul class="wd-lijst wd-lijst-12">%s</ul>' % ''.join('<li>%s</li>' % esc(r) for r in gr['regels']))
    o.append('<p class="wd-plan-noot">%s</p>' % esc(gr['noot']))
    o.append('</article>')
    o.append('</div>')
    ub = prijs['uitbreid']
    o.append('<div class="wd-uitbreid"><h3 class="wd-h3">%s</h3><ul>%s</ul></div>'
             % (esc(ub['titel']), ''.join('<li>%s<span class="wd-plus">%s</span></li>' % (H.a(u['href'], u['naam']), esc(u['prijs']))
                                          for u in ub['items'])))
    o.append('<p class="wd-prijs-links">%s</p>' % H.md(prijs['links']))
    o.append('<div class="wd-acties">%s</div>' % H.book(hero['cta'], 'wd-btn', PIJL))
    o.append('</div></div></section>')

    # ---------------------------------------------------------------- stappen
    o.append('<section class="wd-sec" id="stappen"><div class="wd-in">')
    o.append('<h2 class="wd-h2">%s</h2>' % esc(st['h2']))
    o.append('<p class="wd-intro">%s</p>' % esc(st['intro']))
    o.append('<ol class="wd-stappen">')
    for s in st['items']:
        o.append('<li class="wd-stap"><div class="wd-stap-kop"><h3 class="wd-h3">%s</h3><p class="wd-duur">%s</p></div>'
                 '<div class="wd-stap-wie"><p><span class="wd-wie">%s</span>%s</p><p><span class="wd-wie">%s</span>%s</p></div></li>'
                 % (esc(s['titel']), esc(s['duur']), esc(X['wij']), esc(s['wij']), esc(X['jij']), esc(s['jij'])))
    o.append('</ol>')
    o.append('</div></section>')

    # ---------------------------------------------------------------- bewijs: Clinic3D
    o.append('<section class="wd-sec" id="bewijs"><div class="wd-in">')
    o.append('<h2 class="wd-h2">%s</h2>' % esc(bw['h2']))
    o.append('<p class="wd-intro">%s</p>' % esc(bw['intro']))
    o.append('<div class="wd-bewijs">')
    o.append('<figure class="wd-citaat"><div class="wd-poster">%s</div><blockquote><p>%s</p></blockquote><figcaption>%s</figcaption></figure>'
             % (H.img('assets/video/interview-dr-kenis-poster.webp', 1280, 800, X['alt_poster'], sizes='(max-width: 900px) 92vw, 460px'),
                esc(bw['citaat']), esc(bw['bron'])))
    o.append('<dl class="wd-cijfers">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(c['getal']), esc(c['label']))
                                                      for c in bw['cijfers']))
    o.append('</div>')
    o.append('<p class="wd-meer">%s</p>' % H.a(bw['href'], bw['link'], 'wd-lnk'))
    o.append('</div></section>')

    # ---------------------------------------------------------------- vergelijk
    o.append('<section class="wd-sec" id="vergelijk"><div class="wd-in">')
    o.append('<h2 class="wd-h2">%s</h2>' % esc(vg['h2']))
    o.append('<p class="wd-intro">%s</p>' % esc(vg['intro']))
    ks = vg['kolommen']
    o.append('<table aria-label="%s" class="wd-tabel wd-tabel-vgl"><thead><tr><td></td>%s</tr></thead><tbody>'
             % (attr(vg['h2']), ''.join('<th%s scope="col">%s</th>' % (' class="wd-wij"' if i == 2 else '', esc(k))
                                       for i, k in enumerate(ks))))
    for r in vg['rijen']:
        o.append('<tr><th scope="row">%s</th>%s</tr>' % (esc(r['label']), ''.join(
            '<td%s data-k="%s">%s</td>' % (' class="wd-wij"' if i == 2 else '', attr(ks[i]), esc(v)) for i, v in enumerate(r['waarden']))))
    o.append('</tbody></table>')
    o.append('<p class="wd-slot">%s</p>' % esc(vg['noot']))
    o.append('</div></section>')

    # ---------------------------------------------------------------- team
    o.append('<section class="wd-sec" id="team"><div class="wd-in">')
    o.append('<h2 class="wd-h2">%s</h2>' % esc(tm['h2']))
    o.append('<p class="wd-intro">%s</p>' % esc(tm['tekst']))
    o.append('<ul class="wd-team">')
    for i, m in enumerate(tm['mensen']):
        o.append('<li class="wd-mens">%s<div><h3 class="wd-h3">%s</h3><p class="wd-rol">%s</p><p>%s</p></div></li>'
                 % (H.img(m['foto'], 176, 176, X['alt_team'][i], 'wd-foto'), esc(m['naam']), esc(m['rol']), esc(m['zin'])))
    o.append('</ul>')
    o.append('<p class="wd-meer">%s</p>' % H.a(tm['href'], tm['link'], 'wd-lnk'))
    o.append('</div></section>')

    # ---------------------------------------------------------------- faq
    o.append('<section class="wd-sec" id="faq"><div class="wd-in">')
    o.append('<h2 class="wd-h2">%s</h2>' % esc(faq['h2']))
    o.append('<div class="wd-faqs">%s</div>' % H.faq(faq['items']))
    o.append('</div></section>')

    # ---------------------------------------------------------------- per stad
    o.append('<section class="wd-sec" id="stad"><div class="wd-in">')
    o.append('<h2 class="wd-h2">%s</h2>' % esc(sd['h2']))
    o.append('<p class="wd-intro">%s</p>' % esc(sd['tekst']))
    o.append('<ul class="wd-steden">%s<li class="wd-regio">%s</li></ul>'
             % (''.join('<li>%s</li>' % H.a(c['href'], c['naam']) for c in sd['steden']), H.a(sd['regio']['href'], sd['regio']['naam'])))
    o.append('</div></section>')

    # ---------------------------------------------------------------- verder
    o.append('<section class="wd-sec" id="verder"><div class="wd-in">')
    o.append('<h2 class="wd-h2">%s</h2>' % esc(vd['h2']))
    o.append('<div class="wd-groepen">')
    for gp in vd['groepen']:
        o.append('<div class="wd-groep"><h3 class="wd-h3">%s</h3><ul>%s</ul></div>'
                 % (esc(gp['titel']), ''.join('<li>%s</li>' % H.a(l['href'], l['label']) for l in gp['links'])))
    o.append('</div>')
    o.append('</div></section>')

    # ---------------------------------------------------------------- slot
    o.append('<section class="wd-sec wd-cta" id="demo"><div class="wd-in">')
    o.append('<h2 class="wd-h2">%s</h2>' % esc(cta['h2']))
    o.append('<p class="wd-intro">%s</p>' % esc(cta['tekst']))
    o.append('<div class="wd-acties">%s%s</div>' % (H.book(cta['knop'], 'wd-btn', PIJL), H.a(cta['href2'], cta['knop2'], 'wd-btn2')))
    o.append('</div></section>')
    return '\n'.join(o)
