/* Gratis demo: één vraag per scherm. De HTML (alle vragen en teksten) komt uit scripts/paginas/gratis-demo/.
   - Volgende of Enter: controleren en naar de volgende vraag; Terug: een vraag terug (antwoorden blijven staan).
   - Keuzevragen: letters A-D kiezen een antwoord; bij één keuze gaan we na een tik vanzelf verder.
   - Laatste vraag: POST /api/demo (JSON). Lukt dat, dan het bedankscherm met de knop naar de agenda.
   - prefers-reduced-motion: geen beweging, alleen wisselen. */
(function () {
  var form = document.getElementById('gd-form');
  if (!form) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var steps = [].slice.call(form.querySelectorAll('.gd-step'));
  var total = steps.length;
  var cur = 0, busy = false, sent = false;
  var t0 = Date.now();
  var back = form.querySelector('.gd-back');
  var next = form.querySelector('.gd-next');
  var nextT = form.querySelector('.gd-next-t');
  var live = form.querySelector('.gd-live');
  var sendErr = form.querySelector('.gd-send-err');
  var bar = document.querySelector('.gd-bar');
  var done = document.querySelector('.gd-done');
  var alt = document.querySelector('.gd-alt');
  var D = form.dataset;

  function inputs(st) { return [].slice.call(st.querySelectorAll('input')); }
  function first(st) {
    var ins = inputs(st);
    var on = ins.filter(function (i) { return i.checked; })[0];
    return on || ins[0];
  }

  /* ---------- telefoon en e-mail (zelfde regels als worker/demo.js) ---------- */
  function telefoon(raw) {
    var s = String(raw || '').trim();
    if (!s) return '';
    var plus = /^\s*(\+|00)/.test(s);
    var d = s.replace(/[^\d]/g, '');
    if (s.indexOf('00') === 0) d = d.slice(2);
    if (plus) return (d.length >= 8 && d.length <= 15) ? '+' + d : null;
    if (d.indexOf('32') === 0 && d.length >= 10) d = d.slice(2);   // 32 470... zonder +
    if (d.charAt(0) === '0') d = d.slice(1);
    return (d.length === 8 || d.length === 9) ? '+32' + d : null;
  }
  function emailOk(s) { return /^[^\s@]+@[^\s@]+\.[^\s@.]{2,}$/.test(s) && s.length <= 120; }

  function waarde(st) {
    var id = st.dataset.id, ins = inputs(st);
    if (st.dataset.type === 'multi') return ins.filter(function (i) { return i.checked; }).map(function (i) { return i.value; });
    if (st.dataset.type === 'single') { var c = ins.filter(function (i) { return i.checked; })[0]; return c ? c.value : ''; }
    if (st.dataset.type === 'consent') return ins[0].checked;
    return ins[0].value.trim();
  }

  function fout(st, show) {
    var e = st.querySelector('.gd-err');
    st.classList.toggle('has-err', !!show);
    if (!e) return;
    if (show) { e.textContent = e.dataset.fout || D.fOngeldig; e.hidden = false; }
    else { e.hidden = true; e.textContent = ''; }
    inputs(st).forEach(function (i) { if (st.dataset.type !== 'multi' && st.dataset.type !== 'single') i.setAttribute('aria-invalid', show ? 'true' : 'false'); });
  }

  function geldig(st) {
    var v = waarde(st), t = st.dataset.type, req = st.hasAttribute('data-req');
    if (t === 'email') return emailOk(v);
    if (t === 'tel') return telefoon(v) !== null && (!req || v !== '');
    if (t === 'consent') return v === true;
    if (req) return Array.isArray(v) ? v.length > 0 : v !== '';
    return true;
  }

  /* ---------- weergave ---------- */
  function naam() {
    var v = (form.elements.voornaam && form.elements.voornaam.value.trim()) || '';
    v = v.split(/\s+/)[0].slice(0, 40);
    [].forEach.call(document.querySelectorAll('[data-naam]'), function (el) { el.textContent = v ? ', ' + v : ''; });
  }

  function status() {
    var last = cur === total - 1;
    back.hidden = cur === 0;
    nextT.textContent = last ? D.versturen : D.volgende;
    var n = sent ? total : cur;
    bar.setAttribute('aria-valuenow', String(n));
    bar.setAttribute('aria-valuetext', D.stap.replace('{n}', Math.min(cur + 1, total)).replace('{t}', total));
    bar.querySelector('i').style.width = (sent ? 100 : Math.max(4, (cur / total) * 100)) + '%';
  }

  function anim(el, from, to, ms, cb) {
    if (reduce || !el.animate) { if (cb) cb(); return; }
    var a = el.animate([from, to], { duration: ms, easing: 'cubic-bezier(.22,.61,.36,1)', fill: 'both' });
    a.onfinish = function () { if (cb) cb(); a.cancel(); };
  }

  function focusStep(st) {
    var el = first(st);
    try { el.focus({ preventScroll: true }); } catch (e) { el.focus(); }
  }

  function toon(i, dir) {
    if (busy || i < 0 || i >= total || i === cur) return;
    busy = true;
    var oud = steps[cur], nieuw = steps[i];
    var d = dir > 0 ? 1 : -1;
    sendErr.hidden = true;
    anim(oud, { opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translateY(' + (-28 * d) + 'px)' }, 200, function () {
      oud.hidden = true;
      nieuw.hidden = false;
      cur = i;
      naam(); status();
      live.textContent = D.stap.replace('{n}', cur + 1).replace('{t}', total);
      focusStep(nieuw);
      var r = form.getBoundingClientRect();
      if (r.top < 0) window.scrollTo({ top: window.scrollY + r.top - 100, behavior: reduce ? 'auto' : 'smooth' });
      anim(nieuw, { opacity: 0, transform: 'translateY(' + (36 * d) + 'px)' }, { opacity: 1, transform: 'none' }, 380, function () { busy = false; });
      if (reduce || !nieuw.animate) busy = false;
    });
  }

  function verder() {
    if (busy || sent) return;
    var st = steps[cur];
    if (!geldig(st)) { fout(st, true); focusStep(st); return; }
    fout(st, false);
    if (cur < total - 1) toon(cur + 1, 1);
    else verstuur();
  }

  /* ---------- versturen ---------- */
  function gegevens() {
    var o = { taal: D.lang, hp_x7q: form.elements.hp_x7q.value, ms: Date.now() - t0 };
    steps.forEach(function (st) { o[st.dataset.id] = waarde(st); });
    o.telefoon = telefoon(o.telefoon) || o.telefoon;
    return o;
  }

  function wacht(aan) {
    busy = aan;
    next.setAttribute('aria-busy', aan ? 'true' : 'false');
    next.disabled = aan; back.disabled = aan;
    nextT.textContent = aan ? D.bezig + '…' : D.versturen;
  }

  function mislukt(code) {
    wacht(false);
    var m = { 'te-vaak': D.fTeVaak, ongeldig: D.fOngeldig, netwerk: D.fNetwerk }[code] || D.fPlatform;
    sendErr.textContent = m;
    sendErr.hidden = false;
  }

  function verstuur() {
    wacht(true);
    var ctl = window.AbortController ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctl) ctl.abort(); }, 20000);
    fetch('/api/demo', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(gegevens()),
      signal: ctl ? ctl.signal : undefined,
      credentials: 'same-origin'
    }).then(function (r) {
      return r.json().catch(function () { return { ok: false, fout: 'platform' }; }).then(function (j) { return { r: r, j: j }; });
    }).then(function (x) {
      clearTimeout(timer);
      if (x.r.ok && x.j && x.j.ok) return klaar();
      var code = (x.j && x.j.fout) || '';
      if (code === 'ongeldig' && x.j.veld) {
        var i = steps.map(function (s) { return s.dataset.id; }).indexOf(x.j.veld);
        if (i > -1) { wacht(false); if (i !== cur) toon(i, -1); setTimeout(function () { fout(steps[i], true); }, reduce ? 0 : 620); return; }
      }
      mislukt(code);
    }).catch(function () { clearTimeout(timer); mislukt('netwerk'); });
  }

  function klaar() {
    sent = true;
    busy = false;
    status();
    try { window.dataLayer && window.dataLayer.push({ event: 'gratis_demo_aanvraag' }); } catch (e) {}
    anim(form, { opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translateY(-28px)' }, 220, function () {
      form.hidden = true;
      document.body.classList.remove('gd-vast');
      if (alt) alt.hidden = true;
      naam();
      done.hidden = false;
      done.focus({ preventScroll: true });
      anim(done, { opacity: 0, transform: 'translateY(36px) scale(.98)' }, { opacity: 1, transform: 'none' }, 460);
    });
  }

  /* ---------- gebeurtenissen ---------- */
  form.addEventListener('submit', function (e) { e.preventDefault(); verder(); });
  back.addEventListener('click', function () { if (!sent) toon(cur - 1, -1); });

  // Enter op een keuze of op het vakje = Volgende (in een tekstveld doet de browser dat zelf via submit)
  form.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey && e.target.tagName === 'INPUT' && (e.target.type === 'checkbox' || e.target.type === 'radio')) {
      e.preventDefault(); verder(); return;
    }
    // letters A-H kiezen een antwoord bij keuzevragen
    var st = steps[cur];
    if (busy || e.ctrlKey || e.metaKey || e.altKey || !/^(multi|single)$/.test(st.dataset.type)) return;
    var k = (e.key || '').toUpperCase();
    var idx = 'ABCDEFGH'.indexOf(k);
    var ins = inputs(st);
    if (k.length === 1 && idx > -1 && idx < ins.length) {
      e.preventDefault();
      var inp = ins[idx];
      inp.checked = st.dataset.type === 'multi' ? !inp.checked : true;
      inp.dispatchEvent(new Event('change', { bubbles: true }));
      inp.focus();
    }
  });

  // één keuze: na een tik of klik vanzelf verder
  var tik = 0;
  form.addEventListener('pointerdown', function (e) { if (e.target.closest && e.target.closest('.gd-choice')) tik = Date.now(); });
  form.addEventListener('change', function (e) {
    var st = e.target.closest('.gd-step');
    if (!st) return;
    if (st.classList.contains('has-err') && geldig(st)) fout(st, false);
    [].forEach.call(st.querySelectorAll('.gd-choice'), function (c) { c.classList.toggle('is-on', c.querySelector('input').checked); });
    if (st.dataset.type === 'single' && Date.now() - tik < 1200) setTimeout(verder, reduce ? 120 : 320);
  });
  form.addEventListener('input', function (e) {
    var st = e.target.closest('.gd-step');
    if (st && st.classList.contains('has-err') && geldig(st)) fout(st, false);
    if (st && st.dataset.id === 'voornaam') naam();
  });

  status();
  live.textContent = '';

  /* gsm: de knoppen staan onderaan vast zolang het formulier in beeld is (opmaak in gratis-demo.css, tot 760 px) */
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (e) {
      document.body.classList.toggle('gd-vast', e[0].isIntersecting && !form.hidden);
    }).observe(form);
  }

  /* ---------- terugval: de vragenlijst van ons platform pas laden als je ze openklapt ---------- */
  var fb = document.querySelector('.gd-fb');
  if (fb) fb.addEventListener('toggle', function () {
    if (!fb.open) return;
    var box = fb.querySelector('.gd-survey');
    if (!box || box.querySelector('iframe')) return;
    var f = document.createElement('iframe');
    f.src = box.dataset.src; f.id = box.dataset.id; f.title = box.dataset.title;
    f.setAttribute('scrolling', 'no'); f.style.cssText = 'border:none;width:100%';
    box.appendChild(f);
    if (!document.querySelector('script[src*="form_embed.js"]')) {
      var s = document.createElement('script'); s.src = 'https://link.msgsndr.com/js/form_embed.js'; document.body.appendChild(s);
    }
  });
})();
