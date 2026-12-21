# Maakt de beelden van de Projecten-pagina uit de schermafbeeldingen die al in assets/werk en assets/roostr staan.
# Per klant: <id>-900.webp (kaart, 900x1100, schuift bij hover) en <id>-480.webp (venster in het keuzescherm, 480x360).
# Bestanden in assets/ staan een jaar in de cache: geef een nieuw beeld een nieuwe naam.
# Gebruik: python3 scripts/paginas/projecten/maak-beelden.py
import os
from PIL import Image

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
UIT = os.path.join(R, 'assets', 'projecten')
BRON = {'clinic3d': 'clinic3d2', 'amakhosi': 'amakhosi2', 'kleinhof': 'kleinhof2', 'bambine': 'bambine', 'madelyn': 'madelyn', 'mett-u': 'mettu'}

os.makedirs(UIT, exist_ok=True)
for naam, bron in BRON.items():
    im = Image.open(os.path.join(R, 'assets', 'werk', bron + '-lang-1200.webp')).convert('RGB')
    im.crop((0, 0, 1200, 1467)).resize((900, 1100), Image.LANCZOS).save(os.path.join(UIT, naam + '-900.webp'), quality=78, method=6)
    im.crop((0, 0, 1200, 900)).resize((480, 360), Image.LANCZOS).save(os.path.join(UIT, naam + '-480.webp'), quality=76, method=6)
