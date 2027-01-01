#!/usr/bin/env python3
# живе доки: ядро веде журнал гачків `tools/claude-code/hooks/HOOK_JOURNAL.md` зі стелею 24 КБ (handoff_check J_KB · храповик старту commit_files п.14).
# Ротація журналу гачків машиною (EquipLens S41, 22.11.2026; Konst прийняв 💡 «AUTO-1 (б) машиною» з підсиленням: «щоб більше не повторювалося»).
# Закриті рядки §1 → `journal/HOOK_JOURNAL_<РРРР-ММ>.md` (розділ «Рядки з §1 — ротація <дата> (машиною)»). Лишаються: відкриті
# («відкрите», «кандидат», «рішення Konst», «НЕ ЗРОБЛЕНО») і рядки живої сесії (CLAUDE_CODE_REMOTE_SESSION_ID — handoff_check вимагає їх вердикти тут).
# Практика — архів за порогом, відкрите («Unreleased») лишається в живому файлі, зведення дій наприкінці (earlution ai-dev-kit «Changelog archival
#   policy»; GitLab #331794 — 22.11.2026). Не беремо «курування людиною» Keep a Changelog — це журнал перевірок, не реліз-ноти.
#   python3 journal_rotate.py <корінь ядра> [--dry]   → «ротація: перенесено N · лишилось M · X → Y КБ → <архів>»
#   python3 journal_rotate.py selftest
import sys, os, re, datetime, tempfile, shutil

KEEP = re.compile(r'(?i:кандидат|рішення Konst)|НЕ ЗРОБЛЕНО')   # будь-де у вердикті; «НЕ ЗРОБЛЕНО» — лише великими (маркер promise-guard), «не зроблено» в прозі — ні
KEEP_B = re.compile(r'відкрит', re.I)   # лише в жирному вердикті: у прозі «відкрит» — це слова інтерфейсу («відкриття», «відкрита панель») — тримали 4 закриті рядки (EquipLens S61, 05.12)
KEYLEN = 16   # 8 знаків id не унікальні: сесії одного акаунта мають спільний початок (`session_014fR6Ws` — EquipLens S49 · S56 · S60 · S61) — чужі рядки вважались «живими» (S61, 05.12)
J = 'tools/claude-code/hooks/HOOK_JOURNAL.md'


def live_key():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from handoff_check import session_tail   # один розбір (№20)
    tail = session_tail()
    return f'session_{tail[:KEYLEN]}' if tail else None


def rotate(root, dry=False, today=None):
    jp = os.path.join(root, J); t = open(jp, encoding='utf-8').read(); ls = t.split('\n')
    i = next((k for k, l in enumerate(ls) if l.startswith('## §1')), None)
    if i is None: return 'ротація: розділу «## §1» нема — нічого', 0
    key = live_key(); move, keep = [], []
    for k in range(i + 1, len(ls)):
        l = ls[k]
        if not re.match(r'\|\s*\d', l): continue   # лише рядки журналу (дата першою клітинкою); шапка таблиці й текст — на місці
        c = l.split('|'); verdict = c[4] if len(c) > 4 else ''
        bold = ' '.join(re.findall(r'\*\*(.+?)\*\*', verdict))
        (keep if KEEP.search(verdict) or KEEP_B.search(bold) or (key and key in l) else move).append(k)
    if not move: return f'ротація: закритих рядків нема · лишилось {len(keep)}', 0
    d = today or datetime.date.today(); mv = set(move)
    rows = [ls[k] for k in move]; was = len(t.encode()); out = '\n'.join(l for k, l in enumerate(ls) if k not in mv)
    ap = os.path.join(root, 'tools/claude-code/hooks/journal', f'HOOK_JOURNAL_{d:%Y-%m}.md')
    if not dry:
        os.makedirs(os.path.dirname(ap), exist_ok=True)
        old = open(ap, encoding='utf-8').read().rstrip('\n') if os.path.isfile(ap) else \
            f'# Журнал гачків і перевірок — {d:%m.%Y} (ротація з `{J}` §1)\n\nживе доки: живий журнал гачків ядра (історія; нові рядки — лише в HOOK_JOURNAL.md).\nчитається коли: грепом за назвою перевірки чи `session_…` — цілком не читати (M21 doc_health).'
        open(ap, 'w', encoding='utf-8').write(old + f'\n\n## Рядки з §1 — ротація {d:%d.%m.%Y} (машиною, journal_rotate)\n\n'
                                              '| дата | сесія · репо | перевірка | вердикт | що змінено (коміт · тест) |\n|---|---|---|---|---|\n' + '\n'.join(rows) + '\n')
        open(jp, 'w', encoding='utf-8').write(out)
        index_name(root, os.path.relpath(ap, root))
    return f'ротація: перенесено {len(rows)} · лишилось {len(keep)} · {was / 1024:.1f} → {len(out.encode()) / 1024:.1f} КБ → {os.path.relpath(ap, root)}', 0


INDEX = 'kernel/Lens_INDEX.md'


def index_name(root, rel):
    """Новий місяць — новий файл, а гейт (К2) вимагає його назву в індексі: дописуємо поруч з останнім місяцем (01.01.2027 коміт стояв)."""
    ip = os.path.join(root, INDEX)
    if not os.path.isfile(ip): return
    t = open(ip, encoding='utf-8').read(); had = re.findall(r'`tools/claude-code/hooks/journal/HOOK_JOURNAL_\d{4}-\d\d\.md`', t)
    if not had or f'`{rel}`' in t: return
    k = t.rindex(had[-1]) + len(had[-1]); open(ip, 'w', encoding='utf-8').write(t[:k] + f' · `{rel}`' + t[k:])


def selftest():
    bad, cases = 0, []; tmp = tempfile.mkdtemp(prefix='jrot_')
    try:
        os.makedirs(os.path.join(tmp, 'tools/claude-code/hooks'))
        rows = ['| 01.11 | AE S1 `session_aaaaaaaa` | `x` | **справжній:** виправлено | `abc` |',
                '| 02.11 | AE S2 `session_bbbbbbbb` | `y` | **відкрите — кандидат:** ще ні | — |',
                '| 03.11 | AE S3 `session_cccccccc` | `z` | **хибне** | — |',
                '| 04.11 | EquipLens S41 `session_dddddddd0000` | `w` | **справжній** | `def` |',
                '| 05.11 | EquipLens S40 `session_dddddddd` | `v` | **справжні:** відкриття панелі, не зроблено в прозі | — |']
        open(os.path.join(tmp, J), 'w').write('# Журнал\n\n## §1 Журнал\n\n| дата | сесія | перевірка | вердикт | що |\n|---|---|---|---|---|\n' + '\n'.join(rows) + '\n')
        os.makedirs(os.path.join(tmp, 'kernel')); ix = os.path.join(tmp, INDEX); name = '`tools/claude-code/hooks/journal/HOOK_JOURNAL_2026-%s.md`'
        open(ix, 'w').write(f'| журнал (архів — {name % 10}) | далі |\n')
        os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = 'session_dddddddd0000'
        msg, _ = rotate(tmp, today=datetime.date(2026, 11, 22))
        live = open(os.path.join(tmp, J)).read(); arc = open(os.path.join(tmp, 'tools/claude-code/hooks/journal/HOOK_JOURNAL_2026-11.md')).read()
        cases = [('закриті «справжній» і «хибне» → в архів місяця', 'S1 ' in arc and 'S3 ' in arc and 'S1 ' not in live and 'S3 ' not in live),
                 ('чужа сесія з тим самим початком id (8 знаків) і «відкриття» / «не зроблено» в прозі → в архів (S61)', 'S40' in arc and 'S40' not in live),
                 ('відкритий кандидат лишився', 'S2 ' in live and 'S2 ' not in arc),
                 ('рядок живої сесії лишився (його вердикти судить handoff_check тут)', 'S41' in live and 'S41' not in arc),
                 ('шапка таблиці §1 на місці', '| дата | сесія |' in live),
                 ('новий архів місяця — зі способом читання в шапці (M21)', 'читається коли' in arc),
                 ('зведення каже, скільки перенесено й лишилось', 'перенесено 3 · лишилось 2' in msg)]
        msg2, _ = rotate(tmp, today=datetime.date(2026, 11, 22))
        cases.append(('повтор — закритих нема, нічого не міняє', 'закритих рядків нема' in msg2))
        cases.append(('новий місяць названо в індексі раз, поруч з попереднім', open(ix).read() == f'| журнал (архів — {name % 10} · {name % 11}) | далі |\n'))
        for n, ok in cases: bad += not ok; print(f'{"✓" if ok else "✗"} {n}')
    finally:
        shutil.rmtree(tmp, ignore_errors=True); os.environ.pop('CLAUDE_CODE_REMOTE_SESSION_ID', None)
    print(f'─── journal_rotate selftest: {len(cases) - bad}/{len(cases)} ───'); return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print('journal_rotate.py <корінь ядра> [--dry] | selftest'); sys.exit(2)
    if a[0] == 'selftest': sys.exit(selftest())
    m, c = rotate(os.path.abspath(a[0]), dry='--dry' in a); print(m); sys.exit(c)
