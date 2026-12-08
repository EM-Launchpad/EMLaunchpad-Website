/* Websites, ontwerp G "Uit elkaar" (ronde 3).
   1. Het object: de website van "Jouw zaak" staat eerst dicht; na het laden zet dit script is-uit (ze valt één keer uit elkaar),
      dan is-live (traag open en dicht ademen), en het toont de pauzeknop. Stil (is-stil) bij pauze, buiten beeld en in een
      verborgen tabblad. Alle beweging zelf is CSS (websites-g.css).
   2. Echt werk: de carousel schuift traag en eindeloos naar links (een kopie van de kaarten maakt de lus, aria-hidden en inert).
      Stil bij muis, focus, pauze en buiten beeld; slepen met de muis, vegen met de vinger; een sleep is geen klik.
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
      cb(af);
    });
  }

  /* 1. het object */
  (function () {
    var pod = document.querySelector('[data-wg]');
    if (!pod) return;
    var af = false, zicht = true, tab = !document.hidden;
    function zet() { pod.classList.toggle('is-stil', af || !zicht || !tab); }
    var knop = pod.querySelector('[data-pauze]');
    if (knop) pauzeKnop(knop, function (v) { af = v; zet(); });
    // pas na het laden (na de LCP) valt ze uit elkaar; daarna ademt ze traag open en dicht
    var t = 0;
    function live() { clearTimeout(t); pod.classList.add('is-live'); }
    function uit() { pod.classList.add('is-uit'); t = setTimeout(live, 2600); }
    pod.addEventListener('animationend', function (e) { if (e.animationName === 'wg-uit') live(); });
    if (document.readyState === 'complete') setTimeout(uit, 120);
    else window.addEventListener('load', function () { setTimeout(uit, 120); });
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
})();
