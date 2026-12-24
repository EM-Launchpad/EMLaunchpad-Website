/* kerst.js: kerstthema voor de feestdagen (24/12/2026). Geladen door site.js zolang window.EMKerst aan staat (t.e.m. 6 januari 2027).
   Sneeuw van tekens op het eerste scherm, een lichtslinger en een muts in de menubalk, een wens in de footer en op de home.
   De kerstbal zelf (in plaats van de planeet) staat in hero-planeet.js. Minder beweging: geen sneeuw, lampjes staan stil. */
(function () {
  'use strict';
  if (!window.EMKerst || window.__kx) return;
  window.__kx = 1;
  var doc = document, lang = (doc.documentElement.lang || 'nl').slice(0, 2);
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var na = new Date().getMonth() === 0; /* vanaf 1 januari: nieuwjaarswens */
  var T = {
    nl: ['Fijne feestdagen', 'Fijne feestdagen van Ebert en Martijn.', 'Gelukkig nieuwjaar', 'Een gelukkig 2027 van Ebert en Martijn.'],
    fr: ['Joyeuses fêtes', 'Joyeuses fêtes de la part d’Ebert et Martijn.', 'Bonne année', 'Bonne année 2027 de la part d’Ebert et Martijn.'],
    en: ['Happy holidays', 'Happy holidays from Ebert and Martijn.', 'Happy New Year', 'Happy 2027 from Ebert and Martijn.']
  }[lang] || null;
  if (!T) return;
  function el(tag, kl, html) {
    var e = doc.createElement(tag); e.className = kl; if (html) e.innerHTML = html;
    e.setAttribute('data-no-i18n', ''); return e;
  }
  function sier(tag, kl, html) { var e = el(tag, kl, html); e.setAttribute('aria-hidden', 'true'); return e; }

  /* ── lichtslinger: bogen van ±92 px met in elke boog drie lampjes ── */
  var bar = doc.querySelector('.nv-bar');
  if (bar) {
    var licht = sier('div', 'kx-licht'), KL = ['#ff5b57', '#f5c04e', '#4fd394', '#6ba2ff'], breed = 0;
    bar.appendChild(licht);
    var teken = function () {
      var w = Math.round(licht.clientWidth); if (!w || w === breed) return; breed = w;
      var n = Math.max(3, Math.round(w / 92)), s = w / n, d = 'M0 0', l = '', k = 0;
      for (var i = 0; i < n; i++) {
        d += 'Q' + ((i + .5) * s).toFixed(1) + ' 19 ' + ((i + 1) * s).toFixed(1) + ' 0';
        [.2, .5, .8].forEach(function (t) {
          var x = ((i + t) * s).toFixed(1), y = 38 * t * (1 - t);
          l += '<g transform="translate(' + x + ' ' + y.toFixed(1) + ')"><rect class="voet" x="-1.7" y="-1" width="3.4" height="3.6" rx="1"/>' +
            '<path class="lamp" style="--k:' + KL[k % 4] + ';--w:' + (-(k * 1.3 % 3.6)).toFixed(1) + 's" d="M0 2.4c2.3 0 3.2 1.7 3.2 3.4C3.2 8 1.2 9.6 0 11.4-1.2 9.6-3.2 8-3.2 5.8-3.2 4.1-2.3 2.4 0 2.4z"/></g>';
          k++;
        });
      }
      licht.innerHTML = '<svg focusable="false"><path class="draad" d="' + d + '"/>' + l + '</svg>';
    };
    teken();
    if (window.ResizeObserver) new ResizeObserver(teken).observe(licht); else addEventListener('resize', teken);
  }

  /* ── muts ── */
  var merk = doc.querySelector('.nv-brand');
  if (merk) merk.appendChild(sier('span', 'kx-muts',
    '<svg viewBox="0 0 64 54" width="100%" height="100%" focusable="false"><path d="M10 42C12 20 25 6 41 7c9 .6 15 7 17 17-6-4-11-4-14-1 5 5 8 11 9 19z" fill="#d23b3f"/>' +
    '<path d="M41 7c-6 6-8 20-6 35H10C12 20 25 6 41 7z" fill="#e5504f"/><rect x="4" y="37" width="54" height="13" rx="6.5" fill="#f4f1ea"/><circle cx="58" cy="26" r="6" fill="#f4f1ea"/></svg>'));

  /* ── wens ── */
  var tag = doc.querySelector('.foot-tag');
  if (tag) { var p = el('p', 'kx-wens'); p.textContent = T[na ? 3 : 1]; tag.after(p); }
  var hero = doc.querySelector('.hc-c-c');
  if (hero) {
    var eb = hero.querySelector('.hc-c-eyebrow');
    if (eb && eb.lastChild && eb.lastChild.nodeType === 3) eb.lastChild.nodeValue = T[na ? 2 : 0];
    /* kapje van de kerstbal, met een draad tot onder de menubalk */
    var st = hero.querySelector('.hc-c-stage');
    if (st) {
      var kap = sier('div', 'kx-kap'); kap.textContent = '.-.\n(   )\n|=|=|';
      st.appendChild(kap);
      var draad = function () {
        var los = getComputedStyle(st).position === 'absolute';
        kap.style.setProperty('--kx-draad', (los ? Math.max(0, st.offsetTop - kap.offsetHeight - 84) : 14) + 'px');
      };
      draad(); addEventListener('resize', draad);
    }
  }

  /* ── sneeuw van tekens, alleen op het eerste scherm; staat stil buiten beeld, in een verborgen tabblad en bij een open popup ── */
  if (reduce) return;
  var cv = sier('canvas', 'kx-sneeuw'), c = cv.getContext('2d');
  if (!c) return;
  if (!hero && getComputedStyle(doc.body).position === 'static') doc.body.style.position = 'relative';
  /* op de home achter de tekst van de hero; elders over de pagina heen, dan lichter */
  if (hero) { cv.style.zIndex = 0; hero.insertBefore(cv, hero.firstChild); } else doc.body.appendChild(cv);
  var DEK = hero ? 1 : .6;
  var W = 0, H = 0, vl = [], raf = 0, vorig = 0, zicht = true, G = ['.', '·', '+', '*', '*'];
  function nieuw(v, start) {
    var z = Math.random();
    v.x = Math.random() * W; v.y = start ? Math.random() * H : -16;
    v.g = G[Math.min(4, z * 5 | 0)]; v.s = 11 + z * 9; v.v = 14 + z * 26; v.a = .16 + z * .34; v.f = Math.random() * 6.28; v.z = 6 + z * 12;
    return v;
  }
  function maat() {
    var r = Math.min(devicePixelRatio || 1, 2), w = cv.clientWidth, h = cv.clientHeight;
    if (!w || !h || (w === W && Math.abs(h - H) < 120)) return;
    W = w; H = h; cv.width = w * r; cv.height = h * r; c.setTransform(r, 0, 0, r, 0, 0); c.textAlign = 'center';
    var n = Math.max(20, Math.min(70, Math.round(w * h / 19000))); vl = [];
    while (vl.length < n) vl.push(nieuw({}, true));
  }
  function lus(t) {
    raf = requestAnimationFrame(lus);
    if (t - vorig < 32) return;
    var dt = Math.min(t - vorig, 100) / 1000; vorig = t;
    c.clearRect(0, 0, W, H); c.fillStyle = '#e8f0fa';
    for (var i = 0; i < vl.length; i++) {
      var v = vl[i]; v.y += v.v * dt; v.f += dt * .7;
      if (v.y > H + 16) nieuw(v, false);
      c.globalAlpha = v.a * DEK; c.font = v.s.toFixed(0) + 'px "JetBrains Mono",monospace';
      c.fillText(v.g, v.x + Math.sin(v.f) * v.z, v.y);
    }
  }
  function zet() {
    var aan = zicht && !doc.hidden && !doc.querySelector('.ghl-overlay.open');
    if (aan && !raf) { vorig = performance.now(); raf = requestAnimationFrame(lus); }
    else if (!aan && raf) { cancelAnimationFrame(raf); raf = 0; }
  }
  maat(); addEventListener('resize', maat);
  doc.addEventListener('visibilitychange', zet);
  doc.addEventListener('click', function () { setTimeout(zet, 400); });
  if (window.IntersectionObserver) new IntersectionObserver(function (e) { zicht = e[e.length - 1].isIntersecting; zet(); }).observe(cv);
  zet();
})();
