#!/usr/bin/env python3
# живе доки: у ядрі є пара приладів, де один пише файл, а другий його судить (SYN-1 §2; бриф `kernel/Lens_SYN-1_brief.md`).
"""Наскрізний тест «два прилади на одному репо» (SYN-1 §2, 09.12.2026, ядро SYN1_0912).

Тест одного приладу не бачить, як цей прилад карає сусіда (тертя 1 і 8: `doc_prune` робив правильну прополку, а гейт і
`route_check` червоніли). Тут кожна пара працює на одному тимчасовому git-репо: перший прилад пише, другий судить.
Кожна пара має зуб: підкинута вада, на якій другий прилад мусить почервоніти, — інакше тест сліпий.
Світ (09.12.2026): consumer-driven contract testing — очікування споживача перевіряються в прогоні постачальника
(microsoft.github.io/code-with-engineering-playbook «CDC testing»). Беремо: справжній суддя судить справжній вихід, без підробок;
прогін — у спільному `selftest_all`, тож правка будь-якого з пари червоніє тут. Не беремо брокер контрактів (Pact): одне репо.

  python3 syn_selftest.py selftest     — усі пари; «✓/✗ назва» і «─── syn_selftest: N/M ───»

Пари (номер — тертя §5 брифу):
  т1  doc_prune → Lens_validate G17 «зник без сліду»       (зуб: без машинного рядка прополки — ✗)
  т8  doc_prune → route_check (карта маршруту, «далі»)      (зуб: лишився не той ✅ — ✗ «далі → нема»)
  т6  selftest_all report → handoff_check (рядки ⚠ selftest) (зуб: число в selftest_counts ще старе — ⚠ є)
Нова пара «прилад пише — інший судить» — рядком сюди тим самим комітом (SYN-1 §3).
"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (HERE, os.path.join(HERE, 'hooks'), os.path.join(ROOT, 'kernel')):
    sys.path.insert(0, p)


def W(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(t)


def git_commit(repo):
    for a in (['init', '-q'], ['add', '-A'], ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'init']):
        subprocess.run(['git', '-C', repo, *a], capture_output=True)


def quiet(fn, *a, **k):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): r = fn(*a, **k)
    return r, b.getvalue()


# ───────── т1: doc_prune → Lens_validate G17 ─────────
Q1 = ('# Ч\n\n## Відкрите\n\n| id | що | стан |\n|---|---|---|\n| `A-1` | відкрите | ○ |\n'
      '| `B-1` | зроблене | ✅ 20.11.2026 |\n| `C-1` | теж | закрито 21.11 |\n')


def t1():
    import doc_prune, Lens_validate as LV
    tmp = tempfile.mkdtemp(prefix='syn1_')
    try:
        qp = os.path.join(tmp, 'kernel', 'X_CHERGA.md'); W(qp, Q1); git_commit(tmp)
        quiet(doc_prune.run, tmp); live = open(qp, encoding='utf-8').read()
        _, out = quiet(LV.g17, tmp, qp)
        pruned = '| `B-1` |' not in live and '| `C-1` |' not in live
        W(qp, doc_prune.MARK.sub('\n', live)); _, out2 = quiet(LV.g17, tmp, qp)   # зуб: прополка без машинного рядка
        return [('т1 doc_prune прибрав ✅ і «закрито» → G17 без ✗ «зник без сліду»', pruned and 'зник без сліду' not in out and '✗' not in out),
                ('т1 зуб: прополка без рядка-сліду → G17 ✗ «зник без сліду» на обидва id', out2.count('зник без сліду') == 2)]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ───────── т8: doc_prune → route_check ─────────
Q8 = """# Черга
**Зараз (S1):** крок ▶ карти маршруту нижче.

#### Маршрут v1 · карта кроків

| крок | що | готово, коли | далі | стан |
|---|---|---|---|---|
| `R-5` | п'яте | зроблено | `R-6` | ✅ 26.11 |
| `R-6` | шосте | зроблено | `N-1` | ✅ 26.11 |
| `N-1` | натив | зроблено | `U-1` | ✅ 26.11 |
| `U-1` | зараз | тест ✓ | `F-1` | ▶ |
| `F-1` | далі | телефон | маршрут v2 | ○ |

### §1 Далі
"""
SUM8 = "# S1\n\n## §0 · ВІДКРИТЕ\n\n1. **Зараз — крок `U-1`.**\n\n## §6\n\n```text\nЗАРАЗ: крок U-1\n```\n"


def t8():
    import doc_prune, route_check
    tmp = tempfile.mkdtemp(prefix='syn8_')
    try:
        qp = os.path.join(tmp, 'lens', 'X_CHERGA.md'); W(qp, Q8)
        W(os.path.join(tmp, 'sessions', 'X_session_summary_S1_T.md'), SUM8); git_commit(tmp)
        quiet(doc_prune.run, tmp); live = open(qp, encoding='utf-8').read()
        r1, _ = quiet(route_check.check, tmp)
        kept = '| `N-1` |' in live and '| `R-5` |' not in live and '| `R-6` |' not in live
        # зуб: старий ключ S48 — лишився перший ✅ (`R-5`, «далі» → прибраний `R-6`)
        W(qp, Q8.replace("| `R-6` | шосте | зроблено | `N-1` | ✅ 26.11 |\n", '').replace("| `N-1` | натив | зроблено | `U-1` | ✅ 26.11 |\n", ''))
        r2, _ = quiet(route_check.check, tmp)
        return [('т8 doc_prune лишив нижчий ✅ однієї дати → route_check ✗ 0', kept and r1 is not None and not r1['bad']),
                ('т8 зуб: лишився не той ✅ («далі» → прибраний крок) → route_check ✗', r2 is not None and any('R-6' in x for x in r2['bad']))]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ───────── т6: selftest_all report → handoff_check ─────────
LINE6 = '⚠ three.sh selftest: пунктів ✓ 3, у selftest_counts.json 1 — підніми число тим самим комітом'


def t6():
    import handoff_check
    tmp = tempfile.mkdtemp(prefix='syn6_'); keep = {k: os.environ.get(k) for k in ('LENS_SELFTEST_LOG', 'LENS_SELFTEST_COUNTS', 'CLAUDE_CODE_SESSION_ID')}
    try:
        lg, cn = os.path.join(tmp, 'st.log'), os.path.join(tmp, 'counts.json')
        os.environ.update(LENS_SELFTEST_LOG=lg, LENS_SELFTEST_COUNTS=cn, CLAUDE_CODE_SESSION_ID='')

        def seen(count):
            W(cn, json.dumps({'three.sh selftest': count})); W(lg, 'selftest: 1/1\n' + LINE6 + '\n')
            rows, _ = quiet(handoff_check.hooks_journal, [tmp])
            return any('підніми число' in m for _, m in rows)
        return [('т6 число вже підняте після прогону → handoff_check без ⚠ «підніми число»', not seen(3)),
                ('т6 зуб: число в selftest_counts ще старе → handoff_check показує ⚠', seen(1))]
    finally:
        for k, v in keep.items():
            if v is None: os.environ.pop(k, None)
            else: os.environ[k] = v
        shutil.rmtree(tmp, ignore_errors=True)


def selftest():
    cases = []
    for t in (t1, t8, t6):
        try: cases += t()
        except Exception as e: cases.append((f'{t.__name__}: впав — {type(e).__name__}: {e}', False))
    bad = 0
    for n, ok in cases: bad += not ok; print(f'{"✓" if ok else "✗"} {n}')
    print(f'─── syn_selftest: {len(cases) - bad}/{len(cases)} ───'); return 1 if bad else 0


if __name__ == '__main__':
    if sys.argv[1:2] == ['selftest']: sys.exit(selftest())
    print(__doc__); sys.exit(2)
