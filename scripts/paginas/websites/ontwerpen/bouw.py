# Bouwt de pagina Websites (NL, EN, FR) uit één bron per taal.
#
#   python3 scripts/paginas/websites/ontwerpen/bouw.py g --definitief --uit .   de live pagina's bouwen
#   python3 scripts/paginas/websites/ontwerpen/bouw.py g                        voorvertoning websites-g.html (noindex)
#   python3 scripts/paginas/websites/ontwerpen/bouw.py g --talen nl             alleen NL
#
# Het gekozen ontwerp is g ("Uit elkaar", december 2026). De andere ontwerpen (a tot h) staan in de geschiedenis
# van PR 13. Bron per taal = tekst/<taal>.json (gedeelde inhoud) + g/<taal>.json (teksten van het ontwerp, onder
# de sleutel "x"). Sjabloon = g/body.py. Head en staart = kern.py. Stijl en script: websites-lagen.css en
# websites-lagen.js in de hoofdmap, beelden in assets/websites-lagen/.
#
# Definitief: Websites.html, en/Websites.html, fr/Websites.html met canonical, hreflang en JSON-LD. Zonder --uit
# schrijft --definitief naar /tmp/websites-definitief. Daarna: check_talen.py g --definitief . en controle.mjs.
#
# Voorvertoning: websites-g.html, en/, fr/ met noindex en zonder JSON-LD, canonical, og:url of hreflang. Alleen
# om te testen: niet committen.
import argparse, importlib.util, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kern  # noqa: E402

TALEN = ('nl', 'en', 'fr')


def laad_ontwerp(x):
    spec = importlib.util.spec_from_file_location('ontwerp_' + x, os.path.join(HERE, x, 'body.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for k in ('PREFIX', 'CSS', 'JS', 'V', 'FILE', 'body'):
        assert hasattr(mod, k), 'ontwerp %s mist %s in body.py' % (x, k)
    return mod


def bron(x, lang):
    L = json.load(io.open(os.path.join(HERE, 'tekst', lang + '.json'), encoding='utf-8'))
    eigen = os.path.join(HERE, x, lang + '.json')
    if os.path.exists(eigen):
        E = json.load(io.open(eigen, encoding='utf-8'))
        assert set(E) == {'x'}, '%s: eigen teksten staan onder de sleutel "x"' % eigen
        L['x'] = E['x']
    return L


def bouw(x, lang, definitief=False):
    D = laad_ontwerp(x)
    L = bron(x, lang)
    H = kern.Helpers(L, lang, D.PREFIX)
    main = D.body(L, lang, H)
    assert '<main' not in main, 'body() geeft de inhoud van <main>, niet <main> zelf'
    return (kern.head(L, lang, D, definitief) +
            '<main id="main" tabindex="-1">\n' + main.strip() + '\n</main>\n' +
            kern.tail(L, lang, D))


def pad(x, lang, definitief, uit):
    D = laad_ontwerp(x)
    naam = (kern.SLUG if definitief else D.FILE) + '.html'
    return os.path.join(uit, '' if lang == 'nl' else lang, naam)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ontwerpen', nargs='+', choices=sorted(d for d in os.listdir(HERE) if os.path.isfile(os.path.join(HERE, d, 'body.py'))))
    ap.add_argument('--talen', nargs='+', default=list(TALEN), choices=TALEN)
    ap.add_argument('--definitief', action='store_true')
    ap.add_argument('--uit', default=None)
    a = ap.parse_args()
    if a.definitief and len(a.ontwerpen) != 1:
        sys.exit('--definitief bouwt precies één ontwerp')
    uit = a.uit or ('/tmp/websites-definitief' if a.definitief else kern.R)
    for x in a.ontwerpen:
        for lang in a.talen:
            out = bouw(x, lang, a.definitief)
            p = pad(x, lang, a.definitief, uit)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            io.open(p, 'w', encoding='utf-8', newline='\n').write(out)
            print(os.path.relpath(p, uit), 'ok', len(out.encode('utf-8')))


if __name__ == '__main__':
    main()
