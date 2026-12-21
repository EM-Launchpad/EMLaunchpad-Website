#!/usr/bin/env python3
"""Schrijft scripts/paginas/roostr/og.html: het echte rooster van 1A uit rooster.json, 1200 x 630.
Daarna maakt maak-og.mjs er assets/og-roostr.png van.
    python3 scripts/paginas/roostr/maak-og.py && node scripts/paginas/roostr/maak-og.mjs
"""
import html
import json
from pathlib import Path

MAP = Path(__file__).resolve().parent
D = json.loads((MAP / 'rooster.json').read_text(encoding='utf-8'))

vakjes = {}
for les, dag, uur, _lokaal in D['rooster']:
    if 0 in D['lessen'][les]['k']:
        vakjes.setdefault((dag, uur), []).append(D['lessen'][les])

tegels = ''
for (dag, uur), lessen in sorted(vakjes.items()):
    if uur > 6:
        continue
    binnen = ''.join(f'<b class="g-{x["g"]}">{html.escape(x["v"])}</b>' for x in lessen)
    tegels += f'<div style="grid-area:{uur + 1}/{dag + 1}">{binnen}</div>\n'

(MAP / 'og.html').write_text(f'''<!DOCTYPE html>
<!-- Gemaakt door maak-og.py. Bron van assets/og-roostr.png (1200 x 630), zie maak-og.mjs -->
<html lang="nl">
<head>
<meta charset="utf-8">
<style>
@font-face{{font-family:Lexend;src:url(../../../assets/fonts/lexend-latin.woff2) format("woff2");font-weight:100 900}}
html,body{{margin:0;width:1200px;height:630px;overflow:hidden}}
body{{position:relative;font-family:Lexend,system-ui,sans-serif;color:#fff;background:linear-gradient(180deg,#000f42,#00195e 60%,#0a2f94)}}
.r{{position:absolute;inset:14px;display:grid;grid-template-columns:1fr 1fr 3.1fr 1fr 1fr;grid-template-rows:repeat(4,62px) repeat(3,1fr);gap:8px}}
.r div{{display:flex;gap:6px;min-width:0}}
.r b{{flex:1;min-width:0;overflow:hidden;white-space:nowrap;border-radius:9px;padding:10px 0 0 11px;font-size:13px;letter-spacing:-.01em;font-weight:600;background:var(--b);color:var(--e);box-shadow:inset 5px 0 0 var(--e)}}
.r b+b,.r b:has(+b){{padding-left:10px}}
.g-talen{{--b:#e6ecfb;--e:#2f4fb8}}.g-exact{{--b:#e2f3f0;--e:#146457}}.g-mens{{--b:#f4ecdf;--e:#7d5011}}
.g-kunst{{--b:#f8e7ee;--e:#9c2f5c}}.g-sport{{--b:#fff3d1;--e:#875a12}}.g-levens{{--b:#eee9f8;--e:#6447a8}}
.m{{grid-area:5/3/8/4;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.m img{{height:52px}}
.m strong{{font-size:46px;line-height:1.1;font-weight:600;letter-spacing:-.03em;margin-top:14px}}
.m span{{font-size:20px;color:#f6c945;margin-top:16px}}
</style>
</head>
<body>
<div class="r">
{tegels}<div class="m"><img src="../../../assets/roostr/roostr-logo-wit.webp" alt=""><strong>Het lessenrooster<br>van je school,<br>zonder puzzelzomer.</strong><span>emlaunchpad.com/roostr</span></div>
</div>
</body>
</html>
''', encoding='utf-8')
print('og.html ok')
