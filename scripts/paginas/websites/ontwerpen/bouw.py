# Bouwt de ontwerpen van de nieuwe Websites-pagina uit één bron per taal.
#
#   python3 scripts/paginas/websites/ontwerpen/bouw.py a b c d            voorvertoningen, NL + EN + FR
#   python3 scripts/paginas/websites/ontwerpen/bouw.py a --talen nl       alleen NL
#   python3 scripts/paginas/websites/ontwerpen/bouw.py a --definitief --uit /tmp/def
#
# Bron per taal = tekst/<taal>.json (gedeeld door de vier ontwerpen) + <ontwerp>/<taal>.json (eigen teksten
# van dat ontwerp, onder de sleutel "x"). Sjabloon = <ontwerp>/body.py. Head en staart = kern.py.
#
# Voorvertoning: websites-<x>.html, en/websites-<x>.html, fr/websites-<x>.html in de hoofdmap, met noindex
# en zonder JSON-LD, canonical, og:url of hreflang. Ze staan niet in de sitemap en niemand linkt ernaar.
#
# Definitief (pas als Martijn gekozen heeft): Websites.html, en/Websites.html, fr/Websites.html met
# canonical, hreflang en JSON-LD. Schrijft standaard NIET in de hoofdmap: geef --uit . pas in die stap.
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
    ap.add_argument('ontwerpen', nargs='+', choices=['a', 'b', 'c', 'd'])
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
