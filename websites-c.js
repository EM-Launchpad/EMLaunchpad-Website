/* Websites, ontwerp C "Uit elkaar": de bezoeker schuift de startpagina van Clinic3D zelf uit elkaar.
   Geen automatische beweging: alleen de schuif, de pijltjestoetsen, een tik op "Samen" of "Uit elkaar",
   of een keuze van het pakket (dan gaat de tekening open als ze nog dicht is).
   Zonder JS staat de tekening uit elkaar (CSS --t:1) en verbergt het hidden-attribuut de schuif. */
(function () {
  var st = document.querySelector('[data-wc-stage]');
  var box = document.querySelector('.wc-schuif');
  var r = document.getElementById('wc-t');
  if (!st || !box || !r) return;
  var ends = box.querySelectorAll('.wc-st');
  var woord = [ends[0].textContent, ends[1].textContent];
  var red = window.matchMedia('(prefers-reduced-motion: reduce)');
  var cur = 1;

  function zet(t, anim) {
    cur = t = Math.max(0, Math.min(1, t));
    st.classList.toggle('wc-anim', !!anim && !red.matches);
    st.style.setProperty('--t', t.toFixed(3));
    r.value = Math.round(t * 100);
    r.setAttribute('aria-valuetext', t <= 0.001 ? woord[0] : t >= 0.999 ? woord[1] : Math.round(t * 100) + '%');
  }

  // startstand: dicht (de echte pagina), of open bij minder beweging. Moet gelijk zijn aan de CSS (scripting).
  var dicht = window.matchMedia('(scripting: enabled)').matches && !red.matches;
  zet(dicht ? 0 : 1, false);
  box.hidden = false;

  r.addEventListener('input', function () { zet(r.value / 100, false); });
  r.addEventListener('keydown', function (e) {
    var d = { ArrowRight: 0.125, ArrowUp: 0.125, ArrowLeft: -0.125, ArrowDown: -0.125, PageUp: 0.25, PageDown: -0.25 }[e.key];
    if (e.key === 'Home') d = -1;
    if (e.key === 'End') d = 1;
    if (d === undefined) return;
    e.preventDefault();
    zet(cur + d, true);
  });
  ends[0].addEventListener('click', function () { zet(0, true); });
  ends[1].addEventListener('click', function () { zet(1, true); });
  document.querySelectorAll('input[name="wc-pakket"]').forEach(function (i) {
    i.addEventListener('change', function () { if (cur < 0.6) zet(1, true); });
  });
})();
