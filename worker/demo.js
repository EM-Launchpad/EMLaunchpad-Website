// POST /api/demo: een aanvraag voor een gratis demo (pagina /Gratis Demo) komt in ons platform terecht.
// 1. contact aanmaken of bijwerken (upsert op e-mail en telefoon): voornaam, e-mail, telefoon, bedrijfsnaam, bron
// 2. notitie bij het contact met alle antwoorden
// 3. tag gratis-demo-aanvraag erbij (de workflow in ons platform start op die tag)
// De tag komt als laatste, zodat de notitie er al staat als de workflow start. De upsert stuurt geen tags mee:
// bij een bestaand contact zou die lijst alle tags vervangen. De tag gaat via "Add Tags", dat alleen toevoegt.
//
// Instellingen (Cloudflare, Worker emlaunchpad-website):
// - GHL_TOKEN        secret: Private Integration-sleutel van het sub-account EM Launchpad (scope contacts.write)
// - GHL_LOCATION_ID  variabele in wrangler.jsonc: locationId van dat sub-account
// - DEMO_LIMIT       Rate Limiting-binding (wrangler.jsonc): max. 5 aanvragen per minuut per IP
// Ontbreekt GHL_TOKEN of GHL_LOCATION_ID, dan antwoordt het endpoint 503 "niet-ingesteld" en toont de pagina een
// duidelijke fout (de vragenlijst onderaan blijft werken). Persoonsgegevens komen nooit in de logs.

const API = 'https://services.leadconnectorhq.com';
const API_VERSION = '2021-07-28';
export const TAG = 'gratis-demo-aanvraag';

// de antwoorden, met de labels zoals in de vragenlijst van ons platform (de notitie is altijd in het Nederlands)
export const WAT = {
  chatbot: 'AI Chatbot',
  voice: 'AI Voice Agent (telefoon)',
  automatisatie: 'Automatisaties en workflows',
  stack: 'Volledige stack',
};
export const START = {
  asap: 'Zo snel mogelijk',
  '1m': 'Binnen 1 maand',
  '3m': 'Binnen 3 maanden',
  later: 'Ik verken voor later',
};
const TALEN = ['nl', 'en', 'fr'];

const JSON_HEADERS = {
  'content-type': 'application/json; charset=utf-8',
  'cache-control': 'no-store',
  'x-content-type-options': 'nosniff',
  'x-robots-tag': 'noindex, nofollow',
  'referrer-policy': 'strict-origin-when-cross-origin',
};
const json = (data, status = 200, extra = {}) => new Response(JSON.stringify(data), { status, headers: { ...JSON_HEADERS, ...extra } });

export class DemoFout extends Error {
  constructor(code, veld) { super(code); this.code = code; this.veld = veld; }
}

/* ---------- invoer ---------- */

// zelfde regels als gratis-demo.js: Belgisch nummer zonder landcode wordt +32, met + of 00 mag een ander land
export function telefoon(raw) {
  const s = String(raw ?? '').trim();
  if (!s || s.length > 30) return null;
  const plus = /^(\+|00)/.test(s);
  let d = s.replace(/\D/g, '');
  if (s.startsWith('00')) d = d.slice(2);
  if (plus) return d.length >= 8 && d.length <= 15 ? '+' + d : null;
  if (d.startsWith('32') && d.length >= 10) d = d.slice(2);
  if (d.startsWith('0')) d = d.slice(1);
  return d.length === 8 || d.length === 9 ? '+32' + d : null;
}

export function emailOk(s) {
  return typeof s === 'string' && s.length <= 120 && /^[^\s@<>()",;:]+@[^\s@<>()",;:]+\.[^\s@.<>()",;:]{2,}$/.test(s);
}

// korte tekst: geen stuurtekens, max. lengte, witruimte samengevoegd
function kort(v, max = 100) {
  if (v == null) return '';
  if (typeof v !== 'string') throw new DemoFout('ongeldig');
  return v.replace(/[\u0000-\u001f\u007f]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, max);
}

export function controleer(b) {
  if (!b || typeof b !== 'object' || Array.isArray(b)) throw new DemoFout('ongeldig');
  const wat = b.wat == null ? [] : b.wat;
  if (!Array.isArray(wat) || wat.length > 4 || wat.some((w) => !Object.hasOwn(WAT, w))) throw new DemoFout('ongeldig', 'wat');
  const start = b.start == null || b.start === '' ? '' : b.start;
  if (start !== '' && !Object.hasOwn(START, start)) throw new DemoFout('ongeldig', 'start');
  const email = kort(b.email, 120).toLowerCase();
  if (!emailOk(email)) throw new DemoFout('ongeldig', 'email');
  const tel = telefoon(b.telefoon);
  if (!tel) throw new DemoFout('ongeldig', 'telefoon');
  if (b.toestemming !== true) throw new DemoFout('ongeldig', 'toestemming');
  return {
    wat: [...new Set(wat)],
    start,
    branche: kort(b.branche),
    bedrijf: kort(b.bedrijf),
    voornaam: kort(b.voornaam, 60),
    email,
    telefoon: tel,
    taal: TALEN.includes(b.taal) ? b.taal : 'nl',
  };
}

export function notitie(a, nu = new Date()) {
  const tijd = new Intl.DateTimeFormat('nl-BE', { timeZone: 'Europe/Brussels', dateStyle: 'short', timeStyle: 'short' }).format(nu);
  return [
    `Gratis demo-aanvraag via emlaunchpad.com (${a.taal.toUpperCase()})`,
    '',
    `Wat wil je zien in de demo: ${a.wat.length ? a.wat.map((w) => WAT[w]).join(', ') : '-'}`,
    `Wanneer wil je starten: ${a.start ? START[a.start] : '-'}`,
    `Branche: ${a.branche || '-'}`,
    `Bedrijfsnaam: ${a.bedrijf || '-'}`,
    `Voornaam: ${a.voornaam || '-'}`,
    `E-mail: ${a.email}`,
    `Telefoon: ${a.telefoon}`,
    `Toestemming privacybeleid: ja (${tijd})`,
  ].join('\n');
}

/* ---------- ons platform ---------- */

async function platform(env, pad, body, fetcher) {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), 8000);
  try {
    const r = await fetcher(API + pad, {
      method: 'POST',
      headers: {
        authorization: 'Bearer ' + env.GHL_TOKEN,
        version: API_VERSION,
        'content-type': 'application/json',
        accept: 'application/json',
      },
      body: JSON.stringify(body),
      signal: ctl.signal,
    });
    const tekst = await r.text();
    if (!r.ok) {
      // alleen de status en het pad in de logs, geen antwoord (dat kan persoonsgegevens bevatten)
      console.error('demo: platform', pad.replace(/\/contacts\/[^/]+\//, '/contacts/:id/'), r.status);
      throw new DemoFout(r.status === 401 || r.status === 403 ? 'platform-sleutel' : 'platform');
    }
    try { return JSON.parse(tekst); } catch { return {}; }
  } catch (e) {
    if (e instanceof DemoFout) throw e;
    console.error('demo: platform onbereikbaar', e && e.name);
    throw new DemoFout('platform');
  } finally {
    clearTimeout(t);
  }
}

export async function naarPlatform(env, a, fetcher = fetch) {
  const contact = {
    locationId: env.GHL_LOCATION_ID,
    email: a.email,
    phone: a.telefoon,
    source: 'Website gratis demo',
  };
  if (a.voornaam) contact.firstName = a.voornaam;
  if (a.bedrijf) contact.companyName = a.bedrijf;
  const up = await platform(env, '/contacts/upsert', contact, fetcher);
  const id = up && up.contact && up.contact.id;
  if (!id) { console.error('demo: upsert zonder contact-id'); throw new DemoFout('platform'); }
  await platform(env, `/contacts/${encodeURIComponent(id)}/notes`, { body: notitie(a) }, fetcher);
  await platform(env, `/contacts/${encodeURIComponent(id)}/tags`, { tags: [TAG] }, fetcher);
  return { id, nieuw: !!up.new };
}

/* ---------- limiet ---------- */

const teller = new Map();
function lokaleLimiet(ip, max = 5, ms = 60000) {
  const nu = Date.now();
  const lijst = (teller.get(ip) || []).filter((t) => nu - t < ms);
  if (lijst.length >= max) { teller.set(ip, lijst); return false; }
  lijst.push(nu); teller.set(ip, lijst);
  if (teller.size > 5000) teller.clear();
  return true;
}
async function magAanvragen(env, ip) {
  if (env && env.DEMO_LIMIT && typeof env.DEMO_LIMIT.limit === 'function') {
    try { const { success } = await env.DEMO_LIMIT.limit({ key: 'demo:' + ip }); return success; }
    catch { return lokaleLimiet(ip); }
  }
  return lokaleLimiet(ip);
}

/* ---------- endpoint ---------- */

const BERICHT = {
  ongeldig: 'Kijk je antwoorden na.',
  'te-vaak': 'Te veel aanvragen. Probeer het over een minuut opnieuw.',
  'niet-ingesteld': 'Het formulier is nog niet gekoppeld.',
  platform: 'Je aanvraag kon niet worden doorgestuurd.',
};

export async function handleDemo(request, env = {}, fetcher = fetch) {
  if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: { allow: 'POST', 'cache-control': 'no-store' } });
  if (request.method !== 'POST') return json({ ok: false, fout: 'methode', bericht: 'Gebruik POST.' }, 405, { allow: 'POST' });
  if (!/^application\/json\b/i.test(request.headers.get('content-type') || '')) return json({ ok: false, fout: 'type', bericht: 'Verwacht JSON.' }, 415);
  // alleen vanaf onze eigen site (de browser stuurt Origin mee bij een POST)
  const origin = request.headers.get('origin');
  if (origin && origin !== new URL(request.url).origin) return json({ ok: false, fout: 'herkomst', bericht: 'Niet toegelaten.' }, 403);

  const ip = request.headers.get('cf-connecting-ip') || request.headers.get('x-forwarded-for') || 'onbekend';
  if (!(await magAanvragen(env, ip))) return json({ ok: false, fout: 'te-vaak', bericht: BERICHT['te-vaak'] }, 429, { 'retry-after': '60' });

  // eerst de instellingen: zo kun je met een lege POST ({}) veilig nakijken of de koppeling staat
  // (503 niet-ingesteld = sleutel of locationId ontbreekt, 400 ongeldig = ingesteld), zonder iets door te sturen
  if (!env.GHL_TOKEN || !env.GHL_LOCATION_ID) {
    console.error('demo: GHL_TOKEN of GHL_LOCATION_ID ontbreekt');
    return json({ ok: false, fout: 'niet-ingesteld', bericht: BERICHT['niet-ingesteld'] }, 503);
  }

  let body;
  try {
    const tekst = await request.text();
    if (tekst.length > 4000) throw new Error('te groot');
    body = JSON.parse(tekst);
  } catch { return json({ ok: false, fout: 'ongeldig', bericht: BERICHT.ongeldig }, 400); }

  // honeypot (verborgen veld "hp_x7q", een naam die browsers en wachtwoordbeheerders niet herkennen) of sneller
  // ingevuld dan een mens kan: doen alsof het lukte, niets doorsturen. Wel een logregel, zonder persoonsgegevens.
  // (Tot 13/12/2026 heette het veld "website": dat vulde autofill soms zelf in, en dan ging een echte aanvraag verloren.)
  if (body && typeof body.hp_x7q === 'string' && body.hp_x7q.trim() !== '') {
    console.log('demo: honeypot');
    return json({ ok: true });
  }
  if (body && typeof body.ms === 'number' && body.ms < 2500) {
    console.log('demo: te snel');
    return json({ ok: true });
  }

  let a;
  try { a = controleer(body); }
  catch (e) { return json({ ok: false, fout: 'ongeldig', veld: e.veld || null, bericht: BERICHT.ongeldig }, 400); }

  try {
    const { nieuw } = await naarPlatform(env, a, fetcher);
    console.log(nieuw ? 'demo: ok nieuw' : 'demo: ok bestaand');
    return json({ ok: true });
  } catch (e) {
    const code = e instanceof DemoFout ? e.code : 'platform';
    if (!(e instanceof DemoFout)) console.error('demo: interne fout', e && e.name);
    return json({ ok: false, fout: 'platform', bericht: BERICHT.platform, ...(code === 'platform-sleutel' ? { detail: 'sleutel' } : {}) }, 502);
  }
}
