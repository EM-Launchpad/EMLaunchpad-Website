# Ontwerp H, "Jouw naam, groot": maakt de beelden van de carousel "Echt werk" en het kleine beeld bij het citaat.
#
#   python3 scripts/paginas/websites/ontwerpen/h/beelden.py
#
# Per site één beeld (webp met transparantie): de echte startpagina op een laptop met daarvoor dezelfde site op de gsm.
# Bronnen: de schermafbeeldingen van de echte klantensites in assets/werk/ (werk.items[].kaart en .gsm in tekst/nl.json).
# Eén beeld per kaart in plaats van twee: zo blijft de carousel bij zes verzoeken. Nodig: Pillow.
import io
import json
import os
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
UIT = os.path.join(R, 'assets', 'websites-h')
W, H = 640, 400            # 16:10, getoond op hoogstens ongeveer 400 css-px breed
RAND = (15, 21, 32, 255)   # rand van de toestellen


def rond(im, r):
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), r, fill=255)
    im.putalpha(m)
    return im


def toestel(scherm, bw, bh, rand, r):
    """Scherm (bovenkant van de schermafbeelding, cover) in een donkere rand met ronde hoeken."""
    sw, sh = bw - 2 * rand, bh - 2 * rand
    im = scherm.convert('RGB')
    s = sw / im.size[0]
    im = im.resize((sw, max(sh, round(im.size[1] * s))), Image.LANCZOS).crop((0, 0, sw, sh))
    t = Image.new('RGBA', (bw, bh), RAND)
    t.paste(im, (rand, rand))
    lijn = ImageDraw.Draw(t)
    lijn.rounded_rectangle((0, 0, bw - 1, bh - 1), r, outline=(160, 195, 235, 60), width=1)
    return rond(t, r)


def schaduw(doek, vak, blur, alfa):
    s = Image.new('RGBA', doek.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle(vak, 14, fill=(0, 0, 0, alfa))
    return Image.alpha_composite(doek, s.filter(ImageFilter.GaussianBlur(blur)))


def maak(kaart, gsm):
    doek = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # laptop rechts
    lw, lh = 500, 316
    lx, ly = W - lw - 14, 18
    doek = schaduw(doek, (lx + 10, ly + 30, lx + lw - 10, ly + lh + 18), 16, 150)
    lap = toestel(Image.open(os.path.join(R, kaart)), lw, lh, 7, 10)
    doek.alpha_composite(lap, (lx, ly))
    voet = Image.new('RGBA', (lw + 44, 12), (0, 0, 0, 0))
    ImageDraw.Draw(voet).rounded_rectangle((0, 0, lw + 43, 11), 5, fill=(28, 36, 50, 255))
    doek.alpha_composite(voet, (lx - 22, ly + lh - 2))
    # gsm links ervoor
    gw, gh = 150, 316
    gx, gy = 26, H - gh - 14
    doek = schaduw(doek, (gx + 6, gy + 16, gx + gw - 6, gy + gh + 8), 14, 190)
    tel = toestel(Image.open(os.path.join(R, gsm)), gw, gh, 5, 20)
    doek.alpha_composite(tel, (gx, gy))
    return doek


def main():
    items = json.load(io.open(os.path.join(HERE, '..', 'tekst', 'nl.json'), encoding='utf-8'))['werk']['items']
    os.makedirs(UIT, exist_ok=True)
    for it in items:
        out = os.path.join(UIT, 'werk-%s.webp' % it['id'])
        maak(it['kaart'], it['gsm']).save(out, 'WEBP', quality=64, method=6, alpha_quality=80)
        print(os.path.relpath(out, R), os.path.getsize(out), 'B')
    # klein beeld bij het citaat van Dr. Kenis (uit de poster van het interview), 2x voor 96 x 60 css-px
    im = Image.open(os.path.join(R, 'assets', 'video', 'interview-dr-kenis-poster.webp')).convert('RGB')
    w, h = im.size
    nh = int(w * 120 / 192)
    im = im.crop((0, max(0, int((h - nh) * .3)), w, max(0, int((h - nh) * .3)) + nh)).resize((192, 120), Image.LANCZOS)
    out = os.path.join(UIT, 'kenis-192.webp')
    im.save(out, 'WEBP', quality=70, method=6)
    print(os.path.relpath(out, R), os.path.getsize(out), 'B')


if __name__ == '__main__':
    main()
