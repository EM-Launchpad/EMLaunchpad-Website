# HTML van de pagina Roostr. body(L, D) -> str. L = nl.json (meta en FAQ), D = rooster.json.
# Idee: het eerste scherm is het weekrooster van klas 1A en de kop staat in het gat dat elke Vlaamse school kent,
# de vrije woensdagnamiddag. Alle roosters op de pagina zijn echt berekend door de rekendienst van Roostr voor de
# demoschool (verzonnen namen); zie README. Alle inhoud staat in de HTML, roostr.js voegt de beweging en het
# proberen toe. Kleur per vakgroep zoals in Roostr zelf (web/src/lib/subjects.ts).
import html, json, re

DAGEN = ['Maandag', 'Dinsdag', 'Woensdag', 'Donderdag', 'Vrijdag']
KORT = {'Nederlands': 'Ned', 'Frans': 'Fra', 'Engels': 'Eng', 'Latijn': 'Lat', 'Wiskunde': 'Wis', 'Natuurwetenschappen': 'Nat',
        'Techniek': 'Tec', 'STEM': 'STEM', 'ICT': 'ICT', 'Geschiedenis': 'Ges', 'Aardrijkskunde': 'Aar', 'Mens & samenleving': 'M&S',
        'Muziek': 'Muz', 'Beeld': 'Bld', 'LO': 'LO', 'Godsdienst': 'God'}


def esc(s):
    return html.escape(str(s), quote=False)


def I(d, sw='2', vb='0 0 16 16'):
    return ('<svg aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" '
            'stroke-width="%s" viewBox="%s">%s</svg>' % (sw, vb, d))


ARROW = I('<path d="M3 8h10M9 4l4 4-4 4"></path>')
DOWN = I('<path d="M8 3v10M4 9l4 4 4-4"></path>')
PLUS = I('<path d="M8 3v10M3 8h10"></path>')


class School:
    def __init__(self, D):
        self.D, self.L, self.P = D, D['lessen'], D['rooster']

    def naam(self, l):
        return self.D['leerkrachten'][l['t']]['n']

    def kort(self, l):
        return re.sub(r'^(Mevr\.|Dhr\.) ', '', self.naam(l))

    def lokaal(self, r):
        return self.D['lokalen'][r][0].replace('Labo wetenschappen', 'Labo')

    def cel(self, k, d, p):
        return [x for x in self.P if x[1] == d and x[2] == p and k in self.L[x[0]]['k']]


def tegel(S, k, d, p):
    """Inhoud van één lesuur (dezelfde opbouw maakt roostr.js bij het wisselen van klas)."""
    c = sorted(S.cel(k, d, p), key=lambda x: S.L[x[0]]['v'])
    if not c:
        return 'is-leeg', ''
    if len(c) == 1:
        l = S.L[c[0][0]]
        return 'g-' + l['g'], '<b data-k="%s">%s</b><span>%s, %s</span>' % (esc(KORT[l['v']]), esc(l['v']), esc(S.kort(l)), esc(S.lokaal(c[0][3])))
    return 'is-duo', ''.join('<i class="g-%s"><b data-k="%s">%s</b></i>' % (S.L[x[0]]['g'], esc(KORT[S.L[x[0]]['v']]), esc(S.L[x[0]]['v'])) for x in c)


def hero(S):
    t = ''
    for d in range(5):
        for p in range(8):
            if d == 2 and p > 3:
                continue
            cls, inh = tegel(S, 0, d, p)
            t += '<div class="ro-t %s" data-d="%d" data-p="%d" style="grid-area:%d/%d">%s</div>' % (cls, d, p, p + 2 + (p > 3), d + 1, inh)
    dagen = ''.join('<span class="ro-dag" style="grid-area:1/%d">%s</span>' % (i + 1, x) for i, x in enumerate(DAGEN))
    kl = ''.join('<button aria-pressed="%s" data-klas="%d" type="button">%s</button>' % ('true' if i == 0 else 'false', i, n)
                 for i, n in enumerate(S.D['klassen']))
    return f'''<header class="ro-hero" data-ro-hero="">
<div aria-hidden="true" class="ro-bord" data-ro-bord="">{dagen}{t}</div>
<div class="ro-gat">
<img alt="Roostr, powered by EM Launchpad" class="ro-logo" height="164" src="assets/roostr/roostr-logo-wit.webp" width="560"/>
<h1>Het lessenrooster van je school, zonder puzzelzomer.</h1>
<p class="ro-lede">Roostr puzzelt alle lessen op hun plaats en zegt in gewone taal waarom iets niet past. Jij beslist.</p>
<div class="ro-cta"><a class="btn" data-book="" href="Contact">Plan een gratis demo {ARROW}</a><a class="ro-link" href="#probeer">Verplaats zelf een les {DOWN}</a></div>
</div>
<div class="ro-voet">
<p>Dit rooster is echt berekend door Roostr, voor een verzonnen school: 4 klassen, 12 leerkrachten, 128 lessen, 0 springuren.</p>
<div aria-label="Toon het rooster van klas" class="ro-klassen" data-ro-klassen="" role="group">{kl}</div>
</div>
</header>'''


def probeer(S):
    rijen = '<span></span>' + ''.join('<span class="ro-pdag"><b>%s</b><i>%s</i></span>' % (x, x[:2]) for x in DAGEN)
    for p in range(8):
        if p == 4:
            rijen += '<span class="ro-middag">middag</span>'
        rijen += '<span class="ro-uur"><b>%d</b>%s</span>' % (p + 1, S.D['uren'][p])
        for d in range(5):
            dicht = d == 2 and p > 3
            cls, inh = tegel(S, 0, d, p)
            rijen += '<button class="ro-c %s" data-d="%d" data-p="%d" type="button"%s><span class="ro-c-in">%s</span></button>' % (
                'is-dicht' if dicht else cls, d, p, ' disabled=""' if dicht else '', inh)
    kl = ''.join('<button aria-pressed="%s" data-klas="%d" type="button">%s</button>' % ('true' if i == 0 else 'false', i, n)
                 for i, n in enumerate(S.D['klassen']))
    return f'''<section class="ro-sec ro-licht" id="probeer">
<div class="wrap">
<div class="ro-kop"><h2>Verplaats een les. Roostr zegt meteen of het kan.</h2>
<p>Dit is het rooster van de voorbeeldschool, met de regels erbij. Kies een les en kijk waar ze naartoe mag.</p></div>
<div class="ro-speel" data-ro-speel="">
<div class="ro-paneel">
<div class="ro-klassen is-licht" aria-label="Kies een klas" role="group" data-ro-kies="">{kl}</div>
<div aria-live="polite" class="ro-zeg" data-ro-zeg=""><b>Kies een les in het rooster.</b><p>Sleep ze met de muis, of tik eerst op de les en dan op een ander lesuur.</p></div>
<ul class="ro-legende"><li class="kan">Kan</li><li class="liever">Kan, maar liever niet</li><li class="niet">Kan niet</li></ul>
<dl class="ro-tel"><div><dt>Springuren klassen</dt><dd data-tel="klas">0</dd></div><div><dt>Springuren leerkrachten</dt><dd data-tel="lkr">0</dd></div><div><dt>Wensen niet gehaald</dt><dd data-tel="wens">0</dd></div></dl>
<div class="ro-knoppen"><button data-ro-terug="" disabled="" type="button">Ongedaan maken</button><button data-ro-reset="" disabled="" type="button">Begin opnieuw</button></div>
</div>
<div class="ro-raster" data-ro-raster="">{rijen}</div>
</div>
<noscript><p class="ro-nojs">Zet JavaScript aan om zelf lessen te verplaatsen.</p></noscript>
</div>
</section>'''


def ingreep(S):
    borden = ''
    weg = {(a[0], a[1], a[2]): a for a in S.D['ingreep']}
    for k, n in enumerate(S.D['klassen']):
        t = ''
        for d in range(5):
            for p in range(8):
                c = S.cel(k, d, p)
                if not c:
                    continue
                m = weg.get((c[0][0], d, p))
                extra = ' data-nd="%d" data-np="%d"' % (m[3], m[4]) if m else ''
                bezet = ' is-peeters' if d == 0 and p > 3 and S.L[c[0][0]]['t'] == 0 else ''
                g = 'is-duo' if len(c) > 1 else 'g-' + S.L[c[0][0]]['g']
                t += '<i class="%s%s%s" style="--d:%d;--p:%d"%s>%s</i>' % (g, ' is-weg' if m else '', bezet, d, p, extra, esc(KORT[S.L[c[0][0]]['v']]) if m else '')
        borden += '<figure><figcaption>%s</figcaption><div class="ro-mini">%s</div></figure>' % (n, t)
    return f'''<section class="ro-sec ro-ingreep" data-ro-ingreep="">
<div class="wrap">
<div class="ro-kop"><h2>Iets verandert in oktober. Je begint niet opnieuw.</h2>
<p>Zeg het tegen de assistent zoals je het tegen een collega zegt. Roostr zoekt een nieuw rooster met zo weinig mogelijk wijzigingen.</p></div>
<div class="ro-in-grid">
<div class="ro-chat">
<p class="ro-jij">Mevr. Peeters kan niet meer op maandagnamiddag.</p>
<div class="ro-as"><p>Ik zet maandagnamiddag bij Mevr. Peeters op niet beschikbaar. Twee lessen Wiskunde moeten dan een andere plaats krijgen: die van 1A en die van 2A.</p>
<button class="ro-doe" data-ro-doe="" type="button">Toepassen</button></div>
<p aria-live="polite" class="ro-uit" data-ro-uit=""><b>6 van de 128 lessen</b> krijgen een ander lesuur. De andere 122 blijven op hun uur staan.</p>
</div>
<div aria-label="Het rooster van de vier klassen: zes lessen verschuiven" class="ro-borden" role="img">{borden}</div>
</div>
</div>
</section>'''


def ochtend(S):
    cijfers = ''.join('<text x="%s" y="%s">%d</text>' % (x, y, n) for n, x, y in ((12, 100, 34), (3, 170, 107), (6, 100, 180), (9, 30, 107)))
    tikken = ''.join('<path d="M100 8v%d" transform="rotate(%d 100 100)"></path>' % (10 if i % 3 == 0 else 5, i * 30) for i in range(12))
    return f'''<section class="ro-sec ro-ochtend" data-ro-ochtend="">
<div class="wrap">
<div class="ro-och-grid">
<div class="ro-klokvak"><div class="ro-klok">
<svg aria-hidden="true" viewBox="0 0 200 200"><circle cx="100" cy="100" r="97"></circle><g class="tik">{tikken}</g><g class="cij">{cijfers}</g>
<path class="wz-u" d="M100 108V56" data-wz="u" style="transform:rotate(230deg)"></path><path class="wz-m" d="M100 112V28" data-wz="m" style="transform:rotate(240deg)"></path><circle class="as" cx="100" cy="100" r="5"></circle></svg><p aria-hidden="true" class="ro-nu" data-nu=""><b>7.40</b>Ze meldt zich zelf af</p>
</div></div>
<div class="ro-och-tekst">
<h2>Dinsdag, 7.40 uur. Mevr. Maes is ziek.</h2>
<ol>
<li data-min="460"><time>7.40</time><div><h3>Ze meldt zich zelf af</h3><p>Op haar telefoon, bij Mijn dag. Een reden hoeft ze niet te geven. Jij ziet het meteen bij de vervangingen.</p></div></li>
<li data-min="465"><time>7.45</time><div><h3>Roostr zoekt wie kan overnemen</h3><p>Wie al lesgeeft, valt weg. Wie de klas kent, het vak geeft of een springuur heeft, staat bovenaan.</p>
<table><caption class="ro-sr">Voorstel voor de drie lessen van Mevr. Maes op dinsdag</caption><tbody>
<tr><th scope="row">3de lesuur</th><td>Geschiedenis, 1A</td><td><b>Mevr. Mertens</b> kent de klas</td></tr>
<tr><th scope="row">4de lesuur</th><td>Nederlands, 2B</td><td><b>Mevr. Peeters</b> kent de klas</td></tr>
<tr><th scope="row">5de lesuur</th><td>Engels, 2B</td><td><b>Dhr. De Smet</b> kent de klas</td></tr></tbody></table></div></li>
<li data-min="475"><time>7.55</time><div><h3>Jij kiest, zij weten het</h3><p>Een vervanger, opvang of de les valt weg: dat beslis jij per lesuur. Wie een les overneemt, krijgt een melding.</p></div></li>
<li data-min="505"><time>8.25</time><div><h3>De bel gaat, het scherm klopt al</h3><p>In de leraarskamer hangen de vervangingen van vandaag op het scherm. Roostr telt mee wie al vaak insprong, zodat het eerlijk blijft.</p></div></li>
</ol>
</div>
</div>
</div>
</section>'''


def rollen(S):
    def rij(u, v, extra, cls=''):
        return '<li class="%s"><time>%s</time><b>%s</b><span>%s</span></li>' % (cls, u, esc(v), esc(extra))
    pe = ''
    for p in range(3):
        x = [x for x in S.P if x[1] == 1 and x[2] == p and S.L[x[0]]['t'] == 0][0]
        l = S.L[x[0]]
        pe += rij(S.D['uren'][p], l['v'], '%s, %s' % (S.D['klassen'][l['k'][0]], S.lokaal(x[3])), 'g-' + l['g'])
    pe += rij(S.D['uren'][3], 'Nederlands', '2B, vervanging voor Mevr. Maes', 'is-verv')
    kl = ''
    for p in range(8):
        c = sorted(S.cel(0, 1, p), key=lambda x: S.L[x[0]]['v'])
        if c:
            kl += rij(S.D['uren'][p], ' of '.join(S.L[x[0]]['v'] for x in c), ' of '.join(S.lokaal(x[3]) for x in c), 'g-' + S.L[c[0][0]]['g'])
    R = [
        ('lkr', 'De leerkracht', 'Opent Mijn dag op de telefoon: eigen lessen, toezichten en vervangingen. Of volgt alles in Outlook, Google Agenda of op de iPhone.',
         f'<div class="ro-tel-toestel"><p class="ro-tt">Mijn dag<span>Mevr. Peeters, dinsdag</span></p><ul class="ro-lijst">{pe}</ul></div>'),
        ('oud', 'De leerling en de ouders', 'Krijgen een link met het weekrooster van de klas, zonder account. Afwezigheden en opmerkingen staan er niet op.',
         f'<div class="ro-tel-toestel"><p class="ro-tt">Klas 1A<span>dinsdag</span></p><ul class="ro-lijst is-dicht">{kl}</ul></div>'),
        ('dir', 'De directie', 'Bekijkt een versie voor ze naar iedereen gaat, zet een opmerking bij een les en keurt goed of af.',
         '<div class="ro-kaart"><p class="ro-tt">Versie 2 wacht op goedkeuring<span>Voorgelegd door de roostermaker</span></p><blockquote>LO van 2A staat maandag op het 1ste lesuur. Kan de sporthal dan al open?</blockquote><p class="ro-bij">Opmerking bij LO, 2A, maandag 1ste lesuur</p><p class="ro-knopjes"><span class="ja">Goedkeuren</span><span>Afkeuren met reden</span></p></div>'),
        ('scherm', 'De leraarskamer', 'Heeft een scherm met de vervangingen van vandaag en de volgende lesdag. Eén link openen volstaat.',
         '<div class="ro-tv"><p class="ro-tt">Vervangingen vandaag<span>dinsdag</span></p><table><tbody><tr><td>3</td><td>1A Geschiedenis</td><td>Mevr. Mertens</td></tr><tr><td>4</td><td>2B Nederlands</td><td>Mevr. Peeters</td></tr><tr><td>5</td><td>2B Engels</td><td>Dhr. De Smet</td></tr></tbody></table></div>'),
        ('deur', 'De deur van het lokaal', 'Toont op een tablet wie er nu les heeft en wanneer het lokaal vrij is.',
         '<div class="ro-deur"><p class="ro-tt">Sporthal<span>maandag, 10.30 uur</span></p><p class="ro-bezet">Bezet</p><p>LO, klas 1A<br/>Dhr. Willems</p><p class="ro-bij">Na de middag, 12.55 uur: LO, klas 2B</p></div>'),
    ]
    tabs = ''.join('<li class="%s"><button aria-expanded="%s" aria-controls="ro-w-%s" data-rol="%s" type="button"><h3>%s</h3></button><div class="ro-rol-t"><p>%s</p></div><div class="ro-w" id="ro-w-%s">%s</div></li>'
                   % ('is-aan' if i == 0 else '', 'true' if i == 0 else 'false', a, a, b, c, a, w) for i, (a, b, c, w) in enumerate(R))
    return f'''<section class="ro-sec ro-licht ro-rollen">
<div class="wrap">
<div class="ro-kop"><h2>Eén rooster. Iedereen ziet het stuk dat telt.</h2></div>
<ul class="ro-rol" data-ro-rol="">{tabs}</ul>
</div>
</section>'''


def jaar():
    M = ['aug', 'sep', 'okt', 'nov', 'dec', 'jan', 'feb', 'mrt', 'apr', 'mei', 'jun']
    # naam, uitleg, balken (beginmaand, lengte) op een lijn van 11 maanden
    R = [
        ('Lessenrooster', 'Wensen verzamelen, berekenen, bijsturen en publiceren.', [(0, 1)], 'talen'),
        ('Vervangingen', 'Elke dag, met een eerlijke telling van wie al insprong.', [(1, 10)], 'exact'),
        ('Toezichten', 'Speelplaats, refter en poort, liefst bij wie net ervoor of erna lesgeeft.', [(1, 10)], 'sport'),
        ('Toetsenkalender', 'Niet te veel toetsen op één dag, met een toetsvrije week als je wilt.', [(1, 10)], 'mens'),
        ('Klassenraden', 'Niemand op twee plaatsen tegelijk en zo weinig mogelijk wachten.', [(4, .5), (7.5, .5), (10.4, .5)], 'levens'),
        ('Oudercontact', 'Gesprekken achter elkaar, met briefjes voor de ouders.', [(3, .4), (5.4, .4), (8.5, .4)], 'kunst'),
        ('Examenrooster', 'Examens gespreid over de dagen, met toezichters en lokalen.', [(4.2, .6), (10, .8)], 'talen'),
        ('Uitstappen en stages', 'De lessen van die klas vallen weg, de begeleiders staan genoteerd.', [(2, .4), (5.5, 2), (9.2, .5)], 'exact'),
        ('Volgend schooljaar', 'Kopieer je gegevens. Het rooster van dit jaar blijft gewoon gelden.', [(9, 2)], 'sport'),
    ]
    rij = ''.join('<li><h3>%s</h3><p>%s</p><div aria-hidden="true" class="ro-baan">%s</div></li>' % (
        esc(n), esc(u), ''.join('<i class="g-%s" style="--s:%s;--l:%s"></i>' % (g, s, l) for s, l in b)) for n, u, b, g in R)
    return f'''<section class="ro-sec ro-jaar" data-ro-jaar="">
<div class="wrap">
<div class="ro-kop"><h2>Van augustus tot juni in hetzelfde programma.</h2>
<p>Het rooster is het begin. Alles wat erop volgt, rekent ermee verder.</p></div>
<div aria-hidden="true" class="ro-maanden">{''.join('<span>%s</span>' % m for m in M)}</div>
<ul class="ro-banen">{rij}</ul>
<p class="ro-noot">De maanden zijn een voorbeeld. Je kiest zelf wanneer je iets plant.</p>
</div>
</section>'''


def overstap():
    kol = ''.join('<li><span>%s</span><b>%s</b></li>' % x for x in (('Lkr', 'Leerkracht'), ('Kl.', 'Klas'), ('Vak', 'Vak'), ('u/w', 'Lesuren per week')))
    return f'''<section class="ro-sec ro-licht ro-start" data-ro-start="">
<div class="wrap">
<div class="ro-start-grid">
<div><h2>Je lijsten bestaan al. Begin daarmee.</h2>
<p>Plak je leerkrachten, klassen en lesopdrachten uit Excel, of lees een export van Untis of aSc Timetables in. Roostr herkent de kolommen zelf en zegt wat er ontbreekt.</p>
<ul aria-label="Voorbeeld van herkende kolommen" class="ro-kolommen">{kol}</ul>
<p>Werk je in het buitengewoon secundair onderwijs? Dan plan je ook begeleiding, stages en busvervoer, en krijgt elke klas een dagplanning met pictogrammen.</p></div>
<figure><img alt="Roostr met het weekrooster van klas 1A: per lesuur het vak, de leerkracht en het lokaal, en rechts de kwaliteit van het rooster" height="1075" loading="lazy" sizes="(max-width:900px) 92vw, 640px" src="assets/roostr/rooster-scherm.webp" srcset="assets/roostr/rooster-scherm-900.webp 900w, assets/roostr/rooster-scherm.webp 1600w" width="1600"/>
<figcaption>Het scherm van de roostermaker, met de voorbeeldschool.</figcaption></figure>
</div>
</div>
</section>'''


def faq(L):
    q = ''.join('<div class="faq-item"><button class="faq-q" type="button"><span>%s</span><span class="ic">%s</span></button><div class="faq-a"><div class="faq-a-inner">%s</div></div></div>'
                % (esc(x['q']), PLUS, esc(x['a'])) for x in L['faq'])
    return f'''<section class="ro-sec ro-faq" id="faq">
<div class="wrap ro-faq-grid">
<div><h2>Vragen van roostermakers</h2><p>Staat je vraag er niet bij? <a href="Contact">Stel ze ons</a>. Lees ook hoe we <a href="AI-Automatisering">ander terugkerend werk automatiseren</a>.</p></div>
<div class="faq-list">{q}</div>
</div>
</section>'''


def slot(S):
    t = ''
    for p in range(4):
        for d in (0, 1, 3, 4):
            cls, inh = tegel(S, 2, d, p)
            t += '<div class="ro-t %s" style="grid-area:%d/%d">%s</div>' % (cls, p + 1, d + 1, inh)
    return f'''<section class="ro-slot" id="contact" data-ro-slot="">
<div aria-hidden="true" class="ro-slot-bord">{t}</div>
<div class="ro-slot-in">
<h2>Nog één vrij lesuur.</h2>
<p>In 30 minuten tonen we Roostr en bekijken we wat jullie rooster moeilijk maakt.</p>
<a class="btn" data-book="" href="Contact">Plan een gratis demo {ARROW}</a>
</div>
</section>'''


def body(L, D):
    S = School(D)
    data = '<script id="roData" type="application/json">%s</script>' % json.dumps(dict(D, kort=KORT), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return ('<main class="ro-main" id="main" tabindex="-1">\n' + '\n'.join([hero(S), probeer(S), ingreep(S), ochtend(S), rollen(S), jaar(), overstap(), faq(L), slot(S)])
            + '\n</main>\n' + data + '\n')
