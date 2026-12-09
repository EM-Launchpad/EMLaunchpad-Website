/* Websites, ontwerp G "Uit elkaar" (definitieve uitwerking, 8/12/2026; bijsturing 9/12/2026).
   1. Het object: de website van "Jouw zaak" staat er meteen; de drie lagen van Online groeien vallen erop (is-op), valt na het laden uit elkaar in drie groepen (is-uit)
      en loopt dan een rustige lus van ongeveer 21 s: open, de gratis website uitgelicht (eerst wat gratis is), Online groeien uitgelicht,
      de domeinnaam uitgelicht, open, weer samen (is-dicht), en opnieuw uit elkaar. Elke uitgelichte groep blijft lang genoeg staan om het label
      te lezen; de groepsnamen en prijzen blijven altijd leesbaar (CSS). Pauzeer je tijdens een uitgelichte groep, dan staan alle labels er weer.
      Stil (is-stil, en de lus wacht) bij pauze, buiten beeld, in een verborgen tabblad en als je een label aanwijst.
      Alle beweging zelf is CSS (websites-lagen.css).
   2. Echt werk: de carousel schuift traag en eindeloos naar links (een kopie van de kaarten maakt de lus, aria-hidden en inert).
      Stil bij muis, focus, pauze en buiten beeld; slepen met de muis, vegen met de vinger; een sleep is geen klik.
   3. De stappen: als ze in beeld komen, pulseert de hostinglaag van de dichte stapel (beheer) drie keer zacht (is-zicht, CSS).
   Minder beweging of geen JS: het object staat stil uit elkaar en de carousel is een rij om zelf te scrollen. */
(function () {
  'use strict';
  if (!window.matchMedia || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var hasIO = 'IntersectionObserver' in window;
  function watch(el, fn) {
    if (!hasIO) { fn(true); return; }
    new IntersectionObserver(function (es) { fn(es[es.length - 1].isIntersecting); }).observe(el);
  }
  function pauzeKnop(knop, cb) {
    var af = false, lab = knop.querySelector('span');
    knop.hidden = false;
    knop.addEventListener('click', function () {
      af = !af;
      knop.classList.toggle('is-af', af);
      lab.textContent = af ? knop.getAttribute('data-s') : knop.getAttribute('data-p');
      knop.setAttribute('aria-label', af ? knop.getAttribute('data-sa') : knop.getAttribute('data-pa'));
      cb(af);
    });
  }

  /* 1. het object */
  (function () {
    var pod = document.querySelector('[data-wg]');
    if (!pod) return;
    // de lus: [stand, duur in ms]; '' = open, 'dicht' = weer samen (2,4 s dicht gaan + 2 s stil), de rest = die groep uitgelicht
    var LUS = [['', 1300], ['gratis', 4200], ['groeien', 3900], ['apart', 2700], ['', 1300], ['dicht', 4400], ['', 3700]];
    var af = false, zicht = true, tab = !document.hidden, wijs = false, klaar = false, n = 0, t = 0;
    function stil() { return af || !zicht || !tab || wijs; }
    function toon(s) {
      pod.classList.toggle('is-dicht', s === 'dicht');
      if (s && s !== 'dicht') pod.setAttribute('data-hl', s); else pod.removeAttribute('data-hl');
    }
    function stap() {
      t = 0;
      if (stil()) return;
      var s = LUS[n];
      n = (n + 1) % LUS.length;
      toon(s[0]);
      t = setTimeout(stap, s[1]);
    }
    function zet() {
      pod.classList.toggle('is-stil', stil());
      if (!klaar) return;
      if (stil()) { clearTimeout(t); t = 0; if (wijs || af) toon(''); }
      else if (!t) t = setTimeout(stap, 900);
    }
    var knop = pod.querySelector('[data-pauze]');
    if (knop) pauzeKnop(knop, function (v) { af = v; zet(); });
    var lab = pod.querySelector('.wg-labels');
    if (lab) {
      lab.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') { wijs = true; zet(); } });
      lab.addEventListener('pointerleave', function () { if (wijs) { wijs = false; zet(); } });
    }
    // meteen: de drie lagen van Online groeien vallen erin (twee frames, zodat de beginstand eerst getekend is);
    // kort daarna, en pas na het laden (na de LCP), gaat de site open
    var gebouwd = false, geladen = document.readyState === 'complete';
    function uit() {
      if (!gebouwd || !geladen || klaar) return;
      pod.classList.add('is-uit');
      klaar = true;
      t = setTimeout(stap, 2400);
      zet();
    }
    requestAnimationFrame(function () {
      requestAnimationFrame(function () {
        pod.classList.add('is-op');
        setTimeout(function () { gebouwd = true; uit(); }, 350);
      });
    });
    if (!geladen) window.addEventListener('load', function () { geladen = true; uit(); });
    watch(pod, function (v) { zicht = v; zet(); });
    document.addEventListener('visibilitychange', function () { tab = !document.hidden; zet(); });
  })();

  /* 2. Echt werk */
  (function () {
    var sec = document.querySelector('[data-car]');
    var baan = sec && sec.querySelector('[data-car-baan]'), rij = baan && baan.querySelector('[data-car-rij]');
    if (!rij) return;
    var orig = [].slice.call(rij.children);
    if (orig.length < 2) return;
    orig.forEach(function (k) {
      var c = k.cloneNode(true);
      c.setAttribute('aria-hidden', 'true'); c.setAttribute('inert', '');
      [].forEach.call(c.querySelectorAll('a'), function (a) { a.setAttribute('tabindex', '-1'); });
      [].forEach.call(c.querySelectorAll('img'), function (im) { im.alt = ''; });
      // geen tweede reeks koppen in de kopie
      [].forEach.call(c.querySelectorAll('h3'), function (h) { var d = document.createElement('p'); d.className = h.className; d.innerHTML = h.innerHTML; h.parentNode.replaceChild(d, h); });
      rij.appendChild(c);
    });
    sec.classList.add('is-live');
    var SNEL = 0.03;                       // px per ms
    var pos = 0, set = 0, raf = 0, last = 0, zicht = false, tab = !document.hidden, af = false;
    var hover = false, focus = false, sleep = null, rust = 0, vx = 0;
    var knop = sec.querySelector('[data-car-pauze]');
    if (knop) pauzeKnop(knop, function (v) { af = v; start(); });
    function maat() { var a = orig[0], z = orig[orig.length - 1]; set = z.offsetLeft + z.offsetWidth - a.offsetLeft + (parseFloat(getComputedStyle(rij).columnGap) || 0); }
    function norm() { if (set > 0) { while (pos <= -set) pos += set; while (pos > 0) pos -= set; } }
    function zet() { norm(); rij.style.transform = 'translate3d(' + pos.toFixed(2) + 'px,0,0)'; }
    function loopt() { return zicht && tab; }
    function frame(ts) {
      raf = 0;
      if (!loopt()) { last = 0; return; }
      var dt = last ? Math.min(64, ts - last) : 16; last = ts;
      if (!sleep) {
        if (Math.abs(vx) > 0.01) { pos += vx * dt; vx *= Math.pow(0.94, dt / 16); zet(); }
        else if (!hover && !focus && !af && ts > rust) { pos -= SNEL * dt; zet(); }
      }
      raf = requestAnimationFrame(frame);
    }
    function start() { if (!raf && loopt()) { last = 0; raf = requestAnimationFrame(frame); } }
    baan.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') hover = true; });
    baan.addEventListener('pointerleave', function () { hover = false; });
    baan.addEventListener('focusin', function (e) {
      focus = true;
      var k = e.target.closest && e.target.closest('.wg-car-k'); if (!k) return;
      var r = k.getBoundingClientRect(), b = baan.getBoundingClientRect();
      if (r.left < b.left + 20) pos += b.left + 20 - r.left; else if (r.right > b.right - 20) pos -= r.right - (b.right - 20);
      zet();
    });
    baan.addEventListener('focusout', function () { focus = false; });
    var sx = 0, sp = 0, lx = 0, lt = 0, bewogen = false, pid = null;
    baan.addEventListener('pointerdown', function (e) {
      if (e.button) return;
      pid = e.pointerId; sx = lx = e.clientX; sp = pos; lt = performance.now(); bewogen = false; vx = 0;
      sleep = { y: e.clientY };
    });
    baan.addEventListener('pointermove', function (e) {
      if (!sleep || e.pointerId !== pid) return;
      var dx = e.clientX - sx;
      if (!bewogen) {
        if (Math.abs(dx) < 6) return;
        if (Math.abs(e.clientY - sleep.y) > Math.abs(dx)) { sleep = null; return; }
        bewogen = true; baan.classList.add('is-slepen');
        try { baan.setPointerCapture(pid); } catch (er) {}
      }
      var nu = performance.now();
      vx = (e.clientX - lx) / Math.max(1, nu - lt); lx = e.clientX; lt = nu;
      pos = sp + dx; zet();
    });
    function los() {
      if (!sleep) return;
      sleep = null; rust = performance.now() + 1800;
      if (bewogen) setTimeout(function () { baan.classList.remove('is-slepen'); }, 0); else vx = 0;
      vx = Math.max(-2.5, Math.min(2.5, vx));
    }
    baan.addEventListener('pointerup', los);
    baan.addEventListener('pointercancel', los);
    baan.addEventListener('click', function (e) { if (bewogen) { e.preventDefault(); e.stopPropagation(); bewogen = false; } }, true);
    // geen native slepen van beelden en links: dat zou de sleep van de carousel overnemen
    baan.addEventListener('dragstart', function (e) { e.preventDefault(); });
    baan.addEventListener('wheel', function (e) {
      var d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : (e.shiftKey ? e.deltaY : 0);
      if (!d) return;
      e.preventDefault(); pos -= d; rust = performance.now() + 1800; zet();
    }, { passive: false });
    maat(); zet();
    var rt = 0;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { maat(); zet(); }, 150); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { maat(); zet(); });
    watch(baan, function (v) { zicht = v; start(); });
    document.addEventListener('visibilitychange', function () { tab = !document.hidden; start(); });
  })();

  /* 3. de stappen */
  (function () {
    var ol = document.querySelector('[data-stap]');
    if (!ol || !hasIO) return;
    // pas als de stappen een eind in beeld zijn, zodat je de puls ook ziet
    new IntersectionObserver(function (es) { ol.classList.toggle('is-zicht', es[es.length - 1].isIntersecting); },
      { rootMargin: '0px 0px -35% 0px' }).observe(ol);
  })();
})();
