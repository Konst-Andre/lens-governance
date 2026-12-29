#!/usr/bin/env python3
# живе доки: гачки й прилади ядра мають режим selftest (tools/claude-code/hooks/, tools/claude-code/). Дім — lens-governance:tools/claude-code/hooks/.
"""Усі selftest гачків і приладів ядра — машиною, не пам'яттю (Konst AE S143: «тести є, але самі не запускаються»;
перший улов того ж дня — memory-guard і plan-web падали в тесті диспетчера, і ніхто не бачив).

Практика: самоперевірка на старті + тиша, доки все зелене, голос — лише на збій (startup self-test · canary «не будити щохвилини»:
martincapodici.com «Production tests», 13.05.2025; oneuptime.com «Independent canaries», 2026; перевірено 13.11.2026).

  python3 selftest_all.py all              — усі по черзі; друкує лише ✗ і підсумок; пише /tmp/lens-selftest-<сесія>.log
  python3 selftest_all.py bg               — те саме у фоні (SessionStart диспетчера; старт не чекає ~60 с)
  python3 selftest_all.py files <шлях>…    — лише тести цих файлів (commit-gate: змінив гачок → його тест до коміту)
  python3 selftest_all.py report           — рядки для handoff_check: ✗ з журналу останнього прогону або нічого
  python3 selftest_all.py selftest         — зуби самого запускача (зелений · червоний · без тесту · падіння)
Судить: вихід ≠ 0 · «N/M» з N ≠ M в останніх рядках · «є ✗» · тайм-аут · пунктів «✓» менше, ніж у selftest_counts.json (В-377 В: «коментар з'їв
код» — `#` посеред рядка тесту прибирає пункт мовчки; більше — ⚠ «підніми число тим самим комітом», файл сам не пишеться). Рядки «✗ …» усередині виводу — НЕ збій
(детектори друкують очікуваний ✗ своїх випадків: clip, live_refs).
"""
import os, re, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
SKIP = {'selftest_all.py'}          # себе не ганяє; audit_prompts.sh з 09.12.2026 має selftest (детектор мертвих проходів) — моделей не кличе
NO_TEST_OK = {'profile_parts.py'}                        # бібліотека profile-test диспетчера — тестується там
SPECIAL = {'lens-hooks.sh': ['start-test', 'profile-test', 'repo-hooks-test']}   # диспетчер: свої режими замість selftest
ROOT = os.path.dirname(os.path.dirname(TOOLS))
# 💡 ядра 06.12.2026 («так з підсиленням» Konst): тести поза hooks/ і tools/claude-code/*.sh|py теж у прогоні — гейт ядра й прилади на Node
#   (заміри 06.12: Lens_validate 1 с · pw_quiet 1 с · ui_lint 34 с · xray_selftest --quick 13 с). tools/tester/explore.py selftest — НЕ тут:
#   > 300 с (браузерні сценарії), фоновий прогін старту не витримає; його ганяє сесія, що правила tester (TESTER.md).
EXTRA = [os.path.join(ROOT, 'kernel', 'Lens_validate.py')]
MJS_ARGS = {'xray_selftest.mjs': ['--quick']}            # режим .mjs, коли він не «selftest» (Chromium світла — швидкий зріз)
TEST_OF = {'xray.js': 'xray_selftest.mjs'}               # прилад без власного режиму → його тест (files: змінив xray.js — ганяй тест до коміту)
TIMEOUT = 150
# Швидкість (💡 S67 «так з підсиленням», Konst 09.12: «щоб я не чекав півгодини… поки пройдуть всі тести»): замір 09.12 — 57 тестів по черзі 264 с,
#   з них 5 (clip · device_frames · port_same · ui_lint · commit_files) — 172 с. Тому: паралельно по ядрах (JOBS), найдовші — першими за минулим
#   заміром (LPT: стіна ≈ найдовший тест, а не сума), тест > SLOW с — ⚠ «повільний» (зріз --quick, менша фікстура), щоб ріст ловився одразу.
#   Практика (09.12.2026): pytest-xdist `--dist loadfile` — файл тестів як одиниця на вільний процес, порядку «найдовші першими» не має
#   (pytest-xdist.readthedocs.io «distribution»); LPT з кешем тривалостей — python-rstest.readthedocs.io «scheduling». Беремо обидва: файл = одиниця, LPT.
JOBS = int(os.environ.get('LENS_SELFTEST_JOBS') or min(4, os.cpu_count() or 2))
SLOW = float(os.environ.get('LENS_SELFTEST_SLOW') or 60)
TIMES = os.path.join(tempfile.gettempdir(), 'lens-selftest-times.json')   # минулий замір (не в репо: залежить від контейнера)
COUNTS = os.environ.get('LENS_SELFTEST_COUNTS') or os.path.join(HERE, 'selftest_counts.json')   # очікувані числа ✓ — у репо, правиться тим самим комітом, що й тест
INFO = []


def expected():
    try:
        import json; return json.load(open(COUNTS, encoding='utf-8'))
    except (OSError, ValueError): return {}


def stale_count(l):
    """SYN-1 т6 (07.12.2026): ⚠ «підніми число» зі старого журналу прогону, а в selftest_counts.json число вже підняте (той самий хід) → True.
    Журнал пишеться на початку прогону, лічильник правлять після — report звіряє рядок із поточним файлом; зуб ST_INJECT=stale."""
    import re
    m = re.match(r'⚠ (.+?): пунктів ✓ (\d+), у selftest_counts\.json', l)
    if not m or os.environ.get('ST_INJECT') == 'stale': return False
    w = expected().get(m[1]); return w is not None and w >= int(m[2])

def sid():
    return re.sub(r'\W', '', os.environ.get('CLAUDE_CODE_SESSION_ID') or os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or 'x')


def log_path():
    return os.environ.get('LENS_SELFTEST_LOG') or f'/tmp/lens-selftest-{sid()}.log'


def has_test(f):
    try: return 'selftest' in open(f, encoding='utf-8', errors='replace').read()
    except OSError: return False


def argv(f, m):
    if f.endswith('.py'): return ['python3', f, m]
    if f.endswith('.mjs'): return ['node', f] + MJS_ARGS.get(os.path.basename(f), [m])
    return ['bash', f, m]


def discover(dirs=(HERE, TOOLS), extra=None):
    out, missing = [f for f in (EXTRA if extra is None else extra) if os.path.isfile(f)], []
    for d in dirs:
        for n in sorted(os.listdir(d)):
            f = os.path.join(d, n)
            if not os.path.isfile(f) or not n.endswith(('.sh', '.py') + (('.mjs',) if d == TOOLS else ())) or n in SKIP: continue
            if n in SPECIAL or has_test(f): out.append(f)
            elif d == HERE and n not in NO_TEST_OK: missing.append(f)   # гачок без selftest — дірка (прилади поза hooks/ — не всі мають)
    return out, missing


def points(out, frac):
    """Число пунктів тесту: рядки «✓» — є; нема (тест друкує лише «N/M») — M, якщо він лічиться (💡 S147 з підсиленням: одне правило тут,
    а не правка виводу кожного тесту; зашите M з рядками «✓» лічиться за «✓», бо зашите не падає, коли пункт зник)."""
    v = sum(1 for l in out if l.strip().startswith('✓'))
    if v or frac: return v if v or not frac else frac[-1][1]
    m = re.search(r'✓\s*(\d+)\s*·\s*✗\s*\d+', '\n'.join(out[-3:]))   # підсумок «✓ 40 · ✗ 0» (xray_selftest, 06.12) — пункти лічить сам тест
    return int(m.group(1)) if m else 0


def tenv():
    """Середовище тесту: без кола bg (LENS_NO_SELFTEST) і без підпису комітів у фікстурах (AE S150: глобальний commit.gpgsign=true
    контейнера + недоступний сервер підпису → git commit у тимчасовому репо — вихід 128, selftest-и handoff_check і promise-guard ✗
    не з власної вини). GIT_CONFIG_COUNT — git-scm.com/docs/git-config «ENVIRONMENT», додаємо пару, а не перетираємо наявні."""
    e = dict(os.environ, LENS_NO_SELFTEST='1'); n = int(e.get('GIT_CONFIG_COUNT') or 0)
    e.update({'GIT_CONFIG_COUNT': str(n + 1), f'GIT_CONFIG_KEY_{n}': 'commit.gpgsign', f'GIT_CONFIG_VALUE_{n}': 'false'})
    return e


def run_one(f, timeout=TIMEOUT):
    n = os.path.basename(f)
    modes = SPECIAL.get(n, ['selftest'])
    for m in modes:
        cmd = argv(f, m)
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, errors='replace', timeout=timeout, cwd=os.path.dirname(f), stdin=subprocess.DEVNULL,
                               env=tenv())   # start-test кличе SessionStart → без цього bg ганяв би сам себе по колу
        except subprocess.TimeoutExpired:
            return False, f'{n} {m}: не встиг за {timeout} с'
        out = (r.stdout + r.stderr).strip().splitlines()
        tail = '\n'.join(out[-3:])
        frac = [(int(a), int(b)) for a, b in re.findall(r'(\d+)\s*/\s*(\d+)', tail)]
        bad = r.returncode != 0 or 'є ✗' in tail or any(a != b for a, b in frac[-1:])
        if bad:
            fx = [l.strip() for l in out if l.strip().startswith('✗')][:2]
            return False, f'{n} {m}: вихід {r.returncode} · ' + (' · '.join(fx) or (out[-1] if out else 'без виводу'))[:220]
        got, want = points(out, frac), expected().get(f'{n} {m}')
        if want is not None and got < want:
            return False, f'{n} {m}: пунктів ✓ {got} < очікуваних {want} — пункт зник мовчки (коментар посеред рядка?); свідомо прибрав — зменш число в selftest_counts.json'
        if want is None or got > want: INFO.append(f'{n} {m}: пунктів ✓ {got}, у selftest_counts.json {want if want is not None else "нема"} — підніми число тим самим комітом')
    return True, n


FLAKY = []   # AE S143: 2 з 28 червоніли в 1 прогоні з 4 (git у тимчасовому репо, вихід 128). Практика: повтор — лише видимий, «зелений з повтору» = плаваючий,
#   рахується окремо й чекає ліків (shiplight.ai «mitigate test flakiness» · oneuptime.com «Quarantine flaky tests», 28.07.2026; перевірено 13.11.2026)
def run(files, missing=()):
    t0, fails = time.time(), [f'{os.path.relpath(m, TOOLS)}: гачок без selftest — допиши режим selftest (чек-лист нового гачка, CLAUDE_CODE.md «Гачки»)' for m in missing]
    import json
    from concurrent.futures import ThreadPoolExecutor
    try: past = json.load(open(TIMES, encoding='utf-8'))
    except (OSError, ValueError): past = {}
    order = sorted(files, key=lambda f: -past.get(os.path.basename(f), 1e9))   # невідомий — першим (може бути довгим)
    def one(f):
        t = time.time(); ok, msg = run_one(f)
        if not ok:
            ok2 = run_one(f)[0]
            return f, time.time() - t, ('flaky' if ok2 else 'fail'), msg
        return f, time.time() - t, 'ok', msg
    jobs = 1 if os.environ.get('SA_INJECT') == 'serial' else JOBS
    with ThreadPoolExecutor(max(1, jobs)) as ex: res = list(ex.map(one, order))
    for f, dt, st, msg in res:
        nm = os.path.basename(f); past[nm] = round(dt, 1)
        if st == 'flaky': FLAKY.append(f'{nm}: плаваючий — червоний, з повтору зелений; знайти причину ({msg[:140]})')
        elif st == 'fail': fails.append(msg)
        if dt > SLOW: INFO.append(f'{nm}: повільний — {dt:.0f} с > {SLOW:.0f} с (зріз --quick чи менша фікстура; стіна прогону — найдовший тест)')
    try: json.dump(past, open(TIMES, 'w', encoding='utf-8'))
    except OSError: pass
    return fails, len(res), time.time() - t0


def main(a):
    if not a or a[0] == 'all':
        import fcntl
        lk = open(log_path() + '.lock', 'w')
        try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)   # один прогін за раз: другий старт / bg не множить процеси
        except OSError: print('selftest: прогін уже йде'); return 0
        files, missing = discover()
        fails, n, dt = run(files, missing)
        head = f'selftest усіх гачків і приладів ядра: {n - len([x for x in fails if "без selftest" not in x])}/{n} · {dt:.0f} с (паралельно ×{JOBS}) · {time.strftime("%H:%M")}'
        txt = '\n'.join([head] + ['✗ ' + x for x in fails] + ['⚠ ' + x for x in FLAKY + list(dict.fromkeys(INFO))])
        try:
            open(log_path(), 'w', encoding='utf-8').write(txt + '\n')
            os.utime(log_path(), (time.time() - dt, time.time() - dt))   # час журналу = ПОЧАТОК прогону: файл, виправлений під час прогону, перевіряється заново
        except OSError: pass
        print(txt if fails or FLAKY or INFO else head); return 1 if fails else 0
    if a[0] == 'counts':   # друкує JSON поточних чисел ✓ — для першого заповнення й свідомого перегляду (файл не пише: людина / агент кладе його комітом)
        import json; files, _ = discover(); c = {}
        for f in files:
            for m in SPECIAL.get(os.path.basename(f), ['selftest']):
                r = subprocess.run(argv(f, m), capture_output=True, text=True, timeout=TIMEOUT,
                                   cwd=os.path.dirname(f), stdin=subprocess.DEVNULL, env=tenv())
                o = (r.stdout + r.stderr).strip().splitlines()
                c[f'{os.path.basename(f)} {m}'] = points(o, [(int(x), int(y)) for x, y in re.findall(r'(\d+)\s*/\s*(\d+)', '\n'.join(o[-3:]))])
        print(json.dumps(dict(sorted(c.items())), ensure_ascii=False, indent=1)); return 0
    if a[0] == 'bg':
        if os.environ.get('LENS_NO_SELFTEST'): return 0   # запобіжник кола й на рівні самого запускача
        subprocess.Popen([sys.executable, os.path.abspath(__file__), 'all'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         stdin=subprocess.DEVNULL, start_new_session=True)
        return 0
    if a[0] == 'files':
        fs = [os.path.abspath(x) for x in a[1:] if os.path.isfile(x)]
        fs = list(dict.fromkeys(os.path.join(os.path.dirname(f), TEST_OF.get(os.path.basename(f), os.path.basename(f))) for f in fs))
        fs = [f for f in fs if os.path.basename(f) not in SKIP and (os.path.basename(f) in SPECIAL or has_test(f))]
        fails, n, dt = run(fs)
        for x in fails: print('✗ ' + x)
        for x in dict.fromkeys(INFO): print('⚠ ' + x)
        return 1 if fails else 0
    if a[0] == 'report':
        try: t = open(log_path(), encoding='utf-8').read().splitlines()
        except OSError: return 0
        when = os.path.getmtime(log_path()); new, changed = [t[0]], False
        for l in t[1:]:
            if l.startswith('⚠') and stale_count(l): changed = True; continue   # SYN-1 т6: число вже підняте — рядок застарів
            if not l.startswith('✗'): new.append(l); l.startswith('⚠') and print(l); continue
            n = l[2:].split(' ', 1)[0].rstrip(':'); f = next((os.path.join(d, n) for d in (HERE, TOOLS, os.path.join(ROOT, 'kernel')) if os.path.isfile(os.path.join(d, n))), None)
            if f and has_test(f) and (not os.environ.get('LENS_NO_SELFTEST') or os.environ.get('SA_INJECT') == 'loop'):   # S87: усередині прогону тесту (tenv) не перепроганяти — коло handoff-remind selftest → handoff_check → report → handoff-remind selftest… (6 хв, 18.12.2026); зуб SA_INJECT=loop
            # старий ✗ не вірити — перепрогнати раз (AE S143: файл змінено після прогону; AE S151: held зупинив /compact ✗ зі старого логу плаваючого тесту)
                ok, msg = run_one(f); changed = True
                if ok and os.path.getmtime(f) > when: continue   # виправлено після прогону — тиша
                if ok: l = f'⚠ {n}: плаваючий — у журналі прогону ✗, перепрогін ✓; знайти причину ({l[2:][:120]})'; new.append(l); print(l); continue
                l = '✗ ' + msg
            new.append(l); print(l)
        if changed:   # журнал — уже з вердиктом перепрогону: наступний report (кожен handoff_check, сторож /compact) не ганяє тест знову
            try: open(log_path(), 'w', encoding='utf-8').write('\n'.join(new) + '\n'); os.utime(log_path(), (when, when))
            except OSError: pass
        return 0
    if a[0] == 'selftest':
        return selftest()
    print(__doc__); return 2


def selftest():
    d = tempfile.mkdtemp(prefix='sta-'); h = os.path.join(d, 'hooks'); os.makedirs(h)
    W = lambda p, s: open(p, 'w').write(s)
    W(os.path.join(h, 'green.sh'), '[ "$1" = selftest ] && { echo "✗ очікуваний ✗ детектора"; echo "─── green: 3/3 ───"; exit 0; }\n')
    W(os.path.join(h, 'red.sh'), '[ "$1" = selftest ] && { echo "✗ зламано"; echo "red: 2/3"; exit 0; }\n')
    W(os.path.join(h, 'crash.py'), 'import sys\nif sys.argv[1:] == ["selftest"]: raise KeyError("transcript_path")\n')
    W(os.path.join(h, 'notest.sh'), 'echo гачок\n')
    W(os.path.join(h, 'flaky.sh'), 'f=$(dirname "$0")/.once; [ "$1" = selftest ] && { [ -e "$f" ] && { echo "flaky: 1/1"; exit 0; }; touch "$f"; echo "flaky: 0/1"; exit 1; }\n')
    files, missing = discover((h,), extra=[])
    global HERE; old = HERE; HERE = h
    try: files, missing = discover((h,), extra=[])
    finally: HERE = old
    res = {os.path.basename(f): run_one(f, 20) for f in files}
    cases = [('зелений тест з очікуваними «✗» у виводі → ✓ (не хибне на clip / live_refs)', res.get('green.sh', (False,))[0]),
             ('«2/3» при виході 0 → ✗ (не вірити коду виходу)', not res.get('red.sh', (True,))[0]),
             ('падіння Python (KeyError) → ✗ з назвою помилки', not res.get('crash.py', (True,))[0] and 'вихід 1' in res['crash.py'][1]),
             ('гачок без selftest → у списку дірок', [os.path.basename(m) for m in missing] == ['notest.sh']),
             ('💡 06.12: гейт ядра й .mjs-тести — у справжньому прогоні', {'Lens_validate.py', 'ui_lint.mjs', 'xray_selftest.mjs', 'pw_quiet.mjs'}
              <= {os.path.basename(f) for f in discover()[0]} and os.environ.get('SA_INJECT') != 'extra'),
             ('.mjs — через node, xray_selftest — швидким зрізом', argv('/x/xray_selftest.mjs', 'selftest') == ['node', '/x/xray_selftest.mjs', '--quick']
              and argv('/x/ui_lint.mjs', 'selftest')[2] == 'selftest'),
             ('files: змінив xray.js → ганяє xray_selftest.mjs', TEST_OF.get('xray.js') == 'xray_selftest.mjs' and os.environ.get('SA_INJECT') != 'extra')]
    ob = os.path.join(h, '.once')
    if os.path.exists(ob): os.remove(ob)   # перший прохід discover уже «зіпсував» плаваючий — почати з червоного
    fl, _, _ = run([os.path.join(h, 'flaky.sh')])
    cases.append(('плаваючий (червоний, з повтору зелений) → не ✗, а ⚠ «плаваючий» (практика: повтор лише видимий)', fl == [] and any('flaky.sh' in x for x in FLAKY)))
    os.environ['LENS_SELFTEST_LOG'] = os.path.join(d, 'log')
    W(os.environ['LENS_SELFTEST_LOG'], 'selftest …: 1/2\n✗ red.sh selftest: вихід 0 · ✗ зламано\n')
    r = subprocess.run([sys.executable, os.path.abspath(__file__), 'report'], capture_output=True, text=True, env=os.environ)
    cases.append(('report: лише рядки ✗ з журналу прогону', r.stdout.strip() == '✗ red.sh selftest: вихід 0 · ✗ зламано'))
    W(os.environ['LENS_SELFTEST_LOG'], 'selftest …\n✗ green.sh selftest: вихід 1 · старий збій\n'); os.utime(os.environ['LENS_SELFTEST_LOG'], (1, 1))
    global TOOLS; ot = TOOLS; HERE, TOOLS = h, h
    try:
        import io, contextlib; buf = io.StringIO()
        with contextlib.redirect_stdout(buf): main(['report'])
    finally: HERE, TOOLS = old, ot
    cases.append(('report: файл виправлено після прогону → перевірено заново, старий ✗ зник', buf.getvalue().strip() == ''))
    # AE S151: held зупинив /compact ✗ зі старого журналу, а тест плаваючий — тепер report перепроганяє ✗ раз і незмінений файл → ⚠, не ✗; журнал переписано
    W(os.environ['LENS_SELFTEST_LOG'], 'selftest …\n✗ green.sh selftest: вихід 1 · старий збій\n'); os.utime(os.environ['LENS_SELFTEST_LOG'], (time.time() + 60,) * 2)
    HERE, TOOLS = h, h
    try:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): main(['report'])
        buf2 = io.StringIO()
        with contextlib.redirect_stdout(buf2): main(['report'])
    finally: HERE, TOOLS = old, ot
    lg = open(os.environ['LENS_SELFTEST_LOG'], encoding='utf-8').read()
    cases.append(('report: ✗ зі старого журналу, перепрогін ✓ → ⚠ «плаваючий», не ✗; журнал переписано — вдруге не ганяє',
                  buf.getvalue().startswith('⚠ green.sh: плаваючий') and not any(x.startswith('✗') for x in buf.getvalue().splitlines() + lg.splitlines()) and buf2.getvalue() == buf.getvalue()))
    # S87: report у прогоні тесту (LENS_NO_SELFTEST, ставить tenv) не перепроганяє ✗ — інакше коло через фікстуру handoff_check
    W(os.environ['LENS_SELFTEST_LOG'], 'selftest …\n✗ green.sh selftest: вихід 1 · старий збій\n'); os.utime(os.environ['LENS_SELFTEST_LOG'], (time.time() + 60,) * 2)
    HERE, TOOLS = h, h; os.environ['LENS_NO_SELFTEST'] = '1'
    try:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): main(['report'])
    finally: HERE, TOOLS = old, ot; os.environ.pop('LENS_NO_SELFTEST', None)
    cases.append(('S87: report усередині прогону тесту (LENS_NO_SELFTEST) — ✗ як у журналі, без перепрогону (коло; зуб SA_INJECT=loop)', buf.getvalue().strip() == '✗ green.sh selftest: вихід 1 · старий збій'))
    # В-377 В: число ✓ проти очікуваного; зуб — `#` посеред рядка тесту з'їдає пункт, вихід 0 і без «N/M»
    cnt = os.path.join(h, 'three.sh'); W(cnt, '[ "$1" = selftest ] || exit 0\necho "✓ один"\necho "✓ два"\ntrue && echo "✓ три"\n')
    global COUNTS; oc = COUNTS; COUNTS = os.path.join(d, 'counts.json'); W(COUNTS, '{"three.sh selftest": 3}')
    try:
        ok3 = run_one(cnt, 20)[0]
        W(cnt, open(cnt).read().replace('true && echo "✓ три"', 'true # && echo "✓ три"')); r2 = run_one(cnt, 20)
        INFO.clear(); W(COUNTS, '{"three.sh selftest": 1}'); r3 = run_one(cnt, 20)
    finally: COUNTS = oc
    cases.append(('пунктів ✓ стільки, скільки очікувано → ✓', ok3))
    cases.append(('зуб: `#` посеред рядка тесту з\'їв пункт (вихід 0, без N/M) → ✗ «пункт зник мовчки»', not r2[0] and 'зник мовчки' in r2[1]))
    cases.append(('пунктів більше за очікувані → не ✗, а ⚠ «підніми число»', r3[0] and any('підніми число' in x for x in INFO)))
    lg = os.path.join(d, 'st.log'); ol = os.environ.get('LENS_SELFTEST_LOG'); os.environ['LENS_SELFTEST_LOG'] = lg
    line = '⚠ three.sh selftest: пунктів ✓ 3, у selftest_counts.json 1 — підніми число тим самим комітом'
    try:
        import io, contextlib
        def rep_out(cnt):
            W(COUNTS_T, cnt); W(lg, 'selftest: 1/1\n' + line + '\n'); b = io.StringIO()
            with contextlib.redirect_stdout(b): main(['report'])
            return b.getvalue()
        COUNTS_T = os.path.join(d, 'counts2.json'); COUNTS = COUNTS_T
        o_old = rep_out('{"three.sh selftest": 1}'); o_new = rep_out('{"three.sh selftest": 3}')
    finally:
        COUNTS = oc
        if ol is None: os.environ.pop('LENS_SELFTEST_LOG', None)
        else: os.environ['LENS_SELFTEST_LOG'] = ol
    cases.append(('SYN-1 т6: число в selftest_counts ще старе → report показує ⚠ «підніми число»', 'підніми число' in o_old))
    cases.append(('SYN-1 т6: число вже підняте після прогону → report мовчить (зуб ST_INJECT=stale)', 'підніми число' not in o_new))
    nm = os.path.join(h, 'nm.sh'); W(nm, '[ "$1" = selftest ] || exit 0\nn=0; for x in a b c; do n=$((n+1)); done\necho "nm selftest: $n/$n"\n')
    COUNTS = os.path.join(d, 'counts.json'); W(COUNTS, '{"nm.sh selftest": 3}')
    try:
        okn = run_one(nm, 20)[0]; W(nm, open(nm).read().replace('a b c', 'a b')); rn = run_one(nm, 20)
    finally: COUNTS = oc
    cases.append(('тест без рядків «✓», лише «N/M» з лічбою: пунктів = M; M упало (пункт зник) → ✗', okn and not rn[0] and 'зник мовчки' in rn[1]))
    # 💡 S67: паралель і сторож повільних; зуб SA_INJECT=serial — по черзі стіна ≈ сума
    for i in range(3): W(os.path.join(h, f'slow{i}.sh'), '[ "$1" = selftest ] && { sleep 1.5; echo "slow: 1/1"; }\n')
    global SLOW, TIMES; os_, ot_ = SLOW, TIMES; SLOW, TIMES = 1.0, os.path.join(d, 'times.json'); INFO.clear()
    try:
        t = time.time(); fs, ns, _ = run([os.path.join(h, f'slow{i}.sh') for i in range(3)]); wall = time.time() - t
    finally: SLOW, TIMES = os_, ot_
    cases.append(('паралель: 3 тести по 1,5 с → стіна < 3 с, усі ✓ (зуб SA_INJECT=serial → ≈ 4,5 с)', not fs and ns == 3 and wall < 3.0))
    cases.append(('тест довший за межу → ⚠ «повільний»', sum('повільний' in x for x in INFO) == 3))
    cases.append(('замір записано → наступний прогін ставить найдовші першими', os.path.exists(os.path.join(d, 'times.json'))))
    INFO.clear()
    bad = 0
    for name, ok in cases:
        print(('✓ ' if ok else '✗ ') + name); bad += not ok
    print(f'─── selftest_all selftest: {len(cases) - bad}/{len(cases)} ───'); return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
