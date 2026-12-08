/* Websites, ontwerp A: "Het colofon".
   Eén bewegend object: het proefvel in #werk. Het wisselt als je in het register over een zaak beweegt, erop tikt of
   er met het toetsenbord op komt. Nooit vanzelf. De lettertypes van de klant laden pas als de proef in beeld komt
   (FontFace + IntersectionObserver); tot dan staat het vel in Archivo met de fontnaam in de hoek. Is een lettertype
   binnen, dan komt er een nieuw vel in de plaats van het oude (zelfde maat), zodat er niets verschuift. */
(function () {
  'use strict';
  var stage = document.querySelector('.wa-stage');
  if (!stage) return;
  var root = document.documentElement;
  root.classList.add('wa-js');
  var links = [].slice.call(document.querySelectorAll('.wa-r[data-id]'));
  var vellen = [].slice.call(stage.querySelectorAll('.wa-vel[data-id]'));
  if (!links.length || !vellen.length) return;

  var BASE = '/assets/websites-a/fonts/';
  // familie, bestand, gewicht, stijl (zie scripts/paginas/websites/ontwerpen/a/fonts.py)
  var FONTS = {
    amakhosi: [['wa-playfair', 'playfair-400', '400', 'normal'], ['wa-playfair', 'playfair-400i', '400', 'italic'], ['wa-manrope', 'manrope-500', '500', 'normal']],
    clinic3d: [['wa-cormorant', 'cormorant-500', '500', 'normal'], ['wa-jost', 'jost-400', '400', 'normal'], ['wa-jost', 'jost-500', '500', 'normal']],
    bambine: [['wa-fraunces', 'fraunces-400', '400', 'normal'], ['wa-fraunces', 'fraunces-400i', '400', 'italic'], ['wa-mulish', 'mulish-500', '500', 'normal']],
    madelyn: [['wa-barlowc', 'barlowc-700', '700', 'normal'], ['wa-barlow', 'barlow-400', '400', 'normal']],
    kleinhof: [['wa-fraunces', 'fraunces-400', '400', 'normal'], ['wa-nunito', 'nunito-400', '400', 'normal']]
  };
  var kanFonts = 'FontFace' in window && document.fonts && typeof document.fonts.add === 'function';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var faces = {}, bezig = {}, inBeeld = false;
  var huidig = vellen[0].getAttribute('data-id');

  function face(d) {
    if (!faces[d[1]]) {
      var f = new FontFace(d[0], 'url(' + BASE + d[1] + '.woff2) format("woff2")', { weight: d[2], style: d[3], display: 'swap' });
      document.fonts.add(f);
      faces[d[1]] = f.load();
    }
    return faces[d[1]];
  }

  function vel(id) {
    for (var i = 0; i < vellen.length; i++) if (vellen[i].getAttribute('data-id') === id) return vellen[i];
    return null;
  }

  // vel in het lettertype van de klant zetten: nieuw papier in de plaats van het oude (geen verschuiving)
  function zet(id) {
    var v = vel(id);
    if (!v || !v.classList.contains('wa-fb')) return;
    var oud = v.querySelector('.wa-papier');
    if (oud && !oud.classList.contains('wa-ok')) {
      var nieuw = oud.cloneNode(true);
      nieuw.classList.add('wa-ok');
      oud.parentNode.replaceChild(nieuw, oud);
    }
    v.classList.remove('wa-fb');
  }

  function laad(id) {
    if (!kanFonts || !FONTS[id]) return Promise.resolve();
    if (!bezig[id]) {
      bezig[id] = Promise.all(FONTS[id].map(face)).then(function () { zet(id); }, function () { /* blijft in Archivo */ });
    }
    return bezig[id];
  }

  function zetAan(id) {
    if (!id || id === huidig || !vel(id)) return;
    huidig = id;
    vellen.forEach(function (v) {
      var aan = v.getAttribute('data-id') === id;
      v.classList.toggle('is-on', aan);
      v.classList.remove('wa-in');
      if (aan && !reduce) {
        void v.offsetWidth;
        v.classList.add('wa-in');
      }
    });
    links.forEach(function (a) {
      var aan = a.getAttribute('data-id') === id;
      a.classList.toggle('is-on', aan);
      if (aan) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
    });
    if (inBeeld) laad(id);
  }

  links[0].setAttribute('aria-current', 'true');
  var wacht = null;
  links.forEach(function (a) {
    var id = a.getAttribute('data-id');
    a.addEventListener('click', function (e) { e.preventDefault(); zetAan(id); });
    a.addEventListener('focus', function () { zetAan(id); });
    a.addEventListener('pointerenter', function (e) {
      if (e.pointerType !== 'mouse') return;
      if (inBeeld) laad(id);
      clearTimeout(wacht);
      wacht = setTimeout(function () { zetAan(id); }, 70);
    });
    a.addEventListener('pointerleave', function () { clearTimeout(wacht); });
  });

  // eerst laden wat je ziet, daarna rustig de rest (één zaak tegelijk)
  function rest() {
    var ids = Object.keys(FONTS).filter(function (k) { return !bezig[k]; });
    if (!ids.length) return;
    var later = window.requestIdleCallback || function (f) { return setTimeout(f, 400); };
    later(function () { laad(ids[0]).then(rest); });
  }
  function start() {
    if (inBeeld) return;
    inBeeld = true;
    laad(huidig).then(rest);
  }
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      for (var i = 0; i < es.length; i++) if (es[i].isIntersecting) { start(); io.disconnect(); break; }
    }, { rootMargin: '0px 0px 120px 0px' });
    io.observe(stage);
  } else {
    start();
  }

  // een link naar #p-<zaak> (bv. vanuit een ander tabblad) opent dat vel
  var h = location.hash.replace('#p-', '');
  if (h && vel(h)) zetAan(h);
})();
