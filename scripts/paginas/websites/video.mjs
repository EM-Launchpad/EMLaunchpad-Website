// Korte video's van de ontwerpen (mp4, H.264, hoogstens 15 s), voor de review in de PR.
//
//   node scripts/paginas/websites/video.mjs                    de live pagina (Websites.html), NL, 1440 en 390 px: eerste scherm en scroll
//   node scripts/paginas/websites/video.mjs live --taal en
//   node scripts/paginas/websites/video.mjs g                  de voorvertoning websites-g.html (na bouw.py g)
//
// Per ontwerp en breedte twee video's in controle/websites-2026-12/:
//   <x>-<taal>-<breedte>-hero.mp4     het eerste scherm, met de acties uit ontwerpen/<x>/video.json (of een
//                                     standaardpad van de muis over de hero), zonder te scrollen;
//   <x>-<taal>-<breedte>-scroll.mp4   een rustige scroll van boven naar onder.
// ontwerpen/<x>/video.json (optioneel): {"1440": [acties], "390": [acties]} met acties als
//   {"wacht": ms} | {"muis": [x%, y%], "duur": ms} | {"tik": "css-selector"} | {"sleep": [x1%, y1%, x2%, y2%], "duur": ms}
//   | {"scroll": px, "duur": ms}  (percentages van het venster).
// Opname met Playwright (recordVideo, webm) en omzetting met ffmpeg (libx264, yuv420p, faststart).
// Externe verzoeken worden geblokkeerd. Er wordt nooit geboekt: tik niet op knoppen met data-book.
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
import os from 'os';
import { execFileSync } from 'child_process';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..', '..', '..');
const UIT = path.join(ROOT, 'controle', 'websites-2026-12');
const args = process.argv.slice(2);
const ti = args.indexOf('--taal');
const TAAL = ti >= 0 ? args[ti + 1] : 'nl';
const LIJST = args.filter((a, i) => !a.startsWith('--') && !(ti >= 0 && i === ti + 1));
const ONTW = LIJST.length ? LIJST : ['live'];
const VENSTER = { 1440: { width: 1440, height: 900 }, 390: { width: 390, height: 844 } };

const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json',
  '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2',
  '.mp4': 'video/mp4', '.webm': 'video/webm', '.ico': 'image/x-icon', '.webmanifest': 'application/manifest+json' };
const server = http.createServer((req, res) => {
  let f = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!f.startsWith(ROOT)) { res.writeHead(403); res.end(); return; }
  if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
  if (!fs.existsSync(f) && fs.existsSync(f + '.html')) f += '.html';
  if (!fs.existsSync(f)) { res.writeHead(404); res.end('404'); return; }
  let body = fs.readFileSync(f);
  const t = TYPES[path.extname(f).toLowerCase()] || 'application/octet-stream';
  const h = { 'content-type': t, 'cache-control': 'no-store' };
  if (/text|javascript|json|svg/.test(t)) { body = zlib.gzipSync(body); h['content-encoding'] = 'gzip'; }
  res.writeHead(200, h); res.end(body);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch();
fs.mkdirSync(UIT, { recursive: true });

function standaard(w) {
  // muis in een rustige lus over de hero, of op de gsm een veeg over het midden
  if (w === 390) return [{ wacht: 1800 }, { sleep: [80, 45, 20, 45], duur: 900 }, { wacht: 1600 }, { sleep: [20, 50, 80, 50], duur: 900 }, { wacht: 1600 }, { sleep: [50, 60, 50, 35], duur: 900 }, { wacht: 2500 }];
  return [{ wacht: 1500 }, { muis: [70, 40], duur: 1600 }, { muis: [30, 65], duur: 1800 }, { muis: [55, 25], duur: 1600 }, { muis: [80, 70], duur: 1800 }, { muis: [50, 50], duur: 1600 }, { wacht: 2000 }];
}

async function doe(page, acties, vp) {
  let mx = vp.width / 2, my = vp.height / 2;
  for (const a of acties) {
    if (a.wacht) await page.waitForTimeout(a.wacht);
    if (a.muis) {
      const [x, y] = [a.muis[0] * vp.width / 100, a.muis[1] * vp.height / 100];
      const n = Math.max(10, Math.round((a.duur || 1000) / 16));
      for (let i = 1; i <= n; i++) { const t = i / n, e = t < .5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2; await page.mouse.move(mx + (x - mx) * e, my + (y - my) * e); await page.waitForTimeout(16); }
      mx = x; my = y;
    }
    if (a.tik) {
      const el = await page.$(a.tik);
      if (el && !(await el.getAttribute('data-book'))) await el.click();
    }
    if (a.sleep) {
      const [x1, y1, x2, y2] = a.sleep.map((v, i) => v * (i % 2 ? vp.height : vp.width) / 100);
      await page.mouse.move(x1, y1); await page.mouse.down();
      const n = Math.max(10, Math.round((a.duur || 800) / 16));
      for (let i = 1; i <= n; i++) { await page.mouse.move(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n); await page.waitForTimeout(16); }
      await page.mouse.up(); mx = x2; my = y2;
    }
    if (a.scroll) {
      const n = Math.max(10, Math.round((a.duur || 1000) / 16));
      for (let i = 0; i < n; i++) { await page.mouse.wheel(0, a.scroll / n); await page.waitForTimeout(16); }
    }
  }
}

async function neem(x, w, soort) {
  const vp = VENSTER[w];
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'vid-'));
  const ctx = await browser.newContext({ viewport: vp, recordVideo: { dir: tmp, size: vp }, deviceScaleFactor: 1 });
  await ctx.route((u) => !u.href.startsWith(BASE), (r) => r.abort());
  await ctx.addInitScript(() => { try { localStorage.setItem('em_cookie', 'nodig'); } catch (e) {} });
  const page = await ctx.newPage();
  const start = Date.now();
  await page.goto(`${BASE}/${TAAL === 'nl' ? '' : TAAL + '/'}${x === 'live' ? 'Websites' : 'websites-' + x}`, { waitUntil: 'load' });
  const geladen = (Date.now() - start) / 1000;
  if (soort === 'hero') {
    const f = path.join(HERE, 'ontwerpen', x === 'live' ? 'g' : x, 'video.json');
    const eigen = fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8'))[String(w)] : null;
    await doe(page, eigen || standaard(w), vp);
  } else {
    await page.waitForTimeout(1200);
    const H = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight);
    // op tijd gebaseerd: in ongeveer 12 s van boven naar onder, ook als een frame trager is
    const DUUR = 12000, t0 = Date.now();
    for (;;) { const t = Math.min(1, (Date.now() - t0) / DUUR); await page.evaluate((y) => window.scrollTo(0, y), Math.round(H * t)); if (t >= 1) break; await page.waitForTimeout(16); }
    await page.waitForTimeout(800);
  }
  const video = page.video();
  await ctx.close();
  const webm = await video.path();
  const mp4 = path.join(UIT, `${x}-${TAAL}-${w}-${soort}.mp4`);
  // het witte begin (voor de eerste render) wegknippen, hoogstens 15 s houden
  const ss = Math.max(0, geladen - 0.2).toFixed(2);
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-ss', ss, '-i', webm, '-t', '15', '-c:v', 'libx264', '-preset', 'slow', '-crf', '26',
    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', mp4]);
  fs.rmSync(tmp, { recursive: true, force: true });
  const kb = (fs.statSync(mp4).size / 1024).toFixed(0);
  console.log(path.relative(ROOT, mp4), kb + ' kB');
}

for (const x of ONTW) for (const w of [1440, 390]) for (const s of ['hero', 'scroll']) await neem(x, w, s);
await browser.close();
server.close();
