# HTML van de pagina "Gratis Demo": één vraag per scherm. body(L, lang, pre) -> str
# Alle tekst komt uit <taal>.json. gratis-demo.js toont telkens één vraag, controleert de antwoorden en
# stuurt ze naar /api/demo (worker/demo.js). Zonder JavaScript zie je de vragenlijst van ons platform (noscript).
# De vragenlijst van ons platform staat ook onderaan als terugval (pas geladen als je ze openklapt).
import html, re

SURVEY = 'https://api.leadconnectorhq.com/widget/survey/Cx5c32CgPxep7RXVKmfa'
SURVEY_ID = 'Cx5c32CgPxep7RXVKmfa'


def esc(s):
    return html.escape(str(s), quote=False)


def attr(s):
    return html.escape(str(s), quote=True)


def I(d, sw='2', vb='0 0 16 16'):
    return ('<svg aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" '
            'stroke-width="%s" viewBox="%s" focusable="false">%s</svg>' % (sw, vb, d))


ARROW = I('<path d="M3 8h10M9 4l4 4-4 4"></path>')
BACK = I('<path d="M13 8H3M7 4L3 8l4 4"></path>')
CHECK = I('<path d="M3.5 8.5l3 3 6-7"></path>', '2.2')
PLUS = I('<path d="M8 3v10M3 8h10"></path>')
CAL = I('<rect height="18" rx="2" width="18" x="3" y="4"></rect><path d="M16 2v4M8 2v4M3 10h18"></path>', '2', '0 0 24 24')


def links(s, lang):
    """[label](href) -> link; tel: blijft zoals het is, de rest is een interne link in de taal van de pagina."""
    out, pos = [], 0
    for m in re.finditer(r'\[([^\]]+)\]\(([^)]+)\)', s):
        out.append(tekst(s[pos:m.start()], lang))
        out.append('<a href="%s">%s</a>' % (attr(m.group(2)), tekst(m.group(1), lang)))
        pos = m.end()
    out.append(tekst(s[pos:], lang))
    return ''.join(out)


def tekst(s, lang):
    s = esc(s)
    if lang == 'fr':   # vaste spatie voor ? ! : ; zoals elders op de Franse site gewenst
        s = re.sub(r' ([?!:;])', ' \\1', s)
    return s


def naam(s, lang):
    """{naam} wordt een plekje dat het script invult met ", Voornaam" (leeg als de voornaam leeg bleef)."""
    return tekst(s, lang).replace('{naam}', '<span class="gd-naam" data-naam=""></span>')


def vraag(v, i, t, L, lang):
    u = L['ui']
    typ = v['type']
    sid = 'gd-' + v['id']
    req = bool(v.get('req'))
    num = '<span class="gd-num" aria-hidden="true">%d<i>/%d</i></span>' % (i, t)
    attrs = 'class="gd-step" data-id="%s" data-type="%s"%s%s' % (
        v['id'], typ, ' data-req=""' if req else '', '' if i == 1 else ' hidden')
    hint = v.get('hint')
    opt = '' if req or typ in ('multi', 'single') else '<span class="gd-opt-tag">%s</span>' % tekst(u['optioneel'], lang)
    hint_id = sid + '-hint'
    err_id = sid + '-err'
    hint_html = '<p class="gd-hint" id="%s">%s%s</p>' % (hint_id, tekst(hint, lang) if hint else '', opt) if (hint or opt) else ''
    err = '<p class="gd-err" id="%s" role="alert" hidden data-fout="%s"></p>' % (err_id, attr(v.get('fout', '')))
    desc = ' '.join(x for x in ((hint_id if hint_html else ''), err_id) if x)

    if typ in ('multi', 'single'):
        kind = 'checkbox' if typ == 'multi' else 'radio'
        opts = []
        for k, o in enumerate(v['opties']):
            key = 'ABCDEFGH'[k]
            opts.append('<label class="gd-choice"><input type="%s" name="%s" value="%s"/>'
                        '<span class="gd-key" aria-hidden="true">%s</span><span class="gd-lbl">%s</span>'
                        '<span class="gd-tick" aria-hidden="true">%s</span></label>'
                        % (kind, v['id'], attr(o['v']), key, tekst(o['l'], lang), CHECK))
        return ('<fieldset %s aria-describedby="%s">\n<legend class="gd-q">%s<span class="gd-qt">%s</span></legend>\n%s'
                '<div class="gd-choices">%s</div>\n%s\n</fieldset>\n'
                % (attrs, desc, num, naam(v['q'], lang), hint_html, ''.join(opts), err))

    if typ == 'consent':
        return ('<fieldset %s aria-describedby="%s">\n<legend class="gd-q">%s<span class="gd-qt">%s</span></legend>\n'
                '<label class="gd-consent"><input type="checkbox" name="toestemming" value="ja" required aria-required="true"/>'
                '<span class="gd-box" aria-hidden="true">%s</span><span class="gd-ctext">%s</span></label>\n%s\n</fieldset>\n'
                % (attrs, err_id, num, naam(v['q'], lang), CHECK, links(v['tekst'], lang), err))

    # tekstvelden: text, email, tel
    itype = {'text': 'text', 'email': 'email', 'tel': 'tel'}[typ]
    extra = ''
    if typ == 'email':
        extra = ' inputmode="email" spellcheck="false" autocapitalize="off"'
    elif typ == 'tel':
        extra = ' inputmode="tel"'
    elif v['id'] == 'voornaam':
        extra = ' autocapitalize="words" spellcheck="false"'
    field = ('<input class="gd-input" id="%s" name="%s" type="%s" autocomplete="%s" placeholder="%s" maxlength="%d"%s%s aria-describedby="%s"/>'
             % (sid + '-in', v['id'], itype, v.get('ac', 'off'), attr(v.get('ph', '')), 120 if typ != 'tel' else 24, extra,
                ' required aria-required="true"' if req else '', desc))
    if v.get('prefix'):
        field = '<div class="gd-tel"><span class="gd-prefix" aria-hidden="true">%s</span>%s</div>' % (esc(v['prefix']), field)
    return ('<div %s role="group" aria-labelledby="%s">\n<label class="gd-q" for="%s" id="%s">%s<span class="gd-qt">%s</span></label>\n%s%s\n%s\n</div>\n'
            % (attrs, sid + '-q', sid + '-in', sid + '-q', num, naam(v['q'], lang), field, hint_html, err))


def body(L, lang, pre):
    k, u, b, f, tv, fq = L['kop'], L['ui'], L['bedankt'], L['fouten'], L['terugval'], L['faq']
    vr = L['vragen']
    t = len(vr)
    steps = ''.join(vraag(v, i + 1, t, L, lang) for i, v in enumerate(vr))
    data = ' '.join('data-f-%s="%s"' % (key.replace('_', '-'), attr(val)) for key, val in f.items())
    faq = ''.join(
        '<div class="faq-item">\n<button class="faq-q" type="button">%s<span class="ic">%s</span></button>\n'
        '<div class="faq-a"><div class="faq-a-inner">%s</div></div>\n</div>\n' % (tekst(q['q'], lang), PLUS, links(q['a'], lang))
        for q in fq['items'])
    return f'''<!-- ════════ VRAGEN, ÉÉN PER SCHERM (gratis-demo.js) ════════ -->
<main class="gd" id="main" tabindex="-1">
<section class="gd-stage" aria-labelledby="gd-h1">
<div class="glow" aria-hidden="true"></div>
<div class="gd-wrap">
<div class="gd-top">
<p class="gd-kicker"><span class="dot" aria-hidden="true"></span>{tekst(k['kicker'], lang)}</p>
<h1 class="gd-h1" id="gd-h1">{tekst(k['h1'], lang)}</h1>
<div class="gd-progress"><div class="gd-bar" role="progressbar" aria-label="{attr(u['voortgang'])}" aria-valuemin="0" aria-valuemax="{t}" aria-valuenow="0"><i></i></div></div>
</div>
<noscript><style>.gd-form,.gd-alt{{display:none!important}}</style><p class="gd-nojs">{tekst(u['geen_js'], lang)}</p><div class="survey-body gd-survey"><iframe src="{SURVEY}" title="{attr(tv['title'])}" style="border:none;width:100%;min-height:720px"></iframe></div></noscript>
<form class="gd-form" id="gd-form" novalidate="" autocomplete="on" data-lang="{lang}" data-stap="{attr(u['stap'])}" data-volgende="{attr(u['volgende'])}" data-versturen="{attr(u['versturen'])}" data-bezig="{attr(u['bezig'])}" {data}>
<div class="gd-hp" aria-hidden="true"><label>Laat leeg <input type="text" name="hp_x7q" id="gd-hp" tabindex="-1" autocomplete="new-password" data-lpignore="true" data-1p-ignore="" data-bwignore="" data-form-type="other" value=""/></label></div>
<div class="gd-steps">
{steps}</div>
<p class="gd-err gd-send-err" role="alert" hidden></p>
<div class="gd-nav">
<button class="gd-back" type="button" hidden>{BACK}<span>{tekst(u['terug'], lang)}</span></button>
<button class="btn gd-next" type="submit"><span class="gd-next-t">{tekst(u['volgende'], lang)}</span>{ARROW}</button>
<span class="gd-enter" aria-hidden="true">{tekst(u['enter'], lang)} <kbd>{tekst(u['enter_key'], lang)}</kbd></span>
</div>
<p class="gd-live" aria-live="polite"></p>
</form>
<div class="gd-done" hidden tabindex="-1">
<p class="gd-kicker"><span class="dot" aria-hidden="true"></span>{tekst(b['kicker'], lang)}</p>
<h2 class="gd-done-h">{naam(b['h'], lang)}</h2>
<p class="gd-done-p">{tekst(b['p'], lang)}</p>
<a class="btn gd-book" data-book="" href="Contact">{CAL}<span>{tekst(b['knop'], lang)}</span></a>
<p class="gd-done-of">{links(b['of'], lang)}</p>
</div>
<p class="gd-alt">{tekst(k['alt'], lang)} <a data-book="" href="Contact">{tekst(k['alt_link'], lang)}</a></p>
</div>
</section>
<!-- ════════ TERUGVAL: DE VRAGENLIJST VAN ONS PLATFORM (blijft tot de koppeling getest is) ════════ -->
<section class="gd-fallback" id="terugval">
<div class="wrap">
<details class="gd-fb">
<summary>{tekst(tv['s'], lang)}<span class="ic">{PLUS}</span></summary>
<div class="survey-body gd-survey" data-src="{SURVEY}" data-id="{SURVEY_ID}" data-title="{attr(tv['title'])}"></div>
</details>
</div>
</section>
<!-- ════════ FAQ ════════ -->
<section class="sec sec--tight" id="faq">
<div class="wrap">
<div class="sec-head">
<span class="eyebrow">{tekst(fq['eyebrow'], lang)}</span>
<h2 class="h2">{tekst(fq['h2'], lang)} <span class="grad">{tekst(fq['h2g'], lang)}</span></h2>
</div>
<div class="faq-list">
{faq}</div>
</div>
</section>
</main>
'''
