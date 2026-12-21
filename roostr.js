/* roostr.js: beweging en het proberen op /roostr. De gegevens (#roData) zijn een echt berekend rooster van de demoschool,
   zie scripts/paginas/roostr/. Zonder dit script blijft alle inhoud leesbaar. */
(function () {
  'use strict';
  var H = document.documentElement, $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var stil = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var D = JSON.parse($('#roData').textContent), L = D.lessen, DAG = ['maandag', 'dinsdag', 'woensdag', 'donderdag', 'vrijdag'];
  var EASE = 'cubic-bezier(.22,1,.36,1)';
  var esc = function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;'); };
  var lkr = function (l) { return D.leerkrachten[l.t]; };
  var klassen = function (l) { return l.k.map(function (k) { return D.klassen[k]; }).join(' en '); };
  var sleutel = function (d, p) { return d + '-' + p; };

  function cel(P, k, d, p) {
    return P.filter(function (x) { return x[1] === d && x[2] === p && L[x[0]].k.indexOf(k) > -1; })
      .sort(function (a, b) { return L[a[0]].v < L[b[0]].v ? -1 : 1; });
  }
  function tegel(P, k, d, p) {   // zelfde opbouw als tegel() in body.py
    var c = cel(P, k, d, p);
    if (!c.length) return ['is-leeg', ''];
    var naam = function (l) { return '<b data-k="' + esc(D.kort[l.v]) + '">' + esc(l.v) + '</b>'; };
    if (c.length > 1) return ['is-duo', c.map(function (x) { return '<i class="g-' + L[x[0]].g + '">' + naam(L[x[0]]) + '</i>'; }).join('')];
    var l = L[c[0][0]];
    return ['g-' + l.g, naam(l) + '<span>' + esc(lkr(l).n.replace(/^(Mevr\.|Dhr\.) /, '') + ', ' + D.lokalen[c[0][3]][0].replace('Labo wetenschappen', 'Labo')) + '</span>'];
  }
  function druk(groep, k) { $$('button', groep).forEach(function (b) { b.setAttribute('aria-pressed', String(+b.dataset.klas === k)); }); }
  function bijZicht(el, deel, fn) {
    if (!el) return;
    if (!('IntersectionObserver' in window)) return fn();
    var o = new IntersectionObserver(function (e) { if (e[e.length - 1].isIntersecting) { o.disconnect(); fn(); } }, { threshold: deel });
    o.observe(el);
  }

  /* ── hero: de lessen vliegen naar hun lesuur, daarna toont het bord één keer elke klas ── */
  (function () {
    var hero = $('[data-ro-hero]'), bord = $('[data-ro-bord]'), knop = $('[data-ro-klassen]'), T = $$('.ro-t', bord), klas = 0, klok = 0, bezig = false;
    function zet(k, wie) {
      if (k === klas || bezig) return;
      klas = k; druk(knop, k);
      T.forEach(function (t) {
        var d = +t.dataset.d, p = +t.dataset.p, n = tegel(D.rooster, k, d, p);
        var vul = function () { t.className = 'ro-t ' + n[0]; t.innerHTML = n[1]; };
        t.getAnimations && t.getAnimations().forEach(function (a) { a.cancel(); });
        if (stil || !t.animate || !t.offsetParent) return vul();
        var w = (d + p) * 34;
        t.animate([{ transform: 'perspective(600px) rotateX(0)' }, { transform: 'perspective(600px) rotateX(90deg)' }], { duration: 170, delay: w, easing: 'ease-in' }).onfinish = function () {
          vul(); t.animate([{ transform: 'perspective(600px) rotateX(-90deg)' }, { transform: 'perspective(600px) rotateX(0)' }], { duration: 320, easing: EASE });
        };
      });
    }
    knop.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { clearInterval(klok); zet(+b.dataset.klas); } });
    /* wijs een les aan: alle lessen van die leerkracht blijven staan */
    bord.addEventListener('pointerover', function (e) {
      var t = e.target.closest('.ro-t'); if (!t || e.pointerType !== 'mouse' || bezig) return;
      var c = cel(D.rooster, klas, +t.dataset.d, +t.dataset.p);
      if (!c.length) return bord.classList.remove('is-zoek');
      var wie = c.map(function (x) { return L[x[0]].t; });
      T.forEach(function (u) { u.classList.toggle('is-zelfde', cel(D.rooster, klas, +u.dataset.d, +u.dataset.p).some(function (x) { return wie.indexOf(L[x[0]].t) > -1; })); });
      bord.classList.add('is-zoek');
    });
    hero.addEventListener('pointerout', function (e) { if (!e.relatedTarget || !e.relatedTarget.closest || !e.relatedTarget.closest('.ro-hero .ro-t')) bord.classList.remove('is-zoek'); });

    function start() {
      var B = hero.getBoundingClientRect(), gat = $('.ro-gat').getBoundingClientRect(), laatste = 0;
      bezig = true;
      T.forEach(function (t, i) {
        var r = t.getBoundingClientRect(); if (!r.width) return;
        /* losse stapel: links en rechts van de tekst, nooit erover */
        var links = i % 2 === 0, z = (Math.sin(i * 91.7) + 1) / 2, y = (Math.sin(i * 47.3) + 1) / 2, h = Math.sin(i * 13.1) * 38;
        var breed = Math.max(40, gat.left - B.left), x0 = links ? B.left + z * breed * .8 : gat.right + z * breed * .8, y0 = B.top + B.height * (.55 + y * .42);
        var van = 'translate(' + (x0 - r.left - r.width / 2) + 'px,' + (y0 - r.top) + 'px) rotate(' + h + 'deg)';
        var w = 260 + ((+t.dataset.p) * 5 + (+t.dataset.d) * 3) % 37 * 42;
        laatste = Math.max(laatste, w);
        t.animate([{ opacity: 0, transform: van + ' scale(.7)' }, { opacity: 1, transform: van, offset: .2 }, { opacity: 1, transform: 'none' }], { duration: 1050, delay: w, easing: 'cubic-bezier(.5,0,.1,1)', fill: 'backwards' });
      });
      H.classList.remove('ro-wacht');
      setTimeout(function () {
        bezig = false; var n = 0;
        klok = setInterval(function () { if (document.hidden || hero.getBoundingClientRect().bottom < 200) return; if (++n > 4) return clearInterval(klok); zet(n % 4); if (n === 4) clearInterval(klok); }, 4200);
      }, laatste + 1100);
    }
    if (stil || !T[0].animate || scrollY > 300) { H.classList.remove('ro-wacht'); return; }
    H.classList.add('ro-wacht');
    var t0 = Date.now();
    (function wacht() { var l = document.getElementById('loader'); if (l && !/done/.test(l.className) && Date.now() - t0 < 3500) return setTimeout(wacht, 60); start(); })();
  })();

  /* ── verplaats zelf een les: dezelfde soort regels als in Roostr ── */
  (function () {
    var vak = $('[data-ro-speel]'), R = $('[data-ro-raster]'), zegEl = $('[data-ro-zeg]'), kies = $('[data-ro-kies]'), terug = $('[data-ro-terug]'), reset = $('[data-ro-reset]');
    var C = {}, P = D.rooster.map(function (x) { return x.slice(); }), klas = 0, op = null, vorige = [], oordeel = {}, aangeraakt = false;
    $$('.ro-c', R).forEach(function (c) { C[sleutel(c.dataset.d, c.dataset.p)] = c; });
    var laatsteUur = function (d) { return d === 2 ? 3 : 7; };
    var plek = function (d, p) { return DAG[d] + ' het ' + (p + 1) + (p === 0 || p === 7 ? 'ste' : 'de') + ' lesuur'; };
    var in_ = function (lijst, d, p) { return lijst.some(function (x) { return x[0] === d && x[1] === p; }); };

    function gaten(lijst) {  // lege lesuren tussen de eerste en de laatste les, per dag
      var n = 0;
      for (var d = 0; d < 5; d++) { var u = lijst.filter(function (x) { return x[1] === d; }).map(function (x) { return x[2]; }).filter(function (x, i, a) { return a.indexOf(x) === i; }); if (u.length) n += Math.max.apply(0, u) - Math.min.apply(0, u) + 1 - u.length; }
      return n;
    }
    function tel(Q) {
      var k = 0, t = 0, w = 0;
      D.klassen.forEach(function (_, i) { k += gaten(Q.filter(function (x) { return L[x[0]].k.indexOf(i) > -1; })); });
      D.leerkrachten.forEach(function (l, i) { var e = Q.filter(function (x) { return L[x[0]].t === i; }); t += gaten(e); w += e.filter(function (x) { return in_(l.liever, x[1], x[2]); }).length; });
      return { klas: k, lkr: t, wens: w };
    }
    /* Q = alle andere lessen. Geeft een reden terug als de les hier niet kan, anders een vrij lokaal. */
    function past(les, d, p, Q, voorkeur) {
      var l = L[les], t = lkr(l), dan = Q.filter(function (x) { return x[1] === d && x[2] === p; });
      if (in_(t.nee, d, p)) return { nee: t.n + ' is ' + DAG[d] + (d === 2 ? 'voormiddag' : '') + ' niet beschikbaar.' };
      var bots = dan.filter(function (x) { return L[x[0]].t === l.t; })[0];
      if (bots) return { nee: t.n + ' geeft dan al ' + L[bots[0]].v + ' aan ' + klassen(L[bots[0]]) + '.' };
      var kan = D.lokalen.map(function (r, i) { return i; }).filter(function (i) { return D.lokalen[i][1] === l.r; });
      var vrij = kan.filter(function (i) { return !dan.some(function (x) { return x[3] === i; }); });
      if (!vrij.length) { var w = dan.filter(function (x) { return kan.indexOf(x[3]) > -1; })[0]; return { nee: (kan.length > 1 ? 'Alle lokalen zijn dan bezet.' : D.lokalen[kan[0]][0] + ' is dan bezet door ' + klassen(L[w[0]]) + '.') }; }
      return { lokaal: vrij.indexOf(voorkeur) > -1 ? voorkeur : vrij[0] };
    }
    function bekijk(x, d, p) {
      var l = L[x[0]], daar = cel(P, klas, d, p), m = daar[0];
      if (daar.length > 1) return { s: 'niet', w: 'Latijn en STEM staan tegelijk voor ' + klassen(L[m[0]]) + '. Die keuzevakken blijven in dit voorbeeld samen staan.' };
      if (m && m[0] === x[0]) return { s: 'zelfde' };
      if (m && L[m[0]].vast) return { s: 'niet', w: L[m[0]].v + ' is een blok van twee lesuren. Dat blijft in dit voorbeeld staan.' };
      var Q = P.filter(function (y) { return y !== x && y !== m; }), a = past(x[0], d, p, Q, x[3]);
      if (a.nee) return { s: 'niet', w: a.nee };
      var N = Q.concat([[x[0], d, p, a.lokaal]]), b;
      if (m) { b = past(m[0], x[1], x[2], N, m[3]); if (b.nee) return { s: 'niet', w: 'Dan moet ' + L[m[0]].v + ' naar ' + plek(x[1], x[2]) + ', maar dat gaat niet. ' + b.nee }; N.push([m[0], x[1], x[2], b.lokaal]); }
      var w = [], oud = tel(P), nu = tel(N);
      var dubbel = function (y, dag) { return N.filter(function (z) { return z[0] === y[0] && z[1] === dag; }).length > 1; };
      if (dubbel(x, d)) w.push(D.klassen[klas] + ' heeft dan twee keer ' + l.v + ' op dezelfde dag.');
      if (m && dubbel(m, x[1])) w.push(D.klassen[klas] + ' heeft dan twee keer ' + L[m[0]].v + ' op dezelfde dag.');
      if (in_(lkr(l).liever, d, p)) w.push(lkr(l).n + ' geeft dan liever geen les.');
      if (m && in_(lkr(L[m[0]]).liever, x[1], x[2])) w.push(lkr(L[m[0]]).n + ' geeft ' + plek(x[1], x[2]) + ' liever geen les.');
      if (nu.klas > oud.klas) w.push(D.klassen[klas] + ' krijgt een springuur.');
      if (nu.lkr > oud.lkr) D.leerkrachten.forEach(function (t, i) { var f = function (y) { return L[y[0]].t === i; }; if (gaten(N.filter(f)) > gaten(P.filter(f))) w.push(t.n + ' krijgt een springuur.'); });
      if (!m && !cel(N, klas, x[1], 0).length && x[2] === 0) w.push(D.klassen[klas] + ' begint ' + DAG[x[1]] + ' dan later.');
      var ok = m ? l.v + ' en ' + L[m[0]].v + ' wisselen van plaats.' : l.v + ' schuift naar een vrij lesuur.';
      return { s: w.length ? 'liever' : 'kan', w: w.length ? w.join(' ') : ok, N: N, ok: ok };
    }
    function zeg(s, kop, tekst) { zegEl.className = 'ro-zeg ' + (s || ''); zegEl.innerHTML = '<b>' + esc(kop) + '</b><p>' + esc(tekst) + '</p>'; }
    function teken() {
      Object.keys(C).forEach(function (k) {
        var c = C[k], d = +c.dataset.d, p = +c.dataset.p; if (c.disabled) return;
        var n = tegel(P, klas, d, p); c.className = 'ro-c ' + n[0]; c.firstChild.innerHTML = n[1];
        var in2 = cel(P, klas, d, p).map(function (x) { return L[x[0]].v + ', ' + lkr(L[x[0]]).n; }).join(' en ');
        c.setAttribute('aria-label', plek(d, p) + ': ' + (in2 || 'vrij'));
      });
      var t = tel(P); $$('[data-tel]', vak).forEach(function (e) { e.textContent = t[e.dataset.tel]; });
      terug.disabled = reset.disabled = !vorige.length;
    }
    function laatLos() {
      op = null; oordeel = {};
      Object.keys(C).forEach(function (k) { C[k].classList.remove('kan', 'liever', 'niet', 'is-op', 'is-doel'); });
    }
    function pak(d, p) {
      laatLos();
      var c = cel(P, klas, d, p), l = c[0] && L[c[0][0]];
      if (!l) return zeg('', 'Dit lesuur is vrij.', 'Kies eerst een les, dan zie je of ze hiernaartoe kan.');
      if (l.vast) return zeg('', c.length > 1 ? 'Latijn en STEM horen samen.' : l.v + ' is een blok van twee lesuren.', 'In Roostr verplaats je die in hun geheel. In dit voorbeeld blijven ze staan. Kies een andere les.');
      op = c[0]; C[sleutel(d, p)].classList.add('is-op');
      Object.keys(C).forEach(function (k) {
        var e = C[k], y = +e.dataset.d, z = +e.dataset.p; if (e.disabled || (y === d && z === p)) return;
        var o = bekijk(op, y, z); if (o.s === 'zelfde') return; oordeel[k] = o;
        e.style.setProperty('--w', stil ? '0s' : (Math.abs(y - d) + Math.abs(z - p)) * .035 + 's');
        e.classList.add(oordeel[k].s);
      });
      var n = Object.keys(oordeel).filter(function (k) { return oordeel[k].s === 'kan'; }).length;
      zeg('', l.v + ' van ' + lkr(l).n + ' is opgepakt.', (n === 1 ? 'Eén ander lesuur kan' : n ? n + ' andere lesuren kunnen' : 'Geen enkel ander lesuur kan') + ' zonder iets te verstoren. Kies een plaats of wijs er een aan voor de uitleg.');
    }
    var KOP = { kan: 'Dit kan.', liever: 'Dit kan, maar liever niet.', niet: 'Dit kan niet.' };
    function wijs(c) {
      var o = c && oordeel[sleutel(c.dataset.d, c.dataset.p)];
      $$('.is-doel', R).forEach(function (e) { if (e !== c) e.classList.remove('is-doel'); });
      if (!op || !o || c.classList.contains('is-doel')) return;
      c.classList.add('is-doel'); zeg(o.s, KOP[o.s], o.w);
    }
    function leg(c, vanaf) {
      var o = oordeel[sleutel(c.dataset.d, c.dataset.p)], van = C[sleutel(op[1], op[2])]; if (!o) return;
      if (o.s === 'niet') { zeg('niet', KOP.niet, o.w); c.classList.remove('is-nee'); void c.offsetWidth; c.classList.add('is-nee'); return; }
      var ruil = cel(P, klas, +c.dataset.d, +c.dataset.p).length, a = vanaf || van.getBoundingClientRect(), b = c.getBoundingClientRect(), v = van.getBoundingClientRect();
      vorige.push(P); P = o.N; laatLos(); teken();
      zeg(o.s, 'Verplaatst.', o.s === 'kan' ? o.w : o.ok + ' Let op: ' + o.w);
      if (!stil && c.animate) {
        var vlieg = function (e, r1, r2) { e.style.zIndex = 4; e.firstChild.animate([{ transform: 'translate(' + (r1.left - r2.left) + 'px,' + (r1.top - r2.top) + 'px)' }, { transform: 'none' }], { duration: 480, easing: EASE }).onfinish = function () { e.style.zIndex = ''; }; };
        vlieg(c, a, b); if (ruil) vlieg(van, b, v);
      }
    }
    function klik(c) {
      aangeraakt = true;
      var d = +c.dataset.d, p = +c.dataset.p;
      if (!op) return pak(d, p);
      if (op[1] === d && op[2] === p) { laatLos(); return zeg('', 'Kies een les in het rooster.', 'Dan kleurt Roostr elk lesuur.'); }
      leg(c);
    }
    /* slepen met de muis of pen; op een aanraakscherm is het tikken en tikken, zodat scrollen blijft werken */
    var sleep = null, slik = false;
    R.addEventListener('pointerdown', function (e) {
      slik = false;
      var c = e.target.closest('.ro-c'); if (!c || c.disabled || e.button || e.pointerType === 'touch') return;
      sleep = { c: c, x: e.clientX, y: e.clientY, g: null };
    });
    addEventListener('pointermove', function (e) {
      if (!sleep) return;
      if (!sleep.g) {
        if (Math.hypot(e.clientX - sleep.x, e.clientY - sleep.y) < 6) return;
        aangeraakt = true; pak(+sleep.c.dataset.d, +sleep.c.dataset.p); slik = true;
        if (!op) { sleep = null; return; }
        var r = sleep.c.getBoundingClientRect(), g = sleep.c.cloneNode(true);
        g.className = 'ro-c ro-sleep g-' + L[op[0]].g; g.style.width = r.width + 'px'; g.style.height = r.height + 'px'; g.style.left = r.left + 'px'; g.style.top = r.top + 'px';
        g.setAttribute('aria-hidden', 'true'); $('.ro-main').appendChild(g); sleep.g = g; sleep.c.firstChild.style.opacity = .25;
      }
      e.preventDefault(); sleep.g.style.translate = (e.clientX - sleep.x) + 'px ' + (e.clientY - sleep.y) + 'px';
      var o = document.elementFromPoint(e.clientX, e.clientY); wijs(o && o.closest('.ro-raster .ro-c'));
    }, { passive: false });
    function einde(e) {
      if (!sleep) return; var s = sleep; sleep = null; if (!s.g) return;
      var r = s.g.getBoundingClientRect(); s.g.remove(); s.c.firstChild.style.opacity = '';
      var o = e.type === 'pointerup' && document.elementFromPoint(e.clientX, e.clientY), c = o && o.closest('.ro-raster .ro-c');
      if (c && !c.disabled && c !== s.c) leg(c, r);
      setTimeout(function () { slik = false; }, 0);
    }
    addEventListener('pointerup', einde); addEventListener('pointercancel', einde);
    R.addEventListener('dragstart', function (e) { e.preventDefault(); });
    R.addEventListener('click', function (e) { var c = e.target.closest('.ro-c'); if (!c || c.disabled) return; if (slik) { slik = false; return; } klik(c); });
    R.addEventListener('pointerover', function (e) { if (!sleep && e.pointerType !== 'touch') wijs(e.target.closest('.ro-c')); });
    R.addEventListener('focusin', function (e) { if (e.target.matches('.ro-c:focus-visible')) wijs(e.target); });
    R.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && op) { laatLos(); return zeg('', 'Kies een les in het rooster.', 'Dan kleurt Roostr elk lesuur.'); }
      var s = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key], c = e.target.closest('.ro-c'); if (!s || !c) return;
      e.preventDefault();
      for (var d = +c.dataset.d + s[0], p = +c.dataset.p + s[1]; C[sleutel(d, p)]; d += s[0], p += s[1]) if (!C[sleutel(d, p)].disabled) return C[sleutel(d, p)].focus();
    });
    kies.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; aangeraakt = true; klas = +b.dataset.klas; druk(kies, klas); laatLos(); teken(); zeg('', 'Dit is het rooster van ' + D.klassen[klas] + '.', 'Kies een les. De andere klassen tellen gewoon mee.'); });
    terug.addEventListener('click', function () { P = vorige.pop(); laatLos(); teken(); zeg('', 'De laatste verplaatsing is ongedaan gemaakt.', 'Kies een les om verder te gaan.'); });
    reset.addEventListener('click', function () { P = D.rooster.map(function (x) { return x.slice(); }); vorige = []; laatLos(); teken(); zeg('', 'Het rooster staat weer zoals Roostr het berekende.', 'Kies een les om opnieuw te beginnen.'); });
    teken();
    /* één keer voordoen: de les Mens & samenleving op vrijdag is al opgepakt als het rooster in beeld komt */
    bijZicht(R, .45, function () {
      if (aangeraakt) return;
      var w = P.filter(function (x) { return L[x[0]].v === 'Mens & samenleving' && L[x[0]].k[0] === 0 && x[1] === 4; })[0];
      if (w) pak(w[1], w[2]);
    });
    window.roostrDemo = { bekijkAlles: function (k) { klas = k; var n = { per: {} }; P.forEach(function (x) { if (L[x[0]].vast || L[x[0]].k[0] !== k) return; Object.keys(C).forEach(function (s) { var c = C[s]; if (c.disabled || (+c.dataset.d === x[1] && +c.dataset.p === x[2])) return; var o = bekijk(x, +c.dataset.d, +c.dataset.p).s; n[o] = (n[o] || 0) + 1; if (o === 'kan') { var q = L[x[0]].v + ' ' + x[1] + '-' + x[2]; n.per[q] = (n.per[q] || 0) + 1; } }); }); return n; }, tel: function () { return tel(P); } };
  })();

  /* ── de ingreep: toepassen, opnieuw berekenen, zes lessen verschuiven ── */
  (function () {
    var S = $('[data-ro-ingreep]'), b = $('[data-ro-doe]'), stap = 0, weg = $$('.is-weg', S);
    function wissel(i) { var d = i.style.getPropertyValue('--d'), p = i.style.getPropertyValue('--p'); i.style.setProperty('--d', i.dataset.nd); i.style.setProperty('--p', i.dataset.np); i.dataset.nd = d; i.dataset.np = p; }
    b.addEventListener('click', function () {
      if (stap === 0) { stap = 1; S.classList.add('is-stap1'); b.textContent = 'Opnieuw berekenen'; return; }
      if (stap === 1) {
        stap = 2; b.disabled = true; b.textContent = 'Berekenen...'; S.classList.remove('is-stap1'); S.classList.add('is-klaar', 'is-vlucht');
        weg.forEach(function (i, n) { setTimeout(function () { wissel(i); }, stil ? 0 : 350 + n * 170); });
        setTimeout(function () { S.classList.remove('is-vlucht'); b.disabled = false; b.textContent = 'Toon het vorige rooster'; }, stil ? 0 : 2300);
        return;
      }
      stap = 0; weg.forEach(wissel); S.classList.remove('is-klaar'); b.textContent = 'Toepassen';
    });
  })();

  /* ── de ochtend: de wijzers lopen mee met het scrollen ── */
  (function () {
    var S = $('[data-ro-ochtend]'), li = $$('li[data-min]', S), u = $('[data-wz="u"]', S), m = $('[data-wz="m"]', S), wacht = false, nu = -1;
    function loop() {
      wacht = false;
      var h = innerHeight, r = S.getBoundingClientRect(); if (r.bottom < 0 || r.top > h) return;
      var mid = h * .5, Y = li.map(function (e) { var q = e.getBoundingClientRect(); return q.top + Math.min(q.height / 2, 90); }), M = li.map(function (e) { return +e.dataset.min; }), i = 0;
      while (i < Y.length - 1 && Y[i + 1] < mid) i++;
      var f = i < Y.length - 1 ? Math.max(0, Math.min(1, (mid - Y[i]) / (Y[i + 1] - Y[i]))) : 0, t = stil ? M[i] : M[i] + f * ((M[i + 1] || M[i]) - M[i]);
      u.style.transform = 'rotate(' + t / 2 + 'deg)'; m.style.transform = 'rotate(' + t * 6 + 'deg)';
      var k = f > .5 ? i + 1 : i;
      if (k !== nu) { nu = k; $('[data-nu]', S).innerHTML = '<b>' + esc($('time', li[k]).textContent) + '</b>' + esc($('h3', li[k]).textContent); li.forEach(function (e, n) { e.classList.toggle('is-nu', n === k); }); }
    }
    var vraag = function () { if (!wacht) { wacht = true; requestAnimationFrame(loop); } };
    S.classList.add('is-live'); li[0].classList.add('is-nu');
    addEventListener('scroll', vraag, { passive: true }); addEventListener('resize', vraag); loop();
  })();

  /* ── wie ziet wat ── */
  (function () {
    var U = $('[data-ro-rol]'), I = $$(':scope > li', U);
    U.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-rol]'); if (!b) return;
      var li = b.closest('li'), smal = innerWidth < 901, dicht = smal && li.classList.contains('is-aan'), y = b.getBoundingClientRect().top;
      I.forEach(function (x) { var a = x === li && !dicht; x.classList.toggle('is-aan', a); $('button', x).setAttribute('aria-expanded', String(a)); });
      if (smal) scrollBy({ top: b.getBoundingClientRect().top - y, behavior: 'instant' });
    });
  })();

  /* ── balken, kolommen en het slot komen één keer binnen ── */
  if (!stil) {
    $$('.ro-baan').forEach(function (b, n) { $$('i', b).forEach(function (i, k) { i.style.setProperty('--w', n * .07 + k * .12 + 's'); }); });
    $$('.ro-kolommen li').forEach(function (l, n) { l.style.setProperty('--w', .2 + n * .14 + 's'); });
    $$('.ro-slot .ro-t').forEach(function (t, n) { t.style.setProperty('--x', (n % 4 < 2 ? '-' : '') + '60vw'); t.style.setProperty('--w', (n * 7 % 16) * .04 + 's'); });
    [['[data-ro-jaar]', '.ro-banen', .15], ['[data-ro-start]', '.ro-kolommen', .5], ['[data-ro-slot]', null, .3]].forEach(function (x) {
      var s = $(x[0]); s.classList.add('wacht'); bijZicht(x[1] ? $(x[1], s) : s, x[2], function () { s.classList.remove('wacht'); });
    });
  }
})();
