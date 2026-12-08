/* Websites, ontwerp B "Op duimhoogte". De bezoeker wisselt zelf de zaak op de gsm (knoppen of vegen)
   en kiest de duim. Niets beweegt vanzelf; zonder JS staat Amakhosi op de gsm en blijven de knoppen verborgen. */
(function () {
  'use strict';
  var fig = document.querySelector('[data-gsm]');
  if (!fig) return;
  var kies = fig.querySelector('.wb-kies');
  var knoppen = [].slice.call(kies.querySelectorAll('.wb-kies-b'));
  var handGroep = fig.querySelector('.wb-hand');
  var hint = fig.querySelector('.wb-hint');
  var scherm = fig.querySelector('.wb-scherm');
  var vak2 = fig.querySelector('.wb-vak-2');
  var pctLat = fig.querySelector('.wb-lat-pct');
  var lees = fig.querySelector('.wb-lees');
  var rijen = [].slice.call(document.querySelectorAll('.wb-rij'));
  var rust = window.matchMedia('(prefers-reduced-motion: reduce)');
  var data = knoppen.map(function (b) { return JSON.parse(b.getAttribute('data-m')); });
  var nu = 0, geladen = {};
  var SIZES = '(max-width: 640px) 236px, 296px';

  function zet(el, k) {
    el.style.setProperty('--x', k[0]); el.style.setProperty('--y', k[1]);
    el.style.setProperty('--w', k[2]); el.style.setProperty('--h', k[3]);
  }

  function beeld(d) {
    var img = new Image();
    img.decoding = 'async';
    img.sizes = SIZES;
    img.srcset = d.srcset;
    img.src = d.src;
    img.alt = d.alt;
    img.width = 390; img.height = 844;
    return img;
  }

  function voorladen() {
    data.forEach(function (d, i) { if (i !== nu && !geladen[d.id]) { geladen[d.id] = beeld(d); } });
  }

  function toon(i) {
    i = (i + data.length) % data.length;
    if (i === nu) return;
    nu = i;
    var d = data[i];
    knoppen.forEach(function (b, j) { b.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
    rijen.forEach(function (r) { r.classList.toggle('is-aan', r.getAttribute('data-id') === d.id); });
    zet(fig, d.k);
    if (d.k2) { zet(vak2, d.k2); vak2.hidden = false; } else { vak2.hidden = true; }
    pctLat.textContent = d.pct;
    lees.textContent = d.lees;
    // nieuw beeld bovenop het oude, dan het oude weg
    var oud = scherm.querySelectorAll('.wb-shot');
    var img = beeld(d);
    img.className = 'wb-shot is-nieuw';
    scherm.insertBefore(img, scherm.querySelector('.wb-zone'));
    var klaar = function () {
      if (nu !== i) return;
      requestAnimationFrame(function () { img.classList.add('is-aan'); });
      setTimeout(function () {
        for (var k = 0; k < oud.length; k++) if (oud[k].parentNode) oud[k].parentNode.removeChild(oud[k]);
        img.classList.remove('is-nieuw', 'is-aan');
      }, rust.matches ? 0 : 360);
    };
    if (img.decode) img.decode().then(klaar, klaar); else img.onload = klaar;
  }

  // keuze tonen (zonder JS verborgen)
  kies.hidden = false; handGroep.hidden = false; hint.hidden = false;
  knoppen.forEach(function (b, i) {
    b.addEventListener('click', function () { toon(i); });
    b.addEventListener('keydown', function (e) {
      var r = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!r) return;
      e.preventDefault();
      var j = (i + r + knoppen.length) % knoppen.length;
      knoppen[j].focus(); toon(j);
    });
  });
  ['pointerenter', 'focusin', 'touchstart'].forEach(function (t) {
    fig.addEventListener(t, voorladen, { once: true, passive: true });
  });
  window.addEventListener('load', function () {
    setTimeout(function () { (window.requestIdleCallback || setTimeout)(voorladen); }, 2500);
  });

  // duim: rechts of links (spiegelt de zone)
  [].forEach.call(handGroep.querySelectorAll('.wb-hand-b'), function (b, _, alle) {
    b.addEventListener('click', function () {
      var links = b.getAttribute('data-hand') === 'l';
      fig.classList.toggle('is-links', links);
      [].forEach.call(alle, function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    });
  });

  // vegen over het scherm: links of rechts naar de volgende zaak; verticaal scrollen blijft van de pagina
  var x0 = null, y0 = 0;
  scherm.addEventListener('pointerdown', function (e) {
    if (e.isPrimary === false) return;
    x0 = e.clientX; y0 = e.clientY;
  });
  scherm.addEventListener('pointerup', function (e) {
    if (x0 === null) return;
    var dx = e.clientX - x0, dy = e.clientY - y0;
    x0 = null;
    if (Math.abs(dx) > 36 && Math.abs(dx) > Math.abs(dy) * 1.4) toon(nu + (dx < 0 ? 1 : -1));
  });
  scherm.addEventListener('pointercancel', function () { x0 = null; });
  scherm.addEventListener('dragstart', function (e) { e.preventDefault(); });
})();
