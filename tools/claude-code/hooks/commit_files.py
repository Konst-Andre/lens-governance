#!/usr/bin/env python3
# живе доки: коміти в репо Konst робить агент Claude Code (гачок коміту commit-gate.sh, HOOK-2 п.«нові файли»; QR CC-12, 14.10.2026, «так» Konst).
"""Сторож файлів коміту — що коміт ВНЕСЕ, перевіряється до запуску команди.

Подія: QR CC-12 — `sed` записав у корінь файл з `|` в імені, `git add -A && git commit` поніс його в main.
Гейт коміту бачить стан ДО команди, тож файл, ще не доданий у git, він не бачив. Тут дивимось і на те,
що додасть `git add -A` / `.` / `--all` / `-u` тієї ж команди.

Що ловить (кожне — ✗, коміт зупинено; решта — тиша):
  1. ім'я, яке Windows не створить: <>:"|?* і керівні символи, пробіл/крапка в кінці, CON PRN AUX NUL COM1–9 LPT1–9 (і COM¹–³ LPT¹–³), «\»
     (клон на Windows ламається; pre-commit-hooks `check-illegal-windows-names`)
  2. новий файл у КОРЕНІ репо, не названий явно в `git add <ім'я>` тієї ж команди (законні нові файли в корені —
     0 за видиму історію QR і ядра; явна назва = свідомий намір, тоді тиша)
  3. новий файл більший за 1 МБ, не названий явно (`check-added-large-files`; репо — не склад)
  4. приватний ключ у вмісті (`detect-private-key`) і файл-секрет за іменем: .env · .dev.vars (wrangler) · id_rsa · *.pem/*.key · credentials.json
     (вміст — pre-commit-hooks `detect-private-key`, github.com/pre-commit/pre-commit-hooks, 25.11.2026; імена — свій перелік: aitmpl.com/blog/secure-git-workflow,
     на яку посилались 14.10, плагіна «spac» і імен файлів не має — лише шаблони токенів провайдерів, перевірено 25.11.2026; секрети — ніколи в репо)
  5. мітки конфлікту злиття `<<<<<<< ` / `>>>>>>> ` на початку рядка (`check-merge-conflict`; у main пишуть кілька агентів)
  6. зламаний синтаксис `.json` / `.toml` (`check-json` · `check-toml`; `wrangler.toml` і `manifest.json` ламають деплой)
  7. два шляхи, що різняться лише регістром (`check-case-conflict`; Windows і Mac їх не розрізнять)
  8. зламаний синтаксис змінених скриптів — `.sh`: `bash -n` (+ `shellcheck -S error`, якщо встановлено); `.py`: компіляція
     (`check-ast`). Подія: Routes S1 22.10.2026 — вставка після `;;` зламала диспетчер гачків `lens-hooks.sh`, а з ним — усі гачки
     всіх сесій; спіймано живим прогоном, не гейтом. Лише змінені файли — як у pre-commit (дешево, ~0,1 с на файл).
     `bash -n` лише розбирає (не бачить семантики) — тому shellcheck, де є; його нема — тиша, не ✗.
  9. новий прилад (`tools/` · `.claude/` · `.github/workflows/`: .py .sh .js .mjs .cjs .ts; не `archive/`) без рядка в карті репо —
     ім'я без розширення має бути в `docs/REPO_LAYOUT.md` (або `REPO_LAYOUT.md` · ядро: `tools/claude-code/CLAUDE_CODE.md` · `kernel/Lens_REPO_LAYOUT.md`)
     чи в .md поруч із приладом (`tools/tester/TESTER.md`); у продукті ще й рядок «ядро: …» у повідомленні коміту — кандидат для інших продуктів
     (→ реєстр «Прилади продуктів» у `tools/claude-code/CLAUDE_CODE.md` ядра) чи ні й чому. Подія: AE S104 24.10.2026 — Konst: «втомився нагадувати:
     інструмент, який створюється, повинен одразу мати мітки по документах, щоб наступна сесія про нього знала, і інші продукти теж».
     Практика: перевірка в коміті за шляхом нового файлу (`git diff --cached --diff-filter=A`) → потрібний документ у тому ж коміті
     (ledgerline-docs «documentation types and rules», 24.10.2026); Danger у CI не беремо — комітить агент, ловити треба до коміту.
     «ядро: кандидат» — рядок у реєстрі ядра вже має бути, коли клон ядра поруч (../lens-governance · /tmp/lens-governance · LENS_KERNEL_DIR); нема клону — не судимо.
  10. змінено ШАПКУ наявного приладу (ті самі теки й розширення, що п. 9): рядок-назва (перший рядок шапки) або «Запуск:» / «Usage» / «Вихід:» / «живе доки»
     у шапці — провідному коментарі чи docstring після шебанга, ≤ 150 рядків (до 25.11 — «перші 40 рядків» за початком шматка диффа: довгу
     шапку, як у цього файла, не бачив, а «Usage» у тілі на рядку 41+ давав хибне ✗; аудит 24.11) — а карта репо (та сама, що п. 9, або .md поруч) у цей коміт не потрапила → ✗: опис у карті відстає
     від приладу. Правка тіла без шапки — тиша (шапку міняють, коли міняється що міряє чи як кликати). Подія: AE S104 — описи змінених приладів
     двічі за сесію правились руками. Практика: перевірка за диффом рядків використання → документ у тому ж коміті (borghei «doc-drift-detector»,
     bjornmelin «docs-align», 24.10.2026); хмарні ШІ-сервіси звірки (DriftGuard) не беремо — потрібна локальна перевірка до коміту.
  11. нова копія між щосесійними файлами (doc_health M13) у зміненому CLAUDE.md · профілі · шаблоні · rules/*.md (AE S142).
  12. нова копія в ДОДАНИХ рядках будь-якого .md репо, крім знімків і журналів (doc_health M14 — копія щосесійного шару ·
     M15 — дубль іншого документа; AE S143). Старий борг файла не блокує; свідомий виняток — <!-- copy-ok: причина --> у рядку.
  19. нова мертва адреса `Репо:шлях` у .md (EquipLens S89) → ✗ з новою адресою; стара — ⓘ старту, ліки doc_health.py links --fix (M26).
  16. документи репо (REV-7 Г3): doc_health ⚠ без власника (warn_owner filter) → ✗ — те, що env_check дасть exit 1 на старті.
  13. «храповик» розділів (AE S156, 💡 Konst «приймаю з підсиленням»): коміт, що ЗБІЛЬШУЄ розділ .md, уже більший за 16 КБ (doc_health M3 —
     та сама мірка `m3_sections`), або вносить новий такий розділ → ✗; зменшити чи не чіпати — тиша. Подія: 11 розділів > 16 КБ в AE висіли з S147 —
     M3 лише ⚠ на старті, а «Коротко» брифів дописувались далі (AE-AI §0: 16 → 19 КБ за S155). Практика — ratchet: старий борг дозволено, ріст —
     ні, поріг лише опускається (Notion «ratcheting system», Flutter Quality Ratchet, ratchets DESIGN.md — 19.11.2026). Свідомий виняток —
     <!-- ratchet-ok: причина --> у доданих рядках (як copy-ok).
  14. «храповик старту» (EquipLens S41, 22.11.2026; Konst: «повинно було так і працювати… щоб більше не повторювалося»): п.13 свідомо не міряє файли,
     що читаються ЦІЛКОМ (самері, черга, журнал гачків — doc_health M2 / J_KB), а свого храповика в них не було → самері S40 виросло 30 → 132 КБ
     за ≈100 комітів, і кожен пройшов (M2 — лише ⚠ на старті). Тепер: коміт, що ЗБІЛЬШУЄ самері (`sessions/*summary*`, `docs/summary/`) чи чергу
     (`*CHERGA.md`) понад 25 КБ або журнал гачків понад 24 КБ → ✗ з ліками: самері — нове `S<N+1>` (§0 лише відкрите), старе — в архів;
     черга — прополка; журнал ядра — `tools/claude-code/journal_rotate.py` (інший `HOOK_JOURNAL.md` — закриті рядки в архів руками: ротатор знає лише журнал ядра). Зменшити — тиша; свідомо — <!-- ratchet-ok: причина -->.
  14б. «історію самері не стискають» (EquipLens S75, 12.12.2026; Konst: «чому ти не створиш нове самері?»): самері > 22 КБ і рядок §1 з HEAD
     коротшає на ≥ 20 байт → ✗ з ліками п.14 (нове S<N+1>); п.14 мовчав, бо розмір не ріс. Свідомо — <!-- ratchet-ok: причина -->.
  15б. те саме для самері ядра (`sessions/Lens_gov/…_<ТЕМА>_<ДДММ>.md`, без S<N>; START-1, EquipLens S75 12.12.2026): дописувати — лише самері ядра,
     яке народила ця сесія (трейлер коміту народження); інакше ✗ «нове самері ядра» / «запис — у самері свого репо». Свідомо — <!-- sess-ok: причина -->.
  15. «нова сесія — нове самері» (`SESS-1`, EquipLens S45 25.11.2026; Konst: «я не казав продовжувати S44… як правильно?»): коміт, що чіпає самері
     `sessions/<P>_session_summary_S<N>_*.md`, — найновіше живе самері має бути додане цим комітом або комітом із трейлером `Claude-Session:` ЦІЄЇ
     сесії (ключ — `CLAUDE_CODE_REMOTE_SESSION_ID` без `cse_` ≡ трейлер без `session_`; нема ключа — тиша). Подія: стартове «Продовження S44» —
     нова сесія 4 коміти дописувала в чуже самері (S44 почала `…DxDy`, писала `…E29`). Не контейнер: VM перезапускається й посеред розмови
     (замір 25.11: старт VM 22:22 при тій самій сесії). Свідомо — `<!-- sess-ok: причина -->` у найновішому самері.
  17. «дроби, не стискай» (Konst QR CC-28, 22.12.2026: «якщо так кожен агент буде щось намагатися в ньому стискати, щоб помістити свій коментар, то ми
     втратимо взагалі сутність цього розділу») — суд у `commitmsg` (бачить і індекс, і причину): (а) розділ ≥ 85 % стелі M3 (чи щосесійний файл
     ≥ 85 % M1), у ньому наявні рядки вкорочено на ≥ 60 знаків І дописано нове → ✗; (б) з ПРАВЛЕНОГО рядка зникла цитата «…» зі словом Konst,
     якої нема ніде в репо → ✗ (рядок прибрано цілком — закрите, тиша). Свідомо — рядок «стиснено: <що пішло й чому>» у повідомленні коміту.
     Замір 22.12 (з 15.11): під стелею так зрізали 23 рази, ≈ 11 тис. знаків — і п. 13 сам радив «спершу стисни». Світ: «context collapse» —
     переписування контексту моделлю стирає деталі, ліки — додавати й уточнювати шматками (ACE, arxiv.org/abs/2510.04618, ICLR 2026, 22.12.2026).
  18. «рецепт складає іспит» (Konst 22.12.2026: «чи стереже його хтось в плані виконання?»; EquipLens S89) — суд у `commitmsg`: у томах кукбуку
     (а) НОВИЙ рецепт `A/B/T<N>` без рядка «Іспит рецепту: ДД.ММ.РРРР» → ✗; (б) наявний переписано суттєво (нових фраз ≥ 30 % і ≥ 60), а рядок
     іспиту той самий чи його нема → ✗. Доти правило стерегло лише ⚠ старту (`cookbook_check` п. 7): коміт проходив, а переписаний рецепт
     не бачив ніхто. Свідомо — рядок «іспит: <чому ні>» у повідомленні коміту. Іспит читає файл з диска — коміт перед ним не потрібен.
     (в) RECIPE-1 крок 5: такий новий чи переписаний рецепт без частини «Брати» або «Приклад, не копіювати» («нема — чому» теж відповідь) → ✗.
  20. «щосесійний файл — лише те, що змінює дії» (Konst QR CC-30, 23.12.2026: «Якого хріна воно туди взагалі попало? Ми ж будували навколо цього
     якісь там інструменти… чи побудували з дірками») — суд у `commitmsg`: додане в CLAUDE.md · профіль · шаблон · rules/ без paths: читає дешева модель
     (`always_judge.py`, ≈ $0.003, 5–10 с): переказ загальнішого файла (п. 11 бачить лише дослівне), історія рішення, лічба, що відстане → ✗ з цитатою.
     Модель недоступна → ⓘ, коміт іде. Свідомо — рядок «щосесійне: лишаю … — чому» у повідомленні коміту.
  21. ресурс без джерела (ASSET-1, QR CC-34 25.12.2026; Konst: «ти міг би просто зіпсувати мою роботу» — агент стиснув чужі марки й не сказав): нова
     картинка, шрифт, звук, документ або вшите base64, якого нема ні в HEAD, ні в `tools/asset_sources.json` → рядок від `asset_same.py staged()`;
     лише в pre-commit (індекс). До дати SHADOW приладу — ⚠, коміт іде (тінь); з неї — ✗. Ліки — одна команда `asset_same.py add` (у рядку).
  22. «новий рецепт знає сусідів» (Konst 25.12.2026: К-18 записано без слова про A130 і A140) — суд у `commitmsg`: новий запис томів чи лотка без рядка
     «**Звірено з рецептами:** `A130` — чим інше» (рецепт, що вже був, і хоч кілька слів) або «нема — шукав: слова» → ✗. Чи сусід доречний, машина не
     судить — друкує ⓘ зі схожими, яких не названо (`cookbook_check.py find`, Haiku). Не бачить: `--amend`, що прибирає рядок (HEAD — той самий коміт).
  23. «рецепт із готовим кодом доводиться збіркою» (Konst 25.12.2026: «якщо б вона його прочитала би, то зайшла би в тупік»; A140) — суд у `commitmsg`:
     змінений чи новий рецепт томів, що пропонує взяти готовий код продукту, без чинної печатки `cookbook_build.py run` (текст ≡ · тест ≡)
     або без сліпої збірки ✓ (`blind`) на цьому ж тексті й тесті (Konst 02.01.2027: «дефолтом… в тій же сесії») → ✗. Свідомо —
     рядок «збірка: <чому ні>» у повідомленні коміту. Рецепт, що вже пропонував код без тесту: дрібна правка — тиша
     (борг показує ⚠ старту), переписано чи вирізано за порогом п. 18 → ✗. Злиття не судить (як решта п. 17–23): розбіжність скаже старт.
     Змінено лише тест — коміт іде, старт каже «на старішому тесті, повтори».
Не беремо з pre-commit-hooks: пробіли й кінці файлів (шум у диффах даних), no-commit-to-branch (ми свідомо комітимо в main),
submodules (їх нема).

  python3 commit_files.py selftest   — тимчасове репо: кожен випадок має дати свій ✗, чиста команда — тишу
  python3 commit_files.py install <репо>    — git pre-commit (REV-7 Д2, EquipLens S62): той самий сторож по ІНДЕКСУ, після `git add` і правок
                                             тієї ж команди («правка && git commit» обходили гачок Claude Code, що бачить стан до команди —
                                             журнал гачків ріс 10+ комітів повз храповик п.14); ставить диспетчер на старті сесії
  python3 commit_files.py commitmsg <файл>  — REV-7 Д8: git commit-msg — у хмарній сесії без трейлера `Claude-Session:` → ✗ (ставить той самий install)
  python3 commit_files.py precommit <репо>  — сам суд (кличе git); у pre-commit п.2 · п.3 «назвав явно» і п.9 «ядро: …» не судяться (індекс
                                             уже зібрано, повідомлення не видно) — їх тримає гачок до команди
  HOOK_INJECT=1 … selftest           — сторож вимкнено → selftest червоніє (зуби)
"""
import os, re, subprocess, sys, json

WIN_BAD = re.compile(r'[<>:"|?*\\\x00-\x1f]')   # + «\» (learn.microsoft.com naming-a-file, 24.11.2026)
WIN_RESERVED = re.compile(r'^(con|prn|aux|nul|com[1-9¹²³]|lpt[1-9¹²³])(\..*)?$', re.I)
BIG = 1024 * 1024
KEY = re.compile(rb'-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY')
SECRET_NAME = re.compile(r'(^|/)(\.env(\..*)?|\.dev\.vars|id_(rsa|ed25519|ecdsa)[^/]*|[^/]*\.(pem|p12|pfx|key)|credentials\.json)$', re.I)
CONFLICT = re.compile(rb'^(?:<{7} |>{7} )', re.M)
SHELLCHECK = next((x for x in (os.environ.get('SHELLCHECK_BIN', ''), '/usr/bin/shellcheck', '/usr/local/bin/shellcheck') if x and os.path.isfile(x)), None)


def git(top, *a):
    r = subprocess.run(['git', '-C', top, *a], capture_output=True)
    return r.stdout.decode('utf-8', 'surrogateescape')


def zlist(top, *a):
    return [x for x in git(top, a[0], '-z', *a[1:]).split('\0') if x]   # -z одразу за підкомандою: після `--` git прочитав би його як шлях


def add_args(cmd):
    """Що команда додає: (усе? , явно названі шляхи)."""
    every, named = False, set()
    for seg in re.split(r'&&|\|\||;|\n', cmd):
        m = re.search(r'\bgit\s+(?:-C\s+\S+\s+)?add\b(.*)', seg)
        if not m:
            continue
        for tok in re.findall(r'"[^"]*"|\'[^\']*\'|\S+', m.group(1)):
            t = tok.strip('"\'')
            if t in ('-A', '--all', '.', '-u', '--update', ':/'):
                every = True
            elif not t.startswith('-'):
                named.add(t.rstrip('/'))
    if re.search(r'\bgit\b[^\n;&|]*\bcommit\b[^\n;&|]*\s(?:-[a-zA-Z]*a[a-zA-Z]*|--all)\b', cmd):   # git commit -a / -am / --all (не --amend; --all — аудит 24.11)
        every = True
    return every, named


HEAD_MAX = 150
JOURNAL = 'tools/claude-code/hooks/HOOK_JOURNAL.md'


def head_zone(text):
    """Шапка приладу (п. 10): провідний коментар чи docstring після шебанга → (рядки-назви, перший, останній); ≤ HEAD_MAX рядків."""
    ls = text.split('\n'); j = 1 if ls and ls[0].startswith('#!') else 0
    names, first, last = set(), None, 0
    while j < min(len(ls), HEAD_MAX):
        s = ls[j].lstrip()
        q = s[:3] if s.startswith(('"""', "'''")) else '*/' if s.startswith('/*') and '*/' not in s else None
        if q:   # блок: docstring чи /* … */ — до закриття
            k = j if q != '*/' and s.count(q) >= 2 else next((x for x in range(j + 1, len(ls)) if q in ls[x]), len(ls) - 1)
            names.add(j + 1); first = first or j + 1; last = k + 1; j = k + 1; continue
        if s.startswith(('#', '//', '/*', '*')):
            if first is None: names.add(j + 1)
            first = first or j + 1; last = j + 1
        elif s:
            break
        j += 1
    return names, first or 0, min(last, HEAD_MAX)


TOOL_RE = re.compile(r'^(tools|\.claude|\.github/workflows)/.+\.(py|sh|js|mjs|cjs|ts)$')
MAPS = ('docs/REPO_LAYOUT.md', 'REPO_LAYOUT.md', 'tools/claude-code/CLAUDE_CODE.md', 'kernel/Lens_REPO_LAYOUT.md')


PRE = '\x00precommit'   # REV-7 Д2: git pre-commit — індекс уже зібрано, команди й повідомлення не видно

def message_file(top, cmd):
    """Текст повідомлення з `git commit -F <файл>` / `--file=<файл>`; `-` (heredoc) уже в самій команді."""
    m = re.search(r'\bcommit\b[^\n;|&]*?\s(?:-\w*F\s*|--file[=\s]\s*)["\']?([^\s"\'<]+)', cmd)
    if not m or m.group(1) == '-': return ''
    try:
        with open(os.path.join(top, os.path.expanduser(m.group(1))), encoding='utf-8') as h: return '\n' + h.read(20000)
    except (OSError, UnicodeDecodeError): return ''


def check(top, cmd):
    if os.environ.get('HOOK_INJECT') == '1':
        return []
    pre = cmd == PRE
    every, named = add_args('' if pre else cmd)
    added = set(zlist(top, 'diff', '--cached', '--name-only', '--diff-filter=A'))
    changed = set(zlist(top, 'diff', '--cached', '--name-only', '--diff-filter=ACMR'))
    if every:
        new_untracked = set(zlist(top, 'ls-files', '--others', '--exclude-standard'))
        added |= new_untracked
        changed |= new_untracked | set(zlist(top, 'diff', '--name-only', '--diff-filter=ACMR'))
    else:   # явно названі в `git add` тієї ж команди — теж ідуть у коміт
        for n in named:
            for f in zlist(top, 'ls-files', '--others', '--exclude-standard', '--', n):
                added.add(f); changed.add(f)
            for f in zlist(top, 'diff', '--name-only', '--diff-filter=ACMR', '--', n):
                changed.add(f)
    explicit = lambda f: pre or f in named or any(f.startswith(n + '/') for n in named if n not in ('.', ''))   # pre: файл уже в індексі — намір «назвав явно» судив гачок до команди
    bad = []
    for f in sorted(added):
        parts = f.split('/')
        if any(WIN_BAD.search(p) or p.endswith((' ', '.')) or WIN_RESERVED.match(p) for p in parts):
            bad.append(f'ім\'я, якого Windows не створить: «{f}» (клон на Windows зламається) — перейменуй або прибери')
        elif '/' not in f and not explicit(f):
            bad.append(f'новий файл у корені «{f}» не названо явно — випадковий? прибери; свідомий — назви його в `git add {f}` у тій самій команді, що й коміт')
        if SECRET_NAME.search(f):
            bad.append(f'файл-секрет за іменем «{f}» — секрети ніколи в репо (змінні середовища сесії); додай у .gitignore')
        p = os.path.join(top, f)
        if os.path.isfile(p) and os.path.getsize(p) > BIG and not explicit(f):
            bad.append(f'новий файл «{f}» — {os.path.getsize(p) // 1024} КБ > 1 МБ — справді в репо? свідомо — назви його в `git add {f}` у тій самій команді, що й коміт')
    lower = {}
    for f in zlist(top, 'ls-files') + sorted(added):
        lower.setdefault(f.lower(), set()).add(f)
    for f in sorted(added):
        if len(lower.get(f.lower(), ())) > 1:
            bad.append(f'шляхи різняться лише регістром: {" · ".join(sorted(lower[f.lower()]))} (Windows і Mac їх не розрізнять)')
    for f in sorted(changed):
        p = os.path.join(top, f)
        if not os.path.isfile(p) or os.path.getsize(p) > 2 * BIG:
            continue
        b = open(p, 'rb').read()
        if KEY.search(b):
            bad.append(f'приватний ключ у «{f}» — секрети ніколи в репо; ключ — під заміну')
        if CONFLICT.search(b):
            bad.append(f'мітки конфлікту злиття в «{f}» — злиття не дороблене')
        try:
            if f.endswith('.json'):
                json.loads(b.decode('utf-8-sig'))
            elif f.endswith('.toml'):
                try: import tomllib
                except ImportError: tomllib = None   # Python < 3.11 — перевірки TOML нема, тиша (не «зламаний синтаксис»)
                if tomllib: tomllib.loads(b.decode('utf-8'))
        except Exception as e:
            bad.append(f'зламаний синтаксис «{f}»: {str(e)[:80]}')
        if f.endswith('.sh') or b.startswith(b'#!/bin/bash') or b.startswith(b'#!/usr/bin/env bash'):
            r = subprocess.run(['bash', '-n', p], capture_output=True, text=True)
            if r.returncode:
                bad.append(f'зламаний синтаксис bash «{f}»: {r.stderr.strip().splitlines()[-1][:120]}')
            elif SHELLCHECK:
                r = subprocess.run([SHELLCHECK, '-S', 'error', '-f', 'gcc'] + ([] if b.startswith(b'#!') else ['-s', 'bash']) + [p], capture_output=True, text=True)   # без шебанга — як bash (інакше SC2148 на кожному сорс-файлі)
                if r.returncode and r.stdout.strip():
                    bad.append(f'shellcheck (error) «{f}»: {r.stdout.strip().splitlines()[0][:140]}')
        elif f.endswith('.py'):
            try:
                compile(b, f, 'exec')
            except SyntaxError as e:
                bad.append(f'зламаний синтаксис Python «{f}»: рядок {e.lineno}: {e.msg}')
    # 9. новий прилад без мітки в карті репо (і без рішення «ядро:» у продукті) — AE S104
    tools = [f for f in sorted(added) if TOOL_RE.match(f) and not re.search(r'(^|/)(archive|__pycache__|fixtures?|testdata)/', f)]
    if tools:
        maps = [m for m in MAPS if os.path.isfile(os.path.join(top, m))]
        if os.path.isdir(os.path.join(top, 'lens')): maps += sorted('lens/' + x for x in os.listdir(os.path.join(top, 'lens')) if x.endswith('_INDEX.md'))   # Р-7/Р-9: карта продукту Lens — lens/<P>_INDEX.md (QR CC-23: хибне «карти нема» при рядку в індексі)
        read = lambda q: open(q, encoding='utf-8', errors='replace').read()
        text = ''.join(read(os.path.join(top, m)) for m in maps)
        for f in tools:
            stem = os.path.splitext(os.path.basename(f))[0]
            near = ''.join(read(os.path.join(top, os.path.dirname(f), x)) for x in os.listdir(os.path.join(top, os.path.dirname(f))) if x.endswith('.md'))
            if stem not in text and stem not in near:
                bad.append(f'новий прилад «{f}» без рядка в карті репо ({" / ".join(maps) or "карти нема — docs/REPO_LAYOUT.md за шаблоном ядра"}) — '
                           f'що міряє · коли брати · запуск; інакше наступна сесія про нього не дізнається')
        try:   # момент запуску (Konst QR CC-28 22.12.2026, ідея Routes): описаний прилад, якого ніхто не кличе, гниє тихо
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import doc_health as dh
            for f, tst in dh.unlaunched(top, set(tools)):
                bad.append(f'новий прилад «{f}» ніхто не запустить (doc_health M25) — дай момент: гачок · env_check · інший прилад · рядок гейту в CLAUDE.md' + ('' if tst else ' · команда «python3 / node / bash …» у живому документі'))
        except Exception: pass   # прилад ядра недоступний — сторож мовчить, M25 скаже на старті
        said = cmd + message_file(top, cmd)   # Світло УЗ S9: повідомлення з файла (-F) — теж повідомлення
        # «ядро: кандидат» — рядок у реєстрі ядра має вже бути (аудит S104: інакше правило «тим самим ходом» ніхто не тримає); клону ядра поруч нема — не судимо
        kd = os.environ.get('LENS_KERNEL_DIR') or next((k for k in (os.path.join(os.path.dirname(top), 'lens-governance'), '/tmp/lens-governance') if os.path.isfile(os.path.join(k, 'tools/claude-code/CLAUDE_CODE.md'))), None)
        if not pre and re.search(r'ядро:\s*кандидат', said) and kd and os.path.isfile(os.path.join(kd, 'tools/claude-code/CLAUDE_CODE.md')):
            reg = read(os.path.join(kd, 'tools/claude-code/CLAUDE_CODE.md'))
            miss = [os.path.basename(f) for f in tools if os.path.splitext(os.path.basename(f))[0] not in reg]
            if miss: bad.append(f'«ядро: кандидат», а в реєстрі «Прилади продуктів» ядра ({kd}/tools/claude-code/CLAUDE_CODE.md) рядка нема: {", ".join(miss)} — спершу рядок і коміт ядра')
        if not pre and not os.path.isfile(os.path.join(top, 'kernel/Lens_validate.py')) and not re.search(r'ядро:\s*\S', said):
            bad.append(f'новий прилад ({", ".join(os.path.basename(f) for f in tools)}) — у повідомленні коміту бракує рядка «ядро: …»: кандидат для інших продуктів '
                       f'(→ реєстр «Прилади продуктів» у lens-governance:tools/claude-code/CLAUDE_CODE.md, тим самим ходом) чи ні — й чому')
    # 11. нова копія між щосесійними файлами (doc_health M13; S142, 💡 «так» Konst): коміт правки CLAUDE.md · профілю · шаблону · rules/*.md,
    #     що лишає в ЗМІНЕНОМУ файлі копію загальнішого шару → ✗ одразу, а не на старті наступної сесії. Свідомий виняток — <!-- copy-ok: … -->
    inst = {f for f in changed if f in ('CLAUDE.md', 'tools/claude-code/PROFILE.md', 'tools/claude-code/templates/CLAUDE_template.md') or re.match(r'\.claude/rules/[^/]+\.md$', f)}
    if inst:
        try:
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import doc_health as dh
            own = os.path.isfile(os.path.join(top, 'tools/claude-code/PROFILE.md'))
            nm = {'CLAUDE.md ядра' if own else 'CLAUDE.md': 'CLAUDE.md', 'профіль': 'tools/claude-code/PROFILE.md', 'шаблон CLAUDE.md': 'tools/claude-code/templates/CLAUDE_template.md'}
            for m, where, what in dh.copies(top):
                if m != 'M13': continue
                fn = where.rsplit(':', 1)[0]; fn = nm.get(fn, fn)
                if fn in inst: bad.append(f'копія між щосесійними файлами (doc_health M13): {where} — {what}. Залиш вказівник на дім або познач <!-- copy-ok: причина -->')
        except Exception: pass   # прилад ядра недоступний — сторож мовчить, M13 скаже на старті
    # 12. нова копія в будь-якому документі репо (doc_health M14 · M15; AE S143, Konst: «щоб працював на весь репозиторій — і на продукт, і на ядро»):
    #     лише ДОДАНІ рядки змінених .md (старий борг чужих комітів не блокує — він на старті ⚠ M14 / ⓘ M15); знімки й журнали — поза (SNAP).
    mds = [f for f in changed if f.endswith('.md')]
    if mds:
        try:
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import doc_health as dh
            only, old = {}, {}
            for f in mds:
                if dh.SNAP.search(f): continue
                diff = subprocess.run(['git', '-C', top, 'diff', '-U0', 'HEAD', '--', f], capture_output=True, text=True).stdout
                if not diff: diff = '@@ -0,0 +1,%d @@' % len(open(os.path.join(top, f), encoding='utf-8', errors='replace').read().split('\n'))   # новий файл
                prev = subprocess.run(['git', '-C', top, 'show', 'HEAD:' + f], capture_output=True, text=True).stdout
                old[f] = {x for l in prev.split('\n') for x in dh._shp(l)}
                only[f] = {n for a, b in re.findall(r'^@@ [^+]*\+(\d+)(?:,(\d+))? @@', diff, re.M) for n in range(int(a), int(a) + int(b if b != '' else 1))}
            for m, where, what in dh.spread(top, only, old) if only else []:
                bad.append(f'нова копія в документі (doc_health {m}): {where} — {what}')
        except Exception: pass   # прилад ядра недоступний — сторож мовчить, M14 скаже на старті
    # 13. «храповик» розділів > 16 КБ (AE S156): ріст великого розділу чи новий великий — ✗ (мірка — doc_health.m3_sections)
    try:
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import doc_health as dh
        for f in sorted(x for x in changed if x.endswith('.md')):
            fp = os.path.join(top, f)
            if not os.path.isfile(fp): continue
            new = open(fp, encoding='utf-8', errors='replace').read()
            prev = subprocess.run(['git', '-C', top, 'show', 'HEAD:' + f], capture_output=True, text=True).stdout
            if new.count('ratchet-ok:') > prev.count('ratchet-ok:'): continue   # новий виняток — за кількістю, як copy-ok рядком (аудит 24.11: «один раз на файл» заціклював агента)
            key = lambda secs: {(h, sum(1 for x in secs[:i] if x[0] == h)): b for i, (h, b) in enumerate(secs)}   # однакові заголовки — за порядковим номером
            was = key(dh.m3_sections(f, prev)) if prev else {}
            for (h, _), b in key(dh.m3_sections(f, new)).items():
                o = was.get((h, _), 0)
                if b / 1024 > dh.M3_KB and b > o:
                    bad.append(f'розділ «{h[:60].strip()}» у {f}: {b / 1024:.1f} КБ > {dh.M3_KB}' + (f' і виріс на {(b - o) / 1024:.1f} КБ' if o else ' — новий') +
                               ' (храповик): поділи розділ на ### за змістом (або новий файл + рядок-вказівник), закрите — в archive/ з вказівником; '
                               'живі рядки не вкорочуй заради місця (п. 17); свідомо — <!-- ratchet-ok: причина -->')
    except Exception: pass   # прилад ядра недоступний — сторож мовчить, M3 скаже на старті
    # 14. храповик старту (EquipLens S41): файли, що читаються цілком, не ростуть понад стелю
    for f in sorted(x for x in changed if x.endswith('.md') and not re.search(r'(^|/)archive/', x)):
        base = os.path.basename(f)
        kind = 'самері' if (f.startswith('sessions/') and 'summary' in base.lower()) or f.startswith('docs/summary/') else \
               'черга' if re.search(r'(^|/|_)CHERGA\.md$', f) else 'журнал' if base == 'HOOK_JOURNAL.md' else None
        fp = os.path.join(top, f)
        if not kind or not os.path.isfile(fp): continue
        new = open(fp, encoding='utf-8', errors='replace').read()
        prev = subprocess.run(['git', '-C', top, 'show', 'HEAD:' + f], capture_output=True, text=True).stdout
        if new.count('ratchet-ok:') > prev.count('ratchet-ok:'): continue
        cap = 24 if kind == 'журнал' else 25; nb, ob = len(new.encode()), len(prev.encode())
        if nb / 1024 > cap and nb > ob:
            cure = {'самері': 'нове самері S<N+1> (§0 — лише відкрите, закрите ✅ — рядком §1), старе — git mv в archive/summaries/ (sessions/README)',
                    'черга': 'прополка: закрите — геть з таблиці, історія — git; рядок > 2000 знаків — бриф',
                    'журнал': 'python3 <ядро>/tools/claude-code/journal_rotate.py <ядро> — закриті рядки → journal/<місяць>' if f == JOURNAL else
                              'закриті рядки — в архів поруч руками (journal_rotate веде лише журнал ядра ' + JOURNAL + ')'}[kind]
            bad.append(f'{kind} {f}: {nb / 1024:.1f} КБ > {cap} і росте (+{(nb - ob) / 1024:.1f} КБ; храповик старту) — {cure}; свідомо — <!-- ratchet-ok: причина -->')
    # 14б. історію самері не стискають (EquipLens S75, 12.12.2026; Konst: «чому ти не створиш нове самері?»): біля стелі агент скорочував
    #     старі рядки §1, щоб влізли нові, — розмір не ріс, п.14 мовчав, а хід губився. Самері > 22 КБ і рядок §1, що був у HEAD, став коротшим
    #     на ≥ 20 байт → ✗ з ліками п.14 (нове S<N+1>). Опечатка — коротше 20 байт; свідомо — <!-- ratchet-ok: причина -->.
    def s1_rows(t):
        i = t.find('\n## §1')
        d = {}   # один хід — кілька рядків (Світло S28, 31.12.2026): порівнюємо всі разом, а не лише останній
        for m in re.finditer(r'^\| (\d+) \|.*$', t[i:] if i >= 0 else '', re.M): d[m.group(1)] = d.get(m.group(1), '') + m.group(0)
        return d
    for f in sorted(x for x in changed if x.endswith('.md') and not re.search(r'(^|/)archive/', x)):
        if not ((f.startswith('sessions/') and 'summary' in os.path.basename(f).lower()) or f.startswith('docs/summary/')): continue
        fp = os.path.join(top, f)
        if not os.path.isfile(fp): continue
        new = open(fp, encoding='utf-8', errors='replace').read()
        prev = subprocess.run(['git', '-C', top, 'show', 'HEAD:' + f], capture_output=True, text=True).stdout
        if not prev or new.count('ratchet-ok:') > prev.count('ratchet-ok:'): continue
        if max(len(new.encode()), len(prev.encode())) / 1024 <= 22: continue
        was, now = s1_rows(prev), s1_rows(new)
        cut = [n for n in was if n in now and len(was[n].encode()) - len(now[n].encode()) >= 20]
        if cut:
            bad.append(f'самері {f}: рядки §1 р.{", ".join(cut[:5])} скорочено біля стелі 25 КБ (історія губиться; храповик старту) — не стискай: '
                       'нове самері S<N+1> (§0 — лише відкрите), старе — git mv в archive/summaries/ (sessions/README); свідомо — <!-- ratchet-ok: причина -->')
    # 15. нова сесія — нове самері (SESS-1, EquipLens S45)
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from handoff_check import session_tail   # один розбір (№20)
    key = session_tail(os.environ.get('LENS_SESSION_KEY') or os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or '')
    SS = re.compile(r'^sessions/[^/]*_session_summary_S(\d+)_[^/]*\.md$')
    if key and any(SS.match(f) for f in changed):
        live = {f for f in zlist(top, 'ls-files', '--', 'sessions') if SS.match(f) and os.path.isfile(os.path.join(top, f))} | {f for f in added if SS.match(f)}
        newest = max(live, key=lambda f: int(SS.match(f).group(1)), default=None)
        if newest and newest not in added:
            body = git(top, 'log', '--diff-filter=A', '--format=%B', '--', newest) or ''
            now = open(os.path.join(top, newest), encoding='utf-8', errors='replace').read()
            was = subprocess.run(['git', '-C', top, 'show', 'HEAD:' + newest], capture_output=True, text=True).stdout
            if key not in body and now.count('sess-ok:') <= was.count('sess-ok:'):
                n = int(SS.match(newest).group(1))
                bad.append(f'самері {newest} почала інша сесія (трейлер Claude-Session її коміту ≠ цієї) — нова сесія — нове самері S{n + 1} першим комітом, '
                           f'§0 — лише відкрите; старе — в archive/summaries/, коли живих стало б 3 (sessions/README, SESS-1); свідомо — <!-- sess-ok: причина -->')
    # 15б. SESS-1 для самері ядра (START-1, EquipLens S75 12.12.2026): ім'я без S<N> (`sessions/Lens_gov/…_<ТЕМА>_<ДДММ>.md`), тож п.15 його не бачив.
    #     Дописувати можна лише самері ядра, яке народила ЦЯ сесія (самері ядра веде сесія ядра — Lens_governance_protocol «Самері ядра несе лише ядро»).
    KS = re.compile(r'^sessions/Lens_gov/[^/]*session_summary[^/]*\.md$')
    for f in sorted(x for x in changed if KS.match(x) and x not in added and os.path.isfile(os.path.join(top, x))) if key else []:
        body = git(top, 'log', '--diff-filter=A', '--format=%B', '--', f) or ''
        now = open(os.path.join(top, f), encoding='utf-8', errors='replace').read()
        was = subprocess.run(['git', '-C', top, 'show', 'HEAD:' + f], capture_output=True, text=True).stdout
        if key not in body and now.count('sess-ok:') <= was.count('sess-ok:'):
            bad.append(f'самері ядра {f} почала інша сесія (SESS-1) — сесія ядра: нове самері ядра першим комітом '
                       f'(sessions/Lens_gov/Lens_governance_session_summary_<ТЕМА>_<ДДММ>.md), старе — archive/summaries/Lens_gov/; сесія продукту — запис у самері свого репо; свідомо — <!-- sess-ok: причина -->')
    # 10. шапка наявного приладу змінилась, карта — ні (AE S104)
    head_re = re.compile(r'(Запуск|Usage|Вихід|живе доки)\s*:', re.I)
    for f in sorted(changed - added):
        if not TOOL_RE.match(f) or re.search(r'(^|/)(archive|__pycache__|fixtures?|testdata)/', f): continue
        diff = subprocess.run(['git', '-C', top, 'diff', 'HEAD', '-U0', '--', f], capture_output=True, text=True).stdout
        hit = False   # кожен рядок диффа — своїм номером (старий для «-», новий для «+») проти шапки свого боку (аудит 24.11)
        zone = {'-': head_zone(subprocess.run(['git', '-C', top, 'show', 'HEAD:' + f], capture_output=True, text=True).stdout),
                '+': head_zone(open(os.path.join(top, f), encoding='utf-8', errors='replace').read())}
        for h in re.finditer(r'^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@[^\n]*\n((?:[-+][^\n]*\n?)*)', diff, re.M):
            no = {'-': int(h.group(1)), '+': int(h.group(2))}
            for ln in h.group(3).splitlines():
                if not ln.startswith(('-', '+')): continue
                sd = ln[0]; n = no[sd]; no[sd] += 1; names, a, b = zone[sd]
                if n in names or (a <= n <= b and head_re.search(ln[1:])): hit = True
        if not hit: continue
        near = {os.path.join(os.path.dirname(f), x) for x in os.listdir(os.path.join(top, os.path.dirname(f) or '.')) if x.endswith('.md')}
        if not (changed & (set(MAPS) | near) or any(re.fullmatch(r'lens/\w+_INDEX\.md', x) for x in changed)):   # Р-7: карта продукту — індекс, як у п. 9 (QR CC-35 25.12: хибний ✗ при оновленому індексі)
            bad.append(f'шапку приладу «{f}» змінено (назва · «Запуск» · «Вихід» · «живе доки»), а карта репо в коміт не потрапила — онови рядок приладу '
                       f'({" / ".join(m for m in MAPS if os.path.isfile(os.path.join(top, m))) or "docs/REPO_LAYOUT.md або lens/<P>_INDEX.md"}): що міряє · коли брати · запуск')
    # 19. нова мертва адреса сусіднього репо (EquipLens S89, «приймаємо з підсиленням» Konst 22.12): доданий рядок .md з `Репо:шлях`, файла якого
    #     в репо поруч нема → ✗ з новою адресою. Стара адреса (файл переїхав уже потім) — не тут: ⓘ на старті, ліки `doc_health.py links --fix`.
    try:
        cc = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        if cc not in sys.path: sys.path.insert(0, cc)
        import doc_health as dh
        cache = {}; show = lambda ref: subprocess.run(['git', 'show', ref], cwd=top, capture_output=True, text=True, errors='replace').stdout
        for f in sorted(x for x in changed if x.endswith('.md') and not re.search(r'(^|/)(archive|reviews|journal)/', x)):
            p = os.path.join(top, f)
            if not pre and not os.path.isfile(p): continue
            now = show(f':{f}') if pre else open(p, encoding='utf-8', errors='replace').read()   # pre-commit судить зібране, не робочу копію (Sol №1)
            dead = dh.x_dead(top, now, cache)
            old = {z[2] for z in dh.x_dead(top, show(f'HEAD:{f}'), cache)} if dead else set()   # той самий фільтр: «(буде)» у HEAD — ще не мертва (Sol №2)
            for ref, to in sorted({(z[2], z[3]) for z in dead if z[2] not in old}):
                bad.append(f'«{f}»: нова адреса `{ref}` нікуди не веде' + (f' — файл тепер `{to}`?' if to else ' — такого файла в тому репо нема (ще буде → «`шлях` (буде)»)'))
    except Exception: pass   # прилад ядра недоступний — скаже старт
    # 16. документи репо — як env_check (REV-7 Г3, EquipLens S46 26.11: коміт `e98ad4e` пройшов, а env_check дав exit 1 — ⚠ doc_health без власника
    #     warn_owner робить ✗, а сторож судив лише Lens_validate). doc_health ≈ 0,3 с; ⚠ — через той самий warn_owner filter; без власника → ✗.
    #     Повний env_check (20–95 с) — ні: печатка Д1 і старт сесії.
    try:
        if os.environ.get('LENS_DOCH_OFF') == '1': raise StopIteration   # selftest старих випадків: їхні фікстури навмисно мають великі розділи
        cc = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        out = subprocess.run([sys.executable, os.path.join(cc, 'doc_health.py'), top], capture_output=True, text=True, timeout=30).stdout.strip().splitlines()
        ln = out[-1] if out else ''
        if ln.startswith('⚠'):
            wo = subprocess.run([sys.executable, os.path.join(cc, 'warn_owner.py'), 'filter', os.path.basename(top), '--repo', top, '--kernel', os.path.dirname(os.path.dirname(cc))],
                                input=ln, capture_output=True, text=True, timeout=30)
            if wo.returncode:
                bad.append(f'{ln[:180]} — без власника (warn_owner → ✗; env_check дасть exit 1 на старті): виправ документ або рядок власника в tools/claude-code/WARN_OWNERS.md (REV-7 Г3)')
    except Exception: pass   # прилад ядра недоступний — сторож мовчить, env_check скаже на старті
    return bad


def selftest():
    import tempfile, shutil
    d = tempfile.mkdtemp(); ok = 0; n = 0; os.environ['LENS_DOCH_OFF'] = '1'   # п.16 (REV-7 Г3) — лише у своїх випадках, на чистому репо
    def say(c, m):
        nonlocal ok, n; n += 1; ok += bool(c); print(('✓ ' if c else '✗ ') + m)
    try:
        g = lambda *a: subprocess.run(['git', '-C', d, *a], capture_output=True, check=True)
        g('init', '-q'); os.makedirs(d + '/lens'); open(d + '/README.md', 'w').write('x\n'); open(d + '/lens/a.md', 'w').write('x\n')
        open(d + '/wrangler.toml', 'w').write('name = "x"\n'); open(d + '/Docs.md', 'w').write('x\n')
        g('add', '.'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'init')
        say(check(d, 'git add -A && git commit -m x') == [], 'чисте дерево — тиша')
        open(d + '/lens/b.md', 'w').write('новий у теці\n')
        say(check(d, 'git add -A && git commit -m x') == [], 'новий файл у теці — тиша (законний дім)')
        os.remove(d + '/lens/b.md')
        open(d + '/eb&r=load|back', 'w').write('x')
        r = check(d, 'git add -A && git commit -m x'); say(any('Windows' in x for x in r), 'файл з | у корені через add -A → ✗ Windows (подія CC-12)')
        os.remove(d + '/eb&r=load|back')
        open(d + '/notes.txt', 'w').write('x')
        say(any('корені' in x for x in check(d, 'git add -A && git commit -m x')), 'новий файл у корені через add -A → ✗')
        say(check(d, 'git add notes.txt && git commit -m x') == [], 'той самий файл, названий явно → тиша')
        os.remove(d + '/notes.txt')
        open(d + '/lens/big.bin', 'wb').write(b'0' * (BIG + 10))
        say(any('1 МБ' in x for x in check(d, 'git add -A && git commit -m x')), 'новий файл > 1 МБ через add -A → ✗')
        say(check(d, 'git add lens/big.bin && git commit -m x') == [], 'великий, названий явно → тиша')
        os.remove(d + '/lens/big.bin')
        open(d + '/lens/k.md', 'w').write('-----BEGIN ' + 'OPENSSH PRIVATE KEY-----\nabc\n')   # шматками: цілий взірець у файлі сторож ловить у самому собі
        say(any('ключ' in x for x in check(d, 'git add -A && git commit -m x')), 'приватний ключ у вмісті → ✗')
        os.remove(d + '/lens/k.md')
        open(d + '/.dev.vars', 'w').write('X=1\n')
        say(any('секрет за іменем' in x for x in check(d, 'git add -A && git commit -m x')), '.dev.vars (секрети wrangler) через add -A → ✗')
        os.remove(d + '/.dev.vars')
        open(d + '/lens/a.md', 'w').write('<<<<<<< HEAD\nx\n=======\ny\n>>>>>>> main\n')
        say(any('конфлікту' in x for x in check(d, 'git commit -am x')), 'мітки конфлікту у зміненому файлі (commit -a) → ✗')
        say(any('конфлікту' in x for x in check(d, 'git commit --all -m x')), 'те саме через commit --all → ✗ (аудит 24.11)')
        say(not any('конфлікту' in x for x in check(d, 'git commit --amend -m x')), 'commit --amend без -a — тиша (не «все»)')
        open(d + '/lens/a.md', 'w').write('x\n')
        open(d + '/wrangler.toml', 'w').write('name = "x\n')
        say(any('синтаксис' in x for x in check(d, 'git add -A && git commit -m x')), 'зламаний wrangler.toml → ✗')
        open(d + '/wrangler.toml', 'w').write('name = "x"\n')
        open(d + '/lens/A.md', 'w').write('x\n')
        say(any('регістром' in x for x in check(d, 'git add -A && git commit -m x')), 'lens/A.md поруч з lens/a.md → ✗ регістр')
        os.remove(d + '/lens/A.md')
        open(d + '/lens/h.sh', 'w').write('case "$1" in\n  a) echo a ;;\n  [ -z x ] && echo b\nesac\n')
        say(any('синтаксис bash' in x for x in check(d, 'git add -A && git commit -m x')), 'зламаний .sh (рядок після ;; — подія Routes S1) → ✗')
        open(d + '/lens/h.sh', 'w').write('case "$1" in\n  a) echo a ;;\nesac\n')
        say(check(d, 'git add -A && git commit -m x') == [], 'справний .sh → тиша')
        os.remove(d + '/lens/h.sh')
        open(d + '/lens/t.py', 'w').write('def f(:\n  pass\n')
        say(any('синтаксис Python' in x for x in check(d, 'git add -A && git commit -m x')), 'зламаний .py → ✗')
        os.remove(d + '/lens/t.py')
        # 9 · новий прилад без мітки (AE S104)
        os.makedirs(d + '/tools/stand'); open(d + '/tools/stand/walk_v1.py', 'w').write('x = 1\n')
        r = check(d, 'git add -A && git commit -m x'); say(any('без рядка в карті' in x for x in r) and any('ядро:' in x for x in r), 'новий прилад без карти й без «ядро:» → ✗ обидва')
        os.makedirs(d + '/lens', exist_ok=True); open(d + '/lens/P_INDEX.md', 'w').write('| `tools/stand/walk_v1.py` | прохід |\n')   # Р-7: карта — індекс продукту (QR CC-23)
        r = check(d, 'git add -A && git commit -m x'); say(not any('карті' in x for x in r), 'прилад у lens/<P>_INDEX.md (розкладка Р-7) → карта є, тиша про карту')
        os.remove(d + '/lens/P_INDEX.md')
        os.makedirs(d + '/docs'); open(d + '/docs/REPO_LAYOUT.md', 'w').write('прохід walk_v1 — що міряє\n')
        r = check(d, 'git add -A && git commit -m x'); say(not any('карті' in x for x in r) and any('ядро:' in x for x in r), 'у карті є, «ядро:» нема (продукт) → ✗ лише «ядро:»')
        say(check(d, "git add -A && git commit -m 'прохід\n\nядро: ні — лише AE'") == [], 'у карті є й «ядро: ні — чому» → тиша')
        mf = os.path.join(tempfile.gettempdir(), f'lens-cf-msg-{os.getpid()}.txt'); open(mf, 'w').write('прохід\n\nядро: ні — лише AE\n')
        say(check(d, f'git add -A && git commit -q -F {mf}') == [], '«ядро: ні» у файлі повідомлення (-F) → тиша (хибне, Світло УЗ S9)')
        open(mf, 'w').write('прохід\n'); say(any('ядро:' in x for x in check(d, f'git add -A && git commit -q -F {mf}')), 'у файлі повідомлення (-F) «ядро:» нема → ✗'); os.remove(mf)
        kd = tempfile.mkdtemp(); os.makedirs(kd + '/tools/claude-code'); open(kd + '/tools/claude-code/CLAUDE_CODE.md', 'w').write('реєстр\n'); os.environ['LENS_KERNEL_DIR'] = kd
        say(any('реєстрі' in x for x in check(d, "git add -A && git commit -m 'ядро: кандидат'")), '«ядро: кандидат» без рядка в реєстрі ядра → ✗ (аудит S104)')
        open(kd + '/tools/claude-code/CLAUDE_CODE.md', 'w').write('| walk_v1 | AE |\n')
        say(check(d, "git add -A && git commit -m 'ядро: кандидат'") == [], '«ядро: кандидат» і рядок у реєстрі є → тиша')
        del os.environ['LENS_KERNEL_DIR']; shutil.rmtree(kd)
        os.makedirs(d + '/tools/tester'); open(d + '/tools/tester/run.py', 'w').write('x = 1\n'); open(d + '/tools/tester/TESTER.md', 'w').write('run — запуск\n')
        say(any('M25' in x for x in check(d, "git add -A && git commit -m 'ядро: ні — лише тут'")), 'новий прилад описано, команди запуску нема → ✗ M25 (QR CC-28)')
        open(d + '/tools/tester/TESTER.md', 'w').write('`python3 tools/tester/run.py` — запуск\n')
        say(check(d, "git add -A && git commit -m 'ядро: ні — лише тут'") == [], 'прилад описано в .md поруч (tools/tester/TESTER.md) → тиша')   # «ні»: «кандидат» залежав би від клону ядра в /tmp
        os.makedirs(d + '/tools/archive'); open(d + '/tools/archive/old_v0.py', 'w').write('x = 1\n')
        say(check(d, "git add -A && git commit -m 'ядро: ні'") == [], 'прилад в archive/ → тиша')
        os.makedirs(d + '/kernel'); open(d + '/kernel/Lens_validate.py', 'w').write('x = 1\n')
        say(not any('ядро:' in x for x in check(d, 'git add docs tools kernel/Lens_validate.py && git commit -m x')), 'ядро (є kernel/Lens_validate.py) — «ядро:» не вимагається')
        shutil.rmtree(d + '/kernel')
        # 10 · шапка наявного приладу змінилась, карта — ні (AE S104)
        open(d + '/tools/stand/walk_v1.py', 'w').write('# walk_v1 · прохід\n# Запуск: python3 walk_v1.py site\nx = 1\n')
        g('add', '-A'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'base')
        open(d + '/tools/stand/walk_v1.py', 'w').write('# walk_v1 · прохід\n# Запуск: python3 walk_v1.py site --fast\nx = 1\n')
        say(any('шапку приладу' in x for x in check(d, 'git commit -am x')), 'змінено «Запуск:» приладу, карта не в коміті → ✗')
        open(d + '/docs/REPO_LAYOUT.md', 'w').write('прохід walk_v1 — що міряє; --fast\n')
        say(not any('шапку' in x for x in check(d, 'git commit -am x')), 'та сама правка + рядок карти в коміті → тиша')
        g('checkout', '--', 'docs/REPO_LAYOUT.md')
        os.makedirs(d + '/lens', exist_ok=True); open(d + '/lens/P_INDEX.md', 'w').write('walk_v1 --fast\n')
        say(not any('шапку' in x for x in check(d, 'git add -A && git commit -m x')), 'та сама правка + lens/<P>_INDEX.md у коміті (Р-7) → тиша')
        os.remove(d + '/lens/P_INDEX.md')
        open(d + '/tools/stand/walk_v1.py', 'w').write('# walk_v1 · прохід\n# Запуск: python3 walk_v1.py site\nx = 2\n')
        say(not any('шапку' in x for x in check(d, 'git commit -am x')), 'правка тіла приладу без шапки → тиша')
        g('checkout', '--', 'tools/stand/walk_v1.py')
        L = ['"' * 3 + 'long · прилад'] + [f'рядок {i}' for i in range(2, 50)] + ['Запуск: python3 long.py a', '"' * 3] + ['x = 1'] * 30
        open(d + '/tools/stand/long.py', 'w').write('\n'.join(L) + '\n'); g('add', '-A'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'long')
        open(d + '/tools/stand/long.py', 'w').write('\n'.join(L).replace('long.py a', 'long.py b') + '\n')
        say(any('шапку' in x for x in check(d, 'git commit -am x')), 'шапка 52 рядки: «Запуск:» на рядку 50 змінено, карти нема → ✗ (аудит 24.11: межа «40 рядків»)')
        g('checkout', '--', 'tools/stand/long.py')
        open(d + '/tools/stand/short.py', 'w').write('# short · прилад\n' + 'x = 1\n' * 60); g('add', '-A'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'short')
        B = ['# short · прилад'] + ['x = 1'] * 60; B[37:48] = ['y = 2'] * 9 + ['s = "Usage: тіло"', 'y = 2']
        open(d + '/tools/stand/short.py', 'w').write('\n'.join(B) + '\n')
        say(not any('шапку' in x for x in check(d, 'git commit -am x')), '«Usage» у тілі (шматок 38–48, шапка 1 рядок) → тиша (аудит 24.11: хибне ✗ за початком шматка)')
        g('checkout', '--', 'tools/stand/short.py')
        g('rm', '-rq', 'tools', 'docs'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'clean')
        open(d + '/stray.txt', 'w').write('x')
        say(check(d, 'git add lens/a.md && git commit -m x') == [], 'нестежений файл, якого команда не додає → тиша (у коміт не піде)')
        # 11 · нова копія між щосесійними файлами (S142)
        S = 'перед будь-якою правкою покажи план мікроскоп і дочекайся слова так від konst'
        os.environ['LENS_KERNEL'] = 'none'; os.makedirs(d + '/tools/claude-code/templates', exist_ok=True)
        open(d + '/tools/claude-code/PROFILE.md', 'w').write('```text\n· ' + S + '\n```\n'); g('add', 'tools/claude-code/PROFILE.md'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'p')
        open(d + '/CLAUDE.md', 'w').write('- ' + S + '\n')
        say(any('M13' in x for x in check(d, "git add -A && git commit -m 'ядро: ні'")), 'CLAUDE.md з дослівною копією профілю → ✗ M13 (S142)')
        open(d + '/CLAUDE.md', 'w').write('- ' + S + ' <!-- copy-ok: тест -->\n')
        say(not any('M13' in x for x in check(d, "git add -A && git commit -m 'ядро: ні'")), 'та сама копія з copy-ok → тиша')
        # 12 · нова копія в документі репо (AE S143)
        g('add', '-A'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'c')
        os.makedirs(d + '/tools/x', exist_ok=True); open(d + '/tools/x/G.md', 'w').write('# Г\nсвоє правило приладу\n')
        g('add', '-A'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'g')
        open(d + '/tools/x/G.md', 'a').write('- ' + S + '\n')
        say(any('M14' in x for x in check(d, "git add -A && git commit -m 'ядро: ні'")), 'документ репо: доданий рядок — копія профілю → ✗ M14 (AE S143)')
        g('add', '-A'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'old')
        open(d + '/tools/x/G.md', 'a').write('- інший рядок без копії\n')
        say(not any('M14' in x for x in check(d, "git add -A && git commit -m 'ядро: ні'")), 'стара копія в файлі, доданий рядок чистий → тиша (борг — на старті)')
        g('add', '-A'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'o2')
        t = open(d + '/tools/x/G.md').read().replace(S, S + ' і ще кілька нових слів у кінці')
        open(d + '/tools/x/G.md', 'w').write(t)
        say(not any('M14' in x for x in check(d, "git add -A && git commit -m 'ядро: ні'")), 'правка старого рядка зі старою копією → тиша (хибне AE S143: нова лише та копія, якої не було на HEAD)')
        g('checkout', '--', 'tools/x/G.md')
        os.makedirs(d + '/docs/summary', exist_ok=True); open(d + '/docs/summary/P_SUMMARY_2026-11-13.md', 'w').write('- ' + S + '\n')
        say(not any('M14' in x for x in check(d, "git add -A && git commit -m 'ядро: ні'")), 'копія в самері (знімок) → тиша')
        # 13. храповик розділів > 16 КБ (AE S156)
        g('add', '-A'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'o3')
        big = '## Великий\n' + 'ж' * (17 * 512) + '\n'; small = '## Малий\nx\n'
        open(d + '/lens/R.md', 'w').write(big + small); g('add', '-A'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'r0')
        R = lambda: [x for x in check(d, "git add -A && git commit -m 'ядро: ні'") if 'храповик' in x]
        open(d + '/lens/R.md', 'w').write(big + 'ще абзац\n' + small); say(len(R()) == 1 and 'виріс' in R()[0], 'храповик: розділ > 16 КБ виріс → ✗ (AE S156)')
        open(d + '/lens/R.md', 'w').write(big[:-200] + '\n' + small); say(R() == [], 'храповик: великий розділ зменшився → тиша')
        open(d + '/lens/R.md', 'w').write(big + small + 'ще\n'); say(R() == [], 'храповик: виріс малий розділ → тиша')
        open(d + '/lens/R.md', 'w').write(big + small + '## Новий великий\n' + 'ж' * (17 * 512) + '\n'); say(len(R()) == 1 and 'новий' in R()[0], 'храповик: новий розділ > 16 КБ → ✗')
        open(d + '/lens/R.md', 'w').write(big + 'ще абзац <!-- ratchet-ok: перенос перед стисненням -->\n' + small); say(R() == [], 'храповик: свідомий виняток ratchet-ok → тиша')
        os.makedirs(d + '/archive', exist_ok=True); open(d + '/archive/old.md', 'w').write(big); say(R() == [], 'храповик: archive/ (історія) не міряється')
        g('checkout', '--', 'lens/R.md'); os.remove(d + '/archive/old.md')
        # 14. храповик старту (EquipLens S41): самері / черга / журнал понад стелю не ростуть
        os.makedirs(d + '/sessions', exist_ok=True); sf = d + '/sessions/P_session_summary_S9_X.md'
        open(sf, 'w').write('# S9\n' + 'ж\n' * 13500); g('add', '-A'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 's9')
        S14 = lambda: [x for x in check(d, "git add -A && git commit -m 'ядро: ні'") if 'храповик старту' in x]
        open(sf, 'a').write('| 91 | ще хід |\n'); say(len(S14()) == 1 and 'S<N+1>' in S14()[0], 'храповик старту: самері > 25 КБ росте → ✗ з ліками «нове самері» (S40 — 132 КБ)')
        open(sf, 'w').write('# S9\n' + 'ж\n' * 13000); say(S14() == [], 'храповик старту: самері зменшилось → тиша')
        open(sf, 'w').write('# S9\n' + 'ж\n' * 13500 + 'ще <!-- ratchet-ok: перенос -->\n'); say(S14() == [], 'храповик старту: ratchet-ok → тиша')
        g('add', '-A'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'з маркером'); open(sf, 'a').write('ще рядок <!-- ratchet-ok: другий перенос -->\n'); say(S14() == [], 'храповик старту: другий ratchet-ok у файлі, де вже є маркер → тиша (аудит 24.11)')
        g('checkout', '--', 'sessions/P_session_summary_S9_X.md')
        open(d + '/lens/P_CHERGA.md', 'w').write('ж\n' * 13500); say(len(S14()) == 1 and 'прополка' in S14()[0], 'храповик старту: нова черга > 25 КБ → ✗ (черга ядра — 39 КБ)')
        os.remove(d + '/lens/P_CHERGA.md')
        os.makedirs(d + '/tools/claude-code/hooks', exist_ok=True); open(d + '/tools/claude-code/hooks/HOOK_JOURNAL.md', 'w').write('ж\n' * 13000)
        say(len(S14()) == 1 and 'journal_rotate' in S14()[0], 'храповик старту: журнал гачків > 24 КБ → ✗ з командою ротації')
        os.remove(d + '/tools/claude-code/hooks/HOOK_JOURNAL.md')
        open(d + '/lens/HOOK_JOURNAL.md', 'w').write('ж\n' * 13000)
        say(len(S14()) == 1 and 'руками' in S14()[0] and 'journal_rotate.py <' not in S14()[0], 'храповик старту: чужий журнал > 24 КБ → ✗ без команди ротатора ядра (аудит 24.11)')
        S14b = lambda: [x for x in check(d, "git add -A && git commit -m 'ядро: ні'") if 'скорочено біля стелі' in x]
        big = '# S9\n' + 'ж\n' * 11000 + '\n## §1 · ХІД\n\n| 1 | ' + 'довгий рядок ходу ' * 8 + '|\n| 2 | ще |\n'
        open(sf, 'w').write(big); g('add', '-A'); g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'база 14б')
        open(sf, 'w').write(big.replace('довгий рядок ходу ' * 8, 'стисло ')); say(len(S14b()) == 1 and 'S<N+1>' in S14b()[0], 'історія самері: рядок §1 скорочено біля стелі → ✗ з ліками «нове самері» (S74, 12.12)')
        open(sf, 'w').write(big.replace('довгий рядок ходу ' * 8, 'довгий рядок ходу ' * 7 + 'довгий рядок хо ')); say(S14b() == [], 'історія самері: опечатка (< 20 байт) → тиша')
        open(sf, 'w').write(big + '| 1 | коротке |\n'); say(S14b() == [], 'історія самері: другий рядок того самого ходу, коротший за перший → тиша (Світло S28)')
        open(sf, 'w').write(big + '| 3 | новий рядок |\n'); say(S14b() == [], 'історія самері: лише новий рядок → тиша (ріст судить п.14)')
        open(sf, 'w').write(big.replace('довгий рядок ходу ' * 8, 'стисло <!-- ratchet-ok: перенос у бриф -->')); say(S14b() == [], 'історія самері: ratchet-ok → тиша')
        open(sf, 'w').write(big)
        os.remove(d + '/lens/HOOK_JOURNAL.md')
        # 15. нова сесія — нове самері (SESS-1)
        ci = lambda m: g('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', m)
        s9 = d + '/sessions/P_session_summary_S9_X.md'; open(s9, 'w').write('# S9\n'); g('add', '-A'); ci('S9\n\nClaude-Session: https://claude.ai/code/session_AAA')
        S15 = lambda: [x for x in check(d, "git add -A && git commit -m 'ядро: ні'") if 'SESS-1' in x]
        os.environ['LENS_SESSION_KEY'] = 'cse_BBB'
        open(s9, 'a').write('| 1 | хід |\n'); say(len(S15()) == 1 and 'S10' in S15()[0], 'SESS-1: інша сесія дописує в чуже самері → ✗ «нове самері S10» (S44, 25.11)')
        s10 = d + '/sessions/P_session_summary_S10_Y.md'; open(s10, 'w').write('# S10\n'); say(S15() == [], 'SESS-1: нове самері в цьому ж коміті → тиша')
        g('add', '-A'); ci('S10\n\nClaude-Session: https://claude.ai/code/session_BBB'); open(s10, 'a').write('| 1 | хід |\n'); say(S15() == [], 'SESS-1: самері цієї сесії (трейлер ≡ ключ) → тиша')
        os.environ['LENS_SESSION_KEY'] = 'cse_CCC'; say(len(S15()) == 1, 'SESS-1: третя сесія в S10 → ✗')
        open(s10, 'a').write('<!-- sess-ok: Konst сказав продовжити -->\n'); say(S15() == [], 'SESS-1: sess-ok → тиша')
        os.makedirs(d + '/sessions/Lens_gov', exist_ok=True); ks = d + '/sessions/Lens_gov/Lens_governance_session_summary_SYN1_0912.md'
        g('checkout', '--', 'sessions/'); os.environ['LENS_SESSION_KEY'] = 'cse_BBB'; open(ks, 'w').write('# ядро\n'); g('add', '-A'); ci('ядро\n\nClaude-Session: https://claude.ai/code/session_OLD')
        open(ks, 'a').write('| 1 | хід |\n'); say(len(S15()) == 1 and 'самері ядра' in S15()[0], 'SESS-1 ядра: інша сесія дописує в самері ядра (без S<N>) → ✗ (START-1, S75)')
        g('checkout', '--', 'sessions/'); ks2 = d + '/sessions/Lens_gov/Lens_governance_session_summary_START1_1212.md'; open(ks2, 'w').write('# ядро 2\n'); g('add', '-A'); ci('ядро 2\n\nClaude-Session: https://claude.ai/code/session_BBB')
        open(ks2, 'a').write('| 1 | хід |\n'); say(S15() == [], 'SESS-1 ядра: самері ядра цієї сесії → тиша')
        g('checkout', '--', 'sessions/'); os.environ['LENS_SESSION_KEY'] = '-'; open(s10, 'a').write('x\n')
        os.environ.pop('LENS_SESSION_KEY'); os.environ.pop('CLAUDE_CODE_REMOTE_SESSION_ID', None); say(S15() == [], 'SESS-1: нема ключа сесії (локально) → тиша')
        g('checkout', '--', 'sessions/')
        os.environ.pop('LENS_KERNEL', None)
        # REV-7 Д2: git pre-commit по індексу — правка тієї ж команди, якої гачок до команди не бачив
        say(install(d).startswith('✓') and install(d).startswith('✓'), 'Д2 install: pre-commit поставлено, повтор — той самий наш файл')
        cm = lambda: subprocess.run(['git', '-C', d, '-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'x'], capture_output=True, text=True)
        open(d + '/lens/a.md', 'a').write('<<<<<<< HEAD\n'); g('add', 'lens/a.md'); r = cm()
        say(r.returncode != 0 and 'pre-commit' in r.stderr, 'Д2: «правка && git commit» з міткою конфлікту → git pre-commit зупинив коміт')
        g('checkout', 'HEAD', '--', 'lens/a.md'); open(d + '/lens/a.md', 'a').write('ок\n'); g('add', 'lens/a.md')
        say(precommit(d) == 0, 'Д2: чиста правка в індексі → тиша')
        open(d + '/notes2.txt', 'w').write('x'); g('add', 'notes2.txt')
        import base64 as b6
        os.makedirs(d + '/lens/shots/q', exist_ok=True); open(d + '/lens/shots/q/m.json', 'w').write('{"a":"' + b6.b64encode(os.urandom(400)).decode() + '"}'); subprocess.run(['git', '-C', d, 'add', 'lens/shots/q/m.json'], check=True)
        os.environ['LENS_ASSET_DAY'] = '2026-12-25'; say(precommit(d) == 0, 'п. 21: ресурс без джерела в тіні → ⚠, коміт іде')
        os.environ['LENS_ASSET_DAY'] = '2027-01-02'; say(precommit(d) == 1, 'п. 21: після тіні → ✗ (вшите base64 у shots/ теж)')
        os.environ.pop('LENS_ASSET_DAY'); subprocess.run(['git', '-C', d, 'rm', '-qf', 'lens/shots/q/m.json'], check=True)
        say(precommit(d) == 0, 'Д2: новий файл у корені вже в індексі → тиша (намір судить гачок до команди)')
        g('rm', '-q', '--cached', 'notes2.txt'); os.remove(d + '/notes2.txt'); g('checkout', 'HEAD', '--', 'lens/a.md')
        # REV-7 Д8: commit-msg — трейлер Claude-Session у хмарній сесії. Із теки-фікстури: з кореня ядра суд ішов по справжньому індексу, і чужий ✗ п. 23 червонив Д8 (QR S36, 26.12)
        cwd8 = os.getcwd(); os.chdir(d)
        mf = d + '/MSG'; old = os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID'); os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'cse_X'
        open(mf, 'w').write('правка\n\nCo-Authored-By: x\n'); say(commitmsg(mf) == 1, 'Д8: хмарна сесія, нема трейлера Claude-Session → ✗')
        open(mf, 'w').write('правка\n\nClaude-Session: https://claude.ai/code/session_X\n'); say(commitmsg(mf) == 0, 'Д8: трейлер є → тиша')
        os.environ.pop('CLAUDE_CODE_REMOTE_SESSION_ID'); open(mf, 'w').write('правка\n'); say(commitmsg(mf) == 0, 'Д8: локально (нема ключа сесії) → тиша'); os.chdir(cwd8)
        # п. 20: суддя щосесійних (підставна модель)
        cwd = os.getcwd(); os.chdir(d); cmd0 = os.environ.get('LENS_DD_CMD')
        try:
            q20 = 'Раніше ми робили інакше, а потім передумали'
            open(d + '/CLAUDE.md', 'a').write(q20 + ' після довгої розмови\n'); g('add', 'CLAUDE.md')
            open(d + '/aj.json', 'w').write(json.dumps({'result': json.dumps([dict(n=1, kind='історія', quote=q20, why='x')], ensure_ascii=False)})); os.environ['LENS_DD_CMD'] = f'cat {d}/aj.json'
            open(mf, 'w').write('правка\n'); say(commitmsg(mf) == 1, 'п. 20: історія в CLAUDE.md → ✗')
            open(mf, 'w').write('правка\n\nщосесійне: лишаю рядок — без нього правило незрозуміле\n'); say(commitmsg(mf) == 0, 'п. 20: свідомо, рядок «щосесійне: …» → тиша')
            open(mf, 'w').write('правка\n\nщосесійне:\nClaude-Session: https://claude.ai/code/session_X\n'); say(commitmsg(mf) == 1, 'п. 20: порожнє «щосесійне:» перед трейлером → ✗ (Sol №10)')
            os.remove(os.path.join(d, '.git', 'always_judge.json')); os.environ['LENS_DD_CMD'] = 'false'
            open(mf, 'w').write('правка\n'); say(commitmsg(mf) == 0, 'п. 20: модель недоступна → коміт іде')
        finally:
            os.chdir(cwd); os.environ.pop('LENS_DD_CMD', None); g('reset', '-q', '--hard')
            if cmd0: os.environ['LENS_DD_CMD'] = cmd0
        if old is not None: os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = old
        # п. 17 «дроби, не стискай» (QR CC-28)
        rows = ['| `t%02d` | %s |' % (i, ('слово%d опис приладу довгий ' % i) * 9) for i in range(60)]; sec = lambda rr: '# D\n\n## Прилади\n\n' + '\n'.join(rr) + '\n'
        a17 = sec(rows); short = [rows[0][:90] + ' |'] + rows[1:]
        say(len(a17.encode()) > .85 * 16384 and any('вкорочено' in x for x in squeeze('lens/T.md', a17, sec(short + ['| `new` | новий прилад |']))), 'п. 17: під стелею рядок вкорочено + дописано новий → ✗')
        say(squeeze('lens/T.md', a17, sec(short)) == [], 'п. 17: лише вкорочено, нового нема (прополка) → тиша')
        say(squeeze('lens/T.md', a17, sec(rows[1:] + ['| `new` | новий прилад |'])) == [], 'п. 17: закритий рядок прибрано цілком → тиша')
        say(squeeze('lens/T.md', sec(rows[:20]), sec(short[:20] + ['| `new` | новий прилад |'])) == [], 'п. 17: розділ далеко від стелі → тиша')
        l17 = '| `tool.py` | суддя ряду «Смуга»: міряє край, темп і кінці руху, стереже дотик під час прокрутки, ловить зсув капсули на вузькому екрані |'
        s17 = '# T\n## Таблиця\n' + l17 + '\n'; n17 = s17.replace(l17, '| `tool.py` | суддя ряду «Смуга»: міряє край і темп |')
        say(any('стиснуто' in x for x in squeeze('lens/T.md', s17 + 'дотик капсули, край екрана, прокрутки, вузькому, темп руху\n', n17 + 'дотик капсули, край екрана, прокрутки, вузькому, темп руху\n')), 'п. 17в: рядок стиснуто далеко від стелі → ✗ (Routes lost, QR CC-28)')
        say(squeeze('lens/T.md', s17, n17, None, set(sq_tri(l17))) == [], 'п. 17в: деталь переїхала в інший файл того ж коміту → тиша')
        say(squeeze('lens/T.md', s17, s17.replace(l17 + '\n', '')) == [], 'п. 17в: рядок прибрано цілком → тиша')
        say(squeeze('lens/X_CHERGA.md', s17, n17) == [], 'п. 17в: черга — рядок і має коротшати → тиша')
        say(squeeze('lens/T.md', s17, s17.replace('дотик', 'палець')) == [], 'п. 17в: правка одного слова → тиша')
        say(squeeze('sessions/T.md', a17, sec(short + ['| `new` | x |'])) == [], 'п. 17: самері — не тут (п. 14б)')
        q17 = '| `A-1` | пункт (Konst 14.12: «довгострокова система сезонної персоналізації»; далі опис кроку) |\n'
        say(any('зникла цитата' in x for x in squeeze('lens/Q.md', q17, q17.replace('«довгострокова система сезонної персоналізації»; ', ''))), 'п. 17: з правленого рядка зникла цитата Konst → ✗ (QR 071be40)')
        say(squeeze('lens/Q.md', q17, q17.replace('«довгострокова система сезонної персоналізації»; ', ''), lambda z: True) == [], 'п. 17: цитата жива деінде в репо → тиша')
        open(d + '/lens/Q.md', 'w').write(q17); g('add', 'lens/Q.md'); g('-c', 'core.hooksPath=/dev/null', '-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'q')
        open(d + '/lens/Q.md', 'w').write(q17.replace('«довгострокова система сезонної персоналізації»; ', '')); g('add', 'lens/Q.md')
        cm17 = lambda m: subprocess.run(['git', '-C', d, '-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', m + '\n\nClaude-Session: https://claude.ai/code/session_X'], capture_output=True, text=True)
        r = cm17('правка'); say(r.returncode != 0 and 'п. 17' in r.stderr, 'п. 17: справжній git commit без «стиснено:» → зупинено')
        r = cm17('правка\n\nстиснено: цитата переїхала в бриф пункту'); say(r.returncode == 0, 'п. 17: рядок «стиснено: …» → пройшов')
        # 23 · рецепт із готовим кодом доводиться збіркою (справжній git commit)
        os.makedirs(d + '/kernel/cookbook/build', exist_ok=True); v23 = d + '/kernel/cookbook/Lens_iOS_cookbook_1_platform.md'; b23 = '**Брати:** межі\n**Приклад, не копіювати:** вигляд\n**Іспит рецепту:** 25.12.2026 · x\n**Звірено з рецептами:** нема — шукав: завіса\n'
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import cookbook_build as bld
        a23 = '## A9. Х\n**Узяти готове:** `QR-Lens:tools/a.html`\n' + b23; open(v23, 'w', encoding='utf-8').write(a23); g('add', '-A')
        r = cm17('рецепт'); say(r.returncode != 0 and 'п. 23' in r.stderr, 'п. 23: рецепт із готовим кодом без збірки → коміт зупинено')
        t23 = b'--task --app'; open(d + '/kernel/cookbook/build/A9.mjs', 'wb').write(t23); hh = lambda t: {'text': bld.text_hash(t), 'test': bld.h(t23), 'date': '25.12.2026'}; st23 = lambda t, **b: open(d + '/' + bld.STAMPS, 'w').write(json.dumps({'A9': {**hh(t), 'code': 'c', 'teeth': 2, **b}}))
        st23(cb_recipes(a23)['A9']); g('add', '-A'); r = cm17('рецепт'); say(r.returncode != 0 and 'сліпої збірки не було' in r.stderr, 'п. 23: зібрано, а сліпої збірки не було → зупинено')
        st23(cb_recipes(a23)['A9'], blind={**hh(cb_recipes(a23)['A9']), 'model': 'm', 'ok': True}); g('add', '-A'); r = cm17('рецепт'); say(r.returncode == 0, 'п. 23: печатка й сліпа збірка на цьому тексті → пройшов: ' + r.stderr[:120])
        open(v23, 'w', encoding='utf-8').write(a23.replace('готове:**', 'готове, без одного рядка:**')); g('add', '-A'); r = cm17('правка'); say(r.returncode != 0 and 'текст змінився' in r.stderr, 'п. 23: текст змінився після збірки → зупинено')
        r = cm17('правка\n\nзбірка: лише слово, коду не чіпає'); say(r.returncode == 0, 'п. 23: рядок «збірка: чому ні» → пройшов')
        g('rm', '-rqf', 'kernel/cookbook'); g('-c', 'core.hooksPath=/dev/null', '-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'прибрано'); __import__('shutil').rmtree(d + '/kernel/cookbook', ignore_errors=True)
        # 18 · рецепт складає іспит
        p18 = '**Брати:** межі\n**Приклад, не копіювати:** вигляд\n'
        r18 = lambda n, w, ex='', parts=p18: f'## A{n}. Рецепт {n}\n' + ' '.join(f'{w}{i} крок' for i in range(90)) + '\n' + parts + ex + '\n'
        x18 = '**Іспит рецепту:** 22.12.2026 · удвох'; C = cb_recipes
        say(any('A9: новий' in x for x in cb_exam(C(r18(1, 'а')), C(r18(1, 'а') + r18(9, 'б')))), 'п. 18: новий рецепт без іспиту → ✗')
        say(cb_exam(C(r18(1, 'а')), C(r18(1, 'а') + r18(9, 'б', x18))) == [], 'п. 18: новий з рядком іспиту → тиша; старий без іспиту, не чіпаний → тиша')
        say(any('A9: новий' in x for x in cb_exam(C(r18(1, 'а')), C(r18(1, 'а') + r18(9, 'б', '\n```\n' + x18 + '\n```\n')))), 'п. 18: рядок іспиту лише в блоці коду → ✗')
        k18 = '### К-20 (cand.) · Запис\n' + ' '.join(f'в{i} крок' for i in range(90)) + '\n'
        say(len(x := cb_exam(C(r18(1, 'а')), {**C(r18(1, 'а')), **C('# Л\n' + k18)})) == 1 and 'К-20: новий' in x[0], 'п. 18: новий запис лотка без іспиту → ✗, частин не вимагає (К-20, 01.01.2027)')
        say(cb_exam({}, C(k18 + x18 + '\n')) == [] and C('### A1 x\n') != None and 'К-20' in C('### K-20 · латинська K\n'), 'п. 18: запис лотка з іспитом → тиша')
        say(any('переписано' in x for x in cb_exam(C(r18(1, 'а', x18)), C(r18(1, 'в', x18)))), 'п. 18: переписано, дата іспиту стара → ✗')
        say(cb_exam(C(r18(1, 'а', x18)), C(r18(1, 'в', x18.replace('22', '23')))) == [], 'п. 18: переписано й іспит новий → тиша')
        say(cb_exam(C(r18(1, 'а')), C(r18(1, 'а').replace('а5 крок', 'а5 інший крок'))) == [], 'п. 18: дрібна правка → тиша')
        n18 = lambda parts: cb_exam({}, C(r18(9, 'б', x18, parts)))
        say(any('нема частини' in x and 'Брати' in x and 'Приклад' in x for x in n18('')), 'п. 18 (крок 5): новий рецепт без обох частин → ✗')
        say(any('нема частини' in x and 'Брати' not in x for x in n18('**Брати:** межі\n')) and any('Приклад, не' not in x for x in n18('### Приклад, не копіювати\nвигляд\n')), 'п. 18 (крок 5): лише одна частина → ✗ про другу')
        say(n18(p18) == [] and n18('### Брати (межі платформи)\nа\n### Приклад, не копіювати\nб\n') == [], 'п. 18 (крок 5): обидві частини (рядком чи підзаголовком) → тиша')
        say(n18('**Брати:** межі\n**Приклад, не копіювати:** нема — чиста механіка, вигляду нема\n') == [], 'п. 18 (крок 5): «нема — чому» → тиша')
        say(any('Приклад' in x for x in n18('**Брати:** межі\nПриклад, не копіювати: нема\n**Приклад, не копіювати:** нема\n')), 'п. 18 (крок 5): «нема» без «чому» → ✗')
        say(cb_exam(C(r18(1, 'а', parts='')), C(r18(1, 'а', parts=''))) == [] and any('нема частини' in x for x in cb_exam(C(r18(1, 'а', x18, '')), C(r18(1, 'в', x18.replace('22', '23'), '')))), 'п. 18 (крок 5): старий незмінений → тиша; переписаний без частин → ✗ і з новим іспитом')
        # 22 · новий рецепт знає сусідів (лоток теж)
        a22, k22 = '## A130. Скло\nтекст\n', '### К-18 (cand.) · Вікно спалахує\nтекст\n'
        say(any('К-18' in x for x in cb_twins([a22], [a22, k22])), 'п. 22: новий запис лотка без сусідів → ✗ (справжній випадок К-18)')
        say(cb_twins([a22], [a22, k22 + '**Звірено з рецептами:** `A130` — там скло, тут тінь\n']) == [], 'п. 22: сусіда названо → тиша')
        say(any('К-18' in x for x in cb_twins([a22], [a22, k22 + '```md\n**Звірено з рецептами:** `A130` — там скло, тут тінь\n```\n'])), 'п. 22: рядок звірки лише в блоці коду → ✗ (Sol 26.12 №1)')
        say(any('К-18' in x for x in cb_twins([a22], [a22, k22 + '**Звірено з рецептами:** `A999` — вигаданий\n'])), 'п. 22: названо рецепт, якого нема → ✗')
        say(cb_twins([a22], [a22, k22 + '**Звірено з рецептами:** нема — шукав: спалах, блим\n']) == [], 'п. 22: «нема — шукав: …» → тиша')
        say(cb_twins([a22, k22], [a22, k22 + 'правка\n']) == [], 'п. 22: старий запис → тиша')
        tw22 = '**Звірено з рецептами:** `A130` — там скло, тут тінь\n'; ok22 = lambda new, old=(a22,): cb_twins(list(old), [a22] + new) == []
        for good, t in ((['## A150. X\n### CSS\n' + tw22], 'рядок після підзаголовка'), (['## A150. X\n' + tw22 + '### A150.1 · y\nz\n'], 'підрозділ не стирає тіла'), (['```\n## A7. зразок\n```\n'], 'зразок у блоці коду — не рецепт'),
                        (['## A150. X\n**Звірено з рецептами:** Нема — шукав: блим\n'], '«Нема», коротке слово')):
            say(ok22(good), 'п. 22 (аудит 25.12): ' + t + ' → тиша')
        for bad22, t in ((['### К-20 (cand.) · a\n**Звірено з рецептами:** `К-21` — там інша причина\n### К-21 (cand.) · b\n**Звірено з рецептами:** `К-20` — там інша причина\n'], 'двоє нових називають одне одного'),
                         (['### К-20 (cand.) · a\n**Звірено з рецептами:** `A130`\n'], 'голий номер без слова'), (['### К-20 (cand.) · a\n**Звірено з рецептами:** нема — шукав: ......\n'], 'крапки замість слів'),
                         (['### К-20 (cand.) · a\n<!-- ' + tw22.strip() + ' -->\n'], 'звірка в коментарі'), (['## A130.3. Новий\nтекст\n'], 'дробовий номер — окремий рецепт'), (['### A89-б · x\n'], 'номер з літерою'),
                         (['### A**nn** (cand.) · x\n'], 'кандидат без номера'), (['### К-20 (cand.) · a\n**Звірено з рецептами:** `A130.99` — там інша причина\n'], 'вигаданий дробовий сусід'), (['### К-20 (cand.) · a\n**Звірено з рецептами:** `К-20` — там інша причина\n'], 'назвав сам себе')):
            say(not ok22(bad22), 'п. 22 (аудит 25.12): ' + t + ' → ✗')
        say(cb_exam(C('# T\n' + r18(1, 'а')), C('# T\n```\n## A7. зразок у коді\n```\n' + r18(1, 'а'))) == [], 'п. 18: заголовок у блоці коду — не рецепт')
        os.makedirs(d + '/kernel/cookbook'); v18 = d + '/kernel/cookbook/Lens_iOS_cookbook_4_t.md'; open(v18, 'w').write(r18(1, 'а')); g('add', 'kernel'); g('-c', 'core.hooksPath=/dev/null', '-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'cb')
        open(v18, 'a').write(r18(2, 'б')); g('add', 'kernel')
        r = cm17('рецепт\n\nіспит: лише перенос тексту, рішення Konst'); say(r.returncode != 0 and 'п. 22' in r.stderr, 'п. 22: справжній git commit рецепта без сусідів → зупинено')
        r = cm17('Merge cookbook notes\n\nіспит: лише перенос тексту, рішення Konst'); say(r.returncode != 0 and 'п. 22' in r.stderr, 'п. 22 (аудит 25.12): слово «Merge» у заголовку звичайного коміту не вимикає суду')
        open(v18, 'a').write('**Звірено з рецептами:** `A1` — інша ознака\n'); g('add', 'kernel')
        r = cm17('рецепт'); say(r.returncode != 0 and 'п. 18' in r.stderr, 'п. 18: справжній git commit нового рецепта → зупинено')
        r = cm17('рецепт\n\nіспит: лише перенос тексту, рішення Konst'); say(r.returncode == 0, 'п. 18: рядок «іспит: …» → пройшов')
        # п. 19: нова мертва адреса сусіднього репо → ✗ з новою адресою; стара, що вже була в HEAD, — тиша
        up = tempfile.mkdtemp()
        try:
            for nm, fs in (('Prod', {'A.md': 'стара `Core:kernel/Lens_ZZ-9_brief.md`\n'}), ('Core', {'archive/Lens_kernel_BRIEF_ZZ-9_closed.md': 'x\n', 'kernel/ok.md': 'x\n'})):
                g9 = lambda *a: subprocess.run(['git', '-C', f'{up}/{nm}', *a], capture_output=True, check=True)
                for f, t in fs.items(): os.makedirs(os.path.dirname(f'{up}/{nm}/{f}'), exist_ok=True); open(f'{up}/{nm}/{f}', 'w').write(t)
                g9('init', '-q'); g9('add', '.'); g9('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'init')
            P = f'{up}/Prod'; w9 = lambda s: open(P + '/A.md', 'w').write('стара `Core:kernel/Lens_ZZ-9_brief.md`\n' + s)
            ck = lambda: [x for x in check(P, 'git add -A && git commit -m x') if 'нікуди не веде' in x]
            w9('ще `Core:kernel/ok.md` і `Core:kernel/new.md` (буде)\n'); say(ck() == [], 'п. 19: стара мертва, жива й «(буде)» → тиша')
            w9('див. `Core:kernel/Lens_ZZ-9_brief.md:3`\n'); r = ck(); say(len(r) == 1 and 'Core:archive/Lens_kernel_BRIEF_ZZ-9_closed.md' in r[0], 'п. 19: нова мертва адреса → ✗ з новою адресою')
            w9('ще `Core:kernel/new.md` (буде)\n'); g9 = lambda *a: subprocess.run(['git', '-C', P, *a], capture_output=True, check=True); g9('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qam', 'b')
            w9('ще `Core:kernel/new.md`\n'); say(len(ck()) == 1, 'п. 19: знято позначку «(буде)», файла нема → ✗ (Sol №2)')
            g9('add', 'A.md'); w9('ще `Core:kernel/ok.md`\n'); cp = [x for x in check(P, PRE) if 'нікуди не веде' in x]
            say(len(cp) == 1, 'п. 19: pre-commit судить зібране, не робочу копію (Sol №1)')
        finally: shutil.rmtree(up, ignore_errors=True)
        # REV-7 Г3: ⚠ doc_health без власника (CLAUDE.md > 200 рядків, M1) → ✗ сторожа; повернув як було → тиша (окреме чисте репо)
        os.environ.pop('LENS_DOCH_OFF', None); d3 = tempfile.mkdtemp()
        try:
            g3 = lambda *a: subprocess.run(['git', '-C', d3, *a], capture_output=True, check=True)
            g3('init', '-q'); open(d3 + '/README.md', 'w').write('x\n'); g3('add', '.'); g3('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'init')
            say(not any('Г3' in x for x in check(d3, 'git add -A && git commit -m x')), 'Г3: документи ✓ → тиша')
            open(d3 + '/CLAUDE.md', 'w').write('рядок\n' * 230); g3('add', 'CLAUDE.md')   # doc_health міряє файли індексу — pre-commit бачить зібране
            r = check(d3, 'git add CLAUDE.md && git commit -m x'); say(any('без власника' in x and 'Г3' in x for x in r), 'Г3: ⚠ doc_health без власника → ✗ (як env_check продукту)')
        finally:
            shutil.rmtree(d3, ignore_errors=True); os.environ['LENS_DOCH_OFF'] = '1'
    finally:
        shutil.rmtree(d)
    os.environ.pop('LENS_DOCH_OFF', None)
    print(f'─── commit_files selftest: {ok}/{n} ───')
    return ok == n


HOOK = ('#!/bin/sh\n# поставив lens-governance:tools/claude-code/hooks/commit_files.py install — REV-7 Д2: сторож файлів коміту по індексу\n'
        '# (гачок Claude Code бачить стан ДО команди: «правка && git commit» його обходили)\n'
        'python3 "{me}" precommit "$(git rev-parse --show-toplevel)" || exit 1\n')

def precommit(top):
    """git pre-commit: те саме, що check(), але по зібраному індексу — після `git add` і правок тієї ж команди."""
    if os.environ.get('LENS_PRECOMMIT_OFF') == '1': return 0   # свідомий обхід — лише руками, рядком у самері
    bad = check(top, PRE)
    if os.environ.get('HOOK_INJECT') != '1':   # п. 21
        try:
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import asset_same, datetime
            res = asset_same.staged(top); day = os.environ.get('LENS_ASSET_DAY') or datetime.date.today().isoformat()
        except Exception as e: res, day = [], ''; print(f'ⓘ п. 21 (ресурс без джерела) не судив: {type(e).__name__}: {e}', file=sys.stderr)
        if res and day >= asset_same.SHADOW: bad += ['п. 21: ' + x for x in res]
        elif res:
            print(f'⚠ п. 21: ресурс без джерела (до {asset_same.SHADOW} лише попереджаю, далі — зупинка коміту):', file=sys.stderr)
            for x in res[:6]: print('  · ' + x, file=sys.stderr)
    if bad:
        print('✗ коміт зупинено сторожем файлів (git pre-commit, REV-7 Д2 — індекс, не стан до команди):', file=sys.stderr)
        for b in bad[:8]: print('  · ' + b, file=sys.stderr)
        return 1
    return 0

MSG_HOOK = ('#!/bin/sh\n# поставив lens-governance:tools/claude-code/hooks/commit_files.py install — REV-7 Д8: коміт хмарної сесії — з трейлером Claude-Session\n'
            'python3 "{me}" commitmsg "$1" || exit 1\n')

SQ_NEAR, SQ_CUT = .85, 60
SQ_SKIP = re.compile(r'(^|/)(archive|sessions|summary|journal|reviews)/|HOOK_JOURNAL|_AUDIT|_HISTORY')   # історія й журнали; самері — п. 14б


SQ_LIST = re.compile(r'_CHERGA\.md$|CHERGA\.md$|_brief\.md$|(^|/)shots/|WARN_OWNERS|_delta')   # списки, де рядок і має коротшати: закрите, стан, хід
SQ_SELF = re.compile(r'session_summary|_SUMMARY_')   # рядок індексу про самері: «живе» → «попереднє» вкорочують законно


def sq_tri(t):
    """Фрази по 3 слова: у великому файлі окремі слова зрізаного хвоста майже завжди є ще десь (проба 22.12: міра Routes «зникло 30 % слів»
    пропустила зрізані 40 % рядка в копіях 5 репо), а фраза — ні."""
    w = re.findall(r'\w+', t.lower()); return [tuple(w[i:i + 3]) for i in range(len(w) - 2)]


def squeeze(f, prev, new, alive=None, moved=frozenset()):
    """П. 17: → [текст ✗]. alive(шматок цитати) → bool: чи є він деінде в репо (None — лише новий файл).
    moved — фрази всіх доданих рядків цього коміту: перенесене в інший файл не втрачено.
    (в) — будь-де, не лише під стелею (💡 Routes 21.12.2026, `Routes:tools/doc_health.py` `lost`; Konst QR CC-28 22.12: «щоб працювало в ядрі,
    для всіх продуктів»): рядок ≥ 120 знаків став коротшим на ≥ 20 % (і ≥ 60 знаків), ≥ 25 % його фраз (і ≥ 8) зникли.
    Замір: ≈ 2 100 комітів п'яти репо (з 01.12; AE — з 15.11) — 31 рядок, більшість справді зрізані «щоб улізло». Прибраний цілком рядок — не сюди (прополка)."""
    import difflib
    if not prev or prev == new or SQ_SKIP.search(f): return []
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import doc_health as dh
    m1 = f == 'CLAUDE.md' or f.endswith('claude-code/PROFILE.md')
    def secs(t):
        out = {}
        for x in ([t] if m1 else re.split(r'(?m)^(?=#{1,3} )', re.sub(r'(?ms)^```.*?^```', '', t))):
            h = 'файл цілком' if m1 else x.splitlines()[0] if x.startswith('#') else 'початок файла'
            out[h] = out.get(h, '') + x
        out['блоки коду'] = '\n'.join(re.findall(r'(?ms)^```.*?^```', t))   # карта-дерево (AE REPO_LAYOUT) живе в ```: стелі розділу не має, (в) — судить
        return out
    norm = lambda t: ' '.join(re.findall(r'\w+', t.lower()))
    def sim(x, y):   # спершу дешеві верхні межі — точна мірка лише кандидатам
        m = difflib.SequenceMatcher(None, x[:400], y[:400], autojunk=False)
        return m.ratio() if m.real_quick_ratio() > .5 and m.quick_ratio() > .5 else 0
    was, now, bad, alln = secs(prev), secs(new), [], None
    for h, o in was.items():
        w = now.get(h)
        if w is None or w == o: continue
        ol, wl = o.splitlines(), w.splitlines()
        so, sw = set(ol), set(wl)
        rem = [x for x in ol if x not in sw and len(x) >= 40]; add = [x for x in wl if x not in so and x.strip()]
        size, cap = (len(o), 20000) if m1 else (len(o.encode()), dh.M3_KB * 1024)
        near = size >= SQ_NEAR * cap and h != 'блоки коду'
        far = not SQ_LIST.search(f) and len(rem) * len(add) <= 20000   # (в); велика переробка файла — не порядкове порівняння
        if not near and not far: rem = [x for x in rem if 'Konst' in x and '«' in x]   # далеко від стелі судимо лише цитати
        cut, grown, ex, used, have = 0, 0, '', set(), None
        for x in rem:
            q, i = max(((sim(x, y), i) for i, y in enumerate(add) if i not in used), default=(0, -1))
            if q < .5: continue   # рядок прибрано чи переписано заново — не «вкорочено»
            used.add(i); y = add[i]; d = len(x) - len(y)
            if d > 20: cut += d; ex = ex or x.strip()[:60]
            elif d < 0: grown -= d
            if far and len(x) >= 120 and d >= max(60, .2 * len(x)) and not SQ_SELF.search(x[:90]):   # (в) зміст рядка зник, а не переїхав
                if have is None: have = set(sq_tri(new)) | moved
                tr = sq_tri(x); z = [q3 for q3 in tr if q3 not in have]
                if len(z) >= max(8, .25 * len(tr)):
                    bad.append(f'{f}: рядок «{x.strip()[:60]}…» стиснуто ({len(x)} → {len(y)} знаків, зникло {len(z) * 100 // len(tr)} % фраз, напр. «{" ".join(z[len(z) // 2])}») — перенеси деталь цілою: підрозділ, дочірній файл')
            if 'Konst' in x:   # (б) цитата з правленого рядка
                for c in re.findall(r'«([^«»]{20,})»', x):
                    ps = [z for z in map(norm, re.split(r'…|\.\.\.', c)) if len(z.split()) >= 4]
                    if not ps: continue
                    if alln is None: alln = norm(new)
                    if not any(z in alln or (alive and alive(z)) for z in ps):
                        bad.append(f'{f}: з рядка зникла цитата Konst «{c[:70]}» — поверни (рядок «{x.strip()[:40]}…») або дай їй дім')
        grown += sum(len(y) for i, y in enumerate(add) if i not in used)
        if cut >= SQ_CUT and grown and near:
            bad.append(f'{f} «{h.strip("# ")[:50]}»: під стелею вкорочено {cut} знаків («{ex}…»), щоб уліз новий текст — не стискай: ' +
                       ('перенеси тему в rules/ з paths: чи окремий документ + вказівник' if m1 else 'поділи розділ на ### за змістом або винеси тему в свій файл + вказівник'))
    return bad


def squeezed(top):
    """П. 17 по індексу: усі змінені .md проти HEAD."""
    cache = {}
    def alive(z):
        if 't' not in cache:
            t = subprocess.run(['git', '-C', top, 'grep', '--cached', '-h', '-I', '«', '--', '*.md', '*.py', '*.sh', '*.js', '*.mjs', '*.html', '*.css'], capture_output=True).stdout.decode('utf-8', 'replace')
            cache['t'] = ' '.join(re.findall(r'\w+', t.lower()))
        return z in cache['t']
    out = []
    moved = set(sq_tri('\n'.join(l[1:] for l in git(top, 'diff', '--cached', '-U0').splitlines() if l.startswith('+'))))
    for f in zlist(top, 'diff', '--cached', '--name-only', '--diff-filter=M', '--', '*.md'):
        out += squeeze(f, git(top, 'show', 'HEAD:' + f), git(top, 'show', ':' + f), alive, moved)
    return out


CB_VOL = re.compile(r'^kernel/cookbook/Lens_[^/]*cookbook_[1-6]_[^/]*\.md$')
CB_HEAD = re.compile(r'^#{2,3}\s+([ABT]\d+)[. ·]')
CB_TRAY = re.compile(r'^#{2,3}\s+[КK](-\d+)(?![\w-])')   # запис лотка: іспит — так само (Konst 01.01.2027; `К-20` лишився без нього)
CB_EXAM = re.compile(r'Іспит рецепту:\*{0,2} (\d\d\.\d\d\.\d{4}[^\n]*)')
# RECIPE-1 крок 5: дві частини рецепта — підзаголовок «### …» або жирний рядок «**…:**»
CB_TAKE = re.compile(r'(?m)^(?:#{3,6}[ \t]+|\*\*)Брати(?=[ \t]*(?:[:*(—]|$))')
CB_SAMPLE = re.compile(r'(?m)^(?:#{3,6}[ \t]+|\*\*)Приклад, не копіювати([^\n]*)')


def cb_recipes(text):
    """Том кукбуку → {номер: текст рецепта} (до наступного рецепта чи заголовка рівня 1–2; блоки коду заголовками не вважаємо)."""
    out, cur, code = {}, None, False
    for l in text.splitlines():
        if l.startswith('```'): code = not code
        m = None if code else CB_HEAD.match(l) or CB_TRAY.match(l)
        if m: cur = m.group(1) if m.group(1)[0] != '-' else 'К' + m.group(1); out.setdefault(cur, [])
        elif not code and re.match(r'^#{1,2} ', l): cur = None
        if cur: out[cur].append(l)
    return {k: '\n'.join(v) for k, v in out.items()}


def cb_rewritten(was, t):
    """Переписано суттєво? → % нових фраз (поріг п. 18: ≥ 60 фраз і ≥ 30 %) або 0."""
    a, b = set(sq_tri(was)), sq_tri(CB_EXAM.sub('', t)); z = [x for x in b if x not in a]
    return 0 if len(z) < max(60, .3 * len(b)) else len(z) * 100 // len(b)


def cb_exam(old, new):
    """П. 18: old / new — {номер: текст} усіх томів до і після → [текст ✗]. Новий чи переписаний рецепт: іспит і дві частини («Брати» · «Приклад, не копіювати»)."""
    bad = []
    for k, t in new.items():
        nf = lambda x: re.sub(r'(?ms)^```.*?(?:^```|\Z)', '', x); ex, was = CB_EXAM.findall(nf(t)), old.get(k)   # зразок рядка в блоці коду — не іспит (Sol 29.12.2026)
        cmd = f'python3 tools/claude-code/cookbook_check.py exam {k} --task "що просить Konst в іншому продукті"'
        if was == t: continue
        if was is not None:
            pc = cb_rewritten(was, t)
            if not pc: continue
        miss = [] if CB_TAKE.search(nf(t)) or k[0] == 'К' else ['«**Брати:**» (межі платформи, пастки, заміри)']
        m = CB_SAMPLE.search(nf(t))
        if k[0] != 'К' and (not m or re.match(r'(?i)[\s:*]*нема(?!\w)(?!\s*[—–-]\s*\S.{3,})', m.group(1))):
            miss.append('«**Приклад, не копіювати:**» (вигляд того продукту; вигляду нема — «Приклад, не копіювати: нема — чому»)')
        if miss: bad.append(f'{k}: у рецепті нема частини — допиши рядком чи підзаголовком: ' + ' і '.join(miss))
        if was is None:
            if not ex: bad.append(f'{k}: новий рецепт без іспиту — {cmd}, вирок на кожне зауваження, рядок «**Іспит рецепту:** ДД.ММ.РРРР · хто · прийнято N з M» у кінець рецепта')
        elif not set(ex) - set(CB_EXAM.findall(nf(was))):
            bad.append(f'{k}: рецепт переписано (нових фраз {pc} %), а іспит старий чи його нема — {cmd}, нова дата в рядку «Іспит рецепту»')
    return bad


CB_ALL = re.compile(r'^kernel/cookbook/Lens_[^/]*cookbook_([1-6]|delta)_[^/]*\.md$')
CB_NEW = re.compile(r'^(#{2,4})\s+((?:[ABT]|[КK]-)\d+(?:\.\d+)?(?:-б)?|[ABT]\*\*\w+\*\*[^\n]*)(?=[. ·(:]|$)')
CB_TWIN = re.compile(r'Звірено з рецептами:\*{0,2}[ \t]*(\S[^\n]*)')


def cb_twins(old, new):
    """П. 22 (пропуск Konst 25.12.2026: К-18 про спалах записано без жодного слова про A130 і A140): old / new — тексти всіх томів і лотка → [текст ✗].
    Новий рецепт називає сусідів: «**Звірено з рецептами:** `A130` — чим інше» або «нема — шукав: слова»."""
    def heads(texts):
        # Рецепт триває до заголовка свого рівня чи вищого; `### A134.1` усередині `## A134` — його підрозділ, `## A67.1` — окремий рецепт. Блоки коду й <!-- --> не судимо.
        out = {}
        for t in texts:
            cur, lvl, code = None, 0, False
            for l in re.sub(r'<!--.*?-->', '', t, flags=re.S).splitlines():
                if l.startswith('```'): code = not code; continue
                if code: continue   # зразок рядка в блоці коду — не звірка (Sol 26.12.2026 №1)
                h = re.match(r'^(#+) ', l)
                m = h and CB_NEW.match(l); k = m and m.group(2).replace('K-', 'К-')
                if k and not (cur and len(h.group(1)) > lvl and k.startswith(cur + '.')): cur, lvl = k, len(h.group(1)); out.setdefault(cur, [])
                elif h and len(h.group(1)) <= lvl: cur = None
                elif cur: out[cur].append(l)
        return {k: '\n'.join(v) for k, v in out.items()}
    was, now, bad = heads(old), heads(new), []
    for k in [x for x in now if x not in was]:
        m = CB_TWIN.search(now[k]); t = m.group(1) if m else ''
        # Сусід — рецепт, що вже БУВ (двоє нових не зараховують одне одного), і слово, чим він інший.
        ids = [x for x in re.findall(r'(?<![\w.-])((?:[ABT]|К-)\d+(?:\.\d+)?(?:-б)?)(?![\w-]|\.\d)', t) if x != k and x in was]
        why = re.sub(r'`[^`]*`|\([^)]*\)|(?:[ABT]|К-)\d+[\d.]*|[\W_]+', '', t)
        if not (ids and len(why) >= 8) and not re.match(r'(?i)нема(?:є)?\b.{0,12}шукав\S*:?\s+\W*\w{4,}', t):
            bad.append(f'{k}: новий рецепт не звірено з наявними — грепни індекс і томи за ознакою (`cookbook_check.py find "що на екрані"`), тоді рядок «**Звірено з рецептами:** `A130` — чим інше» (рецепт, що вже був, і хоч кілька слів) або «нема — шукав: слова»')
    return bad


def cb_twined(top):
    # Git не відповів — кажемо, а не мовчимо зеленим (Sol 25.12.2026).
    if subprocess.run(['git', '-C', top, 'diff', '--cached', '--quiet', '--', 'kernel/cookbook'], capture_output=True).returncode not in (0, 1): raise RuntimeError('git diff --cached не відповів')
    fs = [f for f in zlist(top, 'ls-files', '--', 'kernel/cookbook') if CB_ALL.match(f)]
    if not set(fs) & set(zlist(top, 'diff', '--cached', '--name-only')): return []
    had = [f for f in zlist(top, 'ls-tree', '-r', '--name-only', 'HEAD', '--', 'kernel/cookbook') if CB_ALL.match(f)]
    old, new = [git(top, 'show', 'HEAD:' + f) or '' for f in had], [git(top, 'show', ':' + f) or '' for f in fs]
    bad = cb_twins(old, new)
    if not bad: cb_hint(top, old, new)
    return bad


def cb_hint(top, old, new):
    """П. 22: сусідів названо — чи не забуто схожого. Лише ⓘ: доречність судить людина чи агент, не слово моделі."""
    tool = os.path.join(top, 'tools/claude-code/cookbook_check.py')
    if not os.path.exists(tool): return
    for k in [b.split(':')[0] for b in cb_twins(old, [CB_TWIN.sub('', t) for t in new])][:3]:
        head = re.search(r'^#{2,4}\s+' + re.escape(k) + r'[^\n]*(?:\n(?!#)[^\n]*)*', '\n'.join(new), re.M)
        if not head: continue
        try: got = subprocess.run([sys.executable, tool, 'find', head.group(0).splitlines()[0].lstrip('# ')[:160]], capture_output=True, text=True, timeout=40, cwd=top).stdout
        except Exception: continue
        miss = [x for x in dict.fromkeys(re.findall(r'(?<![\w.])((?:[ABT]|К-)\d+)', got.split('≈$')[0])) if x != k and x not in head.group(0)]
        if miss: print(f'ⓘ п. 22: {k} — за назвою схожі ще ' + ', '.join(miss[:4]) + '; не про те саме — нічого не роби, про те саме — назви в рядку «Звірено з рецептами»', file=sys.stderr)


def cb_examined(top):
    vols = [f for f in zlist(top, 'ls-files', '--', 'kernel/cookbook') if CB_ALL.match(f)]
    if not set(vols) & set(zlist(top, 'diff', '--cached', '--name-only')): return []
    def allr(ref, fs):
        out = {}
        for f in fs: out.update(cb_recipes(git(top, 'show', ref + f) or ''))
        return out
    return cb_exam(allr('HEAD:', [f for f in zlist(top, 'ls-tree', '-r', '--name-only', 'HEAD', '--', 'kernel/cookbook') if CB_ALL.match(f)]), allr(':', vols))


def cb_built(top):
    """П. 23: змінені рецепти з готовим кодом ⟂ печатка збірки (індекс, не диск)."""
    if not any(f.startswith('kernel/cookbook/') for f in zlist(top, 'diff', '--cached', '--name-only')): return []
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import cookbook_build as bld
    vols = [f for f in zlist(top, 'ls-files', '--', 'kernel/cookbook') if CB_VOL.match(f)]; tf = [f for f in zlist(top, 'ls-files', '--', bld.DIR) if f.endswith('.mjs')]
    had = zlist(top, 'ls-tree', '-r', '--name-only', 'HEAD', '--', 'kernel/cookbook')
    if not (set(vols) | set(tf) | set(had) | {bld.STAMPS}) & set(zlist(top, 'diff', '--cached', '--name-only')): return []
    def allr(ref, fs):
        out = {}
        for f in fs: out.update(cb_recipes(git(top, 'show', ref + f) or ''))
        return out
    show = lambda f: subprocess.run(['git', '-C', top, 'show', ':' + f], capture_output=True).stdout
    try: st = json.loads(show(bld.STAMPS) or b'{}')
    except ValueError: st = {}
    old, new, tt = allr('HEAD:', [f for f in had if CB_VOL.match(f)]), allr(':', vols), {os.path.basename(f)[:-4]: show(f) for f in tf}
    bad = bld.judge(old, new, st, tt, {os.path.basename(f)[:-4] for f in had if f.startswith(bld.DIR) and f.endswith('.mjs')})
    for k in tt:   # печатка чинна за текстом, а код продукту поруч уже інший (Sol №5)
        if k in new and k in st and not any(b.startswith(k + ':') for b in bad):
            n, src = bld.product(top, tt[k])
            p = os.path.join(top, bld.DIR, k + '.mjs')   # на диску інший тест, ніж в індексі, — його хеш не про цей коміт (Sol 02.01.2027 №6)
            if src and os.path.isfile(p) and open(p, 'rb').read() == tt[k] and bld.code_hash(top, k, new[k], src) != st[k].get('code'): bad.append(f'{k}: код {n} змінився після збірки — python3 tools/claude-code/cookbook_build.py run {k}')
    return bad


def commitmsg(path):
    """REV-7 Д8 (EquipLens S62): хмарна сесія (є CLAUDE_CODE_REMOTE_SESSION_ID) — повідомлення коміту мусить мати трейлер `Claude-Session:`
    (інакше коміт невидимий для `--grep` гачків і ревізії: у ядрі таких 14 з 602). Локально (змінної нема) — тиша."""
    if os.environ.get('HOOK_INJECT') == '1': return 0
    try: msg = open(path, encoding='utf-8', errors='replace').read()
    except OSError: return 0
    body = '\n'.join(l for l in msg.splitlines() if not l.startswith('#'))
    # Справжнє злиття видно зі стану репо, а не зі слова «Merge» у заголовку (Sol 25.12.2026; п. 17 і 18 — теж, 31.12.2026).
    merging = os.path.exists(git('.', 'rev-parse', '--git-path', 'MERGE_HEAD').strip() or '/nope') or 'This reverts commit' in body
    if not merging and not re.search(r'(?mi)^стиснено:[ \t]*\S.{14,}', body):   # п. 17
        try: sq = squeezed(git('.', 'rev-parse', '--show-toplevel').strip() or '.')
        except Exception as e: sq = []; print(f'ⓘ п. 17 (стискання) не судив: {type(e).__name__}: {e}', file=sys.stderr)   # збій приладу коміту не валить, але й не мовчить
        if sq:
            print('✗ коміт зупинено (п. 17 «дроби, не стискай»; свідомо — рядок «стиснено: що пішло й чому» у повідомленні коміту):', file=sys.stderr)
            for b in sq[:6]: print('  · ' + b, file=sys.stderr)
            return 1
    if not merging and not re.search(r'(?mi)^іспит:[ \t]*\S.{14,}', body):   # п. 18
        try: cb = cb_examined(git('.', 'rev-parse', '--show-toplevel').strip() or '.')
        except Exception as e: cb = []; print(f'ⓘ п. 18 (іспит рецепта) не судив: {type(e).__name__}: {e}', file=sys.stderr)
        if cb:
            print('✗ коміт зупинено (п. 18 «рецепт складає іспит», Lens_cookbook_INDEX «Як читати» п. 5; свідомо — рядок «іспит: <причина, від 15 знаків>» у повідомленні коміту):', file=sys.stderr)
            for b in cb[:6]: print('  · ' + b, file=sys.stderr)
            return 1
    if not merging:   # п. 22
        try: tw = cb_twined(git('.', 'rev-parse', '--show-toplevel').strip() or '.')
        except Exception as e: tw = []; print(f'ⓘ п. 22 (сусіди рецепта) не судив: {type(e).__name__}: {e}', file=sys.stderr)
        if tw:
            print('✗ коміт зупинено (п. 22 «новий рецепт знає своїх сусідів»):', file=sys.stderr)
            for b in tw[:6]: print('  · ' + b, file=sys.stderr)
            return 1
    if not merging and not re.search(r'(?mi)^збірка:[ \t]*\S.{14,}', body):   # п. 23
        try: bl = cb_built(git('.', 'rev-parse', '--show-toplevel').strip() or '.')
        except Exception as e: bl = [f'не зміг перевірити: {type(e).__name__}: {e}']   # не перевірено ≠ добре
        if bl:
            print('✗ коміт зупинено (п. 23 «рецепт із готовим кодом доводиться збіркою»; свідомо — рядок «збірка: чому ні» у повідомленні коміту):', file=sys.stderr)
            for b in bl[:6]: print('  · ' + b, file=sys.stderr)
            return 1
    if not re.match(r'\s*(Merge|Revert) ', body) and not re.search(r'(?mi)^щосесійне:[ \t]*\S.{14,}', body):   # п. 20
        try:
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import always_judge as aj
            top = git('.', 'rev-parse', '--show-toplevel').strip() or '.'; al, rc = aj.judge(top, aj.staged(top), True)
        except Exception as e: al, rc = [f'ⓘ суддя щосесійних упав ({type(e).__name__}: {e}) — не судив'], 0
        for b in al:
            if b.startswith('ⓘ'): print(b, file=sys.stderr)
        if rc == 1:
            print('✗ коміт зупинено (п. 20 «щосесійний файл — лише те, що змінює дії»; прибери чи заміни вказівником; знахідка хибна — рядок «щосесійне: лишаю … — чому» у повідомленні коміту):', file=sys.stderr)
            for b in [x for x in al if not x.startswith('ⓘ')][:8]: print('  · ' + b, file=sys.stderr)
            return 1
    if not os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID'): return 0
    if re.search(r'(?m)^Claude-Session:\s*\S', body) or re.match(r'\s*(Merge|Revert) ', body): return 0
    print('✗ коміт зупинено (git commit-msg, REV-7 Д8): нема трейлера «Claude-Session: https://claude.ai/code/session_…» — додай рядки атрибуції в кінець повідомлення', file=sys.stderr)
    return 1

def install(top):
    hp = os.path.join(top, git(top, 'rev-parse', '--git-path', 'hooks').strip())
    os.makedirs(hp, exist_ok=True); out = []
    for name, body in (('pre-commit', HOOK), ('commit-msg', MSG_HOOK)):
        f = os.path.join(hp, name)
        if os.path.exists(f) and 'commit_files.py' not in open(f).read():
            out.append(f'⚠ {f} уже є і не наш — не перезаписую'); continue
        open(f, 'w').write(body.format(me=os.path.abspath(__file__))); os.chmod(f, 0o755); out.append(f'✓ {name}: {f}')
    return ' · '.join(out)


if __name__ == '__main__':
    if sys.argv[1:] == ['selftest']:
        sys.exit(0 if selftest() else 1)
    if len(sys.argv) == 3 and sys.argv[1] == 'precommit':
        sys.exit(precommit(sys.argv[2]))
    if len(sys.argv) == 3 and sys.argv[1] == 'commitmsg':
        sys.exit(commitmsg(sys.argv[2]))
    if len(sys.argv) == 3 and sys.argv[1] == 'install':
        print(install(sys.argv[2])); sys.exit(0)
    print(__doc__)
