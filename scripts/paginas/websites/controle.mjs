// Controle van de ontwerpen van de Websites-pagina in headless Chromium (Playwright).
//
//   node scripts/paginas/websites/controle.mjs                  alle ontwerpen a b c d, NL EN FR
//   node scripts/paginas/websites/controle.mjs a --talen nl     alleen ontwerp a in het NL
//   node scripts/paginas/websites/controle.mjs a --geen-foto    zonder schermafbeeldingen
//   node scripts/paginas/websites/controle.mjs live             de huidige live pagina's (Websites.html, en/, fr/) ter vergelijking
//
// Per ontwerp en taal:
//   - 1920, 1440, 768, 390 en 320 px: horizontale scroll, consolefouten en paginafouten;
//   - zonder JavaScript (390 en 1440): geen horizontale scroll, H1 zichtbaar, FAQ aanwezig, geen tekst die onzichtbaar blijft;
//   - prefers-reduced-motion: geen lopende oneindige animatie, geen spelende video;
//   - gsm 390x844 met vertraagd netwerk (150 ms RTT, 1,6 Mbit/s, zoals "slow 4G" van Lighthouse) en 4x tragere CPU:
//     LCP, CLS, aantal verzoeken en overgedragen bytes tot `load` (eigen JS, alle JS, eigen CSS, totaal), zonder de chat.
// Schermafbeeldingen naar controle/websites-2026-12/ (staat in .assetsignore, gaat niet online):
//   NL op 1440 en 390 px, EN en FR op 1440 px, telkens het eerste scherm en de volledige pagina.
// De pagina's worden geserveerd door een kleine server met gzip (zoals Cloudflare comprimeert) en nette URL's.
// Externe verzoeken worden geblokkeerd (de chat van ons platform, de boekingspopup). Er wordt nooit geboekt.
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = require('/opt/node-tools/node_modules/playwright')); }

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..', '..', '..');
const UIT = path.join(ROOT, 'controle', 'websites-2026-12');
const args = process.argv.slice(2);
const opt = (k) => args.includes(k);
const talenIdx = args.indexOf('--talen');
const TALEN = talenIdx >= 0 ? args.slice(talenIdx + 1).filter((a) => !a.startsWith('--')) : ['nl', 'en', 'fr'];
const ONTWERPEN = args.filter((a, i) => !a.startsWith('--') && (talenIdx < 0 || i < talenIdx));
const LIJST = ONTWERPEN.length ? ONTWERPEN : ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'];
const FOTO = !opt('--geen-foto');
const BREEDTES = [1920, 1440, 768, 390, 320];
const HOOGTE = { 1920: 1080, 1440: 900, 768: 1024, 390: 844, 320: 640 };

// ---------------------------------------------------------------------------------------------
// server met gzip en nette URL's
// ---------------------------------------------------------------------------------------------
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json',
  '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2',
  '.mp4': 'video/mp4', '.webm': 'video/webm', '.ico': 'image/x-icon', '.webmanifest': 'application/manifest+json', '.txt': 'text/plain' };
function vind(p) {
  let f = path.join(ROOT, decodeURIComponent(p.split('?')[0]));
  if (!f.startsWith(ROOT)) return null;
  if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
  if (!fs.existsSync(f) && fs.existsSync(f + '.html')) f += '.html';
  return fs.existsSync(f) ? f : null;
}
const server = http.createServer((req, res) => {
  const f = vind(req.url);
  if (!f) { res.writeHead(404); res.end('404'); return; }
  const ext = path.extname(f).toLowerCase();
  let body = fs.readFileSync(f);
  const h = { 'content-type': TYPES[ext] || 'application/octet-stream', 'cache-control': 'no-store' };
  if (/text|javascript|json|svg|manifest/.test(h['content-type']) && /gzip/.test(req.headers['accept-encoding'] || '')) {
    body = zlib.gzipSync(body, { level: 9 }); h['content-encoding'] = 'gzip';
  }
  h['content-length'] = body.length;
  res.writeHead(200, h); res.end(body);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${server.address().port}`;

function url(x, lang) {
  const file = x === 'live' ? 'Websites' : `websites-${x}`;
  return `${BASE}/${lang === 'nl' ? '' : lang + '/'}${file}`;
}

async function blokkeer(ctx) {
  await ctx.route((u) => !u.href.startsWith(BASE), (r) => r.abort());
  await ctx.addInitScript(() => { try { localStorage.setItem('em_cookie', 'nodig'); } catch (e) {} });
}

const browser = await chromium.launch();
const resultaten = [];
fs.mkdirSync(UIT, { recursive: true });

async function bekijk(x, lang) {
  const r = { ontwerp: x, taal: lang, hscroll: {}, fouten: [], nojs: {}, reduced: {}, perf: {} };
  // 1. breedtes
  for (const w of BREEDTES) {
    const ctx = await browser.newContext({ viewport: { width: w, height: HOOGTE[w] } });
    await blokkeer(ctx);
    const page = await ctx.newPage();
    page.on('console', (m) => { if (m.type() === 'error' && !/ERR_FAILED|net::|Failed to load resource/.test(m.text())) r.fouten.push(`${w}px console: ${m.text()}`); });
    page.on('pageerror', (e) => r.fouten.push(`${w}px pagina: ${e.message}`));
    await page.goto(url(x, lang), { waitUntil: 'load' });
    await page.waitForTimeout(1200);
    // door de pagina scrollen zodat alles wat bij scrollen start ook gecontroleerd wordt
    await page.evaluate(async () => { const H = document.documentElement.scrollHeight; for (let y = 0; y < H; y += 600) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } window.scrollTo(0, 0); });
    await page.waitForTimeout(500);
    r.hscroll[w] = await page.evaluate(() => {
      const d = document.documentElement; const over = d.scrollWidth - d.clientWidth;
      const breed = [...document.querySelectorAll('main *')].filter((e) => { const b = e.getBoundingClientRect(); return b.width > 0 && b.right > d.clientWidth + 1; }).slice(0, 3).map((e) => e.tagName.toLowerCase() + '.' + [...e.classList].join('.'));
      return { over, breed };
    });
    // ronde 3: geen klantensites, klantnamen, logo's of beelden van klanten in het eerste scherm
    r.klantBoven = r.klantBoven || {};
    r.klantBoven[w] = await page.evaluate(() => {
      const re = /amakhosi|clinic\s?3d|bambine|madelyn|kleinhof|mett-?u|dr\.? (sasha )?kenis/i;
      const vh = innerHeight, uit = [];
      for (const e of document.querySelectorAll('main *')) {
        const b = e.getBoundingClientRect();
        if (b.bottom <= 0 || b.top >= vh || b.width === 0 || b.height === 0) continue;
        const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || +cs.opacity < 0.05) continue;
        const eigen = [...e.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join(' ');
        const src = e.currentSrc || e.getAttribute('src') || '';
        const bg = cs.backgroundImage || '';
        if (re.test(eigen) || re.test(e.getAttribute('alt') || '') || /assets\/(werk|logos-klanten|video\/interview)/.test(src + bg)) uit.push(e.tagName.toLowerCase() + ': ' + (eigen.trim() || e.getAttribute('alt') || src || bg).slice(0, 60));
      }
      return uit.slice(0, 5);
    });
    const foto = FOTO && ((lang === 'nl' && (w === 1440 || w === 390)) || (lang !== 'nl' && w === 1440));
    if (foto) {
      const naam = `${x}-${lang}-${w}`;
      // alleen voor de schermafbeelding: lazy beelden onder de vouw laten laden, anders blijven ze leeg op de volledige pagina
      await page.evaluate(async () => { const im = [...document.images]; im.forEach((i) => { i.loading = 'eager'; }); await Promise.all(im.map((i) => (i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; setTimeout(r, 4000); })))); });
      await page.screenshot({ path: path.join(UIT, `${naam}-top.png`) });
      await page.screenshot({ path: path.join(UIT, `${naam}-vol.png`), fullPage: true });
    }
    await ctx.close();
  }
  // 2. zonder JavaScript
  for (const w of [390, 1440]) {
    const ctx = await browser.newContext({ viewport: { width: w, height: HOOGTE[w] }, javaScriptEnabled: false });
    await blokkeer(ctx);
    const page = await ctx.newPage();
    await page.goto(url(x, lang), { waitUntil: 'load' });
    r.nojs[w] = await page.evaluate(() => {
      const d = document.documentElement;
      const h1 = document.querySelector('h1'); const hb = h1 && h1.getBoundingClientRect();
      const onzichtbaar = [...document.querySelectorAll('main p, main h1, main h2, main h3, main li, main summary, main a')].filter((e) => {
        if (e.closest('[aria-hidden="true"]') || e.closest('details:not([open])') && !e.closest('summary')) return false;
        const cs = getComputedStyle(e); return (+cs.opacity < 0.05 || cs.visibility === 'hidden') && e.textContent.trim();
      }).slice(0, 5).map((e) => e.tagName.toLowerCase() + ': ' + e.textContent.trim().slice(0, 40));
      return { over: d.scrollWidth - d.clientWidth, h1: !!(hb && hb.height > 0 && getComputedStyle(h1).opacity > 0.5), faq: document.querySelectorAll('details[data-faq]').length, onzichtbaar };
    });
    if (FOTO && lang === 'nl' && w === 390) await page.screenshot({ path: path.join(UIT, `${x}-nl-390-zonder-js.png`), fullPage: true });
    await ctx.close();
  }
  // 3. minder beweging
  {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, reducedMotion: 'reduce' });
    await blokkeer(ctx);
    const page = await ctx.newPage();
    page.on('pageerror', (e) => r.fouten.push(`reduced: ${e.message}`));
    await page.goto(url(x, lang), { waitUntil: 'load' });
    await page.evaluate(async () => { const H = document.documentElement.scrollHeight; for (let y = 0; y < H; y += 500) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 50)); } window.scrollTo(0, 0); });
    await page.waitForTimeout(800);
    r.reduced = await page.evaluate(() => {
      const loop = document.getAnimations().filter((a) => a.playState === 'running' && a.effect && a.effect.getTiming().iterations === Infinity)
        .map((a) => (a.effect.target && (a.effect.target.className || a.effect.target.tagName)) + '').slice(0, 5);
      const video = [...document.querySelectorAll('video')].filter((v) => !v.paused).length;
      return { loop, video };
    });
    await ctx.close();
  }
  // 4. prestaties op de gsm
  {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
    await blokkeer(ctx);
    const page = await ctx.newPage();
    const cdp = await ctx.newCDPSession(page);
    await cdp.send('Network.enable');
    await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
    await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 1.6 * 1024 * 1024 / 8, uploadThroughput: 750 * 1024 / 8 });
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
    const req = new Map(); let geladen = false;
    cdp.on('Network.requestWillBeSent', (e) => { if (!geladen) req.set(e.requestId, { url: e.request.url, bytes: 0, type: e.type }); });
    cdp.on('Network.loadingFinished', (e) => { const q = req.get(e.requestId); if (q) q.bytes = e.encodedDataLength; });
    cdp.on('Network.loadingFailed', (e) => { const q = req.get(e.requestId); if (q) q.failed = true; });
    await page.addInitScript(() => {
      window.__lcp = 0; window.__lcpEl = ''; window.__cls = 0;
      new PerformanceObserver((l) => { for (const e of l.getEntries()) { window.__lcp = e.startTime; window.__lcpEl = e.element ? (e.element.tagName.toLowerCase() + '.' + [...e.element.classList].join('.')) : (e.url || ''); } }).observe({ type: 'largest-contentful-paint', buffered: true });
      new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; }).observe({ type: 'layout-shift', buffered: true });
    });
    await page.goto(url(x, lang), { waitUntil: 'load', timeout: 120000 });
    geladen = true;
    await page.waitForTimeout(500);
    await new Promise((r) => setTimeout(r, 300));
    const lijst = [...req.values()].filter((q) => q.url.startsWith(BASE) && !q.failed);
    const som = (f) => lijst.filter(f).reduce((s, q) => s + q.bytes, 0);
    const eigen = x === 'live' ? 'website' : `websites-${x}`;
    const m = await page.evaluate(() => ({ lcp: window.__lcp, lcpEl: window.__lcpEl, cls: window.__cls }));
    // CLS ook na wat scrollen
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
    await page.evaluate(async () => { for (let y = 0; y < 3000; y += 400) { window.scrollTo(0, y); await new Promise((r) => setTimeout(r, 80)); } });
    await page.waitForTimeout(400);
    const cls2 = await page.evaluate(() => window.__cls);
    r.perf = {
      lcp: Math.round(m.lcp), lcpEl: m.lcpEl, cls: +m.cls.toFixed(4), clsNaScroll: +cls2.toFixed(4),
      verzoeken: lijst.length,
      extern: [...req.values()].filter((q) => !q.url.startsWith(BASE)).length,
      totaal: som(() => true),
      eigenJS: som((q) => q.url.includes(`/${eigen}.js`)),
      alleJS: som((q) => /\.js(\?|$)/.test(q.url)),
      eigenCSS: som((q) => q.url.includes(`/${eigen}.css`)),
      alleCSS: som((q) => /\.css(\?|$)/.test(q.url)),
      fonts: som((q) => /\.woff2(\?|$)/.test(q.url)),
      beelden: som((q) => /\.(webp|png|jpg|svg)(\?|$)/.test(q.url)),
    };
    await ctx.close();
  }
  return r;
}

for (const x of LIJST) {
  for (const lang of TALEN) {
    process.stdout.write(`ontwerp ${x} ${lang} ... `);
    const r = await bekijk(x, lang);
    resultaten.push(r);
    const hs = Object.entries(r.hscroll).filter(([, v]) => v.over > 0).map(([w, v]) => `${w}px +${v.over} ${v.breed.join(',')}`);
    const nj = Object.entries(r.nojs).filter(([, v]) => v.over > 0 || !v.h1 || v.onzichtbaar.length).map(([w, v]) => `${w}px over=${v.over} h1=${v.h1} onzichtbaar=${v.onzichtbaar.join(' | ')}`);
    const p = r.perf;
    const kb = Object.entries(r.klantBoven || {}).filter(([, v]) => v.length).map(([w, v]) => `${w}px ${v.join(' | ')}`);
    if (kb.length) console.log('   klant in eerste scherm:', kb.join('; '));
    console.log(`hscroll ${hs.length ? hs.join('; ') : 'geen'} | fouten ${r.fouten.length} | zonder JS ${nj.length ? nj.join('; ') : 'ok'} (faq ${r.nojs[390].faq}) | reduced loop ${r.reduced.loop.length} video ${r.reduced.video} | LCP ${p.lcp} ms (${p.lcpEl}) CLS ${p.cls}/${p.clsNaScroll} | ${p.verzoeken} verz., ${(p.totaal / 1024).toFixed(1)} kB, eigen JS ${(p.eigenJS / 1024).toFixed(1)} kB, alle JS ${(p.alleJS / 1024).toFixed(1)} kB, eigen CSS ${(p.eigenCSS / 1024).toFixed(1)} kB`);
    for (const f of r.fouten.slice(0, 5)) console.log('   fout:', f);
    if (r.reduced.loop.length) console.log('   loopt nog:', r.reduced.loop.join(', '));
  }
}
const bestand = path.join(UIT, `resultaten-${LIJST.join('')}.json`);
fs.writeFileSync(bestand, JSON.stringify(resultaten, null, 1));
console.log('resultaten:', path.relative(ROOT, bestand));
await browser.close();
server.close();
