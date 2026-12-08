/* Websites, ontwerp G "Uit elkaar, over het volle scherm".
   De startpagina van Clinic3D valt uit elkaar terwijl de bezoeker scrolt (het podium blijft staan, de pagina scrolt gewoon),
   en komt bij de eerste muisbeweging al los. Alle meetkunde staat in websites-g.css; dit script zet alleen de voortgang:
   --e uit elkaar (scroll), --l loskomen (muis), --lt labels, --d de drie lagen van Online groeien, --g samen in twee groepen, --mx/--my de muis.
   Geen eigen lus: er wordt alleen getekend na een scroll, een muisbeweging of tot de muisbeweging uitgedeemd is.
   Minder beweging of geen JS: de CSS toont de eindstand (uit elkaar, met labels) en dit script doet niets. */
(function () {
  var b = document.querySelector('[data-wg]');
  if (!b || !window.matchMedia) return;
  var live = window.matchMedia('(prefers-reduced-motion: no-preference)');
  if (!live.matches) return;
  var pod = b.querySelector('.wg-podium');
  var intro = b.querySelector('.wg-intro');
  var hint = b.querySelector('.wg-hint');
  var fb = [].slice.call(b.querySelectorAll('.wg-fb'));
  var fa = [].slice.call(b.querySelectorAll('.wg-fase'));
  var gsm = window.matchMedia('(max-width: 699px)');
  if (!pod || fb.length < 4) return;
  if (hint) hint.hidden = false;

  var V = 1, top0 = 0, sk = [];
  var mx = 0, my = 0, tmx = 0, tmy = 0, lift = 0, tlift = 0, raf = 0, ready = false;

  function cl(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
  function ease(t) { t = cl(t); return t * t * (3 - 2 * t); }
  function span(s, a, z) { return z > a ? cl((s - a) / (z - a)) : (s >= z ? 1 : 0); }

  function meet() {
    V = window.innerHeight || 800;
    var y = window.pageYOffset;
    top0 = b.getBoundingClientRect().top + y;
    // s_k: de scrollstand (in schermhoogtes) waarop het blok van tekst k op 60% van het scherm begint;
    // de tekst zelf staat dan al onderaan (sticky)
    sk = fa.map(function (el) { return (el.getBoundingClientRect().top + y - 0.6 * V - top0) / V; });
    ready = true;
  }

  function zet(k, v) { pod.style.setProperty(k, v.toFixed(4)); }

  function teken() {
    raf = 0;
    if (!ready) meet();
    var y = window.pageYOffset, s = (y - top0) / V;
    // eerst lezen (de korte teksten staan sticky onderaan), dan schrijven
    var onder = fb.map(function (el) { return V - el.getBoundingClientRect().bottom; });
    if (s > sk[3] + 3) return;            // podium ligt onder het prijsblad: niets meer te tekenen
    // muis: zacht volgen
    mx += (tmx - mx) * 0.12; my += (tmy - my) * 0.12; lift += (tlift - lift) * 0.08;
    var e = ease(s / Math.max(0.45, sk[0]));
    zet('--e', e);
    zet('--l', lift);
    zet('--lt', 0.6 * span(s, Math.max(0.4, sk[0] - 0.3), sk[1] - 0.15) + 0.4 * span(s, sk[1] + 0.05, sk[2] - 0.05));
    zet('--d', ease(span(s, sk[1] - 0.35, sk[2] - 0.25)));
    zet('--g', ease(span(s, sk[2] + 0.3, sk[3] - 0.05)));
    zet('--mx', mx); zet('--my', my);
    zet('--scrim', 1 - span(s, 0.05, 0.55));
    if (intro) intro.style.setProperty('--io', (1 - (gsm.matches ? span(s, 0.04, 0.26) : span(s, 0.06, 0.3))).toFixed(3));
    if (hint) hint.style.opacity = (1 - span(s, 0, 0.06)).toFixed(3);
    // korte teksten: zichtbaar zolang ze onderaan staan, weg zodra ze naar het object schuiven
    var weg = gsm.matches ? 0.15 : 0.12;
    for (var i = 0; i < fb.length; i++) {
      var p = onder[i] / V;
      var o = ease((p + 0.06) / 0.13) * ease((weg + 0.1 - p) / 0.1);
      fb[i].style.setProperty('--fo', o.toFixed(3));
    }
    if (Math.abs(tmx - mx) > 0.002 || Math.abs(tmy - my) > 0.002 || Math.abs(tlift - lift) > 0.002) raf = requestAnimationFrame(teken);
  }
  function vraag() { if (!raf) raf = requestAnimationFrame(teken); }

  window.addEventListener('scroll', vraag, { passive: true });
  window.addEventListener('resize', function () { ready = false; vraag(); });
  // muis: de pagina kantelt mee en de lagen komen los, zolang je nog bovenaan bent
  window.addEventListener('pointermove', function (ev) {
    if (ev.pointerType !== 'mouse') return;
    tmx = ev.clientX / window.innerWidth * 2 - 1;
    tmy = ev.clientY / window.innerHeight * 2 - 1;
    tlift = 0.26;
    vraag();
  }, { passive: true });
  document.documentElement.addEventListener('mouseleave', function () { tmx = tmy = 0; tlift = 0.07; vraag(); });
  live.addEventListener && live.addEventListener('change', function () { location.reload(); });
  // na het laden komen de lagen al een beetje los (korter dan 2 s), ook op een gsm zonder muis
  function start() { ready = false; if (!tlift) tlift = 0.07; vraag(); }
  if (document.readyState === 'complete') setTimeout(start, 250);
  else window.addEventListener('load', function () { setTimeout(start, 250); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { ready = false; vraag(); });
  vraag();
})();
