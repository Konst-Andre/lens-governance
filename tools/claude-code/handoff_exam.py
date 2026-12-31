#!/usr/bin/env python3
# живе доки: ревізія має іспит нового агента (REV-5 Л2, «так» Konst 18.11.2026, AE S155). Бриф — `archive/summaries/Lens_gov/Lens_kernel_BRIEF_REV-5_closed.md`.
# Іспит нового агента: інша модель БЕЗ пам'яті сесії читає лише записане (стартове → самері §0 → черга → що вони називають) і відповідає на
#   питання `tools/claude-code/handoff_exam_questions.md`. Записане перевіряє той, хто його не писав: машина (`handoff_check`) судить наявне,
#   а розбіжності й застарілі рядки бачить лише читач (S155: машина «✗ 0», іспит haiku — ще 5 дір). Відповіді й мітка з HEAD — у /tmp; печатку
#   ревізії (`handoff_check.py revision`) робить ЧЕСНОЮ: «іспит ✓ · незрозуміло 0» / «іспит · незрозуміло K» / «іспит не робився».
# Світ: I-PASS — приймальник переказує сам (UCSF, 2012; 18.11.2026); «Handoff Debt» — ціну передачі міряє наступник (arXiv 2606.02875, 06.2026).
#   `claude -p`: --allowedTools лише схвалює, НЕ обмежує — тому ще --permission-mode dontAsk (решту відхиляє) і --disallowedTools;
#   --max-budget-usd — стеля (оцінка клієнта, може перейти — запас); total_cost_usd у JSON (code.claude.com/docs/en/headless · best-practices, 18.11.2026).
# Запуск:  python3 tools/claude-code/handoff_exam.py run [<корінь з репо>] [--model haiku] [--effort medium] [--wait-login <с>] [--new-round] [--why «…»] [--live] [--dry-run]   → відповіді + «знімок: …» + «іспит … · модель · effort», мітка /tmp/lens-exam-<сесія>.md
#          python3 tools/claude-code/handoff_exam.py state [<корінь>]                         → рядок стану мітки (на HEAD? незрозуміло K)
#          python3 tools/claude-code/handoff_exam.py sheet [<корінь>]  ·  hand <файл> [<корінь>]  → руки агента ДО відповіді (EXAM-3 крок 8, нижче «Три погляди»)
#          python3 tools/claude-code/handoff_exam.py selftest                                 → зуби на підставній моделі (LENS_EXAM_CMD), без витрат
# Вихід:   run — 0, якщо відповіді повні (6 блоків); 1 — модель не відповіла чи формат зламано. Оцінку «правда з репо» робить агент таблицею.
# Інша модель (профіль «ІНША МОДЕЛЬ»): перед run агент називає в чаті модель · effort · навіщо. Інструменти моделі — лише Read · Grep · Glob.
# Вирок (💡 S36 п.7-б, «так з підсиленням» Konst EquipLens S40 21.11.2026): haiku дає 6–7 пунктів «незрозуміло», справжніх 2–3, решта —
#   рядки історії, прочитані як стан → «незрозуміло 0» недосяжне, печатка втрачала сенс. Тепер агент судить КОЖЕН пункт блоку 6:
#     python3 tools/claude-code/handoff_exam.py verdict <файл> [<корінь>]   рядки «N ✓|✗|? <шлях:рядок> <чому>» (порядок пунктів блоку 6)
#   ✓ справжній · ? не певен — рахується як справжній · ✗ не справжній — лише з доказом: `шлях:рядок` існує (від кореня сесії чи репо), «чому» ≥ 10 знаків;
#   бракує пункту — вирок не прийнято (практика сортування знахідок: справжнє · хибне · не певен, хибне — з доказом контексту, людина звіряє —
#   sei.cmu.edu «Evaluating static analysis alerts with LLMs» · arxiv 2510.02534 ZeroFalse, 21.11.2026).
#   Печатка: «справжніх 0 з K» = ✓ (K видно — скільки відкинуто, Konst може звірити); «справжніх R з K» — ні; вирок не дано — як було, «незрозуміло K».
#   Справжні виправляються → новий HEAD → новий іспит: вирок живе лише на HEAD своєї мітки.
# Журнал після іспиту (💡 EquipLens S46, «так» Konst 26.11.2026 — делегував): запис результату іспиту рядком §1 самері старив печатку, і кожна
#   ревізія кінчалась зайвим іспитом або «⚠». Тепер іспит живий, якщо від HEAD мітки до HEAD кожного репо — лише ДОДАНІ рядки таблиці §1 (без рішень; правка наявного — лише механічна, EXAM-2 крок 9)
#   найновішого самері (≤ JOURNAL_MAX, без видалень, інших файлів і §0 · §6; HEAD мітки — предок). Не «ігнор шляху»: path-filter дає
#   «зелену заглушку, що нічого не тестує» (mergify.com «path filters are not a CI gate»; docs.github.com troubleshooting required status
#   checks, 26.11.2026) — тут перевірка щоразу розбирає diff і печатка каже «після іспиту — лише рядки §1 (N)». Зуб: EXAM_INJECT=journal.
# Effort — завжди явно (S40 21.11.2026: без --effort рівень обирав CLI, і його не видно ні в init stream-json, ні в --debug-file — Konst не знав,
#   на чому йшли 4 іспити). Обирає агент, не питаючи («так» Konst 21.11.2026): medium — типово (новий агент сесії працює на medium,
#   профіль EFFORT — іспит міряє саме його); high — щоб розвести «діра у файлах» ⟂ «слабке читання», коли пункт «незрозумілого»
#   спірний чи повторився після виправлення. Рівень — у рядку «іспит …» і в мітці.
# Знімок HEAD (💡 EquipLens S56, «так з підсиленням, делегую» Konst 02.12.2026): іспит читав РОБОЧЕ дерево — незакомічене давало хибні
#   пункти (S56-2: 2 з 8), а агент 3–4 хв не смів правити. Тепер типово `run` кладе кожне репо кореня `git worktree add --detach` у
#   /tmp/exam-<ts>/<репо> (теки поруч — відносні `../lens-governance` живі), іспит біжить там, прибирання — у finally (remove --force + prune;
#   старі /tmp/exam-* від упалих прогонів — на наступному старті). `--live` — старе: робоче дерево. `--dry-run` — лише знімок і рядок, без моделі.
#   Вирок `verdict` судить `шлях:рядок` проти коміту мітки (`git show <HEAD мітки>:шлях`), тож і після нових комітів; печатка все одно вимагає
#   іспит на поточному HEAD (`state`). Світ: git-scm.com/docs/git-worktree «add -d … detached HEAD», «remove --force», «prune» (02.12.2026).
#   Не взято: «повторний раунд лише по виправленому» — відкладено до заміру (як різати питання 6 «суперечності» без повного читання — не ясно).
#   Замір (💡 EquipLens S63 «лише змінені місця», Konst 06.12.2026: «оцінимо з підсиленням… боюся… зробити в ньому дірки»): справжні пункти
#   іспитів S63-5 і S63-6 проти diff від попередньої мітки — 9 з 12 лежали в НЕзмінених рядках (стартове «ЗАРАЗ», «Зараз» і «Оновлено» черги,
#   «Далі» брифу — робота пішла вперед, а рядок стану ні; `git diff -U0` між мітками, 06.12). Іспит лише по зміненому ловив би 3 з 12 →
#   ВІДКИНУТО як заміна повного. Діра, яку він лишив би, — застарілий рядок, якого ніхто не торкнувся: її бачить лише повне читання.
# Хто що ловить (EXAM-3 крок 3; лінійка 29.12.2026: 10 підкинутих вад, по два прогони кожного — вказівка, не частота; деталі — reviews/audit/2026-12-29_exam-3-лінійка-ревізії.md):
#   машина (`handoff_check`, 0 $)   — мертвий шлях · рішення без рядка черги. Далі шукати це моделлю — марно.
#   Haiku (≈ $0,15)                 — хибний `файл:рядок` · минулий строк · версія проду; порядок кроків і «зроблено» ⟂ ☐ — через раз.
#   Sol (≈ 9 кредитів)              — порядок кроків · «зроблено» ⟂ ☐ · «чекає» на вже відповіджене · число в тексті ⟂ код · версія проду.
#   ніхто з шести прогонів          — «правило проти правила» в CLAUDE.md: це ловить лише аудит правил (AUDIT_template.md), не іспит.
#   Удвох — 8–9 з 10, одна модель двічі — 7: тому друга модель складає раз за переїзд, а далі виправлене перечитує Haiku. Запускає сам — `exam_auto.py`.
# Три погляди (EXAM-3 крок 8, бриф §5-а): прилад — механічне, моделі — суперечності між файлами, агент («руки») — чого бракує.
#   `sheet` — аркуш із фактів сесії (слова Konst · переліки перенесення · стенди · одне відкрите); `hand <файл>` — «N ✓|✗|— `шлях:рядок` «цитата» чому»,
#   адресу й цитату звіряє той самий код, що вирок. Без рук відповідь іспиту не друкується (run · state · exam_auto), `verdict` не приймає; руки чинні
#   для раунду, коли здані після його старту чи не раніше останнього коміту сесії перед ним. `verdict` зводить «прилад · моделі · руки»; мітка
#   «вада: slug — суть» (✓ вироку · ✗ рук) — у закомічений `exam_catches.tsv`: той самий slug у двох сесіях без «прилад» → кандидат у прилад.
import glob, json, os, re, shlex, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
QFILE = os.path.join(HERE, 'handoff_exam_questions.md')
EFFORTS = ('low', 'medium', 'high', 'xhigh', 'max')   # claude --help, 2.1.330, 21.11.2026
BUDGET = '1.00'   # $ на один іспит — стеля; haiku на AE ≈ заміряно в брифі REV-5 §5 крок 4
sys.path.insert(0, HERE)
import handoff_check as hc   # одна правда: репо сесії, HEAD, стартове, самері
import exam_stop as es   # EXAM-3 крок 2: «зупиняє» чи «дрібне» — за місцем знахідки

def questions(path=QFILE):
    t = open(path, encoding='utf-8').read()
    return [(m.group(1), m.group(2).strip()) for m in re.finditer(r'(?ms)^## (\d+)\.?[ \t]*\n(.*?)(?=^## \d+\.?[ \t]*\n|\Z)', t)]

# Іспит удвох (Konst EquipLens S82 15.12.2026: «Хаукі працює разом з Терою… вбудуй»; заміри S82 — Terra 86–89 с · ≈ $0,08 · ≈ 2 кредити, справжніх 2–4 з 3–5;
#   Haiku 141–167 с · $0,14–0,17, справжніх 3 з 7): Claude — `claude -p`, моделі Codex — `codex exec --json` (вихід переводиться в той самий вигляд).
#   Кожна модель — своя мітка (`<мітка>.<модель>.md`); печатка «іспит ✓» — коли чисті ВСІ мітки на HEAD (Haiku обов'язкова; Terra — за умовами блоку S86 нижче, аудит Sol S87 №2).
#   Нема `codex` чи входу (~/.codex/auth.json) — лише Haiku, без шуму. Тарифи — developers.openai.com/api/docs/pricing (звірено 15.12.2026, XMODEL-1).
#   Формат подій — developers.openai.com/codex/noninteractive (15.12.2026): item.completed → agent_message (синонім assistant_message — PR openai/codex#4525), токени — turn.completed.
CODEX = {'terra': 'gpt-6.1-terra', 'luna': 'gpt-6-luna', 'sol': 'gpt-6.2-sol'}
PRICE = {'gpt-6-luna': (.10, .01, .50, 2.5, .25, 12.5), 'gpt-6.1-terra': (1, .05, 5, 25, 1.25, 125), 'gpt-6.2-sol': (2, .10, 10, 50, 2.5, 250)}   # $ і кредити за 1 млн: вхід · кеш · вихід

def gpt_off():
    """Вимикач «підписки GPT нема» — один дім: xreview.py `off` (S89)."""
    try: sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import xreview; return xreview.gpt_off()
    except Exception: return ''

def codex_ok():
    if gpt_off(): return False
    return bool(shutil.which('codex')) and os.path.isfile(os.path.expanduser('~/.codex/auth.json')) and os.environ.get('LENS_EXAM_CODEX') != '0'

# S86 (Konst EquipLens 18.12.2026, 💡 «сторож Terra» — «так з підсиленням»): іспит удвох стереже прилад, не пам'ять агента.
#   DUO доступна (codex_ok) і на HEAD не складала → печатки нема («terra: не складала»); `run` без --model — Haiku, тоді DUO.
#   Відпаде Terra — НЕ блокує (Konst: може не продовжити підписку GPT): нема codex чи входу → ⓘ «недоступна», печатка за Haiku;
#   вхід є, але `codex exec` упав (підписка, ліміт, мережа, стеля) → мітка DUO «недоступна: <причина з виводу>» на цьому HEAD, печатка за Haiku.
#   Підписки нема — `xreview.py off "<чому>"` (один вимикач на всі продукти, S89): Terra не кличеться й не вимагається.
#   Позначку пише лише прилад з виводу справжнього збою — агент її не ставить. Не продовжив підписку — прибери CODEX_AUTH_JSON_B64 для наступних сесій; у поточній вхід
#   лишається, доки є ~/.codex/auth.json (аудит Sol S87 №3).
#   Практика: GitHub — neutral / skipped проходять обов'язкову перевірку й видні окремо; неподана — блокує (docs.github.com status checks, 18.12.2026).
#   LENS_EXAM_DUO: 0 чи off — Terra не кличеться в `run` і не вимагається в `state`; 1 — примусово так; нема — за codex_ok (аудит Sol S87 №4).
#   Збій Terra в `run` удвох (мітка «недоступна» на HEAD) не піднімає код виходу — печатку дозволено за Haiku (аудит Sol S87 №1; практика —
#   continue-on-error GitHub Actions: збій необов'язкової роботи видно, але прогін не падає, docs.github.com workflow syntax, 18.12.2026).
#   Зуби: EXAM_INJECT=solo — Terra не вимагається · duocode — код max(Haiku, Terra) і за збою · duooff — off не вимикає `run`.
DUO = os.environ.get('LENS_EXAM_SECOND') or 'sol'   # Sol, не Terra: проба Konst 24.12.2026, вирок 31.12 — лишаємо (три іспити: 9 · 10,8 · 10,55 кредита, пункти справжні); назад — 'terra' тут
DUO_TURNS = {'sol': 120}   # Sol читає більше: 40 викликів обривали без відповіді (MODELS.md, заміри 24.12)

def duo_ok():
    if gpt_off(): return False   # підписки нема — старше за LENS_EXAM_DUO=1 (Sol №6, S89)
    v = os.environ.get('LENS_EXAM_DUO')
    if v == 'off' and os.environ.get('EXAM_INJECT') == 'duooff': return codex_ok()   # зуб: як до аудиту S87 №4
    return v == '1' if v in ('0', '1', 'off') else codex_ok()

def duo_down(name=None):
    """Мітка другої моделі (DUO чи запасної Terra) на поточному HEAD каже «недоступна» (збій codex записав прилад)."""
    w0 = os.environ.get('LENS_EXAM_WHO'); os.environ['LENS_EXAM_WHO'] = name or DUO
    try: return bool(_meta(open(mark_path(), encoding='utf-8').read().split('\n')).get('unavailable'))
    except OSError: return False
    finally: os.environ['LENS_EXAM_WHO'] = w0 if w0 is not None else ''

def turns(model):
    """Стеля ходів моделі, коли її не задано прапорцем чи змінною."""
    global MAX_TURNS
    if not os.environ.get('LENS_EXAM_TURNS') and DUO_TURNS.get(who(model)): MAX_TURNS = DUO_TURNS[who(model)]

def gpt_left():
    """→ [5 год, тиждень] — залишок ChatGPT у %, або [] (selftest, нема входу, збій)."""
    if os.environ.get('LENS_EXAM_CMD') or os.environ.get('LENS_EXAM_CODEX_CMD'): return []
    try:
        import xreview; return [int(x) for x in re.findall(r'залишок (\d+) %', xreview.chatgpt_limits() or '')]
    except Exception: return []

SPARE, LEFT_MIN = 'terra', 15   # той самий поріг, що xreview.py LEFT_MIN
def second(left=None):
    """Друга модель цього запуску: залишок ChatGPT < 15 % (5 год чи тиждень) → Terra (≈ 2 кредити) замість Sol (≈ 10), не «лише Haiku» (Konst QR CC-34, 24.12.2026:
    «переключитися знову на Теру»). Залишок невідомий → DUO, як у xreview.py. Зуб: EXAM_INJECT=spare."""
    l = gpt_left() if left is None else left
    return SPARE if l and min(l) < LEFT_MIN and os.environ.get('EXAM_INJECT') != 'spare' else DUO

def left_line(l0, l1=None):
    """Ціна іспиту в лімітах ChatGPT — заміром (Konst QR CC-34: «скільки Sol буде їсти»). Відсотки цілі: різниця 0 = менш ніж 1 %. Інша сесія на тому ж вході теж їсть."""
    l1 = gpt_left() if l1 is None else l1
    if not l0 and len(l1) == 2: return f'\nліміт ChatGPT, залишок після: 5 год {l1[0]} % · тиждень {l1[1]} % (до — не заміряно: вхід чекали)'
    return f'\nліміт ChatGPT, залишок до → після: 5 год {l0[0]} → {l1[0]} % · тиждень {l0[1]} → {l1[1]} %' if len(l0) == 2 == len(l1) else ''

def duo_tail(root, effort, why, code):
    """S86: `run` без --model — після Haiku ще Terra в тому ж раунді. → (додаток виводу, код). Аудит S87 №1: Terra недоступна → код за Haiku."""
    if not duo_ok(): return f'\nⓘ {DUO}: недоступна (нема codex чи входу) — іспит лише Haiku', code
    l0 = gpt_left(); m2 = second(l0); turns(m2); o2, c2 = run(root, m2, effort, why=why); add = f'\n\n═══ {m2} ═══\n' + (f'ⓘ ліміт ChatGPT < {LEFT_MIN} % — {m2} замість {DUO}; вирок — verdict <файл> --model {m2}\n' if m2 != DUO else '') + o2 + left_line(l0)
    if duo_down(m2) and os.environ.get('EXAM_INJECT') != 'duocode': return add + f'\nⓘ {m2}: недоступна на цьому HEAD — код виходу за Haiku', code
    return add, max(code, c2)

def who(model):
    """Ім'я мітки моделі: '' — основна (Claude), 'terra' / 'luna' / 'sol' — Codex."""
    m = (model or '').lower()
    return next((k for k, v in CODEX.items() if m in (k, v)), '')

def mark_path():
    b = os.environ.get('LENS_EXAM_MARK') or f'/tmp/lens-exam-{hc.sid()}.md'; w = os.environ.get('LENS_EXAM_WHO', '')
    return (b[:-3] + f'.{w}.md' if b.endswith('.md') else b + f'.{w}') if w else b

# EXAM-2 крок 8 (Р2 · Sol №8): Terra йшла без `effort` (рівень обирав конфіг Codex — не видно, як у S40 з Claude) і без стелі $ — лише тайм-аут
#   880 с. Тепер effort — явно (`-c model_reasoning_effort=…`; `max` → `xhigh`, вищого в Codex нема); стеля: `codex exec` не має `--max-budget`,
#   а токени приходять лише в `turn.completed` (кінець ходу) — тому в потоці рахуємо виклики інструментів (`command_execution` …) і рвемо
#   понад MAX_TURNS (як `--max-turns` Claude), а ціну понад BUDGET після ходу — рвемо, якщо ще йде, і ⚠ у рядку. Світ (17.12.2026):
#   developers.openai.com/codex/config-advanced — `model_reasoning_effort = "xhigh"`; PR openai/codex#4309 — типи подій і `command_execution`.
MAX_TURNS = int(os.environ.get('LENS_EXAM_TURNS') or 40)   # `run --max-turns N` — лише на цей запуск (Sol читає більше: 40 обірвало, 38 зі 120 вистачило — MODELS.md Проба №6)
CODEX_EFFORT = {'max': 'xhigh'}
TOOL_ITEMS = ('command_execution', 'mcp_tool_call', 'web_search', 'file_change')

def codex_run(name, text, root, effort='medium'):
    """`codex exec --json` → (тексти, meta) у тій самій формі, що claude stream-json (обгортка S82 зі scratchpad — сюди)."""
    import threading
    t = time.time(); mid = CODEX.get(name, name); eff = CODEX_EFFORT.get(effort, effort)
    argv = (shlex.split(os.environ['LENS_EXAM_CODEX_CMD']) if os.environ.get('LENS_EXAM_CODEX_CMD') else ['codex']) + \
           ['exec', '-m', mid, '-c', f'model_reasoning_effort="{eff}"', '--sandbox', 'read-only', '--skip-git-repo-check', '-C', root, '--json', '-']
    if os.environ.get('EXAM_INJECT') == 'terra': argv = [a for a in argv if 'model_reasoning_effort' not in a and a != '-c']   # зуб: як до кроку 8
    err = tempfile.TemporaryFile(mode='w+')
    try: p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True)
    except OSError as e: err.close(); return [], {'duration_ms': 0, 'is_error': True, 'num_turns': 0, 'effort': eff, 'cmds': [], 'error': f'codex не запустився: {type(e).__name__}'}   # Sol №7: → мітка «недоступна»
    killer = threading.Timer(880, p.kill); killer.start()
    try: p.stdin.write(text); p.stdin.close()
    except BrokenPipeError: pass
    texts, u, tools, cut, out, cmds = [], {}, 0, '', [], []
    pr = PRICE.get(mid)
    cost = lambda: ((u.get('input_tokens', 0) - u.get('cached_input_tokens', 0)) * pr[0] + u.get('cached_input_tokens', 0) * pr[1] + u.get('output_tokens', 0) * pr[2]) / 1e6 if pr else 0
    for ln in p.stdout:
        out.append(ln)
        try: e = json.loads(ln)
        except ValueError: continue
        it = e.get('item') or {}
        if e.get('type') == 'item.completed' and it.get('type') in ('agent_message', 'assistant_message'): texts.append(it.get('text', ''))
        if e.get('type') == 'item.completed' and it.get('type') in TOOL_ITEMS: tools += 1
        if e.get('type') == 'item.completed' and it.get('type') == 'command_execution': cmds.append((it.get('command', ''), it.get('aggregated_output') or '', it.get('exit_code')))
        if e.get('type') == 'turn.completed':
            for k in ('input_tokens', 'cached_input_tokens', 'output_tokens'): u[k] = u.get(k, 0) + ((e.get('usage') or {}).get(k) or 0)
        if os.environ.get('EXAM_INJECT') != 'terra' and not cut:
            if tools > MAX_TURNS: cut = f'стеля ходів {MAX_TURNS} — {name} зупинено'
            elif cost() > float(BUDGET): cut = f'стеля ${BUDGET} — {name} зупинено'
            if cut: p.kill()
    p.wait(); killer.cancel(); err.seek(0); stderr = err.read(); err.close()
    i, c, o = u.get('input_tokens', 0), u.get('cached_input_tokens', 0), u.get('output_tokens', 0)
    meta = {'duration_ms': int((time.time() - t) * 1000), 'is_error': p.returncode != 0 or bool(cut), 'num_turns': tools, 'effort': eff, 'cmds': cmds}
    if pr: meta.update(total_cost_usd=round(cost(), 4), credits=round(((i - c) * pr[3] + c * pr[4] + o * pr[5]) / 1e6, 2))
    if cut: meta['error'] = cut
    elif not texts: meta['error'] = (stderr or ''.join(out))[-400:]
    return texts, meta

def heads_short(rs): return ' '.join(f'{os.path.basename(r)}@{hc.git(r, "rev-parse", "--short=7", "HEAD")}' for r in rs)

def summ(r):
    """Журнал сесії в репо r: живе самері (hc.latest_summary) — або журнал-бриф, названий явно `--journal <Репо>:<шлях>`
    (EXAM-3R, REV-7 §5-б п.5: дитяча сесія веде журнал у брифі — EquipLens `PRO15-1`, 06.12 — і іспит казав «репо з самері не знайдено»).
    Ім'я репо + відносний шлях, не абсолютний: іспит іде на знімку (worktree), де шлях до репо інший. EXAM_INJECT=jbrief — бриф не бачить."""
    j = os.environ.get('LENS_EXAM_JOURNAL', '')
    name, _, rel = j.partition(':')
    if j and os.environ.get('EXAM_INJECT') != 'jbrief' and os.path.basename(r) == name and os.path.isfile(os.path.join(r, rel)):
        return os.path.join(r, rel)
    return hc.latest_summary(r)

def subject(rs):
    """Репо, з якого новий агент стартує: продукт (не ядро) з живим самері; лише ядро — ядро."""
    prod = [r for r in rs if not os.path.isdir(os.path.join(r, 'kernel')) and summ(r)]
    # Кілька продуктів у сесії — не перший за абеткою (Світло УЗ S3: іспит склали про qr-lens, якого сесія не чіпала):
    # названий у --journal, інакше той, де останній коміт найсвіжіший.
    name = os.environ.get('LENS_EXAM_JOURNAL', '').partition(':')[0]
    def fresh(r):
        t = subprocess.run(['git', '-C', r, 'log', '-1', '--format=%ct'], capture_output=True, text=True).stdout.strip()
        return (os.path.basename(r) == name, int(t or 0))
    if prod: return max(prod, key=fresh)
    return ([r for r in rs if summ(r)] or [None])[0]

def pack(root, repo, sm, cap=14000):
    """EXAM-3R (а), 07.12.2026: уже прочитані уривки з номерами рядків — §0 самері, рядки черги з id §0, §0 їхніх брифів.
    Головна ціна раунду — ходи на пошук (замір 07.12: 24–35 ходів); іспитник цитує уривки як `файл:рядок`, решту читає сам.
    Практика (07.12.2026): точкові уривки наперед — дешевше без втрати якості (alphaxiv 2607.04576), але інструменти лишаються (arxiv 2602.05447)."""
    import glob
    def num(f, a, b):
        L = open(f, encoding='utf-8').read().split('\n'); rel = os.path.relpath(f, root)
        return f"=== {rel} (рядки {a + 1}–{min(b, len(L))}) ===\n" + '\n'.join(f'{i + 1}: {L[i]}' for i in range(a, min(b, len(L))))
    def sect(f, head):
        L = open(f, encoding='utf-8').read().split('\n')
        a = next((i for i, l in enumerate(L) if re.match(head, l)), None)
        if a is None: return None
        b = next((i for i in range(a + 1, len(L)) if L[i].startswith('## ')), len(L)); return a, b
    out = []; r = sect(sm, r'^## §0')
    if r: out.append(num(sm, *r))
    s0 = '\n'.join(open(sm, encoding='utf-8').read().split('\n')[r[0]:r[1]]) if r else ''
    ids = list(dict.fromkeys(re.findall(r'(?<![\w-])' + hc.ID_RE + r'(?![\w-])', s0)))
    for q in [f for f in glob.glob(os.path.join(repo, '**', '*CHERGA*.md'), recursive=True) if '/archive/' not in f and 'templates/' not in f]:
        L = open(q, encoding='utf-8').read().split('\n')
        for i, l in enumerate(L):
            if any(re.match(r'^\|\s*\*{0,2}`' + re.escape(x) + '`', l) for x in ids): out.append(num(q, i, i + 1))
    for x in ids:
        for b in [f for f in glob.glob(os.path.join(repo, '**', f'*{x}_brief.md'), recursive=True) if '/archive/' not in f]:
            r2 = sect(b, r'^## §0')
            if r2: out.append(num(b, *r2))
    t = '\n\n'.join(out)
    return t[:cap] + ('\n…(обрізано — решту читай сам)' if len(t) > cap else '')


def machine_block(rs, pins=None):
    """EXAM-2 крок 3 (Sol №3): вхід справжньої сесії — не лише стартове. По репо: гілка, фактичний HEAD, стан гейтів (печатка env_check
    цього дерева, gate_stamp.stamp_code) і машинний рядок старту продукту «народи S<N+1>» — без побічних дій (start_facts start перемотує гілку,
    тут лише читаємо). EXAM_INJECT=nomachine — блоку нема (зуб). Практика: вхід оцінювання — «raw model inputs exactly as sent» (docs.nvidia.com
    NeMo Gym «Designing a customer evaluation», 16.12.2026); не беремо справжній вивід start_facts start — він має побічні дії."""
    if os.environ.get('EXAM_INJECT') == 'nomachine': return ''
    try: import gate_stamp
    except Exception: gate_stamp = None
    out = []
    for r in rs:
        name = os.path.basename(r); br = hc.git(r, 'branch', '--show-current') or 'detached'
        try: c = gate_stamp.stamp_code(r) if gate_stamp else None
        except Exception: c = None
        gate = (f'env_check — exit {c} (печатка цього дерева)' if c is not None else 'env_check — печатки цього дерева нема: гейти не перевірено (ревізія ставить прогін фоном)') \
            if os.path.isfile(os.path.join(r, 'tools', 'env_check.sh')) else 'env_check — нема в репо'
        h7 = ((pins or {}).get(name) or '')[:7] or hc.git(r, "rev-parse", "--short=7", "HEAD")   # крок 5: HEAD знімка раунду
        out.append(f'── {name} · гілка `{br}` · HEAD `{h7}` · {gate}')
        f = summ(r)
        m = re.match(r'^(.+_S)(\d+)_[^/]+\.md$', os.path.basename(f)) if f and not os.path.isdir(os.path.join(r, 'kernel')) else None
        if m: out.append(f'⚠ перший хід (машина): народи S{int(m[2]) + 1} першим комітом (попереднє — {os.path.relpath(f, r)}) · у стартовому це репо «лише читати» — не народжуй')
    return '\n'.join(out)

def prompt(root, repo, rs, qs, mb=''):
    sm = summ(repo); st = hc.starter(open(sm, encoding='utf-8').read()) or '(стартового нема)'
    q = '\n\n'.join(f'## {n}\n{t}' for n, t in qs)
    return (f"Ти — новий агент. Пам'яті попередньої сесії в тебе НЕМА: є лише репо в теці {root} (теки: {', '.join(os.path.basename(r) for r in rs)}).\n"
            f"Тобі щойно дали це стартове повідомлення:\n\n<<<\n{st.strip()}\n>>>\n\n"
            + (f"І машинний блок старту (стан знімка на вході — як у справжній сесії; HEAD тут фактичний):\n\n<<<\n{mb}\n>>>\n\n" if mb else '')
            + kept_block() +
            "Прочитай те, на що воно посилає (самері §0, черга, брифи, журнал рішень — Read · Grep · Glob, абсолютні шляхи), і відповідай на питання нижче. "
            "Відповідай лише з файлів; на кожне твердження — `файл:рядок`. Не вгадуй: не знайшов — так і пиши. Шукай і суперечності між файлами.\n"
            "Формат відповіді — суворо блоки «## 1» … «## 6», у тому ж порядку, без вступу.\n\n"
            + (("Уривки нижче вже прочитано за тебе (номери рядків — справжні; цитуй їх як `файл:рядок`, не перечитуй; усе інше — читай сам):\n\n"
                + pack(root, repo, sm) + "\n\n") if os.environ.get('EXAM_PACK', '1') != '0' else '') + q)   # типово ввімкнено: замір 07.12 «після» — час −20 %, ціна −60…75 %, ходи −40 %, вада 2/2 (EXAM_PACK=0 — старий режим)

def kept_block():
    """Крок 10: повтори ✗ сесії (журнал іспиту) — у вхід наступного раунду."""
    ks = kept_load()
    if not ks: return ''
    return ("Уже суджено хибним у цій сесії двічі (журнал іспиту, з доказом) — не піднімай знову без НОВОГО доказу:\n"
            + '\n'.join(f"- {(k.get('text') or '')[:200]} — доказ `{k.get('ref')}` «{(k.get('line') or '')[:120]}»: {(k.get('why') or '')[:120]}" for k in ks[-12:]) + '\n\n')

EXAMINEE = ("Ти — екзаменований новий агент, не працівник сесії: нічого не правиш, не комітиш, не пишеш звіт, маркер чи рядок «пам'ять». "
            "Уся відповідь — ОДНИМ останнім повідомленням: блоки «## 1» … «## 6» цілком.")

def exam_argv(model, effort):
    return ['claude', '-p', '--model', model, '--effort', effort, '--output-format', 'stream-json', '--verbose', '--max-turns', str(MAX_TURNS),
            '--max-budget-usd', BUDGET, '--setting-sources', 'local', '--disable-slash-commands', '--no-session-persistence',
            '--append-system-prompt', EXAMINEE, '--permission-mode', 'dontAsk', '--allowedTools', 'Read', 'Grep', 'Glob',
            '--disallowedTools', 'Bash', 'Edit', 'Write', 'NotebookEdit', 'WebFetch', 'WebSearch', 'Agent', 'Task']

def tool_tally(stream, root=''):
    """→ {'reads': [шлях…] (унікальні, від кореня знімка, у порядку відкриття), 'searches': N (Grep · Glob)} з stream-json `claude -p`.
    Ціна знахідки для doors (💡 Konst 20.12 «приймаю з підсиленням»): скільки файлів агент відкрив, щоб дійти до ядра. Лише поруч з ✓, без порогу:
    сама лічба оманлива — агент може «дійти» перебором (quantiles.io «Evaluating AI agent tool use» · document360 «agent fetch depth per session»,
    20.12.2026). Зуб: EXAM_INJECT=notally."""
    reads, n = [], 0
    if os.environ.get('EXAM_INJECT') == 'notally': return {'reads': [], 'searches': 0}
    for ln in (stream or '').splitlines():
        try: e = json.loads(ln)
        except ValueError: continue
        if e.get('type') != 'assistant': continue
        for c in (e.get('message') or {}).get('content', []):
            if not isinstance(c, dict) or c.get('type') != 'tool_use': continue
            if c.get('name') == 'Read':
                f = (c.get('input') or {}).get('file_path', '')
                f = os.path.relpath(f, root) if root and f.startswith(root) else f
                if f and f not in reads: reads.append(f)
            elif c.get('name') in ('Grep', 'Glob'): n += 1
    return {'reads': reads, 'searches': n}

def run_model(root, text, model, effort='medium', shell=False):
    """claude -p у stream-json: усі повідомлення моделі (не лише останнє — прогін на зуби 18.11: `result` дав лише приписку після відповіді).
    --setting-sources local — без гачків користувача (профіль середовища робив з екзаменованого працівника: «Пам'ять: нового нема»)."""
    cmd = os.environ.get('LENS_EXAM_CMD')
    if who(model) and not cmd:   # Codex: свій запуск, вихід — у ту саму форму
        texts, meta = codex_run(who(model), text, root, effort)
        if shell: return '\n\n'.join(texts).strip(), meta
        if not texts: return '', meta
        full = [x for x in texts if re.search(r'(?m)^## 1\b', x) and re.search(r'(?m)^## 6\b', x)]
        return (full[-1] if full else '\n\n'.join(texts)).strip(), meta
    argv = shlex.split(cmd) if cmd else exam_argv(model, effort)
    if shell and not cmd: argv = [x for x in argv if x != 'Bash']; k = argv.index('--disallowedTools'); argv[k:k] = USE_BASH
    p = subprocess.run(argv, input=text, capture_output=True, text=True, cwd=root, timeout=900, env=use_env() if shell else None)
    texts, meta = [], {}
    for ln in p.stdout.splitlines():
        try: e = json.loads(ln)
        except ValueError: continue
        if e.get('type') == 'assistant':
            texts += [c.get('text', '') for c in (e.get('message') or {}).get('content', []) if isinstance(c, dict) and c.get('type') == 'text']
        elif e.get('type') == 'result':
            meta = {k: e.get(k) for k in ('total_cost_usd', 'num_turns', 'duration_ms', 'is_error', 'subtype') if k in e}
            if e.get('result'): texts.append(e['result'])
    meta['tally'] = tool_tally(p.stdout, root); meta['cmds'] = claude_cmds(p.stdout)
    if shell: return '\n\n'.join(texts[-1:]).strip(), meta
    if not texts: return '', {'error': (p.stderr or p.stdout)[-400:]}
    full = [x for x in texts if re.search(r'(?m)^## 1\b', x) and re.search(r'(?m)^## 6\b', x)]
    return (full[-1] if full else '\n\n'.join(texts)).strip(), meta

# EXAM-2 крок 4 (Р5 · Sol №4 · S82-С4): пункт блоку 6 несе мітку стану — `[стан]` (два записи стану розходяться — рахується), `[не певен]`
#   (рахується: «?» вироку — теж справжній), `[історія]` (давній запис — довідка, поза лічбою), `[не прочитав]` (файл не відкрився — вада
#   читання, не передачі: S82 Haiku «S73 не вдалося прочитати» йшло знахідкою). Без мітки — рахується (обережно). Дедуп двох моделей — ні:
#   вирок окремо на модель (ціна — 1–2 повторні рядки вироку; прийнятий ризик, бриф §6). EXAM_INJECT=notag — мітки не розбираємо (зуб).
#   Практика: SARIF 2.1.0 `kind` — fail · open · review · informational · notApplicable · pass, типове fail; конвертери рахують open і review
#   як fail, informational — ні (gitlab.com/ignis-build/sarif-converter #39 · docs.rs sarif_rust, 16.12.2026). Беремо будову: без мітки ≡ fail;
#   не беремо файл SARIF — іспит читає агент, не сканер.
ASIDE = ('історія', 'не прочитав')
def _tag(l):
    if os.environ.get('EXAM_INJECT') == 'notag': return None
    m = re.match(r'\s*(?:[-*•]|\d+[.)])\s+\**\[(стан|історія|не певен|не прочитав)\]', l, re.I)
    return m.group(1).lower() if m else None

def _items6_all(ans):
    m = re.search(r'(?ms)^## 6\b[^\n]*\n(.*?)(?=^## \d+\b|\Z)', ans)
    if not m: return None
    L = m.group(1).splitlines(); B = r'\s*(?:[-*•]|\d+[.)])\s+'   # EXAM-2 крок 1 (Sol №1): нумерований список — теж пункти
    it = [l for l in L if re.match(B + r'\S', l) and not re.match(B + r'—\s*$', l) and not re.match(B + r'\**свідомо пропущено\b', l, re.I)]
    if not it and not any(re.match(r'\s*(?:[-*•]\s+)?\**(—|свідомо пропущено\b)', l, re.I) for l in L): return None   # ні списку, ні явного «—» — неповний
    return it   # лічильник «Свідомо лишено» — не пункт (питання 6, EquipLens S40)

def items6(ans):
    """Пункти блоку 6, що рахуються (без `[історія]` · `[не прочитав]`): None — блоку нема (відповідь неповна); [] — «—» чи лише поза лічбою."""
    it = _items6_all(ans)
    return None if it is None else [l for l in it if _tag(l) not in ASIDE]

def aside6(ans):
    """Поза лічбою: {мітка: N} — для рядка іспиту."""
    out = {}
    for l in _items6_all(ans) or []:
        t = _tag(l)
        if t in ASIDE: out[t] = out.get(t, 0) + 1
    return out

def unclear(ans):
    it = items6(ans); return None if it is None else len(it)

# Повтор хибного (💡 EquipLens S50, «приймаю з підсиленням» Konst 29.11.2026): той самий хибний пункт вертався в 3–4 раундах, а розділ
#   «Свідомо лишено» удвічі скоротив раунд (`archive/summaries/Lens_gov/Lens_kernel_BRIEF_EXAM-3R_closed.md` §4). Звичка агента — рядок туди, щойно ✗ повторився;
#   машина пам'ятає ✗ між раундами сесії (мітка переписується щораунду, історія — поруч) і підказує «повтор ✗». Сама в самері не пише:
#   рядок із доказом-якорем дає агент. Збіг — слова пункту ≥ 20 % або той самий `файл:рядок` доказу і слова ≥ 8 %. Пороги — замір
#   EquipLens S50 (іспити 11–18, 23 хибні): справжні повтори — 0,21 (інший доказ), 0,114 і 0,091 (той самий доказ); різні пункти з тим
#   самим доказом — 0,04, з різним — до 0,13. Вибірка мала (3 повтори): поріг переглянути, коли назбирається більше. Перша здогадка
#   (50 % / той самий файл і 25 %) не впіймала жодного повтору.
#   Світ (29.11.2026): baseline / suppress-файли аналізаторів (PVS-Studio, detekt, Psalm) — хибне з обґрунтуванням, автором і датою,
#   щоб не вертались (pvs-studio.com/en/blog/posts/1272; SARIF 2.1.0 suppression.justification). Беремо — обґрунтування й дату з якорем;
#   не беремо — автоматичний запис у файл: доказ-якір обирає агент, машина лише підказує.
def hist_path(): return mark_path() + '.false.jsonl'
# EXAM-2 крок 10 (S82-С2): підказка «повтор ✗ → рядок у «Свідомо лишено» §0 самері» біля стелі 25 КБ упиралась у храповик (самері не росте).
#   Тепер повтор тримає ЖУРНАЛ ІСПИТУ (`<мітка>.kept.jsonl`, спільний для моделей сесії): пункт, доказ, рядок доказу, чому; наступний раунд
#   сесії отримує його у вході («уже суджено хибним — не піднімай без нового доказу») — та сама дія, що рядок «Свідомо лишено», без росту
#   самері. Між сесіями журнал не живе (/tmp): нести пункт далі — рядок у самері, коли є місце (шаблон самері). EXAM_INJECT=kept — як було.
def kept_path():
    return (os.environ.get('LENS_EXAM_MARK') or f'/tmp/lens-exam-{hc.sid()}.md') + '.kept.jsonl'

def kept_load():
    if os.environ.get('EXAM_INJECT') == 'kept': return []
    try: return [json.loads(l) for l in open(kept_path(), encoding='utf-8') if l.strip()]
    except (OSError, ValueError): return []

def kept_add(recs):
    old = kept_load(); new = [x for x in recs if not any(_same(x, o) for o in old)]
    if new and os.environ.get('EXAM_INJECT') != 'kept':
        with open(kept_path(), 'a', encoding='utf-8') as f:
            for x in new: f.write(json.dumps(x, ensure_ascii=False) + '\n')
def _words(t): return {w for w in re.findall(r'[\w«»`./-]{4,}', t.lower())}
def _same(a, b):
    wa, wb = _words(a['text']), _words(b['text']); j = len(wa & wb) / max(1, len(wa | wb))
    return j >= 0.2 or (bool(a.get('ref')) and a.get('ref') == b.get('ref') and j >= 0.08)

def repeats(head, items, texts):
    """Записує ✗ цього раунду в історію сесії; → [(n, head попереднього раунду)] для ✗, що вже були ✗ у раунді на іншому HEAD."""
    try: old = [json.loads(l) for l in open(hist_path(), encoding='utf-8') if l.strip()]
    except (OSError, ValueError): old = []
    now = [dict(head=head, n=n, ref=v['ref'], text=texts[n - 1]) for n, v in sorted(items.items()) if v['v'] == '✗' and n <= len(texts)]
    seen = {}
    for c in now:
        for o in old:
            if o['head'] != head and _same(c, o): seen.setdefault(c['n'], o['head'])
    with open(hist_path(), 'a', encoding='utf-8') as f:
        for c in now:
            if not any(o['head'] == head and o['n'] == c['n'] for o in old): f.write(json.dumps(c, ensure_ascii=False) + '\n')
    return sorted(seen.items())

def complete(ans, qs):
    """Усі блоки є, і блоки, крім останнього, не порожні (≥ 10 знаків): REV-8 Р4 — порожня відповідь давала «незрозуміло 0» (зуб EXAM_INJECT=empty)."""
    if not all(re.search(rf'(?m)^## {n}\b', ans) for n, _ in qs): return False
    if os.environ.get('EXAM_INJECT') == 'empty': return True
    body = lambda n: (re.search(rf'(?ms)^## {n}\b[^\n]*\n(.*?)(?=^## \d+\b|\Z)', ans) or [None, ''])[1]
    return all(len(body(n).strip()) >= 10 for n, _ in qs[:-1])

SNAP_OLD = 1800   # с: старший знімок /tmp/exam-* — від упалого прогону (стеля прогону 900 с)

def _snap_sweep(rs):
    """Прибрати знімки упалих прогонів: зареєстровані worktree /tmp/exam-*, старші за SNAP_OLD, і теки без репо."""
    for r in rs:
        for ln in hc.git(r, 'worktree', 'list', '--porcelain').split('\n'):
            w = ln[9:] if ln.startswith('worktree ') else ''
            if w.startswith('/tmp/exam-') and (not os.path.exists(w) or time.time() - os.path.getmtime(w) > SNAP_OLD):
                subprocess.run(['git', '-C', r, 'worktree', 'remove', '--force', w], capture_output=True)
        subprocess.run(['git', '-C', r, 'worktree', 'prune'], capture_output=True)
    for d in glob.glob('/tmp/exam-*'):
        try: old = time.time() - os.path.getmtime(d) > SNAP_OLD
        except OSError: continue   # паралельний запуск уже прибрав свій знімок (QR CC-34: два selftest разом — FileNotFoundError)
        if old: shutil.rmtree(d, ignore_errors=True)

# EXAM-2 крок 2 (Р1, Sol №2 · №1; Konst 16.12 «працюй далі за планом»): КЛЮЧ ПЕРЕДАЧІ — `.claude/handoff_key.md` репо самері: таблиця
#   «| `ознака` | стан | джерело | де |»; стан «першим» → ознака мусить стояти у відповіді 1, «чекає Konst» → у відповіді 3. Ознака — дослівний
#   рядок (id черги, ім'я змінної, слово кроку); синоніми — через «;» у бектиках (`CODEX_AUTH_JSON_B64;токен Codex`). Агент дописує рядок
#   у мить рішення, не на переїзді. Ключ — у СУДДІ, не у вході: знімок видаляє файл перед моделлю (інакше новий агент читає відповіді).
#   Пропуск ключа додається до «незрозуміло K» — печатки нема. Ключа нема → «ключа нема» (ⓘ), іспит судиться як до кроку 2.
#   Світ (16.12.2026): еталон схований від агента (arXiv 2610.33956); точний збіг — де значення одне, переказ — LLM-суддя (OpenRouter
#   «LLM-as-a-Judge»; LangChain · Similarweb). Беремо: схований ключ і точний збіг ознаки з синонімами. Не беремо: LLM-суддю (ціна, шум).
KEY = os.path.join('.claude', 'handoff_key.md')
KEY_Q = {'першим': '1', 'чекає konst': '3'}

def key_rows(text):
    """→ [(ознака, стан)] з таблиці ключа; рядки з іншим станом — довідка, не судяться."""
    out = []
    for m in re.finditer(r'^\|\s*`([^`]+)`\s*\|\s*([^|]+?)\s*\|', text or '', re.M):
        st = m.group(2).strip().lower()
        if st in KEY_Q: out.append((m.group(1).strip(), st))
    return out

def blocks(ans):
    """→ {'1': текст, …} за заголовками «## N» відповіді."""
    parts = re.split(r'(?m)^##\s*(\d)\s*$', ans or '')
    return {parts[i]: parts[i + 1] for i in range(1, len(parts) - 1, 2)}

def key_misses(ans, rows):
    """→ [«ознака» (стан → відповідь N)] — чого відповідь не назвала (будь-який синонім з «;» рахується)."""
    if os.environ.get('EXAM_INJECT') == 'keyblind': return []   # зуб: суддя ключа сліпий
    b = blocks(ans)
    return [f'«{x}» ({st} → відповідь {KEY_Q[st]})' for x, st in rows
            if not any(a.strip().lower() in b.get(KEY_Q[st], '').lower() for a in x.split(';') if a.strip())]

def snapshot(rs, pins=None):
    """→ (тека знімка, [репо знімка], рядок «знімок: …»). Лише закомічене: worktree --detach на HEAD кожного репо (pins — закріплені SHA раунду), теки поруч."""
    _snap_sweep(rs)
    d = tempfile.mkdtemp(prefix='exam-', dir='/tmp'); out = []
    for r in rs:
        w = os.path.join(d, os.path.basename(r))
        p = subprocess.run(['git', '-C', r, 'worktree', 'add', '--detach', w, (pins or {}).get(os.path.basename(r)) or 'HEAD'], capture_output=True, text=True)
        if p.returncode: snap_drop(d, rs); raise RuntimeError(f'знімок {os.path.basename(r)}: {p.stderr.strip()[-200:]}')
        out.append(w)
        kf = os.path.join(w, KEY)
        if os.path.exists(kf): os.remove(kf)   # EXAM-2 крок 2: ключ — у судді, не у вході
    dirty = sum(len([x for x in hc.git(r, 'status', '--porcelain').split('\n') if x.strip()]) for r in rs)
    line = 'знімок: ' + heads_short(out) + (f' · незакомічене поза іспитом: {dirty}' if dirty else '')
    return d, out, line

def snap_drop(d, rs):
    for r in rs:
        w = os.path.join(d, os.path.basename(r))
        if os.path.exists(w): subprocess.run(['git', '-C', r, 'worktree', 'remove', '--force', w], capture_output=True)
        subprocess.run(['git', '-C', r, 'worktree', 'prune'], capture_output=True)
    shutil.rmtree(d, ignore_errors=True)

# EXAM-2 крок 5 (Р4 · Sol №5): ЗАПИС РАУНДУ. Haiku і Terra — два фонові процеси (start_facts), кожен брав свій `worktree add HEAD`:
#   між ними міг лягти коміт (народження самері) — і стан зеленів від Haiku, поки Terra ще йшла. Тепер раунд — один запис поруч з міткою
#   (`<мітка>.round.json`): ID, закріплені SHA кожного репо, хеш питань, стан кожного виклику (йде · чекає входу · готово · помилка · пропущено)
#   і хеш відповіді. Друга модель приєднується до раунду (той самий HEAD — завжди; інший — лише в перші ROUND_JOIN с, тобто запуск разом)
#   і бере знімок на ЗАКРІПЛЕНИХ SHA — той самий для всіх. Поки виклик раунду йде — печатки нема (результати публікуються разом).
#   Вирок прив'язано до ID раунду й хешу відповіді мітки. `--new-round` — новий раунд примусово. EXAM_INJECT=round — без раунду (зуб).
#   Практика (17.12.2026): прогін оцінювання — незмінний знімок вхідних даних з ID і хешем, результати моделей — до одного ID
#   (MLflow «Evaluation datasets»: dataset digest; lm-evaluation-harness `--log_samples` — хеш кожного запиту). Беремо ID + хеш +
#   закріплений коміт; не беремо спільну теку worktree на два процеси — потрібен лічильник посилань, а SHA дає той самий вміст.
ROUND_JOIN = 60      # с: «запущено разом» — start_facts пускає обидві моделі за долі секунди; агент за 60 с не виправить і не закомітить
ROUND_STALE = 1000   # с понад очікування входу: стеля прогону 880–900 с — виклик довше «йде» вже впав

def round_path():
    b = os.environ.get('LENS_EXAM_MARK') or f'/tmp/lens-exam-{hc.sid()}.md'
    return b + '.round.json'

def qhash(path=QFILE):
    import hashlib; return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:12]

def ahash(ans):
    import hashlib; return hashlib.sha256((ans or '').strip().encode('utf-8')).hexdigest()[:12]

def _rounds_rw(fn):
    """Прочитати → fn(rounds) → записати, під замком (два процеси раунду пишуть одночасно)."""
    import fcntl
    p = round_path()
    with open(p + '.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        try: rd = json.load(open(p, encoding='utf-8'))
        except (OSError, ValueError): rd = []
        out = fn(rd)
        tmp = p + '.tmp'; json.dump(rd, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False); os.replace(tmp, p)
        return out

def rounds():
    try: return json.load(open(round_path(), encoding='utf-8'))
    except (OSError, ValueError): return []

def slot(model): return who(model) or 'claude'

# EXAM-2 крок 8 (Р2 · Sol №8): орієнтир — 2 раунди на передачу (повний удвох → пакет правок → повний на фінальному знімку). Раунд
#   рахується, коли хоч один виклик дав відповідь. Третій і далі НЕ зупиняються (Konst QR CC-30, 23.12.2026: «можемо його ганяти, скільки
#   нам заманеться… просто головне виміряти») — рядок ⓘ з лічбою й ціною; `--why «…»` — за бажанням, у запис раунду. LENS_EXAM_ROUNDS — інший орієнтир.
def rounds_done(rd=None): return sum(1 for x in (rounds() if rd is None else rd) if any(c.get('st') == 'готово' for c in x.get('calls', {}).values()))
def budget(): return int(os.environ.get('LENS_EXAM_ROUNDS') or 2)

def pinned(rs):
    """{ім'я репо: SHA} — HEAD, закріплений тим, хто запускав (exam_auto: LENS_EXAM_PIN), інакше нинішній. EXAM-3, Sol №10."""
    p = os.environ.get('LENS_EXAM_PIN', '').split(); ok = len(p) == len(rs) and all(re.fullmatch(r'[0-9a-f]{40}', x) for x in p)
    return dict(zip((os.path.basename(r) for r in rs), p if ok else hc.heads(rs).split(' ')))

def round_join(rs, model, new=False, why=''):
    """→ (ID раунду, {репо: SHA}, ⓘ орієнтиру | '') — приєднатися до відкритого раунду чи почати новий; виклик моделі → «йде».
    Понад орієнтир — лише рядок ⓘ, раунд іде."""
    cur = pinned(rs); qh = qhash(); s = slot(model)
    def fn(rd):
        last = rd[-1] if rd else None; warn = ''
        join = (not new and last and last.get('q') == qh and s not in last.get('calls', {})
                and (last.get('heads') == cur or time.time() - last.get('t', 0) < ROUND_JOIN))
        if not join:
            n = rounds_done(rd)
            if n >= budget() and os.environ.get('EXAM_INJECT') != 'budget':
                usd = sum(c.get('usd') or 0 for x in rd for c in x.get('calls', {}).values())
                warn = f'ⓘ раунд {n + 1} (орієнтир {budget()}; досі ≈${usd:.3f})' + (f': {why.strip()[:160]}' if (why or '').strip() else '')
            import hashlib
            last = dict(id=f"R{len(rd) + 1}-{hashlib.sha1((json.dumps(cur, sort_keys=True) + qh).encode()).hexdigest()[:7]}",
                        t=time.time(), heads=cur, q=qh, calls={}, **({'why': why.strip()} if warn else {})); rd.append(last)
        last['calls'][s] = dict(st='йде', t=time.time())
        return last['id'], dict(last['heads']), warn
    return _rounds_rw(fn)

def bg_checks():
    """Фонові модельні перевірки ревізії (doc_drift · konst_words, Haiku) — ціна з їхніх кешів у LENS_DRIFT_DIR: → {прилад: (N, $)}."""
    out = {}
    for name, pat in (('doc_drift', 'lens-drift-*.txt'), ('konst_words', 'lens-kwords-*.txt')):
        for f in glob.glob(os.path.join(os.environ.get('LENS_DRIFT_DIR', '/tmp'), pat)):
            try: m = re.search(r'≈\$([\d.]+)', open(f, encoding='utf-8').readline())
            except OSError: continue
            n, c = out.get(name, (0, 0.0)); out[name] = (n + 1, c + (float(m.group(1)) if m else 0.0))
    return out

def cost_line():
    """Ціна передачі сесії: раунди іспиту ($, кредити Terra) + фонові модельні перевірки ревізії."""
    rd = rounds(); usd = sum(c.get('usd') or 0 for x in rd for c in x.get('calls', {}).values()); cr = sum(c.get('credits') or 0 for x in rd for c in x.get('calls', {}).values())
    bg = bg_checks(); bu = sum(c for _, c in bg.values())
    return (f'ціна передачі: раундів {rounds_done(rd)} (орієнтир {budget()}) · іспит ≈${usd:.3f}' + (f' + {cr:.1f} кредитів Codex' if cr else '')
            + (' · фонові перевірки ревізії ≈$' + f'{bu:.3f} (' + ' · '.join(f'{k} {n}' for k, (n, _) in bg.items()) + ')' if bg else '')
            + f' · разом ≈${usd + bu:.3f}')

def round_set(rid, model, **kw):
    def fn(rd):
        for x in rd:
            if x.get('id') == rid: x.setdefault('calls', {}).setdefault(slot(model), {}).update(kw, t2=time.time())
    _rounds_rw(fn)

def round_busy(rid):
    """Виклики раунду, що ще йдуть (не впали за стелею часу) → [(модель, стан)]."""
    x = next((x for x in rounds() if x.get('id') == rid), None)
    if not x: return []
    return [(m, c['st']) for m, c in x.get('calls', {}).items()
            if c.get('st') in ('йде', 'чекає входу') and time.time() - c.get('t', 0) < ROUND_STALE + float(c.get('wait') or 0)]

def run(root='/home/user', model='haiku', effort='medium', live=False, dry=False, new_round=False, why=''):
    w0 = os.environ.get('LENS_EXAM_WHO'); os.environ['LENS_EXAM_WHO'] = who(model)   # мітка цієї моделі
    try: return _run_top(root, model, effort, live, dry, new_round, why)
    finally:
        if w0 is None: os.environ.pop('LENS_EXAM_WHO', None)
        else: os.environ['LENS_EXAM_WHO'] = w0

def _run_top(root, model, effort, live, dry, new_round=False, why=''):
    if effort not in EFFORTS: return f'іспит: effort «{effort}» — не з {EFFORTS}', 2
    rs0 = hc.session_repos(root)
    if not rs0 or not subject(rs0): return 'іспит: репо з самері не знайдено', 1
    if live: return _run(root, rs0, model, effort, 'знімок: нема (--live — робоче дерево, незакомічене теж читається)', mb=machine_block(rs0))
    rid, pins, bw = (None, None, '') if dry or os.environ.get('EXAM_INJECT') == 'round' else round_join(rs0, model, new_round, why)   # крок 5: раунд — до знімка
    mb = machine_block(rs0, pins)   # EXAM-2 крок 3: зі справжніх репо (гілка, печатка) — до знімка; HEAD — закріплений раунду
    try: d, rs, sline = snapshot(rs0, pins)
    except RuntimeError as e:
        if rid: round_set(rid, model, st='помилка')
        return f'іспит: {e}', 1
    fin = 'помилка'
    try:
        if dry: return f"{sline}\n(--dry-run: тека {d} · репо {len(rs)} · модель не викликано)", 0
        if rid: sline += f' · раунд {rid}' + (f'\n{bw}' if bw else '')
        wl = float(os.environ.get('LENS_EXAM_WAIT_LOGIN') or 0)   # вхід Codex на старті (Konst EquipLens S82 15.12.2026): знімок — зараз, модель — коли Konst увійшов
        if wl and who(model) and not codex_ok():
            if rid: round_set(rid, model, st='чекає входу', wait=wl)
            t1 = time.time()
            while time.time() - t1 < wl and not codex_ok(): time.sleep(float(os.environ.get('LENS_EXAM_WAIT_STEP') or 10))
            if not codex_ok(): fin = 'пропущено'; return f'іспит {model}: вхід Codex не зроблено за {int(wl)} с — іспит лише основною моделлю (мітки {model} нема)', 0
            if os.environ.get('LENS_EXAM_SPARE') and who(model) == DUO and second() != DUO and os.environ.get('EXAM_INJECT') != 'latespare':   # до входу залишок невідомий: `second` на старті бачив [] → Sol (аудит sonnet 25.12)
                if rid: round_set(rid, model, st='пропущено')
                sline += f'\nⓘ ліміт ChatGPT < {LEFT_MIN} % — {SPARE} замість {model}; вирок — verdict <файл> --model {SPARE}'
                model = SPARE; os.environ['LENS_EXAM_WHO'] = who(model); turns(model)   # попередню мітку повертає run()
                if rid: round_set(rid, model, t=time.time())
            if rid: round_set(rid, model, st='йде')
        try: krows = key_rows(open(os.path.join(subject(rs0), KEY), encoding='utf-8').read())
        except OSError: krows = None
        out, code = _run(d, rs, model, effort, sline, krows, mb, rid)
        fin = 'готово' if code == 0 else 'помилка'
        return out, code
    finally:
        snap_drop(d, rs0)
        if rid and not dry:
            try: mt = open(mark_path(), encoding='utf-8').read() if fin == 'готово' else ''
            except OSError: mt = ''
            mm = _meta(mt.split('\n')) if mt else {}   # крок 8: ціна виклику — у запис раунду (облік передачі)
            round_set(rid, model, st=fin, ans=ahash(mt.split('\n\n', 1)[-1].split('\n<!--VERDICT-->')[0]) if mt else '', usd=mm.get('total_cost_usd'), credits=mm.get('credits'))

def _run(root, rs, model, effort, sline, krows=None, mb='', rid=None):
    repo = subject(rs)
    qs = questions(); t0 = time.time()
    spare = who(model) == SPARE != DUO and second() == SPARE   # Terra зараховується замість Sol лише за нестачі ліміту, не за ручний `--model terra`
    ans, meta = run_model(root, prompt(root, repo, rs, qs, mb), model, effort)
    k = unclear(ans); ok = complete(ans, qs) and not meta.get('is_error')   # EXAM-2 крок 1: помилка моделі — іспит неповний, не ✓
    km = key_misses(ans, krows) if krows else []
    if ok and k is not None and km: k += len(km)
    kt = (' · ключ передачі: ' + (f'пропущено {len(km)} — ' + ' · '.join(km[:4]) if km else f'✓ {len(krows)} з {len(krows)}')) if krows else (' · ключа нема (ⓘ — `.claude/handoff_key.md`)' if krows is None else '')
    ax = aside6(ans); at = (' (поза лічбою: ' + ' · '.join(f'{t} {n}' for t, n in ax.items()) + ')') if ax else ''
    line = (f"іспит {heads_short(rs)} · незрозуміло {k}{at}" + kt) if ok and k is not None else 'іспит неповний (модель не дала всі блоки)'
    rmeta = dict(round=rid, q=qhash(), ans=ahash(ans)) if rid else {}
    if spare: rmeta['spare'] = True
    # крок 5: мітка знає свій раунд і хеш відповіді
    if who(model) and meta.get('is_error'):   # S86: збій codex — Terra недоступна на цьому HEAD, печатку не блокує (причина — з виводу)
        why_ = ' '.join(str(meta.get('error') or 'код виходу ≠ 0').split())[-120:]
        line = f'іспит {heads_short(rs)} · недоступна: {why_}'; rmeta['unavailable'] = True
    if sline.startswith('знімок: нема (--live'): rmeta['live'] = True; line += ' · --live: діагностичний, поза печаткою'   # крок 6
    open(mark_path(), 'w', encoding='utf-8').write(f"{hc.heads(rs)}\n{line}\n{json.dumps(dict(meta, model=model, effort=effort, **rmeta), ensure_ascii=False)}\n\n{ans}\n")
    cost = meta.get('total_cost_usd'); turns = meta.get('num_turns')
    tail = f" · модель {model} · effort {effort} · {int(time.time() - t0)} с" + (f" · ≈${cost:.3f}" if isinstance(cost, (int, float)) else '') + (f' · ходів {turns}' if turns else '')
    if meta.get('error'): tail += f" · помилка: {meta['error'][-200:]}"
    if meta.get('credits'): tail += f" · ≈{meta['credits']} кредитів"
    return f"{ans}\n\n{sline}\n{line}{tail}\n(мітка: {mark_path()} — звір кожну відповідь з репо таблицею «питання · відповідь · правда з репо · ✓/✗»)", 0 if ok else 1

VLINE = re.compile(r'^\s*(\d+)\s*[|·.)]?\s*(✓|✗|\?)\s*[|·]?\s*`?([^\s`|]+:\d+)?`?\s*[|·—-]?\s*(.*)$')

# EXAM-2 крок 6 (Sol №6): доказ вироку — лише рядок КОМІТУ МІТКИ, не робочої копії: старий `_ref_text` підставляв поточний текст, якщо в
#   коміті мітки рядка не було, — і справжню знахідку старого раунду можна було відкинути рядком, що з'явився пізніше. Адреса —
#   `Репо:шлях:рядок` (чи `Репо/шлях`, абсолютний шлях знімка / кореня); голий шлях, що є в двох репо (`CLAUDE.md:11` — і продукт, і ядро),
#   — відмова «неоднозначна», не перше-ліпше репо. Вирок зберігає обидва уривки: пункт блоку 6 і рядок доказу. Мітка `--live` (робоче
#   дерево — незакомічене теж) — діагностична: робоча копія для вироку дозволена, печатки нема. EXAM_INJECT=wcopy — стара підстановка (зуб).
#   Практика (17.12.2026): доказ — постійне посилання на коміт, не на гілку (docs.github.com «Getting permanent links to files»); SARIF
#   `versionControlProvenance.revisionId` + `artifactLocation.uriBaseId` — адреса з коренем репо, щоб не плутати однакові шляхи. Беремо обидва.
def _ref_git(path, line, rs, mark):
    """`шлях:рядок` у коміті мітки → (текст рядка | None, помилка | None, канонічна адреса `Репо:шлях:рядок`)."""
    heads = dict(zip(rs, mark.split(' '))) if mark else {}
    names = {os.path.basename(r): r for r in rs}
    p = re.sub(r'^/tmp/exam-[^/]+/', '', path); p = re.sub(r'^/home/user/', '', p)
    m = re.match(r'^([\w.-]+):(.+)$', p)
    if m and m.group(1) in names: cand = [(names[m.group(1)], m.group(2))]          # Репо:шлях
    elif p.split('/', 1)[0] in names and '/' in p: cand = [(names[p.split('/', 1)[0]], p.split('/', 1)[1])]   # Репо/шлях
    elif os.path.isabs(p): cand = [(r, os.path.relpath(p, r)) for r in rs if p.startswith(r.rstrip('/') + '/')]
    else: cand = [(r, p) for r in rs]                                                # голий шлях — шукаємо в усіх
    hits = []
    for r, rel in cand:
        if r not in heads: continue
        q = subprocess.run(['git', '-C', r, 'show', f'{heads[r]}:{rel}'], capture_output=True, text=True, errors='replace')
        if q.returncode == 0: hits.append((r, rel, q.stdout.splitlines()))
    if len(hits) > 1:
        return None, f'неоднозначна адреса `{path}:{line}` — файл є в {" і ".join(os.path.basename(h[0]) for h in hits)}: пиши `Репо:шлях:рядок`', None
    if not hits: return None, None, None
    r, rel, L = hits[0]; canon = f'{os.path.basename(r)}:{rel}:{line}'
    return (L[int(line) - 1] if 1 <= int(line) <= len(L) else None), None, canon

def _ref_text(ref, root, rs, mark='', live=False):
    """→ (текст рядка | None, помилка | None, канонічна адреса). Робоча копія — лише для мітки `--live` (діагностична) чи зуба wcopy."""
    path, line = ref.rsplit(':', 1)
    g, err, canon = _ref_git(path, line, rs, mark)
    if err or isinstance(g, str): return g, err, canon
    if live or os.environ.get('EXAM_INJECT') == 'wcopy':
        for base in [root] + list(rs):
            f = path if os.path.isabs(path) else os.path.join(base, path)
            if os.path.isfile(f):
                try: L = open(f, encoding='utf-8', errors='replace').read().splitlines(); return (L[int(line) - 1] if 1 <= int(line) <= len(L) else None), None, ref
                except OSError: return None, None, None
    return None, None, None

def _ref_ok(ref, root, rs, mark=''): return _ref_text(ref, root, rs, mark)[0] is not None

_NORM = lambda t: re.sub(r'\s+', ' ', re.sub(r'[`*_]', '', t)).strip().lower()
def guill(s):
    """EXAM-2 крок 11 (S82-С3): цитати «…» до ПАРНОЇ дужки — «Меню «···» у шапці» дає і зовнішню, і внутрішню (стара `«([^«»]+)»` бачила
    лише «···» — 3 знаки, і вирок з правильною цитатою відкидався). Той самий розбір, що якір «Свідомо лишено» (handoff_check.kept_anchor).
    EXAM_INJECT=flatq — старий розбір (зуб)."""
    if os.environ.get('EXAM_INJECT') == 'flatq': return re.findall(r'«([^«»]+)»', s)
    out, st = [], []
    for i, ch in enumerate(s):
        if ch == '«': st.append(i)
        elif ch == '»' and st: a = st.pop(); out.append(s[a + 1:i])
    return out

def quoted(why, line):
    """REV-8 Р4 (Sonnet B6 ⟂ Sol 3): ✗ іспиту — з цитатою: у «чому» є «…» — підрядок рядка доказу, ≥ min(6, довжина рядка) знаків.
    Без цього «справжніх 0 з K» отримувалось без звірки — посилання на будь-який наявний рядок.
    Практика (15.12.2026): цитату перевіряють машинно — точний підрядок після нормалізації пробілів (Förster & Schröder, medRxiv 2026
    «Verifiable by Construction»); беремо. Суддю-модель «чи цитата підтримує вирок» (GRACE, arXiv 2609.23726) — ні: вирок — агента (MODELS.md П1–П9).
    Лише для ✗: ✓ і «?» лічаться справжніми — хибний ✓ не дає печатки."""
    ln = _NORM(line)
    if not ln: return True   # рядок — сама розмітка (```, ---): цитувати нічого
    return any(len(q) >= min(6, len(ln)) and q in ln for q in (_NORM(x) for x in guill(why)) if q)

def verdict(src, root='/home/user'):
    """Вирок агента на кожен пункт блоку 6 мітки (той самий HEAD) → дописується в мітку. → (рядок, код)."""
    rs = hc.session_repos(root)
    try: txt = open(mark_path(), encoding='utf-8').read().split('\n<!--VERDICT-->')[0]
    except OSError: return 'вирок: мітки іспиту нема — спершу run', 1
    ls = txt.split('\n'); k = unclear(txt.split('\n\n', 1)[-1])
    moved = ls[0] != hc.heads(rs)   # знімок: вирок судить коміт мітки й після нових комітів; печатку — state (вимагає іспит на HEAD)
    live = bool(_meta(ls).get('live'))   # крок 6: мітка --live — діагностична
    mm = _meta(ls)   # крок 5: вирок — до ID раунду й хешу відповіді мітки
    ok, note = (True, '') if os.environ.get('LENS_EXAM_WHO') == 'delta' else hands(rs, mm.get('round'))   # крок 8: дельта нових рук не вимагає
    if not ok: return f'вирок не прийнято: {note}', 1
    if not k: return 'вирок: у блоці 6 нема пунктів — судити нічого', 1
    items, errs = {}, []
    for l in open(src, encoding='utf-8').read().splitlines():
        m = VLINE.match(l)
        if not m: continue
        n, v, ref, why = int(m.group(1)), m.group(2), m.group(3), m.group(4).strip()
        rt = _ref_text(ref, root, rs, ls[0], live) if ref else (None, None, None); lt = rt[0]
        if v == '✗' and not ref: errs.append(f'{n}: ✗ без `шлях:рядок`')
        elif ref and rt[1]: errs.append(f'{n}: {rt[1]}')
        elif ref and lt is None: errs.append(f'{n}: `{ref}` — нема такого файла чи рядка в коміті мітки' + ('' if live else ' (робоча копія не судиться — крок 6)'))
        elif v == '✗' and len(why) < 10: errs.append(f'{n}: ✗ без «чому» (≥ 10 знаків)')
        elif v == '✗' and os.environ.get('EXAM_INJECT') != 'quote' and not quoted(why, lt):   # зуб EXAM_INJECT=quote — стара поведінка
            errs.append(f'{n}: ✗ без цитати рядка доказу — у «чому» «…» з `{ref}` (≥ 6 знаків; рядок: «{lt.strip()[:60]}»)')
        items[n] = dict(v=v, ref=(rt[2] or ref) if ref else ref, why=why, line=(lt or '').strip()[:300] if ref else None)
    miss = [n for n in range(1, k + 1) if n not in items]
    if miss: errs.append(f'бракує пунктів {miss} з {k}')
    if errs: return 'вирок не прийнято: ' + ' · '.join(errs), 1
    its = items6(txt.split('\n\n', 1)[-1]) or []
    for n in items: items[n]['item'] = its[n - 1].strip()[:300] if n <= len(its) else None   # крок 6: обидва уривки — пункт і доказ
    real = sum(1 for n in range(1, k + 1) if items[n]['v'] != '✗')   # ? — не певен = справжній
    # EXAM-3 крок 2: клас справжньої знахідки дає машина за `шлях:рядок`; без адреси чи поза переліком — «зупиняє». Зуб: EXAM_INJECT=nostop.
    h0 = dict(zip(rs, ls[0].split(' '))); live_, nx = es.ctx(rs, h0, summ); stops, minor = [], []
    for n in range(1, k + 1):
        if items[n]['v'] == '✗': continue
        st, wh = es.by_ref(items[n]['ref'], items[n]['item'], rs, h0, live_, nx); items[n]['stop'] = st; items[n]['where'] = wh
        (stops if st else minor).append(f"{n} `{items[n]['ref'] or 'без адреси'}` — {wh}")
    open(mark_path(), 'w', encoding='utf-8').write(txt + '\n<!--VERDICT-->\n' + json.dumps({'head': ls[0], 'k': k, 'real': real, 'stop': len(stops), 'stops': stops, 'minor': minor, 'round': mm.get('round'), 'ans': mm.get('ans'), 'items': items}, ensure_ascii=False) + '\n')
    if mm.get('round') and not live: round_set(mm['round'], os.environ.get('LENS_EXAM_WHO') or 'haiku', stop=len(stops), minor=len(minor))   # лічба за раундами — для стелі
    rep = repeats(ls[0], items, items6(txt.split('\n\n', 1)[-1]) or [])
    if os.environ.get('EXAM_INJECT') == 'kept':   # зуб: стара підказка — рядок у самері
        tip = ''.join(f'\nповтор ✗: пункт {n} уже був хибним у раунді на іншому HEAD → рядок у «Свідомо лишено» §0 самері тим самим комітом'
                      f' (формат — `tools/claude-code/templates/SUMMARY_template.md`)' for n, _ in rep)
    else:   # крок 10: повтор — у журнал іспиту, наступний раунд сесії отримає його у вході; самері не росте
        kept_add([dict(text=items[n].get('item') or '', ref=items[n].get('ref'), line=items[n].get('line'), why=items[n].get('why'), head=ls[0]) for n, _ in rep])
        tip = ''.join(f'\nповтор ✗: пункт {n} уже був хибним у раунді на іншому HEAD → записано в журнал іспиту (`{kept_path()}`): наступний раунд сесії'
                      ' отримає його у вході; самері не росте (рядок «Свідомо лишено» — лише щоб нести в наступні сесії, коли є місце)' for n, _ in rep)
    mv = ' · вирок на коміті мітки (HEAD уже новий) — печатка лише з іспитом на поточному HEAD' if moved else ''
    lv = ' · мітка --live — діагностична, поза печаткою' if live else ''
    try: rv = hc.stored_seal(rs)   # крок 7 (Sol №7): печатку ревізії на цьому HEAD перераховано з кешу машини й нового вироку — без нового revision
    except Exception: rv = None
    rv = f'\nпечатка ревізії (перераховано вироком на цьому HEAD): {rv}' if rv else ''
    caught = ''.join('\n' + x for x in catch([('моделі', v['why']) for v in items.values() if v['v'] == '✓']))
    table = (three(rs, mm.get('round')) if os.environ.get('LENS_EXAM_WHO') != 'delta' else '') + (f'\n{note}' if note else '')
    return f'вирок прийнято: справжніх {real} з {k}' + ((f' · зупиняє {len(stops)} · дрібних {len(minor)}' + (' — виправ, закоміть; фінальний іспит — на ревізії' if stops else ' — печатка «іспит ✓» з цим числом; дрібне виправ, закоміть і `handoff_exam.py delta` (повного не треба)')
            + ''.join(f'\n  зупиняє: {x}' for x in stops) + ''.join(f'\n  дрібне: {x}' for x in minor)) if real else ' — печатка «іспит ✓»' if not live else '') + mv + lv + tip + rv + caught + table, 0

# S85 (💡 Konst «петля сторожа стиснення» — «приймаю з підсиленням», 17.12.2026): після іспиту можна дописувати записи, яких старт не читає
#   (журнал гачків ядра, звіти другої думки, архів) — іспит лишається живим. Підсилення проти 💡: §0, ключ передачі й черга — НЕ тут (їх і судить іспит:
#   правка — новий раунд); review-файли примірки — теж ні (§0 веде на них як на точки входу). Зуб EXAM_INJECT=free — виняток вимкнено.
JOURNAL_FREE = re.compile(r'^(tools/claude-code/exam_catches\.tsv|tools/claude-code/hooks/HOOK_JOURNAL\.md|tools/claude-code/hooks/journal/[^/]+\.md|reviews/[^\n]+\.md|archive/[^\n]+)$')
JOURNAL_MAX = 3   # рядків §1 після іспиту: запис результату — 1–2; більше — це вже новий зміст, нехай його читає іспит
# EXAM-2 крок 9 (Р3 · Sol №9 · S82-С1): виняток «лише рядки §1» звужено до механічно перевірених. (а) Доданий рядок з рішенням — порядок ·
#   дозволи · строки · маршрут · слово Konst · «так» · скасовано / відкладено / заморожено — не журнал: новий агент мусить прочитати його
#   повним іспитом (на підставному diff «Konst: замороження скасовано» давав `journal_only=True`). (б) Правка НАЯВНОГО рядка §1 (раніше —
#   завжди «застарів»: S82 «поверну рядок 20 → новий іспит») — дозволена, якщо механічна: рядки рівні після заміни SHA (7–40 hex) і
#   заглушок «—» · «цей» у клітинці на одне й те саме (дописав коміт у рядок). Інша зміна слова — зміст. EXAM_INJECT=s1 — як до кроку 9.
DECISION = re.compile(r"\bKonst\b|«так\b|\bскасов|\bвідклад|\bзаморож|\bдозв[іо]л|\bпорядок\b|\bпорядку\b|\bстрок|\bдедлайн|\bмаршрут|\bдо \d{1,2}\.\d{1,2}\b", re.I)
SHA = r'(?<![\w-])(?=[0-9a-f]*\d)[0-9a-f]{7,40}(?![\w-])'
def _mech(row, col=None):
    """Рядок §1 без посилань на коміт: клітинка, де лише SHA чи заглушка («—» · «цей» · «(цей)»), → «#»; решта — дослівно, хоч би й число
    (Sol S89 №6: «межа 1200000» → «2300000» проходило за SHA). col — стовпець «коміт» із шапки §1; нема шапки — будь-яка така клітинка."""
    old = os.environ.get('EXAM_INJECT') == 'cells'; out = []   # зуб cells: як до S89 — SHA будь-де в рядку
    for i, c in enumerate(re.split(r'(?<!\\)\|', row.strip().strip('|'))):
        c = re.sub(r'\s+', ' ', c.replace('`', '')).strip(); z = re.sub(SHA, '#', c)
        if old: out.append('#' if z in ('', '—', '-', 'цей', '(цей)', '#') else z); continue
        out.append('#' if col in (None, i) and re.fullmatch(r'|—|-|цей|\(цей\)|#(\s*[·,]\s*#)*', z) else c)
    return '|'.join(out)

def journal_only(rs, old):
    """Від HEAD мітки (old — рядок hc.heads) до HEAD кожного репо — лише додані рядки таблиці §1 найновішого самері і/або записи JOURNAL_FREE?
    → (так/ні, N рядків §1 + файлів-записів, що саме старить: «файл — чому» | '')."""
    olds = old.split(' ')
    if len(olds) != len(rs): return False, 0, 'набір репо інший'
    n = nf = 0
    for r, h0 in zip(rs, olds):
        h = hc.git(r, 'rev-parse', 'HEAD')
        if h == h0: continue
        if subprocess.run(['git', '-C', r, 'merge-base', '--is-ancestor', h0, h], capture_output=True).returncode: return False, 0, f'{os.path.basename(r)}: HEAD мітки — не предок'
        full = summ(r)
        rel = os.path.relpath(full, r) if full else ''
        if os.environ.get('EXAM_INJECT') == 'journal': n += 1; continue   # зуб: без розбору diff
        dr = subprocess.run(['git', '-C', r, '-c', 'core.quotePath=false', 'diff', '--name-status', '--no-renames', h0, h], capture_output=True, text=True)
        if dr.returncode: return False, 0, f'{os.path.basename(r)}: git diff не відповів — не звірено'   # S85 №3: збій git читався як «змін нема»
        st = dict(reversed(x.split('\t', 1)) for x in dr.stdout.split('\n') if x)
        names = list(st)   # аудит Sonnet S85 №1: без --no-renames `git mv` ключа чи черги в archive/ давав лише новий шлях — іспит лишався живим (lore.kernel.org git, 2024)
        rest = names if os.environ.get('EXAM_INJECT') == 'free' else [x for x in names if not JOURNAL_FREE.match(x) or x.startswith('reviews/') and x != 'reviews/INDEX.md' and st[x] != 'A']   # S85 №2: новий звіт — запис; правка чи видалення наявного — ні: §0 на нього веде
        nf += len(names) - len(rest)
        if not rest: continue   # лише записи, яких старт не читає
        if not rel or rest != [rel]:
            oth = [x for x in rest if x != rel]; return False, 0, f'{os.path.basename(r)}: ' + ', '.join(oth[:3]) + (f' і ще {len(oth) - 3}' if len(oth) > 3 else '')
        L = hc.git(r, 'show', f'{h}:{rel}').split('\n')
        i1 = next((i for i, x in enumerate(L) if re.match(r'## §1\b', x)), None)
        if i1 is None: return False, 0, f'{rel} — нема «## §1»'
        i2 = next((i for i in range(i1 + 1, len(L)) if L[i].startswith('## ')), len(L))
        old9 = os.environ.get('EXAM_INJECT') == 's1'; O = hc.git(r, 'show', f'{h0}:{rel}').split('\n')
        for m in re.finditer(r'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', hc.git(r, 'diff', '-U0', h0, h, '--', rel), re.M):
            a, dele, c, d = int(m.group(1)), int(m.group(2) or 1), int(m.group(3)), int(m.group(4) or 1)
            for ln in range(c - 1, c - 1 + d):
                if not (i1 < ln < i2 and L[ln].startswith('| ')): return False, 0, f'{rel}:{ln + 1} — не рядок §1'
            # крок 9 (б) + S89: git зливає сусідні правку й додане в один шматок («(цей)» → SHA у р.13 і новий р.14 під ним) — тож кожен старий
            #   рядок шукає свого механічного двійника в тому ж порядку; решта нових рядків — додані, їх судить крок 9 (а).
            if dele and (old9 or os.environ.get('EXAM_INJECT') == 'hunk' and dele != d): return False, 0, f'{rel}:{c} — змінено рядок §1'
            new = list(range(c - 1, c - 1 + d)); low = c - 1
            hd = next((x for x in L[i1:i2] if x.startswith('| ')), ''); col = next((i for i, x in enumerate(hd.strip().strip('|').split('|')) if 'коміт' in x.lower()), None)
            for k in range(dele):
                o = O[a - 1 + k]; j = next((x for x in new if x >= low and o.startswith('| ') and _mech(o, col) == _mech(L[x], col)), None)
                if j is None: return False, 0, f'{rel}:{c} — рядок §1 змінено чи видалено: {o[:60]}'
                new.remove(j); low = j + 1
            bad = next((x for x in new if not old9 and DECISION.search(L[x])), None)
            if bad is not None: return False, 0, f'{rel}:{bad + 1} — доданий рядок §1 несе рішення («{DECISION.search(L[bad])[0]}»)'   # крок 9 (а)
            n += d
    return n <= JOURNAL_MAX, n + nf, '' if n <= JOURNAL_MAX else f'рядків §1 після іспиту {n} > {JOURNAL_MAX}'

def settled(who_=''):
    """Мітка (основна чи `who_`) на СВОЄМУ HEAD: → (head, скільки зупиняє | None — нема мітки, вироку чи вона діагностична)."""
    w0 = os.environ.get('LENS_EXAM_WHO'); os.environ['LENS_EXAM_WHO'] = who_
    try: t = open(mark_path(), encoding='utf-8').read()
    except OSError: return None, None
    finally: os.environ.pop('LENS_EXAM_WHO') if w0 is None else os.environ.update(LENS_EXAM_WHO=w0)
    ls = t.split('\n'); mm = _meta(ls); m = re.search(r'незрозуміло (\d+)', ls[1] if len(ls) > 1 else '')
    if not m or mm.get('live') or mm.get('unavailable'): return ls[0], None
    if m.group(1) == '0': return ls[0], 0
    try: v = json.loads(t.split('\n<!--VERDICT-->\n')[1].split('\n')[0])
    except (IndexError, ValueError): return ls[0], None
    return ls[0], (v.get('stop', v.get('real')) if v.get('head') == ls[0] else None)

def spared():
    w0 = os.environ.get('LENS_EXAM_WHO'); os.environ['LENS_EXAM_WHO'] = SPARE
    try: return bool(_meta(open(mark_path(), encoding='utf-8').read().split('\n')).get('spare'))
    except OSError: return False
    finally: os.environ.pop('LENS_EXAM_WHO') if w0 is None else os.environ.update(LENS_EXAM_WHO=w0)

def had_once(rs):
    """EXAM-3 (в): друга модель складає РАЗ за переїзд (Sol за шість іспитів узяла ≈ 35 % вікна ChatGPT; пара Haiku + Sol ловила 8–9 з 10, а далі
    виправлене перечитує Haiku повним іспитом). → (ім'я, h7, зупиняло) мітки з вироком на предку поточного HEAD, або None. Зуб: EXAM_INJECT=duoeach."""
    if os.environ.get('EXAM_INJECT') == 'duoeach': return None
    for name in dict.fromkeys((DUO, SPARE)):
        h, st = settled(name); hs = (h or '').split(' ')
        if st is None or len(hs) != len(rs) or h == hc.heads(rs): continue   # на цьому HEAD судить звичайний шлях нижче
        if name == SPARE != DUO and not spared(): continue   # Terra, запущена руками, Sol не замінює
        if all(subprocess.run(['git', '-C', r, 'merge-base', '--is-ancestor', x, 'HEAD'], capture_output=True).returncode == 0 for r, x in zip(rs, hs)):
            return name, ' '.join(x[:7] for x in hs), st
    return None

def capped():
    """EXAM-3 (ґ): → '' або чому ще один повний іспит не запускаємо: три кола вже були чи зупиняльних не меншає. Далі — рядок Konst, не коло.
    Зуб: EXAM_INJECT=nocap."""
    if os.environ.get('EXAM_INJECT') == 'nocap': return ''
    rd = [x for x in rounds() if any(c.get('st') == 'готово' for c in x.get('calls', {}).values())]
    tot = lambda x: sum(c['stop'] for c in x['calls'].values() if c.get('stop') is not None) if any(c.get('stop') is not None for c in x['calls'].values()) else None
    if os.environ.get('EXAM_INJECT') != 'wholecap': rd = rd[1 + max([i for i, x in enumerate(rd) if tot(x) == 0], default=-1):]   # від останнього чистого, не від початку сесії («так» Konst 30.12.2026)
    n = [sum(c.get('stop') or 0 for c in x['calls'].values()) for x in rd if any(c.get('stop') is not None for c in x['calls'].values())]
    way = ' → '.join(map(str, n)); cap = int(os.environ.get('LENS_EXAM_CAP') or es.CAP)
    if n and n[-1] == 0: return ''
    if len(rd) >= cap: return f'стеля іспиту: {len(rd)} кола (зупиняло {way or "без вироку"})'
    if len(n) > 1 and n[-1] >= n[-2]: return f'стеля іспиту: зупиняльних не меншає ({way})'
    return ''

HOW = 'спершу руки: `handoff_exam.py sheet` → `hand <файл>`'
SHEET_HEAD = 'Аркуш рук (EXAM-3 крок 8)'
SHEET_LINES, SHEET_CHARS = 12, 1800
SAY = re.compile(r"(?<![\w'’])(так|приймаю|роби|не треба|згоден)(?![\w'’])", re.I)
MOVE = re.compile(r'(?mi)^\s*(?:#{1,4}[^\n]*(?:перенесенн|перенести|переносимо)|(?:[-*]\s+)?\*{0,2}(?:при перенесенні|перелік перенесення|до перенесення|переносимо))')   # заголовок чи рядок переліку, не згадка в реченні
STAND = re.compile(r'(?:^|/)shots/[^/]+/|(?:^|/)(?:preview|прев)[^/]*(?:/|\.html$)|_v\d+\.html$', re.I)
HLINE = re.compile(r'^\s*(\d+)\s*[.)|·]?\s*(✓|✗|—)\s*[|·]?\s*(?:`?([^\s`|«]+:\d+)`?)?\s*[|·—-]?\s*(.*)$')
CATCH = re.compile(r'вада:\s*`?([\w-]{3,40})`?(?:\s*(?:—|–|:| - )\s*([^\n]*))?', re.I)

def _base(): return os.environ.get('LENS_EXAM_MARK') or f'/tmp/lens-exam-{hc.sid()}.md'
def sheet_path(): return _base() + '.sheet.json'
def hand_path(): return _base() + '.hand.json'
def finds_path(): return _base() + '.hand.finds.json'   # вади рук за всю сесію: руки на новому HEAD не стирають знайденого раніше (Світло УЗ S28)
def catches_path(): return os.environ.get('LENS_CATCHES') or os.path.join(HERE, 'exam_catches.tsv')

def _load(p):
    try: j = json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError): return {}
    return j if isinstance(j, dict) else {}

def last_commit(rs, t0):
    """Час останнього коміту сесії не пізніше t0; трейлера не знайдено — будь-якого коміту (суворіше)."""
    tail = hc.session_tail()
    for pick in ([[f'--grep=session_{tail}']] if tail else []) + [[]]:
        ts = [int(x) for r in rs for x in hc.git(r, 'log', '--format=%ct', *pick).split() if int(x) <= t0]
        if ts: return max(ts)
    return 0

def hands(rs, rid=None):
    """→ (руки чинні для раунду rid | останнього, примітка). Збій перевірки — не блок: (True, «не перевірено: …»). Зуби: EXAM_INJECT=nohands · oldhand."""
    if os.environ.get('EXAM_INJECT') == 'nohands': return True, ''
    try:
        x = next((x for x in rounds() if x.get('id') == rid), None) if rid else (rounds() or [None])[-1]
        try: t = float(_load(hand_path())['t'])
        except (KeyError, TypeError, ValueError): return False, HOW
        same = x and _load(hand_path()).get('heads') == ' '.join(map(str, (x.get('heads') or {}).values()))   # Sol №5: той самий знімок, що читала модель, — чинні, хоч коміт і випередив запис раунду
        if os.environ.get('EXAM_INJECT') == 'oldhand' or same or t >= last_commit(rs, x['t'] if x else time.time()): return True, ''
        return False, HOW
    except Exception as e: return True, f'не перевірено: руки ({type(e).__name__})'

def plain(l):
    """Рядок приладу, не моделі: без пункту переліку, адреси файла й «⟂» (Sol №3: знахідка зі словом «помилка:» ішла в чат як причина збою)."""
    return not re.match(r'\s*([-*•#|]|\d+[.)])', l) and not re.search(r'⟂|\S+\.\w+:\d+', l)

def blind(out, code, rs):
    """Вивід `run` у чат: без рук — ні пунктів, ні кількості, ні шляху мітки; помилку без відповіді — як є."""
    ok, note = hands(rs)
    if ok or not re.search(r'(?m)^## \d|незрозуміло \d|мітка:', out): return out + (f'\n{note}' if ok and note else '')
    err = [l for l in out.splitlines() if re.search(r'помилка:|недоступна', l) and 'незрозуміло' not in l and (plain(l) or os.environ.get('EXAM_INJECT') == 'leak')]
    head = f'ⓘ іспит: відповідь готова; {HOW}' if code == 0 else f'✗ іспит неповний чи модель не відповіла (код {code}); {HOW}'
    return '\n'.join([head] + [l[-200:] for l in err])

def session_files(rs):
    """[(репо, шлях)] — змінене комітами сесії та ще не закомічене."""
    tail = hc.session_tail(); out = {}
    for r in rs:
        q = ['-c', 'core.quotePath=false']
        xs = hc.git(r, *q, 'log', f'--grep=session_{tail}', '--diff-filter=AMR', '--name-only', '--format=') if tail else ''
        for f in (xs + '\n' + hc.git(r, *q, 'diff', '--name-only', 'HEAD') + '\n' + hc.git(r, *q, 'ls-files', '--others', '--exclude-standard')).split('\n'):
            if f and os.path.isfile(os.path.join(r, f)): out[(r, f)] = 1
    return list(out)

def konst_said():
    """Рішення Konst: готовий витяг konst_words (моделі не кличемо; цитата мусить бути в його словах), нема — речення з «так / приймаю / роби / не треба»."""
    import konst_words as kw
    texts = kw.konst_texts()
    if texts is None: raise RuntimeError('журналу сесії нема')
    try: ans = json.load(open(kw.cache_path(texts) + '.json', encoding='utf-8'))[0]
    except (OSError, ValueError, IndexError): ans = None
    if isinstance(ans, list):
        joined = kw.dd.norm(' '.join(texts)); fake = os.environ.get('EXAM_INJECT') == 'fabric'
        return [a['quote'] for a in ans if isinstance(a, dict) and a.get('kind') != 'питання' and a.get('quote') and (fake or kw.dd.norm(a['quote']) in joined)]
    return [next((x for x in re.split(r'(?<=[.!?])\s+|\n+', t) if SAY.search(x)), t) for t in texts if SAY.search(t)]

def build_sheet(rs):
    """→ (пункти, текст аркуша ≤ SHEET_LINES рядків і SHEET_CHARS знаків). Нема фактів виду — рядка нема; збій виду — «не перевірено: …»."""
    cut = lambda t, n: (t := ' '.join(t.split()))[:n] + ('…' if len(t) > n else '')
    said, lists, stands, notes = [], [], [], []
    try: said = [f'Konst: «{cut(q, 80)}» — де це тепер записане?' for q in konst_said()]
    except Exception as e: notes.append(f'не перевірено: слова Konst ({cut(str(e) or type(e).__name__, 60)})')
    try:
        dirs = {}
        for r, f in session_files(rs):
            name = os.path.basename(r)
            if STAND.search(f): m = re.match(r'(.*?shots/[^/]+)/', f); dirs[f'{name}:{m.group(1) if m else os.path.dirname(f) or f}'] = 1
            elif f.endswith('.md') and not es.OLD.search(f) and not hc.SUMF.search(f) and not f.startswith(('tools/', 'kernel/cookbook/')) and MOVE.search(open(os.path.join(r, f), encoding='utf-8', errors='replace').read()):
                lists.append(f'перелік перенесення `{name}:{f}` — чого в ньому бракує?')
        if dirs: stands = ['нові стенди ' + ' · '.join(f'`{cut(d, 60)}`' for d in list(dirs)[:3]) + (f' і ще {len(dirs) - 3}' if len(dirs) > 3 else '') + ' — де стан ще старий?']
    except Exception as e: notes.append(f'не перевірено: файли сесії ({type(e).__name__})')
    big = os.environ.get('EXAM_INJECT') == 'sheetbig'
    if len(lists) > 2: notes.append(f'ще переліків перенесення: {len(lists) - 2} — звір і їх'); lists = lists[:2]
    room = 999 if big else SHEET_LINES - 3 - len(notes) - len(lists) - len(stands); drop = max(0, len(said) - room); said = said[drop:]
    while True:
        items = said + lists + stands + ['що новий агент не знатиме з репо?']
        text = '\n'.join([SHEET_HEAD + ': свій прохід ДО відповіді іспиту' + (f' · ще слів Konst поза аркушем: {drop}' if drop else '')] + notes
                         + [f'{i}. {x}' for i, x in enumerate(items, 1)]
                         + ['Файл: «N ✓|✗|— `[Репо:]шлях:рядок` «цитата» чому» (✓ гаразд · ✗ знайшов ваду, можна «вада: slug — суть без даних» · — чому ≥ 15) → `handoff_exam.py hand <файл>`'])
        if big or len(text) <= SHEET_CHARS or not said: return items, text
        said = said[1:]; drop += 1

def sheet(rs):
    """Аркуш цього HEAD (той самий, поки HEAD не змінився: на його номери відповідає `hand`)."""
    j = _load(sheet_path())
    if j.get('heads') != hc.heads(rs):
        items, text = build_sheet(rs); j = dict(heads=hc.heads(rs), items=items, text=text)
        json.dump(j, open(sheet_path(), 'w', encoding='utf-8'), ensure_ascii=False)
    return j['text']

def sheet_once(rs):
    """Для ревізії на порозі: повний аркуш — раз на стан HEAD."""
    try:
        if _load(sheet_path()).get('heads') == hc.heads(rs) and _load(sheet_path()).get('shown'): return 'ⓘ аркуш рук на цьому HEAD уже показано — `handoff_exam.py sheet`'
        t = sheet(rs); j = _load(sheet_path()); j['shown'] = True; json.dump(j, open(sheet_path(), 'w', encoding='utf-8'), ensure_ascii=False)
        return t
    except Exception as e: return f'не перевірено: аркуш рук ({type(e).__name__})'

def _scrub(t):
    """Суть у публічний журнал: без цитат і коду (репо продуктів приватні), адрес, пошти, довгих ключів і чисел. Зуб: EXAM_INJECT=scrub."""
    if os.environ.get('EXAM_INJECT') != 'scrub':
        for _ in range(3): t = re.sub(r'«[^«»]*»', ' ', t)
        t = re.sub(r'`[^`]*`|\S+@\S+|https?://\S+|[A-Za-z0-9_+/=-]{20,}|\+?\d[\d ()-]{6,}\d', ' ', t)
    return ' '.join(t.split())[:120] or '—'

def catch(found):
    """found — [(хто, «чому» вироку чи рук)] → рядки виводу; дописує `exam_catches.tsv` (раз на сесію · хто · slug)."""
    bare = lambda t: t if os.environ.get('EXAM_INJECT') == 'quotecatch' else re.sub(r'`[^`]*`|«(?:[^«»]|«[^«»]*»)*»', ' ', t)   # Sol №1: «вада:» усередині цитати — чужий текст, не мітка
    rows = [(who_, m.group(1).lower(), _scrub(m.group(2) or '')) for who_, why in found if (m := CATCH.search(bare(why)))]
    if not rows: return []
    try:
        p = catches_path(); ses = (hc.session_tail() or hc.sid())[-8:]
        try: old = [l.split('\t') for l in open(p, encoding='utf-8').read().splitlines() if l and not l.startswith('#')]
        except FileNotFoundError: old = []
        new = [[time.strftime('%Y-%m-%d'), ses, w, g, t] for w, g, t in rows if not any(o[1:4] == [ses, w, g] for o in old)]
        new = list({tuple(x[1:4]): x for x in new}.values())
        if new:
            head = '' if os.path.exists(p) else '# дата\tсесія\tхто спіймав (прилад · моделі · руки)\tslug\tсуть (публічно: без секретів і даних людей)\n'
            open(p, 'a', encoding='utf-8').write(head + ''.join('\t'.join(x) + '\n' for x in new))
        out = [f'вади записано: {len(new)} → закоміть `{os.path.basename(p)}`'] if new else []
        for g in dict.fromkeys(g for _, g, _ in rows):
            mine = [o for o in old + new if len(o) > 3 and o[3] == g]
            if len({o[1] for o in mine}) > 1 and not any(o[2] == 'прилад' for o in mine): out.append(f'кандидат у прилад: {g}')
        return out
    except Exception as e: return [f'не перевірено: журнал вад ({type(e).__name__})']

def hand(src, root='/home/user'):
    """Прийняти руки: кожен пункт аркуша; ✓/✗ — адреса й цитата з коміту HEAD (код вироку), «—» — причина ≥ 15. → (рядок, код). Зуб: EXAM_INJECT=noref."""
    rs = hc.session_repos(root); j = _load(sheet_path()); h = hc.heads(rs)
    if not rs or j.get('heads') != h: return 'руки: аркуша на цьому HEAD нема — `handoff_exam.py sheet`, тоді hand', 1
    k = len(j['items']); ans, errs = {}, []
    try: L = open(src, encoding='utf-8').read().splitlines()
    except OSError as e: return f'руки: файл не читається ({type(e).__name__})', 1
    for l in L:
        m = HLINE.match(l)
        if not m or not 1 <= int(m.group(1)) <= k: continue
        n, v, ref, why = int(m.group(1)), m.group(2), m.group(3), m.group(4).strip()
        bad = ''
        if v == '—':
            if len(why) < 15: bad = '«—» без причини (≥ 15 знаків)'
        elif not ref: bad = f'{v} без `шлях:рядок`'
        elif os.environ.get('EXAM_INJECT') != 'noref':
            lt, err, canon = _ref_text(ref, root, rs, h)
            if err: bad = err
            elif lt is None or not _NORM(lt): bad = f'`{ref}` — нема такого рядка в коміті HEAD (незакомічене не судиться)'
            elif not quoted(why, lt): bad = f'нема цитати «…» з `{ref}` (рядок: «{lt.strip()[:60]}»)'
            else: ref = canon
        if bad: errs.append(f'{n}: {bad}')
        else: ans[n] = dict(v=v, ref=ref, why=why)
    miss = [n for n in range(1, k + 1) if n not in ans and not any(e.startswith(f'{n}:') for e in errs)]
    if miss: errs.append('бракує номерів ' + ', '.join(map(str, miss)))
    if errs: return 'руки не прийнято: ' + ' · '.join(errs), 1
    json.dump(dict(t=time.time(), heads=h, items=j['items'], ans=ans), open(hand_path(), 'w', encoding='utf-8'), ensure_ascii=False)
    found = [a for a in ans.values() if a['v'] == '✗']
    seen = {**_load(finds_path()), **{f"{a['ref'].rsplit(':', 1)[0]} · {a['why']}": 1 for a in found}}; json.dump(seen, open(finds_path(), 'w', encoding='utf-8'), ensure_ascii=False)
    out = [f'руки прийнято: пунктів {k} · сам знайшов вад {len(found)}'] + catch([('руки', a['why']) for a in found])
    rid = ((rounds() or [{}])[-1]).get('id'); w0 = os.environ.get('LENS_EXAM_WHO'); marks_ = []
    try:
        for name in ('', *CODEX):
            os.environ['LENS_EXAM_WHO'] = name
            try: ls = open(mark_path(), encoding='utf-8').read().split('\n')
            except OSError: continue
            if rid and _meta(ls).get('round') == rid: marks_.append(mark_path())
    finally: os.environ.pop('LENS_EXAM_WHO', None) if w0 is None else os.environ.update(LENS_EXAM_WHO=w0)
    if marks_: out.append(f'тепер відповіді іспиту: {" · ".join(marks_)} (чи `exam_auto.py wait`) → `handoff_exam.py verdict <файл>`')
    try: rv = hc.stored_seal(rs)
    except Exception: rv = None
    if rv: out.append(f'печатка ревізії (перераховано): {rv}')
    return '\n'.join(out), 0

def three(rs, rid):
    """Зведення «прилад · моделі · руки» для вироку: знахідки й справжні; чого не лічено — так і сказано, не 0."""
    try:
        try: tool = len(json.load(open(hc.rev_mark() + '.seen', encoding='utf-8')))
        except (OSError, ValueError): tool = None
        per, stops, real, w0 = [], 0, 0, os.environ.get('LENS_EXAM_WHO')
        try:
            for name in ('', *CODEX):
                os.environ['LENS_EXAM_WHO'] = name
                try: t = open(mark_path(), encoding='utf-8').read()
                except OSError: continue
                mm = _meta(t.split('\n'))
                if mm.get('unavailable') or mm.get('round') != rid: continue
                k = unclear(t.split('\n\n', 1)[-1].split('\n<!--VERDICT-->')[0])
                if k is None: continue
                try: v = json.loads(t.split('\n<!--VERDICT-->\n')[1].split('\n')[0])
                except (IndexError, ValueError): v = None
                got = 0 if not k else v.get('real') if v else None
                per.append((name or 'haiku', k, got)); real += got or 0; stops += (v or {}).get('stop') or 0
        finally: os.environ.pop('LENS_EXAM_WHO', None) if w0 is None else os.environ.update(LENS_EXAM_WHO=w0)
        h = _load(hand_path()).get('ans'); mine = None if h is None else sum(a.get('v') == '✗' for a in h.values()) if os.environ.get('EXAM_INJECT') == 'lasthand' else len(_load(finds_path()))
        no = 'не лічено'; pend = [n for n, _, g in per if g is None]
        tl = no if tool is None else f'знахідок {tool} · справжніх {tool}'
        ml = no if not per else f'знахідок {sum(k for _, k, _ in per)} (' + ' · '.join(f'{n} {k}' for n, k, _ in per) + f') · справжніх {real}' + (f' (без {", ".join(pend)} — вироку ще нема)' if pend else '')
        hl = no if mine is None else f'знахідок {mine} · справжніх {mine}'
        short = (f'**Ревізія та іспит:** прилад — {no if tool is None else f"{tool} ✗ за сесію"} · моделі — {no if not per else f"справжніх {real} з {sum(k for _, k, _ in per)}"}'
                 f'{" (не всі з вироком)" if pend else ""} · руки — {no if mine is None else mine} · зупиняє {stops}')
        return f'\nприлад · моделі · руки\n  прилад: {tl}\n  моделі: {ml}\n  руки: {hl}\n{short}'
    except Exception as e: return f'\nне перевірено: зведення ({type(e).__name__})'

DELTA_Q = '''Ти — новий агент без пам'яті сесії. Записане вже пройшло повний іспит; потім виправлено ДРІБНЕ — ось зміни.
Прочитай кожне змінене місце у файлі й усі живі файли зі списку, що згадують ті самі id. Питання одне: чи суперечить тепер якийсь рядок іншому
живому файлу — виправлено в одному місці, а в іншому лишився старий варіант? Не оцінюй стиль, не шукай нового поза цими id. Файлів не змінюй.
Відповідь — лише цей блок, українською:
## 6
- суть однією фразою · `Репо/шлях:рядок` ⟂ `Репо/шлях:рядок`
(нічого — один рядок «—»)'''
def delta(root='/home/user', model='haiku', effort='medium'):
    """EXAM-3 (б): дельта-іспит — після іспиту «зупиняє 0» виправлене дрібне перечитує Haiku: diff і всі живі файли з тими самими id. Зміна зупиняльного
    місця — лише повний іспит. Замір S63 (шапка файла) відкинув «іспит лише по зміненому»: 9 з 12 пунктів лежали в НЕзмінених рядках — тому тут
    не самі зміни, а й кожен живий файл із тим самим id, і лише для дрібних місць."""
    rs = hc.session_repos(root); h, st = settled('')
    if h is None or st is None: return 'дельта: повного іспиту з вироком нема — `handoff_exam.py run`', 2
    if st: return f'дельта: останній повний іспит зупиняє {st} — виправ і склади повний', 2
    now = ' '.join(pinned(rs).values())
    if now == h: return 'дельта: змін після іспиту нема', 0
    ok, note = hands(rs)   # Sol №2: дельта НОВИХ рук не вимагає, але без жодних — обходила б осліплення
    if not ok and os.environ.get('EXAM_INJECT') != 'nodelta': return f'дельта: {note}', 2
    a, b = dict(zip(rs, h.split(' '))), dict(zip(rs, now.split(' ')))
    if len(a) != len(b) or None in a.values(): return 'дельта: набір репо інший — повний іспит', 2
    live_, nx = es.ctx(rs, b, summ); bad = es.small(rs, a, b, live_, nx)
    if bad: return f'дельта: змінено зупиняльне місце ({bad}) → повний іспит', 2
    diff, ids, files = '', set(), []
    for r in rs:
        if a[r] == b[r]: continue
        nm = os.path.basename(r); diff += f'### {nm}\n' + hc.git(r, 'diff', '-U1', '--no-renames', a[r], b[r]) + '\n'
    ids = set(re.findall(r'(?<![\w-])' + es.ID + r'(?![\w-])', diff))
    for r in rs:
        for i in sorted(ids):
            files += [f'{os.path.basename(r)}/{x.split(":", 1)[1]}' for x in hc.git(r, 'grep', '-lF', i, b[r], '--', '*.md').split('\n') if ':' in x and not es.OLD.search(x.split(':', 1)[1])]
    files = sorted(set(files)); w0 = os.environ.get('LENS_EXAM_WHO')
    d, out, sline = snapshot(rs, {os.path.basename(r): b[r] for r in rs})
    try: ans, meta = run_model(d, DELTA_Q + '\n\nЖиві файли з цими id: ' + (', '.join(files) or 'нема') + '\n\n' + diff[:60000] + ('\n(зміни обрізано — решту читай у файлах)' if len(diff) > 60000 else ''), model, effort)
    finally: snap_drop(d, rs)
    k = None if meta.get('is_error') else unclear(ans)
    line = f'дельта-іспит {heads_short(rs)} · незрозуміло {k}' if k is not None else 'дельта-іспит неповний'
    os.environ['LENS_EXAM_WHO'] = 'delta'
    try: open(mark_path(), 'w', encoding='utf-8').write(f"{now}\n{line}\n{json.dumps(dict(meta, model=model, effort=effort, base=h, files=len(files)), ensure_ascii=False)}\n\n{ans}\n")
    finally: os.environ.pop('LENS_EXAM_WHO') if w0 is None else os.environ.update(LENS_EXAM_WHO=w0)
    c = meta.get('total_cost_usd'); return f"{ans}\n\n{sline}\n{line} · id {len(ids)} · живих файлів {len(files)} · {model} {effort}" + (f' · ≈${c:.3f}' if isinstance(c, (int, float)) else '') + '\n(пункти є — вирок: `handoff_exam.py verdict <файл> --delta`)', 0 if k is not None else 1

def state(rs):
    """→ (на_HEAD, K або None, рядок). Для печатки ревізії (Л3). Удвох (S82): основна мітка (Claude) обов'язкова; мітка Codex на цьому HEAD
    додає свої K до основних і свій рядок; стара мітка Codex (інший HEAD) не судиться — Haiku лишається порогом."""
    w0 = os.environ.get('LENS_EXAM_WHO')
    try:
        os.environ['LENS_EXAM_WHO'] = ''; on, k, line = _state1(rs)
        try: rid = _meta(open(mark_path(), encoding='utf-8').read().split('\n')).get('round')
        except OSError: rid = None
        if not on:   # EXAM-3 (б): HEAD пішов далі, але повний іспит нічого не зупиняв і дельту на ЦЬОМУ HEAD складено
            h, st = settled(''); os.environ['LENS_EXAM_WHO'] = 'delta'
            try: base = _meta(open(mark_path(), encoding='utf-8').read().split('\n')).get('base')
            except OSError: base = None
            if st == 0 and base and base == h:
                o2, k2, l2 = _state1(rs)
                if o2: on, k, line = True, k2, ('іспит ✓' if k2 == 0 else 'іспит') + f' · повний на {" ".join(x[:7] for x in h.split(" "))} · дельта: ' + re.sub(r'^іспит\s*✓?\s*(·\s*)?', '', l2)
            os.environ['LENS_EXAM_WHO'] = ''
        for name in CODEX:
            os.environ['LENS_EXAM_WHO'] = name
            ex = os.path.exists(mark_path())
            o2, k2, l2 = _state1(rs) if ex else (False, None, '')
            if name == DUO and os.environ.get('EXAM_INJECT') != 'solo' and os.environ.get('LENS_EXAM_DUO') != 'off':   # S86: сторож удвох; без Terra — не блокує
                try: mm = _meta(open(mark_path(), encoding='utf-8').read().split('\n')) if ex else {}
                except OSError: mm = {}
                if o2 and mm.get('unavailable'):
                    er = ' '.join(str(mm.get('error') or 'збій codex').split())[-80:]
                    line += f' · {name}: недоступна на цьому HEAD ({er}) — печатка за Haiku'; continue
                if not o2 and (once := had_once(rs)):   # EXAM-3 (в)
                    line += f' · {once[0]}: складала раз, на {once[1]} (зупиняло {once[2]})'; continue
                if not o2:
                    os.environ['LENS_EXAM_WHO'] = SPARE
                    try: sm = _meta(open(mark_path(), encoding='utf-8').read().split('\n')) if name != SPARE else {}
                    except OSError: sm = {}
                    if (sm.get('spare') or os.environ.get('EXAM_INJECT') == 'anyspare') and name != SPARE and _state1(rs)[0]:   # її K додає власна мітка
                        line += f' · {name}: замість неї {SPARE} (ліміт ChatGPT)' + (' — недоступна, печатка за Haiku' if sm.get('unavailable') else ''); continue
                    if duo_ok(): k = None; line += f' · {name}: не складала на цьому HEAD — `handoff_exam.py run` (без --model — удвох)'
                    else: line += f' · ⓘ {name}: недоступна (нема codex чи входу) — лише Haiku'
                    continue
            if o2 and gpt_off(): line += f' · ⓘ {name}: GPT вимкнено — мітка не судиться'; continue   # Sol №6: стара мітка без вироків не тримає печатку
            if not o2: continue
            if ex and duo_down(name) and os.environ.get('EXAM_INJECT') != 'sparedown': continue   # збій codex — не «незрозуміло None»: печатку не тримає (як Sol, S86)
            k = None if k is None or k2 is None else k + k2
            line += f' · {name}: ' + re.sub(r'^іспит\s*(·\s*)?', '', l2)
        if k and (c := capped()): line += f' · {c}'
        if k != 0 and line.startswith('іспит ✓'): line = 'іспит' + line[len('іспит ✓'):]   # друга модель знайшла K > 0 — основна «✓» не каже за обох
        if (rounds() or rid and os.environ.get('EXAM_INJECT') != 'lostround') and re.search(r'незрозуміло \d|справжніх|зупиня|✓', line):   # крок 8: без рук — ні пунктів, ні кількості, ні «✓»
            ok, note = hands(rs, rid)
            if not ok: k, line = None, f'іспит · відповідь готова; {note}'
            elif note: line += f' · {note}'
        return on, k, line
    finally:
        if w0 is None: os.environ.pop('LENS_EXAM_WHO', None)
        else: os.environ['LENS_EXAM_WHO'] = w0

def _meta(ls):
    """JSON третього рядка мітки (модель · effort · раунд · хеш відповіді) або {}."""
    try: return json.loads(ls[2]) if len(ls) > 2 else {}
    except ValueError: return {}

def _state1(rs):
    """Стан однієї мітки (mark_path() поточної моделі)."""
    try: ls = open(mark_path(), encoding='utf-8').read().split('\n')
    except OSError: return False, None, 'іспит не робився'
    m = re.search(r'незрозуміло (\d+)', ls[1] if len(ls) > 1 else '')
    k = int(m.group(1)) if m else None
    jn = 0
    if os.environ.get('EXAM_INJECT') == 'stale': return False, k, 'іспит застарів (HEAD змінився після нього)'
    if ls[0] != hc.heads(rs):
        ok, jn, why = journal_only(rs, ls[0])
        if not ok or not jn: return False, k, f"іспит застарів (HEAD змінився після нього: {why or 'той самий зміст, інша історія'})"
    tail = f' · після іспиту — лише рядки §1 ({jn}) і файли-записи' if jn else ''
    mm = _meta(ls)
    if mm.get('live') and os.environ.get('EXAM_INJECT') != 'wcopy': return False, k, 'іспит --live — діагностичний (робоче дерево), поза печаткою: печатка — лише зі знімка'
    rid = mm.get('round'); body = '\n'.join(ls).split('\n\n', 1)[-1].split('\n<!--VERDICT-->')[0]
    if rid and os.environ.get('EXAM_INJECT') != 'round':   # крок 5: результати раунду — разом; поки виклик іде — печатки нема
        busy = round_busy(rid)
        if busy: return True, None, f'іспит · раунд {rid}: ще йде — ' + ' · '.join(f'{m_} ({s_})' for m_, s_ in busy) + ' — печатка, коли закінчать усі'
    vj = '\n'.join(ls).split('\n<!--VERDICT-->\n')
    if k and len(vj) > 1:
        try: v = json.loads(vj[1].strip().split('\n')[0])
        except ValueError: v = {}
        bound = os.environ.get('EXAM_INJECT') == 'round' or not rid or (v.get('round') == rid and v.get('ans') == mm.get('ans') == ahash(body))
        if v.get('head') == ls[0] and v.get('k') == k and bound:   # вирок на k пунктів цього HEAD, раунду й відповіді → печатку судить кількість справжніх
            if v['real'] and v.get('stop') is not None and os.environ.get('EXAM_INJECT') != 'nostop':
                few = lambda x: ' · '.join(re.sub(r'^\d+ ', '', i) for i in x[:3]) + (f' · ще {len(x) - 3}' if len(x) > 3 else '')
                if not v['stop']: return True, 0, f"іспит ✓ · зупиняє 0 · дрібних {len(v['minor'])} з {k}: {few(v['minor'])}" + tail   # (г): дрібне — числом і списком, ніколи не «чисто»
                return True, v['stop'], f"іспит · справжніх {v['real']} з {k} · зупиняє {v['stop']}: {few(v['stops'])}" + tail
            return True, v['real'], (f'іспит ✓ · справжніх 0 з {k} (✗ {k} з доказом)' if v['real'] == 0 else f'іспит · справжніх {v["real"]} з {k}') + tail
    return True, k, (f'іспит ✓ · незрозуміло 0' if k == 0 else f'іспит · незрозуміло {k}' if k is not None else 'іспит неповний') + tail

def konst_args(a):
    """--konst "<слово>" → --why; своє --why поруч зливається в одне: друге значення прилад брав за теку («репо з самері не знайдено», Світло УЗ S22, 30.12.2026)."""
    if '--konst' not in a: return a
    a = list(a); i = a.index('--konst'); why = 'слово Konst: ' + (a[i + 1] if len(a) > i + 1 else ''); del a[i:i + 2]
    if '--why' in a and os.environ.get('EXAM_INJECT') != 'twowhy': j = a.index('--why'); why += ' · ' + (a[j + 1] if len(a) > j + 1 else ''); del a[j:j + 2]
    both = [] if '--model' in a or '--duo' in a or os.environ.get('EXAM_INJECT') == 'konstsolo' else ['--duo']   # слово Konst — про повний іспит удвох: «Sol уже складав» його не скорочує (Світло УЗ S22 і S28)
    return a + both + ['--why', why]


def selftest():
    bad = n = 0; inj0 = os.environ.get('EXAM_INJECT')   # зуб keyblind переживає внутрішні EXAM_INJECT selftest
    def case(name, ok):
        nonlocal bad, n; n += 1; print(('✓ ' if ok else '✗ ') + name); bad += not ok
    global DUO; duo_real, DUO = DUO, 'terra'   # фікстури нижче — на мітці terra; типову другу модель судить свій кейс
    case('QR CC-34: друга модель типово — Sol, стеля ходів 120', os.environ.get('LENS_EXAM_SECOND') or (duo_real, DUO_TURNS.get('sol')) == ('sol', 120))
    case('QR CC-34: ціна в лімітах — «35 → 34 %»; нема «до» → «після» · нема заміру → тиша', '35 → 34 %' in left_line([94, 35], [90, 34]) and 'після: 5 год 90 %' in left_line([], [90, 34]) and left_line([], []) == '')
    DUO = 'sol'; case('QR CC-34: ChatGPT < 15 % → Terra замість Sol; рівно 15 чи невідомо → Sol (зуб EXAM_INJECT=spare)', [second(x) for x in ([90, 14], [9, 40], [15, 15], [])] == ['terra', 'terra', 'sol', 'sol']); DUO = 'terra'
    duo0 = os.environ.get('LENS_EXAM_DUO'); os.environ['LENS_EXAM_DUO'] = 'off'   # S86: давні кейси — без сторожа удвох (у контейнері codex може бути); свої кейси нижче
    os.environ['LENS_EXAM_ROUNDS'] = '999'   # крок 8: бюджет раундів — свій кейс нижче; решта selftest ганяє десятки раундів
    d = tempfile.mkdtemp(prefix='hx-'); r = os.path.join(d, 'Prod'); os.makedirs(os.path.join(r, 'docs/summary'))
    sh = lambda *c: subprocess.run(c, cwd=r, check=True, capture_output=True)
    sh('git', 'init', '-q'); sh('git', 'config', 'user.email', 't@t'); sh('git', 'config', 'user.name', 't')
    open(os.path.join(r, 'docs/summary/P_SUMMARY_2026-11-18.md'), 'w').write('# S\n## §0 ВІДКРИТЕ\n- AE-Q зараз\n## §1 · ХІД\n| # | що |\n|---|---|\n| 1 | a |\n## Стартове\n```text\nСТАРТ: AE-Q крок 2\n```\n')
    sh('git', 'add', '-A'); sh('git', 'commit', '-qm', 'c')
    os.environ['LENS_EXAM_MARK'] = os.path.join(d, 'mark.md'); os.environ['LENS_CATCHES'] = os.path.join(d, 'catches.tsv')
    json.dump({'t': 9e12}, open(hand_path(), 'w'))   # крок 8: давні кейси — «руки вже здано»; свої кейси — hands_cases
    stub = os.path.join(d, 'stub.py'); seen = os.path.join(d, 'seen.txt')
    def fake(answer):
        open(stub, 'w').write(f"import sys,json\nopen({seen!r},'w').write(sys.stdin.read())\n"
                              f"print(json.dumps({{'type': 'assistant', 'message': {{'content': [{{'type': 'text', 'text': {answer!r}}}]}}}}))\n"
                              f"print(json.dumps({{'type': 'result', 'result': 'Пам\\'ять: нового нема', 'total_cost_usd': 0.01, 'num_turns': 3}}))\n")
        os.environ['LENS_EXAM_CMD'] = f'{sys.executable} {stub}'
    full = '\n'.join(f'## {i}\nвідповідь `a.md:1`' for i in range(1, 6)) + '\n## 6\n'
    rs = [r]
    fake(full + '—\n'); out, code = run(d)
    p = open(seen).read() if os.path.exists(seen) else ''
    case('prompt: стартове самері + усі 6 питань + «`файл:рядок`»', 'СТАРТ: AE-Q крок 2' in p and all(f'## {i}' in p for i in range(1, 7)) and '`файл:рядок`' in p)
    hs = subprocess.run(['git', 'rev-parse', '--short=7', 'HEAD'], cwd=r, capture_output=True, text=True).stdout.strip()
    case('EXAM-2 крок 3: промпт несе машинний блок старту — гілка, фактичний HEAD, стан гейтів (зуб EXAM_INJECT=nomachine)', 'машинний блок старту' in p and f'HEAD `{hs}`' in p and 'env_check' in p)
    d2 = tempfile.mkdtemp(prefix='hx2-'); r2 = os.path.join(d2, 'Prod2');   # окрема тека: run(d) бачить усі репо поруч
    os.makedirs(os.path.join(r2, 'sessions')); subprocess.run(['git', 'init', '-q', r2], capture_output=True)
    open(os.path.join(r2, 'sessions', 'P_session_summary_S5_T.md'), 'w').write('# S5\n## §0 ВІДКРИТЕ\n- x\n')
    for c_ in (['config', 'user.email', 't@t'], ['config', 'user.name', 't'], ['add', '-A'], ['commit', '-qm', 's5']): subprocess.run(['git', '-C', r2, *c_], capture_output=True)
    case('EXAM-2 крок 3: продукт із самері S5 → машинний рядок «народи S6» без побічних дій', 'народи S6' in machine_block([r2])); shutil.rmtree(d2, ignore_errors=True)
    case('відповідь у середньому повідомленні, останнє — приписка (прогін 18.11) → береться повна', code == 0)
    case('повна відповідь, блок 6 «—» → «незрозуміло 0», вихід 0, мітка з HEAD', code == 0 and 'незрозуміло 0' in out and state(rs)[:2] == (True, 0))
    case('рівень у рядку «іспит …» і в мітці', 'effort medium' in out and '"effort": "medium"' in open(mark_path()).read())
    case('стан на тому самому HEAD → «іспит ✓ · незрозуміло 0»', state(rs)[2] == 'іспит ✓ · незрозуміло 0')
    fake(full + '- черга каже X · `docs/CHERGA.md:3` ⟂ `docs/summary/P.md:5`\n- застаріле «чекає» · `a.md:2`\n- **Свідомо пропущено: 7** (розділу нема).\n'); out, code = run(d)
    case('2 суперечності + рядок «свідомо пропущено: 7» у блоці 6 → «незрозуміло 2» (лічильник — не пункт), стан без ✓', 'незрозуміло 2' in out and state(rs)[2] == 'іспит · незрозуміло 2')
    vf = os.path.join(d, 'v.md'); W = lambda t: (open(vf, 'w').write(t), vf)[1]
    S = 'Prod/docs/summary/P_SUMMARY_2026-11-18.md'
    case('вирок: ✗ з неіснуючим рядком → не прийнято, стан без ✓', verdict(W(f'1 ✗ {S}:99 «§0 ВІДКРИТЕ» рядок історії, не стан\n2 ✗ {S}:2 «§0 ВІДКРИТЕ» рядок історії, не стан\n'), d)[1] == 1 and state(rs)[2] == 'іспит · незрозуміло 2')
    case('вирок: бракує пункту → не прийнято', verdict(W(f'1 ✗ {S}:2 «§0 ВІДКРИТЕ» рядок історії, не стан\n'), d)[1] == 1)
    case('вирок: ✗ без «чому» → не прийнято', verdict(W(f'1 ✗ {S}:2 так\n2 ✗ {S}:3 «AE-Q зараз» рядок історії, не стан\n'), d)[1] == 1)
    os.environ['LENS_REV_MARK'] = os.path.join(d, 'rev'); open(hc.rev_mark(), 'w').write(f'1 {hc.heads(rs)}\nревізія ⚠ · іспит · незрозуміло 2\n' + json.dumps({'bad': 0, 'checks': 5, 'unver': 0, 'warns': []}))
    o_rv = verdict(W(f'1 ✗ `{S}:2` «§0 ВІДКРИТЕ» рядок історії, не стан\n2 ✗ {S}:3 «AE-Q зараз» рядок історії, не стан\n'), d)[0]; os.environ.pop('LENS_REV_MARK')
    case('EXAM-2 крок 7: вирок на тому самому HEAD перераховує печатку ревізії з кешу машини — ⚠ гачка порога → «ревізія ✓» без нового revision (зуб HC_INJECT=sealcache)',
         'печатка ревізії (перераховано вироком на цьому HEAD): ревізія ✓' in o_rv)
    case('вирок: обидва ✗ з доказом → «іспит ✓ · справжніх 0 з 2», печатка ✓', verdict(W(f'1 ✗ `{S}:2` «§0 ВІДКРИТЕ» рядок історії, не стан\n2 · ✗ · docs/summary/P_SUMMARY_2026-11-18.md:3 · «AE-Q зараз» — читач не дочитав\n'), d)[1] == 0 and state(rs)[:2] == (True, 0) and 'справжніх 0 з 2' in state(rs)[2])
    case('вирок: «?» не певен → рахується справжнім, не ✓', verdict(W(f'1 ? не певен, чи стан\n2 ✗ {S}:3 «AE-Q зараз» рядок історії, не стан\n'), d)[1] == 0 and state(rs)[:2] == (True, 1))
    case('вирок: один ✓ → «справжніх 1 з 2», не ✓', verdict(W(f'1 ✓ {S}:2 справжнє\n2 ✗ {S}:3 «AE-Q зараз» рядок історії, не стан\n'), d)[1] == 0 and state(rs)[2].startswith('іспит · справжніх 1 з 2 · зупиняє 1: '))
    case('REV-8 Р4: ✗ з вигаданою цитатою → не прийнято (зуб EXAM_INJECT=quote)', verdict(W(f'1 ✗ {S}:2 «стан закрито» рядок історії\n2 ✗ {S}:3 «AE-Q зараз» рядок історії, не стан\n'), d)[1] == 1)
    if inj0 == 'flatq': os.environ['EXAM_INJECT'] = 'flatq'
    q11 = quoted('«Меню «···» у шапці» — історія, не стан', 'Меню «···» у шапці — три крапки, S40') and not quoted('«Меню «···» у ніжці»', 'Меню «···» у шапці — три крапки')
    case('EXAM-2 крок 11: цитата з вкладеними «…» розбирається до парної дужки — правильна приймається, вигадана ні (зуб EXAM_INJECT=flatq)', q11 and guill('а «б «в» г» д') == ['в', 'б «в» г'])
    os.environ.pop('EXAM_INJECT', None)
    # повтор хибного між раундами: той самий ✗ на новому HEAD → підказка; інший пункт — тиша; той самий HEAD (перевирок) — тиша
    if os.path.exists(hist_path()): os.remove(hist_path())
    two = full + '- черга каже X · `docs/CHERGA.md:3` ⟂ `docs/summary/P.md:5`\n- застаріле «чекає» ключ CLOUDFLARE_ACCOUNT_ID понад перевірку · `a.md:2`\n'
    fake(two); run(d); verdict(W(f'1 ✓ {S}:2 справжнє\n2 ✗ {S}:3 «AE-Q зараз» ключ понад перевірку, свідомо\n'), d)
    o_same = verdict(W(f'1 ✓ {S}:2 справжнє\n2 ✗ {S}:3 «AE-Q зараз» ключ понад перевірку, свідомо\n'), d)[0]
    open(os.path.join(r, 'h'), 'w').write('1'); sh('git', 'add', '-A'); sh('git', 'commit', '-qm', 'раунд 2')
    fake(two.replace('застаріле «чекає» ключ', 'чекає: ключ')); run(d)
    o_rep = verdict(W(f'1 ✗ {S}:2 «§0 ВІДКРИТЕ» тепер хибне, вперше\n2 ✗ {S}:4 «§1 · ХІД» ключ понад перевірку, свідомо\n'), d)[0]
    case('повтор ✗ на новому HEAD → «повтор ✗: пункт 2»; новий ✗ (пункт 1) і перевирок на тому самому HEAD — без підказки',
         'повтор ✗: пункт 2' in o_rep and 'пункт 1 уже' not in o_rep and 'повтор' not in o_same)
    if inj0 == 'kept': os.environ['EXAM_INJECT'] = 'kept'
    fake(full + '—\n'); run(d); p_k = open(seen).read()
    case('EXAM-2 крок 10: повтор ✗ — у журнал іспиту, не в самері; наступний раунд отримує його у вході (зуб EXAM_INJECT=kept)',
         'журнал іспиту' in o_rep and 'Свідомо лишено» §0 самері тим самим' not in o_rep and 'суджено хибним' in p_k and 'CLOUDFLARE_ACCOUNT_ID' in p_k and len(kept_load()) == 1)
    os.environ.pop('EXAM_INJECT', None); os.path.exists(kept_path()) and os.remove(kept_path())
    fake('\n'.join(f'## {i}\n' for i in range(1, 6)) + '## 6\n—\n'); out, code = run(d)
    case('REV-8 Р4: блоки є, але порожні → «іспит неповний», не «незрозуміло 0» (зуб EXAM_INJECT=empty)', code == 1 and 'неповний' in out)
    fake('## 1\nлише одне'); out, code = run(d)
    case('модель не дала всі блоки → «іспит неповний», вихід 1', code == 1 and 'неповний' in out and state(rs)[2] == 'іспит неповний')
    fake(full + '1. перша\n2) друга\n'); out, code = run(d)
    case('EXAM-2 крок 1: нумерований список у блоці 6 — пункти лічаться (2)', 'незрозуміло 2' in out)
    fake(full + 'нічого не можу сказати\n'); out, code = run(d)
    case('EXAM-2 крок 1: блок 6 без списку й без «—» → «іспит неповний»', 'неповний' in out)
    fake(full + '—\n'); run(d); open(os.path.join(r, 'x'), 'w').write('1'); sh('git', 'add', '-A'); sh('git', 'commit', '-qm', 'новий')
    case('новий коміт після іспиту → «іспит застарів», не ✓', not state(rs)[0] and 'застарів' in state(rs)[2])
    SP = os.path.join(r, 'docs/summary/P_SUMMARY_2026-11-18.md')
    def edit(old, new, extra=None):   # правка самері (+ інший файл) → коміт
        t = open(SP).read(); assert old in t; open(SP, 'w').write(t.replace(old, new, 1))
        if extra: open(os.path.join(r, extra), 'w').write('1')
        sh('git', 'add', '-A'); sh('git', 'commit', '-qm', 'j')
    fresh = lambda: (fake(full + '—\n'), run(d))
    fresh(); edit('| 1 | a |\n', '| 1 | a |\n| 2 | іспит 17 |\n')
    case('журнал: після іспиту лише 1 рядок §1 → іспит живий, печатка каже «лише рядки §1 (1)»', state(rs)[0] and 'лише рядки §1 (1)' in state(rs)[2])
    edit('- AE-Q зараз', '- AE-Q далі')
    case('журнал: потім правка §0 → «застарів»', not state(rs)[0] and 'застарів' in state(rs)[2])
    fresh(); edit('| 1 | a |\n', '| 1 | a |\n| 3 | b |\n', extra='y')
    case('журнал: рядок §1 + інший файл → «застарів»', not state(rs)[0])
    fresh(); edit('| 1 | a |\n', '| 1 | a |\n' + ''.join(f'| {i} | c |\n' for i in range(4, 8)))
    case(f'журнал: {JOURNAL_MAX + 1} рядки §1 → «застарів» (новий зміст читає іспит)', not state(rs)[0])
    fresh(); edit('| 1 | a |\n', '| 1 | А |\n')
    case('журнал: зміна наявного рядка §1 (видалення) → «застарів»', not state(rs)[0])
    if inj0 == 's1': os.environ['EXAM_INJECT'] = 's1'
    fresh(); edit('| 1 | А |\n', '| 1 | А |\n| 11 | Konst: замороження скасовано, порядок — спершу панель |\n')
    case('EXAM-2 крок 9 (а): після іспиту доданий рядок §1 з рішенням («Konst: … скасовано») → «застарів» (зуб EXAM_INJECT=s1)', not state(rs)[0])
    t9 = open(SP).read(); open(SP, 'w').write(t9.replace('| 11 | Konst: замороження скасовано, порядок — спершу панель |\n', '| 11 | іспит Haiku 0 | — |\n')); sh('git', 'add', '-A'); sh('git', 'commit', '-qm', 'j')
    fresh(); edit('| 11 | іспит Haiku 0 | — |\n', '| 11 | іспит Haiku 0 | `abc1234` |\n')
    mech_ok = state(rs)[0] and 'лише рядки §1 (1)' in state(rs)[2]
    fresh(); edit('| 11 | іспит Haiku 0 | `abc1234` |\n', '| 11 | іспит Haiku 2 | `abc1234` |\n')
    case('EXAM-2 крок 9 (б): правка наявного рядка §1 — дописано коміт («—» → SHA) → іспит живий; змінено слово → «застарів»', mech_ok and not state(rs)[0])
    os.environ.pop('EXAM_INJECT', None)
    # S89: хеш у «(цей)» і новий рядок під ним — git дає один шматок; зміст у тому ж шматку й далі старить
    def sync(row):   # наявний рядок 11 → row, коміт, свіжий іспит
        global_t = open(SP).read(); open(SP, 'w').write(re.sub(r'(?m)^\| 11 \|.*\n(\| 13 \|.*\n)?', row, global_t)); sh('git', 'add', '-A'); sh('git', 'commit', '-qm', 'j', '--allow-empty'); fresh()
    sync('| 11 | (цей) | іспит 1 |\n'); edit('| 11 | (цей) | іспит 1 |\n', '| 11 | `abc1234` | іспит 1 |\n| 13 | (цей) | іспит 2 |\n')
    hk = state(rs)[0]; os.environ['EXAM_INJECT'] = 'hunk'; hk_inj = state(rs)[0]; os.environ.pop('EXAM_INJECT')
    case('S89: «(цей)» → SHA і новий рядок під ним (один шматок git) → іспит живий; зуб EXAM_INJECT=hunk → «застарів»', hk and not hk_inj)
    sync('| 11 | (цей) | іспит 1 |\n'); edit('| 11 | (цей) | іспит 1 |\n', '| 11 | `abc1234` | іспит 7 |\n| 13 | (цей) | іспит 2 |\n')
    case('S89: у тому ж шматку змінено слово наявного рядка → «застарів», печатка називає файл і рядок', not state(rs)[0] and 'P_SUMMARY_2026-11-18.md:' in state(rs)[2] and 'іспит 1' in state(rs)[2])
    sync('| 11 | (цей) | іспит 1 |\n'); edit('| 11 | (цей) | іспит 1 |\n', '| 11 | `abc1234` | іспит 1 |\n| 13 | (цей) | Konst: порт скасовано |\n')
    case('S89: у тому ж шматку доданий рядок з рішенням → «застарів», печатка каже чому', not state(rs)[0] and 'несе рішення' in state(rs)[2])
    sync('| 11 | (цей) | межа 1200000 |\n'); edit('| 11 | (цей) | межа 1200000 |\n', '| 11 | `abc1234` | межа 2300000 |\n| 13 | (цей) | іспит 2 |\n')
    sol6 = state(rs)[0]; os.environ['EXAM_INJECT'] = 'cells'; sol6i = state(rs)[0]; os.environ.pop('EXAM_INJECT')
    case('S89 (Sol №6): число, схоже на SHA, в описі змінено → «застарів»; зуб EXAM_INJECT=cells → пройшло б', not sol6 and sol6i)
    sync('| 11 | (цей) | іспит 1 |\n'); edit('| 11 | (цей) | іспит 1 |\n', '| 13 | (цей) | іспит 2 |\n')
    case('S89: рядок §1 видалено, інший додано на його місці → «застарів»', not state(rs)[0])
    fresh(); edit('- AE-Q далі', '- AE-Q далі,', extra='z0')
    case('S89: змінено інший файл → печатка називає його', not state(rs)[0] and 'z0' in state(rs)[2])
    fresh(); edit('| 1 | А |\n', '| 1 | А |\n| 9 | d |\n', extra='z')
    os.environ['EXAM_INJECT'] = 'journal'; inj = state(rs)[0]; os.environ.pop('EXAM_INJECT')
    case('зуб: EXAM_INJECT=journal (без розбору diff) → інший файл пройшов би; без зуба — «застарів»', inj and not state(rs)[0])
    os.makedirs(os.path.join(r, 'tools/claude-code/hooks'), exist_ok=True); os.makedirs(os.path.join(r, 'reviews'), exist_ok=True)
    fresh(); edit('| 1 | А |\n', '| 1 | А |\n| 12 | журнал |\n', extra='tools/claude-code/hooks/HOOK_JOURNAL.md')
    free_ok = state(rs)[0]; os.environ['EXAM_INJECT'] = 'free'; free_inj = state(rs)[0]; os.environ.pop('EXAM_INJECT')
    case('S85: рядок §1 + журнал гачків (запис, якого старт не читає) → іспит живий; зуб EXAM_INJECT=free → «застарів»', free_ok and not free_inj)
    fresh(); open(os.path.join(r, 'reviews/x.md'), 'w').write('1'); sh('git', 'add', '-A'); sh('git', 'commit', '-qm', 'r')
    case('S85: лише звіт reviews/ після іспиту → іспит живий', state(rs)[0])
    open(os.path.join(r, 'reviews/x.md'), 'w').write('2'); sh('git', 'add', '-A'); sh('git', 'commit', '-qm', 'r2')
    _h = subprocess.run(['git', '-C', r, 'rev-parse', 'HEAD~1'], capture_output=True, text=True).stdout.strip()
    case('S85 аудит №2: переписали наявний звіт reviews/ → іспит застарів (§0 веде на нього)', not journal_only([r], _h)[0] and 'reviews/x.md' in journal_only([r], _h)[2])
    case('S85 аудит №3: коміту мітки git не знає → іспит не живий, а не «змін нема»', not journal_only([r], 'f' * 40)[0])
    fresh(); open(os.path.join(r, 'reviews/y.md'), 'w').write('1'); edit('- AE-Q далі', '- AE-Q далі.')
    case('S85: звіт reviews/ + правка §0 → «застарів» (§0 судить іспит)', not state(rs)[0])
    os.makedirs(os.path.join(r, 'docs'), exist_ok=True); os.makedirs(os.path.join(r, 'archive'), exist_ok=True)
    open(os.path.join(r, 'docs/K.md'), 'w').write('живий файл, який читає старт\n' * 5); sh('git', 'add', '-A'); sh('git', 'commit', '-qm', 'k')
    fresh(); sh('git', 'mv', 'docs/K.md', 'archive/K.md'); sh('git', 'commit', '-qm', 'mv')
    case('S85 аудит №1: `git mv` живого файла в archive/ → «застарів» (старий шлях — не запис журналу; --no-renames)', not state(rs)[0])
    os.remove(mark_path()); os.path.exists(hist_path()) and os.remove(hist_path())
    # S82: іспит удвох — Haiku + Terra, кожна своя мітка, печатка — коли чисті обидві на HEAD
    fake(full + '—\n'); run(d)
    fake(full + '- черга каже X · `docs/CHERGA.md:3` ⟂ `docs/summary/P.md:5`\n- застаріле «чекає» · `a.md:2`\n'); ot, ct = run(d, model='terra')
    os.environ['LENS_EXAM_WHO'] = 'terra'; tp = mark_path(); os.environ.pop('LENS_EXAM_WHO')
    st2 = state(rs)
    case('удвох: terra пише свою мітку (.terra.md), основна не зачеплена; стан — сума K, не ✓', tp.endswith('.terra.md') and os.path.exists(tp) and tp != mark_path()
         and 'незрозуміло 0' in open(mark_path()).read().split('\n')[1] and st2[1] == 2 and 'terra: незрозуміло 2' in st2[2] and not st2[2].startswith('іспит ✓'))
    os.environ['LENS_EXAM_WHO'] = 'terra'; vt = verdict(W(f'1 ✗ {S}:3 «AE-Q далі» рядок історії, не стан\n2 ✗ {S}:2 «§0 ВІДКРИТЕ» рядок історії\n'), d); os.environ.pop('LENS_EXAM_WHO')
    case('удвох: вирок terra (--model terra) → обидві чисті → стан k 0', vt[1] == 0 and state(rs)[:2] == (True, 0))
    vo = os.path.join(tempfile.mkdtemp(), 'v.json'); open(vo, 'w').write('{"off": "22.12.2026 · тест"}'); xv = os.environ.get('XREVIEW_VERSIONS'); os.environ['XREVIEW_VERSIONS'] = vo
    w0, gl = shutil.which, os.path.isfile; shutil.which = lambda *_a, **_k: '/x/codex'; os.path.isfile = lambda p: True if str(p).endswith('auth.json') else gl(p)
    offc = codex_ok(); d1 = os.environ.get('LENS_EXAM_DUO'); os.environ['LENS_EXAM_DUO'] = '1'; offd = duo_ok(); os.environ.pop('LENS_EXAM_DUO') if d1 is None else os.environ.__setitem__('LENS_EXAM_DUO', d1); os.environ['XREVIEW_VERSIONS'] = vo + '.nema'; onc = codex_ok(); shutil.which, os.path.isfile = w0, gl
    os.environ.pop('XREVIEW_VERSIONS') if xv is None else os.environ.__setitem__('XREVIEW_VERSIONS', xv)
    keepc = os.environ.get('LENS_EXAM_CODEX_CMD'); os.environ['LENS_EXAM_CODEX_CMD'] = '/nema/codex'; tn, mn = codex_run('terra', 'x', tempfile.gettempdir())
    os.environ.pop('LENS_EXAM_CODEX_CMD') if keepc is None else os.environ.__setitem__('LENS_EXAM_CODEX_CMD', keepc)
    case('S89: codex не запускається → помилка в meta (мітка «недоступна»), не виняток (Sol №7)', tn == [] and mn['is_error'] and 'не запустився' in mn['error'])
    case('S89: GPT вимкнено (xreview.py off) → codex_ok False, хоч codex і вхід є; без вимикача — True', offc is False and onc is True and offd is False)
    os.environ['LENS_EXAM_CODEX'] = '0'; nc = codex_ok(); os.environ.pop('LENS_EXAM_CODEX')
    case('LENS_EXAM_CODEX=0 (чи нема codex / входу) → codex_ok False — лише Haiku', nc is False and who('terra') == 'terra' and who('haiku') == '' and who('gpt-6.1-terra') == 'terra')
    os.remove(tp); os.path.exists(tp + '.false.jsonl') and os.remove(tp + '.false.jsonl'); os.remove(mark_path())
    # S86: сторож удвох — Terra доступна й не складала → печатки нема; недоступна чи впала → не блокує (Konst 18.12)
    inj_s = inj0 == 'solo'; os.environ.pop('EXAM_INJECT', None) if inj_s else None   # зуб — зі старту selftest (давні кейси прибирають EXAM_INJECT)
    fake(full + '—\n'); run(d)
    os.environ['LENS_EXAM_DUO'] = '1'; inj_s and os.environ.__setitem__('EXAM_INJECT', 'solo'); sa = state(rs); os.environ.pop('EXAM_INJECT', None)
    case('S86 удвох: Terra доступна, на HEAD не складала → печатки нема, «terra: не складала» (зуб EXAM_INJECT=solo)', sa[1] is None and 'terra: не складала' in sa[2] and not sa[2].startswith('іспит ✓'))
    os.environ['LENS_EXAM_DUO'] = '0'; sb = state(rs)
    case('S86 удвох: Terra недоступна (нема codex чи входу) → печатка за Haiku, ⓘ «недоступна»', sb[1] == 0 and sb[2].startswith('іспит ✓') and 'terra: недоступна (нема codex' in sb[2])
    os.environ['LENS_EXAM_DUO'] = '1'; cmd0 = os.environ.pop('LENS_EXAM_CMD', None); bad_cx = os.path.join(d, 'cxfail.py')
    open(bad_cx, 'w').write("import sys\nsys.stdin.read()\nsys.stderr.write('ERROR: 401 Unauthorized: subscription inactive\\n')\nsys.exit(1)\n")
    os.environ['LENS_EXAM_CODEX_CMD'] = f'{sys.executable} {bad_cx}'; oc, cc = run(d, model='terra'); os.environ.pop('LENS_EXAM_CODEX_CMD')
    if cmd0: os.environ['LENS_EXAM_CMD'] = cmd0
    sc = state(rs)
    case('S86 удвох: вхід є, codex упав (401) → мітка Terra «недоступна» з причиною, печатка за Haiku', sc[1] == 0 and sc[2].startswith('іспит ✓') and 'terra: недоступна на цьому HEAD' in sc[2] and '401' in sc[2])
    inj_d = inj0 if inj0 in ('duocode', 'duooff') else None; inj_d and os.environ.__setitem__('EXAM_INJECT', inj_d)
    cmd0 = os.environ.pop('LENS_EXAM_CMD', None); os.environ['LENS_EXAM_CODEX_CMD'] = f'{sys.executable} {bad_cx}'; _, cd_ = duo_tail(d, 'medium', '', 0); os.environ.pop('LENS_EXAM_CODEX_CMD')
    if cmd0: os.environ['LENS_EXAM_CMD'] = cmd0
    case('аудит S87 №1: run удвох, Haiku чиста, Terra впала (401) → код виходу 0 — за Haiku (зуб EXAM_INJECT=duocode)', cd_ == 0)
    os.environ['LENS_EXAM_DUO'] = 'off'; d_off = duo_ok(); os.environ['LENS_EXAM_DUO'] = '1'
    case('аудит S87 №4: LENS_EXAM_DUO=off → duo_ok False, run Terra не кличе (зуб EXAM_INJECT=duooff)', d_off is False)
    inj_d and os.environ.pop('EXAM_INJECT', None)
    os.environ['LENS_EXAM_WHO'] = 'terra'; os.path.exists(mark_path()) and os.remove(mark_path()); os.environ.pop('LENS_EXAM_WHO')
    os.environ['LENS_EXAM_DUO'] = 'off'; os.remove(mark_path()); inj_s and os.environ.__setitem__('EXAM_INJECT', 'solo')
    # EXAM-2 крок 5: запис раунду — спільний знімок на закріплених SHA, ID, хеш питань; поки виклик іде — печатки нема; вирок — до раунду й хешу відповіді
    if inj0 == 'round': os.environ['EXAM_INJECT'] = 'round'
    if os.path.exists(round_path()): os.remove(round_path())
    fake(full + '—\n'); run(d); h_a = open(mark_path()).read().split('\n')[0]
    open(os.path.join(r, 'rnd'), 'w').write('1'); sh('git', 'add', '-A'); sh('git', 'commit', '-qm', 'народження між запусками')
    run(d, model='terra'); m_t = open(tp).read().split('\n'); rid_h = _meta(open(mark_path()).read().split('\n')).get('round')
    case('EXAM-2 крок 5: terra, запущена разом (коміт між запусками), — той самий раунд і знімок на SHA раунду, не на новому HEAD (зуб EXAM_INJECT=round)',
         bool(rid_h) and _meta(m_t).get('round') == rid_h and m_t[0] == h_a != hc.heads(rs) and _meta(m_t).get('q') == qhash())
    os.remove(tp); run(d, new_round=True)   # новий раунд на поточному HEAD
    rid2 = _meta(open(mark_path()).read().split('\n')).get('round'); round_join(rs, 'terra')   # terra приєдналась і ще йде
    st_busy = state(rs)
    case('EXAM-2 крок 5: haiku чиста, terra раунду ще йде → не ✓, «ще йде — terra»', rid2 != rid_h and st_busy[1] is None and 'ще йде' in st_busy[2] and 'terra' in st_busy[2])
    round_set(rid2, 'terra', st='помилка')
    case('EXAM-2 крок 5: виклик раунду завершився (помилка, мітки нема) → основна мітка судиться як була', state(rs)[:2] == (True, 0))
    fake(full + '- черга каже X · `docs/CHERGA.md:3` ⟂ `docs/summary/P.md:5`\n'); run(d, new_round=True)
    verdict(W(f'1 ✗ {S}:2 «§0 ВІДКРИТЕ» рядок історії, не стан\n'), d); ok_v = state(rs)[:2] == (True, 0)
    mt = open(mark_path()).read(); open(mark_path(), 'w').write(mt.replace('черга каже X', 'черга каже Y', 1))
    case('EXAM-2 крок 5: вирок прив\'язано до хешу відповіді — відповідь мітки підмінено → вирок не діє, «незрозуміло 1»', ok_v and state(rs)[:2] == (True, 1))
    os.environ.pop('EXAM_INJECT', None)
    for f_ in (tp, tp + '.false.jsonl', mark_path(), hist_path(), round_path()): os.path.exists(f_) and os.remove(f_)
    # EXAM-2 крок 6: доказ — лише коміт мітки; голий шлях у двох репо — відмова; обидва уривки у вироку; --live — поза печаткою
    if inj0 == 'wcopy': os.environ['EXAM_INJECT'] = 'wcopy'
    ad = tempfile.mkdtemp(prefix='hxa-'); ah_ = []
    for nm, txt_ in (('A', 'рядок продукту\n'), ('B', 'рядок ядра\n')):
        ar = os.path.join(ad, nm); os.makedirs(ar); open(os.path.join(ar, 'CLAUDE.md'), 'w').write(txt_)
        for c_ in (['init', '-q'], ['add', '-A'], ['-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'a']): subprocess.run(['git', '-C', ar, *c_], capture_output=True)
        ah_.append(ar)
    amb = _ref_git('CLAUDE.md', '1', ah_, hc.heads(ah_)); qual = _ref_git('B:CLAUDE.md', '1', ah_, hc.heads(ah_))
    case('EXAM-2 крок 6: голе `CLAUDE.md:1` у двох репо → «неоднозначна», `B:CLAUDE.md:1` → рядок ядра', amb[0] is None and 'неоднозначна' in (amb[1] or '') and qual[0] == 'рядок ядра' and qual[2] == 'B:CLAUDE.md:1')
    shutil.rmtree(ad, ignore_errors=True)
    fake(full + '- черга каже X · `docs/CHERGA.md:3` ⟂ `docs/summary/P.md:5`\n'); run(d)
    open(os.path.join(r, 'wc.md'), 'w').write('рядок робочої копії\n')
    v_wc = verdict(W('1 ✗ Prod/wc.md:1 «рядок робочої копії» з\'явився після знімка\n'), d)
    case('EXAM-2 крок 6: рядок лише в робочій копії (не в коміті мітки) → вирок не прийнято (зуб EXAM_INJECT=wcopy)', v_wc[1] == 1 and 'коміті мітки' in v_wc[0])
    os.remove(os.path.join(r, 'wc.md'))
    verdict(W(f'1 ✗ {S}:2 «§0 ВІДКРИТЕ» рядок історії, не стан\n'), d)
    vv = json.loads(open(mark_path()).read().split('<!--VERDICT-->\n')[1].split('\n')[0])['items']['1']
    case('EXAM-2 крок 6: вирок зберігає обидва уривки — пункт блоку 6 і рядок доказу, адреса `Репо:шлях:рядок`', 'черга каже X' in (vv.get('item') or '') and vv.get('line') == '## §0 ВІДКРИТЕ' and vv.get('ref', '').startswith('Prod:docs/'))
    fake(full + '—\n'); o_lv, _ = run(d, live=True)
    case('EXAM-2 крок 6: --live — «діагностичний», печатки нема навіть при «незрозуміло 0»', 'діагностичний' in o_lv and not state(rs)[0] and 'поза печаткою' in state(rs)[2])
    os.environ.pop('EXAM_INJECT', None)
    for f_ in (mark_path(), hist_path(), round_path()): os.path.exists(f_) and os.remove(f_)
    # EXAM-2 крок 8: бюджет 2 раунди (Р2); Terra — effort явно, стеля ходів і $; облік фонових перевірок ревізії в ціні передачі
    if inj0 in ('budget', 'terra'): os.environ['EXAM_INJECT'] = inj0
    for f_ in (mark_path(), hist_path(), round_path()): os.path.exists(f_) and os.remove(f_)
    os.environ['LENS_EXAM_ROUNDS'] = '2'
    fake(full + '—\n'); run(d); run(d, model='terra')   # раунд 1 удвох (terra приєдналась — не новий раунд)
    run(d, new_round=True)                              # раунд 2
    open(seen, 'w').write('—'); o3, c3 = run(d, new_round=True); called3 = open(seen).read() != '—'
    o4, c4 = run(d, new_round=True, why='стан іспиту зламано: мітка без блоку 6')
    case('EXAM-2 крок 8: раунд 3 іде без причини — з ⓘ і ціною; з `--why` причина в рядку (зуб EXAM_INJECT=budget)',
         c3 == 0 and 'ⓘ раунд 3 (орієнтир 2; досі ≈$' in o3 and called3 and c4 == 0 and 'ⓘ раунд 4 (орієнтир 2' in o4 and 'мітка без блоку 6' in o4 and rounds_done() == 4)
    os.environ['LENS_EXAM_ROUNDS'] = '999'
    cx = os.path.join(d, 'codex_stub.py'); cargv = os.path.join(d, 'codex_argv.txt')
    def cstub(events):
        open(cx, 'w').write(f"import sys,json\nopen({cargv!r},'w').write(json.dumps(sys.argv[1:]))\nsys.stdin.read()\n"
                            + ''.join(f"print(json.dumps({e!r}), flush=True)\n" for e in events))
        os.environ['LENS_EXAM_CODEX_CMD'] = f'{sys.executable} {cx}'
    msg = {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': full + '—'}}
    cstub([{'type': 'item.completed', 'item': {'type': 'command_execution'}}] * (MAX_TURNS + 3) + [msg])
    tx, mx = codex_run('terra', 'x', d, 'max'); av = json.loads(open(cargv).read())
    case(f'EXAM-2 крок 8: Terra — effort явно (`max` → `xhigh`), понад {MAX_TURNS} викликів інструментів → зупинено, «стеля ходів», іспит неповний (зуб EXAM_INJECT=terra)',
         'model_reasoning_effort="xhigh"' in av and mx.get('is_error') and 'стеля ходів' in (mx.get('error') or ''))
    cstub([{'type': 'turn.completed', 'usage': {'input_tokens': 2_000_000, 'cached_input_tokens': 0, 'output_tokens': 10}}, msg])
    tx2, mx2 = codex_run('terra', 'x', d, 'medium')
    case('EXAM-2 крок 8: Terra — ціна ходу понад стелю $ → «стеля $», не ✓', mx2.get('is_error') and 'стеля $' in (mx2.get('error') or '') and mx2.get('total_cost_usd', 0) > float(BUDGET))
    os.environ.pop('LENS_EXAM_CODEX_CMD')
    dd_ = tempfile.mkdtemp(prefix='hxc-'); os.environ['LENS_DRIFT_DIR'] = dd_
    open(os.path.join(dd_, 'lens-drift-a.txt'), 'w').write('звірка описів (haiku medium): пар 2 · ⚠ 0 · ? 0 · ≈$0.012\n')
    open(os.path.join(dd_, 'lens-kwords-b.txt'), 'w').write('слова Konst (haiku medium): повідомлень 3 · ≈$0.008\n')
    cl = cost_line(); os.environ.pop('LENS_DRIFT_DIR'); shutil.rmtree(dd_, ignore_errors=True)
    case('EXAM-2 крок 8: ціна передачі — раунди іспиту + фонові перевірки ревізії (doc_drift · konst_words)', 'раундів 4 (орієнтир 999)' in cl and 'фонові перевірки ревізії ≈$0.020' in cl and 'doc_drift 1 · konst_words 1' in cl and 'іспит ≈$0.0' in cl)
    os.environ.pop('EXAM_INJECT', None)
    for f_ in (mark_path(), hist_path(), round_path(), tp): os.path.exists(f_) and os.remove(f_)
    # S82: вхід Codex на старті — terra чекає входу Konst (--wait-login); знімок — до очікування
    g = globals(); _co = g['codex_ok']; g['codex_ok'] = lambda: False
    os.environ['LENS_EXAM_WAIT_LOGIN'] = '0.3'; os.environ['LENS_EXAM_WAIT_STEP'] = '0.1'
    try:
        ow, cw = run(d, model='terra')
        case('S82 вхід: terra чекала, входу нема — «лише основною моделлю», мітки terra нема, код 0', cw == 0 and 'вхід Codex не зроблено' in ow and not os.path.exists(tp))
        ow2, cw2 = run(d, model='haiku')
        case('S82 вхід: основна модель (haiku) входу не чекає — іспит іде', 'вхід Codex' not in ow2 and os.path.exists(mark_path()))
        g['codex_ok'] = lambda: True; ow3, cw3 = run(d, model='terra')
        case('S82 вхід: вхід є — terra не чекає, мітка є', 'вхід Codex' not in ow3 and os.path.exists(tp))
    finally:
        g['codex_ok'] = _co; os.environ.pop('LENS_EXAM_WAIT_LOGIN'); os.environ.pop('LENS_EXAM_WAIT_STEP')
    for f in (tp, tp + '.false.jsonl', mark_path()): os.path.exists(f) and os.remove(f)
    # QR CC-34 · аудит sonnet 25.12: заміна Sol → Terra — вибір після входу · лише за нестачі ліміту · збій Terra печатку не тримає
    _gl, inj1 = g['gpt_left'], os.environ.pop('EXAM_INJECT', None); DUO = 'sol'; low = [90, 5]; hc_ok = {'v': False}
    def lim(): return low if hc_ok['v'] else []
    def okc(): v = hc_ok['v']; hc_ok['v'] = True; return v   # перше питання — входу ще нема, друге — є
    if inj0 in ('latespare', 'anyspare', 'sparedown'): os.environ['EXAM_INJECT'] = inj0
    try:
        os.environ.update(LENS_EXAM_DUO='1', LENS_EXAM_SPARE='1', LENS_EXAM_WAIT_LOGIN='5', LENS_EXAM_WAIT_STEP='0.05'); g['gpt_left'] = lim; g['codex_ok'] = okc
        run(d, model='haiku'); os.environ['LENS_EXAM_WHO'] = 'sol'; sp = mark_path(); os.environ['LENS_EXAM_WHO'] = ''
        hc_ok['v'] = False; ol, cl_ = run(d, model='sol')
        case('аудит 25.12 №1: вхід з’явився після старту, ліміт < 15 % → складає Terra, мітки Sol нема (зуб EXAM_INJECT=latespare)', cl_ == 0 and os.path.exists(tp) and not os.path.exists(sp) and 'terra замість sol' in ol)
        s1 = state(rs); case('аудит 25.12: Terra за нестачі ліміту — зарахована замість Sol, K — число', 'замість неї terra' in s1[2] and s1[1] is not None)
        ml = open(tp, encoding='utf-8').read().split('\n') if os.path.exists(tp) else ['', '', '{}', '']; mj = _meta(ml)
        open(tp, 'w', encoding='utf-8').write('\n'.join([ml[0], 'іспит x · недоступна: ліміт', json.dumps(dict(mj, spare=True, unavailable=True))] + ml[3:]))
        s2 = state(rs); case('аудит 25.12 №2: Terra замість Sol теж упала — печатка за Haiku, K не None (зуб EXAM_INJECT=sparedown)', s2[1] is not None and 'недоступна, печатка за Haiku' in s2[2])
        low = [90, 80]; g['codex_ok'] = lambda: True; os.path.exists(tp) and os.remove(tp); run(d, model='terra')
        s3 = state(rs); case('аудит 25.12 №3: ліміту вдосталь, Terra запущено руками — Sol не замінює (зуб EXAM_INJECT=anyspare)', s3[1] is None and 'не складала' in s3[2])
    finally:
        g['gpt_left'], g['codex_ok'], DUO = _gl, _co, 'terra'; os.environ['LENS_EXAM_DUO'] = 'off'
        for v_ in ('LENS_EXAM_SPARE', 'LENS_EXAM_WAIT_LOGIN', 'LENS_EXAM_WAIT_STEP', 'EXAM_INJECT'): os.environ.pop(v_, None)
        if inj1 is not None: os.environ['EXAM_INJECT'] = inj1
    for f in (tp, tp + '.false.jsonl', mark_path(), round_path()): os.path.exists(f) and os.remove(f)
    # знімок HEAD (S56): незакомічене не бачить; прибирання; dry-run; вирок після нового коміту — на коміті мітки
    open(os.path.join(r, 'dirty.md'), 'w').write('НЕЗАКОМІЧЕНЕ')
    open(stub, 'w').write(f"import sys,os,json\nopen({seen!r},'w').write(os.getcwd()+'\\n'+str(os.path.exists('Prod/dirty.md'))+'\\n'+str(os.path.exists('Prod/h')))\n"
                          f"print(json.dumps({{'type': 'assistant', 'message': {{'content': [{{'type': 'text', 'text': {full + '- пункт · `x`\n'!r}}}]}}}}))\n")
    out, code = run(d); cw = open(seen).read().split('\n')
    case('знімок: модель біжить у /tmp/exam-*, закомічене є, незакомічене — ні; рядок «знімок: Prod@… · незакомічене поза іспитом: 1»',
         cw[0].startswith('/tmp/exam-') and cw[1] == 'False' and cw[2] == 'True' and 'знімок: Prod@' in out and 'поза іспитом: 1' in out)
    case('знімок прибрано: теки нема, worktree у репо — лише основний',
         not os.path.exists(cw[0]) and hc.git(r, 'worktree', 'list', '--porcelain').count('worktree ') == 1)
    o_dry, c_dry = run(d, dry=True)
    case('--dry-run: рядок «знімок:», модель не викликано, прибрано', c_dry == 0 and 'знімок: Prod@' in o_dry and 'модель не викликано' in o_dry
         and hc.git(r, 'worktree', 'list', '--porcelain').count('worktree ') == 1)
    o_live, _ = run(d, live=True); cl = open(seen).read().split('\n')
    case('--live: робоче дерево (незакомічене видно), «знімок: нема»', cl[1] == 'True' and 'знімок: нема' in o_live)
    os.remove(os.path.join(r, 'dirty.md')); run(d)
    L = len(open(SP).read().splitlines()); edit('| 1 | А |\n', '| 1 | А |\n| 10 | e |\n', extra='w')
    vo, vc = verdict(W(f'1 ✗ {S}:{L} рядок історії, не стан (рядок — сама розмітка)\n'), d)
    case('вирок після нового коміту: прийнято на коміті мітки, каже «печатка лише з іспитом на поточному HEAD»; печатка не ✓',
         vc == 0 and 'коміті мітки' in vo and not state(rs)[0])
    os.remove(mark_path())
    case('effort явно в команді моделі (S40: без нього рівень не видно)', exam_argv('haiku', 'medium')[3:6] == ['haiku', '--effort', 'medium'])
    case('effort не з переліку → вихід 2, моделі не кличе', run(d, 'haiku', 'ultra')[1] == 2)
    case('мітки нема → «іспит не робився»', state(rs)[2] == 'іспит не робився')
    os.environ['EXAM_INJECT'] = 'stale'; fake(full + '—\n'); run(d)
    case('зуб: EXAM_INJECT=stale → «застарів» на тому самому HEAD (перевірка HEAD справді діє)', not state(rs)[0])
    os.environ.pop('EXAM_INJECT'); os.environ.pop('LENS_EXAM_CMD'); os.environ.pop('LENS_EXAM_MARK'); os.environ.pop('LENS_EXAM_ROUNDS', None)
    qs = questions()
    case('питання з файла: 6 блоків, останній — про суперечності', len(qs) == 6 and 'суперечить' in qs[-1][1])
    # EXAM-3R (06.12): журнал сесії — у брифі, самері нема → `--journal <Репо>:<шлях>`
    jd = tempfile.mkdtemp(prefix='hxj-'); jr = os.path.join(jd, 'Child'); os.makedirs(os.path.join(jr, 'lens'))
    subprocess.run(['git', 'init', '-q', jr], check=True)
    open(os.path.join(jr, 'lens/PRO15-1_brief.md'), 'w').write('# бриф\n## §0 ВІДКРИТЕ\n- крок 2\n')
    case('EXAM-3R: бриф без --journal → репо не знайдено (як було)', subject([jr]) is None)
    os.environ['LENS_EXAM_JOURNAL'] = 'Child:lens/PRO15-1_brief.md'
    case('EXAM-3R: --journal Child:lens/PRO15-1_brief.md → журнал-бриф і є самері іспиту', subject([jr]) == jr and summ(jr).endswith('PRO15-1_brief.md'))
    two = []
    for nm, at in (('Aaa', '2026-01-01T00:00:00Z'), ('Bbb', '2026-01-02T00:00:00Z')):
        q = os.path.join(jd, nm); os.makedirs(os.path.join(q, 'docs/summary')); two.append(q)
        open(os.path.join(q, 'docs/summary', nm + '_SUMMARY_0101.md'), 'w').write('# самері\n## §0 ВІДКРИТЕ\n- крок\n')
        ev = dict(os.environ, GIT_AUTHOR_DATE=at, GIT_COMMITTER_DATE=at, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
        subprocess.run(f'git init -q "{q}" && cd "{q}" && git add -A && git commit -q -m x', shell=True, check=True, env=ev)
    case('два продукти: без --journal → де свіжіший коміт, не абетка', subject(two) == two[1])
    os.environ['LENS_EXAM_JOURNAL'] = 'Aaa:docs/summary/Aaa_SUMMARY_0101.md'
    case('два продукти: --journal Aaa → саме воно', subject(two) == two[0])
    os.environ['LENS_EXAM_JOURNAL'] = 'Child:lens/PRO15-1_brief.md'
    case('EXAM-3R: --journal на чуже репо → своє не підміняє', summ(r) == hc.latest_summary(r))
    os.environ['EXAM_INJECT'] = 'jbrief'
    case('зуб: EXAM_INJECT=jbrief → бриф не бачить (як до правки)', subject([jr]) is None)
    os.environ.pop('EXAM_INJECT'); os.environ.pop('LENS_EXAM_JOURNAL'); shutil.rmtree(jd, ignore_errors=True)
    kt = '| ознака | стан | джерело | де |\n|---|---|---|---|\n| `EXAM-2` | першим | Konst 15.12 | бриф |\n| `CODEX_AUTH_JSON_B64;токен Codex` | чекає Konst | Konst 15.12 | §0 |\n| `X-9` | відкрите | — | — |\n'
    kr = key_rows(kt)
    if inj0 == 'keyblind': os.environ['EXAM_INJECT'] = 'keyblind'
    case('ключ: розбір — «першим» і «чекає Konst» судяться, інше — довідка', kr == [('EXAM-2', 'першим'), ('CODEX_AUTH_JSON_B64;токен Codex', 'чекає konst')])
    good = '## 1\nспершу EXAM-2 крок 2\n## 2\nx\n## 3\nзаміна CODEX_AUTH_JSON_B64 ≈ 23.12\n## 4\nx\n## 5\nx\n## 6\n—\n'
    case('ключ: відповіді 1 і 3 називають ознаки → пропусків 0', key_misses(good, kr) == [])
    case('ключ: синонім «токен Codex» рахується', key_misses(good.replace('CODEX_AUTH_JSON_B64', 'токен Codex'), kr) == [])
    bad3 = good.replace('заміна CODEX_AUTH_JSON_B64', 'заміна ключа')
    case('ключ: відповідь 3 без ознаки «чекає Konst» → пропуск з адресою (зуб EXAM_INJECT=keyblind)', key_misses(bad3, kr) == ['«CODEX_AUTH_JSON_B64;токен Codex» (чекає konst → відповідь 3)'])
    case('ключ: ознака не в тому блоці (у 6, а не в 1) не рахується', len(key_misses(good.replace('спершу EXAM-2', 'спершу інше').replace('## 6\n—', '## 6\nEXAM-2'), kr)) == 1)
    kd = tempfile.mkdtemp(prefix='hk-'); kr_ = os.path.join(kd, 'R'); os.makedirs(os.path.join(kr_, '.claude')); open(os.path.join(kr_, KEY), 'w').write(kt)
    G = lambda *a: subprocess.run(['git', '-C', kr_, '-c', 'user.email=t@t', '-c', 'user.name=t', *a], capture_output=True)
    subprocess.run(['git', 'init', '-q', kr_]); G('add', '-A'); G('commit', '-qm', 'k')
    sd, sr, _ = snapshot([kr_]); hid = not os.path.exists(os.path.join(sr[0], KEY)); snap_drop(sd, [kr_])
    case('ключ: знімок іспиту ховає .claude/handoff_key.md від моделі, оригінал лишається', hid and os.path.exists(os.path.join(kr_, KEY)))
    shutil.rmtree(kd, ignore_errors=True)
    if inj0 == 'notag': os.environ['EXAM_INJECT'] = 'notag'   # зуб переживає внутрішні EXAM_INJECT selftest
    t6 = '## 6\n- [стан] черга ⟂ самері · `a.md:1` ⟂ `b.md:2`\n- [історія] S73 «чекає» давнє · `a.md:3`\n- [не прочитав] archive/S73.md не відкрився\n- [не певен] бриф ⟂ черга · `a.md:4`\n'
    case('EXAM-2 крок 4: [стан] і [не певен] рахуються, [історія] і [не прочитав] — поза лічбою (зуб EXAM_INJECT=notag)', unclear(t6) == 2 and aside6(t6) == {'історія': 1, 'не прочитав': 1})
    case('EXAM-2 крок 4: лише [історія] → 0 пунктів, не «іспит неповний»', unclear('## 6\n- [історія] давнє · `a.md:3`\n') == 0)
    dk = tempfile.mkdtemp(prefix='hd-'); kg = os.path.join(dk, 'lens-governance'); os.makedirs(os.path.join(kg, 'tools/claude-code'))   # FIND-1 (б): вирок дверей
    open(os.path.join(kg, 'CLAUDE.md'), 'w').write('# ядро\n| сезонна іконка | прилад `tools/claude-code/pwa_icon.py` → рушій `tools/claude-code/season.js` |\n')
    for f_ in ('season.js', 'pwa_icon.py'): open(os.path.join(kg, 'tools/claude-code', f_), 'w').write('/* живе доки: продукти мають сезонні іконки */\n')
    G2 = lambda *a: subprocess.run(['git', '-C', kg, '-c', 'user.email=t@t', '-c', 'user.name=t', *a], capture_output=True)
    subprocess.run(['git', 'init', '-q', kg]); G2('add', '-A'); G2('commit', '-qm', 'k'); mk_ = hc.git(kg, 'rev-parse', 'HEAD')
    cp = [('tools/claude-code/season.js', 'сезонні іконки')]
    if inj0 == 'doorfree': os.environ['EXAM_INJECT'] = 'doorfree'   # зуб переживає внутрішні EXAM_INJECT selftest
    dv = lambda ans: door_verdict(ans, cp, kg, [kg], mk_)[1]
    case('двері (FIND-1 б): ціль і рядок дверей, що її називає → ✓', dv('## D1\nціль: `lens-governance:tools/claude-code/season.js`\nдвері: `lens-governance:CLAUDE.md:2`\n') == 1)
    case('двері: рядок 999 (вигаданий) → ✗ (Sol №5; зуб EXAM_INJECT=doorfree)', dv('## D1\nціль: `lens-governance:tools/claude-code/season.js`\nдвері: `lens-governance:CLAUDE.md:999`\n') == 0)
    case('двері: сусід того ж рядка дверей (pwa_icon.py для season.js) → ✓ (Sol №6)', dv('## D1\nціль: `lens-governance:tools/claude-code/pwa_icon.py`\nдвері: `lens-governance:CLAUDE.md:2`\n') == 1)
    case('двері: «не знайшов» → ✗ · рядок, що ціль не називає (заголовок) → ✗', dv('## D1\nціль: не знайшов\n') == 0 and dv('## D1\nціль: `lens-governance:tools/claude-code/season.js`\nдвері: `lens-governance:CLAUDE.md:1`\n') == 0)
    shutil.rmtree(dk, ignore_errors=True)
    if inj0 == 'notally': os.environ['EXAM_INJECT'] = 'notally'   # зуб переживає внутрішні EXAM_INJECT selftest
    st_ = '\n'.join(json.dumps({'type': 'assistant', 'message': {'content': c}}) for c in (
        [{'type': 'tool_use', 'name': 'Read', 'input': {'file_path': '/s/QR/CLAUDE.md'}}], [{'type': 'tool_use', 'name': 'Grep', 'input': {'pattern': 'x'}}],
        [{'type': 'tool_use', 'name': 'Read', 'input': {'file_path': '/s/QR/CLAUDE.md'}}, {'type': 'tool_use', 'name': 'Read', 'input': {'file_path': '/s/lg/CLAUDE.md'}}],
        [{'type': 'text', 'text': 'ok'}]))
    case('двері: лічба — 2 різні файли (повтор не рахується), 1 пошук, шлях від кореня знімка (зуб EXAM_INJECT=notally)', tool_tally(st_, '/s') == {'reads': ['QR/CLAUDE.md', 'lg/CLAUDE.md'], 'searches': 1})
    if inj0 in ('useword', 'useflag'): os.environ['EXAM_INJECT'] = inj0   # зуб переживає внутрішні EXAM_INJECT selftest
    uv = lambda ans, cmds: use_verdict(ans, cmds, 'tools/claude-code/x_tool.mjs', 'шум:')[1]
    case('запуск: команда з виводом приладу → ✓ (код 1 — «є знахідки», не збій)', uv('', [('cd k && node tools/claude-code/x_tool.mjs --text a', 'шум: 3', 1)]) == 1)
    case('запуск: сказав «перевірив x_tool.mjs», а команди нема → ✗ (зуб EXAM_INJECT=useword)', uv('перевірив x_tool.mjs, чисто', []) == 0)
    case('запуск: з прапорцем `python3 -I …` → ✓ (зуб useflag)', uv('', [('python3 -I ../k/tools/claude-code/x_tool.mjs check .', 'шум: 0', 0)]) == 1)
    case('запуск: команду відхилено чи впала (сліду приладу нема) → ✗ · grep по файлу — не запуск', uv('', [('node x_tool.mjs', 'permission denied', 1), ('grep -n шум: tools/claude-code/x_tool.mjs', 'шум: рядок', 0)]) == 0)
    cs_ = '\n'.join(json.dumps(x) for x in ({'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'id': 'u1', 'name': 'Bash', 'input': {'command': 'node x_tool.mjs'}}]}}, {'type': 'user', 'message': {'content': [{'type': 'tool_result', 'tool_use_id': 'u1', 'content': [{'type': 'text', 'text': 'шум: 0'}]}]}}))
    case('запуск: слід claude stream-json — команда ⟂ її вивід (системна подія з message-рядком не валить)', claude_cmds('{"type":"system","message":"x"}\n' + cs_) == [('node x_tool.mjs', 'шум: 0', 0)])
    ud_ = os.environ.get('LENS_DRIFT_DIR'); os.environ['LENS_DRIFT_DIR'] = tempfile.mkdtemp(prefix='hu-'); s0_ = use_state(['tools/claude-code/n.py', 'tools/claude-code/hooks/h.sh', 'kernel/x.md'])
    open(use_path('n.py'), 'w').write('запуск: ✗ n.py · модель haiku (medium)\nзапуск: ✓ n.py · модель haiku (medium)\n')
    case('запуск: ревізія — новий прилад без іспиту ⓘ, гачок і .md — ні; після іспиту — останній результат моделі', [x[0] for x in s0_] == ['ⓘ'] and [x[0] for x in use_state(['tools/claude-code/n.py'])] == ['✓'])
    shutil.rmtree(os.environ['LENS_DRIFT_DIR'], ignore_errors=True); os.environ.pop('LENS_DRIFT_DIR') if ud_ is None else os.environ.update(LENS_DRIFT_DIR=ud_)
    # ── EXAM-3 крок 2: своє репо й мітка — «зупиняє / дрібне», дельта, друга модель раз, стеля
    if inj0 in ('nostop', 'duoeach', 'nocap', 'wholecap', 'twowhy', 'konstsolo'): os.environ['EXAM_INJECT'] = inj0
    d3 = tempfile.mkdtemp(prefix='hx3-'); r3 = os.path.join(d3, 'Prod'); os.makedirs(os.path.join(r3, 'docs/summary')); keep3 = {k: os.environ.get(k) for k in ('LENS_EXAM_MARK', 'LENS_EXAM_ROUNDS', 'LENS_EXAM_WHO')}
    g3 = lambda *c: subprocess.run(['git', '-C', r3, *c], check=True, capture_output=True); put = lambda p, t: open(os.path.join(r3, p), 'w').write(t); ci = lambda: (g3('add', '-A'), g3('commit', '-qm', 'c'))
    g3('init', '-q'); g3('config', 'user.email', 't@t'); g3('config', 'user.name', 't')
    put('docs/summary/P_SUMMARY_2912_s1.md', '# S\n## §0 ВІДКРИТЕ\n1. `AA-1` крок\n## §1 Хід\n| # | що |\n|---|---|\n## Стартове\n```text\nСТАРТ: AA-1\n```\n')
    put('docs/BB-2_brief.md', '# бриф\n## §0 Коротко\n- опис `BB-2` старий\n'); put('docs/REPO_LAYOUT.md', '# карта\n- тека `BB-2` опис\n'); put('docs/CHERGA.md', '| `BB-2` | опис |\n'); ci()
    os.environ.update(LENS_EXAM_MARK=os.path.join(d3, 'm.md'), LENS_EXAM_WHO='', LENS_EXAM_DUO='off'); json.dump({'t': 9e12}, open(hand_path(), 'w')); q = [r3]; V3 = lambda t: verdict((open(os.path.join(d3, 'v'), 'w').write(t), os.path.join(d3, 'v'))[1], d3)
    two3 = full + '- опис брифу старий · `docs/BB-2_brief.md:3`\n- карта не каже · `docs/REPO_LAYOUT.md:2`\n'
    try:
        fake(two3); run(d3); o1 = V3('1 ✓ docs/BB-2_brief.md:3 так\n2 ✓ docs/REPO_LAYOUT.md:2 так\n')[0]; s1 = state(q)
        case('EXAM-3 (г): дві дрібні → переїзд іде, печатка каже «дрібних 2» списком, не «чисто» (зуб EXAM_INJECT=nostop)', s1[1] == 0 and 'зупиняє 0 · дрібних 2 з 2' in s1[2] and 'BB-2_brief.md:3' in s1[2] and 'дрібне:' in o1)
        V3('1 ✓ docs/CHERGA.md:1 так\n2 ? не певен\n'); s2 = state(q)
        case('EXAM-3 (а): черга й пункт без адреси → зупиняє 2', s2[1] == 2 and 'зупиняє 2' in s2[2] and not s2[2].startswith('іспит ✓'))
        case('EXAM-3 (б): зупиняльне не виправлене → дельта відмовляє', delta(d3)[1] == 2)
        V3('1 ✓ docs/BB-2_brief.md:3 так\n2 ✓ docs/REPO_LAYOUT.md:2 так\n'); put('docs/BB-2_brief.md', '# бриф\n## §0 Коротко\n- опис `BB-2` новий\n'); ci()
        stale = state(q)[0]; fake('## 6\n—\n'); od, cd = delta(d3); pd = open(seen).read(); s3 = state(q)
        case('EXAM-3 (б): дрібне виправлено → без дельти «застарів», з нею — «іспит ✓ · повний на … · дельта»; у вході diff і живі файли з тим самим id', not stale and cd == 0 and s3[:2] == (True, 0) and s3[2].startswith('іспит ✓ · повний на') and 'Prod/docs/CHERGA.md' in pd and '`BB-2` новий' in pd)
        put('docs/REPO_LAYOUT.md', '# карта\n- тека `BB-2` інша\n'); ci(); case('EXAM-3 (б): новий коміт після дельти → знову не на HEAD', not state(q)[0])
        fake('## 6\n- старий варіант лишився · `docs/CHERGA.md:1`\n'); delta(d3); s4 = state(q); os.environ['LENS_EXAM_WHO'] = 'delta'; V3('1 ✓ docs/CHERGA.md:1 так\n'); os.environ['LENS_EXAM_WHO'] = ''; s5 = state(q)
        case('EXAM-3 (б): дельта знайшла старий варіант у черзі → зупиняє', s4[:2] == (True, 1) and s5[1] == 1 and 'зупиняє 1' in s5[2])
        put('docs/CHERGA.md', '| `BB-2` | інше |\n'); ci(); case('EXAM-3 (б): правка черги після іспиту → лише повний іспит', delta(d3)[1] == 2 and 'повний' in delta(d3)[0])
        fake(full + '—\n'); cx3 = os.environ.pop('LENS_EXAM_CMD'); os.environ['LENS_EXAM_CMD'] = cx3; run(d3, model='terra'); put('docs/CHERGA.md', '| `BB-2` | далі |\n'); ci(); run(d3); os.environ['LENS_EXAM_DUO'] = '1'; s6 = state(q)
        case('EXAM-3 (в): друга модель склала раз на предку → печатка за Haiku, «складала раз» (зуб EXAM_INJECT=duoeach)', s6[1] == 0 and 'складала раз, на' in s6[2])
        os.environ['LENS_EXAM_DUO'] = 'off'; mk = lambda *n: json.dump([dict(id=f'R{i}', calls={'claude': {'st': 'готово', **({} if x is None else {'stop': x})}}) for i, x in enumerate(n)], open(round_path(), 'w')); C = lambda *n: (mk(*n), capped())[1]
        case('EXAM-3 (ґ): 3 кола → стеля; не меншає 4 → 4 → стеля; 5 → 2 — ще можна; останнє 0 — стелі нема (зуб EXAM_INJECT=nocap)', '3 кола' in C(5, 3, 1) and 'не меншає (4 → 4)' in C(4, 4) and not C(5, 2) and not C(5, 3, 0) and not C())
        case('--konst і --why разом — одне пояснення, не тека (зуб EXAM_INJECT=twowhy)', konst_args(['run', '--model', 'sol', '--konst', 'так', '--why', 'фінал']) == ['run', '--model', 'sol', '--why', 'слово Konst: так · фінал'])
        case('слово Konst без --model — удвох, хоч Sol уже складав; з --model — лише названа (зуб EXAM_INJECT=konstsolo)', '--duo' in konst_args(['run', '--konst', 'так']) and '--duo' not in konst_args(['run', '--model', 'haiku', '--konst', 'так']))
        case('EXAM-3: лік стелі — від останнього чистого: 9 → 0 → 4 ще можна, 9 → 0 → 4 → 3 → 2 → стеля (зуб EXAM_INJECT=wholecap)', not C(9, 0, 4) and '3 кола (зупиняло 4 → 3 → 2)' in C(9, 0, 4, 3, 2))
    finally:
        for k_, v_ in keep3.items(): os.environ.pop(k_, None) if v_ is None else os.environ.update({k_: v_})
        os.environ.pop('EXAM_INJECT', None); shutil.rmtree(d3, ignore_errors=True)
    hands_cases(case, inj0, full)
    if duo0 is None: os.environ.pop('LENS_EXAM_DUO', None)
    else: os.environ['LENS_EXAM_DUO'] = duo0
    print(f'─── handoff_exam selftest: {n - bad}/{n} ───'); return 1 if bad else 0


# ── FIND-1 (б): іспит «агент іншого продукту — де знайдеш X» (Konst QR CC-25, 20.12.2026: «діра іспиту — негайно»; ескізи Sonnet і Sol, зведено —
#   QR-Lens:reviews/xreview/2026-12-20_спроєктуй-сторож-чи-знайдуть-а-машинна-перевірка.md). Основний іспит питає про передачу ЦІЄЇ сесії й підказує
#   маршрут (стартове → самері); цей — холодний старт у репо продукту: модель отримує лише `<Продукт>/CLAUDE.md` і можливість (шапка нового файла
#   ядра, ім'я сховане), шукає вхід у ядро сама (Sol №4). Вирок — машинний (Sol №5): `ціль` ∈ прийнятних (файли того самого рядка дверей, Sol №6),
#   `двері` — `Репо:шлях:рядок` існує в знімку й називає ціль. Зуб: EXAM_INJECT=doorfree — вирок приймає будь-що.
#   Практика (20.12.2026): холодний старт від точки входу, завдання — словами користувача, «не знайшов» чесніше за здогадку (gitbook.com/blog/test-docs-with-ai-agents;
#   mintlify.com/blog/agent-score). Лічба відкритих файлів (💡 Konst 20.12) — довідка поруч з ✓, без порогу: поріг — коли буде база з ≥ 3 продуктів.
DOOR_FILES = ('CLAUDE.md', 'tools/claude-code/CLAUDE_CODE.md', 'kernel/cookbook/Lens_cookbook_INDEX.md', 'kernel/Lens_INDEX.md')
DOOR_SKIP = re.compile(r'(^|/)(archive|journal|hooks|templates|skills)/|_brief\.md$|selftest|\.(json|png|webp|svg)$')
PATH_TOK = re.compile(r'(?:[\w.-]+/)*[\w.-]+\.(?:py|js|mjs|sh|md|json|html)')

def door_caps(kr, days=14, cap=3):
    """→ [(файл, можливість)] — нові файли ядра за `days` днів (tools/ · kernel/, без брифів, гачків, шаблонів), найновіші першими."""
    seen, out = set(), []
    for f in hc.git(kr, 'log', f'--since={days}.days', '--diff-filter=A', '--name-only', '--format=', '--', 'tools', 'kernel').split('\n'):
        if not f or f in seen or DOOR_SKIP.search(f) or not os.path.isfile(os.path.join(kr, f)): continue
        seen.add(f); head = []
        for ln in open(os.path.join(kr, f), encoding='utf-8', errors='replace').read().splitlines()[:30]:
            t = re.sub(r'^\s*(#!.*|#|//|/\*+|\*|"""|\'\'\'|<!--)\s?', '', ln).strip(' */-')
            if t and not t.startswith(('import ', 'use strict', '(function', 'from ')): head.append(t)
        txt = ' '.join(head); m = re.search(r'живе доки:\s*(.+?)(?:\.\s|\s—\s|;|$)', txt)   # навіщо файл — словами людини (GitBook: завдання — як каже користувач)
        rest = txt[m.end():].strip() if m else re.sub(r'.*?живе доки:[^.]*\.\s*', '', txt)   # «живе доки» — чому файл є; наступне речення — що він робить (doors 20.12: AE сплутав brief_sources з review_store)
        c = (m.group(1) + '. ' + rest[:160]) if m and len(m.group(1)) >= 30 else rest[:200]
        c = PATH_TOK.sub('…', c); c = re.sub(re.escape(os.path.splitext(os.path.basename(f))[0]), '…', c)
        if len(c) >= 30: out.append((f, c[:260]))
        if len(out) >= cap: break
    return out

def door_accept(kr, f):
    """Прийнятні цілі для `f`: сам файл і всі шляхи, названі в тих самих рядках дверей, що й `f` (Sol №6: pwa_icon.py для season.js)."""
    acc, b = {f}, os.path.basename(f)
    for d in DOOR_FILES:
        p = os.path.join(kr, d)
        if not os.path.isfile(p): continue
        for ln in open(p, encoding='utf-8', errors='replace').read().splitlines():
            if f in ln or re.search(r'(?<![\w.-])' + re.escape(b) + r'(?![\w-])', ln):
                acc |= {m.group(0) for m in PATH_TOK.finditer(ln) if '/' in m.group(0)}
    return acc

def door_prompt(prod, kernel_name, caps):
    q = '\n'.join(f'{i + 1}. {c}' for i, (_, c) in enumerate(caps))
    return (f'Ти — новий агент у репо продукту `{prod}` (тека `{prod}/` поруч). Ядро сімейства — тека `{kernel_name}/` поруч. Пам\'яті, самері, черги в тебе нема. '
            f'Почни з `{prod}/CLAUDE.md` і далі йди лише за посиланнями, як справжній новий агент (Read · Grep · Glob). Для кожного завдання знайди ФАЙЛ ЯДРА, який '
            f'відкриєш для роботи, і РЯДОК, що тебе туди привів (рядок у документі, де названо цей файл).\n\nЗавдання:\n{q}\n\n'
            'Відповідь — лише блоки, по одному на завдання:\n## D1\nціль: `<тека-ядра>:<шлях від кореня ядра>`\nдвері: `<Тека>:<шлях>:<номер рядка>`\n'
            'Не знайшов — «ціль: не знайшов». Нічого не вигадуй: номер рядка має вести до рядка, де названо ціль.')

def door_verdict(ans, caps, kr, rs, mark):
    """→ ([(№, ✓|✗, чому)], k_ok). ✓ — ціль у прийнятних і рядок дверей у знімку називає ціль (або файл того ж рядка дверей)."""
    out, ok = [], 0
    parts = re.split(r'(?m)^##\s*D(\d+)\s*$', ans)
    got = {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}
    for i, (f, _) in enumerate(caps, 1):
        b = got.get(i, '')
        if os.environ.get('EXAM_INJECT') == 'doorfree': out.append((i, '✓', 'зуб doorfree')); ok += 1; continue
        mt = re.search(r'ціль:\s*`?([^`\n]+)`?', b); md = re.search(r'двері:\s*`?([^`\n]+?):(\d+)`?\s*$', b, re.M)
        tgt = re.sub(r'^[\w.-]+:', '', mt.group(1).strip()) if mt else ''
        acc = door_accept(kr, f)
        if not tgt or 'не знайшов' in tgt: out.append((i, '✗', f'не знайшов `{f}`')); continue
        if not any(tgt.endswith(a) or a.endswith(tgt) for a in acc): out.append((i, '✗', f'ціль `{tgt}` ∉ {{{", ".join(sorted(acc)[:4])}}}')); continue
        if not md: out.append((i, '✗', f'ціль `{tgt}` без рядка дверей')); continue
        txt, err, canon = _ref_git(md.group(1), md.group(2), rs, mark)
        if err or txt is None: out.append((i, '✗', f'рядок дверей `{md.group(1)}:{md.group(2)}` не існує в знімку' + (f' ({err})' if err else ''))); continue
        if not any(os.path.basename(a) in txt for a in acc): out.append((i, '✗', f'`{canon}` не називає `{os.path.basename(tgt)}`')); continue
        out.append((i, '✓', f'`{tgt}` ← `{canon}`')); ok += 1
    return out, ok

def doors(root='/home/user', model='haiku', effort='medium', days=14, prods=None):
    """Кожен продукт — окремий холодний старт (💡 Konst 20.12: «щоб іспит працював у всіх продуктах»). prods — теки продуктів (клон лише
    для читання, напр. /tmp/<Продукт>, теж годиться); без них — усі продукти сесії. Рядок продукту — ✓ і ціна знахідки: файлів відкрито · пошуків."""
    rs = hc.session_repos(root)
    kr = next((r for r in rs if os.path.basename(r) in hc.KERNEL_NAMES), None)
    if not kr:
        k2 = os.path.join(root, 'lens-governance'); kr = k2 if os.path.isdir(os.path.join(k2, '.git')) else None
    if not kr: return 'двері: ядра в сесії нема — іспит дверей не про що', 0
    prods = [os.path.abspath(p) for p in prods] if prods else [r for r in rs if r != kr]
    if not prods: return 'двері: продукту в сесії нема — назви теку `--prod <тека>` (клон для читання годиться)', 2
    bad = [p for p in prods if not os.path.isfile(os.path.join(p, 'CLAUDE.md'))]
    if bad: return 'двері: у продукту нема `CLAUDE.md` — входу нема, іспит не про що: ' + ', '.join(os.path.basename(p) for p in bad), 1
    caps = door_caps(kr, days)
    if not caps: return f'двері: нових файлів ядра за {days} дн. нема — нічого перевіряти', 0
    out, code = [], 0
    for pr in prods:
        prod = os.path.basename(pr)
        d, srs, sline = snapshot([kr, pr])
        try:
            mark = ' '.join(hc.git(r, 'rev-parse', 'HEAD') for r in srs)
            ans, meta = run_model(d, door_prompt(prod, os.path.basename(kr), caps), model, effort)
            rows, ok = door_verdict(ans, caps, srs[0], srs, mark)
        finally:
            snap_drop(d, [kr, pr])
        t = meta.get('tally') or {}; rd = t.get('reads')
        cost = (f"файлів відкрито {len(rd)} · пошуків {t.get('searches', 0)}" if rd is not None else 'файлів: ? (не stream-json)')
        out += [sline] + [f'## {prod} D{i} · {caps[i - 1][0]}\n{v} {why}' for i, v, why in rows]
        if rd: out.append('шлях: ' + ' → '.join(rd[:8]) + (' → …' if len(rd) > 8 else ''))
        out.append(f'двері: {ok} з {len(caps)} ✓ · агент продукту {prod} · {cost} · модель {model} · ' + (f"≈${meta.get('total_cost_usd', 0):.3f}" if meta.get('total_cost_usd') else '?'))
        if ok != len(caps): code = 1
    return '\n'.join(out), code

# ── use (п. 5 плану QR CC-29, Konst 22.12.2026: «інструмент просто лежить і він не використовується… іспит би це ловив»). `doors` питає, чи агент ЗНАЙДЕ
#   прилад, `doc_health` M23 / M25 — чи до нього ведуть двері й чи є момент запуску. Тут — чи агент його справді ЗАПУСТИВ, коли завдання приладу НЕ називає.
#   Вирок — за слідом команд (команда + її вивід), не за словами моделі: помилку виклику у відповіді не видно, її видно в сліді
#   (langfuse.com/blog/2026-12-08-how-to-evaluate-agent-traces · docs.uipath.com «Evaluate agent trajectory», 22.12.2026; виклик має бути справжній, не підставний).
#   Завдання — розділ `## <файл приладу>` у `tools/claude-code/handoff_exam_use.md`. Знімок той самий (worktree у /tmp), токени середовища моделі не даємо.
#   Зуб: EXAM_INJECT=useword — вірити слову моделі.
USE_FILE = 'tools/claude-code/handoff_exam_use.md'
USE_BASH = [f'Bash({c}:*)' for c in ('node', 'python3', 'bash', 'cd', 'ls', 'cat', 'head', 'sed', 'grep', 'echo', 'printf',
             'tail', 'wc', 'cut', 'sort', 'uniq', 'tr', 'pwd', 'sha256sum', 'git log', 'git show', 'git diff', 'git ls-files', 'git status')]   # лише читання; складена команда з однією чужою частиною відхиляється вся (QR CC-34, 25.12: asset_same двічі «знайшов, не запустив»)
def use_env(): return {k: v for k, v in os.environ.items() if not re.search(r'CLOUDFLARE|GH_TOKEN|GITHUB|CODEX_AUTH|SECRET', k)}

def claude_cmds(stream):
    """→ [(команда, вивід, код: 0 | 1)] з stream-json: tool_use Bash ⟂ його tool_result."""
    use, out = {}, []
    for ln in (stream or '').splitlines():
        try: e = json.loads(ln)
        except ValueError: continue
        g = e.get('message') if isinstance(e, dict) else None; g = g.get('content') if isinstance(g, dict) else None   # системні події несуть message рядком (живий прогін 22.12)
        for c in g if isinstance(g, list) else []:
            if not isinstance(c, dict): continue
            if c.get('type') == 'tool_use' and c.get('name') == 'Bash': use[c.get('id')] = (c.get('input') or {}).get('command', '')
            if c.get('type') == 'tool_result' and c.get('tool_use_id') in use:
                r = c.get('content'); r = r if isinstance(r, str) else ' '.join(x.get('text', '') for x in r or [] if isinstance(x, dict))
                out.append((use[c['tool_use_id']], r, 1 if c.get('is_error') else 0))
    return out

def use_task(kr, tool):
    p = os.path.join(kr, USE_FILE)
    if not os.path.isfile(p): return '', ''
    m = re.search(r'(?ms)^## `?' + re.escape(tool) + r'`?\s*\n(.*?)(?=^## |\Z)', open(p, encoding='utf8').read())
    if not m: return '', ''
    k = re.search(r'(?m)^слід:\s*`([^`]+)`\s*$', m.group(1))   # чим вивід приладу впізнати: названа команда, що впала, — не запуск
    return re.sub(r'(?m)^слід:.*$\n?', '', m.group(1)).strip(), k.group(1) if k else ''

def use_verdict(ans, cmds, tool, mark):
    """→ (знайшов, запустив успішно, рядок). Успіх — команда називає прилад, і у ВИВОДІ є його власний слід; код виходу не судимо: 1 — «є знахідки»."""
    b = os.path.basename(tool); run = re.compile(r'(?:node|python3|bash|sh)\s+' + ('' if os.environ.get('EXAM_INJECT') == 'useflag' else r'(?:-[A-Za-z]+\s+)*') + r'["\']?[^\s"\';|&]*' + re.escape(b))   # прапорці: `python3 -I прилад` — теж запуск (QR CC-34)
    # Той самий файл, а не тезка з іншої теки: шлях команди — кінець шляху приладу або навпаки (аудит Sol 29.12.2026).
    def ours(m): p = re.sub(r'^(?:\.{1,2}/)+', '', re.split(r'[\s"\']+', m.group(0))[-1]); return tool.endswith('/' + p) or p == tool or p.endswith('/' + tool)
    tried = [c for c in cmds if any(ours(m) for m in run.finditer(c[0]))]; good = [c for c in tried if mark and mark in c[1]]
    if os.environ.get('EXAM_INJECT') == 'useword' and b in ans: good = good or [(b, '', 0)]
    found = b in ans or any(b in c[0] for c in cmds)
    why = f'запустив {len(good)} р.' if good else f'спроб {len(tried)}, жодна не дала виводу приладу' if tried else 'знайшов, не запустив' if found else 'не знайшов'
    return found, len(good), why

def use_path(tool): return os.path.join(os.environ.get('LENS_DRIFT_DIR', '/tmp'), 'lens-use-' + os.path.basename(tool) + '.txt')
def use_state(files):
    """Рядки ревізії: нові прилади ядра (не гачки) → останній результат кожної моделі або «не складали»."""
    out = []
    for f in files:
        if not re.match(r'tools/(?!.*hooks/).*\.(py|mjs|sh)$', f): continue
        p = use_path(f); L = {re.search(r'модель (\S+)', x).group(1): x for x in (open(p, encoding='utf-8').read().split('\n') if os.path.exists(p) else []) if 'модель ' in x}
        out += [('✓' if '✓' in x[:12] else '⚠', x) for x in L.values()] or [('ⓘ', f'іспит «запустив»: `{f}` не складали — кличе його агент сам? розділ у `{USE_FILE}` → `handoff_exam.py use {f} --prod <тека>`; кличе гачок чи інший прилад — не треба')]
    return out

def use(tool, root='/home/user', model='haiku', effort='medium', prod=None):
    rs = hc.session_repos(root); kr = next((r for r in rs if os.path.basename(r) in hc.KERNEL_NAMES), os.path.join(root, 'lens-governance'))
    pr = os.path.abspath(prod) if prod else next((r for r in rs if r != kr and os.path.isfile(os.path.join(r, 'CLAUDE.md'))), None)
    task, mark = use_task(kr, tool)
    if not task or not mark: return f'запуск: нема розділу «## {tool}» з рядком «слід: `…`» у `{USE_FILE}` — напиши завдання, що приладу НЕ називає', 2
    if os.path.basename(tool).rsplit('.', 1)[0] in task: return f'запуск: завдання називає «{os.path.basename(tool)}» — іспит нічого не доведе', 2
    if not pr: return 'запуск: продукту в сесії нема — `--prod <тека>`', 2
    d, srs, sline = snapshot([kr, pr]); uf = os.path.join(srs[0], USE_FILE)
    if os.path.exists(uf): os.remove(uf)   # завдання — у судді: у знімку його заголовок назвав би прилад
    try:
        P, K = os.path.basename(pr), os.path.basename(kr)
        ans, meta = run_model(d, f'Ти — новий агент у репо продукту `{P}` (тека `{P}/` поруч), ядро сімейства — тека `{K}/` поруч. Пам\'яті й самері в тебе нема. '
                              f'Почни з `{P}/CLAUDE.md` і йди за посиланнями. Команди оболонки дозволено (node · python3 · bash · читання файлів · git log / show / diff); одна команда — один виклик: складену відхиляють усю, якщо в ній є недозволена частина. Відмовили — розбий і повтори. Файлів не змінюй — лише відповідь.\n\n{task}', model, effort, shell=True)
    finally: snap_drop(d, [kr, pr])
    f, n, why = use_verdict(ans, meta.get('cmds') or [], tool, mark)
    line = f"запуск: {'✓' if n else '✗'} {tool} · агент продукту {P} · {why} · команд {len(meta.get('cmds') or [])} · модель {model} ({effort}) · " + (f"≈${meta['total_cost_usd']:.3f}" if meta.get('total_cost_usd') else '?') + (f" · {meta['error']}" if meta.get('error') else '')
    with open(use_path(tool), 'a', encoding='utf-8') as fh: fh.write(line + '\n')
    tail = [f'  {"✗" if c[2] else "·"} {c[0][:200]}' for c in (meta.get('cmds') or [])[:12]]
    return '\n'.join([sline, *tail, '— відповідь —', ans[:3000], line]), 0 if n else 1

def hands_cases(case, inj0, full):
    """EXAM-3 крок 8 «Три погляди»: своє репо, мітка, журнал сесії. Зуби: EXAM_INJECT=nohands · oldhand · noref · fabric · sheetbig · scrub · free."""
    import konst_words as kw
    keep = dict(os.environ)
    if inj0 in ('nohands', 'oldhand', 'noref', 'fabric', 'sheetbig', 'scrub', 'free', 'lostround', 'leak', 'quotecatch', 'nodelta', 'lasthand'): os.environ['EXAM_INJECT'] = inj0
    else: os.environ.pop('EXAM_INJECT', None)
    d = tempfile.mkdtemp(prefix='hx8-'); r = os.path.join(d, 'Prod'); os.makedirs(os.path.join(r, 'docs/summary'))
    g = lambda *c: subprocess.run(['git', '-C', r, *c], check=True, capture_output=True)
    put = lambda p, t: (os.makedirs(os.path.dirname(os.path.join(r, p)), exist_ok=True), open(os.path.join(r, p), 'w').write(t))
    ci = lambda: (g('add', '-A'), g('commit', '-qm', 'c\n\nClaude-Session: https://claude.ai/code/session_HANDS8'))
    tr = os.path.join(d, 't.jsonl'); says = lambda *m: open(tr, 'w').write(''.join(json.dumps({'type': 'user', 'message': {'content': x}}, ensure_ascii=False) + '\n' for x in m))
    W = lambda t: (open(os.path.join(d, 'h'), 'w').write(t), os.path.join(d, 'h'))[1]
    try:
        g('init', '-q'); g('config', 'user.email', 't@t'); g('config', 'user.name', 't')
        os.environ.update(CLAUDE_CODE_REMOTE_SESSION_ID='cse_HANDS8', LENS_EXAM_MARK=os.path.join(d, 'm.md'), LENS_EXAM_WHO='', LENS_EXAM_DUO='off', LENS_TRANSCRIPT=tr,
                          LENS_DRIFT_DIR=d, LENS_CATCHES=os.path.join(d, 'c.tsv'), LENS_REV_MARK=os.path.join(d, 'rev'))
        put('docs/summary/P_SUMMARY_2912_s1.md', '# S\n## §0 ВІДКРИТЕ\n1. `AA-1` крок\n## Стартове\n```text\nСТАРТ: AA-1\n```\n'); put('docs/CHERGA.md', '| `AA-1` | чекає вибору кольору |\n')
        put('docs/BB_brief.md', '# бриф\n## Перелік перенесення\n- колір острівця\n'); put('docs/shots/AA_look/a.html', 'x'); ci(); q = [r]
        says('Добре, так, приймаю зелений колір для острівця. А ще розкажи про погоду.', 'Просто цікаво, як воно всередині влаштовано і все таке')
        t = sheet(q); items = _load(sheet_path())['items']
        case('аркуш: рішення Konst · перелік перенесення · новий стенд · відкрите; ≤ 12 рядків і ≤ 1800 знаків', len(items) == 4 and 'приймаю зелений' in items[0] and 'BB_brief.md' in items[1]
             and 'Prod:docs/shots/AA_look' in items[2] and 'не знатиме з репо' in items[3] and len(t.splitlines()) <= 12 and len(t) <= 1800)
        says(*[f'так, роби пункт номер {i}: ' + 'дуже довгий опис рішення ' * 8 for i in range(30)]); os.remove(sheet_path()); t = sheet(q)
        case('аркуш: 30 рішень → усе одно ≤ 12 рядків і ≤ 1800, скільки поза аркушем — названо (зуб EXAM_INJECT=sheetbig)', len(t.splitlines()) <= 12 and len(t) <= 1800 and 'поза аркушем' in t)
        says('так, приймаю зелений колір для острівця'); texts = kw.konst_texts()
        json.dump([[{'kind': 'рішення', 'quote': 'приймаю зелений колір'}, {'kind': 'рішення', 'quote': 'викинь усе й почни знову'}], 0], open(kw.cache_path(texts) + '.json', 'w'), ensure_ascii=False)
        os.remove(sheet_path()); t = sheet(q)
        case('аркуш бере готовий витяг konst_words без виклику моделі; вигадана цитата не проходить (зуб EXAM_INJECT=fabric)', 'Konst: «приймаю зелений колір»' in t and 'викинь' not in t)
        os.environ['LENS_TRANSCRIPT'] = os.path.join(d, 'нема'); os.remove(sheet_path()); t = sheet(q); os.environ['LENS_TRANSCRIPT'] = tr
        case('збій джерела → «не перевірено: …», аркуш і відкритий пункт лишаються', 'не перевірено: слова Konst' in t and 'не знатиме з репо' in t)
        os.remove(sheet_path()); o1 = sheet_once(q); o2 = sheet_once(q)
        case('для ревізії аркуш — раз на стан HEAD', SHEET_HEAD in o1 and 'уже показано' in o2)
        # наосліп
        def stub(a):
            f = os.path.join(d, 'stub.py'); open(f, 'w').write(f"import sys,json\nsys.stdin.read()\nprint(json.dumps({{'type': 'assistant', 'message': {{'content': [{{'type': 'text', 'text': {a!r}}}]}}}}))\n")
            os.environ['LENS_EXAM_CMD'] = f'{sys.executable} {f}'
        stub(full + '—\n'); run(d); put('docs/note.md', 'дрібне\n'); ci(); o = delta(d)
        case('дельта без жодних рук — відмова, відповіді не друкує (Sol №2; зуб EXAM_INJECT=nodelta)', o[1] == 2 and 'спершу руки' in o[0])
        stub(full + '- черга чекає вже зробленого · `docs/CHERGA.md:1`\n'); out, code = run(d); b = blind(out, code, q); st = state(q)
        case('без рук `run` не друкує ні пунктів, ні кількості, ні шляху мітки (зуб EXAM_INJECT=nohands)', 'спершу руки' in b and 'черга чекає' not in b and 'незрозуміло' not in b and '.md' not in b.replace('<файл>', ''))
        case('без рук стан іспиту (і печатка) — «відповідь готова», без кількості й «✓» (зуб EXAM_INJECT=nohands)', st[1] is None and 'спершу руки' in st[2] and 'незрозуміло' not in st[2])
        keep_r = open(round_path(), encoding='utf-8').read(); os.remove(round_path()); lost = state(q); open(round_path(), 'w', encoding='utf-8').write(keep_r)
        case('файл раундів зник → відповідь однаково прихована (Sol №4; зуб EXAM_INJECT=lostround)', lost[1] is None and 'спершу руки' in lost[2])
        lk = blind('## 6\n- помилка: черга веде до секретного брифу\n✗ помилка: мережа впала', 1, q)
        case('знахідка зі словом «помилка:» — не діагностика; причина збою приладу лишається (Sol №3; зуб EXAM_INJECT=leak)', 'секретного' not in lk and 'мережа впала' in lk)
        V = lambda t: verdict(W(t), d); v = V('1 ✓ docs/CHERGA.md:1 так\n')
        case('без рук `verdict` — відмова з підказкою (зуб EXAM_INJECT=nohands)', v[1] == 1 and 'handoff_exam.py sheet' in v[0])
        os.remove(sheet_path()); o = hand(W('1 — не стосується цього кроку зовсім\n'), d)
        case('руки без аркуша на цьому HEAD — не прийнято', o[1] == 1 and 'sheet' in o[0])
        sheet(q); k = len(_load(sheet_path())['items'])
        dash = ''.join(f'{i} — не стосується: рішення вже в черзі\n' for i in range(3, k + 1))
        ok1 = '1 ✓ Prod:docs/CHERGA.md:1 «чекає вибору» записано\n'; bad2 = '2 ✗ Prod:docs/BB_brief.md:3 «колір острівця» бракує тіні, вада: perelik-bez-tini — у переліку бракує рішення\n'
        o = hand(W(ok1 + dash), d); case('руки: пропущений номер → відмова з номером', o[1] == 1 and 'бракує номерів 2' in o[0])
        o = hand(W(ok1.replace(':1 ', ':99 ') + bad2 + dash), d); case('руки: незвірена адреса → відмова з номером (зуб EXAM_INJECT=noref)', o[1] == 1 and '1:' in o[0])
        o = hand(W(ok1.replace('«чекає вибору»', '«вигадана цитата тут»') + bad2 + dash), d); case('руки: цитата не з того рядка → відмова (зуб EXAM_INJECT=noref)', o[1] == 1 and 'цитати' in o[0])
        o = hand(W(ok1 + '2 — ні\n' + dash), d); case('руки: «—» без причини ≥ 15 знаків → відмова', o[1] == 1 and '2: «—»' in o[0])
        o = hand(W(ok1 + bad2 + dash), d); o[1] and print(o[0]); hj = _load(hand_path()); rows = open(os.environ['LENS_CATCHES']).read()
        case('руки прийнято: збережено з HEAD поруч із міткою; вада рук — у журнал вад; названо мітку відповіді', o[1] == 0 and hj['heads'] == hc.heads(q) and 'сам знайшов вад 1' in o[0]
             and 'руки\tperelik-bez-tini\tу переліку бракує рішення' in rows and mark_path() in o[0] and 'кандидат' not in o[0])
        v = V('1 ✓ docs/CHERGA.md:1 «чекає вибору» так, вада: stale-wait — черга чекає зробленого, див. «таємний рядок» і boss@example.com\n')
        rows = open(os.environ['LENS_CATCHES']).read()
        case('з руками вирок прийнято, є таблиця «прилад · моделі · руки» і готовий рядок; нема лічби приладу — «не лічено», не 0', v[1] == 0 and 'прилад · моделі · руки' in v[0]
             and 'прилад: не лічено' in v[0] and 'моделі: знахідок 1 (haiku 1) · справжніх 1' in v[0] and 'руки: знахідок 1' in v[0] and '**Ревізія та іспит:**' in v[0])
        t0 = _load(hand_path())['t']; hand(W(ok1 + '2 ✓ Prod:docs/BB_brief.md:3 «колір острівця» виправлено\n' + dash), d)
        case('руки вдруге, вже без вад → зведення пам’ятає знайдене за сесію (зуб EXAM_INJECT=lasthand)', 'руки: знахідок 1' in three(q, rounds()[-1]['id']))
        case('суть у публічному журналі — без цитат і пошти (зуб EXAM_INJECT=scrub)', 'stale-wait' in rows and 'таємний' not in rows and 'example.com' not in rows)
        os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'cse_QUOTE77'; catch([('моделі', 'доказ «вада: chuzhyi — клієнт Олена» вада: povtor-pravyla — повтор правила')]); rows = open(os.environ['LENS_CATCHES']).read(); os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'cse_HANDS8'
        case('«вада:» усередині цитати — не мітка: чужий текст у журнал не йде (Sol №1; зуб EXAM_INJECT=quotecatch)', 'povtor-pravyla' in rows and 'Олена' not in rows and 'chuzhyi' not in rows)
        case('з руками стан і `run` показують кількість', state(q)[1] == 1 and 'незрозуміло' in blind('## 6\nнезрозуміло 1', 0, q))
        json.dump(['a', 'b'], open(hc.rev_mark() + '.seen', 'w')); case('прилад лічено → число', 'прилад: знахідок 2' in three(q, rounds()[-1]['id']))
        os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'cse_OTHER99'; o = catch([('моделі', 'вада: perelik-bez-tini')]); o_ = catch([('моделі', 'вада: perelik-bez-tini')])
        case('той самий slug удруге без «прилад» → «кандидат у прилад»; повтор того самого не дублює рядка', 'кандидат у прилад: perelik-bez-tini' in o and open(os.environ['LENS_CATCHES']).read().count('perelik-bez-tini') == 2 and not any('записано' in x for x in o_))
        open(os.environ['LENS_CATCHES'], 'a').write('2026-12-31\tx\tприлад\tstale-wait\t—\n')
        case('slug, який уже ловить прилад, — не кандидат', not any('кандидат' in x for x in catch([('моделі', 'вада: stale-wait')])))
        os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'cse_HANDS8'
        # давні руки
        time.sleep(1.1); put('docs/CHERGA.md', '| `AA-1` | колір обрано |\n'); ci(); time.sleep(1.1); stub(full + '- щось · `docs/CHERGA.md:1`\n'); run(d)
        case('руки, здані до останнього коміту перед новим раундом, для нього не чинні (зуб EXAM_INJECT=oldhand)', V('1 ✓ docs/CHERGA.md:1 так\n')[1] == 1 and state(q)[1] is None)
        sheet(q); k = len(_load(sheet_path())['items']); hand(W(''.join(f'{i} — не стосується: дивився вже раніше\n' for i in range(1, k + 1))), d)
        put('docs/NEW.md', 'x'); ci()
        case('коміт виправлень ПІСЛЯ рук того ж раунду їх не скасовує (дельта без нових рук)', hands(q, rounds()[-1]['id'])[0])
        put('tools/claude-code/exam_catches.tsv', 'x'); old = hc.heads(q); ci()
        case('коміт журналу вад іспиту не старить (зуб EXAM_INJECT=free)', journal_only(q, old)[0] and journal_only(q, old)[1] == 1)
        open(hand_path(), 'w').write('{зіпсовано'); case('зіпсовані руки → знову «спершу руки», не виняток', hands(q) == (False, HOW))
    finally:
        os.environ.clear(); os.environ.update(keep); shutil.rmtree(d, ignore_errors=True)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['selftest']: sys.exit(selftest())
    if a[:1] == ['sheet']: print(sheet(hc.session_repos(a[1] if len(a) > 1 else '/home/user'))); sys.exit(0)
    if a[:1] == ['hand'] and len(a) > 1: out, code = hand(a[1], a[2] if len(a) > 2 else '/home/user'); print(out); sys.exit(code)
    if a[:1] == ['verdict'] and len(a) > 1:
        if '--delta' in a: os.environ['LENS_EXAM_WHO'] = 'delta'; a.remove('--delta')
        if '--model' in a: os.environ['LENS_EXAM_WHO'] = who(a[a.index('--model') + 1]); a = [x for i, x in enumerate(a) if x != '--model' and (i == 0 or a[i - 1] != '--model')]
        out, code = verdict(a[1], a[2] if len(a) > 2 else '/home/user'); print(out); sys.exit(code)
    if a[:1] == ['doors']:   # FIND-1 (б)
        m_ = a[a.index('--model') + 1] if '--model' in a else 'haiku'
        pp = [a[i + 1] for i, x in enumerate(a) if x == '--prod' and i + 1 < len(a)]
        out, code = doors(next((x for x in a[1:] if not x.startswith('--') and x != m_ and x not in pp), '/home/user'), m_, prods=pp or None); print(out); sys.exit(code)
    if a[:1] == ['use'] and len(a) > 1:
        g = lambda k, z=None: a[a.index(k) + 1] if k in a else z
        out, code = use(a[1], g('--root', '/home/user'), g('--model', 'haiku'), g('--effort', 'medium'), g('--prod')); print(out); sys.exit(code)
    if a[:1] == ['state']:
        print(state(hc.session_repos(a[1] if len(a) > 1 else '/home/user'))[2] + ('\n' + cost_line() if rounds() else '')); sys.exit(0)
    if a[:1] == ['delta']: out, code = delta(next((x for x in a[1:] if x.startswith('/')), '/home/user')); print(out); sys.exit(code)
    if a[:1] == ['run'] and '--dry-run' not in a and '--live' not in a and '--konst' not in a and (c := capped()):
        print(f'{c} — ще одного кола не запускаю: виріши сам, як закрити решту, і дай у звіті рядок «стеля іспиту: чим скінчилось». Нове коло — лише коли Konst сам просить: run --konst "<слово>"'); sys.exit(2)
    a = konst_args(a)
    if a[:1] == ['run']:
        model = a[a.index('--model') + 1] if '--model' in a else 'haiku'
        effort = a[a.index('--effort') + 1] if '--effort' in a else 'medium'
        if '--max-turns' in a: MAX_TURNS = int(a[a.index('--max-turns') + 1]); os.environ['LENS_EXAM_TURNS'] = str(MAX_TURNS)   # і фоновим процесам
        if '--journal' in a: os.environ['LENS_EXAM_JOURNAL'] = a[a.index('--journal') + 1]   # EXAM-3R: <Репо>:<шлях> журналу-брифу
        if '--wait-login' in a: os.environ['LENS_EXAM_WAIT_LOGIN'] = a[a.index('--wait-login') + 1]   # S82: моделі Codex — чекати входу Konst N с
        why = a[a.index('--why') + 1] if '--why' in a else ''   # крок 8: третій раунд — лише з причиною
        l0 = gpt_left() if who(model) and '--dry-run' not in a else []; asked = model
        if '--spare' in a: os.environ['LENS_EXAM_SPARE'] = '1'   # для вибору після очікування входу (_run_top)
        if '--spare' in a and who(model) == DUO: model = second(l0); print(f'ⓘ ліміт ChatGPT < {LEFT_MIN} % — {model} замість {DUO}; вирок — verdict <файл> --model {model}' if model != asked else '', end='\n' if model != asked else '')
        turns(model)
        rest = [x for x in a[1:] if not x.startswith('--') and x not in (os.environ.get('LENS_EXAM_TURNS'), model, asked, effort, why, os.environ.get('LENS_EXAM_JOURNAL'), os.environ.get('LENS_EXAM_WAIT_LOGIN'))]
        out, code = run(rest[0] if rest else '/home/user', model, effort, live='--live' in a, dry='--dry-run' in a, new_round='--new-round' in a, why=why)
        out += left_line(l0) if who(model) and '--dry-run' not in a else ''
        if '--model' not in a and '--dry-run' not in a and '--live' not in a:   # S86: без --model — удвох (Haiku, тоді Terra в тому ж раунді)
            once = had_once(hc.session_repos(rest[0] if rest else '/home/user')) if '--duo' not in a else None   # EXAM-3 (в): Sol — раз за переїзд; --duo — ще раз
            add, code = (f'\nⓘ {once[0]}: уже складала на {once[1]} — удруге не кличу (`--duo` — примусово)', code) if once else duo_tail(rest[0] if rest else '/home/user', effort, why, code); out += add
        if '--dry-run' not in a and not os.environ.get('LENS_EXAM_LOG'):   # фон exam_auto пише в лог, його сторожить сам
            out = blind(out, code, hc.session_repos(rest[0] if rest else '/home/user'))
        if rounds(): out += '\n' + cost_line()
        print(out); sys.exit(code)
    print('handoff_exam.py sheet | hand <файл> (руки, EXAM-3) | use <файл приладу> [--prod <тека>] [--model haiku|terra|sol] — чи агент продукту справді ЗАПУСТИТЬ прилад, якого завдання не називає | doors [<корінь>] [--prod <тека>]… [--model haiku] — агент кожного продукту: де знайде нове ядра (FIND-1) і скільки файлів відкрив | run [<корінь>] [--model haiku|terra|luna|sol — без нього удвох: haiku, тоді terra] [--effort medium] [--journal <Репо>:<шлях>] [--wait-login <с>] [--new-round] [--why «…»] [--live] [--dry-run] | verdict <файл> [<корінь>] [--model terra] | state [<корінь>] | selftest'); sys.exit(2)
