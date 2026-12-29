#!/bin/bash
# route-remind.sh · гачок «маршрут для Konst» (AE S135, В-332 AE; слово Konst: «щоб я не втратив маршрут — нагадуй сам; гачок для всіх продуктів, і щоб еволюціонував»).
# живе доки: Konst працює з агентами над кількома продуктами й чергами. Дім — lens-governance:tools/claude-code/hooks/ (диспетчер lens-hooks.sh, подія UserPromptSubmit).
# Що робить: читає розмову сесії (transcript_path) і рахує звіти агента (відповідь ≥ 400 знаків). Будить, коли (а) звітів ще нема — перша відповідь сесії,
#   (б) у трьох останніх звітах нема блоку «Маршрут», (в) Konst сам питає про маршрут / план / «куди рухаємось» / «загубився». Не будить, коли маршрут
#   був у двох останніх звітах і питання нема. Сам дістає маршрут: найновіше самері репо сесії (docs/summary/*SUMMARY*.md · sessions/**/*summary*.md),
#   рядок з «МАРШРУТ» у §0 і пункти під ним (≤ 1 200 знаків) — агент показує його з репо, а не з пам'яті чату (практика: файл-дорожня карта, яку агент
#   читає й оновлює — Anthropic «Effective harnesses for long-running agents», 2025; agentpatterns.ai «Goal monitoring», 07.11.2026).
# Еволюція: кожне спрацювання диспетчер пише в журнал сесії → handoff_check вимагає вердикт у HOOK_JOURNAL.md (справжнє · хибне · дубль · пропуск);
#   поріг «3 звіти» — ROUTE_EVERY (змінна середовища), маркер блоку — ROUTE_MARK (типово «Маршрут»).
# Постійні доручення (EquipLens S55, 02.12.2026 — Konst: «щоб я тобі кожного разу не нагадував і ти не забував… лише на записах та правилах тяжко триматися
#   без хуків»): файл `.claude/duties.md` репо самері — рядки «- …» — те, що агент робить сам, без нагадування, доки Konst не зняв. Нагадування маршруту
#   несе їх (≤ 5 рядків по ≤ 240 знаків; більше — несе з позначкою «обрізано»): рядок «попутно» блоку «Маршрут» — з них; ідея — у 💡, зроблене — у звіті.
#   Кандидат у доручення (Konst 02.12.2026, «так» на пораду агента: «щоб ти мені пропонував … бо часто повторюється або має високу корисність»; межа — «дуже вибірково»): агент пропонує в 💡 сам.
#   Хто веде: агент додає рядок словами Konst з датою тим самим ходом, коли Konst доручив; знімає — лише Konst. Файла нема — тиша, як було.
#   Аудит класу 1 (EquipLens S55, 02.12, sonnet · high; «так» Konst з підсиленням): репо — той самий запас, що в route_text; selftest гілки «файла нема».
# Зуби: bash route-remind.sh selftest.
mode="${1:-run}"
[ "$mode" = selftest ] && HOOK_IN="{}" || HOOK_IN="$(cat)"
export HOOK_IN
export LENS_HOOK_DIR="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"   # REV-5 Л2-б: питання іспиту — ../handoff_exam_questions.md
python3 - "$mode" <<'PY'
import json, os, re, sys, glob, pathlib
EVERY = int(os.environ.get('ROUTE_EVERY') or 3)
MARK = re.compile(r"(\*\*|^|\n)\s*" + re.escape(os.environ.get('ROUTE_MARK') or 'Маршрут') + r"\s*[:*]", re.I)
ASK = re.compile(r"(?<![\w'’])(маршрут(?!изац)\w*|куди (ми )?рухаємось|який план|нагадай (мені )?план|загуби\w*|що далі(?! й у якому порядку)|де ми зараз)(?![\w'’])", re.I)

def reports(path, short=False):
    """Звіти агента: текст відповідей між повідомленнями людини, лише суттєві (≥ 400 знаків); short=True — усі (для «перша відповідь сесії»)."""
    out, cur = [], []
    try: lines = pathlib.Path(path).read_text(encoding='utf-8', errors='ignore').splitlines()
    except Exception: return out
    for ln in lines:
        try: e = json.loads(ln)
        except Exception: continue
        m = e.get('message') or {}; role = m.get('role') or e.get('type')
        c = m.get('content')
        if role == 'user' and (isinstance(c, str) or (isinstance(c, list) and any(isinstance(x, dict) and x.get('type') == 'text' for x in c))):
            if cur: out.append('\n'.join(cur)); cur = []
        elif role == 'assistant' and isinstance(c, list):
            cur += [x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text']
    if cur: out.append('\n'.join(cur))
    return out if short else [r for r in out if len(r) >= 400]

def first_prompt(tp):
    """Перше повідомлення Konst сесії (не системне, не tool_result) — з нього предмет сесії (REV-7 Г2)."""
    try: lines = pathlib.Path(tp).read_text(encoding='utf-8', errors='ignore').splitlines()
    except Exception: return ''
    for ln in lines:
        try: e = json.loads(ln)
        except Exception: continue
        m = e.get('message') or {}
        if (m.get('role') or e.get('type')) != 'user' or e.get('isMeta'): continue
        c = m.get('content')
        if isinstance(c, list):
            if any(isinstance(x, dict) and x.get('type') == 'tool_result' for x in c): continue
            c = ' '.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
        if isinstance(c, str) and c.strip() and not c.lstrip().startswith('<'): return c
    return ''

def subject(c, kin, text):
    """REV-7 Г2 (AE S157 · EquipLens S46): робоча тека — ядро, поруч продукти → предмет сесії — репо, яке перше повідомлення Konst називає
    ПЕРШИМ (назва теки без дефісів і регістру; ядро — ще й «ядр…»). Ніхто не названий — тека, як було."""
    if not text: return c
    pos = {}
    for r in [c] + kin:
        rx = r'[\W_]*'.join(map(re.escape, re.sub(r'[\W_]+', '', r.name.lower())))   # «QR-Lens» ≡ «QR Lens» ≡ «qrlens»
        if (r / 'kernel' / 'Lens_INDEX.md').exists(): rx += r'|(?<![\w])ядр'
        m = re.search(rx, text, re.I)
        if m: pos[r] = m.start()
    return min(pos, key=pos.get) if pos else c

def route_text(cwd, text=''):
    """Самері — за рівнями: сама тека · її репо (хмарна сесія: cwd = корінь сесії з репо всередині) · сусіди; перший рівень, де є самері, —
    і в ньому репо продукту раніше за ядро (аудит AE S156 №3: max(mtime) по всіх сусідах давав самері ядра без «МАРШРУТ» сесії продукту).
    REV-7 Г2: тека — ядро, а перше повідомлення Konst першим називає сусіднє репо → предмет сесії — воно (text — перше повідомлення)."""
    c = pathlib.Path(cwd or '.')
    kids = lambda p: sorted(x for x in p.iterdir() if x.is_dir() and not x.name.startswith('.')) if p.exists() else []
    if (c / 'kernel' / 'Lens_INDEX.md').exists() and os.environ.get('ROUTE_INJECT') != 'subj':
        c = subject(c, [x for x in kids(c.parent) if x != c and (x / '.git').exists()], text)
    files = []
    for level in ([c], kids(c), [x for x in kids(c.parent) if x != c]):
        found = {}
        for r in level:
            fs = [pathlib.Path(f) for g in ('docs/summary/*SUMMARY*.md', 'sessions/**/*summary*.md') for f in glob.glob(str(r / g), recursive=True)]
            if fs: found[r] = fs
        prod = [f for r, fs in found.items() if not (r / 'kernel' / 'Lens_INDEX.md').exists() for f in fs]
        files = prod or [f for fs in found.values() for f in fs]
        if files: break
    if not files: return None, None
    # EquipLens S51 (30.11.2026): після свіжого клону mtime випадковий — гачок назвав S49 замість S50; номер сесії `_S<N>_` (QR — `_CC<N>_`, 25.12.2026) у назві старший за mtime
    snum = lambda x: int(m.group(1)) if (m := re.search(r'_(?:S|CC)(\d+)[_.]', x.name)) else -1
    f = max(files, key=lambda x: (snum(x), x.stat().st_mtime))
    t = f.read_text(encoding='utf-8', errors='ignore')
    # ROUTE-1 крок 2 (EquipLens S41, 22.11.2026): є карта кроків у черзі — маршрут дає прилад (одна правда, бриф §5-б), не проза самері
    repo = next((p for p in f.parents if (p / '.git').exists()), None) or next((p.parent for p in f.parents if p.name in ('sessions', 'docs')), None)
    rc = pathlib.Path(os.environ.get('LENS_HOOK_DIR') or '.') / '..' / 'route_check.py'
    if repo and rc.exists():
        import subprocess
        try: ln = subprocess.run([sys.executable, str(rc), 'line', str(repo)], capture_output=True, text=True, timeout=20).stdout.strip()
        except Exception: ln = ''
        if ln.startswith('маршрут:') and 'карти нема' not in ln:
            return str(f), f"Рядок машини (route_check, як є — у блок «Маршрут»): {ln}"
    i = t.find('МАРШРУТ')
    if i < 0: return str(f), None
    j = t.find('\n**0.', i + 10); k = t.find('\n## ', i + 10)
    end = min(x for x in (j, k, i + 1200) if x > 0)
    return str(f), t[t.rfind('\n', 0, i) + 1:end].strip()

PASTE = re.compile(r'(?s)<pasted_content id="[^"]*">.*?</pasted_content id="[^"]*">')   # вставлене Konst — не його питання (аудит S156 №4; code.claude.com/docs/en/hooks, 19.11.2026)

def run(d, rep=None, src=None):
    if (d.get('prompt') or '').lstrip().startswith(('<task-notification', '[SYSTEM NOTIFICATION')): return None   # REV-7 Г2 (EquipLens S61): сповіщення фонового завдання — не хід Konst
    asked = bool(ASK.search(PASTE.sub(' ', d.get('prompt') or '')))
    if rep is None:
        tp = d.get('transcript_path')
        if not tp and not asked: return None   # без журналу «перша відповідь» не визначити — тиша (як memory-guard, plan-web; аудит S156 №1)
        allr = reports(tp, short=True) if tp else []
    else: allr = rep
    rep = [r for r in allr if len(r) >= 400]
    first = not allr   # перша — коли відповідей агента ще нема ЗОВСІМ, не «довгих нема» (аудит S156 №1: «Прийняв:» вимагався щоходу до першого довгого звіту)
    last = rep[-EVERY:]
    shown_recent = any(MARK.search(r) for r in rep[-2:])
    if not first and not asked and (shown_recent or len(last) < EVERY or any(MARK.search(r) for r in last)): return None
    why = 'Konst питає про маршрут' if asked else ('перша відповідь сесії' if first else f'у {EVERY} останніх звітах блоку «Маршрут» нема')
    f, rt = route_text(d.get('cwd'), first_prompt(d.get('transcript_path') or '')) if src is None else src
    body = (f"Маршрут для Konst ({why}): у цій відповіді — блок «**Маршрут:**» 3–5 рядків: де ми (пункт черги й крок) · далі (1–3 кроки) · попутно · що чекає Konst. "
            "Бери з самері §0 і черги репо, не з пам'яті чату; змінилось — спершу онови самері §0, тоді показуй.")
    if f: body += f" Самері: {f}."
    if rt: body += "\nЗараз (з репо):\n" + rt[:1200]
    du = duties(f)
    if du: body += "\n" + du
    if first: body = readback() + '\n' + body
    return body

def duties(f):
    """Постійні доручення Konst: `.claude/duties.md` у репо, де лежить самері (рядки «- …», ≤ 5, кожен ≤ 240 знаків)."""
    if not f: return None
    pf = pathlib.Path(f)   # репо — як у route_text: за .git, інакше тека над sessions/ чи docs/ (аудит S55 №4)
    repo = next((p for p in pf.parents if (p / '.git').exists()), None) or next((p.parent for p in pf.parents if p.name in ('sessions', 'docs')), None)
    df = repo / '.claude' / 'duties.md' if repo else None
    try: raw = [ln[2:].strip() for ln in df.read_text(encoding='utf-8').splitlines() if ln.startswith('- ')]
    except (OSError, AttributeError): return None
    if not raw: return None
    cut = len(raw) > 5 or any(len(x) > 240 for x in raw)   # аудит S55 №5: обрізання не мовчки
    return (f"Постійні доручення Konst ({df}; роби сам, без нагадування, доки Konst не зняв): " + ' · '.join(x[:240] for x in raw[:5]) +
            ". Рядок «попутно» в «Маршруті» — з них; ідея — у 💡, зроблене — у звіті. Прохання Konst повторилось чи користь велика — кандидат у доручення: у 💡 (місць 5 — вибірково; без «так» не додавати)." +
            (f" ⚠ обрізано (рядків {len(raw)}, межа 5 по 240 знаків) — скороти файл, решта не доходить." if cut else ''))

def readback():
    """REV-5 Л2-б (💡 AE S155, оцінена агентом за словом Konst «оціни сам… підсиль»): переказ прийому — I-PASS «synthesis by receiver»: новий агент
    у ПЕРШІЙ відповіді сесії сам переказує прийняте, коротко й з `файл:рядок`; розбіжність, яку бачить Konst, — дешевше за діру через три ходи.
    Ціна — ≤ 6 рядків, без іншої моделі (іспит-прилад — на ревізії). Питання — той самий файл, що в іспиті (одна правда)."""
    qf = pathlib.Path(os.environ.get('LENS_HOOK_DIR') or '.') / '..' / 'handoff_exam_questions.md'
    try: qs = [ln.strip() for ln in re.findall(r'(?ms)^## \d+\.?\n(.*?)(?=^## \d+\.?\n|\Z)', qf.read_text(encoding='utf-8'))]
    except OSError: qs = []
    qs = ' · '.join(f'{i}) ' + q.split('?')[0].strip()   # питання цілим: обрізання на 70 знаках губило «публікація» з п. 4 (аудит S156 №2, бачено на старті S156)
                      for i, q in enumerate(qs, 1)) or 'що першим · рішення попередньої сесії й де · що чекає Konst · чого не робити · де код і гілка · що незрозуміло чи суперечить'
    return ("Переказ прийому (перша відповідь сесії): після «що ти побачиш» і рядків ⚠ / ✗ стану репо, якщо вони є, — блок «**Прийняв:**» ≤ 6 рядків, своїми словами, з `файл:рядок`, "
            f"лише з репо (не з пам'яті й не дослівно зі стартового): {qs}. Суперечність чи застаріле — назви й виправ у репо першим ходом.")

def selftest():
    R = 'x' * 450
    cases = [('перша відповідь сесії → нагадування', {'prompt': 'роби далі'}, [], True),
             ('маршрут був в останньому звіті → тиша', {'prompt': 'роби далі'}, [R, R, R + '\n**Маршрут:** де ми'], False),
             ('три звіти без маршруту → нагадування', {'prompt': 'роби далі'}, [R + '\n**Маршрут:** a', R, R, R], True),
             ('лише два звіти без маршруту після показу → тиша', {'prompt': 'ок'}, [R + '\n**Маршрут:** a', R, R], False),
             ('Konst питає «куди рухаємось» → нагадування навіть одразу після показу', {'prompt': 'нагадай, куди рухаємось?'}, [R + '\n**Маршрут:** a'], True),
             ('«я загубився в брифах» → нагадування', {'prompt': 'я вже трішки загубився в брифах'}, [R + '\n**Маршрут:** a'], True),
             ('«маршрутизація» в коді — не питання про план → тиша', {'prompt': 'поправ маршрутизацію запитів'}, [R + '\n**Маршрут:** a'], False),
             ('короткі відповіді (< 400) не рахуються як звіти → тиша', {'prompt': 'так'}, [R + '\n**Маршрут:** a'] + ['ок'] * 5, False),
             ('аудит S156 №1: три короткі відповіді — уже не перша відповідь → тиша', {'prompt': 'роби'}, ['ок', 'так', 'добре'], False),
             ('аудит S156 №4: «що далі» лише у вставленому тексті → тиша', {'prompt': 'глянь <pasted_content id="a1">\nщо далі?\n</pasted_content id="a1"> ок'}, [R + '\n**Маршрут:** a'], False),
             ('«що далі» поза вставкою → нагадування', {'prompt': '<pasted_content id="a1">\nлог\n</pasted_content id="a1"> що далі?'}, [R + '\n**Маршрут:** a'], True),
             ('QR CC-35: «Що далі й у якому порядку — живе самері» зі стартового — не питання → тиша', {'prompt': 'Що далі й у якому порядку — живе самері §0'}, [R + '\n**Маршрут:** a'], False)]
    bad = 0
    for name, d, rep, want in cases:
        got = run(d, rep, (None, None)) is not None; ok = got == want; bad += not ok; print(('✓ ' if ok else '✗ ') + name)
    # витяг маршруту з самері — на тимчасовому репо
    import tempfile
    tmp = pathlib.Path(tempfile.mkdtemp()) / 'repo'; (tmp / 'docs/summary').mkdir(parents=True)
    (tmp / 'docs/summary/X_SUMMARY_2026-11-07.md').write_text('## §0\n\n**0.1 · ДЕ МИ:** тут\n\n**0.2 · МАРШРУТ (S2 →):**\n  1. Крок один.\n  2. Крок два.\n\n**0.3 · ВІД KONST:** ...\n', encoding='utf-8')
    f, rt = route_text(str(tmp)); ok = bool(rt) and 'Крок два' in rt and 'ВІД KONST' not in rt; bad += not ok
    print(('✓ ' if ok else '✗ ') + 'маршрут береться з самері §0.2 (до наступного пункту §0)')
    b1 = run({'prompt': 'роби далі'}, [], (None, None)) or ''; b2 = run({'prompt': 'нагадай, куди рухаємось?'}, [R], (None, None)) or ''
    ok2 = 'Прийняв' in b1 and 'суперечить' in b1 and 'публікація' in b1 and 'рядків ⚠ / ✗' in b1 and 'Прийняв' not in b2; bad += not ok2
    print(('✓ ' if ok2 else '✗ ') + 'REV-5 Л2-б: перша відповідь сесії → «Прийняв:» з питаннями іспиту цілими («публікація» в п. 4 — аудит S156 №2), після рядків ⚠ / ✗ (№5); далі — без нього')
    ok3 = run({'prompt': 'роби далі'}) is None; bad += not ok3
    print(('✓ ' if ok3 else '✗ ') + 'аудит S156 №1: журналу сесії нема (transcript_path) і питання нема → тиша')
    # аудит S156 №3: корінь сесії з двома репо — продукт раніше за ядро, навіть коли самері ядра новіше
    ses = pathlib.Path(tempfile.mkdtemp()); (ses / 'Prod/docs/summary').mkdir(parents=True); (ses / 'lens-governance/sessions/x').mkdir(parents=True); (ses / 'lens-governance/kernel').mkdir()
    (ses / 'lens-governance/kernel/Lens_INDEX.md').write_text('x'); (ses / 'Prod/docs/summary/P_SUMMARY_2026-11-19.md').write_text('**0.2 · МАРШРУТ:** продукт\n')
    kf = ses / 'lens-governance/sessions/x/K_session_summary_X.md'; kf.write_text('ядро'); os.utime(kf, (4e9, 4e9))
    f3, rt3 = route_text(str(ses)); ok4 = bool(f3) and 'Prod' in f3 and 'продукт' in (rt3 or ''); bad += not ok4
    print(('✓ ' if ok4 else '✗ ') + 'аудит S156 №3: корінь сесії → самері продукту, не новіше самері ядра')
    # ROUTE-1 крок 2: репо з картою кроків → рядок машини route_check, не проза самері
    rp = pathlib.Path(tempfile.mkdtemp()) / 'P'; (rp / 'sessions').mkdir(parents=True); (rp / 'lens').mkdir(); (rp / '.git').mkdir()
    (rp / 'sessions/P_session_summary_S1_X.md').write_text('## §0\n\n1. Зараз `B-1`.\n\n**0.2 · МАРШРУТ:** проза\n')
    (rp / 'lens/P_CHERGA.md').write_text('**Зараз:** крок ▶ карти маршруту.\n\n### М · карта кроків\n\n| крок | що | готово, коли | далі | стан |\n|---|---|---|---|---|\n| `B-1` | x | y | `B-2` | ▶ |\n| `B-2` | x | y | кінець | ○ |\n')
    f5, rt5 = route_text(str(rp)); ok5 = bool(rt5) and 'маршрут: ▶ B-1' in rt5 and 'проза' not in rt5; bad += not ok5
    print(('✓ ' if ok5 else '✗ ') + 'ROUTE-1 крок 2: є карта кроків → рядок машини route_check, не «МАРШРУТ» самері')
    # EquipLens S51: два живі самері, старше (S9) має новіший mtime (свіжий клон) → береться S10 за номером
    sn = pathlib.Path(tempfile.mkdtemp()) / 'P'; (sn / 'sessions').mkdir(parents=True)
    (sn / 'sessions/P_session_summary_S10_NEW.md').write_text('**0.2 · МАРШРУТ:** нове\n')
    o9 = sn / 'sessions/P_session_summary_S9_OLD.md'; o9.write_text('**0.2 · МАРШРУТ:** старе\n'); os.utime(o9, (4e9, 4e9))
    f6, rt6 = route_text(str(sn)); ok6 = bool(f6) and 'S10_NEW' in f6; bad += not ok6
    print(('✓ ' if ok6 else '✗ ') + 'EquipLens S51: самері за номером сесії, не за mtime (S10 новіше за S9 з новішим mtime)')
    # QR CC-35 (25.12.2026): самері QR — `_CC34_`; старше CC33 з новішим mtime → береться CC34
    qn = pathlib.Path(tempfile.mkdtemp()) / 'Q'; (qn / 'sessions').mkdir(parents=True); (qn / 'sessions/Q_session_summary_CC34_N.md').write_text('**0.2 · МАРШРУТ:** нове\n')
    o33 = qn / 'sessions/Q_session_summary_CC33_O.md'; o33.write_text('старе\n'); os.utime(o33, (4e9, 4e9))
    ok11 = 'CC34_N' in (route_text(str(qn))[0] or ''); bad += not ok11
    print(('✓ ' if ok11 else '✗ ') + 'QR CC-35: номер `_CC34_` теж старший за mtime')
    # постійні доручення (EquipLens S55): .claude/duties.md у репо самері → у нагадуванні; нема файла → без рядка
    dr = pathlib.Path(tempfile.mkdtemp()) / 'P'; (dr / 'sessions').mkdir(parents=True); (dr / '.git').mkdir(); (dr / '.claude').mkdir()
    (dr / 'sessions/P_session_summary_S2_X.md').write_text('**0.2 · МАРШРУТ:** далі\n'); (dr / '.claude/duties.md').write_text('# доручення\n\n- Рентген: пропонуй покращення сам\n')
    b7 = run({'prompt': 'роби далі', 'cwd': str(dr)}, [], None) or ''; b8 = run({'prompt': 'роби далі', 'cwd': str(sn)}, [], None) or ''
    ok7 = 'Постійні доручення' in b7 and 'Рентген: пропонуй' in b7 and 'кандидат у доручення' in b7 and 'Постійні доручення' not in b8; bad += not ok7
    print(('✓ ' if ok7 else '✗ ') + 'доручення: .claude/duties.md репо самері — у нагадуванні; нема файла — нема рядка')
    # аудит S55 №3: репо з .git, але без duties.md → без рядка (гілка «файла нема»); №5: шостий рядок → «обрізано»
    (dr / '.claude/duties.md').unlink(); b9 = run({'prompt': 'роби далі', 'cwd': str(dr)}, [], None) or ''
    (dr / '.claude/duties.md').write_text('\n'.join(f'- д{i}' for i in range(6)) + '\n'); b10 = run({'prompt': 'роби далі', 'cwd': str(dr)}, [], None) or ''
    ok8 = 'МАРШРУТ' in b9 or 'Маршрут' in b9; ok8 = ok8 and 'Постійні доручення' not in b9 and 'обрізано' in b10 and 'д5' not in b10; bad += not ok8
    print(('✓ ' if ok8 else '✗ ') + 'доручення: репо з .git без файла — без рядка; шостий рядок — «обрізано», не мовчки')
    # REV-7 Г2: робоча тека — ядро, поруч продукт; перше повідомлення першим називає продукт → самері продукту; називає ядро першим → ядра
    gs = pathlib.Path(tempfile.mkdtemp()); (gs / 'lens-governance/sessions/Lens_gov').mkdir(parents=True); (gs / 'lens-governance/kernel').mkdir(); (gs / 'lens-governance/.git').mkdir()
    (gs / 'lens-governance/kernel/Lens_INDEX.md').write_text('x'); (gs / 'lens-governance/sessions/Lens_gov/Lens_governance_session_summary_X.md').write_text('**0.2 · МАРШРУТ:** ядро\n')
    (gs / 'EquipLens/sessions').mkdir(parents=True); (gs / 'EquipLens/.git').mkdir(); (gs / 'EquipLens/sessions/EquipLens_session_summary_S9_X.md').write_text('**0.2 · МАРШРУТ:** продукт\n')
    kc = str(gs / 'lens-governance')
    fa, _ = route_text(kc, 'EquipLens S64. Старт: env_check. Ядро — клоном поруч.'); fb, _ = route_text(kc, 'Сесія ЯДРА (lens-governance). EquipLens — лише читання.')
    fc, _ = route_text(kc, '')
    ok9 = 'EquipLens' in (fa or '') and 'Lens_gov' in (fb or '') and 'Lens_gov' in (fc or ''); bad += not ok9
    print(('✓ ' if ok9 else '✗ ') + 'REV-7 Г2: тека ядра, перше повідомлення першим називає продукт → самері продукту; ядро першим чи нічого → самері ядра')
    ok10 = run({'prompt': '<task-notification>\nenv_check done\n</task-notification>'}, [], (None, None)) is None; bad += not ok10
    print(('✓ ' if ok10 else '✗ ') + 'REV-7 Г2: сповіщення фонового завдання (<task-notification>) — не хід Konst → тиша навіть як «перша відповідь»')
    print(f'─── route-remind selftest: {len(cases) + 11 - bad}/{len(cases) + 11} ───'); return 1 if bad else 0

if sys.argv[1] == 'selftest': sys.exit(selftest())
try: out = run(json.loads(os.environ.get('HOOK_IN') or '{}'))
except Exception: __import__('traceback').print_exc(); out = None
if out: print(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': out}}, ensure_ascii=False))
PY
