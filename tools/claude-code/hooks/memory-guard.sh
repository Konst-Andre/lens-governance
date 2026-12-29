#!/bin/bash
# живе доки: пам'ять сесії — лише репо (профіль Konst «ДЖЕРЕЛА ПРАВДИ»: факт, правило чи домовленість із чату — у репо в тому ж ході).
# Дім — lens-governance:tools/claude-code/hooks/ (HOOK-3, 08.10.2026; урок QR-Lens CC-4: хід із рішеннями Konst закінчено «пам'ять: нового нема» без коміту).
# Подія Stop (кінець ходу агента): в останньому повідомленні Konst є слова-рішення, а в цьому ході не було жодного коміту
# (git commit / gh_commit / push_files / create_or_update_file) → {"decision":"block"} з причиною: агент продовжує й записує або пояснює, чому нічого.
# Один раз на хід: stop_hook_active = true (агент уже продовжує через гачок) → тиша. Помилка розбору → тиша (гачок не ламає роботу).
# Формат — code.claude.com/docs/en/hooks «Stop» (stop_hook_active, transcript_path; decision/reason), 08.10.2026.
# Зуби: bash memory-guard.sh selftest — 29 випадків (07.12: + «так» прислівником → тиша · «на все так» → block) (REV-7 Г5: + хід зі сповіщення системи → тиша · план з «так?» наприкінці → тиша · без «так?» → block; QR CC-20: + вставне «Так, я…» → тиша · «Так, я згоден» → block; S151: + коміт з нового рядка після heredoc → тиша; S106: + стартове з «СТАРТ:» першим → тиша · рішення другим повідомленням → block; S105: + переказ «Konst: поки ні» у стартовому → тиша · «Ні, …» поруч → block) (рішення без коміту → block; з комітом · без рішень · повтор · «так» усередині слова · сповіщення системи → тиша;
# примірка: варіант названо, рядок «примірка» → block · рядок уже «обрано» · «беру в роботу» · «варіант А …» описом → тиша · «Варіант Б» коротко → block).
mode="${1:-stop}"
[ "$mode" = selftest ] && HOOK_IN="{}" || HOOK_IN="$(cat)"
export HOOK_IN LENS_HOOKS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"   # signs.py — спільні ознаки (SYN-1 т7 · т9)
python3 - "$mode" <<'PY'
import json, re, sys, os, tempfile, subprocess
sys.path.insert(0, os.environ['LENS_HOOKS_DIR']); import signs   # стартове — одна ознака (SYN-1 т9, 09.12.2026)
CUE = re.compile(r"(?<![\w'’])(так|ні|згоден|згодна|дозволяю|приймаю|делегую|вирішуй|вирішив|вирішила|рішення|давай|поїхали|не треба|не потрібно|бери|роби)(?![\w'’])", re.I)
# «так» — прислівник, коли перед ним «і/й/а/не/ось/от/саме/ще/теж» або після нього «буде/само/що/як/собі/ось/от/далі/склалося/вийшло/стоїть/просто/ж/й/і».
ADV_TAK = re.compile(r"(?i)(?:(?<![\w'’])(?:і|й|а|не|ось|от|саме|ще|теж)\s+так(?![\w'’])(?!\s*[,.!:;—-]?\s*$)|(?<![\w'’])так(?=\s+(?:буде|було|само|що|як|собі|ось|от|далі|склалося|вийшло|стоїть|просто|ж|й|і)(?![\w'’])))")
COMMIT = re.compile(r"\bgit\b[^\n;&|]*\bcommit\b|gh_commit|push_files|create_or_update_file")
# Примірка (tools/claude-code/SHOTS.md §5, QR CC-9): Konst назвав варіант («обираю В», «варіант Б»), а рядок примірки досі «примірка» →
# вибір не записано. Судимо за СТАНОМ README, не за транскриптом (він пишеться асинхронно — code.claude.com/docs/en/hooks, 11.10.2026).
# Літера — лише велика й лише після слова вибору: «беру в роботу» не рахується.
PICK = re.compile(r"(?<![\w'’])(?i:обираю|обрав|обрала|вибираю|вибрав|вибрала|беру|бери|варіант|вибір)\s*[:«\"]?\s*([АБВГД])(?![\w'’])")

def top_of(cwd):
    try: return subprocess.run(['git', '-C', cwd or '.', 'rev-parse', '--show-toplevel'], capture_output=True, text=True, timeout=5).stdout.strip() or None
    except (OSError, subprocess.SubprocessError): return None


def pending_fittings(cwd):
    roots = set()
    top = subprocess.run(['git', '-C', cwd or '.', 'rev-parse', '--show-toplevel'], capture_output=True, text=True).stdout.strip()
    base = os.path.dirname(top) if top else (cwd or '.')
    for r in ([top] if top else []) + [os.path.join(base, x) for x in sorted(os.listdir(base))] if os.path.isdir(base) else []:
        roots.add(r)
    out = []
    for r in sorted(roots):
        for d in ('lens/shots', 'docs/shots'):
            f = os.path.join(r, d, 'README.md')
            if os.path.isfile(f):
                for line in open(f, encoding='utf-8'):
                    c = [x.strip() for x in line.strip().strip('|').split('|')]
                    if line.startswith('|') and len(c) >= 7 and c[1].strip('*').strip().lower() == 'примірка':
                        out.append(f"{os.path.basename(r)}:{d}/README.md {c[0].strip('`')}")
                    elif line.startswith('| `') and len(c) >= 7: ALL_FITS.add(c[0].strip('`'))
    return out
ALL_FITS = set()   # id примірок не в стані «примірка» (обрано, відкладено…) — щоб упізнати, що Konst назвав ІНШУ примірку

def turn_opener(L):
    """Текст повідомлення, яким почався поточний хід (останнє user без tool_result і не meta) — разом із системними (<task-notification>)."""
    for x in reversed(L):
        if x.get('type') != 'user' or x.get('isMeta') or x.get('isCompactSummary'): continue
        c = (x.get('message') or {}).get('content')
        if isinstance(c, list):
            if any(isinstance(i, dict) and i.get('type') == 'tool_result' for i in c): continue
            c = ' '.join(i.get('text', '') for i in c if isinstance(i, dict) and i.get('type') == 'text')
        return (c or '').strip() if isinstance(c, str) else ''
    return ''

ASK_YES = re.compile(r"(?:«так»|\bтак)\s*\?\s*\**\s*$|чекаю\s+(?:на\s+)?(?:твого\s+|твоє\s+)?«так»", re.I)
def last_text(L, start):
    """Останній текст агента після повідомлення Konst (кінець відповіді ходу)."""
    out = ''
    for x in L[start + 1:]:
        if x.get('type') != 'assistant': continue
        for i in (x.get('message') or {}).get('content') or []:
            if isinstance(i, dict) and i.get('type') == 'text' and i.get('text', '').strip(): out = i['text'].strip()
    return out

def real_user(x):
    if x.get('type') != 'user' or x.get('isMeta') or x.get('isCompactSummary'): return None
    c = (x.get('message') or {}).get('content')
    if isinstance(c, str): t = c
    elif isinstance(c, list):
        if any(i.get('type') == 'tool_result' for i in c if isinstance(i, dict)): return None
        t = ' '.join(i.get('text', '') for i in c if isinstance(i, dict) and i.get('type') == 'text')
    else: return None
    t = t.strip()
    return None if not t or t.startswith('<') else t

def verdict(d):
    if d.get('stop_hook_active'): return None
    if not d.get('transcript_path'): return None   # AE S143: без шляху до розмови — тиша, не падіння (журнал помилок гачків)
    L = []
    for l in open(os.path.expanduser(d['transcript_path']), encoding='utf-8', errors='replace'):   # журнал пишеться паралельно: недописаний рядок не валить суд (REPORT-1)
        try: x = json.loads(l)
        except ValueError: continue
        if isinstance(x, dict): L.append(x)
    idx = [i for i, x in enumerate(L) if real_user(x)]
    if not idx: return None
    # REV-7 Г5 (EquipLens S46 26.11, хибне): хід, що почався зі сповіщення системи (<task-notification> фонового завдання), — не відповідь Konst;
    #   слова-рішення в ньому — зі старого повідомлення, вже судженого своїм ходом → тиша
    if turn_opener(L).startswith(('<task-notification', '[SYSTEM NOTIFICATION')): return None
    u = real_user(L[idx[-1]])
    # AE S106 (25.10.2026, хибне втретє на стартовому — S103 · S105 · S106, щоразу інший зворот: «рішення Konst», «| ні — чому»):
    #   перше повідомлення сесії з рядком «СТАРТ:» — копія стартового з самері §6, тобто вже записане в репо → не судимо цілком
    #   (латати по звороту — без кінця). Ризик: нове рішення, дописане Konst у сам старт, гачок пропустить — прийнято.
    #   SYN-1 т9 (09.12.2026, хибне ядро SYN1_0912): «СТАРТ:» лише великими ⟂ шаблон «Старт:» ⟂ стартове без жодного → signs.is_starter:
    #   рядок «старт…:» будь-якого регістру або ≥ 60 % рядків — з блоку стартового найновішого самері репо
    if len(idx) == 1 and signs.is_starter(u, top_of(d.get('cwd'))): return None
    pick = PICK.search(u)
    # «варіант А …» без дієслова вибору в довгому тексті — опис варіанта, не вибір («варіант А обрізане знизу, а в Б смуга» — хибне QR CC-15, 16.10);
    # коротка відповідь («Варіант Б») — вибір. Межа 40 знаків — як «…» у лапках нижче.
    if pick and pick.group(0).lower().startswith('варіант') and len(u) > 40 and not re.search(r"(?i)(?<![\w'’])(обираю|обрав|обрала|вибираю|беру|бери|беремо|лишаємо|залишаємо)(?![\w'’])", u): pick = None
    if pick:
        pend = pending_fittings(d.get('cwd'))
        # Konst назвав примірку — вибір лише до неї (хибне QR CC-12, 13.10: «Б» табло `QRL-12_vitannya` прив'язано до `QRL-13_sr_card`);
        # ідентифікатор — повний `QRL-12_vitannya` або його номер `QRL-12`
        ids = lambda x: {x, x.split('_')[0]}
        named = {p for p in pend if any(re.search(r'(?<![\w-])' + re.escape(i) + r'(?![\w-])', u) for i in ids(p.split(' ')[-1]))}
        other = any(re.search(r'(?<![\w-])' + re.escape(i) + r'(?![\w-])', u) for x in ALL_FITS for i in ids(x))
        pend = sorted(named) if named else ([] if other else pend)
        if pend:
            return ("Гачок пам'яті (примірка, SHOTS.md §5): Konst назвав варіант «" + pick.group(1) + "», а примірка досі чекає вибору: " + '; '.join(pend[:3]) + ". "
                    "У цьому ж ході: рядок → стан «обрано», вибір і **чому словами Konst**, куди йде код, дата — тоді коміт. "
                    "Якщо Konst назвав варіант не цієї примірки чи ще думає — одним рядком поясни це й заверши хід.")
    # слово в «…» (до 40 знаків) — згадка терміна, не рішення: «цикл: план → «так» Konst → код» (хибне S90 AE 18.10, стартове повідомлення)
    # AE S103 (24.10.2026, хибне на стартовому повідомленні): «AE_EDIT_CODE=так?» — пара ключ=значення з рядка перевірки, а «так і має бути» —
    #   прислівник, не згода → прибираємо пари `ключ=значення` і сталі звороти з прислівником «так» до пошуку слів-рішень
    u = re.sub(r"[\w.-]+=\S+", " ", u)
    u = re.sub(r"(?i)(?<![\w'’])(так\s+і\s+(має|мало|є|було|буде|лишається|лишити)|так\s+само|так\s+як|так\s+що|і\s+так\s+далі|так\s+зван\w*)(?![\w'’])", " ", u)
    # AE S105 (25.10.2026, хибне на стартовому повідомленні): «Ідея «…» — Konst: поки ні (до AE-PC)» — переказ уже записаного рішення з атрибуцією
    #   «Konst[ S<N>]: …», не нове слово → фрагмент до кінця речення прибираємо до пошуку слів-рішень
    u = re.sub(r"(?<![\w'’])Konst(\s+S\d+)?\s*:\s*[^.;\n)]{0,60}", " ", u)
    # QR CC-20 (24.11.2026, хибне ×2): «Так, я…» — вставне слово на початку речення, не згода → прибираємо, коли за ним займенник чи
    #   слово-зв'язка; інші слова-рішення того ж речення («Так, я згоден») ловляться, як і раніше (зуби — два випадки CC-20)
    u = re.sub(r"(?i)(?:^|(?<=[.!?\n]))(\s*)так\s*,\s*(?=(?:я|ми|ось|от|значить|отже|дивись|слухай|ну|зараз|стоп|щодо|стосовно)(?![\w'’]))", r"\1", u)
    u2 = ADV_TAK.sub(" ", re.sub(r"«[^»\n]{0,40}»", " ", u))   # «так» як прислівник — не рішення (хибне ядро AUDIT_0712, 07.12.2026: «І так буде ще наступного разу»)
    cues = sorted({m.group(1).lower() for m in CUE.finditer(u2)})
    if not cues: return None
    # REV-7 Г5 (AE S153 18.11, хибне): хід закінчено планом із питанням «так?» (профіль: «так» перед зміною файла) — запис іде разом із кодом
    #   після «так», не в цьому ході → тиша. Ризик: рішення попереднього «так» лишилось без запису, поки агент питає наступне — прийнято (REV-7 Г5)
    #   REPORT-1: кінець відповіді — і з самої події (чернетки ще нема в журналі), без рядків маркера
    fin = '\n'.join(l for l in (d.get('last_assistant_message') or '').split('\n') if not re.match(r"\s*- `[^`]{15}`\s", l)).rstrip()
    if ASK_YES.search(last_text(L, idx[-1])[-400:]) or ASK_YES.search(fin[-400:]): return None
    # AE S151 (16.11.2026, хибне): у JSON перенос — два знаки «\\n», і «EOF\\ngit commit» після heredoc не давав межі слова перед git → коміт не видно;
    #   перенос повертаємо справжнім до пошуку (зуб — «коміт з нового рядка після heredoc → тиша»)
    for x in L[idx[-1] + 1:]:
        if x.get('type') != 'assistant': continue
        for i in (x.get('message') or {}).get('content') or []:
            if isinstance(i, dict) and i.get('type') == 'tool_use' and COMMIT.search(json.dumps(i.get('input') or {}, ensure_ascii=False).replace('\\n', '\n') + ' ' + str(i.get('name'))):
                return None
    return ("Гачок пам'яті (HOOK-3): в останньому повідомленні Konst є слова-рішення (" + ', '.join(cues[:6]) + "), а в цьому ході не було коміту. "
            "Профіль Konst: факт, рішення чи домовленість із чату — у репо в тому ж ході (самері §0/§1, черга, дім знання) → коміт → рядок «пам'ять: <коміт>». "
            "Якщо нового справді нема (питання без рішення; «так» на вже записане) — одним рядком поясни це Konst і заверши хід.")

def selftest():
    def tr(msgs):
        f = tempfile.NamedTemporaryFile('w', suffix='.jsonl', delete=False, encoding='utf-8')
        for m in msgs: f.write(json.dumps(m, ensure_ascii=False) + '\n')
        f.close(); return f.name
    U = lambda t: {'type': 'user', 'message': {'content': t}}
    A = lambda cmd: {'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': 'Bash', 'input': {'command': cmd}}]}}
    R = {'type': 'user', 'message': {'content': [{'type': 'tool_result', 'content': 'ok'}]}}
    T = lambda s: {'type': 'assistant', 'message': {'content': [{'type': 'text', 'text': s}]}}
    cases = [('рішення без коміту → block', [U('Так, згоден, прод не захищаємо'), A('ls'), R], False, True),
             ('«так» прислівником → тиша (хибне ядро AUDIT_0712 07.12)', [U('Цей випадок мені трапляється третій раз. І так буде ще наступного разу, бо ми залишаємо це'), A('ls'), R], False, False),
             ('«на все так» → block (рішення лишилось)', [U('Кажу тобі на все так. Працюй'), A('ls'), R], False, True),
             ('рішення з комітом → тиша', [U('Дозволяю, поїхали'), A('cd x && git add -A && git commit -qm t'), R], False, False),
             ('коміт з нового рядка після heredoc → тиша (хибне AE S151)', [U('Пропозицію приймаю'), A("python3 - <<'EOF'\nprint(1)\nEOF\ngit commit -qam t"), R], False, False),
             ('без слів-рішень → тиша', [U('Що там зі збіркою?'), A('ls'), R], False, False),
             ('вставне «Так, я…» на початку речення → тиша (хибне QR CC-20)', [U('Так, я подивився файл керівника. Ось що там'), A('ls'), R], False, False),
             ('«Так, я згоден» → block (згоден — своє слово-рішення)', [U('Так, я згоден'), A('ls'), R], False, True),
             ('повтор (stop_hook_active) → тиша', [U('Так, згоден'), A('ls'), R], True, False),
             ('«так» усередині слова не рахується → тиша', [U('Таким чином дивлюсь'), A('ls')], False, False),
             ('«так» у лапках — згадка терміна → тиша', [U('Цикл: план → мікроскоп → «так» Konst → код. Прод — лише з «так» на крок.'), A('ls'), R], False, False),
             ('рішення поза лапками поруч із терміном у лапках → block', [U('Так, кажу тобі «так»'), A('ls'), R], False, True),
             ('ключ=так у рядку перевірки і прислівник «так і має бути» → тиша (хибне AE S103)', [U('ПЕРЕВІРКА: env_check — AE_EDIT_CODE=так? Прапорець — так і має бути до вироку.'), A('ls'), R], False, False),
             ('«Так, роби» поруч із ключ=значення → block (зуби S103)', [U('Так, роби. env_check показав GROQ_KEY=ні'), A('ls'), R], False, True),
             ('переказ рішення «Konst: поки ні» у стартовому → тиша (хибне AE S105)', [U('Стан: прод B114. Ідея «воркер не пише з адрес прев\'ю» — Konst: поки ні (до AE-PC).'), A('ls'), R], False, False),
             ('«Ні, не треба» поруч із переказом «Konst: …» → block (зуби S105)', [U('Ні, не треба. Раніше Konst: поки ні.'), A('ls'), R], False, True),
             ('стартове повідомлення (перше, з рядком СТАРТ:) → тиша (хибне AE S106)', [U('AE-Simulator, Claude Code.\nСТАРТ: bash env_check → самері.\nна старті екрана — рішення Konst; рядок «ядро: …» (кандидат | ні — чому).'), A('ls'), R], False, False),
             ('рішення в другому повідомленні після стартового → block (зуби S106)', [U('СТАРТ: bash env_check'), A('ls'), R, U('Так, приймаю, роби')], False, True),
             ('сповіщення системи не є повідомленням Konst → тиша', [U('Так'), A('git commit -m a'), R, U('<task-notification>done</task-notification>')], False, False),
             ('REV-7 Г5: хід зі сповіщення системи без коміту, «так» Konst — зі старого повідомлення → тиша (хибне EquipLens S46)', [U('давай, так'), A('ls'), R, U('<task-notification>env_check done</task-notification>'), A('ls'), R], False, False),
             ('REV-7 Г5: план із питанням «так?» наприкінці ходу → тиша (хибне AE S153)', [U('Так, давай план запису'), A('ls'), R, T('План: правка X, коміт. Мікроскоп: …\n\nтак?')], False, False),
             ('REV-7 Г5 зуб: той самий план без питання «так?» → block', [U('Так, давай план запису'), A('ls'), R, T('План: правка X, коміт. Зроблю пізніше.')], False, True),
             ('примірка: Konst обрав В, рядок ще «примірка» → block', [U('Обираю В, чіпи у вставці'), A('git commit -m a'), R], False, True),
             ('примірка: рядок уже «обрано» → тиша', [U('Обираю В'), A('git commit -m a'), R], False, False),
             ('примірка: «беру в роботу» — не вибір → тиша', [U('беру в роботу, поїхали'), A('git commit -m a'), R], False, False),
             ('примірка: «варіант А обрізане…» — опис, не вибір → тиша', [U('варіант А саме більше критично: коло обрізане знизу, а в Б смуга'), A('git commit -m a'), R], False, False),
             ('примірка: коротке «Варіант Б» — вибір → block', [U('Варіант Б'), A('git commit -m a'), R], False, True),
             ('примірка: «Б» названої ІНШОЇ (обраної раніше) примірки → тиша', [U('Обираю Б для QRL-2_tablo'), A('git commit -m a'), R], False, False),
             ('примірка: «В» названої примірки, що чекає → block', [U('Обираю В для QRL-1'), A('git commit -m a'), R], False, True)]
    bad = 0
    T = tempfile.mkdtemp(); repo = os.path.join(T, 'prod'); os.makedirs(os.path.join(repo, 'lens', 'shots'))
    subprocess.run(['git', 'init', '-q', repo]); RM = os.path.join(repo, 'lens', 'shots', 'README.md')
    row = lambda st: '| id | стан | що | в | вибір | куди | дата |\n|---|---|---|---|---|---|---|\n| `QRL-1_x` | ' + st + ' | x | x | x | x | 11.10.2026 |\n| `QRL-2_tablo` | обрано | x | x | Б | x | 12.10.2026 |\n'
    for name, msgs, active, want in cases:
        open(RM, 'w', encoding='utf-8').write(row('обрано' if 'уже' in name else 'примірка'))
        got = verdict({'transcript_path': tr(msgs), 'stop_hook_active': active, 'cwd': repo}) is not None
        print(('✓ ' if got == want else '✗ ') + name); bad += got != want
    # REPORT-1: недописаний рядок журналу — суд живий; питання «так?» у чернетці, якої ще нема в журналі, — тиша
    p = tr([U('Так, згоден'), A('ls'), R]); open(p, 'a').write('{"type":"assis'); d = {'transcript_path': p, 'cwd': repo}
    more = [('недописаний рядок журналу не валить суд → block', verdict(d) is not None),
            ('чернетка з «чекаю на твоє «так»» над маркером → тиша', verdict(dict(d, last_assistant_message='План. Чекаю на твоє «так»\n\n- `████        41%` контекст · x')) is None)]
    for name, v in more: print(('✓ ' if v else '✗ ') + name); bad += not v
    n = len(cases) + len(more); print(f"─── memory-guard selftest: {n - bad}/{n} ───"); return bad

if sys.argv[1] == 'selftest': sys.exit(1 if selftest() else 0)
try:
    r = verdict(json.loads(os.environ.get('HOOK_IN') or '{}'))
    if r: print(json.dumps({'decision': 'block', 'reason': r}, ensure_ascii=False))
except Exception:
    __import__('traceback').print_exc();
PY
