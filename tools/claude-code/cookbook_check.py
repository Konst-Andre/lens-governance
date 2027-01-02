#!/usr/bin/env python3
# cookbook_check.py — кукбук звіряє сам себе й ядро; лише читає. Запуск з кореня ядра: python3 tools/claude-code/cookbook_check.py [--quiet] [корінь]
# живе доки: кукбук ядра має індекс §3 і номери A / B / T. Народився з чернетки FAB-1 (sessions/FAB-1/FAB-1_cookbook.md §7), ставка K6
# прийнята Konst 18.11.2026; у env_check ядра — рядком ⚠ / ✗ (прогін ≈ 0,06 с, замір 18.11.2026). Практика — CI звіряє механічне
# (покажчики, мапи), прозу пише людина (ADR eslint-plugin-vite 0002; ggen toc.yml — «fail CI if out of date»; 18.11.2026).
# Перевіряє: (3) мапа §3 ↔ заголовки томів (✗) · запис, якого індекс не згадує (⚠) · (4) номери wsd → дім сьогодні (⚠ — заголовка нема; ⓘ — живе не у wsd)
#   · (5) файли-джерела, яких у репо нема (ⓘ, число — FAB-1 Н1, борг) · (6) мітки «pending / не перевірено» (ⓘ, число).
# Не перевіряє (свідомо): шапку «Записи тому» і вагу тому в індексі — обидві прибрано з тексту 18.11.2026 (брехали; мапу тримає §3).
#   · (7) рецепт, новіший за A133 / B5 / T16, без рядка «Іспит рецепту: ДД.ММ.РРРР» (⚠) — його ще ніхто не читав очима нового агента.
#     Запис лотка К-18 і новіший — так само.
#   · (8) рецепт із готовим кодом продукту ⟂ збірка за його текстом (cookbook_build.py check; ⚠ — тесту ще нема, ✗ — текст, тест чи код змінились після збірки).
# --quiet — лише ⚠ / ✗ і підсумок (для env_check). Вихід 1, коли є ✗.
# find "що на екрані: фраза Konst" — які рецепти відкрити (Haiku читає §2 індексу; ≈ 5 с); find --exam [--old <коміт>] [--runs 3] — чи знаходяться рецепти за
#   словами Konst (tools/claude-code/cookbook_find.tsv): руками, коли правиш §2 пакетом чи міняєш модель; не на старті й не в гачку (Sol, 23.12.2026). Рішення — на --runs 9:
#   на трьох «рядки не чіпали» гойдались 20 → 15 самі собою. selftest — зуби розбору відповіді, без моделі.
# exam A137 [A135 …] --task "що просить Konst у новому продукті" [--no-sol] — іспит рецепту: Haiku і Sol читають ЛИШЕ рецепт і кажуть, як би
#   робили; де помилились чи не зрозуміли — дірка рецепта (правило — kernel/cookbook/Lens_cookbook_INDEX.md «Як читати» п. 5; Konst 22.12.2026).
import glob, json, os, re, subprocess, sys
QUIET = '--quiet' in sys.argv
args = [x for x in sys.argv[1:] if x != '--quiet']
EXAM, FIND, TEETH = args[:1] == ['exam'], args[:1] == ['find'], args[:1] == ['selftest']
root = args[0] if args and not (EXAM or FIND or TEETH) else '.'
cb = os.path.join(root, 'kernel/cookbook')
vols = {v: f for f in sorted(glob.glob(cb + '/Lens_*cookbook_[1-6]_*.md')) for v in [re.search(r'_(\d)_', f).group(1)]}
bad = warn = 0
def info(text):
    if not QUIET: print('ⓘ', text)
def out(mark, text):
    global bad, warn
    bad += mark == '✗'; warn += mark == '⚠'; print(mark, text)
heads = {}                                   # номер → (том, рядок)
for v, f in vols.items():
    L = open(f, encoding='utf-8').read().split('\n')
    mine = []
    for i, l in enumerate(L, 1):
        m = re.match(r'^#{2,3}\s+((?:A|B|T)\d+(?:\.\d+)?(?:-б)?)[. ·]', l) or re.match(r'^\*\*((?:A|B)\d+\.\d+)\.', l)
        if m: heads[m.group(1)] = (v, i); mine.append(m.group(1))
TRAY = cb + '/Lens_cookbook_delta_running.md'; vols['лоток'] = TRAY; trayh = {}   # записи лотка К-N: іспит їм — у тій самій сесії, не при мерджі (Konst 01.01.2027: «треба, щоб це працювало як машина»)
for i, l in enumerate(open(TRAY, encoding='utf-8').read().split('\n') if os.path.isfile(TRAY) else [], 1):
    m = re.match(r'^#{2,3}\s+[КK]-(\d+)(?![\w-])', l)
    if m: trayh['К-' + m.group(1)] = ('лоток', i)
def section(k):                              # текст рецепта: від заголовка до наступного того ж рівня → (файл, від, до, текст)
    v, i = heads.get(k) or trayh[k]; L = open(vols[v], encoding='utf-8').read().split('\n')
    e = next((j for j in range(i, len(L)) if re.match(r'^#{1,3} ' if k in trayh else r'^#{1,2} ', L[j])), len(L))
    return vols[v], i, e, '\n'.join(L[i - 1:e])
EXAMINED = re.compile(r'Іспит рецепту:\*{0,2} \d\d\.\d\d\.\d{4}')
def exam():
    import tempfile
    a = args[1:]; task = ''
    if '--task' in a: j = a.index('--task'); task = a[j + 1] if j + 1 < len(a) else ''; del a[j:j + 2]
    sol = '--no-sol' not in a; ks = [x for x in a if x != '--no-sol']
    ks = [re.sub(r'^K-', 'К-', k) for k in ks]; miss = [k for k in ks if k not in heads and k not in trayh]
    if not ks or miss or len(task) < 20: sys.exit(f'✗ exam: треба номер рецепта і --task "…" (≥ 20 знаків); нема в кукбуці: {miss or "—"}')
    S = [section(k) for k in ks]
    q = ('Ти — новий агент, нічого не знаєш про попередню роботу. Власник просить: «' + task + '».\nПрочитай лише рецепти ' +
         ', '.join(f'{k} ({os.path.relpath(f, root)}:{i}-{e})' for k, (f, i, e, _) in zip(ks, S)) +
         '; дозволено рецепти, на які вони посилаються (мапа — kernel/cookbook/Lens_cookbook_INDEX.md §3). Коду продуктів не відкривай.\n'
         'Відповідай українською, коротко. На кожен рецепт — шість рядків:\nНАВІЩО: · ЩО ПОТРІБНО ДО ПОЧАТКУ: · ПЕРШІ ТРИ КРОКИ: · '
         'НАЙДОРОЖЧА ПОМИЛКА: · ЯК ЗРОЗУМІЮ, ЩО ГОТОВО: · НЕЗРОЗУМІЛО АБО БРАКУЄ (адреса рядка; «нема» — якщо нема):\n'
         'Далі — до 6 місць, де рецепт дає помилитись або суперечить собі: адреса рядка · що станеться · що дописати.\n'
         'Останній рядок — почав би роботу зараз чи спершу спитав би, і що саме. Чого нема в рецепті — те в «БРАКУЄ», не вигадуй.')
    d = tempfile.mkdtemp(prefix='recipe-exam-'); qf = d + '/q.txt'; open(qf, 'w', encoding='utf-8').write(q)
    run = {'haiku': ['claude', '-p', q, '--model', 'haiku', '--effort', 'medium', '--allowedTools', 'Read', 'Grep', 'Glob', '--permission-mode', 'dontAsk',
                     '--max-budget-usd', '0.6', '--setting-sources', 'local', '--disable-slash-commands', '--no-session-persistence']}
    if sol: run['sol'] = [sys.executable, 'tools/claude-code/xreview.py', 'run', '--q', q, '--effort', 'medium', '--subject', 'Іспит рецепту: ' + ', '.join(ks),
                          '--no-evidence', 'іспит рецепту: судиться текст рецепта, заміру тут не буває', '--no-own', 'іспит рецепту: своя картина агента — це сам рецепт, його й перевіряють',
                          *[x for f, i, e, _ in S for x in ('--file', f'{os.path.relpath(f, root)}:{i}-{e}')]]
    P = {n: subprocess.Popen(c, cwd=root, stdin=subprocess.DEVNULL, stdout=open(f'{d}/{n}.txt', 'w'), stderr=subprocess.STDOUT) for n, c in run.items()}
    rc = {n: p.wait() for n, p in P.items()}
    for n in run: print(f'===== {n} · вихід {rc[n]} · {d}/{n}.txt\n' + open(f'{d}/{n}.txt', encoding='utf-8').read().strip())
    print('\nдалі: кожне зауваження — вирок (прийнято / хибне / лишаємо — чому); у рецепт — рядок «**Іспит рецепту:** ДД.ММ.РРРР · хто · прийнято N з M».')
    sys.exit(any(rc.values()))
if EXAM: exam()
def table():                                 # §2 індексу: рядки «Роблю… | Дивлюсь | Том» — те, що читає агент
    T = open(cb + '/Lens_cookbook_INDEX.md', encoding='utf-8').read(); return T[T.index('## §2 '):T.index('## §3 ')]
ID = r'(?<![\w.])(?:[ABT]\d+(?:\.\d+)?(?:-б)?|К-\d+)(?!\w)'   # К-17 — запис лотка (Lens_cookbook_delta_running.md)
LINE = re.compile(r'(?m)^[^\w\n]*(\d+)[ \t]*[:.](.*)$')
def tray(): return set(re.findall(r'(?<![\w-])К-\d+(?!\w)', open(cb + '/Lens_cookbook_delta_running.md', encoding='utf-8').read()))
def haiku(q):
    r = subprocess.run(['claude', '-p', '--model', 'haiku', '--effort', 'medium', '--tools', '', '--output-format', 'json', '--max-budget-usd', '0.4', '--setting-sources', 'local',
                        '--disable-slash-commands', '--no-session-persistence'], input=q, capture_output=True, text=True, timeout=240)
    j = json.loads(r.stdout); return j['result'], j.get('total_cost_usd', 0)
def ask(ph, tab):                            # Haiku читає лише §2 → {номер фрази: [рецепти як є, і вигадані]}; рядка нема → фрази нема в словнику
    a, c = haiku('Нижче — покажчик рецептів інтерфейсу. Далі — фрази власника продукту, кожна окремо; у дужках — що на екрані. На кожну фразу назви до 3 номерів рецептів, '
        'які варто відкрити агентові, що її почув, найкращий першим. Фраза — похвала, доручення по роботі чи про інше, або жоден рядок не підходить — порожній список. Не вгадуй.\n'
        'Відповідь — рівно один рядок на кожну фразу, «<номер фрази>: A12, B3.1» (рецепта нема — порожньо після двокрапки), без пояснень.\n\n' + tab + '\n\nФРАЗИ:\n' + '\n'.join(f'{i}. {x}' for i, x in enumerate(ph, 1)))
    return {int(m.group(1)): re.findall(ID, m.group(2))[:3] for m in LINE.finditer(a)}, c
def hit(gold, g):                            # g — відповідь (None — рядка нема) → (перший влучив, серед трьох); «-» — лише явно порожня відповідь
    if g is None: return 0, 0
    return (int(not g),) * 2 if gold == ['-'] else (int(g[:1] == gold[:1] or bool(g) and g[0] in gold), int(bool(set(g) & set(gold))))
def teeth():                                 # зуби без моделі: розбір відповіді й лічба влучань (Sol 23.12.2026: вигаданий номер ішов за «порожньо»)
    P = lambda a: {int(m.group(1)): re.findall(ID, m.group(2))[:3] for m in LINE.finditer(a)}
    C = [('запис лотка не губиться', P('1: К-17, A18.1') == {1: ['К-17', 'A18.1']}), ('вигаданий номер лишається у відповіді', P('1: A99999') == {1: ['A99999']}), ('«-б» не зрізано', P('2. A89-б, B3.1') == {2: ['A89-б', 'B3.1']}),
         ('порожній рядок ≠ пропущений', P('1:\n3: A5') == {1: [], 3: ['A5']}), ('пропущений рядок — не влучання і для «-»', hit(['-'], None) == (0, 0)),
         ('«-»: порожньо ✓, вигаданий номер ✗', hit(['-'], []) == (1, 1) and hit(['-'], ['A99999']) == (0, 0)), ('третій у списку — влучив, але не першим', hit(['A24'], ['A1', 'A2', 'A24']) == (0, 1))]
    for n, ok in C: print('✓' if ok else '✗', n)
    print(f'пунктів ✓ {sum(ok for _, ok in C)} з {len(C)}'); sys.exit(0 if all(ok for _, ok in C) else 1)
def find():
    import random
    from concurrent.futures import ThreadPoolExecutor
    if '--exam' not in args:
        A, c = ask([' '.join(args[1:])], table()); G = A.get(1, [])
        print(' · '.join(f'{k} (том {heads[k][0]})' if k in heads else f'{k} (лоток: kernel/cookbook/Lens_cookbook_delta_running.md)' if k in tray() else f'{k} (нема в кукбуці)' for k in G) or 'рецепта не знайдено', f'· haiku medium ≈${c:.3f}'); sys.exit(0)
    S = [l.split('\t') for l in open(os.path.join(root, 'tools/claude-code/cookbook_find.tsv'), encoding='utf-8').read().split('\n') if l and l[0] != '#']
    bad = [s for s in S if len(s) != 4 or s[1] != '-' and any(k not in heads and k not in tray() for k in s[1].split())]
    if bad: sys.exit(f'✗ cookbook_find.tsv: рядок не з 4 полів чи рецепта нема в томах: {bad[:3]}')
    n = max(1, int(args[args.index('--runs') + 1])) if '--runs' in args else 3; O = [random.Random(k).sample(range(len(S)), len(S)) for k in range(n)]
    tabs = {'зараз': table()}                # --old <коміт> — той самий набір і той самий порядок на старому §2: пара «до → після»
    if '--old' in args:
        T = subprocess.run(['git', '-C', root, 'show', args[args.index('--old') + 1] + ':kernel/cookbook/Lens_cookbook_INDEX.md'], capture_output=True, text=True, check=True).stdout
        tabs = {'до': T[T.index('## §2 '):T.index('## §3 ')], **tabs}
    J = [(v, o) for v in tabs for o in O]
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(lambda j: ask([f'({S[i][2]}) «{S[i][3]}»' for i in j[1]], tabs[j[0]]), J))
    M, D = {}, {}
    for (v, o), (A, _) in zip(J, R):
        for p, i in enumerate(o, 1): M.setdefault((v, i), []).append(hit(S[i][1].split(), A.get(p))); D.setdefault((v, i), []).append(A.get(p))
    maj = lambda v, i: sum(x[1] for x in M[v, i]) * 2 > n
    ed = {k for s in S if s[0] == 'п' for k in s[1].split()[:1]}   # «свіжі» ділимо: рецепти, чиї рядки правили, і решта — її приріст і є шум моделі
    grp = lambda s: 'с+' if s[0] == 'с' and s[1] in ed else s[0]
    for t, nm in (('п', 'правка'), ('к', 'контроль'), ('с+', 'свіжі, рядки правлено'), ('с', 'свіжі, рядки не чіпали (шум)')):
        for neg in (0, 1):
            I = [i for i, s in enumerate(S) if grp(s) == t and (s[1] == '-') == bool(neg)]
            if I: print(f'{nm} · {"порожньо, де треба" if neg else "знайдено серед трьох"}: ' + ' → '.join(f'{v} {sum(maj(v, i) for i in I)} з {len(I)}' + ('' if neg else f' (першим {sum(x[0] for i in I for x in M[v, i]) / n:.0f}, за прогонами {sum(x[1] for i in I for x in M[v, i])}/{len(I) * n})') for v in tabs))
    show = lambda v, i: ' / '.join('ПРОПУСК' if g is None else ','.join(g) or '—' for g in D[v, i])
    for i, s in enumerate(S):
        w = [maj(v, i) for v in tabs]
        if '--quiet' not in sys.argv and (not w[-1] or w[0] != w[-1]): print(f'{"✓" if w[-1] else "✗"}{" було ✗" if w[-1] and not w[0] else " було ✓" if w[0] and not w[-1] else ""} {s[0]} · ({s[2]}) {s[3]} → {s[1]} · {show("зараз", i)}')
    miss = sum(g is None for G in D.values() for g in G); fake = sorted({k for G in D.values() for g in G for k in g or [] if k not in heads})
    print(f'haiku medium · прогонів {n} · ≈${sum(c for _, c in R):.3f} · пропущених рядків {miss} · номерів, яких нема: {", ".join(fake) or 0}'); sys.exit(0)
if TEETH: teeth()
if FIND: find()
for k in heads:                              # 7. новий рецепт без іспиту
    m = re.fullmatch(r'([ABT])(\d+)', k)
    if m and int(m.group(2)) > {'A': 133, 'B': 5, 'T': 16}[m.group(1)] and not EXAMINED.search(section(k)[3]):
        out('⚠', f'{k}: рецепт без іспиту — python3 tools/claude-code/cookbook_check.py exam {k} --task "…", тоді рядок «**Іспит рецепту:** ДД.ММ.РРРР · …»')
for k in trayh:                              # 7-б. запис лотка — так само (К-17 і старші — на мерджі)
    if int(k[2:]) > 17 and not EXAMINED.search(section(k)[3]):
        out('⚠', f'{k}: запис лотка без іспиту — python3 tools/claude-code/cookbook_check.py exam {k} --task "…", тоді рядок «**Іспит рецепту:** ДД.ММ.РРРР · …»')
I = open(cb + '/Lens_cookbook_INDEX.md', encoding='utf-8').read().split('\n')
idx = {}
for i, l in enumerate(I, 1):                 # 3. мапа §3 ↔ заголовки
    m = re.match(r'^\| `((?:A|B|T)[\d.]+)` \|.*\| \*\*(\d)\*\* \|$', l)
    if m: idx[m.group(1)] = (m.group(2), i)
for k, (v, i) in idx.items():
    if k not in heads: out('✗', f'індекс:{i} → {k}: заголовка нема в жодному томі')
    elif heads[k][0] != v: out('✗', f'індекс:{i} → {k}: том {v}, а лежить у томі {heads[k][0]}')
for k in sorted(set(re.findall(r'(?<![\w-])К-\d+(?!\w)', table())) - tray()): out('✗', f'індекс §2 → {k}: запису нема в лотку (Lens_cookbook_delta_running.md) — змерджено? став номер рецепта')
whole = '\n'.join(I); whole = whole[whole.index('## §3 '):whole.index('## §4 ')]   # лише мапа: згадка в §2 — не повна адреса (аудит 24.12: A139 без §3 проходив)
def toms(l):                                 # рядок §2: томи колонки ⟂ томи названих рецептів → зайві в колонці
    cells = [x.strip() for x in re.split(r'(?<!\\)\|', l)[1:-1]]
    if len(cells) != 3: return set()
    ks = [k for k in re.findall(ID, cells[1]) if k in heads]; col = set(re.findall(r'\*\*(\d)\*\*', cells[2]))
    return (col - {heads[k][0] for k in ks} or ({'порожньо'} if not cells[2] else set())) if ks else set()
for i, l in enumerate(I, 1):
    if l.startswith('|') and I.index('## §2 Задача → запис → том') < i <= next(j for j, x in enumerate(I) if x.startswith('## §3 ')) and toms(l):
        out('✗', f'індекс:{i} → том {", ".join(sorted(toms(l)))} у колонці §2, а названі рецепти — в інших томах')
for k, (v, i) in heads.items():
    if k not in idx and k.split('.')[0] not in idx and not re.search(r'`' + re.escape(k) + r'[`\s(]', whole): out('⚠', f'{k} (том {v}:{i}) — індекс не згадує ніде')
wsd = {}                                     # 4. номери wsd → де вони сьогодні
for f in glob.glob(root + '/kernel/wsd/*.md') + [root + '/kernel/Lens_excel_protocol.md']:
    for l in open(f, encoding='utf-8'):
        m = re.match(r'^## (\d{1,2}\.\d{1,2}(?:-[а-я])?) ', l)
        if m: wsd.setdefault(m.group(1), []).append(os.path.basename(f))
cited = {}
files = sorted(glob.glob(cb + '/*.md'))
for f in files:
    for i, l in enumerate(open(f, encoding='utf-8'), 1):
        for m in re.finditer(r'(?:wsd|Work_Standard\.md`?) (\d{1,2}\.\d{1,2}|Д-\d+)', l): cited.setdefault(m.group(1), []).append(f'{os.path.basename(f)[5:19]}:{i}')
for n in sorted(cited, key=lambda s: [int(t) for t in re.findall(r'\d+', s)]):
    homes = wsd.get(n, []); home = 'Work_Standard.md' if 'Work_Standard.md' in homes else (homes[0] if homes else None)
    if not home: out('⚠', f'wsd {n}: заголовка нема ({len(cited[n])} посилань, перше {cited[n][0]})')
    elif home != 'Work_Standard.md': info(f'wsd {n} живе в {home} ({len(cited[n])} посилань)')
tracked = {os.path.basename(p) for p in subprocess.run(['git', '-C', root, 'ls-files'], capture_output=True, text=True).stdout.split('\n')}
gone = {}                                    # 5. названі файли-джерела, яких у репо нема
for f in files:
    for i, l in enumerate(open(f, encoding='utf-8'), 1):
        for m in re.finditer(r'(?<![:\w/])`?((?:QR_Lens|Drive_Lens|StockCheck|EquipLens|KPI_Lens|Lens)_[\w.]+\.(?:html|js|py|md))', l):
            if m.group(1) not in tracked: gone.setdefault(m.group(1), f'{os.path.basename(f)[5:19]}:{i}')
if gone: info(f'файлів-джерел поза репо (FAB-1 Н1, борг): {len(gone)} (напр. {", ".join(list(gone)[:3])})')
age = sum(len(re.findall(r'pending|Перевірити при|не перевірено', open(f, encoding='utf-8').read())) for f in files)
info(f'міток «pending / перевірити при / не перевірено»: {age}')   # 6. вік — лише число
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cookbook_build as bld   # 8. готовий код ⟂ збірка
RS = bld.recipes(root); TS = bld.tests(root); owe = []
for k in [k for k in RS if k in TS or bld.takes(RS[k])]:
    m, w = bld.state(root, k, RS); debt = m == '✗' and k not in TS and k not in bld.stamps(root)
    if debt: owe.append(k)
    elif m == '✗': out('✗', f'{k}: {w} — cookbook_build.py run {k}')
    elif m == '⚠': out('⚠', f'{k}: {w} — не вийшла: спершу прав рецепт (чи тест, якщо винен він); далі cookbook_build.py blind {k}')
    else: info(f'{k}: {w}')
if owe: out('⚠', f'готовий код пропонують, а за текстом не зібрані — {len(owe)}: {", ".join(owe)}; береш такий рецепт — спершу тест збірки (Lens_cookbook_INDEX «Як читати» п. 7)')
print(f'кукбук: записів {len(heads)} · індекс §3 {len(idx)} · ✗ {bad} · ⚠ {warn}')
sys.exit(1 if bad else 0)
