/* Websites, ontwerp F "In de hand". Eén bewegend object: de grote gsm in het eerste scherm (CSS 3D).
   Hij draait mee met de muis, met slepen op een gsm, en zweeft zacht (pauzeknop). Tikken of vegen wisselt de
   zaak; de kleur van die zaak kleurt het licht. Het scherm zelf scrolt nooit. Zonder JS en met minder beweging
   staat de gsm stil in de eindstand uit de CSS. Alles stopt buiten beeld en in een verborgen tabblad. */
(function () {
  'use strict';
  var fig = document.querySelector('[data-gsm]');
  var hero = document.querySelector('[data-hero]');
  if (!fig || !hero) return;
  var eerste = hero.querySelector('.wf-eerste');
  var buhne = fig.querySelector('.wf-buhne');
  var toestel = fig.querySelector('.wf-toestel');
  var gsm = fig.querySelector('.wf-gsm');
  var scherm = fig.querySelector('.wf-scherm');
  var glans = fig.querySelector('.wf-glans');
  var vak2 = fig.querySelector('.wf-vak-2');
  var pctEl = fig.querySelector('.wf-label-pct');
  var legNaam = fig.querySelector('.wf-leg-naam');
  var legPlaats = fig.querySelector('.wf-leg-plaats');
  var leg2 = fig.querySelector('.wf-leg-2');
  var lees = fig.querySelector('.wf-lees');
  var vers = [].slice.call(fig.querySelectorAll('.wf-ver'));
  var bed = hero.querySelector('.wf-bediening');
  var knoppen = [].slice.call(bed.querySelectorAll('.wf-kies-b'));
  var pauze = bed.querySelector('.wf-pauze');
  var data = knoppen.map(function (b) { return JSON.parse(b.getAttribute('data-m')); });
  var rust = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var SIZES = fig.querySelector('.wf-shot').getAttribute('sizes');
  var nu = 0, beelden = {}, klein = {};

  // ---------------------------------------------------------------- de pose (zelfde rust als in de CSS)
  var BASIS = { rx: 7, ry: -18, rz: 2.5, ty: 0, tz: 0 };
  var KEYS = ['rx', 'ry', 'rz', 'ty', 'tz'];
  var x = {}, v = {};
  KEYS.forEach(function (k) { x[k] = BASIS[k]; v[k] = 0; });
  var px = 0, py = 0, sleep = 0, gepauzeerd = false, inBeeld = true, loopt = false, laatst = 0, start = 0;

  function schrijf() {
    gsm.style.transform = 'translate3d(0,' + x.ty.toFixed(2) + 'px,' + x.tz.toFixed(1) + 'px) rotateX(' + x.rx.toFixed(3) +
      'deg) rotateY(' + x.ry.toFixed(3) + 'deg) rotateZ(' + x.rz.toFixed(3) + 'deg)';
    glans.style.transform = 'translateX(' + ((x.ry - BASIS.ry) * -7).toFixed(1) + 'px)';
  }

  function doel(t) {
    var d = { rx: BASIS.rx - py * 8, ry: BASIS.ry + px * 15 + sleep, rz: BASIS.rz + px * 1.5, ty: 0, tz: 0 };
    if (!gepauzeerd) {
      var s = (t - start) / 1000;
      d.ry += Math.sin(s * 2 * Math.PI / 7.3) * 3.2;
      d.rx += Math.sin(s * 2 * Math.PI / 9.1 + 1) * 1.8;
      d.rz += Math.sin(s * 2 * Math.PI / 11.7) * 0.8;
      d.ty += Math.sin(s * 2 * Math.PI / 6.1) * 9;
    }
    return d;
  }

  function frame(t) {
    if (!loopt) return;
    var dt = Math.min(0.05, (t - (laatst || t)) / 1000) || 0.016;
    laatst = t;
    var d = doel(t), rustig = true;
    KEYS.forEach(function (k) {
      var kracht = k === 'ty' || k === 'tz' ? 70 : 90;
      v[k] += (d[k] - x[k]) * kracht * dt;
      v[k] *= Math.pow(0.0009, dt);           // demping
      x[k] += v[k] * dt;
      if (Math.abs(d[k] - x[k]) > 0.02 || Math.abs(v[k]) > 0.02) rustig = false;
    });
    schrijf();
    if (rustig && gepauzeerd && !sleept) { loopt = false; return; }
    requestAnimationFrame(frame);
  }

  function wek() {
    if (rust || loopt || !inBeeld || document.hidden) return;
    loopt = true; laatst = 0;
    requestAnimationFrame(frame);
  }
  function stop() { loopt = false; }

  // ---------------------------------------------------------------- van zaak wisselen
  function maakBeeld(d) {
    if (beelden[d.id]) return beelden[d.id];
    var img = new Image();
    img.decoding = 'async';
    img.sizes = SIZES;
    img.srcset = d.srcset;
    img.src = d.src;
    img.alt = d.alt;
    img.width = 390; img.height = 844;
    img.className = 'wf-shot';
    img.draggable = false;
    beelden[d.id] = img;
    return img;
  }

  function zetVak(el, k, p) {
    el.style.setProperty(p + 'x', k[0]); el.style.setProperty(p + 'y', k[1]);
    el.style.setProperty(p + 'w', k[2]); el.style.setProperty(p + 'h', k[3]);
  }

  function vulVer() {
    vers.forEach(function (el, j) {
      var d = data[(nu + 1 + j) % data.length];
      var sc = el.querySelector('.wf-ver-scherm');
      var img = klein[d.id];
      if (!img) {
        img = new Image(); img.decoding = 'async'; img.alt = ''; img.width = 390; img.height = 844; img.src = d.klein;
        klein[d.id] = img;
      }
      if (sc.firstChild !== img) { sc.textContent = ''; sc.appendChild(img); }
      el.setAttribute('data-i', (nu + 1 + j) % data.length);
    });
  }

  function toon(i, r) {
    i = (i + data.length) % data.length;
    if (i === nu) return;
    r = r || 1;
    nu = i;
    var d = data[i];
    knoppen.forEach(function (b, j) { b.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
    lees.textContent = d.lees;
    // licht, kader en label wisselen samen met het beeld
    function pasToe() {
      hero.style.setProperty('--licht', d.licht);
      zetVak(fig, d.k, '--');
      if (d.k2) { zetVak(vak2, d.k2, '--k'); vak2.hidden = false; leg2.hidden = false; } else { vak2.hidden = true; leg2.hidden = true; }
      pctEl.textContent = d.pct;
      legNaam.textContent = d.naam;
      legPlaats.textContent = d.plaats;
      if (vers.length && !vers[0].hidden) vulVer();
    }

    var oud = [].slice.call(scherm.querySelectorAll('.wf-shot'));
    var img = maakBeeld(d);
    img.classList.remove('is-in');
    img.style.transform = rust ? '' : 'translateX(' + (r * 100) + '%)';
    scherm.insertBefore(img, scherm.querySelector('.wf-zone'));
    var klaar = function () {
      if (nu !== i) return;
      pasToe();
      if (rust) { oud.forEach(function (o) { if (o !== img && o.parentNode) o.parentNode.removeChild(o); }); return; }
      requestAnimationFrame(function () {
        requestAnimationFrame(function () {
          img.classList.add('is-in'); img.style.transform = 'translateX(0)';
          oud.forEach(function (o) { if (o !== img) { o.classList.add('is-in'); o.style.transform = 'translateX(' + (-r * 100) + '%)'; } });
        });
      });
      setTimeout(function () { oud.forEach(function (o) { if (o !== img && o.parentNode && nu === i) o.parentNode.removeChild(o); }); }, 650);
    };
    if (img.complete && img.naturalWidth) klaar(); else if (img.decode) img.decode().then(klaar, klaar); else img.onload = klaar;
    // de hand draait mee met de veeg
    if (!rust) { v.ry += -r * 150; v.tz -= 900; v.rz += r * 12; wek(); }
  }

  function voorladen() {
    data.forEach(function (d) { maakBeeld(d); });
  }

  // ---------------------------------------------------------------- bediening tonen (zonder JS verborgen)
  bed.hidden = false;
  if (!rust) pauze.hidden = false;
  knoppen.forEach(function (b, i) {
    b.addEventListener('click', function () { toon(i, i > nu ? 1 : -1); });
    b.addEventListener('keydown', function (e) {
      var r = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!r) return;
      e.preventDefault();
      var j = (i + r + knoppen.length) % knoppen.length;
      knoppen[j].focus(); toon(j, r);
    });
  });
  pauze.addEventListener('click', function () {
    gepauzeerd = !gepauzeerd;
    pauze.setAttribute('aria-pressed', gepauzeerd ? 'true' : 'false');
    pauze.querySelector('.wf-pauze-t').textContent = pauze.getAttribute(gepauzeerd ? 'data-speel' : 'data-pauze');
    wek();
  });

  // ---------------------------------------------------------------- muis, slepen, tikken
  var sleept = false, x0 = null, y0 = 0, t0 = 0, doelEl = null;
  if (!rust) {
    eerste.addEventListener('pointermove', function (e) {
      if (e.pointerType !== 'mouse') return;
      var b = eerste.getBoundingClientRect();
      px = Math.max(-1, Math.min(1, ((e.clientX - b.left) / b.width - 0.6) * 2.2));
      py = Math.max(-1, Math.min(1, ((e.clientY - b.top) / b.height - 0.5) * 2));
      wek();
    });
    eerste.addEventListener('pointerleave', function () { px = 0; py = 0; });
  }
  buhne.addEventListener('pointerdown', function (e) {
    if (e.isPrimary === false || e.button > 0) return;
    x0 = e.clientX; y0 = e.clientY; t0 = Date.now(); sleept = false; doelEl = e.target;
  });
  buhne.addEventListener('pointermove', function (e) {
    if (x0 === null) return;
    var dx = e.clientX - x0, dy = e.clientY - y0;
    if (!sleept && Math.abs(dx) > 8 && Math.abs(dx) > Math.abs(dy)) {
      sleept = true;
      if (buhne.setPointerCapture) try { buhne.setPointerCapture(e.pointerId); } catch (er) {}
    }
    if (sleept && !rust) { sleep = Math.max(-42, Math.min(42, dx * 0.16)); wek(); }
  });
  function los(e) {
    if (x0 === null) return;
    var dx = e.clientX - x0, dy = e.clientY - y0;
    var ver = doelEl && doelEl.closest ? doelEl.closest('.wf-ver') : null;
    var opToestel = doelEl && doelEl.closest ? doelEl.closest('.wf-toestel') : null;
    x0 = null; sleep = 0;
    if (sleept) {
      sleept = false;
      if (Math.abs(dx) > 50) toon(nu + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
      return;
    }
    if (Math.abs(dx) < 8 && Math.abs(dy) < 8 && Date.now() - t0 < 600) {
      if (ver) toon(+ver.getAttribute('data-i'), 1);
      else if (opToestel) toon(nu + 1, 1);
    }
  }
  buhne.addEventListener('pointerup', los);
  buhne.addEventListener('pointercancel', function () { x0 = null; sleept = false; sleep = 0; });
  buhne.addEventListener('dragstart', function (e) { e.preventDefault(); });

  // ---------------------------------------------------------------- alleen lopen als het eerste scherm in beeld is
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (l) {
      inBeeld = l[0].isIntersecting;
      if (inBeeld) wek(); else stop();
    }).observe(eerste);
  }
  document.addEventListener('visibilitychange', function () { if (document.hidden) stop(); else wek(); });
  // tijdens het scrollen staat de gsm even stil: de pagina scrolt dan zo licht mogelijk
  var scrollT = 0;
  window.addEventListener('scroll', function () {
    if (loopt) stop();
    clearTimeout(scrollT);
    scrollT = setTimeout(wek, 220);
  }, { passive: true });

  // ---------------------------------------------------------------- na het laden: de andere zaken klaarzetten
  function naLaden() {
    setTimeout(function () {
      voorladen();
      vulVer();
      vers.forEach(function (el) { el.hidden = false; });
    }, 300);
  }
  if (document.readyState === 'complete') naLaden(); else window.addEventListener('load', naLaden);
  ['pointerenter', 'focusin', 'touchstart'].forEach(function (t) {
    bed.addEventListener(t, voorladen, { once: true, passive: true });
    buhne.addEventListener(t, voorladen, { once: true, passive: true });
  });

  // ---------------------------------------------------------------- de intro: de gsm komt in de hand
  if (!rust) {
    x.rx = 22; x.ry = -46; x.rz = 9; x.ty = 140; x.tz = -420;
    schrijf();
    start = performance.now();
    wek();
  }
})();
