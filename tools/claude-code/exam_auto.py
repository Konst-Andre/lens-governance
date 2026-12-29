#!/usr/bin/env python3
# живе доки: ревізія має іспит нового агента (handoff_exam.py). Бриф — kernel/Lens_EXAM-3_brief.md, кроки 4 і 6 (Konst 29.12.2026: «щоб… допоможе, а не нашкодить»).
# Навіщо: іспит — остання перевірка перед стисненням чи переїздом — запускав агент руками, уже на порозі, коли місця мало; забув — печатка ⚠.
#   Тепер (крок 4) за LEAD токенів до порога ревізії гачок ctx_watch.py сам запускає його фоном на чистому HEAD, а (крок 6) гачок Stop не дає
#   закінчити хід, доки іспит іде, не має вироку чи щось зупиняє. Збій фону — рядок «✗ … не вдався», ніколи не «✓».
# Коли що: мітки ще нема → повний іспит; повний «зупиняє 0» і правки лише дрібні → дельта; правлено зупиняльне після «зупиняє N» → ще повний (стеля трьох
#   кіл — handoff_exam.capped). Після «зупиняє 0» зупиняльне місце змінила сама робота → сам не запускає: повтор — на ревізії, руками.
# Не запускає: незакомічене · незапушене · ліміт на порозі (ctx_watch.limit_warn) · той самий HEAD удруге · LENS_EXAM_AUTO=off.
# Світ (29.12.2026): гачок з asyncRewake мав би будити агента сам, але блокував старт замість фону (claudeissues.com/issue/89960) — тому свій фоновий процес
#   і `wait`; продовження за stop_hook_active пропускаємо, інакше вічне коло (s-hiraoku.github.io/claude-harnesses/hook-hardening).
# Виклик:  exam_auto.py state  ·  wait [с]  — дочекатись фону і вивести підсумок (Bash з timeout 600000)  ·  stop < hook.json (диспетчер)  ·  selftest
#   Гачок: ctx_watch.hook → tick(). Зуби: AUTO_INJECT=silent (збій видає за готово) · dirty (запускає на незакоміченому) · noblock (Stop мовчить).
import json, os, re, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
LEAD = 40_000      # токенів до порога ревізії: іспит удвох ≈ 6 хв (лінійка 29.12: 370–400 с), вирок і правки — ще ≈ 20 тис.
STALE = 1500       # с: довше фон не живе (Haiku + Sol, кожна зі стелею 900 с — разом рідко > 10 хв)
BLOCKS = 3         # скільки разів Stop зупиняє на одному стані; далі пускає — печатка однаково ⚠
INJ = lambda x: os.environ.get('AUTO_INJECT') == x

def _hx():
    import handoff_exam; return handoff_exam
def path():
    import handoff_check as hc; return os.path.join(os.environ.get('LENS_MARK_DIR') or '/tmp', f'lens-exam-auto-{hc.sid()}.json')
def job():
    try: return json.load(open(path(), encoding='utf-8'))
    except (OSError, ValueError): return None
def save(j):
    t = path() + '.tmp'; json.dump(j, open(t, 'w', encoding='utf-8'), ensure_ascii=False); os.replace(t, path())

def phase(j):
    """→ 'йде' | 'готово' | 'збій: чому' — за кодом виходу у файлі, не за словами лога."""
    try: code = open(j['log'] + '.code').read().strip()
    except OSError: code = None
    if code is None:
        try: live = open(f"/proc/{j['pid']}/stat").read().rsplit(')', 1)[1].split()[0] != 'Z'
        except (OSError, IndexError): live = False
        if live and time.time() - j['t'] < STALE: return 'йде'
        code = 'довше за ' + str(STALE // 60) + ' хв' if live else 'процес зник'
    if code == '0' or INJ('silent'): return 'готово'
    return f'збій: код {code}' if code.isdigit() else f'збій: {code}'

def tail(j):
    try: L = [l.strip() for l in open(j['log'], encoding='utf-8', errors='replace') if l.strip()]
    except OSError: return ''
    return next((l for l in reversed(L) if re.match(r'(іспит|дельта)', l)), L[-1] if L else '')[:300]

def clean(rs):
    """Іспит читає HEAD: незакомічене чи незапушене зробило б його застарілим ще до кінця. → '' або чому не зараз."""
    import handoff_check as hc
    if INJ('dirty'): return ''
    for r in rs:
        n = os.path.basename(r)
        if hc.git(r, 'status', '--porcelain'): return f'{n}: незакомічене'
        if hc.git(r, 'rev-parse', '--abbrev-ref', '@{u}') and hc.git(r, 'rev-list', '--count', '@{u}..HEAD') != '0': return f'{n}: незапушене'
    return ''

def need(rs):
    """→ 'run' | 'delta' | '' — що складати на цьому HEAD."""
    hx = _hx(); import handoff_check as hc, exam_stop as es
    if hx.state(rs)[0]: return ''
    h, st = hx.settled('')
    if h is None: return 'run'
    if st is None: return ''   # вироку ще нема — спершу суд
    if st: return '' if hx.capped() else 'run'
    now = hc.heads(rs); a, b = dict(zip(rs, h.split(' '))), dict(zip(rs, now.split(' ')))
    if len(h.split(' ')) != len(rs): return ''
    live, nx = es.ctx(rs, b, hx.summ)
    return '' if es.small(rs, a, b, live, nx) else 'delta'

def start(kind, rs, root):
    import handoff_check as hc
    log = path()[:-5] + f'-{int(time.time())}.log'; cmd = os.environ.get('LENS_EXAM_AUTO_CMD') or f'"{sys.executable}" "{HERE}/handoff_exam.py" {kind} "{root}"'
    p = subprocess.Popen(['bash', '-c', f'( {cmd} ) > "{log}" 2>&1; echo $? > "{log}.code"'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    j = dict(kind=kind, t=time.time(), heads=hc.heads(rs), log=log, pid=p.pid, told=False, blocks=0); save(j); return j

WHAT = {'run': 'повний іспит нового агента (Haiku medium, тоді Sol — якщо ще не складала; ≈ 6 хв)', 'delta': 'дельта-іспит дрібних правок (Haiku medium, ≈ 2 хв)'}
CMD = 'python3 <ядро>/tools/claude-code/exam_auto.py wait'
def result(j):
    p = phase(j)
    if p.startswith('збій'): return f"✗ іспит у фоні не вдався ({p[6:]}): {tail(j) or 'лог порожній'} · лог {j['log']} — це НЕ «✓»: запусти руками `handoff_exam.py {j['kind']}` або скажи Konst рядком «іспит не вдався — чому»"
    return f"ⓘ іспит у фоні закінчив: {tail(j)} · відповіді — {j['log']} → звір кожен пункт із репо, вирок `handoff_exam.py verdict <файл>{' --delta' if j['kind'] == 'delta' else ''}`, виправ, коміт і push"

def tick(ctx, r, lim_warn=None, root=None):
    """Кличе ctx_watch на кожному інструменті: → рядок агентові або ''. Дешево, доки до порога далеко й фону нема."""
    if os.environ.get('LENS_EXAM_AUTO') == 'off': return ''
    j = job()
    if j and not j.get('told'):
        if phase(j) == 'йде': return ''
        j['told'] = True; save(j); return result(j)
    if ctx < r - LEAD: return ''
    import handoff_check as hc
    root = root or os.environ.get('LENS_ROOT') or '/home/user'; rs = hc.session_repos(root)
    if not rs or not _hx().subject(rs) or (j and j['heads'] == hc.heads(rs)) or clean(rs): return ''
    if lim_warn:
        if j and j.get('lim'): return ''
        save(dict(kind='', t=time.time(), heads='', log='', pid=0, told=True, blocks=0, lim=True)); return 'ⓘ іспит у фоні не запускаю: ліміт на порозі — скажи Konst рядком'
    k = need(rs)
    if not k: return ''
    j = start(k, rs, root)
    return (f"ⓘ іспит запущено фоном сам: {WHAT[k]}, до порога ревізії {max(0, r - ctx) // 1000} тис. (EXAM-3 крок 4). Модель і навіщо — назви у звіті. Працюй далі; "
            f"перед кінцем ходу — `{CMD}` (Bash, timeout 600000), тоді вирок і правки")

def konst_free(tp):
    """Обхід — лише слово Konst «без іспиту» в його останньому повідомленні, не слова агента."""
    last = ''
    try:
        for l in open(os.path.expanduser(tp), encoding='utf-8'):
            try: d = json.loads(l)
            except ValueError: continue
            if d.get('type') != 'user' or d.get('isMeta') or d.get('isSidechain'): continue
            c = (d.get('message') or {}).get('content')
            if isinstance(c, list): c = '\n'.join(x.get('text', '') for x in c if x.get('type') == 'text')
            if c and c.strip() and not c.lstrip().startswith(('<', '[SYSTEM')): last = c
    except OSError: return False
    return bool(re.search(r'без\s+іспит', last, re.I))

HONEST = re.compile(r'іспит[^\n]{0,60}(?:не вдався|не завершено|ще йде|не складено)|стеля іспиту', re.I)
def stop(d, root=None):
    """→ JSON block або ''."""
    j = job()
    if not j or j.get('lim') or INJ('noblock') or os.environ.get('LENS_EXAM_AUTO') == 'off': return ''
    hx = _hx(); import handoff_check as hc
    rs = hc.session_repos(root or os.environ.get('LENS_ROOT') or '/home/user'); p = phase(j); why = ''
    if p == 'йде': why = f'іспит у фоні ще йде — `{CMD}` (Bash, timeout 600000), тоді вирок і правки'
    elif p.startswith('збій'): why = result(j)
    else:
        if j['kind'] == 'delta': os.environ['LENS_EXAM_WHO'] = 'delta'
        try: h, st = hx.settled('delta' if j['kind'] == 'delta' else '')
        finally: j['kind'] == 'delta' and os.environ.pop('LENS_EXAM_WHO', None)
        if st is None: why = 'іспит складено, вироку нема — ' + result(j)
        elif st: why = hx.capped() + ' — рядком Konst у «Від тебе»' if hx.capped() else f"іспит зупиняє {st}: виправ → коміт → push → `handoff_exam.py run` (лог {j['log']})"
    if not why or konst_free(d.get('transcript_path') or ''): return ''
    txt = d.get('turn_text') or d.get('last_assistant_message') or ''
    if HONEST.search(txt) and (d.get('stop_hook_active') or p != 'йде'): return ''   # рядок для Konst є; поки йде — спершу дочекатись
    if not os.environ.get('LENS_DRAFT'):
        if j.get('blocks', 0) >= BLOCKS: return ''
        j['blocks'] = j.get('blocks', 0) + 1; save(j)
    return json.dumps({'decision': 'block', 'reason': f'Іспит (EXAM-3 крок 6): {why}. Не виходить — рядок у звіті «іспит не завершено — чому»; обхід — лише слово Konst «без іспиту».'}, ensure_ascii=False)

def wait(sec=570):
    j = job()
    if not j or not j.get('log'): return 'іспиту у фоні нема', 0
    t = time.time()
    while phase(j) == 'йде' and time.time() - t < sec: time.sleep(min(2, sec))
    if phase(j) == 'йде': return f'іспит ще йде ({int(time.time() - j["t"])} с) — `{CMD}` ще раз', 3
    j['told'] = True; save(j); body = open(j['log'], encoding='utf-8', errors='replace').read()[-12000:] if os.path.exists(j['log']) else ''
    return body + '\n' + result(j), 0 if phase(j) == 'готово' else 1

def selftest():
    bad = total = 0
    def case(n, ok):
        nonlocal bad, total; total += 1; bad += not ok; print(('✓ ' if ok else '✗ ') + n)
    keep = dict(os.environ); D = tempfile.mkdtemp(); W = os.path.join(D, 'w'); R = os.path.join(W, 'svitlo'); os.makedirs(R + '/docs/summary')
    g = lambda *a: subprocess.run(['git', '-C', R, '-c', 'user.name=t', '-c', 'user.email=t@t', *a], capture_output=True, text=True)
    put = lambda p, t: open(os.path.join(R, p), 'w', encoding='utf-8').write(t)
    subprocess.run(['git', 'init', '-q', R]); put('docs/summary/S_SUMMARY_2912_s1.md', '# S1\n\n## §0 ВІДКРИТЕ\n\n**НАСТУПНИЙ КРОК** — `UI-1`.\n\n## §1 Журнал\n\nрядок\n'); put('docs/README.md', '# Довідка\n\nстаре\n'); g('add', '-A'); g('commit', '-qm', 'c1')
    import handoff_check as hc
    os.environ.update(LENS_ROOT=W, LENS_MARK_DIR=D, LENS_EXAM_MARK=D + '/exam.md', LENS_EXAM_DUO='off', CLAUDE_CODE_SESSION_ID='AUTOTEST', LENS_EXAM_AUTO_CMD=f'while [ ! -e {D}/go ]; do sleep .05; done; echo "іспит svitlo · незрозуміло 0"')
    for k in ('LENS_EXAM_AUTO', 'LENS_DRAFT', 'LENS_EXAM_WHO'): os.environ.pop(k, None)
    tr = D + '/t.jsonl'; say = lambda t: open(tr, 'w', encoding='utf-8').write(json.dumps({'type': 'user', 'message': {'content': t}}) + '\n'); say('роби')
    S = lambda msg='готово', act=False: stop(dict(transcript_path=tr, last_assistant_message=msg, stop_hook_active=act))
    go = lambda: (open(D + '/go', 'w').close(), [time.sleep(.05) for _ in range(100) if phase(job()) == 'йде'])
    def reset():
        for f in ('/go',): os.path.exists(D + f) and os.remove(D + f)
        os.path.exists(path()) and os.remove(path())
    mark = lambda k, v=None, head=None: open(D + '/exam.md', 'w', encoding='utf-8').write(f"{head or hc.heads([R])}\nіспит · незрозуміло {k}\n{{}}\n\n## 6\n" + (f"\n<!--VERDICT-->\n{json.dumps(dict(head=head or hc.heads([R]), k=k, real=v, stop=v, minor=[], stops=[]))}\n" if v is not None else ''))
    try:
        case('далеко від порога → тиша, фону нема', tick(200_000, 315_000) == '' and job() is None)
        case('фону нема → Stop мовчить', S() == '')
        put('new.txt', 'x'); case('незакомічене → не запускає (зуб dirty)', tick(276_000, 315_000) == '' and job() is None); os.remove(R + '/new.txt')
        case('ліміт на порозі → не запускає, каже раз', 'ліміт' in tick(276_000, 315_000, '⚠ ліміт') and tick(276_000, 315_000, '⚠ ліміт') == ''); reset()
        t = tick(276_000, 315_000); case('за 40 тис. до порога, чистий HEAD → запущено фоном, названо моделі', 'запущено фоном' in t and 'Haiku' in t and phase(job()) == 'йде')
        case('той самий HEAD удруге → тиша', tick(280_000, 315_000) == '')
        case('Stop, поки йде → block із `wait`; рядок «ще йде» з першого разу не рятує', 'exam_auto.py wait' in S() and 'block' in S('іспит ще йде'))
        case('продовження з рядком для Konst → пускає', S('іспит ще йде — дам вирок наступним ходом', True) == '')
        say('без іспиту сьогодні'); case('слово Konst «без іспиту» → пускає', S() == ''); say('роби'); case('те саме словом агента → не пускає', 'block' in S('роблю без іспиту'))
        case(f'після {BLOCKS} зупинок на одному стані → пускає (не вічне коло)', S() == '')
        go(); case('закінчив → підсумок рівно раз', 'закінчив: іспит svitlo' in tick(281_000, 315_000) and tick(282_000, 315_000) == '')
        j = job(); j['blocks'] = 0; save(j); mark(2); case('складено без вироку → block', 'вироку нема' in S())
        mark(2, 2); case('зупиняє 2 → block', 'зупиняє 2' in S())
        mark(2, 0); case('зупиняє 0 → пускає', S() == '')
        h1 = hc.heads([R]); put('docs/README.md', '# Довідка\n\nстаре, уточнено\n'); g('commit', '-qam', 'c2'); os.remove(D + '/go')
        t = tick(290_000, 315_000); case('«зупиняє 0» і дрібна правка → дельта, не повний', 'дельта-іспит' in t and job()['kind'] == 'delta')
        reset(); mark(2, 0, h1); put('docs/summary/S_SUMMARY_2912_s1.md', '# S1\n\n## §0 ВІДКРИТЕ\n\n**НАСТУПНИЙ КРОК** — `UI-2`.\n\n## §1 Журнал\n\nрядок\n'); g('commit', '-qam', 'c3')
        case('після «зупиняє 0» робота змінила §0 → сам не запускає', tick(290_000, 315_000) == '' and job() is None)
        reset(); os.remove(D + '/exam.md'); os.environ['LENS_EXAM_AUTO_CMD'] = 'echo "вхід не вдався"; exit 1'; tick(290_000, 315_000); go()
        t = tick(291_000, 315_000); case('збій фону → «✗ … не вдався» з причиною, не «закінчив» (зуб silent)', t.startswith('✗') and 'вхід не вдався' in t)
        case('збій → Stop зупиняє; рядок «іспит не вдався» у звіті → пускає', 'не вдався' in S() and S('іспит не вдався — вхід, складу руками') == '')
        j = job(); os.remove(j['log'] + '.code'); j['pid'] = 999_999_9; save(j); case('процес зник без коду → збій', phase(j) == 'збій: процес зник')
        out, code = wait(1); case('wait на збої → код 1', code == 1 and 'не вдався' in out)
        ev = json.dumps(dict(hook_event_name='Stop', session_id='AUTOTEST', transcript_path=tr, last_assistant_message='готово', stop_hook_active=False))
        r = subprocess.run(['bash', HERE + '/hooks/lens-hooks.sh', 'Stop'], input=ev, capture_output=True, text=True, env=dict(os.environ, HOME=D)).stdout
        case('диспетчер Stop справді кличе цей суд', 'EXAM-3 крок 6' in r)
        sys.path.insert(0, HERE + '/hooks'); import ctx_watch as cw; reset(); os.environ['LENS_EXAM_AUTO_CMD'] = 'true'; now = time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())
        open(tr, 'w').write(json.dumps({'type': 'assistant', 'timestamp': now, 'message': {'usage': {'input_tokens': 300_000}, 'content': []}}) + '\n')
        os.environ.update(CLAUDE_CODE_AUTO_COMPACT_WINDOW='450000', CLAUDE_AUTOCOMPACT_PCT_OVERRIDE='92')
        o = cw.hook(dict(hook_event_name='PostToolUse', transcript_path=tr, tool_input={'command': 'ls'})); case('гачок ctx_watch справді запускає його на будь-якому інструменті', 'запущено фоном' in (o or ''))
        os.environ['LENS_EXAM_AUTO'] = 'off'; reset(); case('LENS_EXAM_AUTO=off → тиша', tick(300_000, 315_000) == '' and job() is None)
    finally: os.environ.clear(); os.environ.update(keep); subprocess.run(['rm', '-rf', D])
    print(f'selftest exam_auto: {total - bad}/{total}'); return 1 if bad else 0

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['selftest']: sys.exit(selftest())
    if a[:1] == ['wait']: o, c = wait(float(a[1]) if len(a) > 1 else 570); print(o); sys.exit(c)
    if a[:1] == ['stop']:
        try: print(stop(json.load(sys.stdin)), end='')
        except Exception as e: print(f'exam_auto stop: {e!r}', file=sys.stderr)
        sys.exit(0)
    if a[:1] == ['state']: j = job(); print('іспиту у фоні нема' if not j else f"{j['kind']} · {phase(j) if j.get('log') else '—'} · {tail(j)}"); sys.exit(0)
    print('exam_auto.py state | wait [с] | stop | selftest'); sys.exit(2)
