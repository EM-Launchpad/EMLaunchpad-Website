# Kleine afgeleiden voor de Clinic3D-band van ontwerp G (Pillow), naast de bestaande beelden (niets overschreven).
# Bron: assets/werk/branche/praktijk-clinic3d-afspraak-1200.webp (rechter gsm: de online agenda van clinic3d.be,
#       schermafbeelding van oktober 2026, ook gebruikt op website-voor-praktijken) en
#       assets/video/interview-dr-kenis-poster.webp (de poster van het interview).
# Uit:  assets/websites-lagen/clinic3d-boeken-gsm-326.webp en -164.webp (alleen het scherm van de gsm, 326x711 en 164x358)
#       assets/websites-lagen/clinic3d-kenis-128.webp (128x80, voor het kleine beeld bij het citaat)
# Gebruik: python3 scripts/paginas/websites/ontwerpen/g/maak_bewijs.py
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
UIT = os.path.join(R, 'assets', 'websites-lagen')
os.makedirs(UIT, exist_ok=True)


def bewaar(im, naam, q=80):
    p = os.path.join(UIT, naam)
    im.save(p, 'WEBP', quality=q, method=6)
    print(os.path.relpath(p, R), im.size, os.path.getsize(p) // 1024, 'kB')


src = Image.open(os.path.join(R, 'assets/werk/branche/praktijk-clinic3d-afspraak-1200.webp')).convert('RGB')
scherm = src.crop((642, 121, 968, 832))          # het scherm van de rechter gsm, zonder de rand
bewaar(scherm, 'clinic3d-boeken-gsm-326.webp')
bewaar(scherm.resize((164, round(711 * 164 / 326)), Image.LANCZOS), 'clinic3d-boeken-gsm-164.webp')
poster = Image.open(os.path.join(R, 'assets/video/interview-dr-kenis-poster.webp')).convert('RGB')
bewaar(poster.resize((128, 80), Image.LANCZOS), 'clinic3d-kenis-128.webp', 82)
