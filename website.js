/* =============================================================
   EM Launchpad — Websites ("Blauwdruk"), vernieuwd op 6/11/2026
   1. meting    : hoe snel deze pagina bij de bezoeker laadde (lokaal)
   2. blauwdruk : de vakken van een echte klantensite als lijntekening
   3. hero      : de bouwtafel (blauwdruk, inkleuren, op je gsm, live)
   4. waarom    : anatomie op een echte gsm-site (clinic3d.be)
   5. platform  : een boeking op je site komt binnen in je CRM (voorbeeld)
   6. echt werk : blauwdruk naast de live site, per klant, computer of gsm
   7. meetlijnen · 8. stuklijst en add-ons · 9. stappen · 10. slot-CTA
   Er wordt niets verstuurd of bewaard. Zonder JS of met minder
   beweging blijft alles leesbaar en staat alles in de eindstand.
   ============================================================= */
(function () {
  'use strict';

  /* ============================================================
     1. METING — zo vroeg mogelijk, zodat niets gemist wordt
     ============================================================ */
  var M = { fcp: null, lcp: null, lcpEl: null, cls: 0, clsOk: false, lcpOk: false, fcpOk: false, load: null,
            own: 0, other: 0, unknown: 0, cache: false, bf: false, bg: document.visibilityState === 'hidden', frozen: false, at: null };
  var nav = null, act = 0;
  try { nav = performance.getEntriesByType('navigation')[0] || null; act = (nav && nav.activationStart) || 0; } catch (e) {}
  function t0(t) { return Math.max(0, t - act); }
  function po(type, cb) {
    try {
      if (!('PerformanceObserver' in window)) return false;
      var sup = PerformanceObserver.supportedEntryTypes;
      if (sup && sup.indexOf(type) < 0) return false;
      new PerformanceObserver(function (l) { l.getEntries().forEach(cb); }).observe({ type: type, buffered: true });
      return true;
    } catch (e) { return false; }
  }
  M.fcpOk = po('paint', function (e) { if (e.name === 'first-contentful-paint' && !M.frozen) M.fcp = t0(e.startTime); });
  M.lcpOk = po('largest-contentful-paint', function (e) { if (M.frozen) return; M.lcp = t0(e.renderTime || e.startTime); M.lcpEl = e.element || null; });
  var sess = 0, sFirst = 0, sLast = 0;
  M.clsOk = po('layout-shift', function (e) {
    if (M.frozen || e.hadRecentInput) return;
    /* sessievensters: gat < 1 s, venster <= 5 s; het grootste venster telt */
    if (sess && e.startTime - sLast < 1000 && e.startTime - sFirst < 5000) { sess += e.value; sLast = e.startTime; }
    else { sess = e.value; sFirst = sLast = e.startTime; }
    if (sess > M.cls) M.cls = sess;
  });
  window.addEventListener('pageshow', function (e) { if (e.persisted) M.bf = true; });
  function weigh() {
    var own = 0, other = 0, unknown = 0, host = location.host;
    try {
      if (nav) { own += nav.transferSize || 0; M.cache = nav.transferSize === 0 && nav.decodedBodySize > 0; }
      performance.getEntriesByType('resource').forEach(function (r) {
        var same = false;
        try { same = new URL(r.name).host === host; } catch (e) {}
        if (same) own += r.transferSize || 0;
        else if (r.transferSize > 0) other += r.transferSize;
        else unknown++;
      });
    } catch (e) {}
    M.own = own; M.other = other; M.unknown = unknown;
  }

  var src = document.getElementById('wsData');
  if (!src) return;
  var D;
  try { D = JSON.parse(src.textContent); } catch (e) { return; }
  var U = D.ui;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var mobile = window.matchMedia('(max-width: 760px)');
  var hasIO = 'IntersectionObserver' in window;
  var LOC = ({ nl: 'nl-BE', en: 'en-GB', fr: 'fr-BE' })[D.lang] || 'nl-BE';
  var NS = 'http://www.w3.org/2000/svg';

  /* ---------- hulpjes ---------- */
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function mk(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function sv(tag, at, parent) { var e = document.createElementNS(NS, tag); for (var k in at) if (at.hasOwnProperty(k)) e.setAttribute(k, at[k]); if (parent) parent.appendChild(e); return e; }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function fill(s, v) { return String(s == null ? '' : s).replace(/\{(\w+)\}/g, function (m, k) { return v && v[k] != null ? v[k] : m; }); }
  function f1(n) { return Math.round(n * 10) / 10; }
  function easeIO(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function easeOut(t) { return 1 - Math.pow(1 - t, 3); }
  function safe(fn) { try { fn(); } catch (err) { setTimeout(function () { throw err; }); } }
  function anim(el, kf, opt) { if (el && el.animate && !reduce) return el.animate(kf, opt); if (el) { var last = kf[kf.length - 1]; for (var k in last) if (k !== 'offset' && k !== 'easing') el.style[k] = last[k]; } return null; }
  function watch(el, fn, th) {
    if (!el) return;
    th = th || 0;
    if (!hasIO) { fn(true, 1); return; }
    new IntersectionObserver(function (es) { es.forEach(function (e) { fn(e.isIntersecting && e.intersectionRatio >= th * 0.98, e.intersectionRatio); }); }, { threshold: th ? [0, th] : [0] }).observe(el);
  }
  function once(el, fn, th) {
    if (!el) return;
    th = th || 0.3;
    if (!hasIO) { fn(); return; }
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var need = Math.min(th, 0.9 * window.innerHeight / Math.max(1, e.boundingClientRect.height));
        if (e.isIntersecting && e.intersectionRatio >= need * 0.98) { io.disconnect(); fn(); }
      });
    }, { threshold: [0, 0.1, 0.2, 0.3, 0.4, 0.5] });
    io.observe(el);
  }
  var Loop = (function () {
    var fns = [], raf = 0, last = 0;
    function frame(ts) {
      var dt = last ? Math.min(0.05, (ts - last) / 1000) : 1 / 60;
      last = ts;
      var list = fns; fns = [];
      try {
        for (var i = 0; i < list.length; i++) {
          var keep = false;
          try { keep = list[i](dt); } catch (err) { setTimeout(function () { throw err; }); }
          if (keep && fns.indexOf(list[i]) < 0) fns.push(list[i]);
        }
      } finally { if (fns.length) raf = requestAnimationFrame(frame); else { raf = 0; last = 0; } }
    }
    return { add: function (fn) { if (fns.indexOf(fn) < 0) fns.push(fn); if (!raf) raf = requestAnimationFrame(frame); } };
  })();
  function Timer(fn, ms) { this.fn = fn; this.left = ms; this.id = 0; this.t0 = 0; this.done = false; }
  Timer.prototype.start = function () { if (this.done || this.id) return; var s = this; this.t0 = Date.now(); this.id = setTimeout(function () { s.id = 0; s.done = true; s.fn(); }, Math.max(0, this.left)); };
  Timer.prototype.pause = function () { if (!this.id) return; clearTimeout(this.id); this.id = 0; this.left -= Date.now() - this.t0; };
  Timer.prototype.kill = function () { if (this.id) clearTimeout(this.id); this.id = 0; this.done = true; };
  var NF = null, NF1 = null, NF2 = null;
  try { NF = new Intl.NumberFormat(LOC); NF1 = new Intl.NumberFormat(LOC, { minimumFractionDigits: 1, maximumFractionDigits: 1 }); NF2 = new Intl.NumberFormat(LOC, { minimumFractionDigits: 2, maximumFractionDigits: 2 }); } catch (e) {}
  function num(n) { return NF ? NF.format(n) : String(n); }
  function sec(ms) { if (ms < 100) return D.meet.less; return (NF1 ? NF1.format(ms / 1000) : (ms / 1000).toFixed(1)) + ' s'; }
  function Roll(box, value) { this.box = box; this.set(value, true); }
  Roll.prototype.set = function (value, instant) {
    var s = num(value), box = this.box;
    if (s.length !== this.len) {
      box.textContent = ''; this.cols = [];
      for (var i = 0; i < s.length; i++) {
        var ch = s.charAt(i);
        if (/\d/.test(ch)) {
          var w = mk('span', 'ws-roll'), st = mk('span');
          for (var d = 0; d < 10; d++) st.appendChild(mk('i', null, d));
          w.appendChild(st); box.appendChild(w); this.cols.push(st);
        } else { box.appendChild(mk('span', null, ch)); this.cols.push(null); }
      }
      this.len = s.length; void box.offsetWidth;
    }
    for (var j = 0; j < s.length; j++) {
      var c = this.cols[j]; if (!c) continue;
      c.style.transition = instant || reduce ? 'none' : 'transform .5s cubic-bezier(.2,.8,.2,1) ' + (j * 60) + 'ms';
      c.style.transform = 'translateY(' + (-(+s.charAt(j)) * 1.1) + 'em)';
    }
  };

  /* ============================================================
     2. BLAUWDRUK — zelfde tekening als body.py (bp_svg)
     ============================================================ */
  var DIM = { desk: [1440, 900], gsm: [390, 844] };
  function bpSVG(svg, boxes, mode) {
    if (!svg) return;
    var W = DIM[mode][0], H = DIM[mode][1], fs = mode === 'desk' ? 21 : 17, L = U.labels || {};
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    (boxes || []).forEach(function (b, i) {
      var x = b.x * W / 100, y = b.y * H / 100, w = b.w * W / 100, h = b.h * H / 100;
      if (w < 4 || h < 4) return;
      sv('path', { 'class': 'k-' + b.k, d: 'M' + f1(x) + ' ' + f1(y) + 'h' + f1(w) + 'v' + f1(h) + 'h' + f1(-w) + 'Z', pathLength: 1, style: '--i:' + i }, svg);
      if (b.k === 'foto') sv('path', { 'class': 'k-x', d: 'M' + f1(x) + ' ' + f1(y) + 'L' + f1(x + w) + ' ' + f1(y + h) + 'M' + f1(x + w) + ' ' + f1(y) + 'L' + f1(x) + ' ' + f1(y + h), pathLength: 1, style: '--i:' + i }, svg);
      var lab = L[b.k];
      if (lab && w > fs * 2.6 && h > fs * 1.1) {
        var t = sv('text', { x: f1(x + 8), y: f1(h > fs * 1.8 ? y + fs + 4 : y + h - 4), style: '--i:' + i }, svg);
        t.textContent = lab;
      }
    });
  }
  function imgSet(img, id, mode) {
    if (!img) return;
    var base = D.rel + 'assets/werk/websites/' + id + '-' + mode + '-';
    if (mode === 'desk') { img.srcset = base + '960.webp 960w, ' + base + '1440.webp 1440w'; img.src = base + '960.webp'; }
    else { img.srcset = base + '390.webp 390w, ' + base + '780.webp 780w'; img.src = base + '390.webp'; }
  }
  function preload(id, like) {
    if (!id) return;
    (like || []).forEach(function (el) {
      if (!el) return;
      var im = new Image();
      im.sizes = el.getAttribute('sizes') || '';
      imgSet(im, id, el.getAttribute('data-mode') || (el.getAttribute('height') === '900' ? 'desk' : 'gsm'));
    });
  }
  function siteBy(id) { for (var i = 0; i < D.sites.length; i++) if (D.sites[i].id === id) return D.sites[i]; return null; }

  /* ============================================================
     3a. HERO — de stippenbox (27/11/2026)
         Een veld van heel veel kleine bolletjes: donkerblauw bovenaan,
         donkergroen onderaan. In het midden lopen de twee kleuren door
         elkaar (elk bolletje kiest zijn kant), en die grens golft traag.
         De muis of vinger duwt de bolletjes opzij en sleept ze even mee
         (ze glijden daarna terug), en maakt ze lichter.
         Getekend met WebGL (één punt per bolletje, geen bibliotheek); zonder
         WebGL op een gewoon canvas. Pauzeert buiten beeld en in een
         verborgen tabblad. Minder beweging: één stil beeld. Zonder JS
         tekent de CSS een stille versie (.ws-box::before en ::after).
     ============================================================ */
  safe(function () {
    var box = $('[data-ws-dots]');
    if (!box) return;
    var cv = $('canvas.ws-dots', box);
    if (!cv || !cv.getContext) return;

    var BLUE = [26, 68, 142], GREEN = [14, 110, 70];           // donkerblauw, donkergroen
    var BLUE_HI = [96, 150, 236], GREEN_HI = [70, 196, 140];   // onder de muis
    function v3(c) { return [c[0] / 255, c[1] / 255, c[2] / 255]; }

    /* ---- tekenen: WebGL, anders 2D ---- */
    var gl = null, ctx = null, G = null;
    try { gl = cv.getContext('webgl', { alpha: true, antialias: false, premultipliedAlpha: true, powerPreference: 'low-power' }); } catch (e) { gl = null; }
    function glInit() {
      function sh(type, src) { var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error('shader'); return s; }
      var pr = gl.createProgram();
      gl.attachShader(pr, sh(gl.VERTEX_SHADER,
        'attribute vec2 p;attribute vec3 s;uniform vec2 uRes;uniform float uDpr;varying float vR;varying float vMix;varying float vGlow;' +
        'void main(){vec2 c=p/uRes*2.0-1.0;gl_Position=vec4(c.x,-c.y,0.0,1.0);vR=s.x*uDpr;gl_PointSize=vR*2.0+2.0;vMix=s.y;vGlow=s.z;}'));
      gl.attachShader(pr, sh(gl.FRAGMENT_SHADER,
        'precision mediump float;uniform vec3 uB;uniform vec3 uG;uniform vec3 uBH;uniform vec3 uGH;varying float vR;varying float vMix;varying float vGlow;' +
        'void main(){float d=length(gl_PointCoord-0.5)*(vR*2.0+2.0);float a=clamp(vR+0.5-d,0.0,1.0);if(a<=0.0)discard;' +
        'vec3 col=mix(mix(uB,uG,vMix),mix(uBH,uGH,vMix),clamp(vGlow*1.15,0.0,1.0));gl_FragColor=vec4(col*a,a);}'));
      gl.linkProgram(pr);
      if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw new Error('program');
      gl.useProgram(pr);
      G = { pr: pr, buf: gl.createBuffer(), p: gl.getAttribLocation(pr, 'p'), s: gl.getAttribLocation(pr, 's'), res: gl.getUniformLocation(pr, 'uRes'), dpr: gl.getUniformLocation(pr, 'uDpr') };
      gl.uniform3fv(gl.getUniformLocation(pr, 'uB'), v3(BLUE)); gl.uniform3fv(gl.getUniformLocation(pr, 'uG'), v3(GREEN));
      gl.uniform3fv(gl.getUniformLocation(pr, 'uBH'), v3(BLUE_HI)); gl.uniform3fv(gl.getUniformLocation(pr, 'uGH'), v3(GREEN_HI));
      gl.bindBuffer(gl.ARRAY_BUFFER, G.buf);
      gl.enableVertexAttribArray(G.p); gl.vertexAttribPointer(G.p, 2, gl.FLOAT, false, 20, 0);
      gl.enableVertexAttribArray(G.s); gl.vertexAttribPointer(G.s, 3, gl.FLOAT, false, 20, 8);
      gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.clearColor(0, 0, 0, 0);
    }
    if (gl) { try { glInit(); } catch (e) { gl = null; } }
    if (!gl) { try { ctx = cv.getContext('2d'); } catch (e) { ctx = null; } }
    if (!gl && !ctx) return;

    var NB = 8, COL = [];                                       // alleen voor het 2D-canvas: kleurstappen van blauw naar groen
    for (var q = 0; q < NB; q++) { var u = q / (NB - 1); COL.push('rgb(' + Math.round(BLUE[0] + (GREEN[0] - BLUE[0]) * u) + ',' + Math.round(BLUE[1] + (GREEN[1] - BLUE[1]) * u) + ',' + Math.round(BLUE[2] + (GREEN[2] - BLUE[2]) * u) + ')'); }

    var W = 0, H = 0, dpr = 1, n = 0, cols = 0, rows = 0, GAP = 6;
    var X, Y, RND, MIX, OX, OY, DATA;                           // per bolletje: plaats, eigen drempel, kleurmenging, verschuiving; DATA = x, y, straal, menging, licht
    var CA, CB, RA, RB;                                         // golfvelden per kolom (2 x, om de verspringende rijen) en per rij: zo is er per beeld weinig sinus en cosinus nodig
    var P = { x: -9999, y: -9999, tx: -9999, ty: -9999, vx: 0, vy: 0, on: 0, to: 0 };   // muis, zacht gevolgd, met snelheid
    var vis = true, shown = document.visibilityState !== 'hidden', raf = 0, last = 0, T = 0, first = true, settle = 0, dead = false;

    function build() {
      var r = box.getBoundingClientRect();
      W = Math.max(1, Math.round(r.width)); H = Math.max(1, Math.round(r.height));
      dpr = Math.min(2, window.devicePixelRatio || 1);
      if (!gl) { dpr = Math.min(1.5, dpr); GAP = W < 700 ? 6.5 : 8; } else GAP = W < 700 ? 5.5 : 6;   // 2D-canvas: wat minder bolletjes
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
      var rowH = GAP * 0.866;
      cols = Math.ceil(W / GAP) + 2; rows = Math.ceil(H / rowH) + 2; n = cols * rows;
      X = new Float32Array(n); Y = new Float32Array(n); RND = new Float32Array(n); MIX = new Float32Array(n);
      OX = new Float32Array(n); OY = new Float32Array(n); DATA = new Float32Array(n * 5);
      CA = new Float32Array(cols * 2 * 6); CB = null; RA = new Float32Array(rows * 6);
      var i = 0, seed = 7;
      for (var ry = 0; ry < rows; ry++) for (var cx = 0; cx < cols; cx++) {
        X[i] = (cx - 0.5) * GAP + (ry % 2 ? GAP / 2 : 0); Y[i] = (ry - 0.5) * rowH;
        seed = (seed * 16807) % 2147483647; RND[i] = seed / 2147483647;
        MIX[i] = -1; i++;
      }
      if (gl) { gl.viewport(0, 0, cv.width, cv.height); gl.uniform2f(G.res, W, H); gl.uniform1f(G.dpr, dpr); gl.bindBuffer(gl.ARRAY_BUFFER, G.buf); gl.bufferData(gl.ARRAY_BUFFER, DATA.byteLength, gl.DYNAMIC_DRAW); }
      first = true;
    }

    function draw(dt) {
      T += dt;
      var t = T * 0.001, i, j, k;
      P.on += (P.to - P.on) * Math.min(1, dt * 0.006);
      var px0 = P.x, py0 = P.y;
      if (P.x < -9000) { P.x = P.tx; P.y = P.ty; px0 = P.x; py0 = P.y; } else { var kf = Math.min(1, dt * 0.012); P.x += (P.tx - P.x) * kf; P.y += (P.ty - P.y) * kf; }
      var fr = 16.7 / Math.max(1, dt || 16.7);                  // snelheid in px per beeld van 1/60 s
      P.vx += ((P.x - px0) * fr - P.vx) * 0.3; P.vy += ((P.y - py0) * fr - P.vy) * 0.3;
      var vx = P.vx < -26 ? -26 : (P.vx > 26 ? 26 : P.vx), vy = P.vy < -26 ? -26 : (P.vy > 26 ? 26 : P.vy);
      var REACH = W < 700 ? 120 : 190, reach2 = REACH * REACH, ease = first ? 1 : Math.min(1, dt * 0.004);
      var back = Math.min(1, dt * 0.0075);                      // hoe snel een bolletje naar zijn (verschoven) plaats glijdt
      var live = P.on > 0.01, pxx = P.x, pyy = P.y, pon = P.on;

      /* Twee trage golfvelden, per kolom en per rij voorbereid:
         a = sin(x·.0061 + .21t)·cos(y·.0093 − .17t) + .55·sin(x·.00762 + y·.0127 + .13t)      duwt de grens tussen blauw en groen op en neer
         c = sin(x·.0113 − .19t + 1.7)·sin(y·.0171 + .23t) + .6·cos(x·.0089 − y·.00623 − .11t)  maakt wolken van grotere en kleinere bolletjes */
      var rowH = GAP * 0.866;
      for (k = 0; k < 2; k++) for (j = 0; j < cols; j++) {
        var xx = (j - 0.5) * GAP + (k ? GAP / 2 : 0), o = (k * cols + j) * 6;
        CA[o] = Math.sin(xx * 0.0061 + t * 0.21);
        CA[o + 1] = Math.sin(xx * 0.00762 + t * 0.13); CA[o + 2] = Math.cos(xx * 0.00762 + t * 0.13);
        CA[o + 3] = Math.sin(xx * 0.0113 - t * 0.19 + 1.7);
        CA[o + 4] = Math.cos(xx * 0.0089 - t * 0.11); CA[o + 5] = Math.sin(xx * 0.0089 - t * 0.11);
      }
      for (j = 0; j < rows; j++) {
        var yy = (j - 0.5) * rowH, o2 = j * 6;
        RA[o2] = Math.cos(yy * 0.0093 - t * 0.17);
        RA[o2 + 1] = Math.cos(yy * 0.0127); RA[o2 + 2] = Math.sin(yy * 0.0127);
        RA[o2 + 3] = Math.sin(yy * 0.0171 + t * 0.23);
        RA[o2 + 4] = Math.cos(yy * 0.00623); RA[o2 + 5] = Math.sin(yy * 0.00623);
      }
      i = 0;
      for (var ry = 0; ry < rows; ry++) {
        var ro = ry * 6, r0 = RA[ro], r1 = RA[ro + 1], r2 = RA[ro + 2], r3 = RA[ro + 3], r4 = RA[ro + 4], r5 = RA[ro + 5];
        var co = (ry % 2) * cols * 6, yn = ((ry - 0.5) * rowH) / H;
        for (var cx = 0; cx < cols; cx++, i++, co += 6) {
          var a = CA[co] * r0 + 0.55 * (CA[co + 1] * r1 + CA[co + 2] * r2);
          var c = CA[co + 3] * r3 + 0.6 * (CA[co + 4] * r4 + CA[co + 5] * r5);
          var rnd = RND[i];
          var target = (yn + a * 0.11 + (rnd - 0.5) * 0.46) > 0.5 ? 1 : 0;   // eigen drempel: in de middenstrook staan blauw en groen door elkaar
          var m = MIX[i];
          if (m < 0) m = target; else m += (target - m) * ease;
          MIX[i] = m;
          var w = 0.5 + 0.3125 * c; if (w < 0) w = 0;
          var rad = 0.5 + 0.8 * w * Math.sqrt(w) + (rnd - 0.5) * 0.2;
          var glow = 0, tx = 0, ty = 0;
          if (live) {
            var x = X[i], y = Y[i], dx = x - pxx, dy = y - pyy, d2 = dx * dx + dy * dy;
            if (d2 < reach2) {
              var d = Math.sqrt(d2) || 1, f = 1 - d / REACH, f2 = f * f * pon;
              glow = f2;
              // weg van de muis, en een stuk mee in de richting waarin ze beweegt (een zog)
              var push = f2 * 22;
              tx = dx / d * push + vx * f2 * 1.5; ty = dy / d * push + vy * f2 * 1.5;
            }
          }
          var ox = OX[i] + (tx - OX[i]) * back, oy = OY[i] + (ty - OY[i]) * back;
          OX[i] = ox; OY[i] = oy;
          rad += glow * 1.0; if (rad < 0.3) rad = 0.3;
          var q5 = i * 5;
          DATA[q5] = X[i] + ox; DATA[q5 + 1] = Y[i] + oy; DATA[q5 + 2] = rad; DATA[q5 + 3] = m; DATA[q5 + 4] = glow;
        }
      }
      first = false;
      if (gl) {
        gl.clear(gl.COLOR_BUFFER_BIT);
        gl.bufferSubData(gl.ARRAY_BUFFER, 0, DATA);
        gl.drawArrays(gl.POINTS, 0, n);
        return;
      }
      // 2D-canvas: per kleurstap één pad; kleine bolletjes als vierkantje van hetzelfde oppervlak
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, W, H);
      for (var b = 0; b < NB; b++) {
        ctx.beginPath();
        for (i = 0; i < n; i++) {
          var p5 = i * 5;
          if (Math.round(DATA[p5 + 3] * (NB - 1)) !== b) continue;
          var qr = DATA[p5 + 2] * (1 + DATA[p5 + 4] * 0.4), qx = DATA[p5], qy = DATA[p5 + 1];
          if (qr < 1.05) { var s = qr * 1.772; ctx.rect(qx - s / 2, qy - s / 2, s, s); }
          else { ctx.moveTo(qx + qr, qy); ctx.arc(qx, qy, qr, 0, 6.2832); }
        }
        ctx.fillStyle = COL[b]; ctx.fill();
      }
    }

    function frame(ts) {
      raf = 0;
      if (!vis || !shown || dead) return;
      var dt = last ? Math.min(64, ts - last) : 16;
      var busy = P.to > 0 || P.on > 0.02;
      if (busy) settle = 1400; else if (settle > 0) settle -= dt;   // na de muis glijden de bolletjes nog even terug: zolang vloeiend tekenen
      if (!busy && settle <= 0 && last && ts - last < 30) { raf = requestAnimationFrame(frame); return; }   // in rust: ongeveer 30 beelden per seconde
      last = ts; draw(dt);
      raf = requestAnimationFrame(frame);
    }
    function start() { if (!raf && vis && shown && !reduce && !dead) { last = 0; raf = requestAnimationFrame(frame); } }
    function still() { T = 4000; first = true; draw(0); }

    build();
    box.classList.add('is-live');
    if (gl) {
      cv.addEventListener('webglcontextlost', function (e) { e.preventDefault(); dead = true; box.classList.remove('is-live'); });   // dan toont de CSS het stille veld
      cv.addEventListener('webglcontextrestored', function () { try { glInit(); dead = false; build(); box.classList.add('is-live'); if (reduce) still(); else start(); } catch (e) {} });
    }
    if (reduce) still();
    else {
      box.addEventListener('pointermove', function (e) { var r = box.getBoundingClientRect(); P.tx = e.clientX - r.left; P.ty = e.clientY - r.top; P.to = 1; }, { passive: true });
      box.addEventListener('pointerleave', function () { P.to = 0; }, { passive: true });
      box.addEventListener('pointercancel', function () { P.to = 0; }, { passive: true });
      box.addEventListener('pointerup', function (e) { if (e.pointerType !== 'mouse') P.to = 0; }, { passive: true });   // vinger weg: de bolletjes glijden terug
      watch(box, function (on) { vis = on; if (on) start(); });
      document.addEventListener('visibilitychange', function () { shown = document.visibilityState !== 'hidden'; if (shown) start(); });
      start();
    }
    var rt = 0;
    function resized() { clearTimeout(rt); rt = setTimeout(function () { if (dead) return; var r = box.getBoundingClientRect(); if (Math.round(r.width) === W && Math.round(r.height) === H) return; build(); if (reduce) still(); else start(); }, 120); }
    if ('ResizeObserver' in window) new ResizeObserver(resized).observe(box); else window.addEventListener('resize', resized);
    window.__wsDots = function () { return { n: n, gl: !!gl, w: W, h: H }; };   // alleen om te testen
  });

  /* ============================================================
     3c. HERO — de video achter de bolletjes (28/11/2026)
         Speelt alleen als de hero in beeld is en het tabblad zichtbaar,
         en vloeit pas in als hij echt loopt (tot dan staat het stille
         beeld). Minder beweging, geen JS of een browser die niet wil
         afspelen: het stille beeld blijft.
         De video zelf is onzichtbaar (2 x 2 px); elk nieuw beeld wordt
         op het canvas .ws-doek getekend, zoals object-fit: cover. Zo
         zet de browser er geen eigen knoppen op (Opera: pop-out).
     ============================================================ */
  safe(function () {
    var v = $('[data-ws-video]'), foto = $('.ws-foto'), doek = $('.ws-doek');
    if (!v || !foto || !doek || reduce || !v.play) return;
    var cx = doek.getContext && doek.getContext('2d', { alpha: false });
    if (!cx) return;
    var vis = false, shown = document.visibilityState !== 'hidden', geladen = false, aan = false, raf = 0, cw = 0, ch = 0;
    var rvfc = typeof v.requestVideoFrameCallback === 'function';
    v.muted = true;
    function maat() {
      var r = foto.getBoundingClientRect(), d = Math.min(1.5, window.devicePixelRatio || 1);
      cw = Math.max(1, Math.round(r.width * d)); ch = Math.max(1, Math.round(r.height * d));
      if (doek.width !== cw || doek.height !== ch) { doek.width = cw; doek.height = ch; }
    }
    function teken() {
      var vw = v.videoWidth, vh = v.videoHeight;
      if (!vw || !vh || v.readyState < 2) return;
      var s = Math.max(cw / vw, ch / vh), w = vw * s, h = vh * s;   // object-fit: cover, gecentreerd
      cx.drawImage(v, (cw - w) / 2, (ch - h) / 2, w, h);
      if (!aan) { aan = true; doek.classList.add('is-aan'); }
    }
    function lus() {
      raf = 0;
      if (v.paused) return;
      teken();
      if (rvfc) v.requestVideoFrameCallback(lus); else raf = requestAnimationFrame(lus);   // alleen tekenen als er een nieuw beeld is
    }
    v.addEventListener('playing', function () { if (rvfc) v.requestVideoFrameCallback(lus); else if (!raf) raf = requestAnimationFrame(lus); });
    function sync() {
      if (vis && shown) {
        if (!geladen) { geladen = true; v.preload = 'auto'; }
        var p = v.play();
        if (p && p.catch) p.catch(function () {});   // geweigerd (bv. energiebesparing): het stille beeld blijft
      } else if (!v.paused) v.pause();
    }
    maat();
    var rt = 0;
    function resized() { clearTimeout(rt); rt = setTimeout(function () { maat(); teken(); }, 100); }
    if ('ResizeObserver' in window) new ResizeObserver(resized).observe(foto); else window.addEventListener('resize', resized);
    watch(foto, function (on) { vis = on; sync(); });
    document.addEventListener('visibilitychange', function () { shown = document.visibilityState !== 'hidden'; sync(); });
  });

  /* ============================================================
     3d. ECHT WERK — de carousel van klantensites (28/11/2026)
         De rij schuift traag en eindeloos naar links (een tweede kopie
         van de kaarten maakt de lus). Stilstaan zolang de muis erop
         staat of een kaart de focus heeft, en buiten beeld. Slepen met
         de muis of vegen met de vinger; een sleep is geen klik.
         Minder beweging of geen JS: een gewone rij om zelf te scrollen.
     ============================================================ */
  safe(function () {
    var sec = $('[data-ws-car]'), baan = sec && $('[data-ws-car-baan]', sec), rij = baan && $('[data-ws-car-rij]', baan);
    if (!rij || reduce) return;
    var orig = $$('.ws-car-kaart', rij);
    if (orig.length < 2) return;
    // de kopie: niet voor schermlezers en niet met tab bereikbaar
    orig.forEach(function (k) {
      var c = k.cloneNode(true);
      c.setAttribute('aria-hidden', 'true'); c.setAttribute('inert', '');
      $$('a', c).forEach(function (a) { a.setAttribute('tabindex', '-1'); });
      $$('img', c).forEach(function (im) { im.alt = ''; });
      // in de kopie geen tweede reeks koppen: de h3 wordt een gewone div met dezelfde class
      $$('h3', c).forEach(function (h) { var d = document.createElement('div'); d.className = h.className; d.innerHTML = h.innerHTML; h.parentNode.replaceChild(d, h); });
      rij.appendChild(c);
    });
    sec.classList.add('is-live');
    var SNEL = 0.032;                       // px per ms: ongeveer 32 px per seconde
    var pos = 0, set = 0, raf = 0, last = 0, vis = false, shown = document.visibilityState !== 'hidden';
    var hover = false, focus = false, sleep = null, rust = 0, vx = 0;
    function maat() { set = orig[orig.length - 1].offsetLeft + orig[orig.length - 1].offsetWidth - orig[0].offsetLeft + parseFloat(getComputedStyle(rij).columnGap || 0); }
    function norm() { if (set > 0) { while (pos <= -set) pos += set; while (pos > 0) pos -= set; } }
    function zet() { norm(); rij.style.transform = 'translate3d(' + pos.toFixed(2) + 'px,0,0)'; }
    function loopt() { return vis && shown; }
    function frame(ts) {
      raf = 0;
      if (!loopt()) { last = 0; return; }
      var dt = last ? Math.min(64, ts - last) : 16; last = ts;
      if (!sleep) {
        if (Math.abs(vx) > 0.01) { pos += vx * dt; vx *= Math.pow(0.94, dt / 16); }     // uitglijden na een sleep
        else if (!hover && !focus && ts > rust) pos -= SNEL * dt;
        zet();
      }
      raf = requestAnimationFrame(frame);
    }
    function start() { if (!raf && loopt()) { last = 0; raf = requestAnimationFrame(frame); } }
    baan.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') hover = true; });
    baan.addEventListener('pointerleave', function () { hover = false; });
    baan.addEventListener('focusin', function (e) {
      focus = true;
      // de kaart met de focus helemaal in beeld schuiven
      var k = e.target.closest && e.target.closest('.ws-car-kaart'); if (!k) return;
      var r = k.getBoundingClientRect(), b = baan.getBoundingClientRect();
      if (r.left < b.left + 24) pos += b.left + 24 - r.left; else if (r.right > b.right - 24) pos -= r.right - (b.right - 24);
      zet();
    });
    baan.addEventListener('focusout', function () { focus = false; });
    // slepen: muis, pen en vinger (verticaal scrollen blijft van de pagina dankzij touch-action: pan-y)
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
        if (Math.abs(e.clientY - sleep.y) > Math.abs(dx)) { sleep = null; return; }   // verticaal: de pagina scrollt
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
    // een sleep is geen klik
    baan.addEventListener('click', function (e) { if (bewogen) { e.preventDefault(); e.stopPropagation(); bewogen = false; } }, true);
    // horizontaal scrollen met touchpad of shift + muiswiel
    baan.addEventListener('wheel', function (e) {
      var d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : (e.shiftKey ? e.deltaY : 0);
      if (!d) return;
      e.preventDefault(); pos -= d; rust = performance.now() + 1800; zet();
    }, { passive: false });
    maat(); zet();
    var rt = 0;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { maat(); zet(); }, 150); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { maat(); zet(); });
    watch(baan, function (on) { vis = on; start(); });
    document.addEventListener('visibilitychange', function () { shown = document.visibilityState !== 'hidden'; start(); });
  });

  /* ============================================================
     3e. WAT JE KRIJGT — het manifest en het spoor (28/11/2026)
         Printen: één keer als het venster in beeld komt (de opdracht
         tikt zich in, dan verschijnen de regels kort na elkaar).
         Kiezen: muis of focus op een regel toont zijn stap in het spoor,
         een klik zet de keuze vast (nog een klik of Esc wist ze). Een
         klik op een stap toont de regels die erbij horen. Op een groot
         scherm doen de ankerlinks hetzelfde zonder te springen.
     ============================================================ */
  safe(function () {
    var grid = $('[data-ws-pk]');
    if (!grid) return;
    var rijen = $$('.ws-pk-rij', grid), stappen = $$('.ws-sp-stap', grid), live = $('[data-ws-pk-live]', grid);
    var groot = window.matchMedia('(min-width: 901px)');
    var vast = null;                                  // { soort: 'rij' | 'stap', el }
    function stapVan(rij) { var s = rij.getAttribute('data-stap'); return $('#' + (s === 'in' ? 'sp-in' : s === 'basis' ? 'sp-basis' : 'sp-' + s), grid); }
    function rijenVan(stap) { return (stap.getAttribute('data-items') || '').split(' ').filter(Boolean).map(function (n) { return $('#pk-' + n, grid); }).filter(Boolean); }
    function toon(aan) {                              // aan: lijst van elementen die oplichten, of null
      rijen.concat(stappen).forEach(function (e) { e.classList.toggle('is-on', !!aan && aan.indexOf(e) >= 0); });
      grid.classList.toggle('is-kiezen', !!aan);
    }
    function voorRij(rij) { var s = stapVan(rij); return s ? [rij, s] : [rij]; }
    function voorStap(stap) { return [stap].concat(rijenVan(stap)); }
    function herstel() { if (vast) toon(vast.soort === 'rij' ? voorRij(vast.el) : voorStap(vast.el)); else toon(null); }
    function knoppen() { rijen.concat(stappen).forEach(function (e) { var k = $(e.classList.contains('ws-pk-rij') ? '.ws-pk-kies' : '.ws-sp-kies', e); if (k) k.setAttribute('aria-pressed', vast && vast.el === e ? 'true' : 'false'); }); }
    function kies(soort, el) {
      if (vast && vast.el === el) vast = null; else vast = { soort: soort, el: el };
      herstel(); knoppen();
      if (live) {
        if (!vast) live.textContent = '';
        else if (soort === 'rij') { var s = stapVan(el); live.textContent = $('.ws-pk-nr', el).textContent + ' ' + $('.ws-pk-kies', el).textContent + (s ? ': ' + (s.id === 'sp-basis' ? 'ook inbegrepen' : s.id === 'sp-in' ? 'de zij-ingang' : 'stap ' + $('.ws-sp-l', s).textContent) + ' in het voorbeeldspoor.' : ''); }
        else live.textContent = 'Stap ' + $('.ws-sp-l', el).textContent + ': onderdelen ' + (el.getAttribute('data-items') || '').split(' ').join(', ') + '.';
      }
    }
    // de naam van elke regel en de letter van elke stap worden knoppen
    rijen.forEach(function (r) {
      var h = $('.ws-pk-naam', r), b = mk('button', 'ws-pk-kies', h.textContent);
      b.type = 'button'; b.setAttribute('aria-controls', 'spoor'); b.setAttribute('aria-pressed', 'false');
      h.textContent = ''; h.appendChild(b);
      b.addEventListener('click', function () { kies('rij', r); });
      r.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') toon(voorRij(r)); });
      r.addEventListener('pointerleave', herstel);
      b.addEventListener('focus', function () { toon(voorRij(r)); });
      b.addEventListener('blur', herstel);
    });
    stappen.forEach(function (s) {
      var l = $('.ws-sp-l', s), b = mk('button', 'ws-sp-kies ws-sp-l', l.textContent);
      b.type = 'button'; b.setAttribute('aria-pressed', 'false');
      b.setAttribute('aria-label', (s.id === 'sp-basis' ? 'Ook inbegrepen' : 'Stap ' + l.textContent) + ': toon de onderdelen');
      l.parentNode.replaceChild(b, l);
      b.addEventListener('click', function () { kies('stap', s); });
      s.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') toon(voorStap(s)); });
      s.addEventListener('pointerleave', herstel);
      b.addEventListener('focus', function () { toon(voorStap(s)); });
      b.addEventListener('blur', herstel);
    });
    // ankerlinks: op een groot scherm staan lijst en spoor naast elkaar, dus kiezen in plaats van springen
    grid.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href^="#pk-"],a[href^="#sp-"]');
      if (!a || !groot.matches) return;
      var doel = $(a.getAttribute('href'), grid); if (!doel) return;
      e.preventDefault();
      if (doel.classList.contains('ws-pk-rij')) kies('rij', doel); else kies('stap', doel);
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && vast) { vast = null; herstel(); knoppen(); if (live) live.textContent = ''; } });

    // het uitprinten
    var typ = $('[data-ws-pk-typ]', grid), prints = $$('.ws-pk-print', grid);
    if (reduce || !typ || !('IntersectionObserver' in window)) { grid.classList.add('is-klaar'); return; }
    var tekst = typ.textContent;
    typ.setAttribute('aria-label', tekst);
    grid.classList.add('is-wacht');
    var io = new IntersectionObserver(function (es) {
      if (!es.some(function (x) { return x.isIntersecting; })) return;
      io.disconnect();
      var term = $('.ws-pk-term', grid); if (term) term.setAttribute('aria-busy', 'true');
      typ.textContent = ''; grid.classList.remove('is-wacht'); grid.classList.add('is-printen');
      prints.forEach(function (p) { p.style.opacity = '0'; p.style.transform = 'translateY(4px)'; });
      var i = 0;
      (function tik() {
        if (i <= tekst.length) { typ.textContent = tekst.slice(0, i++); setTimeout(tik, 30); return; }
        prints.forEach(function (p, k) { setTimeout(function () { p.style.opacity = ''; p.style.transform = ''; }, 120 + k * 50); });
        setTimeout(function () { grid.classList.remove('is-printen'); grid.classList.add('is-klaar'); if (term) term.setAttribute('aria-busy', 'false'); }, 120 + prints.length * 50 + 200);
      })();
    }, { threshold: 0.3 });
    io.observe($('.ws-pk-term', grid) || grid);
  });

  /* ============================================================
     3b. HERO — de wisselende kop (27/11/2026)
         "Website laten maken" blijft staan; de regel eronder wisselt om
         de 4 seconden, teken voor teken via de tekenladder (# + : dan
         . - + #), zoals het wisselwoord op de home. De tekens staan niet
         als tekst in de h1 (pseudo-element met attr(data-c)): voor Google
         en schermlezers blijft de kop "Website laten maken die voor je
         werkt." Op de gsm staat de wisselregel op twee regels; het teken |
         in data-woorden is de plaats waar hij daar breekt.
         Pauzeert buiten beeld en in een verborgen tabblad. Minder
         beweging of geen JS: de vaste kop.
     ============================================================ */
  safe(function () {
    var kop = $('.ws-kop'), wis = kop && $('.ws-wissel', kop);
    if (!wis || reduce) return;
    var lijst = (wis.getAttribute('data-woorden') || '').split(';').filter(Boolean);
    if (lijst.length < 2) return;
    var STAP = 42, SCHUIF = 30, HOUD = 4000;   // tijd per tekentrede, vertraging per volgende letter, om de 4 s een nieuwe kop

    function Rij(el, woorden) {
      this.w = woorden; this.max = 0; this.cel = []; this.nuC = []; this.nuK = []; this.toon = woorden[0]; this.naar = ''; this.plan = null;
      for (var i = 0; i < woorden.length; i++) this.max = Math.max(this.max, woorden[i].length);
      for (i = 0; i < this.max; i++) { var s = document.createElement('span'); s.className = 'ws-t'; s.setAttribute('data-c', ''); el.appendChild(s); this.cel.push(s); this.nuC.push(''); this.nuK.push('ws-t'); }
      this.schrijf(this.toon);
    }
    Rij.prototype.zet = function (k, c, kl) {
      if (this.nuC[k] !== c) { this.nuC[k] = c; this.cel[k].setAttribute('data-c', c); }
      if (this.nuK[k] !== kl) { this.nuK[k] = kl; this.cel[k].className = kl; }
    };
    Rij.prototype.schrijf = function (w) { for (var k = 0; k < this.max; k++) this.zet(k, w.charAt(k), 'ws-t'); };
    /* per plaats: het oude teken zakt de ladder af, het nieuwe klimt op tot de letter; een letter die blijft, blijft staan */
    Rij.prototype.begin = function (i) {
      var van = this.toon, nw = this.w[i], n = Math.max(van.length, nw.length), p = [];
      for (var k = 0; k < n; k++) {
        var a = van.charAt(k), b = nw.charAt(k), q;
        if (a && a === b) { p.push(null); continue; }
        q = a && a !== ' ' ? ['#', '+', ':'] : [a || '', a || '', a || ''];
        if (b && b !== ' ') q.push('.', '-', '+', '#', b); else q.push(b || ' ');
        q.letter = !!b && b !== ' ';
        p.push(q);
      }
      this.plan = p; this.naar = nw;
    };
    Rij.prototype.stap = function (t) {
      if (!this.plan) return true;
      var klaar = true;
      for (var k = 0; k < this.plan.length; k++) {
        var q = this.plan[k]; if (!q) continue;
        var j = Math.floor((t - k * SCHUIF) / STAP), c, kl = 'ws-t';
        if (j < 0) { c = this.toon.charAt(k); klaar = false; }
        else if (j >= q.length - 1) c = q[q.length - 1];
        else { c = q[j]; klaar = false; if (c && c !== ' ') kl += (q.letter && j === q.length - 2) ? ' is-kop' : ' is-ruis'; }
        this.zet(k, c, kl);
      }
      if (klaar) this.af();
      return klaar;
    };
    Rij.prototype.af = function () { if (!this.plan) return; this.plan = null; this.toon = this.naar; this.schrijf(this.toon); };

    // computer en tablet: één regel. Gsm: twee regels (zie CSS: .ws-wd en .ws-wg)
    var d = mk('span', 'ws-wd'), g = mk('span', 'ws-wg'), g1 = mk('span', 'ws-wr'), g2 = mk('span', 'ws-wr');
    g.appendChild(g1); g.appendChild(g2); wis.appendChild(d); wis.appendChild(g);
    var rijen = [
      new Rij(d, lijst.map(function (s) { return s.replace('|', ''); })),
      new Rij(g1, lijst.map(function (s) { return s.split('|')[0].replace(/\s+$/, ''); })),
      new Rij(g2, lijst.map(function (s) { return s.split('|')[1] || ''; }))
    ];
    kop.classList.add('is-live');

    var nu = 0, t0 = 0, raf = 0, timer = 0, bezig = false, vis = true, shown = document.visibilityState !== 'hidden';
    function actief() { return vis && shown; }
    function stap(ts) {
      raf = 0;
      var klaar = true;
      for (var i = 0; i < rijen.length; i++) if (!rijen[i].stap(ts - t0)) klaar = false;
      if (klaar) { bezig = false; return; }
      raf = requestAnimationFrame(stap);
    }
    function wissel() {
      timer = 0;
      if (!actief()) return;
      nu = (nu + 1) % lijst.length;
      for (var i = 0; i < rijen.length; i++) rijen[i].begin(nu);
      bezig = true; t0 = performance.now(); raf = requestAnimationFrame(stap);
      timer = setTimeout(wissel, HOUD);                         // vaste maat: om de 4 s een nieuwe kop
    }
    function volgende() { clearTimeout(timer); timer = 0; if (actief()) timer = setTimeout(wissel, HOUD); }
    function sync() {
      if (actief()) { if (!timer) volgende(); return; }
      clearTimeout(timer); timer = 0;
      // pauze midden in een wissel: meteen de nieuwe kop, geen halve tekens laten staan
      if (bezig) { if (raf) cancelAnimationFrame(raf); raf = 0; bezig = false; for (var i = 0; i < rijen.length; i++) rijen[i].af(); }
    }
    watch(kop, function (on) { vis = on; sync(); });
    document.addEventListener('visibilitychange', function () { shown = document.visibilityState !== 'hidden'; sync(); });
    volgende();
  });

  /* ============================================================
     3. HERO — de bouwtafel: blauwdruk, inkleuren, gsm, live
        De eerste ronde speelt met CSS (ook zonder JS). JS gaat daarna
        langs de andere klanten, pauzeert buiten beeld en op vraag.
     ============================================================ */
  safe(function () {
    var fig = $('[data-ws-build]');
    if (!fig) return;
    var desk = $('.ws-desk .ws-ink', fig), phone = $('.ws-phone .ws-ink', fig);
    var bpD = $('.ws-desk .ws-bp', fig), bpM = $('.ws-phone .ws-bp', fig);
    var dom = $('[data-ws-dom]', fig), whos = $$('[data-ws-who]', fig), pbtn = $('[data-ws-pause]', fig), srEl = $('[data-ws-buildsr]', fig);
    var BUILD = 5200, HOLD = 4300, OUTMS = 420;
    var H = { i: 0, paused: false, off: false, hidden: document.visibilityState === 'hidden', timer: null };
    function running() { return !H.paused && !H.off && !H.hidden; }
    function sync() {
      fig.classList.toggle('is-paused', !running());
      if (H.timer) { if (running()) H.timer.start(); else H.timer.pause(); }
    }
    function sched(ms) { if (H.timer) H.timer.kill(); H.timer = new Timer(next, ms); if (running()) H.timer.start(); }
    function mark() {
      whos.forEach(function (b, k) { b.setAttribute('aria-pressed', k === H.i ? 'true' : 'false'); b.classList.remove('is-prog'); });
      var a = whos[H.i];
      if (a && !reduce && !H.paused) { void a.offsetWidth; a.style.setProperty('--dur', (BUILD + HOLD + OUTMS) + 'ms'); a.classList.add('is-prog'); }
    }
    function show(i) {
      var s = D.sites[i];
      if (!s) return;
      H.i = i;
      fig.setAttribute('data-site', s.id);
      imgSet(desk, s.id, 'desk'); desk.alt = s.alt_desk;
      imgSet(phone, s.id, 'gsm'); phone.alt = s.alt_gsm;
      bpSVG(bpD, s.desk, 'desk'); bpSVG(bpM, s.gsm, 'gsm');
      if (dom) dom.textContent = s.domein;
      if (srEl) srEl.textContent = fill(D.sr_hero, s);
      fig.classList.toggle('is-still', reduce || H.paused);
      fig.classList.remove('is-run'); void fig.offsetWidth; fig.classList.add('is-run');
      fig.classList.remove('is-out');
      mark();
      var nx = D.sites[(i + 1) % D.sites.length];
      if (nx) setTimeout(function () { preload(nx.id, [desk, phone]); }, 2400);
      if (!reduce) sched(BUILD + HOLD);
    }
    function go(i) {
      if (reduce || H.paused) { show(i); return; }
      fig.classList.add('is-out');
      setTimeout(function () { show(i); }, OUTMS);
    }
    function next() { go((H.i + 1) % D.sites.length); }
    whos.forEach(function (b, k) { b.addEventListener('click', function () { if (H.timer) H.timer.kill(); go(k); }); });
    if (pbtn) {
      if (reduce) pbtn.hidden = true;
      pbtn.addEventListener('click', function () {
        H.paused = !H.paused;
        pbtn.setAttribute('data-state', H.paused ? 'paused' : 'playing');
        pbtn.setAttribute('aria-label', H.paused ? U.play_aria : U.pause_aria);
        $('span', pbtn).textContent = H.paused ? U.play : U.pause;
        if (!H.paused) mark(); else whos.forEach(function (b) { b.classList.remove('is-prog'); });
        sync();
      });
    }
    watch(fig, function (v) { H.off = !v; sync(); }, 0.15);
    document.addEventListener('visibilitychange', function () { H.hidden = document.visibilityState === 'hidden'; sync(); });
    if (reduce) return;
    mark();
    sched(BUILD + HOLD);
    /* de volgende klant pas na de eerste ronde voorladen: zo telt hij niet mee in de eerlijke meting */
    setTimeout(function () { if (D.sites[1]) preload(D.sites[1].id, [desk, phone]); }, 6200);
  });

  /* ============================================================
     4. WAAROM — anatomie: elk punt licht het juiste stuk van een echte gsm-site op
     ============================================================ */
  safe(function () {
    var root = $('[data-ws-anat]');
    if (!root) return;
    var items = $$('.ws-an-i', root), btns = $$('.ws-an-b', root), hl = $('[data-ws-hl]', root), scr = $('.ws-an-scr', root), svg = $('[data-ws-lines]', root);
    var em = hl && $('em', hl), boxes = (D.an && D.an.gsm) || [], A = { i: 0, user: false, vis: false, t: 0 };
    function biggest(k, minY) {
      var best = null;
      boxes.forEach(function (b) { if (b.k !== k || b.y < (minY || 0)) return; if (!best || b.w * b.h > best.w * best.h + 0.5) best = b; });
      return best;
    }
    function boxFor(part) {
      if (part === 'scherm') return { x: 2, y: 1.5, w: 96, h: 97 };
      if (part === 'titel') {
        var t = biggest('titel'), x = biggest('tekst');
        if (t && x) { var x0 = Math.min(t.x, x.x), y0 = Math.min(t.y, x.y), x1 = Math.max(t.x + t.w, x.x + x.w), y1 = Math.max(t.y + t.h, x.y + x.h); return { x: x0, y: y0, w: x1 - x0, h: y1 - y0 }; }
        return t || x;
      }
      if (part === 'knop') return biggest('knop', 12);
      return biggest(part);
    }
    function lines() {
      if (!svg) return;
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      if (window.innerWidth < 1000 || !hl || hl.style.display === 'none') return;
      var r0 = root.getBoundingClientRect(), b = btns[A.i].getBoundingClientRect(), h = hl.getBoundingClientRect();
      var left = items[A.i].parentNode.classList.contains('ws-an-l');
      svg.setAttribute('viewBox', '0 0 ' + f1(r0.width) + ' ' + f1(r0.height));
      var sx = left ? b.right - r0.left + 14 : b.left - r0.left - 14, sy = b.top - r0.top + b.height / 2;
      var ex = left ? h.left - r0.left - 4 : h.right - r0.left + 4, ey = h.top - r0.top + Math.min(h.height / 2, 40);
      var dx = (ex - sx) * 0.5;
      var p = sv('path', { d: 'M' + f1(sx) + ' ' + f1(sy) + 'C' + f1(sx + dx) + ' ' + f1(sy) + ' ' + f1(ex - dx) + ' ' + f1(ey) + ' ' + f1(ex) + ' ' + f1(ey), pathLength: 1 }, svg);
      sv('circle', { cx: f1(sx), cy: f1(sy), r: 3.5 }, svg);
      sv('circle', { cx: f1(ex), cy: f1(ey), r: 4.5, 'class': 'e' }, svg);
      if (!reduce) anim(p, [{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], { duration: 520, easing: 'cubic-bezier(.2,.7,.2,1)', fill: 'both' });
    }
    function set(i) {
      A.i = i;
      btns.forEach(function (b, k) { b.setAttribute('aria-pressed', k === i ? 'true' : 'false'); });
      items.forEach(function (it, k) { it.classList.toggle('is-on', k === i); });
      var bx = boxFor(btns[i].getAttribute('data-part'));
      if (hl) {
        if (!bx) { hl.style.display = 'none'; } else {
          hl.style.display = '';
          var pad = 1.2;
          hl.style.left = Math.max(0, bx.x - pad) + '%'; hl.style.top = Math.max(0, bx.y - pad * 0.45) + '%';
          hl.style.width = Math.min(100, bx.w + pad * 2) + '%'; hl.style.height = Math.min(100, bx.h + pad * 0.9) + '%';
          hl.classList.toggle('is-low', bx.y > 70);
          if (em) em.textContent = (D.an.hl || [])[i] || '';
        }
      }
      root.classList.add('is-js');
      if (reduce) lines(); else setTimeout(lines, 360);
    }
    btns.forEach(function (b, k) { b.addEventListener('click', function () { A.user = true; set(k); }); });
    set(0);
    var rs = 0;
    window.addEventListener('resize', function () { cancelAnimationFrame(rs); rs = requestAnimationFrame(lines); });
    var img = $('.ws-an-img', root);
    if (img && !img.complete) img.addEventListener('load', lines);
    if (reduce) return;
    function tick() { A.t = 0; if (!A.user && A.vis) set((A.i + 1) % btns.length); }
    watch(root, function (v) { A.vis = v; if (v) lines(); }, 0.35);
    setInterval(function () { if (!document.hidden) tick(); }, 3600);
  });

  /* ============================================================
     5. ONS PLATFORM — een boeking op je site komt binnen in je CRM
     ============================================================ */
  safe(function () {
    var root = $('[data-ws-plat]');
    if (!root) return;
    var btn = $('[data-ws-bk]', root), again = $('[data-ws-again]', root), flow = $$('[data-ws-flow] li', root), sr = $('[data-ws-platsr]', root);
    var P = { busy: false, done: false, user: false, ts: [] };
    root.classList.remove('is-done'); root.classList.add('is-ready');
    function later(fn, ms) { P.ts.push(setTimeout(fn, reduce ? 0 : ms)); }
    function reset() {
      P.ts.forEach(clearTimeout); P.ts = [];
      root.classList.remove('is-press', 'is-send', 'is-in', 'is-done');
      flow.forEach(function (f) { f.classList.remove('is-on'); });
      if (again) again.hidden = true;
      if (sr) sr.textContent = '';
      P.done = false; P.busy = false;
    }
    function play() {
      if (P.busy) return;
      if (P.done) reset();
      P.busy = true;
      root.classList.add('is-press');
      later(function () { root.classList.add('is-send'); }, 260);
      later(function () { root.classList.add('is-in'); }, 980);
      flow.forEach(function (f, k) { later(function () { f.classList.add('is-on'); }, 1550 + k * 620); });
      later(function () {
        root.classList.add('is-done');
        P.busy = false; P.done = true;
        if (again) again.hidden = false;
        if (sr) sr.textContent = D.plat.sr_done;
      }, 1550 + flow.length * 620);
    }
    if (btn) btn.addEventListener('click', function () { P.user = true; if (!P.done) play(); });
    if (again) again.addEventListener('click', function () { P.user = true; reset(); setTimeout(play, reduce ? 0 : 200); });
    if (reduce) return;
    once(root, function () { setTimeout(function () { if (!P.user && !P.done && !P.busy) play(); }, 1100); }, 0.4);
  });

  /* ============================================================
     6. ECHT WERK — blauwdruk naast de live site, per klant, computer of gsm
     ============================================================ */
  safe(function () {
    var cmp = $('[data-ws-cmp]');
    if (!cmp) return;
    var view = $('[data-ws-cview]', cmp), knife = $('[data-ws-knife]', cmp);
    var bpD = $('.ws-cbp-d', cmp), bpM = $('.ws-cbp-m', cmp), imgD = $('.ws-cmp-d', cmp), imgM = $('.ws-cmp-m', cmp);
    var cdom = $('[data-ws-cdom]', cmp), toggles = $$('[data-ws-mode]', cmp);
    var list = $('[data-ws-cases]'), cases = $$('[data-ws-case]'), cbs = $$('[data-ws-caseb]'), wh = $('[data-ws-wh]');
    var C = { v: 50, user: false, i: 0 };
    if (list) list.classList.add('is-js');
    function set(v) {
      C.v = clamp(v, 0, 100);
      cmp.style.setProperty('--cut', C.v.toFixed(2));
      knife.setAttribute('aria-valuenow', String(Math.round(C.v)));
      knife.setAttribute('aria-valuetext', fill(U.slider_v, { p: Math.round(C.v) }));
    }
    function fromEvent(e) { var r = view.getBoundingClientRect(); return (e.clientX - r.left) / Math.max(1, r.width) * 100; }
    var drag = false;
    view.addEventListener('pointerdown', function (e) {
      if (e.button != null && e.button !== 0) return;
      C.user = true; drag = true; cmp.classList.add('is-drag');
      try { view.setPointerCapture(e.pointerId); } catch (x) {}
      set(fromEvent(e));
    });
    view.addEventListener('pointermove', function (e) { if (drag) set(fromEvent(e)); });
    ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function (n) { view.addEventListener(n, function () { drag = false; cmp.classList.remove('is-drag'); }); });
    knife.addEventListener('keydown', function (e) {
      var k = e.key, d = 0;
      if (k === 'ArrowRight' || k === 'ArrowUp') d = 5; else if (k === 'ArrowLeft' || k === 'ArrowDown') d = -5;
      else if (k === 'PageUp') d = 20; else if (k === 'PageDown') d = -20;
      else if (k === 'Home') { C.user = true; set(0); e.preventDefault(); return; } else if (k === 'End') { C.user = true; set(100); e.preventDefault(); return; }
      if (d) { C.user = true; set(C.v + d); e.preventDefault(); }
    });
    function mode(m) {
      cmp.setAttribute('data-mode', m);
      toggles.forEach(function (x) { x.setAttribute('aria-pressed', x.getAttribute('data-ws-mode') === m ? 'true' : 'false'); });
    }
    toggles.forEach(function (b) { b.addEventListener('click', function () { mode(b.getAttribute('data-ws-mode')); }); });
    function sweep() {
      if (reduce) return;
      var t = 0, from = C.v;
      C.user = false;
      Loop.add(function run(dt) {
        if (C.user) return false;
        t += dt * 1000;
        if (t < 900) { set(from + (88 - from) * easeIO(t / 900)); return true; }
        if (t < 2300) { set(88 + (14 - 88) * easeIO((t - 900) / 1400)); return true; }
        set(14 + (50 - 14) * easeIO(clamp((t - 2300) / 800, 0, 1)));
        return t < 3100;
      });
    }
    function pick(i, quiet) {
      var s = D.sites[i];
      if (!s) return;
      C.i = i;
      cases.forEach(function (c, k) { c.classList.toggle('is-on', k === i); });
      cbs.forEach(function (b, k) { b.setAttribute('aria-expanded', k === i ? 'true' : 'false'); });
      imgSet(imgD, s.id, 'desk'); imgD.alt = s.alt_desk;
      imgSet(imgM, s.id, 'gsm'); imgM.alt = s.alt_gsm;
      bpSVG(bpD, s.desk, 'desk'); bpSVG(bpM, s.gsm, 'gsm');
      if (cdom) cdom.textContent = s.domein;
      if (wh) wh.textContent = fill(D.h2b_t, s);
      if (!quiet) sweep();
    }
    cbs.forEach(function (b, k) { b.addEventListener('click', function () { if (k !== C.i) pick(k); }); });
    if (mobile.matches) mode('gsm');
    set(50);
    if (reduce) return;
    once(cmp, function () { if (!C.user) { set(50); sweep(); } }, 0.5);
  });

  /* ============================================================
     7. METEN — tonen wat de browser zelf zegt
     ============================================================ */
  safe(function () {
    var chip = $('[data-ws-chip]'), rulers = $('[data-ws-rulers]'), meet = $('#gemeten');
    var verdict = $('[data-ws-verdict]'), stamp = $('[data-ws-stamp]'), others = $('[data-ws-others]'), loadEl = $('[data-ws-load]'), lcpNote = $('[data-ws-lcpnote]');
    var sr = $('[data-ws-meetsr]'), micro = $('[data-ws-micro]'), reload = $('[data-ws-reload]');
    var T = D.meet, loaded = false, shown = false;
    function kb(b) { var k = b / 1024; return k >= 1024 ? (NF1 ? NF1.format(k / 1024) : (k / 1024).toFixed(1)) + ' MB' : num(Math.round(k)) + ' kB'; }
    function inMock(el) { return el && el.closest && el.closest('.ws-anat,.ws-cmp,.ws-plat-demo'); }
    function chipUpdate() {
      if (!chip) return;
      var span = $('span', chip);
      if (M.fcp != null && !M.bg) { span.textContent = fill(T.chip, { x: sec(M.fcp) }); chip.classList.add('is-done'); }
      else { span.textContent = D.hero.chip_fallback; chip.setAttribute('href', '#werk'); }
    }
    function freeze() {
      if (M.frozen) return;
      M.frozen = true; weigh();
      try { M.at = new Intl.DateTimeFormat(LOC, { hour: '2-digit', minute: '2-digit' }).format(new Date()); } catch (e) {}
    }
    function render() {
      if (shown || !rulers) return;
      shown = true;
      var vals = { fcp: M.fcp, lcp: (M.lcp != null && !inMock(M.lcpEl)) ? M.lcp : null, cls: M.clsOk ? M.cls : null, kb: M.own ? M.own / 1024 : null };
      if (M.lcp != null && inMock(M.lcpEl) && lcpNote) lcpNote.hidden = false;
      T.rows.forEach(function (r, i) {
        var row = $('[data-ws-m="' + r.k + '"]', rulers); if (!row) return;
        var v = vals[r.k];
        if (v == null) { row.classList.add('is-off'); $('[data-ws-v]', row).textContent = '–'; return; }
        var txt = r.k === 'cls' ? (NF2 ? NF2.format(v) : v.toFixed(2)) : (r.k === 'kb' ? kb(M.own) : sec(v));
        $('[data-ws-v]', row).textContent = txt;
        var p = clamp(v / r.max, 0.004, 1);
        var path = $('.ws-rv', row);
        path.style.transitionDelay = (i * 0.12) + 's';
        requestAnimationFrame(function () { path.style.strokeDashoffset = String(1 - p); });
      });
      if (others) others.textContent = (M.other || M.unknown) ? fill(T.others, { n: num(M.unknown + (M.other ? 1 : 0)) }) : '';
      if (loadEl) loadEl.textContent = M.load ? fill(T.load, { x: sec(M.load) }) : '';
      if (stamp && M.at) stamp.textContent = fill(U.measured_at, { t: M.at });
      var v;
      if (M.bg) v = T.v_bg; else if (M.bf) v = T.v_bf; else if (M.fcp == null && vals.lcp == null) v = T.v_none;
      else if (M.cache) v = T.v_cache; else if ((M.fcp || 0) > 1800 || (vals.lcp || 0) > 2500) v = T.v_slow; else v = T.v_good;
      if (verdict) verdict.textContent = v;
      if (sr && M.fcp != null) sr.textContent = fill(T.sr, { x: sec(M.fcp) });
      if (micro && M.fcp != null && !M.bg) micro.textContent = fill(D.cta.micro, { x: sec(M.fcp) });
    }
    function tryRender() { if (loaded) { freeze(); render(); } }
    function onLoad() {
      if (nav) try { var n2 = performance.getEntriesByType('navigation')[0]; M.load = n2 && n2.loadEventEnd ? t0(n2.loadEventEnd) : null; } catch (e) {}
      if (M.load == null) M.load = null;
      setTimeout(function () {
        /* meten tot kort na het laden: wat de bouwtafel daarna nog inlaadt (de volgende klant), telt niet mee */
        loaded = true; freeze(); chipUpdate();
        if (micro && M.fcp != null && !M.bg) micro.textContent = fill(D.cta.micro, { x: sec(M.fcp) });
        if (meetVisible) tryRender();
      }, 1200);
    }
    if (document.readyState === 'complete') onLoad(); else window.addEventListener('load', onLoad);
    var meetVisible = false;
    if (meet) once(meet, function () { meetVisible = true; tryRender(); }, 0.3);
    var early = function () { if (!loaded) return; freeze(); };
    ['pointerdown', 'keydown'].forEach(function (ev) { window.addEventListener(ev, early, { once: true, capture: true }); });
    window.addEventListener('pagehide', function () { freeze(); });
    if (reload) reload.addEventListener('click', function () { try { location.hash = 'gemeten'; } catch (e) {} location.reload(); });
  });

  /* ============================================================
     8. STUKLIJST EN ADD-ONS
     ============================================================ */
  safe(function () {
    var sl = $('[data-ws-sl]');
    if (!sl) return;
    var sec = sl.closest('section');
    var amt = $('[data-ws-amt]', sec), amtD = $('.ws-amt-d', amt), amtSr = $('.sr-only', amt), per = $('[data-ws-per]', sec), totSr = $('[data-ws-totsr]', sec), tbp = $('[data-ws-tbp]', sec);
    var btns = $$('.ws-addon', sec), on = {};
    var R = new Roll(amtD, D.base);
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        var id = b.getAttribute('data-ws-add'); on[id] = !on[id];
        b.setAttribute('aria-pressed', on[id] ? 'true' : 'false');
        var row = $('[data-ws-row="' + id + '"]', sl);
        if (row) {
          row.hidden = !on[id];
          if (on[id]) anim(row, [{ clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)' }], { duration: 450, easing: 'cubic-bezier(.6,.05,.2,1)' });
        }
        /* maandprijs; een eenmalig bedrag (data-once, bv. de AI-receptioniste) telt niet mee en staat als aparte regel eronder */
        var t = D.base, o = 0;
        btns.forEach(function (x) { if (on[x.getAttribute('data-ws-add')]) { t += +x.getAttribute('data-price'); o += +x.getAttribute('data-once') || 0; } });
        R.set(t, false); if (amtSr) amtSr.textContent = String(t);
        var any = t !== D.base;
        if (per) per.textContent = any ? U.per_sum : U.per;
        if (tbp) tbp.textContent = (D.lang === 'fr' ? t + ' €' : '€' + t) + ' / ' + U.per.replace(/^\S+\s/, '');
        $$('[data-ws-once]', sec).forEach(function (p) { p.hidden = !on[p.getAttribute('data-ws-once')]; });
        if (totSr) totSr.textContent = fill(U.total_sr, { t: t }) + (o ? ', + ' + (D.lang === 'fr' ? o + ' €' : '€' + o) + ' ' + (U.once_word || '') : '');
      });
    });
    sl.classList.add('is-js');
    $$('li', sl).forEach(function (li, i) { li.style.transitionDelay = (i * 0.06) + 's'; });
    if (reduce) sl.classList.add('is-drawn'); else once(sl, function () { sl.classList.add('is-drawn'); setTimeout(function () { $$('li', sl).forEach(function (li) { li.style.transitionDelay = ''; }); }, 1200); }, 0.2);
  });

  /* ============================================================
     9. STAPPEN · 10. SLOT-CTA
     ============================================================ */
  safe(function () {
    var ol = $('[data-ws-steps]');
    if (!ol) return;
    var steps = $$('.ws-step', ol);
    ol.classList.add('is-js');
    steps.forEach(function (s, i) {
      if (reduce) { s.classList.add('is-on'); return; }
      once(s, function () { setTimeout(function () { s.classList.add('is-on'); }, mobile.matches ? 0 : i * 180); }, 0.3);
    });
  });
  safe(function () {
    var blank = $('[data-ws-blank]'), btn = $('[data-ws-ctabtn]');
    if (!blank || !btn) return;
    if (reduce) { blank.classList.add('is-on'); return; }
    var on = function () { blank.classList.add('is-on'); };
    btn.addEventListener('pointerenter', on); btn.addEventListener('focus', on);
  });
})();
