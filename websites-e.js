/* Websites, ontwerp E "De wand". De wand van zes sites in de hero kantelt en verschuift mee met de muis,
   op de gsm sleep je hem opzij (met wat na-glijden); op Android kantelt hij mee met het toestel als dat zonder
   toestemmingsvraag kan. Niets draait vanzelf. Bij het scrollen schuift de wand uit elkaar naar #werk.
   Minder beweging: geen kanteling, geen intro, geen uiteenschuiven; slepen verschuift alleen.
   Zonder JS: dezelfde wand, stil (de late beelden komen dan uit <noscript>). */
(function () {
  'use strict';
  var hero = document.querySelector('[data-hero]');
  if (!hero) return;
  var zaal = hero.querySelector('[data-wand]');
  var wand = zaal.querySelector('.we-wand');
  var tegels = [].slice.call(wand.querySelectorAll('.we-t'));
  var hint = hero.querySelector('.we-hint');
  var rustMq = window.matchMedia('(prefers-reduced-motion: reduce)');
  var rust = rustMq.matches;
  document.documentElement.classList.add('is-js');
  if (hint) hint.hidden = false;

  // ---- late beelden: pas na `load`, zodat het eerste scherm snel staat
  function laad() {
    [].slice.call(document.querySelectorAll('img[data-src]')).forEach(function (im, i) {
      setTimeout(function () {
        im.setAttribute('sizes', im.getAttribute('data-sizes'));
        im.setAttribute('srcset', im.getAttribute('data-srcset'));
        im.setAttribute('src', im.getAttribute('data-src'));
        var toon = function () { im.removeAttribute('data-src'); };
        if (im.complete && im.naturalWidth) toon(); else { im.onload = toon; im.onerror = toon; }
      }, 40 + i * 70);
    });
  }
  if (document.readyState === 'complete') laad(); else window.addEventListener('load', laad);

  // ---- toestand: nu (cur) en doel; pan = verschuiving door slepen (px)
  var cur = { rx: 0, ry: 0, px: 0, py: 0, s: 0 };
  var doel = { rx: 0, ry: 0, px: 0, py: 0, s: 0 };
  var muis = { x: 0, y: 0 }, kant = { x: 0, y: 0 };
  var pan = 0, panV = 0, maxPan = 0, sleep = null, zichtbaar = true, raf = 0, intro = false;

  var gsmMq = window.matchMedia('(max-width: 980px) and (orientation: portrait), (max-width: 760px)');
  var P = 1150;
  function maat() {
    // halve breedte van de wand op het scherm (in rust), uit de plaats en de diepte van elk beeld
    var pre = gsmMq.matches ? '--m' : '--';
    var t = tegels[0], u = t.offsetWidth / parseFloat(t.style.getPropertyValue(pre + 'w'));
    var rand = 0;
    tegels.forEach(function (el) {
      var g = function (k) { return parseFloat(el.style.getPropertyValue(pre + k)); };
      var schaal = P / (P - g('z'));
      rand = Math.max(rand, (Math.abs(g('x')) + g('w') / 2) * schaal);
    });
    maxPan = Math.max(0, rand * u - window.innerWidth / 2 + 16);
    pan = Math.max(-maxPan, Math.min(maxPan, pan));
  }

  function rekenDoel() {
    var w = window.innerWidth;
    var p = maxPan ? pan / maxPan : 0;                // -1 .. 1
    if (rust) {
      doel.rx = 0; doel.ry = 0; doel.py = 0; doel.px = pan; doel.s = 0;
      return;
    }
    doel.ry = muis.x * 7 + kant.x * 6 - p * 9;
    doel.rx = -muis.y * 4.5 - kant.y * 4;
    doel.px = pan - muis.x * w * 0.022;
    doel.py = -muis.y * window.innerHeight * 0.02;
    var h = hero.offsetHeight || 1;
    doel.s = Math.max(0, Math.min(1, window.scrollY / h));
  }

  function zet() {
    var st = wand.style;
    st.setProperty('--rx', cur.rx.toFixed(3) + 'deg');
    st.setProperty('--ry', cur.ry.toFixed(3) + 'deg');
    st.setProperty('--px', cur.px.toFixed(2) + 'px');
    st.setProperty('--py', cur.py.toFixed(2) + 'px');
    st.setProperty('--s', cur.s.toFixed(4));
  }

  function stap() {
    raf = 0;
    if (!sleep && panV) {                              // na-glijden na het slepen
      pan += panV; panV *= 0.92;
      if (pan > maxPan || pan < -maxPan) { pan = Math.max(-maxPan, Math.min(maxPan, pan)); panV = 0; }
      if (Math.abs(panV) < 0.05) panV = 0;
    }
    rekenDoel();
    var klaar = true, k;
    for (k in cur) {
      var f = intro ? 0.05 : (k === 's' ? 0.2 : (k === 'px' && sleep ? 0.5 : 0.075));
      if (rust) f = 1;
      var d = doel[k] - cur[k];
      if (Math.abs(d) > (k === 's' ? 0.0005 : 0.01)) { cur[k] += d * f; klaar = false; } else cur[k] = doel[k];
    }
    if (klaar) intro = false;
    zet();
    if (!klaar || sleep || panV) vraag();
  }

  function vraag() {
    if (!raf && zichtbaar && !document.hidden) raf = requestAnimationFrame(stap);
  }

  // ---- muis: kantelen en parallax (alleen een muis of pen die zweeft)
  document.addEventListener('pointermove', function (e) {
    if (e.pointerType === 'touch' || sleep || rust) return;
    muis.x = (e.clientX / window.innerWidth - 0.5) * 2;
    muis.y = (e.clientY / window.innerHeight - 0.5) * 2;
    vraag();
  }, { passive: true });

  // het beeld onder de muis licht op
  var aan = null;
  zaal.addEventListener('pointerover', function (e) {
    if (e.pointerType === 'touch') return;
    var t = e.target.closest && e.target.closest('.we-t');
    if (aan && aan !== t) aan.classList.remove('is-aan');
    aan = t; if (t) t.classList.add('is-aan');
  });
  zaal.addEventListener('pointerleave', function () { if (aan) { aan.classList.remove('is-aan'); aan = null; } });

  // ---- slepen: de wand opzij schuiven (verticaal scrolt de pagina gewoon, touch-action: pan-y)
  zaal.addEventListener('pointerdown', function (e) {
    if (e.button !== 0) return;
    sleep = { id: e.pointerId, x0: e.clientX, y0: e.clientY, pan0: pan, lx: e.clientX, lt: e.timeStamp, v: 0, weg: 0, type: e.pointerType };
    panV = 0;
    try { zaal.setPointerCapture(e.pointerId); } catch (err) {}
  });
  zaal.addEventListener('pointermove', function (e) {
    if (!sleep || e.pointerId !== sleep.id) return;
    var dx = e.clientX - sleep.x0;
    sleep.weg = Math.max(sleep.weg, Math.abs(dx), Math.abs(e.clientY - sleep.y0));
    if (sleep.weg > 6) zaal.classList.add('is-sleep');
    pan = Math.max(-maxPan, Math.min(maxPan, sleep.pan0 + dx));
    var dt = Math.max(1, e.timeStamp - sleep.lt);
    sleep.v = 0.7 * sleep.v + 0.3 * ((e.clientX - sleep.lx) / dt * 16);
    sleep.lx = e.clientX; sleep.lt = e.timeStamp;
    vraag();
  });
  function los(e) {
    if (!sleep || e.pointerId !== sleep.id) return;
    var s = sleep;
    sleep = null;
    zaal.classList.remove('is-sleep');
    if (!rust && e.type === 'pointerup') panV = Math.max(-40, Math.min(40, s.v));
    // een klik (geen sleep) op een site met de muis: naar die site in #werk
    if (e.type === 'pointerup' && s.weg <= 6 && s.type !== 'touch') {
      var t = document.elementFromPoint(e.clientX, e.clientY);
      t = t && t.closest && t.closest('.we-t');
      var doelEl = t && document.getElementById('werk-' + t.getAttribute('data-id'));
      if (doelEl) doelEl.scrollIntoView({ behavior: rust ? 'auto' : 'smooth', block: 'start' });
    }
    vraag();
  }
  zaal.addEventListener('pointerup', los);
  zaal.addEventListener('pointercancel', los);

  // ---- het toestel kantelen (Android): alleen als het zonder toestemmingsvraag kan, nooit op iOS
  if (!rust && window.DeviceOrientationEvent && typeof window.DeviceOrientationEvent.requestPermission !== 'function' &&
      window.matchMedia('(pointer: coarse)').matches) {
    var basis = null;
    window.addEventListener('deviceorientation', function (e) {
      if (e.gamma == null || e.beta == null || !zichtbaar) return;
      if (!basis) basis = { g: e.gamma, b: e.beta };
      basis.g += (e.gamma - basis.g) * 0.01;            // trage nulstand: wie het toestel anders vasthoudt, komt vanzelf terug
      basis.b += (e.beta - basis.b) * 0.01;
      kant.x = Math.max(-1, Math.min(1, (e.gamma - basis.g) / 22));
      kant.y = Math.max(-1, Math.min(1, (e.beta - basis.b) / 22));
      vraag();
    });
  }

  // ---- scrollen: de wand schuift uit elkaar (geen scroll-jacking: de pagina scrolt gewoon)
  window.addEventListener('scroll', function () { if (!rust) vraag(); }, { passive: true });

  // ---- pauzeren buiten beeld en in een verborgen tabblad
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (es) {
      zichtbaar = es[es.length - 1].isIntersecting;
      if (zichtbaar) vraag(); else if (raf) { cancelAnimationFrame(raf); raf = 0; }
    }).observe(hero);
  }
  document.addEventListener('visibilitychange', function () { if (!document.hidden) vraag(); });

  var rt = 0;
  window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { maat(); vraag(); }, 120); });
  rustMq.addEventListener && rustMq.addEventListener('change', function (e) { rust = e.matches; vraag(); });

  maat();
  // intro: de wand komt één keer van iets verder naar je toe (1 s), daarna beweegt alleen wat jij doet
  if (!rust) { intro = true; cur.s = -0.42; cur.ry = -7; cur.rx = 3; zet(); }
  vraag();
})();
