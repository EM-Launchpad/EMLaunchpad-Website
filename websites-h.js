/* Websites, ontwerp H: "Jouw naam, groot" (ronde 3).
   1. Het eerste scherm: de naam van jouw zaak over de volle breedte. Zonder interactie wisselt hij traag van sfeer
      (letters en kleurveld, met een veeg van onder naar boven); pauzeerbaar, stil buiten beeld, in een verborgen
      tabblad en bij minder beweging. De bezoeker typt zijn eigen naam (gewoon tekstveld, geen formulier: niets wordt
      verstuurd of bewaard, getoond met textContent) of kiest zelf een sfeer. De naam past zich aan het vlak aan:
      de regelval met de grootste letters wint (gemeten in de DOM), de maat staat in container-eenheden.
      De eerste stand ("Jouw zaak" in Archivo) zet de CSS al op maat; JS raakt hem pas aan als je typt of als hij
      onzichtbaar is (dus geen verschuiving). De lettertypes van de andere sferen laden pas na de load.
   2. De carousel "Echt werk": schuift traag en eindeloos naar links (een kopie van de kaarten maakt de lus, met
      aria-hidden en inert). Stil bij muis of focus, buiten beeld en met de pauzeknop; slepen met de muis, vegen op de
      gsm. Zonder JS of bij minder beweging: een gewone rij om zelf horizontaal te scrollen. */
(function () {
  'use strict';
  var root = document.documentElement;
  root.classList.add('wh-js');
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  var reduce = !!(mq && mq.matches);
  function $(s, c) { return (c || document).querySelector(s); }
  function $$(s, c) { return [].slice.call((c || document).querySelectorAll(s)); }
  function safe(f) { try { f(); } catch (e) { /* een ontwerpfout mag de pagina niet breken */ } }
  function watch(el, cb) {
    if (!('IntersectionObserver' in window)) { cb(true); return; }
    new IntersectionObserver(function (es) { cb(es[es.length - 1].isIntersecting); }, { rootMargin: '60px 0px' }).observe(el);
  }
  function naLoad(f) { if (document.readyState === 'complete') setTimeout(f, 0); else window.addEventListener('load', function () { setTimeout(f, 0); }); }
  function pauzeKnop(knop, uit) {
    knop.setAttribute('aria-pressed', uit ? 'true' : 'false');
    $('.wh-pz-t', knop).textContent = knop.getAttribute(uit ? 'data-speel' : 'data-pauze');
  }

  /* ---------------------------------------------------------------- 1. jouw naam, groot */
  safe(function () {
    var hero = $('.wh-hero'), stage = hero && $('.wh-stage', hero), input = $('#wh-typ');
    if (!stage || !input) return;
    var paneel = $('.wh-paneel', hero), bgs = $('.wh-bgs', hero), pz = $('.wh-pz-hero', hero);
    var sfN = $('[data-sf]', hero), slot = $('[data-slotnaam]');
    var jouw = stage.getAttribute('data-jouw');
    paneel.hidden = false;
    var S = $$('.wh-chip', hero).map(function (c) {
      return { id: c.getAttribute('data-sfeer'), naam: c.textContent, font: c.getAttribute('data-font'), knop: c };
    });
    var actief = $('.wh-naam', stage), reserve = actief.cloneNode(false);
    reserve.className = 'wh-naam is-wacht';
    stage.appendChild(reserve);
    var bgA = $('.wh-bg', bgs), bgB = bgA.cloneNode(false);
    var maat = document.createElement('span');
    maat.className = 'wh-maat';
    stage.appendChild(maat);
    var cur = 0, tekst = jouw, token = 0, tUit = 0, tIn = 0;
    var gepauzeerd = false, inBeeld = true, zichtbaar = !document.hidden, rust = 0, plan = 0, klaar = false;

    // -- lettertypes: per sfeer één keer laden (de @font-face staat in de CSS)
    var geladen = {};
    function fontVan(id) {
      maat.className = 'wh-maat wh-s-' + id;
      var cs = getComputedStyle(maat);
      return cs.fontStyle + ' ' + cs.fontWeight + ' 100px ' + cs.fontFamily;
    }
    function laad(id) {
      if (!geladen[id]) {
        geladen[id] = (document.fonts && document.fonts.load) ? document.fonts.load(fontVan(id), 'Jouw zaak').then(null, function () {}) : Promise.resolve();
      }
      return geladen[id];
    }

    // -- de naam op maat: alle manieren om de woorden over 1 tot 4 regels te verdelen, de grootste letters wint
    function breed(s) { maat.textContent = s; return maat.getBoundingClientRect().width / 100; }
    function verdelingen(n, k) {
      // alle manieren om n woorden in k opeenvolgende groepen te splitsen (n is klein: hoogstens 6 woorden)
      if (k === 1) return [[n]];
      var uit = [];
      for (var i = 1; i <= n - k + 1; i++) verdelingen(n - i, k - 1).forEach(function (r) { uit.push([i].concat(r)); });
      return uit;
    }
    function zet(laag, id, t) {
      var w = t.split(' ');
      if (w.length > 6) w = [w.slice(0, w.length - 5).join(' ')].concat(w.slice(w.length - 5));
      maat.className = 'wh-maat wh-s-' + id;
      var lh = parseFloat(getComputedStyle(maat).getPropertyValue('--lh')) || 1;
      var W = laag.clientWidth || stage.clientWidth, H = stage.clientHeight || 1, cache = {}, best = null;
      for (var k = 1; k <= Math.min(4, w.length); k++) {
        verdelingen(w.length, k).forEach(function (v) {
          var regels = [], i = 0, max = 0;
          v.forEach(function (n) { regels.push(w.slice(i, i + n).join(' ')); i += n; });
          regels.forEach(function (r) { var b = cache[r] || (cache[r] = breed(r)); if (b > max) max = b; });
          var fs = Math.min(W * 0.96 / max, H / (k * lh));
          if (!best || fs > best.fs * 1.01) best = { fs: fs, regels: regels, max: max, k: k, lh: lh };
        });
      }
      laag.textContent = '';
      best.regels.forEach(function (r) {
        var s = document.createElement('span');
        s.className = 'wh-r';
        s.textContent = r;
        laag.appendChild(s);
      });
      laag.style.fontSize = 'min(calc((100cqw - var(--gm) - var(--gr)) * ' + (0.96 / best.max).toFixed(4) + '), calc(100cqh * ' + (1 / (best.k * best.lh)).toFixed(4) + '))';
    }

    // -- wisselen van sfeer
    function label(i) {
      sfN.textContent = S[i].naam + ' · ' + S[i].font;
      S.forEach(function (s, j) { s.knop.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
    }
    function wissel(i, anim) {
      var mijn = ++token;
      return laad(S[i].id).then(function () {
        if (mijn !== token) return;
        clearTimeout(tUit); clearTimeout(tIn);
        var oud = actief, nieuw = reserve, id = S[i].id;
        nieuw.className = 'wh-naam wh-s-' + id + ' is-wacht';
        zet(nieuw, id, tekst);
        oud.className = oud.className.replace(/\s*is-(in|uit)/g, '');
        nieuw.classList.remove('is-wacht');
        // achtergrond: de nieuwe laag komt bovenop en vervaagt erin
        var bgNieuw = bgB, bgOud = bgA;
        bgNieuw.className = 'wh-bg wh-s-' + id + (anim ? ' is-in' : '');
        bgs.appendChild(bgNieuw);
        bgA = bgNieuw; bgB = bgOud;
        if (anim) {
          nieuw.classList.add('is-in');
          oud.classList.add('is-uit');
          tUit = setTimeout(function () { oud.className = 'wh-naam is-wacht'; }, 1300);
          tIn = setTimeout(function () { nieuw.classList.remove('is-in'); bgNieuw.classList.remove('is-in'); }, 1300);
        } else {
          oud.className = 'wh-naam is-wacht';
        }
        actief = nieuw; reserve = oud; cur = i;
        label(i);
      });
    }

    // -- vanzelf wisselen: traag, met pauzeknop; niet bij minder beweging, buiten beeld of in een verborgen tabblad
    function loopt() { return klaar && !reduce && !gepauzeerd && inBeeld && zichtbaar; }
    function plannen(ms) {
      clearTimeout(plan);
      if (!loopt()) return;
      plan = setTimeout(function () {
        if (!loopt()) return;
        var wacht = rust - Date.now();
        if (wacht > 0) { plannen(wacht); return; }
        wissel((cur + 1) % S.length, true).then(function () { plannen(4200); });
      }, ms);
    }
    if (pz) {
      pz.hidden = reduce;
      pz.addEventListener('click', function () {
        gepauzeerd = !gepauzeerd;
        pauzeKnop(pz, gepauzeerd);
        if (!gepauzeerd) plannen(900);
      });
    }
    S.forEach(function (s, i) {
      s.knop.addEventListener('click', function () {
        // zelf gekozen: die sfeer blijft staan tot je weer op afspelen drukt
        if (pz && !reduce) { gepauzeerd = true; pauzeKnop(pz, true); }
        clearTimeout(plan);
        if (i !== cur) wissel(i, !reduce);
      });
    });

    // -- typen: de naam staat meteen groot, de wissel wacht even tot je stopt met typen
    input.addEventListener('input', function () {
      tekst = input.value.replace(/\s+/g, ' ').trim() || jouw;
      zet(actief, S[cur].id, tekst);
      if (slot) slot.textContent = tekst;
      rust = Date.now() + 2600;
    });
    input.addEventListener('keydown', function (e) { if (e.key === 'Enter') input.blur(); });

    var rt = 0;
    window.addEventListener('resize', function () {
      clearTimeout(rt);
      rt = setTimeout(function () { if (actief.style.fontSize) zet(actief, S[cur].id, tekst); }, 150);
    });
    watch(hero, function (on) { inBeeld = on; if (on) plannen(1600); else clearTimeout(plan); });
    document.addEventListener('visibilitychange', function () {
      zichtbaar = !document.hidden;
      if (zichtbaar) plannen(1600); else clearTimeout(plan);
    });
    // pas na de load: lettertypes van de sferen ophalen en de wissel starten
    naLoad(function () {
      klaar = true;
      if (!reduce) S.forEach(function (s) { laad(s.id); });
      plannen(2000);
    });
  });

  /* ---------------------------------------------------------------- 2. de carousel "Echt werk" */
  safe(function () {
    var sec = $('[data-car]'), baan = sec && $('[data-baan]', sec), rij = baan && $('[data-rij]', baan);
    if (!rij || reduce) return;
    var orig = $$('.wh-kaart', rij), pz = $('.wh-pz-car', sec);
    if (orig.length < 2) return;
    orig.forEach(function (k) {
      var c = k.cloneNode(true);
      c.setAttribute('aria-hidden', 'true');
      c.setAttribute('inert', '');
      $$('a', c).forEach(function (a) { a.setAttribute('tabindex', '-1'); });
      $$('img', c).forEach(function (im) { im.alt = ''; });
      $$('[id]', c).forEach(function (e) { e.removeAttribute('id'); });
      $$('h3', c).forEach(function (h) { var d = document.createElement('div'); d.className = h.className; d.innerHTML = h.innerHTML; h.parentNode.replaceChild(d, h); });
      rij.appendChild(c);
    });
    sec.classList.add('is-live');
    baan.removeAttribute('tabindex');
    var SNEL = 0.03;   // px per ms: ongeveer 30 px per seconde
    var pos = 0, set = 0, raf = 0, last = 0, vis = false, shown = !document.hidden;
    var hover = false, focus = false, uit = false, sleep = null, rust = 0, vx = 0;
    function maat() {
      var a = orig[0], z = orig[orig.length - 1];
      set = z.offsetLeft + z.offsetWidth - a.offsetLeft + (parseFloat(getComputedStyle(rij).columnGap) || 0);
    }
    function norm() { if (set > 0) { while (pos <= -set) pos += set; while (pos > 0) pos -= set; } }
    function zet() { norm(); rij.style.transform = 'translate3d(' + pos.toFixed(2) + 'px,0,0)'; }
    function loopt() { return vis && shown; }
    function frame(ts) {
      raf = 0;
      if (!loopt()) { last = 0; return; }
      var dt = last ? Math.min(64, ts - last) : 16;
      last = ts;
      if (!sleep) {
        if (Math.abs(vx) > 0.01) { pos += vx * dt; vx *= Math.pow(0.94, dt / 16); }
        else if (!hover && !focus && !uit && performance.now() > rust) pos -= SNEL * dt;
        zet();
      }
      raf = requestAnimationFrame(frame);
    }
    function start() { if (!raf && loopt()) { last = 0; raf = requestAnimationFrame(frame); } }
    if (pz) {
      pz.hidden = false;
      pz.addEventListener('click', function () { uit = !uit; pauzeKnop(pz, uit); });
    }
    baan.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') hover = true; });
    baan.addEventListener('pointerleave', function () { hover = false; });
    baan.addEventListener('focusin', function (e) {
      focus = true;
      var k = e.target.closest && e.target.closest('.wh-kaart');
      if (!k) return;
      var r = k.getBoundingClientRect(), b = baan.getBoundingClientRect();
      if (r.left < b.left + 24) pos += b.left + 24 - r.left; else if (r.right > b.right - 24) pos -= r.right - (b.right - 24);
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
        bewogen = true;
        baan.classList.add('is-slepen');
        try { baan.setPointerCapture(pid); } catch (er) { /* niet nodig */ }
      }
      var nu = performance.now();
      vx = (e.clientX - lx) / Math.max(1, nu - lt); lx = e.clientX; lt = nu;
      pos = sp + dx;
      zet();
    });
    function los() {
      if (!sleep) return;
      sleep = null;
      rust = performance.now() + 1800;
      if (bewogen) setTimeout(function () { baan.classList.remove('is-slepen'); }, 0); else vx = 0;
      vx = Math.max(-2.5, Math.min(2.5, vx));
    }
    baan.addEventListener('pointerup', los);
    baan.addEventListener('pointercancel', los);
    baan.addEventListener('click', function (e) { if (bewogen) { e.preventDefault(); e.stopPropagation(); bewogen = false; } }, true);
    baan.addEventListener('dragstart', function (e) { e.preventDefault(); });
    baan.addEventListener('wheel', function (e) {
      var d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : (e.shiftKey ? e.deltaY : 0);
      if (!d) return;
      e.preventDefault();
      pos -= d; rust = performance.now() + 1800;
      zet();
    }, { passive: false });
    maat(); zet();
    var rt = 0;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { maat(); zet(); }, 150); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { maat(); zet(); });
    $$('img', rij).forEach(function (im) { if (!im.complete) im.addEventListener('load', function () { maat(); }); });
    watch(baan, function (on) { vis = on; start(); });
    document.addEventListener('visibilitychange', function () { shown = !document.hidden; start(); });
  });
})();
