#!/usr/bin/env python3
# core_sync — «печатка ядра» в продукті: чи змінилось у ядрі те, що продукт бере собі, після його останньої звірки.
# живе доки: продукти Konst беруть з ядра копії й шаблони (tools/claude-code/ADOPT.md «А · звірка»), а ядро міняється.
# Чому (Konst 07.12.2026, ядро AUDIT_0712: «щоб продукт на старті сам дізнавався, що в ядрі змінилось… а не я кур'єром»; 💡 — «так з підсиленням»).
# Як: продукт тримає `.claude/core_sync` — «<sha ядра> <ДД.ММ.РРРР>» останньої звірки. На старті env_check продукту кличе `check`:
#   git log <печатка>..HEAD у клоні ядра по WATCH (шаблони й копії) + коміти з рядком «Продукти: …» у тілі (зміна поза WATCH, яку продукт
#   має перенести) → ⚠ «звірка з ядром відстала: N … → ADOPT «А · звірка»». Самі зміни — `show`. Закінчив звірку → `seal` пише нову печатку.
# Практика (07.12.2026): cruft — `.cruft.json` зберігає коміт шаблону, `cruft check` → вихід 1, коли проєкт відстав, `cruft update` пропонує
#   різницю, людина приймає (github.com/cruft/cruft; arup-group.github.io cookiecutter-pypackage «stay updated»). Copier — `_commit` у
#   `.copier-answers.yml`, `copier check-update` (v9.13); файл відповідей руками не правити (copier.readthedocs.io «Updating a project»).
#   Беремо: печатку коміту в проєкті, перевірку на старті, запис печатки лише командою `seal`. Не беремо: автоматичне застосування — у
#   продуктів свої відмінності, переносить агент за планом і «так» Konst.
# Шум (підсилення, премортем): «звірка з ядром відстала» — «свій годинник» у warn_owner (CLOCK, як «треба pull»): зникає після seal.
#   Печатка старша за STALE днів, а зміни є → «звірка з ядром прострочена» — вже не годинник: власник у WARN_OWNERS або ✗ на старті.
# ДЕ ДІЄ (Konst 22.12.2026, EquipLens S89: «ти не пишеш, де що працює… я часто ловлю себе на думці, а чи буде це працювати там»): `reach [<sha>|<a>..<b>]`
#   — для кожного зміненого файла ядра каже шар: САМЕ (гачки ядра — кожна сесія середовища Lens, з наступного старту) · де env_check продукту
#   його кличе · після «А · звірка» (копії й шаблони) · знання (.md — прочитає, хто відкриє) · руками (прилад, який кличе агент). Шар «саме» рахується
#   ланцюгом викликів від hooks/, не з пам'яті; продукти — знімок reach.json, поновлює `reach` сам для репо, що є поруч (і `--scan <тека клонів>`).
#   Після коміту ядра рядок «діє: …» дає гачок (`post`, lens-hooks.sh) — агент ставить його у звіт (профіль «ЗВІТ»).
# Запуск: python3 <ядро>/tools/claude-code/core_sync.py reach · check|show|seal [<репо>]   ·   selftest (зуб — CS_INJECT=blind: зміни не бачить)
# Вихід check: 0 завжди (рядок — порада старту; ✗ робить warn_owner, коли прострочене без власника).
import datetime, json, os, re, subprocess, sys, tempfile

CORE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
WATCH = ['tools/claude-code/templates/', 'tools/claude-code/audit_prompts.sh']
TRAILER = r'^Продукти:'
# Сигнал продуктам (S83, Konst EquipLens 15.12: «хто їм просигналізує?»; «підсиль, ще додаси» 15.12 ≈ 23:00) — ОДИН дім переліку: гачок
#   brief-guard (post, коміт ядра) бере `needs_signal` звідси. Ознака — продукт мусить змінити СВІЙ файл; прилад, який продукт кличе з клону
#   ядра, оновлюється сам (замір 200 комітів ядра: уся tools/ — 65 спрацювань, переважно такі гачки → шум, не беремо). WATCH не тут: його
#   core_sync бачить і без рядка «Продукти:».
SIGNAL = re.compile(r'^(tools/claude-code/(start_facts\.py|codex_login\.sh|handoff_exam\.py|xreview\.py|core_sync\.py|hooks/lens-hooks\.sh|ADOPT\.md)'
                    r'|kernel/Lens_validate\.py)$')   # старт і вхід Codex (хук старту продукту) · процедура звірки · нове правило гейту → ✗ у продукті
TOOL = re.compile(r'^tools/.+\.(py|sh|js|mjs)$')   # новий прилад → продукту вузьке правило дозволу (.claude/settings.json); прибраний → його виклик ламається

def needs_signal(name_status):
    """`git show --name-status --format=` → [опис], що вимагає рядка «Продукти: …» у коміті ядра; [] — тиша."""
    out = []
    for ln in name_status.splitlines():
        f = ln.split('\t')
        if len(f) < 2: continue
        st = f[0][:1]; pairs = [('D', f[1]), ('A', f[2])] if st == 'R' and len(f) > 2 else [(st, f[1])]
        for s, p in pairs:
            if any(p.startswith(w) for w in WATCH): continue
            if SIGNAL.search(p): out.append(p)
            elif s in 'AD' and TOOL.search(p): out.append(f'{p} ({"новий" if s == "A" else "прибраний"} прилад)')
    return list(dict.fromkeys(out))

SEAL = os.path.join('.claude', 'core_sync')
STALE = 14
DEEP = 1000   # комітів ядра, коли клон обрізаний (≈ 2 тижні × 70 на день)

def git(*a, cwd=None):
    r = subprocess.run(['git', '-c', 'core.quotePath=false', '-C', cwd or CORE, *a], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()

def read_seal(repo):
    try: t = open(os.path.join(repo, SEAL), encoding='utf-8').read().split()
    except OSError: return None, None
    return (t[0] if t else None), (t[1] if len(t) > 1 else None)

def changes(sha):
    """→ [(sha, дата, тема)] комітів ядра після печатки, що стосуються продуктів (WATCH або «Продукти:»); None — печатки нема в клоні."""
    if git('cat-file', '-e', f'{sha}^{{commit}}')[0]:
        # сесія лише з продуктом: ядро — клон з одним комітом (setup script), печатки в ньому нема, і звірка мовчала «не перевірено» (22.12.2026, EquipLens
        #   S89, відтворено). Догортаємо історію раз: ≈ 1 с, 6 МБ (замір). Не вийшло (мережа) — None, як було.
        if git('rev-parse', '--is-shallow-repository')[1] != 'true' or os.environ.get('CS_INJECT') == 'shallow': return None
        try: subprocess.run(['git', '-C', CORE, 'fetch', '-q', f'--depth={DEEP}', 'origin', 'main'], capture_output=True, timeout=15)
        except subprocess.TimeoutExpired: return None
        if git('cat-file', '-e', f'{sha}^{{commit}}')[0]: return None
    a = git('log', '--format=%h %ad %s', '--date=format:%d.%m', f'{sha}..HEAD', '--', *WATCH)[1].splitlines()
    b = [x.split('\x1f')[0] for x in git('log', '--format=%h %ad %s%x1f%b%x1e', '--date=format:%d.%m', '-E', f'--grep={TRAILER}', f'{sha}..HEAD')[1].split('\x1e')
         if re.search(r'(?m)^Продукти:\s*(?!не стосується)\S', x.split('\x1f')[-1])]; b = [x.strip() for x in b]   # «не стосується» — відповідь гачку, не зміна
    out = list(dict.fromkeys(a + b))
    if os.environ.get('CS_INJECT') == 'blind': out = []   # зуб: сліпа перевірка — selftest червоніє
    return [tuple(x.split(' ', 2)) for x in out if x]

def check(repo='.', today=None):
    repo = os.path.abspath(repo)
    if repo == CORE: return None   # ядро — джерело, собі не звіряється
    sha, date = read_seal(repo)
    if not sha:
        return '⚠', f'звірка з ядром: печатки нема (`{SEAL}`) — перша звірка за ADOPT «А · звірка» (текст Konst), тоді `python3 {CORE}/tools/claude-code/core_sync.py seal .`'
    ch = changes(sha)
    if ch is None: return 'ⓘ', f'звірка з ядром: печатки {sha} нема в клоні ядра (обрізаний?) — git -C {CORE} fetch --unshallow; не перевірено'
    if not ch: return '✓', f'звірка з ядром актуальна (печатка {sha}, {date or "?"})'
    today = today or datetime.date.today()
    try: age = (today - datetime.datetime.strptime(date, '%d.%m.%Y').date()).days
    except (TypeError, ValueError): age = None
    head = 'звірка з ядром прострочена' if age is not None and age > STALE else 'звірка з ядром відстала'
    tops = ' · '.join(f'{c[0]} {c[1]} {c[2][:60]}' for c in ch[:3]) + (f' … (+{len(ch) - 3})' if len(ch) > 3 else '')
    return '⚠', (f'{head}: {len(ch)} змін ядра для продуктів після печатки {sha} ({date or "?"}{f", {age} дн." if age is not None else ""}): {tops} '
                 f'→ ADOPT «А · звірка»; зміни — `python3 {CORE}/tools/claude-code/core_sync.py show .`, після — `… seal .`')

def show(repo='.'):
    sha, _ = read_seal(os.path.abspath(repo))
    if not sha: return 'печатки нема — звір усе за текстом Konst (ADOPT «А · звірка»)'
    ch = changes(sha)
    if ch is None: return f'печатки {sha} нема в клоні ядра — git -C {CORE} fetch --unshallow'
    if not ch: return 'змін для продуктів нема'
    L = [f'{len(ch)} змін ядра для продуктів після {sha}:'] + [f'  {c[0]} {c[1]} {c[2]}' for c in ch]
    L += ['Різниця по файлах:', f'  git -C {CORE} diff --stat {sha}..HEAD -- {" ".join(WATCH)}',
          f'  git -C {CORE} log -p {sha}..HEAD -- <файл>    · коміти «Продукти:» — git -C {CORE} show <sha>']
    return '\n'.join(L)

def seal(repo='.'):
    repo = os.path.abspath(repo)
    if repo == CORE: return 'ядро печатки не має'
    h = git('rev-parse', '--short', 'HEAD')[1]
    os.makedirs(os.path.join(repo, '.claude'), exist_ok=True)
    open(os.path.join(repo, SEAL), 'w', encoding='utf-8').write(f'{h} {datetime.date.today():%d.%m.%Y}\n')
    return f'печатка {h} — {SEAL} (закоміть разом зі звіркою)'

REACH = os.path.join('tools', 'claude-code', 'reach.json')
CODE_DIRS = ('tools', 'tools/claude-code', 'tools/claude-code/hooks', 'tools/cloudflare', 'kernel')
SKIP_SRC = {'selftest_all.py', 'core_sync.py', 'env_check.sh', 'reach.json'}   # згадують файли, не запускаючи: прогін тестів · переліки WATCH
OWN = re.compile(r'(^|/)(archive|reviews|journal|sessions)/|JOURNAL|_brief\.md$|_CHERGA\.md$|_AUDIT\.md$|_DELTA|^tools/env_check\.sh$|^\.claude/|(reach|selftest_counts)\.json$')

def _code(p):
    t = open(p, encoding='utf-8', errors='replace').read()
    if p.endswith('.py'): t = re.sub(r'(?ms)^def selftest\b.*?(?=^\S)', '', t)
    return '\n'.join(re.sub(r'\s{2,}#\s.*$', '', l) for l in t.split('\n') if not l.lstrip().startswith('#'))

def tools_():
    return {f: f'{d}/{f}' for d in CODE_DIRS if os.path.isdir(os.path.join(CORE, d)) for f in os.listdir(os.path.join(CORE, d)) if f.endswith(('.py', '.sh', '.mjs', '.js'))}

def called(t, names):
    """Імена приладів, які код t запускає: import або шлях-рядок без кирилиці й пробілів; згадка в реченні — не виклик."""
    out = set()
    for f in names:
        if f not in t and f[:-3] not in t: continue
        b = re.escape(f)
        if f.endswith('.py') and re.search(rf'\b(import|from)\b[^\n;]*\b{re.escape(f[:-3])}\b', t): out.add(f)
        elif re.search(rf"['\"][^\s'\"`<а-яіїєґ]*{b}['\"]|(?:\b(?:bash|python3|node|source)\s+|\$\w+/|\}}/)[\"']?[^\s\"'<]*{b}", t): out.add(f)
    return out

def auto():
    """{файл: хто кличе} — усе, що запускають гачки ядра (hooks/ — самі гачки), ланцюгом."""
    T = tools_(); seen = {f: 'гачок' for f, p in T.items() if '/hooks/' in p}; q = [f for f in seen if f not in SKIP_SRC]
    if os.environ.get('CS_INJECT') == 'nochain': return seen   # зуб: лише самі гачки, без того, що вони кличуть
    while q:
        f = q.pop(0)
        for x in called(_code(os.path.join(CORE, T[f])), T):
            if x not in seen:
                seen[x] = f
                if x not in SKIP_SRC: q.append(x)
    return seen

def scan(d):
    """Один продукт → запис знімка: які прилади ядра кличе його env_check, чи є печатка, чи автономний."""
    rd = lambda f: open(os.path.join(d, f), encoding='utf-8', errors='replace').read() if os.path.isfile(os.path.join(d, f)) else ''
    cl, ec = rd('CLAUDE.md'), rd('tools/env_check.sh')
    au = 'автономний' in cl and re.search(r'(ядро|lens-governance).{0,60}не підключається', cl) is not None   # та сама ознака, що frame_check
    T = {f for f, p in tools_().items() if f != 'env_check.sh'}
    return {'date': f'{datetime.date.today():%d.%m.%Y}', 'auto': not au, 'frame': bool(cl and ec), 'seal': read_seal(d)[0] is not None,
            'tools': [] if au else sorted(f for f in T if re.search(rf'(?m)^(?!\s*#).*{re.escape(f)}', ec) and not os.path.isfile(os.path.join(d, 'tools', f)))}

def products(extra=(), save=True):
    p = os.path.join(CORE, REACH)
    try: R = json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError): R = {}
    old = json.dumps(R, sort_keys=True); tops = [os.path.dirname(CORE)] if not CORE.startswith('/tmp/lens-governance') else ['/home/user']
    for top in [*tops, *extra]:
        for n in sorted(os.listdir(top)) if os.path.isdir(top) else []:
            d = os.path.join(top, n)
            if not os.path.isdir(os.path.join(d, '.git')) or os.path.realpath(d) == CORE or n == 'sandbox' or n.startswith('xreview-'): continue
            new = scan(d); was = R.get(n, {})
            if {k: v for k, v in was.items() if k != 'date'} != {k: v for k, v in new.items() if k != 'date'}: R[n] = new
    if save and json.dumps(R, sort_keys=True) != old:
        try: open(p, 'w', encoding='utf-8').write(json.dumps(R, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
        except OSError: pass   # знімок не записався — рядок «діє» все одно каже (Sol №3)
    return R

def reach(rng='HEAD', R=None):
    """→ рядки «діє: …» для змін rng (коміт або a..b); порожньо — зміни лише для самого ядра."""
    if '..' not in rng and git('rev-parse', '-q', '--verify', rng + '^2')[1].strip():
        # коміт злиття `git show` дає порожнім → хибне «лише для самого ядра» (QR CC-30, 23.12.2026): дивимось, що злиття принесло в main
        rng = f'{rng}^{2 if re.search(r"^Merge .*(origin/)?main. into ", git("log", "-1", "--format=%s", rng)[1]) else 1}..{rng}'
    a = ['diff', '--name-status', rng] if '..' in rng else ['show', '--name-status', '--format=', rng]
    ns = [l.split('\t') for l in git(*a)[1].splitlines() if '\t' in l]
    fs = [f for f in dict.fromkeys(x[-1] for x in ns if x[0][0] != 'D') if not OWN.search(f)]
    dl = [os.path.basename(x[1]) for x in ns if x[0][0] in 'DR' and TOOL.search(x[1]) and not OWN.search(x[1])]   # прибраний чи перейменований прилад — теж зміна (Sol №2)
    if not fs and not dl: return []
    R = products() if R is None else R; A = auto(); L = {'саме': [], 'env': [], 'копія': [], 'знання': [], 'руками': []}
    yes = [n for n, v in R.items() if v['auto']]; no = [n for n, v in R.items() if not v['auto']]
    for f in fs:
        b = os.path.basename(f)
        if any(f.startswith(w) for w in WATCH): L['копія'].append(b)
        elif b in A and tools_().get(b) == f or f.startswith(('tools/claude-code/skills/', 'tools/claude-code/hooks/')) or b in ('PROFILE.md', 'xreview_versions.json'):
            w = [n for n in yes if b in R[n]['tools']]   # два шляхи: гачок (усюди) і ще рядок на старті — де env_check кличе (Sol №4)
            L['саме'].append((b if A.get(b, 'гачок') == 'гачок' else f'{b} (← {A[b]})') + (' (де LENS_PROFILE=1)' if b == 'PROFILE.md' else '') + (f' [і на старті: {" · ".join(w)}]' if w else ''))
        elif TOOL.search(f) or f.endswith('.py'):
            w = [n for n in yes if b in R[n]['tools']]
            (L['env'].append(f'{b} — {" · ".join(w)}') if w else L['руками'].append(b))
        elif f.endswith('.md'): L['знання'].append(b)
        else: L['руками'].append(b)
    J = lambda x: ', '.join(x[:8]) + (f' … (+{len(x) - 8})' if len(x) > 8 else '')
    out = []
    if L['саме']: out.append(f'саме, з наступного старту, в усіх на середовищі Lens ({" · ".join(yes) or "?"}): {J(L["саме"])}')
    if L['env']: out.append(f'на старті там, де env_check його кличе: {J(L["env"])}')
    if L['копія']: out.append(f'лише після «А · звірка» продукту (про неї нагадає печатка): {J(L["копія"])}')
    if L['руками']: out.append(f'прилад — коли агент його покличе, будь-де з ядром: {J(L["руками"])}')
    if L['знання']: out.append(f'правило чи знання — коли агент відкриє файл за маршрутом: {J(L["знання"])}')
    if dl: out.append(f'прибрано чи перейменовано — виклики в продуктах зламаються там, де були: {J([b + (" — " + " · ".join(n for n in yes if b in R[n]["tools"]) if any(b in R[n]["tools"] for n in yes) else "") for b in dl])}')
    if no and out: out.append(f'не доходить: {" · ".join(no)} — автономний')
    return out

def gaps(R=None):
    """Чого бракує кожному продукту: «репо: …». Без каркаса гачки діють, а старт його гейтів не бачить."""
    out = []
    for n, v in sorted((products() if R is None else R).items()):
        m = [] if not v['auto'] else (['каркаса нема (`CLAUDE.md`, `tools/env_check.sh`) — діють лише гачки; переїзд — ADOPT'] if not v['frame'] else
             (['печатки ядра нема — перша «А · звірка»'] if not v['seal'] else []) + (['env_check не кличе doc_health (ревізія й коміт кличуть)'] if 'doc_health.py' not in v['tools'] else []))
        out.append(f'{n}: ' + ('автономний — ядро не доходить' if not v['auto'] else ' · '.join(m) or 'усе є') + f' (знімок {v["date"]})')
    return out

def start(root):
    """Старт (диспетчер гачків): звірка з ядром і для продуктів, чий env_check її не кличе, — щоб про зміни ядра дізнавались усі, а не лише ті, що вже
    адаптувались (Konst 22.12.2026). → рядки; автономний, ядро, sandbox, клон лише для читання — тиша."""
    out = []
    for n in sorted(os.listdir(root)):
        d = os.path.join(root, n); ec = os.path.join(d, 'tools', 'env_check.sh')
        if n == 'sandbox' or not os.path.isdir(os.path.join(d, '.git')) or os.path.exists(os.path.join(d, '.git', 'lens-readonly')) or os.path.realpath(d) == CORE \
           or os.path.isfile(os.path.join(d, 'kernel', 'Lens_INDEX.md')): continue
        if os.path.isfile(ec) and re.search(r'(?m)^(?!\s*#).*core_sync\.py', open(ec, encoding='utf-8', errors='replace').read()): continue   # каже сам env_check
        v = scan(d)
        if not v['auto']: continue
        if not v['frame']: out.append(f'⚠ {n}: каркаса ядра нема (`CLAUDE.md`, `tools/env_check.sh`) — діють лише гачки; адаптація — ADOPT, окремим ходом після «так» Konst'); continue
        r = check(d)
        if r and r[0] != '✓': out.append(f'{r[0]} {n}: {r[1]}')
    return out

def post(d):
    """PostToolUse після коміту ядра → рядок «діє: …» агентові. Не ядро, не коміт, лише своє — тиша."""
    cmd = str((d.get('tool_input') or {}).get('command', ''))
    if d.get('tool_name') != 'Bash' or not re.search(r'\bgit\b[^\n;&|]*\bcommit\b', cmd): return None
    # чиє репо комітили (Sol №1): cwd і кожне `cd X` / `git -C X` команди; ядра серед них нема — коміт чужий
    at = [d.get('cwd') or os.getcwd()]; at += [os.path.join(at[0], os.path.expanduser(x.strip('"\''))) for x in re.findall(r'(?:\bcd|\bgit\s+-C)\s+(\S+?)(?=[;&|\s]|$)', cmd)]
    if not any(os.path.realpath(git('rev-parse', '--show-toplevel', cwd=x)[1] or '/') == os.path.realpath(CORE) for x in at if os.path.isdir(x)): return None
    h = git('log', '-1', '--format=%h')[1]
    mk = os.path.join(os.environ.get('LENS_MARK_DIR') or tempfile.gettempdir(), 'lens-reach-last')
    try: seen = open(mk).read()
    except OSError: seen = ''
    # HEAD зрушив саме коміт, а не pull чужого, коли свій сторож зупинив (зловлено наживо 22.12.2026) — каже reflog
    if not h or seen == h or not git('reflog', '-1', '--format=%gs')[1].startswith('commit'): return None
    L = reach()
    if not L: open(mk, 'w').write(h); return None
    with open(owe_file(d), 'a', encoding='utf-8') as fh: fh.write(f'{h}: ' + ' · '.join(L) + '\n')   # борг до звіту: переживає стиснення (Konst QR CC-31, 23.12.2026)
    open(mk, 'w').write(h)   # мітка — після боргу: борг не записався → наступний post спробує знову (Sol №7)
    return (f'Коміт ядра {h} — діє: ' + ' · '.join(L) + '. У звіт Konst — рядком «ядро: понесено → куди · діє: …» своїми простими словами (профіль «ЗВІТ»; '
            'чого бракує продуктам — `core_sync.py gaps`); reach.json змінився — у наступний коміт ядра.')

def owe_file(d):
    return os.path.join(os.environ.get('LENS_MARK_DIR') or tempfile.gettempdir(), f"lens-reach-owe-{re.sub(r'[^A-Za-z0-9-]', '', str(d.get('session_id') or 'nosession'))}")

def stop(d):
    """Stop: коміти ядра цієї сесії, про які Konst ще не прочитав, ДЕ вони діють → звіт не відпускаємо. Навіщо не лише post(): його рядок приходить у мить
    коміту, а звіт буває через години й стиснення — нагадування зникало, і Konst питав щосесії «це діятиме для всіх продуктів?» (QR CC-31, 23.12.2026).
    Борг — файл сесії; закриває рядок звіту «ядро: … діє: …». Коротка відповідь (< 400 знаків) — не звіт: борг чекає.
    Межі (Sol 23.12): два коміти однією командою — у борзі останній; команда, що впала після коміту, боргу не пише; рядок закриває весь борг — перелік у тексті блоку."""
    f = owe_file(d); m = str(d.get('last_assistant_message') or '')
    if not m or not os.path.exists(f): return None
    hit = f + '.hit'; act = bool(d.get('stop_hook_active'))
    if not act and os.path.exists(hit): os.remove(hit)   # новий хід
    if re.search(r'(?im)^[ \t]*(?:[*·•-]+[ \t]+|\d+[.)][ \t]+)?\**ядро:?\**[ \t]*:?.*(?<!не )\bді(?:є|ють)\**[ \t]*:\**[ \t]*[^\s.…]', m):
        for x in (f, hit):
            if os.path.exists(x): os.remove(x)
        return None
    if len(m) < 400 or (act and os.path.exists(hit)): return None   # раз на хід — за СВОЄЮ позначкою: чужий блок (memory-guard) нашого не гасить (Sol №2)
    open(hit, 'w').close()
    return ('Konst не знає, де діють твої зміни ядра. Коміти сесії без такого рядка у звіті:\n' + open(f, encoding='utf-8').read().strip()[-1500:] + '\nДопиши звіт рядком '
            '«ядро: понесено → що саме · діє: де й відколи (саме, з наступної сесії / на старті / лише після звірки) · чи треба щось робити Konst» — простими словами (профіль «ЗВІТ»).')

def selftest():
    global CORE
    ok = []; c = lambda n, v: ok.append((n, bool(v)))
    old = CORE; d = tempfile.mkdtemp(); CORE = os.path.join(d, 'core'); P = os.path.join(d, 'prod')
    G = lambda *a: subprocess.run(['git', '-C', CORE, *a], capture_output=True, text=True)
    os.makedirs(os.path.join(CORE, 'tools/claude-code/templates')); os.makedirs(P)
    G('init', '-q'); G('config', 'user.email', 't@t'); G('config', 'user.name', 't')
    W = lambda f, t: open(os.path.join(CORE, f), 'w', encoding='utf-8').write(t)
    W('tools/claude-code/templates/env_check_template.sh', 'a\n'); W('README.md', 'x\n'); G('add', '.'); G('commit', '-qm', 'start')
    try:
        r = check(P); c('печатки нема → ⚠ «перша звірка»', r and r[0] == '⚠' and 'печатки нема' in r[1])
        seal(P); r = check(P); c('seal → печатка HEAD, звірка актуальна ✓', r and r[0] == '✓')
        W('README.md', 'y\n'); G('commit', '-qam', 'ядро: своє'); r = check(P)
        c('коміт ядра поза шаблонами без «Продукти:» → ✓ (шуму нема)', r and r[0] == '✓')
        W('tools/claude-code/templates/env_check_template.sh', 'b\n'); G('commit', '-qam', 'шаблон env_check: строки'); r = check(P)
        c('шаблон змінився після печатки → ⚠ «відстала» з темою коміту (зуб CS_INJECT=blind)', r and r[0] == '⚠' and 'відстала' in r[1] and 'строки' in r[1])
        W('README.md', 'z\n'); G('commit', '-qam', 'правило самері', '-m', 'Продукти: стартове ⟂ §0'); r = check(P)
        c('коміт поза WATCH з рядком «Продукти:» → теж у змінах (2)', r and ': 2 змін' in r[1])
        r = check(P, today=datetime.date.today() + datetime.timedelta(days=STALE + 1))
        c(f'печатка старша за {STALE} дн. і зміни є → «прострочена» (не годинник — потрібен власник)', r and 'прострочена' in r[1])
        c('show: перелік комітів і команда diff', 'шаблон env_check' in show(P) and 'diff --stat' in show(P))
        seal(P); r = check(P); c('нова печатка після звірки → ✓', r and r[0] == '✓')
        W('README.md', 'n\n'); G('commit', '-qam', 'своє ядра', '-m', 'Продукти: не стосується — журнал'); r = check(P); c('«Продукти: не стосується» → ✓, не зміна', r and r[0] == '✓')
        G('branch', '-M', 'main'); W('tools/claude-code/templates/env_check_template.sh', 'q\n'); G('commit', '-qam', 'шаблон після печатки'); cor = CORE; CORE = os.path.join(d, 'k1')
        subprocess.run(['git', 'clone', '-q', '--depth', '1', 'file://' + cor, CORE], capture_output=True); r = check(P); CORE = cor
        c('ядро — клон з одним комітом (сесія лише з продуктом) → історію догорнуто, зміну видно (зуб CS_INJECT=shallow)', r and 'шаблон після печатки' in r[1])
        open(os.path.join(P, SEAL), 'w').write('deadbee 01.12.2026\n'); r = check(P)
        c('печатки нема в клоні (обрізаний) → ⓘ «не перевірено», не ⚠', r and r[0] == 'ⓘ')
        c('ядро само собі — тиша', check(CORE) is None)
        ns = lambda t: needs_signal(t.replace(' | ', '\t'))
        c('сигнал: старт / вхід Codex / Lens_validate → потрібен рядок', ns('M | tools/claude-code/start_facts.py\nM | kernel/Lens_validate.py') == ['tools/claude-code/start_facts.py', 'kernel/Lens_validate.py'])
        c('сигнал: новий прилад → потрібен (правило дозволу продукту)', ns('A | tools/claude-code/new_tool.py') == ['tools/claude-code/new_tool.py (новий прилад)'])
        c('сигнал: прибраний чи перейменований прилад → потрібен', ns('D | tools/x.sh\nR100 | tools/claude-code/a.py | tools/claude-code/b.py') == ['tools/x.sh (прибраний прилад)', 'tools/claude-code/a.py (прибраний прилад)', 'tools/claude-code/b.py (новий прилад)'])
        c('сигнал: правка гачка з клону ядра, шаблон (WATCH), .md → тиша', ns('M | tools/claude-code/hooks/ctx_watch.py\nM | tools/claude-code/templates/x.md\nA | tools/claude-code/templates/y.sh\nM | kernel/Lens_INDEX.md') == [])
        # reach (S89)
        os.makedirs(os.path.join(CORE, 'tools/claude-code/hooks')); os.makedirs(os.path.join(CORE, 'reviews'))
        W('tools/claude-code/hooks/lens-hooks.sh', '# old.py у коментарі\npython3 "$h/../inner.py"\necho "поклич руками manual.py потім"\n')
        W('tools/claude-code/inner.py', 'import deep\n'); W('tools/claude-code/deep.py', 'x = 1\n')
        for f in ('manual', 'old', 'gate'): W(f'tools/claude-code/{f}.py', 'x = 1\n')
        W('kernel_rule.md', 'x\n'); W('reviews/INDEX.md', 'x\n'); W('tools/claude-code/templates/env_check_template.sh', 'c\n'); G('add', '.'); G('commit', '-qm', 'reach')
        PR = {'Prod': {'auto': True, 'frame': True, 'seal': True, 'tools': ['gate.py', 'doc_health.py'], 'date': 'x'}, 'Alone': {'auto': False, 'frame': True, 'seal': False, 'tools': [], 'date': 'x'},
              'New': {'auto': True, 'frame': False, 'seal': False, 'tools': [], 'date': 'x'}}
        L = reach('HEAD', PR); g_ = lambda k: next((x for x in L if x.startswith(k)), '')
        c('reach: гачок, його виклик і виклик виклику → «саме», з ланцюгом (зуб CS_INJECT=nochain)', all(x in g_('саме') for x in ('lens-hooks.sh', 'inner.py (← lens-hooks.sh)', 'deep.py (← inner.py)')))
        c('reach: згадка в коментарі чи в реченні — не виклик → «коли агент покличе»', 'manual.py' in g_('прилад') and 'old.py' in g_('прилад') and 'manual' not in g_('саме'))
        c('reach: прилад env_check → названо продукт; шаблон → після звірки; .md → знання', 'gate.py — Prod' in g_('на старті') and 'env_check_template.sh' in g_('лише після') and 'kernel_rule.md' in g_('правило'))
        c('reach: автономний — «не доходить», серед «саме» його нема', 'Alone' in g_('не доходить') and 'Alone' not in g_('саме'))
        W('reviews/INDEX.md', 'y\n'); G('commit', '-qam', 'своє'); c('reach: зміна лише для ядра (reviews/) → тиша', reach('HEAD', PR) == [])
        c('gaps: повний — «усе є», без каркаса — названо, автономний — названо', [x.split(' (')[0].split(': ')[1][:10] for x in gaps(PR)] == ['автономний', 'каркаса не', 'усе є'])
        os.makedirs(os.path.join(P, 'tools'), exist_ok=True); open(os.path.join(P, 'CLAUDE.md'), 'w').write('x'); open(os.path.join(P, 'tools/env_check.sh'), 'w').write('# manual.py\npython3 "$K/tools/claude-code/gate.py"\n')
        s_ = scan(P); c('scan: виклик у env_check — так, коментар — ні', s_['tools'] == ['gate.py'] and s_['auto'] and s_['frame'])
        rt = os.path.join(d, 'root'); subprocess.run(['git', 'init', '-q', os.path.join(rt, 'Bare')]); subprocess.run(['git', 'init', '-q', os.path.join(rt, 'Auto')])
        open(os.path.join(rt, 'Auto', 'CLAUDE.md'), 'w').write('автономний: ядро не підключається'); st_ = start(rt)
        for x in ('Old', 'Own'):
            os.makedirs(os.path.join(rt, x, 'tools')); subprocess.run(['git', 'init', '-q', os.path.join(rt, x)]); open(os.path.join(rt, x, 'CLAUDE.md'), 'w').write('x')
            open(os.path.join(rt, x, 'tools/env_check.sh'), 'w').write('core_sync.py check' if x == 'Own' else 'echo')
        s2 = start(rt); c('start: без каркаса — ⚠, без звірки в env_check — ⚠ «перша звірка», автономний і той, що звіряється сам, — тиша',
                          len(st_) == 1 and 'Bare' in st_[0] and len(s2) == 2 and any('Old' in x and 'печатки нема' in x for x in s2))
        W('tools/claude-code/inner.py', 'import deep  # v2\n'); G('commit', '-qam', 'правка'); os.environ['LENS_MARK_DIR'] = d
        J_ = {'tool_name': 'Bash', 'cwd': CORE, 'tool_input': {'command': 'git commit -m x'}}
        c('post: коміт в іншому репо → тиша, мітки не ставить (Sol №1)', post(dict(J_, cwd=os.path.join(rt, 'Bare'))) is None and not os.path.exists(os.path.join(d, 'lens-reach-last')))
        c('post: продукт — cwd, а коміт ядра через git -C → рядок', 'inner.py' in (post({'tool_name': 'Bash', 'cwd': os.path.join(rt, 'Bare'), 'tool_input': {'command': f'git -C {CORE} commit -m x'}}) or '')); os.remove(os.path.join(d, 'lens-reach-last'))
        p1, p2 = post(J_), post(J_)
        c('post: коміт ядра → рядок «діє», удруге на той самий HEAD — тиша; не коміт — тиша', p1 and 'inner.py' in p1 and p2 is None and post({'tool_name': 'Bash', 'tool_input': {'command': 'ls'}}) is None)
        R9 = 'Зроблено завісу запуску. ' * 30; S_ = lambda m, a=False: stop({'last_assistant_message': m, 'stop_hook_active': a})
        c('stop: коміт ядра, у звіті нема «діє» → block із переліком; повтор того ж ходу й коротка відповідь — тиша, борг лишається', 'inner.py' in (S_(R9) or '') and S_(R9, True) is None and S_('Так.') is None and S_(R9))
        S_('Новий хід.'); c('stop: хід уже зупиняв ІНШИЙ гачок (stop_hook_active) → наш однаково каже раз (Sol №2)', S_(R9, True) and S_(R9, True) is None)
        c('stop: порожнє «діє:» і цитата «> ядро: …» — не закривають (Sol №3)', S_(R9 + '\nядро: x · діє:\nДалі') and S_(R9 + '\n> ядро: приклад · діє: скрізь'))
        c('stop: «ядро: понесено → xreview.py, пошук для Sol» без «діє:» → block (звіт QR CC-31, 23.12)', S_(R9 + '\nядро: понесено → [`xreview.py`](x), пошук в інтернеті для Sol'))
        c('stop: «діє» в іншому рядку чи «не діє:» — не закриває', S_(R9 + '\nТема діє: у всіх') and S_(R9 + '\nядро: понесено → x · не діє: ніде'))
        c('stop: рядок «ядро: … · діє: …» закриває борг, далі тиша', S_(R9 + '\n**ядро:** понесено → xreview.py · діє: у всіх з наступної сесії') is None and S_(R9) is None)
        open(owe_file({}), 'w').write('x: y\n'); c('stop: рядок у нумерованому списку закриває (Sol №9)', S_(R9 + '\n1. **ядро:** x · діє: скрізь') is None and S_(R9) is None)
        G('reset', '-q', '--soft', 'HEAD~1'); c('post: HEAD зрушив не коміт (pull, reset) → тиша', post(J_) is None); G('commit', '-qm', 'правка')
        W('tools/claude-code/xreview_versions.json', '{}\n'); G('add', '.'); G('commit', '-qm', 'off'); c('reach: вимикач GPT — «саме» (Sol №2)', 'xreview_versions.json' in ' '.join(reach('HEAD', PR)))
        G('checkout', '-qb', 'side'); W('tools/claude-code/hooks/zz.py', 'x\n'); G('add', '.'); G('commit', '-qm', 'гачок'); G('checkout', '-q', '-'); W('reviews/INDEX.md', 'z\n'); G('commit', '-qam', 'інше'); base_ = G('rev-parse', 'HEAD')
        G('checkout', '-q', 'side'); G('merge', '-q', '--no-ff', '-m', "Merge remote-tracking branch 'origin/main' into side", '@{-1}'); c('reach: коміт злиття з main — видно свій гачок, не «лише для ядра»', 'zz.py' in ' '.join(reach('HEAD', PR)))
        G('rm', '-q', 'tools/claude-code/gate.py'); G('commit', '-qm', 'rm'); c('reach: прибраний прилад — названо, з продуктом, що його кличе (Sol №2)', any(x.startswith('прибрано') and 'gate.py — Prod' in x for x in reach('HEAD', PR)))
        open(os.path.join(rt, 'Old', 'tools/env_check.sh'), 'w').write('# core_sync.py підключимо згодом\n'); c('start: core_sync лише в коментарі — не виклик (Sol №5)', any('Old' in x for x in start(rt)))
    finally: CORE = old; os.environ.pop('LENS_MARK_DIR', None)
    for n, v in ok: print(('✓ ' if v else '✗ ') + n)
    bad = sum(1 for _, v in ok if not v); print(f'─── core_sync selftest: {len(ok) - bad}/{len(ok)} ───'); return 1 if bad else 0

if __name__ == '__main__':
    a = sys.argv[1:]; cmd = a[0] if a else ''; repo = a[1] if len(a) > 1 else '.'
    if cmd == 'selftest': sys.exit(selftest())
    if cmd == 'check':
        r = check(repo)
        if r: print(f'{r[0]} {r[1]}')
        sys.exit(0)
    if cmd == 'show': print(show(repo)); sys.exit(0)
    if cmd == 'seal': print(seal(repo)); sys.exit(0)
    if cmd == 'reach':
        ex = [a[i + 1] for i, x in enumerate(a[:-1]) if x == '--scan']; rng = next((x for i, x in enumerate(a[1:], 1) if x != '--scan' and a[i - 1] != '--scan'), 'HEAD')
        R = products(ex); print('\n'.join('діє ' + x for x in reach(rng, R)) or 'зміни лише для самого ядра'); sys.exit(0)
    if cmd == 'start': print('\n'.join(start(repo))); sys.exit(0)
    if cmd == 'gaps': print('\n'.join(gaps())); sys.exit(0)
    if cmd == 'post':
        try: m = post(json.load(sys.stdin))
        except Exception as e: m = None; print(f'core_sync post: {type(e).__name__}: {e}', file=sys.stderr)
        if m: print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PostToolUse', 'additionalContext': m}}, ensure_ascii=False))
        sys.exit(0)
    if cmd == 'stop':
        try: m = stop(json.load(sys.stdin))
        except Exception as e: m = None; print(f'core_sync stop: {type(e).__name__}: {e}', file=sys.stderr)
        if m: print(json.dumps({'decision': 'block', 'reason': m}, ensure_ascii=False))
        sys.exit(0)
    print('core_sync.py reach [<sha>|a..b] [--scan <тека>] | gaps | check|show|seal [<репо>] | selftest'); sys.exit(2)
