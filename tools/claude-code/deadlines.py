#!/usr/bin/env python3
# живе доки: у репо Lens є строки, записані в тексті (рядки «⏰ ДД.ММ.РРРР — що · хто», «перегляд — ДД.ММ.РРРР» у черзі), і старт сесії кличе env_check.
# ⏰ Строки (ядро REV7_0612, Konst 07.12.2026: «хто це буде контролювати, якщо я навіть про це не пам'ятаю… зараз згадали, завтра вже не згадаємо»).
#   До нього строки поза ⚠ старту не читала жодна машина: дати «перегляд» у «Відкладено» черги, обіцянки в брифах («перенести на 16.12»),
#   суддя в тіні (REV-7 Г1). Тепер — одна граматика й один прилад у старті кожної сесії:
#   · рядок, що ПОЧИНАЄТЬСЯ з «⏰ ДД.ММ.РРРР — що · хто» (можна з «- » чи «| »), у будь-якому .md репо, крім archive/, sessions/ і журналу гачків;
#   · «`ID` … перегляд — ДД.ММ.РРРР» у рядку черги (файл *CHERGA*.md);
#   · «⏰ ДД.ММ.РРРР — що · хто» посеред рядка черги (29.12.2026: строк `EMPTY-1` стояв у клітинці таблиці, і прилад його не бачив).
#   Строк за ≤ 7 дн. → ⚠ (warn_owner пропускає: дата й власник уже в рядку); минув → ✗ щостарту, доки не зроблено чи не перенесено;
#   «⏰» без дати → ⚠ (одрук не зникає мовчки). Виконано — рядок геть або «⏰ ✅ …»; перенесено — нова дата + причина тим самим комітом.
# Практика (07.12.2026): eslint-plugin-unicorn `expiring-todo-comments` — TODO з датою червоніє після строку, без дати не судиться
#   (github.com/sindresorhus/eslint-plugin-unicorn docs/rules/expiring-todo-comments.md); `todo_or_die` (github.com/searls/todo_or_die) — до строку
#   тиша, після — помилка на кожному запуску, доки не розібрано. Беремо: явну дату, червоне до розв'язання. Додаємо: ⚠ за 7 дн. (сесії рідкі).
#   Не беремо: пропуск дат у CI / «лише лог у проді» — у нас нагадування і є старт сесії.
# Запуск:  python3 tools/claude-code/deadlines.py check [<репо>] [--today ДД.ММ.РРРР] [--inject]   · python3 tools/claude-code/deadlines.py selftest
#          зуб — DL_INJECT=blind … selftest (сліпий суд → червоніє). Вихід: 0 — прострочених нема · 1 — є ✗ · 2 — виклик неправильний.
import datetime, os, re, subprocess, sys, tempfile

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


def check(repo='.', today=None, inject=False):
    today = today or datetime.date.today()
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
    if inject: s += ' · --inject ' + ('ЗЛОВИВ' if bad else '✗ НЕ ЗЛОВИВ')
    return '\n'.join(lines + [s]), (1 if bad and not inject else 0)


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
    out2, rc2 = check(T, today, inject=True); c.append(('--inject: підкинутий прострочений → ЗЛОВИВ, вихід 0', 'ЗЛОВИВ' in out2 and rc2 == 0))
    for n, ok in c: print(('✓ ' if ok else '✗ ') + n)
    good = sum(ok for _, ok in c); print(f'─── deadlines selftest: {good}/{len(c)} ───'); return 0 if good == len(c) else 1


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['selftest']: sys.exit(selftest())
    if a[:1] != ['check']: print('deadlines.py check [<репо>] [--today ДД.ММ.РРРР] [--inject] | selftest'); sys.exit(2)
    today, rest = None, [x for x in a[1:] if not x.startswith('--')]
    if '--today' in a:
        v = a[a.index('--today') + 1] if a.index('--today') + 1 < len(a) else ''; rest = [x for x in rest if x != v]; m = re.fullmatch(D, v)
        if not m: print('--today ДД.ММ.РРРР'); sys.exit(2)
        today = date(*m.groups())
    out, rc = check(rest[0] if rest else '.', today, '--inject' in a); print(out); sys.exit(rc)
