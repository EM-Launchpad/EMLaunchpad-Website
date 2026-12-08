# Ontwerp A, "Het colofon": maakt de lettertypes en beelden van de letterproef.
#
#   python3 scripts/paginas/websites/ontwerpen/a/fonts.py
#
# Lettertypes van de klanten (alleen binnen de letterproef), allemaal SIL Open Font License 1.1, uit de
# npm-pakketten van Fontsource (@fontsource/<naam>, latin-bestanden). Ze worden met fontTools verkleind tot de
# tekens die de proef nodig heeft (ASCII + de tekens uit a/nl.json) en als woff2 bewaard onder
# assets/websites-a/fonts/. Playfair Display heeft een Reserved Font Name: dat bestand blijft ongewijzigd
# (de latin-subset zoals Fontsource hem verdeelt), want een eigen subset zou een nieuwe naam vragen.
# Nodig: npm, pip install fonttools brotli, Pillow.
#
# De beelden zijn uitsneden van de bestaande schermafbeeldingen in assets/werk/*-gsm-780.webp.
import io, json, os, re, shutil, subprocess, sys, tarfile, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
UIT = os.path.join(R, 'assets', 'websites-a', 'fonts')
BEELD = os.path.join(R, 'assets', 'websites-a')

# bestand -> (npm-pakket, bestand in het pakket, sites die het gebruiken, subset of niet)
FONTS = {
    'playfair-400': ('playfair-display', 'playfair-display-latin-400-normal', ['amakhosi'], False),
    'playfair-400i': ('playfair-display', 'playfair-display-latin-400-italic', ['amakhosi'], False),
    'manrope-500': ('manrope', 'manrope-latin-500-normal', ['amakhosi'], True),
    'cormorant-500': ('cormorant-garamond', 'cormorant-garamond-latin-500-normal', ['clinic3d'], True),
    'jost-400': ('jost', 'jost-latin-400-normal', ['clinic3d'], True),
    'jost-500': ('jost', 'jost-latin-500-normal', ['clinic3d'], True),
    'fraunces-400': ('fraunces', 'fraunces-latin-400-normal', ['bambine', 'kleinhof'], True),
    'fraunces-400i': ('fraunces', 'fraunces-latin-400-italic', ['bambine'], True),
    'mulish-500': ('mulish', 'mulish-latin-500-normal', ['bambine'], True),
    'nunito-400': ('nunito-sans', 'nunito-sans-latin-400-normal', ['kleinhof'], True),
    'barlowc-700': ('barlow-condensed', 'barlow-condensed-latin-700-normal', ['madelyn'], True),
    'barlow-400': ('barlow', 'barlow-latin-400-normal', ['madelyn'], True),
}

# uitsnede uit de gsm-schermafbeelding (780 breed): bovenrand y, hoogte 840 -> 520 x 560
CROPS = {
    'amakhosi': ('assets/werk/amakhosi2-gsm-780.webp', 392),
    'clinic3d': ('assets/werk/clinic3d2-gsm-780.webp', 40),
    'bambine': ('assets/werk/bambine-gsm-780.webp', 266),
    'madelyn': ('assets/werk/madelyn-gsm-780.webp', 190),
    'kleinhof': ('assets/werk/kleinhof2-gsm-780.webp', 848),
    'mett-u': ('assets/werk/mettu-gsm-780.webp', 440),
}


def tekens(site_ids):
    """ASCII plus elk teken uit de proefteksten van deze sites (ook als hoofdletter, voor text-transform)."""
    L = json.load(io.open(os.path.join(HERE, 'nl.json'), encoding='utf-8'))['x']['proef']['sites']
    s = set(chr(c) for c in range(0x20, 0x7f)) | {' ', '·', '’'}
    for site in L:
        if site['id'] in site_ids:
            for k in ('eyebrow', 'kop', 'lede', 'knop'):
                t = site[k].replace('*', '')
                s |= set(t) | set(t.upper())
    return ''.join(sorted(s))


def pakketten(tmp):
    nodig = sorted({v[0] for v in FONTS.values()})
    for p in nodig:
        subprocess.run(['npm', 'pack', '@fontsource/' + p, '--silent'], cwd=tmp, check=True, stdout=subprocess.DEVNULL)
    out = {}
    for f in os.listdir(tmp):
        if f.endswith('.tgz'):
            naam = f[len('fontsource-'):].rsplit('-', 1)[0]
            d = os.path.join(tmp, naam)
            with tarfile.open(os.path.join(tmp, f)) as t:
                t.extractall(d, filter='data')
            out[naam] = os.path.join(d, 'package')
    return out


def main():
    os.makedirs(UIT, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='wa-fonts-')
    try:
        P = pakketten(tmp)
        totaal = 0
        for naam, (pkg, bestand, sites, sub) in FONTS.items():
            bron = os.path.join(P[pkg], 'files', bestand + '.woff2')
            doel = os.path.join(UIT, naam + '.woff2')
            if sub:
                subprocess.run([sys.executable, '-m', 'fontTools.subset', bron, '--flavor=woff2',
                                '--text=' + tekens(sites), '--layout-features=kern,liga', '--no-hinting',
                                '--desubroutinize', '--output-file=' + doel], check=True)
            else:
                shutil.copyfile(bron, doel)
            n = os.path.getsize(doel)
            totaal += n
            print('%-16s %6d B  %s' % (naam, n, 'subset' if sub else 'ongewijzigd (RFN)'))
        # licentie meeleveren (OFL vraagt dat de licentie bij het font staat)
        with io.open(os.path.join(UIT, 'OFL.txt'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('Lettertypes van klanten in de letterproef van websites-a. Bron: Fontsource (npm @fontsource/*).\n'
                    'Allemaal onder de SIL Open Font License 1.1. Copyright per familie:\n\n')
            for pkg in sorted({v[0] for v in FONTS.values()}):
                lic = io.open(os.path.join(P[pkg], 'LICENSE'), encoding='utf-8').read()
                eerste = lic.split('\n\n')[0].replace('\n', ' ')
                f.write('%s: %s\n' % (pkg, re.split(r'\s\S+\.ttf:', eerste)[0].strip()))
            f.write('\n')
            f.write(io.open(os.path.join(P['manrope'], 'LICENSE'), encoding='utf-8').read().split('\n', 1)[1].strip() + '\n')
        print('totaal fonts', totaal, 'B')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # uitsneden
    from PIL import Image
    for k, (f, y) in CROPS.items():
        im = Image.open(os.path.join(R, f)).convert('RGB').crop((0, y, 780, y + 840)).resize((520, 560), Image.LANCZOS)
        out = os.path.join(BEELD, 'proef-%s-520.webp' % k)
        im.save(out, 'WEBP', quality=74, method=6)
        print(os.path.relpath(out, R), os.path.getsize(out), 'B')


if __name__ == '__main__':
    main()
