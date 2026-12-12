#!/usr/bin/env python3
# живе доки: у продукті Lens `main` = деплой і push у `main` робить агент (EquipLens S47, 26.11.2026).
# Печатка гейта для push у `main`: `env_check` продукту в кінці пише печатку — дерево робочої теки (з неігнорованими новими
# файлами) і код виходу; git-гачок `pre-push` (ставить `install`, кличе `prepush`) пускає push у refs/heads/main лише коли
# дерево коміту ≡ дереву печатки і код 0. Ліки від пропуску «гейт ; коміт ; push» (EquipLens S46 e98ad4e, S47 5f1d02c):
# гачок Claude Code `commit-gate` ганяє лише `Lens_validate`, а ✗ були в інших приладах `env_check`.
# Чому git-гачок, а не розбір команди в PreToolUse: він бачить справжній ref і SHA (будь-який синтаксис push) і спрацьовує
# ПІСЛЯ попередніх ланок команди — `env_check && … && git push` проходить, `env_check ; … ; git push` — ні.
# Практика: перевірка, прив'язана до вмісту коміту (status checks GitHub — до SHA; тут — до дерева, бо коміт печатки ще нема);
# не беремо захист гілки на сервері — він вимагав би CI з повним env_check (Chromium, хвилини) і ручних налаштувань Konst.
# Обхід: `git push --no-verify`, конектор GitHub (MCP) — гачок їх не бачить (прийнятий ризик; правило — CLAUDE.md продукту «Гілка»).
# Запуск:  gate_stamp.py write <репо> <код>   (у кінці env_check; ENV_INJECT — не пише)
#          gate_stamp.py prepush <репо>        (stdin git pre-push: «<лок. ref> <лок. sha> <віддал. ref> <віддал. sha>»)
#          gate_stamp.py install <репо>        (.git/hooks/pre-push; кличе session-start продукту)
#          gate_stamp.py quick <репо> <читачі…> (на початку env_check: друкує базу швидкого режиму або exit 1 з причиною)
#          gate_stamp.py selftest              (тимчасове репо: зелена ✓ · змінене дерево ✗ · код 1 ✗ · нема печатки ✗ · інша гілка ✓ · швидкий режим ✓ / ✗)
# Швидкий режим (💡 «час гейтів» (а), «так» Konst S71 і 11.12.2026, EquipLens S74): повний env_check — ≈ 12 хв, з них більшість — браузерні
#   гейти, а правка самері чи черги їх не зачіпає. `quick` дозволяє env_check пропустити БРАУЗЕРНІ гейти (усі інші біжать), коли від дерева
#   останньої ПОВНОЇ зеленої печатки змінено лише `*.md` і назву жодного з них не згадано в коді гейтів-читачів (аргументи `quick` —
#   pathspec git; пошук за ім'ям файлу без теки, бо шлях часто складають з частин: build_smoke.js — path.join(…, 'EquipLens_head_valuesLOCK.md');
#   рядок без коментаря). Печатка швидкого прогону несе `base` — дерево повної; `prepush` звіряє ще раз: від `base` — лише `.md`.
#   Практика: path filter — GitHub Actions `paths-ignore: ['**.md']` (docs.github.com «Workflow syntax», 12.12.2026) пропускає збірку на
#   правці документів; беремо, але не наосліп: гейти документів і всі небраузерні — щоразу, .md, згаданий у коді читача, — повний прогін.
#   Межа: ім'я, складене зі змінних, пошук не бачить (прийнятий ризик; ENV_FULL=1 — повний прогін руками).
import json, os, re, subprocess, sys, tempfile, shutil, time

ME = os.path.abspath(__file__)
Z = '0' * 40

def git(repo, *a, env=None):
    return subprocess.run(['git', '-C', repo, *a], capture_output=True, text=True, env=env)

def stamp_path(repo):
    return os.path.join(repo, git(repo, 'rev-parse', '--git-dir').stdout.strip(), 'lens-gate-stamp.json')

def work_tree(repo):
    """Дерево робочої теки: копія індексу + add -A (неігноровані нові файли теж) → write-tree; справжній індекс не чіпаємо."""
    gd = os.path.join(repo, git(repo, 'rev-parse', '--git-dir').stdout.strip())
    fd, tmp = tempfile.mkstemp(); os.close(fd)
    try:
        if os.path.exists(os.path.join(gd, 'index')): shutil.copy(os.path.join(gd, 'index'), tmp)
        else: os.remove(tmp)
        env = dict(os.environ, GIT_INDEX_FILE=tmp)
        git(repo, 'add', '-A', env=env)
        return git(repo, 'write-tree', env=env).stdout.strip()
    finally:
        if os.path.exists(tmp): os.remove(tmp)

def write(repo, code, base=None, readers=None):
    s = {'tree': work_tree(repo), 'code': int(code), 'head': git(repo, 'rev-parse', 'HEAD').stdout.strip(), 'time': int(time.time())}
    kh = git(KERN, 'rev-parse', 'HEAD').stdout.strip()
    if kh: s['kernel'] = kh   # прилади ядра — поза деревом репо: змінилось ядро → швидкого режиму нема (Sol 12.12, п.4)
    if base: s['base'] = base
    if readers: s['readers'] = list(readers)
    with open(stamp_path(repo), 'w') as f: json.dump(s, f)
    return s

KERN = os.path.dirname(os.path.dirname(os.path.dirname(ME)))
HASH = ('.sh', '.py', '.toml', '.yml', '.yaml')   # коментар «#»; у .js «#» — не коментар (Sol 12.12, п.3: "a # b" у літералі обрізав код)

def code_part(t, ext='.js'):
    """Рядок без коментаря за синтаксисом файла — ім'я в коментарі файл не читає."""
    if ext in HASH: return re.split(r'(?:^|\s)#', t, maxsplit=1)[0]
    if re.match(r'\s*(/\*|\*)', t): return ''
    return re.split(r'(?:^|\s)(?://|/\*)', t, maxsplit=1)[0]

def uncommented(text, ext='.js'):
    """Текст без блокових коментарів /* … */ (лише ті, що відкриваються на початку чи після пробілу: 'tools/*.js' — не коментар;
    рядки лишаються на місцях) і без рядкових (`code_part`)."""
    if ext not in HASH: text = re.sub(r'(?:^|(?<=\s))/\*.*?\*/', lambda m: '\n' * m.group(0).count('\n'), text, flags=re.S)
    return '\n'.join(code_part(l, ext) for l in text.split('\n'))

def changed(repo, a, b):
    """Змінені шляхи (-z: без лапок core.quotePath, Sol п.8); збій diff (база зникла, Sol п.5) → None — тоді не пускаємо."""
    r = git(repo, 'diff', '--name-only', '--no-renames', '-z', a, b)
    return None if r.returncode else [n for n in r.stdout.split('\0') if n]

def readers_hit(repo, names, readers):
    """Перший .md із names, чиє ім'я є в коді читачів (без коментарів), — рядок причини; нема — None."""
    for n in names:
        b = os.path.basename(n)
        for f in git(repo, 'grep', '-l', '-F', '-e', b, '--', *readers).stdout.splitlines():
            for i, l in enumerate(uncommented(open(os.path.join(repo, f), errors='replace').read(), os.path.splitext(f)[1]).split('\n'), 1):
                if b in l: return f'{n} читає гейт ({f}:{i})'
    return None

def quick(repo, readers):
    """(база, рядок) — швидкий режим дозволено; (None, причина) — ні."""
    try: s = json.load(open(stamp_path(repo)))
    except Exception: return None, 'печатки нема'
    if s['code'] != 0: return None, f"остання печатка червона (exit {s['code']})"
    kh = git(KERN, 'rev-parse', 'HEAD').stdout.strip()
    if s.get('kernel') and kh and s['kernel'] != kh: return None, f"ядро змінилось після повної печатки ({s['kernel'][:7]} → {kh[:7]}) — прилади поза деревом"
    base = s.get('base') or s['tree']; names = changed(repo, base, work_tree(repo))
    if names is None: return None, f'дерево бази {base[:7]} недоступне (git diff не вдався)'
    other = [n for n in names if not n.endswith('.md')]
    if other: return None, 'від повної печатки змінено не лише .md: ' + ', '.join(other[:3])
    hit = readers_hit(repo, names, readers)
    if hit: return None, hit
    return base, f'швидкий режим: від повної зеленої печатки {base[:7]} змінено лише .md ({len(names)}) — браузерні гейти пропущено (повний — ENV_FULL=1)'

def prepush(repo, lines):
    try: s = json.load(open(stamp_path(repo)))
    except Exception: s = None
    for ln in lines:
        p = ln.split()
        if len(p) < 4 or p[2] != 'refs/heads/main' or p[1] == Z: continue
        tree = git(repo, 'rev-parse', p[1] + '^{tree}').stdout.strip()
        if not s:
            return 1, '✗ push у main зупинено: печатки env_check нема — прожени `bash tools/env_check.sh` і push тим самим ланцюжком через «&&»'
        if s['code'] != 0:
            return 1, f"✗ push у main зупинено: останній env_check — exit {s['code']} (червоний): виправ ✗, тоді env_check && push"
        if s['tree'] != tree:
            return 1, f"✗ push у main зупинено: коміт {p[1][:7]} — не те дерево, що судив env_check (печатка {s['tree'][:7]}, коміт {tree[:7]}): правка після гейта — прожени env_check знову"
        if s.get('base'):
            ch = changed(repo, s['base'], tree)
            if ch is None: return 1, f"✗ push у main зупинено: дерево бази швидкого режиму {s['base'][:7]} недоступне — ENV_FULL=1 bash tools/env_check.sh"
            hit = readers_hit(repo, [n for n in ch if n.endswith('.md')], s.get('readers') or ['*.js'])   # правка під час прогону (Sol п.6)
            if hit: return 1, f'✗ push у main зупинено: {hit} — потрібен повний прогін: ENV_FULL=1 bash tools/env_check.sh'
            other = [n for n in ch if not n.endswith('.md')]
            if other: return 1, '✗ push у main зупинено: печатка швидкого режиму, а від повної змінено не лише .md (' + ', '.join(other[:3]) + ') — ENV_FULL=1 bash tools/env_check.sh'
    return 0, ''

HOOK = '#!/bin/sh\n# поставив lens-governance:tools/claude-code/gate_stamp.py install — push у main лише з зеленою печаткою env_check\nexec python3 "{me}" prepush "$(git rev-parse --show-toplevel)"\n'

def install(repo):
    hp = os.path.join(repo, git(repo, 'rev-parse', '--git-path', 'hooks').stdout.strip())
    os.makedirs(hp, exist_ok=True); f = os.path.join(hp, 'pre-push')
    if os.path.exists(f) and 'gate_stamp.py' not in open(f).read():
        return f'⚠ {f} уже є і не наш — не перезаписую'
    open(f, 'w').write(HOOK.format(me=ME)); os.chmod(f, 0o755)
    return f'✓ pre-push: {f}'

def selftest():
    ok = n = 0
    d = tempfile.mkdtemp(); r = os.path.join(d, 'r')
    try:
        os.makedirs(r); git(r, 'init', '-q', '-b', 'main')
        for k, v in (('user.email', 't@t'), ('user.name', 't')): git(r, 'config', k, v)
        open(os.path.join(r, 'a.txt'), 'w').write('1'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'a')
        def case(name, cond):
            nonlocal ok, n; n += 1; ok += bool(cond); print(('✓ ' if cond else '✗ ') + name)
        def push(ref='refs/heads/main'):
            h = git(r, 'rev-parse', 'HEAD').stdout.strip(); return prepush(r, [f'HEAD {h} {ref} {Z}'])[0]
        case('нема печатки → push у main ✗', push() == 1)
        open(os.path.join(r, 'b.txt'), 'w').write('new'); write(r, 0)
        git(r, 'add', '-A'); git(r, 'commit', '-qm', 'b')
        case('печатка зелена до коміту, коміт того самого дерева (з новим файлом) → ✓', push() == 0)
        open(os.path.join(r, 'a.txt'), 'w').write('2'); git(r, 'commit', '-qam', 'c')
        case('правка після печатки → ✗ (зуб: дерево)', push() == 1)
        write(r, 1)
        case('печатка червона (exit 1) → ✗ (зуб: код)', push() == 1)
        case('push в іншу гілку → не стереже', push('refs/heads/claude/x') == 0)
        h = git(r, 'rev-parse', 'HEAD').stdout.strip()
        case('видалення ref (нульовий SHA) → не стереже', prepush(r, [f'(delete) {Z} refs/heads/main {h}'])[0] == 0)
        case('install → .git/hooks/pre-push з викликом prepush', install(r).startswith('✓') and 'prepush' in open(os.path.join(r, '.git/hooks/pre-push')).read())
        open(os.path.join(r, 'a.txt'), 'w').write('4'); git(r, 'commit', '-qam', 'e'); write(r, 0)
        open(os.path.join(r, 'g.js'), 'w').write("/* шапка: x.md\n   y.md у блоці */ glob('t/*.js'); read(join('d', 'v.md'))  // x.md лише в коментарі\n"); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'g'); write(r, 0)
        open(os.path.join(r, 'n.md'), 'w').write('нотатка'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'md')
        b, why = quick(r, ['*.js']); case('лише .md після повної зеленої → швидкий режим дозволено', b is not None)
        write(r, 0, b); case('печатка швидкого режиму того дерева → push ✓', push() == 0)
        open(os.path.join(r, 'x.md'), 'w').write('x'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'x')
        case('ще .md, ім\'я лише в коментарі гейта → швидкий ✓ (база — та сама повна)', quick(r, ['*.js'])[0] == b)
        os.makedirs(os.path.join(r, 'd')); open(os.path.join(r, 'd', 'v.md'), 'w').write('числа'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'v')
        case('.md, який читає гейт (ім\'я в коді, шлях з частин) → швидкий ✗ (зуб: читач)', quick(r, ['*.js'])[0] is None)
        git(r, 'reset', '-q', '--hard', 'HEAD~1'); open(os.path.join(r, 'a.txt'), 'w').write('5'); git(r, 'commit', '-qam', 'k')
        case('від повної змінено код → швидкий ✗ (зуб: не лише .md)', quick(r, ['*.js'])[0] is None)
        write(r, 0, b); case('печатка зі старою базою, а від бази змінено код → push ✗ (зуб: prepush звіряє базу)', push() == 1)
        write(r, 1); case('печатка червона → швидкий ✗', quick(r, ['*.js'])[0] is None)
        case('рядок JS з "a # b" і читанням далі → читач видно (зуб Sol п.3)', 'v.md' in uncommented("t = 'a # b'; read('v.md')", '.js'))
        case('база зникла (diff не вдався) → None, не порожній список (зуб Sol п.5)', changed(r, '1' * 40, 'HEAD') is None)
        open(os.path.join(r, 'нотатка.md'), 'w').write('к'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'k')
        case('кириличне ім\'я .md → без лапок (зуб Sol п.8)', 'нотатка.md' in (changed(r, 'HEAD~1', 'HEAD') or []))
        write(r, 0, b, ['*.js']); os.makedirs(os.path.join(r, 'd'), exist_ok=True); open(os.path.join(r, 'd', 'v.md'), 'w').write('нове'); git(r, 'add', '-A'); git(r, 'commit', '-qm', 'race'); write(r, 0, b, ['*.js'])
        case('правка .md-читача під час прогону → push ✗ (зуб Sol п.6)', push() == 1)
        write(r, 0); bare = os.path.join(d, 'o.git'); subprocess.run(['git', 'init', '-q', '--bare', bare]); git(r, 'remote', 'add', 'o', bare)
        case('справжній git push: зелена печатка того дерева → проходить', git(r, 'push', '-q', 'o', 'HEAD:main').returncode == 0)
        open(os.path.join(r, 'a.txt'), 'w').write('3'); git(r, 'commit', '-qam', 'd')
        case('справжній git push: коміт після печатки → git відмовляє (зуб наскрізний)', git(r, 'push', '-q', 'o', 'HEAD:main').returncode != 0)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print(f'gate_stamp selftest: {ok}/{n}'); return 0 if ok == n else 1

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['write'] and len(a) >= 3:
        s = write(a[1], a[2], a[3] if len(a) > 3 else None, a[4:] or None); print(f"печатка env_check: дерево {s['tree'][:7]} · exit {s['code']}" + (f" · швидкий режим (база {s['base'][:7]})" if s.get('base') else '')); sys.exit(0)
    if a[:1] == ['prepush'] and len(a) == 2:
        c, msg = prepush(a[1], sys.stdin.read().splitlines())
        if msg: print(msg, file=sys.stderr)
        sys.exit(c)
    if a[:1] == ['quick'] and len(a) >= 2:
        b, why = quick(a[1], a[2:] or ['*.js']); print(b if b else why); print(why, file=sys.stderr) if b else None; sys.exit(0 if b else 1)
    if a[:1] == ['install'] and len(a) == 2: print(install(a[1])); sys.exit(0)
    if a[:1] == ['selftest']: sys.exit(selftest())
    print('gate_stamp.py write <репо> <код> | prepush <репо> | install <репо> | selftest'); sys.exit(2)
