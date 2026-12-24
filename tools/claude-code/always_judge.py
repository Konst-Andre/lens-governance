#!/usr/bin/env python3
# always_judge — суддя щосесійних файлів: що коміт ДОПИСУЄ у файл, який агент вантажить кожної сесії, і чи варте воно місця там.
# живе доки: CLAUDE.md, профіль і .claude/rules/ без paths: приходять у контекст кожної сесії.
"""Подія (Konst QR CC-30, 23.12.2026): аудит CLAUDE.md проєкту QR за $1,19 знайшов переказ профілю, історію рішень і лічби тестів, що відстали, —
«Якого хріна воно туди взагалі попало? Ми ж будували навколо цього якісь там інструменти». Діра: doc_health M13 ловить лише дослівну копію
(≥ 8 слів поспіль), а переказ, історію й лічби не бачив ніхто до аудиту.

Три ознаки (судить дешева модель — лише ДОДАНИЙ текст коміту, не весь файл):
  копія   — те саме правило вже є в загальнішому щосесійному файлі (профіль → CLAUDE.md ядра → CLAUDE.md репо), хоч іншими словами
  історія — розповідь, як і чому правило мінялось, замість самого правила (дата й джерело в дужках — не історія)
  лічба   — число, яке зміниться само, без правки цього файла (скільки тестів, файлів, версій), і яке друкує прилад

Вирок моделі — кандидат, не доказ: цитата мусить дослівно бути в доданому тексті, а для «копії» — ще й рядок дому в загальнішому файлі;
решту відкидає програма. Збій моделі, мережі чи часу коміту не валить (рядок ⓘ).

Запуск:
  python3 always_judge.py staged [<репо>]            — індекс ⟂ HEAD (кличе commit_files.py commitmsg, п. 20)
  python3 always_judge.py commit <sha> [<репо>]      — той самий суд над минулим комітом (заміри, калібрування)
  python3 always_judge.py full [<репо>]              — увесь CLAUDE.md і .claude/rules/ репо як доданий (без профілю й шаблону; старий борг; ≈ $0,02): кандидати агентові
  python3 always_judge.py text <файл> [<репо>]       — те саме для названого файла
  python3 always_judge.py selftest
Вихід: 0 — чисто чи нема що судити · 1 — є знахідки · 3 — модель не відповіла."""
import difflib, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import doc_drift as dd
import doc_health as dh

MODEL, EFFORT, TIMEOUT = 'haiku', 'medium', 90
MIN_ADD = 25
STORY = re.compile(r'\b[A-Z]{1,4}-?\d{1,3}\s*:|\b(?:раніше|замінило|було|колись|тепер)\b', re.I)   # коротка історія «CC-16: клас виявився зайнятим» теж іде судді (аудит 24.12 №6)
# коротше — опечатка, шлях, дата: не судимо; крім лічби (Sol №1: «Тести: 45/45» коротше за поріг)
COUNT = re.compile(r'\b\d+\s*/\s*\d+\b|\b\d+\s+(?:тест|зуб|пункт|перевір|файл|рядк|випадк)')
CORE = 'tools/claude-code/'
RUN = re.compile(r'(?<![\d/])(\d{2,})/\1(?![\d/])')   # «45/45» — підсумок прогону: ловить програма, моделі не довіряємо (вона пропускала 2 з 6); дата «5/5/2027» і поріг «3/3» — не лічба (аудит 24.12 №7)
KINDS = ('копія', 'історія', 'лічба')

def git(top, *a):
    return subprocess.run(['git', '-c', 'core.quotePath=false', '-C', top, *a], capture_output=True).stdout.decode('utf-8', 'replace')

def always(f, text):
    """Чи файл приходить у кожну сесію (той самий перелік, що doc_health M13)."""
    head = re.match(r'---\r?\n(.*?)\r?\n---\s*(?:\r?\n|$)', text, re.S)   # лише YAML-шапка, не тіло; CRLF теж (аудит 24.12 №11)
    if f in ('CLAUDE.md', CORE + 'PROFILE.md', CORE + 'templates/CLAUDE_template.md'): return True
    return bool(re.match(r'\.claude/rules/[^/]+\.md$', f)) and not (head and re.search(r'(?m)^paths:', head[1]))

def body(f, text):
    """Рядки, що справді вантажаться: профіль — лише блок ```text; деінде — без блочних HTML-коментарів (Claude Code їх вирізає)."""
    if f.endswith('PROFILE.md'):
        m = re.search(r'(?ms)^```text\n(.*?)^```', text); text = m.group(1) if m else text   # маркера нема — завантажувач дає весь файл, суддя теж (№17)
    return [l for l in re.sub(r'(?ms)^<!--.*?-->[ \t]*$', '', text).split('\n') if l.strip()]

def added(old, new):
    """→ [(рядок нового файла, доданий у ньому текст, старий рядок)] — для правленого рядка лише нові слова з трьома сусідніми по боках."""
    so = set(old); add = [l for l in new if l not in so]; sn = set(new); gone = [l for l in old if l not in sn]; out = []
    for l in add:
        best = max(gone, key=lambda o: difflib.SequenceMatcher(None, o[:300], l[:300], autojunk=False).quick_ratio(), default=None)
        if best is None or difflib.SequenceMatcher(None, best[:300], l[:300], autojunk=False).ratio() < .5: out.append((l, l, '')); continue
        a, b = best.split(), l.split(); bits = []
        for op, _, _, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op in ('insert', 'replace'): bits.append(' '.join(b[max(0, j1 - 3):j2 + 3]))
        t = ' … '.join(bits)
        if t: out.append((l, t, best))
    return [x for x in out if len(re.sub(r'\W', '', x[1])) >= MIN_ADD or COUNT.search(x[1]) or STORY.search(x[1])]

def upper(top, f, rev=''):
    """Загальніші щосесійні файли: → [(ім'я, текст)]. rev — ревізія свого репо (режим commit судить тодішнім текстом, №18); '' — індекс."""
    k = dh._kernel(top); own = bool(k) and os.path.realpath(top) == k; out = []
    def rd(p, base=None):   # у своєму репо — індекс: коміт понесе його, не робочу копію (Sol №6)
        base = base or k; t = git(base, 'show', rev + ':' + p) if os.path.realpath(base) == os.path.realpath(top) else ''
        return '\n'.join(body(p, t or open(os.path.join(base, p), encoding='utf-8').read()))
    if not k or f == CORE + 'PROFILE.md': return []
    out.append(('профіль', rd(CORE + 'PROFILE.md')))
    if not (own and f == 'CLAUDE.md'): out.append(('CLAUDE.md ядра', rd('CLAUDE.md')))
    if f.startswith('.claude/rules/') and not own and os.path.isfile(os.path.join(top, 'CLAUDE.md')):
        out.append(('CLAUDE.md репо', rd('CLAUDE.md', top)))
    return out

def prompt(f, items, ups):
    return (
        f'Файл `{f}` агент-програміст завантажує в контекст КОЖНОЇ сесії, тому в ньому має лишатись тільки те, що змінює його дії саме в цьому репо. '
        'Суди лише ДОДАНИЙ текст кожного пункту (рядок цілком дано для контексту). Знайди в доданому тексті:\n'
        '«копія» — ціле речення чи пункт переказує правило, яке вже є в загальніших файлах нижче, хоч іншими словами, і нічого не уточнює для цього репо; '
        'приберемо його — агент діятиме так само. Довгий переказ лишається копією, навіть коли поруч названо дім. '
        'НЕ копія: вказівник на дім із кількома словами, про що він («після push — read-back (профіль, ЦИКЛ п.7)»); коротке нагадування всередині пункту, '
        'який каже про інше; уточнення для цього репо (його шляхи, команди, назви, дані, гілки, пристрій, винятки); застереження про секрети й дані людей.\n'
        '«історія» — розповідь, що було раніше, як мінялось рішення, який випадок навчив (зокрема в дужках: «замінило 19.12», «CC-16: клас виявився зайнятим»), — без неї агент діяв би так само. '
        'НЕ історія: дата чи джерело в дужках («Konst 19.12.2026», «виняток — Konst 18.10: …»); причина, яка пояснює межу правила; чинний строк.\n'
        '«лічба» — кількість, яка застаріє сама, без правки цього файла, бо росте з кодом (скільки тестів пройшло «45/45», скільки файлів, рядків, комітів). '
        'НЕ лічба: поріг, межа, розмір, ціна, час, версія правила, номер пункту, назва файла з числом, адреса; опис того, що саме перевіряє тест («6 станів поля», «9 випадків», «8 виглядів»).\n'
        'Сумніваєшся — не називай: хибна знахідка зупиняє роботу. Нема порушень — порожній масив [].\n'
        'Відповідь — лише JSON-масив: [{"n": <пункт>, "kind": "копія|історія|лічба", "quote": "<ДОСЛІВНИЙ шматок доданого тексту, 3–20 слів>", '
        '"home": "<лише для копії: ДОСЛІВНИЙ шматок загальнішого файла, 5–20 слів>", "why": "<одне коротке речення>"}]\n\n'
        + ''.join(f'=== ЗАГАЛЬНІШИЙ ФАЙЛ: {n} ===\n{t}\n\n' for n, t in ups)
        + '=== ДОДАНО ===\n' + '\n\n'.join(f'[{i}] рядок: {l[:1500]}\n    додано: {t[:1500]}' for i, (l, t, _) in enumerate(items, 1)))

norm = lambda s: ' '.join(re.findall(r'\w+', s.lower())) if isinstance(s, str) else ''
has = lambda q, t: any(f' {q} ' in f' {x} ' for x in (t if isinstance(t, list) else [t]))   # цілими словами (Sol №5)

def sift(ans, items, ups):
    """Лишає тільки знахідки, чиї цитати є дослівно. → (знахідки, відкинуто)."""
    out, bad, U = [], 0, [(n, norm(t)) for n, t in ups]
    for x in ans if isinstance(ans, list) else []:
        try:
            i = int(x['n']) - 1; l, t, was = items[i]; k, q = x['kind'], norm(x['quote']); parts = [norm(p) for p in t.split(' … ')]   # склейка двох вставок — не цитата (№10)
            if i < 0: raise IndexError
        except (KeyError, ValueError, IndexError, TypeError, OverflowError): bad += 1; continue
        # цитата — з доданого й не зі старого рядка: сусідні слова дано лише для контексту (Sol №4)
        ok = k in KINDS and len(q) >= 3 and has(q, parts) and not has(q, norm(was)) and 'copy-ok' not in l
        home = ''
        if ok and k == 'копія':
            h = norm(x.get('home')); home = next((n for n, u in U if len(h.split()) >= 4 and has(h, u)), ''); ok = bool(home)
        if ok and os.environ.get('AJ_INJECT') != 'sift': out.append(dict(i=i, kind=k, quote=x['quote'], why=str(x.get('why', '')), home=home, at=str(x.get('home', ''))))
        else:
            bad += 1
            if os.environ.get('AJ_DEBUG'): print('відкинуто:', json.dumps(x, ensure_ascii=False), file=sys.stderr)
    return out, bad

def runs(items):
    out = []
    for i, (l, t, was) in enumerate(items):
        m = next((m for m in RUN.finditer(t) if m[0] not in was and 'copy-ok' not in l), None)
        if m: out.append(dict(i=i, kind='лічба', quote=t[max(0, m.start() - 40):m.end()].strip(), why='підсумок прогону застаріє з першим новим тестом — «усі ✓», число друкує прилад', home='', at=''))
    return out

def ask(text):
    try: return dd.ask(text, MODEL, EFFORT, TIMEOUT)
    except (OSError, subprocess.SubprocessError): return None, None

def cache_file(top):
    d = git(top, 'rev-parse', '--absolute-git-dir').strip()
    return os.path.join(d, 'always_judge.json') if d else ''

def cached(top):
    try: return json.load(open(cache_file(top), encoding='utf-8'))
    except (OSError, ValueError): return {}

def remember(top, c):
    try:
        f = cache_file(top); t = f'{f}.{os.getpid()}.tmp'
        json.dump(dict(list(c.items())[-300:]), open(t, 'w', encoding='utf-8'), ensure_ascii=False); os.replace(t, f)
    except OSError: pass

def judge(top, pairs, keep=False, rev=''):
    """pairs: [(файл, старий текст, новий текст)] → (рядки звіту, код)."""
    lines, rc = [], 0
    for f, old, new in pairs:
        if not always(f, new): continue
        if not always(f, old): old = ''   # файл щойно став щосесійним — судимо весь (Sol №2)
        items = added(body(f, old), body(f, new))
        if not items: continue
        ups = upper(top, f, rev); mem = cached(top) if keep else {}
        # вирок на той самий текст — один: модель не детермінована, і виправлений коміт не має отримати нову знахідку на старому рядку
        key = lambda it: hashlib.sha1((prompt(f, [it], ups) + '\0' + it[0] + '\0' + it[1]).encode()).hexdigest()[:16]
        ks = [key(it) for it in items]; todo = [it for it, k in zip(items, ks) if k not in mem]
        det = runs(items); di = {id(items[x['i']]) for x in det}   # лічбу рахує програма над усіма рядками: ні кеш, ні збій моделі її не ховають (№8)
        got, bad, cost = det + [x for it, k in zip(items, ks) for x in mem.get(k, []) if not (x['kind'] == 'лічба' and id(it) in di)], 0, 0
        if todo:
            ans, cost = ask(prompt(f, todo, ups))
            if ans is None: lines.append(f'ⓘ {f}: суддя щосесійних не відповів — нового не судив'); rc = rc or 3   # відомі знахідки лишаються (Sol №7)
            else:
                new_, bad = sift(ans, todo, ups); got += [x for x in new_ if not (x['kind'] == 'лічба' and id(todo[x['i']]) in di)]
                for i, it in enumerate(todo): mem[key(it)] = [x for x in new_ if x['i'] == i]
                if keep: remember(top, mem)
        for x in got:
            where = f' (дім: {x["home"]} — «{x["at"][:70]}»)' if x['home'] else ''
            lines.append(f'{f}: {x["kind"]} — «{x["quote"][:110]}»{where} · {x["why"][:160]}')
        if got: rc = 1
        lines.append(f'ⓘ {f}: рядків {len(items)} · знахідок {len(got)} · відкинуто без доказу {bad} · ≈${cost or 0:.3f}')
    return lines, rc

def staged(top):
    fs = [f for f in git(top, 'diff', '--cached', '--no-renames', '--name-only', '--diff-filter=AM', '-z', '--', '*.md').split('\0') if f]
    return [(f, git(top, 'show', 'HEAD:' + f), git(top, 'show', ':' + f)) for f in fs if re.search(r'CLAUDE(_template)?\.md$|PROFILE\.md$|^\.claude/rules/', f)]

EMPTY = '4b825dc642cb6eb9a060e54bf8d69288fbee4904'   # порожнє дерево git: батько кореневого коміту
def commit(top, sha):
    if not git(top, 'rev-parse', '--verify', '-q', sha + '^{commit}').strip(): sys.exit(f'✗ ревізії {sha} нема — судити нема чого')   # не «змін нема» (№19)
    par = sha + '^' if git(top, 'rev-parse', '--verify', '-q', sha + '^').strip() else EMPTY
    fs = [f for f in git(top, 'diff', '--no-renames', '--name-only', '--diff-filter=AM', '-z', par, sha, '--', '*.md').split('\0') if f]
    return [(f, git(top, 'show', f'{par}:{f}'), git(top, 'show', f'{sha}:{f}')) for f in fs if re.search(r'CLAUDE(_template)?\.md$|PROFILE\.md$|^\.claude/rules/', f)]

def selftest():
    import tempfile
    n = ok = 0
    def c(what, got):
        nonlocal n, ok; n += 1; ok += bool(got); print(('✓ ' if got else '✗ ') + what)
    d = tempfile.mkdtemp(); k = os.path.join(d, 'k'); r = os.path.join(d, 'r'); e0 = dict(os.environ)
    for x in (k + '/tools/claude-code', r): os.makedirs(x)
    w = lambda p, t: open(p, 'w', encoding='utf-8').write(t)
    w(k + '/tools/claude-code/PROFILE.md', 'шапка файла, у контекст не йде\n```text\nКод старший за документи; розбіжність — називаю.\n```\n'); w(k + '/CLAUDE.md', 'ядро: ніколи не роби force у main\n')
    git(d, 'init', '-q', r); git(r, 'config', 'user.email', 't@t'); git(r, 'config', 'user.name', 't')
    w(r + '/CLAUDE.md', 'перший рядок правила\n'); git(r, 'add', '-A'); git(r, 'commit', '-qnm', 'a')
    def model(ans):   # підставна модель: пише запит у файл і лічить виклики
        w(d + '/a.json', json.dumps({'result': json.dumps(ans, ensure_ascii=False) if ans is not None else 'не JSON', 'total_cost_usd': .001}))
        w(d + '/m.py', f"import sys\nopen({d + '/q.txt'!r},'w').write(sys.stdin.read()); open({d + '/n'!r},'a').write('x'); print(open({d + '/a.json'!r}).read())")
        if os.path.exists(d + '/n'): os.remove(d + '/n')
        os.environ['LENS_DD_CMD'] = f'{sys.executable} {d}/m.py'
    calls = lambda: len(open(d + '/n').read()) if os.path.exists(d + '/n') else 0
    os.environ['LENS_KERNEL'] = k; dh_k = dh._kernel; dh._kernel = lambda root: os.path.realpath(k)
    try:
        L = 'Код старший за документи, тож кожну розбіжність треба назвати Konst'
        w(r + '/CLAUDE.md', 'перший рядок правила\n' + L + '\n'); git(r, 'add', '-A')
        A = dict(n=1, kind='копія', quote='Код старший за документи', home='Код старший за документи; розбіжність — називаю', why='x')
        model([A]); o, rc = judge(r, staged(r)); q = open(d + '/q.txt').read()
        c('переказ профілю → знахідка з домом', rc == 1 and 'копія' in o[0] and 'дім: профіль' in o[0])
        c('у запиті — профіль (лише блок text), ядро й доданий рядок, без старого', 'розбіжність — називаю' in q and 'force у main' in q and L in q and 'шапка файла' not in q and 'перший рядок' not in q)
        model([dict(A, home='такого рядка в профілі немає зовсім')]); c('дім вигадано → відкинуто', judge(r, staged(r))[1] == 0)
        model([dict(A, quote='цитати нема в доданому')]); c('цитата не з доданого → відкинуто', judge(r, staged(r))[1] == 0)
        model([dict(A, kind='стиль')]); c('чужа ознака → відкинуто', judge(r, staged(r))[1] == 0)
        model([dict(A, kind='історія')]); c('історія — дому не треба', judge(r, staged(r))[1] == 1)
        model(None); o, rc = judge(r, staged(r)); c('модель відповіла не JSON → 3 і ⓘ, не ✗', rc == 3 and o[0].startswith('ⓘ'))
        model([A]); judge(r, staged(r), True); o, rc = judge(r, staged(r), True); c('той самий текст удруге → той самий вирок без виклику', rc == 1 and calls() == 1)
        w(r + '/CLAUDE.md', 'перший рядок правила\n' + L + '\nНове правило саме для цього репо, довге\n'); git(r, 'add', '-A'); model([])
        o, rc = judge(r, staged(r), True); c('дописано рядок → судимо лише його, старий вирок лишається', rc == 1 and calls() == 1 and L not in open(d + '/q.txt').read())
        git(r, 'commit', '-qnm', 'b'); w(r + '/CLAUDE.md', 'перший рядок правила\n'); git(r, 'add', '-A'); model([A])
        c('рядок прибрано → модель не кличемо', judge(r, staged(r))[1] == 0 and calls() == 0)
        git(r, 'reset', '-q', '--hard'); w(r + '/README.md', L); git(r, 'add', '-A'); c('не щосесійний файл → тиша', judge(r, staged(r)) == ([], 0))
        c('rules/ з paths: — не щосесійне, без paths: — щосесійне', not always('.claude/rules/a.md', '---\npaths: x\n---\n') and always('.claude/rules/a.md', 'x'))
        c('правлений рядок → лише нові слова', added(['а б в г ґ д е є ж з старе і ї й к'], ['а б в г ґ д е є ж з зовсім нові довгі слова в рядку і ї й к'])[0][1].startswith('є ж з зовсім'))
        c('блочний коментар і шапка профілю не вантажаться', body('CLAUDE.md', '<!-- нотатка\nдвори -->\nправило') == ['правило'])
        # друга думка Sol 23.12.2026 (reviews/xreview/2026-12-23_новий-суддя-коміту-…): по випадку на зауваження
        def put(t, f='CLAUDE.md'):
            os.makedirs(os.path.dirname(os.path.join(r, f)) or r, exist_ok=True); w(os.path.join(r, f), t); git(r, 'add', '-A')
        H = lambda q, **k_: dict(dict(n=1, kind='історія', quote=q, why='x'), **k_)
        git(r, 'reset', '-q', '--hard'); base = 'перший рядок правила\n'; put(base); git(r, 'commit', '-qnm', 'c')
        put(base + 'Тести: 45/45.\n'); model([H('45/45', kind='лічба')]); c('№1: коротка лічба «Тести: 45/45» → судимо', judge(r, staged(r))[1] == 1)
        model([]); c('«45/45» ловить програма, хоч модель мовчить', judge(r, staged(r))[1] == 1)
        T = 'Раніше ми робили інакше, а тепер так'
        put(base); put('---\npaths: src/**\n---\n' + T + '\n', '.claude/rules/b.md'); git(r, 'commit', '-qnm', 'd'); put(T + '\n', '.claude/rules/b.md'); model([H('Раніше ми робили інакше')])
        c('№2: з правила зняли paths: → судимо весь файл', judge(r, staged(r))[1] == 1)
        git(r, 'commit', '-qnm', 'e'); put((T + ' і ще довго\n') * 6, 'notes.md'); git(r, 'commit', '-qnm', 'f'); git(r, 'mv', 'notes.md', '.claude/rules/n.md')
        c('№3: перейменований у rules/ файл → судимо', judge(r, staged(r))[1] == 1); git(r, 'reset', '-q', '--hard')
        O = 'правило гілки описує актуальний стан тестів'; put(O + '\n'); git(r, 'commit', '-qnm', 'g'); put(O + ' а далі зовсім нове довге речення про збірку\n')
        model([H('актуальний стан тестів')]); c('№4: цитата зі старого контексту → відкинуто', judge(r, staged(r))[1] == 0)
        c('№5: n=0 і збіг усередині слова → відкинуто', sift([H('нове довге', n=0)], [('нове довге', 'нове довге', '')], [])[0] == [] and sift([H('plan flow')], [('x', 'replan flow', '')], [])[0] == [])
        put(O + '\n' + T + ' зовсім\n'); model([H('Раніше ми робили інакше')]); judge(r, staged(r), True); put(O + '\n' + T + ' зовсім\nЩе одне цілком нове правило, якого суддя не бачив\n'); model(None)
        o, rc = judge(r, staged(r), True); c('№7: модель упала на новому рядку → відома знахідка лишається', rc == 1 and any('історія' in x for x in o))
        c('№16: на збої модель справді кликали', calls() == 1)
        # аудит 24.12 (reviews/xreview/2026-12-24_пакет-24-12-код-plan-web-…)
        put(O + '\nCC-16: клас виявився зайнятим\n'); model([H('клас виявився зайнятим')]); c('24.12 №6: коротка історія йде судді', judge(r, staged(r))[1] == 1)
        c('№7: дата 5/5/2027 і поріг 3/3 — не лічба, 45/45 — лічба', [len(runs([(x, x, '')])) for x in ('Дедлайн 5/5/2027.', 'Поріг 3/3.', 'Тести: 45/45.')] == [0, 0, 1])
        put(O + '\nТести: 45/45.\n'); model(None); o, rc = judge(r, staged(r)); c('№8: модель упала — програмна лічба лишається', rc == 1 and any('45/45' in x for x in o))
        z = 'слово ' * 300; put(O + '\n' + z + 'Тести: 45/45.\n'); model([]); a1 = judge(r, staged(r), True)[1]; put(O + '\n' + z + '\n'); c('№9: відмінність після 1500 знаків — не той самий вирок', a1 == 1 and judge(r, staged(r), True)[1] == 0)
        c('№10: склейка двох вставок — не цитата', sift([H('один два три чотири')], [('x', 'нуль один два … три чотири', '')], [])[0] == [])
        c('№11: paths: у тілі — щосесійне, у шапці з CRLF — ні', always('.claude/rules/a.md', '---\ndescription: R\n---\npaths: назва\n') and not always('.claude/rules/a.md', '---\r\npaths: src/**\r\n---\r\nx'))
        c('№13: n = нескінченність → відкинуто, без винятку', sift([H('нове довге', n=float('inf'))], [('нове довге', 'нове довге', '')], []) == ([], 1))
        c('№17: профіль без маркера блока → судимо весь', body('tools/claude-code/PROFILE.md', 'рядок') == ['рядок'])
        root = git(r, 'rev-list', '--max-parents=0', 'HEAD').split()[0]; c('№19: кореневий коміт → файл як доданий', [x[0] for x in commit(r, root)] == ['CLAUDE.md'])
        try: commit(r, 'nema-takoi'); c('№19: ревізії нема → помилка', False)
        except SystemExit as e: c('№19: ревізії нема → помилка', bool(e.code))
        w(d + '/a.json', json.dumps(dict(result='Request interrupted: []', is_error=True))); c('№8: is_error → 3, у кеш не йде', judge(r, staged(r))[1] == 3)
        c('№9: поле не того типу → відкинуто, без винятку', sift([H('нове довге', kind='копія', home=['a']), H(['x']), 7], [('нове довге', 'нове довге', '')], [('п', 'x')]) == ([], 3))
        w(k + '/CLAUDE.md', 'ядро: у робочій копії\n'); git(d, 'init', '-q', k); git(k, 'add', '-A'); w(k + '/tools/claude-code/PROFILE.md', '```text\nінше\n```\n')
        c('№6: загальніший файл свого репо — з індексу', 'Код старший' in upper(k, 'CLAUDE.md')[0][1])
    finally:
        dh._kernel = dh_k; os.environ.clear(); os.environ.update(e0)
        import shutil; shutil.rmtree(d, ignore_errors=True)
    print(f'always_judge selftest: {ok}/{n}'); return 0 if ok == n else 1

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['selftest']: sys.exit(selftest())
    keep = a[:1] == ['staged']; rev = ''
    if a[:1] == ['staged']: top = a[1] if len(a) > 1 else '.'; ps = staged(top)
    elif a[:1] == ['commit'] and len(a) > 1: top = a[2] if len(a) > 2 else '.'; ps = commit(top, a[1]); rev = a[1]
    elif a[:1] == ['full']:
        top = a[1] if len(a) > 1 else '.'; ps = [(f, '', open(os.path.join(top, f), encoding='utf-8').read()) for f in git(top, 'ls-files', '--', 'CLAUDE.md', '.claude/rules/*.md').split('\n') if f]
    elif a[:1] == ['text'] and len(a) > 1: top = a[2] if len(a) > 2 else '.'; ps = [('CLAUDE.md', '', open(a[1], encoding='utf-8').read())]
    else: print(__doc__); sys.exit(2)
    out, rc = judge(os.path.abspath(top), ps, keep, rev); print('\n'.join(out) or 'ⓘ щосесійних файлів не змінено'); sys.exit(rc)
