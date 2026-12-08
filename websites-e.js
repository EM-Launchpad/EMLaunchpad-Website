/* Websites, ontwerp E "Op elk scherm".
   1. Het toestel in de hero: een voorbeeldsite van "Jouw zaak" (echte HTML, container queries) die je met de greep,
      door te vegen of met de knoppen Computer / Tablet / Gsm van breedte verandert. Zonder interactie wisselt ze traag
      tussen de drie formaten (pauzeknop; stil buiten beeld, in een verborgen tabblad en bij minder beweging).
      Alles wat in de voorbeeldsite van plaats verandert, glijdt er via een transform naartoe, nooit meer dan ~2 px per
      beeld: zo herschikt de site zich zichtbaar en verspringt er niets (CLS 0).
   2. De carousel "Echt werk": schuift traag en eindeloos naar links (een kopie van de kaarten, aria-hidden en inert,
      maakt de lus), staat stil bij muis of focus, slepen en vegen, pauzeknop. Beelden pas na `load` en als de strip
      in de buurt komt. Minder beweging of geen JS: een gewone rij om zelf te scrollen. */
(function () {
  'use strict';
  var doc = document;
  doc.documentElement.classList.add('is-js');
  var rust = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var shown = doc.visibilityState !== 'hidden';
  var luisteraars = [];
  doc.addEventListener('visibilitychange', function () {
    shown = doc.visibilityState !== 'hidden';
    luisteraars.forEach(function (f) { f(); });
  });
  function $$(s, el) { return [].slice.call((el || doc).querySelectorAll(s)); }
  function kijk(el, f, marge) {
    if (!('IntersectionObserver' in window)) { f(true); return; }
    new IntersectionObserver(function (e) { f(e[e.length - 1].isIntersecting); }, { rootMargin: marge || '0px' }).observe(el);
  }
  function knopTekst(b, gepauzeerd) {
    b.setAttribute('aria-pressed', gepauzeerd ? 'true' : 'false');
    b.querySelector('span').textContent = b.getAttribute(gepauzeerd ? 'data-speel' : 'data-pauze');
  }
  function klem(v, a, b) { return v < a ? a : v > b ? b : v; }

  /* ---------------------------------------------------------------- 1. het toestel */
  (function () {
    var hero = doc.querySelector('[data-hero]');
    if (!hero) return;
    var podium = hero.querySelector('[data-podium]'), ruimte = podium.querySelector('[data-ruimte]');
    var draai = podium.querySelector('[data-draai]'), site = podium.querySelector('[data-site]');
    var greep = podium.querySelector('[data-greep]'), bed = podium.querySelector('[data-bediening]');
    var knoppen = $$('[data-p]', bed), pauze = bed.querySelector('.we-pauze');
    var namen = knoppen.map(function (b) { return b.textContent; });
    var blokken = [].slice.call(site.children).map(function (el) { return { el: el, x: 0, y: 0, ox: 0, oy: 0, aan: false, fase: 0, op: 1 }; });
    // de drie formaten: totale maat van het toestel, in px van de voorbeeldsite (met de rand)
    var F = [[1280, 800], [860, 1120], [410, 860]];
    var p = 0, s = 0.5, aw = 0, ah = 0, marge = 52, f = 0;
    var toets = -1e4, eerste = true, kort = true, auto = !rust, gepauzeerd = false, zicht = true, raf = 0, glijdt = false, direct = false;
    var fase = 0, faseT = 0, van = 0;
    var anim = null;                        // {van, naar, t0, duur}
    var sleep = null;                       // {soort, x0, y0, d0, bewogen, id}
    var tilt = { x: 0, y: 0, tx: 0, ty: 0 };
    // autoplay: [doel, duur van de beweging, daarna stilstaan]
    var REEKS = [[0, 0, 2600], [1, 2400, 2800], [2, 2400, 3400], [0, 3000, 0]];

    function wh(q) {
      var i = Math.min(1, Math.floor(q)), t = q - i;
      return [F[i][0] + (F[i + 1][0] - F[i][0]) * t, F[i][1] + (F[i + 1][1] - F[i][1]) * t];
    }
    function schaal(q) { var m = wh(q); return Math.min(aw / m[0], ah / m[1]); }
    function breed(q) { return wh(q)[0] * schaal(q); }
    function pVoorBreedte(d) {             // breed() daalt van p = 0 naar p = 2
      var lo = 0, hi = 2;
      if (d >= breed(0)) return 0;
      if (d <= breed(2)) return 2;
      for (var k = 0; k < 24; k++) { var m = (lo + hi) / 2; if (breed(m) > d) lo = m; else hi = m; }
      return (lo + hi) / 2;
    }
    function maat() {
      var smal = ruimte.clientWidth < 560;
      marge = smal ? 8 : 30;
      aw = Math.max(120, ruimte.clientWidth - 2 * marge);
      ah = Math.max(160, ruimte.clientHeight - 34 - 28);
      podium.classList.toggle('is-smal', smal);
    }

    // de voorbeeldsite: elk blok glijdt naar zijn nieuwe plaats (hoogstens ~1,8 px per beeld, rekening houdend met de schaal);
    // moet een blok ver weg (een ander formaat), dan vervaagt het, springt het onzichtbaar en komt het terug
    // Tijdens een sleep (knop of vinger ingedrukt) en vlak na een toets telt Chrome verschuivingen als invoer van de
    // bezoeker (hadRecentInput): dan volgt de site meteen, zoals een browservenster dat je groter of kleiner trekt.
    function schuif() {
      var cap = 1.8 / s, ver = 36 / s, bezig = false;
      if ((sleep && sleep.bewogen) || performance.now() - toets < 400) direct = true;
      blokken.forEach(function (b) {
        var el = b.el;
        if (!el.offsetParent) { b.aan = false; b.ox = b.oy = 0; b.fase = 0; b.op = 1; el.style.opacity = ''; return; }
        var nx = el.offsetLeft, ny = el.offsetTop;
        if (direct) { b.aan = true; b.ox = b.oy = 0; b.fase = 0; b.op = 1; }
        else if (!b.aan) { b.aan = true; b.ox = b.oy = 0; b.fase = eerste ? 0 : 3; b.op = eerste ? 1 : 0; }
        else { b.ox += b.x - nx; b.oy += b.y - ny; }
        b.x = nx; b.y = ny;
        if (!b.fase && Math.max(Math.abs(b.ox), Math.abs(b.oy)) > ver) b.fase = 1;
        if (b.fase === 1) {                 // vervagen op de oude plaats
          b.op -= 0.2;
          if (b.op <= 0) { b.op = 0; b.fase = 2; }
        } else if (b.fase === 2) {          // onzichtbaar: bijna naar de nieuwe plaats springen
          b.ox *= 0.18; b.oy *= 0.18; b.fase = 3;
        } else {
          if (b.fase === 3) { b.op += 0.09; if (b.op >= 1) { b.op = 1; b.fase = 0; } }
          b.ox = naarNul(b.ox, cap); b.oy = naarNul(b.oy, cap);
        }
        if (b.ox || b.oy || b.fase) bezig = true;
        el.style.transform = (b.ox || b.oy) ? 'translate(' + b.ox.toFixed(2) + 'px,' + b.oy.toFixed(2) + 'px)' : '';
        el.style.opacity = b.op < 1 ? b.op.toFixed(3) : '';
      });
      direct = false; eerste = false;
      return bezig;
    }
    function naarNul(v, cap) {
      var a = Math.abs(v);
      if (a < 0.05) return 0;
      var st = Math.min(a, cap, Math.max(cap * 0.12, a * 0.14));
      return v > 0 ? v - st : v + st;
    }

    function zet() {
      var m = wh(p);
      s = Math.min(aw / m[0], ah / m[1]);
      var st = draai.style;
      st.setProperty('--w', m[0].toFixed(2));
      st.setProperty('--h', m[1].toFixed(2));
      st.setProperty('--s', s.toFixed(5));
      st.setProperty('--dy', ((ah - m[1] * s) * 0.42).toFixed(2) + 'px');   // laag toestel: iets lager, in het midden
      if (!rust) {
        var basis = podium.classList.contains('is-smal') ? 5 : 9;
        st.setProperty('--ry', (basis + p * 2 + tilt.x * 5).toFixed(3) + 'deg');
        st.setProperty('--rx', (3 - tilt.y * 3).toFixed(3) + 'deg');
      }
      var nf = Math.round(p);
      if (nf !== f || podium.getAttribute('data-f') === null) {
        f = nf; podium.setAttribute('data-f', String(f));
        knoppen.forEach(function (b, i) { b.setAttribute('aria-pressed', i === f ? 'true' : 'false'); });
        greep.setAttribute('aria-valuetext', namen[f]);
      }
      greep.setAttribute('aria-valuenow', String(Math.round((2 - p) * 50)));
      glijdt = schuif();
    }

    function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
    function loopt() {
      if (!zicht || !shown) return false;
      return (auto && !gepauzeerd) || !!anim || !!sleep || glijdt || Math.abs(tilt.x - tilt.tx) + Math.abs(tilt.y - tilt.ty) > 0.002;
    }
    function frame(ts) {
      raf = 0;
      if (!loopt()) return;
      if (anim) {
        var t = Math.min(1, (ts - anim.t0) / anim.duur);
        p = anim.van + (anim.naar - anim.van) * ease(t);
        if (t >= 1) anim = null;
      } else if (auto && !gepauzeerd && !sleep) {
        if (!faseT) { faseT = kort ? ts - 1200 : ts; kort = false; }
        var r = REEKS[fase], e = ts - faseT;
        if (r[1] && e < r[1]) p = van + (r[0] - van) * ease(e / r[1]);
        else {
          p = r[0];
          if (e >= r[1] + r[2]) { fase = (fase + 1) % REEKS.length; faseT = ts; van = p; }
        }
      }
      if (!rust) { tilt.x += (tilt.tx - tilt.x) * 0.08; tilt.y += (tilt.ty - tilt.y) * 0.08; }
      zet();
      raf = requestAnimationFrame(frame);
    }
    function start() { if (!raf && loopt()) raf = requestAnimationFrame(frame); }
    // na een pauze door het tabblad of buiten beeld: de lopende beweging hervat vanaf waar het toestel staat
    function hervat() { faseT = 0; van = p; }
    luisteraars.push(function () { hervat(); start(); });

    // de bezoeker neemt het over: de autoplay stopt (de pauzeknop toont dan "Speel af")
    function overnemen() {
      if (auto && !gepauzeerd) { gepauzeerd = true; knopTekst(pauze, true); }
    }
    function gaNaar(q) {
      overnemen();
      if (rust) { p = q; direct = true; anim = null; zet(); return; }
      anim = { van: p, naar: q, t0: performance.now(), duur: 500 + Math.abs(q - p) * 450 };
      start();
    }
    knoppen.forEach(function (b) {
      b.addEventListener('click', function () { gaNaar(+b.getAttribute('data-p')); });
    });
    pauze.addEventListener('click', function () {
      gepauzeerd = !gepauzeerd;
      knopTekst(pauze, gepauzeerd);
      if (!gepauzeerd) {                    // verder vanaf waar het toestel nu staat
        auto = true; faseT = 0; van = p;
        fase = p > 1.5 ? 3 : p > 0.5 ? 2 : 1;
        start();
      }
    });

    // slepen: aan de greep (de rand volgt de vinger) of horizontaal vegen over het toestel
    function neer(e, soort) {
      if (e.button) return;
      sleep = { soort: soort, x0: e.clientX, y0: e.clientY, d0: breed(p), bewogen: soort === 'greep', id: e.pointerId };
      if (soort === 'greep') {
        overnemen(); anim = null;
        try { greep.setPointerCapture(e.pointerId); } catch (er) {}
        greep.classList.add('is-vast');
        e.preventDefault();
        start();
      }
    }
    greep.addEventListener('pointerdown', function (e) { e.stopPropagation(); neer(e, 'greep'); });
    ruimte.addEventListener('pointerdown', function (e) { neer(e, 'veeg'); });
    function beweeg(e) {
      if (e.pointerType === 'mouse' && !sleep) {
        var r = hero.getBoundingClientRect();
        tilt.tx = klem((e.clientX - r.left) / r.width * 2 - 1, -1, 1);
        tilt.ty = klem((e.clientY - r.top) / r.height * 2 - 1, -1, 1);
        start();
      }
      if (!sleep || e.pointerId !== sleep.id) return;
      var dx = e.clientX - sleep.x0;
      if (!sleep.bewogen) {
        if (Math.abs(dx) < 6) return;
        if (Math.abs(e.clientY - sleep.y0) > Math.abs(dx)) { sleep = null; return; }   // verticaal: de pagina scrolt
        sleep.bewogen = true; overnemen(); anim = null;
        ruimte.classList.add('is-sleep');
        try { ruimte.setPointerCapture(e.pointerId); } catch (er) {}
      }
      p = pVoorBreedte(sleep.d0 + dx * (sleep.soort === 'greep' ? 2 : 1.6));
      start();
    }
    function los() {
      if (!sleep) return;
      sleep = null;
      greep.classList.remove('is-vast'); ruimte.classList.remove('is-sleep');
    }
    hero.addEventListener('pointermove', beweeg);
    hero.addEventListener('pointerleave', function () { tilt.tx = tilt.ty = 0; start(); });
    window.addEventListener('pointerup', los);
    window.addEventListener('pointercancel', los);

    // toetsenbord op de greep (role=slider): pijlen, Page Up/Down per formaat, Home/End
    greep.addEventListener('keydown', function (e) {
      var q = p, k = e.key;
      if (k === 'ArrowLeft' || k === 'ArrowDown') q = p + 0.1;
      else if (k === 'ArrowRight' || k === 'ArrowUp') q = p - 0.1;
      else if (k === 'PageDown') q = Math.floor(p + 1.01);
      else if (k === 'PageUp') q = Math.ceil(p - 1.01);
      else if (k === 'Home') q = 2;
      else if (k === 'End') q = 0;
      else return;
      e.preventDefault();
      q = klem(Math.round(q * 100) / 100, 0, 2);
      overnemen(); anim = null; p = q; toets = performance.now();
      zet(); start();
    });

    // tonen wat zonder JS niets doet; de bediening houdt haar plaats (geen verspringen)
    greep.hidden = false;
    bed.hidden = false;
    if (rust) { pauze.hidden = true; auto = false; }
    maat(); zet();
    var rt = 0;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { maat(); direct = true; zet(); start(); }, 120); });
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(function () { zet(); start(); });
    kijk(hero, function (on) { zicht = on; if (on) hervat(); start(); });
  })();

  /* ---------------------------------------------------------------- 2. de carousel "Echt werk" */
  (function () {
    var sec = doc.querySelector('[data-car]');
    if (!sec) return;
    var baan = sec.querySelector('[data-baan]'), rij = sec.querySelector('[data-rij]'), knop = sec.querySelector('.we-car-pauze');
    var orig = $$('.we-kaart', rij);

    // beelden: pas na `load` en als de strip in de buurt komt (zo blijven ze buiten het budget van het eerste scherm)
    var geladen = doc.readyState === 'complete', dichtbij = false, klaar = false;
    function laad() {
      if (klaar || !geladen || !dichtbij) return;
      klaar = true;
      $$('img[data-src]', rij).forEach(function (im) {
        im.onload = im.onerror = function () { im.removeAttribute('data-src'); };
        if (im.getAttribute('data-alt') !== null) { im.alt = im.getAttribute('data-alt'); im.removeAttribute('data-alt'); }
        im.src = im.getAttribute('data-src');
      });
    }
    if (!geladen) window.addEventListener('load', function () { geladen = true; laad(); });
    kijk(sec, function (on) { if (on) { dichtbij = true; laad(); } }, '0px 0px 300px 0px');

    if (rust || orig.length < 2) return;
    // de kopie voor de lus: niet voor schermlezers, niet bereikbaar met tab, geen tweede reeks koppen
    orig.forEach(function (k) {
      var c = k.cloneNode(true);
      c.setAttribute('aria-hidden', 'true'); c.setAttribute('inert', '');
      $$('a', c).forEach(function (a) { a.setAttribute('tabindex', '-1'); });
      $$('img', c).forEach(function (im) { im.alt = ''; im.removeAttribute('data-alt'); });
      $$('noscript', c).forEach(function (n) { n.parentNode.removeChild(n); });
      $$('h3', c).forEach(function (h) { var d = doc.createElement('div'); d.className = h.className; d.innerHTML = h.innerHTML; h.parentNode.replaceChild(d, h); });
      rij.appendChild(c);
    });
    if (klaar) $$('img[data-src]', rij).forEach(function (im) { im.src = im.getAttribute('data-src'); im.onload = function () { im.removeAttribute('data-src'); }; });
    sec.classList.add('is-live');
    knop.hidden = false;
    var SNEL = 0.028;                      // px per ms
    var pos = 0, set = 0, raf = 0, last = 0, zicht = false, gepauzeerd = false;
    var hover = false, focus = false, sleep = null, rustTot = 0, vx = 0;
    function maat() {
      var l = orig[orig.length - 1];
      set = l.offsetLeft + l.offsetWidth - orig[0].offsetLeft + parseFloat(getComputedStyle(rij).columnGap || 16);
    }
    function norm() { if (set > 0) { while (pos <= -set) pos += set; while (pos > 0) pos -= set; } }
    function zet() { norm(); rij.style.transform = 'translate3d(' + pos.toFixed(2) + 'px,0,0)'; }
    function loopt() { return zicht && shown; }
    function frame(ts) {
      raf = 0;
      if (!loopt()) { last = 0; return; }
      var dt = last ? Math.min(64, ts - last) : 16; last = ts;
      if (!sleep) {
        if (Math.abs(vx) > 0.01) { pos += vx * dt; vx *= Math.pow(0.94, dt / 16); }
        else if (!hover && !focus && !gepauzeerd && ts > rustTot) pos -= SNEL * dt;
        else if (gepauzeerd || hover || focus) { zet(); last = 0; return; }
        zet();
      }
      raf = requestAnimationFrame(frame);
    }
    function start() { if (!raf && loopt()) { last = 0; raf = requestAnimationFrame(frame); } }
    knop.addEventListener('click', function () { gepauzeerd = !gepauzeerd; knopTekst(knop, gepauzeerd); start(); });
    baan.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') hover = true; });
    baan.addEventListener('pointerleave', function () { hover = false; start(); });
    baan.addEventListener('focusin', function (e) {
      focus = true;
      var k = e.target.closest && e.target.closest('.we-kaart'); if (!k) return;
      var r = k.getBoundingClientRect(), b = baan.getBoundingClientRect();
      if (r.left < b.left + 24) pos += b.left + 24 - r.left; else if (r.right > b.right - 24) pos -= r.right - (b.right - 24);
      zet();
    });
    baan.addEventListener('focusout', function () { focus = false; start(); });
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
      vx = klem(vx, -2.5, 2.5);
      start();
    }
    baan.addEventListener('pointerup', los);
    baan.addEventListener('pointercancel', los);
    baan.addEventListener('click', function (e) { if (bewogen) { e.preventDefault(); e.stopPropagation(); bewogen = false; } }, true);
    baan.addEventListener('wheel', function (e) {
      var d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : (e.shiftKey ? e.deltaY : 0);
      if (!d) return;
      e.preventDefault(); pos -= d; rustTot = performance.now() + 1800; zet(); start();
    }, { passive: false });
    maat(); zet();
    var rt = 0;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { maat(); zet(); }, 150); });
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(function () { maat(); zet(); });
    kijk(baan, function (on) { zicht = on; start(); });
    luisteraars.push(start);
  })();
})();
