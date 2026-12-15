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
# Запуск: python3 <ядро>/tools/claude-code/core_sync.py check|show|seal [<репо>]   ·   selftest (зуб — CS_INJECT=blind: зміни не бачить)
# Вихід check: 0 завжди (рядок — порада старту; ✗ робить warn_owner, коли прострочене без власника).
import datetime, os, re, subprocess, sys, tempfile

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

def git(*a, cwd=None):
    r = subprocess.run(['git', '-C', cwd or CORE, *a], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()

def read_seal(repo):
    try: t = open(os.path.join(repo, SEAL), encoding='utf-8').read().split()
    except OSError: return None, None
    return (t[0] if t else None), (t[1] if len(t) > 1 else None)

def changes(sha):
    """→ [(sha, дата, тема)] комітів ядра після печатки, що стосуються продуктів (WATCH або «Продукти:»); None — печатки нема в клоні."""
    if git('cat-file', '-e', f'{sha}^{{commit}}')[0]: return None
    a = git('log', '--format=%h %ad %s', '--date=format:%d.%m', f'{sha}..HEAD', '--', *WATCH)[1].splitlines()
    b = git('log', '--format=%h %ad %s', '--date=format:%d.%m', '-E', f'--grep={TRAILER}', f'{sha}..HEAD')[1].splitlines()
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
        open(os.path.join(P, SEAL), 'w').write('deadbee 01.12.2026\n'); r = check(P)
        c('печатки нема в клоні (обрізаний) → ⓘ «не перевірено», не ⚠', r and r[0] == 'ⓘ')
        c('ядро само собі — тиша', check(CORE) is None)
        ns = lambda t: needs_signal(t.replace(' | ', '\t'))
        c('сигнал: старт / вхід Codex / Lens_validate → потрібен рядок', ns('M | tools/claude-code/start_facts.py\nM | kernel/Lens_validate.py') == ['tools/claude-code/start_facts.py', 'kernel/Lens_validate.py'])
        c('сигнал: новий прилад → потрібен (правило дозволу продукту)', ns('A | tools/claude-code/new_tool.py') == ['tools/claude-code/new_tool.py (новий прилад)'])
        c('сигнал: прибраний чи перейменований прилад → потрібен', ns('D | tools/x.sh\nR100 | tools/claude-code/a.py | tools/claude-code/b.py') == ['tools/x.sh (прибраний прилад)', 'tools/claude-code/a.py (прибраний прилад)', 'tools/claude-code/b.py (новий прилад)'])
        c('сигнал: правка гачка з клону ядра, шаблон (WATCH), .md → тиша', ns('M | tools/claude-code/hooks/ctx_watch.py\nM | tools/claude-code/templates/x.md\nA | tools/claude-code/templates/y.sh\nM | kernel/Lens_INDEX.md') == [])
    finally: CORE = old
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
    print('core_sync.py check|show|seal [<репо>] | selftest'); sys.exit(2)
