# Ontwerp H, "Proefdruk": maakt de beelden van de diepe laag in de hero en de proefvellen.
#
#   python3 scripts/paginas/websites/ontwerpen/h/beelden.py
#
# Alle beelden zijn uitsneden van de bestaande schermafbeeldingen van de echte klantensites in assets/werk/
# (dus hun eigen foto's, zoals ze op hun site staan). Ze worden licht verzacht (diepte: de laag ligt achter de
# letters), donkerder gemaakt en een beetje in de donkerste tint van de zaak gezet, zodat er nooit een licht
# vlak over het scherm komt. Nodig: Pillow.
import os
from PIL import Image, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
UIT = os.path.join(R, 'assets', 'websites-h')

# id -> (bron, uitsnede (x1, y1, x2, y2), donkerste tint van de zaak, helderheid)
DIEP = {
    'amakhosi': ('assets/werk/amakhosi2-glang-780.webp', (258, 1960, 702, 2600), (29, 0, 0), .78),
    'clinic3d': ('assets/werk/clinic3d-glang-780.webp', (139, 1125, 681, 1490), (31, 24, 15), .42),
    'bambine': ('assets/werk/bambine-lang-1200.webp', (125, 1990, 490, 2400), (42, 33, 27), .44),
    'madelyn': ('assets/werk/madelyn-lang-1200.webp', (610, 96, 1200, 690), (21, 16, 11), .78),
    'kleinhof': ('assets/werk/kleinhof2-gsm-780.webp', (10, 150, 770, 1000), (29, 27, 21), .56),
    'mett-u': ('assets/werk/mettu-glang-780.webp', (90, 1774, 670, 2500), (14, 20, 13), .58),
}
# eerste scherm van de site op de gsm (proefvellen), uit de huidige schermafbeeldingen van 780 x 1688
GSM = {
    'amakhosi': 'assets/werk/amakhosi2-gsm-780.webp',
    'clinic3d': 'assets/werk/clinic3d2-gsm-780.webp',
    'bambine': 'assets/werk/bambine-gsm-780.webp',
    'madelyn': 'assets/werk/madelyn-gsm-780.webp',
    'kleinhof': 'assets/werk/kleinhof2-gsm-780.webp',
    'mett-u': 'assets/werk/mettu-gsm-780.webp',
}
MAAT = (600, 750)   # 4:5, CSS schaalt (object-fit: cover)


def maak(bron, box, tint, licht):
    im = Image.open(os.path.join(R, bron)).convert('RGB').crop(box)
    # vullen tot 4:5 (cover) en verkleinen
    w, h = im.size
    doel = MAAT[0] / MAAT[1]
    if w / h > doel:
        nw = int(h * doel); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w / doel); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    im = im.resize(MAAT, Image.LANCZOS)
    im = im.filter(ImageFilter.GaussianBlur(1.1))
    im = ImageEnhance.Color(im).enhance(.86)
    im = ImageEnhance.Brightness(im).enhance(licht)
    im = Image.blend(im, Image.new('RGB', MAAT, tint), .22)
    return im


def main():
    os.makedirs(UIT, exist_ok=True)
    for k, (bron, box, tint, licht) in DIEP.items():
        im = maak(bron, box, tint, licht)
        for b in (600, 360):
            out = os.path.join(UIT, 'diep-%s-%d.webp' % (k, b))
            (im if b == 600 else im.resize((b, int(b * 1.25)), Image.LANCZOS)).save(out, 'WEBP', quality=60, method=6)
            print(os.path.relpath(out, R), os.path.getsize(out), 'B')
    for k, bron in GSM.items():
        im = Image.open(os.path.join(R, bron)).convert('RGB').resize((390, 844), Image.LANCZOS)
        out = os.path.join(UIT, 'gsm-%s-390.webp' % k)
        im.save(out, 'WEBP', quality=72, method=6)
        print(os.path.relpath(out, R), os.path.getsize(out), 'B')


if __name__ == '__main__':
    main()
