#!/usr/bin/env node
// Doorloopt /Gratis Demo in headless Chromium op 1440, 375 en 320 px, met muis én alleen toetsenbord, en maakt
// schermafbeeldingen in controle/gratis-demo/ (niet in git). Stuurt NOOIT iets naar ons platform: /api/demo wordt
// in de browser onderschept (standaard) of gaat naar de lokale devserver, die het platform nabootst.
//   node scripts/website-scan/devserver.mjs 8795      (in een ander venster)
//   node scripts/gratis-demo/controle.mjs [http://localhost:8795] [nl|en|fr]
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');   // de globaal geïnstalleerde playwright
import { mkdir } from 'node:fs/promises';

const BASE = process.argv[2] || 'http://localhost:8795';
const LANG = process.argv[3] || 'nl';
const URL_ = BASE + (LANG === 'nl' ? '' : '/' + LANG) + '/Gratis%20Demo';
const OUT = 'controle/gratis-demo';
await mkdir(OUT, { recursive: true });
const browser = await chromium.launch();
const fouten = [];
const verstuurd = [];

async function pagina(width, height, opts = {}) {
  const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 1, reducedMotion: opts.reduce ? 'reduce' : 'no-preference', hasTouch: !!opts.touch });
  await ctx.addInitScript(() => { try { sessionStorage.setItem('em_loaded', '1'); localStorage.setItem('em_cookie', 'weigeren'); } catch (e) {} });
  const p = await ctx.newPage();
  p.on('pageerror', (e) => fouten.push(width + ': ' + e.message));
  p.on('console', (m) => { if (m.type() === 'error' && !/leadconnector|msgsndr|Failed to load resource/.test(m.text())) fouten.push(width + ': ' + m.text()); });
  await p.route('**/api/demo', async (route) => {
    verstuurd.push(JSON.parse(route.request().postData()));
    await new Promise((r) => setTimeout(r, 300));
    await route.fulfill({ status: opts.fout ? 502 : 200, contentType: 'application/json', body: JSON.stringify(opts.fout ? { ok: false, fout: 'platform' } : { ok: true }) });
  });
  await p.goto(URL_, { waitUntil: 'networkidle' });
  return { ctx, p };
}
const shot = (p, naam, full = false) => p.screenshot({ path: `${OUT}/${LANG}-${naam}.png`, fullPage: full });
const wacht = (ms) => new Promise((r) => setTimeout(r, ms));

// 1. met de muis, op elk formaat
for (const [w, h] of [[1440, 900], [375, 812], [320, 640]]) {
  const { ctx, p } = await pagina(w, h, { touch: w < 800 });
  await shot(p, `${w}-1-start`);
  const breedte = await p.evaluate(() => document.documentElement.scrollWidth);
  if (breedte > w) fouten.push(`${w}: horizontaal scrollen (${breedte}px)`);
  const knop = await p.locator('.gd-next').boundingBox();
  if (knop.y + knop.height > h) fouten.push(`${w}: knop Volgende valt onder het eerste scherm (${Math.round(knop.y + knop.height)}px)`);
  await p.locator('.gd-choice').nth(0).click(); await p.locator('.gd-choice').nth(3).click();
  await shot(p, `${w}-1b-gekozen`);
  await p.locator('.gd-next').click(); await wacht(700);
  await p.locator('.gd-step:not([hidden]) .gd-choice').nth(1).click(); await wacht(1100);   // één keuze: gaat vanzelf verder
  await shot(p, `${w}-3-branche`);
  await p.locator('#gd-branche-in').fill('Kapsalon'); await p.keyboard.press('Enter'); await wacht(700);
  await p.locator('#gd-bedrijf-in').fill('Salon Test'); await p.keyboard.press('Enter'); await wacht(700);
  await p.locator('#gd-voornaam-in').fill('Jan'); await p.keyboard.press('Enter'); await wacht(700);
  await p.keyboard.press('Enter'); await wacht(300);              // leeg e-mailadres: foutmelding
  await shot(p, `${w}-6-email-fout`);
  await p.locator('#gd-email-in').fill('jan@voorbeeld.be'); await p.keyboard.press('Enter'); await wacht(700);
  await p.locator('#gd-telefoon-in').fill('0470 12 34 56');
  await shot(p, `${w}-7-telefoon`);
  await p.keyboard.press('Enter'); await wacht(700);
  await p.locator('.gd-next').click(); await wacht(300);         // zonder vinkje: foutmelding
  await shot(p, `${w}-8-toestemming-fout`);
  await p.locator('.gd-consent').click({ position: { x: 20, y: 20 } });
  await p.locator('.gd-next').click(); await wacht(1300);
  await shot(p, `${w}-9-bedankt`);
  if (!(await p.locator('.gd-done').isVisible())) fouten.push(`${w}: bedankscherm niet zichtbaar`);
  await ctx.close();
}

// 2. alleen toetsenbord, met minder beweging (1440)
{
  const { ctx, p } = await pagina(1440, 900, { reduce: true });
  const actief = () => p.evaluate(() => document.activeElement && (document.activeElement.name || document.activeElement.className));
  await p.locator('.gd-step:not([hidden]) input').first().focus();
  await p.keyboard.press('b'); await p.keyboard.press('c'); await p.keyboard.press('Enter'); await wacht(150);
  await p.keyboard.press('a'); await p.keyboard.press('Enter'); await wacht(150);  // letter kiest, Enter gaat verder
  if ((await actief()) !== 'branche') fouten.push('toetsenbord: focus niet op branche maar op ' + (await actief()));
  await p.keyboard.press('Enter'); await wacht(150); // overslaan
  await p.keyboard.press('Enter'); await wacht(150);
  await p.keyboard.type('Els'); await p.keyboard.press('Enter'); await wacht(150);
  await p.keyboard.type('els@voorbeeld.be'); await p.keyboard.press('Enter'); await wacht(150);
  await p.keyboard.type('+31 6 12345678'); await p.keyboard.press('Enter'); await wacht(150);
  await p.keyboard.press('Space'); await p.keyboard.press('Enter'); await wacht(800);
  await shot(p, '1440-toetsenbord-bedankt');
  if (!(await p.locator('.gd-done').isVisible())) fouten.push('toetsenbord: bedankscherm niet zichtbaar');
  // terugknop via toetsenbord werkt (nieuwe pagina)
  await ctx.close();
}

// 3. terugknop en fout van het platform (375)
{
  const { ctx, p } = await pagina(375, 812, { fout: true });
  await p.locator('.gd-next').click(); await wacht(700);
  await p.locator('.gd-back').click(); await wacht(700);
  if ((await p.locator('.gd-step:not([hidden])').getAttribute('data-id')) !== 'wat') fouten.push('terugknop werkt niet');
  for (let i = 0; i < 5; i++) { await p.locator('.gd-next').click(); await wacht(650); }
  await p.locator('#gd-email-in').fill('a@b.be'); await p.locator('.gd-next').click(); await wacht(650);
  await p.locator('#gd-telefoon-in').fill('470123456'); await p.locator('.gd-next').click(); await wacht(650);
  await p.locator('.gd-consent').click({ position: { x: 20, y: 20 } }); await p.locator('.gd-next').click(); await wacht(900);
  await shot(p, '375-platform-fout');
  if (!(await p.locator('.gd-send-err').isVisible())) fouten.push('foutmelding van het platform niet zichtbaar');
  await p.locator('.gd-fb summary').click(); await wacht(400);
  if (!(await p.locator('.gd-survey iframe').count())) fouten.push('terugval-vragenlijst laadt niet');
  await ctx.close();
}

// 4. kleine schermen: Terug en Volgende/Verstuur bij elke vraag in beeld zonder scrollen, en niet onder de chatknop
for (const [w, h] of [[375, 667], [360, 640], [320, 568], [380, 541]]) {
  const { ctx, p } = await pagina(w, h, { touch: true });
  const meet = async (label) => {
    const r = await p.evaluate(() => {
      const box = (el) => { if (!el || el.hidden || !el.offsetParent) return null; const b = el.getBoundingClientRect(); return { x: b.left, y: b.top, r: b.right, b: b.bottom }; };
      return { next: box(document.querySelector('.gd-next')), back: box(document.querySelector('.gd-back')), chat: box(document.querySelector('.em-chat')), vh: innerHeight, vw: innerWidth, sw: document.documentElement.scrollWidth };
    });
    const raak = (a, c) => a && c && a.x < c.r && a.r > c.x && a.y < c.b && a.b > c.y;
    for (const k of ['next', 'back']) {
      const b = r[k];
      if (!b) { if (k === 'next') fouten.push(`${w}x${h} ${label}: geen knop ${k}`); continue; }
      if (b.y < 0 || b.b > r.vh + 0.5) fouten.push(`${w}x${h} ${label}: ${k} niet volledig in beeld (${Math.round(b.y)}-${Math.round(b.b)} van ${r.vh})`);
      if (raak(b, r.chat)) fouten.push(`${w}x${h} ${label}: chatknop bedekt ${k}`);
    }
    if (r.sw > r.vw) fouten.push(`${w}x${h} ${label}: horizontaal scrollen`);
  };
  const volgende = async () => { await p.locator('.gd-next').click(); await wacht(700); };
  await meet('1 wat'); await p.locator('.gd-choice').nth(2).click(); await volgende();
  await meet('2 start'); await p.locator('.gd-step:not([hidden]) .gd-choice').nth(3).click(); await wacht(1100);
  await meet('3 branche'); await p.locator('#gd-branche-in').fill('Kapsalon'); await volgende();
  await meet('4 bedrijf'); await volgende();
  await meet('5 voornaam'); await p.locator('#gd-voornaam-in').fill('Jan'); await volgende();
  await meet('6 email'); await p.locator('.gd-next').click(); await wacht(300); await meet('6 email fout');
  await p.locator('#gd-email-in').fill('jan@voorbeeld.be'); await volgende();
  await meet('7 telefoon'); await p.locator('#gd-telefoon-in').fill('0470123456'); await volgende();
  await meet('8 toestemming'); await shot(p, `${w}x${h}-8-toestemming`);
  await p.locator('.gd-next').click(); await wacht(300); await meet('8 toestemming fout'); await shot(p, `${w}x${h}-8-toestemming-fout`);
  await p.locator('.gd-consent').click({ position: { x: 20, y: 20 } }); await p.locator('.gd-next').click(); await wacht(1300);
  if (!(await p.locator('.gd-done').isVisible())) fouten.push(`${w}x${h}: bedankscherm niet zichtbaar`);
  await ctx.close();
}

// 5. volledige pagina
{ const { ctx, p } = await pagina(1440, 900); await shot(p, '1440-volle-pagina', true); await ctx.close(); }
{ const { ctx, p } = await pagina(375, 812); await shot(p, '375-volle-pagina', true); await ctx.close(); }

await browser.close();
console.log('verstuurd (onderschept, niet naar het platform):', verstuurd.length);
console.log(JSON.stringify(verstuurd[0]));
console.log(JSON.stringify(verstuurd[3]));
console.log(fouten.length ? 'FOUTEN:\n- ' + fouten.join('\n- ') : 'geen fouten');
