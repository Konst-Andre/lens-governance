#!/usr/bin/env python3
# живе доки: ревізія має іспит нового агента (handoff_exam.py). Бриф — archive/summaries/Lens_gov/Lens_kernel_BRIEF_EXAM-3_closed.md, кроки 4 і 6 (Konst 29.12.2026: «щоб… допоможе, а не нашкодить»).
# Навіщо: іспит — остання перевірка перед стисненням чи переїздом — запускав агент руками, уже на порозі, коли місця мало; забув — печатка ⚠.
#   Тепер (крок 4) за LEAD токенів до порога ревізії гачок ctx_watch.py сам запускає його фоном на чистому HEAD, а (крок 6) гачок Stop не дає
#   закінчити хід, доки іспит іде, не має вироку чи щось зупиняє. Збій фону — рядок «✗ … не вдався», ніколи не «✓».
# Коли що: мітки ще нема → повний іспит; повний «зупиняє 0» і правки лише дрібні → дельта; правлено зупиняльне після «зупиняє N» → ще повний (стеля трьох
#   кіл — handoff_exam.capped). Після «зупиняє 0» зупиняльне місце змінила сама робота → сам не запускає: повтор — на ревізії, руками.
# Не запускає: незакомічене · незапушене · ліміт на порозі (ctx_watch.limit_warn) · той самий HEAD удруге · LENS_EXAM_AUTO=0 (чи off) · виклик субагента.
# Світ (29.12.2026): гачок з asyncRewake мав би будити агента сам, але блокував старт замість фону (claudeissues.com/issue/89960) — тому свій фоновий процес
#   (сесія — зі входу гачка, документоване джерело: code.claude.com/docs/en/hooks; прапорцю stop_hook_active самому не віримо — github.com/anthropics/claude-code/issues/54360 — лічба BLOCKS своя)
#   і `wait`; продовження пускаємо лише з рядком для Konst чи після BLOCKS зупинок, інакше вічне коло (s-hiraoku.github.io/claude-harnesses/hook-hardening).
# Виклик:  exam_auto.py state  ·  wait [с]  — дочекатись фону і вивести підсумок (Bash з timeout 600000)  ·  stop < hook.json (диспетчер)  ·  selftest
#   Хто кличе: ctx_watch.hook → tick() (кожен інструмент, повідомлення, старт після стиснення) · диспетчер Stop і чернетка `report` → stop() · start_facts.py → adopt().
#   Зуби: AUTO_INJECT=silent (збій видає за готово) · dirty (запускає на незакоміченому) · noblock (Stop мовчить) · envsid (сесія — зі змінної, не зі входу) ·
#   oldsol (старий вирок Sol — вічний борг) · hidden (звіт без підрозділу «Ревізія та іспит») · mute (стеля чи «чистий, але змінилось» — мовчки) ·
#   peek (EXAM-3 крок 8: відповідь видно до «рук»).
# Наосліп (крок 8): доки агент не здав руки (`handoff_exam.py sheet` → `hand`), рядки фону й `wait` не несуть ні пунктів, ні кількості, ні шляху лога.
# Аудит 29.12.2026: Sonnet 5.6 high — 17 вад, усі взято (reviews/audit/2026-12-29_exam-auto-sonnet.md); Sol high — 22, відхилено 2; Haiku 5.5 medium після правок — ще 7, відхилено 3 (вироки — у звітах, там само). Суд — за handoff_exam.state (усі моделі, поточний HEAD), не за однією міткою.
import json, os, re, shlex, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
LEAD = 40_000      # токенів до порога ревізії: іспит удвох ≈ 6 хв (лінійка 29.12: 370–400 с), вирок і правки — ще ≈ 20 тис.
STALE = 2000       # с: Haiku і Sol по черзі, кожна зі стелею 900 с
WAITED = 300       # с чекання у `wait`, після яких «іспит ще йде» — чесний рядок
BLOCKS = 3         # скільки разів Stop зупиняє на одному стані; далі пускає — печатка однаково ⚠
INJ = lambda x: os.environ.get('AUTO_INJECT') == x
OFF = lambda: os.environ.get('LENS_EXAM_AUTO') in ('0', 'off')

def _hx():
    import handoff_exam; return handoff_exam
def use(sid):
    """Гачок знає сесію зі свого входу, а не зі змінної: дитячий `claude -p` успадковує змінну батька й судив би чужий іспит (Sol №4)."""
    if sid and not INJ('envsid'): os.environ['CLAUDE_CODE_SESSION_ID'] = sid
def path():
    import handoff_check as hc; return os.path.join(os.environ.get('LENS_MARK_DIR') or '/tmp', f'lens-exam-auto-{hc.sid()}.json')
def job():
    try: j = json.load(open(path(), encoding='utf-8'))
    except OSError: return None
    except ValueError: j = {}
    return j if isinstance(j, dict) and {'kind', 't', 'heads', 'log', 'pid'} <= set(j) else dict(kind='run', t=0, heads='', log=path() + '.зіпсовано', pid=0, told=False)   # Sol №12: зіпсований стан — видимий збій, не тиша
def save(j):
    t = f'{path()}.{os.getpid()}.tmp'; json.dump(j, open(t, 'w', encoding='utf-8'), ensure_ascii=False); os.replace(t, path())

def phase(j):
    """→ 'йде' | 'готово' | 'збій: чому' — за кодом виходу у файлі, не за словами лога."""
    def rc():
        try: return open(j['log'] + '.code').read().strip() or None
        except OSError: return None
    code = rc()
    if code is None:
        try: live = open(f"/proc/{j['pid']}/stat").read().rsplit(')', 1)[1].split()[0] != 'Z'
        except (OSError, IndexError): live = False
        if live and time.time() - j['t'] < STALE: return 'йде'
        if live:   # Sol №20: строк — кінець і для процесу, інакше пізній «0» перетворив би збій на успіх
            try: os.killpg(j['pid'], 15)
            except (OSError, ProcessLookupError): pass
            open(j['log'] + '.code', 'w').write('124')
        code = 'довше за ' + str(STALE // 60) + ' хв' if live else rc() or 'процес зник'   # перечитуємо: процес міг скінчитись між двома читаннями
    if j.get('start') and code == '0' and not lines(j)[:1]: return 'збій: порожній вивід'
    if code == '0' and any('неповний' in l for l in lines(j)) and not INJ('silent'): return 'збій: модель не дала всіх блоків'   # Sol №8
    if code == '0' or INJ('silent'): return 'готово'
    return f'збій: код {code}' if code.isdigit() else f'збій: {code}'

def lines(j):
    try: L = [l.strip() for l in open(j['log'], encoding='utf-8', errors='replace') if l.strip()]
    except OSError: return []
    return [l[:300] for l in L if re.match(r'(іспит|дельта-іспит) .*(незрозуміло|неповний|недоступна)|дельта:', l)] or L[-1:]
def tail(j): return ' ‖ '.join(lines(j))

def clean(rs):
    """Іспит читає HEAD: незакомічене чи незапушене зробило б його застарілим ще до кінця. → '' або чому не зараз."""
    import handoff_check as hc
    if INJ('dirty'): return ''
    for r in rs:
        n = os.path.basename(r)
        if not hc.git(r, 'rev-parse', 'HEAD'): return f'{n}: git не відповів'   # Sol №7
        if hc.git(r, 'status', '--porcelain'): return f'{n}: незакомічене'
        if hc.git(r, 'remote') and hc.git(r, 'rev-list', '--count', 'HEAD', '--not', '--remotes') != '0': return f'{n}: незапушене'
    return ''

def marks():
    """{модель: (HEAD мітки, зупиняє | None — вироку нема, чи повна)}; '' — основна. Недоступна й діагностична мітки не судяться."""
    hx = _hx(); out = {}; w0 = os.environ.get('LENS_EXAM_WHO')
    try:
        for name in dict.fromkeys(('', hx.DUO, hx.SPARE)):
            h, st = hx.settled(name)
            if h is None: continue
            os.environ['LENS_EXAM_WHO'] = name; t = open(hx.mark_path(), encoding='utf-8').read().split('\n'); mm = hx._meta(t)
            if name and (mm.get('unavailable') or mm.get('live')): continue
            out[name] = (h, st, 'незрозуміло' in (t[1] if len(t) > 1 else '') and not mm.get('live'))
    finally: os.environ.pop('LENS_EXAM_WHO', None) if w0 is None else os.environ.update(LENS_EXAM_WHO=w0)
    return out

def fresh(m, rs):
    """Мітки без застарілих боргів: Sol складає раз на переїзд, і її «зупиняло 4» закрив пізніший повний іспит Haiku із «зупиняє 0» — інакше кожна
    дрібна правка до кінця сесії тягла б повний іспит замість дельти (живий випадок 29.12.2026). Знімає лише чистий пізніший вирок
    (так само dismiss-stale-reviews, tessl.io jbaruch/coding-policy, 29.12.2026); без вироку — борг лишається. Зуб: AUTO_INJECT=oldsol."""
    if '' not in m or m[''][1] != 0 or not m[''][2] or INJ('oldsol'): return m
    H = m[''][0].split(' ')
    def older(h):
        x = h.split(' ')
        anc = lambda r, a, b: subprocess.run(['git', '-C', r, 'merge-base', '--is-ancestor', a, b], capture_output=True).returncode == 0
        if h == m[''][0] or len(H) != len(rs): return False
        if len(x) == len(H): return all(anc(r, a, b) for r, a, b in zip(rs, x, H))
        # репо додали посеред сесії: стара мітка коротша, місця не збігаються — кожен її sha шукаємо в будь-якому репо (Світло УЗ S31, 01.01.2027: terra зі старту лишалась боргом назавжди)
        return len(x) < len(H) and all(any(anc(r, a, b) for r, b in zip(rs, H)) for a in x)
    return {k: v for k, v in m.items() if not k or v[1] is None or not older(v[0])}

def need(rs, j=None, cap=True):
    """→ 'run' | 'delta' | '' — що складати на цьому HEAD. cap=False — ніби стелі кіл нема (для hush)."""
    hx = _hx(); import handoff_check as hc, exam_stop as es
    if hx.state(rs)[0]: return ''
    m = fresh(marks(), rs); full = lambda: '' if cap and hx.capped() else 'run'
    if '' not in m or not m[''][2]: return full()   # мітки нема чи модель не дала всіх блоків
    h = m[''][0]
    if any(st is None and ok for _, st, ok in m.values()): return '' if j and j.get('heads') == h else full()   # наш іспит ще без вироку — спершу суд (його тримає Stop)
    if any(st for _, st, _ in m.values()): return full()
    now = hc.heads(rs); a, b = dict(zip(rs, h.split(' '))), dict(zip(rs, now.split(' ')))
    if len(h.split(' ')) != len(rs): return ''
    live, nx = es.ctx(rs, b, hx.summ)
    return '' if es.small(rs, a, b, live, nx) else 'delta'

def hush(rs, j=None):
    """Чому сам не запускаю, хоч останній іспит застарів → рядок чи ''. Без нього стеля виглядала як «не працює» (Konst 30.12.2026: «я не впевнений, що воно працює»;
    Світло УЗ S21: пів дня тиші після 9 → 0 → 4 → 5 → 2). Зуб: AUTO_INJECT=mute."""
    hx = _hx()
    if INJ('mute') or hx.state(rs)[0]: return ''
    if (c := hx.capped()) and need(rs, j, cap=False) == 'run': return f'ⓘ іспит сам не запускаю: {c}. Ще раз — лише слово Konst: `python3 {HERE}/handoff_exam.py run --konst "<слово>"` (EXAM-3)'
    m = fresh(marks(), rs)
    if need(rs, j) == '' and '' in m and m[''][2] and all(st == 0 for _, st, _ in m.values()):
        return f'ⓘ іспит сам не запускаю: останній чистий (зупиняє 0), але робота потім змінила зупиняльне місце. Перед переїздом — `python3 {HERE}/handoff_exam.py run` (EXAM-3)'
    return ''

def start(kind, rs, root):
    import handoff_check as hc
    log = path()[:-5] + f'-{time.time_ns()}.log'; cmd = os.environ.get('LENS_EXAM_AUTO_CMD') or f'"{sys.executable}" "{HERE}/handoff_exam.py" {kind} "{root}"'
    pin = hc.heads(rs)   # Sol №10: HEAD — до запуску, і він же йде робітникові: комміт між двома читаннями не розведе запис і знімок
    p = subprocess.Popen(['bash', '-c', f'( {cmd} ) > "{log}" 2>&1; echo $? > "{log}.code"'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, env=dict(os.environ, LENS_EXAM_PIN=pin, LENS_EXAM_LOG='1'))   # LOG: вивід — у лог повний, чат сторожить цей файл
    j = dict(kind=kind, t=time.time(), heads=pin, log=log, pid=p.pid, told=False, blocks=0); save(j); return j

def adopt(argv, log, rs, cwd, sid=''):
    """Іспит старту (start_facts.py) — у той самий стан: `wait` і `state` його бачать, кінець чи збій приходить рядком (Sol №3). Поки він іде, хід не
    тримаємо: Konst не чекає шість хвилин на першу відповідь; закінчив без вироку — Stop зупиняє, як завжди."""
    import handoff_check as hc
    use(sid); pin = hc.heads(rs)
    p = subprocess.Popen(['bash', '-c', f'{shlex.join(argv)} > "{log}" 2>&1; echo $? > "{log}.code"'], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, cwd=cwd, env=dict(os.environ, LENS_EXAM_PIN=pin, LENS_EXAM_LOG='1'))
    if not (j := job()) or j.get('told'): save(dict(kind='run', t=time.time(), heads=pin, log=str(log), pid=p.pid, told=False, blocks=0, start=True))
    return p

WHAT = {'run': 'повний іспит нового агента (Haiku medium, тоді Sol — якщо ще не складала; ≈ 6 хв)', 'delta': 'дельта-іспит дрібних правок (Haiku medium, ≈ 2 хв)'}
CMD = f"python3 {shlex.quote(HERE + '/exam_auto.py')} wait"
def hidden(j, root=None):
    """'' — відповідь можна показати; інакше підказка «спершу руки». Дельта нових рук не вимагає; збій перевірки не ховає (не вічний блок)."""
    if j.get('kind') == 'delta' or INJ('peek'): return ''
    import handoff_check as hc; hx = _hx()
    ok, note = hx.hands(hc.session_repos(root or os.environ.get('LENS_ROOT') or '/home/user'))
    return '' if ok else note

def result(j, root=None):
    p = phase(j)
    if how := hidden(j, root):
        try: body = open(j['log'], encoding='utf-8', errors='replace').read()
        except OSError: body = ''
        safe = '' if re.search(r'(?m)^## \d|незрозуміло \d', body) else ' ‖ '.join(l for l in lines(j) if INJ('leak') or _hx().plain(l) and not re.match(r'іспит (?!\S+ ·|недоступн|неповний)', l))   # лог без відповіді (вхід, мережа) — причину видно
        if p.startswith('збій'): return f"✗ іспит у фоні не вдався ({p[6:]})" + (f': {safe}' if safe else '') + f" — це НЕ «✓»: {how}; тоді `python3 {HERE}/handoff_exam.py {j['kind']}` або рядок «іспит не вдався — чому»"
        return f'ⓘ іспит у фоні закінчив: відповідь готова; {how}, тоді `{CMD}`'
    if p.startswith('збій'): return f"✗ іспит у фоні не вдався ({p[6:]}): {tail(j) or 'лог порожній'} · лог {j['log']} — це НЕ «✓»: запусти руками `python3 {HERE}/handoff_exam.py {j['kind']}` або скажи Konst рядком «іспит не вдався — чому»"
    V = f'python3 {HERE}/handoff_exam.py verdict <файл>'; two = [m.group(1) for l in lines(j) if (m := re.search(r'модель (sol|terra|luna)', l))]
    return f"ⓘ іспит у фоні закінчив: {tail(j)} · відповіді — {j['log']} → звір кожен пункт із репо, вирок `{V}{' --delta' if j['kind'] == 'delta' else ''}`" + ''.join(f' і окремо `{V} --model {x}`' for x in two) + ', виправ, коміт і push'

def tick(ctx, r, lim_warn=None, root=None):
    """Кличе ctx_watch на кожному інструменті: → рядок агентові або ''. Під замком: два паралельні інструменти не запускають двох іспитів."""
    if OFF() or (ctx < r - LEAD and not job()): return ''
    import fcntl
    with open(path() + '.lock', 'w') as lk: fcntl.flock(lk, fcntl.LOCK_EX); return _tick(ctx, r, lim_warn, root)

def _tick(ctx, r, lim_warn, root):
    j = job()
    if j and j.get('log') and not j.get('told'):
        if phase(j) == 'йде': return ''
        j['told'] = True; save(j); return result(j, root)
    if ctx < r - LEAD: return ''
    import handoff_check as hc
    root = root or os.environ.get('LENS_ROOT') or '/home/user'; rs = hc.session_repos(root)
    if not rs or not _hx().subject(rs) or (j and j['heads'] == hc.heads(rs)) or clean(rs): return ''
    if (lim_warn or '').startswith('⚠ ліміт '):   # «⚠ ліміт: змінної …» — про вікно, не про ліміт
        if j and j.get('lim'): return ''
        save(dict(j or dict(kind='', t=time.time(), heads='', log='', pid=0, told=True), lim=True)); return 'ⓘ іспит у фоні не запускаю: ліміт на порозі — скажи Konst рядком'
    k = need(rs, j)
    if not k:
        if not (w := hush(rs, j)) or (j and j.get('hush') == w): return ''   # одна причина — один рядок
        save(dict(j or dict(kind='', t=time.time(), heads='', log='', pid=0, told=True), hush=w)); return w
    j = start(k, rs, root)
    return (f"ⓘ іспит запущено фоном сам: {WHAT[k]}, до порога ревізії {max(0, r - ctx) // 1000} тис. (EXAM-3 крок 4). Модель і навіщо — назви у звіті. Працюй далі; "
            f"поки йде — свої руки: `python3 {HERE}/handoff_exam.py sheet` → `hand <файл>` "
            f"(без них відповіді не видно); перед кінцем ходу — `{CMD}` (Bash, timeout 600000), тоді вирок і правки")

TAG = re.compile(r'<(system-reminder|command-|local-command|bash-|wake|event|task-|untrusted|child-session|webhook|github|teammate|slack|ide_|user-prompt)')   # теги програми; «<важливо>» — слова Konst (Sol №14)
NOT_KONST = ('[SYSTEM', 'This session is being continued', 'Another Claude session', 'Stop hook', 'Caveat:')
NEG = re.compile(r"(?<![\w’'])(не|ні|ніколи|нічого|нема|жодн\w*|чому|навіщо)(?![\w’'])|[«?]", re.I)
def konst_free(tp):
    """Обхід — лише слово Konst «без іспиту» в його останньому повідомленні, не слова агента."""
    last = ''
    try:
        for l in open(os.path.expanduser(tp), encoding='utf-8'):
            try: d = json.loads(l)
            except ValueError: continue
            if d.get('type') != 'user' or d.get('isMeta') or d.get('isSidechain') or d.get('isCompactSummary') or d.get('isVisibleInTranscriptOnly'): continue
            c = (d.get('message') or {}).get('content')
            if isinstance(c, list): c = '\n'.join(x.get('text', '') for x in c if x.get('type') == 'text')
            if c and c.strip() and not c.lstrip().startswith(NOT_KONST) and not TAG.match(c.lstrip()): last = re.sub(r'(?s)<pasted_content.*?(</pasted_content[^>]*>|$)', '', c)   # вставлене — не його слова
    except OSError: return False
    return any(re.search(r'без\s+іспит', x, re.I) and len(x.split()) <= 6 and not NEG.search(x) for x in re.split(r'(?<=[.!?\n])', last))   # коротке речення без «не»: «не закінчуй без іспиту» — навпаки, заборона

SAYCAP = ' — виріши сам, як закрити решту, і дай у звіті рядок «стеля іспиту: чим скінчилось» (не питання Konst)'
def honest(txt, p, j, d):
    """Рядок для Konst звіряється зі станом: «не вдався» — лише при збої, «ще йде» — лише після `wait`, решта — на продовженні."""
    has = lambda x: re.search(r'іспит[^\n]{0,60}(?:' + x + ')', txt, re.I)
    if p.startswith('збій'): return bool(has('не вдався'))
    if p == 'йде': return bool(j.get('waited', 0) >= WAITED and has('ще йде|не завершено'))
    return bool(re.search('стеля іспиту', txt, re.I) and _hx().capped()) or bool(d.get('stop_hook_active') and has('не завершено'))

def news():
    """→ (ключ, рядок для Konst): хто й коли запустив ревізію та іспит, що вийшло, що далі. Konst 30.12.2026: «щоб це було мені помітно, що не десь там у фоні»."""
    from zoneinfo import ZoneInfo; from datetime import datetime
    import handoff_check as hc; hx = _hx(); hm = lambda t: datetime.fromtimestamp(t, ZoneInfo('Europe/Kyiv')).strftime('%d.%m %H:%M'); key, out = [], []
    try: rv = os.path.getmtime(f'/tmp/lens-ctxrev-{hc.sid()}.txt'); key.append(str(int(rv))); out.append(f'ревізія — запустила машина {hm(rv)}')
    except OSError: pass
    rd = [x for x in hx.rounds() if any(c.get('st') == 'готово' for c in x.get('calls', {}).values())]
    if rd:
        x = rd[-1]; key.append(f"{x['id']}:{[c.get('stop') for c in x['calls'].values()]}")
        res = ' · '.join(f"{'Haiku' if w == 'claude' else w.capitalize()}: " + (f"зупиняло {c['stop']}, дрібних {c.get('minor') or 0}" if c.get('stop') is not None else 'вироку ще нема') for w, c in x['calls'].items() if c.get('st') == 'готово')
        out.append(f"іспит {hm(x.get('t') or 0)}, {'за словом Konst' if 'слово Konst' in (x.get('why') or '') else 'за порогом'} — {res}")
        out.append(f'наступний — лише за словом Konst: {c}' if (c := hx.capped()) else 'наступний машина запустить сама')
    return '|'.join(key), '**Ревізія та іспит:** ' + ' · '.join(out)
def visible(d):
    """Повний звіт після нової ревізії чи іспиту — лише з підрозділом «Ревізія та іспит»; те саме вдруге не просимо. Зуб: AUTO_INJECT=hidden."""
    txt = d.get('turn_text') or d.get('last_assistant_message') or ''
    if INJ('hidden') or OFF() or not re.search(r'\*\*(Маршрут|Що ти побачиш)', txt): return ''
    key, line = news(); f = path() + '.shown'
    try: was = open(f, encoding='utf-8').read()
    except OSError: was = ''
    if not key or key == was: return ''
    if 'Ревізія та іспит' in txt or d.get('stop_hook_active'):
        if not os.environ.get('LENS_DRAFT'): open(f, 'w', encoding='utf-8').write(key)
        return ''
    return json.dumps({'decision': 'block', 'reason': f'Ревізія та іспит (EXAM-3): Konst має бачити, що машина зробила сама. Встав у звіт рядок і допиши людською, що виправлено: {line}'}, ensure_ascii=False)
def stop(d, root=None):
    use(d.get('session_id')); return _stop(d, root) or visible(d)

def _stop(d, root=None):
    """→ JSON block або ''."""
    j = job()
    if INJ('noblock') or OFF(): return ''
    if (not j or j.get('told')) and not os.environ.get('LENS_DRAFT'): late(d, root); j = job()
    if not j or not j.get('log'): return ''
    hx = _hx(); import handoff_check as hc
    rs = hc.session_repos(root or os.environ.get('LENS_ROOT') or '/home/user'); p = phase(j); on, k, line = hx.state(rs); m = fresh(marks(), rs)
    if p == 'йде' and j.get('start'): return ''
    if p == 'йде': why = f'іспит у фоні ще йде — `{CMD}` (Bash, timeout 600000), тоді вирок і правки'
    elif on and k == 0: return ''   # чисто для всіх моделей на цьому HEAD — хоч би й складено руками
    elif on and (how := hidden(j, root)): why = f'відповідь іспиту готова; {how}, тоді вирок'
    elif on: why = (hx.capped() + SAYCAP) if hx.capped() else f'{line} — дай вирок кожній моделі (пункти — {j["log"]}), що зупиняє — виправ → коміт → push'
    elif p.startswith('збій') and j['heads'] == hc.heads(rs): why = result(j, root)
    elif any(st is None and ok for _, st, ok in m.values()): why = 'іспит складено, вироку нема — ' + result(j, root)
    elif n := sum(st or 0 for _, st, _ in m.values()): why = (hx.capped() + SAYCAP) if hx.capped() else f'іспит зупиняв {n}, правки ще ніхто не перечитав — `python3 {HERE}/handoff_exam.py run`'
    elif p.startswith('збій') and '' not in m and not (j.get('start') and not INJ('oldstart')): why = result(j, root)
    else: return ''
    if konst_free(d.get('transcript_path') or '') or honest(d.get('turn_text') or d.get('last_assistant_message') or '', p, j, d): return ''
    if not os.environ.get('LENS_DRAFT'):
        key = f"{p}|{re.sub(r'[0-9]+ с', '', why)[:80]}|{hc.heads(rs)}"; n = j.get('blocks', 0) if j.get('bkey') == key else 0
        if n >= BLOCKS: return ''
        j.update(blocks=n + 1, bkey=key); save(j)
    return json.dumps({'decision': 'block', 'reason': f'Іспит (EXAM-3 крок 6): {why}. Не виходить — рядок у звіті «іспит не завершено — чому»; обхід — лише слово Konst «без іспиту».'}, ensure_ascii=False)

def late(d, root):
    """Хід без жодного інструмента вище порога (Sol №1): запустити ще тут — далі Stop дочекається його, як будь-якого іншого."""
    try:
        sys.path.insert(0, HERE + '/hooks'); import ctx_watch as cw
        n = cw.numbers(d.get('transcript_path') or ''); w = cw.limit_warn(n, time.time())
        if n['last'] and not (w or '').startswith('⚠ ліміт '): tick(n['ctx'], n['r'], w, root)
    except Exception as e: print(f'exam_auto late: {e!r}', file=sys.stderr)

def wait(sec=570):
    j = job()
    if not j or not j.get('log'): return 'іспиту у фоні нема', 0
    t = time.time()
    while phase(j) == 'йде' and time.time() - t < sec: time.sleep(min(2, sec))
    j = dict(job() or j) if (job() or {}).get('log') == j['log'] else j; j['waited'] = j.get('waited', 0) + time.time() - t; save(j)
    if phase(j) == 'йде': return f'іспит ще йде ({int(time.time() - j["t"])} с) — `{CMD}` ще раз', 3
    if (job() or {}).get('log') == j['log']: j = dict(job(), told=True); save(j)   # Sol №19: поки чекали, стан міг змінитись
    body = open(j['log'], encoding='utf-8', errors='replace').read() if os.path.exists(j['log']) and not hidden(j) else ''
    six = re.findall(r'(?ms)^## 6\s*\n(.*?)(?=^## |^знімок|\Z)', body)   # кожна модель — свій блок 6; решта відповідей — у лозі
    return '\n'.join(f'## 6 · відповідь {i}\n{x.strip()[:6000]}' for i, x in enumerate(six, 1)) + '\n' + result(j), 0 if phase(j) == 'готово' else 1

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
    json.dump({'t': 9e12}, open(_hx().hand_path(), 'w'))   # крок 8: давні кейси — «руки здано»; наосліп — свій кейс нижче
    hx_mark = lambda: _hx().mark_path(); tr = D + '/t.jsonl'; say = lambda t: open(tr, 'w', encoding='utf-8').write(json.dumps({'type': 'user', 'message': {'content': t}}) + '\n'); say('роби')
    S = lambda msg='готово', act=False: stop(dict(transcript_path=tr, last_assistant_message=msg, stop_hook_active=act))
    go = lambda: (open(D + '/go', 'w').close(), [time.sleep(.05) for _ in range(100) if phase(job()) == 'йде'])
    def reset():
        for f in ('/go',): os.path.exists(D + f) and os.remove(D + f)
        os.path.exists(path()) and os.remove(path())
    mark = lambda k, v=None, head=None: open(D + '/exam.md', 'w', encoding='utf-8').write(f"{head or hc.heads([R])}\nіспит · незрозуміло {k}\n{{}}\n\n## 6\n" + (f"\n<!--VERDICT-->\n{json.dumps(dict(head=head or hc.heads([R]), k=k, real=v, stop=v, minor=[], stops=[]))}\n" if v is not None else ''))
    try:
        case('далеко від порога → тиша, фону нема; межа — рівно LEAD (тест 1)', tick(200_000, 315_000) == '' and tick(274_999, 315_000) == '' and job() is None and 'запущено' in tick(275_000, 315_000)); os.killpg(job()['pid'], 15); reset()
        case('фону нема → Stop мовчить', S() == '')
        put('new.txt', 'x'); case('незакомічене → не запускає (зуб dirty)', tick(276_000, 315_000) == '' and job() is None); os.remove(R + '/new.txt')
        case('ліміт на порозі → не запускає, каже раз', 'ліміт' in tick(276_000, 315_000, '⚠ ліміт 5 год') and tick(276_000, 315_000, '⚠ ліміт 5 год') == ''); reset()
        t = tick(276_000, 315_000); case('за 40 тис. до порога, чистий HEAD → запущено фоном, названо моделі', 'запущено фоном' in t and 'Haiku' in t and phase(job()) == 'йде')
        case('той самий HEAD удруге → тиша', tick(280_000, 315_000) == '')
        case('Stop, поки йде → block із `wait`; рядок «ще йде» з першого разу не рятує', 'exam_auto.py wait' in S() and 'block' in S('іспит ще йде'))
        case('«ще йде» без `wait` не рятує й на продовженні (№9)', 'block' in S('іспит ще йде', True)); wait(.1); j = job(); j['blocks'] = 0; save(j); case('коротке `wait` — ще не чекання', 0 < j['waited'] < WAITED and 'block' in S('іспит ще йде')); j.update(blocks=0, waited=WAITED); save(j)
        case('після `wait` рядок для Konst → пускає', S('іспит ще йде — дам вирок наступним ходом') == '')
        say('без іспиту сьогодні'); case('слово Konst «без іспиту» → пускає', S() == ''); say('Не закінчуй без іспиту'); case('заборона Konst не читається як дозвіл (№3)', not konst_free(tr))
        open(tr, 'a', encoding='utf-8').write(''.join(json.dumps(dict({'type': 'user', 'message': {'content': 'без іспиту'}}, **x)) + '\n' for x in ({'isMeta': True}, {'isCompactSummary': True}))); case('переказ стиснення й відгук гачка — не слово Konst (№2)', not konst_free(tr))
        say('без іспиту'); more = lambda t: open(tr, 'a', encoding='utf-8').write(json.dumps({'type': 'user', 'message': {'content': t}}) + '\n')
        more('<system-reminder>x</system-reminder>'); a1 = konst_free(tr); more('<важливо> тепер іспит обов’язковий'); a2 = konst_free(tr); say('<pasted_content id="1">\nбез іспиту\n</pasted_content id="1">\nглянь'); case('тег програми дозволу не знімає, нове слово Konst — знімає, вставлене — не слово (Sol №14)', a1 and not a2 and not konst_free(tr))
        case('сесія — зі входу гачка: чужий іспит іншу сесію не тримає (Sol №4)', stop(dict(session_id='INSHA', last_assistant_message='готово')) == '' and 'block' in stop(dict(session_id='AUTOTEST', last_assistant_message='готово'))); os.environ['CLAUDE_CODE_SESSION_ID'] = 'AUTOTEST'; j = job(); j['blocks'] = 0; save(j)
        say('роби'); case('те саме словом агента → не пускає', 'block' in S('роблю без іспиту'))
        S(), S(), S(); case(f'після {BLOCKS} зупинок на одному стані → пускає (не вічне коло)', S() == '')
        go(); case('закінчив → підсумок рівно раз', 'закінчив: іспит svitlo' in tick(281_000, 315_000) and tick(282_000, 315_000) == '')
        mark(2); case('новий стан — лічба зупинок з нуля (№8): складено без вироку → block', 'вирок' in S())
        mark(2, 2); case('зупиняє 2 → block', 'зупиняє 2' in S())
        case('«не вдався» при вдалому іспиті не рятує (№9)', 'block' in S('іспит не вдався'))
        mark(2, 0); case('зупиняє 0 → пускає', S() == '')
        sol = D + '/exam.sol.md'; os.environ['LENS_EXAM_MARK'] = D + '/exam.md'; os.environ['LENS_EXAM_WHO'] = 'sol'; sol = hx_mark(); os.environ.pop('LENS_EXAM_WHO')
        open(sol, 'w', encoding='utf-8').write(f"{hc.heads([R])}\nіспит · незрозуміло 5\n{{}}\n\n## 6\n"); case('друга модель без вироку → block (№1)', 'block' in S()); os.remove(sol)
        h1 = hc.heads([R]); put('docs/README.md', '# Довідка\n\nстаре, уточнено\n'); g('commit', '-qam', 'c2'); os.remove(D + '/go')
        t = tick(290_000, 315_000); case('«зупиняє 0» і дрібна правка → дельта, не повний', 'дельта-іспит' in t and job()['kind'] == 'delta'); go(); case('кінець дельти — вирок із --delta (тест 3)', '--delta' in wait(0)[0])
        os.environ['LENS_EXAM_WHO'] = 'sol'; sol = hx_mark(); os.environ.pop('LENS_EXAM_WHO'); g('commit', '-q', '--allow-empty', '-m', 'c2b'); h2 = hc.heads([R]); mark(2, 0, h2); put('docs/README.md', '# Довідка\n\nще уточнено\n'); g('commit', '-qam', 'c2c')
        vs = lambda h: open(sol, 'w', encoding='utf-8').write(f"{h}\nіспит · незрозуміло 5\n{{}}\n\n## 6\n\n<!--VERDICT-->\n{json.dumps(dict(head=h, k=5, real=4, stop=4, minor=[], stops=[]))}\n"); vs(h1); a1 = need([R]); vs(h2); a2 = need([R]); os.remove(sol)
        case('старе «зупиняло» Sol, закрите пізнішим чистим іспитом, — дельта; на тому ж HEAD — повний (зуб oldsol)', (a1, a2) == ('delta', 'run'))
        fr = lambda x: fresh({'': (f'{h2} {h2}', 0, True), 'sol': (x, 4, True)}, [R, R]); case('репо додали посеред сесії: коротша мітка-предок — стара; чужий sha — борг (зуб oldsol)', 'sol' not in fr(h1) and 'sol' in fr('0' * 40))
        reset(); mark(2, 0, h1); put('docs/summary/S_SUMMARY_2912_s1.md', '# S1\n\n## §0 ВІДКРИТЕ\n\n**НАСТУПНИЙ КРОК** — `UI-2`.\n\n## §1 Журнал\n\nрядок\n'); g('commit', '-qam', 'c3')
        t = tick(290_000, 315_000); case('після «зупиняє 0» робота змінила §0 → сам не запускає, каже чому рівно раз (зуб mute)', 'останній чистий' in t and not job()['log'] and tick(291_000, 315_000) == '' and S() == '')
        import handoff_exam as hx; json.dump([dict(id=f'R{i}', calls={'claude': {'st': 'готово', 'stop': x}}) for i, x in enumerate((5, 3, 1))], open(hx.round_path(), 'w')); reset(); mark(2, 1); g('commit', '-q', '--allow-empty', '-m', 'c3b')
        t = tick(290_000, 315_000); case('стеля кіл → не запускає, але каже рядком, раз (зуб mute)', 'стеля іспиту' in t and '--konst' in t and not job()['log'] and tick(291_000, 315_000) == ''); os.remove(hx.round_path())
        json.dump([dict(id='R1', t=1, why='слово Konst: так', calls={'claude': {'st': 'готово', 'stop': 2, 'minor': 1}})], open(hx.round_path(), 'w')); mark(2, 0); full = '**Маршрут:** х'; V = lambda t, a=False: stop(dict(session_id='AUTOTEST', last_assistant_message=t, stop_hook_active=a))
        a1, a2, a3, a4 = V('коротко'), V(full), V(full + '\n**Ревізія та іспит:** було'), V(full)
        case('звіт після іспиту — лише з підрозділом «Ревізія та іспит», готовий рядок у підказці; вдруге не просить (зуб hidden)', not a1 and 'зупиняло 2' in a2 and 'за словом Konst' in a2 and not a3 and not a4); os.remove(hx.round_path()); os.path.exists(path() + '.shown') and os.remove(path() + '.shown')
        reset(); os.remove(D + '/exam.md'); os.environ['LENS_EXAM_AUTO_CMD'] = 'echo "вхід не вдався"; exit 1'; tick(290_000, 315_000); go()
        t = tick(291_000, 315_000); case('збій фону → «✗ … не вдався» з причиною, не «закінчив» (зуб silent)', t.startswith('✗') and 'вхід не вдався' in t)
        case('збій → Stop зупиняє; рядок «іспит не вдався» у звіті → пускає', 'не вдався' in S() and S('іспит не вдався — вхід, складу руками') == '')
        j = job(); os.remove(j['log'] + '.code'); j['pid'] = 999_999_9; save(j); case('процес зник без коду → збій', phase(j) == 'збій: процес зник')
        case('живий понад STALE → збій (в5)', (lambda q: phase(dict(j, log=D + '/st.log', pid=q.pid, t=time.time() - STALE - 1)).startswith('збій: довше') and q.wait(3) is not None)(subprocess.Popen(['sleep', '60'], start_new_session=True)))
        open(path(), 'w').write('{зіпсовано'); case('зіпсований файл стану → видимий збій, не тиша (Sol №12)', 'не вдався' in S()); save(j)
        open(D + '/n.log', 'w').write('іспит неповний (модель не дала всі блоки)\n'); open(D + '/n.log.code', 'w').write('0'); case('неповний іспит з кодом 0 → збій (Sol №8)', phase(dict(j, log=D + '/n.log')).startswith('збій'))
        out, code = wait(1); case('wait на збої → код 1', code == 1 and 'не вдався' in out)
        mark(0); case('збій фону, а руками складено чисто → пускає (№5)', S() == ''); os.remove(D + '/exam.md')
        reset(); mark(2, 2); g('commit', '-q', '--allow-empty', '-m', 'c4'); case('зупиняло 2, новий HEAD → повний ще раз (в1)', need([R]) == 'run')
        open(D + '/exam.md', 'w', encoding='utf-8').write('x\nіспит неповний (модель не дала всі блоки)\n{}\n'); case('неповна мітка не глушить автозапуск (№4)', need([R]) == 'run'); os.remove(D + '/exam.md')
        g('init', '-q', '--bare', D + '/o.git'); g('remote', 'add', 'origin', D + '/o.git'); case('гілки нема на GitHub → не запускає (№16)', 'незапушене' in clean([R])); g('push', '-q', 'origin', 'HEAD'); case('запушено → можна', clean([R]) == '')
        os.environ['LENS_EXAM_AUTO_CMD'] = 'sleep 60'; tick(290_000, 315_000); out, code = wait(.1); case('wait, поки йде → код 3 (в6)', code == 3)
        ev = json.dumps(dict(hook_event_name='Stop', session_id='AUTOTEST', transcript_path=tr, last_assistant_message='готово', stop_hook_active=False))
        r = subprocess.run(['bash', HERE + '/hooks/lens-hooks.sh', 'Stop'], input=ev, capture_output=True, text=True, env=dict(os.environ, HOME=D)).stdout
        case('диспетчер Stop справді кличе цей суд', 'EXAM-3 крок 6' in r)
        os.makedirs(D + '/.claude/projects/p'); tr2 = D + '/.claude/projects/p/AUTOTEST.jsonl'; subprocess.run(['cp', tr, tr2]); open(D + '/rep.md', 'w', encoding='utf-8').write('**Що ти побачиш:** нічого.\n')
        r = subprocess.run(['bash', HERE + '/hooks/lens-hooks.sh', 'report', D + '/rep.md'], capture_output=True, text=True, env=dict(os.environ, HOME=D)).stdout; case('чернетка звіту бачить живий іспит (Sol №21)', 'EXAM-3 крок 6' in r); os.killpg(job()['pid'], 15)   # було «sleep 3»: під навантаженням фон кінчався раніше за суд — тест плавав
        sys.path.insert(0, HERE + '/hooks'); import ctx_watch as cw; reset(); os.environ['LENS_EXAM_AUTO_CMD'] = 'true'; now = time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime())
        open(tr, 'w').write(json.dumps({'type': 'assistant', 'timestamp': now, 'message': {'usage': {'input_tokens': 300_000}, 'content': []}}) + '\n')
        os.environ.update(CLAUDE_CODE_AUTO_COMPACT_WINDOW='450000', CLAUDE_AUTOCOMPACT_PCT_OVERRIDE='92')
        o = cw.hook(dict(hook_event_name='PostToolUse', transcript_path=tr, tool_input={'command': 'ls'})); case('гачок ctx_watch справді запускає його на будь-якому інструменті', 'запущено фоном' in (o or ''))
        reset(); subprocess.run(['bash', HERE + '/hooks/lens-hooks.sh', 'PostToolUse'], input=json.dumps(dict(hook_event_name='PostToolUse', session_id='AUTOTEST', tool_name='Edit', transcript_path=tr, tool_input={'file_path': '/x'})), capture_output=True, text=True, env=dict(os.environ, HOME=D)); case('диспетчер: і після Edit, не лише Bash (тест 2)', job() is not None)
        reset(); os.environ['LENS_EXAM_AUTO_CMD'] = 'echo "$LENS_EXAM_PIN"; sleep 3'; o = S('готово'); case('хід без інструментів вище порога → Stop сам запускає й тримає (Sol №1)', 'ще йде' in o and job()['kind'] == 'run')
        time.sleep(.2); case('робітник отримує HEAD, записаний до запуску (Sol №10)', open(job()['log']).read().strip() == job()['heads'] == ' '.join((os.environ.update(LENS_EXAM_PIN=job()['heads']), _hx().pinned([R]).values())[1])); os.environ.pop('LENS_EXAM_PIN'); os.killpg(job()['pid'], 15)
        open(tr, 'a').write(json.dumps({'type': 'system', 'subtype': 'compact_boundary', 'compactMetadata': {}}) + '\n'); j = job(); open(j['log'] + '.code', 'w').write('1')
        ss = cw.hook(dict(hook_event_name='SessionStart', source='compact', session_id='AUTOTEST', transcript_path=tr)) or ''; j['told'] = False; save(j); up = cw.hook(dict(hook_event_name='UserPromptSubmit', session_id='AUTOTEST', transcript_path=tr)) or ''; case('збій фону видно й після стиснення (Sol №2)', 'не вдався' in ss and 'не вдався' in up)
        reset(); adopt(['bash', '-c', f'while [ ! -e {D}/go ]; do sleep .05; done; echo "іспит svitlo · незрозуміло 2"'], D + '/s.txt', [R], D, 'AUTOTEST'); a1, a2 = wait(0), S()
        go(); mark(2); case('іспит старту: `wait` його бачить, хід не тримає, поки йде; без вироку — тримає (Sol №3)', a1[1] == 3 and a2 == '' and 'вирок' in S('готово'))
        reset(); g('commit', '-q', '--allow-empty', '-m', 'c5'); mark(2); save(dict(kind='run', t=time.time(), heads='x', log=D + '/w.log', pid=0, told=True)); open(D + '/w.log', 'w').write('## 6\n- пункт\n\nіспит svitlo · незрозуміло 1\n'); open(D + '/w.log.code', 'w').write('0')
        o = wait(0); case('успіх: `wait` дає пункти й код 0', o[1] == 0 and '## 6 · відповідь 1\n- пункт' in o[0]); case('«не завершено — чому» пускає лише на продовженні', 'block' in S('іспит не завершено — контекст на межі') and S('іспит не завершено — контекст на межі', True) == '')
        adopt(['true'], D + '/s2.txt', [R], D, 'AUTOTEST'); time.sleep(.3); case('іспит старту заступає сказане; порожній вивід — збій', job()['log'].endswith('s2.txt') and phase(job()) == 'збій: порожній вивід'); os.remove(D + '/exam.md'); reset(); cw.hook(dict(hook_event_name='PostToolUse', transcript_path=tr, tool_input={'command': 'ls'})); save(dict(kind='run', t=time.time(), heads='x', log=D + '/w.log', pid=0, told=False))
        case('виклик субагента не з’їдає повідомлення (№15)', 'іспит' not in (cw.hook(dict(hook_event_name='PostToolUse', agent_id='a1', transcript_path=tr, tool_input={'command': 'ls'})) or '').replace('іспит запущено', '') and not job()['told'])
        # крок 8: наосліп
        reset(); os.environ.pop('LENS_EXAM_AUTO_CMD', None); os.remove(_hx().hand_path()); os.path.exists(hx.round_path()) and os.remove(hx.round_path()); mark(2); say('роби')
        open(D + '/b.log', 'w').write('## 6\n- секретний пункт\n\nіспит svitlo · незрозуміло 2\n'); open(D + '/b.log.code', 'w').write('0')
        bj = dict(kind='run', t=time.time(), heads=hc.heads([R]), log=D + '/b.log', pid=0, told=False); save(bj)
        w_ = wait(0)[0]; save(bj); tk = tick(300_000, 315_000); sp = S()
        case('без рук: `wait`, рядок фону й Stop — ні пунктів, ні кількості, ні шляху лога, а «спершу руки» (зуб AUTO_INJECT=peek)',
             all('спершу руки' in x and 'секретний' not in x and 'незрозуміло' not in x and 'b.log' not in x for x in (w_, tk, sp)))
        save(bj); open(D + '/b.log.code', 'w').write('1'); f_ = result(job()); open(D + '/b.log.code', 'w').write('0')
        case('без рук збій із частковою відповіддю → «не вдався» без пунктів і лога', 'не вдався' in f_ and 'секретний' not in f_ and 'незрозуміло' not in f_ and 'b.log' not in f_)
        open(D + '/o.log', 'w').write('іспит виявив неповний перелік: відсутній секретний стенд\n'); open(D + '/o.log.code', 'w').write('1'); oj = dict(bj, log=D + '/o.log'); f_ = result(oj)
        case('обірвана модель без заголовків — її речення не йде в чат (Sol №3; зуб AUTO_INJECT=leak)', 'не вдався' in f_ and 'секретний' not in f_)
        os.path.exists(D + '/exam.md') and os.remove(D + '/exam.md'); save(dict(oj, heads='старий', start=True, told=True)); case('збій іспиту старту на старому HEAD хід не тримає (Sol №6; зуб AUTO_INJECT=oldstart)', S() == '')
        json.dump({'t': 9e12}, open(_hx().hand_path(), 'w')); mark(2); save(bj); case('руки здано → `wait` віддає пункти', 'секретний пункт' in wait(0)[0])
        os.environ['LENS_EXAM_AUTO'] = 'off'; reset(); case('off — те саме, що 0', tick(300_000, 315_000) == '' and job() is None)
        os.environ['LENS_EXAM_AUTO'] = '0'; reset(); case('LENS_EXAM_AUTO=0 → тиша', tick(300_000, 315_000) == '' and job() is None)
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
    if a[:1] == ['state']: j = job(); print('іспиту у фоні нема' if not j else f"{j['kind']} · {phase(j) if j.get('log') else '—'} · {(hidden(j) if j.get('log') else '') or tail(j)}"); sys.exit(0)
    print('exam_auto.py state | wait [с] | stop | selftest'); sys.exit(2)
