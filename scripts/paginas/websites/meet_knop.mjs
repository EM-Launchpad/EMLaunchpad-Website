// Meet de vakken van het eerste scherm van een website, zoals in sites.json:
// bar, logo, menu, knop, titel, tekst en foto, in procent van het eerste scherm (x, y, w, h, 2 decimalen).
//
//   node scripts/paginas/websites/meet_knop.mjs amakhosi=https://amakhosi.be clinic3d=https://clinic3d.be
//   node scripts/paginas/websites/meet_knop.mjs --desk --uit /tmp/meting.json bambine=https://bambine.be
//   node scripts/paginas/websites/meet_knop.mjs --verberg "#cookie-banner, .cc-window" naam=https://...
//
// Standaard: gsm 390 x 844 (zoals een iPhone 12 tot 14, Chromium headless met touch en devicePixelRatio 2).
// Met --desk ook de computer, 1440 x 900. Zonder --uit gaat de json naar stdout. Het script schrijft nooit
// over sites.json: wil je de nieuwe meting overnemen, vergelijk ze dan eerst en neem dan ook nieuwe
// schermafbeeldingen van dezelfde dag (de vakken horen bij de beelden in assets/werk/websites/).
//
// Hoe de vakken gevonden worden (eenvoudige, controleerbare regels; kijk de uitkomst altijd na op een schermafbeelding,
// --foto <map> bewaart er een per site en per toestel):
//   bar    de kop van de pagina (header of role=banner, anders een vaste of klevende balk bovenaan) over de volle breedte,
//          van de bovenrand tot de onderkant van die kop (een aankondigingsbalk erboven telt mee);
//   logo   in de bar: een beeld of svg met "logo" in alt, class, id of bestandsnaam, of het beeld in de link naar de startpagina;
//   menu   in de bar: een zichtbare nav met minstens 3 zichtbare links (op de gsm meestal verborgen achter een knop);
//   knop   zichtbare a, button of [role=button] met een eigen achtergrondkleur of rand, 24 tot 140 px hoog;
//   titel  de eerste zichtbare h1;
//   tekst  de eerste zichtbare alinea van minstens 40 tekens onder de titel (buiten de bar en buiten knoppen);
//   foto   zichtbare img, video, canvas of een element met een achtergrondbeeld, minstens 6 % van het scherm.
// Alles wordt bijgesneden tot het eerste scherm; wat er volledig buiten valt, telt niet mee.
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SITES_JSON = path.join(HERE, 'sites.json');
const args = process.argv.slice(2);
const waarde = (k) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : null; };
const uit = waarde('--uit');
const verberg = waarde('--verberg');
const fotoMap = waarde('--foto');
const datum = waarde('--datum') || new Date().toISOString().slice(0, 10);
const desk = args.includes('--desk');
const metWaarde = new Set(['--uit', '--verberg', '--foto', '--datum']);
const doelen = args.filter((a, i) => !a.startsWith('--') && !metWaarde.has(args[i - 1]));

if (!doelen.length) {
  console.error('gebruik: node meet_knop.mjs [--desk] [--uit bestand.json] [--verberg "css"] [--foto map] naam=https://... [naam=url ...]');
  process.exit(2);
}
if (uit && path.resolve(uit) === path.resolve(SITES_JSON)) {
  console.error('meet_knop.mjs schrijft niet over sites.json: kies een ander bestand en vergelijk eerst.');
  process.exit(2);
}

const TOESTELLEN = { gsm: { width: 390, height: 844, mobile: true }, desk: { width: 1440, height: 900, mobile: false } };
const VOLGORDE = ['bar', 'foto', 'logo', 'knop', 'menu', 'titel', 'tekst'];

// draait in de pagina: geeft de vakken in pixels
function vakken() {
  const W = window.innerWidth, H = window.innerHeight;
  const zichtbaar = (el) => {
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2 || r.bottom <= 0 || r.top >= H || r.right <= 0 || r.left >= W) return null;
    for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < 0.05) return null;
    }
    return r;
  };
  const vak = (k, r) => ({ k, l: r.left, t: r.top, r: r.right, b: r.bottom });
  const kleur = (c) => c && c !== 'transparent' && !/rgba\([^)]*,\s*0\)$/.test(c);
  const uitvoer = [];

  // bar
  let kop = [...document.querySelectorAll('header, [role="banner"]')].map((e) => [e, zichtbaar(e)])
    .filter(([, r]) => r && r.top < H * 0.15 && r.width >= W * 0.9 && r.height < H * 0.4)
    .sort((a, b) => a[1].top - b[1].top)[0];
  if (!kop) {
    kop = [...document.querySelectorAll('body *')].filter((e) => /fixed|sticky/.test(getComputedStyle(e).position))
      .map((e) => [e, zichtbaar(e)]).filter(([, r]) => r && r.top <= 2 && r.width >= W * 0.9 && r.height < H * 0.3)
      .sort((a, b) => b[1].height - a[1].height)[0];
  }
  const bar = kop ? { el: kop[0], l: 0, t: 0, r: W, b: kop[1].bottom } : null;
  if (bar) uitvoer.push(vak('bar', { left: 0, top: 0, right: W, bottom: bar.b }));
  const inBar = (r) => bar && r.top >= -1 && r.bottom <= bar.b + 1;

  // logo
  if (bar) {
    const home = new Set([location.origin + '/', location.origin, location.href.split('#')[0]]);
    const kand = [...bar.el.querySelectorAll('img, svg, picture')].map((e) => [e, zichtbaar(e)]).filter(([, r]) => r);
    const isLogo = ([e]) => /logo/i.test([e.getAttribute('alt'), e.getAttribute('class'), e.id, e.getAttribute('src'), e.getAttribute('aria-label')].join(' '))
      || (e.closest('a') && home.has(e.closest('a').href));
    const logo = kand.find(isLogo) || kand[0];
    if (logo) uitvoer.push(vak('logo', logo[1]));
  }

  // menu
  if (bar) {
    const nav = [...bar.el.querySelectorAll('nav, [role="navigation"]')].map((e) => [e, zichtbaar(e)])
      .filter(([e, r]) => r && [...e.querySelectorAll('a')].filter((a) => zichtbaar(a)).length >= 3)[0];
    if (nav) uitvoer.push(vak('menu', nav[1]));
  }

  // knoppen
  const knoppen = [];
  for (const e of document.querySelectorAll('a, button, [role="button"], input[type="submit"]')) {
    const r = zichtbaar(e);
    if (!r || r.height < 24 || r.height > 140 || r.width < 24) continue;
    const cs = getComputedStyle(e);
    const rand = ['Top', 'Right', 'Bottom', 'Left'].some((z) => parseFloat(cs['border' + z + 'Width']) >= 1 && kleur(cs['border' + z + 'Color']));
    if (!kleur(cs.backgroundColor) && !rand && cs.backgroundImage === 'none') continue;
    if (knoppen.some((k) => k.el.contains(e))) continue;
    for (let i = knoppen.length - 1; i >= 0; i--) if (e.contains(knoppen[i].el)) knoppen.splice(i, 1);
    knoppen.push({ el: e, r });
  }
  knoppen.forEach((k) => uitvoer.push(vak('knop', k.r)));

  // titel
  const h1 = [...document.querySelectorAll('h1')].map((e) => zichtbaar(e)).find(Boolean);
  if (h1) uitvoer.push(vak('titel', h1));

  // tekst
  const onder = h1 ? h1.bottom - 2 : (bar ? bar.b : 0);
  const p = [...document.querySelectorAll('p')].find((e) => {
    if (e.textContent.trim().length < 40 || knoppen.some((k) => k.el.contains(e) || e.contains(k.el))) return false;
    const r = zichtbaar(e);
    return r && r.top >= onder && !inBar(r);
  });
  if (p) uitvoer.push(vak('tekst', p.getBoundingClientRect()));

  // foto's
  const fotos = [];
  for (const e of document.querySelectorAll('img, video, canvas, body *')) {
    const tag = e.tagName.toLowerCase();
    const beeld = tag === 'img' || tag === 'video' || tag === 'canvas' || /url\(/.test(getComputedStyle(e).backgroundImage);
    if (!beeld) continue;
    const r = zichtbaar(e);
    if (!r) continue;
    const l = Math.max(0, r.left), t = Math.max(0, r.top), rr = Math.min(W, r.right), b = Math.min(H, r.bottom);
    if ((rr - l) * (b - t) < W * H * 0.06) continue;
    if (fotos.some((f) => Math.abs(f.l - l) < 4 && Math.abs(f.t - t) < 4 && Math.abs(f.r - rr) < 4 && Math.abs(f.b - b) < 4)) continue;
    fotos.push({ l, t, r: rr, b });
  }
  fotos.forEach((f) => uitvoer.push({ k: 'foto', ...f }));
  return { W, H, uitvoer };
}

function procent({ W, H, uitvoer }) {
  const r2 = (v) => Math.round(v * 100) / 100;
  return uitvoer.map((v) => {
    const l = Math.max(0, v.l), t = Math.max(0, v.t), r = Math.min(W, v.r), b = Math.min(H, v.b);
    return { k: v.k, x: r2(l / W * 100), y: r2(t / H * 100), w: r2((r - l) / W * 100), h: r2((b - t) / H * 100) };
  }).filter((v) => v.w > 0 && v.h > 0)
    .sort((a, b) => VOLGORDE.indexOf(a.k) - VOLGORDE.indexOf(b.k) || a.y - b.y || a.x - b.x);
}

const browser = await chromium.launch();
const sites = {};
for (const doel of doelen) {
  const i = doel.indexOf('=');
  const naam = i > 0 ? doel.slice(0, i) : new URL(doel).hostname.replace(/^www\./, '').split('.')[0];
  const url = i > 0 ? doel.slice(i + 1) : doel;
  sites[naam] = { at: datum };
  for (const [soort, t] of Object.entries(TOESTELLEN)) {
    if (soort === 'desk' && !desk) continue;
    const ctx = await browser.newContext({ viewport: { width: t.width, height: t.height }, deviceScaleFactor: t.mobile ? 2 : 1, isMobile: t.mobile, hasTouch: t.mobile });
    const page = await ctx.newPage();
    try {
      await page.goto(url, { waitUntil: 'networkidle', timeout: 45000 });
    } catch (e) {
      try { await page.goto(url, { waitUntil: 'load', timeout: 45000 }); } catch (e2) { console.error(`${naam} (${soort}): niet bereikbaar: ${e2.message.split('\n')[0]}`); await ctx.close(); continue; }
    }
    await page.evaluate(() => document.fonts && document.fonts.ready);
    await page.waitForTimeout(2500);                       // animaties bij het laden uit laten lopen
    if (verberg) await page.addStyleTag({ content: `${verberg}{display:none!important}` });
    await page.evaluate(() => window.scrollTo(0, 0));
    await page.waitForTimeout(200);
    sites[naam][soort] = procent(await page.evaluate(vakken));
    if (fotoMap) {
      fs.mkdirSync(fotoMap, { recursive: true });
      await page.screenshot({ path: path.join(fotoMap, `${naam}-${soort}-${t.width}.png`) });
    }
    await ctx.close();
  }
}
await browser.close();

const json = JSON.stringify({
  _uitleg: `Vakken van het eerste scherm (bar, logo, menu, knop, titel, tekst, foto) in procent van ${desk ? '1440x900 (computer) en ' : ''}390x844 (gsm). Gemeten met scripts/paginas/websites/meet_knop.mjs (headless Chromium) op ${datum}.`,
  sites,
}, null, 1) + '\n';
if (uit) { fs.writeFileSync(uit, json); console.error(`geschreven: ${uit}`); } else process.stdout.write(json);
