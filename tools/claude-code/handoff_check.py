#!/usr/bin/env python3
# живе доки: пам'ять сесії — лише репо, і сесії переїжджають у нові чати (профіль Konst «САМЕРІ»).
# Перевірка пам'яті перед переїздом (HOOK-3.2, бриф — archive/summaries/Lens_gov/Lens_kernel_BRIEF_HOOK-3.2_closed.md; «так» Konst 09.10.2026, QR-Lens CC-5).
# Ловить машинно те, що новий агент не зможе знайти чи зрозуміти: самері без §0 / стартового, самері відстає від комітів,
# мертві й голі шляхи в §0 · стартовому · «Коротко» плану, історія в §0, гейт черги, README старіший за правила.
# Якість тексту НЕ судить — це робить агент за чек-листом гачка hooks/handoff-remind.sh.
#
# Запуск:  python3 tools/claude-code/handoff_check.py <тека репо> [<тека репо> …]    → рядки ✓ / ⚠ / ✗ / ⓘ; exit 1 на ✗
#          python3 tools/claude-code/handoff_check.py selftest                         → зуби: тимчасові репо, усі випадки брифу
#          python3 tools/claude-code/handoff_check.py revision [<корінь>] [--table]    → ревізія + печатка «ревізія ✓ · HEAD … · ✗ 0» (REV-1 · REV-4); --table — заготовка таблиці з git log
#          HC_INJECT=rev4 … selftest → ✗ (зуб REV-4: коміти без запису не бачить, печатку не звіряє)
#          HC_INJECT=sealcache … selftest → ✗ (зуб EXAM-2 крок 7: печатка з мітки не перераховується з кешу машини й вироку на тому самому HEAD)
#          HC_INJECT=envx … selftest → ✗ (зуб (16): ✗ свіжого env_check ревізія не бачить) · HC_ENV=0 — вимкнути (16) · HC_ENV_TIMEOUT=<с> (20)
#          HC_INJECT=kept … selftest → ✗ (зуб (17) REV-6: мертвий якір «Свідомо лишено» не бачить)
#          HC_INJECT=branch … selftest → ✗ (зуб (18) BR-1: влитих гілок на origin не бачить) · HC_BRANCH=0 — вимкнути (18)
#          HC_INJECT=startptr … selftest → ✗ (зуб (13г) START-2: стартове-зріз §0 не бачить)
#          HC_INJECT=foreign … selftest → ✗ (зуб QR CC-28: ✗ чужого репо знову тримає ревізію)
#          HC_INJECT=rotated … selftest → ✗ (зуб QR CC-28: вердикти сесії, ротовані в journal/<місяць>.md, не бачить)
#          HC_INJECT=spreadx … selftest → ✗ (зуб (8в-б): рішення пункту ядра в репо продукту сесії не бачить)
#          HC_INJECT=stand … selftest → ✗ (зуб (22): §0 і заголовок «чекає» зі старим стендом не бачить)
#          HC_INJECT=loose … selftest → ✗ (зуб QUEUE-1: суворі (20) · (22) · кандидати для записів від 01.01.2027 вимкнено)
#          HC_INJECT=corequeue … selftest → ✗ (зуб QUEUE-1: чергу ядра ревізія продукту не судить) · HC_CORE=<тека ядра> — яке ядро судити, 0 — вимкнути
# «Свої» коміти — за трейлером Claude-Session ≡ CLAUDE_CODE_REMOTE_SESSION_ID (cse_X ↔ session_X); нема змінної — усі коміти агента.
import datetime, glob, json, os, re, subprocess, sys, tempfile, time

KERNEL_NAMES = ('lens-governance',)
EXT = r'(?:md|sh|py|mjs|js|json|toml|ya?ml|html|htm|css|xlsx|txt|csv)'
# шлях: [Репо:]тека/…/файл.розш · тека/ · або гола назва файл.розш (без теки)
PATH_RE = re.compile(r'(?<![\w/.:<>*-])(?:([A-Za-z][\w.-]*):)?((?:[\w.-]+/)+(?:[\w.-]+\.' + EXT + r')?|[\w.-]+\.' + EXT + r')(?![\w/<>*-])')
STALE_RE = re.compile(r'цей коміт|чекає вироку', re.I)
N_BRIEF, Q_ROW, SPREAD_N, SPREAD_CH = 2, 2000, 3, 400   # (8в): рішення пункту в ≥ SPREAD_N живих файлах, у кожному рядки з id ≥ SPREAD_CH знаків (калібрування EquipLens S69 10.12: брифи 6 з 8 ≥ 3 файли, голі вказівники < 400); (8): «пункт розтягнувся на 2+ сесії» — той самий поріг, що в шаблоні брифу; Q_ROW — як `q_long` гейта ядра (BRIEF-2 5б–5в)


def git(repo, *a):
    r = subprocess.run(['git', '-C', repo, *a], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ''


KOROTKO = r'^##\s+(§\s*0\.?\s*|0\.\s*)?Коротко'   # «## §0 Коротко» · «## 0. Коротко» брифу — не «## Практики коротко» (re.I ловив його: EquipLens S42, 23.11 — 2 хибні ✗ у CLAUDE_CODE.md ядра)

def section(text, head_re):
    """Текст розділу «## …», чий заголовок збігся з head_re, до наступного «## »."""
    out, on = [], False
    for ln in text.splitlines():
        if ln.startswith('## '):
            if on: break
            on = bool(re.search(head_re, ln, re.I))
            continue
        if on: out.append(ln)
    return '\n'.join(out) if on or out else None


def mention(lines, rx):
    """Знаків про пункт у файлі: рядки з id + абзаци під заголовком, де він названий (до наступного заголовка того самого чи вищого рівня).
    Аудит 24.12.2026 (Sol і Sonnet): рішення розділом під «## SP-1» рахувалось як 7 знаків."""
    n, lvl, fence = 0, 0, False
    for l in lines:
        if l.startswith('```'): fence = not fence
        m = None if fence else re.match(r'(#+)\s', l)
        if m and lvl and len(m[1]) <= lvl: lvl = 0
        if m and not lvl and rx.search(l) and len(m[1]) > 1 and os.environ.get('HC_INJECT') != 'headspread': lvl = len(m[1])
        if lvl or rx.search(l): n += len(l)
    return n


def pointer(st):
    """Стартове-вказівник (START-2): ≤ 3 рядки без змісту §0 — йому нема чого «відставати»; → причини, чому це не вказівник."""
    nl = [x for x in st.splitlines() if x.strip()]; body = ' '.join(nl); why = []
    if len(nl) > 3: why.append(f'{len(nl)} рядків (> 3)')
    ids = sorted(set(re.findall(r'(?<![\w-])' + ID_RE + r'(?![\w-])', body)))
    if ids: why.append('id черги ' + ' '.join(ids[:4]))
    if re.search(r'(?<!\w)(далі\s*:|першим ділом|перший крок|перше\s*:)', body, re.I): why.append('«Далі: / Перший крок / Перше:»')
    if re.search(r'(?<![\d.])\d{1,2}\.\d{2}(?:\.\d{2,4})?(?![\d.])', body): why.append('дата рішення')
    return why


def starter(text):
    m = re.search(r'^```text[^\n]*\n(.*?)^```', text, re.M | re.S)
    return m.group(1) if m else None


SUM_DIRS = ('sessions', 'docs/summary')   # продукт Lens (Р-7) · не-Lens каркас (AE, AirLens; ADOPT.md «три шляхи»); перша наявна — як pytest rootdir (S90 AE 18.10.2026: бачило лише sessions/)


def sum_dir(repo):
    return next((d for d in SUM_DIRS if os.path.isdir(os.path.join(repo, d))), SUM_DIRS[0])


def live_summary(repo):
    """Живе самері в sessions/ або docs/summary/ (і підтеках): ще не в коміті → найновіше; інакше — останній коміт, при рівному — пізніше створене
    (заморожене попереднє й нове міняються одним комітом)."""
    best, bt = None, None
    for root, _, files in os.walk(os.path.join(repo, sum_dir(repo))):
        for f in files:
            if not (f.endswith('.md') and 'summary' in f.lower()): continue
            p = os.path.join(root, f); rel = os.path.relpath(p, repo)
            last = int(git(repo, 'log', '-1', '--format=%ct', '--', rel) or 0)
            born = git(repo, 'log', '--diff-filter=A', '--format=%ct', '--', rel).split()
            t = (float('inf'), 0) if not last else (last, int(born[-1]) if born else 0)
            if bt is None or t > bt: best, bt = rel, t
    return best


def repo_dir(repo, name):
    """Тека іншого репо для «Репо:шлях»: сусідня тека, для ядра — ще /tmp/lens-governance."""
    base = os.path.dirname(os.path.abspath(repo))
    if os.path.basename(os.path.abspath(repo)).lower() == name.lower(): return repo
    for c in os.listdir(base):
        if c.lower() == name.lower() and os.path.isdir(os.path.join(base, c)): return os.path.join(base, c)
    t = os.environ.get('LENS_KERNEL_TMP', '/tmp/lens-governance')   # AE S150: selftest вимикає — інакше фікстура продукту брала справжній клон env_check і ганяла Lens_validate (✗ Р-9 «усе гаразд»)
    if name.lower() in KERNEL_NAMES and os.path.isdir(t): return t
    return None


PLAN_RE = re.compile(r'\s*\((?:буде|ще нема|створить|planned)', re.I)   # ≡ doc_health.M5_PLAN

def check_paths(repo, text, where, lines):
    dead, bare, other, seen = [], [], set(), set()
    for m in PATH_RE.finditer(text):
        rp, p = m.group(1), m.group(2)
        if rp and rp.lower() in ('http', 'https'): continue
        if re.match(r'^[a-z0-9-]+(\.[a-z0-9-]+)*\.(com|dev|org|net|io|app|ua)/', p, re.I): continue   # адреса без https:// («dash.cloudflare.com/…») — не шлях у репо (хибне ✗ 10.10, QR CC-7)
        key = (rp or '') + ':' + p
        if key in seen: continue
        seen.add(key)
        if PLAN_RE.match(text, m.end() + (1 if text[m.end():m.end() + 1] == '`' else 0)): continue   # «`шлях` (буде)» — запланований файл, не мертвий; та сама позначка, що doc_health M5 (AE S156)
        if rp:
            d = repo_dir(repo, rp)
            if d is None: other.add(rp); continue
            if not os.path.exists(os.path.join(d, p)): dead.append(f'{rp}:{p}')
        elif '/' not in p:
            if not os.path.exists(os.path.join(repo, p)): bare.append(p)
        elif not os.path.exists(os.path.join(repo, p)):
            dead.append(p)
    n = len(seen)
    if dead: lines.append(('✗', f'{where}: мертві шляхи — ' + ' · '.join(dead[:8])))
    if bare: lines.append(('✗', f'{where}: голі назви (новий агент не знайде) — ' + ' · '.join(bare[:8]) + ' → дай повний шлях'))
    if other: lines.append(('ⓘ', f'{where}: шляхи інших репо не звірено (нема поруч) — ' + ', '.join(sorted(other))))
    if not dead and not bare: lines.append(('✓', f'{where}: шляхи живі ({n})'))


ID_RE = r'[A-Z][A-Z0-9]*-[A-Z0-9]+(?:\.\d+)?'
NOW_RE = re.compile(r'ЗАРАЗ|ПЕРШИЙ|ПЕРШИМ|першим кроком')

def absence(repo, text, s0, st, sm, qf, tail, L):
    """REV-5 Л1: (11) рішення сесії ⇒ черга чи бриф · (13) стартове не старше за §0 і (13г) — вказівник, не зріз · (14) id відкритого пункту не був закритий · (15) §1 по порядку.
    (12) зображення Konst ⇒ файл у репо — рівень сесії, у report() (журнал сесії один на всі репо)."""
    qtxt = open(qf[0], encoding='utf-8').read() if qf else ''
    # (11) В-N, доданий комітами сесії, ⇒ згаданий у ЧЕРЗІ (Л1 як прийняв Konst 18.11: «рішення ⇒ рядок черги тієї ж сесії») або позначений
    #      виконаним (✅ у тексті рішення). Бриф і §0 — не дім: S155 В-408 · В-409 стояли в брифах і §0, а черга (її «ЧИННИЙ ПОРЯДОК») їх не знала —
    #      новий агент іде з черги. Повтор на AE 214c2f1: з брифом як домом діра ① мовчала.
    for dp in ('docs/DECISIONS.md', 'lens/DECISIONS.md'):
        fp = os.path.join(repo, dp)
        if not os.path.isfile(fp): continue
        if not tail: L.append(('ⓘ', '(11) рішення сесії ⇒ черга: не перевірено — нема ідентифікатора сесії')); continue
        added = sorted(set(re.findall(r'^\+- \*\*([ВBРP]-\d+)\*\*', git(repo, 'log', f'--grep=session_{tail}', '-p', '--format=', '--', dp), re.M)), key=lambda x: int(x[2:]))
        dtext = open(fp, encoding='utf-8').read()
        def entry(v):
            m = re.search(r'^- \*\*' + re.escape(v) + r'\*\*.*?(?=^- \*\*[ВBРP]-\d+\*\*|\Z)', dtext, re.M | re.S); return m.group(0) if m else ''
        lost = [v for v in added if entry(v) and '✅' not in entry(v) and not re.search(r'(?<![\w-])' + re.escape(v) + r'(?!\d)', qtxt)]
        if lost: L.append(('✗', f'(11) рішення сесії без рядка черги: {", ".join(lost)} — новий агент іде з черги (бриф і §0 — не дім); В-N у рядок пункту черги, або «✅ виконано» в самому рішенні'))
        elif added: L.append(('✓', f'(11) рішення сесії в черзі: {len(added)}'))
    # (13) стартове не старше за §0: (а) id із заголовка рядка §0 з «ЗАРАЗ / ПЕРШИЙ» — у стартовому; (б) §0 мінявся комітами сесії після
    #      останньої зміни стартового → ⚠ (тиша — «стартове: без змін» у коміті, як «бриф: без змін»)
    #      (13а)–(13в) — лише для стартового зі змістом §0: вказівник не старіє (аудит 24.12: правильне стартове давало ✗ після 3 комітів)
    if s0 and st:
        need = sorted({i for ln in s0.splitlines() for head in [ln.split(':**', 1)[0] if ':**' in ln else ''] if NOW_RE.search(head)
                       for i in re.findall(r'(?<![\w-])' + ID_RE + r'(?![\w-])', head)})
        miss = [i for i in need if i not in st]
        if miss and pointer(st): L.append(('✗', f'(13) стартове мовчить про те, що §0 називає першим: {", ".join(miss)} — новий агент почне не з того'))
        # (13в) EXAM-3R замір 07.12: новий агент вірить стартовому більше, ніж §0 — «Перший крок — X» стартового ⟂ перший id після «Далі:» у §0 → ✗
        fd = re.search(r'\*\*Далі:\*\*\s*([^\n]*)', s0); fs = re.search(r'Перший крок\s*[—–-]\s*([^\n]*)', st)
        di = re.search(r'(?<![\w-])' + ID_RE + r'(?![\w-])', fd.group(1)) if fd else None
        si = re.search(r'(?<![\w-])' + ID_RE + r'(?![\w-])', fs.group(1)) if fs else None
        if di and si and di.group(0) != si.group(0) and os.environ.get('HC_INJECT') != 'first':
            L.append(('✗', f'(13в) стартове «Перший крок — {si.group(0)}» ⟂ §0 «Далі: {di.group(0)}» — новий агент піде за стартовим (EXAM-3R, 07.12.2026)'))
        # (13г) START-2 (Konst 20.12.2026, QR CC-25): стартове — вказівник (репо · «Старт — CLAUDE.md» · §0), не зріз §0: > 3 непорожніх рядків
        #      чи зміст §0 (id черги · «далі» · «першим ділом» · дата рішення) → ⚠. Зуб: HC_INJECT=startptr.
        if os.environ.get('HC_INJECT') != 'startptr':
            why = pointer(st)
            if why: L.append(('⚠', f'(13г) стартове несе зміст §0 ({"; ".join(why)}) — стартове — вказівник: репо · Старт — CLAUDE.md · §0 самері; усе «далі» — у §0 (START-2)'))
        if tail and pointer(st):
            # «стартове: без змін» = перечитано на цьому коміті: старіші коміти §0 воно закриває теж (Konst 23.12.2026, Світло УЗ: ✗ не гас після перечитування)
            n, seen_st, reread = 0, False, False
            for c in git(repo, 'log', '--format=%H', f'--grep=session_{tail}', '--', sm).split():
                cur, prev = git(repo, 'show', f'{c}:{sm}'), git(repo, 'show', f'{c}^:{sm}')
                if (starter(cur) or '') != (starter(prev) or ''): seen_st = True; break
                if (section(cur, r'^## §0') or '') != (section(prev, r'^## §0') or '') and not reread:
                    if re.search(r'стартове\s*:\s*без змін', git(repo, 'log', '-1', '--format=%B', c), re.I) and os.environ.get('HC_INJECT') != 'reread': reread = True
                    else: n += 1
            if n and seen_st: L.append(('✗' if n >= 3 else '⚠', f'(13) стартове старше за §0 на {n} коміт(ів) сесії — перечитай його «як є» (або «стартове: без змін — чому» у коміті)'))
    # (14) id відкритого пункту вже був і закрився (S155: `REV-2` узято вдруге — новий агент знайшов закритий з тим самим id): історія файла черги —
    #      рядок `| `id` |` додано → прибрано → додано знову. git log -S рахує зміну ЧИСЛА входжень (правка рядка число не міняє); --pickaxe-regex —
    #      id шукаємо в усій першій клітинці: рядок «`A` · `B`», злитий чи розділений знову, — не «закрито й узято вдруге» (Світло УЗ S26, `QUIET-1`).
    #      POSIX ERE, тому без \s (git-scm diffcore-pickaxe; baeldung.com/ops/git-commit-search-string, 18.11.2026)
    if qf:
        op = qtxt[qtxt.find('## Відкрите'):] if '## Відкрите' in qtxt else ''
        k = op.find('\n## ', 5); op = op[:k] if k > 0 else op
        rel = os.path.relpath(qf[0], repo)
        again = []
        for i in sorted(set(re.findall(r'(?m)^\|\s*\*{0,2}`(' + ID_RE + r')`', op))):
            hist = git(repo, 'log', '--format=%h', '--pickaxe-regex', '-S', r'^\|[^|]*`' + i.replace('.', r'\.') + r'`[^|]*\|', '--', rel).split()
            if len(hist) >= 3: again.append(f'{i} ({len(hist)} змін)')
        if again: L.append(('✗', '(14) id відкритого пункту вже був закритий раніше — новий агент сплутає: ' + ' · '.join(again[:5]) + ' → наступний вільний id (повтор старої вади — назви його в рядку)'))
    # (15) рядки §1 по порядку (S155: «історія §1 не по порядку»)
    s1 = section(text, r'^## §1')
    if s1:
        nums = [int(m.group(1)) for m in re.finditer(r'(?m)^(\d+)\. ', s1)]
        br = next((f'{a} → {b}' for a, b in zip(nums, nums[1:]) if b <= a), None)
        if br: L.append(('✗', f'(15) §1 не по порядку: {br} — новий агент читає історію навпаки'))

KEPT_HEAD = re.compile(r'^(?:#{2,4}\s*)?\*{0,2}Свідомо лишено')

def kept_items(text):
    """Пункти розділу «Свідомо лишено» живого самері (жирний абзац чи заголовок ##–####): рядки «- …» одразу після нього.
    → (пункти, текст самері без розділу) або (None, text), коли розділу нема."""
    ls = text.splitlines(); i = next((k for k, l in enumerate(ls) if KEPT_HEAD.match(l)), None)
    if i is None: return None, text
    j = i + 1
    while j < len(ls) and not ls[j].startswith('- ') and not ls[j].strip(): j += 1
    k = j
    while k < len(ls) and ls[k].startswith('- '): k += 1
    return ls[j:k], '\n'.join(ls[:i] + ls[k:])

def kept_anchor(item, exists=lambda f: True):
    """«`файл` «якір»» у пункті → (файл, якір) або None. Якір — збалансовані «…» (усередині бувають свої лапки: ««так» на Б …»).
    Частина «що» теж буває «`x` «y»» (S40: «`dark.webp` «v8»», «бриф `ADMIN-1` «ще не відкрито»») → остання пара з наявним файлом, інакше остання."""
    pairs = []
    for m in re.finditer(r'`([^`]+)`\s*«', item):
        d, p = 0, m.end() - 1
        for q in range(p, len(item)):
            d += {'«': 1, '»': -1}.get(item[q], 0)
            if d == 0: pairs.append((m.group(1), item[p + 1:q])); break
    return next((x for x in reversed(pairs) if exists(x[0])), pairs[-1] if pairs else None)

def kept(repo, sm, text, L):
    """(17) REV-6 (Konst EquipLens S40, 21.11.2026 «так з підсиленням»): якір кожного пункту «Свідомо лишено» живий — фраза є в названому файлі.
    Мертвий якір (нема файла чи фрази) і пункт без якоря — ⚠; сам не видаляє (тиха автоправка сховала б зміну стану — рішення за агентом).
    Якір у самому самері шукається поза розділом (інакше пункт знаходить сам себе). Практика: ESLint попереджає про невживані придушення,
    чистить лише окремий `--prune-suppressions` (eslint.org/docs/v9.x/use/suppressions); Pyrefly `--error-stale-baseline` — для CI
    (pyrefly.org/en/docs/error-suppressions, 21.11.2026). Беремо попередження без автоочистки; ✗ — ні (Konst: ⚠). Розділу нема — тиша. HC_INJECT=kept — зуб."""
    if os.environ.get('HC_INJECT') == 'kept': return
    items, rest = kept_items(text)
    if items is None: return
    live, dead, bare, other = 0, [], [], set()
    norm = lambda s: re.sub(r'\s+', ' ', s)
    split = lambda f: f.split(':', 1) if re.match(r'^[A-Za-z][\w.-]*:[^/]', f) else (None, f)
    def where(f):
        rp, p = split(f); d = repo_dir(repo, rp) if rp else repo
        return d and os.path.isfile(os.path.join(d, p))
    for it in items:
        a = kept_anchor(it, where)
        if not a: bare.append(it[2:42].strip()); continue
        f, ph = a; rp, p = split(f)
        d = repo_dir(repo, rp) if rp else repo
        if d is None: other.add(rp); continue
        fp = os.path.join(d, p)
        if os.path.normpath(fp) == os.path.normpath(os.path.join(repo, sm)): body = rest
        elif os.path.isfile(fp): body = open(fp, encoding='utf-8', errors='replace').read()
        else: dead.append(f'`{f}` — файла нема'); continue
        if norm(ph) in norm(body): live += 1
        else: dead.append(f'`{f}` «{ph[:50]}»')
    head = f'свідомо лишено: {live} живих · {len(dead)} мертвих' + (f' · {len(bare)} без якоря' if bare else '') + (f' · не звірено {len(other)} (нема поруч: {", ".join(sorted(other))})' if other else '')
    if dead or bare:
        L.append(('⚠', head + ' — ' + ' · '.join(dead[:5] + [f'без якоря: «{b}…»' for b in bare[:3]]) + ' → пункт застарів: прибрати або дати новий якір (сам не видаляю)'))
    else: L.append(('✓', head))

def session_transcript():
    """Журнал сесії Claude Code: LENS_TRANSCRIPT або найсвіжіший ~/.claude/projects/*/*.jsonl (поточна сесія пише в нього просто зараз)."""
    p = os.environ.get('LENS_TRANSCRIPT')
    if p: return p if os.path.isfile(p) else None
    # Журнал САМЕ цієї сесії — файл <CLAUDE_CODE_SESSION_ID>.jsonl (звірено локально 12.12.2026; змінна є в оточенні Bash, в офіційному довіднику
    # ще нема — github anthropics/claude-code #24371, тому запасний шлях лишається). «Найсвіжіший» брав журнал дочірнього `claude -p` (іспит,
    # аудит, Haiku сторожа пишуть поруч і свіжіші) — «слова Konst» читали промпт дитини як слова Konst (EquipLens S74–S75: «зі слідом 0 · ⚠ 68»).
    sid = os.environ.get('CLAUDE_CODE_SESSION_ID', '')
    own = glob.glob(os.path.expanduser(f'~/.claude/projects/*/{glob.escape(sid)}.jsonl')) if sid else []
    if own: return max(own, key=os.path.getmtime)
    xs = glob.glob(os.path.expanduser('~/.claude/projects/*/*.jsonl'))
    return max(xs, key=os.path.getmtime) if xs else None

IMG_EXT = ('.png', '.jpg', '.jpeg', '.webp', '.gif', '.avif')

def attachments(repos, tr=None):
    """(12) REV-5 Л1: зображення, які Konst прислав у чат (блок image у повідомленні user, не знімки інструментів), ⇒ стільки ж файлів-зображень
    у комітах сесії або рядок «не зберігаємо — <чому>» у самері (S155: концепти Konst жили лише в чаті). → (знак, текст) або None."""
    if os.environ.get('HC_INJECT') == 'rev5': return None   # зуб selftest
    tr = tr or session_transcript()
    if not tr or not os.path.isfile(tr): return ('ⓘ', '(12) вкладення Konst: не перевірено — журналу сесії нема')
    n = 0
    for ln in open(tr, encoding='utf-8', errors='replace'):
        if '"image"' not in ln: continue
        try: r = json.loads(ln)
        except ValueError: continue
        c = (r.get('message') or {}).get('content')
        if r.get('type') == 'user' and not r.get('isCompactSummary') and isinstance(c, list): n += sum(1 for x in c if isinstance(x, dict) and x.get('type') == 'image')
    if not n: return None
    tail = mine_tail()
    if not tail: return ('ⓘ', f'(12) вкладення Konst: {n} у чаті — не перевірено, чи в репо (нема ідентифікатора сесії)')
    saved = sum(1 for r in repos for f in git(r, 'log', f'--grep=session_{tail}', '--diff-filter=A', '--name-only', '--format=').split('\n') if f.lower().endswith(IMG_EXT))
    said = any(re.search(r'не зберігаємо', open(s, encoding='utf-8').read(), re.I) for s in filter(None, (latest_summary(r) for r in repos)))
    if saved >= n or said: return ('✓', f'(12) вкладення Konst: {n} у чаті · {saved} у репо' + (' · «не зберігаємо» у самері' if said else ''))
    return ('✗', f'(12) вкладення Konst лише в чаті: {n} зображень, у комітах сесії — {saved} → копія в репо (docs/shots/…) або рядок «не зберігаємо — чому» в самері')


COMPACT_ROW = re.compile(r'(?i)стиснення\s*(?:№\s*)?\d+')
def compactions(repos, tr=None):
    """(19) REV-7 Д3 (EquipLens S62): стиснень у журналі сесії (system · compact_boundary) ⇒ стільки ж рядків «стиснення N» у самері
    (переказ звірено — postcompact_check; без рядка стиснення пройшло без звірки, і чат, що не встиг у git, міг загубитись). → (знак, текст) або None.
    Рядки рахуються лише в самері тих репо, чиє самері міняла ця сесія (EXAM-3 §6 п. 19: чотири рядки чужого самері ядра сховали, що в самері продукту
    їх нема). Зуб: HC_INJECT=allsum — самері всіх репо."""
    if os.environ.get('HC_INJECT') == 'compact': return None   # зуб selftest
    tr = tr or session_transcript()
    if not tr or not os.path.isfile(tr): return ('ⓘ', '(19) стиснення: не перевірено — журналу сесії нема')
    n = 0
    for ln in open(tr, encoding='utf-8', errors='replace'):
        if 'compact_boundary' not in ln: continue
        try: r = json.loads(ln)
        except ValueError: continue
        n += r.get('type') == 'system' and r.get('subtype') == 'compact_boundary'
    if not n: return None
    tail_, every = session_tail(), os.environ.get('HC_INJECT') == 'allsum'
    if not tail_ and not every: return ('ⓘ', f'(19) стиснення: не перевірено — {n} у сесії, а ідентифікатора сесії нема (чиє самері — не видно)')
    def rows_of(r):
        fs = (git(r, 'log', f'--grep=session_{tail_}', '--name-only', '--format=') + '\n' + git(r, 'diff', '--name-only', 'HEAD') + '\n'
              + git(r, 'ls-files', '--others', '--exclude-standard')).split('\n')
        own = {os.path.join(r, f) for f in fs if SUMF.search(f) and os.path.isfile(os.path.join(r, f))}
        if not own and not every: return 0
        own |= set(filter(None, [latest_summary(r)]))
        return len({m.lower().replace('№', '').replace(' ', '') for s in own for m in COMPACT_ROW.findall(open(s, encoding='utf-8').read())})
    rows = max(map(rows_of, repos), default=0)
    if rows >= n: return ('✓', f'(19) стиснень у сесії {n} · рядків «стиснення N» у самері {rows}')
    return ('✗', f'(19) стиснень у сесії {n}, а рядків «стиснення N» у самері {rows} → рядок §1 «стиснення {rows + 1}: переказ ✓ / загубив …» з виводу postcompact_check (NIGHT_SHIFT §2-б п.3)')


IDEA_HEAD = re.compile(r'💡\s*\**\s*Пропоную', re.I)
NO_IDEAS = re.compile(r'ідей\s+нема', re.I)
CUE = re.compile(r"(?<![\w'’])(так|ні|згоден|згодна|дозволяю|приймаю|делегую|вирішуй|вирішив|вирішила|рішення|давай|поїхали|не треба|не потрібно|бери|роби|відхиляю)(?![\w'’])", re.I)   # як hooks/memory-guard.sh
GITCOMMIT = re.compile(r"\bgit\b[^\n;&|]*\bcommit\b|gh_commit|push_files|create_or_update_file")
def _norm(s): return re.sub(r'[\W_]+', ' ', s.lower()).strip()

READ_TOOLS = ('Read', 'Grep', 'Glob', 'WebSearch', 'WebFetch', 'ToolSearch')
def word_traced(k, inp):
    """Крок 12: слово Konst має зміст у ході? Шматки — 3 слова поспіль ≥ 15 знаків (konst_words, QUIP-Score); нема шматків — True (коротке «так»)."""
    if os.environ.get('HC_INJECT') == 'wordcom': return True
    w = _norm(re.sub(r'<[^>]+>', ' ', k)).split(); sh = {' '.join(w[i:i + 3]) for i in range(len(w) - 2)}; sh = {s for s in sh if len(s) >= 15}
    if not sh: return True
    body = _norm(' '.join(inp)); return any(s in body for s in sh)

def ideas_trace(repos, tr=None, summ=None):
    """(21) REV-7 Д3б (аудит S61; вирок Konst 06.12 — «лічильники ⓘ», без ✗): що з чату не має сліду в репо — губиться при стисненні.
    (а) 💡 агента (блок «💡 Пропоную» з ідеями, не «ідей нема»), на яку наступне повідомлення Konst не відповіло словом-рішенням і якої
    (перший рядок ідеї) нема в живому самері; (б) повідомлення Konst зі словом-рішенням, після якого в тому ж ході не було коміту.
    EXAM-2 крок 12 (Sol №2): коміт ІНШОЇ правки в тому ж ході закривав (б) — «панель за 100 мс» губилась із зеленим (21). Тепер для
    повідомлення зі змістом (є 3 слова поспіль ≥ 15 знаків — мірка konst_words) коміт рахується, лише коли хоч один такий шматок є у вхідних
    даних інструментів того ходу (правка · запис · команда коміту); коротке «так, роби» — як було, сам коміт. HC_INJECT=wordcom — як до кроку 12.
    → ⓘ «не перевірено» (лічиться в печатці) або ✓; журналу нема — None (про це вже каже (12))."""
    if os.environ.get('HC_INJECT') == 'ideas': return None   # зуб selftest
    tr = tr or session_transcript()
    if not tr or not os.path.isfile(tr): return None
    turns = []   # [текст Konst, [тексти агента], був коміт, вхід інструментів ходу]
    for ln in open(tr, encoding='utf-8', errors='replace'):
        try: r = json.loads(ln)
        except ValueError: continue
        c = (r.get('message') or {}).get('content')
        if r.get('type') == 'user' and not r.get('isMeta') and not r.get('isCompactSummary'):
            if isinstance(c, list):
                if any(isinstance(x, dict) and x.get('type') == 'tool_result' for x in c): continue
                c = ' '.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
            if isinstance(c, str) and c.strip() and not c.lstrip().startswith('<'): turns.append([c, [], False, []])
        elif r.get('type') == 'assistant' and turns and isinstance(c, list):
            for x in c:
                if not isinstance(x, dict): continue
                if x.get('type') == 'text': turns[-1][1].append(x.get('text', ''))
                elif x.get('type') == 'tool_use':
                    inp = json.dumps(x.get('input') or {}, ensure_ascii=False).replace('\\n', '\n')
                    if GITCOMMIT.search(inp + ' ' + str(x.get('name'))): turns[-1][2] = True
                    if x.get('name') not in READ_TOOLS: turns[-1][3].append(inp)   # крок 12: зміст ходу — правки, записи, коміти
    if summ is None: summ = ''.join(open(s, encoding='utf-8').read() for s in filter(None, (latest_summary(r) for r in repos)))
    ns = _norm(summ); clean = lambda k: CUE.search(re.sub(r"«[^»\n]{0,40}»|[\w.-]+=\S+", ' ', k))
    ideas = []
    for i, (k, ag, _, _x) in enumerate(turns):
        body = '\n'.join(ag); ms = list(IDEA_HEAD.finditer(body))
        if not ms: continue
        blk = body[ms[-1].end():]; blk = re.split(r"\n\s*(?:пам'ять:|\*\*пам'ять)", blk)[0]
        if NO_IDEAS.search(blk[:300]): continue
        nxt = turns[i + 1][0] if i + 1 < len(turns) else ''
        if nxt and clean(nxt): continue
        first = next((_norm(re.sub(r'[*`]', '', l)) for l in blk.splitlines() if len(_norm(l)) > 12), '')
        if first and first[:40] in ns: continue
        ideas.append(first[:40] or '?')
    words = sum(1 for n, (k, _, com, inp) in enumerate(turns) if n and clean(k) and not (com and word_traced(k, inp)))   # n=0 — стартове (його судить memory-guard окремо)
    if not ideas and not words: return ('✓', f'(21) 💡 і слова-рішення Konst мають слід (ходів {len(turns)})')
    return ('ⓘ', f'(21) не перевірено — 💡 без сліду {len(ideas)}' + (f' («{ideas[0]}»…)' if ideas else '') + f' · слів-рішень Konst без коміту в тому ж ході {words} (коміт іншої правки — не слід) '
                  '→ 💡 — у самері §0 «💡 чекає вироку»; слово Konst — рядком §0 / §1 з датою (або «нового нема — чому» у звіті)')


def session_tail(s=None):
    """Хвіст ідентифікатора сесії без `cse_` / `session_` — ОДИН розбір для приладів ядра (аудит Sonnet 12.12 №20: було 6 копій).
    Ключ сесії ≡ трейлер коміту `Claude-Session: …/session_<хвіст>`. Копії лишились свідомо лише в bash (`precompact_guard.sh`)
    і у вбудованому python `promise-guard.sh` (там ще `session_id` з входу гачка)."""
    s = os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID', '') if s is None else s
    for p in ('cse_', 'session_'):
        if s.startswith(p): return s[len(p):]
    return s


def mine_tail():
    return session_tail()


def stale_docs(repo, tail):
    """(6) пари «опис ↔ код»: код, змінений комітами сесії `tail`, і живі .md, що його згадують, а сесія їх не міняла.
    Спільна для `handoff_check` (⚠ «описи») і `doc_drift.py` (Haiku-звірка цих пар) — правило відбору в одному місці."""
    ch = [x for x in git(repo, 'log', f'--grep=session_{tail}', '--name-only', '--format=').split('\n') if x]
    code = sorted({x for x in ch if not x.endswith('.md') and not x.startswith(('sessions/', 'docs/summary/', 'archive/')) and os.path.isfile(os.path.join(repo, x))})
    touched = {x for x in ch if x.endswith('.md')}
    docs = [d for d in git(repo, 'ls-files', '*.md').split('\n') if d and not d.startswith(('sessions/', 'docs/summary/', 'archive/', 'reviews/')) and '/journal/' not in d]   # журнал — знімок, не опис (24.11); звіти рецензій — теж: датовані, з вироками (31.12.2026)
    stale = {}
    for d in docs:
        if d in touched: continue
        try: t = open(os.path.join(repo, d), encoding='utf-8').read()
        except OSError: continue
        hits = [c for c in code if c in t or (len(os.path.basename(c)) >= 8 and os.path.basename(c) in t)]
        if hits: stale[d] = hits
    return code, stale


STAND_RE = re.compile(r'(?<![\w/-])([a-z]+_v)(\d+)\b')


def stale_stand(repo, sm, s0):
    """(22) «Де ми зараз» називає не найновіший стенд (Світло УЗ S21, 30.12.2026): видано `fit_v31`, а рядок плану й заголовок файла слів
    Konst кажуть «`fit_v30` … чекає вибору» — нова сесія питала б Konst про вже обране. Лінійка 30.12: ревізія ✗ 0, а ручний прохід і обидва
    іспити це знайшли. Судимо вузько, щоб не шуміти на історії (так само історію виключає github.com/phlx0/living-docs, 30.12.2026): рядки §0
    самері без «✅ · прийнято · обрано на» і заголовки живих .md зі словом «чекає»; найновіший — за §0. Зуб: HC_INJECT=stand."""
    if os.environ.get('HC_INJECT') == 'stand' or not s0: return None
    top = {}
    for p, n in STAND_RE.findall(s0): top[p] = max(top.get(p, 0), int(n))
    if not top: return None
    def old(l):
        f = [(p, int(n)) for p, n in STAND_RE.findall(l) if p in top]
        return f[0] if f and all(n < top[p] for p, n in f) else None
    hits = [(sm, l, old(l)) for l in s0.split('\n') if old(l) and not re.search(r'✅|прийнято|обрано на', l)]
    for d in git(repo, '-c', 'core.quotePath=false', 'ls-files', '*.md').split('\n'):
        if not d or d == sm or d.startswith(('archive/', 'reviews/', 'sessions/', 'docs/summary/')) or '/journal/' in d: continue
        try: t = open(os.path.join(repo, d), encoding='utf-8').read()
        except OSError: continue
        hits += [(d, l, old(l)) for l in t.split('\n') if l.startswith('#') and 'чекає' in l and old(l)]
    if not hits: return None
    return ('⚠', '(22) стенд застарів там, де читають «де ми зараз»: ' + ' · '.join(f'{os.path.basename(d)} «{l.strip()[:60]}» — {p}{n}, а є {p}{top[p]}' for d, l, (p, n) in hits[:4])
            + (f' (+{len(hits) - 4})' if len(hits) > 4 else '') + ' → перепиши стан; історія — «прийнято на …»')


def check_repo(repo, now=None):
    now = now or time.time()
    repo = os.path.abspath(repo)
    name = os.path.basename(repo)
    is_kernel = os.path.isdir(os.path.join(repo, 'kernel'))
    L = []
    sm = live_summary(repo)
    if not sm:
        L.append(('✗', 'самері не знайдено (sessions/ або docs/summary/)')); return name, L
    text = open(os.path.join(repo, sm), encoding='utf-8').read()
    s0, st = section(text, r'^## §0'), starter(text)
    sl = shallow_line(repo)   # REV-7 Д9
    if sl: L.append(sl)
    L.append(('✓' if s0 else '✗', f'{sm}: §0 ' + ('є' if s0 else 'нема (заголовок «## §0 …»)')))
    L.append(('✓' if st else '✗', 'стартове повідомлення ' + ('є (блок text)' if st else 'нема — блок ```text у самері')))
    # (1-б) номер рішення двічі (AE S140: Fable і Opus паралельно в main взяли той самий В-348 — rebase злив обидва без конфлікту)
    for dp in ('docs/DECISIONS.md', 'lens/DECISIONS.md'):
        fp = os.path.join(repo, dp)
        if not os.path.isfile(fp): continue
        nums = re.findall(r'^- \*\*([ВBРP]-\d+)\*\*', open(fp, encoding='utf-8').read(), re.M)
        dup = sorted({x for x in nums if nums.count(x) > 1})
        if dup: L.append(('✗', f'{dp}: номер рішення двічі — {", ".join(dup)} (паралельні сесії взяли той самий; новіший → наступний вільний, посилання — теж)'))
    # (2) самері не відстає — логіка QR-Lens:tools/env_check.sh «самері відстає»
    last = git(repo, 'log', '-1', '--format=%H', '--', sm)
    tail = mine_tail()
    grep = f'session_{tail}' if tail else 'Claude-Session'
    after = git(repo, 'log', '--format=%h', f'--grep={grep}', f'{last}..HEAD') if last else ''
    if after:   # AE S145 (В-370): самері живе в main, код — на гілці; коміт гілки, названий у самері main (чи origin/main), — не відстає
        # AE S146: на гілці самері тієї ж назви — старе; у main нова сесія завела своє (`_s2`) → читати 3 найновіші самері теки з main, а не лише файл з назвою гілки
        def _main_sm(r):
            d = os.path.dirname(sm); fs = sorted(x for x in git(repo, 'ls-tree', '--name-only', r, '--', d + '/').split() if 'summary' in x.lower())
            return ''.join(git(repo, 'show', f'{r}:{f}') for f in (fs[-3:] or [sm]))
        ref = ''.join(_main_sm(r) for r in ('main', 'origin/main')) if git(repo, 'rev-parse', '--abbrev-ref', 'HEAD') != 'main' else ''
        cov = [h for h in after.split() if ref and h[:7] in ref]
        if cov: after = ' '.join(h for h in after.split() if h not in cov)
    n = len(after.split()) if after else 0
    owns = (not tail) or bool(git(repo, 'log', '--format=%h', f'--grep=session_{tail}', '--', os.path.dirname(sm) + '/'))   # тека самого самері, не вся sessions/: AE S139 — тека sessions/FAB-1/ давала хибне ✗ «самері ядра відстає»
    if n and is_kernel and not owns:
        L.append(('ⓘ', f'самері ядра веде сесія ядра; коміти цієї сесії тут — {n}: вони мають бути в самері репо продукту (Lens_governance_protocol.md:139)'))
    elif n:
        L.append(('✗', f'самері відстає: після {last[:7]} комітів агента без самері — {n} ({" ".join(after.split()[:5])}) → §0/§1'))
    else:
        L.append(('✓', 'самері не відстає'))
    # (3) шляхи: §0 · стартове · «Коротко» планів, на які посилається §0
    if s0: check_paths(repo, s0, '§0', L)
    if st: check_paths(repo, st, 'стартове', L)
    for m in PATH_RE.finditer(s0 or ''):
        rp, p = m.group(1), m.group(2)
        if rp or not p.endswith('.md') or 'sessions/' in p or 'docs/summary/' in p: continue
        f = os.path.join(repo, p)
        if not os.path.isfile(f): continue
        k = section(open(f, encoding='utf-8').read(), KOROTKO)
        if k is not None: check_paths(repo, k, f'{p} «Коротко»', L)
    # (4) історія в §0
    if s0:
        h = sorted({m.group(0).lower() for m in STALE_RE.finditer(s0)})
        if h: L.append(('⚠', '§0 має «' + '», «'.join(h) + '» — історія чи ще відкрите? (у §0 — лише як є)'))
        ss_ = stale_stand(repo, sm, s0)
        if ss_: L.append(ss_)
    # (5) гейт: черга під стелею, рядки ≤ 2000 знаків — Lens_validate.py
    kd = repo if is_kernel else repo_dir(repo, 'lens-governance')
    v = os.path.join(kd or '', 'kernel/Lens_validate.py')
    if kd and os.path.isfile(v) and (is_kernel or os.path.isdir(os.path.join(repo, 'lens'))):
        r = subprocess.run([sys.executable, v, '--gov' if is_kernel else '--product', '.'], cwd=repo, capture_output=True, text=True)
        tot = [x for x in r.stdout.splitlines() if 'ПІДСУМОК' in x]
        s = tot[-1].strip() if tot else 'підсумку нема'
        L.append(('✗' if re.search(r'✗ [1-9]', s) else '✓', 'гейт: ' + s))
    # (6) описи відстали від змін (уточнення Konst 09.10, CC-6: README був прикладом, суть — «новий агент не зрозуміє»):
    # код, змінений комітами цієї сесії → усі .md, що його згадують (README · ARCHITECTURE · план · INDEX · CLAUDE.md …), а сесія їх не міняла → ⚠ перевір
    if tail:
        code, stale = stale_docs(repo, tail)
        # вузловий файл (його згадують > 4 описів, що не мінялись) — згадки довідкові: один рядок ⓘ замість ⚠ на кожен документ
        # (еволюція гачка 10.10: Lens_validate.py дав ⚠ на 10 документів ядра — шум; слово Konst «гачок має самопокращуватись»)
        cnt = {c: sum(c in v for v in stale.values()) for c in code}
        hubs = sorted(c for c, n in cnt.items() if n > 4)
        if hubs:
            L.append(('ⓘ', 'вузлові файли сесії — їх згадують багато описів: ' + ' · '.join(f"{os.path.basename(c)} ({cnt[c]})" for c in hubs) + ' — перевір лише ті описи, що розповідають саме про змінену поведінку'))
            stale = {d: [c for c in v if c not in hubs] for d, v in stale.items()}; stale = {d: v for d, v in stale.items() if v}
        if stale:
            top = sorted(stale, key=lambda d: -len(stale[d]))[:6]
            L.append(('⚠', 'описи, що згадують змінений у сесії код, але не мінялись: ' + ' · '.join(f"{d} ({', '.join(os.path.basename(c) for c in stale[d][:3])})" for d in top) +
                      (f' (+{len(stale) - 6})' if len(stale) > 6 else '') + ' — перевір, чи новий агент не піде за протухлим описом (звірка Haiku: `python3 <ядро>/tools/claude-code/doc_drift.py run`)'))
            try:   # Б1 (Konst 07.12): звірка Haiku сама — фоном, з кешем (`doc_drift.auto`); збій приладу ревізію не валить
                import doc_drift; dv = doc_drift.auto(repo)
                if dv: L.append(dv)
            except Exception as e: L.append(('ⓘ', f'звірка описів Haiku: не перевірено ({type(e).__name__})'))
        elif code: L.append(('✓', f'описи змін сесії оновлено (код: {len(code)} файлів)'))
        try:   # FIND-1 (в), 20.12: нові файли ядра ⟂ рядки дверей — Haiku фоном, кеш за повним запитом (`doc_drift.doors_auto`); лише ядро; збій ревізію не валить
            import doc_drift; dv = doc_drift.doors_auto(repo)
            if dv: L.append(dv)
        except Exception as e: L.append(('ⓘ', f'звірка дверей Haiku: не перевірено ({type(e).__name__})'))
        try:   # QR CC-29, Konst 22.12.2026 «інструмент просто лежить»: новий прилад ядра — чи агент його справді запускає (`handoff_exam.py use`)
            if tail and os.path.basename(repo) in KERNEL_NAMES and not os.environ.get('LENS_NO_SELFTEST'): import doc_drift, handoff_exam; L += handoff_exam.use_state(doc_drift.new_files(repo, tail))
        except Exception as e: L.append(('ⓘ', f'іспит «запустив»: не перевірено ({type(e).__name__})'))
    # (8) кандидат у бриф (BRIEF-1, розширення 10.10): id відкритої черги згадано в самері ≥ N_BRIEF різних сесій, а брифу / плану з цим id нема.
    #     BRIEF-2 5б–5в (AE S94, заміри на AE): поріг 3 → 2 (= шаблон); id з літерами (`AE-PORT`) раніше були невидимі; «бриф є» = id у назві
    #     файлу брифу / плану або в його шапці (до першого `## `), а не будь-яка згадка — бриф AE-PORT згадував AE-T · D3 · E2 · POL і глушив усі.
    #     Не-Lens репо: рядок черги > Q_ROW → ⚠ «час для брифу» (у Lens це ✗ гейта `q_long`).
    qf = [f for f in (glob.glob(os.path.join(repo, 'lens', '*_CHERGA.md')) + glob.glob(os.path.join(repo, 'kernel', '*_CHERGA.md')) + glob.glob(os.path.join(repo, 'docs', 'CHERGA.md')))]
    if qf:
        qt = open(qf[0], encoding='utf-8').read(); qt = qt[qt.find('## Відкрите'):] if '## Відкрите' in qt else qt
        ids = sorted(set(re.findall(r'^\|\s*\*{0,2}`([A-Z]+-[A-Z0-9]+(?:\.\d+)?)`', qt, re.M)))
        sums = [p for p in glob.glob(os.path.join(repo, 'sessions', '**', '*summary*.md'), recursive=True) + glob.glob(os.path.join(repo, 'docs', 'summary', '**', '*.md'), recursive=True) + glob.glob(os.path.join(repo, 'archive', 'summaries', '**', '*summary*.md'), recursive=True)]
        briefs = [p for p in glob.glob(os.path.join(repo, '**', '*.md'), recursive=True) if re.search(r'brief|BRIEF|PLAN|_plan', os.path.basename(p)) and '/archive/' not in p]
        btxt = ' '.join(os.path.basename(p) + ' ' + open(p, encoding='utf-8', errors='replace').read().split('\n## ', 1)[0] for p in briefs)   # назва + шапка
        live_md = {p: open(p, encoding='utf-8', errors='replace').read().splitlines() for p in glob.glob(os.path.join(repo, '**', '*.md'), recursive=True)
                   if not re.search(r'/(archive|node_modules|journal)/', p) and 'INDEX' not in os.path.basename(p) and 'JOURNAL' not in os.path.basename(p).upper()}
        # (8в-б) пункт ЯДРА, чиє рішення живе в репо продукту (QR CC-25, 20.12.2026: `FIND-1` — черга ядра, а ескізи, план, вирок Sol — у QR-Lens;
        #      ядро рахувало лише свої файли й мовчало). Ядро → ще й живі .md репо продуктів сесії поруч (session_repos теки ядра). Зуб: HC_INJECT=spreadx.
        if is_kernel and os.environ.get('HC_INJECT') != 'spreadx':
            for sib in session_repos(os.path.dirname(repo)):
                if os.path.realpath(sib) == os.path.realpath(repo): continue
                for p in glob.glob(os.path.join(sib, '**', '*.md'), recursive=True):
                    if not re.search(r'/(archive|node_modules|journal)/', p) and 'INDEX' not in os.path.basename(p) and 'JOURNAL' not in os.path.basename(p).upper():
                        live_md[p] = open(p, encoding='utf-8', errors='replace').read().splitlines()
        cand = []
        for i in ids:
            n = sum(1 for p in sums if re.search(r'(?<![\w-])' + re.escape(i) + r'(?![\w.])', open(p, encoding='utf-8', errors='replace').read()))
            row = next((l for l in qt.splitlines() if re.match(r'^\|\s*\*{0,2}`' + re.escape(i) + '`', l)), '')   # «бриф не треба: <чому>» у рядку черги — відповідь на цей ⚠ (18.10.2026: без неї ⚠ висів вічно)
            if 'бриф не треба' in row.lower() or re.search(r'(?<![A-Za-z0-9-])' + re.escape(i) + r'(?![A-Za-z0-9]|\.\d)', btxt): continue
            # (8в) «рішення одного пункту в ≥ 3 місцях» (тригер брифу в CLAUDE.md ядра; Konst EquipLens S69 10.12: «третю умову не перевіряє ніхто — хіба це нормально?»):
            #      живий .md (без archive/, INDEX, журналів), де рядки з id разом ≥ SPREAD_CH знаків — місце рішення; голий вказівник «див. X-1» коротший. Чат — через правило «з чату в репо тим самим ходом».
            #      Світ (ADR, 10.12.2026): запис рішення — щоб не відтворювати його з чатів і тікетів; дім один, решта — вказівники.
            rx = re.compile(r'(?<![\w-])' + re.escape(i) + r'(?![\w.])'); sp = []
            for p in live_md:
                ch = mention(live_md[p], rx)
                if ch >= SPREAD_CH: sp.append(os.path.basename(p) if p.startswith(repo + os.sep) else os.path.relpath(p, os.path.dirname(repo)).split(os.sep)[0] + ':' + os.path.basename(p))
            why = ([f'{n} самері'] if n >= N_BRIEF else []) + ([f'рішення в {len(sp)} файлах: ' + ', '.join(sp[:4]) + (f' +{len(sp) - 4}' if len(sp) > 4 else '')] if len(sp) >= SPREAD_N else [])
            if why: cand.append((len(sp), f'{i} (' + ' · '.join(why) + ')'))
        cand = [c for _, c in sorted(cand, key=lambda x: -x[0])]
        if cand: L.append(('⚠', f'кандидат у бриф — пункт тягнеться ≥ {N_BRIEF} сесії або рішення розсипане по ≥ {SPREAD_N} файлах, а брифу нема: ' + ' · '.join(cand[:5]) + ' → tools/claude-code/templates/BRIEF_template.md (з прополкою джерел) або рядок «бриф не треба: чому» у черзі'))
        # (8г) сторож закриття брифу — S85 (Konst 17.12.2026: бриф REV-8 лишився живим після «усі латки — тоді в архів»; «приймаю з підсиленням»).
        #      Живий бриф, у якого (А) кожен рядок §5 «Кроки» має ✅ і жодного ☐ · ▶ · ⏳ або (Б) рядок черги з його id каже «→ закрити» / «в архів»,
        #      → ⚠ закрий або назви, що лишилось (рядок §5 ☐). Підсилення: дві ознаки — розмітка брифів різна (✅ будь-де в рядку), а §5 застаріває
        #      (HOST-1: §5 без ✅, черга «усе ✅ → закрити» з 23.11). Зуб HC_INJECT=noclose — сторож мовчить.
        shut = []
        for p in briefs:
            if not p.endswith('_brief.md') or os.environ.get('HC_INJECT') == 'noclose': continue
            bid = re.sub(r'^(?:[A-Za-z]+_)?Lens_|^EquipLens_', '', os.path.basename(p))[:-len('_brief.md')]   # S85 №8: те саме правило, що в (9) і (10)
            BL = open(p, encoding='utf-8', errors='replace').read().split('\n')
            a5 = next((k for k, l in enumerate(BL) if re.match(r'^## §5(?![-\w])', l)), None); R5 = []   # S85 №7: «§5-б» — інший розділ
            if a5 is not None:
                b5 = next((k for k in range(a5 + 1, len(BL)) if BL[k].startswith('## ')), len(BL))
                sep = lambda l: re.match(r'^\|[\s:|-]+\|?\s*$', l)
                R5 = [l for k, l in enumerate(BL[a5 + 1:b5], a5 + 1) if l.startswith('|') and not sep(l) and not (k + 1 < b5 and sep(BL[k + 1]))]   # шапка — рядок над розділювачем, не «перший»
            last = lambda l: re.split(r'(?<!\\)\|', l.strip().strip('|'))[-1]
            A = bool(R5) and all('✅' in l and not re.search('☐|▶|⏳|◐|⏸|🔒|✗', l) and (re.search(r'✅', last(l)) or not last(l).strip()) for l in R5)   # S85 №6: стан — остання клітинка; ◐ і ⏸ — не готово
            row = next((l for l in qt.splitlines() if re.match(r'^\|\s*\*{0,2}`' + re.escape(bid) + '`', l)), '')
            B = bool(re.search(r'→\s*закрити|в архів', row)) and not re.search(r'не\s+(закри|в архів)', row)
            B = B and not any('☐' in l for l in R5)   # аудит Sonnet S85 №5: рядок §5 ☐ («що лишилось») — відповідь і на ознаку Б, як радить сам ⚠
            if A or B: shut.append(f"{bid} ({'усі кроки §5 ✅' if A else 'черга: «закрити»'})")
        if shut: L.append(('⚠', 'бриф готовий до закриття, а живий: ' + ' · '.join(shut[:5]) + ' → закрий: `git mv` в архів + рядок черги + INDEX тим самим комітом, або рядок §5 ☐ з тим, що лишилось'))
        if not os.path.isdir(os.path.join(repo, 'kernel')) and not glob.glob(os.path.join(repo, 'lens', '*_INDEX.md')):
            lng = [f"{m.group(1)} ({len(l)})" for l in qt.splitlines() for m in [re.match(r'^\|\s*\*{0,2}`([^`]+)`', l)] if m and len(l) > Q_ROW]
            if lng: L.append(('⚠', f'час для брифу — рядок черги > {Q_ROW} знаків (наріс шарами): ' + ' · '.join(lng[:5]) + ' → tools/claude-code/templates/BRIEF_template.md, у черзі — стан і вказівник'))
    # (9) бриф за шаблоном і свіжий (BRIEF-2, «так» Konst 19.10.2026, AE S93): бриф AE-PORT народився повз шаблон, а (3) мовчки пропускав
    #     бриф без «Коротко» — відсутність стандарту виглядала як «усе гаразд». Тепер: живий бриф без §0 «Коротко» зі Стан · Далі · Чекає — ✗
    #     (і в `kernel/`: до 19.10 там був виняток ⚠ для спільного файла брифів — розпилено, AE S94); свіжість — після останньої правки брифу є коміти, що змінили
    #     не лише .md, — ⚠ «відстає на N» (світ: stale-cli, Doc Drift Detector — історія git документа ⟂ коду, 19.10.2026; нагадування на коміт —
    #     hooks/brief-guard.sh). Сліпа пляма (та сама у світі): будь-яка правка брифу робить його «свіжим», навіть не в «Коротко».
    lag = []
    for p in sorted(glob.glob(os.path.join(repo, '**', '*.md'), recursive=True)):
        rel = os.path.relpath(p, repo).replace(os.sep, '/')
        if not re.search(r'(^|/)briefs/[^/]+\.md$|_brief\.md$|BRIEF[^/]*\.md$', rel) or rel.startswith('archive/') or '/archive/' in rel or 'templates/' in rel: continue
        k = section(open(p, encoding='utf-8', errors='replace').read(), KOROTKO)
        if k is None or not all(re.search(w, k) for w in ('Стан', 'Далі', 'Чекає')):
            L.append(('✗', f'бриф {rel} не за шаблоном: нема §0 «Коротко» зі Стан · Далі · Чекає → tools/claude-code/templates/BRIEF_template.md')); continue
        last = git(repo, 'log', '-1', '--format=%H', '--', rel)
        # REV-3 (AE S151, 16.11.2026; 💡 S147 «так, з підсиленням» Konst): «відстає» — лише коміти, що зачепили ПРЕДМЕТ брифу, не будь-який код репо
        #   (до того — 11 хибних ⚠ на кожній ревізії AE). Предмет: рядок шапки «стежить за: `шлях` · `тека/` · `ґлоб*`» → інакше шляхи в бектиках
        #   з §0 «Коротко», що існують у репо → інакше стара логіка з підказкою «додай «стежить за»». «стоїть до: дд.мм.рррр» у шапці — бриф свідомо
        #   стоїть: до дати мовчимо. Світ: `stale` (socket.dev/npm/package/@whenlabs/stale, 16.11.2026) — документ «відстає», коли файли, на які він
        #   посилається, мали коміти після нього; беремо мапу «документ → свої шляхи»; поріг віку (30 дн.) не беремо — у нас свіжість комітами.
        head = open(p, encoding='utf-8', errors='replace').read().split('\n## ', 1)[0]
        hold = re.search(r'стоїть до:\s*(\d{2})\.(\d{2})\.(\d{4})', head)
        if hold and time.strftime('%Y%m%d') <= hold.group(3) + hold.group(2) + hold.group(1): continue
        wl = re.search(r'(?m)стежить за:\s*(.+)$', head)
        subj = re.findall(r'`([^`:]+)`', wl.group(1).split(' — ')[0]) if wl else [x for x in re.findall(r'`([^`\s:]+/[^`\s:]*|[^`\s:/]+\.[a-z]{1,5})`', k) if os.path.exists(os.path.join(repo, x.rstrip('*')))]
        hit = lambda f: not subj or any(f == x or (x.endswith('/') and f.startswith(x)) or __import__('fnmatch').fnmatch(f, x) for x in subj)
        if last:
            n = sum(1 for c in git(repo, 'log', '--format=%H', f'{last}..HEAD').split() if any(f and not f.lower().endswith(NOT_CODE) and hit(f) for f in git(repo, 'show', '--name-only', '--format=', c).split('\n'))
                    and not re.search(r'бриф\s*:', git(repo, 'log', '-1', '--format=%B', c), re.I))   # «бриф: …» у коміті — брифи розглянуто свідомо (як brief-guard); AE S94: код BRIEF-2 робив «відсталим» бриф ARCH-1
            if n: lag.append(f'{rel} ({n} коміт(ів) ' + ('його предмета' if subj else 'коду — предмет не названо: «стежить за: `шлях`» у шапку') + ')')
    if lag:   # REV-7 Ш (аудит S61): ⚠ на кожен бриф щоревізії — шум; один рядок з переліком
        L.append(('⚠', f'бриф відстає — {len(lag)}: ' + ' · '.join(lag[:6]) + (f' (+{len(lag) - 6})' if len(lag) > 6 else '') + ' — коміти після останньої правки брифу; §0 «Коротко» і «Кроки» ще «як є»?'))
    # (9б) бриф ⟂ джерела (EXAM-2 кроки 14 і 18; Konst EquipLens S83 ≈ 23:00: «обов'язково дороби сторожа повноти брифів — ми кожної сесії щось
    #      дописуємо в бриф»): прийняте з рецензій `reviews/` має стати рішенням (§3) чи кроком (§5) брифу, звіт з прийнятим — не сирота.
    #      Прилад — brief_sources.py (детерміновано, $0); ✗ → без печатки «ревізія ✓». Збій приладу ревізію не валить.
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import brief_sources
        bs = brief_sources.check(repo)
        bad = [m for s, m in bs if s == '✗']; nv = sum(1 for s, _ in bs if s == 'ⓘ')
        L += [('✗', m) for m in bad[:6]] + [('⚠', m) for s, m in bs if s == '⚠'][:4]
        if len(bad) > 6: L.append(('✗', f'бриф ⟂ джерела: ще {len(bad) - 6} пропусків — python3 <ядро>/tools/claude-code/brief_sources.py check {repo}'))
        if nv: L.append(('ⓘ', f'бриф ⟂ джерела: не звірено {nv} (звіт без таблиці ВИРОКИ, вироки ☐ чи джерела нема) — python3 <ядро>/tools/claude-code/brief_sources.py check {repo}'))
    except Exception as e: L.append(('ⓘ', f'бриф ⟂ джерела: не перевірено ({type(e).__name__})'))
    # (10) черга ≡ брифи (Konst AE S151, 17.11.2026: «для кожного пункту черги вкажемо посилання на бриф… щоб такого більше не траплялося»).
    #      Урок: бриф AE-AI жив без свого пункту — шлях до нього стояв лише в чужих рядках (AE-SCN, «Відкладено»), і маршрут його не побачив.
    #      (а) бриф-сирота: id живого брифу (`<id>_brief.md`, у ядрі `Lens_<id>_brief.md`) не стоїть у першій клітинці рядка «Відкрите»
    #          і не є пунктом «Відкладено» (пункт починається з `id` або несе «бриф `шлях`») → ⚠; згадка шляху в чужому рядку — не власник;
    #      (б) рядок «Відкрите» без шляху до брифу (`…_brief.md`) → ⚠; «бриф не треба» — вже не відповідь (те саме слово Konst).
    if qf:
        qfull = open(qf[0], encoding='utf-8').read()
        def part(head):
            i = qfull.find(head)
            if i < 0: return ''
            j = qfull.find('\n## ', i + 1); return qfull[i:j if j > 0 else len(qfull)]
        op, dfr = part('## Відкрите'), part('## Відкладено')
        first = [m.group(1) for m in re.finditer(r'(?m)^\|([^|]*)\|', op)]
        own_open = set(re.findall(r'`([^`]+)`', ' '.join(first)))
        items = [l for l in dfr.splitlines() if l.startswith('- ')]
        orphan = []
        for b in sorted(glob.glob(os.path.join(repo, '**', '*_brief.md'), recursive=True)):
            rel = os.path.relpath(b, repo).replace(os.sep, '/')
            if rel.startswith('archive/') or '/archive/' in rel or 'templates/' in rel: continue
            bid = re.sub(r'^(?:[A-Za-z]+_)?Lens_', '', os.path.basename(b)[:-len('_brief.md')])   # ядро `Lens_ARCH-2` · продукт `QR_Lens_QRL11` (хибне QR CC-20, 06.12)
            bids = {bid, re.sub(r'^([A-Za-z]+)(\d)', r'\1-\2', bid)}                              # QRL11 → QRL-11: id у черзі з дефісом
            if bids & own_open: continue
            if any(any(re.match(r'^- \*{0,2}`' + re.escape(x) + '`', l) for x in bids) or re.search(r'бриф\s+`[^`]*' + re.escape(os.path.basename(b)) + '`', l) for l in items): continue
            orphan.append(rel)
        if orphan: L.append(('⚠', 'бриф-сирота — живий бриф без свого пункту черги (рядок «Відкрите» з його id у першій клітинці або пункт «Відкладено»): ' + ' · '.join(orphan[:6]) + ' → рядок черги, або бриф закрито → archive/'))
        # AE S155 (Konst 18.11: «обери сам, що краще — нове чи старе»): бриф — за тригером CLAUDE.md ядра, не на кожен пункт (практика: тікета досить
        #   для малого й оборотного, документ — за розміром і ризиком; Google «Design Docs at Google», Polar handbook, 18.11.2026);
        #   «не загубитись» (В-397) тримає свій рядок «Відкрите» + «бриф-сирота»; тут — лише рядок > 2000 знаків без брифу (тригер «рядок черги > 2000»)
        nob = [m.group(1) for l in op.splitlines() for m in [re.match(r'^\|\s*\*{0,2}`([^`]+)`', l)] if m and len(l) > 2000 and not re.search(r'_brief\.md', l)]
        if nob: L.append(('⚠', 'рядок черги > 2000 знаків без брифу — час для брифу (тригер `CLAUDE.md` ядра): ' + ' · '.join(nob[:6]) + ' → tools/claude-code/templates/BRIEF_template.md'))
    # (11)–(15) REV-5 Л1 (Konst AE S155, 18.11.2026: «ревізія ✓, а купа дірок… ліки»): перевірки ВІДСУТНОСТІ. Корінь: (1)–(10) судять те, що є
    #   (шлях живий, самері не відстає), а діра S155 — те, чого нема (рішення без рядка черги, стартове старе, id уже був). Світ: «Handoff Debt»
    #   (arXiv 2606.02875, 06.2026; 18.11.2026) — передачу губить саме відсутнє: непояснені зміни й докази перевірки. HC_INJECT=rev5 вимикає — зуб selftest.
    if os.environ.get('HC_INJECT') != 'rev5':
        absence(repo, text, s0, st, sm, qf, tail, L)
    kept(repo, sm, text, L)   # (17) REV-6: якорі «Свідомо лишено» — і в revision, і в гачку після коміту (handoff-remind.sh post: нове ⚠ — одразу)
    # (7) незбережене: контейнер скинеться — пропаде
    dirty = [x for x in subprocess.run(['git', '-C', repo, 'status', '--porcelain'], capture_output=True, text=True).stdout.split('\n') if x.strip()]
    if dirty: L.append(('✗', f'незакомічене: {len(dirty)} ({", ".join(x[3:] for x in dirty[:4])}) — коміт і push до переїзду'))
    if git(repo, 'remote'):
        if not git(repo, 'branch', '-r', '--contains', 'HEAD'): L.append(('✗', 'HEAD нема на жодній гілці GitHub — push до переїзду'))
        else:
            n_main = git(repo, 'rev-list', '--count', 'origin/main..HEAD')
            if n_main and n_main != '0': L.append(('ⓘ', f'у main нема {n_main} комітів (лише гілка сесії) — так задумано?'))
            sg = summary_gap(repo, sm, st)
            if sg: L.append(sg)
    if not is_kernel:
        fr_, cs_ = fresh_lines(repo, sm), cores(repo)   # QUEUE-1: суворо — лише для рядків, написаних від 01.01.2027
        kd_ = kernel_debt(text, fr_, cs_)
        ro_ = bool(cs_) and os.path.exists(os.path.join(cs_[0], '.git', 'lens-readonly')); rw = lambda g, t: ('⚠', t + ' · ядро лише для читання — звідси не записати') if ro_ else (g, t)   # Sol, 01.01.2027: ✗, якого сесія не може закрити, — не її ✗
        if kd_: L.append(rw(*kd_))
        sf_ = summary_fault(text, tool_names(), fr_, cs_) if os.environ.get('HC_INJECT') != 'fault' else None
        if sf_: L.append(rw('✗', f'(22) самері записує ваду приладу ядра й іде далі: «{sf_[:110]}…» → виправ прилад у цій сесії, випадок — рядком журналу гачків ({FHOW}), тут — вказівник «журнал гачків»'))
    return name, L

def summary_gap(repo, sm, st):
    """REV-7 Д6 (EquipLens S62): живого самері нема в origin/main, а стартове не називає гілку, де воно лежить → ✗ (нова сесія стартує з main
    і самері не побачить). Зуб: HC_INJECT=sgap."""
    if os.environ.get('HC_INJECT') == 'sgap' or not git(repo, 'rev-parse', '-q', '--verify', 'origin/main'): return None
    if subprocess.run(['git', '-C', repo, 'cat-file', '-e', f'origin/main:{sm}'], capture_output=True).returncode == 0: return None
    br = git(repo, 'rev-parse', '--abbrev-ref', 'HEAD')
    if br and br != 'HEAD' and br in (st or ''): return None
    return ('✗', f'самері {os.path.basename(sm)} лише на гілці {br or "?"} — нова сесія стартує з main і його не побачить → fast-forward main (після гейтів) або назви гілку в стартовому (REV-7 Д6)')

# QUEUE-1 п.4 (01.01.2027, аудит Sol C1–C6 · C10: (20) і (22) приймали вигаданий `ID`, порожній вказівник на журнал, «пропуск» без дії, чужу мітку,
#   коміт поза main і «чекаємо» замість рішення). Суворіше — лише для записів від STRICT_FROM: рядок самері — за git blame, рядок журналу — за його датою.
#   Зуб: HC_INJECT=loose.
STRICT_FROM = datetime.date(2027, 1, 1)
SID_RE = r'`[A-ZА-ЯІЇЄ][A-ZА-ЯІЇЄ0-9]*-[A-ZА-ЯІЇЄ0-9]+(?:\.\d+)?`'
JOURNAL_PTR = re.compile(r'(?i)журнал\w* (?:гачків|ядра)|HOOK_JOURNAL')

def row_date(row, today=None):
    """Дата рядка журналу «| ДД.ММ[.РРРР] …» → date | None; без року — як у journal_health: далі ніж на 2 дні вперед — минулий рік."""
    m = re.match(r'^\|\s*(\d\d)\.(\d\d)(?:\.(\d{4}))?(?!\d)', row)
    if not m: return None
    today = today or datetime.date.today()
    try:
        d = datetime.date(int(m[3] or today.year), int(m[2]), int(m[1]))
        return d.replace(year=d.year - 1) if not m[3] and (d - today).days > 2 else d
    except ValueError: return None

def strict_row(row, today=None):
    d = row_date(row, today)
    return os.environ.get('HC_INJECT') != 'loose' and bool(d) and d >= STRICT_FROM

def fresh_lines(repo, rel):
    """→ {номер рядка: сесія, що його написала ('' — ще не в коміті чи без трейлера)} — лише рядки файла, написані від STRICT_FROM.
    `-C`: рядок, перенесений зі старого самері в нове, лишається за тим, хто його написав, — інакше кожен переїзд робив би борг «новим» і чужим. 3, не типові 40:
    git рахує лише латинські літери й цифри рядка, а наші рядки — кирилицею (замір 01.01.2027); рядок зовсім без латиниці лишиться за тим, хто переніс."""
    if os.environ.get('HC_INJECT') == 'loose': return {}
    r = subprocess.run(['git', '-C', repo, 'blame', '-C3', '--line-porcelain', '--', rel], capture_output=True, encoding='utf-8', errors='replace')
    if r.returncode:   # файла ще нема в git — усі рядки нові
        if git(repo, 'ls-files', '--', rel) or not git(repo, 'rev-parse', '--git-dir'): return {}
        return {i: '' for i in range(1, len(open(os.path.join(repo, rel), encoding='utf-8').read().split('\n')) + 1)}
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import deadlines
    shallow = git(repo, 'rev-parse', '--is-shallow-repository') == 'true'
    out, sess, sha, no, ts, edge = {}, {}, '', 0, 0, False
    for l in r.stdout.split('\n'):
        m = re.match(r'([0-9a-f]{40}) \d+ (\d+)', l)
        if m: sha, no, edge = m[1], int(m[2]), False
        elif l.startswith('committer-time '): ts = int(l.split()[1])
        elif l == 'boundary': edge = True
        elif l.startswith('\t'):
            if set(sha) == {'0'}: out[no] = ''
            elif not (shallow and edge) and deadlines.day(ts) >= STRICT_FROM:   # межа мілкого клону — дата не рядка, а зрізу
                if sha not in sess:
                    t = re.search(r'Claude-Session: \S*?session_(\w+)', git(repo, 'log', '-1', '--format=%B', sha)); sess[sha] = t[1] if t else ''
                out[no] = sess[sha]
    return out

def cores(repo):
    """Клони ядра, де шукати `sha`, `ID` і журнал: поруч із репо, свій, /tmp."""
    here = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    c = [repo_dir(repo, 'lens-governance'), here, os.environ.get('LENS_KERNEL_TMP', '/tmp/lens-governance')]
    return list(dict.fromkeys(os.path.abspath(x) for x in c if x and os.path.isdir(os.path.join(x, 'kernel'))))

def full(c):
    return git(c, 'rev-parse', '--is-shallow-repository') != 'true'

def has_commit(cs, sha):
    """Коміт є в якомусь клоні ядра. Мілкий клон лише підтверджує; «нема» — вирок тільки за повним (нема повного — не судимо): мілка копія /tmp поруч не гасить суд."""
    return any(git(c, 'rev-parse', '-q', '--verify', sha + '^{commit}') for c in cs) or not any(map(full, cs))

def core_has_id(cs, i):
    """`ID` заведено в ядрі: рядок таблиці, пункт, заголовок чи ⏰ у kernel/*.md · бриф з цим id · рядок черги в історії (закрите з таблиці прибирають)."""
    e = re.escape(i); rx = re.compile(r'(?m)^(?:\|\s*\*{0,2}`|[-*] \*{0,2}`|- ⏰[^\n]*?`|#{1,6}\s+`?)' + e + r'(?![\w-]|\.\d)')
    for c in cs:
        if glob.glob(os.path.join(c, 'kernel', f'Lens_{i}_brief.md')) or glob.glob(os.path.join(c, 'archive', '**', f'*BRIEF_{i}*.md'), recursive=True): return True
        if any(rx.search(open(f, encoding='utf-8', errors='replace').read()) for f in glob.glob(os.path.join(c, 'kernel', '**', '*.md'), recursive=True)): return True
        h = git(c, 'log', '-F', f'-S`{i}`', '--format=', '-p', '--', 'kernel/Lens_governance_CHERGA.md')
        if any(rx.search(l[1:]) for l in h.split('\n') if l[:1] in '+-'): return True
    return not any(map(full, cs))

def journal_row(cs, sessions):
    """Чи є в журналі гачків рядок однієї з цих сесій; сесії невідомі (локально) — не судимо."""
    keys = [f'session_{x[:16]}' for x in sessions if x]
    if not keys: return True
    for c in cs:
        h = os.path.join(c, 'tools', 'claude-code', 'hooks')
        for f in glob.glob(os.path.join(h, 'journal', '*.md')) + glob.glob(os.path.join(h, 'HOOK_JOURNAL.md')):
            if any(l.startswith('| ') and any(k in l for k in keys) for l in open(f, encoding='utf-8', errors='replace')): return True
    return False

def ref_gap(line, sess, cs):
    """Рядок самері (новий) з посиланням у ядро → чого бракує або None: sha і `ID` мусять існувати, вказівник на журнал — мати рядок сесії."""
    shas = re.findall(r'lens-governance@([0-9a-f]{7,40})', line) + re.findall(r'(?i)ядр[оі][^|\n]{0,40}`([0-9a-f]{7,40})`', line)
    ids = [x.strip('`') for x in re.findall(SID_RE, line)]
    briefs = re.findall(r'Lens_([A-Za-z0-9-]+)_brief', line)
    fake = [x for x in re.findall(r'lens-governance@([0-9a-f]{7,40})(?![0-9a-zA-Z])', line) if not has_commit(cs, x)]
    if fake: return f'у ядрі нема `{fake[0]}`'   # прямо названий коміт ядра мусить існувати: справжній `ID` поруч його не прикриває (Sol, 01.01.2027)
    if any(has_commit(cs, x) for x in shas) or any(core_has_id(cs, x) for x in ids): return None
    if any(glob.glob(os.path.join(c, '**', f'Lens_{x}_brief*.md'), recursive=True) or glob.glob(os.path.join(c, 'archive', '**', f'*BRIEF_{x}*.md'), recursive=True) for x in briefs for c in cs): return None
    if 'Lens_governance_CHERGA' in line and not ids: return None
    if JOURNAL_PTR.search(line):
        return None if journal_row(cs, [sess, mine_tail()]) else 'вказівник на журнал гачків, а рядка цієї сесії в журналі нема'
    bad = [f'`{x}`' for x in ids] + [f'`{x}`' for x in shas] + [f'Lens_{x}_brief' for x in briefs]
    return f'у ядрі нема {", ".join(bad[:3])}' if bad else 'без посилання'

KDEBT = re.compile(r'(?i)ядр\w*[^|\n]{0,80}?кандидат|кандидат[^|\n]{0,80}?ядр\w*')
KDEBT_OK = re.compile(r'lens-governance@[0-9a-f]{7}|`[A-ZА-ЯІЇЄ][A-ZА-ЯІЇЄ0-9]*-[A-ZА-ЯІЇЄ0-9]+`|Lens_[A-Za-z0-9-]+_brief|HOOK_JOURNAL|Lens_governance_CHERGA')
KDEBT_ITEM = re.compile(r'^\s*(?:\||[-*+]\s|\d+[.)]\s)')   # C1: і таблиці, і списки
KDEBT_NONE = re.compile(r'(?i)кандидат\w*(?:\s+(?:у|в|до)\s+ядр\w+)?\s*(?:[—–:-]\s*)?(?:нема\w*|0(?!\d))|(?<!\w)(?:нема\w*|без|0)\s+кандидат')
def kernel_debt(text, fresh=None, cs=()):
    """(20) REV-7 Д4 (EquipLens S62): рядок самері продукту «ядро … кандидат» без сліду в ядрі (`lens-governance@sha`, id черги ядра, бриф ядра,
    журнал гачків) → ✗: борг «до ядра» зникає разом із самері, коли воно йде в архів. fresh (`fresh_lines`) — нові рядки: суворіше (QUEUE-1).
    → (знак, текст) або None."""
    if os.environ.get('HC_INJECT') == 'kdebt': return None   # зуб selftest
    bad, why = [], ''
    for n, l in enumerate(text.split('\n'), 1):
        new = fresh is not None and n in fresh
        if not (KDEBT.search(l) and (KDEBT_ITEM.match(l) if new else l.startswith('|'))): continue
        if new and KDEBT_NONE.search(l): continue
        gap = ref_gap(l, fresh[n], cs) if new else (None if KDEBT_OK.search(l) else 'без посилання')
        if gap: bad.append(l.strip()[:90]); why = why or gap
    if not bad: return None
    return ('✗', f'(20) борг «до ядра» лише в самері продукту — {len(bad)}: «{bad[0]}…» ({why}) → рядок у ядрі (черга `kernel/Lens_governance_CHERGA.md`, бриф чи журнал гачків) і вказівник `lens-governance@sha` / id у рядку самері (REV-7 Д4)')


# (22) Борг ядра закриває сесія, що натрапила (Konst QR CC-34, 24.12.2026: «треба навчити машину цьому правилу»). «Прилад хибний» без дії — обхід, не вердикт:
#   `qr-data` чотири самері поспіль несли «бота, не видаляти», CC-27 — прямо «ревізія пропонує — хибно»; у журналах листопада й грудня з 91 рядка з «хибне» 30 — без жодної дії.
#   Рядок журналу гачків зі словом «хибне» несе мітку  хибне: `прилад` → дія ; дія, яку машина звіряє:
#   `lens-governance@sha` — коміт є в git ядра й міняє код приладів (tools/ · kernel/) · черга `ID` — рядок є в черзі ядра · свідомо: чому — разове: друга сесія з «свідомо» на той
#   самий прилад без виправлення між ними → ✗. Самері продукту: прилад і «хибне» поруч → вказівник на журнал гачків або коміт ядра.
#   Мітка, а не вгадування слів і дат: перша редакція різала рядок на уривки й пропускала саме випадок `promise-guard` (Sol, 24.12: 11 зауважень —
#   `reviews/xreview/2026-12-24_сторож-борг-ядра-закриває-сесія-що-натрапила.md`). Світ (24.12.2026): normalization of deviance (danluu.com/wat) — обхід стає
#   звичкою, бо «нічого не зламано»; виняток годиться, доки він видимий, свідомий і переглянутий. Межа: обходу, якого агент не записав, машина не бачить.
#   Рядки від 01.01.2027 (QUEUE-1): «пропуск» теж вимагає мітки (`репо@sha` — суддя в продукті) · кожен прилад, названий біля «хибне» / «пропуск», — свою ·
#   коміт ядра — досяжний з origin/main.
FAULT = re.compile(r"(?i)(?<![\w'’])хибн\w+")
NOFAULT = re.compile(r"(?i)(?:хибн\w+)[\s:*—-]*0(?!\d)|(?<!\d)0\s+хибн\w+|(?<!\w)(?:без|не)\s+хибн\w+|хибн\w+\s+(?:агента|Haiku|Sonnet|Terra|Sol)")
MISS = re.compile(r"(?i)(?<![\w'’])пропуск(?:и|ів|у|ом|ами)?(?![\w'’])")
NOMISS = re.compile(r"(?i)`[^`]*пропуск[^`→]*`|(?<![\w'’])пропуск\w*\s+(?:із|з)\s+причин\w+|пропуск\w*(?:\s+(?:очей|Konst|агента))?[\s:*—-]*(?:0(?!\d)|нема\w*)|(?<!\d)0\s+пропуск\w*|(?<!\w)(?:без|не|нема\w*)\s+пропуск\w*|пропуск\w*\s+(?:Haiku|Sonnet|Terra|Sol)")
FMARK = re.compile(r"(?i)(хибне|пропуск):\s*`([^`]+)`\s*→\s*(?:`?(?:lens-governance@)?([0-9a-f]{7,40})`?|черга\s+`([^`]+)`|(свідомо:\s*[^|;]{15,})|`?([A-Za-z][\w.-]*)@([0-9a-f]{7,40})`?)")
FHOW = 'хибне: `прилад` → `lens-governance@sha` (виправив: умова + зуб selftest) | черга `ID` (чекає слова Konst чи ліміту) | свідомо: чому (лише раз); пропуск: — те саме, або `репо@sha` (суддя в продукті)'

def norm_tool(n):
    n = re.sub(r'\.(?:sh|py|mjs|js)$', '', n.strip()); return {'commit_files': 'commit-gate'}.get(n, n)

def named_faults(row, names):
    """C5: прилади, названі впритул до «хибне» / «пропуск» (перелік після слова чи перед «— хибне»); у дужках — пояснення, не предмет."""
    t = row
    for _ in range(2): t = re.sub(r'\([^()]*\)', ' ', t)
    t = NOMISS.sub(' ', NOFAULT.sub(' ', t))
    Q = r'`[^`]+`'; LIST = rf'{Q}(?:\s*(?:,|і|й|та|·|/)\s*{Q})*'; K = r"(?:хибн\w+|пропуск(?:и|ів|у|ом|ами)?(?![\w'’]))"
    hits = [m[1] for m in re.finditer(rf"(?i)(?<![\w'’]){K}[\s:*—–×\d]*({LIST})", t)] + [m[1] for m in re.finditer(rf'(?i)({LIST})\s*[—–]\s*\**{K}', t)]
    return {norm_tool(n) for h in hits for n in re.findall(r'`([^`]+)`', h)} & {norm_tool(x) for x in names}

def fault_gap(row, k, earlier=()):
    """(22) рядок журналу → чого бракує (текст) або None. k — ядро (корінь репо); earlier — рядки журналів інших сесій, старші першими."""
    strict = strict_row(row)
    fault = FAULT.search(NOFAULT.sub(' ', row)); miss = strict and MISS.search(NOMISS.sub(' ', row))
    if not (fault or miss): return None
    marks = [m for m in FMARK.findall(row) if strict or (m[0].lower() == 'хибне' and not m[5])]
    if not marks: return f'слово «{"хибне" if fault else "пропуск"}» без мітки → допиши: {FHOW}'
    for kind, tool, sha, qid, keep, repo, rsha in marks:
        if sha:
            names = git(k, 'show', '--format=', '--name-only', '--first-parent', sha).splitlines()
            if not names: return f'`{tool}`: коміту {sha} у ядрі нема'
            exts = '' if kind.lower() == 'пропуск' else ('.py', '.sh', '.mjs', '.js')   # пропуск закриває й пункт чек-листа (.md), хибне — лише код
            if not [n for n in names if n.startswith(('tools/', 'kernel/')) and n.endswith(exts)]: return f'`{tool}`: коміт {sha} не міняє коду приладів (лише документи чи дані) — прилад не виправлено'
            if strict and git(k, 'rev-parse', '-q', '--verify', 'origin/main') and git(k, 'rev-parse', '--is-shallow-repository') != 'true' \
               and subprocess.run(['git', '-C', k, 'merge-base', '--is-ancestor', sha, 'origin/main'], capture_output=True).returncode:
                return f'`{tool}`: коміту {sha} нема в origin/main ядра — запуш, доки ні — прилад не виправлено'
        elif rsha:
            if kind.lower() != 'пропуск' and repo != 'lens-governance': return f'`{tool}`: «хибне» приладу ядра закриває коміт ядра, не {repo}@{rsha}'
            d = repo_dir(k, repo)
            if d and git(d, 'rev-parse', '--is-shallow-repository') != 'true' and not git(d, 'rev-parse', '-q', '--verify', rsha + '^{commit}'): return f'`{tool}`: коміту {rsha} у {repo} нема'
        elif qid:
            q = os.path.join(k, 'kernel/Lens_governance_CHERGA.md')
            rows = re.findall(r'(?m)^(?:\| |- ⏰[^\n]*?)`' + re.escape(qid) + '`[^\n]*', open(q, encoding='utf-8').read()) if os.path.isfile(q) else []
            if os.environ.get('HC_INJECT') != 'closed': rows = [l for l in rows if not re.search(r'(?i)\|\s*\**(?:✅\s*)?закрито', l)]   # закритий рядок — не живий (аудит Sol C7, 01.01.2027)
            if not rows: return f'`{tool}`: живого рядка `{qid}` у черзі ядра нема (згадка — не рядок)'
        else:
            last = [m for l in earlier for m in FMARK.findall(l) if m[1] == tool and (not m[3] or os.environ.get('HC_INJECT') == 'closed')][-1:]   # «черга» між двома «свідомо» — не виправлення (Sol C8)
            if last and last[0][4]: return f'`{tool}`: «свідомо» вже було в іншій сесії — удруге це борг: виправ прилад або постав у чергу'
    if strict:
        lost = named_faults(row, tool_names()) - {norm_tool(m[1]) for m in marks}
        if lost: return f'`{sorted(lost)[0]}`: прилад названо біля «хибне» / «пропуск», а своєї мітки нема → {FHOW}'
    return None

def summary_fault(text, names, fresh=None, cs=()):
    """(22) самері продукту: прилад ядра і «хибне» поруч (≤ 60 знаків) без вказівника на журнал гачків чи коміт ядра → рядок або None.
    Нові рядки (fresh) — вказівник ще й мусить існувати: коміт у ядрі, рядок цієї сесії в журналі."""
    pat = '|'.join(sorted(map(re.escape, names), key=len, reverse=True)); T = r'(?:(?<![\w-])(?:' + pat + r')(?![\w-])|(?<!\w)ревізі[яюїє]\w*)'
    near = re.compile(r'(?i)' + T + r"[^|\n]{0,60}?(?<![\w'’])хибн\w+|(?<![\w'’])хибн\w+[^|\n]{0,60}?" + T)
    for n, l in enumerate(text.split('\n'), 1):
        if not near.search(NOFAULT.sub(' ', l)): continue
        if not re.search(r'(?i)журнал\w* (?:гачків|ядра)|HOOK_JOURNAL|lens-governance@[0-9a-f]{7}|ядро[^|\n]{0,40}`[0-9a-f]{7,10}`', l): return l.strip()
        if fresh is not None and n in fresh and ref_gap(l, fresh[n], cs): return l.strip()
    return None

def tool_names():
    """Прилади ядра за іменами файлів + ярлики гачків: новий прилад сторож бачить без правки переліку."""
    h = os.path.dirname(os.path.abspath(__file__)); n = {'konst-yes', 'konst-word', 'konst-yes-stop', 'core-reach', 'core-reach-stop', 'Lens_validate'}
    for x in ('hooks/*.sh', 'hooks/*.py', '*.py', '*.mjs', '*.sh'): n |= {os.path.basename(f).rsplit('.', 1)[0] for f in glob.glob(os.path.join(h, x))}
    return n - {'signs'}

def tool_faults(repos, k=None, key=None):
    """(22) → рядки ревізії. Не залежить від логу /tmp: рядки цієї сесії беремо з журналу (Sol №10)."""
    if os.environ.get('HC_INJECT') == 'fault': return []   # зуб selftest
    roots = list(repos) + [os.path.join(os.path.dirname(r), 'lens-governance') for r in repos] + ['/tmp/lens-governance']
    k = k or next((r for r in roots if os.path.isfile(os.path.join(r, 'tools/claude-code/hooks/HOOK_JOURNAL.md'))), None)
    t = mine_tail(); key = key or ('session_' + t[:16] if t else None); L = []
    if k and key:
        h = os.path.join(k, 'tools/claude-code/hooks'); rows = [l.rstrip('\n') for f in sorted(glob.glob(os.path.join(h, 'journal', '*.md'))) + [os.path.join(h, 'HOOK_JOURNAL.md')] for l in open(f, encoding='utf-8') if l.startswith('| ')]
        gaps = [(l, g) for l in rows if key in l for g in [fault_gap(l, k, [x for x in rows if key not in x])] if g]
        if gaps: L.append(('✗', f'(22) прилад ядра хибний, а дії нема — {len(gaps)}: {gaps[0][1]} · рядок «{gaps[0][0][:90]}…». Лагодить ця сесія, зараз (правило чи те, що бачить Konst, — спершу «так»): CLAUDE_CODE.md «Борг ядра — у сесії, що натрапила»'))
    return L

def hook_crashes(sid, path=None):
    """Падіння гачків цієї сесії: диспетчер пише stderr гачків у /tmp/lens-hook-errors-<сесія>.log, гачки друкують traceback замість тиші.
    Є «Traceback» → ✗ з останнім рядком помилки (виправити гачок + тест, рядок «пропуск» у журналі гачків)."""
    f = path or f'/tmp/lens-hook-errors-{sid}.log'
    if not os.path.isfile(f): return []
    t = open(f, encoding='utf-8', errors='replace').read()
    n = max(t.count('Traceback (most recent call last)'), len(re.findall(r'(?m)^HookError:', t)))   # HookError — диспетчер: гачок вийшов з ненульовим кодом (HOOK-8)
    if not n: return []
    last = [l for l in t.splitlines() if re.match(r'^\w*(Error|Exception)\b', l)][-1:] or ['?']
    return [('✗', f'гачки падали {n} раз(и) — останнє: {last[0][:160]} → {f}; виправ гачок + тест, рядок «пропуск» у журналі гачків, тоді очисти файл')]

def hooklog_missing(log):
    """REV-7 Д7 (аудит S61): лог спрацювань живе в /tmp і зникає з контейнером — «спрацювань не записано» читалось як «гачки мовчали».
    route-remind пише рядок уже на першому ході сесії, тож порожньо = лог загинув або диспетчер не стояв → «не перевірено» (лічиться в печатці)."""
    if os.environ.get('HC_INJECT') == 'hlog': return ('ⓘ', 'журнал гачків: спрацювань цієї сесії не записано (лог диспетчера порожній)')
    return ('ⓘ', f'журнал гачків: не перевірено — логу спрацювань нема ({log or "/tmp/lens-hooks-<сесія>.tsv"}): контейнер скинуто чи диспетчер не стояв '
                  '(route-remind пише рядок уже на першому ході) → вердикти гачків сесії — з журналу сесії руками')

def shallow_line(repo):
    """REV-7 Д9 (аудит S61): обрізаний клон — (9) свіжість брифу, (13б) стартове ⟂ §0 і (14) «id уже був» бачать лише вікно історії й мовчать
    як «✓». → ⓘ «не перевірено» (лічиться в печатці). Практика — та сама, що doc_health M10–M11 (граничні коміти shallow)."""
    if os.environ.get('HC_INJECT') == 'shallow' or git(repo, 'rev-parse', '--is-shallow-repository') != 'true': return None
    n = git(repo, 'rev-list', '--count', 'HEAD') or '?'
    return ('ⓘ', f'історія: не перевірено — клон обрізаний (shallow, у вікні {n} комітів): (9) свіжість брифів · (13б) стартове ⟂ §0 · (14) «id уже був» '
                  'бачать лише вікно → git fetch --depth=1000 origin main, тоді ревізія ще раз')

def shadow_tally(sid, mine, d='/tmp'):
    """💡 ядро SYN1_0912 (Konst 09.12 «приймаю з підсиленням»): тінь `promise-guard` пише вироки в /tmp/lens-shadow-<сесія>.tsv — гине з контейнером.
    Переїзд вимагає рядок «тінь promise-guard — …» серед рядків сесії в журналі гачків і друкує його готовим (агент лише вставляє); частини — через « ; », бо «|» рве рядок таблиці журналу (S82).
    Чому: тінь судді Г1 3 тижні «збирала дані», яких ніхто не переносив (`archive/summaries/Lens_gov/Lens_kernel_BRIEF_REV-7_closed.md` §7).
    Практика (09.12.2026): лічильники тіні не переживають перемикання в блок (docs-fairvisor.pages.dev «Shadow Mode»), правило має тривкий
    звіт по днях і версіях (docs.lithic.com «Analytics and Observability») — беремо тривкий запис; окреме сховище — ні: журнал гачків і є ним."""
    f = os.path.join(d, f'lens-shadow-{sid}.tsv') if sid else ''
    if not f or not os.path.isfile(f): return []
    rows = [l.rstrip('\n').split('\t') for l in open(f, encoding='utf-8', errors='replace') if l.strip()]
    out = []
    for name in sorted({r[1] for r in rows if len(r) > 2}):
        rr = [r for r in rows if len(r) > 2 and r[1] == name]
        out.append(f"{name}: ходів {len(rr)} · не тиша {sum(r[2] != 'тиша' for r in rr)}")
    if not out or any('тінь promise-guard' in l.lower() for l in mine): return []
    return [('✗', 'тінь promise-guard без рядка в журналі гачків (tsv гине з контейнером) — встав у рядок сесії: «тінь promise-guard — ' + ' ; '.join(out) + '»')]


INFO_HOOKS = {'ctx-watch'}   # рядок лічильника контексту щоходу — інформація, вердикту не потребує (AE S144)

def hooks_journal(repos):
    """HOOK-5: спрацювання гачків цієї сесії (/tmp/lens-hooks-<сесія>.tsv, пише диспетчер) мають вердикти в журналі ядра."""
    sid = re.sub(r'[^A-Za-z0-9_-]', '', os.environ.get('CLAUDE_CODE_SESSION_ID', ''))
    log = f'/tmp/lens-hooks-{sid}.tsv' if sid else ''
    sta = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hooks', 'selftest_all.py')   # AE S143: фоновий прогін усіх selftest зі старту
    red = subprocess.run([sys.executable, sta, 'report'], capture_output=True, text=True).stdout.splitlines() if os.path.isfile(sta) else []
    crash = [(l[0], 'selftest: ' + l[2:]) for l in red if l[:1] in '✗⚠'] + hook_crashes(sid)   # ⚠ — плаваючий тест   # AE S143: впалий гачок мовчить — без цього рядка падіння виглядає як «нема що сказати»
    if not log or not os.path.isfile(log): return crash + [hooklog_missing(log)]
    rows = [l.split('\t') for l in open(log, encoding='utf-8', errors='replace') if l.strip()]
    by = {}
    for r in rows:
        if len(r) >= 3: by[r[2]] = by.get(r[2], 0) + 1
    # ядро — серед репо, поруч із ними (../lens-governance) або клон env_check; без «поруч» сесія продукту брала старий /tmp-клон → хибне ✗ (10.10)
    roots = list(repos) + [os.path.join(os.path.dirname(r), 'lens-governance') for r in repos] + ['/tmp/lens-governance']
    k = next((os.path.join(r, 'tools/claude-code/hooks/HOOK_JOURNAL.md') for r in roots if os.path.isfile(os.path.join(r, 'tools/claude-code/hooks/HOOK_JOURNAL.md'))), None)
    tail = mine_tail()
    msg = 'гачки цієї сесії спрацювали: ' + ' · '.join(f'{h} {n}' for h, n in sorted(by.items()))
    if not k: return [('⚠', msg + ' — журнал гачків не знайдено (ядра нема ні поруч, ні в /tmp/lens-governance): склонувати ядро й записати вердикти')]
    # AE S144: раніше один рядок сесії давав ✓ усім гачкам — handoff-remind ×2 після першого запису пройшов без вердикту.
    # Тепер кожен гачок, що спрацював, має бути названий у рядку цієї сесії; INFO_HOOKS — лічильники, не рішення.
    key = 'session_' + tail[:16] if tail else None   # 8 знаків не унікальні: сесії одного акаунта мають спільний початок — рядки S60 давали S61 «вердикти є» (EquipLens S61, 05.12)
    # QR CC-28: паралельна сесія ротує журнал — рядок живої сесії їде в journal/<місяць>.md, і вердикти «зникали» (хибне ✗) → читати й місячні файли
    arch = [] if os.environ.get('HC_INJECT') == 'rotated' else sorted(glob.glob(os.path.join(os.path.dirname(k), 'journal', '*.md')))
    mine = [l for f in [k] + arch for l in open(f, encoding='utf-8').read().splitlines() if key and key in l]
    VERD = re.compile(r'справжн|хибн|дубл|пропуск', re.I)   # REV-8 Р8 (Sol 9): згадка назви — не вирок; рядок сесії мусить мати слово вироку
    judged = mine if os.environ.get('HC_INJECT') == 'verdword' else [l for l in mine if VERD.search(l)]
    miss = [h for h in sorted(by) if h not in INFO_HOOKS and not any(h in l for l in judged)]
    crash = crash + shadow_tally(sid, mine)
    if not miss: return crash + [('✓', msg + ' — вердикти в журналі гачків є')]
    if mine: return crash + [('✗', msg + f' — без вердикту: {", ".join(miss)} (рядки сесії `{key}` є, але цих гачків не названо) — дописати в tools/claude-code/hooks/HOOK_JOURNAL.md §1')]
    return crash + [('✗', msg + f' — вердиктів нема: розібрати (справжнє · хибне · дубль · пропуск) у tools/claude-code/hooks/HOOK_JOURNAL.md §1, ідентифікатор `session_{tail[:16] if tail else "?"}`; хибне чи пропуск — виправити гачок + тест')]

# Ріст журналу (Konst 10.10: «хто контролює, наскільки виріс файл?»): §1 — лише живі рядки (≤ 30 дн.), рядок — коротко (деталь — у коміті),
# файл ≤ 24 КБ (читається точково, але §0 + свіжий §1 — за один погляд). Старше → ротація в теку journal/ поруч, лічильники — у §0.
J_AGE, J_KB, J_ROW, J_CAND = 30, 24, 700, 7
# C10 (QUEUE-1): кандидат з рядка від 01.01.2027 розв'язаний, коли в останній комірці є коміт, `ID` або «свідомо: …» / «відхилено: …» — не будь-які слова
J_DONE = re.compile(r'`[0-9a-f]{7,40}`|@[0-9a-f]{7,40}(?!\w)|(?<!\w)(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}(?!\w)|'
                    r'`[A-ZА-ЯІЇЄ][A-ZА-ЯІЇЄ0-9]*-[A-ZА-ЯІЇЄ0-9]+(?:\.\d+)?`|(?i:свідомо(?: лишено)?|відхилено)\s*:\s*\S')

def journal_health(k, today=None):
    import datetime as dt
    today = today or dt.date.today()
    txt = open(k, encoding='utf-8').read()
    body = txt.split('## §1', 1)[1].split('\n## ', 1)[0] if '## §1' in txt else ''
    rows = [l for l in body.splitlines() if re.match(r'^\| \d\d\.\d\d(?:\.\d{4})? \|', l)]   # AE S130: рядки пишуться «| 06.11.2026 |» — без року в шаблоні лічба була 0
    ages = []
    for l in rows:
        d, m = map(int, re.match(r'^\| (\d\d)\.(\d\d)', l).groups())
        x = dt.date(today.year, m, d)
        if (x - today).days > 2: x = dt.date(today.year - 1, m, d)   # AE S145: рядок за київською датою на день попереду контейнера UTC — не «минулий рік» (було 364 дн.)
        elif x > today: x = today
        ages.append((today - x).days)
    kb = len(txt.encode()) / 1024; old = max(ages, default=0); long = sum(len(l) > J_ROW for l in rows)
    s = f'журнал гачків: §1 {len(rows)} рядків · {kb:.0f} КБ · найстаріший {old} дн.'
    # REV-7 Д5 (EquipLens S62, 06.12.2026): відкладене старіє — «кандидат» без виправлення (остання комірка «—») старший за J_CAND дн. → ✗
    #   (кандидат журналу 18 дн. і тінь promise-guard з 14.11 жили без дії; ✗ ревізії ескалує, як ⚠ без власника на старті)
    last = lambda l: l.rstrip().rstrip('|').rsplit('|', 1)[-1].strip()
    stale = [re.match(r'^\| ([\d.]+)', l).group(1) for l, a in zip(rows, ages)
             if a > J_CAND and re.search(r'кандидат', l, re.I) and (last(l) in ('—', '-', '') or strict_row(l, today) and not J_DONE.search(last(l)))]
    if stale and os.environ.get('HC_INJECT') != 'cand':
        return ('✗', s + f' — кандидатів без виправлення старших за {J_CAND} дн.: {len(stale)} (' + ' · '.join(stale[:5])
                + ') → виправити гачок + тест; в останній комірці — коміт, `ID` черги, «свідомо: чому» або «відхилено: чому» (REV-7 Д5)')
    why = [w for c, w in [(old > J_AGE, f'рядки старші за {J_AGE} дн. → ротація: перенести в journal/HOOK_JOURNAL_<рік-міс>.md, лічильники — у §0'),
                          (kb > J_KB, f'файл > {J_KB} КБ → ротація (те саме)'), (long, f'довгих рядків (> {J_ROW} знаків) {long} → деталь у коміт, у рядку — суть')] if c]
    return ('⚠', s + ' — ' + ' · '.join(why)) if why else ('✓', s)

# Лічильники §0 журналу (18.10.2026, AE S91): з УСІХ рядків — живий §1 + journal/*.md, а не руками.
# Вердикт = слово + число: «хибне 2» · «хибне ×3» → 2 · 3; без числа — 1. «еволюція 14» — порядковий номер → 1 (лише «×N» — кількість).
# Не рахуються: «виправлено хибне ×3» (це виправлення), «(не хибне)», число одиниці виміру («хибні 22 файли»), дата («хибне 16.10» → 1), «справжніх нема / 0» → 0.
T_CHECKS = [('ui-guard', 'ui-guard'), ('commit-gate', 'commit-gate'), ('commit_files', 'commit-gate'), ('ui-review-gate', 'ui-review-gate'),
            ('чек-лист очей', 'ui-review-gate'), ('огляд', 'ui-review-gate'), ('review-remind', 'review-remind'), ('memory-guard', 'memory-guard'),
            ('handoff-remind', 'handoff-remind'), ('plan-web', 'plan-web'), ('рецепт як закон', 'plan-web'), ('план без світу', 'plan-web'),
            ('konst-miss', 'konst-miss'), ('ui_lint', 'ui_lint'), ('handoff_check', 'handoff_check'), ('Lens_validate', 'Lens_validate'),
            ('гейт `--', 'Lens_validate'), ('doc_health', 'doc_health'), ('env_check', 'env_check'), ('frame_check', 'frame_check'),
            # REV-7 Ш (аудит S61: 7 гачків падали в «інше»)
            ('route-remind', 'route-remind'), ('promise-guard', 'promise-guard'), ('konst-yes', 'konst-miss'), ('konst-word', 'konst-miss'),
            ('rules-guard', 'rules-guard'), ('rejected-guard', 'rejected-guard'), ('brief-guard', 'brief-guard'), ('env-remind', 'env-remind'),
            ('run-guard', 'run-guard'), ('ctx-watch', 'ctx-watch'), ('`held`', 'held'), ('held ', 'held')]
T_COLS = [('справжніх', r'справжн\w*|влучне', False), ('хибних', r'хибн\w*', False), ('пропусків агента', r'пропуск\w*\s+(?:агента|очей\s*\(мій)', False),
          ('пропусків Konst', r'пропуск\w*(?:\s+очей)?\s+konst', False), ('еволюцій', r'еволюці\w*', True)]
def journal_tally(paths):
    import collections
    out = collections.defaultdict(collections.Counter)
    for p in paths:
        for l in open(p, encoding='utf-8'):
            if not re.match(r'^\| \d\d\.\d\d \|', l): continue
            c = l.split('|'); vl = c[4].lower() if len(c) > 4 else ''
            hits = [(c[3].find(s), k) for s, k in T_CHECKS if s in c[3]]; key = min(hits)[1] if hits else 'інше'   # перша названа в комірці
            for col, rx, ordinal in T_COLS:
                for m in re.finditer(rx, vl):
                    if re.search(r'(виправлено|не)\s*$', vl[max(0, m.start() - 12):m.start()]): continue
                    t = vl[m.end():m.end() + 12]
                    if re.match(r'[\s*:]*(нема|немає|0\b)', t): continue   # «справжніх нема» · «справжніх 0»
                    x = re.match(r'[\s*:]*×\s*(\d+)', t) or (None if ordinal else re.match(r'[\s*]*(\d+)(?![\d–-]|\.\d|\s*(?:файл|рядк|самері|кб|дн))', t))   # «16.10» — дата
                    out[key][col] += int(x.group(1)) if x else 1
    return out

_IDS = {}
def warn_own(repo, t, rows=None, ids=None, today=None):
    """REV-7 Д5б (вирок Konst 06.12 — «один реєстр, без ✗»): ⚠ ревізії — через той самий реєстр, що ⚠ старту (`tools/claude-code/WARN_OWNERS.md`,
    warn_owner.judge): власник → «→ `ID` (до …)»; ⓘ-рядок з «до» ≤ 30 дн. → ⓘ (свідома тиша шуму, не назавжди — REV-7 Ш); без власника — лишається ⚠
    з позначкою, не ✗ (переїзд не зупиняє). → (знак, текст)."""
    if os.environ.get('HC_INJECT') == 'own': return '⚠', t
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import warn_owner as wo, datetime as dt
        k = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
        if rows is None: rows = wo.registry(k, os.path.basename(repo))
        if ids is None: ids = _IDS.setdefault(repo, wo.open_ids(k, repo))
        st, note = wo.judge(t, rows, ids, today or dt.date.today())
    except Exception: return '⚠', t
    if st == 'ok': return '⚠', f'{t} → {note}'
    if st == 'info': return 'ⓘ', f'{t} — прийнято: {note}'
    return '⚠', t + (' · без власника (`tools/claude-code/WARN_OWNERS.md`)' if note.startswith('без власника') else f' · {note}')

# 💡 Konst QR CC-28, 22.12.2026 («оціни з підсиленням… не втрачати якість»): ✗ репо, якого ця сесія не торкалась, — не її борг, а тримали її стиснення
#   (21.12: 9 відкладень; після правки лишились самі чужі ✗). Чуже = у репо нема комітів сесії й нема незакоміченого → ✗ стає «ⓘ чуже ✗», лічильник —
#   окремим предметом печатки (борг видно, він не зникає). Жодне репо не «своє» (сесія без комітів, локально) → усе як було. Світ: «clean as you code» —
#   ворота судять зміну, старе — окремим числом (docs.sonarsource.com, 22.12.2026). Зуб: HC_INJECT=foreign.
def foreign(repos):
    tail = session_tail()
    if not tail or os.environ.get('HC_INJECT') == 'foreign': return set()
    own = {r for r in repos if git(r, 'log', '-1', '--format=%h', f'--grep=session_{tail}') or git(r, 'status', '--porcelain')}
    return {os.path.basename(os.path.abspath(r)) for r in repos if r not in own} if own else set()


def foreign_env(ev, fr, own=()):
    """Рядки env_check: сам чужий репо або рядок ядра про чужий репо («⚠ <репо> не адаптоване»); підсумок «власники ⚠» — чужий, коли інших без власника нема."""
    if not fr: return ev
    def alien(t):   # «⚠ <репо> не адаптоване»: репо поза переліком сесії (без env_check — svitlo-uz) — теж чуже
        m = re.search(r'⚠ (\S+) не адаптоване', t)
        return t.split(':', 1)[0] in fr or bool(m and m.group(1) not in own)
    out = [('ⓘ', 'чуже ✗ ' + t) if g == '✗' and alien(t) else (g, t) for g, t in ev]
    rest = any(g == '✗' and 'без власника' in t for g, t in out)
    return [('ⓘ', 'чуже ✗ ' + t) if g == '✗' and 'власники ⚠' in t and not rest else (g, t) for g, t in out]


# RECIPE-1 крок 6: «спитано» впізнається за словами гачків (konst-miss · ui-guard · plan-web), «пропозиція» — за рядком «Рецепт: … схожі: …» (формат RCP)
RC_ASK = re.compile(r'рецепт \(RECIPE-1|бракує: кукбук|Ворота «рецепт як закон»')
RC_OFFER = re.compile(r'(?m)^[ \t>*•-]*(?:💡[^\n]{0,60}?)?\**Рецепт\**:[^\n]*схожі:[^\n]*')

def recipe_use(tr=None, vols=None):
    """(23) За сесію: скільки разів гачки спитали про рецепт · які рецепти агент бачив · скільки пропозицій. Лише ⓘ.
    Джерело — журнал розмови з субагентами: у tsv гачків лишається 200 знаків тексту, питання туди не вміщається. Відкритий рецепт —
    3 рядки його тіла поспіль у виводі інструмента (як у ui-guard: назва тома, заголовки й греп слова — не читання). Даних нема → «не перевірено», не 0."""
    if os.environ.get('HC_INJECT') == 'recipes': return None   # зуб selftest
    tr = tr or session_transcript()
    if not tr or not os.path.isfile(tr): return ('ⓘ', '(23) рецепти: не перевірено — журналу сесії нема')
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hooks')); from commit_files import cb_recipes
    bodies = {}
    for f in vols if vols is not None else glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kernel', 'cookbook', '*cookbook_[1-6]_*.md')):
        for k, t in cb_recipes(open(f, encoding='utf-8').read()).items():
            bodies[k] = [l.strip()[:40] for l in t.split('\n')[1:] if len(l.strip()) >= 40 and not l.startswith('#')]
    seen, asks, offers, opened, mine = set(), 0, set(), set(), set()
    text = lambda c: c if isinstance(c, str) else '\n'.join(x.get('text', '') for x in c if isinstance(x, dict)) if isinstance(c, list) else ''
    for f in [tr] + sorted(glob.glob(os.path.join(tr[:-6], 'subagents', '*.jsonl'))):
        for ln in open(f, encoding='utf-8', errors='replace'):
            try: r = json.loads(ln)
            except ValueError: continue
            if not isinstance(r, dict) or r.get('uuid') and r['uuid'] in seen: continue   # форк субагента повторює рядки головної розмови
            seen.add(r.get('uuid'))
            a = r.get('attachment') or {}; c = (r.get('message') or {}).get('content')
            if a.get('type') in ('hook_additional_context', 'hook_blocking_error'): asks += len(RC_ASK.findall(str(a.get('content') or a.get('blockingError') or '')))
            for x in c if isinstance(c, list) else []:
                if not isinstance(x, dict): continue
                if x.get('type') == 'text' and r.get('type') == 'assistant': offers.update(m.strip() for m in RC_OFFER.findall(x.get('text', '')))
                if x.get('type') == 'tool_use' and 'cookbook' in json.dumps(x.get('input'), ensure_ascii=False): mine.add(x.get('id'))
                if x.get('type') != 'tool_result': continue
                out = text(x.get('content'))
                if x.get('is_error') and 'hook error' in out[:200]: asks += len(RC_ASK.findall(out))   # deny гачка приходить помилкою інструмента
                elif x.get('tool_use_id') in mine:
                    for k, b in bodies.items():
                        n = min(3, len(b))
                        if n and any(all(l in out for l in b[i:i + n]) for i in range(len(b) - n + 1)): opened.add(k)
    got = f'{len(opened)}' + (f' ({", ".join(sorted(opened)[:8])}{" …" if len(opened) > 8 else ""})' if opened else '') if bodies else 'не перевірено (томів кукбуку нема)'
    return ('ⓘ', f'(23) рецепти за сесію: спитано {asks} · відкрито {got} · пропозицій {len(offers)}')


def report(repos):
    bad = False; fr = foreign(repos)
    for r in repos:
        name, L = check_repo(r)
        print(f'— {name}')
        if os.path.basename(os.path.abspath(r)) in fr: L = [('ⓘ', 'чуже ✗ ' + t) if g == '✗' else ('ⓘ', 'чуже: ' + t) if g == 'ⓘ' else (g, t) for g, t in L]
        for s, t in L:
            if s == '⚠': s, t = warn_own(os.path.abspath(r), t)   # REV-7 Д5б
            print(f'  {s} {t}'); bad |= s == '✗'
    a = attachments([os.path.abspath(r) for r in repos]); c = compactions([os.path.abspath(r) for r in repos]); i_ = ideas_trace([os.path.abspath(r) for r in repos])
    try:   # Б2 (Konst 07.12): слова Konst без сліду — Haiku фоном, з кешем (`konst_words.auto`); збій приладу ревізію не валить
        import konst_words; kw = konst_words.auto(repos[0] if repos else '.')
    except Exception as e: kw = ('ⓘ', f'слова Konst (Haiku): не перевірено ({type(e).__name__})')
    try: rc = recipe_use()
    except Exception as e: rc = ('ⓘ', f'(23) рецепти: не перевірено ({type(e).__name__})')
    if a or c or i_ or kw or rc: print('— сесія')
    for x in (a, c, i_, kw, rc):
        if x: print(f'  {x[0]} {x[1]}'); bad |= x[0] == '✗'
    print('— гачки')
    for s, t in hooks_journal([os.path.abspath(r) for r in repos]) + tool_faults([os.path.abspath(r) for r in repos]):
        print(f'  {s} {t}'); bad |= s == '✗'
    roots = [os.path.abspath(r) for r in repos]; roots += [os.path.join(os.path.dirname(r), 'lens-governance') for r in roots] + ['/tmp/lens-governance']
    k = next((os.path.join(r, JPATH) for r in roots if os.path.isfile(os.path.join(r, JPATH))), None)
    if k: s, t = journal_health(k); print(f'  {s} {t}'); bad |= s == '✗'   # ріст — ⚠, не ✗: переїзд не блокує, але нагадує ротацію; ✗ — лише прострочений кандидат (REV-7 Д5)
    dh = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'doc_health.py')   # документи кожного репо — ⚠ на переїзді, щоб не висіли без господаря (DOC-1)
    for r in repos:
        if os.path.isfile(dh): out = subprocess.run([sys.executable, dh, r], capture_output=True, text=True).stdout.strip().splitlines(); out and print(f'  {os.path.basename(os.path.abspath(r))}: {out[-1]}')
    return 1 if bad else 0
JPATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hooks', 'HOOK_JOURNAL.md')   # AE S143: відносний шлях падав поза коренем ядра

# REV-1 (AE S143, В-361, Konst: «твоя ревізія повинна працювати так, як моя»): ОДНА точка ревізії для всіх тригерів —
#   слово Konst (hooks/handoff-remind.sh) · поріг контексту (hooks/ctx_watch.py, і вночі — після коміту) · сам агент перед «можна /compact».
#   `revision` — репо сесії → повний прохід + чек-лист «що з сесії ще не має дому» + мітка REV_MARK (її вимагає hooks/precompact_guard.sh для ручного /compact;
#   знімає ctx_watch після стиснення). `gate` — лише ✗ рядки, exit 1 на ✗ (для сторожа стиснення), мітки не пише.
CHECKLIST = ("Ревізія — без переїзду: ✗ — виправ, закоміть і запуш; ⚠ — звір. Потім пройди сесію (git log з її початку) і для КОЖНОГО: рішення Konst чи агента → `DECISIONS` (В-N) або бриф; "
             "новий прилад → карта репо (REPO_LAYOUT) + «Прилади продуктів» ядра; нове правило → CLAUDE.md / профіль / рецепт; зміна стану → брифи §0 і черга; урок → свій дім + рядок у самері; "
             "💡 без відповіді → самері §0 «💡 чекає вироку Konst». Звіт Konst — таблиця «що · дім · коміт» (заготовка — handoff_check.py revision --table, з git log) і «чого ще нема». "
             "Свої «руки» ДО відповіді іспиту (EXAM-3): аркуш вище (`handoff_exam.py sheet`) → `hand <файл>`; без них іспит не показує відповідь і не приймає вирок. "
             "Іспит нового агента (REV-5 Л2) — `python3 <ядро>/tools/claude-code/handoff_exam.py run` на фінальному HEAD (без --model — удвох: Haiku і друга модель складають окремо, зводиш ти; друга недоступна — лише Haiku) (модель · effort · навіщо — у чат до запуску): звір кожну відповідь таблицею «питання · відповідь · правда з репо · ✓/✗», виправ, закоміть, повтори; вирок кожному пункту — `handoff_exam.py verdict <файл>` («N ✓|✗|? `шлях:рядок` «цитата рядка» чому»; ✗ лише з доказом і цитатою — REV-8); печатка «ревізія ✓» — лише з іспитом на HEAD і «незрозуміло 0» або «справжніх 0 з K». "
             "З пам'яті сесії ревізія не робиться — лише з цього виводу. Правив самері чи стартове після цього прогону — revision ще раз: печатка нижче старіє з HEAD; "
             "у звіті — її рядок як є, не «ревізія ✓» своїми словами (гачок promise-guard зупинить).")

def sid():
    return re.sub(r'\W', '', os.environ.get('CLAUDE_CODE_SESSION_ID') or os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or 'x')

def rev_mark(): return os.environ.get('LENS_REV_MARK') or f'/tmp/lens-revision-{sid()}'

def session_repos(root='/home/user'):
    """Репо сесії — як hooks/handoff-remind.sh: є sessions/ чи docs/summary, без .git/lens-readonly."""
    out = []
    for d in sorted(glob.glob(os.path.join(root, '*', '.git'))):
        r = os.path.dirname(d)
        if os.path.exists(os.path.join(d, 'lens-readonly')): continue
        if any(os.path.isdir(os.path.join(r, x)) for x in ('sessions', 'docs/summary')): out.append(r)
    return out

def heads(rs): return ' '.join(git(r, 'rev-parse', 'HEAD') for r in rs)

# REV-4 (AE S148, Konst: «чому ревізія наче зроблена, а потім знайшлись мертві шляхи й помилки?»): одна перевірка для revision і гачка Stop REV-2
#   (hooks/handoff-remind.sh імпортує ці функції — копії нема) · печатка на HEAD замість слова агента · таблиця з git log, не з пам'яті.
#   Практика: Stop-гачок звіряє заяву з файлом стану, який пише сама перевірка (codingwithroby «The Stop Hook That Won't Let Claude Lie to You»;
#   ctxgrd «Verifying agent work», 15.11.2026); суд моделлю — не беремо (дорого, не вимірне).
SUMF = re.compile(r'(^docs/summary/|^sessions/.*summary)', re.I)

def latest_summary(r):
    """Живе самері репо (абсолютний шлях) — за КОМІТОМ, як live_summary, не за часом зміни файла: у свіжому клоні й worktree час зміни
    однаковий у всіх файлів → вибір навмання (REV-5, AE S155: іспит на worktree отримав стартове S150 від 15.11 замість 18.11_s2;
    той самий вибір живив «коміти сесії без запису в самері»). Урок уже був у postcompact_check (AE S153) — тут лишився старий шлях."""
    if os.environ.get('HC_INJECT') == 'mtime':   # зуб: стара поведінка
        xs = glob.glob(os.path.join(r, 'docs', 'summary', '*SUMMARY*.md')) + glob.glob(os.path.join(r, 'sessions', '**', '*summary*.md'), recursive=True)
        return max(xs, key=os.path.getmtime) if xs else None
    rel = live_summary(r)
    return os.path.join(r, rel) if rel else None

def session_log(r):
    """Коміти цієї сесії (трейлер Claude-Session ≡ CLAUDE_CODE_REMOTE_SESSION_ID), новіші першими: [(h7, тема, правив самері)]."""
    tail = session_tail()
    if not tail: return []
    out = []
    for ln in git(r, 'log', '--first-parent', '--format=%h\x1f%s', '--abbrev=7', f'--grep=session_{tail}').splitlines():   # --first-parent: гілку в main представляє коміт злиття (PR), його й записує самері (S155: 4 коміти AE-FAB з PR #1 — хибне «без запису»)
        h, subj = ln.split('\x1f', 1)
        out.append((h, subj, any(SUMF.search(f) for f in git(r, 'show', '--name-only', '--format=', h).split())))
    return out

def uncovered_commits(rs, text=''):
    """Коміти сесії, яких нема ні в text (відповідь агента), ні в найновішому самері жодного репо сесії. Коміт, що правив самері, — записаний
    ним самим (свій хеш у самері вписати не може). → ['репо h7', …]"""
    if os.environ.get('HC_INJECT') == 'rev4': return []
    tail = (os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID', '').split('_', 1) + [''])[1]
    fs = {f for f in filter(None, (latest_summary(r) for r in rs))}
    for r in rs:   # REV-5: і всі самері, які правила ця сесія (S155: ранкові коміти — у першому самері дня, живе — `_s2`; вибір за комітом зробив їх «без запису»)
        if tail: fs |= {os.path.join(r, f) for f in git(r, 'log', f'--grep=session_{tail}', '--name-only', '--format=').split('\n') if f and SUMF.search(f) and os.path.isfile(os.path.join(r, f))}
    mem = text + ''.join(open(f, encoding='utf-8').read() for f in sorted(fs))
    return [f'{os.path.basename(r)} {h}' for r in rs for h, _, s in session_log(r) if not s and h not in mem]

def exam_state(rs):
    """REV-5 Л2 → Л3: стан іспиту нового агента (handoff_exam.py) на поточному HEAD: (на_HEAD, K, рядок)."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import handoff_exam
        return handoff_exam.state(rs)
    except Exception as e: return False, None, f'іспит: стан не прочитано ({type(e).__name__})'

def seal(rs, n_bad, n_checks=None, n_unver=0, warns=()):
    """Печатка ревізії: агент цитує її, а не пише «ревізія ✓» сам; стара з першим новим комітом будь-якого репо сесії.
    REV-5 Л3 (Konst AE S155: «був 100 % впевнений… а тут купа дірок»): печатка каже, ЩО перевірено, — «ревізія ✓» лише коли машина ✗ 0
    І іспит нового агента на цьому HEAD без незрозумілого; інакше «ревізія ⚠ · … · іспит не робився / незрозуміло K» — звучить як є, не як «повно».
    «не перевірено M» — окрема категорія, не «пройдено» (практика Linaro LAVA: пропущене — свій статус, бракує очікуваного — провал; 18.11.2026)."""
    on, k, ex = exam_state(rs)
    word = '✗' if n_bad else ('✓' if on and k == 0 and (not n_unver or os.environ.get('HC_INJECT') == 'unver') else '⚠')   # REV-8 Р2: «не перевірено N» — не ✓ (зуб HC_INJECT=unver — стара поведінка)
    return (f"ревізія {word} · HEAD " + ' '.join(f'{os.path.basename(r)}@{git(r, "rev-parse", "--short=7", "HEAD")}' for r in rs) + f' · ✗ {n_bad}'
            + (f' · машина: {n_checks} перевірок' if n_checks is not None else '') + (f' · не перевірено {n_unver}' if n_unver else '') + f' · {ex}'
            + (f" · ⚠ {len(warns)}: " + ' · '.join(warns[:6]) + (' …' if len(warns) > 6 else '') if warns and os.environ.get('HC_INJECT') != 'sealw' else ''))   # 💡 Konst EquipLens S61 05.12 «ревізія з розшифровкою» (з підсиленням): «ревізія ⚠» без предметів сховала журнал гачків 27 КБ — печатка сама каже, що за ⚠

def warn_subj(l):
    """Предмет рядка ⚠ для печатки: до « — » / «: » / « (», ≤ 48 знаків."""
    t = l.lstrip('⚠ ').strip(); t = re.split(r' — |: | \(', t, maxsplit=1)[0].strip()
    return t[:48] + ('…' if len(t) > 48 else '')

def stored_seal(rs):
    """Печатка з мітки ревізії, якщо мітка — на поточному HEAD усіх репо сесії; інакше None.
    EXAM-2 крок 7 (Sol №7): мітка несе третім рядком машинну частину ревізії (✗ · перевірки · не перевірено · предмети ⚠) — кеш за знімком HEAD;
    печатку перераховує з неї й ЖИВОГО стану іспиту (вирок на тому самому HEAD знімає ⚠ без нового прогону ревізії, `env_check` і моделі)
    і переписує другий рядок мітки. Раніше гачок порога писав ⚠ до вироку, а `once` (той самий HEAD) не давав ревізії вдруге — done() бачив
    стару ⚠ до ручного `revision`. Мітка без третього рядка (стара чи чужа) — як була. Зуб: HC_INJECT=sealcache — сирий другий рядок."""
    try: ls = open(rev_mark(), encoding='utf-8').read().splitlines()
    except OSError: return None
    if not (len(ls) > 1 and ls[0].split(' ', 1)[-1] == heads(rs)): return None
    if len(ls) < 3 or os.environ.get('HC_INJECT') == 'sealcache': return ls[1]
    try: m = json.loads(ls[2]); s = seal(rs, int(m['bad']), m.get('checks'), int(m.get('unver', 0)), m.get('warns') or ())
    except Exception: return ls[1]
    if s != ls[1]:
        try: open(rev_mark(), 'w', encoding='utf-8').write('\n'.join([ls[0], s] + ls[2:]))
        except OSError: pass
    return s

def seal_ok(rs):
    """Мітка ревізії несе «ревізія ✓» саме на поточному HEAD усіх репо сесії (її пише лише revision), і іспит досі на цьому HEAD без незрозумілого."""
    if os.environ.get('HC_INJECT') == 'rev4': return True
    s = stored_seal(rs)
    if not s or not s.startswith('ревізія ✓'): return False
    on, k, _ = exam_state(rs)
    return bool(on and k == 0)

def pushed(r, timeout=8):
    """REV-8 Р1 (Sol 4: remote-tracking бреше після чужого push): HEAD репо — верхівка якоїсь гілки origin, за `git ls-remote`, не за origin/*.
    Без origin — True (пушити нікуди); мережа не відповіла — None: не блокує (вето мусить мати умову звільнення й бути швидким —
    agentpatterns.ai «PreCompact hook compaction veto», 15.12.2026)."""
    if not git(r, 'remote'): return True
    try: o = subprocess.run(['git', '-C', r, 'ls-remote', '--heads', 'origin'], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired: return None
    if o.returncode: return None
    return git(r, 'rev-parse', 'HEAD') in {l.split('\t', 1)[0] for l in o.stdout.splitlines()}

def done(rs):
    """REV-8 латка 1 (Р1 · Р2 · Р7; «так» Konst EquipLens S82 15.12.2026): ОДНА перевірка «ревізію завершено» для всіх шляхів —
    PreCompact (hooks/precompact_guard.sh), «переїжджаємо» (REV-2, hooks/handoff-remind.sh), заява «ревізія ✓» (hooks/promise-guard.sh):
    печатка «ревізія ✓» на поточному HEAD (її пише лише revision) + іспит на цьому HEAD без незрозумілого + HEAD на origin (ls-remote).
    Раніше сторож стиснення дивився лише, чи мітка Є, — а мітку пише сам гачок порога ДО дій агента (аудит Sonnet B2 ⟂ Sol 1, 2).
    → (True, '') або (False, чого бракує)."""
    if os.environ.get('HC_INJECT') == 'done': return os.path.exists(rev_mark()), 'мітки нема'   # зуб: стара поведінка — досить мітки
    if not rs: return True, ''
    if not seal_ok(rs):
        s = stored_seal(rs)
        if s and s.startswith('ревізія ⚠') and (c := re.search(r'стеля іспиту: [^·]+', s)): return False, c.group(0).strip()   # EXAM-3 (ґ): далі — слово Konst, не ще одне коло
        return False, ('печатки ревізії на HEAD нема' if not s else 'печатка на HEAD не ✓: ' + s[:120])
    for r in rs:
        if pushed(r) is False: return False, f'{os.path.basename(r)}: HEAD не на origin (ls-remote)'
    return True, ''

def rev_table(rs):
    """`revision --table`: таблиця ревізії з git log сесії (що · коміт); «дім» дописує агент."""
    try:   # 💡 аудиту 24.11 (вирок агента 25.11, Konst делегував): коміт — посиланням GitHub (ghlink), без origin чи не запушено — текстом
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ghlink import link
    except Exception: link = None
    ln = lambda r, h: ((link(r, h)[0] if link else None) or f'`{h}`')
    rows = [f"| {subj[:90].replace('|', '/')} | ? | {os.path.basename(r)} {ln(r, h)} |" for r in rs for h, subj, _ in reversed(session_log(r))]
    return '| що | дім | коміт |\n|---|---|---|\n' + ('\n'.join(rows) if rows else '| (комітів сесії нема) | — | — |')

def env_stamp(repo):
    """Код env_check з печатки `.git/lens-gate-stamp.json`, придатної для цього робочого дерева й ядра — одна функція `gate_stamp.stamp_code`
    (ENVBG-1: та сама придатність, що quick і prepush; env_check продукту бере прилади ядра: хеш дерева не покриває середовище — Nx «CI caching», 05.12.2026); інакше None."""
    if os.environ.get('HC_INJECT') == 'envstamp': return None
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gate_stamp
        return gate_stamp.stamp_code(repo)
    except Exception: return None

ENV_BAD = re.compile(r'^\s*✗|✗ ?[1-9]')   # ✗-частина фільтра env_all гачка старту (hooks/lens-hooks.sh): рядок з ✗ або «✗ N», N > 0; «✗ 0» — не тривога

def env_lines(repos, budget=None):
    """(16) REV-5 Л5 (Konst AE S156, 19.11.2026: 💡 «приймаю з підсиленням… ширше»): ✗ СВІЖОГО env_check кожного репо — ✗ ревізії.
    Корінь: AE S155 поклала концепти в docs/shots/ зі станом поза SHOTS §5 — ✗ env_check, але (1)–(15) його не бачать; діру знайшов
    лише старт наступної сесії, тобто після переїзду. Ширше за shots: будь-який ✗ репо (прод ≠ репо, гейт даних, примірка…) — те, що
    новий агент отримає першим рядком. Лише в revision (gate для PreCompact лишається швидким). Паралельно з бюджетом: ревізію кличе й
    гачок UserPromptSubmit (стеля 30 с — hooks/lens-hooks.sh env_all), заміри 19.11.2026: AE 12 с · ядро 6 с · сама ревізія 7,7 с.
    Не встиг — ⓘ «не перевірено» (лічиться в печатці), не тиша."""
    if os.environ.get('HC_ENV') == '0': return []
    budget = budget or float(os.environ.get('HC_ENV_TIMEOUT', '20'))
    out, wait = [], []
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gate_stamp
    def bad_of(name, code, log):   # ✗ із логу завершеного прогону; код ≠ 0, а рядків ✗ нема — сам код
        if os.environ.get('HC_INJECT') == 'envx': return []   # зуб selftest: стара поведінка — ✗ env_check не бачимо
        try: o = open(log, errors='replace').read()
        except Exception: o = ''
        bad = [l.strip() for l in o.splitlines() if ENV_BAD.search(l)]
        res = [('✗', f'{name}: env_check — {l[:300]}') for l in bad[:8]]
        if len(bad) > 8: res.append(('✗', f'{name}: env_check — ще {len(bad) - 8} ✗ (bash tools/env_check.sh)'))
        return res or ([('✗', f'{name}: env_check — exit {code} (лог {log})')] if code else [])
    for r in repos:
        if not os.path.isfile(os.path.join(r, 'tools', 'env_check.sh')) or os.path.exists(os.path.join(r, '.git', 'lens-readonly')): continue
        name = os.path.basename(os.path.abspath(r))
        st = env_stamp(r)   # EquipLens S61 05.12 (аудит ревізії, дірка 1): env_check EquipLens іде ~95 с, бюджет 20 с (8 с на слово «ревізія») — (16) не судив його ніколи
        if st is not None:
            if st: out.append(('✗', f'{name}: env_check — exit {st} (печатка цього дерева, gate_stamp; деталі — bash tools/env_check.sh)'))
            continue
        # ENVBG-1 крок 2 (Konst S84 16.12: «ревізія не вбиватиме env-check, залишатиме доробляти у фоні»): черга gate_stamp.job — те саме дерево
        #   вже біжить → чекаємо його, не ставимо другий; не встиг за бюджет → ⓘ «іде фоном», процес живе далі, наступна ревізія бере код
        state, code, info = gate_stamp.job(r, 0)
        if state == 'done': out += bad_of(name, code, info)
        elif state == 'busy': out.append(('ⓘ', f'{name}: env_check не перевірено — {info}'))
        else: wait.append((name, r))
    t0 = time.time()
    for name, r in wait:
        state, code, info = gate_stamp.job(r, max(0.0, budget - (time.time() - t0)))
        if state in ('done', 'stamp'): out += bad_of(name, code, info) if state == 'done' else ([('✗', f'{name}: env_check — exit {code} (печатка цього дерева)')] if code else [])
        else: out.append(('ⓘ', f'{name}: env_check не перевірено за {budget:g} с — {info}'))
    return out

# (18) BR-1 (Konst 26.11.2026, EquipLens S45: «так на видалення зайвих гілок, які вже злиті з мейном… щоб це автоматично ти пропонував або робив»).
#   Влита = верхівка гілки на origin — предок origin/main; не чіпаємо main, гілку сесії й верхівку ≡ origin/main (свіжа гілка живої сесії — аудит 26.11).
#   Видаляє агент без питання (постійне «так») за процедурою «Видалити гілку на GitHub» `CLAUDE_CODE.md` (git-проксі видалення не пускає, конектор Lens GitHub).
#   Світ (26.11.2026): `git branch -r --merged main` — та сама перевірка предка (Baeldung «git-remove-merged-branches»); «Automatically delete head branches»
#   GitHub — лише для злиття через PR, а ми вливаємо fast-forward — не беремо; squash-злиття предком не буде — у нас його нема.
#   Гілка, названа в `.github/workflows/` main, — робоча гілка бота (QR `qr-data`: щоразу заново від main, на ній прев'ю й PR), не «влита» (QR CC-34, 24.12.2026).
#   Верхівка молодша за BR_DAYS — жива паралельна сесія: main обігнала її чужим комітом, і «свіжа ≡ main» її вже не стерегла (`claude/festive-galileo-cfrla3`, 24.12).
#   Світ (24.12.2026): git-branch-clean (metacpan.org) не чіпає влиту гілку, молодшу за N днів; cbrgm/cleanup-stale-branches-action — перелік винятків за іменем.
#   ⚠, не ✗ — переїзд не блокує; мережа не відповіла — ⓘ «не перевірено», не тиша (як (16)). HC_BRANCH=0 — вимкнути; HC_INJECT=branch — зуб selftest.
BR_DAYS = 2
def branch_alive(repo, name, sha, base, wf=None):
    """Влита верхівка, а гілка жива: названа в workflows (бот) або молодша за BR_DAYS (паралельна сесія). Один захист на ревізію (18) і старт (start_facts sweep_branches)."""
    wf = git(repo, 'grep', '-h', '-e', '', base, '--', '.github/workflows') if wf is None else wf
    if re.search(r'(?<![\w./-])' + re.escape(name) + r'(?![\w/-])', wf): return 'бот'
    return 'свіжа' if time.time() - int(git(repo, 'log', '-1', '--format=%ct', sha) or 0) <= BR_DAYS * 86400 else ''

def merged_branches(repo, timeout=5):
    """→ [(гілка, sha)] на origin, повністю влиті в origin/main (крім main, поточної й верхівки ≡ main); None — не перевірено."""
    if os.environ.get('HC_BRANCH') == '0' or os.environ.get('HC_INJECT') == 'branch': return []
    if 'origin' not in git(repo, 'remote').split(): return []   # нема origin — нема чого перевіряти (не «не відповів»: REV-8 Р2 — ⓘ знімає ✓)
    try: r = subprocess.run(['git', '-C', repo, 'ls-remote', '--heads', 'origin'], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired: return None
    if r.returncode: return None
    cur = git(repo, 'rev-parse', '--abbrev-ref', 'HEAD'); base = git(repo, 'rev-parse', '--verify', '-q', 'origin/main') or git(repo, 'rev-parse', '--verify', '-q', 'main')
    if not base: return []
    out = []; wf = git(repo, 'grep', '-h', '-e', '', base, '--', '.github/workflows')
    for ln in r.stdout.splitlines():
        sha, _, ref = ln.partition('\t'); name = ref.replace('refs/heads/', '', 1)
        if not sha or name in ('main', 'master', cur) or sha == base: continue
        if subprocess.run(['git', '-C', repo, 'cat-file', '-e', sha + '^{commit}'], capture_output=True).returncode:
            try: subprocess.run(['git', '-C', repo, 'fetch', '-q', 'origin', name], capture_output=True, timeout=timeout)
            except subprocess.TimeoutExpired: continue
        if subprocess.run(['git', '-C', repo, 'merge-base', '--is-ancestor', sha, base], capture_output=True).returncode == 0 \
           and not branch_alive(repo, name, sha, base, wf): out.append((name, sha))
    return out

def branch_lines(repos):
    L = []
    for r in repos:
        m = merged_branches(r)
        if m is None: L.append(('ⓘ', f'{os.path.basename(os.path.abspath(r))}: влиті гілки не перевірено — origin не відповів'))
        elif m: L.append(('⚠', f'{os.path.basename(os.path.abspath(r))}: влиті в main гілки на origin — {len(m)}: ' + ' · '.join(f'{n} ({s[:7]})' for n, s in m)
                        + ' → видали сам (Konst 26.11 — постійне «так») за «Видалити гілку на GitHub» CLAUDE_CODE.md: конектор Lens GitHub gh_branch delete; конектора нема — у «Від тебе»'))
    return L

# QUEUE-1 п.3 (01.01.2027): черга ядра — борг і сесії продукту. env_check ядра біжить лише коли ядро в сесії й не readonly, а його ✗ у чужій сесії
#   ставав «ⓘ чуже ✗» (аудит Sol A4). Тому ревізія судить чергу напряму (`deadlines.core_queue`): ✗ своїм розділом, не «чуже»; readonly → ⚠.
def core_dir(rs):
    e = os.environ.get('HC_CORE')
    if e is not None: return None if e in ('', '0') else e
    here = os.path.dirname(os.path.abspath(__file__))
    near = [r for r in rs if os.path.basename(os.path.abspath(r)).lower() == 'lens-governance'] + [os.path.join(os.path.dirname(os.path.abspath(r)), 'lens-governance') for r in rs]
    return next((c for c in near + [os.path.abspath(os.path.join(here, '..', '..'))] if os.path.isfile(os.path.join(c, 'kernel', 'Lens_governance_CHERGA.md'))), None)

def core_queue_lines(rs, ev):
    """→ (ev без рядків env_check ядра, що повторюють чергу, рядки черги ядра [(знак, текст)])."""
    c = core_dir(rs)
    if not c or os.environ.get('HC_INJECT') == 'corequeue': return ev, []
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import deadlines
        q = [(l[0], l[2:]) for l in deadlines.core_queue(c)]
    except Exception as e: return ev, [('ⓘ', f'чергу ядра не перевірено ({type(e).__name__})')]
    name = os.path.basename(os.path.abspath(c)); keys = [m[0] for _, t in q for m in [re.match(r'черга стоїть: `[^`]+`', t)] if m]
    return [(g, t) for g, t in ev if not (f'{name}: env_check — ' in t and any(k in t for k in keys))], q

def revision(root='/home/user', once=None):
    """→ (текст, є ✗). once — файл-позначка: той самий HEAD усіх репо, що й минулого разу → ('', False) (повтор не шумить)."""
    import contextlib, io
    rs = session_repos(root)
    if not rs: return '', False
    h = heads(rs)
    if once and os.path.exists(once) and open(once).read() == h: return '', False
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): bad = report(rs)
    txt = buf.getvalue().strip()
    ev = foreign_env(env_lines(rs), foreign(rs), {os.path.basename(r_) for r_ in rs} - foreign(rs))   # (16) REV-5 Л5: ✗ свіжого env_check — ✗ ревізії
    ev, cq = core_queue_lines(rs, ev)
    if ev: txt += '\n— env_check (свіжий прогін)\n' + '\n'.join(f'  {g} {t}' for g, t in ev); bad = bad or any(g == '✗' for g, _ in ev)
    if cq: txt += '\n— черга ядра\n' + '\n'.join(f'  {g} {t}' for g, t in cq); bad = bad or any(g == '✗' for g, _ in cq)
    br = branch_lines(rs)   # (18) BR-1: влиті гілки — агент видаляє сам
    try:   # S83 (Konst ≈ 23:00: «агент нагадав змінити токен до дати»): вхід Codex оновився в цій сесії — змінна CODEX_AUTH_JSON_B64 стара → ⚠ export
        import start_facts as _sf; tk = _sf.codex_token_line()
        if tk and tk.startswith('⚠'): txt += '\n— вхід Codex\n  ' + tk
    except Exception: pass
    if br: txt += '\n— гілки\n' + '\n'.join(f'  {g} {t_}' for g, t_ in br)
    try:   # START-1: сторож стартового — ⚠ (з тіні S85: вирок lint-history, 0 хибних)
        import importlib.util as _iu
        _sp = _iu.spec_from_file_location('start_facts', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'start_facts.py')); _sf = _iu.module_from_spec(_sp); _sp.loader.exec_module(_sf)
        sl = [x for r in rs for f_ in [_sf.live(r)] if f_ for x in _sf.lint(f_)]   # живе самері — той самий розбір, що в старті (аудит №13 · №20)
        if sl: txt += '\n— стартове (сторож START-1)\n' + '\n'.join('  ' + x for x in sl)
    except Exception as e:
        txt += f'\n  ⓘ стартове: сторож не відпрацював — {e}'
    miss = uncovered_commits(rs)   # REV-4 (а): те саме, що судить гачок Stop REV-2 на переїзді
    if miss: txt += (f'\n  ✗ коміти сесії без запису в самері — {len(miss)}: ' + ' · '.join(miss[:10]) + (' …' if len(miss) > 10 else '')
                     + ' → рядком §1 самері (що · дім · коміт)')
    ls_ = [l.strip() for l in txt.splitlines()]
    mc = {'bad': sum(1 for l in ls_ if l.startswith('✗')), 'checks': sum(1 for l in ls_ if l[:1] in '✓⚠✗ⓘ'), 'unver': sum(1 for l in ls_ if l.startswith('ⓘ') and 'не перевірено' in l and not l.startswith('ⓘ чуже')),
          'warns': [f'чужих ✗ {n_}' for n_ in [sum(l.startswith('ⓘ чуже ✗') for l in ls_)] if n_] + list(dict.fromkeys(warn_subj(l) for l in ls_ if l.startswith('⚠')))}
    try:   # EXAM-3 крок 8: ✗ ревізії за сесію — «прилад» у зведенні вироку (окремий файл: мітку ревізії знімає стиснення)
        seen = json.load(open(rev_mark() + '.seen', encoding='utf-8')) if os.path.exists(rev_mark() + '.seen') else []
        seen = sorted(set(seen) | {re.sub(r'\d+', '#', warn_subj(l.lstrip('✗ '))) for l in ls_ if l.startswith('✗')})
        json.dump(seen, open(rev_mark() + '.seen', 'w', encoding='utf-8'), ensure_ascii=False)
    except (OSError, ValueError, TypeError): pass
    s = seal(rs, mc['bad'], mc['checks'], mc['unver'], mc['warns'])
    open(rev_mark(), 'w').write(f'{int(time.time())} {h}\n{s}\n' + json.dumps(mc, ensure_ascii=False))   # другий рядок — печатка: її судить done() (PreCompact · REV-2 · promise-guard ④), не наявність мітки (REV-8 Р1); третій — машинна частина (кеш за HEAD, крок 7 EXAM-2)
    if once: open(once, 'w').write(h)
    try:   # EXAM-3 крок 8: аркуш «рук» на порозі, раз на стан HEAD — перед чек-листом (ctx_watch бере його цілим)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import handoff_exam; txt += '' if os.environ.get('HC_INJECT') == 'nosheet' else '\n\n' + handoff_exam.sheet_once(rs)
    except Exception as e: txt += f'\n\nне перевірено: аркуш рук ({type(e).__name__})'
    return txt + '\n\n' + CHECKLIST + '\n\n' + s, bool(bad or miss)

def gate(root='/home/user'):
    import contextlib, io
    rs = session_repos(root); buf = io.StringIO()
    with contextlib.redirect_stdout(buf): report(rs) if rs else 0
    return [l.strip() for l in buf.getvalue().splitlines() if l.strip().startswith('✗')]



# (9) «код» для свіжості брифу — усе, крім документів і даних (AE S120, кандидат журналу гачків S119: коміти даних Олі з редактора й робота АНЦ —
#     .json · фото — робили брифи «відсталими» без жодної зміни коду). Перелік — що НЕ код: невідоме розширення лишається кодом (сліпої плями нема).
NOT_CODE = ('.md', '.json', '.webp', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.avif', '.csv', '.tsv', '.txt', '.xlsx', '.pdf')


def selftest():
    os.environ['LENS_EXAM_MARK'] = os.path.join(tempfile.mkdtemp(prefix='hc-exam-'), 'm.md')   # крок 8: аркуш ревізії фікстур — не в мітку справжньої сесії
    os.environ['LENS_EXAM_DUO'] = 'off'   # S86: сторож іспиту удвох (handoff_exam) — свої кейси там; фікстури тут не бачать codex контейнера
    os.environ['LENS_KERNEL_TMP'] = os.path.join(tempfile.gettempdir(), 'hc-no-kernel-clone')   # фікстури не бачать /tmp/lens-governance контейнера
    os.environ['HC_CORE'] = '0'   # QUEUE-1: фікстури не судять справжню чергу ядра (свої кейси — нижче)
    _e = tempfile.mkstemp(suffix='.jsonl')[1]; os.environ['LENS_TRANSCRIPT'] = _e   # REV-5 (12): фікстури не бачать справжній журнал сесії (у ньому зображення Konst)
    def sh(d, *c): subprocess.run(c, cwd=d, check=True, capture_output=True)
    def mk(summary, extra=None, commit_after=False, new_after=False, both=False, dirty=False, code_after=False, data_after=False):
        d = tempfile.mkdtemp(prefix='hc-'); r = os.path.join(d, 'Prod'); os.makedirs(os.path.join(r, 'sessions')); os.makedirs(os.path.join(r, 'lens'))
        sh(r, 'git', 'init', '-q'); sh(r, 'git', 'config', 'user.email', 't@t'); sh(r, 'git', 'config', 'user.name', 't')
        open(os.path.join(r, 'lens/A.md'), 'w').write('## 0. Коротко\n- далі `lens/A.md`\n')
        open(os.path.join(r, 'CLAUDE.md'), 'w').write('x')
        later = extra if new_after else {}
        for p, t in (extra or {}).items():
            if p not in later: os.makedirs(os.path.dirname(os.path.join(r, p)), exist_ok=True); open(os.path.join(r, p), 'w').write(t)
        open(os.path.join(r, 'sessions/P_session_summary_X.md'), 'w').write(summary)
        sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'самері\n\nClaude-Session: https://claude.ai/code/session_' + ('OLD' if code_after else 'T'))   # опис — від попередньої сесії
        if later:
            time.sleep(1.1)
            for p, t in later.items(): open(os.path.join(r, p), 'w').write(t)
            if both:
                open(os.path.join(r, 'sessions/P_session_summary_X.md'), 'a').write('заморожено\n')
                sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'нове самері\n\nClaude-Session: https://claude.ai/code/session_T')
        if code_after:
            os.makedirs(os.path.join(r, 'tools')); open(os.path.join(r, 'tools/run_me.sh'), 'w').write('echo')
            sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'код\n' + (code_after if isinstance(code_after, str) else '') + '\nClaude-Session: https://claude.ai/code/session_T')
            open(os.path.join(r, 'sessions/P_session_summary_X.md'), 'a').write('\n'); sh(r, 'git', 'commit', '-qam', 'самері\n\nClaude-Session: https://claude.ai/code/session_T')
        if data_after:   # AE S120: коміт лише даних (редактор / робот) — не «код» для свіжості брифу
            os.makedirs(os.path.join(r, 'site/data'), exist_ok=True); os.makedirs(os.path.join(r, 'site/anc/img'), exist_ok=True)
            open(os.path.join(r, 'site/data/catalog.json'), 'w').write('{}'); open(os.path.join(r, 'site/anc/img/a.webp'), 'w').write('x')
            sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'дані з редактора: site/data/catalog.json')
        if dirty: open(os.path.join(r, 'lens/A.md'), 'a').write('z')
        if commit_after:
            open(os.path.join(r, 'lens/A.md'), 'a').write('y'); sh(r, 'git', 'commit', '-qam', 'код\n\nClaude-Session: https://claude.ai/code/session_T')
        return r
    def mk_nl(summary, q='## Відкрите\n| `AE-W` | x — бриф `docs/briefs/AE-W_brief.md` | 18.10.2026 | y |\n'):   # не-Lens каркас (AE): самері docs/summary/<P>_SUMMARY_<дата>.md, черга docs/CHERGA.md
        d = tempfile.mkdtemp(prefix='hc-'); r = os.path.join(d, 'Prod'); os.makedirs(os.path.join(r, 'docs/summary'))
        sh(r, 'git', 'init', '-q'); sh(r, 'git', 'config', 'user.email', 't@t'); sh(r, 'git', 'config', 'user.name', 't')
        open(os.path.join(r, 'docs/CHERGA.md'), 'w').write(q); open(os.path.join(r, 'CLAUDE.md'), 'w').write('x')
        open(os.path.join(r, 'docs/summary/P_SUMMARY_2026-10-18.md'), 'w').write(summary)
        sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'самері\n\nClaude-Session: https://claude.ai/code/session_T')
        return r
    Q10 = '## Відкрите\n| `AE-W` | x — бриф `docs/briefs/AE-W_brief.md` | 18.10.2026 | y |\n'
    def mk_q(q, bf='docs/briefs/AE-X_brief.md'):   # (10): не-Lens каркас + бриф AE-X за шаблоном (bf — інша назва: QR_Lens_QRL11)
        r = mk_nl(good_nl, q); os.makedirs(os.path.join(r, os.path.dirname(bf)), exist_ok=True)
        open(os.path.join(r, bf), 'w').write('# X\n## §0 Коротко\n- **Стан:** a\n- **Далі:** b\n- **Чекає Konst:** c\n')
        sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'бриф\n\nClaude-Session: https://claude.ai/code/session_T'); return r
    def mk_br(named, new=False):   # AE S145 (В-370): самері — у main, код — на гілці claude/x; коміт гілки названо (чи ні) у самері main; new — у новому самері main (`_s2`, AE S146)
        r = mk_nl(good_nl); sh(r, 'git', 'branch', '-M', 'main'); sh(r, 'git', 'checkout', '-qb', 'claude/x')
        open(os.path.join(r, 'code.txt'), 'w').write('1'); sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'код\n\nClaude-Session: https://claude.ai/code/session_T')
        h = subprocess.run(['git', '-C', r, 'rev-parse', '--short=7', 'HEAD'], capture_output=True, text=True).stdout.strip()
        sh(r, 'git', 'checkout', '-q', 'main'); open(os.path.join(r, 'docs/summary/P_SUMMARY_2026-10-18' + ('_s2' if new else '') + '.md'), 'a').write(f'\n- код гілки `{h if named else "0000000"}`\n')
        if new: sh(r, 'git', 'add', '-A')
        sh(r, 'git', 'commit', '-qam', 'самері\n\nClaude-Session: https://claude.ai/code/session_T'); sh(r, 'git', 'checkout', '-q', 'claude/x')
        return r
    def mk_k():   # ядро: самері в sessions/Lens_gov/ від сесії ядра; сесія продукту комітить робочу теку sessions/FAB-1/ (AE S139)
        d = tempfile.mkdtemp(prefix='hc-'); r = os.path.join(d, 'lens-governance'); os.makedirs(os.path.join(r, 'sessions/Lens_gov')); os.makedirs(os.path.join(r, 'kernel'))
        sh(r, 'git', 'init', '-q'); sh(r, 'git', 'config', 'user.email', 't@t'); sh(r, 'git', 'config', 'user.name', 't')
        open(os.path.join(r, 'CLAUDE.md'), 'w').write('x'); open(os.path.join(r, 'kernel/K.md'), 'w').write('x')
        open(os.path.join(r, 'sessions/Lens_gov/Lens_governance_session_summary_X.md'), 'w').write('# S\n## §0 ВІДКРИТЕ\n- далі\n## Стартове\n```text\nСтарт\n```\n')
        sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'самері\n\nClaude-Session: https://claude.ai/code/session_OLD')
        os.makedirs(os.path.join(r, 'sessions/FAB-1')); open(os.path.join(r, 'sessions/FAB-1/FAB-1_README.md'), 'w').write('x')
        sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'тека\n\nClaude-Session: https://claude.ai/code/session_T')
        return r
    good_nl = '# S\n## §0 ВІДКРИТЕ\n- далі `docs/CHERGA.md`; правила — CLAUDE.md\n## §6 Стартове\n```text\nСтарт: docs/CHERGA.md → docs/summary/P_SUMMARY_2026-10-18.md\n```\n'
    good = '# S\n## §0 ВІДКРИТЕ\n- далі `lens/A.md` §0 «Коротко»; правила — CLAUDE.md\n## §6 Стартове\n```text\nСтарт: lens/A.md → sessions/P_session_summary_X.md\n```\n'
    os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'cse_T'
    def sib(r, live=True):   # (8в-б): репо продукту поруч з ядром — тека тієї ж теки, з sessions/ (session_repos)
        q = os.path.join(os.path.dirname(r), 'QRx'); os.makedirs(os.path.join(q, 'lens')); os.makedirs(os.path.join(q, '.git'))
        if live: os.makedirs(os.path.join(q, 'sessions'))
        open(os.path.join(q, 'lens/PLAN_k.md'), 'w').write('KR-1 план: ' + 'п' * 420 + '\n'); open(os.path.join(q, 'lens/sketch.md'), 'w').write('KR-1 ескіз: ' + 'е' * 420 + '\n')
        return r
    cases = [
        ('усе гаразд → тиша (лише ✓/ⓘ)', mk(good), None),
        ('самері без стартового → ✗', mk(good.split('## §6')[0]), 'стартове повідомлення нема'),
        ('гола назва ui-review-gate.sh → ✗', mk(good.replace('правила — CLAUDE.md', 'гачок `ui-review-gate.sh`')), 'голі назви'),
        ('мертвий lens/X.md → ✗', mk(good.replace('правила — CLAUDE.md', 'план `lens/X.md`')), 'мертві шляхи'),
        ('запланований `lens/X.md` (буде) → тиша (≡ doc_health M5, AE S156)', mk(good.replace('правила — CLAUDE.md', 'прилад `lens/X.md` (буде)')), None),
        ('адреса без https:// (dash.cloudflare.com/…) — не шлях → тиша', mk(good.replace('правила — CLAUDE.md', 'посилання dash.cloudflare.com/?to=/:account/x')), None),
        ('мертвий шлях у «Коротко» плану → ✗', mk(good, {'lens/A.md': '## 0. Коротко\n- `lens/Gone.md`\n'}), 'мертві шляхи'),
        ('розділ «Практики коротко» — не «Коротко» плану → без ✗', mk(good, {'lens/A.md': '# A\n## Практики коротко\n- `hooks/Gone.py`\n'}), '!мертві шляхи'),
        ('номер рішення двічі, префікс «Р» (Світло УЗ; Sol 29.12.2026) → ✗', mk(good, {'docs/DECISIONS.md': '- **Р-48** · a\n- **Р-48** · b\n'}), 'номер рішення двічі'),
        ('номер рішення двічі (В-348 ×2, AE S140) → ✗', mk(good, {'lens/DECISIONS.md': '- **В-348** · a\n- **В-348** · b\n- **В-347** · c\n'}), 'номер рішення двічі'),
        ('коміт агента після самері → ✗', mk(good, commit_after=True), 'самері відстає'),
        ('«цей коміт» у §0 → ⚠', mk(good.replace('- далі', '- цей коміт; далі')), '§0 має «цей коміт»'),
        ('нове самері ще не в коміті → бере його (без стартового → ✗)', mk(good, {'sessions/P_session_summary_Y.md': '## §0 В\n- `lens/A.md`\n'}, new_after=True), 'P_session_summary_Y'),
        ('незакомічена правка → ✗ «незакомічене»', mk(good, dirty=True), 'незакомічене'),
        ('код змінено в сесії, опис, що його згадує, — ні → ⚠ «описи»', mk(good, {'lens/B.md': 'запуск — `tools/run_me.sh`\n'}, code_after=True), 'описи, що згадують'),
        ('звіт рецензії згадує змінений код → не опис, без ⚠', mk(good, {'reviews/audit/x.md': 'вада в `tools/run_me.sh`\n'}, code_after=True), '!описи, що згадують'),
        ('вузловий файл (згадують 6 описів) → ⓘ, не ⚠ на кожен', mk(good, {**{f'lens/H{i}.md': 'див. `tools/run_me.sh`\n' for i in range(6)}}, code_after=True), 'вузлові файли'),
        ('id черги в самері 3 сесій без брифу → ⚠ «кандидат у бриф»', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `PX-1` | довгий пункт | 01.10 | x |\n', 'sessions/P_session_summary_A.md': '§1 PX-1 зроблено частину', 'sessions/P_session_summary_B.md': '§1 PX-1 ще частина', 'sessions/P_session_summary_C.md': '§1 PX-1 і знову'}), 'кандидат у бриф'),
        ('той самий пункт з «бриф не треба: …» у рядку черги → без «кандидат у бриф»', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `PX-1` | довгий пункт; **бриф не треба:** два кроки без розвідки | 01.10 | x |\n', 'sessions/P_session_summary_A.md': '§1 PX-1 зроблено частину', 'sessions/P_session_summary_B.md': '§1 PX-1 ще частина', 'sessions/P_session_summary_C.md': '§1 PX-1 і знову'}), '!кандидат у бриф'),
        ('S85 (8г): бриф з усіма кроками §5 ✅ → ⚠ «бриф готовий до закриття»', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `PB-1` | пункт | 01.10 | x |\n', 'lens/PB-1_brief.md': '# PB-1\n## §5 Кроки\n| # | крок | стан |\n|---|---|---|\n| 1 | a | ✅ `abc` |\n| 2 | b | ✅ |\n## §6 x\n'}), 'готовий до закриття'),
        ('S85 (8г): той самий бриф з рядком §5 ☐ → без ⚠', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `PB-1` | пункт | 01.10 | x |\n', 'lens/PB-1_brief.md': '# PB-1\n## §5 Кроки\n| # | крок | стан |\n|---|---|---|\n| 1 | a | ✅ `abc` |\n| 2 | b | ☐ |\n## §6 x\n'}), '!готовий до закриття'),
        ('S85 аудит №6: крок ◐ з ✅ у тексті → без ⚠', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `PB-1` | пункт | 01.10 | x |\n', 'lens/PB-1_brief.md': '# PB-1\n## §5 Кроки\n| # | крок | стан |\n|---|---|---|\n| 1 | a | ✅ |\n| 2 | b ✅ 22.11 | ◐ далі |\n'}), '!готовий до закриття'),
        ('S85 аудит №7: §5 без шапки — перший крок ☐ не губиться → без ⚠', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `PB-1` | пункт | 01.10 | x |\n', 'lens/PB-1_brief.md': '# PB-1\n## §5 Кроки\n| 1 | a | — |\n| 2 | b | ✅ |\n'}), '!готовий до закриття'),
        ('S85 аудит №5: черга «→ закрити», але в §5 рядок ☐ → без ⚠', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `PB-1` | усе ✅ → закрити | 01.10 | x |\n', 'lens/PB-1_brief.md': '# PB-1\n## §5 Кроки\n| # | крок | стан |\n|---|---|---|\n| 1 | a | ✅ |\n| 2 | b | ☐ |\n'}), '!готовий до закриття'),
        ('S85 (8г): черга «усе ✅ → закрити», бриф живий → ⚠ (ознака Б)', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `PB-1` | усе ✅ → закрити | 01.10 | x |\n', 'lens/PB-1_brief.md': '# PB-1\n## §5 Кроки\n| # | крок | стан |\n|---|---|---|\n| 1 | a | b |\n'}), 'черга: «закрити»'),
        ('id з літерами (`AE-X`) у самері 2 сесій без брифу → ⚠ «кандидат» (BRIEF-2 5б)', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `AE-X` | пункт | 01.10 | x |\n', 'sessions/P_session_summary_A.md': '§1 AE-X частина', 'sessions/P_session_summary_B.md': '§1 AE-X ще'}), 'кандидат у бриф'),
        ('чужий бриф лише згадує id у тілі → ⚠ «кандидат» усе одно', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `AE-X` | пункт | 01.10 | x |\n', 'sessions/P_session_summary_A.md': '§1 AE-X частина', 'sessions/P_session_summary_B.md': '§1 AE-X ще', 'lens/AE-Y_brief.md': '# Y\n## §0 Коротко\n- **Стан:** a\n- **Далі:** b\n- **Чекає Konst:** c\n- далі AE-X\n'}), 'кандидат у бриф'),
        ('рішення пункту в 3 живих файлах без брифу → ⚠ «розсипане» (8в)', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `SP-1` | ' + 'р' * 420 + ' | 01.10 | x |\n', 'lens/A_notes.md': 'SP-1: ' + 'ш' * 420 + '\n', 'lens/MASTER.md': 'SP-1 вирок: ' + 'в' * 420 + '\n'}), 'рішення в 3 файлах'),
        ('той самий розсип із «бриф не треба» → тиша (8в)', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `SP-1` | бриф не треба: ' + 'р' * 420 + ' | 01.10 | x |\n', 'lens/A_notes.md': 'SP-1: ' + 'ш' * 420 + '\n', 'lens/MASTER.md': 'SP-1 вирок: ' + 'в' * 420 + '\n'}), '!рішення в'),
        ('(8в-б) пункт ядра: рішення в 2 файлах продукту сесії + черга ядра → ⚠ «розсипане» (QR CC-25, FIND-1)', sib(mk(good, {'kernel/K_CHERGA.md': '## Відкрите\n| `KR-1` | ' + 'р' * 420 + ' | 01.10 | x |\n'})), 'рішення в 3 файлах'),
        ('(8в-б) те саме, продукт не в сесії (нема sessions/) → тиша', sib(mk(good, {'kernel/K_CHERGA.md': '## Відкрите\n| `KR-1` | ' + 'р' * 420 + ' | 01.10 | x |\n'}), live=False), '!рішення в'),
        ('голі вказівники в 5 файлах → тиша (8в)', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `SP-1` | пункт | 01.10 | x |\n', **{f'lens/N{k}.md': 'див. SP-1\n' for k in range(5)}}), '!рішення в'),
        ('розсип в archive/ не рахується (8в)', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `SP-1` | ' + 'р' * 420 + ' | 01.10 | x |\n', 'archive/A.md': 'SP-1: ' + 'ш' * 420 + '\n', 'archive/B.md': 'SP-1: ' + 'в' * 420 + '\n'}), '!рішення в'),
        ('бриф з id у назві → без «кандидат»', mk(good, {'lens/P_CHERGA.md': '## Відкрите\n| `AE-X` | пункт | 01.10 | x |\n', 'sessions/P_session_summary_A.md': '§1 AE-X частина', 'sessions/P_session_summary_B.md': '§1 AE-X ще', 'lens/AE-X_brief.md': '# X\n## §0 Коротко\n- **Стан:** a\n- **Далі:** b\n- **Чекає Konst:** c\n'}), '!кандидат у бриф'),
        ('не-Lens: рядок черги > 2000 → ⚠ «час для брифу» (BRIEF-2 5в)', mk_nl(good_nl, '## Відкрите\n| `AE-W` | ' + 'x' * 2001 + ' | 18.10.2026 | y |\n'), 'час для брифу'),
        ('не-Lens: рядок черги ≤ 2000 → без «час для брифу»', mk_nl(good_nl), '!час для брифу'),
        ('старе й нове в одному коміті → бере пізніше створене', mk(good, {'sessions/P_session_summary_Y.md': '## §0 В\n- `lens/A.md`\n'}, new_after=True, both=True), 'P_session_summary_Y'),
        ('не-Lens: самері в docs/summary/ (P_SUMMARY_…) → тиша', mk_nl(good_nl), None),
        ('бриф без «§0 Коротко» → ✗ «не за шаблоном» (BRIEF-2)', mk(good, {'lens/X_brief.md': '# X\n## §0 Курс\n- щось\n'}), 'не за шаблоном'),
        ('(9б) прийняте з рецензії не стоїть у §3/§5 брифу → ✗ «бриф ⟂ джерела» (EXAM-2 крок 14, S83)', mk(good, {'reviews/xreview/2026-12-15_r.md': '| № | с | зауваження |\n| 1 | high | ключ |\n| 2 | low | дім звіту |\nВИРОКИ\n| № | вирок | чому |\n| 1 | прийнято | так |\n| 2 | прийнято | так |\n', 'lens/X_brief.md': '# X\n> джерела: `reviews/xreview/2026-12-15_r.md`\n\n## §0 Коротко\n- **Стан:** a\n- **Далі:** b\n- **Чекає Konst:** c\n## §3 Рішення\n- Sol 1\n'}), '✗:прийняте «Sol №2»'),
        ('(9б) усе прийняте стоїть у §3/§5 → тиша (зуб BS_INJECT=blind)', mk(good, {'reviews/xreview/2026-12-15_r.md': '| № | с | зауваження |\n| 1 | high | ключ |\n| 2 | low | дім звіту |\nВИРОКИ\n| № | вирок | чому |\n| 1 | прийнято | так |\n| 2 | прийнято | так |\n', 'lens/X_brief.md': '# X\n> джерела: `reviews/xreview/2026-12-15_r.md`\n\n## §0 Коротко\n- **Стан:** a\n- **Далі:** b\n- **Чекає Konst:** c\n## §3 Рішення\n- Sol 1, 2\n'}), '!прийняте «Sol'),
        ('бриф ядра без «§0 Коротко» → ✗, винятку kernel/ нема (BRIEF-2 крок 4)', mk(good, {'kernel/Lens_X_brief.md': '# X\n## §1 Навіщо\n'}), '✗:не за шаблоном'),
        ('бриф за шаблоном, код після нього з «бриф: без змін — …» → без «відстає»', mk(good, {'lens/X_brief.md': '# X\n## §0 Коротко\n- **Стан:** a\n- **Далі:** b\n- **Чекає Konst:** c\n'}, code_after='бриф: без змін — інший пункт'), '!відстає'),
        ('бриф за шаблоном, код після нього → ⚠ «відстає» (BRIEF-2)', mk(good, {'lens/X_brief.md': '# X\n## §0 Коротко\n- **Стан:** a\n- **Далі:** b\n- **Чекає Konst:** c\n'}, code_after=True), 'відстає'),
        ('REV-3: «стежить за: `site/` — пояснення `tools/`», код лише в tools/ → без «відстає» (шлях після « — » — не предмет)', mk(good, {'lens/X_brief.md': '# X\n> стежить за: `site/` · `worker/*.js` — пояснення, а не предмет: `tools/`\n' + '# X\n## §0 Коротко\n- **Стан:** a\n- **Далі:** b\n- **Чекає Konst:** c\n'[4:]}, code_after=True), '!відстає'),
        ('REV-3: «стежить за: `tools/`», код у tools/ → ⚠ «відстає» «його предмета» (зуб)', mk(good, {'lens/X_brief.md': '# X\n> стежить за: `tools/`\n' + '# X\n## §0 Коротко\n- **Стан:** a\n- **Далі:** b\n- **Чекає Konst:** c\n'[4:]}, code_after=True), '(1 коміт(ів) його предмета)'),
        ('REV-3: без рядка — шлях з §0 `lens/A.md`, код у tools/ → без «відстає»', mk(good, {'lens/X_brief.md': '# X\n## §0 Коротко\n- **Стан:** a · `lens/A.md`\n- **Далі:** b\n- **Чекає Konst:** c\n'}, code_after=True), '!відстає'),
        ('REV-3: «стоїть до: 31.12.2099» → тиша до дати', mk(good, {'lens/X_brief.md': '# X\n> стоїть до: 31.12.2099\n' + '# X\n## §0 Коротко\n- **Стан:** a\n- **Далі:** b\n- **Чекає Konst:** c\n'[4:]}, code_after=True), '!відстає'),
        ('REV-3: «стоїть до: 01.01.2020» (минуло) → ⚠ «відстає» (зуб)', mk(good, {'lens/X_brief.md': '# X\n> стоїть до: 01.01.2020\n' + '# X\n## §0 Коротко\n- **Стан:** a\n- **Далі:** b\n- **Чекає Konst:** c\n'[4:]}, code_after=True), 'відстає'),
        ('бриф за шаблоном, після нього лише коміт даних (.json · фото) → без «відстає» (AE S120)', mk(good, {'lens/X_brief.md': '# X\n## §0 Коротко\n- **Стан:** a\n- **Далі:** b\n- **Чекає Konst:** c\n'}, data_after=True), '!відстає'),
        ('не-Lens: самері без стартового → ✗', mk_nl(good_nl.split('## §6')[0]), 'стартове повідомлення нема'),
        ('гілка: коміт коду названо в самері main → не відстає (AE S145, В-370)', mk_br(True), '!самері відстає'),
        ('гілка: коміт коду НЕ названо в самері main → ✗ відстає (зуб)', mk_br(False), 'самері відстає'),
        ('гілка: коміт коду названо в НОВОМУ самері main (`_s2`), на гілці — старе → не відстає (AE S146, хибне ✗ блокувало /compact)', mk_br(True, True), '!самері відстає'),
        ('ядро: коміт сесії продукту в sessions/FAB-1/, самері — sessions/Lens_gov/ → ⓘ, не ✗ «відстає» (хибне AE S139)', mk_k(), '!самері відстає'),
        # (10) черга ≡ брифи (AE S151): фікстура — черга + бриф docs/briefs/AE-X_brief.md за шаблоном
        ('(10) бриф без свого рядка, шлях лише в чужому рядку → ⚠ бриф-сирота (зуб, урок AE-AI)', mk_q(Q10 + '| `AE-W` | x, див. `docs/briefs/AE-X_brief.md` | 18.10.2026 | y |\n'), 'бриф-сирота'),
        ('(10) id брифу в першій клітинці рядка «Відкрите» → без «сирота»', mk_q(Q10 + '| `AE-W` · `AE-X` | x | 18.10.2026 | y |\n'), '!бриф-сирота'),
        ('(10) пункт «Відкладено» з «бриф `шлях`» → без «сирота»', mk_q(Q10 + '\n## Відкладено свідомо\n- **довідник** — бриф `docs/briefs/AE-X_brief.md`\n'), '!бриф-сирота'),
        ('(10) «Відкладено» лише згадує шлях (без «бриф») → ⚠ бриф-сирота (зуб)', mk_q(Q10 + '\n## Відкладено свідомо\n- **щось** (крок 1, `docs/briefs/AE-X_brief.md`)\n'), 'бриф-сирота'),
        ('(10) продукт: бриф `lens/QR_Lens_QRL11_brief.md`, у черзі `QRL-11` → без «сирота» (хибне QR CC-20, 06.12)', mk_q(Q10 + '| `QRL-11` | x | 18.10.2026 | y |\n', 'lens/QR_Lens_QRL11_brief.md'), '!бриф-сирота'),
        ('(10) продукт: бриф `lens/QR_Lens_QRL11_brief.md`, у черзі лише `QRL-12` → ⚠ бриф-сирота (зуб)', mk_q(Q10 + '| `QRL-12` | x | 18.10.2026 | y |\n', 'lens/QR_Lens_QRL11_brief.md'), 'бриф-сирота'),
        ('(10) рядок «Відкрите» > 2000 знаків без шляху брифу → ⚠ «час для брифу» (зуб)', mk_nl(good_nl, '## Відкрите\n| `AE-W` | ' + 'x' * 2100 + ' | 18.10.2026 | y |\n'), 'без брифу — час для брифу'),
        ('(10) короткий рядок без брифу → тиша (AE S155: бриф за тригером, не на кожен пункт)', mk_nl(good_nl, '## Відкрите\n| `AE-W` | x | 18.10.2026 | y |\n'), '!без брифу'),
        ('(10) рядок «Відкрите» зі шляхом брифу → без «без брифу»', mk_nl(good_nl), '!без брифу'),
    ]
    # REV-5 Л1 (11)(13)(14)(15): діри AE S155 — кожна мусить дати ✗ (13б — ⚠); чиста фікстура — тиша (справа вгорі: mk_nl(good_nl))
    def mk5(summary=None, q=Q10, dec=None, steps=()):
        r = mk_nl(summary or good_nl, q)
        if dec is not None:   # В-1 — від попередньої сесії, В-2 — додано цією
            open(os.path.join(r, 'docs/DECISIONS.md'), 'w').write(dec.split('\n', 1)[1]); sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', 'старе\n\nClaude-Session: https://claude.ai/code/session_OLD')
            open(os.path.join(r, 'docs/DECISIONS.md'), 'w').write(dec); sh(r, 'git', 'commit', '-qam', 'рішення\n\nClaude-Session: https://claude.ai/code/session_T')
        for path, body, msg in steps:
            fp = os.path.join(r, path); os.makedirs(os.path.dirname(fp), exist_ok=True); open(fp, 'w').write(body)
            sh(r, 'git', 'add', '-A'); sh(r, 'git', 'commit', '-qm', msg + '\n\nClaude-Session: https://claude.ai/code/session_T')
        return r
    S5_OLD = 'Старт: docs/CHERGA.md\nДалі: правка'   # зміст §0 у стартовому — старий вигляд: (13а)–(13б) судять лише його
    S5 = lambda s0, st=S5_OLD, s1='': f'# S\n## §0 ВІДКРИТЕ\n{s0}\n## §1 ХОДИ\n{s1}\n## §6 Стартове\n```text\n{st}\n```\n'
    SM = 'docs/summary/P_SUMMARY_2026-10-18.md'
    D5 = '- **В-2** · **нове рішення** про екран\n- **В-1** · старе\n'
    cases += [
        ('(13г) START-2: стартове — вказівник у 3 рядки → тиша', mk5(S5('- a', 'Продукт, Claude Code. Правила — CLAUDE.md.\nСтарт — CLAUDE.md «Старт сесії».\nВідкрите — самері §0.')), '!(13г)'),
        ('(13г) START-2: стартове — зріз §0 (id, «далі», 4+ рядки) → ⚠', mk5(S5('- a', 'Продукт.\nСтарт — CLAUDE.md.\nДалі: QRL-27 крок 2, рішення 20.12.\nПерше — правка.\nБаза: HEAD.')), '(13г) стартове несе зміст'),
        ('(11) S155 ①: рішення сесії (В-2) без рядка черги й брифу, лише в §0 → ✗', mk5(S5('- **0.1 · В-2:** далі'), dec=D5), '(11) рішення сесії без рядка черги'),
        ('(11) рішення сесії названо в черзі → тиша', mk5(q=Q10 + '| `AE-Q` | за В-2 | 18.10.2026 | y |\n', dec=D5), '!(11)'),
        ('(11) рішення сесії з «✅ виконано» → тиша', mk5(dec=D5.replace('про екран', 'про екран ✅ виконано `abc1234`')), '!(11)'),
        ('(13а) S155 ③/⑤: §0 «ЗАРАЗ» називає AE-W, стартове — ні → ✗', mk5(S5('- **0.1 · AE-W — ЗАРАЗ:** крок 2')), '(13) стартове мовчить'),
        ('(13в) стартове «Перший крок — SYN-1» ⟂ §0 «Далі: EXAM-3R» → ✗', mk5(S5('**0.0 · Де ми:** x. **Далі:** `EXAM-3R` крок 2', 'Старт: docs/CHERGA.md. Перший крок — SYN-1: тертя')), '(13в)'),
        ('(13в) перший крок ≡ «Далі» → тиша', mk5(S5('**0.0 · Де ми:** x. **Далі:** `EXAM-3R` крок 2', 'Старт: docs/CHERGA.md. Перший крок — EXAM-3R крок 2')), '!(13в)'),
        ('(13а) стартове називає AE-W → тиша', mk5(S5('- **0.1 · AE-W — ЗАРАЗ:** крок 2', 'Старт: AE-W крок 2; docs/CHERGA.md')), '!(13) стартове мовчить'),
        ('(13б) S155 ③: §0 змінено 2 комітами після стартового → ⚠ «старше за §0 на 2»', mk5(steps=[(SM, S5('- a'), 'с1'), (SM, S5('- b'), 'с2'), (SM, S5('- c'), 'с3')]), 'старше за §0 на 2'),
        ('(13б) S155 ③ (повтор на AE 6c0a4db — 12 комітів): §0 змінено 3 комітами після стартового → ✗, не лише ⚠', mk5(steps=[(SM, S5('- a'), 'с1'), (SM, S5('- b'), 'с2'), (SM, S5('- c'), 'с3'), (SM, S5('- d'), 'с4')]), '✗:старше за §0 на 3'),
        ('(13б) три коміти §0 без позначки, тоді перечитано («стартове: без змін») → старіші закрито, тиша', mk5(steps=[(SM, S5('- a'), 'с1'), (SM, S5('- b'), 'с2'), (SM, S5('- c'), 'с3'), (SM, S5('- d'), 'с4'), (SM, S5('- e'), 'с5 стартове: без змін — лише вказує')]), '!старше за §0'),
        ('(13б) після перечитування §0 змінився ще раз → лічить лише новий', mk5(steps=[(SM, S5('- a'), 'с1'), (SM, S5('- b'), 'с2'), (SM, S5('- c'), 'с3 стартове: без змін — лише вказує'), (SM, S5('- d'), 'с4')]), 'старше за §0 на 1 коміт'),
        ('(13б) ті самі коміти з «стартове: без змін — …» → тиша', mk5(steps=[(SM, S5('- a'), 'с1'), (SM, S5('- b'), 'с2 стартове: без змін — дрібне'), (SM, S5('- c'), 'с3 стартове: без змін — дрібне')]), '!старше за §0'),
        ('(13а) вказівник мовчить про «ЗАРАЗ» — так і треба (аудит 24.12) → тиша', mk5(S5('- **0.1 · AE-W — ЗАРАЗ:** крок 2', 'Продукт, Claude Code.\nСтарт: CLAUDE.md «Старт сесії».\nВідкрите — самері §0.')), '!(13)'),
        ('(13б) вказівник, §0 змінено 3 комітами → тиша (аудит 24.12)', mk5(steps=[(SM, S5(x, 'Старт: CLAUDE.md, самері §0.'), 'с' + x) for x in ('- a', '- b', '- c', '- d')]), '!старше за §0'),
        ('(14) S155 ④: id `AE-Q` додано → закрито → узято знову → ✗', mk5(steps=[('docs/CHERGA.md', Q10 + '| `AE-Q` | перше | 1 | y |\n', 'додав'), ('docs/CHERGA.md', Q10, 'закрив'), ('docs/CHERGA.md', Q10 + '| `AE-Q` | інше | 2 | y |\n', 'знову')]), '(14) id відкритого пункту'),
        ('(14) рядок `AE-Q` лише правився (число входжень те саме) → тиша', mk5(steps=[('docs/CHERGA.md', Q10 + '| `AE-Q` | перше | 1 | y |\n', 'додав'), ('docs/CHERGA.md', Q10 + '| `AE-Q` | правка | 1 | y |\n', 'правка'), ('docs/CHERGA.md', Q10 + '| `AE-Q` | ще | 1 | y |\n', 'ще')]), '!(14)'),
        ('(14) рядок злито «`AE-Q` · `AE-Z`» й розділено знову → тиша (Світло УЗ S26)', mk5(steps=[('docs/CHERGA.md', Q10 + '| `AE-Q` | перше | 1 | y |\n', 'додав'), ('docs/CHERGA.md', Q10 + '| `AE-Q` · `AE-Z` | разом | 1 | y |\n', 'злив'), ('docs/CHERGA.md', Q10 + '| `AE-Q` | знову саме | 1 | y |\n', 'розділив')]), '!(14)'),
        ('(15) S155 ⑦: §1 «1 · 3 · 2» → ✗', mk5(S5('- a', s1='1. перший\n3. третій\n2. другий')), '(15) §1 не по порядку'),
        ('(15) §1 по порядку → тиша', mk5(S5('- a', s1='1. перший\n2. другий\n3. третій')), '!(15)'),
    ]
    bad = 0
    for name, r, want in cases:
        _, L = check_repo(r)
        strict = bool(want) and want.startswith('✗:'); want = want[2:] if strict else want   # «✗:…» — лише ✗, ⚠ не зараховується
        hit = [t for s, t in L if s in ('✗' if strict else '✗⚠')]
        ok = (not hit) if want is None else not any(want[1:] in t for t in hit) if want.startswith('!') else any(want in t for t in (hit if 'summary' not in want and 'вузлові' not in want else [t for _, t in L])) and not ('вузлові' in want and any('описи, що згадують' in t for t in hit))
        if want is None and not ok: print('   ', hit)
        print(('✓' if ok else '✗') + ' ' + name); bad += not ok
    # журнал гачків: ядро поруч з продуктом (../lens-governance) — знаходить і бачить рядок сесії
    d = tempfile.mkdtemp(prefix='hj-'); prod = os.path.join(d, 'Prod'); os.makedirs(prod); jd = os.path.join(d, 'lens-governance/tools/claude-code/hooks'); os.makedirs(jd)
    os.environ['CLAUDE_CODE_SESSION_ID'] = 'hjtest' + str(os.getpid()); log = f"/tmp/lens-hooks-{os.environ['CLAUDE_CODE_SESSION_ID']}.tsv"
    open(log, 'w').write('2026-10-10T00:00:00Z\tprompt\thandoff-remind\tx\n')
    jcases = [('журнал ядра поруч з рядком сесії → ✓', '| 10.10 | `session_T` | `handoff-remind` — справжнє | x |\n', '✓', 'handoff-remind'),
              ('REV-8 Р8: рядок сесії називає гачок, але без слова вироку → ✗ (зуб HC_INJECT=verdword)', '| 10.10 | `session_T` | `handoff-remind` | x |\n', '✗', 'handoff-remind'),
              ('журнал ядра поруч без рядка → ✗', '| 10.10 | `session_Z` | x |\n', '✗', 'handoff-remind'),
              ('рядок сесії є, але гачка в ньому нема → ✗ (дірка AE S144)', '| 10.10 | `session_T` | `env-remind` | x |\n', '✗', 'handoff-remind\nx\tprompt\tenv-remind'),
              ('спрацював лише ctx-watch → ✓ без рядка', '| 10.10 | `session_Z` | x |\n', '✓', 'ctx-watch')]
    for name, body, want, hooks in jcases:
        open(log, 'w').write(''.join(f'2026-10-10T00:00:00Z\tprompt\t{h.split(chr(9))[-1]}\tx\n' for h in hooks.split('\n')))
        open(os.path.join(jd, 'HOOK_JOURNAL.md'), 'w').write(body)
        got = hooks_journal([prod])[0][0]; ok = got == want
        print(('✓' if ok else '✗') + ' ' + name); bad += not ok
    sid0 = os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID', ''); os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'session_AAAAAAAABBBBBBBBCCCCCCCC'
    open(log, 'w').write('2026-10-10T00:00:00Z\tprompt\thandoff-remind\tx\n')
    for name, body, want in [('рядок чужої сесії з тим самим початком id (8 знаків) → ✗, не ✓ (S61)', '| 10.10 | `session_AAAAAAAA` | `handoff-remind` | x |\n', '✗'),
                             ('рядок своєї сесії, id 16 знаків → ✓', '| 10.10 | `session_AAAAAAAABBBBBBBB` | `handoff-remind` хибне | свідомо: рядок фікстури |\n', '✓')]:
        open(os.path.join(jd, 'HOOK_JOURNAL.md'), 'w').write(body); got = hooks_journal([prod])[0][0]; ok = got == want
        print(('✓' if ok else '✗') + ' ' + name); bad += not ok
    os.makedirs(os.path.join(jd, 'journal')); rot = os.path.join(jd, 'journal', 'HOOK_JOURNAL_2026-10.md')
    open(os.path.join(jd, 'HOOK_JOURNAL.md'), 'w').write('| 10.10 | `session_Z` | x |\n')
    for name, body, want in [('рядок сесії ротовано в journal/<місяць>.md → ✓ (зуб HC_INJECT=rotated, QR CC-28)', '| 10.10 | `session_AAAAAAAABBBBBBBB` | `handoff-remind` справжнє | x |\n', '✓'),
                             ('у місячному файлі — лише чужа сесія → ✗', '| 10.10 | `session_AAAAAAAACCCCCCCC` | `handoff-remind` справжнє | x |\n', '✗')]:
        open(rot, 'w').write(body); got = hooks_journal([prod])[0][0]; ok = got == want
        print(('✓' if ok else '✗') + ' ' + name); bad += not ok
    os.remove(rot)
    # 💡 tally тіні (09.12): tsv тіні є, рядка «тінь promise-guard» у рядках сесії нема → ✗ з готовим рядком; є — тиша; зуб HC_INJECT=shadow
    shp = f"/tmp/lens-shadow-{os.environ['CLAUDE_CODE_SESSION_ID']}.tsv"; open(shp, 'w').write('t\tclaim\tтиша\t\nt\tclaim\tclaim-no-hash\tx\n')
    for name, body, want in [('тінь є, рядка tally нема → ✗ з готовим рядком', '| 10.10 | `session_AAAAAAAABBBBBBBB` | `handoff-remind` | x |\n', True),
                             ('тінь є, рядок «тінь promise-guard — …» є → тиша', '| 10.10 | `session_AAAAAAAABBBBBBBB` | `handoff-remind` · тінь promise-guard — claim: ходів 2 | x |\n', False),
                             ('рядок починає речення: «. Тінь promise-guard — …» → тиша', '| 10.10 | `session_AAAAAAAABBBBBBBB` | `handoff-remind`. Тінь promise-guard — claim: ходів 2 | x |\n', False)]:
        open(os.path.join(jd, 'HOOK_JOURNAL.md'), 'w').write(body)
        if os.environ.get('HC_INJECT') == 'shadow' and os.path.exists(shp): os.remove(shp)
        got = any('тінь promise-guard без рядка' in t and 'claim: ходів 2 · не тиша 1' in t for _, t in hooks_journal([prod])); ok = got == want
        print(('✓' if ok else '✗') + ' ' + name); bad += not ok
    os.path.exists(shp) and os.remove(shp)
    os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = sid0
    os.remove(log)
    # ріст журналу: свіжий і короткий → ✓; рядок 40 дн. → ⚠ ротація; довгий рядок → ⚠; дата «з майбутнього» = минулий рік
    import datetime as dt
    T0 = dt.date(2026, 10, 10); jf = os.path.join(jd, 'HOOK_JOURNAL.md')
    hcases = [('журнал: свіжі короткі рядки → ✓', '## §1\n| 10.10 | s | x | y | z |\n## §2\n', '✓', ''),
              ('журнал: рядок старший за 30 дн. → ⚠ ротація', '## §1\n| 31.08 | s | x | y | z |\n## §2\n', '⚠', 'ротація'),
              ('журнал: рядок довший за 700 знаків → ⚠ «деталь у коміт»', '## §1\n| 10.10 | s | ' + 'x' * 800 + ' |\n## §2\n', '⚠', 'деталь у коміт'),
              ('журнал: 20.12 при 10.10 — минулий рік (294 дн.) → ⚠', '## §1\n| 20.12 | s | x |\n## §2\n', '⚠', '294 дн.'),
              ('журнал: 11.10 при 10.10 (Київ попереду UTC) — сьогодні, не минулий рік → ✓', '## §1\n| 11.10.2026 | s | x | y | z |\n## §2\n', '✓', '0 дн.'),
              ('журнал: «кандидат» без виправлення 8 дн. → ✗ (REV-7 Д5; зуб HC_INJECT=cand)', '## §1\n| 02.10 | s | `x` | **хибне (кандидат):** y | — |\n## §2\n', '✗', '02.10'),
              ('журнал: «кандидат» 3 дн. → ✓', '## §1\n| 07.10 | s | `x` | хибне (кандидат) | — |\n## §2\n', '✓', ''),
              ('журнал: «кандидат» 8 дн., виправлено `abc1234` → ✓', '## §1\n| 02.10 | s | `x` | хибне (кандидат) | `abc1234` selftest |\n## §2\n', '✓', '')]
    for name, body, want, part in hcases:
        open(jf, 'w').write(body); g, t = journal_health(jf, T0); ok = g == want and part in t
        print(('✓' if ok else '✗') + ' ' + name); bad += not ok
    # лічильники журналу: число після слова, «×N», порядковий номер еволюції, «виправлено хибне» не рахується
    tf = tempfile.mkdtemp(prefix='jt-'); tp = os.path.join(tf, 'J.md')
    open(tp, 'w', encoding='utf-8').write('| 10.10 | s | `ui-guard` | **хибне 2** · справжнє 1 | x |\n| 11.10 | s | `ui-guard` | **виправлено хибне ×3** | x |\n'
                                          '| 11.10 | s | `ui_lint` | **еволюція 14** · пропуск Konst ×2 | x |\n| 12.10 | s | `env_check` | хибне 1: хибні 22 файли | x |\n| 13.10 | s | `ui_lint` + чек-лист очей | пропуск Konst | x |\n| 14.10 | s | `ui-guard` | вада: хибне 16.10 · справжніх нема | x |\n')
    tg = journal_tally([tp]); want = {'ui-guard': {'хибних': 3, 'справжніх': 1}, 'ui_lint': {'еволюцій': 1, 'пропусків Konst': 3}, 'env_check': {'хибних': 2}}
    tcases = [('лічильники журналу: «хибне 2», «×N», «еволюція 14» = 1, «виправлено» — ні, перевірка — перша в комірці, дата не число, «нема» = 0', all(dict(tg[k]) == v for k, v in want.items()))]
    for name, ok in tcases:
        print(('✓' if ok else '✗') + ' ' + name); bad += not ok
    # REV-1: одна точка ревізії — revision (вивід + чек-лист + мітка, повтор на тому самому HEAD — тиша) · gate (лише ✗) · клон лише для читання — не репо сесії
    os.environ['LENS_REV_MARK'] = os.path.join(tf, 'rev'); rg = os.path.dirname(mk(good)); rd = os.path.dirname(mk(good, dirty=True)); once = os.path.join(tf, 'once')
    t1, _ = revision(rg, once); t2, _ = revision(rg, once)
    open(os.path.join(rd, 'Prod', 'lens/A.md'), 'a').write('бруд'); revision(rd); seen8 = json.load(open(rev_mark() + '.seen', encoding='utf-8'))
    _home, _lt, _sid = os.environ.get('HOME'), os.environ.pop('LENS_TRANSCRIPT', None), os.environ.get('CLAUDE_CODE_SESSION_ID')
    th = tempfile.mkdtemp(); os.makedirs(th + '/.claude/projects/a'); os.makedirs(th + '/.claude/projects/b')
    open(th + '/.claude/projects/a/OWN.jsonl', 'w').write('{}\n'); time.sleep(0.05); open(th + '/.claude/projects/b/CHILD.jsonl', 'w').write('{}\n')
    os.environ.update(HOME=th, CLAUDE_CODE_SESSION_ID='OWN'); own_tr = session_transcript()
    os.environ['HOME'] = _home or ''; os.environ['LENS_TRANSCRIPT'] = _lt or ''
    if _sid is None: os.environ.pop('CLAUDE_CODE_SESSION_ID', None)
    else: os.environ['CLAUDE_CODE_SESSION_ID'] = _sid
    rsh = os.path.dirname(mk('# S\n## §0 ВІДКРИТЕ\n- далі\n## §6 Стартове\n```text\nСтарт: bash tools/env_check.sh → самері.\n```\n')); tsh, _ = revision(rsh)
    ro = os.path.dirname(mk(good, dirty=True)); open(os.path.join(ro, 'Prod', '.git', 'lens-readonly'), 'w').close()
    sheet8 = ('EXAM-3 крок 8: ревізія показує аркуш рук перед чек-листом; ✗ за сесію копиться для «приладу» (зуб HC_INJECT=nosheet)',
              'Аркуш рук (EXAM-3' in t1 and t1.index('Аркуш рук') < t1.index(CHECKLIST) and any('незакомічене' in x for x in seen8))
    rcases = [sheet8, ('журнал сесії — свій (<CLAUDE_CODE_SESSION_ID>.jsonl), не свіжіший дочірній claude -p (S75: «слова Konst» читали промпт дитини)', (own_tr or '').endswith('/a/OWN.jsonl')),
              ('revision: сторож START-1 — блок «стартове» з ⚠ (аудит Sonnet 12.12 №13: розбір самері зламався — блок тихо порожній; з тіні S85)', 'стартове (сторож START-1)' in tsh and '⚠ стартове' in tsh and 'env_check.sh' in tsh),
              ('revision: повний вивід + чек-лист «що без дому» + мітка для сторожа стиснення', 'Звіт Konst — таблиця' in t1 and '— Prod' in t1 and os.path.exists(os.environ['LENS_REV_MARK'])),
              ('revision: той самий HEAD удруге (once) → тиша', t2 == ''),
              ('gate: незакомічене → ✗; чисте → нічого', any('незакомічене' in x for x in gate(rd)) and not any('незакомічене' in x for x in gate(rg))),
              ('gate: клон лише для читання (.git/lens-readonly) не судиться', gate(ro) == [])]
    ef = os.path.join(rg, 'err.log'); open(ef, 'w').write('DeprecationWarning: x\n')
    c0 = hook_crashes('x', ef); open(ef, 'a').write('Traceback (most recent call last):\n  File "h"\nKeyError: \'tool_input\'\n'); c1 = hook_crashes('x', ef)
    rcases.append(('гачок впав (Traceback у журналі помилок) → ✗ з KeyError; лише попередження → тиша (AE S143)', c0 == [] and c1 and c1[0][0] == '✗' and 'KeyError' in c1[0][1]))
    he = os.path.join(rg, 'he.log'); open(he, 'w').write('x: syntax error\nHookError: гачок ui-guard впав (exit 2)\n'); c2 = hook_crashes('x', he)
    rcases.append(('HOOK-8: гачок упав без Traceback (рядок HookError диспетчера) → ✗', bool(c2) and c2[0][0] == '✗' and 'ui-guard' in c2[0][1]))
    # REV-4: коміт сесії без запису в самері → ✗ і печатка ✗ · записав → печатка ✓ у мітці · новий коміт → печатка стара · таблиця з git log
    os.environ['LENS_REV_MARK'] = os.path.join(tf, 'rev4'); r4 = mk(good, commit_after=True); g4 = os.path.dirname(r4)
    h4 = git(r4, 'rev-parse', '--short=7', 'HEAD'); ta, ba = revision(g4)
    open(os.path.join(r4, 'sessions/P_session_summary_X.md'), 'a').write(f'\n- код `{h4}`\n'); sh(r4, 'git', 'commit', '-qam', 'самері\n\nClaude-Session: https://claude.ai/code/session_T')
    os.environ['LENS_EXAM_MARK'] = os.path.join(tf, 'exam4')
    tn, _ = revision(g4); okn = seal_ok([r4])   # REV-5 Л3: машина ✗ 0, іспиту нема → «ревізія ⚠ · … · іспит не робився», не «✓»
    open(os.environ['LENS_EXAM_MARK'], 'w').write(heads([r4]) + '\nіспит · незрозуміло 2\n{}\n'); tk, _ = revision(g4); okk = seal_ok([r4])
    open(os.environ['LENS_EXAM_MARK'], 'w').write(heads([r4]) + '\nіспит · незрозуміло 0\n{}\n')
    _hl = f"/tmp/lens-hooks-{os.environ.get('CLAUDE_CODE_SESSION_ID', '')}.tsv"; open(_hl, 'a').close()   # REV-8 Р2: ⓘ «логу нема» знімає ✓ — фікстура з логом
    tb, bb = revision(g4); okb = seal_ok([r4]); os.remove(_hl)
    su = seal([r4], 0, 5, 3); dn_ok = done([r4])[0]; _m = open(rev_mark()).read(); open(rev_mark(), 'w').write(_m.split('\n')[0] + '\nревізія ⚠ · x'); dn_no = done([r4]); open(rev_mark(), 'w').write(_m)
    rcases += [('REV-8 Р2: «не перевірено 3» при іспиті ✓ → печатка ⚠, не ✓ (зуб HC_INJECT=unver)', su.startswith('ревізія ⚠') and 'не перевірено 3' in su),
               ('REV-8 латка 1: done — печатка ✓ + іспит на HEAD → так; мітка з печаткою ⚠ → ні, з причиною (зуб HC_INJECT=done)', dn_ok and not dn_no[0] and 'не ✓' in dn_no[1])]
    _m = open(rev_mark(), encoding='utf-8').read().split('\n'); open(rev_mark(), 'w', encoding='utf-8').write('\n'.join([_m[0], 'ревізія ⚠ · іспит · незрозуміло 2'] + _m[2:]))   # гачок порога записав ⚠ до вироку
    up = seal_ok([r4]) and done([r4])[0] and open(rev_mark(), encoding='utf-8').read().split('\n')[1].startswith('ревізія ✓')
    open(os.environ['LENS_EXAM_MARK'], 'w').write(heads([r4]) + '\nіспит · незрозуміло 2\n{}\n'); dn2 = stored_seal([r4]) or ''
    open(os.environ['LENS_EXAM_MARK'], 'w').write(heads([r4]) + '\nіспит · незрозуміло 0\n{}\n')
    rcases += [('EXAM-2 крок 7: мітка з ⚠ до вироку, вирок на тому самому HEAD → печатка ✓ з кешу машини, без нового revision; мітку переписано (зуб HC_INJECT=sealcache)', up),
               ('EXAM-2 крок 7: іспит на тому самому HEAD став «незрозуміло 2» → печатка з кешу ⚠ «незрозуміло 2», не стара ✓', dn2.startswith('ревізія ⚠') and 'незрозуміло 2' in dn2)]
    open(os.path.join(r4, 'lens/A.md'), 'a').write('w'); sh(r4, 'git', 'commit', '-qam', 'ще прилад\n\nClaude-Session: https://claude.ai/code/session_T')
    stale = seal_ok([r4]); tab = rev_table([r4])
    rcases += [('REV-4 (а): коміт сесії без запису в самері → ✗ з хешем, печатка «ревізія ✗»', ba and 'коміти сесії без запису' in ta and h4 in ta and ta.splitlines()[-1].startswith('ревізія ✗')),
               ('REV-5 Л3: машина ✗ 0, іспиту нема → «ревізія ⚠ … іспит не робився», мітка не дає ✓ (S155: «✗ 0» звучало як «повно»)', tn.splitlines()[-1].startswith('ревізія ⚠') and 'іспит не робився' in tn.splitlines()[-1] and 'машина: ' in tn.splitlines()[-1] and not okn),
               ('REV-5 Л3: іспит на HEAD «незрозуміло 2» → «ревізія ⚠ · … незрозуміло 2»', tk.splitlines()[-1].startswith('ревізія ⚠') and 'незрозуміло 2' in tk.splitlines()[-1] and not okk),
               ('REV-4 (б) + REV-5: записав коміт у самері, іспит на HEAD «незрозуміло 0» → печатка «ревізія ✓ · HEAD … · ✗ 0 · машина … · іспит ✓» і в мітці', not bb and tb.splitlines()[-1].startswith('ревізія ✓') and '· ✗ 0 ·' in tb.splitlines()[-1] and 'іспит ✓' in tb.splitlines()[-1] and okb),
               ('REV-4 (г): новий коміт після ревізії → печатка стара (і іспит — теж)', not stale),
               ('REV-4 (в): --table — заголовок «що · дім · коміт» і кожен коміт сесії', '| що | дім | коміт |' in tab and h4 in tab and 'ще прилад' in tab)]
    # REV-5: живе самері — за комітом, не за часом зміни (свіжий клон / worktree)
    rl = mk_nl(good_nl); time.sleep(1.1); open(os.path.join(rl, 'docs/summary/P_SUMMARY_2026-10-19.md'), 'w').write(good_nl)   # live_summary розрізняє коміти за секундою
    sh(rl, 'git', 'add', '-A'); sh(rl, 'git', 'commit', '-qm', 'нове самері\n\nClaude-Session: https://claude.ai/code/session_T')
    os.utime(os.path.join(rl, 'docs/summary/P_SUMMARY_2026-10-18.md'), (4e9, 4e9))   # старше за комітом, але «новіше» за часом зміни
    rcases.append(('REV-5: latest_summary — за комітом, не за часом зміни (AE S155: worktree дав іспиту стартове S150)', (latest_summary(rl) or '').endswith('P_SUMMARY_2026-10-19.md')))
    # REV-5 Л1 (12): вкладення Konst — журнал сесії з 2 зображеннями user (і 1 зображенням у tool_result — не рахується)
    trp = os.path.join(tf, 'tr.jsonl'); img = {'type': 'image', 'source': {'type': 'base64', 'data': 'x'}}
    open(trp, 'w').write(json.dumps({'type': 'user', 'message': {'content': [{'type': 'text', 'text': 'концепти'}, img, img]}}) + '\n'
                         + json.dumps({'type': 'user', 'message': {'content': [{'type': 'tool_result', 'content': [img]}]}}) + '\n')
    ra = mk_nl(good_nl); a0 = attachments([ra], trp)
    os.makedirs(os.path.join(ra, 'docs/shots')); [open(os.path.join(ra, f'docs/shots/c{i}.webp'), 'w').write('x') for i in (1, 2)]
    sh(ra, 'git', 'add', '-A'); sh(ra, 'git', 'commit', '-qm', 'концепти\n\nClaude-Session: https://claude.ai/code/session_T'); a1 = attachments([ra], trp)
    rb = mk_nl(good_nl.replace('- далі', '- скриншот вади — не зберігаємо: лише показ; далі')); a2 = attachments([rb], trp)
    open(os.path.join(tf, 'tr0.jsonl'), 'w').write(json.dumps({'type': 'user', 'message': {'content': 'текст'}}) + '\n')
    rcases += [('(12) S155 ②: 2 зображення Konst у чаті, у репо 0 → ✗ (зображення з tool_result не рахуються)', a0 and a0[0] == '✗' and '2 зображень' in a0[1]),
               ('(12) 2 зображення збережено комітом сесії → ✓', a1 and a1[0] == '✓'),
               ('(12) «не зберігаємо» в самері → ✓', a2 and a2[0] == '✓'),
               ('(12) зображень нема → тиша', attachments([ra], os.path.join(tf, 'tr0.jsonl')) is None),
               ('(12) журналу нема → ⓘ «не перевірено», не ✓', (attachments([ra], os.path.join(tf, 'none.jsonl')) or ('',))[0] == 'ⓘ')]
    # (23) RECIPE-1 крок 6: спитано · відкрито · пропозиції з журналу розмови (зуб HC_INJECT=recipes)
    rv, rt = os.path.join(tf, 'vol.md'), os.path.join(tf, 'rc.jsonl'); lines = [f'рядок {i} тіла рецепта, досить довгий для впізнавання' for i in range(4)]
    open(rv, 'w', encoding='utf-8').write('## A9. Х\n' + '\n'.join(lines) + '\n## A10. Y\n' + '\n'.join('інший ' + l for l in lines) + '\n')
    msg_ = lambda role, *c, u='': json.dumps({'type': role, 'uuid': u, 'message': {'content': list(c)}}, ensure_ascii=False)
    use = lambda i, cmd: msg_('assistant', {'type': 'tool_use', 'id': i, 'input': {'command': cmd}})
    res = lambda i, out, err=False: msg_('user', {'type': 'tool_result', 'tool_use_id': i, 'content': out, 'is_error': err})
    hk = json.dumps({'type': 'attachment', 'uuid': 'h1', 'attachment': {'type': 'hook_additional_context', 'content': ['Konst прийняв вигляд — рецепт (RECIPE-1, …)']}}, ensure_ascii=False)
    open(rt, 'w', encoding='utf-8').write('\n'.join([hk, hk, use('t1', 'sed -n 1,9p cookbook/x'), res('t1', '\n'.join(lines)), use('t2', 'grep -n рядок cookbook/x'), res('t2', 'інший ' + lines[0]),
        use('t3', 'cat notes'), res('t3', '\n'.join('інший ' + l for l in lines) + '\nрецепт (RECIPE-1 у файлі — не питання'), res('t4', 'PreToolUse:Write hook error: бракує: кукбук', True),
        msg_('assistant', {'type': 'text', 'text': '💡 Пропоную\nРецепт: тост · схожі: `A9` — доповнюю\nрецепт: `A9` — беру механіку'})]) + '\n')
    r23 = recipe_use(rt, [rv]) or ('', '')
    rcases += [('(23) спитано 2 (повтор рядка й текст файла — ні) · відкрито лише A9 (греп і чужа команда — ні) · пропозиція 1 (зуб HC_INJECT=recipes)', r23 == ('ⓘ', '(23) рецепти за сесію: спитано 2 · відкрито 1 (A9) · пропозицій 1')),
               ('(23) журналу нема → «не перевірено», не 0', 'не перевірено' in (recipe_use(os.path.join(tf, 'none.jsonl')) or ('', ''))[1])]
    # чужі ✗ (QR CC-28): репо без комітів сесії — ⓘ, своє — ✗; нема жодного свого — як було
    _k = os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID'); os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'session_FRN'
    f1, f2 = os.path.join(tf, 'MineR'), os.path.join(tf, 'OtherR')
    for q in (f1, f2): os.makedirs(q); sh(q, 'git', 'init', '-q'); sh(q, 'git', 'commit', '-q', '--allow-empty', '-m', 'x')
    f0 = foreign([f1, f2]); sh(f1, 'git', 'commit', '-q', '--allow-empty', '-m', 'y\n\nClaude-Session: https://claude.ai/code/session_FRN'); f3 = foreign([f1, f2])
    fe = foreign_env([('✗', 'OtherR: env_check — exit 1'), ('✗', 'MineR: env_check — ✗ ⚠ OtherR не адаптоване — без власника'), ('✗', 'MineR: env_check — ✗ ⚠ svitlo-uz не адаптоване: нема CLAUDE.md — без власника'), ('✗', 'MineR: env_check — ✗ власники ⚠: на старті 2')], {'OtherR'}, {'MineR'})
    fm = foreign_env([('✗', 'MineR: env_check — ✗ ⚠ MineR не адаптоване — без власника'), ('✗', 'MineR: env_check — ✗ власники ⚠: на старті 2')], {'OtherR'}, {'MineR'})
    rcases += [('чужі ✗: комітів сесії нема ніде → нічого не чуже', f0 == set()), ('чужі ✗: коміт сесії лише в MineR → чуже OtherR (зуб HC_INJECT=foreign)', f3 == {'OtherR'}),
               ('чужі ✗: env_check чужого, рядок ядра про чужого й підсумок власників → ⓘ', all(g == 'ⓘ' and t.startswith('чуже ✗') for g, t in fe)),
               ('чужі ✗: своє ⚠ без власника лишається ✗ разом із підсумком', all(g == '✗' for g, t in fm))]
    os.environ.pop('CLAUDE_CODE_REMOTE_SESSION_ID'); _k and os.environ.__setitem__('CLAUDE_CODE_REMOTE_SESSION_ID', _k)
    # (19) REV-7 Д3: межі стиснення в журналі ⇒ рядки «стиснення N» у самері
    cb = json.dumps({'type': 'system', 'subtype': 'compact_boundary', 'compactMetadata': {'trigger': 'auto'}}) + '\n'
    trc = os.path.join(tf, 'trc.jsonl'); open(trc, 'w').write(cb + cb)
    rc1 = mk_nl(good_nl.replace('- далі', '- стиснення 1: переказ ✓; далі')); rc2 = mk_nl(good_nl.replace('- далі', '- Стиснення 1 · стиснення 2: переказ ✓; далі'))
    _k19 = os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID'); os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'session_T'
    c1, c2 = compactions([rc1], trc), compactions([rc2], trc)
    ro19 = mk_nl(good_nl.replace('- далі', '- стиснення 1 · стиснення 2: переказ ✓; далі')); sh(ro19, 'git', 'commit', '-q', '--amend', '-m', 'чуже самері\n\nClaude-Session: https://claude.ai/code/session_OLD')
    c3 = compactions([mk_nl(good_nl), ro19], trc); tz = os.path.join(tf, 'trc0.jsonl'); open(tz, 'w').write(cb)
    c4 = compactions([ro19], tz)
    os.environ.pop('CLAUDE_CODE_REMOTE_SESSION_ID'); _k19 and os.environ.__setitem__('CLAUDE_CODE_REMOTE_SESSION_ID', _k19)
    rcases += [('(19) §6 п. 19: рядки «стиснення» лише в чужому самері → ✗ (зуб HC_INJECT=allsum)', bool(c3) and c3[0] == '✗' and bool(c4) and c4[0] == '✗')]
    o6 = tempfile.mkdtemp(prefix='sg-'); sh(o6, 'git', 'init', '-q', '--bare'); r6 = mk_nl(good_nl); sm6 = live_summary(r6)
    sh(r6, 'git', 'remote', 'add', 'origin', o6); sh(r6, 'git', 'push', '-q', 'origin', 'HEAD:main'); sh(r6, 'git', 'fetch', '-q', 'origin')
    g6a = summary_gap(r6, sm6, '')
    sh(r6, 'git', 'checkout', '-q', '-b', 'claude/x'); open(os.path.join(r6, 'docs/summary/P_SUMMARY_2026-10-20.md'), 'w').write(good_nl)
    sh(r6, 'git', 'add', '-A'); sh(r6, 'git', 'commit', '-qm', 'нове'); sm6b = live_summary(r6)
    rcases += [('Д6: самері в origin/main → тиша', g6a is None),
               ('Д6: самері лише на гілці, стартове гілку не називає → ✗ (зуб HC_INJECT=sgap)', (summary_gap(r6, sm6b, 'Старт: з main') or ('',))[0] == '✗'),
               ('Д6: стартове називає гілку claude/x → тиша', summary_gap(r6, sm6b, 'Гілка: claude/x') is None)]
    rcases += [('(20) Д4: «ядро: кандидат» без сліду в ядрі → ✗ (зуб HC_INJECT=kdebt)', (kernel_debt('| 3 | правило — кандидат у ядро, запишу потім | x |\n') or ('',))[0] == '✗'),
               ('(20) Д4: той самий рядок з `lens-governance@abc1234` → тиша', kernel_debt('| 3 | правило — кандидат у ядро | `lens-governance@abc1234` |\n') is None),
               ('(20) Д4: кандидат з id черги ядра `HOOK-FIX` → тиша', kernel_debt('| 3 | кандидат журналу ядра → `HOOK-FIX` |\n') is None),
               ('(20) Д4: «кандидат» без ядра → тиша', kernel_debt('| 3 | кандидат на вирок Konst |\n') is None)]
    N21 = tool_names(); k21 = tempfile.mkdtemp(prefix='hc-21-'); f21 = lambda l, *e: fault_gap(l, k21, e) if os.environ.get('HC_INJECT') != 'fault' else None
    sf21 = lambda l: summary_fault(l, N21) if os.environ.get('HC_INJECT') != 'fault' else None
    sh(k21, 'git', 'init', '-q'); sh(k21, 'git', 'config', 'user.email', 't@t'); sh(k21, 'git', 'config', 'user.name', 't'); os.makedirs(os.path.join(k21, 'kernel'))
    open(os.path.join(k21, 'kernel/Lens_governance_CHERGA.md'), 'w').write('| `HOOK-7` | x |\n'); sh(k21, 'git', 'add', '-A'); sh(k21, 'git', 'commit', '-qm', 'док'); d21 = git(k21, 'rev-parse', '--short=8', 'HEAD')
    os.makedirs(os.path.join(k21, 'tools')); open(os.path.join(k21, 'tools/g.sh'), 'w').write('x'); sh(k21, 'git', 'add', '-A'); sh(k21, 'git', 'commit', '-qm', 'код'); c21 = git(k21, 'rev-parse', '--short=8', 'HEAD')
    R21 = '| 24.12.2026 | QR CC-34 `session_x` | `promise-guard` 1 | **хибне за суттю:** ворота не читають форму хеша{} | гачок не змінено |'
    rcases += [('(22) справжній рядок QR CC-34: прилад у колонці «перевірка», дії нема → ✗ (зуб HC_INJECT=fault)', 'без мітки' in (f21(R21.format('')) or '')),
               ('(22) мітка з комітом коду → тиша; `sha` без назви ядра — теж', f21(R21.format(f' хибне: `promise-guard` → `lens-governance@{c21}`')) is None and f21(R21.format(f' хибне: `promise-guard` → `{c21}`')) is None),
               ('(22) коміт лише документів → ✗; чужий чи вигаданий → ✗', 'не міняє коду' in (f21(R21.format(f' хибне: `promise-guard` → `{d21}`')) or '') and 'нема' in (f21(R21.format(' хибне: `promise-guard` → `deadbeef`')) or '')),
               ('(22) черга: `HOOK-7` є → тиша; продуктний `QRL-27` → ✗', f21(R21.format(' хибне: `x` → черга `HOOK-7`')) is None and 'черзі' in (f21(R21.format(' хибне: `x` → черга `QRL-27`')) or '')),
               ('(22) закритий рядок черги — не живий; «черга» між двома «свідомо» — не виправлення (зуб HC_INJECT=closed)', (lambda q: (lambda o: (open(q, 'a').write('| `HOOK-8` | закрито 01.12 |\n'), 'живого' in (f21(R21.format(' хибне: `x` → черга `HOOK-8`')) or ''), open(q, 'w').write(o))[1])(open(q).read()))(os.path.join(k21, 'kernel/Lens_governance_CHERGA.md'))
                and (lambda z: 'удруге' in (f21(z, z, '| хибне: `ui-guard` → черга `HOOK-7` |') or ''))('| хибне: `ui-guard` → свідомо: одна константа, пошук дорожчий |')),
               ('(22) «свідомо: чому» вперше → тиша; друга сесія на той самий прилад → ✗; після виправлення — знову вперше', (lambda z: f21(z) is None and 'удруге' in (f21(z, z) or '') and f21(z, z, f' хибне: `ui-guard` → `{c21}`') is None)('| хибне: `ui-guard` → свідомо: одна константа, пошук дорожчий |')),
               ('(22) «хибних 0» · «не хибне» → тиша', f21('| 09.12 | `ui-guard` 3 — хибних 0 |') is None and f21('| 09.12 | `ui-guard` — не хибне |') is None),
               ('(22) самері: справжній рядок QR CC-27 «ревізія її пропонує — хибно» → ✗', bool(sf21('- гілка `qr-data` — бота, не видаляти (ревізія її пропонує — хибно).')) or bool(sf21('- гілка `qr-data` — бота, не видаляти (ревізія її пропонує — хибне).'))),
               ('(22) самері: вказівник на журнал гачків чи коміт ядра → тиша; хибне не про прилад → тиша', sf21('- `ui-guard` хибне — журнал гачків') is None and sf21('- `ui_lint` хибне ⚠ → `lens-governance@abc1234`') is None and sf21('- хибна назва аптеки в KPI') is None)]
    rcases += [('(19) Д3: 2 стиснення, у самері 1 рядок → ✗ (зуб HC_INJECT=compact)', bool(c1) and c1[0] == '✗' and 'стиснення 2' in c1[1]),
               ('(19) Д3: 2 стиснення, у самері 2 рядки → ✓', bool(c2) and c2[0] == '✓'),
               ('(19) Д3: стиснень нема → тиша', compactions([rc1], os.path.join(tf, 'tr0.jsonl')) is None)]
    # (16) REV-5 Л5: ✗ свіжого env_check → ✗ ревізії; «✗ 0» і ⚠ — ні; не встиг → ⓘ «не перевірено»; клон лише для читання — не судиться
    re_ = mk_nl(good_nl); os.makedirs(os.path.join(re_, 'tools'), exist_ok=True)
    open(os.path.join(re_, 'tools/env_check.sh'), 'w').write('echo "база: ok"\necho "⚠ примірка: стара"\necho "гейт: ✓ 5 · ✗ 0"\necho "✗ примірка: стан поза SHOTS §5"\necho "дані: ✗ 2 у гейті"\n')
    e1 = env_lines([re_]); rslow = mk_nl(good_nl); os.makedirs(os.path.join(rslow, 'tools'), exist_ok=True)
    open(os.path.join(rslow, 'tools/env_check.sh'), 'w').write('sleep 5\necho "✗ пізно"\n'); t_ = time.time(); e2 = env_lines([rslow], 1); dt = time.time() - t_
    import gate_stamp as _gs; _rc = _gs.job_paths(rslow)[2]; _t = time.time()
    while not os.path.exists(_rc) and time.time() - _t < 30: time.sleep(0.2)   # не фіксований сон: під навантаженням (усі selftest разом) 5 с не вистачало — плаваючий
    e2b = env_lines([rslow], 15)   # ENVBG-1 крок 2: той самий процес (черга gate_stamp.job) доробив — його ✗ бачить наступна ревізія; 15 с — стеля, не пауза: ключ прогону несе й дерево ядра, тож правка ядра посеред тесту ставить новий прогін (sleep 5), а за 1 с він не встигав — мерехтіло (QR S36 25.12)
    rrc = mk_nl(good_nl); os.makedirs(os.path.join(rrc, 'tools'), exist_ok=True); open(os.path.join(rrc, 'tools/env_check.sh'), 'w').write('echo "усе ок"\nexit 2\n'); e_rc = env_lines([rrc], 10)
    rro = mk_nl(good_nl); os.makedirs(os.path.join(rro, 'tools'), exist_ok=True); open(os.path.join(rro, 'tools/env_check.sh'), 'w').write('echo "✗ чуже"\n'); open(os.path.join(rro, '.git/lens-readonly'), 'w').write('')
    sh(re_, 'git', 'add', '-A'); sh(re_, 'git', 'commit', '-qm', 'env\n\nClaude-Session: https://claude.ai/code/session_T')
    os.environ['LENS_REV_MARK'] = os.path.join(tf, 'rev16'); t16, b16 = revision(os.path.dirname(re_))
    rst = mk_nl(good_nl); os.makedirs(os.path.join(rst, 'tools'), exist_ok=True); open(os.path.join(rst, 'tools/env_check.sh'), 'w').write('sleep 5\necho "✗ пізно"\n')
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gate_stamp; gate_stamp.write(rst, 1); t_ = time.time(); e3 = env_lines([rst], 1); dt3 = time.time() - t_
    gate_stamp.write(rst, 0); e4 = env_lines([rst], 1)
    open(os.path.join(rst, 'new.txt'), 'w').write('x'); t_ = time.time(); e5 = env_lines([rst], 1)
    rcases += [('(16) S61: печатка env_check цього дерева з exit 1 → ✗ без прогону (повільний продукт)', bool(e3) and e3[0][0] == '✗' and 'exit 1' in e3[0][1] and dt3 < 0.9),
               ('(16) S61: печатка цього дерева з exit 0 → тиша без прогону', e4 == []),
               ('(16) S61: дерево змінилось після печатки → прогін (не встиг → ⓘ), не стара печатка', bool(e5) and e5[0][0] == 'ⓘ'),
               ('печатка S61: «ревізія ⚠» сама називає предмети ⚠', '⚠ 2: бриф X відстає · описи' in seal([re_], 0, 5, 0, ['бриф X відстає', 'описи']))]
    rcases += [('(16) S156: ✗ env_check репо → 2 рядки ✗ («✗ …» і «✗ 2»), «✗ 0» і ⚠ — ні', [g for g, _ in e1] == ['✗', '✗'] and 'SHOTS' in e1[0][1] and '✗ 2' in e1[1][1]),
               ('(16) env_check не встиг за бюджет → ⓘ «не перевірено» (< 3 с), не тиша', e2 and e2[0][0] == 'ⓘ' and 'не перевірено' in e2[0][1] and dt < 3),
               ('(16) ENVBG-1: ревізія не вбиває — процес доробляє фоном, наступна ревізія бере його ✗ без нового прогону (зуб HC_INJECT=envx)', e2b and e2b[0][0] == '✗' and 'пізно' in e2b[0][1]),
               ('(16) EXAM-2 крок 7 (Sol №7): env_check exit 2 без рядка ✗ → ✗ «exit 2», не тиша (зуб HC_INJECT=envx)', bool(e_rc) and e_rc[0][0] == '✗' and 'exit 2' in e_rc[0][1]),
               ('(16) клон лише для читання (.git/lens-readonly) не судиться', env_lines([rro]) == []),
               ('(16) revision: ✗ env_check → розділ «env_check» і печатка «ревізія ✗»', b16 and '— env_check' in t16 and t16.splitlines()[-1].startswith('ревізія ✗'))]
    # QUEUE-1 п.4: суворі (20) · (22) · кандидати — лише записи від 01.01.2027 (зуб HC_INJECT=loose)
    kq = os.path.join(tempfile.mkdtemp(prefix='hc-q4-'), 'lens-governance'); hk4 = os.path.join(kq, 'tools/claude-code/hooks')
    os.makedirs(hk4); os.makedirs(os.path.join(kq, 'kernel'))
    for c in (('init', '-q'), ('config', 'user.email', 't@t'), ('config', 'user.name', 't'), ('checkout', '-q', '-b', 'main')): sh(kq, 'git', *c)
    Qk = os.path.join(kq, 'kernel/Lens_governance_CHERGA.md'); open(Qk, 'w').write('| `OLD-1` | x |\n| `HOOK-7` | x |\n')
    open(os.path.join(hk4, 'HOOK_JOURNAL.md'), 'w').write('| 05.01.2027 | `session_AAAAAAAAAAAAAAAA` | x |\n')
    def kc(msg): sh(kq, 'git', 'add', '-A'); sh(kq, 'git', 'commit', '-qm', msg); return git(kq, 'rev-parse', '--short=8', 'HEAD')
    kc('старе'); open(Qk, 'w').write('| `HOOK-7` | x |\n### К-20 (cand.) · камера\n'); open(os.path.join(kq, 'tools/g.sh'), 'w').write('1'); main4 = kc('код'); sh(kq, 'git', 'update-ref', 'refs/remotes/origin/main', 'HEAD')
    open(os.path.join(kq, 'tools/g.sh'), 'w').write('2'); loc4 = kc('ще не запушено'); open(os.path.join(kq, 'kernel/L.md'), 'w').write('- пункт чек-листа\n'); doc4 = kc('лише .md'); sh(kq, 'git', 'update-ref', 'refs/remotes/origin/main', 'HEAD~2')
    kd4 = lambda l, ses='': (kernel_debt(l, {} if os.environ.get('HC_INJECT') == 'loose' else {1: ses}, [kq]) or ('', ''))[1]
    D = lambda ref: kd4(f'- кандидат у ядро: виправити пропуск {ref}')
    rcases += [('C1: борг «до ядра» рядком списку (`-`, `1.`) без посилання → ✗; «кандидатів нема» — тиша', 'без посилання' in D('') and 'без посилання' in kd4('1. кандидат у ядро') and not kd4('- кандидатів у ядро нема')),
               ('C2: вигаданий `ID` і чужий `sha` → ✗ з назвою', 'нема `QRL-27`' in kd4('| 3 | кандидат у ядро | `QRL-27` |') and 'нема `deadbeef`' in D('`lens-governance@deadbeef`')),
               ('C2: живий, закритий (історія черги), заголовок `К-20` і справжній sha → тиша', not any(D(x) for x in ('`HOOK-7`', '`OLD-1`', '`К-20`', f'`lens-governance@{main4}`'))),
               ('C2: вигаданий sha ядра поруч зі справжнім `ID` → ✗ (Sol, 01.01.2027); sha продукту поруч із `ID` — тиша', 'нема `deadbeef`' in D('`HOOK-7` · `lens-governance@deadbeef`') and not D('`HOOK-7`, у продукті `deadbeef`')),
               ('C3: вказівник на журнал без рядка сесії → ✗; з рядком → тиша', 'рядка цієї сесії' in kd4('- кандидат у ядро — журнал гачків, HOOK_JOURNAL', 'BBBBBBBBBBBBBBBB') and not kd4('- кандидат у ядро — HOOK_JOURNAL', 'AAAAAAAAAAAAAAAA')),
               ('C2–C3 (22): самері з вигаданим sha чи порожнім журналом → ✗; з рядком сесії → тиша', (lambda f: bool(f('- `ui-guard` хибне → `lens-governance@deadbee`', 'A' * 16)) and bool(f('- `ui-guard` хибне — журнал гачків', 'B' * 16)) and not f('- `ui-guard` хибне — журнал гачків', 'A' * 16) and not f(f'- `ui-guard` хибне → `lens-governance@{main4}`', 'A' * 16))
                (lambda l, ses: summary_fault(l, N21, {} if os.environ.get('HC_INJECT') == 'loose' else {1: ses}, [kq])))]
    thin = os.path.join(tempfile.mkdtemp(prefix='hc-q4s-'), 't'); sh(os.path.dirname(thin), 'git', 'clone', '-q', '--depth', '1', 'file://' + kq, thin)
    fake = '- кандидат у ядро `lens-governance@deadbee` `QRL-27`'
    rcases += [('C2: мілка копія ядра поруч із повним не гасить суд; лише мілка — не судимо', bool(ref_gap(fake, '', [kq, thin])) and not ref_gap(fake, '', [thin]))]
    _sid4 = os.environ.pop('CLAUDE_CODE_REMOTE_SESSION_ID', None)
    J = lambda body, d='05.01.2027': fault_gap(f'| {d} | S | `x` | {body} | — |', kq) or ''
    rcases += [('C4: «пропуск» без мітки → ✗; з міткою коміту, `репо@sha`, чек-листом (.md) — тиша; «пропуск 0» — тиша',
                'без мітки' in J('**пропуск Konst:** рамка') and not J(f'пропуск: `ui_lint` → `{main4}`') and not J('пропуск: `ui_lint` → `svitlo-uz@6ee2b97`') and not J('пропуск Konst 0') and not J('**Зайве:** `ui-guard` на приладі без вигляду — пропуск із причиною')
                and 'не міняє коду' in J(f'хибне: `ui_lint` → `{doc4}`') and 'коміт ядра' in J('хибне: `ui_lint` → `svitlo-uz@6ee2b97`')),
               ('C4: рядок до 01.01.2027 з «пропуск» — не червоніє', not J('**пропуск Konst:** рамка', '31.12.2026')),
               ('C5: два названі прилади, мітка в одного → ✗ на другий; обидва з міткою чи згадка в дужках — тиша',
                '`commit-gate`' in J(f'хибне: `ui-guard` → `{main4}`; `commit-gate` — хибне') and '`commit-gate`' in J(f'хибне: `ui-guard` і `commit-gate`; хибне: `ui-guard` → `{main4}`')
                and not J(f'хибне: `ui-guard` → `{main4}` (сприйняв `commit-gate`) · хибне: `commit_files.py` → `{main4}` · `commit-gate` — справжнє') and not J(f'хибне: `ui-guard` → `{main4}` · справжні: `held`, `ctx-watch`')),
               ('C6: коміт не в origin/main → ✗; у main → тиша; старий рядок — тиша', 'origin/main' in J(f'хибне: `ui-guard` → `{loc4}`') and not J(f'хибне: `ui-guard` → `{main4}`') and not J(f'хибне: `ui-guard` → `{loc4}`', '31.12.2026'))]
    _sid4 and os.environ.__setitem__('CLAUDE_CODE_REMOTE_SESSION_ID', _sid4)
    def cand(d, cell):
        f = os.path.join(kq, 'j.md'); open(f, 'w').write(f'## §1\n| {d} | s | `x` | хибне (кандидат) | {cell} |\n## §2\n'); return journal_health(f, datetime.date(2027, 1, 20))[0]
    rcases += [('C10: «чекаємо» в останній комірці нового кандидата → ✗; коміт, `ID`, «свідомо:», «відхилено:» → ні',
                cand('05.01.2027', 'чекаємо') == '✗' and cand('05.01.2027', 'подивимось defaced') == '✗' and cand('05.01.2027', 'чекаємо @deadbeeZ') == '✗' and all(cand('05.01.2027', x) != '✗' for x in ('`abc1234`', 'ядро 1a2b3c4d', '`HOOK-7`', 'свідомо: разове', 'відхилено: не вада'))),
               ('C10: кандидат до 01.01.2027 зі словами — як раніше, не ✗', cand('31.12.2026', 'чекаємо') != '✗' and cand('31.12.2026', '—') == '✗')]
    # дата рядка самері — з git blame: старий коміт і незакомічене
    fl = mk_nl(good_nl); sf4 = 'docs/summary/P_SUMMARY_2026-10-18.md'; os.environ['GIT_COMMITTER_DATE'] = '2026-12-20T10:00:00Z'; sh(fl, 'git', 'commit', '-q', '--amend', '--no-edit', '--date=2026-12-20T10:00:00Z'); del os.environ['GIT_COMMITTER_DATE']
    old4 = fresh_lines(fl, sf4); open(os.path.join(fl, sf4), 'a').write('- кандидат у ядро: новий\n'); new4 = fresh_lines(fl, sf4)
    os.environ['GIT_COMMITTER_DATE'] = '2027-01-05T10:00:00Z'; sh(fl, 'git', 'commit', '-qam', 'x\n\nClaude-Session: https://claude.ai/code/session_NEW4'); del os.environ['GIT_COMMITTER_DATE']
    com4 = fresh_lines(fl, sf4); tx4 = open(os.path.join(fl, sf4), encoding='utf-8').read()
    rcases += [('(20) дата рядка — з blame: старий коміт не судиться суворо, новий рядок — так, із сесією коміту', old4 == {} and list(new4.values()) == [''] and list(com4.values()) == ['NEW4'] and any('(20)' in t for _, t in check_repo(fl)[1]) and not kernel_debt(tx4))]
    # перенесений рядок (Konst 01.01: сторож мусить мовчати на правильному): нове самері бере рядок зі старого — сесія лишається авторова
    cp_ = mk_nl(good_nl); osf = 'docs/summary/P_SUMMARY_2026-10-18.md'; nsf = 'docs/summary/P_SUMMARY_2027-01-06.md'; ln_ = '- кандидат у ядро: прилад звірки екрана й стенда бачить лише перший кадр — HOOK_JOURNAL'
    open(os.path.join(cp_, osf), 'a').write(ln_ + '\n'); os.environ['GIT_COMMITTER_DATE'] = '2027-01-05T10:00:00Z'; sh(cp_, 'git', 'commit', '-qam', 'x\n\nClaude-Session: https://claude.ai/code/session_AUTH')
    open(os.path.join(cp_, osf), 'a').write('кінець\n'); open(os.path.join(cp_, nsf), 'w').write('# нове самері\n' + ln_ + '\n'); sh(cp_, 'git', 'add', '-A'); sh(cp_, 'git', 'commit', '-qm', 'y\n\nClaude-Session: https://claude.ai/code/session_NEXT'); del os.environ['GIT_COMMITTER_DATE']
    mv_ = fresh_lines(cp_, nsf); rcases += [('C3: рядок, перенесений у нове самері, — сесії автора, не тієї, що перенесла', mv_.get(1) == 'NEXT' and mv_.get(2) == 'AUTH')]
    # ядро лише для читання: борг (20) і вада (22) — ⚠ з причиною, не ✗, якого ця сесія закрити не може
    rk4 = mk_nl(good_nl); kk4 = os.path.join(os.path.dirname(rk4), 'lens-governance'); os.makedirs(os.path.join(kk4, 'kernel')); sh(kk4, 'git', 'init', '-q'); open(os.path.join(rk4, osf), 'a').write('- кандидат у ядро: без дому\n- `ui-guard` хибне на рівному місці\n')
    sg4 = lambda: {k: g for g, x in check_repo(rk4)[1] for k in ('(20)', '(22)') if x.startswith(k)}; a4 = sg4(); open(os.path.join(kk4, '.git/lens-readonly'), 'w').write(''); b4 = sg4()
    rcases += [('(20) · (22): ядро лише для читання → ⚠ замість ✗ (Sol, 01.01.2027)', a4 == {'(20)': '✗', '(22)': '✗'} and b4 == {'(20)': '⚠', '(22)': '⚠'})]
    # QUEUE-1 п.3: черга ядра в ревізії сесії продукту — ядро поруч (як /home/user/lens-governance: є sessions/ і env_check), коміти сесії лише в продукті
    pq = mk_nl(good_nl); dq = os.path.dirname(pq); cq_ = os.path.join(dq, 'lens-governance')
    for x in ('kernel', 'sessions/Lens_gov', 'tools'): os.makedirs(os.path.join(cq_, x))
    open(os.path.join(cq_, 'kernel/Lens_governance_CHERGA.md'), 'w').write("рух: обов'язковий\n## Відкрите\n| `Z-9` | без стану | 01.01.2027 | y |\n")
    open(os.path.join(cq_, 'tools/env_check.sh'), 'w').write(f'python3 "{os.path.join(os.path.dirname(os.path.abspath(__file__)), "deadlines.py")}" check . || exit 1\n')
    sh(cq_, 'git', 'init', '-q'); sh(cq_, 'git', 'add', '-A'); sh(cq_, 'git', '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'ядро\n\nClaude-Session: https://claude.ai/code/session_OLD')
    os.environ.pop('HC_CORE'); os.environ['LENS_REV_MARK'] = os.path.join(tf, 'revcq'); tq, bq = revision(dq); lq = [l for l in tq.splitlines() if 'черга стоїть: `Z-9`' in l]
    open(os.path.join(cq_, '.git/lens-readonly'), 'w').write(''); tro, _ = revision(dq); lro = [l for l in tro.splitlines() if 'черга стоїть: `Z-9`' in l]
    os.environ['HC_CORE'] = '0'; toff, _ = revision(dq)
    rcases += [('QUEUE-1: черга ядра стоїть → ✗ у ревізії продукту, один раз, не «чуже»; печатка ✗ (зуб HC_INJECT=corequeue)', bq and len(lq) == 1 and lq[0].startswith('  ✗ ') and tq.splitlines()[-1].startswith('ревізія ✗')),
               ('QUEUE-1: ядро лише для читання → ⚠ з причиною, не ✗', len(lro) == 1 and lro[0].startswith('  ⚠ ') and 'лише для читання' in lro[0]),
               ('QUEUE-1: HC_CORE=0 → чергу ядра не судимо', 'Z-9' not in toff)]
    # (17) REV-6: якорі «Свідомо лишено» — живий ✓ · мертва фраза ⚠ · нема файла ⚠ · без якоря ⚠ · нема розділу — тиша; сам не видаляє
    rk = tempfile.mkdtemp(prefix='hc-kept-'); os.makedirs(os.path.join(rk, 'lens')); open(os.path.join(rk, 'lens/B.md'), 'w').write('Умова   порядку\nвиконана; ««так» на Б» дано\n')
    def kp(items, own=''):
        t = '## §0\n' + own + '\n**Свідомо лишено (іспит не піднімає)** — формат\n' + ''.join(f'- {x}\n' for x in items) + '\n## §1\n'; L = []; kept(rk, 's.md', t, L); return L, t
    open(os.path.join(rk, 's.md'), 'w').write('x')
    k_live, _ = kp(['порядок · `lens/B.md` «Умова порядку виконана» · чому · 21.11.2026', 'лапки · `lens/B.md` ««так» на Б» · чому · 21.11.2026',
                    '`x.webp` · `y.webp` «v8» · `lens/B.md` «дано» · «що» схоже на якір · 21.11.2026'])
    k_dead, _ = kp(['порядок · `lens/B.md` «фрази вже нема» · чому · 21.11.2026'])
    k_file, _ = kp(['порядок · `lens/Gone.md` «будь-що» · чому · 21.11.2026'])
    k_bare, _ = kp(['пункт без якоря · чому · 21.11.2026'])
    k_self, t_self = kp(['стан · `s.md` «лише в розділі» · пункт знаходить сам себе — не живий · 21.11.2026'])
    k_own, _ = kp(['стан · `s.md` «живе в §0» · чому · 21.11.2026'], own='1. живе в §0')
    k_none = []; kept(rk, 's.md', '## §0\n- щось\n', k_none)
    rcases += [('(17) REV-6: живі якорі (пробіли й перенос — байдуже, вкладені «», «що» схоже на якір) → ✓ «3 живих · 0 мертвих»', k_live == [('✓', 'свідомо лишено: 3 живих · 0 мертвих')]),
               ('(17) мертва фраза → ⚠ «1 мертвих», рядок пункту лишився (сам не видаляє)', k_dead and k_dead[0][0] == '⚠' and '0 живих · 1 мертвих' in k_dead[0][1]),
               ('(17) нема файла → ⚠ «файла нема»', k_file and k_file[0][0] == '⚠' and 'файла нема' in k_file[0][1]),
               ('(17) пункт без якоря → ⚠ «без якоря»', k_bare and k_bare[0][0] == '⚠' and '1 без якоря' in k_bare[0][1]),
               ('(17) якір у самому самері — лише поза розділом: сам себе не живить → ⚠; є в §0 → ✓', k_self and k_self[0][0] == '⚠' and k_own and k_own[0][0] == '✓'),
               ('(17) нема розділу → тиша', k_none == [])]
    # (18) BR-1: влита гілка → ⚠ з sha; гілка з власним комітом, main і поточна — тиша
    ob = tempfile.mkdtemp(prefix='hc-br-'); org = os.path.join(ob, 'o.git'); wk = os.path.join(ob, 'w')
    sh(ob, 'git', 'init', '-q', '--bare', org); sh(ob, 'git', 'clone', '-q', org, wk)
    for c in (('config', 'user.email', 't@t'), ('config', 'user.name', 't'), ('checkout', '-q', '-b', 'main')): sh(wk, 'git', *c)
    open(os.path.join(wk, 'a'), 'w').write('1'); sh(wk, 'git', 'add', '-A'); os.environ['GIT_COMMITTER_DATE'] = '2026-11-01T10:00:00Z'; sh(wk, 'git', 'commit', '-qm', 'a'); os.environ.pop('GIT_COMMITTER_DATE')
    sh(wk, 'git', 'push', '-q', 'origin', 'main'); sh(wk, 'git', 'push', '-q', 'origin', 'main:old-merged'); sh(wk, 'git', 'push', '-q', 'origin', 'main:bot-data')
    os.makedirs(os.path.join(wk, '.github/workflows')); open(os.path.join(wk, '.github/workflows/b.yml'), 'w').write('run: git push --force origin bot-data\n# not-old-merged\n'); sh(wk, 'git', 'add', '-A')
    open(os.path.join(wk, 'a'), 'w').write('1b'); sh(wk, 'git', 'commit', '-qam', 'a2'); sh(wk, 'git', 'push', '-q', 'origin', 'main'); sh(wk, 'git', 'push', '-q', 'origin', 'main:live-sess')
    sh(wk, 'git', 'commit', '-q', '--allow-empty', '-m', 'a3'); sh(wk, 'git', 'push', '-q', 'origin', 'main', 'main:fresh')
    sh(wk, 'git', 'checkout', '-q', '-b', 'own'); open(os.path.join(wk, 'b'), 'w').write('2'); sh(wk, 'git', 'add', '-A'); sh(wk, 'git', 'commit', '-qm', 'b'); sh(wk, 'git', 'push', '-q', 'origin', 'own')
    sh(wk, 'git', 'checkout', '-q', '-b', 'sess', 'main'); sh(wk, 'git', 'push', '-q', 'origin', 'sess'); sh(wk, 'git', 'fetch', '-q', 'origin')
    mb = merged_branches(wk); bl = branch_lines([wk])
    rcases += [('(18) BR-1: влита гілка → лише вона (з власним комітом, main, поточна, свіжа ≡ main, жива < 2 діб і робоча гілка бота з workflows — ні)', [n for n, _ in mb] == ['old-merged']),
               ('(18) рядок ⚠ несе гілку, sha і дію конектора', bool(bl) and bl[0][0] == '⚠' and 'old-merged' in bl[0][1] and 'gh_branch delete' in bl[0][1])]
    # REV-7 Д5б · Ш: ⚠ ревізії через реєстр власників; гачки в tally
    import datetime as _dt
    Rr = lambda key, own, a='01.12.2026', b='20.12.2026': {'rx': re.compile(key), 'key': key, 'owner': own, 'since': _dt.date(*map(int, reversed(a.split('.')))), 'until': _dt.date(*map(int, reversed(b.split('.'))))}
    T6 = _dt.date(2026, 12, 6); W = 'кандидат у бриф — пункт тягнеться ≥ 2 сесії: GAL-1 (13 самері)'
    o1 = warn_own('/x/P', W, [Rr('кандидат у бриф', 'ⓘ брифи — після GAL-1')], set(), T6)
    o2 = warn_own('/x/P', W, [Rr('кандидат у бриф', '`ROT-1` — сесія P')], {'ROT-1'}, T6)
    o3 = warn_own('/x/P', W, [], set(), T6)
    rcases += [('REV-7 Д5б: ⚠ ревізії з ⓘ-рядком реєстру → ⓘ «прийнято» (зуб HC_INJECT=own)', o1[0] == 'ⓘ' and 'прийнято' in o1[1]),
               ('REV-7 Д5б: власник `ID` відкритий → ⚠ «→ `ROT-1` (до 20.12)»; без власника → ⚠ з позначкою, не ✗', o2 == ('⚠', W + ' → `ROT-1` (до 20.12)') and o3[0] == '⚠' and 'без власника' in o3[1])]
    tj = os.path.join(tf, 'tally.md'); open(tj, 'w').write('| 06.12 | P S1 | `route-remind` 2 · `held` 1 | **хибне 1** | x |\n')
    tg2 = journal_tally([tj])
    rcases += [('REV-7 Ш: tally — route-remind і held мають свій рядок, не «інше»', 'route-remind' in tg2 and 'інше' not in tg2)]
    # REV-7 Д3б (21): 💡 без сліду й слова Konst без коміту — лічильники ⓘ «не перевірено»
    def jl(rows):
        f = os.path.join(tf, f'id{len(rows)}{abs(hash(str(rows))) % 9999}.jsonl'); open(f, 'w').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in rows)); return f
    Uq = lambda s: {'type': 'user', 'message': {'content': s}}; At = lambda s: {'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': s}]}}
    Ac = {'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': 'Bash', 'input': {'command': 'git commit -qm x'}}]}}
    rep_i = At('Зроблено X.\n\n**💡 Пропоную**\n- **Кеш шрифтів у воркері** — менше запитів.\n\nпам\'ять: abc')
    d1 = ideas_trace([], jl([Uq('старт'), rep_i, Uq('а що з тестами?')]), '')
    d2 = ideas_trace([], jl([Uq('старт'), rep_i, Uq('а що з тестами?')]), '💡 чекає вироку: кеш шрифтів у воркері — менше запитів')
    d3 = ideas_trace([], jl([Uq('старт'), At('**💡 Пропоную:** ідей нема.'), Uq('а що з тестами?')]), '')
    d4 = ideas_trace([], jl([Uq('старт'), At('ok'), Uq('так, роби'), At('зроблю')]), '')
    d5 = ideas_trace([], jl([Uq('старт'), At('ok'), Uq('так, роби'), Ac]), '')
    Ac2 = lambda cmd: {'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': 'Bash', 'input': {'command': cmd}}]}}
    kw12 = Uq('так, роби: панель відкривається за сто мілісекунд на телефоні')
    d6 = ideas_trace([], jl([Uq('старт'), At('ok'), kw12, Ac2('git commit -qm "шрифт: кеш у воркері"')]), '')
    d7 = ideas_trace([], jl([Uq('старт'), At('ok'), kw12, Ac2('git commit -qm "панель відкривається за сто мілісекунд — слово Konst"')]), '')
    rcases += [('EXAM-2 крок 12: слово Konst зі змістом + коміт ІНШОЇ правки в тому ж ході → ⓘ слів 1; коміт зі шматком слова → ✓ (зуб HC_INJECT=wordcom)',
                bool(d6) and 'без коміту в тому ж ході 1' in d6[1] and bool(d7) and d7[0] == '✓')]
    rcases += [('REV-7 Д3б: 💡 без відповіді й без сліду в самері → ⓘ «не перевірено» 1 (зуб HC_INJECT=ideas)', bool(d1) and d1[0] == 'ⓘ' and 'не перевірено' in d1[1] and '💡 без сліду 1' in d1[1]),
               ('REV-7 Д3б: та сама 💡 є в самері → ✓; «ідей нема» → ✓', bool(d2) and d2[0] == '✓' and bool(d3) and d3[0] == '✓'),
               ('REV-7 Д3б: «так, роби» без коміту в ході → ⓘ слів 1; з комітом → ✓', bool(d4) and 'без коміту в тому ж ході 1' in d4[1] and bool(d5) and d5[0] == '✓')]
    # REV-7 Д7 · Д9: лог гачків загинув → «не перевірено»; обрізаний клон → ⓘ «не перевірено», повний — тиша
    sw = tempfile.mkdtemp(prefix='hc-shal-'); so = os.path.join(sw, 'o'); os.makedirs(so)
    for c in (('init', '-q'), ('config', 'user.email', 't@t'), ('config', 'user.name', 't')): sh(so, 'git', *c)
    for i in range(3): open(os.path.join(so, 'a'), 'w').write(str(i)); sh(so, 'git', 'add', '-A'); sh(so, 'git', 'commit', '-qm', f'c{i}')
    sh(sw, 'git', 'clone', '-q', '--depth', '1', 'file://' + so, os.path.join(sw, 's'))
    hl = hooklog_missing('/tmp/lens-hooks-none.tsv'); s_sh, s_full = shallow_line(os.path.join(sw, 's')), shallow_line(so)
    rcases += [('REV-7 Д7: логу гачків нема → ⓘ «не перевірено» (лічиться в печатці; зуб HC_INJECT=hlog)', hl[0] == 'ⓘ' and 'не перевірено' in hl[1]),
               ('REV-7 Д9: обрізаний клон → ⓘ «не перевірено» з вікном 1 коміт (зуб HC_INJECT=shallow); повний клон — тиша', bool(s_sh) and 'не перевірено' in s_sh[1] and 'вікні 1 ' in s_sh[1] and s_full is None)]
    # (22) стенд, старіший за найновіший, у §0 і в заголовку «чекає»; історія й свіжий — тиша
    st_r = mk(good, {'docs/K.md': '# K\n## Стан `fit_v30` — чекає вибору\nтекст `fit_v29`\n', 'docs/H.md': '# H\n## Вирок на `fit_v30`\n'})
    z = lambda t: stale_stand(st_r, 'sessions/P_session_summary_X.md', t)
    a1, a2 = z('дивиться `fit_v31`\n| UI-6 | стенд `fit_v30` | вибір «Автор» |\n✅ `fit_v24` прийнято\n'), z('дивиться `fit_v30`; `konst_fit_v26.md`; ✅ `fit_v24` прийнято\n')
    rcases += [('(22) §0 і заголовок «чекає» називають `fit_v30`, а видано `fit_v31` → ⚠ з обома місцями; історія — ні (зуб HC_INJECT=stand)', bool(a1) and a1[0] == '⚠' and a1[1].count('fit_v30, а є') == 2 and 'fit_v24' not in a1[1]),
               ('(22) стенд найновіший, старий лише «прийнято» чи в назві файла → тиша; стендів нема → тиша', a2 is None and z('далі код') is None)]
    os.environ.pop('LENS_REV_MARK'); os.environ.pop('LENS_EXAM_MARK', None)
    for name, ok in rcases:
        print(('✓' if ok else '✗') + ' ' + name); bad += not ok
    total = len(cases) + len(jcases) + len(hcases) + len(tcases) + len(rcases)
    print(f'selftest: {total - bad}/{total}')
    return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__ or 'handoff_check.py <тека репо> … | selftest'); sys.exit(2)
    if a[0] == 'journal':   # рядок для env_check ядра: ріст журналу гачків щостарту
        g, t = journal_health(JPATH if len(a) < 2 else a[1]); print((g + ' ' if g == '⚠' else '') + t); sys.exit(0)
    if a[0] == 'tally':   # лічильники §0 журналу гачків з усіх рядків (живий §1 + journal/)
        jp = JPATH if len(a) < 2 else a[1]; ps = [jp] + sorted(glob.glob(os.path.join(os.path.dirname(jp), 'journal', '*.md')))
        t = journal_tally(ps); print('| перевірка | ' + ' | '.join(c for c, _, _ in T_COLS) + ' | точність |')
        prec = lambda r: f"{100 * r['справжніх'] // (r['справжніх'] + r['хибних'])} %" if r['справжніх'] + r['хибних'] else '—'   # справжні / (справжні + хибні) — на правило
        for k in sorted(t, key=lambda k: (k == 'інше', k)): print(f'| `{k}` | ' + ' | '.join(str(t[k][c]) for c, _, _ in T_COLS) + f' | {prec(t[k])} |')
        sys.exit(0)
    if a[0] == 'revision':   # REV-1: ревізія агента = ревізія Konst — той самий прохід, що й на слово «ревізія»
        if '--table' in a:   # REV-4 (в): заготовка таблиці ревізії з git log сесії
            print(rev_table(session_repos(next((x for x in a[1:] if x != '--table'), '/home/user')))); sys.exit(0)
        t, b = revision(a[1] if len(a) > 1 else '/home/user'); print(t or 'репо сесії не знайдено'); sys.exit(1 if b else 0)
    if a[0] == 'done':   # REV-8 латка 1: для precompact_guard · REV-2 — «ревізію завершено» (печатка ✓ на HEAD + іспит + push)
        ok, why = done(session_repos(a[1] if len(a) > 1 else '/home/user')); print(why); sys.exit(0 if ok else 1)
    if a[0] == 'gate':   # REV-1: для hooks/precompact_guard.sh — лише ✗
        x = gate(a[1] if len(a) > 1 else '/home/user'); print('\n'.join(x)); sys.exit(1 if x else 0)
    sys.exit(selftest() if a[0] == 'selftest' else report(a))
