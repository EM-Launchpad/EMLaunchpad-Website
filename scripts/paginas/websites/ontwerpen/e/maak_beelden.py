# Ontwerp E: maakt de kleine beelden voor de wand in de hero, uit de schermafbeeldingen in de repo.
#
#   python3 scripts/paginas/websites/ontwerpen/e/maak_beelden.py
#
# Bron: assets/werk/websites/kaart-*-960.webp (computer, 960 x 600) en assets/werk/*-gsm-780.webp (gsm, 780 x 1688),
# schermafbeeldingen van de publieke klantensites (6/11/2026). Uit: assets/websites-e/ (webp, met vaste maten).
#   <id>-desk-480.webp   480 x 300   computer, voor de wand
#   <id>-desk-720.webp   720 x 450   computer, voor de wand op schermen met hoge dichtheid (de 960-versie is het origineel uit assets/werk/websites/)
#   <id>-gsm-280.webp    280 x 606   gsm, voor de wand
#   <id>-gsm-560.webp    560 x 1212  gsm, voor de wand op schermen met hoge dichtheid en voor #werk
# Reproduceerbaar: zelfde bron geeft dezelfde bytes (Pillow, vaste kwaliteit, geen metadata).
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
UIT = os.path.join(R, 'assets', 'websites-e')

DESK = {'amakhosi': 'kaart-amakhosi2-960', 'clinic3d': 'kaart-clinic3d2-960', 'bambine': 'kaart-bambine-960',
        'madelyn': 'kaart-madelyn-960', 'kleinhof': 'kaart-kleinhof2-960', 'mett-u': 'kaart-mettu-960'}
GSM = {'amakhosi': 'amakhosi2-gsm-780', 'clinic3d': 'clinic3d2-gsm-780', 'bambine': 'bambine-gsm-780',
       'madelyn': 'madelyn-gsm-780', 'kleinhof': 'kleinhof2-gsm-780', 'mett-u': 'mettu-gsm-780'}


def bewaar(im, naam, q):
    p = os.path.join(UIT, naam + '.webp')
    im.save(p, 'WEBP', quality=q, method=6)
    print(os.path.relpath(p, R), im.size, os.path.getsize(p))


def main():
    os.makedirs(UIT, exist_ok=True)
    for sid, f in DESK.items():
        im = Image.open(os.path.join(R, 'assets', 'werk', 'websites', f + '.webp')).convert('RGB')
        bewaar(im.resize((480, 300), Image.LANCZOS), sid + '-desk-480', 74)
        bewaar(im.resize((720, 450), Image.LANCZOS), sid + '-desk-720', 70)
    for sid, f in GSM.items():
        im = Image.open(os.path.join(R, 'assets', 'werk', f + '.webp')).convert('RGB')
        # het eerste scherm (390 x 844) zonder de onderste rand: verhouding 280 x 606
        h = round(780 * 606 / 280)
        im = im.crop((0, 0, 780, min(h, im.height)))
        bewaar(im.resize((280, 606), Image.LANCZOS), sid + '-gsm-280', 72)
        bewaar(im.resize((560, 1212), Image.LANCZOS), sid + '-gsm-560', 70)


if __name__ == '__main__':
    main()
