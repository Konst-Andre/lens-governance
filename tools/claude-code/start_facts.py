#!/usr/bin/env python3
# живе доки: «ПЕРШИЙ ХІД» сесії робить машина, а не текст стартового (START-1, Konst EquipLens S74 12.12.2026:
#   «те, що тримається лише на стартовому, — у постійні напрацювання; зайве — підчистити; сторож у тіні, чи не стало гірше»).
# Що робить:
#   start <корінь>   — диспетчер старту ядра (lens-hooks.sh env_all, лише source=startup): для кожного репо з живим самері
#                      (спільний розбір handoff_check.live_summary: sessions/ з підтеками · docs/summary/)
#                      (1) продукт: гілка харнеса ⟂ гілка попередньої сесії (origin/claude/* за найновішим самері; запасна — шапка
#                          «Гілка харнеса — `…`»): позаду й дерево чисте → fast-forward сам (main = деплой не чіпає); інакше — ⚠;
#                      (2) самері іншої сесії (трейлер Claude-Session; запасна — `session_<id>` шапки) → «народи S<N+1>, витісни S<N-1>»;
#                          ядро (sessions/Lens_gov/…_<ТЕМА>_<ДДММ>.md) — лише в сесії ядра: «нове самері ядра»; docs/summary/ — «поруч, та сама форма»;
#                      (1б) S85: старі origin/claude/*, що повністю входять у поточну (ядро — у origin/main), → ⓘ «видали конектором gh_branch»
#                          з expected_head; злита, але молодша за 2 доби → ⓘ із сесією автора й готовим викликом; не входять → ⚠ «гілка поза поточною» (sweep_branches);
#                      (3) нова сесія → іспит нового агента фоном (handoff_exam.py run; модель · effort · ціна — у рядку старту,
#                          «так» Konst S74 12.12 на запуск машиною; вимикач LENS_EXAM_AUTO=0).
#   lint <самері>    — сторож: ⚠ на ревізії, не блокує, на старті не друкується (S85); вирок — ⏰ 12.01.2027 у kernel/Lens_governance_CHERGA.md `START-1`:
#                      тоді ⚠ або прибрати — dev.to «self-expiring report-only CI gates», 12.12.2026): стартове §6 ⟂ шаблон —
#                      довжина, кроки, які робить машина, правила з датою лише в стартовому, дублі з CLAUDE.md репо. Кличе handoff_check revision.
#   lint-history <репо> — журнал тіні з git (№12): сторож по стартових усіх самері, живих і архівних → tsv «дата · самері · знахідка · вирок»;
#                      вирок ставить сесія ⏰ 12.01.2027 (у /tmp журнал гинув би з контейнером).
#   selftest
# Дім правила першого ходу (і що робити з ⚠ гілки) — tools/claude-code/CLAUDE_CODE.md, рядок start_facts.py у «Прилади — старт сесії»;
# шаблон стартового — templates/SUMMARY_template.md §6; бриф — archive/summaries/Lens_gov/Lens_kernel_BRIEF_START-1_closed.md.
import os, re, shutil, subprocess, sys, tempfile, time
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import handoff_check as hc   # один розбір самері, стартового й сесії (аудит Sonnet 12.12 №20)

KERNEL = Path(__file__).resolve().parents[2]
SUMMARY = re.compile(r'^(?P<pre>.+_S)(?P<n>\d+)_(?P<tag>[^/]+)\.md$')
BRANCH = re.compile(r'Гілка харнеса — `([^`]+)`')
SID = re.compile(r'`session_(\w+)`')
RULE = 'правило «гілка розійшлась / брудне» — tools/claude-code/CLAUDE_CODE.md рядок start_facts.py'   # №10: один дім правила дій
EXAM = ('claude-haiku-5-5', 'medium', '≈ $0,15–0,30 (заміри), стеля $1,00')
_DUO = re.search(r"(?m)^DUO = .*'(\w+)'", (Path(__file__).parent / 'handoff_exam.py').read_text(encoding='utf-8')).group(1)   # один перемикач — DUO в handoff_exam.py
EXAM2 = (os.environ.get('LENS_EXAM_SECOND') or _DUO, {'sol': '≈ $0,36–0,44 · 9–11 кредитів Codex, ≈ 1 % тижня ChatGPT, 202–248 с (заміри 24–31.12)', 'terra': '≈ $0,08 · ≈ 2 кредити Codex, 86–89 с (заміри S82)'}.get(_DUO, ''))   # друга модель іспиту (S82), коли є codex і вхід

def codex_ok():
    try:
        sys.path.insert(0, str(KERNEL / 'tools/claude-code')); import handoff_exam; return handoff_exam.codex_ok()
    except Exception: return False
def gpt_off():
    try: sys.path.insert(0, str(KERNEL / 'tools/claude-code')); import handoff_exam; return handoff_exam.gpt_off()
    except Exception: return ''
def codex_coming():
    """Codex ще ставиться, а вхід уже є (змінна CODEX_AUTH_JSON_B64 чи auth.json): EquipLens S85 17.12 — хук продукту поставив codex о 10:06:08,
    старт дивився о ≈10:05 (чекав ≤ 60 с) → Terra не стартувала, хоча вхід був (пропуск Konst). Тоді Terra чекає codex, як чекає входу."""
    return not gpt_off() and not shutil.which('codex') and bool(os.environ.get('CODEX_AUTH_JSON_B64') or os.path.isfile(os.path.expanduser('~/.codex/auth.json')))

LOGIN_WAIT = 900   # с: скільки Terra чекає входу Konst — код пристрою живе 15 хв (developers.openai.com/codex/auth · сторонні гайди, 15.12.2026)

def codex_login_line(launch=True):
    """Вхід Codex — першим рядком старту (Konst EquipLens S82 15.12.2026: «посилання й код одразу, щоб я авторизувався, поки ти працюєш»).
    codex є, входу нема → codex_login.sh (свій сеанс процесів: процес входу переживає гачок) → рядок «ВХІД CODEX» з посиланням і кодом.
    → (рядок | None, вхід видано так/ні). Вимикач LENS_CODEX_LOGIN=0; підстава для selftest — LENS_CODEX_LOGIN_CMD."""
    if gpt_off(): return None, False   # підписки GPT нема (xreview.py off, S89): ні коду входу, ні очікування codex
    cmd = os.environ.get('LENS_CODEX_LOGIN_CMD')
    # S83: гачок старту продукту ставить codex паралельно з диспетчером ядра (codex з'явився о 16:50:02, start_facts дивився о 16:49 —
    #   ні коду, ні Terra); чекаємо встановлення до LENS_CODEX_WAIT с (типово 60), тоді судимо.
    if not cmd and os.environ.get('LENS_CODEX_LOGIN', '1') != '0':
        for _ in range(int(os.environ.get('LENS_CODEX_WAIT', '60'))):
            if shutil.which('codex'): break
            time.sleep(1)
    if os.environ.get('LENS_CODEX_LOGIN', '1') == '0' or codex_ok() or not (cmd or shutil.which('codex')): return None, False
    if not (launch or cmd): return None, False
    try:
        r = subprocess.run(cmd if cmd else ['bash', str(KERNEL / 'tools/claude-code/codex_login.sh')], shell=bool(cmd), capture_output=True, text=True,
                           timeout=40, stdin=subprocess.DEVNULL, start_new_session=True)
        o = r.stdout
    except Exception as e: o = f'✗ {type(e).__name__}'
    u = re.search(r'ПОСИЛАННЯ: (\S+)', o); c = re.search(r'КОД: (\S+)', o); t = re.search(r'до (\d{1,2}:\d{2})', o)
    if not (u and c):
        return f'⚠ вхід Codex не видано ({(o.strip().splitlines() or ["тиша"])[-1][:120]}) — іспит лише Haiku; руками: bash <ядро>/tools/claude-code/codex_login.sh', False
    return (f'⚠ ВХІД CODEX — ОСТАННІМ ЗМІСТОМ першої відповіді (після нього — лише рядок «памʼять» і маркер), і на ньому хід закінчується (iOS показує проміжний текст переказом, без посилань і коду — Konst S83): '
            f'перша відповідь коротка — рядки ⚠ стану й код; перший хід (самері, push, вироки іспиту) — наступною відповіддю · посилання [вхід Codex]({u[1]}) · код `{c[1]}` окремим блоком коду · '
            f'діє до {t[1] if t else "≈ 15 хв"} (Київ), тапом у застосунку Claude · Terra-іспит стартує сам, щойно вхід є (чекає {LOGIN_WAIT // 60} хв), '
            f'нема — лише Haiku · codex_login.sh не кличеш: новий код скасує цей · підписки GPT більше нема → `xreview.py off "<чому>"`, і старт цього не питатиме'), True

START_MAX = 3          # рядків стартового: воно — вказівник (START-2; той самий поріг, що handoff_check 13г)
MACHINE = {'env_check.sh': 'гейти старту кличе диспетчер', 'ls-remote': 'гілки звіряє start_facts', 'handoff_exam.py run': 'іспит запускає start_facts',
           'xreview.py state': 'Codex звіряє xreview setup', 'git mv': 'витіснення самері називає start_facts', 'codex_login.sh': 'вхід Codex називає xreview setup'}


def git(r, *a, t=30):
    try:
        return subprocess.run(['git', '-C', str(r), *a], capture_output=True, text=True, timeout=t, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(a, 124, '', 'тайм-аут')


def summaries(d):
    """Самері з номером S<N> у теці d → [(N, шлях)] за номером."""
    out = []
    for f in Path(d).glob('*.md'):
        m = SUMMARY.match(f.name)
        if m: out.append((int(m['n']), f))
    return sorted(out)


def live(repo):
    """Живе самері — спільний розбір ядра (`handoff_check.live_summary`: sessions/ з підтеками, docs/summary/; за комітом, не за часом
    файла). Аудит Sonnet 12.12 №20: свій розбір бачив лише sessions/*_S<N>_*, тож ядро й продукти за шаблоном (docs/summary/) мовчали."""
    rel = hc.live_summary(str(repo))
    return Path(repo, rel) if rel else None


def is_kernel(repo):
    return Path(repo, 'kernel', 'Lens_INDEX.md').exists()


def sid_now():
    return hc.session_tail()


def summary_sids(repo, f):
    """Сесії, що комітили це самері (трейлер Claude-Session, як SESS-1 — №5), інакше `session_<id>` шапки; None — самері ще не в коміті."""
    rel = f.relative_to(repo).as_posix()
    if not git(repo, 'log', '-1', '--format=%h', '--', rel).stdout.strip():
        return None
    ids = set(re.findall(r'session_(\w+)', git(repo, 'log', '--format=%(trailers:key=Claude-Session,valueonly)', '--', rel).stdout))
    if not ids:
        m = SID.search(f.read_text(encoding='utf-8', errors='replace')[:3000])
        if m: ids.add(m.group(1))
    return ids


def newest_branch(repo, sdir):
    """№4 (б): гілка на origin (`claude/*`) з найновішим комітом у теці самері — новіша за HEAD. Харнес робить гілку від `main`,
    а самері попередньої сесії може жити лише на її гілці (`main` = деплой, лише з «так» Konst) — шапка самері з `main` тоді веде на стару гілку.
    Практика: стан між сесіями — файл прогресу + git (Anthropic «Effective harnesses for long-running agents», 12.12.2026); пошуку гілки
    за найновішим комітом джерела не дали — своє: шапка називає гілку, origin її перевіряє."""
    cur = git(repo, 'branch', '--show-current').stdout.strip()
    ls = git(repo, 'ls-remote', '--heads', 'origin', 'refs/heads/claude/*', t=20)
    heads = [l.split('\t')[1][len('refs/heads/'):] for l in ls.stdout.splitlines() if '\t' in l]
    heads = [h for h in heads if h != cur]
    if ls.returncode or not heads or len(heads) > 30:
        return None
    if git(repo, 'fetch', '-q', 'origin', *[f'+refs/heads/{h}:refs/remotes/origin/{h}' for h in heads], t=60).returncode:
        return None
    ct = lambda ref: int(git(repo, 'log', '-1', '--format=%ct', ref, '--', sdir).stdout.strip() or 0)
    best = max(heads, key=lambda h: ct(f'origin/{h}'))
    return best if ct(f'origin/{best}') > ct('HEAD') else None


def branch_facts(repo, prev, found=''):
    """→ рядки. Fast-forward гілки харнеса до гілки попередньої сесії — сам, коли це лише перемотка вперед і дерево чисте."""
    cur = git(repo, 'branch', '--show-current').stdout.strip()
    if not prev or prev == cur:
        return []
    if cur in ('', 'main', 'master'):   # аудит Sonnet 12.12 №19: main = деплой, detached — не перемотуємо
        return [f'⚠ гілка харнеса «{cur or "detached"}» — не перемотую; попередня — `{prev}`; що робити — {RULE}']
    fr = git(repo, 'fetch', '-q', 'origin', prev)
    if fr.returncode:   # №3: «нема на origin» ≠ збій мережі
        if "couldn't find remote ref" in fr.stderr:
            return [f'ⓘ гілки попередньої сесії `{prev}` на origin нема — звіряти нема з чим']
        return [f'⚠ git fetch `{prev}` не вдався ({(fr.stderr.strip() or "тайм-аут")[:80]}) — звір руками: git fetch origin {prev}']
    head, other = git(repo, 'rev-parse', 'HEAD').stdout.strip(), git(repo, 'rev-parse', 'FETCH_HEAD').stdout.strip()
    if head == other:
        return [f'✓ гілка харнеса `{cur}` ≡ `{prev}`{found}']
    anc = lambda a, b: git(repo, 'merge-base', '--is-ancestor', a, b).returncode == 0
    n = git(repo, 'rev-list', '--count', f'{head}..{other}').stdout.strip()
    if anc(head, other):
        if git(repo, 'status', '--porcelain', '--untracked-files=no').stdout.strip():
            return [f'⚠ гілка харнеса позаду `{prev}` на {n} — дерево брудне; що робити — {RULE}']
        ok = git(repo, 'merge', '--ff-only', '-q', other).returncode == 0
        return [f'✓ гілку харнеса `{cur}` перемотано до `{prev}` ({n} комітів, {other[:7]}; main не чіпав){found} — push з першим комітом' if ok
                else f'⚠ fast-forward до `{prev}` не вдався; що робити — {RULE}']
    if anc(other, head):
        return [f'✓ гілка харнеса вже містить `{prev}`{found}']
    return [f'⚠ гілка харнеса `{cur}` і `{prev}` розійшлись (git log --oneline HEAD...origin/{prev}); що робити — {RULE}']


SWEEP_SHOW = 10   # стільки гілок рядок називає поіменно (з sha); решта — «… ще N»

def sweep_branches(repo, skip=(), on_main=False):
    """→ рядки. S85 (Konst, «вже 5-й раз нагадую»; доручення 02.12 «гілки конектором — роби, не нагадуй»): старі `origin/claude/*`, що повністю
    входять у поточну роботу, — ⓘ з командою конектора (git-проксі й класифікатор не пускають `git push --delete`; дім процедури — CLAUDE_CODE.md
    «Видалити гілку на GitHub»). Входить = верхівка — предок HEAD після перемотки і предок гілки, що лишається на origin (main · поточна · `skip`);
    ядро й репо без самері (on_main) — предок origin/main. Не чіпає поточну, гілку, до якої перемотано (`skip`), і верхівку ≡ HEAD / origin/main
    (свіжа гілка живої паралельної сесії — як handoff_check (18)). Злита, але свіжа (< BR_DAYS) — ⓘ з сесією автора й готовим викликом: видаляти, коли та закінчила. Не входить — ⚠ без команди. Неглибокий клон ховає предка: спершу добираємо історію, не вийшло — ⓘ «не звірено» (зуб START_INJECT=shallow).
    Зуб: START_INJECT=nobranch — рядків нема."""
    if os.environ.get('START_INJECT') == 'nobranch':
        return []
    cur = git(repo, 'branch', '--show-current').stdout.strip()
    ls = git(repo, 'ls-remote', '--heads', 'origin', 'refs/heads/claude/*', t=20)
    heads = [(l.split('\t')[1][len('refs/heads/'):], l.split('\t')[0]) for l in ls.stdout.splitlines() if '\t' in l]
    heads = [(h, sha) for h, sha in heads if h != cur and h not in skip]
    if ls.returncode:
        return ['ⓘ гілки не звірено — GitHub не відповів на git ls-remote; повтори start_facts.py start']   # тиша читалась би як «чисто»
    if not heads:
        return []
    if git(repo, 'fetch', '-q', 'origin', '+refs/heads/main:refs/remotes/origin/main', '+refs/heads/claude/*:refs/remotes/origin/claude/*', t=60).returncode:
        return []
    shallow = lambda: git(repo, 'rev-parse', '--is-shallow-repository').stdout.strip() == 'true'
    if shallow() and os.environ.get('START_INJECT') != 'shallow':   # QR S36, 25.12: клон старту — 50 комітів, злита гілка виглядала «+2593 комітів»; повну історію env_check бере однаково, але вже після цього рядка
        git(repo, 'fetch', '-q', '--unshallow', 'origin', t=60)   # так само робить dorny/paths-filter (пошук 25.12.2026)
    rp = lambda ref: git(repo, 'rev-parse', '--verify', '-q', ref).stdout.strip()
    anc = lambda a, b: git(repo, 'merge-base', '--is-ancestor', a, b).returncode == 0
    head, main = rp('HEAD'), rp('refs/remotes/origin/main')
    keep = [k for k in ([main] if on_main else [main, rp(f'refs/remotes/origin/{cur}')] + [rp(f'refs/remotes/origin/{b}') for b in skip]) if k]
    gone, stray, young = [], [], []
    for h, sha in sorted(heads):
        if sha in (head, main):
            continue
        if keep and (on_main or anc(sha, head)) and any(anc(sha, k) for k in keep):
            al = os.environ.get('START_INJECT') != 'alive' and hc.branch_alive(str(repo), h, sha, main)
            if al == 'свіжа': young.append((h, sha))
            if al: continue   # аудит sonnet 24.12: старт радив прибрати живу гілку паралельної сесії
            gone.append((h, sha))
        else:
            stray.append((h, git(repo, 'rev-list', '--count', f'{main if on_main else head}..{sha}').stdout.strip() or '?'))
    url = git(repo, 'remote', 'get-url', 'origin').stdout.strip()
    m = re.search(r'Konst-Andre/([\w.-]+?)(?:\.git)?/?$', url)
    slug = f'Konst-Andre/{m.group(1) if m else Path(repo).name}'
    out = []
    if gone:
        more = f' … ще {len(gone) - SWEEP_SHOW} (gh_branch list)' if len(gone) > SWEEP_SHOW else ''
        out.append(f'ⓘ гілки, що повністю входять у {"origin/main" if on_main else "поточну"} (нічого не губиться): {len(gone)} — видали сам конектором '
                   f'Lens_GitHub gh_branch (action delete, repo {slug}): ' + ' · '.join(f'`{h}` (expected_head `{sha}`)' for h, sha in gone[:SWEEP_SHOW])
                   + more + '; не `git push --delete` (класифікатор і git-проксі не пускають); після — git ls-remote')
    for h, sha in young:   # Konst 29.12.2026 («чому ти їх не чистив»): вчорашню злиту гілку старт обминав мовчки. Вік не каже, чи сесія жива, — каже її стан
        who = re.findall(r'Claude-Session: \S*?(session_\w+)', git(repo, 'log', '-1', '--format=%B', sha).stdout)
        out.append(f'ⓘ злита гілка, свіжа (< {hc.BR_DAYS} діб): `{h}` — чи ще працює її сесія: '
                   + (f'claude-code-remote get_session `{who[-1]}`' if who else 'автора не видно — спитай Konst')
                   + f'; закінчила — видали сам: Lens_GitHub gh_branch {{"action":"delete","repo":"{slug}","name":"{h}","expected_head":"{sha}"}}; працює — не чіпай')
    if stray and shallow() and os.environ.get('START_INJECT') != 'shallow':   # історію не добрали — не знаємо, а не «поза поточною»
        out.append(f'ⓘ гілки не звірено — клон обрізаний: {len(stray)}; нічого не прибирай; git fetch --unshallow origin, тоді start_facts.py start')
        stray = []
    for h, n in stray:
        out.append(f'⚠ гілка поза поточною: `{h}` (+{n} комітів) — не зливай сам: показати Konst')
    return out


def repo_facts(repo, sid, kernel_session=False):
    """→ (рядки, нова сесія?). Продукт: гілка попередньої сесії → ff; самері іншої сесії → «народи». Ядро: самері — лише в сесії ядра
    (`kernel/wsd/Lens_governance_protocol.md` «Самері ядра несе лише ядро»); гілки не звіряє — ядро пише в `main` (його CLAUDE.md, `git pull`)."""
    f = live(repo)
    kern = is_kernel(repo)
    if not f or (kern and not kernel_session):
        return sweep_branches(repo, on_main=True), False
    lines, prev = [], ''
    if not kern:
        hb = BRANCH.search(f.read_text(encoding='utf-8', errors='replace')[:3000])
        nb = newest_branch(repo, f.parent.relative_to(repo).as_posix())
        prev = nb or (hb.group(1) if hb else '')
        found = f' (знайдено за найновішим самері на origin; шапка називала `{hb.group(1)}`)' if nb and hb and nb != hb.group(1) else ''
        lines = branch_facts(repo, prev, found)
        f = live(repo) or f   # №4 (а): після fast-forward самері могло стати новішим
        if not hb and not nb:
            lines.append(f'ⓘ шапка {f.relative_to(repo).as_posix()} без «Гілка харнеса — `…`» — гілку попередньої сесії не звірено (шаблон — templates/SUMMARY_template.md)')
    lines += sweep_branches(repo, (prev,) if prev else (), on_main=kern)
    ids = summary_sids(repo, f)
    new = bool(sid) and ids is not None and sid not in ids
    if new:
        rel = f.relative_to(repo).as_posix(); m = SUMMARY.match(f.name)
        if kern:
            lines.append(f'⚠ сесія ядра — нове самері першим комітом: {f.parent.relative_to(repo).as_posix()}/Lens_governance_session_summary_<ТЕМА>_{date.today():%d%m}.md '
                         f'(шапка — templates/SUMMARY_template.md); попереднє {rel} → archive/summaries/Lens_gov/ (git mv), коли його «живе доки» вичерпано')
        elif m:
            n = int(m['n']); old = [g for k, g in summaries(f.parent) if k < n]
            out = f' · витісни {old[-1].relative_to(repo).as_posix()} → archive/summaries/ (git mv) + рядок INDEX, шляхи — греп по всіх репо' if old else ''
            lines.append(f'⚠ народи S{n + 1} першим комітом: {f.parent.relative_to(repo).as_posix()}/{m["pre"]}{n + 1}_<ТЕМА>.md (попереднє — {rel}){out} · у стартовому це репо «лише читати» — не народжуй')
        elif re.search(r'сесія S\d+ продовжує тут', f.read_text(encoding='utf-8', errors='replace')[:1500]) and len(ids) <= 1:
            # Світло УЗ S29, 01.01.2027: попередня сесія народила самері наперед і так написала в шапці; друга пізніша сесія (≥ 2 автори) — уже нове
            lines.append(f'ⓘ самері вже народжене для цієї сесії: {rel} — пиши в нього (шапка: «продовжує тут»)')
        else:
            lines.append(f'⚠ нове самері першим комітом — поруч з {rel}, та сама форма імені (номер чи дата — за правилом репо); попереднє — за тим самим правилом')
    return lines, new


CODEX_REFRESH_DAYS = 8   # запасний шлях, коли строку ключа не видно; справжня мить — кінець access_token: 0.180.0 з last_refresh 22 дн. тому й чинним ключем вхід НЕ оновив (замір QR CC-31, 23.12.2026) # Codex оновлює токени, коли last_refresh старший за ≈ 8 дн. (learn.chatgpt.com/docs/auth/ci-cd-auth.md, 15.12.2026)

def codex_token_line(now=None, env=None, live=None):
    """Строк входу Codex зі змінної CODEX_AUTH_JSON_B64 (Konst EquipLens S83 ≈ 23:00: «треба, щоб агент нагадав мені змінити токен до цієї дати»).
    Документація OpenAI: після оновлення Codex пише нові токени в auth.json; збережену копію треба замінити оновленим файлом, не ділити її між
    машинами («another machine … rotated the token first» — причина пересіву). Тому: (а) живий auth.json контейнера свіжіший за копію в змінній →
    ⚠ копія застаріла, агент робить `codex_login.sh export` → файл Konst → Konst міняє змінну; (б) інакше — відлік до оновлення (≤ 2 дн. — ⚠).
    → рядок або None (змінної нема / не читається). Значень токенів не виводить."""
    import base64, datetime as dt, json
    env = os.environ if env is None else env
    raw = env.get('CODEX_AUTH_JSON_B64')
    if not raw: return None
    if gpt_off(): return 'ⓘ GPT вимкнено, а змінна CODEX_AUTH_JSON_B64 ще є — Konst: прибери її в Settings середовища (вона вже нічого не робить)'
    def lr(t):
        try: return dt.datetime.fromisoformat(str(json.loads(t).get('last_refresh', ''))[:19])
        except Exception: return None
    def ax(t):   # кінець access_token (JWT exp) — мить, коли Codex справді оновить вхід
        try: p = json.loads(t)['tokens']['access_token'].split('.')[1]; return dt.datetime.fromtimestamp(json.loads(base64.urlsafe_b64decode(p + '=' * (-len(p) % 4)))['exp'], dt.timezone.utc).replace(tzinfo=None)
        except Exception: return None
    try: e = lr(base64.b64decode(raw).decode('utf-8'))
    except Exception: e = None
    if not e: return '⚠ вхід Codex: змінна CODEX_AUTH_JSON_B64 не розбирається (не base64 auth.json чи нема last_refresh) — Konst: заміни її свіжим файлом'
    live = Path(live or Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex') / 'auth.json')
    lv = lr(live.read_text(encoding='utf-8')) if live.is_file() else None
    exp = ('bash <ядро>/tools/claude-code/codex_login.sh export <scratchpad>/codex_auth_b64.txt → файл Konst (SendUserFile) → Konst міняє змінну '
           'середовища CODEX_AUTH_JSON_B64 → файл видалити')
    if lv and lv > e:
        return (f'⚠ вхід Codex оновився в цьому контейнері ({lv:%d.%m %H:%M}), а змінна CODEX_AUTH_JSON_B64 — стара копія ({e:%d.%m}): наступна сесія '
                f'отримає застарілий токен і код пристрою. Агент, цим ходом: {exp}')
    now = now or dt.datetime.now(dt.timezone.utc).replace(tzinfo=None); due = ax(base64.b64decode(raw).decode('utf-8')) or e + dt.timedelta(days=CODEX_REFRESH_DAYS); d = (due - now).total_seconds() / 86400
    if d <= 2:
        return (f'⚠ вхід Codex зі змінної: оновлення токенів ≈ {due:%d.%m %H:%M} UTC ({"минуло" if d < 0 else f"за {d:.1f} дн."}) — після нього змінна застаріє. '
                f'Агент: перший запуск codex після цієї дати оновить вхід; тоді {exp}')
    return f'ⓘ вхід Codex зі змінної: оновлення токенів ≈ {due:%d.%m} (за {int(d)} дн.); після нього агент дасть Konst новий файл для змінної'

def start(root, launch=True):
    """Рядок входу Codex — першим (вище за блоки репо): агент віддає його Konst останнім текстом першої відповіді й закінчує хід (S83: iOS ховає проміжний текст)."""
    line, login = codex_login_line(launch)
    tok = codex_token_line()
    return ([line] if line else []) + ([tok] if tok else []) + _start(root, launch, login)


def _start(root, launch=True, login=False):
    sid, out, new = sid_now(), [], False
    repos = [r for r in sorted(Path(root).iterdir()) if (r / '.git').exists() and not (r / '.git' / 'lens-readonly').exists()]
    kernel_session = not any(not is_kernel(r) and live(r) for r in repos)   # сесія ядра — жодного продукту з самері поруч
    for r in repos:
        try:   # №2: збій одного репо — ✗ рядком, не тиша для всіх
            ls, nw = repo_facts(r, sid, kernel_session)
        except Exception as e:
            ls, nw = [f'✗ перший хід не порахувався: {type(e).__name__}: {str(e)[:120]} — python3 <ядро>/tools/claude-code/start_facts.py start'], False
        new |= nw
        if ls: out.append(f'── {r.name} · перший хід ──'); out += ls
    warn = any(l.startswith(('⚠', '✗')) and 'народи' not in l and 'гілка поза поточною' not in l for l in out)   # «народи» — дія агента; чужа гілка — не вада гілки харнеса
    if new and warn:   # аудит 3 №6: гілка не звірена — іспит дав би хибні «незрозуміло»
        out.append('ⓘ іспит не запущено: спершу ⚠ гілки вище; тоді python3 <ядро>/tools/claude-code/handoff_exam.py run')
    elif new and os.environ.get('LENS_EXAM_AUTO', '1') not in ('0', 'off'):
        log = Path(tempfile.gettempdir(), f'lens-exam-auto-{sid or "nosid"}.txt')
        if log.exists():   # №6: замок — іспит цієї сесії вже запущено
            return out + ['ⓘ іспит цієї сесії вже запущено; стан: python3 <ядро>/tools/claude-code/handoff_exam.py state']
        duo = codex_ok()   # S82 (Konst 15.12: «Хаукі разом з Терою»): є codex і вхід — Terra другою, своя мітка; нема — лише Haiku, без шуму
        wait = not duo and (login or codex_coming())   # вхід видано на старті чи codex ще ставиться (S85) — Terra чекає до LOGIN_WAIT с, знімок HEAD — зараз
        if launch:
            import exam_auto   # EXAM-3, Sol №3: стан іспиту старту — там само, де його читають `wait`, `state` і Stop
            exam_auto.adopt(['python3', str(KERNEL / 'tools/claude-code/handoff_exam.py'), 'run', str(root), '--model', EXAM[0], '--effort', EXAM[1]],   # №7: той самий ідентифікатор, що в рядку (П1)
                            str(log), hc.session_repos(str(root)), str(root))
            if duo or wait:
                subprocess.Popen(['python3', str(KERNEL / 'tools/claude-code/handoff_exam.py'), 'run', str(root), '--model', EXAM2[0], '--spare', '--max-turns', '120'] + (['--wait-login', str(LOGIN_WAIT)] if wait else []),
                                 stdout=open(f'{str(log)[:-4]}.{EXAM2[0]}.txt', 'w'), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True, cwd=str(root))
        out.append(f'ⓘ іспит нового агента запущено машиною: {EXAM[0]} · {EXAM[1]} · {EXAM[2]}'
                   + (f' + {EXAM2[0]} ({EXAM2[1]}{"; чекає входу Codex до " + str(LOGIN_WAIT // 60) + " хв" if wait else ""}; вирок — verdict <файл> --model {EXAM2[0]})' if duo or wait else '') + ' · знімок HEAD до коміту народження; '
                   f'відповідь прийде рядком, видно її лише після твоїх «рук» (handoff_exam.py sheet → hand <файл>); сам `run` не кличеш; '
                   f'стан — python3 <ядро>/tools/claude-code/handoff_exam.py state; вироки — handoff_exam.py verdict <файл «N ✓|✗ `шлях:рядок` «цитата» чому»>')
    return out


def lint(summary, claude_md=None):
    """Сторож стартового: ⚠ — що в стартовому зайве чи живе лише там. З тіні (ⓘ) — S85 17.12.2026: вирок lint-history — після START-1 (S75–S85) 0 ⓘ на 11 самері, до (S70–S73) 25 ⓘ, усі справжні; хибних 0 → ⚠ (правило ⏰ брифу START-1)."""
    p = Path(summary); t = p.read_text(encoding='utf-8', errors='replace'); blk = hc.starter(t) or ''
    if not blk:
        return ['⚠ стартове: блоку §6 нема']
    lines = [l for l in blk.split('\n') if l.strip()]
    out = []
    if len(lines) > START_MAX:
        out.append(f'⚠ стартове: {len(lines)} рядків > {START_MAX} — стартове лише вказівник (`tools/claude-code/templates/SUMMARY_template.md` §6)')
    for k, why in MACHINE.items():
        if k in blk: out.append(f'⚠ стартове: «{k}» — {why}; у стартовому зайве')
    for d in sorted(set(re.findall(r'\(Konst[^)]{0,40}?\d{2}\.\d{2}[^)]*\)', blk))):
        out.append(f'⚠ стартове: правило з датою {d[:50]} — є дім поза стартовим? (стартове — не дім)')
    cm = Path(claude_md) if claude_md else p.parent.parent / 'CLAUDE.md'
    if cm.exists():
        words = re.findall(r'\w+', cm.read_text(encoding='utf-8', errors='replace').lower())
        grams = {' '.join(words[i:i + 7]) for i in range(len(words) - 6)}
        for l in lines:
            w = re.findall(r'\w+', l.lower())
            hit = sum(' '.join(w[i:i + 7]) in grams for i in range(max(0, len(w) - 6)))
            if hit >= 2:
                out.append(f'⚠ стартове: «{l[:50]}…» повторює CLAUDE.md ({hit} збігів по 7 слів) — посилання замість копії')
    return out


def lint_history(repo):
    """№12: журнал тіні без /tmp (тінь promise-guard у /tmp загинула з контейнером — `hooks/promise-guard.sh` CLAIM_BLOCK): стартові всіх самері
    репо, живих і архівних, уже в git — сторож проганяється по них заднім числом (практика «corpus run → мітки справжнє / хибне → точність»,
    dev.to «Crafting trustworthy custom linter rules», 12.12.2026). → рядки tsv «дата · самері · знахідка · вирок»; вирок — порожній: його ставить
    сесія ⏰ 12.01.2027 (справжнє / хибне); хибних > 1 на 10 — прибрати, інакше ⚠ (поріг журналу гачків)."""
    out = []
    for d in ('sessions', 'docs/summary', 'archive/summaries'):
        for f in sorted(Path(repo, d).rglob('*.md')) if Path(repo, d).is_dir() else []:
            if 'summary' not in f.name.lower(): continue
            rel = f.relative_to(repo).as_posix()
            day = git(repo, 'log', '-1', '--format=%cs', '--', rel).stdout.strip() or '?'
            out += [f'{day}\t{rel}\t{x}\t' for x in lint(f, Path(repo, 'CLAUDE.md')) if 'блоку §6 нема' not in x]
    return sorted(out)


def selftest():
    ok = bad = 0
    def t(name, cond):
        nonlocal ok, bad
        ok, bad = (ok + 1, bad) if cond else (ok, bad + 1); print(('✓ ' if cond else '✗ ') + name)
    def sh(d, *c): subprocess.run(c, cwd=d, check=True, capture_output=True)
    keep = os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID')
    os.environ['GIT_COMMITTER_DATE'] = '2026-11-01T10:00:00Z'   # гілки фікстур — старі (branch_alive); жива — свій кейс
    xv = os.environ.get('XREVIEW_VERSIONS'); os.environ['XREVIEW_VERSIONS'] = os.path.join(tempfile.gettempdir(), 'lens-nema.json')   # S89: справжній вимикач GPT тестів не міняє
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
        sh(r, 'git', 'push', '-q', 'origin', 'claude/old:claude/part')   # S85: стара гілка, що входить у claude/old (b ⊂ b2)
        (r / 'y.txt').write_text('2'); sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'b2'); part = git(r, 'rev-parse', 'HEAD~1').stdout.strip()
        sh(r, 'git', 'push', '-q', 'origin', 'claude/old'); sh(r, 'git', 'checkout', '-q', 'main')
        sh(r, 'git', 'checkout', '-qb', 'claude/stray'); (r / 's.txt').write_text('s'); sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 's')
        sh(r, 'git', 'push', '-q', 'origin', 'claude/stray'); sh(r, 'git', 'push', '-q', 'origin', 'main:claude/fresh')   # fresh ≡ main — жива паралельна сесія
        sh(r, 'git', 'checkout', '-q', 'main'); sh(r, 'git', 'checkout', '-qb', 'claude/new'); sh(r, 'git', 'push', '-q', 'origin', 'claude/new')
        try:
            os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'cse_BBB'
            global codex_ok; _ck = codex_ok; codex_ok = lambda: True   # S82: є codex і вхід — Terra другою
            try: out = start(Path(td, 'root'), launch=False)
            finally: codex_ok = _ck
            t('позаду й дерево чисте — fast-forward сам', any('перемотано до `claude/old`' in l for l in out) and (r / 'x.txt').exists())
            sw = [l for l in out if 'повністю входять' in l]
            t('S85 гілки: входить у поточну після перемотки — ⓘ з конектором, назвою й expected_head', len(sw) == 1 and sw[0].startswith('ⓘ')
              and f'`claude/part` (expected_head `{part}`)' in sw[0] and 'gh_branch' in sw[0] and 'не `git push --delete`' in sw[0])
            t('S85 гілки: поточна, перемотана й ≡ main — не в переліку', bool(sw) and not any(f'`claude/{b}`' in sw[0] for b in ('new', 'old', 'fresh')))
            t('S85 гілки: не входить — ⚠ «поза поточною» з числом комітів, без команди видалення',
              any(l.startswith('⚠ гілка поза поточною: `claude/stray` (+1 комітів)') and 'gh_branch' not in l for l in out))
            t('S85 гілки: ⚠ чужої гілки не зупиняє іспит', any('запущено машиною' in l for l in out))
            t('main не чіпає', git(r, 'rev-parse', 'main').stdout == git(r, 'rev-parse', 'origin/main').stdout)
            t('нова сесія — «народи S8» і витіснення S6', any('народи S8' in l and 'S6_Z.md' in l for l in out))
            t('рядок іспиту — команда стану й вироків', any('handoff_exam.py state' in l and 'verdict' in l for l in out))
            t('нова сесія — іспит з моделлю й ціною в рядку', any('іспит нового агента запущено машиною: claude-haiku-5-5 · medium' in l for l in out))
            t('S82: є codex — іспит удвох: Haiku + друга модель, вирок --model, без шляхів до відповідей', any(f'+ {EXAM2[0]} (' in l and f'--model {EXAM2[0]}' in l for l in out))
            # S82 вхід Codex першим рядком: підставний codex_login (LENS_CODEX_LOGIN_CMD), входу нема (codex_ok → False)
            _ck = codex_ok; codex_ok = lambda: False
            try:
                os.environ['LENS_CODEX_LOGIN_CMD'] = 'echo "ПОСИЛАННЯ: https://auth.example/codex/device"; echo "КОД: ABCD-12345"; echo "діє 15 хв — до 16:05 за Києвом"'
                out = start(Path(td, 'root'), launch=False)
                t('S82 вхід: рядок ВХІД CODEX — першим, з посиланням markdown, кодом і часом', out[:1] and out[0].startswith('⚠ ВХІД CODEX — ОСТАННІМ ЗМІСТОМ')
                  and '[вхід Codex](https://auth.example/codex/device)' in out[0] and '`ABCD-12345`' in out[0] and 'до 16:05' in out[0])
                t('S82 вхід: ⚠ входу не зупиняє іспит; terra чекає входу', any('запущено машиною' in l and f'+ {EXAM2[0]} (' in l and 'чекає входу Codex до 15 хв' in l for l in out))
                os.environ['LENS_CODEX_LOGIN_CMD'] = 'echo "✗ код не прийшов за 20 с — мережа"; exit 1'
                out = start(Path(td, 'root'), launch=False)
                t('S82 вхід: код не прийшов — ⚠ «не видано» з причиною, іспит лише Haiku', out[0].startswith('⚠ вхід Codex не видано') and 'мережа' in out[0]
                  and not any('+ terra (' in l for l in out) and any('запущено машиною' in l for l in out))
                _ab = os.environ.pop('CODEX_AUTH_JSON_B64', None)   # EquipLens S88: справжня змінна за ≤ 2 дн. до оновлення дає свій ⚠ — тест вимикача червонів від дати, не від коду
                os.environ['LENS_CODEX_LOGIN'] = '0'; out = start(Path(td, 'root'), launch=False); os.environ.pop('LENS_CODEX_LOGIN')
                if _ab is not None: os.environ['CODEX_AUTH_JSON_B64'] = _ab
                t('S82 вхід: вимикач LENS_CODEX_LOGIN=0 — без рядка входу', not any('Codex' in l and l.startswith('⚠') for l in out))
            finally:
                codex_ok = _ck; os.environ.pop('LENS_CODEX_LOGIN_CMD', None)
            codex_ok = lambda: True
            try: out = start(Path(td, 'root'), launch=False)
            finally: codex_ok = _ck
            t('S82 вхід: вхід уже є — рядка входу нема, terra без очікування', not any('ВХІД CODEX' in l for l in out) and not any('чекає входу' in l for l in out))
            global codex_coming; _cc = codex_coming; codex_ok = lambda: False; codex_coming = lambda: os.environ.get('START_INJECT') != 'nocoming'
            os.environ['LENS_CODEX_LOGIN'] = '0'
            try: out = start(Path(td, 'root'), launch=False)
            finally: codex_ok = _ck; codex_coming = _cc; os.environ.pop('LENS_CODEX_LOGIN')
            t('S85: codex ще ставиться, вхід зі змінної є — terra чекає (не лише Haiku)', any('запущено машиною' in l and f'+ {EXAM2[0]} (' in l and 'чекає' in l for l in out))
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
        # №4б · №5 · №20: гілка лише на origin, сесія з трейлера, docs/summary/, ядро
        def shd(d, date, *c): subprocess.run(c, cwd=d, check=True, capture_output=True, env={**os.environ, 'GIT_COMMITTER_DATE': date, 'GIT_AUTHOR_DATE': date})
        with tempfile.TemporaryDirectory() as tdb:
            ob = Path(tdb, 'o.git'); sh(tdb, 'git', 'init', '-q', '--bare', str(ob))
            q = Path(tdb, 'root', 'Q'); (q / 'sessions').mkdir(parents=True)
            sh(q, 'git', 'init', '-q', '-b', 'main'); sh(q, 'git', 'config', 'user.email', 't@t'); sh(q, 'git', 'config', 'user.name', 't'); sh(q, 'git', 'remote', 'add', 'origin', str(ob))
            (q / 'sessions' / 'Q_session_summary_S7_A.md').write_text('# S7\n> `session_AAA`. Гілка харнеса — `claude/gone`.\n')
            sh(q, 'git', 'add', '-A'); shd(q, '2026-12-01T10:00:00', 'git', 'commit', '-qm', 'a\n\nClaude-Session: https://claude.ai/code/session_AAA'); sh(q, 'git', 'push', '-q', 'origin', 'main')
            sh(q, 'git', 'checkout', '-qb', 'claude/mid'); (q / 'sessions' / 'Q_session_summary_S8_B.md').write_text('# S8\n> `session_HDR`. Гілка харнеса — `claude/mid`.\n')
            sh(q, 'git', 'add', '-A'); shd(q, '2026-12-02T10:00:00', 'git', 'commit', '-qm', 'b\n\nClaude-Session: https://claude.ai/code/session_MID'); sh(q, 'git', 'push', '-q', 'origin', 'claude/mid')
            sh(q, 'git', 'checkout', '-q', 'main'); sh(q, 'git', 'checkout', '-qb', 'claude/next')
            try:
                os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'cse_NEW'
                out = start(Path(tdb, 'root'), launch=False)
                t('№4б: самері лише на гілці origin — знайдено, перемотано, «народи S9»', any('перемотано до `claude/mid`' in l and 'найновішим самері' in l for l in out) and any('народи S9' in l for l in out))
                os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'cse_MID'
                out = start(Path(tdb, 'root'), launch=False)
                t('№5: та сама сесія за трейлером коміту (шапка — інша) — без народження', not any('народи' in l for l in out))
                os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'cse_HDR'
                out = start(Path(tdb, 'root'), launch=False)
                t('№5: трейлер старший за шапку — чужа сесія народжує', any('народи S9' in l for l in out))
                (q / 'sessions' / 'Q_session_summary_S8_B.md').write_text('# S8 без шапки\n'); sh(q, 'git', 'add', '-A'); shd(q, '2026-12-03T10:00:00', 'git', 'commit', '-qm', 'c')
                out = start(Path(tdb, 'root'), launch=False)
                t('шапка без «Гілка харнеса» — ⓘ, не тиша', any('без «Гілка харнеса' in l for l in out))
                k = Path(tdb, 'root2', 'lens-governance'); (k / 'kernel').mkdir(parents=True); (k / 'sessions' / 'Lens_gov').mkdir(parents=True)
                (k / 'kernel' / 'Lens_INDEX.md').write_text('x'); (k / 'sessions' / 'Lens_gov' / 'Lens_governance_session_summary_SYN1_0912.md').write_text('# ядро\n')
                sh(k, 'git', 'init', '-q', '-b', 'main'); sh(k, 'git', 'config', 'user.email', 't@t'); sh(k, 'git', 'config', 'user.name', 't')
                sh(k, 'git', 'add', '-A'); sh(k, 'git', 'commit', '-qm', 'k\n\nClaude-Session: https://claude.ai/code/session_OLD')
                ok_ = Path(tdb, 'k.git'); sh(tdb, 'git', 'init', '-q', '--bare', str(ok_)); sh(k, 'git', 'remote', 'add', 'origin', str(ok_))
                sh(k, 'git', 'push', '-q', 'origin', 'main:claude/k-old')
                os.environ['GIT_COMMITTER_DATE'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()); (k / 'k1.txt').write_text('1'); sh(k, 'git', 'add', '-A'); sh(k, 'git', 'commit', '-qm', 'k1\n\nClaude-Session: https://claude.ai/code/session_LIVE')
                sh(k, 'git', 'push', '-q', 'origin', 'main:claude/k-live'); os.environ['GIT_COMMITTER_DATE'] = '2026-11-01T10:00:00Z'
                (k / 'k2.txt').write_text('2'); sh(k, 'git', 'add', '-A'); sh(k, 'git', 'commit', '-qm', 'k2')
                sh(k, 'git', 'push', '-q', 'origin', 'main')
                out = start(Path(tdb, 'root2'), launch=False)
                t('ядро (а): сесія ядра — «нове самері ядра» у sessions/Lens_gov/, без S<N>', any('сесія ядра — нове самері' in l and 'sessions/Lens_gov/Lens_governance_session_summary_<ТЕМА>_' in l for l in out))
                t('QR CC-34 гілки: влита, але молодша за 2 доби (жива паралельна сесія) — не радимо прибрати (зуб START_INJECT=alive)', not any('`claude/k-live`' in l and 'повністю входять' in l for l in out))
                t('29.12 гілки: свіжа злита — названа, з сесією автора й готовим викликом, не тиша', any('`claude/k-live`' in l and 'get_session `session_LIVE`' in l and '"expected_head":"' + git(k, 'rev-parse', 'HEAD~1').stdout.strip() in l for l in out))
                t('29.12 гілки: GitHub не відповів — ⓘ, не тиша', (sh(k, 'git', 'remote', 'set-url', 'origin', '/nema'), any('не відповів' in l for l in sweep_branches(k, on_main=True)), sh(k, 'git', 'remote', 'set-url', 'origin', str(ok_)))[1])
                t('S85 гілки ядра: предок origin/main — ⓘ з командою конектора', any(l.startswith('ⓘ') and 'origin/main' in l and '`claude/k-old`' in l and 'gh_branch' in l for l in out))
                sf = Path(tdb, 'shal'); sh(tdb, 'git', 'clone', '-q', '--depth', '1', '--branch', 'main', f'file://{ok_}', str(sf)); was = git(sf, 'rev-parse', '--is-shallow-repository').stdout.strip()
                sw = sweep_branches(sf, on_main=True)
                t('QR S36 гілки: клон старту обрізаний — злита гілка не «поза поточною» (зуб START_INJECT=shallow)', was == 'true' and not any('поза поточною' in l for l in sw) and any('`claude/k-old`' in l and l.startswith('ⓘ') for l in sw))
                a = Path(tdb, 'root2', 'AE'); (a / 'docs' / 'summary').mkdir(parents=True); (a / 'docs' / 'summary' / 'AE_SUMMARY_2026-12-01.md').write_text('# AE\n')
                sh(a, 'git', 'init', '-q', '-b', 'main'); sh(a, 'git', 'config', 'user.email', 't@t'); sh(a, 'git', 'config', 'user.name', 't')
                sh(a, 'git', 'add', '-A'); sh(a, 'git', 'commit', '-qm', 'ae\n\nClaude-Session: https://claude.ai/code/session_OLD')
                out = start(Path(tdb, 'root2'), launch=False)
                t('docs/summary/ (каркас не-Lens) — «нове самері поруч», не тиша', any('нове самері першим комітом — поруч з docs/summary/AE_SUMMARY' in l for l in out))
                (a / 'docs' / 'summary' / 'AE_SUMMARY_2026-12-01.md').write_text('# AE\n\nСтворено в кінці S28: сесія S29 продовжує тут.\n'); sh(a, 'git', 'commit', '-qam', 'a2\n\nClaude-Session: https://claude.ai/code/session_OLD')
                out = start(Path(tdb, 'root2'), launch=False)
                t('Світло УЗ S29: самері народжене наперед («продовжує тут») — ⓘ пиши в нього, не «нове»', any('самері вже народжене' in l for l in out) and not any('нове самері першим комітом — поруч' in l for l in out))
                (a / 'x').write_text('x'); (a / 'docs' / 'summary' / 'AE_SUMMARY_2026-12-01.md').open('a').write('z\n'); sh(a, 'git', 'add', '-A'); sh(a, 'git', 'commit', '-qm', 'a3\n\nClaude-Session: https://claude.ai/code/session_MID')
                out = start(Path(tdb, 'root2'), launch=False)
                t('Світло УЗ S29: його вже вела інша сесія — знову «нове самері»', any('нове самері першим комітом — поруч' in l for l in out))
                t('ядро в сесії продукту — мовчить (самері ядра веде сесія ядра)', not any('сесія ядра' in l for l in out))
            finally:
                os.environ.pop('CLAUDE_CODE_REMOTE_SESSION_ID', None)
                if keep: os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = keep
        lt = lint(s)
        t('тінь: кроки машини в стартовому — ⓘ', any('env_check.sh' in l for l in lt))
        t('тінь: правило з датою — ⓘ', any('правило з датою' in l for l in lt))
        t('тінь: дубль CLAUDE.md — ⓘ', any('повторює CLAUDE.md' in l for l in lt))
        t('сторож стартового (з тіні S85): ⚠, не ✗ — не блокує', all(l.startswith('⚠') for l in lt))
        (r / 'archive' / 'summaries').mkdir(parents=True); (r / 'archive' / 'summaries' / 'P_session_summary_S5_Q.md').write_text(s.read_text())
        lh = lint_history(r)
        t('№12: журнал тіні з git (живі й архівні самері), графа вироку порожня', len(lh) >= 6 and all(l.count('\t') == 3 and l.endswith('\t') for l in lh) and any('archive/summaries/' in l for l in lh))
        s.write_text('## §6 · Стартове\n\n```text\nP — нова сесія. Правила — CLAUDE.md.\nЗАРАЗ — самері §0 п.0.\n```\n')
        t('тінь: чисте стартове — тиша', lint(s) == [])
    import base64, datetime as dt, json
    b = lambda d: base64.b64encode(json.dumps({'last_refresh': d, 'tokens': {'refresh_token': 'x'}}).encode()).decode()
    now = dt.datetime(2026, 12, 16)
    with tempfile.TemporaryDirectory() as td:
        lv = Path(td, 'auth.json'); lv.write_text(json.dumps({'last_refresh': '2026-12-15T17:42:41.37Z'}))
        r = codex_token_line(now, {'CODEX_AUTH_JSON_B64': b('2026-12-15T17:42:41.37Z')}, lv)
        t('токен Codex: копія ≡ живому, до оновлення 7 дн. → ⓘ з датою ≈ 23.12', r and r.startswith('ⓘ') and '23.12' in r)
        jw = base64.b64encode(json.dumps({'last_refresh': '2026-12-01T00:00:00Z', 'tokens': {'access_token': 'h.' + base64.urlsafe_b64encode(json.dumps({'exp': 1798220561}).encode()).decode().rstrip('=') + '.s'}}).encode()).decode()
        lv.write_text(json.dumps({'last_refresh': '2026-12-01T00:00:00Z'})); r = codex_token_line(dt.datetime(2026, 12, 20), {'CODEX_AUTH_JSON_B64': jw}, lv)
        t('токен Codex: строк — кінець access_token (25.12), не last_refresh + 8 дн. (CC-31)', r and r.startswith('ⓘ') and '25.12' in r); lv.write_text(json.dumps({'last_refresh': '2026-12-15T17:42:41.37Z'}))
        t('токен Codex: за ≤ 2 дн. до оновлення → ⚠', (codex_token_line(dt.datetime(2026, 12, 22), {'CODEX_AUTH_JSON_B64': b('2026-12-15T17:42:41.37Z')}, lv) or '').startswith('⚠'))
        lv.write_text(json.dumps({'last_refresh': '2026-12-23T18:00:00Z'}))
        r = codex_token_line(now, {'CODEX_AUTH_JSON_B64': b('2026-12-15T17:42:41.37Z')}, lv)
        t('токен Codex: живий auth.json оновився, змінна стара → ⚠ «export → файл Konst»', r and r.startswith('⚠') and 'export' in r and 'оновився' in r)
        vo = Path(tempfile.mkdtemp(), 'v.json'); vo.write_text('{"off": "22.12.2026 · тест"}'); keepx = os.environ['XREVIEW_VERSIONS']; os.environ['XREVIEW_VERSIONS'] = str(vo)
        os.environ['LENS_CODEX_LOGIN_CMD'] = 'echo "ПОСИЛАННЯ: https://a.example/d"; echo "КОД: ABCD-12345"'
        t('S89: GPT вимкнено → коду входу не просить, Terra не чекає, змінну просить прибрати (не ⚠)', codex_login_line() == (None, False) and not codex_ok() and not codex_coming()
          and codex_token_line(now, {'CODEX_AUTH_JSON_B64': b('2026-12-15T17:42:41.37Z')}, lv).startswith('ⓘ GPT вимкнено'))
        os.environ.pop('LENS_CODEX_LOGIN_CMD'); os.environ['XREVIEW_VERSIONS'] = keepx
        t('токен Codex: змінної нема → тиша; не base64 → ⚠', codex_token_line(now, {}, lv) is None and codex_token_line(now, {'CODEX_AUTH_JSON_B64': '@@'}, lv).startswith('⚠'))
        t('токен Codex: значення токена не виводиться', 'refresh_token' not in (r or '') and "'x'" not in (r or ''))
    print(f'selftest {ok}/{ok + bad}')
    return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['start']:
        print('\n'.join(start(a[1] if len(a) > 1 else '/home/user')))
    elif a[:1] == ['lint-history']:
        print('\n'.join(lint_history(a[1] if len(a) > 1 else '.')))
    elif a[:1] == ['lint'] and len(a) > 1:
        print('\n'.join(lint(a[1])))
    elif a[:1] == ['selftest']:
        sys.exit(selftest())
    else:
        print('start <корінь> · lint <самері> · lint-history <репо> · selftest'); sys.exit(2)
