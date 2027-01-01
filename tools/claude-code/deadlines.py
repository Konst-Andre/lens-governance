#!/usr/bin/env python3
# живе доки: у репо Lens є строки, записані в тексті (рядки «⏰ ДД.ММ.РРРР — що · хто», «перегляд — ДД.ММ.РРРР» у черзі), і старт сесії кличе env_check.
# ⏰ Строки (ядро REV7_0612, Konst 07.12.2026: «хто це буде контролювати, якщо я навіть про це не пам'ятаю… зараз згадали, завтра вже не згадаємо»).
#   До нього строки поза ⚠ старту не читала жодна машина: дати «перегляд» у «Відкладено» черги, обіцянки в брифах («перенести на 16.12»),
#   суддя в тіні (REV-7 Г1). Тепер — одна граматика й один прилад у старті кожної сесії:
#   · рядок, що ПОЧИНАЄТЬСЯ з «⏰ ДД.ММ.РРРР — що · хто» (можна з «- » чи «| »), у будь-якому .md репо, крім archive/, sessions/ і журналу гачків;
#   · «`ID` … перегляд — ДД.ММ.РРРР» у рядку черги (файл *CHERGA*.md);
#   · «⏰ ДД.ММ.РРРР — що · хто» посеред рядка черги (29.12.2026: строк `EMPTY-1` стояв у клітинці таблиці, і прилад його не бачив).
#   Строк за ≤ 7 дн. → ⚠ (warn_owner пропускає: дата й власник уже в рядку); минув → ✗ щостарту, доки не зроблено чи не перенесено;
#   · РУХ ЧЕРГИ (Konst 31.12.2026: «черга — це борг… чому це одразу ми не вирішуємо?»): черга з рядком «рух: обов'язковий» у шапці — кожен пункт «## Відкрите»
#     каже, хто його робить або чого він чекає ззовні: «▶ <хто> · ДД.ММ.РРРР» (діє 3 дн.) чи «⏸ чекає: <що> · до ДД.ММ.РРРР» (не далі 31 дн., переноситься раз).
#     Нема, протухло чи перенесено вдруге → ✗ на старті й на ревізії. Перенесення рахує git, не слово агента.
#     Доказ руху (QUEUE-1, 01.01.2027 — досить було переписати дату): перший «▶» діє сам; новіша дата того самого `ID` чинна, лише коли від попередньої
#     дати є коміт з `ID` у повідомленні, що міняє щось крім самої черги (день — київський). Повернення з «⏸» — новий відлік. Обрізана історія → ⚠.
#     Межа: видно лише репо черги — роботу в репо продукту доводить коміт тут (самері, журнал чи рецепт з `ID`). «⏸» — лише на назване: бектики, посилання, ім'я латиницею.
#     Черга ядра на старті й ревізії сесії продукту — `queue <ядро>` (`core_queue`; клон лише для читання → ⚠ замість ✗).
#     Практика (31.12.2026): «fix now or close» без полиці — linear.app/now/zero-bugs-policy · hilton.org.uk/blog/zero-bug-policy. Третій стан («чекає»)
#     лишаємо, бо тінь гачка чи вирок пристрою раніше дати не буває; міряємо рух, а не кількість закритих, — наш вибір.
#   «⏰» без дати → ⚠ (одрук не зникає мовчки). Виконано — рядок геть або «⏰ ✅ …»; перенесено — нова дата + причина тим самим комітом.
# Практика (07.12.2026): eslint-plugin-unicorn `expiring-todo-comments` — TODO з датою червоніє після строку, без дати не судиться
#   (github.com/sindresorhus/eslint-plugin-unicorn docs/rules/expiring-todo-comments.md); `todo_or_die` (github.com/searls/todo_or_die) — до строку
#   тиша, після — помилка на кожному запуску, доки не розібрано. Беремо: явну дату, червоне до розв'язання. Додаємо: ⚠ за 7 дн. (сесії рідкі).
#   Не беремо: пропуск дат у CI / «лише лог у проді» — у нас нагадування і є старт сесії.
# Запуск:  python3 tools/claude-code/deadlines.py check [<репо>] [--today ДД.ММ.РРРР] [--inject]   · queue [<ядро>] [--today …]   · selftest
#          зуб — DL_INJECT=blind … selftest (сліпий суд → червоніє) · idle (рух черги не судиться) · norun (доказ роботи не потрібен) · vague («⏸» на будь-що). Вихід: 0 — прострочених нема · 1 — є ✗ · 2 — виклик неправильний.
import datetime, os, re, subprocess, sys, tempfile, time

WINDOW = 7
D = r'(\d{2})\.(\d{2})\.(\d{4})'
TICK = re.compile(r'^\s*(?:[-*]\s+|\|\s*)?⏰\s*(.*)$')
DATED = re.compile(rf'^{D}\s*[—–-]\s*(.+)$')
MID = re.compile(rf'(?<!`)⏰\s*{D}\s*[—–-]\s*([^|]+)')
REVIEW = re.compile(rf'(`[A-Z][\w.-]*`)[^\n]{{0,80}}?перегляд\s*[—–-]\s*{D}')
SKIP = ('archive/', 'sessions/', 'tools/claude-code/hooks/journal/')


def files(repo):
    r = subprocess.run(['git', '-C', repo, 'ls-files', '*.md'], capture_output=True, text=True)
    fs = r.stdout.split('\n') if r.returncode == 0 and r.stdout.strip() else \
        [os.path.relpath(os.path.join(d, n), repo) for d, _, ns in os.walk(repo) for n in ns if n.endswith('.md')]
    return [f for f in fs if f and not f.startswith(SKIP)]


def date(d, m, y):
    try: return datetime.date(int(y), int(m), int(d))
    except ValueError: return None


def scan(repo):
    """→ [(дата | None, текст, 'файл:рядок')]"""
    out = []
    for f in files(repo):
        try: lines = open(os.path.join(repo, f), encoding='utf-8', errors='replace').read().split('\n')
        except OSError: continue
        fence = False
        for i, l in enumerate(lines, 1):
            if l.lstrip().startswith('```'): fence = not fence; continue
            if fence: continue
            m = TICK.match(l)
            if m:
                rest = m.group(1).strip().rstrip('|').strip()
                if rest.startswith('✅'): continue
                dm = DATED.match(rest)
                out.append((date(*dm.groups()[:3]) if dm else None, (dm.group(4) if dm else rest).strip(), f'{f}:{i}'))
                continue
            if 'CHERGA' in os.path.basename(f):
                r = REVIEW.search(l)
                if r: out.append((date(*r.groups()[1:]), f'перегляд {r.group(1)} (черга)', f'{f}:{i}'))
                out += [(date(*x.groups()[:3]), x.group(4).strip(), f'{f}:{i}') for x in MID.finditer(l)]
    return out


MOVE_ON = re.compile(r"(?m)^(?:>\s*)?\*{0,2}рух: обов['’ʼ]язковий")
OPEN = re.compile(r'(?m)^## Відкрите[^\n]*$')
DOING = re.compile(rf'▶\ufe0f?\s*([^|·]*?)\s*·\s*{D}')
WAITS = re.compile(rf'⏸\ufe0f?\s*чекає:\s*([^|]*?)\s*·\s*до {D}')
FENCE = re.compile(r'(?ms)^\s*```.*?^\s*```\s*$')
# «⏸» — на назване (QUEUE-1): шматок у бектиках, посилання, власна назва латиницею (Konst, iPhone, CI, GitHub) чи велика абревіатура (УЗ); «колись зробимо» — ні
NAMED = re.compile(r'`[^`]+`|https?://\S+|\]\([^)\s]+\)|(?<![\w-])(?:[A-Z][A-Za-z0-9]+|[a-z]+[A-Z][A-Za-z0-9]*|[А-ЯІЇЄҐ]{2,})(?!\w)')
DO_DAYS, WAIT_DAYS = 3, 31


def row_id(l):
    """Рядок таблиці → `ID` з перших двох клітинок (як `queue_open` у Lens_validate.py) або None; закритий — None."""
    if not l.startswith('|'): return None
    cells = [c.strip() for c in l.strip().strip('|').split('|')]
    for c in cells[:2]:
        m = re.match(r'\*{0,2}`([A-Z][\w.-]*)`', c)
        if m: return None if any(x.strip('* ').lower().startswith(('закрито', '✅ закрито')) for x in cells[1:]) else m.group(1)
    return None


def live(l):
    """Стан рядка без цитат: `▶ …` у бектиках — приклад, не стан."""
    return re.sub(r'(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)', lambda m: '' if re.search('[▶⏸]', m[0]) else m[0], l)   # пари бектиків зліва направо (CommonMark): шматок між двома цитатами — не цитата


def day(ts):
    """Календарний день коміту за Києвом: дати «▶» і записів пишуться київські, коміти контейнера — в UTC."""
    try:
        from zoneinfo import ZoneInfo; return datetime.datetime.fromtimestamp(int(ts), ZoneInfo('Europe/Kyiv')).date()
    except Exception: return datetime.datetime.fromtimestamp(int(ts) + 7200, datetime.timezone.utc).date()


def kyiv():
    """Сьогодні за Києвом: контейнер живе в UTC, і після опівночі київський «▶» сьогодні виходив «завтрашнім» (Sol, 01.01.2027)."""
    return day(time.time())


def moves(repo, f):
    """Історія стану пунктів: {id: [('▶' | '⏸', дата), …]} від найстарішого коміту, крізь перейменування файла · None — історії нема чи вона обрізана."""
    g = lambda *a: subprocess.run(['git', '-C', repo, *a], capture_output=True, encoding='utf-8', errors='replace')
    r = g('log', '--follow', '--no-color', '--format=%x00', '-p', '--', f)
    if r.returncode or os.environ.get('DL_INJECT') == 'nolog' or g('rev-parse', '--is-shallow-repository').stdout.strip() == 'true': return None
    out = {}
    for c in reversed(r.stdout.split('\0')):
        for x in c.split('\n'):
            i = row_id(x[1:]) if x[:1] == '+' else None
            if not i: continue
            l = live(x[1:]); w = WAITS.search(l); m = w or DOING.search(l)
            if m and (d := date(*m.groups()[1:])): out.setdefault(i, []).append(('⏸' if w else '▶', d))
    return out


def earlier_do(seq, d):
    """Попередня рання дата «▶» після останнього «⏸» (повернення з очікування — новий відлік) або None."""
    after = seq[max((n for n, (k, _) in enumerate(seq) if k == '⏸'), default=-1) + 1:]
    return next((x for _, x in reversed(after) if x < d), None)


def worked(repo, f, i, since):
    """Чи є від дня since коміт, у повідомленні якого стоїть `i` і який міняє хоч один файл, крім черг (f могла зватись інакше — перейменована черга теж не робота); файли злиття — проти першого предка."""
    if os.environ.get('DL_INJECT') == 'norun': return True   # зуб selftest: стара поведінка — досить нової дати
    r = subprocess.run(['git', '-C', repo, '-c', 'core.quotepath=off', 'log', '-F', f'--grep={i}', '--no-color', '--diff-merges=first-parent', '--format=%x00%ct%x01%B%x01', '--name-only'],
                       capture_output=True, encoding='utf-8', errors='replace')
    rx = re.compile(r'(?<![\w-])' + re.escape(i) + r'(?![\w-]|\.\d)')   # `UI-1` — не `UI-10` і не `UI-1.2`
    for c in r.stdout.split('\0')[1:]:
        ts, msg, names = c.split('\x01', 2)
        if rx.search(msg) and day(ts) >= since and any(n.strip() and n != f and not n.endswith('CHERGA.md') for n in names.split('\n')): return True
    return False


def idle(repo, today):
    """Рух черги → рядки ✗ (і ⚠, коли судити нічим). Судиться лише черга з «рух: обов'язковий» у шапці — до «## Відкрите»."""
    out = []; tail = 'роби зараз, дай у фон (Sonnet, Sol) або зніми з причиною'
    for f in files(repo):
        if 'CHERGA' not in os.path.basename(f): continue
        try: t = open(os.path.join(repo, f), encoding='utf-8', errors='replace').read()
        except OSError: out.append(f'⚠ рух черги не перевірено: `{f}` не читається'); continue
        t = FENCE.sub('', t); h = OPEN.search(t)
        if not MOVE_ON.search(t[:h.start()] if h else t): continue
        if not h: out.append(f'⚠ рух черги не перевірено: у `{f}` нема розділу «## Відкрите»'); continue
        rows = [(i, live(l)) for l in re.split(r'(?m)^#{2,3} ', t[h.end():], maxsplit=1)[0].split('\n') if (i := row_id(l))]   # «### … карта кроків» — кроки, не пункти
        past = moves(repo, f) if any(WAITS.search(l) or DOING.search(l) for _, l in rows) else {}
        if past is None: out.append(f'⚠ перенесення строків не пораховано (і доказ руху «▶»): історія `{f}` недоступна чи обрізана (git fetch --unshallow)'); past = {}
        for i, l in rows:
            do, wait, why = DOING.search(l), WAITS.search(l), None
            if do and wait: why = 'і «▶», і «⏸» — лиши одне'
            elif wait:
                d = date(*wait.groups()[1:]); ds = [x for k, x in past.get(i, []) if k == '⏸'] + ([d] if d else []); n = sum(b > a for a, b in zip(ds, ds[1:]))   # раніша дата чи та сама — не перенесення
                if not d: why = 'дата «до» неможлива'
                elif not (NAMED.search(wait.group(1)) or os.environ.get('DL_INJECT') == 'vague' and len(wait.group(1)) >= 2):
                    why = '«⏸» не каже, кого чи чого саме чекає (назви в бектиках, посиланням чи ім\'ям латиницею)'
                elif d < today: why = f'строк очікування минув {d:%d.%m}'
                elif (d - today).days > WAIT_DAYS: why = f'чекає довше {WAIT_DAYS} дн. — це «Відкладено» або зняти'
                elif n > 1: why = f'строк переносили {n} рази — тепер лише зробити або зняти'
            elif do:
                d = date(*do.groups()[1:])
                if not d or d > today: why = 'дата «▶» неможлива'
                elif len(do.group(1)) < 2: why = '«▶» не каже, хто робить'
                elif (today - d).days > DO_DAYS: why = f'«▶» від {d:%d.%m} протухло — ніхто не робить'
                elif (prev := earlier_do(past.get(i, []), d)) and not worked(repo, f, i, prev):
                    why = f'дату «▶» оновлено без роботи (від {prev:%d.%m} нема коміту з `{i}`, що міняє щось крім черги)'
            else: why = 'ні «▶ хто · дата», ні «⏸ чекає: що · до дата»'
            if why: out.append(f'✗ черга стоїть: `{i}` — {why} · `{f}` — {tail}')
    return out


def core_queue(core, today=None):
    """Черга ядра для сесії продукту (старт — гачок, ревізія — handoff_check) → рядки; клон лише для читання — ⚠ замість ✗."""
    out = idle(core, today or kyiv())
    if not os.path.exists(os.path.join(core, '.git', 'lens-readonly')): return out
    return ['⚠' + l[1:] + ' · ядро лише для читання — звідси не полагодити' if l.startswith('✗') else l for l in out]


def check(repo='.', today=None, inject=False):
    today = today or kyiv()
    items = scan(repo)
    if inject: items.append((today - datetime.timedelta(days=1), 'підкинутий прострочений строк (зуб)', 'inject:0'))
    lines, bad, near, later = [], 0, 0, []
    for d, t, w in sorted(items, key=lambda x: (x[0] is not None, x[0] or today)):
        short = t[:120] + ('…' if len(t) > 120 else '')
        if d is None: lines.append(f'⚠ ⏰ без дати (формат «⏰ ДД.ММ.РРРР — що · хто»): {short} · `{w}`'); continue
        if not t.startswith('перегляд `') and ' · ' not in t:   # аудит 07.12.2026 (вирок Konst): ⏰ без «· хто» — ніхто не відповідає; ⚠, не ✗ — як Ruff TD002 missing-todo-author (docs.astral.sh, 07.12.2026)
            lines.append(f'⚠ ⏰ без «· хто» (формат «⏰ ДД.ММ.РРРР — що · хто»): {short} · `{w}`')
        left = (d - today).days
        if left < 0: bad += 1; lines.append(f'✗ ⏰ прострочено {d:%d.%m.%Y} ({-left} дн.): {short} · `{w}` — зроби або перенеси з причиною')
        elif left <= WINDOW: near += 1; lines.append(f'⚠ ⏰ строк {d:%d.%m} (за {left} дн.): {short} · `{w}`')
        else: later.append((d, short, w))
    s = f'строки ⏰: {len(items) - inject} · прострочених {bad - inject} · за {WINDOW} дн. {near}'
    if later: s += f' · далі найближчий {later[0][0]:%d.%m} — {later[0][1][:60]} (`{later[0][2].rsplit(":", 1)[0]}`)'
    still = idle(repo, today); lines += still
    still = [x for x in still if x.startswith('✗')]
    if still: s += f' · черга без руху {len(still)}'
    if inject: s += ' · --inject ' + ('ЗЛОВИВ' if bad else '✗ НЕ ЗЛОВИВ')
    return '\n'.join(lines + [s]), (1 if (bad or still) and not inject else 0)


def selftest():
    global TICK
    T = tempfile.mkdtemp()
    def W(p, s):
        os.makedirs(os.path.dirname(os.path.join(T, p)), exist_ok=True); open(os.path.join(T, p), 'w', encoding='utf-8').write(s)
    W('kernel/A_brief.md', '# A\n- ⏰ 10.12.2026 — звірка суддів · сесія ядра\n⏰ 01.12.2026 — минуле\n- ⏰ ✅ 01.11.2026 — виконано\n- ⏰ колись — без дати\n'
                           '- ⏰ 15.01.2027 — нічий строк\n'
                           'Формат: `⏰ ДД.ММ.РРРР — що · хто` посеред тексту.\n```\n⏰ 01.01.2020 — у блоці коду\n```\n| ⏰ 31.12.2026 — у таблиці |\n')
    W('kernel/X_CHERGA.md', '- **`MOD-9` — відкладено 18.11.2026, перегляд — 12.12.2026:** текст\n- **`ARCH-9` — відкладено, перегляд — 15.01.2027:**\n| `Q-1` | предмет; ⏰ 11.12.2026 — порахувати · агент | 01.12 |\n')
    W('archive/old.md', '⏰ 01.01.2020 — архів не судиться\n'); W('sessions/s.md', '⏰ 01.01.2020 — самері не судиться\n')
    today = datetime.date(2026, 12, 7)
    if os.environ.get('DL_INJECT') == 'blind': TICK = re.compile(r'^\b$')   # зуб: суд сліпий — пункти мусять червоніти
    out, rc = check(T, today); o = out.split('\n')
    c = [('минуле → ✗ і вихід 1', any(l.startswith('✗ ⏰ прострочено 01.12.2026') for l in o) and rc == 1),
         ('за 3 дн. → ⚠ з файлом і рядком', any(l.startswith('⚠ ⏰ строк 10.12 (за 3 дн.)') and 'kernel/A_brief.md:2' in l for l in o)),
         ('«⏰ ✅» — не судиться', 'виконано' not in out),
         ('⏰ без дати → ⚠ (рівно один: формат посеред тексту — не строк)', sum(l.startswith('⚠ ⏰ без дати') for l in o) == 1 and 'колись' in out),
         ('блок коду — не строк', 'у блоці коду' not in out),
         ('перегляд у черзі за 5 дн. → ⚠ з `ID`', any('перегляд `MOD-9`' in l and l.startswith('⚠ ⏰ строк 12.12') for l in o)),
         ('далекий строк → лише в підсумку «найближчий»', 'далі найближчий 31.12' in o[-1] and not any('ARCH-9' in l for l in o[:-1])),
         ('⏰ у клітинці черги посеред рядка → ⚠ без хвоста таблиці (29.12.2026)', any(l.startswith('⚠ ⏰ строк 11.12') and 'порахувати · агент · `kernel/X_CHERGA.md:3`' in l for l in o)),
         ('archive/ і sessions/ — поза судом', 'не судиться' not in out),
         ('рядок таблиці «| ⏰ …» — теж строк', 'у таблиці' in out),
         ('⏰ без «· хто» → ⚠, з «· хто» — ні', any(l.startswith('⚠ ⏰ без «· хто»') and 'нічий строк' in l for l in o) and not any(l.startswith('⚠ ⏰ без «· хто»') and 'звірка суддів' in l for l in o))]
    Q = tempfile.mkdtemp(); g = lambda *a: subprocess.run(['git', '-C', Q, '-c', 'user.name=t', '-c', 'user.email=t@t', *a], capture_output=True)
    def at(when, *a):   # коміт із заданим часом: день коміту — частина доказу руху
        os.environ['GIT_COMMITTER_DATE'] = when
        try: return g(*a)
        finally: del os.environ['GIT_COMMITTER_DATE']
    def q(rows, head="рух: обов'язковий", more='', when='2026-12-01T10:00:00Z', msg='x'):
        open(os.path.join(Q, 'K_CHERGA.md'), 'w', encoding='utf-8').write(f'{head}\n## Відкрите\n' + ''.join(f'| `{i}` | x · {m} | 01.12.2026 | y |\n' for i, m in rows) + more + '\n## Відкладено\n| `Z-1` | поза судом | 1 | y |\n')
        g('add', '-A'); at(when, 'commit', '-qm', msg); return '\n'.join(idle(Q, today))
    def work(msg, name, when):
        open(os.path.join(Q, name), 'a', encoding='utf-8').write('.'); g('add', '-A'); at(when, 'commit', '-qm', msg); return '\n'.join(idle(Q, today))
    g('init', '-q')
    blind = os.environ.get('DL_INJECT') == 'idle'   # зуб: рух не судиться
    J = (lambda *a, **k: '') if blind else q
    c += [('рух: без позначки → ✗; «Відкладено» — поза судом', '`M-1`' in (x := J([('M-1', 'просто текст')])) and 'Z-1' not in x),
          ('рух: «▶» сьогодні → тиша; чотириденне → ✗', not q([('M-2', '▶ Sonnet · 07.12.2026')]) and 'протухло' in J([('M-2', '▶ Sonnet · 03.12.2026')])),
          ('рух: «⏸» із майбутньою датою → тиша; минула → ✗; за 40 дн. → ✗', not q([('M-3', '⏸ чекає: тінь `id-note` · до 12.12.2026')]) and 'минув' in J([('M-3', '⏸ чекає: тінь `id-note` · до 06.12.2026')]) and 'довше' in J([('M-4', '⏸ чекає: EquipLens · до 16.01.2027')])),
          ('рух: перше перенесення → тиша, друге → ✗ (рахує git)', not (q([('M-5', '⏸ чекає: тінь `id-note` · до 08.12.2026')]) or q([('M-5', '⏸ чекає: тінь `id-note` · до 15.12.2026')])) and 'переносили 2' in J([('M-5', '⏸ чекає: тінь `id-note` · до 20.12.2026')])),
          ("рух: черга без «рух: обов'язковий» → тиша", not q([('M-6', 'просто текст')], head='x')),
         # аудит Sonnet і Sol 01.01.2027 (слово Konst): сторож мовчав чи червонів не на тому
         ('рух: позначка з ’ чи жирним — теж позначка', '`M-7`' in J([('M-7', 'текст')], head='**рух: обов’язковий**')),
         ('рух: позначка лише в блоці коду → тиша', not q([('M-8', 'текст')], head="```\nрух: обов'язковий\n```")),
         ('рух: «## Відкрите» у прозі шапки не ховає розділу', '`M-9`' in J([('M-9', 'текст')], head="рух: обов'язковий — див. `## Відкрите`.")),
         ('рух: стан у бектиках — приклад, не стан', 'ні «▶' in J([('M-10', 'текст `▶ агент · 07.12.2026`')])),
         ('рух: стан між двома цитатами — стан (хибний ✗ на живій черзі 01.01.2027)', not q([('M-25', 'див. `a` · ⏸ чекає: тінь `id-note` · до 10.12.2026 · `b`')])),
         ('рух: порожній «хто» → ✗; «CI» — чесний чекач', 'хто робить' in J([('M-11', '▶   · 07.12.2026')]) and not q([('M-12', '⏸ чекає: CI · до 10.12.2026')])),
         ('рух: «▶» і «⏸» разом → ✗; «▶» на завтра → ✗', 'лиши одне' in J([('M-13', '⏸ чекає: тінь `id-note` · до 10.12.2026 · ▶ агент · 07.12.2026')]) and 'неможлива' in J([('M-14', '▶ агент · 08.12.2026')])),
         ('рух: межі — «▶» 3 дні й «⏸» 31 день ще добрі', not q([('M-15', '▶ агент · 04.12.2026')]) and not q([('M-16', '⏸ чекає: тінь `id-note` · до 07.01.2027')]) and 'довше' in J([('M-17', '⏸ чекає: тінь `id-note` · до 08.01.2027')])),
         ('рух: строк ближче — не перенесення', not [q([('M-18', f'⏸ чекає: тінь `id-note` · до {x}.12.2026')]) for x in ('20', '15')][1] and not q([('M-18', '⏸ чекає: тінь `id-note` · до 12.12.2026')])),
         ('рух: туди й назад удруге → ✗ (рахує порядок, не набір дат)', [q([('M-19', f'⏸ чекає: тінь `id-note` · до {x}.12.2026')]) for x in ('18', '20', '18')] and 'переносили 2' in J([('M-19', '⏸ чекає: тінь `id-note` · до 20.12.2026')])),
         ('рух: `ID` у другій клітинці — теж пункт; карта кроків «###» і «закрито» — ні', (lambda b: '`M-20`' in b and 'M-21' not in b and 'M-22' not in b)(J([], more='| `M-22` | закрито 01.12.2026 | x |\n| 1 | `M-20` | текст |\n### M-20 · карта кроків\n| `M-21` | крок |\n'))),
         ('рух: сам check() показує ✗ і виходить 1', blind or (lambda a: a[1] == 1 and 'черга без руху 1' in a[0])((q([('M-23', 'текст')]), check(Q, today))[1]))]
    # QUEUE-1 (01.01.2027): доказ руху «▶» і «⏸» на назване
    def merged():   # робота без `ID` на гілці, `ID` — лише в повідомленні злиття
        q([('P-11', '▶ агент · 05.12.2026')], when='2026-12-05T10:00:00Z'); main = g('rev-parse', '--abbrev-ref', 'HEAD').stdout.decode().strip()
        g('checkout', '-qb', 'side'); work('виправлено', 'app.py', '2026-12-06T10:00:00Z'); g('checkout', '-q', main)
        before = NW in q([('P-11', '▶ агент · 07.12.2026')], when='2026-12-06T11:00:00Z'); at('2026-12-06T12:00:00Z', 'merge', '-q', '--no-ff', '-m', 'P-11: влито', 'side')
        return blind or os.environ.get('DL_INJECT') == 'norun' or before and NW not in '\n'.join(idle(Q, today))
    do = lambda i, d: q([(i, f'▶ агент · {d}.12.2026')])
    NW = 'оновлено без роботи'
    c += [('доказ: перший «▶» — без доказу; та сама дата знову — теж', not do('P-1', '05') and not do('P-1', '05')),
          ('доказ: нова дата без коміту → ✗ (зуб DL_INJECT=norun)', NW in J([('P-1', '▶ агент · 07.12.2026')])),
          ('доказ: коміт без `ID`, лише черга з `ID`, чужий `P-10` чи `P-1.2` — не доказ', NW in work('інше', 'a.md', '2026-12-06T10:00:00Z') and NW in q([('P-1', '▶ агент · 07.12.2026')], more='\n', when='2026-12-06T10:30:00Z', msg='P-1: лише черга')
              and NW in work('P-10 і P-1.2: не той пункт', 'a.md', '2026-12-06T11:00:00Z')),
          ('доказ: коміт з `ID` ДО попередньої дати — не доказ', NW in work('P-1: давнє', 'a.md', '2026-12-04T10:00:00Z')),
          ('доказ: коміт з `ID` від попередньої дати (день за Києвом) → тиша', NW not in work('P-1: крок', 'a.md', '2026-12-04T23:00:00Z')),
          ('доказ: «⏸» → «▶» — новий відлік', not [do('P-2', '04'), q([('P-2', '⏸ чекає: CI · до 10.12.2026')])][1] and not do('P-2', '07')),
          ('доказ: після «⏸» друге оновлення знову потребує роботи', not do('P-3', '04') and not q([('P-3', '⏸ чекає: CI · до 10.12.2026')]) and not do('P-3', '05') and NW in J([('P-3', '▶ агент · 07.12.2026')])),
          ('«⏸»: «колись зробимо» → ✗ (зуб DL_INJECT=vague)', 'не каже, кого чи чого' in J([('P-4', '⏸ чекає: колись зробимо · до 10.12.2026')])),
          ('«⏸»: бектики, посилання, Konst / iPhone / CI / EquipLens → тиша', all(not q([('P-5', f'⏸ чекає: {w} · до 10.12.2026')]) for w in ('вирок `recipe-plan`', 'https://example.com/x', '[лист](docs/a.md)', 'вирок Konst', 'запис iPhone', 'CI', 'крок EquipLens'))),
          ('«⏸»: одна латинська літера чи малі слова — не назва', 'не каже, кого чи чого' in J([('P-6', '⏸ чекає: колись a b todo · до 10.12.2026')])),
          ('«⏸»: «УЗ» — назва; велика літера на початку речення — ні', not q([('P-8', '⏸ чекає: повний день журналу УЗ · до 10.12.2026')]) and 'не каже, кого чи чого' in J([('P-8', '⏸ чекає: Колись зробимо · до 10.12.2026')])),
          ('доказ: `ID` лише в коміті злиття — теж доказ (Sol, 01.01.2027)', merged()),
          ('сьогодні — за Києвом: 22:30 UTC — уже наступний день', day(1798756200) == datetime.date(2027, 1, 1)),
          ('черга ядра: ✗ рядком; клон лише для читання → ⚠ з причиною', (lambda ro: bool(q([('P-7', 'текст')])) and any(l.startswith('✗ черга стоїть: `P-7`') for l in core_queue(Q, today))
              and (open(ro, 'w').close() or all(not l.startswith('✗') for l in core_queue(Q, today)) and any(l.startswith('⚠ черга стоїть: `P-7`') and 'лише для читання' in l for l in core_queue(Q, today))) and (os.remove(ro) or True))(os.path.join(Q, '.git', 'lens-readonly')))]
    for x in ('08', '15'): q([('M-24', f'⏸ чекає: тінь `id-note` · до {x}.12.2026')])
    g('mv', 'K_CHERGA.md', 'L_CHERGA.md'); g('commit', '-qm', 'mv'); W2 = os.path.join(Q, 'L_CHERGA.md'); t2 = open(W2, encoding='utf-8').read().replace('до 15.12', 'до 20.12'); open(W2, 'w', encoding='utf-8').write(t2); g('commit', '-qam', 'x')
    c.append(('рух: перейменування черги лічильника не обнуляє', blind or 'переносили 2' in '\n'.join(idle(Q, today))))
    R2 = tempfile.mkdtemp(); g2 = lambda *a: subprocess.run(['git', '-C', R2, '-c', 'user.name=t', '-c', 'user.email=t@t', *a], capture_output=True); g2('init', '-q')
    def qq(n, d, m): open(os.path.join(R2, n), 'w', encoding='utf-8').write(f"рух: обов'язковий\n## Відкрите\n| `P-12` | x · ▶ агент · {d}.12.2026 | 01.12.2026 | y |\n"); g2('add', '-A'); g2('commit', '-qm', m)
    qq('K_CHERGA.md', '05', 'P-12: беру'); g2('mv', 'K_CHERGA.md', 'L_CHERGA.md'); g2('commit', '-qm', 'mv'); qq('L_CHERGA.md', '07', 'x')
    c.append(('доказ: зміна черги під старою назвою — не робота (Sol, 01.01.2027)', blind or 'оновлено без роботи' in '\n'.join(idle(R2, today))))
    S_ = tempfile.mkdtemp(); subprocess.run(['git', 'clone', '-q', '--depth', '1', 'file://' + Q, S_], capture_output=True); c.append(('рух: обрізана історія → ⚠, не тиша', blind or '⚠ перенесення строків не пораховано' in '\n'.join(idle(S_, today))))
    out2, rc2 = check(tempfile.mkdtemp(), today, inject=True); c.append(('--inject: підкинутий прострочений → ЗЛОВИВ, вихід 0', '· --inject ЗЛОВИВ' in out2 and rc2 == 0))   # порожня тека: своїх прострочених нема, ловить лише підкинутий
    do('P-9', '05'); do('P-9', '07'); S2 = tempfile.mkdtemp(); subprocess.run(['git', 'clone', '-q', '--depth', '1', 'file://' + Q, S2], capture_output=True)
    c.append(('доказ: обрізана історія → ⚠, не ✗', (lambda o: any(l.startswith('⚠') and 'доказ руху' in l for l in o) and not any(NW in l for l in o))(idle(S2, today))))
    for n, ok in c: print(('✓ ' if ok else '✗ ') + n)
    good = sum(ok for _, ok in c); print(f'─── deadlines selftest: {good}/{len(c)} ───'); return 0 if good == len(c) else 1


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['selftest']: sys.exit(selftest())
    if a[:1] not in (['check'], ['queue']): print('deadlines.py check [<репо>] [--today ДД.ММ.РРРР] [--inject] | queue [<ядро>] | selftest'); sys.exit(2)
    today, rest = None, [x for x in a[1:] if not x.startswith('--')]
    if '--today' in a:
        v = a[a.index('--today') + 1] if a.index('--today') + 1 < len(a) else ''; rest = [x for x in rest if x != v]; m = re.fullmatch(D, v)
        if not m: print('--today ДД.ММ.РРРР'); sys.exit(2)
        today = date(*m.groups())
    if a[0] == 'queue':
        out = core_queue(rest[0] if rest else '.', today); print('\n'.join(out)) if out else None; sys.exit(1 if any(l.startswith('✗') for l in out) else 0)
    out, rc = check(rest[0] if rest else '.', today, '--inject' in a); print(out); sys.exit(rc)
