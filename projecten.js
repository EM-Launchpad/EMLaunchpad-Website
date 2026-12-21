/* projecten.js: de keuze op /Projecten (klanten of eigen, in de URL als #klanten en #eigen), het licht dat de muis volgt,
   en de lens in de glasrand. Zonder dit script staan alle projecten gewoon onder elkaar. */
(function () {
  'use strict';
  var main = document.querySelector('[data-pj]');
  if (!main) return;
  var rustig = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var root = document.documentElement;

  /* ---------- de keuze ---------- */
  function uitUrl() { var h = location.hash.slice(1); return h === 'klanten' || h === 'eigen' ? h : 'kies'; }
  function toon(stand) {
    main.setAttribute('data-stand', stand);
    main.querySelectorAll('.pj-schakel a').forEach(function (a) {
      if (a.dataset.pjNaar === stand) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
    });
    lenzen();
  }
  function wissel(stand, deur) {
    var klaar = function () {
      var h = main.querySelector('[data-deel="' + stand + '"] h2');
      if (h) h.focus({ preventScroll: true });
    };
    var doe = function () { toon(stand); window.scrollTo({ top: 0, behavior: 'instant' }); };
    if (!deur || rustig || !document.startViewTransition) { doe(); klaar(); return; }
    /* het gekozen glas krimpt tot de schakelaar */
    deur.classList.add('is-gekozen');
    root.classList.add('pj-wissel');
    var t = document.startViewTransition(function () {
      root.classList.remove('pj-wissel');
      root.classList.add('pj-wissel-na');
      doe();
    });
    t.updateCallbackDone.then(klaar);
    t.finished.finally(function () { root.classList.remove('pj-wissel-na'); deur.classList.remove('is-gekozen'); });
  }
  main.addEventListener('click', function (e) {
    var a = e.target.closest('[data-pj-naar]');
    if (a) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      var stand = a.dataset.pjNaar;
      if (stand === main.getAttribute('data-stand')) return;
      history.pushState(null, '', '#' + stand);
      if (a.classList.contains('pj-deur')) wissel(stand, a);
      else toon(stand);
      return;
    }
    /* klik naast de tekst van een kaart: open de case */
    var k = e.target.closest('.pj-kaart');
    if (k && !e.target.closest('a') && !String(getSelection())) k.querySelector('h3 a').click();
  });
  main.querySelectorAll('.pj-kaart').forEach(function (k) { k.classList.add('is-klik'); });
  window.addEventListener('popstate', function () { toon(uitUrl()); });

  /* ---------- licht onder de muis ---------- */
  main.querySelectorAll('.pj-deur').forEach(function (d) {
    var p = d.querySelector('.pj-paneel');
    d.addEventListener('pointermove', function (e) {
      var r = p.getBoundingClientRect();
      p.style.setProperty('--mx', (e.clientX - r.left).toFixed(0) + 'px');
      p.style.setProperty('--my', (e.clientY - r.top).toFixed(0) + 'px');
    });
  });

  /* ---------- de lens ----------
     Alleen Chromium past een SVG-filter toe op wat achter een element ligt. Per paneel tekenen we een kaart
     (rood = opzij, groen = op en neer) waarin alleen de rand het beeld verschuift, zoals een geslepen glasrand. */
  var chromium = !!(navigator.userAgentData && navigator.userAgentData.brands.some(function (b) { return b.brand === 'Chromium'; }));
  var NS = 'http://www.w3.org/2000/svg', defs = null, teller = 0;
  function kaart(w, h, r, rand) {
    var c = document.createElement('canvas'); c.width = w; c.height = h;
    var x = c.getContext('2d'), im = x.createImageData(w, h), d = im.data;
    for (var j = 0; j < h; j++) for (var i = 0; i < w; i++) {
      var px = i + .5 - w / 2, py = j + .5 - h / 2;
      var qx = Math.abs(px) - (w / 2 - r), qy = Math.abs(py) - (h / 2 - r);
      var nx = 0, ny = 0, diep;
      if (qx > 0 && qy > 0) { var l = Math.hypot(qx, qy); diep = r - l; nx = qx / l; ny = qy / l; }
      else if (qx > qy) { diep = r - qx; nx = 1; }
      else { diep = r - qy; ny = 1; }
      var t = Math.max(0, Math.min(1, 1 - diep / rand)), s = t * t, o = (j * w + i) * 4;
      d[o] = 128 - 127 * s * nx * (px < 0 ? -1 : 1);
      d[o + 1] = 128 - 127 * s * ny * (py < 0 ? -1 : 1);
      d[o + 2] = 128; d[o + 3] = 255;
    }
    x.putImageData(im, 0, 0);
    return c.toDataURL();
  }
  function el(naam, at, ouder) {
    var e = document.createElementNS(NS, naam);
    for (var k in at) e.setAttribute(k, at[k]);
    return ouder.appendChild(e);
  }
  function lenzen() {
    if (!chromium) return;
    if (!defs) {
      var svg = el('svg', { width: 0, height: 0, 'aria-hidden': 'true', style: 'position:absolute' }, document.body);
      defs = el('defs', {}, svg);
    }
    main.querySelectorAll('[data-pj-rand]').forEach(function (n) {
      var w = n.offsetWidth, h = n.offsetHeight, maat = w + 'x' + h;
      if (!w || !h || n.dataset.maat === maat) return;
      n.dataset.maat = maat;
      var r = Math.min(parseFloat(getComputedStyle(n).borderTopLeftRadius) || 0, h / 2, w / 2);
      var id = n.dataset.filter || (n.dataset.filter = 'pjLens' + (++teller));
      var oud = document.getElementById(id); if (oud) oud.remove();
      var f = el('filter', { id: id, x: 0, y: 0, width: w, height: h, filterUnits: 'userSpaceOnUse', primitiveUnits: 'userSpaceOnUse', 'color-interpolation-filters': 'sRGB' }, defs);
      el('feImage', { href: kaart(w, h, r, 24), x: 0, y: 0, width: w, height: h, result: 'kaart', preserveAspectRatio: 'none' }, f);
      el('feDisplacementMap', { 'in': 'SourceGraphic', in2: 'kaart', scale: 64, xChannelSelector: 'R', yChannelSelector: 'G' }, f);
      n.style.backdropFilter = 'url(#' + id + ') saturate(1.4) brightness(.86)';
      n.parentNode.classList.add('heeft-lens');
    });
  }
  var wacht = 0;
  window.addEventListener('resize', function () { clearTimeout(wacht); wacht = setTimeout(lenzen, 180); });

  toon(uitUrl());
  if (location.hash) window.scrollTo(0, 0);
  if (document.fonts) document.fonts.ready.then(lenzen);
})();
