/* Websites, ontwerp D "Twee lezers" (8/12/2026).
   Eén schakelaar: Mens of Google. In de stand Google toont de pagina wat een zoekmachine ervan leest, gehaald uit
   de echte DOM van deze pagina: de kopniveaus (h1, h2, h3), de adressen van de links, de alt-tekst in plaats van
   elk beeld, de head (title, description, lang, robots) en de prijs als gestructureerde gegevens. Die gegevens komen
   uit de JSON-LD als die er is (definitieve pagina); in de voorvertoning, die geen JSON-LD heeft, uit de
   data-attributen van #prijs, met het label "Voorbeeld". Geen score, geen oordeel.
   Zonder JS blijft de schakelaar verborgen (hidden) en is dit de gewone pagina. Bij minder beweging: wisselen
   zonder animatie (CSS). */
(function () {
  'use strict';
  var d = document, root = d.documentElement, main = d.getElementById('main');
  var wrap = d.querySelector('[data-wd-schakelaar]');
  if (!main || !wrap || !('querySelectorAll' in d)) return;
  var T = {};
  try { T = JSON.parse(wrap.getAttribute('data-wd-t')) || {}; } catch (e) { return; }
  var live = d.querySelector('[data-wd-live]');
  var stand = 'mens', gebouwd = false, mini = null;
  var each = function (sel, f, ctx) { Array.prototype.forEach.call((ctx || main).querySelectorAll(sel), f); };

  function el(tag, cls, txt) {
    var e = d.createElement(tag);
    if (cls) e.className = cls;
    if (txt != null) e.textContent = txt;
    return e;
  }
  function kv(k, v, cls) {          // één regel "sleutel  waarde"
    var r = el('div', 'wd-kv' + (cls ? ' ' + cls : ''));
    r.appendChild(el('i', null, k));
    r.appendChild(el('span', null, v));
    return r;
  }

  /* ---------------------------------------------------------------- wat Google leest, uit de DOM */
  function koppen() {
    each('h1, h2, h3', function (h) {
      var n = h.tagName.toLowerCase(), t = el('span', 'wd-tag wd-tag-' + n);
      t.setAttribute('aria-hidden', 'true');
      t.appendChild(el('b', null, '<' + n + '>'));
      var s = h.parentElement.closest('[id]');
      if (n !== 'h3' && s && s !== main && s.querySelector('h1, h2, h3') === h) t.appendChild(el('i', null, '#' + s.id));
      h.insertBefore(t, h.firstChild);
    });
  }
  function links() {
    each('a[href]', function (a) {
      var h = a.getAttribute('href'), x = [h];
      if (a.hasAttribute('hreflang')) x.push('hreflang="' + a.getAttribute('hreflang') + '"');
      if (a.target === '_blank') x.push('target="_blank"');
      var l = el('span', 'wd-href', x.join(' '));
      l.title = h;
      a.insertAdjacentElement('afterend', l);
    });
  }
  function beelden() {
    each('img', function (im) {
      var w = +im.getAttribute('width'), h = +im.getAttribute('height'), alt = im.getAttribute('alt') || '';
      var b = el('span', 'wd-alt');
      if (w >= 300 && h) b.style.aspectRatio = w + ' / ' + h; else b.classList.add('wd-alt-klein');
      b.appendChild(el('b', null, '<img>'));
      b.appendChild(el('span', null, alt ? 'alt="' + alt + '"' : 'alt="" (' + T.alt_leeg + ')'));
      im.insertAdjacentElement('afterend', b);
    });
  }
  function legende() {
    var u = el('ul', 'wd-g wd-legende'), sym = ['<h1> <h2> <h3>', '→', 'alt', 'schema'];
    (T.legende || []).forEach(function (t, i) {
      var li = el('li');
      li.appendChild(el('b', null, sym[i] || ''));
      li.appendChild(el('span', null, t));
      u.appendChild(li);
    });
    return u;
  }
  function head() {
    var p = el('div', 'wd-g wd-head'), m = function (n) {
      var x = d.querySelector('meta[name="' + n + '"]');
      return x ? x.getAttribute('content') : '';
    };
    p.appendChild(el('p', 'wd-g-kop', T.head));
    p.appendChild(kv('<title>', d.title));
    p.appendChild(kv('description', m('description')));
    p.appendChild(kv('lang', root.getAttribute('lang') || ''));
    var rb = m('robots');
    p.appendChild(kv('robots', rb));
    var c = d.querySelector('link[rel="canonical"]');
    if (c) p.appendChild(kv('canonical', c.getAttribute('href')));
    if (/noindex/.test(rb)) p.appendChild(el('p', 'wd-g-noot', T.noindex));
    return p;
  }

  /* de Offers: uit de JSON-LD, of (voorvertoning) uit de data-attributen van #prijs */
  function offersUitLd() {
    var s = d.querySelector('script[type="application/ld+json"]');
    if (!s) return null;
    try {
      var j = JSON.parse(s.textContent), g = j['@graph'] || [j];
      for (var i = 0; i < g.length; i++) if (g[i]['@type'] === 'Service' && g[i].offers) return [].concat(g[i].offers);
    } catch (e) {}
    return null;
  }
  function offersUitDom() {
    return Array.prototype.map.call(d.querySelectorAll('#prijs [data-wd-offer]'), function (o) {
      var sp = Array.prototype.map.call(o.querySelectorAll('[data-wd-spec]'), function (s) {
        var r = { '@type': 'UnitPriceSpecification', price: s.getAttribute('data-wd-price'), priceCurrency: o.getAttribute('data-wd-cur'),
          valueAddedTaxIncluded: s.getAttribute('data-wd-btw') === 'true' };
        if (s.getAttribute('data-wd-spec')) r.name = s.getAttribute('data-wd-spec');
        if (s.getAttribute('data-wd-unit')) r.unitCode = s.getAttribute('data-wd-unit');
        return r;
      });
      return { '@type': 'Offer', name: o.getAttribute('data-wd-offer'), url: '#prijs', price: o.getAttribute('data-wd-price'),
        priceCurrency: o.getAttribute('data-wd-cur'), priceSpecification: sp.length === 1 ? sp[0] : sp };
    });
  }
  function schema() {
    var ld = offersUitLd(), offers = ld || offersUitDom();
    var p = el('div', 'wd-g wd-schema'), kop = el('p', 'wd-schema-kop');
    kop.appendChild(el('b', null, 'schema.org'));
    kop.appendChild(el('span', null, T.gegevens));
    if (!ld) kop.appendChild(el('span', 'wd-vb', T.voorbeeld));
    p.appendChild(kop);
    offers.forEach(function (o) {
      var b = el('div', 'wd-offer');
      b.appendChild(kv('@type', 'Offer'));
      b.appendChild(kv('name', '"' + o.name + '"'));
      b.appendChild(kv('price', o.price + ' ' + o.priceCurrency));
      [].concat(o.priceSpecification || []).forEach(function (s) {
        var t = s.price + ' ' + s.priceCurrency + (s.unitCode ? ' / ' + s.unitCode : '') + (s.valueAddedTaxIncluded === false ? ', ' + T.excl : '');
        b.appendChild(kv('UnitPriceSpecification', (s.name ? '"' + s.name + '" ' : '') + t, 'wd-kv-spec'));
      });
      if (o.url) b.appendChild(kv('url', o.url));
      p.appendChild(b);
    });
    p.appendChild(el('p', 'wd-g-noot', ld ? T.schema_echt : T.schema_vb));
    return p;
  }

  function bouw() {
    if (gebouwd) return;
    gebouwd = true;
    koppen(); links(); beelden();
    var g = el('div', 'wd-g wd-g-hero');
    g.appendChild(legende());
    g.appendChild(head());
    wrap.insertAdjacentElement('afterend', g);
    var pl = d.querySelector('#prijs .wd-plannen');
    if (pl) pl.insertAdjacentElement('afterend', schema());
    var fq = main.querySelector('.wd-faqs');
    if (fq && T.faq) fq.parentNode.insertBefore(el('p', 'wd-g wd-g-noot wd-g-faq', T.faq), fq);
  }

  /* ---------------------------------------------------------------- wisselen, met de plek op het scherm behouden */
  function anker(knop) {
    if (knop && main.contains(knop)) return knop;
    var top = 90, l = main.querySelectorAll('h1, h2, h3, p, li, tr, figure, summary');
    for (var i = 0; i < l.length; i++) {
      var r = l[i].getBoundingClientRect();
      if (r.height && r.bottom > top) return l[i];
    }
    return null;
  }
  function zet(nieuw, knop) {
    if (nieuw === stand) return;
    if (nieuw === 'google') bouw();
    var a = anker(knop), y0 = a ? a.getBoundingClientRect().top : 0;
    stand = nieuw;
    root.setAttribute('data-wd-stand', nieuw);
    each('details[data-faq]', function (x) {
      if (nieuw === 'google') { if (!x.open) { x.setAttribute('data-wd-dicht', ''); x.open = true; } }
      else if (x.hasAttribute('data-wd-dicht')) { x.removeAttribute('data-wd-dicht'); x.open = false; }
    });
    each('button[data-wd-stand]', function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-wd-stand') === nieuw)); }, d);
    if (a) {
      var dy = a.getBoundingClientRect().top - y0;
      if (Math.abs(dy) > 1) window.scrollTo({ top: window.pageYOffset + dy, left: 0, behavior: 'instant' });
    }
    if (live) live.textContent = nieuw === 'google' ? T.aan : T.uit;
  }
  function klik(e) {
    var b = e.target.closest('button[data-wd-stand]');
    if (b) zet(b.getAttribute('data-wd-stand'), b);
  }

  var groep = wrap.querySelector('.wd-schakel');
  groep.addEventListener('click', klik);
  wrap.hidden = false;
  root.setAttribute('data-wd-stand', 'mens');

  /* kleine schakelaar onderaan links, zodra die in de hero uit beeld is (niet sticky, wel vast) */
  if ('IntersectionObserver' in window) {
    mini = groep.cloneNode(true);
    mini.className = 'wd-schakel wd-mini';
    mini.hidden = true;
    mini.addEventListener('click', klik);
    d.body.appendChild(mini);
    new IntersectionObserver(function (en) {
      // alleen als de schakelaar in de hero al voorbij is (boven het scherm), niet bij het laden op de gsm
      mini.hidden = en[0].isIntersecting || en[0].boundingClientRect.top > 0;
    }, { rootMargin: '-70px 0px 0px 0px' }).observe(groep);
  }
})();
