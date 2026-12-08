# Kleine afgeleiden van de echte schermafbeeldingen voor de carousel "Echt werk" van ontwerp G (Pillow).
# Bron: assets/werk/websites/kaart-*-960.webp (laptop) en assets/werk/*-gsm-780.webp (gsm), zoals in tekst/nl.json.
# Uit:  assets/websites-lagen/car-<naam>-480.webp (laptop, 480x300) en car-<naam>-200.webp (gsm, 200x433).
# Gebruik: python3 scripts/paginas/websites/ontwerpen/g/maak_car.py
import io, json, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
UIT = os.path.join(R, 'assets', 'websites-lagen')
L = json.load(io.open(os.path.join(HERE, '..', 'tekst', 'nl.json'), encoding='utf-8'))
os.makedirs(UIT, exist_ok=True)
for s in L['werk']['items']:
    for src, w, h in ((s['kaart'], 480, 300), (s['gsm'], 200, 433)):
        im = Image.open(os.path.join(R, src)).convert('RGB')
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).crop((0, 0, w, h))
        naam = os.path.basename(src).replace('-960.webp', '').replace('-780.webp', '').replace('kaart-', '')
        p = os.path.join(UIT, 'car-%s-%d.webp' % (naam, w))
        im.save(p, 'WEBP', quality=78, method=6)
        print(os.path.relpath(p, R), im.size, os.path.getsize(p) // 1024, 'kB')
