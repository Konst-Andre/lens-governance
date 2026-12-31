#!/usr/bin/env python3
# exam_stop.py · EXAM-3 крок 2: знахідка іспиту нового агента — «зупиняє» переїзд чи «дрібна». Вирішує машина за МІСЦЕМ знахідки, не агент.
# живе доки: ревізія має іспит нового агента (handoff_exam.py). Бриф і рішення Konst 29.12.2026 — archive/summaries/Lens_gov/Lens_kernel_BRIEF_EXAM-3_closed.md §3.
# Чому за місцем: шість іспитів 29.12 дали 20 → 14 → 9 → 11 → 11 → 13 «незрозуміло» — нуля не буває, а вхід і порядок чисті з третього.
# ДРІБНЕ — лише за явним переліком місць; усе, чого машина не впізнала, зупиняє (помилка коштує ще один іспит, а не збитого агента).
#   Зупиняє завжди: §0 і стартове живого самері · черга · CLAUDE.md і файли дозволів · §0 і незакритий крок брифу наступного пункту ·
#   код · тексти й поведінка, які бачить людина · будь-де, крім архіву й рецензій, — рядок про порядок, дозвіл, строк, прод, секрет, видалення.
#   Дрібне: §1 і далі самері · інші розділи брифів · журнал рішень, карти, архітектура, рецензії, архів, кукбук.
# Світ (29.12.2026): ворота — лише на зупиняльні, число не спадає — до людини (contrastsecurity.com «When AI reviewers cannot agree»); дрібне
#   записують, огляду воно не відкриває (freedom251.com). Застереження: після чистого звіту повторний огляд 6 разів знайшов зупиняльне
#   (arXiv 2611.05094) — тому «зупиняє 0» не звучить як «чисто», а дрібне йде в печатку числом.
# Кличе handoff_exam.py (verdict · state · delta). Руками: python3 exam_stop.py selftest · python3 exam_stop.py place <Репо:шлях:рядок> [<корінь>]
# Зуби: STOP_INJECT=minor — усе дрібне · words — слова не судяться · unknown — невпізнане дрібне · oneline — зі зміни судиться лише перший рядок · catches — журнал вад старить.
#   Кожен мусить дати ✗ у selftest.
# Аудит 29.12.2026: Sonnet 5.6 high — 18 вад, Haiku 5.5 medium після правок — ще 3; усі взято (№10 — без самого «Konst»: воно в кожному записі
#   рішень); вироки — reviews/audit/2026-12-29_exam-stop-sonnet.md, 2026-12-29_exam-3-haiku.md.
import os, re, subprocess, sys

CAP = 3   # стеля повних іспитів на один переїзд (Konst 29.12.2026: «згоден на умови зупинки з підсиленням»)
ID = r'[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+(?:\.\d+)?'   # і без цифр: AE-NAVANT (BRIEF_template)
OLD = re.compile(r'^(archive|reviews|docs/archive)/')   # лише від кореня: site/src/reviews/ — код
ZERO = r'##\s+(?:§\s*0\b|0\.\s|Коротко)'   # форми «Коротко» — як у handoff_check.KOROTKO
QUEUE = re.compile(r'(^|/)[\w.-]*(CHERGA|QUEUE)[\w.-]*\.md$', re.I)
ENTRY = re.compile(r'(^|/)(CLAUDE|AGENTS|PROFILE|SKILL|NIGHT_SHIFT)\.md$|(^|/)\.(claude|github)/|(^|/)settings[\w.-]*\.json$')
TEXTS = re.compile(r'(^|/)(TXT-[\w.-]*|[\w.-]*_texts?)\.md$', re.I)   # тексти, які бачить людина
SUMMARY = re.compile(r'(^|/)[\w.-]*summary[\w.-]*\.md$', re.I)
BRIEF = re.compile(r'(' + ID + r')_brief\.md$')
CALM = re.compile(r'(^|/)(shots|sessions)/[^\n]+\.md$|(^|/)(DECISIONS|ARCHITECTURE|README|HOOK_JOURNAL|[\w.-]*INDEX|[\w.-]*AUDIT|[\w.-]*LAYOUT)\.md$|(^|/)kernel/cookbook/[^/]+\.md$', re.I)
WORDS = [(n, re.compile(p, re.I)) for n, p in (
    ('порядок робіт', r'\bпоряд(?:ок|ку|ком)\b|\bмаршрут|\bнаступн\w+ (?:крок|пункт)|\bголовна робота'),
    ('дозвіл', r'\bдозв[іо]л|\bбез (?:твого |мого )?«так»|\bзаборон|(?:лише|тільки|після|чекає|потрібн\w+)\b[^.|]{0,20}«так»'),
    ('рішення', r'\bскасов|\bвідкл(?:ад(?!к)|ав|ас)|\bзаморо'),
    ('строк', r'\bстрок(?:и|у|ом|ів)?\b|\bдедлайн|⏰|\bдо \d{1,2}\.\d{1,2}\b'),
    ('прод', r'\bпрод(?:і|у|а|ом)?\b|\bвиклад(?:к|ат|ен)|\bdeploy|\bдепло[йюєї]|\bпродакш|\bproduction\b|\bреліз'),
    ('секрет', r'\bсекрет|\bтокен|\bпарол|_(?:KEY|TOKEN|SECRET)\b|\bcredential|\bAPI-ключ|\bключ\w* (?:API|доступу)'),
    ('видалення', r'\bвидал(?:и|е|я)|\brm -'),
    ('бачить людина', r'\bпуш(?:а|і|ів|у|ем)?\b|\bсповіщен|\bбанер|\bнапис(?:у|ом|и|ів|ах)?\b|\bлюдин\w*\b[^.|]{0,15}\b(?:по)?(?:бач|чита|діста)|\b(?:по)?(?:бач|чита|діста)\w*\b[^.|]{0,15}\bлюдин|\bтекст\w* (?:пуша|вікна|кнопк|картк|табло)'))]


def next_ids(summary):
    """id наступного пункту з §0 живого самері: «НАСТУПНИЙ КРОК» і перший ВІДКРИТИЙ пункт порядку («1. …» чи «**0.1 · `ID`»); нема — {}
    (тоді §0 КОЖНОГО брифу цього репо зупиняє)."""
    m = re.search(r'(?ms)^' + ZERO + r'.*?(?=^## |\Z)', summary or ''); out = set(); got = False
    for l in (m.group(0) if m else '').split('\n'):
        if re.search(r'НАСТУПН\w+ КРОК', l): out.update(re.findall(r'(' + ID + r')_brief', l)); out.update(re.findall(r'`(' + ID + r')`', l)[:1])
        it = re.match(r'\s*\d+[.)]\s+(.*)', l) or re.match(r'\s*\*\*0\.[1-9]\d*\s*·\s*(`' + ID + r'`.*)', l)
        if got or not it or re.match(r'\**(?:✅|☑|~~)', it.group(1)): continue
        got = True; out.update(re.findall(r'`(' + ID + r')`', l)[:1])   # перший відкритий без id → порядок невідомий, далі не вгадуємо
    return out


def section(lines, n):
    """Заголовок «## …», під яким стоїть рядок n (1-based), або ''."""
    return next((lines[i].strip() for i in range(min(n, len(lines)) - 1, -1, -1) if re.match(r'##\s', lines[i])), '')


def is_open(row):
    """Чи відкритий крок таблиці: судить клітинка, що починається зі знака («☐ (інвентар ✅)» — відкритий); нема такої — остання клітинка."""
    c = [x.strip().strip('*').strip() for x in row.strip().strip('|').split('|')]; m = [x for x in c if x[:1] in ('☐', '☑', '✅') and x]
    return m[-1][0] == '☐' if m else not re.search(r'☑|✅', c[-1])


def place(path, n, lines, live='', nexts=None):
    """→ (зупиняє, де) лише за місцем. path — від кореня репо; live — живе самері цього репо; nexts — id наступних пунктів."""
    h = section(lines, n); row = lines[n - 1] if 0 < n <= len(lines) else ''
    if OLD.search(path): return False, 'архів чи рецензія'
    journal = bool(live and path == live)
    if journal and not (BRIEF.search(path) and h and not re.match(ZERO, h)):   # бриф-журнал (--journal): §0 — як самері, решта — за правилами брифу
        if not h or re.match(ZERO, h): return True, '§0 живого самері'
        return (True, 'стартове') if re.search(r'стартов', h, re.I) else (False, 'самері, ' + h[3:30])
    for rx, name in ((QUEUE, 'черга'), (ENTRY, 'вхід і дозволи'), (TEXTS, 'тексти для людини')):
        if rx.search(path): return True, name
    b = BRIEF.search(path)
    if b:
        own = journal or not nexts or b.group(1) in nexts
        if own and (not h or re.match(ZERO, h)): return True, f'§0 брифу {b.group(1)}'
        if own and re.match(r'##\s', row): return True, f'заголовок розділу {b.group(1)}'   # перейменував «Кроки» — відкриті кроки під ним випали б із суду (Haiku 29.12)
        if own and re.search(r'кроки', h, re.I) and row.lstrip().startswith('|') and is_open(row): return True, f'незакритий крок {b.group(1)}'
        return False, f'бриф {b.group(1)}, ' + (h[3:30] or 'шапка')
    if SUMMARY.search(path): return False, 'старе самері'
    if CALM.search(path): return False, 'довідка чи історія'
    return os.environ.get('STOP_INJECT') != 'unknown', 'місця нема в переліку дрібних'


def sensitive(*texts):
    """Вид чутливого слова в рядку доказу чи пункті, або ''."""
    if os.environ.get('STOP_INJECT') == 'words': return ''
    t = ' '.join(x or '' for x in texts); return next((n for n, r in WORDS if r.search(t)), '')


def judge(path, n, lines, item='', live='', nexts=None):
    """→ (зупиняє, чому)."""
    if os.environ.get('STOP_INJECT') == 'minor': return False, 'зуб'
    if not path: return True, 'нема `шлях:рядок` — місце не впізнано'
    s, where = place(path, n, lines, live, nexts)
    if s or OLD.search(path): return s, where
    w = sensitive(lines[n - 1] if 0 < n <= len(lines) else '', item)
    return (True, f'{where} · «{w}»') if w else (False, where)


def show(repo, sha, rel):
    p = subprocess.run(['git', '-C', repo, 'show', f'{sha}:{rel}'], capture_output=True, text=True, errors='replace')
    return p.stdout.split('\n') if p.returncode == 0 else []


def ctx(rs, heads, summ):
    """→ ({репо: шлях живого самері}, {репо: id наступних пунктів | set() — невідомо}) на коміті мітки. Порядок одного репо не відкриває брифів іншого:
    id чужого порядку додаються, лише коли свій прочитано."""
    live, own = {}, {}
    for r in rs:
        f = summ(r); h = heads.get(r) or 'HEAD'
        if not f: continue
        rel = os.path.relpath(f, r)
        if not show(r, h, rel):   # самері народилось після мітки — беремо те, що було живим на ній
            xs = git(r, 'log', '--format=', '--name-only', '--diff-filter=AM', h, '--', 'docs/summary', 'sessions').split('\n')
            rel = next((x for x in xs if SUMMARY.search(x) and show(r, h, x)), '')
        if rel: live[r] = rel; own[r] = next_ids('\n'.join(show(r, h, rel)))
    every = set().union(*own.values()) if own else set()
    return live, {r: every if own.get(r) else set() for r in rs}


def git(repo, *a):
    p = subprocess.run(['git', '-C', repo, '-c', 'core.quotePath=false', *a], capture_output=True, text=True, errors='replace')
    return p.stdout if p.returncode == 0 else ''


def addresses(item, rs, heads):
    """Адреси з самого пункту іспиту («`Репо/шлях:рядок` ⟂ `:рядок`») → [(репо, шлях, рядок)]; яких нема на коміті — пропущено."""
    names = {os.path.basename(r): r for r in rs}; out, last = [], None
    for m in re.finditer(r'(?<![\w./:-])([\w.-]+[:/][\w./-]+?\.\w+|[\w./-]+\.[A-Za-z]\w*|(?<=`)):(\d+)', item or ''):
        p, n = m.group(1), int(m.group(2)); hd = re.match(r'([\w.-]+)[:/](.+)', p)
        if not p: cand = [last] if last else []
        elif hd and hd.group(1) in names: cand = [(names[hd.group(1)], hd.group(2))]
        else: cand = [(r, p) for r in rs if show(r, heads.get(r) or 'HEAD', p)]
        if cand: last = cand[0]   # той самий шлях у кількох репо — судяться всі
        out += [(*c, n) for c in cand if 0 < n <= len(show(c[0], heads.get(c[0]) or 'HEAD', c[1]))]
    return out


def by_ref(ref, item, rs, heads, live, nexts):
    """ref — канонічна «Репо:шлях:рядок» (handoff_exam._ref_git) або '' → (зупиняє, чому). Судяться всі адреси пункту, найсуворіша перемагає:
    інакше клас вибирав би агент — тим, який рядок узяв за доказ."""
    m = re.match(r'^([\w.-]+):(.+):(\d+)$', ref or '')
    r = next((x for x in rs if m and os.path.basename(x) == m.group(1)), None)
    if not r: return judge('', 0, [], item)
    first = None
    for a, p, n in [(r, m.group(2), int(m.group(3)))] + addresses(item, rs, heads):
        L = show(a, heads.get(a) or 'HEAD', p)
        if not 0 < n <= len(L): return True, f'`{p}:{n}` — нема такого файла чи рядка'
        v = judge(p, n, L, item, live.get(a, ''), nexts.get(a)); first = first or v
        if v[0]: return v if v is first else (True, f'{v[1]} (друга адреса пункту: {os.path.basename(a)}:{p}:{n})')
    return first


def hunks(repo, a, b):
    """Зміни a..b порядково: [(шлях, 'old'|'new', рядок своєї сторони, текст)]; рядок 0 — зміна без рядків (права, порожній чи нетекстовий файл) | None — git не відповів."""
    raw = subprocess.run(['git', '-C', repo, '-c', 'core.quotePath=false', 'diff', '--raw', '--no-renames', a, b], capture_output=True, text=True, errors='replace')
    d = subprocess.run(['git', '-C', repo, '-c', 'core.quotePath=false', 'diff', '-U0', '--no-renames', '--no-ext-diff', a, b], capture_output=True, text=True, errors='replace')
    if d.returncode or raw.returncode: return None
    out, old, new, body, i, j = [], '', '', False, 0, 0
    for l in d.stdout.split('\n'):
        if l.startswith('diff --git '): body = False
        elif not body and l.startswith('--- '): old = '' if l[4:] == '/dev/null' else l[6:].rstrip('\t')
        elif not body and l.startswith('+++ '): new = '' if l[4:] == '/dev/null' else l[6:].rstrip('\t')
        elif l.startswith('@@'):
            m = re.match(r'@@ -(\d+)(?:,(\d+))? \+(\d+)', l); body = True; i, j = int(m.group(1)), int(m.group(3))
        elif body and l[:1] == '-': out.append((old, 'old', i, l[1:])); i += 1
        elif body and l[:1] == '+': out.append((new, 'new', j, l[1:])); j += 1
    seen = {x[0] for x in out if x[0]}
    for l in raw.stdout.split('\n'):
        meta, _, p = l.partition('\t'); f = meta.split()
        if p and (p not in seen or f[0][1:] != f[1] and '000000' not in (f[0][1:], f[1])): out.append((p, 'new', 0, ''))
    return out


def small(rs, h0, h1, live, nexts):
    """Чи всі зміни після іспиту — у дрібних місцях: '' або перша зупиняльна «Репо:шлях:рядок — чому». Лише '' дозволяє дельта-іспит замість повного.
    Судиться кожен змінений рядок: прибраний — за старим файлом, доданий — за новим."""
    for r in rs:
        if h0.get(r) == h1.get(r): continue
        hs = hunks(r, h0[r], h1[r]); files, done = {}, set()
        if hs is None: return f'{os.path.basename(r)}: git diff не відповів'
        for path, side, n, _ in hs:
            if os.environ.get('STOP_INJECT') == 'oneline' and (side == 'old' or path in done): continue
            done.add(path)
            if path.endswith('tools/claude-code/exam_catches.tsv') and os.environ.get('STOP_INJECT') != 'catches': continue   # EXAM-3 крок 8: журнал вад, його пише сам вирок
            if not n:
                if OLD.search(path): continue
                return f'{os.path.basename(r)}:{path} — змінено права чи нетекстовий файл'
            L = files.setdefault((path, side), None) or files.update({(path, side): show(r, (h0 if side == 'old' else h1)[r], path)}) or files[(path, side)]
            s, why = judge(path, n, L, '', live.get(r, ''), nexts.get(r))
            if s: return f'{os.path.basename(r)}:{path}:{n}{" (прибрано)" if side == "old" else ""} — {why}'
    return ''


def selftest():
    SM = ['# S', '## §0 ВІДКРИТЕ', '**НАСТУПНИЙ КРОК — вирок** (`docs/EMPTY-1_brief.md`)', '1. `EMPTY-1` ескіз', '2. `EXAM-3` крок', '## §1 Що зроблено', '| 1 | `abc` | правка опису |', '## §6 Стартове', 'Старт']
    BR = ['# бриф', '## §0 Коротко', '- стан', '## §3 Рішення', '| дрібниця |', '## §5 Кроки', '| 1 | a | ☑ |', '| 2 | b | ☐ |', '## §6 Ризики', '- текст каже «вимикали», а умова пуша дивиться план']
    nx = next_ids('\n'.join(SM)); live = 'docs/summary/P_SUMMARY_2912_s1.md'
    j = lambda p, n, L, item='': judge(p, n, L, item, live, nx)[0]
    T = [('наступний пункт — з «НАСТУПНИЙ КРОК» і першого рядка порядку, не з другого', nx == {'EMPTY-1'}),
         ('§0 і стартове живого самері зупиняють, §1 — дрібне', j(live, 4, SM) and j(live, 9, SM) and not j(live, 7, SM)),
         ('S82: черга ⟂ бриф зупиняє', j('docs/CHERGA.md', 1, ['| `X-1` | опис |']) and j('kernel/Lens_governance_CHERGA.md', 1, ['| x |'])),
         ('S82: старий маршрут в іншому живому файлі зупиняє', j('docs/REPO_LAYOUT.md', 1, ['спершу панель — старий маршрут'])),
         ('П14: текст каже одне, умова пуша — інше: зупиняє навіть у §6 чужого брифу', j('docs/PUSH-2_brief.md', 10, BR)),
         ('§0 брифу наступного пункту зупиняє, чужого — дрібне', j('docs/EMPTY-1_brief.md', 3, BR) and not j('docs/UI-3_brief.md', 3, BR)),
         ('незакритий крок наступного зупиняє, закритий — дрібне', j('docs/EMPTY-1_brief.md', 8, BR) and not j('docs/EMPTY-1_brief.md', 7, BR)),
         ('порядок невідомий → §0 кожного брифу зупиняє', judge('docs/UI-3_brief.md', 3, BR, '', live, set())[0]),
         ('невпізнане місце, відсутня адреса й код зупиняють', j('docs/NEW.md', 1, ['щось']) and judge('', 0, [])[0] and j('site/src/board.mjs', 1, ['x'])),
         ('CLAUDE.md і гачки зупиняють', j('CLAUDE.md', 1, ['x']) and j('.claude/settings.json', 1, ['x'])),
         ('карта репо, рішення, рецензія, архів — дрібне', not any(j(p, 1, ['опис теки']) for p in ('docs/REPO_LAYOUT.md', 'docs/DECISIONS.md', 'reviews/x.md', 'archive/y.md'))),
         ('строк у довідці зупиняє; чутливе слово лише в пункті — теж', j('docs/DECISIONS.md', 1, ['зробити до 06.01']) and j('docs/DECISIONS.md', 1, ['опис'], 'який токен потрібен')),
         ('архів зі словом «прод» — дрібне: історія свого дня', not j('archive/y.md', 1, ['у проді 0.1.1']))]
    w = lambda p, n, L, nxs=nx, lv=live: judge(p, n, L, '', lv, nxs); D = 'docs/DECISIONS.md'
    B8 = ['## §5 Кроки', '| 5 | x | ☐ (інвентар ✅) |', '| 6 | x | ✅ 29.12 |', '## §6 Ризики', 'x']
    T += [('№1–2, 15: перший відкритий пункт, не закритий; «0.1 ·» шаблону; пункт без id — невідомо', next_ids('## §0 x\n1. ✅ `REV-7` закрито\n2. `EMPTY-1` далі\n3. `UI-1`\n') == {'EMPTY-1'}
             and next_ids('## §0 ВІДКРИТЕ\n**0.0 · Тест**\n**0.1 · `EMPTY-1` — x**\n**0.2 · `UI-1`**\n') == {'EMPTY-1'} and next_ids('## §0 x\n1. ✅ `A-1`\n2. текст\n3. `B-1`\n') == set()),
          ('№6: reviews/ у коді продукту — не архів', w('site/src/reviews/page.mjs', 1, ['x'])[0] and not w('docs/archive/a.md', 1, ['x'])[0]),
          ('№7: незакритий крок брифу-журналу зупиняє', w('docs/X-1_brief.md', 2, ['## §5 Кроки', '| 2 | b | ☐ |'], nx, 'docs/X-1_brief.md')[0]),
          ('№8: «☐ (інвентар ✅)» — відкритий, «✅» — закритий', w('docs/EMPTY-1_brief.md', 2, B8)[0] and not w('docs/EMPTY-1_brief.md', 3, B8)[0]),
          ('№9: «## 0. Коротко» і «## Коротко» — §0', all(w('docs/EMPTY-1_brief.md', 2, [h, '- стан'])[0] for h in ('## 0. Коротко', '## Коротко'))),
          ('№14: id без цифр', not w('docs/AE-NAVANT_brief.md', 2, ['## §6 Ризики', 'x'])[0]),
          ('кожен вид чутливого слова — у спокійному файлі', all(w(D, 1, [t]) == (True, f'довідка чи історія · «{k}»') for t, k in (('порядок інший', 'порядок робіт'), ('деплой лише після «так»', 'дозвіл'), ('ескіз скасовано', 'рішення'), ('Konst відклав ескіз', 'рішення'), ('відкласти на потім', 'рішення'), ('до 06.01', 'строк'),
             ('деплой нічний', 'прод'), ('API-ключ', 'секрет'), ('видалити базу', 'видалення'), ('те, що бачить людина', 'бачить людина'), ('людина не побачить помилки', 'бачить людина'), ('напис на кнопці', 'бачить людина')))),
          ('№13: «тест написано» — не напис', not w(D, 1, ['тест написано'])[0]),
          ('правило, а не «невпізнане»: черга, вхід, тексти', w('docs/CHERGA.md', 1, ['x'])[1] == 'черга' and w('.claude/x/README.md', 1, ['x'])[1] == 'вхід і дозволи' and w('docs/TXT-1_texts.md', 1, ['x'])[1] == 'тексти для людини')]
    import tempfile, shutil
    root = tempfile.mkdtemp(); R, K = root + '/prod', root + '/kern'
    def put(r, f, t):
        os.makedirs(os.path.dirname(f'{r}/{f}') or r, exist_ok=True); open(f'{r}/{f}', 'w', encoding='utf-8').write(t)
    def ci(r):
        for a in (['add', '-A'], ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'c', '--allow-empty']): subprocess.run(['git', '-C', r, *a], capture_output=True)
        return git(r, 'rev-parse', 'HEAD').strip()
    try:
        for r in (R, K): os.makedirs(r); subprocess.run(['git', 'init', '-q', r])
        base = '# б\n\n## §1 Тло\n\nопис\n\n## §5 Кроки\n\n| 1 | a | ☑ |\n| 2 | b | ☐ |\n\n## §6 Ризики\n\nспокій\n'
        put(R, 'docs/EMPTY-1_brief.md', base); put(R, 'docs/README.md', 'опис\n'); put(R, 'docs/CHERGA.md', 'x\n'); put(R, 'reviews/x.md', 'old\n'); put(R, 'run.sh', 'x\n')
        put(R, 'docs/summary/P_SUMMARY_s1.md', '## §0 x\n1. `EMPTY-1` далі\n'); put(K, 'sessions/K_summary_1.md', '## §0 x\n1. ✅ `REV-7`\n'); put(K, 'docs/CHERGA.md', 'x\n'); put(K, 'kernel/Lens_AB-1_brief.md', '## §0 Коротко\n\nстан\n')
        hd = {R: ci(R), K: ci(K)}; rs = [K, R]; sm = lambda r: sorted(f'{r}/{x}' for x in git(r, 'ls-files').split('\n') if SUMMARY.search(x))[-1]
        lv, nn = ctx(rs, hd, sm)
        def ch(f, t, mode=None):
            put(R, f, t); mode and os.chmod(f'{R}/{f}', mode); h = ci(R); o = small([R], hd, {R: h}, lv, nn); subprocess.run(['git', '-C', R, 'reset', '-q', '--hard', hd[R]]); return o
        T += [('№1: порядок одного репо не робить брифи іншого дрібними', nn == {K: set(), R: {'EMPTY-1'}} and by_ref('kern:kernel/Lens_AB-1_brief.md:3', '', rs, hd, lv, nn)[0]),
              ('№3: у зміні з двох рядків судиться й другий (зуб oneline)', 'незакритий крок' in ch('docs/EMPTY-1_brief.md', base.replace('| 1 | a | ☑ |\n| 2 | b | ☐ |', '| 1 | aa | ☑ |\n| 2 | bb | ☐ |'))),
              ('№4: прибраний відкритий крок — за старим файлом (зуб oneline)', '(прибрано) — незакритий крок' in ch('docs/EMPTY-1_brief.md', base.replace('| 2 | b | ☐ |\n', ''))),
              ('Haiku: перейменування «Кроки» зупиняє', 'заголовок розділу' in ch('docs/EMPTY-1_brief.md', base.replace('## §5 Кроки', '## §5 Інше'))),
              ('Haiku: адреса без репо, файл у двох — судяться обидва', by_ref('prod:docs/README.md:1', 'опис · `docs/CHERGA.md:1`', rs, hd, lv, nn)[0]),
              ('дрібна зміна → \'\'', ch('docs/README.md', 'інший опис\n') == ''),
              ('№16: лише права файла чи порожній файл → зупиняє', 'права' in ch('run.sh', 'x\n', 0o755) and 'права' in ch('site/new.txt', '')),
              ('№5: клас — з усіх адрес пункту, не з обраного доказу', by_ref('prod:reviews/x.md:1', 'порядок · `prod/docs/CHERGA.md:1` ⟂ `prod/reviews/x.md:1`', rs, hd, lv, nn)[0] and by_ref('prod:docs/README.md:1', 'опис · `docs/README.md:1` і `:1`', rs, hd, lv, nn) == (False, 'довідка чи історія')),
              ('№18: рядка чи файла нема → зупиняє', by_ref('prod:docs/README.md:999', '', rs, hd, lv, nn)[0] and by_ref('prod:docs/нема.md:1', '', rs, hd, lv, nn)[0])]
        T += [('крок 8: дописаний журнал вад іспиту — не зупиняльна зміна (зуб catches)', ch('tools/claude-code/exam_catches.tsv', 'a\tb\n') == '')]
        put(R, 'docs/summary/P_SUMMARY_s2.md', '## §0 y\n1. `UI-1` далі\n'); ci(R)
        T += [('№17: живе самері — на коміті мітки, не нинішнє', ctx(rs, hd, sm)[0][R].endswith('_s1.md') and ctx([R], {R: 'HEAD'}, sm)[0][R].endswith('_s2.md'))]
    finally: shutil.rmtree(root, ignore_errors=True)
    bad = 0
    for n, ok in T: print(('✓ ' if ok else '✗ ') + n); bad += not ok
    print(f'─── exam_stop selftest: {len(T) - bad}/{len(T)} ───'); return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['selftest']: sys.exit(selftest())
    if a[:1] == ['place'] and len(a) > 1:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import handoff_check as hc, handoff_exam as he
        rs = hc.session_repos(a[2] if len(a) > 2 else '/home/user'); h = {r: hc.git(r, 'rev-parse', 'HEAD') for r in rs}; live, nx = ctx(rs, h, he.summ)
        s, why = by_ref(a[1], '', rs, h, live, nx); print(('зупиняє' if s else 'дрібне') + f' — {why} (наступні: {", ".join(sorted(set().union(*nx.values()))) or "невідомо"})'); sys.exit(0)
    print('exam_stop.py selftest | place <Репо:шлях:рядок> [<корінь>] — чи зупиняє переїзд знахідка іспиту в цьому місці')
