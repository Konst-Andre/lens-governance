#!/usr/bin/env python3
# живе доки: «ПЕРШИЙ ХІД» сесії робить машина, а не текст стартового (START-1, Konst EquipLens S74 12.12.2026:
#   «те, що тримається лише на стартовому, — у постійні напрацювання; зайве — підчистити; сторож у тіні, чи не стало гірше»).
# Що робить:
#   start <корінь>   — диспетчер старту ядра (lens-hooks.sh env_all, лише source=startup): для кожного репо з самері S<N>
#                      (1) гілка харнеса ⟂ гілка попередньої сесії (шапка самері «Гілка харнеса — `…`»): позаду й дерево чисте →
#                          fast-forward сам (лише гілка харнеса; main = деплой не чіпає); розійшлись — ⚠;
#                      (2) самері іншої сесії → рядок «народи S<N+1>, витісни S<N-1>» з готовими шляхами;
#                      (3) нова сесія → іспит нового агента фоном (handoff_exam.py run; модель · effort · ціна — у рядку старту,
#                          «так» Konst S74 12.12 на запуск машиною; вимикач LENS_EXAM_AUTO=0).
#   lint <самері>    — сторож у ТІНІ (лише ⓘ, не блокує; строк тіні — ⏰ 12.01.2027 у kernel/Lens_governance_CHERGA.md `START-1`:
#                      тоді ⚠ або прибрати — dev.to «self-expiring report-only CI gates», 12.12.2026): стартове §6 ⟂ шаблон —
#                      довжина, кроки, які робить машина, правила з датою лише в стартовому, дублі з CLAUDE.md репо. Кличе handoff_check revision.
#   selftest
# Дім правила першого ходу — tools/claude-code/CLAUDE_CODE.md «Старт сесії — машина»; шаблон стартового — templates/SUMMARY_template.md §6.
import os, re, subprocess, sys, tempfile
from pathlib import Path

KERNEL = Path(__file__).resolve().parents[2]
SUMMARY = re.compile(r'^(?P<pre>.+_S)(?P<n>\d+)_(?P<tag>[^/]+)\.md$')
BRANCH = re.compile(r'Гілка харнеса — `([^`]+)`')
SID = re.compile(r'`session_(\w+)`')
EXAM = ('claude-haiku-5-5', 'medium', '≈ $0,15–0,30 (заміри), стеля $1,00')
START_MAX = 8          # рядків стартового: шаблон — 4, запас на «Чекає Konst» і продуктове
MACHINE = {'env_check.sh': 'гейти старту кличе диспетчер', 'ls-remote': 'гілки звіряє start_facts', 'handoff_exam.py run': 'іспит запускає start_facts',
           'xreview.py state': 'Codex звіряє xreview setup', 'git mv': 'витіснення самері називає start_facts', 'codex_login.sh': 'вхід Codex називає xreview setup'}


def git(r, *a, t=30):
    try:
        return subprocess.run(['git', '-C', str(r), *a], capture_output=True, text=True, timeout=t, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(a, 124, '', 'тайм-аут')


def summaries(repo):
    out = []
    for f in Path(repo, 'sessions').glob('*.md'):
        m = SUMMARY.match(f.name)
        if m: out.append((int(m['n']), f))
    return sorted(out)


def sid_now():
    s = os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID', '')
    return s.split('_', 1)[1] if '_' in s else ''


def branch_facts(repo, prev):
    """→ рядки. Fast-forward гілки харнеса до гілки попередньої сесії — сам, коли це лише перемотка вперед і дерево чисте."""
    cur = git(repo, 'branch', '--show-current').stdout.strip()
    if not prev or prev == cur:
        return []
    if cur in ('', 'main', 'master'):   # аудит Sonnet 12.12 №19: main = деплой, detached — не перемотуємо
        return [f'⚠ гілка харнеса «{cur or "detached"}» — не перемотую; попередня — `{prev}`']
    fr = git(repo, 'fetch', '-q', 'origin', prev)
    if fr.returncode:   # №3: «нема на origin» ≠ збій мережі
        if "couldn't find remote ref" in fr.stderr:
            return [f'ⓘ гілки попередньої сесії `{prev}` на origin нема — звіряти нема з чим']
        return [f'⚠ git fetch `{prev}` не вдався ({(fr.stderr.strip() or "тайм-аут")[:80]}) — звір руками: git fetch origin {prev}']
    head, other = git(repo, 'rev-parse', 'HEAD').stdout.strip(), git(repo, 'rev-parse', 'FETCH_HEAD').stdout.strip()
    if head == other:
        return [f'✓ гілка харнеса `{cur}` ≡ `{prev}`']
    anc = lambda a, b: git(repo, 'merge-base', '--is-ancestor', a, b).returncode == 0
    n = git(repo, 'rev-list', '--count', f'{head}..{other}').stdout.strip()
    if anc(head, other):
        if git(repo, 'status', '--porcelain', '--untracked-files=no').stdout.strip():
            return [f'⚠ гілка харнеса позаду `{prev}` на {n} — дерево брудне, fast-forward руками: git merge --ff-only origin/{prev}']
        ok = git(repo, 'merge', '--ff-only', '-q', other).returncode == 0
        return [f'✓ гілку харнеса `{cur}` перемотано до `{prev}` ({n} комітів, {other[:7]}; main не чіпав) — push з першим комітом' if ok
                else f'⚠ fast-forward до `{prev}` не вдався — руками: git merge --ff-only origin/{prev}']
    if anc(other, head):
        return [f'✓ гілка харнеса вже містить `{prev}`']
    return [f'⚠ гілка харнеса `{cur}` і `{prev}` розійшлись — звір руками (git log --oneline HEAD...origin/{prev})']


def repo_facts(repo, sid):
    """→ (рядки, нова сесія?)."""
    ss = summaries(repo)
    if not ss:
        return [], False
    head = ss[-1][1].read_text(encoding='utf-8', errors='replace')[:3000]
    prev = BRANCH.search(head)
    lines = branch_facts(repo, prev.group(1) if prev else '')
    ss = summaries(repo); n, f = ss[-1]   # №4 (а): після fast-forward самері могло стати новішим
    head = f.read_text(encoding='utf-8', errors='replace')[:3000]; was = SID.search(head)
    new = bool(sid) and not (was and was.group(1) == sid)
    if new:
        m = SUMMARY.match(f.name); nxt = f'sessions/{m["pre"]}{n + 1}_<ТЕМА>.md'
        old = [g for k, g in ss[:-1]]
        out = f' · витісни {old[-1].relative_to(repo).as_posix()} → archive/summaries/ (git mv) + рядок INDEX, шляхи — греп по всіх репо' if old else ''
        lines.append(f'⚠ народи S{n + 1} першим комітом: {nxt} (попереднє — {f.relative_to(repo).as_posix()}){out}')
    return lines, new


def start(root, launch=True):
    sid, out, new = sid_now(), [], False
    for r in sorted(Path(root).iterdir()):
        if not (r / '.git').exists() or (r / '.git' / 'lens-readonly').exists():
            continue
        try:   # №2: збій одного репо — ✗ рядком, не тиша для всіх
            ls, nw = repo_facts(r, sid)
        except Exception as e:
            ls, nw = [f'✗ перший хід не порахувався: {type(e).__name__}: {str(e)[:120]} — python3 <ядро>/tools/claude-code/start_facts.py start'], False
        new |= nw
        if ls: out.append(f'── {r.name} · перший хід ──'); out += ls
    warn = any(l.startswith(('⚠', '✗')) and 'народи' not in l for l in out)   # «народи» — дія агента, не вада гілки
    if new and warn:   # аудит 3 №6: гілка не звірена — іспит дав би хибні «незрозуміло»
        out.append('ⓘ іспит не запущено: спершу ⚠ гілки вище; тоді python3 <ядро>/tools/claude-code/handoff_exam.py run')
    elif new and os.environ.get('LENS_EXAM_AUTO', '1') != '0':
        log = Path(tempfile.gettempdir(), f'lens-exam-auto-{sid or "nosid"}.txt')
        if log.exists():   # №6: замок — іспит цієї сесії вже запущено
            return out + [f'ⓘ іспит цієї сесії вже запущено — {log}; стан: python3 <ядро>/tools/claude-code/handoff_exam.py state']
        if launch:
            subprocess.Popen(['python3', str(KERNEL / 'tools/claude-code/handoff_exam.py'), 'run', str(root), '--model', EXAM[0], '--effort', EXAM[1]],   # №7: той самий ідентифікатор, що в рядку (П1)
                             stdout=open(log, 'w'), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True, cwd=str(root))
        out.append(f'ⓘ іспит нового агента запущено машиною: {EXAM[0]} · {EXAM[1]} · {EXAM[2]} · знімок HEAD до коміту народження; '
                   f'вивід — {log} (порожній, доки йде; готово — рядок «іспит … незрозуміло N»); сам `run` не кличеш; '
                   f'стан — python3 <ядро>/tools/claude-code/handoff_exam.py state; вироки — handoff_exam.py verdict <файл «N ✓|✗ `шлях:рядок` чому»>')
    return out


def start_block(text):
    m = re.search(r'## §6[^\n]*\n+```(?:text)?\n(.*?)\n```', text, re.S)
    return m.group(1) if m else ''


def lint(summary, claude_md=None):
    """Сторож у тіні: лише ⓘ — що в стартовому зайве чи живе лише там."""
    p = Path(summary); t = p.read_text(encoding='utf-8', errors='replace'); blk = start_block(t)
    if not blk:
        return ['ⓘ стартове: блоку §6 нема']
    lines = [l for l in blk.split('\n') if l.strip()]
    out = []
    if len(lines) > START_MAX:
        out.append(f'ⓘ стартове: {len(lines)} рядків > {START_MAX} — шаблон 4 (`tools/claude-code/templates/SUMMARY_template.md` §6)')
    for k, why in MACHINE.items():
        if k in blk: out.append(f'ⓘ стартове: «{k}» — {why}; у стартовому зайве')
    for d in sorted(set(re.findall(r'\(Konst[^)]{0,40}?\d{2}\.\d{2}[^)]*\)', blk))):
        out.append(f'ⓘ стартове: правило з датою {d[:50]} — є дім поза стартовим? (стартове — не дім)')
    cm = Path(claude_md) if claude_md else p.parent.parent / 'CLAUDE.md'
    if cm.exists():
        words = re.findall(r'\w+', cm.read_text(encoding='utf-8', errors='replace').lower())
        grams = {' '.join(words[i:i + 7]) for i in range(len(words) - 6)}
        for l in lines:
            w = re.findall(r'\w+', l.lower())
            hit = sum(' '.join(w[i:i + 7]) in grams for i in range(max(0, len(w) - 6)))
            if hit >= 2:
                out.append(f'ⓘ стартове: «{l[:50]}…» повторює CLAUDE.md ({hit} збігів по 7 слів) — посилання замість копії')
    return out


def selftest():
    ok = bad = 0
    def t(name, cond):
        nonlocal ok, bad
        ok, bad = (ok + 1, bad) if cond else (ok, bad + 1); print(('✓ ' if cond else '✗ ') + name)
    def sh(d, *c): subprocess.run(c, cwd=d, check=True, capture_output=True)
    keep = os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID')
    with tempfile.TemporaryDirectory() as td:
        orig = Path(td, 'origin.git'); sh(td, 'git', 'init', '-q', '--bare', str(orig))
        r = Path(td, 'root', 'Prod'); r.mkdir(parents=True); (r / 'sessions').mkdir()
        sh(r, 'git', 'init', '-q', '-b', 'main'); sh(r, 'git', 'config', 'user.email', 't@t'); sh(r, 'git', 'config', 'user.name', 't')
        sh(r, 'git', 'remote', 'add', 'origin', str(orig))
        (r / 'CLAUDE.md').write_text('Гілка: робота на гілці claude, main лише з так Konst коміт у main це деплой воркера\n')
        s = r / 'sessions' / 'P_session_summary_S7_A.md'; (r / 'sessions' / 'P_session_summary_S6_Z.md').write_text('x')
        s.write_text('# S7\n> Сесія: нова (`session_AAA`). Гілка харнеса — `claude/old`.\n\n## §6 · Стартове\n\n```text\nP — нова сесія.\n'
                     'Старт: bash tools/env_check.sh → самері.\nГілка: робота на гілці claude, main лише з так Konst коміт у main це деплой воркера.\n'
                     'прев\'ю — лише так (Konst 04.12).\n```\n')
        sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'a'); sh(r, 'git', 'push', '-q', 'origin', 'main')
        sh(r, 'git', 'checkout', '-qb', 'claude/old'); (r / 'x.txt').write_text('1'); sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'b')
        sh(r, 'git', 'push', '-q', 'origin', 'claude/old'); sh(r, 'git', 'checkout', '-q', 'main'); sh(r, 'git', 'checkout', '-qb', 'claude/new')
        try:
            os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'cse_BBB'
            out = start(Path(td, 'root'), launch=False)
            t('позаду й дерево чисте — fast-forward сам', any('перемотано до `claude/old`' in l for l in out) and (r / 'x.txt').exists())
            t('main не чіпає', git(r, 'rev-parse', 'main').stdout == git(r, 'rev-parse', 'origin/main').stdout)
            t('нова сесія — «народи S8» і витіснення S6', any('народи S8' in l and 'S6_Z.md' in l for l in out))
            t('рядок іспиту — команда стану й вироків', any('handoff_exam.py state' in l and 'verdict' in l for l in out))
            t('нова сесія — іспит з моделлю й ціною в рядку', any('іспит нового агента запущено машиною: claude-haiku-5-5 · medium' in l for l in out))
            os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'cse_AAA'
            out = start(Path(td, 'root'), launch=False)
            t('та сама сесія (resume) — ні народження, ні іспиту', not any('народи' in l or 'іспит' in l for l in out))
            sh(r, 'git', 'reset', '-q', '--hard', 'main'); (r / 'CLAUDE.md').write_text('брудно'); (r / 'u.txt').write_text('неіндексований — не бруд'); os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'cse_CCC'
            out = start(Path(td, 'root'), launch=False)
            t('брудне дерево — не перемотує, ⚠ руками', any('дерево брудне' in l for l in out) and not (r / 'x.txt').exists())
            t('⚠ гілки — іспит не запускає (хибні «незрозуміло»)', any('іспит не запущено' in l for l in out) and not any('запущено машиною' in l for l in out))
            os.environ['LENS_EXAM_AUTO'] = '0'; out = start(Path(td, 'root'), launch=False); os.environ.pop('LENS_EXAM_AUTO')
            t('вимикач LENS_EXAM_AUTO=0 — без іспиту', not any('запущено машиною' in l for l in out))
            sh(r, 'git', 'checkout', '-q', 'CLAUDE.md'); (r / 'z.txt').write_text('3'); sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'z')
            out = start(Path(td, 'root'), launch=False)
            t('розійшлись — ⚠, нічого не робить', any('розійшлись' in l for l in out))
            sh(r, 'git', 'checkout', '-q', 'main'); out = start(Path(td, 'root'), launch=False)
            t('харнес на main — не перемотує (main = деплой)', any('не перемотую' in l for l in out))
            g = globals()['repo_facts']; globals()['repo_facts'] = lambda *a: 1 / 0
            out = start(Path(td, 'root'), launch=False); globals()['repo_facts'] = g
            t('збій репо — ✗ рядком, не тиша', any(l.startswith('✗ перший хід') for l in out))
        finally:
            os.environ.pop('CLAUDE_CODE_REMOTE_SESSION_ID', None)
            if keep: os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = keep
        lt = lint(s)
        t('тінь: кроки машини в стартовому — ⓘ', any('env_check.sh' in l for l in lt))
        t('тінь: правило з датою — ⓘ', any('правило з датою' in l for l in lt))
        t('тінь: дубль CLAUDE.md — ⓘ', any('повторює CLAUDE.md' in l for l in lt))
        t('тінь: лише ⓘ, не блокує', all(l.startswith('ⓘ') for l in lt))
        s.write_text('## §6 · Стартове\n\n```text\nP — нова сесія. Правила — CLAUDE.md.\nЗАРАЗ — самері §0 п.0.\n```\n')
        t('тінь: чисте стартове — тиша', lint(s) == [])
    print(f'selftest {ok}/{ok + bad}')
    return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['start']:
        print('\n'.join(start(a[1] if len(a) > 1 else '/home/user')))
    elif a[:1] == ['lint'] and len(a) > 1:
        print('\n'.join(lint(a[1])))
    elif a[:1] == ['selftest']:
        sys.exit(selftest())
    else:
        print('start <корінь> · lint <самері> · selftest'); sys.exit(2)
