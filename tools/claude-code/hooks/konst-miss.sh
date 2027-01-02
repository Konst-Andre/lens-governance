#!/bin/bash
# живе доки: є журнал гачків і перевірок (tools/claude-code/hooks/HOOK_JOURNAL.md). Дім — lens-governance:tools/claude-code/hooks/ (HOOK-5, «так» Konst 10.10.2026).
# «Пропуски, знайдені Konst» — найсильніший сигнал для нових перевірок: вада, яку побачив Konst, а не гачок / ui_lint / гейт
# (detection engineering: «false negative» — те, що правило мало зловити, а не зловило). Konst 10.10: «це обов'язково треба рахувати».
# Подія UserPromptSubmit: у повідомленні Konst — слова-вказівки на ваду («не те», «прилипло», «не видно», «знову», «пропустив»…) →
# additionalContext: спершу виправлення з прогоном, рядок «пропуск Konst» у журналі — останнім, з хешем і зубом (AE S146; судить promise-guard.sh).
# Диспетчер логує спрацювання → handoff_check на переїзді вимагає вердикт. Похвала й розмова — тиша; хибне спрацювання — теж у журнал.
# Не вада (хибне ×4, журнал гачків 16–18.10.2026): слово всередині короткої НАЗВИ в «…» з великої літери («Увійти знову» — кнопка) і
# «не зламал…» (заперечення: «щоб це не зламало якість»); слово-вказівка саме в лапках («незрозуміло» — крок іспиту в стартовому, хибне EquipLens S39). Те саме слово поза назвою — будить, як раніше; перше повідомлення сесії не вимикається.
# Група «прийняття» (режим yes, ярлик konst-yes — В-372, AE S145; план — AE-Simulator:docs/summary/AE_SUMMARY_2026-11-13_s2.md §0.2 п. 7):
#   Konst приймає 💡 («так», «приймаю», «беремо», «згоден», «з підсиленням») — і лише коли останній звіт агента мав «💡 Пропоную» →
#   нагадування про чек-лист підсилення ①–⑦ (дім — tools/claude-code/CLAUDE_CODE.md «Практики» · «Прийнята 💡»). «як є» · «дослівно» ·
#   «без підсилення» — тиша. «так» — найчастіше слово: рахується лише першим словом речення й не «так само» / «Так що…» / «не так» / вставне «Так, я…» (QR CC-20).
#   Диспетчер кличе yes окремо й додає до будь-якого іншого гачка (прийняття і вказівка на ваду можуть бути в одному повідомленні).
#   Режим stop (подія Stop, EquipLens S45 25.11.2026 — Konst: «чи хтось слідкує… що ти дійсно виконуєш цей чек-лист?»; до того — лише нагадування,
#   Stop-суду не було): останнє повідомлення Konst — прийняття 💡 (той самий yes() на звіт перед ним), а у відповіді нема «Підсилення» → block один раз
#   на одне повідомлення Konst (позначка /tmp/lens-kmstop-<сесія>; stop_hook_active не годиться — першим міг блокувати memory-guard). Слово «Підсилення» — мінімум, що судить машина; повноту ①–⑦ — ні (не виміряти).
# Режим word (Konst 26.11, EquipLens S47): слово Konst → прилад, про який нагадати сам (таблиця WORDS; раз на сесію на слово).
# Зуби: bash konst-miss.sh selftest — 18 випадків пропусків (KM_INJECT=start — цитати стартового не прибирає → 1 ✗) + 25 прийняття (один — на файлі розмови; KM_INJECT=noidea — сито «голе так + відмова / питання» вимкнено → 5 ✗, SYN-1 09.12) + 5 суду Stop + 16 слів (разом — selftest_counts.json).
mode="${1:-run}"
[ "$mode" = selftest ] && HOOK_IN="{}" || HOOK_IN="$(cat)"
export HOOK_IN LENS_HOOKS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"   # signs.py — спільні ознаки (SYN-1 т7 · т9)
python3 - "$mode" <<'PY'
import json, os, re, sys
sys.path.insert(0, os.environ['LENS_HOOKS_DIR']); import signs   # 💡 — одна ознака (SYN-1 т7, 09.12.2026)
CUE = re.compile(r"(?<![\w'’])(не те|не так|чому (ти )?не|знову|ти пропустив\w*|пропустив|не помітив|не побачив|проігнорув\w*|перекіс\w*|перекошен\w*|прилип\w*|обріза\w*|обрізан\w*|погано видно|не видно|ледь (видно|помітн\w*)|губиться|з'їха\w*|з’їха\w*|стрибає|технічн\w+ текст|незрозуміл\w*|не працює|зламал\w*)(?![\w'’])", re.I)
CALM = re.compile(r"(?<![\w'’])(працює кайф|все працює|подобається|супер|чудов\w*)(?![\w'’])", re.I)

YES = re.compile(r"(?<![\w'’])(приймаю|прийнято|беремо|згоден(?![^.,!?\n]{0,40}\?)|згодна(?![^.,!?\n]{0,40}\?)|погоджую|з підсиленням|підсиль|підсили)(?![\w'’])|(?:^|[.!?\n]\s*)так(?![\w'’])(?!\s+само)(?![^\S\n]+що(?![\w'’]))(?!\s*,\s*(?:я|ми|ось|от|значить|отже|дивись|слухай|ну|зараз|стоп|щодо|стосовно|чудов\w*|добре|гарн\w*|супер|клас\w*|дякую|молодець|круто)(?![\w'’]))", re.I)   # REV-7 Г4 (S62): «Так, чудова робота» — оцінка, не згода   # QR CC-20: «Так, я…» — вставне, не згода
ASIS = re.compile(r"(?<![\w'’])(як є|дослівно|без підсилення)(?![\w'’])", re.I)
NOIDEA = re.compile(r"(?<![\w'’])(не треба|не потрібн\w*|не варто|хай (?:за)?лиш\w*|відкида\w*|не приймаю|не беремо)(?![\w'’])", re.I)   # SYN-1 звірка 09.12: голе «Так» + відмова / питання про 💡 — не прийняття (хибні 06.12 S63 · 07.12 PRO15-1 ×4)
QNOIDEA = re.compile(r"(?<![\w'’])(?:за)?питання(?![\w'’])[^\n]*\?|(?<![\w'’])чи\s[^?\n]{0,80}(?:пропозиц\w*|💡|записан\w*)[^?\n]*\?", re.I)   # питання — лише з «?» (аудит sonnet 09.12: «Питання по Д3 — потім» — не відмова)
SERVICE = re.compile(r"\s*(Stop hook feedback|<system-reminder>|<command-|<local-command|<task-notification>|\[SYSTEM NOTIFICATION|<agent-message|Another Claude session sent|This session is being continued from a previous conversation)")   # EquipLens S68 (09.12.2026, хибне): сповіщення фонової задачі — не слово Konst («ICON-1» з виводу env_check дав нагадування про іконку)
REMIND = re.compile(r"</?system-reminder[^>]*>")
def service(txt):
    """Не слово Konst: службове або звіт субагента, хай і загорнутий у <system-reminder id=…> (хибне ×3, Світло УЗ S4, 24.12.2026)."""
    rest = re.sub(r"<system-reminder[^>]*>.*?</system-reminder[^>]*>", "", txt, flags=re.S)
    return not REMIND.sub("", rest).strip() or bool(SERVICE.match(REMIND.sub("", rest)))

def last_report(path, tail=4_000_000):
    """Текст останньої відповіді агента (між двома повідомленнями людини) — з хвоста розмови: журнал може мати 10+ МБ."""
    try:
        with open(os.path.expanduser(path), 'rb') as f:
            f.seek(0, 2); n = f.tell(); f.seek(max(0, n - tail)); raw = f.read().decode('utf-8', 'ignore')
    except Exception: return ''
    cur, last = [], ''
    for ln in raw.splitlines():
        try: e = json.loads(ln)
        except Exception: continue
        m = e.get('message') or {}; role = m.get('role') or e.get('type'); c = m.get('content')
        txt = c if isinstance(c, str) else ' '.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text') if isinstance(c, list) else ''
        if role == 'user' and txt and not e.get('isMeta') and not service(txt):   # відгук гачка Stop — не межа звіту (S145: різав звіт з 💡 навпіл)
            if cur: last = '\n'.join(cur); cur = []
        elif role == 'assistant' and isinstance(c, list):
            cur += [x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text']
    return '\n'.join(cur) if cur else last

def turn(path, tail=4_000_000):
    """(останнє справжнє повідомлення Konst, звіт агента перед ним) — для суду Stop."""
    try:
        with open(os.path.expanduser(path), 'rb') as f:
            f.seek(0, 2); n = f.tell(); f.seek(max(0, n - tail)); raw = f.read().decode('utf-8', 'ignore')
    except Exception: return '', ''
    prompt, prev, cur = '', '', []
    for ln in raw.splitlines():
        try: e = json.loads(ln)
        except Exception: continue
        m = e.get('message') or {}; role = m.get('role') or e.get('type'); c = m.get('content')
        txt = c if isinstance(c, str) else ' '.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text') if isinstance(c, list) else ''
        if role == 'user' and txt and not e.get('isMeta') and not service(txt): prompt, prev, cur = txt, '\n'.join(cur), []
        elif role == 'assistant' and isinstance(c, list): cur += [x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text']
    return prompt, prev, '\n'.join(cur)

DONE = re.compile(r"Підсилення|konst-yes[^\n]{0,40}хибне", re.I)
SAID = re.compile(r"Підсилення(?: цього ходу)?\W{0,6}(?:було|:)|konst-yes[^\n]{0,40}хибне", re.I)   # у попередніх звітах того самого ходу — лише сам блок, не слово мимохідь (хибне, Світло УЗ S32: блок був у першому звіті, далі ще один Stop)

def stop(d, tr=None):
    p, prev, said = turn(d.get('transcript_path') or '') if tr is None else (*tr, '')[:3]
    if not p or not accept({'prompt': p}, prev) or DONE.search(d.get('last_assistant_message') or '') or SAID.search(said): return None
    import hashlib   # раз на повідомлення Konst: stop_hook_active не годиться — першим міг блокувати інший гачок Stop (memory-guard), і тоді суд мовчав би
    mk = os.path.join(os.environ.get('LENS_MARK_DIR') or '/tmp', f"lens-kmstop-{d.get('session_id') or 'nosession'}")
    h = hashlib.sha1(p.encode()).hexdigest()[:12]
    try:
        if open(mk).read().strip() == h: return None
    except Exception: pass
    try: open(mk, 'w').write(h)
    except Exception: pass
    return ("Konst прийняв 💡, а у звіті нема блоку «Підсилення: було → стало» (чек-лист ①–⑦, tools/claude-code/CLAUDE_CODE.md «Практики» · «Прийнята 💡»). "
            "Пройди чек-лист і допиши блок; дрібний оборотний крок — одним рядком «Підсилення: …»; це не прийняття 💡 — рядок «konst-yes … хибне» в журналі гачків.")

RCP = ("рецепт (RECIPE-1, Konst 22.12.2026): чи стане це в пригоді ще десь — назви другий продукт і екран, умови, доказ. Спершу звір, чи нема схожого: "
       "з кореня ядра `python3 tools/claude-code/cookbook_check.py find \"що на екрані: фраза\"` (≈ 5 с; не йде — греп по kernel/cookbook/Lens_cookbook_INDEX.md §2); є — пропонуй доповнити його, не новий. У «💡» — рядок «Рецепт: … · схожі: … · доповнюю / окремий, бо …», "
       "не більше одного за крок; без вироку пристрою — в kernel/cookbook/Lens_cookbook_delta_running.md. Другого місця не назвав — не рецепт, мовчи.")
LIKE = re.compile(r"(?<![\w'’])(подобається|кайф\w*|супер|чудов\w*|круто|крут[аеий]|виглядає (?:добре|гарно|класно))(?![\w'’])", re.I)
UIW = re.compile(r"(?<![\w'’])(щит\w*|шіт\w*|екран\w*|кнопк\w*|картк\w*|плитк\w*|анімац\w*|іконк\w*|вигляд\w*)(?![\w'’])", re.I)
def like(p, r):
    """Konst хвалить крок з інтерфейсом (не 💡) → одне питання про рецепт. «не подобається» і похвала процесу («мерч зробив») — тиша."""
    if os.environ.get('KM_INJECT') == 'nolike' or service(p) or CUE.search(p): return None
    m = LIKE.search(p)
    if not m or re.search(r"(?<![\w'’])не\s+$", p[:m.start()], re.I) or not UIW.search(p) or not UIW.search(r or ''): return None
    return "Konst прийняв вигляд — " + RCP
def yes(d, rep=None):
    p = d.get('prompt') or ''
    a = accept(d, rep)
    return a or like(p, (last_report(d.get('transcript_path') or '') if rep is None else rep) if LIKE.search(p) else '')
def accept(d, rep=None):
    p = d.get('prompt') or ''
    if service(p) or not YES.search(p) or ASIS.search(p): return None   # KYES-1: переказ після стиснення — не слово Konst
    if os.environ.get('KM_INJECT') != 'noidea' and not any(m.group(1) and not re.search(r"(?<![\w'’])не\s+$", p[:m.start()], re.I) for m in YES.finditer(p)) and (NOIDEA.search(p) or QNOIDEA.search(p)): return None   # лише голе «так» + відмова / питання; «не приймаю» — відмова, не явне прийняття (аудит sonnet 09.12)
    r = last_report(d.get('transcript_path') or '') if rep is None else rep
    if not signs.idea(r): return None   # SYN-1 т7: «нового … нема» — не 💡 (раніше — тут «ідея», у handoff-remind «ні»)
    return ("Konst приймає 💡 — спершу підсилення за чек-листом (tools/claude-code/CLAUDE_CODE.md «Практики» · «Прийнята 💡», ядро): "
            "① суть — яку причину лікує, не симптом? ② сильніше в межах — структура (один дім, злити з наявним) · техніка (простіше · дешевше · надійніше) · "
            "контекст (знадобиться іншим → ядро) ③ світ — за профілем ЦИКЛ п.4 (два проходи, рядок «світ ⟂ план») ④ премортем — «через місяць шкодуємо — чому?», "
            "дірка → латка або прийнятий ризик ⑤ ціна — ліміти заміром, ручні дії Konst, зворотність ⑥ вирок — роблю / звужую / відкидаю з причиною "
            "⑦ у звіті блок «Підсилення: було → стало» + дірки й латки (нічого — що перевірив) ⑧ сторож, гейт чи прилад-суддя — до коміту: програти на справжніх "
            "минулих випадках · підкинути помилку (зуб) · друга думка (xreview.py run). Другий погляд (профіль ЦИКЛ п. 3) — не дублювати. "
            "⑨ " + RCP + " "
            "Дрібний оборотний крок — одним рядком. Хибне (це не прийняття 💡) — рядком «konst-yes … хибне» в журналі гачків.")

NAME = re.compile(r"«[A-ZА-ЯІЇЄҐ][^«»\n]{0,38}»")   # назва кнопки / екрана в лапках: «Увійти знову», «Оновити сайт»
TERM = re.compile(r"«\s*" + CUE.pattern + r"\s*»", re.I)   # слово-вказівка САМЕ в лапках — термін процедури («незрозуміло» іспиту в стартовому, EquipLens S39), не скарга

STEP = re.compile(r"(?<![\w'’])незрозуміл\w*\s*[—–-]\s*виправ\w*", re.I)
# EquipLens S68 (09.12.2026, хибне): стартове повідомлення сесії — копія §6 самері; слово-вказівка в «…» там — цитата вже записаного вироку
#   («зламали існуючі функції» — вирок S67 р.15), не нова скарга. Лише в стартовому (ознака START): цитати «…» до 300 знаків — геть. Зуб: KM_INJECT=start.
START = re.compile(r"нова сесія Konst\.\s*Самері цієї сесії", re.I)
CITE = re.compile(r"«[^«»\n]{0,300}»")   # крок іспиту без лапок: «(3) незрозуміле — виправити…» (хибне EquipLens S40) — інструкція процедури, не скарга

def run(d):
    p = d.get('prompt') or ''
    if service(p) and os.environ.get('KM_INJECT') != 'svc': return None   # «не те» в команді фонової задачі — не слово Konst (хибне QR CC-34, 25.12.2026; word і yes це вже мали)
    if START.search(p) and os.environ.get('KM_INJECT') != 'start': p = CITE.sub('«»', p)
    p = STEP.sub('', TERM.sub('«»', NAME.sub('«»', p)))
    hits = sorted({m.group(1).lower() for m in CUE.finditer(p)
                   if not (m.group(1).lower().startswith('зламал') and re.search(r"(?<![\w'’])не\s+$", p[:m.start()]))
                   # Світло УЗ S9: «щось помітиш, те, що я не помітив» — Konst про себе, не скарга на агента
                   and not (m.group(1).lower()=='не помітив' and re.search(r"(?<![\w'’])я\s+(ще\s+)?$", p[:m.start()], re.I))
                   # AE S102: «текст — лише те, чого не видно з форми» — опис правила (підрядне «чого / що … не видно»), не скарга на ваду
                   and not (m.group(1).lower().endswith('видно') and re.search(r"(?<![\w'’])(чого|що|якого|якої|яких|яке|які)\s+$", p[:m.start()], re.I))})
    if not hits or (CALM.search(p) and len(hits) < 2): return None
    return ("Схоже, Konst вказує на ваду («" + "», «".join(hits[:4]) + "»). Якщо це вада, яку не спіймали гачки / ui_lint / гейт, — СПЕРШУ виправ "
            "і покажи прогоном (нова перевірка з тестом або пункт чек-листа очей, якщо машинно не виміряти); рядок «пропуск Konst» у журналі гачків "
            "(tools/claude-code/hooks/HOOK_JOURNAL.md §1) — ОСТАННІМ: що пропустили · чому машина не бачила · рішення з хешем коміту виправлення й зубом. "
            "Не встигаєш — «НЕ ЗРОБЛЕНО: чому · коли» в рядку і «не зроблено: …» першими рядками звіту; запис — не дія, звітувати ним не можна "
            "(сторож promise-guard, Konst S146). Не вада (розмова) — одним рядком «хибне» в журналі.")

WORDS = [   # слово Konst → прилад, про який агент мусить нагадати сам (режим word; раз на сесію на слово — не шум). Konst 26.11 (EquipLens S47):
    # «скажу „іконка“ — нагадай: у нас є інструмент… головне — що вміє будувати скляну іконку iOS 26/27, а не фон». Новий рядок — тут і в selftest.
    ('icon', re.compile(r"(?<![\w'’])(іконк\w*|значок|значк\w*|icons?|фавікон\w*|favicon)(?![\w'’])", re.I),
     "Konst говорить про іконку / значок. Нагадай сам про прилад lens-governance:tools/claude-code/pwa_icon.py і запропонуй, як робити — "
     "манеру (look: glass-1 · glass-2026) обирає Konst — покажи аркуш обох; правило й подробиці: lens-governance:kernel/cookbook/Lens_cookbook_INDEX.md, рядок «зробимо іконку» (A75); проби — примірка в shots/ продукту."),
    # Konst 10.12.2026 (сесія без репо session_01NZGxE3FLYf): іспит haiku на «прогрій на 6» — агент не знав правила й не шукав. Наказова форма або «прогрів … вікна»; «прогрів скла» (A130) — ні.
    ('warm', re.compile(r"(?<![\w'’])(прогрій\w*|розігрій\w*)(?![\w'’])|(?<![\w'’])(прогр[іи]|розігр[іи])\w*\s+(?:\S+\s+)?(вікн|ліміт)\w*|(?<![\w'’])пінг\w*\s+(?:\S+\s+)?вікн\w*", re.I),
     "Схоже, Konst просить прогріти вікно ліміту 5 год. Команда (= «так» на одноразовий пінг) — лише на початку повідомлення чи окремим рядком; "
     "розмова про прогрів — ні, сумнів → одне питання. Правило — lens-governance:tools/claude-code/CLAUDE_CODE.md «Сесія і ліміти» → «Вікно ліміту» (5) "
     "«Прогрів вікна» (греп «Прогрів вікна»): resetsAt (list_events) → create_trigger у середовищі Window-Ping (скид або названий київський час + 3 хв) "
     "→ update_trigger model haiku → звіт рядком «пінг HH:MM → вікно до HH:MM»."),
]
ICON_UI = re.compile(r"\s+(?:\S+\s+)?(таб\w*|чіп\w*|пункт\w*|острів\w*|кнопк\w*|меню|панел\w*|капсул\w*|лінз\w*)", re.I)   # значок + (≤ 1 слово) + елемент інтерфейсу
ICON_HOW = re.compile(r"(?:(як (?:в|у)станов\w*|(?:інструкц|підказк|крок)\w*)\s+(?:\S+\s+){0,3}|\b(?:натис\w*|тисн\w*|тапа\w*)\s+(?:на\s+)?|(?<![\w'’])(?:з|зі|із)\s+(?:(?:стар|нов)(?:ої|их)\s+(?:(?:та|і|й|чи|або)\s+)?){1,2})$", re.I)   # «інструкція, як встановити іконку» — про встановлення PWA, не про вигляд іконки (хибне, Світло УЗ S14, 27.12.2026); «запис зі старої та нової іконки» — звідки відкрито застосунок (хибне, Світло УЗ S31, 01.01.2027)
ICON_APP = re.compile(r"застосунк\w*|додому|home\s*screen|pwa|apple-touch|фавікон|favicon|\bapp\b", re.I)

def word(d):
    p = d.get('prompt') or ''
    if service(p): return None
    md = os.environ.get('LENS_MARK_DIR', '/tmp'); sid = re.sub(r'\W', '', str(d.get('session_id') or 'x'))[:40]
    out = []
    for key, rx, msg in WORDS:
        if not rx.search(p): continue
        if key == 'icon' and not ICON_APP.search(p) and all(ICON_UI.match(p[m.end():]) for m in rx.finditer(p)): continue   # «значки табів» — елемент інтерфейсу, не іконка застосунку (хибне EquipLens S63)
        if key == 'icon' and all(ICON_HOW.search(p[:m.start()]) for m in rx.finditer(p)): continue
        mk = os.path.join(md, f'lens-kmword-{sid}-{key}')
        if key != 'warm' and os.path.exists(mk) and os.environ.get('KM_INJECT') != 'word': continue   # «прогрій» — повторна команда (раз на вікно 5 год), не раз на сесію (аудит 10.12 №7)
        open(mk, 'w').close(); out.append(msg)
    return '\n\n'.join(out) or None

def selftest():
    cases = [('«капсула прилипла до краю» → нагадування', 'подивись, капсула прилипла до краю картки', True),
             ('«знову технічний текст» → нагадування', 'знову технічний текст у кнопці', True),
             ('сповіщення фонової задачі з «не те» в команді → тиша (хибне QR CC-34; зуб KM_INJECT=svc)', '[SYSTEM NOTIFICATION - NOT USER INPUT]\n<task-notification>\n<summary>rep("не те саме — ✗")</summary>', False),
             ('похвала → тиша', 'Адмінку оновив, працює кайф, дякую', False),
             ('звичайне доручення → тиша', 'роби 2.2, делегую', False),
             ('«не видно» навіть з похвалою, але дві вказівки → нагадування', 'супер, але іконку не видно і текст обрізаний', True),
             ('назва кнопки «Увійти знову» у стартовому → тиша', 'Далі: QRL-15 К2, «Увійти знову», документація', False),
             ('та сама кнопка, але «знову» поза назвою → нагадування', 'кнопка «Увійти знову» знову не працює', True),
             ('«щоб це не зламало якість» → тиша', 'виправ так, щоб це не зламало якість роботи, а підсилило', False),
             ('«все зламалось» → нагадування', 'після оновлення все зламалось', True),
             ('цитата з малої літери — не назва → нагадування', 'ти написав «знову технічний текст», а так не можна', True),
             ('Konst про себе: «те, що я не помітив» → тиша', 'можеш оцінити відео та, можливо, щось помітиш, те, що я не помітив', False),
             ('«ти не помітив» → нагадування', 'ти не помітив, що кнопка зникла', True),
             ('правило «чого не видно з форми» → тиша', 'текст — лише те, чого не видно з форми; пояснене раз не повторюється', False),
             ('«а кнопку не видно» поруч із правилом → нагадування', 'текст — лише те, чого не видно з форми, а кнопку «Нова» не видно', True),
             ('термін «незрозуміло» у стартовому (іспит) → тиша', '(3) «незрозуміло» — виправити й закомітити ДО коду Ф2-3; лишається — рядком у §1', False),
             ('те саме слово без лапок → нагадування', 'тут незрозуміло, що робить кнопка', True),
             ('крок іспиту без лапок «незрозуміле — виправити» → тиша', '(3) незрозуміле — виправити й закомітити ДО коду; лишається — рядком у §1', False),
             ('«незрозуміло» поруч з вадою, не крок → нагадування', 'незрозуміло, чому картка — прилипла', True),
             ('стартове: цитата вироку «зламали існуючі функції» → тиша (хибне EquipLens S68)', 'EquipLens — нова сесія Konst. Самері цієї сесії — S68. ЗАРАЗ: вирок Konst 09.12: прев\'ю слабке, «зламали існуючі функції»; нові ефекти — пауза.', False),
             ('та сама цитата поза стартовим → нагадування', 'подивись прев\'ю: «зламали існуючі функції», капсула не відкривається', True)]
    bad = 0
    for name, p, want in cases:
        ok = (run({'prompt': p}) is not None) == want; bad += not ok; print(('✓ ' if ok else '✗ ') + name)
    yc = [('«пропозицію приймаю» після 💡 → нагадування', 'пропозицію приймаю за чек-листом', 'Звіт.\n\n💡 Пропоную: гачок, що нагадує чек-лист.', True),
          ('«так, роби» після 💡 → нагадування', 'так, роби', 'Звіт.\n\n💡 Пропоную: гачок, що нагадує чек-лист.', True),
          ('вставне «Так, я…» після 💡 → тиша (хибне QR CC-20)', 'Так, я подивився, що там у файлі керівника', 'Звіт.\n\n💡 Пропоную: гачок, що нагадує чек-лист.', False),
          ('«беремо з підсиленням» → нагадування', 'Добре. Беремо з підсиленням.', 'Звіт.\n\n💡 Пропоную: гачок, що нагадує чек-лист.', True),
          ('«так» без 💡 у звіті → тиша', 'так, роби', 'Звіт без пропозиції.', False),
          ('«так як є» після 💡 → тиша', 'так як є', 'Звіт.\n\n💡 Пропоную: гачок, що нагадує чек-лист.', False),
          ('«приймаю дослівно» → тиша', 'приймаю дослівно', 'Звіт.\n\n💡 Пропоную: гачок, що нагадує чек-лист.', False),
          ('«Так що…» = «отже», не згода → тиша (QR CC-34)', 'Марки я перемальовував сам. Так що такі справи, поїхали далі', 'Звіт.\n\n💡 Пропоную: гачок, що нагадує чек-лист.', False),
          ('«Так» окремим рядком, далі «Що далі…» → згода (аудит sonnet 25.12)', 'Так\nЩо далі по черзі?', 'Звіт.\n\n💡 Пропоную: гачок, що нагадує чек-лист.', True),
          ('«так само» після 💡 → тиша', 'зроби так само, як у рейці', 'Звіт.\n\n💡 Пропоную: гачок, що нагадує чек-лист.', False),
          ('«не так» після 💡 → тиша', 'це не так працює', 'Звіт.\n\n💡 Пропоную: гачок, що нагадує чек-лист.', False),
          ('«так» посеред речення після 💡 → тиша', 'чому воно так рухається', 'Звіт.\n\n💡 Пропоную: гачок, що нагадує чек-лист.', False),
          ('звичайне доручення після 💡 → тиша', 'роби П3', 'Звіт.\n\n💡 Пропоную: гачок, що нагадує чек-лист.', False),
          ('Г4: «Так, чудова робота» після 💡 → тиша (оцінка, не згода — хибне S62)', 'Так, чудова робота. Головне — пам\'ятай, як ми працюємо.', 'Звіт.\n\n💡 Пропоную: гачок.', False),
          ('Г4: «💡 Пропоную: нових ідей поза планом нема» + «згоден» → тиша (ідеї нема — хибне S62)', 'згоден', 'Звіт.\n\n💡 **Пропоную:** нових ідей поза планом нема — план повний.', False),
          ('KYES-1: переказ після стиснення («прийнято 9», «Підсиль») → тиша, це не слово Konst', 'This session is being continued from a previous conversation that ran out of context. Прийнято 9. Підсиль.', 'Звіт.\n\n💡 **Пропоную:** Д2 зараз.', False),
          ('KYES-1: «Згоден зі мною?» і «Згоден чи ні?» — питання агентові → тиша', 'Запусти аудит. Згоден зі мною? Згоден чи ні?', 'Звіт.\n\n💡 **Пропоную:** Д2 зараз.', False),
          ('Г4: справжня 💡 + «згоден» → нагадування лишається', 'згоден', 'Звіт.\n\n💡 **Пропоную:** Д2 зараз, Д3 після скиду.', True),
          ('SYN-1 09.12: «Так, коротко… хай залишається» після 💡 → тиша (відмова, хибне PRO15-1 07.12)', 'Так, коротко. Хай залишається як було.', 'Звіт.\n\n💡 **Пропоную:** гачок.', False),
          ('SYN-1 09.12: «Так, перед приїздом питання. Чи записана…?» → тиша (питання, хибне S63 06.12)', 'Так, перед приїздом питання. Чи записана пропозиція?', 'Звіт.\n\n💡 **Пропоную:** гачок.', False),
          ('аудит 09.12: «Так, не приймаю» після 💡 → тиша («не приймаю» — відмова)', 'Так, не приймаю цю пропозицію.', 'Звіт.\n\n💡 **Пропоную:** гачок.', False),
          ('аудит 09.12: «Так. Чи записана пропозиція?» → тиша (питання без слова «питання»)', 'Так. Чи записана пропозиція?', 'Звіт.\n\n💡 **Пропоную:** гачок.', False),
          ('аудит 09.12: «Так, хай залишиться» → тиша (відмова, інша форма)', 'Так, хай залишиться.', 'Звіт.\n\n💡 **Пропоную:** гачок.', False),
          ('аудит 09.12: «Так, роби. Питання по Д3 — потім» → нагадування (без «?» — не питання про 💡)', 'Так, роби. Питання по Д3 — потім', 'Звіт.\n\n💡 **Пропоную:** гачок.', True),
          ('SYN-1 09.12: «Так… пропозицію приймаю» + «питання» → нагадування (явне прийняття сильніше)', 'Так, кажу так на план. Пропозицію приймаю з підсиленням. Є питання.', 'Звіт.\n\n💡 **Пропоную:** гачок.', True),
          ('жирне «💡 **Пропоную:**» + «підсиль» → нагадування (EquipLens S45, пропуск Konst)', 'А пропозицію свою оціни самостійно, підсиль.', 'Звіт.\n\n💡 **Пропоную:** порахувати гачки.', True)]
    import tempfile
    tp = tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False, encoding='utf-8')
    for e in [{'type': 'user', 'message': {'role': 'user', 'content': 'зроби план'}},
              {'type': 'assistant', 'message': {'role': 'assistant', 'content': [{'type': 'text', 'text': 'Звіт.\\n\\n💡 Пропоную: гачок.'}]}},
              {'type': 'user', 'message': {'role': 'user', 'content': [{'type': 'text', 'text': 'Stop hook feedback:\nворота'}]}},
              {'type': 'assistant', 'message': {'role': 'assistant', 'content': [{'type': 'text', 'text': 'дописав рядок'}]}}]: tp.write(json.dumps(e, ensure_ascii=False) + '\n')
    tp.close()
    ok = yes({'prompt': 'приймаю', 'transcript_path': tp.name}) is not None; bad += not ok; os.unlink(tp.name)
    print(('✓ ' if ok else '✗ ') + 'розмова: 💡 до відгуку гачка Stop — відгук не межа звіту → нагадування'); cases = cases + [0]
    for name, p, r, want in yc:
        ok = (yes({'prompt': p}, r) is not None) == want; bad += not ok; print(('✓ ' if ok else '✗ ') + name)
    cases = cases + yc
    lc = [('RECIPE-1: «щит виглядає круто» після кроку з інтерфейсом → питання про рецепт', 'Щит виглядає круто, кайф', 'Щит готовий, плитки 4 × 2.', True),
          ('RECIPE-1: похвала процесу «мерч зробив, супер» → тиша', 'Мерч зробив, супер', 'Щит готовий, плитки.', False),
          ('RECIPE-1: «картка мені не подобається» → тиша (це вада)', 'Картка мені не подобається', 'Картка готова.', False),
          ('RECIPE-1: похвала, а крок був не про інтерфейс → тиша', 'Картка подобається', 'Гейт полагоджено.', False)]
    for name, p, r, want in lc:
        o = yes({'prompt': p}, r); ok = (o is not None and 'рецепт' in o) == want; bad += not ok; print(('✓ ' if ok else '✗ ') + name)
    cases = cases + lc
    R = 'Звіт.\n\n💡 Пропоную: гачок.'
    sc = [('Stop: прийняв 💡, у звіті нема «Підсилення» → block', {'last_assistant_message': 'Зробив.'}, ('приймаю з підсиленням', R), True),
          ('Stop: блок «Підсилення: було → стало» є → тиша', {'last_assistant_message': 'Зробив.\n\n**Підсилення: було → стало** — …'}, ('приймаю', R), False),
          ('Stop: прийняття без 💡 у звіті перед ним → тиша', {'last_assistant_message': 'Зробив.'}, ('так, роби', 'Звіт без пропозиції.'), False),
          ('Stop: «Згоден? Підсиль» після 💡 → block', {'last_assistant_message': 'Зробив.'}, ('Згоден? Підсиль.', R), True),
          ('Stop: те саме повідомлення Konst удруге → тиша (раз на повідомлення, не зациклити)', {'last_assistant_message': 'Зробив.', 'stop_hook_active': True}, ('Згоден? Підсиль.', R), False),
          ('Stop: блок був у попередньому звіті цього ж ходу → тиша (хибне, Світло УЗ S32)', {'last_assistant_message': 'Ревізію закрито.'}, ('приймаю, підсиль', R, 'Звіт.\n\n**Підсилення: було → стало** — …'), False),
          ('Stop: раніше в ході лише слово «підсилення», блоку нема → block', {'last_assistant_message': 'Зробив.'}, ('приймаю, підсиль ще', R, 'Берусь за підсилення приладу.'), True)]
    md = tempfile.mkdtemp(prefix='kmstop_'); os.environ['LENS_MARK_DIR'] = md
    if os.environ.get('KM_INJECT') == 'stop': stop.__globals__['DONE'] = re.compile(r'.')   # зуб: суд «завжди задоволений» має почервоніти
    for name, d, tr, want in sc:
        ok = (stop({'session_id': 'st', **d}, tr) is not None) == want; bad += not ok; print(('✓ ' if ok else '✗ ') + name)
    __import__('shutil').rmtree(md, ignore_errors=True); cases = cases + sc
    md2 = tempfile.mkdtemp(prefix='kmword_'); os.environ['LENS_MARK_DIR'] = md2
    wc = [('слово: «давай зробимо іконку» → нагадування про pwa_icon', {'session_id': 'w1', 'prompt': 'давай зробимо іконку для маршруту'}, True),
          ('слово: те саме вдруге в сесії → тиша (раз на сесію)', {'session_id': 'w1', 'prompt': 'а іконку світлішу'}, False),
          ('слово: «значок» в іншій сесії → нагадування', {'session_id': 'w2', 'prompt': 'значок на екрані додому темний'}, True),
          ('слово: без слова → тиша', {'session_id': 'w3', 'prompt': 'зроби капсулу теми'}, False),
          ('слово: «значки табів після політу двоять» → тиша (елемент UI, хибне S63)', {'session_id': 'w4', 'prompt': 'значки табів після політу починають двоїти'}, False),
          ('слово: «значок застосунку з табами» → нагадування (є слово застосунку)', {'session_id': 'w5', 'prompt': 'значок застосунку як у табів'}, True),
          ('слово: сповіщення фонової задачі з «ICON-1» → тиша (не Konst, хибне EquipLens S68)', {'session_id': 'w6', 'prompt': '<task-notification>\n<task-id>b1</task-id>\n<event>ICON-1 «у роботі» 16 дн.</event>'}, False),
          ('слово: звіт субагента в <system-reminder id=…> з «ICON-1» → тиша (хибне Світло УЗ S4)', {'session_id': 'w6c', 'prompt': '<system-reminder>\n<tools-used>Grep</tools-used>\n</system-reminder>\n<system-reminder id="a6">\nAnother Claude session sent a message while you were working:\n<agent-message from="a1">ICON-1: незрозуміло, чого бракує</agent-message>\n</system-reminder id="a6">'}, False),
          ('слово: «косяк з інструкцією як встановити іконку» → тиша', {'session_id': 'w7a', 'prompt': 'косяк с інструкцією як встановити іконку для android / chrome'}, False),
          ('слово: «коли натискаєш на іконку, буде чорний екран» — про запуск, не про вигляд іконки → тиша (хибне, Світло УЗ S19)', {'session_id': 'w7c', 'prompt': 'коли натискаєш на іконку, буде чорний екран'}, False),
          ('слово: натиснув і вигляд разом → нагадування', {'session_id': 'w7d', 'prompt': 'натискаю на іконку, а іконка темна'}, True),
          ('слово: «блим зі старої та нової іконки» → тиша (звідки відкрито)', {'session_id': 'w31a', 'prompt': 'відеофайли переходу застосунку зі старої та нової іконки на світлій та темній темі'}, False),
          ('слово: «нова іконка темна» → нагадування', {'session_id': 'w31b', 'prompt': 'відкрив зі старої іконки, а сама нова іконка надто темна'}, True),
          ('слово: інструкція встановлення і вигляд іконки разом → нагадування', {'session_id': 'w7b', 'prompt': 'інструкція як встановити іконку добра, а сама іконка темна'}, True),
          ('слово: службова вставка, а тоді слово Konst з «ICON-1» → нагадування', {'session_id': 'w6d', 'prompt': '<system-reminder>\nдата\n</system-reminder>\nподивись, що з іконкою ICON-1'}, True),
          ('слово: сповіщення з шапкою «[SYSTEM NOTIFICATION» і «незрозуміло» в команді → тиша (хибне QR CC-28)', {'session_id': 'w6b', 'prompt': '[SYSTEM NOTIFICATION - NOT USER INPUT]\nThis is an automated background-task event\n<task-notification>\n<summary>grep незрозуміло</summary>'}, False)]
    wc += [('прогрів: «прогрій на 6» → нагадування про правило', {'session_id': 'w7', 'prompt': 'прогрій на 6'}, True),
           ('прогрів: «розігрій вікно на ранок» → нагадування', {'session_id': 'w8', 'prompt': 'розігрій вікно на ранок'}, True),
           ('прогрів: «прогрів скла на iOS» (A130) → тиша', {'session_id': 'w9', 'prompt': 'прогрів скла на iOS досі блимає'}, False),
           ('прогрів: «прогріти вікно о шостій» (гілка 2) → нагадування', {'session_id': 'w10', 'prompt': 'прогріти вікно о шостій'}, True),
           ('прогрів: «пінг вікна на 7» (гілка 3) → нагадування', {'session_id': 'w11', 'prompt': 'пінг вікна на 7'}, True),
           ('прогрів: «який прогрес по ліміту» → тиша (не «прогр[іи]»)', {'session_id': 'w12', 'prompt': 'який прогрес по ліміту'}, False),
           ('прогрів: «прогрій на 7» удруге в сесії → нагадування (повторна команда)', {'session_id': 'w7', 'prompt': 'прогрій на 7'}, True)]
    for name, d, want in wc:
        r = word(d); need = 'Прогрів вікна' if name.startswith('прогрів') else 'pwa_icon'; ok = (r is not None and need in r) if want else r is None; bad += not ok; print(('✓ ' if ok else '✗ ') + name)
    __import__('shutil').rmtree(md2, ignore_errors=True); cases = cases + wc
    print(f'─── konst-miss selftest: {len(cases) - bad}/{len(cases)} ───'); return 1 if bad else 0

if sys.argv[1] == 'selftest': sys.exit(selftest())
if sys.argv[1] == 'stop':
    try: r = stop(json.loads(os.environ.get('HOOK_IN') or '{}'))
    except Exception: __import__('traceback').print_exc(); r = None
    if r: print(json.dumps({'decision': 'block', 'reason': r}, ensure_ascii=False))
    sys.exit(0)
try: out = {'yes': yes, 'word': word}.get(sys.argv[1], run)(json.loads(os.environ.get('HOOK_IN') or '{}'))
except Exception: __import__('traceback').print_exc(); out = None
if out: print(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': out}}, ensure_ascii=False))
PY
