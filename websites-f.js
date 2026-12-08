/* Websites, ontwerp F "De reuzengsm". Eén bewegend object: de grote gsm in het eerste scherm (CSS 3D) met de demo van
   "Jouw zaak". Hij draait mee met de muis en met slepen, en zweeft zacht. Een duim tikt op de boekknop, de kiezer schuift
   open, de duim kiest een moment en de bevestiging verschijnt; dat speelt traag in een lus (pauzeknop). De bezoeker kan
   zelf tikken: dan stopt de lus. Zonder JS en met minder beweging staat de gsm stil in de eindstand uit de HTML.
   Daaronder de carousel "Echt werk". Alles stopt buiten beeld en in een verborgen tabblad. */
(function () {
  'use strict';
  var rust = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function $$(s, el) { return [].slice.call((el || document).querySelectorAll(s)); }
  function kijk(el, f) {
    if (!('IntersectionObserver' in window)) { f(true); return; }
    new IntersectionObserver(function (l) { f(l[l.length - 1].isIntersecting); }, { rootMargin: '80px 0px' }).observe(el);
  }
  function maakKnop(el, f, druk) {
    el.setAttribute('role', 'button'); el.tabIndex = 0;
    if (druk) el.setAttribute('aria-pressed', 'false');
    el.addEventListener('click', function () { f(false); });
    el.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); f(true); }
    });
  }

  /* ================================================================ 1. de reuzengsm */
  (function () {
    var fig = document.querySelector('[data-gsm]');
    var hero = document.querySelector('[data-hero]');
    if (!fig || !hero) return;
    var eerste = hero.querySelector('.wf-eerste');
    var buhne = fig.querySelector('.wf-buhne');
    var gsm = fig.querySelector('.wf-gsm');
    var glans = fig.querySelector('.wf-glans');
    var demo = fig.querySelector('[data-demo]');
    var knop = demo.querySelector('[data-d-knop]');
    var dagen = $$('[data-d-dag]', demo), uren = $$('[data-d-uur]', demo);
    var blad = demo.querySelector('.wf-d-blad'), toast = demo.querySelector('.wf-d-toast');
    var opnieuw = demo.querySelector('[data-d-opnieuw]'), dim = demo.querySelector('[data-d-dicht]');
    var duim = demo.querySelector('.wf-d-duim'), leesEl = demo.querySelector('[data-d-lees]');
    var wanneerEl = demo.querySelector('[data-wanneer]'), sjabloon = wanneerEl.getAttribute('data-wanneer');
    var stappen = $$('.wf-leg-stap', fig);
    var bed = hero.querySelector('.wf-bediening');
    var pauze = bed.querySelector('.wf-pauze');
    var gepauzeerd = false, inBeeld = true, zelf = false, dag = 1, uur = 1, stap = 'klaar';

    // ---------------------------------------------------------------- de demo: standen
    function zet(s) {
      stap = s;
      demo.setAttribute('data-stap', s);
      blad.inert = s === 'rust';
      toast.inert = s !== 'klaar';
      hero.classList.toggle('is-klaar', s === 'klaar');
      var n = s === 'rust' ? 0 : s === 'kies' ? 1 : 2;
      stappen.forEach(function (li, i) { li.classList.toggle('is-nu', i === n); });
    }
    function schrijfWanneer() {
      if (uur < 0) return;
      wanneerEl.textContent = sjabloon.replace('{dag}', dagen[dag].getAttribute('data-d-dag')).replace('{uur}', uren[uur].textContent);
    }
    function kiesDag(i) {
      dag = i;
      dagen.forEach(function (d, j) { d.classList.toggle('is-aan', j === i); d.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
      schrijfWanneer();
    }
    function kiesUur(i) {
      uur = i;
      uren.forEach(function (u, j) { u.classList.toggle('is-aan', j === i); u.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
      schrijfWanneer();
    }
    function lees(t) { leesEl.textContent = ''; setTimeout(function () { leesEl.textContent = t; }, 60); }

    // ---------------------------------------------------------------- de duim (schermeenheden van 390 x 844)
    var WEG = [440, 920], KNOP = [252, 498], OPZIJ = [322, 772];
    function UUR(i) { return [20 + (i % 3) * 120 + 55 + 4, 588 + 130 + Math.floor(i / 3) * 54 + 24]; }
    function duimNaar(p) { duim.style.setProperty('--dx', p[0]); duim.style.setProperty('--dy', p[1]); duim.classList.add('is-zien'); }
    function duimWeg() { duim.style.setProperty('--dx', WEG[0]); duim.style.setProperty('--dy', WEG[1]); duim.classList.remove('is-zien'); }
    function druk(el) {
      duim.classList.remove('is-druk'); void duim.offsetWidth; duim.classList.add('is-druk');
      if (el) el.classList.add('is-druk');
      setTimeout(function () { duim.classList.remove('is-druk'); if (el) el.classList.remove('is-druk'); }, 240);
    }

    // ---------------------------------------------------------------- de lus: traag, en alleen als niemand zelf tikt
    var LUS = [
      [900, function () { duimNaar(KNOP); }],
      [1050, function () { druk(knop); }],
      [280, function () { zet('kies'); duimNaar(OPZIJ); }],
      [1300, function () { duimNaar(UUR(1)); }],
      [1000, function () { druk(uren[1]); }],
      [200, function () { kiesUur(1); }],
      [650, function () { zet('klaar'); duimWeg(); }],
      [4600, function () { zet('rust'); kiesUur(-1); }],
      [1500, null]
    ];
    var li = 0, timer = 0;
    function kan() { return !rust && !gepauzeerd && !zelf && inBeeld && !document.hidden; }
    function plan() {
      clearTimeout(timer);
      if (!kan()) return;
      timer = setTimeout(function () {
        var f = LUS[li][1]; li = (li + 1) % LUS.length;
        if (f) f();
        plan();
      }, LUS[li][0]);
    }
    function begin() { zet('rust'); kiesDag(1); kiesUur(-1); duimWeg(); li = 0; }

    // ---------------------------------------------------------------- zelf tikken
    function neemOver() {
      if (zelf) return;
      zelf = true; clearTimeout(timer); duimWeg();
      zetPauze(true);
    }
    maakKnop(knop, function (toets) {
      neemOver(); kiesUur(-1); zet('kies'); lees(demo.getAttribute('data-lees-kies'));
      if (toets) setTimeout(function () { uren[0].focus(); }, 60);
    });
    dagen.forEach(function (d, i) { maakKnop(d, function () { neemOver(); kiesDag(i); }, true); });
    uren.forEach(function (u, i) {
      maakKnop(u, function (toets) {
        neemOver(); kiesUur(i); zet('klaar');
        lees(demo.getAttribute('data-lees-ok').replace('{wanneer}', wanneerEl.textContent));
        if (toets) setTimeout(function () { opnieuw.focus(); }, 60);
      }, true);
    });
    opnieuw.hidden = false;
    maakKnop(opnieuw, function (toets) { neemOver(); zet('rust'); kiesUur(-1); if (toets) knop.focus(); });
    dim.addEventListener('click', function () { if (stap !== 'rust') { neemOver(); zet('rust'); kiesUur(-1); } });
    demo.classList.add('is-live');
    fig.classList.add('is-live');

    // ---------------------------------------------------------------- de pose van de gsm (zelfde rust als in de CSS)
    var BASIS = { rx: 5, ry: -16, rz: 2, ty: 0, tz: 0 };
    var KEYS = ['rx', 'ry', 'rz', 'ty', 'tz'];
    var x = {}, v = {};
    KEYS.forEach(function (k) { x[k] = BASIS[k]; v[k] = 0; });
    var px = 0, py = 0, sleep = 0, sleept = false, loopt = false, laatst = 0, start = 0;
    function schrijf() {
      gsm.style.transform = 'translate3d(0,' + x.ty.toFixed(2) + 'px,' + x.tz.toFixed(1) + 'px) rotateX(' + x.rx.toFixed(3) +
        'deg) rotateY(' + x.ry.toFixed(3) + 'deg) rotateZ(' + x.rz.toFixed(3) + 'deg)';
      glans.style.transform = 'translateX(' + ((x.ry - BASIS.ry) * -7).toFixed(1) + 'px)';
    }
    function doel(t) {
      var d = { rx: BASIS.rx - py * 7, ry: BASIS.ry + px * 13 + sleep, rz: BASIS.rz + px * 1.2, ty: 0, tz: 0 };
      if (!gepauzeerd) {
        var s = (t - start) / 1000;
        d.ry += Math.sin(s * 2 * Math.PI / 8.3) * 2.6;
        d.rx += Math.sin(s * 2 * Math.PI / 10.1 + 1) * 1.4;
        d.rz += Math.sin(s * 2 * Math.PI / 12.7) * 0.6;
        d.ty += Math.sin(s * 2 * Math.PI / 6.7) * 7;
      }
      return d;
    }
    function frame(t) {
      if (!loopt) return;
      var dt = Math.min(0.05, (t - (laatst || t)) / 1000) || 0.016;
      laatst = t;
      var d = doel(t), stil = true;
      KEYS.forEach(function (k) {
        v[k] += (d[k] - x[k]) * (k === 'ty' || k === 'tz' ? 60 : 80) * dt;
        v[k] *= Math.pow(0.0009, dt);
        x[k] += v[k] * dt;
        if (Math.abs(d[k] - x[k]) > 0.02 || Math.abs(v[k]) > 0.02) stil = false;
      });
      schrijf();
      if (stil && gepauzeerd && !sleept) { loopt = false; return; }
      requestAnimationFrame(frame);
    }
    function wek() {
      if (rust || loopt || !inBeeld || document.hidden) return;
      loopt = true; laatst = 0;
      requestAnimationFrame(frame);
    }

    // ---------------------------------------------------------------- pauze (de lus en het zweven)
    function zetPauze(p) {
      gepauzeerd = p;
      pauze.setAttribute('aria-pressed', p ? 'true' : 'false');
      pauze.querySelector('.wf-pauze-t').textContent = pauze.getAttribute(p ? 'data-speel' : 'data-pauze');
    }
    bed.hidden = false;
    if (rust) pauze.hidden = true;
    pauze.addEventListener('click', function () {
      zetPauze(!gepauzeerd);
      if (!gepauzeerd && zelf) { zelf = false; begin(); }
      plan(); wek();
    });

    // ---------------------------------------------------------------- muis en slepen
    if (!rust) {
      eerste.addEventListener('pointermove', function (e) {
        if (e.pointerType !== 'mouse') return;
        var b = eerste.getBoundingClientRect();
        px = Math.max(-1, Math.min(1, ((e.clientX - b.left) / b.width - 0.6) * 2.2));
        py = Math.max(-1, Math.min(1, ((e.clientY - b.top) / b.height - 0.5) * 2));
        wek();
      });
      eerste.addEventListener('pointerleave', function () { px = 0; py = 0; });
      var x0 = null, y0 = 0;
      buhne.addEventListener('pointerdown', function (e) {
        if (e.isPrimary === false || e.button > 0) return;
        x0 = e.clientX; y0 = e.clientY; sleept = false;
      });
      buhne.addEventListener('pointermove', function (e) {
        if (x0 === null) return;
        var dx = e.clientX - x0, dy = e.clientY - y0;
        if (!sleept && Math.abs(dx) > 10 && Math.abs(dx) > Math.abs(dy)) {
          sleept = true;
          try { buhne.setPointerCapture(e.pointerId); } catch (er) {}
        }
        if (sleept) { sleep = Math.max(-40, Math.min(40, dx * 0.16)); wek(); }
      });
      var los = function () { x0 = null; sleep = 0; setTimeout(function () { sleept = false; }, 0); };
      buhne.addEventListener('pointerup', los);
      buhne.addEventListener('pointercancel', los);
      buhne.addEventListener('dragstart', function (e) { e.preventDefault(); });
    }

    // ---------------------------------------------------------------- alleen lopen als het eerste scherm in beeld is
    kijk(eerste, function (on) { inBeeld = on; if (on) { wek(); plan(); } else { loopt = false; clearTimeout(timer); } });
    document.addEventListener('visibilitychange', function () {
      if (document.hidden) { loopt = false; clearTimeout(timer); } else { wek(); plan(); }
    });
    var scrollT = 0;
    window.addEventListener('scroll', function () {
      if (loopt) loopt = false;
      clearTimeout(scrollT);
      scrollT = setTimeout(wek, 220);
    }, { passive: true });

    // ---------------------------------------------------------------- de start: de gsm komt in de hand, de lus begint
    if (rust) { zet('klaar'); kiesDag(1); kiesUur(1); return; }
    begin();
    x.rx = 20; x.ry = -44; x.rz = 8; x.ty = 130; x.tz = -400;
    schrijf();
    start = performance.now();
    wek();
    plan();
  })();

  /* ================================================================ 2. echt werk: de carousel
     Traag en eindeloos naar links (een kopie van de kaarten maakt de lus). Stil bij muis of focus, buiten beeld, in een
     verborgen tabblad en met de pauzeknop. Slepen met de muis, vegen met de vinger; een sleep is geen klik.
     Minder beweging of geen JS: een gewone rij om zelf te scrollen. */
  (function () {
    var sec = document.querySelector('[data-car]');
    var baan = sec && sec.querySelector('[data-car-baan]'), rij = baan && baan.querySelector('[data-car-rij]');
    if (!rij || rust) return;
    var orig = $$('.wf-car-kaart', rij);
    if (orig.length < 2) return;
    orig.forEach(function (k) {
      var c = k.cloneNode(true);
      c.setAttribute('aria-hidden', 'true'); c.setAttribute('inert', '');
      $$('a', c).forEach(function (a) { a.tabIndex = -1; });
      $$('img', c).forEach(function (im) { im.alt = ''; });
      $$('h3', c).forEach(function (h) { var d = document.createElement('div'); d.className = h.className; d.innerHTML = h.innerHTML; h.parentNode.replaceChild(d, h); });
      rij.appendChild(c);
    });
    sec.classList.add('is-live');
    baan.removeAttribute('tabindex');
    var knop = sec.querySelector('.wf-car-pauze');
    var SNEL = 0.03;                       // px per ms: ongeveer 30 px per seconde
    var pos = 0, set = 0, raf = 0, last = 0, vis = false, shown = !document.hidden;
    var hover = false, focus = false, stil = false, sleep = null, rustTot = 0, vx = 0;
    function maat() { var l = orig[orig.length - 1]; set = l.offsetLeft + l.offsetWidth - orig[0].offsetLeft + parseFloat(getComputedStyle(rij).columnGap || 0); }
    function norm() { if (set > 0) { while (pos <= -set) pos += set; while (pos > 0) pos -= set; } }
    function zet() { norm(); rij.style.transform = 'translate3d(' + pos.toFixed(2) + 'px,0,0)'; }
    function loopt() { return vis && shown; }
    function frame(ts) {
      raf = 0;
      if (!loopt()) { last = 0; return; }
      var dt = last ? Math.min(64, ts - last) : 16; last = ts;
      if (!sleep) {
        if (Math.abs(vx) > 0.01) { pos += vx * dt; vx *= Math.pow(0.94, dt / 16); }
        else if (!hover && !focus && !stil && ts > rustTot) pos -= SNEL * dt;
        zet();
      }
      raf = requestAnimationFrame(frame);
    }
    function startLus() { if (!raf && loopt()) { last = 0; raf = requestAnimationFrame(frame); } }
    knop.hidden = false;
    knop.addEventListener('click', function () {
      stil = !stil;
      knop.setAttribute('aria-pressed', stil ? 'true' : 'false');
      knop.querySelector('.wf-pauze-t').textContent = knop.getAttribute(stil ? 'data-speel' : 'data-pauze');
    });
    baan.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') hover = true; });
    baan.addEventListener('pointerleave', function () { hover = false; });
    baan.addEventListener('focusin', function (e) {
      focus = true;
      var k = e.target.closest && e.target.closest('.wf-car-kaart'); if (!k) return;
      var r = k.getBoundingClientRect(), b = baan.getBoundingClientRect();
      if (r.left < b.left + 24) pos += b.left + 24 - r.left; else if (r.right > b.right - 24) pos -= r.right - (b.right - 24);
      baan.scrollLeft = 0; zet();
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
      sleep = null; rustTot = performance.now() + 1800;
      if (bewogen) setTimeout(function () { baan.classList.remove('is-slepen'); }, 0); else vx = 0;
      vx = Math.max(-2.5, Math.min(2.5, vx));
    }
    baan.addEventListener('pointerup', los);
    baan.addEventListener('pointercancel', los);
    baan.addEventListener('click', function (e) { if (bewogen) { e.preventDefault(); e.stopPropagation(); bewogen = false; } }, true);
    baan.addEventListener('wheel', function (e) {
      var d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : (e.shiftKey ? e.deltaY : 0);
      if (!d) return;
      e.preventDefault(); pos -= d; rustTot = performance.now() + 1800; zet();
    }, { passive: false });
    maat(); zet();
    var rt = 0;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { maat(); zet(); }, 150); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { maat(); zet(); });
    kijk(baan, function (on) { vis = on; startLus(); });
    document.addEventListener('visibilitychange', function () { shown = !document.hidden; startLus(); });
  })();
})();
