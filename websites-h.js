/* Websites, ontwerp H: "Proefdruk".
   Eén bewegend object: het eerste scherm. De echte kop van een klantensite in haar eigen lettertype, zo groot als
   het scherm toelaat (gemeten met canvas, regels zo gebroken dat de letters zo groot mogelijk staan), in lagen:
   de eigen foto van de zaak diep erachter, een grote Aa in omtrek, dan de regels. Elke laag beweegt op haar eigen
   diepte met de muis en bij het scrollen. De bezoeker kiest de zaak (tik, hover, of slepen over het beeld); het
   hele scherm gaat over naar de letters en kleuren van die zaak. Nooit vanzelf, dus geen pauzeknop nodig: er
   loopt niets als niemand iets doet. Lettertypes (OFL, assets/websites-a/fonts/) via FontFace; die van de eerste
   zaak staan in een preload. Lager: de proefvellen laden hun lettertypes pas als ze bijna in beeld zijn. */
(function () {
  'use strict';
  var hero = document.querySelector('.wh-hero');
  var dataEl = document.getElementById('wh-data');
  if (!hero || !dataEl) return;
  var root = document.documentElement;
  root.classList.add('wh-js');
  var D;
  try { D = JSON.parse(dataEl.textContent); } catch (e) { return; }
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  var reduce = !!(mq && mq.matches);
  var S = {}, lijst = D.sites;
  lijst.forEach(function (s, i) { s.i = i; S[s.id] = s; });
  var kanFonts = 'FontFace' in window && document.fonts && typeof document.fonts.add === 'function';
  var faces = {};

  // ---------------------------------------------------------------- lettertypes
  function face(file, fam, w, st) {
    if (!faces[file]) {
      var f = new FontFace(fam, 'url(' + D.fonts + file + '.woff2) format("woff2")', { weight: w, style: st, display: 'swap' });
      document.fonts.add(f);
      faces[file] = f.load();
    }
    return faces[file];
  }
  function laadKop(s) {
    if (!kanFonts || !s.fd) return Promise.resolve();
    var p = [face(s.fd, 'wh-' + s.fam, s.gw, 'normal')];
    if (s.fi) p.push(face(s.fi, 'wh-' + s.fam, s.gw, 'italic'));
    return Promise.all(p);
  }
  function laadTekst(s) {
    if (!kanFonts || !s.ft) return Promise.resolve();
    return face(s.ft, 'wh-t-' + s.ft, s.tw, 'normal');
  }
  function familie(s, ok) { return (ok && s.fd ? '"wh-' + s.fam + '",' : '') + 'Archivo,system-ui,sans-serif'; }

  // ---------------------------------------------------------------- kleuren
  function kleuren(el, s) {
    s.kleur.split(';').forEach(function (d) {
      var i = d.indexOf(':');
      if (i > 0) el.style.setProperty(d.slice(0, i).trim(), d.slice(i + 1).trim());
    });
  }

  // ---------------------------------------------------------------- de kop op maat van het scherm
  var stage = hero.querySelector('.wh-stage');
  var cap = document.getElementById('wh-cap');
  var cv = document.createElement('canvas').getContext('2d');

  function woorden(kop) {
    var out = [], acc = false;
    kop.replace(/\|/g, ' ').split(' ').forEach(function (w) {
      if (!w) return;
      var a = acc || w.charAt(0) === '*';
      if (w.charAt(0) === '*') acc = true;
      if (w.indexOf('*', 1) > 0) acc = false;
      out.push({ t: w.replace(/\*/g, ''), a: a });
    });
    return out;
  }

  function meet(st, w, ff, t) { cv.font = st + ' ' + w + ' 100px ' + ff; return cv.measureText(t).width; }

  // alle manieren om de woorden over regels te verdelen (hoogstens 6 woorden): kies de grootste letter
  function pas(s, ok, W, H) {
    var ff = familie(s, ok), ws = woorden(s.kop), n = ws.length;
    var it = ok && s.ital ? 'italic' : 'normal';
    var b = ws.map(function (x) { return meet(x.a ? it : 'normal', s.gw, ff, x.t); });
    var sp = meet('normal', s.gw, ff, ' ');
    var lh = ok ? s.lh : 0.98, beste = null;
    for (var m = 0; m < (1 << (n - 1)); m++) {
      var regels = [[ws[0]]], br = [b[0]], max = 0;
      for (var k = 1; k < n; k++) {
        if (m & (1 << (k - 1))) { regels.push([ws[k]]); br.push(b[k]); } else { regels[regels.length - 1].push(ws[k]); br[br.length - 1] += sp + b[k]; }
      }
      if (regels.length > 5) continue;
      br.forEach(function (x) { if (x > max) max = x; });
      var size = Math.min(W * 100 / (max * 1.04), H / (regels.length * lh));
      if (!beste || size > beste.size * 1.02) beste = { size: size, regels: regels };
    }
    beste.size = Math.floor(Math.max(28, beste.size));
    beste.ff = ff; beste.lh = lh;
    return beste;
  }

  function vlak() {
    var oud = stage.querySelector('.wh-kop');
    var cs = getComputedStyle(oud || stage);
    var l = parseFloat(cs.left) || 0, r = parseFloat(cs.right) || 0;
    return { W: Math.max(200, stage.clientWidth - l - r), H: Math.max(120, stage.clientHeight) };
  }

  function bouw(s, ok) {
    var v = vlak(), f = pas(s, ok, v.W, v.H);
    var el = document.createElement('div');
    el.className = 'wh-kop wh-fit' + (ok && s.ital ? ' wh-it' : '');
    el.setAttribute('aria-hidden', 'true');
    el.setAttribute('lang', 'nl');
    el.style.fontFamily = f.ff;
    el.style.fontWeight = s.gw;
    el.style.fontSize = f.size + 'px';
    el.style.lineHeight = f.lh;
    el.style.setProperty('--n', f.regels.length);
    f.regels.forEach(function (regel, i) {
      var r = document.createElement('span'), binnen = document.createElement('span'), em = null;
      r.className = 'wh-kop-r';
      r.style.setProperty('--i', i);
      regel.forEach(function (w, j) {
        var t = (j ? ' ' : '') + w.t;
        if (w.a) {
          if (!em) { em = document.createElement('em'); binnen.appendChild(em); t = w.t; if (j) binnen.insertBefore(document.createTextNode(' '), em); }
          else t = ' ' + w.t;
          em.appendChild(document.createTextNode(t));
        } else { em = null; binnen.appendChild(document.createTextNode(t)); }
      });
      r.appendChild(binnen);
      el.appendChild(r);
    });
    return el;
  }

  function weg(el, anim) {
    if (!el) return;
    if (anim && !reduce) {
      el.classList.remove('wh-in');
      el.classList.add('wh-uit');
      setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 760);
    } else if (el.parentNode) el.parentNode.removeChild(el);
  }

  function zet(s, ok, anim) {
    var oud = [].slice.call(stage.querySelectorAll('.wh-kop:not(.wh-uit)'));
    var nieuw = bouw(s, ok);
    if (anim && !reduce) nieuw.classList.add('wh-in');
    stage.insertBefore(nieuw, cap);
    oud.forEach(function (o) { weg(o, anim); });
    kick();
  }

  // ---------------------------------------------------------------- de lagen erachter
  var diep = hero.querySelector('.wh-diep');
  function foto(s) {
    var oud = [].slice.call(diep.querySelectorAll('.wh-foto'));
    var im = new Image();
    im.alt = '';
    im.className = 'wh-foto wh-f-in';
    im.decoding = 'async';
    im.sizes = '(max-width: 760px) 100vw, 56vw';
    im.srcset = s.img + '-360.webp 360w, ' + s.img + '-600.webp 600w';
    im.src = s.img + '-600.webp';
    im.width = 600; im.height = 750;
    im.style.objectPosition = s.pos;
    var klaar = function () {
      if (huidig !== s) return;
      diep.appendChild(im);
      void im.offsetWidth;
      im.classList.add('is-on');
      setTimeout(function () { oud.forEach(function (o) { if (o.parentNode && huidig === s) o.parentNode.removeChild(o); }); }, reduce ? 0 : 1100);
    };
    (im.decode ? im.decode() : Promise.resolve()).then(klaar, klaar);
  }

  var aa = hero.querySelector('.wh-aa');
  function letters(s, ok) {
    var oud = aa.querySelector('span:not(.wh-a-uit)');
    var nu = document.createElement('span');
    nu.textContent = 'Aa';
    nu.style.fontFamily = familie(s, ok);
    nu.style.fontWeight = s.gw;
    if (ok && s.ital) nu.style.fontStyle = 'italic';
    if (oud && (reduce || oud.className === 'wh-a0')) { aa.removeChild(oud); oud = null; }
    if (!oud) {
      if (reduce) { aa.appendChild(nu); return; }
      nu.className = 'wh-a-in';
      aa.appendChild(nu);
      void nu.offsetWidth;
      nu.className = '';
      return;
    }
    nu.className = 'wh-a-in';
    aa.appendChild(nu);
    oud.className = 'wh-a-uit';
    void nu.offsetWidth;
    nu.className = '';
    setTimeout(function () { if (oud.parentNode) oud.parentNode.removeChild(oud); }, 700);
  }

  var meta = {
    a: hero.querySelector('.wh-meta-a'), f: hero.querySelector('.wh-meta-fn'), n: hero.querySelector('.wh-meta-n'),
    c: hero.querySelector('.wh-meta-c .wh-staal'), t: hero.querySelector('.wh-meta-t'), s: hero.querySelector('.wh-meta-s code')
  };
  function metaZet(s) {
    if (meta.a) { meta.a.href = s.href; meta.a.firstChild.nodeValue = s.domein + ' '; }
    if (meta.f) meta.f.textContent = s.fonts;
    if (meta.n) meta.n.textContent = s.wie;
    if (meta.c) { meta.c.style.background = s.theme; meta.c.parentNode.hidden = !s.theme; }
    if (meta.t) meta.t.textContent = s.theme;
    if (meta.s) meta.s.textContent = s.schema;
    if (cap) cap.textContent = s.cap;
  }

  // ---------------------------------------------------------------- wisselen
  var knoppen = [].slice.call(hero.querySelectorAll('.wh-k[data-id]'));
  var huidig = S[hero.getAttribute('data-id')] || lijst[0];
  var beurt = 0;

  function kies(id) {
    var s = S[id];
    if (!s || s === huidig) return;
    huidig = s;
    var mijn = ++beurt;
    alvast();
    hero.setAttribute('data-id', id);
    kleuren(hero, s);
    knoppen.forEach(function (k) {
      if (k.getAttribute('data-id') === id) k.setAttribute('aria-current', 'true'); else k.removeAttribute('aria-current');
    });
    metaZet(s);
    foto(s);
    // de oude kop gaat meteen weg, de nieuwe komt zodra haar letters er zijn (hoogstens 1,5 s wachten)
    [].slice.call(stage.querySelectorAll('.wh-kop:not(.wh-uit)')).forEach(function (o) { weg(o, true); });
    var klaar = false, t0 = Date.now();
    var toon = function (ok) {
      if (klaar || mijn !== beurt) return;
      // de nieuwe regels komen pas als de oude bijna weg zijn, anders lopen twee koppen door elkaar
      var rest = reduce ? 0 : 340 - (Date.now() - t0);
      if (rest > 0) { setTimeout(function () { toon(ok); }, rest); return; }
      klaar = true;
      zet(s, ok, true);
      letters(s, ok);
      if (!ok && s.fd && meta.f) meta.f.textContent = s.fonts + ' (' + D.fb + ')';
    };
    laadKop(s).then(function () { toon(!!kanFonts); }, function () { toon(false); });
    setTimeout(function () { toon(false); }, 1500);
  }

  // wie één keer wisselt, wil er wellicht meer zien: de letters en foto's van de andere zaken alvast ophalen
  var vooraf = false;
  function alvast() {
    if (vooraf) return;
    vooraf = true;
    lijst.forEach(function (s) {
      laadKop(s);
      var im = new Image();
      im.sizes = '(max-width: 760px) 100vw, 56vw';
      im.srcset = s.img + '-360.webp 360w, ' + s.img + '-600.webp 600w';
    });
  }

  function stap(d) { kies(lijst[(huidig.i + d + lijst.length) % lijst.length].id); }

  var wacht = null;
  var kiesVak = hero.querySelector('.wh-kies');
  if (kiesVak) kiesVak.addEventListener('pointerenter', alvast);
  knoppen.forEach(function (k) {
    var id = k.getAttribute('data-id');
    k.addEventListener('click', function (e) { e.preventDefault(); kies(id); });
    k.addEventListener('pointerenter', function (e) {
      if (e.pointerType !== 'mouse') return;
      laadKop(S[id]);
      clearTimeout(wacht);
      wacht = setTimeout(function () { kies(id); }, 160);
    });
    k.addEventListener('pointerleave', function () { clearTimeout(wacht); });
    k.addEventListener('keydown', function (e) {
      var d = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 0;
      if (!d) return;
      e.preventDefault();
      var n = knoppen[(knoppen.indexOf(k) + d + knoppen.length) % knoppen.length];
      n.focus();
      kies(n.getAttribute('data-id'));
    });
  });

  // slepen of vegen over het beeld: volgende of vorige zaak (verticaal scrollen blijft gewoon werken)
  var sx = null, sy = 0;
  hero.addEventListener('pointerdown', function (e) {
    if (e.button || (e.target.closest && e.target.closest('a,button'))) return;
    sx = e.clientX; sy = e.clientY;
  });
  hero.addEventListener('pointerup', function (e) {
    if (sx === null) return;
    var dx = e.clientX - sx, dy = e.clientY - sy;
    sx = null;
    if (Math.abs(dx) > 48 && Math.abs(dx) > Math.abs(dy) * 1.3) stap(dx < 0 ? 1 : -1);
  });
  hero.addEventListener('pointercancel', function () { sx = null; });

  // ---------------------------------------------------------------- diepte: muis en scroll
  var tx = 0, ty = 0, mx = 0, my = 0, raf = 0, heroZicht = true;
  function frame() {
    raf = 0;
    mx += (tx - mx) * 0.075; my += (ty - my) * 0.075;
    var p = Math.max(0, Math.min(1, (window.pageYOffset || 0) / Math.max(1, hero.offsetHeight)));
    var k = window.innerWidth <= 760 ? 0.35 : 1;
    // alleen transformaties, rechtstreeks op de lagen: geen herberekening van de hele hero per beeld
    diep.style.transform = 'translate3d(' + (mx * -18).toFixed(2) + 'px,' + (my * -12 + p * 110).toFixed(2) + 'px,0)';
    aa.style.transform = 'translate3d(' + (mx * 34 * k).toFixed(2) + 'px,' + (my * 22 * k - p * 70).toFixed(2) + 'px,0)';
    [].forEach.call(stage.querySelectorAll('.wh-fit'), function (kop) {
      var r = kop.children, n = r.length;
      for (var i = 0; i < n; i++) {
        r[i].style.transform = 'translate3d(' + (mx * k * (6 + i * 9)).toFixed(2) + 'px,' + (my * k * (3 + i * 4) - (n - i) * p * 42).toFixed(2) + 'px,0)';
      }
    });
    if (Math.abs(tx - mx) > 0.002 || Math.abs(ty - my) > 0.002) kick();
  }
  function kick() { if (!raf && !reduce && !document.hidden) raf = requestAnimationFrame(frame); }
  hero.addEventListener('pointermove', function (e) {
    if (e.pointerType !== 'mouse') return;
    var r = hero.getBoundingClientRect();
    tx = (e.clientX - r.left) / r.width * 2 - 1;
    ty = (e.clientY - r.top) / r.height * 2 - 1;
    kick();
  });
  hero.addEventListener('pointerleave', function () { tx = 0; ty = 0; kick(); });

  // ---------------------------------------------------------------- proefvellen
  var vellen = [].slice.call(document.querySelectorAll('.wh-vel[data-id]'));
  var zichtbaar = [];
  function vel(el) {
    var s = S[el.getAttribute('data-id')];
    if (!s || el.getAttribute('data-l')) return;
    el.setAttribute('data-l', '1');
    laadKop(s).then(function () {
      if (!s.fd) return;
      el.style.setProperty('--vf', '"wh-' + s.fam + '",Archivo,sans-serif');
      el.style.setProperty('--vw', s.gw);
      el.style.setProperty('--vl', '-.005em');
      el.classList.remove('wh-fb');
    }, function () {});
    laadTekst(s).then(function () { if (s.ft) el.style.setProperty('--vt', '"wh-t-' + s.ft + '",Archivo,sans-serif'); }, function () {});
  }
  function scrollVellen() {
    var h = window.innerHeight;
    zichtbaar.forEach(function (el) {
      var r = el.getBoundingClientRect();
      el.style.setProperty('--py', Math.max(-1, Math.min(1, (r.top + r.height / 2 - h / 2) / h)).toFixed(3));
    });
  }
  var rafS = 0;
  window.addEventListener('scroll', function () {
    if (reduce) return;
    if (heroZicht) kick();
    if (zichtbaar.length && !rafS) rafS = requestAnimationFrame(function () { rafS = 0; scrollVellen(); });
  }, { passive: true });

  if ('IntersectionObserver' in window) {
    var ioL = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { vel(e.target); ioL.unobserve(e.target); } });
    }, { rootMargin: '600px 0px' });
    var ioZ = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var i = zichtbaar.indexOf(e.target);
        if (e.isIntersecting && i < 0) zichtbaar.push(e.target);
        if (!e.isIntersecting && i >= 0) zichtbaar.splice(i, 1);
      });
      if (!reduce) scrollVellen();
    });
    // de proefvellen pas na het laden van de pagina volgen: hun lettertypes tellen niet mee voor het eerste scherm
    var volg = function () { vellen.forEach(function (v) { ioL.observe(v); ioZ.observe(v); }); };
    if (document.readyState === 'complete') volg(); else window.addEventListener('load', volg);
    new IntersectionObserver(function (es) { heroZicht = es[0].isIntersecting; }).observe(hero);
  } else {
    vellen.forEach(vel);
  }

  // ---------------------------------------------------------------- start
  // de eerste zaak verschijnt zodra haar letters er zijn; duurt dat te lang, dan eerst in Archivo
  var eerste = huidig, stand = 0;
  function begin(ok) {
    if (huidig !== eerste || stand === 2 || (stand === 1 && !ok)) return;
    stand = ok ? 2 : 1;
    zet(eerste, ok, true);
    letters(eerste, ok);
    if (meta.f) meta.f.textContent = eerste.fonts + (ok || !eerste.fd ? '' : ' (' + D.fb + ')');
  }
  laadKop(eerste).then(function () { begin(!!kanFonts); }, function () { begin(false); });
  setTimeout(function () { begin(false); }, 2600);

  var rt = null, bw = window.innerWidth, bh = window.innerHeight;
  window.addEventListener('resize', function () {
    clearTimeout(rt);
    rt = setTimeout(function () {
      // op de gsm verandert de hoogte bij het scrollen (adresbalk): alleen opnieuw zetten als het echt anders is
      if (window.innerWidth === bw && Math.abs(window.innerHeight - bh) < 120) return;
      bw = window.innerWidth; bh = window.innerHeight;
      var s = huidig;
      laadKop(s).then(function () { if (s === huidig) zet(s, !!kanFonts, false); }, function () {});
    }, 180);
  });
  if (mq && mq.addEventListener) mq.addEventListener('change', function (e) { reduce = e.matches; });
  document.addEventListener('visibilitychange', function () { if (!document.hidden) kick(); });
})();
