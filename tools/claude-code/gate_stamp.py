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
#          gate_stamp.py install <репо>        (.git/hooks/pre-push і prepare-commit-msg; кличе session-start продукту)
#          gate_stamp.py trailer <репо> <файл> (prepare-commit-msg: зелена печатка дерева коміту → трейлер Lens-Gate; S82)
#          gate_stamp.py quick <репо> <читачі…> (на початку env_check: друкує базу швидкого режиму або exit 1 з причиною)
#          gate_stamp.py begin <репо>          (ДО прогону env_check: відбиток «дерево продукту:дерево ядра»; write бере його зі змінної GS_BEGIN)
#          gate_stamp.py job <репо> [с]        (черга env_check: печатка · готове · іде · запуск фоном; ENVBG-1 крок 2)
#          gate_stamp.py selftest              (тимчасове репо: зелена ✓ · змінене дерево ✗ · код 1 ✗ · нема печатки ✗ · інша гілка ✓ · швидкий режим ✓ / ✗)
# Швидкий режим (💡 «час гейтів» (а), «так» Konst S71 і 11.12.2026, EquipLens S74): повний env_check — ≈ 12 хв, з них більшість — браузерні
#   гейти, а правка самері чи черги їх не зачіпає. `quick` дозволяє env_check пропустити БРАУЗЕРНІ гейти (усі інші біжать), коли від дерева
#   останньої ПОВНОЇ зеленої печатки змінено лише `*.md` і назву жодного з них не згадано в коді гейтів-читачів (аргументи `quick` —
#   pathspec git; пошук за ім'ям файлу без теки, бо шлях часто складають з частин: build_smoke.js — path.join(…, 'EquipLens_head_valuesLOCK.md');
#   рядок без коментаря). Печатка швидкого прогону несе `base` — дерево повної; `prepush` звіряє ще раз: від `base` — лише `.md`.
#   Практика: path filter — GitHub Actions `paths-ignore: ['**.md']` (docs.github.com «Workflow syntax», 12.12.2026) пропускає збірку на
#   правці документів; беремо, але не наосліп: гейти документів і всі небраузерні — щоразу, .md, згаданий у коді читача, — повний прогін.
#   Межа: ім'я, складене зі змінних, пошук не бачить (прийнятий ризик; ENV_FULL=1 — повний прогін руками).
# ENVBG-1 крок 1 (Sol-Е №1 · №2, EquipLens S84 16.12.2026): печатка — на дерево, зафіксоване ДО прогону (`begin`), а не на те, що лежить після:
#   печатка несе дерево `begin`; за прогін змінено те, що гейти могли прочитати (код; .md, чиє ім'я в коді читачів) у продукті чи ядрі →
#   печатки нема (раніше write хешував дерево в кінці й підписував неперевірене); лише непрочитані .md — печатка на дерево `begin` (агент
#   пише самері, поки біжить прогін, — печатка не гине). Практика: Bazel не кладе в кеш дію, чий вхід змінився під час неї («impossible …
#   to tell which version of the file was actually read», bazel 8896d2e · issue #3360, 16.12.2026); не беремо зупинку на будь-яку правку —
#   Bazel відкинув її, бо люди редагують під час збірки. Запис атомарний
#   (тимчасовий файл у тій самій теці + os.replace — «atomic operation (this is a POSIX requirement)», docs.python.org os.replace, 16.12.2026).
#   Придатність печатки щодо ядра — одна `kernel_fit` для quick · prepush · env_stamp (handoff_check): діф від дерева ядра печатки до РОБОЧОГО
#   дерева ядра (незакомічене теж) — замість kernel_moved на HEAD + окремого kernel_dirty; prepush ядро раніше не звіряв зовсім.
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
        if os.path.exists(os.path.join(gd, 'index')):
            shutil.copy2(os.path.join(gd, 'index'), tmp)
            # копія індексу — з 1970-го, тож git звіряє ЗМІСТ кожного файла, не час: файл наприкінці секунди S, індекс уже в S+1 → git вважає запис свіжим і зміст не звіряє, а час зміни (ctime) у хмарі вимкнено
            # (/root/.gitconfig: core.trustctime=false, checkstat=minimal). Замір 25.12.2026: 22 втрати на ≈ 8100 проб; запас 2 с під навантаженням ревізії ще губив 1 з 40; ціна змісту — QR 0,29 с, ядро 0,06 с. Зуб GS_INJECT=racy
            if os.environ.get('GS_INJECT') != 'racy': os.utime(tmp, (1, 1))
            # copy2: час індексу — інакше git не звіряє зміст щойно записаного файла (git-scm.com/docs/racy-git; S89: 19 правок зі 150 губилось)
        else: os.remove(tmp)
        env = dict(os.environ, GIT_INDEX_FILE=tmp)
        git(repo, 'add', '-A', env=env)
        return git(repo, 'write-tree', env=env).stdout.strip()
    finally:
        if os.path.exists(tmp): os.remove(tmp)

def begin(repo):
    """Відбиток входів прогону: «дерево продукту:дерево ядра» (робочі, з незакоміченим) — env_check бере ДО прогону, write звіряє в кінці."""
    return f'{work_tree(repo)}:{work_tree(KERN)}'

def moved_during(repo, began, readers):
    """Що з прочитаного гейтами змінилось за прогін: began «T0:K0» → (T0, K0, None) або (…, причина). Лише .md, яких не читає код, — не причина."""
    t0, _, k0 = began.partition(':'); t, kt = work_tree(repo), work_tree(KERN)
    if os.environ.get('GS_INJECT') == 'race': return t, kt, None   # зуб: стара поведінка — печатка на дерево після прогону
    if t != t0:
        ch = changed(repo, t0, t)
        if ch is None: return t0, k0, f'дерево {t0[:7]} недоступне'
        other = [n for n in ch if not n.endswith('.md')]
        if other: return t0, k0, 'продукт: ' + ', '.join(other[:3])
        hit = readers_hit(repo, ch, readers)
        if hit: return t0, k0, hit
    km = kernel_moved(k0, kt) if k0 and kt and k0 != kt else None
    return t0, k0 or kt, km

def write(repo, code, base=None, readers=None, began=None):
    """Печатка → словник; за прогін змінилось прочитане гейтами (moved_during) → None, печатку не пишемо (стара лишається: вона про інше дерево)."""
    if began is None: began = os.environ.get('GS_BEGIN') or None
    rd = list(readers or os.environ.get('GS_READERS', '').split() or ['*.js'])
    if began:
        t, kt, why = moved_during(repo, began, rd)
        if why: print(f'печатки нема: за прогін змінено те, що читають гейти ({why}) — прожени env_check ще раз', file=sys.stderr); return None
    else: t, kt = work_tree(repo), work_tree(KERN)
    s = {'tree': t, 'code': int(code), 'head': git(repo, 'rev-parse', 'HEAD').stdout.strip(), 'time': int(time.time())}
    kh = git(KERN, 'rev-parse', 'HEAD').stdout.strip()
    if kh: s['kernel'] = kh   # прилади ядра — поза деревом репо: змінилось ядро → швидкого режиму нема (Sol 12.12, п.4)
    if kt: s['ktree'], s['kpath'] = kt, KERN   # ENVBG-1: робоче дерево ядра — і незакомічене; шлях — з якого ядра брали прилади (Sol-Е №2)
    if base: s['base'] = base
    if readers: s['readers'] = list(readers)
    g = os.environ.get('GS_GATES')   # S85 (💡 Konst «приймаю з підсиленням» 17.12): код самих гейтів окремо від реєстру власників ⚠ (warn_owner)
    if g and g.strip().isdigit(): s['gates'] = int(g)   # аудит Sonnet S85 №3: нечислове — поля нема (як стара печатка), не падіння
    sp = stamp_path(repo); fd, tmp = tempfile.mkstemp(dir=os.path.dirname(sp), prefix='.lens-gate-')
    with os.fdopen(fd, 'w') as f: json.dump(s, f)
    os.replace(tmp, sp)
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

PROSE_L = re.compile(r'[А-ЯҐЄІЇа-яґєії][.,:;)»]*\s+$')
PROSE_R = re.compile(r'^\s+[«§—–]')
JSON_NOTE = re.compile(r'"_[^"]*"\s*:\s*"(?:[^"\\]|\\.)*"')
def reads(line, b, ext='.js'):
    """Чи рядок коду ЧИТАЄ файл b, а не лише називає його в реченні (S89: `note: '… досвід у review_v3.md «S62 …»'` давав повний прогін ≈ 17 хв).
    Згадка — наш запис вказівника: слово кирилицею · шлях · «розділ» / § / тире; у .js/.mjs/.py. У .json — значення ключа «_…» (шапка), не весь
    рядок. Решта, і .sh, — читання: пропущене читання гірше за зайвий прогін (Sol S89 №7, №8)."""
    if os.environ.get('GS_INJECT') == 'prose': return b in line
    if ext == '.json': return b in JSON_NOTE.sub('', line)
    if ext not in ('.js', '.mjs', '.py'): return b in line
    for m in re.finditer(re.escape(b), line):
        i = m.start()
        while i and re.match(r'[\w./$-]', line[i - 1]): i -= 1   # початок шляху
        if not (PROSE_L.search(line[:i]) and PROSE_R.match(line[m.end():])): return True
    return False

def readers_hit(repo, names, readers):
    """Перший .md із names, чиє ім'я є в коді читачів (без коментарів), — рядок причини; нема — None."""
    for n in names:
        b = os.path.basename(n)
        for f in git(repo, 'grep', '-l', '-F', '-e', b, '--', *readers).stdout.splitlines():
            for i, l in enumerate(uncommented(open(os.path.join(repo, f), errors='replace').read(), os.path.splitext(f)[1]).split('\n'), 1):
                if reads(l, b, os.path.splitext(f)[1]): return f'{n} читає гейт ({f}:{i})'
    return None

# ENVBG-1 крок 2 (Sol-Е №3 · №5 · №6, EquipLens S84 16.12.2026): одна черга env_check — «отримати або запустити». Старт (hooks/lens-hooks.sh env_all)
#   і ревізія (handoff_check env_lines) кличуть `job`; ключ — відбиток `begin` (дерево продукту : дерево ядра). Те саме дерево вже біжить →
#   другого процесу нема; завершене → його код (і рядки ✗ з логу); біжить прогін іншого дерева → нового не ставимо (спільні теки суддів, Sol-Е №3);
#   ревізія не вбиває, а чекає бюджет і йде — процес від'єднаний (setsid) доробляє, наступна ревізія бере печатку чи код. Код виходу — файлом .rc.
#   Практика: get-or-create з замком — flock (man7.org flock(2), 16.12.2026: «advisory lock … on an open file»); не беремо демон-планувальник —
#   процес на виклик + файл стану дешевші, і контейнер гине разом з усім. Ручний `bash tools/env_check.sh` у чергу не йде — прийнятий ризик (бриф §6).
def job_paths(repo):
    b = os.path.join(repo, git(repo, 'rev-parse', '--git-dir').stdout.strip(), 'lens-env-job')
    return b + '.json', b + '.log', b + '.rc', b + '.lock'

def _alive(pid):
    try: os.kill(pid, 0); return True
    except ProcessLookupError: return False
    except Exception: return True

def today_(t):
    """Час `t` — сьогоднішній? Строки ⏰ і рух черги (deadlines.py) залежать від дати, а ключ — лише дерево: вчорашнє «зелено» ховало б сьогоднішнє ✗
    (аудит Sol C13, 01.01.2027). Лише для відповіді ревізії; prepush дати не звіряє — він стереже дерево, не календар. Зуб: GS_INJECT=day."""
    return os.environ.get('GS_INJECT') == 'day' or time.strftime('%F', time.localtime(t)) == time.strftime('%F')

def stamp_code(repo):
    """Код env_check із печатки, придатної для цього дерева й ядра (kernel_fit); нема — None."""
    try: s = json.load(open(stamp_path(repo)))
    except Exception: return None
    if os.path.abspath(KERN) != os.path.abspath(repo) and kernel_fit(s): return None
    return int(s['code']) if today_(s.get('time', 0)) and s.get('tree') == work_tree(repo) else None

def job(repo, wait=0.0, cmd='bash tools/env_check.sh'):
    """→ (стан, код, рядок). стан: stamp (печатка) · done (код із завершеного завдання цього ключа) · running · started · busy (біжить інше дерево)."""
    c = stamp_code(repo)
    if c is not None: return 'stamp', c, f'печатка цього дерева: exit {c}'
    import fcntl
    jf, lf, rf, kf = job_paths(repo); key = begin(repo)
    with open(kf, 'a+') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        try: st = json.load(open(jf))
        except Exception: st = {}
        same = st.get('key') == key and os.environ.get('GS_INJECT') != 'nolock'
        if st and not os.path.exists(rf) and _alive(st.get('pid', 0)) and os.environ.get('GS_INJECT') != 'nolock':
            if not same: return 'busy', None, f"біжить прогін іншого дерева ({(time.time() - st['start']) / 60:.0f} хв, лог {lf}) — це дерево поставить наступна ревізія"
            state = 'running'
        elif same and os.path.exists(rf) and today_(st.get('start', 0)):
            return 'done', int(open(rf).read().strip() or 1), lf
        else:
            for f in (rf, lf):
                if os.path.exists(f): os.remove(f)
            p = subprocess.Popen(['sh', '-c', f'{cmd} > "{lf}" 2>&1; echo $? > "{rf}.t"; mv "{rf}.t" "{rf}"'], cwd=repo, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            st = {'key': key, 'pid': p.pid, 'start': time.time()}
            fd, tmp = tempfile.mkstemp(dir=os.path.dirname(jf), prefix='.lens-env-job-')
            with os.fdopen(fd, 'w') as f: json.dump(st, f)
            os.replace(tmp, jf); state = 'started'
    t0 = time.time()
    while time.time() - t0 < wait:
        if os.path.exists(rf): return 'done', int(open(rf).read().strip() or 1), lf
        time.sleep(0.2)
    return state, None, f"env_check іде фоном ({(time.time() - st['start']) / 60:.0f} хв, лог {lf}) — наступна ревізія візьме результат"

TRAILER = 'Lens-Gate'   # S82 (Konst EquipLens 15.12.2026: «пів години ганяв на старті»): печатка — у .git, гине з контейнером → перший коміт кожної
#   нової сесії платив повний прогін ≈ 12 хв. Тепер зелена печатка того дерева, що комітимо, їде трейлером коміту (`prepare-commit-msg`) —
#   на гілці, тож новий контейнер бере базу з історії. Довіра — як до `--no-verify`: трейлер пише гачок, руками не пишемо (прийнятий ризик);
#   push у `main` і далі вимагає ЛОКАЛЬНОЇ печатки (prepush не читає трейлер). Практика — git-трейлери для метаданих перевірки коміту
#   (git-scm.com/docs/git-interpret-trailers, 15.12.2026; так само «Signed-off-by» · «Reviewed-by»); не беремо git notes — окремий ref на сервері.

def from_trailer(repo, n=200):
    """Найновіший коміт гілки з трейлером Lens-Gate, чиє дерево ≡ дереву з трейлера → печатка-словник (code 0) або None."""
    out = git(repo, 'log', f'-n{n}', '--format=%H%x1f%T%x1f%(trailers:key=' + TRAILER + ',valueonly,separator=%x1e)%x1d').stdout
    for rec in out.split('\x1d'):
        p = rec.strip('\n').split('\x1f')
        if len(p) < 3 or not p[2].strip(): continue
        v = p[2].split('\x1e')[-1].split()
        if len(v) >= 3 and v[0] == 'full' and v[1] == p[1]: return {'tree': v[1], 'code': 0, 'kernel': v[2], 'from': p[0]}
        if len(v) >= 4 and v[0] == 'quick' and v[1] == p[1]: return {'tree': v[1], 'code': 0, 'base': v[2], 'kernel': v[3], 'from': p[0]}
    return None

def kernel_moved(old, new, kern=None):
    """Ядро змінилось після печатки: None — можна швидкий (лише .md, які не читає код JS ядра); інакше — причина.
    💡 S82 «так з підсиленням» (Konst 15.12.2026): запис у журнал гачків ядра скидав швидкий режим продукту (≈ 12 хв на коміт)."""
    kern = kern or KERN
    if not old or not new or old == new: return None
    ch = changed(kern, old, new)
    if ch is None: return f'ядро змінилось ({old[:7]} → {new[:7]}), а diff не вдався — прилади поза деревом'
    other = [n for n in ch if not n.endswith('.md')]
    if other: return f"ядро змінилось після повної печатки ({old[:7]} → {new[:7]}) не лише .md: {', '.join(other[:3])} — прилади поза деревом"
    hit = readers_hit(kern, ch, ['*.js'])
    return f'ядро: {hit}' if hit else None

def kernel_fit(s):
    """ENVBG-1 (Sol-Е №2): одна придатність печатки щодо ядра для quick · prepush · env_stamp → None (придатна) або причина.
    Діф від дерева ядра печатки (`ktree`; старі печатки й трейлери — коміт `kernel`) до РОБОЧОГО дерева ядра, з якого env_check брав прилади
    (`kpath`, нема — це ядро). Незакомічена правка коду ядра теж видна (REV-8 Р9 Sonnet A2 — раніше окремий kernel_dirty; практика: ключ кешу —
    зі змісту входів, docs.github.com «Dependency caching reference», 15.12.2026). Зуб GS_INJECT=kfit — стара поведінка (HEAD, без робочого дерева)."""
    kern = s.get('kpath') if s.get('kpath') and os.path.isdir(s['kpath']) else KERN
    old = s.get('kernel') if os.environ.get('GS_INJECT') == 'kfit' else (s.get('ktree') or s.get('kernel'))
    if not old: return 'печатка без відбитка ядра — прилади поза печаткою'
    new = git(kern, 'rev-parse', 'HEAD').stdout.strip() if os.environ.get('GS_INJECT') == 'kfit' else work_tree(kern)
    return kernel_moved(old, new, kern)

def quick(repo, readers):
    """(база, рядок) — швидкий режим дозволено; (None, причина) — ні."""
    try: s = json.load(open(stamp_path(repo)))
    except Exception: s = None if os.environ.get('GS_NO_TRAILER') else from_trailer(repo)
    if not s: return None, 'печатки нема (ні в .git, ні трейлером Lens-Gate на гілці)'
    reg = s['code'] != 0 and s.get('gates') == 0 and os.environ.get('GS_INJECT') != 'regred'
    # S85 (EquipLens 17.12): червона лише реєстром власників (строк ⚠ чужого продукту минув) — гейти зелені, тож браузерні можна не гнати;
    #   ✗ реєстру друкує кожен прогін і далі (warn_owner — не браузерний). Практика — pylint: код виходу за категоріями, споживач вирішує,
    #   яка валить (pylint.readthedocs.io «Running Pylint» · pypi pylint-exit, 17.12.2026). Push у main і ревізія — суворі, як були.
    if s['code'] != 0 and not reg: return None, f"остання печатка червона (exit {s['code']})"
    kf = kernel_fit(s)
    if kf: return None, kf
    base = s.get('base') or s['tree']; names = changed(repo, base, work_tree(repo))
    if names is None: return None, f'дерево бази {base[:7]} недоступне (git diff не вдався)'
    other = [n for n in names if not n.endswith('.md')]
    if other: return None, 'від повної печатки змінено не лише .md: ' + ', '.join(other[:3])
    hit = readers_hit(repo, names, readers)
    if hit: return None, hit
    via = f" (печатка — трейлер Lens-Gate коміту {s['from'][:7]})" if s.get('from') and os.environ.get('GS_INJECT') != 'via' else ''   # REV-8 Р9 (Sonnet A1): звідки база — видно
    rg = ' · печатка червона лише реєстром власників ⚠ (гейти зелені) — ✗ реєстру нижче' if reg else ''
    return base, f'швидкий режим: від повної зеленої печатки {base[:7]}{via} змінено лише .md ({len(names)}) — браузерні гейти пропущено (повний — ENV_FULL=1){rg}'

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
        kf = kernel_fit(s)
        if kf: return 1, f'✗ push у main зупинено: {kf} — env_check судив іншими приладами: прожени env_check знову'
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

def trailer(repo, msgfile):
    """prepare-commit-msg: зелена печатка ≡ дереву, що комітимо (індекс) → трейлер Lens-Gate у повідомлення. Інакше — тиша."""
    try: s = json.load(open(stamp_path(repo)))
    except Exception: return ''
    t = git(repo, 'write-tree').stdout.strip()   # індекс коміту (GIT_INDEX_FILE git ставить сам і для `commit -a`)
    if s.get('code') != 0 or not t or s.get('tree') != t: return ''
    k = s.get('ktree') or s.get('kernel', '-')   # ENVBG-1: дерево ядра (у новому контейнері нема його об'єкта → діф не вдасться → повний прогін)
    v = f"quick {t} {s['base']} {k}" if s.get('base') else f"full {t} {k}"
    git(repo, 'interpret-trailers', '--in-place', '--if-exists', 'replace', '--trailer', f'{TRAILER}: {v}', msgfile)
    return v

PCM = '#!/bin/sh\n# поставив lens-governance:tools/claude-code/gate_stamp.py install — зелена печатка їде трейлером Lens-Gate (S82)\npython3 "{me}" trailer "$(git rev-parse --show-toplevel)" "$1" >/dev/null 2>&1 || true\n'

HOOK = '#!/bin/sh\n# поставив lens-governance:tools/claude-code/gate_stamp.py install — push у main лише з зеленою печаткою env_check\nexec python3 "{me}" prepush "$(git rev-parse --show-toplevel)"\n'

def install(repo):
    hp = os.path.join(repo, git(repo, 'rev-parse', '--git-path', 'hooks').stdout.strip())
    os.makedirs(hp, exist_ok=True); f = os.path.join(hp, 'pre-push')
    if os.path.exists(f) and 'gate_stamp.py' not in open(f).read():
        return f'⚠ {f} уже є і не наш — не перезаписую'
    open(f, 'w').write(HOOK.format(me=ME)); os.chmod(f, 0o755)
    g = os.path.join(hp, 'prepare-commit-msg')
    if os.path.exists(g) and 'gate_stamp.py' not in open(g).read(): return f'✓ pre-push: {f} · ⚠ {g} уже є і не наш — трейлера Lens-Gate не буде'
    open(g, 'w').write(PCM.format(me=ME)); os.chmod(g, 0o755)
    return f'✓ pre-push · prepare-commit-msg: {hp}'

def selftest():
    global KERN
    ok = n = 0
    d = tempfile.mkdtemp(); r = os.path.join(d, 'r')
    KR = KERN; KERN = os.path.join(d, 'kc'); git(d, 'init', '-q', KERN)   # REV-8 Р9: тест не залежить від стану справжнього ядра (брудне → kernel_dirty)
    for k_, v_ in (('user.email', 't@t'), ('user.name', 't')): git(KERN, 'config', k_, v_)
    open(os.path.join(KERN, 'k.md'), 'w').write('k'); git(KERN, 'add', '-A'); git(KERN, 'commit', '-qm', 'k')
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
        os.environ['GS_GATES'] = '0'; write(r, 1); q = quick(r, ['*.js'])
        case('S85: червона лише реєстром власників (gates 0) → швидкий ✓ з поясненням (зуб GS_INJECT=regred)', q[0] is not None and 'реєстром власників' in q[1])
        case('S85: червона лише реєстром → push у main ✗ (деплой суворий)', push() == 1)
        os.environ['GS_GATES'] = '1'; write(r, 1); case('S85: гейти червоні (gates 1) → швидкий ✗', quick(r, ['*.js'])[0] is None)
        os.environ.pop('GS_GATES'); write(r, 1); case('S85: стара печатка без gates → швидкий ✗ (як було)', quick(r, ['*.js'])[0] is None)
        os.environ['GS_GATES'] = 'x'; w = write(r, 1); os.environ.pop('GS_GATES'); case('S85 (аудит №3): нечисловий GS_GATES → печатка без gates, не падіння', w is not None and 'gates' not in w)
        T = "note: 'геть з ряду — досвід у review.md «S62 · вирок»; код живий'"
        case('S89: назва .md у реченні рядка → не читання (зуб GS_INJECT=prose)', not reads(T, 'review.md'))
        case('S89: шапка JSON «_» → не читання; той самий .json, ключ даних → читач', not reads(' "_": "живе доки: порт (lens/review.md §4) — x",', 'review.md', '.json') and reads(' "words": "lens/review.md",', 'review.md', '.json'))
        case('S89: справжнє читання лишається читанням — шлях, шаблон, команда, grep по-українськи, .sh, обидва разом',
             all(reads(x, 'review.md', e) for x, e in (("read('lens/review.md')", '.js'), ("`${d}/review.md`", '.js'), ("execSync('cat lens/review.md | wc')", '.js'), ("sh(\"grep слово lens/review.md\")", '.py'),
                 ("grep слово review.md файл", '.sh'), ("execSync('grep слово review.md інший.md')", '.js'), ('"_c": "опис", "words": "lens/review.md"', '.json'), ("open('тека з/review.md')", '.py'), (T + "; read('review.md')", '.js'))))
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
        # ENVBG-1 крок 2: черга env_check — «отримати або запустити»
        q = os.path.join(d, 'q'); git(d, 'init', '-q', q); os.makedirs(os.path.join(q, 'tools'))
        for kk, v in (('user.email', 't@t'), ('user.name', 't')): git(q, 'config', kk, v)
        open(os.path.join(q, 'tools', 'env_check.sh'), 'w').write('echo $$ >> "$(git rev-parse --git-dir)/runs"; sleep 1.5; echo "✗ тест: червоне"; exit 3\n')
        git(q, 'add', '-A'); git(q, 'commit', '-qm', 'q')
        a1 = job(q); a2 = job(q); runs = lambda: len(open(os.path.join(q, '.git', 'runs')).read().split()) if os.path.exists(os.path.join(q, '.git', 'runs')) else 0
        time.sleep(0.5)
        case('ENVBG-1: другий виклик того самого дерева → другого процесу нема (зуб GS_INJECT=nolock)', a1[0] == 'started' and a2[0] == 'running' and runs() == 1)
        open(os.path.join(q, 'a.txt'), 'w').write('нове')
        case('ENVBG-1: біжить прогін іншого дерева → нового не ставимо', job(q)[0] == 'busy')
        os.remove(os.path.join(q, 'a.txt')); a3 = job(q, 5)
        case('ENVBG-1: завершене завдання → його код (структуровано, файл .rc), без нового прогону', a3[:2] == ('done', 3) and job(q)[:2] == ('done', 3) and runs() == 1)
        write(q, 0)
        case('ENVBG-1: придатна печатка → без черги', job(q)[:2] == ('stamp', 0))
        # S82: печатка трейлером Lens-Gate (новий контейнер) і правка ядра лише .md
        t2 = os.path.join(d, 't2'); git(d, 'init', '-q', '-b', 'claude/x', t2)
        for k, v in (('user.email', 't@t'), ('user.name', 't')): git(t2, 'config', k, v)
        open(os.path.join(t2, 'a.js'), 'w').write('1'); git(t2, 'add', '-A'); git(t2, 'commit', '-qm', 'a'); install(t2)
        open(os.path.join(t2, 's.md'), 'w').write('самері'); write(t2, 0); git(t2, 'add', '-A'); git(t2, 'commit', '-qm', 'S82')
        tr = git(t2, 'log', '-1', '--format=%(trailers:key=Lens-Gate,valueonly)').stdout.strip()
        case('зелена печатка ≡ дереву коміту → трейлер Lens-Gate full', tr.startswith('full ' + git(t2, 'rev-parse', 'HEAD^{tree}').stdout.strip()))
        os.remove(stamp_path(t2)); open(os.path.join(t2, 's.md'), 'w').write('самері 2'); git(t2, 'add', '-A'); git(t2, 'commit', '-qm', 'S82 р.2')
        case('правка після печатки (дерево ≠) → трейлера нема (зуб)', not git(t2, 'log', '-1', '--format=%(trailers:key=Lens-Gate,valueonly)').stdout.strip())
        b2, why2 = quick(t2, ['*.js']); case('новий контейнер: печатки в .git нема, трейлер на гілці → швидкий режим ✓', b2 == git(t2, 'rev-parse', 'HEAD~1^{tree}').stdout.strip())
        case('REV-8 Р9: база з трейлера — рядок каже «трейлер Lens-Gate коміту …» (зуб GS_INJECT=via)', 'трейлер Lens-Gate коміту' in (why2 or ''))
        os.environ['GS_NO_TRAILER'] = '1'; case('без трейлера (GS_NO_TRAILER) → повний (зуб: база лише з трейлера)', quick(t2, ['*.js'])[0] is None); del os.environ['GS_NO_TRAILER']
        open(os.path.join(t2, 'a.js'), 'w').write('2'); git(t2, 'add', '-A'); git(t2, 'commit', '-qm', 'x\n\nLens-Gate: full ' + 'f' * 40 + ' -')
        case('підроблений трейлер (дерево ≠ дереву коміту) → не база; найближча справжня — від неї змінено код → повний', quick(t2, ['*.js'])[0] is None)
        k = os.path.join(d, 'k'); git(d, 'init', '-q', k)
        for kk, v in (('user.email', 't@t'), ('user.name', 't')): git(k, 'config', kk, v)
        open(os.path.join(k, 'j.js'), 'w').write("read('R.md')"); git(k, 'add', '-A'); git(k, 'commit', '-qm', 'k0'); k0 = git(k, 'rev-parse', 'HEAD').stdout.strip()
        KO = KERN; KERN = k
        try:
            open(os.path.join(k, 'J.md'), 'w').write('журнал'); git(k, 'add', '-A'); git(k, 'commit', '-qm', 'k1'); k1 = git(k, 'rev-parse', 'HEAD').stdout.strip()
            case('ядро: змінено лише .md, якого не читає JS ядра → швидкий дозволено', kernel_moved(k0, k1) is None)
            open(os.path.join(k, 'R.md'), 'w').write('числа'); git(k, 'add', '-A'); git(k, 'commit', '-qm', 'k2'); k2 = git(k, 'rev-parse', 'HEAD').stdout.strip()
            case('ядро: .md, який читає JS ядра → повний (зуб)', kernel_moved(k1, k2) is not None)
            open(os.path.join(k, 'j.js'), 'w').write('2'); git(k, 'add', '-A'); git(k, 'commit', '-qm', 'k3')
            case('ядро: змінено код → повний (зуб)', kernel_moved(k2, git(k, 'rev-parse', 'HEAD').stdout.strip()) is not None)
            st = {'kernel': git(k, 'rev-parse', 'HEAD').stdout.strip(), 'ktree': work_tree(k)}
            open(os.path.join(k, 'N.md'), 'w').write('н'); md_only = kernel_fit(st)
            open(os.path.join(k, 'j.js'), 'w').write('3'); kd = kernel_fit(st)
            case('REV-8 Р9 · ENVBG-1: незакомічена правка коду ядра → повний; лише .md → тиша (зуб GS_INJECT=kfit)', md_only is None and kd is not None and 'j.js' in kd)
            git(k, 'checkout', '-q', '--', 'j.js'); os.remove(os.path.join(k, 'N.md'))
            # ENVBG-1 крок 1: печатка на дерево ДО прогону (Sol-Е №1) і prepush звіряє ядро (Sol-Е №2)
            tr = os.path.join(d, 'tr'); git(d, 'init', '-q', '-b', 'main', tr); lost = 0
            for kk, v in (('user.email', 't@t'), ('user.name', 't')): git(tr, 'config', kk, v)
            for i in range(40):   # правка того самого розміру з тим самим mtime, що в індексі
                fr = os.path.join(tr, 'r.js'); open(fr, 'w').write('A%02d' % i); git(tr, 'add', '-A'); wt = work_tree(tr); sr = os.stat(fr)
                open(fr, 'w').write('B%02d' % i); os.utime(fr, ns=(sr.st_atime_ns, sr.st_mtime_ns)); lost += work_tree(tr) == wt
            case(f'S89: правку в ту саму мить, що й запис індексу, видно (racy git) — загублено {lost} з 40', lost == 0)
            git(tr, 'config', 'core.trustctime', 'false'); sec = (int(time.time()) - 60) * 10**9; ix = os.path.join(tr, '.git', 'index')   # межа секунд — щоразу, не раз на сотні проб
            open(fr, 'w').write('C00'); os.utime(fr, ns=(sec - 10**6, sec - 10**6)); git(tr, 'add', '-A'); os.utime(ix, ns=(sec + 10**6, sec + 10**6)); wt = work_tree(tr)
            open(fr, 'w').write('D00'); os.utime(fr, ns=(sec - 10**6, sec - 10**6)); case('межа секунд: файл у S, індекс у S+1 — правку видно (зуб GS_INJECT=racy)', work_tree(tr) != wt)
            t3 = os.path.join(d, 't3'); git(d, 'init', '-q', '-b', 'main', t3)
            for kk, v in (('user.email', 't@t'), ('user.name', 't')): git(t3, 'config', kk, v)
            open(os.path.join(t3, 'a.js'), 'w').write('A'); git(t3, 'add', '-A'); git(t3, 'commit', '-qm', 'A')
            b0 = begin(t3); open(os.path.join(t3, 'a.js'), 'w').write('B')
            case('ENVBG-1: правка продукту під час прогону → печатки нема (зуб GS_INJECT=race)', write(t3, 0, began=b0) is None and not os.path.exists(stamp_path(t3)))
            b0 = begin(t3); open(os.path.join(k, 'j.js'), 'w').write('4')
            case('ENVBG-1: правка коду ядра під час прогону → печатки нема', write(t3, 0, began=b0) is None)
            git(k, 'checkout', '-q', '--', 'j.js'); git(t3, 'commit', '-qam', 'B')
            b0 = begin(t3); open(os.path.join(t3, 's.md'), 'w').write('самері'); open(os.path.join(k, 'N.md'), 'w').write('н'); w = write(t3, 0, began=b0)
            case('ENVBG-1: за прогін — лише .md, яких не читає код (продукт і ядро) → печатка на дерево до прогону', w and w['tree'] == b0.split(':')[0])
            os.remove(os.path.join(t3, 's.md')); os.remove(os.path.join(k, 'N.md')); os.remove(stamp_path(t3))
            b0 = begin(t3); w = write(t3, 0, began=b0)
            case('ENVBG-1: входи не змінились → печатка є, без тимчасових файлів (атомарний запис)', w and w['tree'] == b0.split(':')[0]
                 and not [f for f in os.listdir(os.path.dirname(stamp_path(t3))) if f.startswith('.lens-gate-')])
            fresh = stamp_code(t3); sp = stamp_path(t3); w0 = open(sp).read(); open(sp, 'w').write(json.dumps({**json.loads(w0), 'time': time.time() - 86400}))
            old = stamp_code(t3); cm = '(echo x >> r.log)'; open(os.path.join(t3, '.git', 'info', 'exclude'), 'a').write('r.log\n')
            def runs():
                for _ in range(100):
                    if job(t3, 0, cm)[0] in ('done', 'stamp'): break
                    time.sleep(.05)
                return open(rl).read().count('x') if os.path.exists(rl) else 0
            rl = os.path.join(t3, 'r.log'); one = runs(); jf = job_paths(t3)[0]
            if one:
                j0 = json.load(open(jf)); open(jf, 'w').write(json.dumps({**j0, 'start': time.time() - 86400}))
            two = runs()
            case('аудит 01.01.2027: вчорашня печатка й вчорашній результат черги — не відповідь на сьогодні (зуб GS_INJECT=day)', fresh == 0 and old is None and (one, two) == (1, 2))
            open(sp, 'w').write(w0)
            h3 = git(t3, 'rev-parse', 'HEAD').stdout.strip(); pp = lambda: prepush(t3, [f'HEAD {h3} refs/heads/main {Z}'])
            case('ENVBG-1: зелена печатка, ядро те саме → push у main ✓', pp()[0] == 0)
            open(os.path.join(k, 'j.js'), 'w').write('5'); git(k, 'commit', '-qam', 'k4')
            case('ENVBG-1: після печатки змінено код ядра → push у main ✗ (зуб Sol-Е №2: раніше prepush ядро не звіряв)', pp()[0] == 1 and 'ядро' in pp()[1])
        finally:
            KERN = KO
    finally:
        KERN = KR; shutil.rmtree(d, ignore_errors=True)
    print(f'gate_stamp selftest: {ok}/{n}'); return 0 if ok == n else 1

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['write'] and len(a) >= 3:
        s = write(a[1], a[2], a[3] if len(a) > 3 else None, a[4:] or None)
        if s is None: sys.exit(0)   # причину write надрукувала
        print(f"печатка env_check: дерево {s['tree'][:7]} · exit {s['code']}" + (f" · швидкий режим (база {s['base'][:7]})" if s.get('base') else '')); sys.exit(0)
    if a[:1] == ['prepush'] and len(a) == 2:
        c, msg = prepush(a[1], sys.stdin.read().splitlines())
        if msg: print(msg, file=sys.stderr)
        sys.exit(c)
    if a[:1] == ['quick'] and len(a) >= 2:
        b, why = quick(a[1], a[2:] or ['*.js']); print(b if b else why); print(why, file=sys.stderr) if b else None; sys.exit(0 if b else 1)
    if a[:1] == ['install'] and len(a) == 2: print(install(a[1])); sys.exit(0)
    if a[:1] == ['begin'] and len(a) == 2: print(begin(a[1])); sys.exit(0)
    if a[:1] == ['job'] and len(a) in (2, 3): st, c, msg = job(a[1], float(a[2]) if len(a) == 3 else 0); print(f'{st} {c if c is not None else "-"} {msg}'); sys.exit(0)
    if a[:1] == ['trailer'] and len(a) == 3: print(trailer(a[1], a[2])); sys.exit(0)
    if a[:1] == ['selftest']: sys.exit(selftest())
    print('gate_stamp.py begin <репо> | job <репо> [с] | write <репо> <код> | prepush <репо> | install <репо> | quick <репо> <читачі…> | trailer <репо> <файл повідомлення> | selftest'); sys.exit(2)
