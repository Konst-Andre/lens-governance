#!/bin/bash
# живе доки: профіль Konst вимагає «ПІДСИЛЕННЯ ІНТЕРНЕТОМ» у плані (ЦИКЛ п.4). Дім — lens-governance:tools/claude-code/hooks/ (HOOK-2.5, 10.10.2026).
# Слово Konst 10.10: правило «шукай ззовні» в профілі є, а модель його рідко виконує — і не лише в UI: документація, API, протоколи, формати.
# Подія Stop: відповідь агента несе план (рядок «Мікроскоп» / «## План» / «**План»), а в цьому ході не було жодного WebSearch / WebFetch
# і нема рядка «практики не знайшов» → decision: block з причиною: пошукати (три рядки: практика · беремо · не беремо + джерело з датою)
# або одним рядком сказати, чому крок не вирішує форму. Раз на хід (stop_hook_active). Помилка розбору → тиша.
# Формат — code.claude.com/docs/en/hooks «Stop» (last_assistant_message, stop_hook_active, transcript_path), 09.10.2026.
# Друге правило (QR CC-15, Konst 16.10.2026: «кукбук — довідник, як інтернет, не інструкція»; агент читав рецепт як закон): план спирається на номер
# рецепта (A66, B3.2 …), а рядка синтезу «рецепт ⟂ світ ⟂ замір → рішення» нема → block: рецепт — точка старту, рішення — з трьох джерел.
# Рецептом вважається лише номер, що Є в індексі кукбуку (kernel/cookbook/Lens_cookbook_INDEX.md; A66.2 — бо є A66): номер версії застосунку
# «B65.1» (батч QR) — не рецепт (хибне ×2, журнал гачків 18.10.2026, QR CC-17 · CC-18). Індексу нема → як раніше, будь-який A/B-номер.
# Третє правило (SYN-1 тертя 3, ядро 07.12.2026; пропуск Konst 25.11 «Чому ти його не перевірив?» — посібник Adobe, S45): в останньому
#   справжньому повідомленні Konst є адреса (http…) → у цьому ході має бути інструмент ЧИТАННЯ, у вході якого є саме вона (WebFetch, агент
#   web-fetch, read_artifact, Bash з curl / wget / gh чи ЗАПУСКОМ python3 … refsite.py), або рядок «не читав — <чому>»; інакше block. WebSearch цього не
#   закриває — у тому й тертя. Edit / Write / NotebookEdit і Bash без них (напр. git commit з адресою чи назвою refsite.py) — не читання
#   (аудит sonnet 07.12.2026, знахідка 1: адреса, вписана в самері, закривала ворота без читання).
#   Назву без адреси («посібник Adobe») машина не бачить — свідомо (хибні спрацювання на будь-якій назві). Практика 07.12.2026: Stop-гачок
#   вимагає доказ у розмові, а не слів агента (dev.to marcindudekdev «the hook that won't let the agent say done»: транскрипт або файл-доказ,
#   за сніпетом пошуку; hexisteme.github.io «Stop hooks as behavioral gates», 13.06.2026: слід інструмента як друга умова). Межа «після
#   останнього повідомлення людини» — наш вибір. Не беремо: Stop-гачок на моделі — платно щозупинки й недетерміновано.
#   Розбір транскрипту впав → ворота адреси, класу, світу й «П10» мовчать (traceback у stderr — видно), ворота рецепта працюють далі (аудит S79 №2) (аудит, знахідка 3).
# Раз на хід: Claude Code на продовженні ставить stop_hook_active — другого блоку не буде; тому всі ворота, що не пройшли, ідуть ОДНИМ блоком
#   нумерованими причинами, і ворота адреси одразу просять рядок класу (аудит opus 09.12.2026 №3 · №8: блок класу глушив ворота плану, блок
#   адреси — ворота класу). Практика: усі ворота — один скрипт (hexisteme.github.io «Stop hooks as behavioral gates», 13.06.2026; там — return on first block);
#   усі причини одним блоком — наш вибір: на продовженні гачок мовчить.
# Четверте правило (XMODEL-1 §5 крок 4, «так» Konst 14.12, EquipLens S79; tools/claude-code/MODELS.md П10): план, а в ході нема ні `xreview.py run`,
#   ні навички external-review, ні рядка «П10: …» → нагадування; «крок не вирішує форму» глушить і його.
# Шосте правило («план не звірено зі світом», QR CC-32, Konst 24.12.2026: «полазив в світі, створив план, потім його перевірив ще раз світом… не тільки на вузькому
#   місці… це підходить до усього взагалі»): у ході з планом ≥ 2 звернення назовні (до плану і про готовий план) і рядок «світ ⟂ план: `<назва>` — взяв … ·
#   відкинув …», де КОЖНА назва в бектиках стоїть у запиті цього ходу — рядок не можна написати з голови. Порядок «до / після» машина не бачить (план — лише в
#   кінцевому тексті). Вихід — «крок не вирішує форму» або «практики не знайшов (запити: …)». Практика (пошук 24.12.2026): перевірка плану — ворота між планом і
#   виконанням (deepwiki vectara awesome-agent-failures 2.4.2; arxiv 2606.03115 SPOQ — помилку плану дешево виправити, дорого виконати; circleci.com «patterns of validation», 03.06.2026).
# Сьоме правило («повнота», Світло УЗ S6, Konst 24.12.2026: «щоб ти самостійно… розшукував дірки в логіці… щоб і не я самостійно все продумував до дрібниць»;
#   тексти пушів показано без двох випадків, які дає код збирача, — знайшлись лише на питання Konst): план → рядок «повнота: стани з `<джерело>` — … · додав … ·
#   мовчимо …», де джерело — в бектиках (файл, відповідь API), або «повнота: не стосується — <чому>». Чи перелік справді повний, машина не судить. Не бачить і
#   тексту чи списку, показаного без плану. Практика (24.12.2026, ui-skills.com «states»): кожен стан — або зроблено, або «не стосується» з причиною.
# П'яте правило («розвідка до плану», QR CC-32, «так» Konst 24.12.2026: «Чому розвідку завчасно не зробив в світі… в майбутньому, щоб такого траплялося
#   менше»): пошук у ході був, але про інше — білий спалах, — а план стояв на CSS `zoom`, про який не спитали нічого; переробка коштувала дня. Тепер:
#   план називає в бектиках механізм рушія з переліку ENGINE, якого нема в назвах рецептів індексу кукбуку → ця назва мусить бути в самому запиті
#   (WebSearch, WebFetch, агент), або рядок «механізм не новий: <чому>». Чому лише індекс і лише в бектиках: слово zoom траплялось у кукбуці й до A139, але про інше (Pinch-zoom).
#   Шукає сам агент або Haiku; Sonnet — не типово (Konst 24.12: «навіщо тобі там це робити, якщо ти можеш самостійно»). Механізму нема в переліку, а він підвів — допиши в ENGINE.
# Зуби: bash plan-web.sh selftest — 80 випадків (S67: + клас посилання, refsite.py як читання; аудит 09.12: + згадка ≠ запуск, сирий GitHub Konst, два ворота разом; 14.12: + ворота «П10»).
mode="${1:-stop}"
[ "$mode" = selftest ] && HOOK_IN="{}" || HOOK_IN="$(cat)"
export HOOK_IN PW_SELF="${BASH_SOURCE[0]}"
python3 - "$mode" <<'PY'
import json, re, sys, os, tempfile
PLAN = re.compile(r"(^|\n)\s*(#+\s*)?(\*\*)?\s*(План\b|Мікроскоп\b)", re.I)
NOTFOUND = re.compile(r"практики не знайшов\w*\s*\(?\s*запит\w*\s*:\s*[^\s)…]", re.I)   # лише з непорожнім переліком запитів (Sol №4; аудит 24.12 №1) — і лише коли запит у ході справді був
NOTFORM = re.compile(r"(^|\n)[\s*_>·-]*крок не вирішує форму", re.I)   # власним рядком про весь план: фраза всередині пункту — про підкрок, не про план (аудит 24.12)
P10 = re.compile(r"(^|\n)[\s*·-]*[ПP]10[\s*_]*:", re.I)   # рядок «П10: Sol — так / ні, чому» (skill external-review, XMODEL-1 §5 крок 4)
FULL = re.compile(r"(?:^|\n)[\s*_>·#\d.)-]*повнота[\s*_]*:[\s*_]*(?:не стосується[^\w\n]+\w[^\n]{8,}|[^\n]*`[^`\n]+`[^\n]{8,})", re.I)   # джерело станів у бектиках або причина (Konst 24.12)
XRUN = re.compile(r"xreview\.py\s+run\b")
RECIPE = re.compile(r"(?<![\w-])[AАBВ]\d{1,3}(\.\d+)?(?![\w])")
KNOWN = set()
try:
    _ix = os.path.join(os.path.dirname(os.path.abspath(os.environ.get('PW_SELF', ''))), '..', '..', '..', 'kernel', 'cookbook', 'Lens_cookbook_INDEX.md')
    KNOWN = set(re.findall(r"`([AB]\d+(?:\.\d+)?)`", open(_ix, encoding='utf-8').read()))
except Exception: pass
def ticks(t): return ' '.join(re.findall(r"`([^`\n]+)`", t)).lower()   # лише назви в бектиках: «Pinch-zoom» в індексі — не знання про `zoom`
INDEX_TXT = ''
try: INDEX_TXT = ticks(open(_ix, encoding='utf-8').read())
except Exception: pass
ENGINE = '''zoom env( 100vh dvh svh lvh sticky backdrop-filter mask-image clip-path overscroll-behavior touch-action scroll-snap scroll-timeline view-transition
 startviewtransition container-type content-visibility will-change color-mix @property anchor-name popover inert interpolate-size aspect-ratio user-scalable theme-color
 visualviewport innerheight getboundingclientrect elementfrompoint webgl webgpu offscreencanvas createimagebitmap serviceworker pushmanager setappbadge
 apple-touch-startup-image display-mode navigator.standalone resizeobserver intersectionobserver requestidlecallback wakelock clipboard storage.persist
 indexeddb broadcastchannel deviceorientation navigator.vibrate navigator.share webcodecs speculationrules'''.split()
NOTNEW = re.compile(r"механізм\w*((?:[\s,і]*`[^`\n]+`)*)\s+не\s+нов\w+\s*[:—–-]\s*\S.{7,}", re.I)
def excused(msg, nu):
    """«механізм `x` не новий: …» знімає лише названий; без назви — лише коли неспитаний механізм один (аудит 24.12 №4)."""
    ms = NOTNEW.findall(msg)
    if any(not m.strip() for m in ms) and len(nu) == 1: return []
    named = ticks(' '.join(ms)); return [n for n in nu if not has(n, named)]
UNITS = {'dvh', 'svh', 'lvh'}   # одиниця живе разом із числом: `100svh` (аудит 24.12 №3)
def has(name, text): return re.search((r"(?<![a-z_-])" if name in UNITS else r"(?<![\w-])") + re.escape(name) + (r"" if name.endswith('(') else r"(?![\w-])"), text) is not None
def unasked(msg, uses):
    """Механізми рушія з плану (у бектиках), яких нема ні в назвах рецептів, ні в жодному запиті цього ходу."""
    code = ticks(msg)
    asked = asks(uses)
    return [n for n in ENGINE if has(n, code) and not has(n, INDEX_TXT) and not has(n.rstrip('('), asked)]
WP = re.compile(r"(?:^|\n)[\s*_>·-]*світ\s*⟂\s*план\b([^\n]*)", re.I)   # лише на початку рядка: згадка в реченні — не звірка
WEBASK = re.compile(r"https?://|пошук|шукай|пошукай|знайди в (?:світі|інтернеті)|\bweb\b|search|release notes", re.I)
NOWEB = re.compile(r"\b(?:не|без|no|not|without)\s+(?:[\w']+\s+){0,2}?(?:web\s*search|web|search|пошук\w*|шукай|інтернет\w*)", re.I)   # заборона шукати — не розвідка (аудит 24.12 №2)
def outward(i):
    """Звернення назовні: пошук, сторінка або агент, якому доручено саме світ (локальний підрахунок файлів — ні; Sol №2–3)."""
    n, d = i.get('name'), i.get('input') or {}
    return n in ('WebSearch', 'WebFetch') or n in ('Agent', 'Task') and (d.get('subagent_type') == 'web-fetch' or bool(WEBASK.search(NOWEB.sub(' ', str(d.get('prompt', ''))))))
def asks(uses): return ' '.join(json.dumps(i.get('input') or {}, ensure_ascii=False) for i in uses if outward(i)).lower()
def unchecked(msg, uses):
    """Чого бракує звірці готового плану зі світом; None — звірено. Пошуки одним паралельним пучком — один прохід."""
    rows = WP.findall(msg); n = len({i.get('_m') for i in uses if outward(i)})
    if not rows: return 'нема рядка «світ ⟂ план: …»'
    if n < 2: return f'проходів назовні в ході {n}, а треба два: до плану і про готовий план (паралельний пучок — один)'
    a = asks(uses); out = [i for i in uses if outward(i)]
    late = asks([i for i in out if i.get('_m') != out[0].get('_m')]); told = []
    for r in rows:
        head = re.split(r"\s[—–-]\s", r, maxsplit=1); names = re.findall(r"`([^`\n]+)`", head[0])
        if not names: return 'у рядку «світ ⟂ план» нема назви рішення в бектиках до тире'
        if not re.search(r"взяв|взяла|беру|беремо|відкинув|відкинула|відкидаю|відкидаємо|не беремо", r, re.I): return 'у рядку «світ ⟂ план» нема висновку «взяв … · відкинув …»'
        miss = [x for x in names if not has(x.lower(), a)]
        if miss: return 'у запитах ходу нема ' + ', '.join('`' + x + '`' for x in miss[:3])
        told += names
    if not any(has(x.lower(), late) for x in told): return 'назви рішень є лише в першому проході — готовий план у світ не ходив'
    return None
LAT = str.maketrans('АВ', 'AB')
def recipes(msg):
    out = []
    for m in RECIPE.finditer(msg):
        t = m.group(0).translate(LAT)
        if not KNOWN or t in KNOWN or t.split('.')[0] in KNOWN: out.append(t)
    return out
URL = re.compile(r"https?://[^\s)>\]»“”’\"'`*…]+")
NOTREAD = {'Edit', 'Write', 'NotebookEdit', 'MultiEdit'}
NETCMD = re.compile(r"\b(curl|wget|gh)\b|\bpython3?(\s+-\S+)*\s+\S*refsite\.py\b")   # запуск refsite.py, не згадка (аудит 09.12 №2)
def reads(i):
    n = i.get('name', '')
    if n in NOTREAD: return False
    return n != 'Bash' or bool(NETCMD.search(str((i.get('input') or {}).get('command', ''))))
NOREAD = re.compile(r"не читав\s*[—–-]", re.I)
def ukey(u): return re.sub(r'^https?://(www\.)?', '', u.rstrip('.,;:!?')).rstrip('/')
def utext(x):
    c = (x.get('message') or {}).get('content')
    return c if isinstance(c, str) else ' '.join(i.get('text', '') for i in (c or []) if isinstance(i, dict))
def unread(d, msg):
    """SYN-1 тертя 3: адреси з останнього повідомлення Konst, яких не торкнувся жоден інструмент цього ходу."""
    if not d.get('transcript_path') or NOREAD.search(msg): return []
    L = [json.loads(l) for l in open(os.path.expanduser(d['transcript_path']), encoding='utf-8') if l.strip()]
    idx = [i for i, x in enumerate(L) if real_user(x)]
    if not idx: return []
    urls = [ukey(u) for u in URL.findall(utext(L[idx[-1]]))]
    if not urls: return []
    used = ' '.join(json.dumps(i.get('input', {}), ensure_ascii=False) for x in L[idx[-1]:] if x.get('type') == 'assistant'
                    for i in ((x.get('message') or {}).get('content') or []) if isinstance(i, dict) and i.get('type') == 'tool_use' and reads(i))
    return [u for u in dict.fromkeys(urls) if u and u not in used]
OWN = re.compile(r"github\.com/konst-andre|raw\.githubusercontent\.com/konst-andre|konstandre\.workers\.dev|claude\.ai/|konst-andre\.github\.io", re.I)
REFSITE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(os.environ.get('PW_SELF', '') or '.')), '..', 'refsite.py'))   # абсолютний: гачок живе й у сесіях продуктів
CLASS = re.compile(r"посилання\s*[:·—–-][^\n]*\b(зразок|довідка|наше)\b", re.I)
def unclassed(d, msg):
    """Посилання без класу (EquipLens S67, Konst 09.12: «щоб не переплутав, що посилання інформативне, або навпаки»): чужа адреса в останньому
    повідомленні Konst → у відповіді рядок «посилання: <домен> — зразок | довідка | наше: …»."""
    if not d.get('transcript_path') or CLASS.search(msg) or NOREAD.search(msg): return []
    L = [json.loads(l) for l in open(os.path.expanduser(d['transcript_path']), encoding='utf-8') if l.strip()]
    idx = [i for i, x in enumerate(L) if real_user(x)]
    if not idx: return []
    return [u for u in dict.fromkeys(ukey(u) for u in URL.findall(utext(L[idx[-1]]))) if u and not OWN.search(u)]
SYNTH = re.compile(r"рецепт(\s+[`*]*[AАBВTТ]?[\d.]+[`*]*)?(\s*\([^)\n]*\))?\s*[⟂+·]\s*світ|рецепт не стосується", re.I)

def real_user(x):
    if x.get('type') != 'user' or x.get('isMeta') or x.get('isCompactSummary'): return False
    c = (x.get('message') or {}).get('content')
    if isinstance(c, list) and any(isinstance(i, dict) and i.get('type') == 'tool_result' for i in c): return False
    t = c if isinstance(c, str) else ' '.join(i.get('text', '') for i in (c or []) if isinstance(i, dict))
    return bool(t.strip()) and not t.strip().startswith('<')

def verdict(d):
    """Усі ворота — одним блоком (раз на хід): причини нумеровано; одна — як є."""
    if d.get('stop_hook_active'): return None
    msg = d.get('last_assistant_message') or ''
    try: miss = unread(d, msg)
    except Exception: __import__('traceback').print_exc(); miss = []
    try: uc = unclassed(d, msg)
    except Exception: __import__('traceback').print_exc(); uc = []
    R = []
    if miss:
        R.append("Ворота «джерело Konst не прочитане» (SYN-1 тертя 3): в останньому повідомленні Konst є адреса, а в цьому ході її не прочитав жоден "
                 f"інструмент: {', '.join(miss[:3])}. Прочитай (WebFetch чи агент web-fetch; приватне — gh чи read_artifact), вписавши цю адресу у виклик, "
                 "і спирайся на прочитане (запис адреси через Edit / Write / git commit — не читання), "
                 "або одним рядком «не читав — <чому>». Пошук WebSearch цього не закриває. Чужий ефект чи компонент (демо, бібліотека) — "
                 f"`python3 {REFSITE} <адреса> <тека>`: сирці першими (і пакет npm GitHub-репо), техніки, шейдери, час кадру, кліп (EquipLens S67)."
                 + (" Тоді ж — рядок «посилання: <домен> — зразок | довідка | наше: …» (удруге в цьому ході ворота не спитають)." if uc else ""))
    elif uc:
        R.append("Ворота «посилання без класу» (EquipLens S67, Konst 09.12: «щоб не переплутав, що посилання інформативне, або навпаки»): "
                 f"чужа адреса {', '.join(uc[:2])} — у відповіді рядок «посилання: <домен> — зразок | довідка | наше: …». "
                 f"Зразок (чужий ефект, компонент, демо, щоб узяти прийом) — `python3 {REFSITE} <адреса> <тека>`, висновок «брати чи ні» і FX-N; "
                 "довідка (стаття, документація, новина) — прочитано, що з неї взяли; наше (наша адреса, якої гачок не впізнав) — що там перевірено.")
    try: pr = plan_gates(d, msg)
    except Exception: __import__('traceback').print_exc(); pr = None
    if pr: R.append(pr)
    if not R: return None
    return R[0] if len(R) == 1 else f"Не пройшло воріт: {len(R)} (удруге в цьому ході не спитаю — закрий усі). " + " ".join(f"({i}) {r}" for i, r in enumerate(R, 1))

def plan_gates(d, msg):
    if not PLAN.search(msg): return None
    rc = recipes(msg); R = []
    if rc and not SYNTH.search(msg):   # не виходимо одразу: блок у ході один, решта воріт мусить встигнути (Sol №5)
        R.append("Ворота «рецепт як закон» (Konst 16.10.2026: кукбук — довідник, як інтернет, не інструкція; HOOK-2.5): план спирається на рецепт "
                f"({rc[0]}), а рядка синтезу нема. Допиши рядком: «рецепт ⟂ світ ⟂ замір → рішення» — що каже рецепт, що каже пошук, "
                "що показав замір цього екрана, і що беремо / де робимо краще за рецепт (тоді онови рецепт). Рецепт згаданий лише як довідка — «рецепт не стосується: …».")
    if not NOTFORM.search(msg) and not FULL.search(msg):
        R.append("Ворота «повнота» (профіль, мікроскоп; Konst 24.12): у плані нема рядка про те, чого ще нема в списку. Візьми стани й випадки з джерела даних "
                 "(код, відповіді API), не з екрана, і допиши: «повнота: стани з `<файл чи відповідь>` — <які> · додав <чого бракувало> · мовчимо <де й чому>»; "
                 "що ще корисного людині дають ці дані — у 💡. План не про стани, дані чи тексти — «повнота: не стосується — <чому>».")
    if not d.get('transcript_path'): return ' '.join(R) or None   # AE S143: без шляху до розмови — тиша, не падіння (журнал помилок гачків)
    try: L = [json.loads(l) for l in open(os.path.expanduser(d['transcript_path']), encoding='utf-8') if l.strip()]
    except Exception: __import__('traceback').print_exc(); return ' '.join(R) or None
    idx = [i for i, x in enumerate(L) if real_user(x)]; turn = L[(idx[-1] if idx else 0):]
    bad_ids = {i.get('tool_use_id') for x in turn if x.get('type') == 'user' and isinstance((x.get('message') or {}).get('content'), list)
               for i in x['message']['content'] if isinstance(i, dict) and i.get('is_error')}   # невдалий пошук — не пошук (Sol №2)
    uses = [dict(i, _m=(x.get('message') or {}).get('id') or k) for k, x in enumerate(turn) if x.get('type') == 'assistant'
            for i in ((x.get('message') or {}).get('content') or []) if isinstance(i, dict) and i.get('type') == 'tool_use' and not (i.get('id') and i['id'] in bad_ids)]
    asked_out = any(outward(i) for i in uses); skip = NOTFORM.search(msg) or (NOTFOUND.search(msg) and sum(map(outward, uses)) > 1)   # порожній перший прохід не скасовує другого — про готовий план (профіль ЦИКЛ п.4; аудит Sol 29.12.2026)
    web = skip or asked_out
    # Ворота «П10» (XMODEL-1 §5 крок 4, Konst 14.12 EquipLens S78–S79: Sol кличуть лише за нагадуванням Konst): план вирішує форму,
    #   а в ході нема ні виклику xreview (Bash `xreview.py run` чи навичка external-review), ні рядка «П10: …» → нагадати одним рядком.
    sol = NOTFORM.search(msg) or P10.search(msg) or any(
        (i.get('name') == 'Bash' and XRUN.search(str((i.get('input') or {}).get('command', ''))))
        or (i.get('name') == 'Skill' and 'external-review' in str((i.get('input') or {}).get('skill', ''))) for i in uses)
    if not web:
        R.append("Ворота «план без світу» (профіль ЦИКЛ п.4, HOOK-2.5): у відповіді план / мікроскоп, а в цьому ході жодного пошуку ззовні. "
            "Якщо крок вирішує форму (теки, імена, формат і дім даних, інструмент, протокол, API, UI-патерн) — два окремі проходи: до плану (практика, вади) "
            "і про готовий план (його рішення за назвою), тоді рядок «світ ⟂ план: `<назва, як у запиті>` — взяв … · відкинув … і чому» + джерело з датою; для елемента інтерфейсу — 2–3 варіанти на вибір Konst. "
            "Шукав і нічого — «практики не знайшов (запити: <які>)»: діє лише після справжнього запиту. Пошук недоступний — так і напиши Konst. "
            "Крок не вирішує форму — власним рядком «крок не вирішує форму: <чому>» і заверши.")
    elif not skip:
        why = unchecked(msg, uses)
        if why:
            R.append(f"Ворота «план не звірено зі світом» (профіль ЦИКЛ п.4, Konst 24.12): {why}. Готовий план — ще раз у світ, про що б він не був: пошукай його головні рішення "
                "за назвою (що кажуть проти, чи є краще), тоді рядок «світ ⟂ план: `<назва, як у запиті>` — взяв … · відкинув … і чому» + джерело з датою. "
                "Дрібниця — власним рядком «крок не вирішує форму: <чому>».")
        nu = excused(msg, unasked(msg, uses))
        if nu:
            R.append(f"Ворота «механізм не спитано» («розвідка до плану», Konst 24.12): план стоїть на {', '.join('`' + n + '`' for n in nu[:4])}, а жоден запит цього ходу "
                "цієї назви не містить і рецепта про неї в кукбуці нема. Пошукай саме її: вади й зміни в Safari та Chrome за два роки (release notes, bugs.webkit.org), "
                "— сам або Haiku, — і допиши в план, що це міняє. Уже міряли чи не вирішує крок — рядок «механізм `<назва>` не новий: <чому>».")
    if not sol:
        R.append("Ворота «П10» (tools/claude-code/MODELS.md П10, skill external-review): план вирішує форму, а в цьому ході нема другої думки Sol "
            "(xreview.py run --evidence <замір>) і нема рядка «П10: …». Допиши рядок «П10: Sol — так (клич skill external-review до «так» Konst) "
            "/ ні — <чому>» або «крок не вирішує форму».")
    return " ".join(R) if R else None

def selftest():
    def tr(msgs):
        f = tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False, encoding='utf-8')
        for m in msgs: f.write(json.dumps(m, ensure_ascii=False) + '\n')
        f.close(); return f.name
    def flat(ms): return [y for m in ms for y in (m if isinstance(m, list) else [m])]
    U = {'type': 'user', 'message': {'content': 'роби'}}
    UL = {'type': 'user', 'message': {'content': 'глянь посібник https://example.com/guide/ch04/, там про це'}}
    TI = lambda name, inp: {'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': name, 'input': inp}]}}
    T = lambda name: [TI(name, {'query': 'x1y'})] * 2 if name == 'WebSearch' else TI(name, {})   # WebSearch — два проходи
    D = lambda msg, msgs, act=False: {'last_assistant_message': msg, 'transcript_path': tr(flat(msgs)), 'stop_hook_active': act}
    plan = 'Ось план.\n## План\n1. …\n**Мікроскоп:** числа …\nсвіт ⟂ план: `x1y` — взяв а · відкинув б\nповнота: стани з `board.mjs` — шість, усі показано\nП10: ні — тест'
    plan0 = 'Ось план.\n## План\n1. …\n**Мікроскоп:** числа …\nсвіт ⟂ план: `x1y` — взяв а\nповнота: стани з `board.mjs` — шість, усі показано'
    UR = {'type': 'user', 'message': {'content': 'глянь ефект https://fx.example.dev/docs/select'}}
    UO = {'type': 'user', 'message': {'content': 'прев\'ю https://head-equiplens.konstandre.workers.dev/'}}
    RS = TI('Bash', {'command': 'python3 tools/claude-code/refsite.py https://fx.example.dev/docs/select /tmp/x'})
    cases_link = [('клас: refsite прочитав, класу нема → block', D('Розібрав.', [UR, RS]), True),
                  ('клас: refsite + «посилання: … — зразок» → тиша', D('посилання: fx.example.dev — зразок: шийка, брати.', [UR, RS]), False),
                  ('клас: «посилання: … — довідка» → тиша', D('посилання: example.com — довідка: взяли порядок.', [UL, TI('WebFetch', {'url': 'https://example.com/guide/ch04'})]), False),
                  ('клас: наша адреса (workers.dev Konst) → класу не треба', D('Глянув.', [UO, TI('WebFetch', {'url': 'https://head-equiplens.konstandre.workers.dev'})]), False)]
    cases = [('план без пошуку → block', D(plan, [U, T('Bash')]), True),
             ('план з WebSearch у цьому ході → тиша', D(plan, [U, T('WebSearch'), T('Bash')]), False),
             ('пошук лише в МИНУЛОМУ ході не рахується → block', D(plan, [U, T('WebSearch'), U, T('Bash')]), True),
             ('«практики не знайшов (запити: …)» → тиша', D(plan + '\nпрактики не знайшов (запити: x, y)', [U, TI('WebSearch', {'query': 'x'}), TI('WebSearch', {'query': 'y'})]), False),
             ('«практики не знайшов (запити: …)» після одного запиту → другий прохід лишається (Sol 29.12)', D(plan + '\nпрактики не знайшов (запити: x)', [U, TI('WebSearch', {'query': 'x'})]), True),
             ('аудит 24.12 №1: «практики не знайшов (запити: x)» без жодного запиту → block', D(plan + '\nпрактики не знайшов (запити: x)', [U]), True),
             ('аудит 24.12 №1: «(запити: )» порожньо → block', D(plan + '\nпрактики не знайшов (запити: )', [U, TI('WebSearch', {'query': 'x'})]), True),
             ('аудит 24.12: «крок не вирішує форму» всередині пункту — про підкрок → block', D(plan0 + '\n3. Підпис — тут крок не вирішує форму', [U]), True),
             ('аудит 24.12 №15: два WebFetch різними проходами, назва в адресі → тиша', D(plan, [U, TI('WebFetch', {'url': 'https://a.dev/x1y'}), TI('WebFetch', {'url': 'https://b.dev/x1y'})]), False),
             ('повнота: рядка нема → block (Konst 24.12)', D(plan.replace('повнота: стани з `board.mjs` — шість, усі показано\n', ''), [U, T('WebSearch')]), True),
             ('повнота без джерела в бектиках → block', D(plan.replace('стани з `board.mjs` — шість, усі показано', 'усе враховано, дірок нема'), [U, T('WebSearch')]), True),
             ('повнота: не стосується без причини → block', D(plan.replace('стани з `board.mjs` — шість, усі показано', 'не стосується'), [U, T('WebSearch')]), True),
             ('повнота: не стосується — з причиною → тиша', D(plan.replace('стани з `board.mjs` — шість, усі показано', 'не стосується — переносимо файли, станів нема'), [U, T('WebSearch')]), False),
             ('«**Повнота:**» жирним → тиша', D(plan.replace('повнота: стани', '- **Повнота:** стани'), [U, T('WebSearch')]), False),
             ('крок не вирішує форму → повноти не питаємо', D(plan0.replace('повнота: стани з `board.mjs` — шість, усі показано', 'крок не вирішує форму: опечатка'), [U]), False),
             ('без плану → тиша', D('Готово, коміт abc.', [U, T('Bash')]), False),
             ('повтор через гачок (stop_hook_active) → тиша', D(plan, [U], True), False),
             ('план на рецепті A66 з пошуком, без синтезу → block', D(plan + '\nЗа A66 — тінь знизу.', [U, T('WebSearch')]), True),
             ('план на рецепті з рядком «рецепт ⟂ світ ⟂ замір» → тиша', D(plan + '\nрецепт A66 ⟂ світ (Material) ⟂ замір 2,25 → беремо підпис', [U, T('WebSearch')]), False),
             ('номер у бектиках «рецепт `A66` ⟂ світ» → тиша (хибне QR CC-30)', D(plan + '\nрецепт `A66` ⟂ світ (Material) ⟂ замір 2,25 → беремо підпис', [U, T('WebSearch')]), False),
             ('«рецепт A66 (і A58 — картка) ⟂ світ» → тиша (QR CC-30)', D(plan + '\nрецепт A66 (і A58 — картка) ⟂ світ ⟂ замір → так', [U, T('WebSearch')]), False),
             ('«рецепт не стосується» → тиша', D(plan + '\nB3.2 — рецепт не стосується: інший екран', [U, T('WebSearch')]), False),
             ('номер черги QRL-15 / коміт a66b — не рецепт → тиша', D(plan + '\nQRL-15, коміт a66b0f2', [U, T('WebSearch')]), False),
             ('версія застосунку B65.1 / B57 — не рецепт → тиша', D(plan + '\nВерсія: B65.1 — чому; задум B57', [U, T('WebSearch')]), False),
             ('справжній рецепт серії B (B3.2) без синтезу → block', D(plan + '\nЗа B3.2 — так.', [U, T('WebSearch')]), True),
             ('підрецепт A66.2 (є A66) без синтезу → block', D(plan + '\nЗа A66.2 — кант.', [U, T('WebSearch')]), True),
             ('кирилична «А27» = A27 → block', D(plan + '\nЗа А27 — без руху.', [U, T('WebSearch')]), True),
             ('SYN-1 т3: адреса Konst, жоден інструмент її не відкрив → block', D('Готово.', [UL, T('Bash')]), True),
             ('SYN-1 т3: був WebSearch, а адресу Konst не відкрито → block (тертя)', D('Готово.', [UL, TI('WebSearch', {'query': 'adobe harness'})]), True),
             ('SYN-1 т3: WebFetch саме цієї адреси → тиша', D('Готово. посилання: example.com — довідка: так.', [UL, TI('WebFetch', {'url': 'https://example.com/guide/ch04'})]), False),
             ('SYN-1 т3: агент web-fetch з адресою в prompt → тиша', D('Готово. посилання: example.com — довідка: так.', [UL, TI('Agent', {'prompt': 'прочитай https://example.com/guide/ch04 і підсумуй'})]), False),
             ('SYN-1 т3: «не читав — …» → тиша', D('Готово. Не читав — Konst дав як приклад, не як джерело.', [UL, T('Bash')]), False),
             ('SYN-1 т3: адреса лише в МИНУЛОМУ повідомленні → тиша', D('Готово.', [UL, T('WebSearch'), U, T('Bash')]), False),
             ('аудит 1: адресу лише вписано в самері через Edit → block', D('Готово.', [UL, TI('Edit', {'new_string': 'див. https://example.com/guide/ch04'})]), True),
             ('аудит 1: git commit з адресою в повідомленні → block', D('Готово.', [UL, TI('Bash', {'command': 'git commit -m "https://example.com/guide/ch04"'})]), True),
             ('аудит 1: curl саме цієї адреси → тиша', D('Готово. посилання: example.com — довідка: так.', [UL, TI('Bash', {'command': 'curl -s https://example.com/guide/ch04/'})]), False),
             ('аудит 6: адреса в **жирному** і WebFetch її → тиша', D('Готово. посилання: example.com — довідка: так.', [{'type': 'user', 'message': {'content': 'глянь **https://example.com/guide/ch04**'}}, TI('WebFetch', {'url': 'https://example.com/guide/ch04'})]), False),
             ('П10: план зі світом, без рядка «П10:» і без xreview → block', D(plan0, [U, T('WebSearch')]), True),
             ('П10: xreview.py run у ході → тиша', D(plan0, [U, T('WebSearch'), TI('Bash', {'command': 'python3 tools/claude-code/xreview.py run --q x --evidence p.txt'})]), False),
             ('П10: навичка external-review у ході → тиша', D(plan0, [U, T('WebSearch'), TI('Skill', {'skill': 'external-review'})]), False),
             ('П10: «**П10**: ні — …» (жирне до двокрапки) → тиша', D(plan0 + '\n**П10**: ні — текст', [U, T('WebSearch')]), False),
             ('П10: «крок не вирішує форму» → тиша', D(plan0 + '\nкрок не вирішує форму: опечатка', [U]), False),
             ('аудит 3: битий транскрипт — ворота рецепта живі → block', {'last_assistant_message': plan + '\nЗа A66 — тінь.', 'transcript_path': '/nonexistent/x.jsonl', 'stop_hook_active': False}, True)]
    RAW = {'type': 'user', 'message': {'content': 'глянь https://raw.githubusercontent.com/Konst-Andre/sandbox/main/x.md'}}
    cases_link += [('аудит 09.12 №2: refsite.py лише згаданий у git commit → block', D('Готово. посилання: example.com — довідка: так.', [UL, TI('Bash', {'command': 'git commit -m "refsite.py https://example.com/guide/ch04"'})]), True),
                   ('аудит 09.12 №2: запуск python3 -I <шлях>/refsite.py → читання, тиша', D('посилання: fx.example.dev — зразок: брати.', [UR, TI('Bash', {'command': 'python3 -I /home/user/lens-governance/tools/claude-code/refsite.py https://fx.example.dev/docs/select /tmp/x'})]), False),
                   ('аудит 09.12 №6: сирий GitHub Konst прочитано → класу не треба', D('Глянув.', [RAW, TI('WebFetch', {'url': 'https://raw.githubusercontent.com/Konst-Andre/sandbox/main/x.md'})]), False)]
    texts = [('Sol №5: рецепт без синтезу не ховає звірку плану — обидві причини', D(plan.replace('світ ⟂ план: `x1y` — взяв а · відкинув б\n', '') + '\nЗа A66 — тінь.', [U, T('WebSearch')]), ['рецепт як закон', 'не звірено зі світом']),
             ('аудит 09.12 №3: ворота «не прочитане» одразу просять рядок класу', D('Готово.', [UR, T('Bash')]), ['посилання: <домен>', 'refsite.py']),
             ('аудит 09.12 №8: клас + план без світу → обидві причини одним блоком', D(plan, [UR, RS]), ['посилання без класу', 'план без світу', '(2)']),
             ('П10: «практики не знайшов» не глушить П10 — рядок-нагадування', D(plan0 + '\nпрактики не знайшов (запити: x)', [U, T('WebSearch')]), ['П10: Sol', 'external-review']),
             ('аудит 24.12 №14: ні пошуку, ні П10 → обидва заголовки', D(plan0, [U]), ['план без світу', 'П10: Sol'])]
    WS = lambda q: [TI('WebSearch', {'query': x}) for x in (q, 'x1y')]
    W1 = lambda q: TI('WebSearch', {'query': q}); bare = plan.replace('світ ⟂ план: `x1y` — взяв а · відкинув б\n', '')
    cases += [('звірка: був один пошук, рядка «світ ⟂ план» нема → block', D(bare, [U, W1('x1y')]), True),
              ('звірка: два пошуки, рядка нема → block', D(bare, [U, WS('щось')]), True),
              ('звірка: рядок є, а пошук у ході один → block', D(plan, [U, W1('x1y')]), True),
              ('звірка: назва з рядка не з запитів (написано з голови) → block', D(bare + '\nсвіт ⟂ план: `черга подій` — взяв а', [U, WS('ios splash')]), True),
              ('звірка: не браузер — `формат черги` у запиті → тиша', D(bare + '\nсвіт ⟂ план: `формат черги` — взяв а · відкинув б', [U, W1('markdown backlog'), W1('формат черги критика')]), False),
              ('звірка: рядок без назви в бектиках → block', D(bare + '\nсвіт ⟂ план: усе добре', [U, WS('ios')]), True),
              ('Sol №1: два пошуки одним паралельним пучком — один прохід → block', D(plan, [U, {'type': 'assistant', 'message': {'id': 'm1', 'content': WS('ios')[0]['message']['content'] + WS('ios')[1]['message']['content']}}]), True),
              ('Sol №2: другий пошук упав (is_error) → block', D(plan, [U, W1('x1y'), {'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'id': 'b1', 'name': 'WebSearch', 'input': {'query': 'x1y'}}]}}, {'type': 'user', 'message': {'content': [{'type': 'tool_result', 'tool_use_id': 'b1', 'is_error': True}]}}]), True),
              ('Sol №2: другим був агент, що рахує файли, — не світ → block', D(plan, [U, W1('x1y'), TI('Agent', {'prompt': 'порахуй файли в tools'})]), True),
              ('Sol №3: обидва проходи робив Haiku-агент → тиша', D(plan, [U, TI('Agent', {'prompt': 'пошук в інтернеті: x1y'}), TI('Agent', {'prompt': 'знайди в світі критику x1y'})]), False),
              ('Sol №4: «практики не знайшов» без запитів → block', D(bare + '\nПрактики не знайшов.', [U, W1('x')]), True),
              ('Sol №7: рядок без висновку «взяв / відкинув» → block', D(bare + '\nсвіт ⟂ план: `x1y` — дивився', [U, WS('ios')]), True),
              ('Sol №9: `fifo` лише всередині «cfifo» → block', D(bare + '\nсвіт ⟂ план: `FIFO` — взяв а', [U, WS('LIFO and CFIFO')]), True),
              ('аудит 24.12: назва лише в першому проході → block', D(plan, [U, W1('x1y'), W1('щось інше')]), True),
              ('аудит 24.12 №2: агент із забороною «не роби web search» — не світ → block', D(plan, [U, W1('x1y'), TI('Agent', {'prompt': 'Не роби web search. Лише відкрий локальний файл x1y.md'})]), True),
              ('звірка: «крок не вирішує форму» → тиша', D(bare + '\nкрок не вирішує форму: опечатка', [U, W1('x')]), False)]
    cases += [('розвідка: план на `webgpu`, а шукали інше → block (випадок QR CC-32)', D(plan + '\nМалюємо через `webgpu`.', [U, WS('ios splash white flash')]), True),
              ('розвідка: `webgpu` у запиті → тиша', D(plan + '\nМалюємо через `webgpu`.', [U, WS('Safari WebGPU release notes 2026')]), False),
              ('розвідка: механізм у prompt агента → тиша', D(plan + '\nМалюємо через `webgpu`.', [U, T('WebSearch'), TI('Agent', {'prompt': 'пошук: вади webgpu в Safari'})]), False),
              ('розвідка: «механізм не новий: …» → тиша', D(plan + '\nМалюємо через `webgpu`.\nмеханізм не новий: міряли на iPhone 12.12', [U, WS('ios splash')]), False),
              ('аудит 24.12 №3: одиниця з числом `min-height: 100svh` → block', D(plan + '\nСтавимо `min-height: 100svh`.', [U, WS('ios splash')]), True),
              ('аудит 24.12 №4: «механізм `формат черги` не новий» не знімає `webgpu` → block', D(plan + '\nМалюємо через `webgpu`.\nмеханізм `формат черги` не новий: вже міряли на екрані', [U, WS('ios splash')]), True),
              ('аудит 24.12 №4: «механізм `webgpu` не новий» → тиша', D(plan + '\nМалюємо через `webgpu`.\nмеханізм `webgpu` не новий: міряли на iPhone 12.12', [U, WS('ios splash')]), False),
              ('розвідка: `zoom` уже в назві рецепта A139 → тиша', D(plan + '\nСтавимо `zoom: 1.18`.', [U, WS('ios splash')]), False),
              ('розвідка: слово без бектиків і схоже ім\'я `webgpu-x` → тиша', D(plan + '\nwebgpu колись; файл `webgpu-x.js`', [U, WS('ios splash')]), False)]
    global INDEX_TXT
    keep, INDEX_TXT = INDEX_TXT, ticks('| `A25` | Pinch-zoom — JS block | **1** |')   # індекс, яким він був 23.12, до A139
    old = verdict(D(plan + '\nСтавимо `zoom: 1.18`.', [U, WS('ios splash screen white flash')])) is not None; INDEX_TXT = keep
    print(('✓ ' if old else '✗ ') + 'розвідка: справжній пропуск 24.12 (`zoom` до рецепта A139) → block')
    bad = int(not old)
    for name, d, need in texts:
        r = verdict(d) or ''; miss_t = [n for n in need if n not in r]; bad += bool(miss_t)
        print(('✓ ' if not miss_t else '✗ ') + name + (f' (бракує: {miss_t})' if miss_t else ''))
    cases += cases_link
    for name, d, want in cases:
        ok = (verdict(d) is not None) == want; bad += not ok; print(('✓ ' if ok else '✗ ') + name)
    n = len(cases) + len(texts) + 1; print(f'─── plan-web selftest: {n - bad}/{n} ───'); return 1 if bad else 0

if sys.argv[1] == 'selftest': sys.exit(selftest())
try:
    out = verdict(json.loads(os.environ.get('HOOK_IN') or '{}'))
except Exception:
    __import__('traceback').print_exc(); out = None
if out: print(json.dumps({'decision': 'block', 'reason': out}, ensure_ascii=False))
PY
