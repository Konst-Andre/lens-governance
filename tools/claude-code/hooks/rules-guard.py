#!/usr/bin/env python3
# живе доки: репо тримають правила частини коду в .claude/rules/*.md з `paths:`. Дім — lens-governance:tools/claude-code/hooks/.
"""Сторож правил з `paths:` — правило приходить до агента машиною, а не пам'яттю.

Чому (Konst AE S142: «розраховувати лише на те, що агент виконає правило, — 50 на 50»): Claude Code вантажить правило з `paths:` лише на
Read · Write · Edit і `cat` / `head` одного файла, НЕ на Grep (code.claude.com/docs/en/memory, 12.11.2026). Агент, що планує екран грепом або
правит файл через Bash (sed, python), правила не отримує. Вказівник у CLAUDE.md — пам'ять; цей гачок — машина.

Як: PreToolUse (диспетчер lens-hooks.sh, `pre`). Ціль виклику — file_path (Edit · Write), path / pattern (Grep · Glob) або шляхи в команді Bash.
Ціль під `paths:` правила, а правило в цій сесії ще не приходило → additionalContext з текстом правила (раз на сесію; ≤ 9 000 знаків — стеля
гачка 10 000). Read файла під `paths:` або самого правила, і Bash, що є лише `cat` / `head` одного файла, — Claude Code вантажить правило сам → лише позначка, без дубля.
Позначки — /tmp/lens-rules-<сесія>-<хеш правила>; стиснення стирає їх (диспетчер, SessionStart source=compact) — переказ правила не несе.
Блокувати не блокує (правило — контекст, не заборона). Подія InstructionsLoaded точніша, але setup script її не реєструє — не беремо.
  python3 rules-guard.py pre < подія.json   |   python3 rules-guard.py selftest
"""
import hashlib, json, os, re, sys, tempfile

MARK = os.environ.get('LENS_MARK_DIR', '/tmp')
CAP = 9000


def glob_re(g):
    out, i = '', 0
    while i < len(g):
        if g.startswith('**/', i): out += '(?:.*/)?'; i += 3
        elif g.startswith('**', i): out += '.*'; i += 2
        elif g[i] == '*': out += '[^/]*'; i += 1
        elif g[i] == '?': out += '[^/]'; i += 1
        else: out += re.escape(g[i]); i += 1
    return re.compile(out + '$')


def rules(root):
    d = os.path.join(root, '.claude', 'rules'); out = []
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        p = os.path.join(d, f)
        if not f.endswith('.md'): continue
        t = open(p, encoding='utf-8').read()
        m = re.match(r'---\n(.*?)\n---\n', t, re.S)
        if not m or 'paths:' not in m[1]: continue
        gl = re.findall(r'^\s*-\s*["\']?([^"\'\n]+)["\']?\s*$', m[1], re.M)
        out.append((p, [glob_re(g.strip()) for g in gl], t[m.end():]))
    return out


def root_of(path):
    p = os.path.abspath(path)
    while p != '/':
        if os.path.isdir(os.path.join(p, '.claude', 'rules')): return p
        p = os.path.dirname(p)
    return None


PATH = r'(?<![\w$])((?:\.{1,2}/|/)?[\w.-]+(?:/[\w.*-]+)+/?)'
QPATH = r'[\'"]((?:\.{1,2}/|/)?[\w.-]+(?:/[\w.*-]+)+/?)[\'"]'
HEREDOC = r'<<-?\s*[\'"]?(\w+)[\'"]?[^\n]*\n(.*?)(?:\n\1\b|$)'
MSG = r'(?:^|\s)-m\s+("(?:[^"\\]|\\.)*"|\'[^\']*\')'
def mention(cmd):
    # Bash: прибрати шляхи, що лише ЗГАДАНІ в тексті (AE S143, хибне: heredoc, що правив самері, назвав `site/tools/ae_rules.js` → ~10 тис. знаків
    # правил без роботи з файлом). Тіло heredoc — лише шляхи цілим рядком у лапках ('x/y' · "x/y" — як open(...) / Path(...)); повідомлення -m "…" — геть.
    cmd = re.sub(HEREDOC, lambda m: '\n' + ' '.join(re.findall(QPATH, m.group(2))), cmd, flags=re.S)
    return re.sub(MSG, ' ', cmd)

def targets(d):
    ti = d.get('tool_input') or {}; cwd = d.get('cwd') or os.getcwd(); tool = d.get('tool_name', '')
    if tool in ('Edit', 'Write', 'Read', 'NotebookEdit'): c = [ti.get('file_path') or ti.get('notebook_path') or '']
    elif tool in ('Grep', 'Glob'): c = [ti.get('path') or '', ti.get('glob') or '', ti.get('pattern', '') if tool == 'Glob' else '']
    elif tool == 'Bash':
        cmd = str(ti.get('command', ''))
        if os.environ.get('RG_INJECT') == '1':   # зуб REV-7 Г9: стара поведінка — останній «cd» на всю команду, шлях без перевірки
            cd = re.findall(r'(?:^|&&|;)\s*cd\s+([^\s;&|]+)', cmd); cwd = os.path.join(cwd, cd[-1]) if cd else cwd
            return [os.path.normpath(os.path.join(cwd, x)) for x in re.findall(PATH, mention(cmd)) if x], tool
        return bash_targets(mention(cmd), cwd), tool
    else: c = []
    return [os.path.normpath(os.path.join(cwd, x)) for x in c if x], tool


def bash_targets(cmd, cwd):
    """REV-7 Г9 (AE S153 18.11, хибне): правило AE `paths: tools/**` спрацювало на файл ЯДРА — шлях `tools/…` рахувався від теки AE.
    Сегменти — по черзі, кожен зі своєю текою: `cd X` (і в дужках `(cd X && …)` — до закривної), `git -C X` — шляхи свого сегмента від X.
    Шлях рахується, лише коли файл чи тека справді є від цієї теки (або це ціль `>` — новий файл, чи ґлоб): згадка чужого відносного шляху — не робота з файлом."""
    out, cur, stack = [], cwd, []
    for seg in re.split(r'&&|\|\||;|\||\n', cmd):
        s = seg.strip()
        while s.startswith('('): stack.append(cur); s = s[1:].strip()
        close = len(s) - len(s.rstrip(')').rstrip()) if s.endswith(')') else 0
        m = re.match(r'cd\s+([^\s;&|()]+)', s)
        if m: cur = os.path.normpath(os.path.join(cur, os.path.expanduser(m.group(1))))
        else:
            base, g = cur, re.search(r'\bgit\s+-C\s+(\S+)', s)
            if g: base = os.path.normpath(os.path.join(cur, g.group(1))); s = s.replace(g.group(0), 'git')
            new = set(re.findall(r'>\s*' + PATH[PATH.index(')') + 1:], s))
            for x in re.findall(PATH, s):
                p = os.path.normpath(os.path.join(base, x))
                if x in new or '*' in x or os.path.exists(p): out.append(p)
        for _ in range(s.count(')') if close else 0):
            if stack: cur = stack.pop()
    return out


# Bash, що є лише `cat` / `head` ОДНОГО файла (можна з `cd X &&`): Claude Code вантажить правило сам («a Bash command that counts as a read,
# such as cat or head on a single file» — code.claude.com/docs/en/memory, 12.11.2026) → лише позначка, без дубля (S142, замість InstructionsLoaded)
NATIVE = re.compile(r'\s*(?:cd\s+[^\s;&|]+\s*&&\s*)?(?:cat|head)(?:\s+-n\s*\d+|\s+-\d+)?\s+[^\s;&|<>*]+\s*')

BIG = 30 * 1024   # Read цілком > 30 КБ (≈ 9 тис. токенів: замір 24.11 — 3,4 байта на токен українського тексту) → нагадування «тип задачі» (Konst 24.11:
                  # 100 КБ — межа можливості Read (25 тис. токенів ≈ 84 КБ), не вигоди; було 100 КБ — EquipLens S40)
def mark(sid, rule): return os.path.join(MARK, f'lens-rules-{sid}-{hashlib.md5(rule.encode()).hexdigest()[:10]}')


def pre(d):
    ts, tool = targets(d); sid = re.sub(r'[^\w-]', '', str(d.get('session_id', 'nosession'))); due = {}
    for t in ts:
        r = root_of(t if os.path.isdir(t) else os.path.dirname(t) or '.')
        if not r: continue
        rel = os.path.relpath(t, r)
        for p, gl, body in rules(r):
            m = mark(sid, p)
            hit = os.path.abspath(t) == os.path.abspath(p) or any(g.match(rel) or g.match(rel.rstrip('/') + '/x') for g in gl)
            if not hit or os.path.exists(m) or p in due: continue
            if tool == 'Read' or NATIVE.fullmatch(str((d.get('tool_input') or {}).get('command', '')) if tool == 'Bash' else '-'): open(m, 'w').close(); continue   # Claude Code вантажить правило сам (path_glob_match); Read самого правила — теж
            due[p] = (os.path.relpath(p, r), rel, body.strip(), m)
    # кілька правил на тих самих шляхах (AE: site/ — editor-worker · gates · ui, разом > стелі): цілим — від найменшого, доки влазить;
    # решта — вказівник «прочитай Read», без позначки: повторюється, доки агент не прочитає (S142, наживо — ui.md обрізався б)
    full, ptr, room = [], [], CAP
    # EquipLens S40 (Konst 21.11.2026: «великі об'ємні документи… віддавати субагенту Haiku… а ти перевір його роботу, як батько дитину»):
    # Read великого файла цілком (> BIG, без limit) → правило «читач haiku» в контекст, раз на файл за сесію
    ti = d.get('tool_input') or {}; fp = ti.get('file_path') or ''
    # зображення й PDF — не текст: Read кладе в контекст картинку, а не байти файла (EquipLens S40 21.11 і 22.11: два хибні спрацювання на PNG)
    MEDIA = ('.png', '.jpg', '.jpeg', '.webp', '.gif', '.avif', '.heic', '.pdf')
    if tool == 'Read' and not ti.get('limit') and not fp.lower().endswith(MEDIA) and os.path.isfile(fp) and os.path.getsize(fp) > BIG:
        bm = os.path.join(MARK, f"lens-bigread-{sid}-{hashlib.md5(os.path.abspath(fp).encode()).hexdigest()[:10]}")
        if not os.path.exists(bm):
            open(bm, 'w').close()
            full.append(f"Файл {os.path.getsize(fp) // 1024} КБ (≈ {os.path.getsize(fp) * 10 // 34 // 1000} тис. токенів) читається цілком — ляже в контекст до стиснення. Яка задача? "
                        "(1) огляд цілого — знайти все про X, інвентар, кандидати, перенести дослівно → Haiku-карта (субагент чи `claude -p --model haiku`; назви в чаті до запуску): "
                        "`рядок + дослівна цитата`, ти звіряєш грепом і читаєш лише свої місця; дослівний перенос — `extract_check.py`; "
                        "(2) правка відомого місця → grep + Read offset/limit, без Haiku (податок старту ≈ 35 тис. більший за розділ); "
                        "(3) рішення залежить від точного тексту (правило, аудит, логіка документа) → читай сам, частинами: переказ іншої моделі тут не годиться. "
                        "Правило — `tools/claude-code/CLAUDE_CODE.md` «Велике джерело».")
    for name, rel, body, m in sorted(due.values(), key=lambda x: len(x[2])):
        if len(body) + 300 <= room: full.append(f'Правило `{name}` діє для `{rel}` (його `paths:`), а в цій сесії ще не приходило — Claude Code вантажить його лише на Read / Edit, не на Grep чи Bash (S142). Текст:\n\n{body}'); room -= len(body) + 300; open(m, 'w').close()
        else: ptr.append(f'`{name}` ({len(body)} знаків)')
    if ptr: full.append('Діють і ще не прочитані правила: ' + ' · '.join(ptr) + ' — прочитай їх Read до правки (нагадування повториться, доки не прочитаєш).')
    if full: print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'additionalContext': '\n\n---\n\n'.join(full)}}, ensure_ascii=False))

def selftest():
    global MARK
    d = tempfile.mkdtemp(prefix='rg-'); MARK = tempfile.mkdtemp(prefix='rgm-')
    os.makedirs(f'{d}/.claude/rules'); os.makedirs(f'{d}/site'); os.makedirs(f'{d}/tools')
    open(f'{d}/.claude/rules/ui.md', 'w').write('---\npaths:\n  - "site/**"\n  - "docs/shots/**"\n---\n# Екрани\nОдна мова родини.\n')
    open(f'{d}/.claude/rules/x.md', 'w').write('# без paths — завжди в контексті\n')
    open(f'{d}/site/index.html', 'w').write('x')
    import io, contextlib
    def run(tool, ti, sid='s1'):
        b = io.StringIO()
        with contextlib.redirect_stdout(b): pre({'tool_name': tool, 'tool_input': ti, 'cwd': d, 'session_id': sid})
        return b.getvalue()
    cases = [('Edit site/index.html → текст правила', lambda: 'Одна мова родини' in run('Edit', {'file_path': f'{d}/site/index.html'})),
             ('вдруге в тій самій сесії → тиша', lambda: run('Edit', {'file_path': f'{d}/site/index.html'}) == ''),
             ('Bash «grep -n x site/index.html» (інша сесія) → текст', lambda: 'Одна мова' in run('Bash', {'command': 'grep -n x site/index.html'}, 's2')),
             ('Bash «cd site && sed -i … index.html» → текст (шлях від cd)', lambda: 'Одна мова' in run('Bash', {'command': f'cd {d}/site && sed -i s/a/b/ ./index.html'}, 's3')),
             ('Grep path=site → текст', lambda: 'Одна мова' in run('Grep', {'pattern': 'x', 'path': f'{d}/site'}, 's4')),
             ('Read site/… → тиша (Claude Code вантажить сам), потім Edit → тиша', lambda: run('Read', {'file_path': f'{d}/site/index.html'}, 's5') == '' and run('Edit', {'file_path': f'{d}/site/index.html'}, 's5') == ''),
             ('Bash поза paths (tools/x.py) → тиша', lambda: run('Bash', {'command': 'python3 tools/x.py'}, 's6') == ''),
             ('позначку стерто (стиснення) → знову текст', lambda: (os.remove(mark('s1', f'{d}/.claude/rules/ui.md')), 'Одна мова' in run('Edit', {'file_path': f'{d}/site/index.html'}))[1]),
             ('два правила, разом > стелі: менше — цілим, більше — вказівник; Read великого → далі тиша', lambda: (open(f'{d}/.claude/rules/big.md', 'w').write('---\npaths:\n  - "site/**"\n---\n' + 'ж' * 9500), (lambda o: 'Одна мова' in o and '`.claude/rules/big.md` (9500' in o)(run('Edit', {'file_path': f'{d}/site/index.html'}, 's8')) and 'big.md' in run('Edit', {'file_path': f'{d}/site/index.html'}, 's8') and (run('Read', {'file_path': f'{d}/.claude/rules/big.md'}, 's8') == '') and run('Edit', {'file_path': f'{d}/site/index.html'}, 's8') == '')[1]),
             ('Bash «cat site/index.html» (один файл) → тиша, потім Edit → тиша (Claude Code вантажить сам)', lambda: run('Bash', {'command': 'cat site/index.html'}, 's9') == '' and run('Edit', {'file_path': f'{d}/site/index.html'}, 's9') == ''),
             ('Bash «cat site/index.html | grep x» → текст (не чисте читання)', lambda: 'Одна мова' in run('Bash', {'command': 'cat site/index.html | grep x'}, 's10')),
             ('Bash heredoc, що лише згадує шлях у тексті → тиша (AE S143, хибне)', lambda: run('Bash', {'command': "python3 - <<'PY'\ns = 'правка: див. `site/index.html` і site/a.js'\nPY"}, 's11') == ''),
             ('Bash heredoc з open(шлях у лапках) → текст (правка файла через python)', lambda: 'Одна мова' in run('Bash', {'command': "python3 - <<'PY'\nopen('site/index.html','w').write('x')\nPY"}, 's12')),
             ('Bash git commit -m «… шлях …» → тиша (згадка в повідомленні)', lambda: run('Bash', {'command': 'git add docs/a.md && git commit -m "правка поруч із site/index.html"'}, 's13') == ''),
             ('зуби (EquipLens S40): Read великого файла цілком → правило «читач haiku», раз за сесію', lambda: (open(f'{d}/big.css', 'w').write('a{b:c}\n' * 20000), 'extract_check' in run('Read', {'file_path': f'{d}/big.css'}, 'sb1'))[1] and run('Read', {'file_path': f'{d}/big.css'}, 'sb1') == ''),
             ('Read великого зображення (PNG) цілком → тиша (не текст; EquipLens S40, хибне ×2)', lambda: (open(f'{d}/big.png', 'wb').write(b'\x89PNG' + b'0' * 400000), run('Read', {'file_path': f'{d}/big.png'}, 'sb3') == '')[1]),
             ('Read великого з limit (точково) → тиша', lambda: run('Read', {'file_path': f'{d}/big.css', 'limit': 50}, 'sb2') == ''),
             ('правило без paths — не чіпає', lambda: 'без paths' not in run('Edit', {'file_path': f'{d}/site/index.html'}, 's7')),
             ('REV-7 Г9: «(cd ../K && python3 tools/k.py)» з теки продукту — файл ядра → тиша (хибне AE S153)', lambda: g9('(cd ../K && python3 tools/k.py)', 'g1') == ''),
             ('REV-7 Г9: «git -C ../K add tools/k.py» → тиша', lambda: g9('git -C ../K add tools/k.py && git -C ../K commit -m x', 'g2') == ''),
             ('REV-7 Г9: «python3 tools/k.py», а в продукті такого файла нема → тиша', lambda: g9('python3 tools/k.py', 'g3') == ''),
             ('REV-7 Г9: справжній файл продукту «python3 tools/p.py» → текст', lambda: 'Правило тек' in g9('python3 tools/p.py', 'g4')),
             ('REV-7 Г9: новий файл продукту «cat > tools/new.py» → текст', lambda: 'Правило тек' in g9("cat > tools/new.py <<'EOF'\nx\nEOF", 'g5')),
             ('REV-7 Г9: після «(cd ../K && …)» тека повертається → «python3 tools/p.py» → текст', lambda: 'Правило тек' in g9('(cd ../K && ls tools/k.py); python3 tools/p.py', 'g6'))]
    g = tempfile.mkdtemp(prefix='rg9-'); os.makedirs(f'{g}/P/.claude/rules'); os.makedirs(f'{g}/P/tools'); os.makedirs(f'{g}/K/tools')
    open(f'{g}/P/.claude/rules/t.md', 'w').write('---\npaths:\n  - "tools/**"\n---\n# Правило тек продукту\n'); open(f'{g}/P/tools/p.py', 'w').write('x'); open(f'{g}/K/tools/k.py', 'w').write('x')
    def g9(cmd, sid):
        b = io.StringIO()
        with contextlib.redirect_stdout(b): pre({'tool_name': 'Bash', 'tool_input': {'command': cmd}, 'cwd': f'{g}/P', 'session_id': sid})
        return b.getvalue()
    bad = 0
    for n, f in cases:
        ok = f(); bad += not ok; print(('✓ ' if ok else '✗ ') + n)
    print(f'rules-guard selftest: {len(cases) - bad}/{len(cases)}'); return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'selftest': sys.exit(selftest())
    try: pre(json.load(sys.stdin))
    except Exception: __import__('traceback').print_exc();   # сторож не ламає виклик, але падіння — у журнал помилок
