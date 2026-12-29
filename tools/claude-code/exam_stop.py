#!/usr/bin/env python3
# exam_stop.py · EXAM-3 крок 2: знахідка іспиту нового агента — «зупиняє» переїзд чи «дрібна». Вирішує машина за МІСЦЕМ знахідки, не агент.
# живе доки: ревізія має іспит нового агента (handoff_exam.py). Бриф і рішення Konst 29.12.2026 — kernel/Lens_EXAM-3_brief.md §3.
# Чому за місцем: шість іспитів 29.12 дали 20 → 14 → 9 → 11 → 11 → 13 «незрозуміло» — нуля не буває, а вхід і порядок чисті з третього.
# ДРІБНЕ — лише за явним переліком місць; усе, чого машина не впізнала, зупиняє (помилка коштує ще один іспит, а не збитого агента).
#   Зупиняє завжди: §0 і стартове живого самері · черга · CLAUDE.md і файли дозволів · §0 і незакритий крок брифу наступного пункту ·
#   код · тексти й поведінка, які бачить людина · будь-де, крім архіву й рецензій, — рядок про порядок, дозвіл, строк, прод, секрет, видалення.
#   Дрібне: §1 і далі самері · інші розділи брифів · журнал рішень, карти, архітектура, рецензії, архів, кукбук.
# Світ (29.12.2026): ворота — лише на зупиняльні, число не спадає — до людини (contrastsecurity.com «When AI reviewers cannot agree»); дрібне
#   записують, огляду воно не відкриває (freedom251.com). Застереження: після чистого звіту повторний огляд 6 разів знайшов зупиняльне
#   (arXiv 2611.05094) — тому «зупиняє 0» не звучить як «чисто», а дрібне йде в печатку числом.
# Кличе handoff_exam.py (verdict · state · delta). Руками: python3 exam_stop.py selftest · python3 exam_stop.py place <Репо:шлях:рядок> [<корінь>]
# Зуби: STOP_INJECT=minor — усе дрібне · words — слова не судяться · unknown — невпізнане дрібне. Кожен мусить дати ✗ у selftest.
import os, re, subprocess, sys

CAP = 3   # стеля повних іспитів на один переїзд (Konst 29.12.2026: «згоден на умови зупинки з підсиленням»)
ID = r'[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d+(?:\.\d+)?'
OLD = re.compile(r'(^|/)(archive|reviews)/')
QUEUE = re.compile(r'(^|/)[\w.-]*(CHERGA|QUEUE)[\w.-]*\.md$', re.I)
ENTRY = re.compile(r'(^|/)(CLAUDE|AGENTS|PROFILE|SKILL|NIGHT_SHIFT)\.md$|(^|/)\.(claude|github)/|(^|/)settings[\w.-]*\.json$')
TEXTS = re.compile(r'(^|/)(TXT-[\w.-]*|[\w.-]*_texts?)\.md$', re.I)   # тексти, які бачить людина
SUMMARY = re.compile(r'(^|/)[\w.-]*summary[\w.-]*\.md$', re.I)
BRIEF = re.compile(r'(' + ID + r')_brief\.md$')
CALM = re.compile(r'(^|/)(shots|sessions)/[^\n]+\.md$|(^|/)(DECISIONS|ARCHITECTURE|README|HOOK_JOURNAL|[\w.-]*INDEX|[\w.-]*AUDIT|[\w.-]*LAYOUT)\.md$|(^|/)kernel/cookbook/[^/]+\.md$', re.I)
WORDS = [(n, re.compile(p, re.I)) for n, p in (
    ('порядок робіт', r'\bпоряд(?:ок|ку|ком)\b|\bмаршрут|\bнаступн\w+ (?:крок|пункт)|\bголовна робота'),
    ('дозвіл', r'\bдозв[іо]л|\bбез (?:твого |мого )?«так»|\bзаборон'),
    ('строк', r'\bстрок(?:и|у|ом|ів)?\b|\bдедлайн|⏰|\bдо \d{1,2}\.\d{1,2}\b'),
    ('прод', r'\bпрод(?:і|у|а|ом)?\b|\bвиклад(?:к|ат|ен)|\bdeploy|\bреліз'),
    ('секрет', r'\bсекрет|\bтокен|\bпарол|_(?:KEY|TOKEN|SECRET)\b'),
    ('видалення', r'\bвидал(?:и|е|я)|\brm -'),
    ('бачить людина', r'\bпуш(?:а|і|ів|у|ем)?\b|\bсповіщен|\bбанер|\bнапис|\bлюдин\w+ (?:бач|чита|діста)|\bтекст\w* (?:пуша|вікна|кнопк|картк|табло)'))]


def next_ids(summary):
    """id наступного пункту з §0 живого самері: «НАСТУПНИЙ КРОК» і перший пункт нумерованого порядку; нема — {} (тоді §0 КОЖНОГО брифу зупиняє)."""
    m = re.search(r'(?ms)^## §0\b.*?(?=^## |\Z)', summary or ''); out = set()
    for l in (m.group(0) if m else '').split('\n'):
        head = re.search(r'НАСТУПН\w+ КРОК', l)
        if head: out.update(re.findall(r'(' + ID + r')_brief', l))
        if head or re.match(r'\s*1[.)]\s', l):
            i = re.search(r'`(' + ID + r')`', l)
            if i: out.add(i.group(1))
        if re.match(r'\s*2[.)]\s', l): break
    return out


def section(lines, n):
    """Заголовок «## …», під яким стоїть рядок n (1-based), або ''."""
    return next((lines[i].strip() for i in range(min(n, len(lines)) - 1, -1, -1) if re.match(r'##\s', lines[i])), '')


def place(path, n, lines, live='', nexts=None):
    """→ (зупиняє, де) лише за місцем. path — від кореня репо; live — живе самері цього репо; nexts — id наступних пунктів."""
    h = section(lines, n); row = lines[n - 1] if 0 < n <= len(lines) else ''
    if OLD.search(path): return False, 'архів чи рецензія'
    if live and path == live:
        if not h or re.match(r'## §0\b', h): return True, '§0 живого самері'
        return (True, 'стартове') if re.search(r'стартов', h, re.I) else (False, 'самері, ' + h[3:30])
    for rx, name in ((QUEUE, 'черга'), (ENTRY, 'вхід і дозволи'), (TEXTS, 'тексти для людини')):
        if rx.search(path): return True, name
    b = BRIEF.search(path)
    if b:
        own = not nexts or b.group(1) in nexts
        if own and (not h or re.match(r'## §0\b', h)): return True, f'§0 брифу {b.group(1)}'
        if own and re.search(r'кроки', h, re.I) and row.lstrip().startswith('|') and not re.search(r'☑|✅', row): return True, f'незакритий крок {b.group(1)}'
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
    """→ ({репо: шлях живого самері}, {id наступних пунктів}) на коміті мітки."""
    live, nx = {}, set()
    for r in rs:
        f = summ(r)
        if f: live[r] = os.path.relpath(f, r); nx |= next_ids('\n'.join(show(r, heads.get(r, 'HEAD'), live[r])))
    return live, nx


def by_ref(ref, item, rs, heads, live, nexts):
    """ref — канонічна «Репо:шлях:рядок» (handoff_exam._ref_git) або '' → (зупиняє, чому)."""
    m = re.match(r'^([\w.-]+):(.+):(\d+)$', ref or '')
    r = next((x for x in rs if m and os.path.basename(x) == m.group(1)), None)
    if not r: return judge('', 0, [], item)
    return judge(m.group(2), int(m.group(3)), show(r, heads.get(r, 'HEAD'), m.group(2)), item, live.get(r, ''), nexts)


def hunks(repo, a, b):
    """Зміни a..b: [(шлях, рядок нової сторони, старий і новий текст)] | None — git не відповів."""
    d = subprocess.run(['git', '-C', repo, '-c', 'core.quotePath=false', 'diff', '-U0', '--no-renames', '--no-ext-diff', a, b], capture_output=True, text=True, errors='replace')
    if d.returncode: return None
    out, old, new, body = [], '', '', False
    for l in d.stdout.split('\n'):
        if l.startswith('diff --git '): body = False
        elif not body and l.startswith('--- '): old = '' if l[4:] == '/dev/null' else l[6:].rstrip('\t')
        elif not body and l.startswith('+++ '): new = '' if l[4:] == '/dev/null' else l[6:].rstrip('\t')
        elif l.startswith('Binary files '): out.append((l.split(' and ')[-1].rsplit(' differ', 1)[0], 0, ''))   # нетекстове — місце не впізнане → зупиняє
        elif l.startswith('@@'): body = True; out.append((new or old, int(re.match(r'@@ -\d+(?:,\d+)? \+(\d+)', l).group(1)), ''))
        elif body and l[:1] in ('+', '-'): out[-1] = (*out[-1][:2], out[-1][2] + l[1:] + '\n')
    return out


def small(rs, h0, h1, live, nexts):
    """Чи всі зміни після іспиту — у дрібних місцях: '' або перша зупиняльна «Репо:шлях:рядок — чому». Лише '' дозволяє дельта-іспит замість повного."""
    for r in rs:
        if h0.get(r) == h1.get(r): continue
        hs = hunks(r, h0[r], h1[r])
        if hs is None: return f'{os.path.basename(r)}: git diff не відповів'
        for path, n, text in hs:
            s, why = judge(path, max(n, 1), show(r, h1[r], path), text, live.get(r, ''), nexts)
            if s: return f'{os.path.basename(r)}:{path}:{n} — {why}'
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
    bad = 0
    for n, ok in T: print(('✓ ' if ok else '✗ ') + n); bad += not ok
    print(f'─── exam_stop selftest: {len(T) - bad}/{len(T)} ───'); return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['selftest']: sys.exit(selftest())
    if a[:1] == ['place'] and len(a) > 1:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import handoff_check as hc, handoff_exam as he
        rs = hc.session_repos(a[2] if len(a) > 2 else '/home/user'); h = {r: hc.git(r, 'rev-parse', 'HEAD') for r in rs}; live, nx = ctx(rs, h, he.summ)
        s, why = by_ref(a[1], '', rs, h, live, nx); print(('зупиняє' if s else 'дрібне') + f' — {why} (наступні: {", ".join(sorted(nx)) or "невідомо"})'); sys.exit(0)
    print('exam_stop.py selftest | place <Репо:шлях:рядок> [<корінь>] — чи зупиняє переїзд знахідка іспиту в цьому місці')
