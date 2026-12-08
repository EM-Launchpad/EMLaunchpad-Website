# De vakken van de startpagina van clinic3d.be per laag, voor de exploded view van ontwerp G (overgenomen van ontwerp C).
# Bron: scripts/paginas/websites/sites.json (clinic3d, gemeten in de live pagina met headless Chrome op
# 6/11/2026, dezelfde dag als de schermafbeeldingen in assets/werk/websites/), in procent van 1440x900 (desk)
# en 390x844 (gsm). EXTRA zijn eigen metingen op dezelfde schermafbeeldingen, voor wat sites.json niet meet.
import io, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SITES = os.path.join(HERE, '..', '..', 'sites.json')

# k uit sites.json -> laag. "bar" blijft in de ontwerplaag (de witte balk zelf).
LAAG = {'bar': 'ontwerp', 'foto': 'beelden', 'logo': 'merk', 'menu': 'merk', 'knop': 'knop', 'titel': 'tekst', 'tekst': 'tekst'}

# eigen metingen (procent), op de schermafbeeldingen van 6/11/2026
EXTRA = {
    'desk': [
        {'k': 'eyebrow', 'laag': 'tekst', 'x': 11.6, 'y': 14.6, 'w': 27.0, 'h': 2.0},
        {'k': 'bijschrift', 'laag': 'tekst', 'x': 61.4, 'y': 73.2, 'w': 21.0, 'h': 2.6},
        # tweede foto van de strook onderaan (zit niet in sites.json) en de lijn onder "Home" in het menu
        {'k': 'foto', 'laag': 'beelden', 'x': 27.15, 'y': 83.19, 'w': 12.71, 'h': 16.81},
        {'k': 'menu', 'laag': 'merk', 'x': 29.2, 'y': 5.8, 'w': 3.2, 'h': 0.9},
        # de sterren van de kliniek: in geen enkele laag, deze pagina toont geen sterren of scores
        {'k': 'sterren', 'laag': 'weg', 'x': 11.6, 'y': 56.4, 'w': 12.6, 'h': 2.6},
    ],
    'gsm': [
        {'k': 'eyebrow', 'laag': 'tekst', 'x': 11.3, 'y': 13.1, 'w': 77.4, 'h': 1.9},
        {'k': 'menu', 'laag': 'merk', 'x': 85.5, 'y': 3.0, 'w': 8.5, 'h': 3.2},
        {'k': 'sterren', 'laag': 'weg', 'x': 29.0, 'y': 61.0, 'w': 42.0, 'h': 2.6},
    ],
}
PAD = {'desk': 0.3, 'gsm': 0.35}   # marge rond elk vak, in procent


def _laad():
    s = json.load(io.open(SITES, encoding='utf-8'))['sites']['clinic3d']
    out = {}
    for kind in ('desk', 'gsm'):
        lst = [dict(v, laag=LAAG[v['k']], bron='sites.json') for v in s[kind]]
        lst += [dict(v, bron='eigen') for v in EXTRA[kind]]
        out[kind] = lst
    return out, s['at']


VAKKEN, GEMETEN = _laad()
