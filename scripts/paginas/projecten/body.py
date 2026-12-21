# Sjabloon van de Projecten-pagina. Volgorde: keuzescherm (twee glazen panelen), klantprojecten, eigen projecten, afsluiter.
# Zonder JavaScript staan de drie delen gewoon onder elkaar en zijn de panelen links naar #klanten en #eigen.
import html

esc = lambda s: html.escape(str(s), quote=False)
attr = lambda s: html.escape(str(s), quote=True)

# id op de Portfolio-pagina, naam, website, pagina met de volledige case (anders het deel op Portfolio)
CASES = [
    ('clinic3d', 'Clinic3D', 'clinic3d.be', 'Clinic3D'),
    ('amakhosi', 'Amakhosi Sauna', 'amakhosi.be', None),
    ('kleinhof', "'t Kleinhof", 'kleinhof.be', None),
    ('bambine', 'Bambine', 'bambine.be', None),
    ('madelyn', 'Frituur Madelyn', 'frituurmadelyn.be', None),
    ('mett-u', 'Mett-U VZW', 'mett-u.be', None),
]
IC = '<svg aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" viewBox="0 0 16 16"><path d="%s"></path></svg>'
PIJL, UIT = IC % 'M3 8h10M9 4l4 4-4 4', IC % 'M6 3h7v7M13 3L5 11'
# het glas: een matte laag en een rand die het beeld erachter breekt
GLAS = '<i aria-hidden="true" class="pj-mat"></i><i aria-hidden="true" class="pj-rand" data-pj-rand=""></i>'


def deur(soort, href, D, vensters):
    return f'''<a class="pj-deur is-{soort}" data-pj-naar="{href}" href="#{href}">
<span aria-hidden="true" class="pj-vensters">{vensters}</span>
<span class="pj-glas pj-paneel">{GLAS}<span class="pj-in"><span class="pj-naam">{esc(D['naam'])}</span><span class="pj-zin">{esc(D['deur'])}</span><span class="pj-ga">{esc(D['knop'])}{PIJL}</span></span></span>
</a>'''


def kaart(i, c, L, pre):
    id_, naam, domein, pagina = c
    soort, wat = L['cases'][id_]
    return f'''<li class="pj-kaart k{i + 1}"><img alt="" decoding="async" height="1100" loading="lazy" src="{pre}assets/projecten/{id_}-900.webp" width="900"/>
<div class="pj-glas pj-label">{GLAS}<div class="pj-in"><h3><a href="{pagina or 'Portfolio#' + id_}">{esc(naam)}</a></h3><p>{esc(soort)}</p><p class="pj-wat">{esc(wat)}</p></div>
<a aria-label="{attr(L['klant']['open'].format(d=domein))}" class="pj-uit" href="https://{domein}" rel="noopener" target="_blank" title="{attr(domein)}">{UIT}</a></div></li>'''


def body(L, lang, pre):
    K, E, R, C = L['klant'], L['eigen'], L['roostr'], L['cta']
    w1 = ''.join(f'<img alt="" class="v{i + 1}" decoding="async" height="360" src="{pre}assets/projecten/{x}-480.webp" width="480"/>'
                 for i, x in enumerate(('kleinhof', 'bambine', 'madelyn', 'clinic3d', 'amakhosi')))
    w2 = f'<img alt="" class="r1" decoding="async" height="605" src="{pre}assets/roostr/rooster-scherm-900.webp" width="900"/>'
    h1a, h1b = L['h1'].split(', ', 1)
    nl = '' if lang == 'nl' else ' hreflang="nl"'
    noot = f'<span class="pj-noot">{esc(R["nl"])}</span>' if R['nl'] else ''
    return f'''<main class="pj" data-pj="" id="main" tabindex="-1">
<script>(function(m){{var h=location.hash;m.setAttribute('data-stand',h==='#klanten'||h==='#eigen'?h.slice(1):'kies')}})(document.currentScript.parentNode)</script>
<section class="pj-kies">
<div class="wrap">
<h1>{esc(h1a)}, <span>{esc(h1b)}</span></h1>
<p class="pj-lede">{esc(L['lede'])}</p>
<nav aria-label="{attr(L['kies'])}" class="pj-deuren">
{deur('klant', 'klanten', K, w1)}
{deur('eigen', 'eigen', E, w2)}
</nav>
</div>
</section>
<div class="wrap pj-balk"><nav aria-label="{attr(L['kies'])}" class="pj-glas pj-schakel">{GLAS}<i aria-hidden="true" class="pj-lens"></i><a data-pj-naar="klanten" href="#klanten">{esc(K['naam'])}</a><a data-pj-naar="eigen" href="#eigen">{esc(E['naam'])}</a></nav></div>
<section aria-labelledby="pjKlant" class="pj-deel" data-deel="klanten" id="klanten">
<div class="wrap">
<div class="pj-kop"><h2 id="pjKlant" tabindex="-1">{esc(K['naam'])}</h2><p>{esc(K['lede'])}</p></div>
<ul class="pj-raster">
{chr(10).join(kaart(i, c, L, pre) for i, c in enumerate(CASES))}
</ul>
<p class="pj-alle"><a href="Portfolio">{esc(K['alle'])}{PIJL}</a></p>
</div>
</section>
<section aria-labelledby="pjEigen" class="pj-deel" data-deel="eigen" id="eigen">
<div class="wrap">
<div class="pj-kop"><h2 id="pjEigen" tabindex="-1">{esc(E['naam'])}</h2><p>{esc(E['lede'])}</p></div>
<article class="pj-roostr">
<img alt="{attr(R['alt'])}" class="pj-scherm" decoding="async" height="1075" loading="lazy" sizes="(max-width:900px) 150vw, 1000px" src="{pre}assets/roostr/rooster-scherm.webp" srcset="{pre}assets/roostr/rooster-scherm-900.webp 900w, {pre}assets/roostr/rooster-scherm.webp 1600w" width="1600"/>
<div class="pj-glas pj-verhaal">{GLAS}<div class="pj-in"><img alt="Roostr, powered by EM Launchpad" class="pj-logo" height="164" loading="lazy" src="{pre}assets/roostr/roostr-logo-wit.webp" width="560"/>
<p class="pj-status">{esc(R['status'])}</p>
<h3>{esc(R['kop'])}</h3>
<p>{esc(R['tekst'])}</p>
<a class="pj-ga" href="{pre}roostr"{nl}>{esc(R['knop'])}{PIJL}</a>{noot}</div></div>
</article>
</div>
</section>
<section class="pj-slot"><div class="wrap"><h2>{esc(C['kop'])}</h2><p>{esc(C['tekst'])}</p><a class="btn" data-book="" href="Contact">{esc(C['knop'])} {PIJL}</a></div></section>
</main>
'''
