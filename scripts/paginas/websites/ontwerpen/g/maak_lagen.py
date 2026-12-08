# Maakt de onderste laag ("Ontwerp") van de exploded view in ontwerp G (overgenomen van ontwerp C): de echte schermafbeelding van de
# startpagina van clinic3d.be (6/11/2026, assets/werk/websites/), met de vakken van tekst, beelden, logo, menu
# en knoppen weggehaald en opgevuld met de kleuren eromheen (diffusie). Wat weggehaald is, staat op de andere
# lagen als uitsnede van dezelfde schermafbeelding. De sterren onderaan de hero zitten in geen enkele laag:
# deze pagina toont geen sterren of reviewscores.
#
#   python3 scripts/paginas/websites/ontwerpen/g/maak_lagen.py
#
# Maakt ook clinic3d-samen-desk-1440/960.webp: de startpagina zonder de sterren, voor het slot van de pagina.
#
# Vakken: scripts/paginas/websites/sites.json (clinic3d, gemeten in de live pagina) plus de kleine eigen
# metingen in EXTRA (body.py), op dezelfde schermafbeelding.
import io, json, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, HERE)
from lagen import VAKKEN, PAD  # noqa: E402

BRON = {'desk': 'assets/werk/websites/clinic3d-desk-1440.webp', 'gsm': 'assets/werk/websites/clinic3d-gsm-780.webp'}
UIT = {'desk': [(1440, 'clinic3d-ontwerp-desk-1440.webp')],
       'gsm': [(780, 'clinic3d-ontwerp-gsm-780.webp'), (390, 'clinic3d-ontwerp-gsm-390.webp')]}


def vul(img, mask, rondes=1500):
    """Vult de pixels onder mask op met de kleuren rondom: eerst per rij lineair tussen de randen (of de kleur
    erboven als het vak de rand raakt), daarna gladgestreken tot de overgang niet meer opvalt."""
    a = img.astype(np.float64)
    H, W = mask.shape
    for y in range(H):
        row = mask[y]
        if not row.any():
            continue
        x = 0
        while x < W:
            if not row[x]:
                x += 1; continue
            x0 = x
            while x < W and row[x]:
                x += 1
            x1 = x  # [x0, x1)
            if x0 > 0 and x1 < W:
                l, r = a[y, x0 - 1], a[y, x1]
                t = (np.arange(x0, x1) - x0 + 1) / (x1 - x0 + 1)
                a[y, x0:x1] = l[None] * (1 - t[:, None]) + r[None] * t[:, None]
            elif y > 0:
                a[y, x0:x1] = a[y - 1, x0:x1]
    m = mask[..., None]
    for _ in range(rondes):
        p = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode='edge')
        g = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4
        a = np.where(m, g, a)
    return np.clip(a + 0.5, 0, 255).astype(np.uint8)


def samen():
    """De startpagina weer in elkaar voor het slot van de pagina: de echte schermafbeelding, alleen zonder de sterren
    (deze pagina toont geen sterren of reviewscores, net als het object bovenaan)."""
    im = Image.open(os.path.join(R, BRON['desk'])).convert('RGB')
    W, H = im.size
    mask = np.zeros((H, W), bool)
    p = PAD['desk']
    for v in VAKKEN['desk']:
        if v['laag'] == 'weg':
            x0 = max(0, int((v['x'] - p) * W / 100)); y0 = max(0, int((v['y'] - p) * H / 100))
            x1 = min(W, int(round((v['x'] + v['w'] + p) * W / 100))); y1 = min(H, int(round((v['y'] + v['h'] + p) * H / 100)))
            mask[y0:y1, x0:x1] = True
    out = Image.fromarray(vul(np.asarray(im), mask, rondes=400))
    for w in (1440, 960):
        o = out if w == W else out.resize((w, round(H * w / W)), Image.LANCZOS)
        q = os.path.join(R, 'assets', 'websites-g', 'clinic3d-samen-desk-%d.webp' % w)
        o.save(q, 'WEBP', quality=80, method=6)
        print(os.path.basename(q), o.size, os.path.getsize(q))


def main():
    samen()
    for kind, src in BRON.items():
        im = Image.open(os.path.join(R, src)).convert('RGB')
        W, H = im.size
        mask = np.zeros((H, W), bool)
        for v in VAKKEN[kind]:
            if v['laag'] == 'ontwerp':
                continue
            p = PAD[kind]
            x0 = max(0, int((v['x'] - p) * W / 100)); y0 = max(0, int((v['y'] - p) * H / 100))
            x1 = min(W, int(round((v['x'] + v['w'] + p) * W / 100))); y1 = min(H, int(round((v['y'] + v['h'] + p) * H / 100)))
            mask[y0:y1, x0:x1] = True
        out = Image.fromarray(vul(np.asarray(im), mask))
        for w, naam in UIT[kind]:
            h = round(H * w / W)
            o = out if w == W else out.resize((w, h), Image.LANCZOS)
            p = os.path.join(R, 'assets', 'websites-g', naam)
            o.save(p, 'WEBP', quality=80, method=6)
            print(naam, o.size, os.path.getsize(p))


if __name__ == '__main__':
    main()
