#!/usr/bin/env node
// Test van /api/demo (worker/demo.js) zonder netwerk: ons platform wordt nagebootst, er gaat niets echt weg.
//   node scripts/gratis-demo/test.mjs
import assert from 'node:assert/strict';
import { handleDemo, telefoon, controleer, notitie, TAG } from '../../worker/demo.js';

const ENV = { GHL_TOKEN: 'nep', GHL_LOCATION_ID: 'loc123' };
const GOED = { wat: ['chatbot', 'stack'], start: '1m', branche: 'Kapsalon', bedrijf: 'Salon Test', voornaam: 'Jan', email: 'Jan@Voorbeeld.be', telefoon: '0470 12 34 56', toestemming: true, taal: 'nl', hp_x7q: '', ms: 30000 };
let n = 0, ip = 0;
const req = (body, { method = 'POST', ct = 'application/json', origin = 'https://emlaunchpad.com' } = {}) => new Request('https://emlaunchpad.com/api/demo', {
  method, headers: { 'content-type': ct, origin, 'cf-connecting-ip': '10.0.0.' + (++ip) }, body: method === 'POST' ? (typeof body === 'string' ? body : JSON.stringify(body)) : undefined,
});
function nep(antwoorden = {}) {
  const log = [];
  const f = async (url, init) => {
    const pad = new URL(url).pathname;
    log.push({ pad, init, body: JSON.parse(init.body) });
    const st = antwoorden[pad] ?? 201;
    if (st !== 201) return new Response('{"message":"x"}', { status: st });
    return new Response(JSON.stringify(pad === '/contacts/upsert' ? { new: true, contact: { id: 'c1' } } : {}), { status: 201 });
  };
  f.log = log;
  return f;
}
async function t(naam, fn) { await fn(); n++; console.log('ok', naam); }

await t('telefoonnummers', () => {
  assert.equal(telefoon('0470 12 34 56'), '+32470123456');
  assert.equal(telefoon('470123456'), '+32470123456');
  assert.equal(telefoon('+32 470 12 34 56'), '+32470123456');
  assert.equal(telefoon('0032470123456'), '+32470123456');
  assert.equal(telefoon('32470123456'), '+32470123456');
  assert.equal(telefoon('011 12 34 56'), '+3211123456');
  assert.equal(telefoon('+31 6 12345678'), '+31612345678');
  assert.equal(telefoon('12345'), null);
  assert.equal(telefoon(''), null);
  assert.equal(telefoon('abc'), null);
});

await t('goede aanvraag: upsert, notitie, tag (in die volgorde)', async () => {
  const f = nep();
  const r = await handleDemo(req(GOED), ENV, f);
  assert.equal(r.status, 200);
  assert.deepEqual(await r.json(), { ok: true });
  assert.deepEqual(f.log.map((x) => x.pad), ['/contacts/upsert', '/contacts/c1/notes', '/contacts/c1/tags']);
  const up = f.log[0];
  assert.equal(up.init.headers.authorization, 'Bearer nep');
  assert.equal(up.init.headers.version, '2021-07-28');
  assert.deepEqual(up.body, { locationId: 'loc123', email: 'jan@voorbeeld.be', phone: '+32470123456', source: 'Website gratis demo', firstName: 'Jan', companyName: 'Salon Test' });
  assert.ok(!('tags' in up.body), 'upsert mag geen tags sturen (vervangt anders alle tags)');
  assert.deepEqual(f.log[2].body, { tags: [TAG] });
  const note = f.log[1].body.body;
  assert.match(note, /Wat wil je zien in de demo: AI Chatbot, Volledige stack/);
  assert.match(note, /Wanneer wil je starten: Binnen 1 maand/);
  assert.match(note, /Branche: Kapsalon/);
  assert.match(note, /Toestemming privacybeleid: ja/);
});

await t('alleen verplichte velden', async () => {
  const f = nep();
  const r = await handleDemo(req({ email: 'a@b.be', telefoon: '0470123456', toestemming: true, ms: 9000 }), ENV, f);
  assert.equal(r.status, 200);
  assert.ok(!('firstName' in f.log[0].body) && !('companyName' in f.log[0].body));
});

for (const [naam, veld, wijz] of [
  ['geen e-mail', 'email', { email: '' }], ['fout e-mail', 'email', { email: 'jan@' }], ['geen telefoon', 'telefoon', { telefoon: '' }],
  ['fout telefoon', 'telefoon', { telefoon: '123' }], ['geen toestemming', 'toestemming', { toestemming: false }],
  ['onbekende keuze', 'wat', { wat: ['hack'] }], ['onbekende start', 'start', { start: 'morgen' }],
]) {
  await t('weigert: ' + naam, async () => {
    const f = nep();
    const r = await handleDemo(req({ ...GOED, ...wijz }), ENV, f);
    assert.equal(r.status, 400);
    const j = await r.json();
    assert.equal(j.fout, 'ongeldig'); assert.equal(j.veld, veld);
    assert.equal(f.log.length, 0);
  });
}

await t('honeypot en te snel: ok terug, niets doorgestuurd', async () => {
  for (const extra of [{ hp_x7q: 'spam' }, { ms: 800 }]) {
    const f = nep();
    const r = await handleDemo(req({ ...GOED, ...extra }), ENV, f);
    assert.equal(r.status, 200); assert.equal(f.log.length, 0);
  }
});

await t('oud veld "website" ingevuld (autofill) blokkeert niets meer', async () => {
  const f = nep();
  const r = await handleDemo(req({ ...GOED, website: 'https://jouwzaak.be' }), ENV, f);
  assert.equal(r.status, 200); assert.equal(f.log.length, 3);
});

await t('logregels zonder persoonsgegevens', async () => {
  const log = []; const orig = console.log; console.log = (...a) => log.push(a.join(' '));
  try {
    await handleDemo(req({ ...GOED, hp_x7q: 'x' }), ENV, nep());
    await handleDemo(req({ ...GOED, ms: 100 }), ENV, nep());
    await handleDemo(req(GOED), ENV, nep());
  } finally { console.log = orig; }
  assert.deepEqual(log, ['demo: honeypot', 'demo: te snel', 'demo: ok nieuw']);
});

await t('methode, type, herkomst, grootte', async () => {
  assert.equal((await handleDemo(req(null, { method: 'GET' }), ENV, nep())).status, 405);
  assert.equal((await handleDemo(req(GOED, { ct: 'text/plain' }), ENV, nep())).status, 415);
  assert.equal((await handleDemo(req(GOED, { origin: 'https://kwaad.example' }), ENV, nep())).status, 403);
  assert.equal((await handleDemo(req('{"a":"' + 'x'.repeat(5000) + '"}'), ENV, nep())).status, 400);
  assert.equal((await handleDemo(req('geen json'), ENV, nep())).status, 400);
});

await t('niet ingesteld: 503', async () => {
  const f = nep();
  const r = await handleDemo(req(GOED), {}, f);
  assert.equal(r.status, 503); assert.equal((await r.json()).fout, 'niet-ingesteld'); assert.equal(f.log.length, 0);
});

await t('lege POST: 400 als ingesteld, 503 als niet ingesteld, nooit naar het platform', async () => {
  const f = nep();
  const r1 = await handleDemo(req({}), ENV, f); assert.equal(r1.status, 400);
  const r2 = await handleDemo(req({}), {}, f); assert.equal(r2.status, 503);
  assert.equal(f.log.length, 0);
});

await t('platform faalt: 502, geen tag als de notitie faalt', async () => {
  const f = nep({ '/contacts/c1/notes': 500 });
  const r = await handleDemo(req(GOED), ENV, f);
  assert.equal(r.status, 502); assert.equal((await r.json()).fout, 'platform');
  assert.deepEqual(f.log.map((x) => x.pad), ['/contacts/upsert', '/contacts/c1/notes']);
  const g = nep({ '/contacts/upsert': 401 });
  const r2 = await handleDemo(req(GOED), ENV, g);
  assert.equal(r2.status, 502); assert.equal((await r2.json()).detail, 'sleutel');
});

await t('limiet: 6e aanvraag per minuut van hetzelfde IP geeft 429', async () => {
  const mk = () => new Request('https://emlaunchpad.com/api/demo', { method: 'POST', headers: { 'content-type': 'application/json', 'cf-connecting-ip': '10.9.9.9' }, body: JSON.stringify(GOED) });
  const st = [];
  for (let i = 0; i < 6; i++) st.push((await handleDemo(mk(), ENV, nep())).status);
  assert.deepEqual(st, [200, 200, 200, 200, 200, 429]);
});

await t('notitie zonder antwoorden', () => {
  const a = controleer({ email: 'a@b.be', telefoon: '+32470123456', toestemming: true });
  const s = notitie(a, new Date('2026-12-13T09:00:00Z'));
  assert.match(s, /Wat wil je zien in de demo: -/); assert.match(s, /10:00/);
});

console.log(`\n${n} tests geslaagd, geen enkele oproep naar ons platform.`);
