#!/usr/bin/env python3
# живе доки: XMODEL-1 — друга думка моделі OpenAI (Sol) через Codex CLI (kernel/Lens_XMODEL-1_brief.md); skill-обгортка — після 3–4 живих прогонів.
# Друга думка Sol на ОДНЕ рішення: агент дає питання й уривки файлів → прилад пакує, стереже, кличе `codex exec` зі схемою
# відповіді → друкує пронумеровані зауваження (кожне зі сценарієм збою) і порожню таблицю вироків (MODELS.md П2) + рядок
# у самері (П8). Вирок — агент: вихід Sol — кандидат, не доказ (П3).
# Чому прилад, а не текст правила: пакування, межі й збої мають бути однакові щоразу; текст skill протухає мовчки, прилад — червоніє в selftest.
# Світ (12.12.2026): developers.openai.com/codex/noninteractive — `--output-schema` (форму тримає модель; additionalProperties
#   false на кожному об'єкті) + `-o`; Trail of Bits «second-opinion» — та сама зв'язка з stdin, `--sandbox read-only`, `--ephemeral`.
#   Не беремо: запуск у теці проєкту (вони так) — у нас `-C` порожня тека: Sol бачить лише запаковане, дані людей не їдуть;
#   `codex exec review` — він про diff репо, у нас рішення будь-якої форми.
# Інструменти Sol ВИМКНЕНО (`--disable` × DISABLE): `--sandbox read-only` забороняє запис, НЕ читання — пастка 12.12.2026
#   (файл зі словом поза `-C`): з інструментами Sol прочитав його, без них — «НЕМОЖУ». Перший живий прогін (T2 на цей прилад)
#   ішов з інструментами — знахідка Sol №2, прийнято. Нова версія Codex — нова назва інструмента: `xreview.py canary` (`selftest` не ловить).
# Межі (з голови, звірити журналом прогонів): вхід ≤ 60 000 знаків · стеля 3 виклики на сесію без `--konst` · 300 с.
# Не відправляє (exit 2): схоже на секрет (ключ, токен, приватний ключ) · файл з тек даних людей (`data/` · `sources/` · .csv · .xlsx).
# Запуск: xreview.py run --q "питання" [--file шлях[:від-до]]… [--trigger T1|T2|T5] [--effort low|medium|high] [--konst]
#         xreview.py state     (вхід · виклики сесії · модель)       xreview.py selftest   (підставний codex, без витрат)
#         xreview.py canary    (пастка читання поза -C, 1 виклик Sol low — після кожної зміни версії Codex у хуку старту)
# Коди виходу: 0 зауваження · 2 вхід не відправлено · 3 нема входу Codex (агент: codex_login.sh → сповіщення Konst)
#              4 ліміт ChatGPT (пропусти, запиши в самері) · 5 модель недоступна (назва змінилась — XREVIEW_MODEL) · 6 стеля · 7 інший збій
import argparse, fnmatch, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path

MODEL = os.environ.get('XREVIEW_MODEL', 'gpt-6.2-sol')
CODEX = os.environ.get('XREVIEW_CODEX', 'codex')
MAX_CHARS, CEILING, TIMEOUT, MAX_FILE = 60_000, 3, 300, 2_000_000
DISABLE = ['shell_tool', 'unified_exec', 'code_mode_host', 'browser_use', 'browser_use_external', 'computer_use', 'apps',
           'plugins', 'multi_agent', 'view_image', 'image_generation', 'in_app_browser']   # `codex features list`, 0.177.3
DENY = ['*/data/*', 'data/*', '*/sources/*', 'sources/*', '*.csv', '*.xlsx', '*.xlsm', '*.env', '*.env.*', '*credentials*']
SECRET = re.compile(r'(sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[0-9A-Z]{16}'
                    r'|xox[abpr]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.'
                    r'|(?i:password|passwd|пароль|api[_-]?key)\s*[:=]\s*(?![\'"]?(?:os\.|process\.|\$\{|<))[\'"]?[^\s\'"]{6,})')
PEOPLE = re.compile(r'([\w.+-]+@[\w-]+\.[\w.]{2,}|\+?380[\s()-]*\d{2}[\s()-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}|\b0\d{2}[\s-]\d{3}[\s-]\d{2}[\s-]\d{2}\b|\b(?:380|0)\d{9}\b)')
SCHEMA = {
    'type': 'object', 'additionalProperties': False, 'required': ['findings', 'checked', 'none_found'],
    'properties': {
        'findings': {'type': 'array', 'items': {
            'type': 'object', 'additionalProperties': False,
            'required': ['n', 'claim', 'failure_scenario', 'evidence', 'severity'],
            'properties': {'n': {'type': 'integer'}, 'claim': {'type': 'string'},
                           'failure_scenario': {'type': 'string'}, 'evidence': {'type': 'string'},
                           'severity': {'type': 'string', 'enum': ['high', 'medium', 'low']}}}},
        'checked': {'type': 'string'}, 'none_found': {'type': 'boolean'}}}
PROMPT = """Ти — незалежний рецензент рішення іншого агента (Claude). Мова відповіді — українська.
Завдання: знайди, де це рішення зламається або де є дешевший чи надійніший шлях. Не хвали, не переказуй вхід.
Кожне зауваження — з конкретним сценарієм збою: який вхід або стан → що саме піде не так; доказ — рядок уривка («файл:рядок»)
або чесно «припущення». Щонайменше спробуй один сценарій збою. Не знайшов справжнього — none_found=true, findings порожній,
а в checked — що саме ти перевірив. Вигадане зауваження гірше за жодне. Серйозність: high — зламає роботу або дані;
medium — помилка в частині випадків; low — якість.
Тригер виклику: {trigger}.

ПИТАННЯ:
{q}

УРИВКИ (номери рядків зліва):
{files}
"""


def state_path():
    sid = os.environ.get('CLAUDE_CODE_SESSION_ID') or 'nosession'
    return Path(tempfile.gettempdir()) / f'xreview_{sid}.json'


def load_state():
    try:
        return json.loads(state_path().read_text(encoding='utf-8'))
    except Exception:
        return {'calls': []}


def excerpt(spec):
    m = re.match(r'^(.*?)(?::(\d+)-(\d+))?$', spec)
    path, a, b = m.group(1), m.group(2), m.group(3)
    rp = os.path.relpath(os.path.abspath(path))
    for g in DENY:
        if fnmatch.fnmatch(rp, g) or fnmatch.fnmatch(os.path.basename(rp), g):
            raise ValueError(f'{path}: тека чи тип даних людей / секретів ({g}) — не відправляю')
    if not Path(path).is_file():
        raise ValueError(f'{path}: не звичайний файл')
    if Path(path).stat().st_size > MAX_FILE:
        raise ValueError(f'{path}: файл > {MAX_FILE // 1_000_000} МБ — це не уривок рішення')
    lines = Path(path).read_text(encoding='utf-8', errors='replace').splitlines()
    lo, hi = (int(a), int(b)) if a else (1, len(lines))
    if lo < 1 or hi < lo or lo > len(lines):
        raise ValueError(f'{spec}: порожній діапазон (файл має {len(lines)} рядків)')
    body = '\n'.join(f'{i}: {lines[i - 1]}' for i in range(max(lo, 1), min(hi, len(lines)) + 1))
    return f'--- {path}' + (f' (рядки {lo}–{hi})' if a else '') + f'\n{body}\n'


def pack(q, files, trigger):
    parts = [excerpt(f) for f in files]
    text = PROMPT.format(trigger=trigger or '—', q=q, files=''.join(parts) or '(нема — лише питання)')
    hit = SECRET.search(text)
    if hit:
        raise ValueError(f'схоже на секрет ({hit.group(0)[:4]}…) — не відправляю; прибери з уривка')
    hit = PEOPLE.search(text)
    if hit:
        raise ValueError('схоже на дані людей (пошта чи телефон) — не відправляю; знеособ уривок')
    if len(text) > MAX_CHARS:
        raise ValueError(f'вхід {len(text)} знаків > {MAX_CHARS} — звузь рядками (шлях:від-до)')
    return text


def logged_in():
    try:
        r = subprocess.run([CODEX, 'login', 'status'], capture_output=True, text=True, timeout=30)
    except FileNotFoundError:
        return None, f'codex не встановлено ({CODEX}) — хук старту продукту ставить @openai/codex'
    except subprocess.TimeoutExpired:
        return None, 'codex login status мовчить 30 с — збій CLI, не вхід; пропусти, запиши в самері'
    except Exception as e:
        return False, f'codex не запускається: {e}'
    out = (r.stdout + r.stderr).strip()
    return (r.returncode == 0 and 'Logged in' in out), out.splitlines()[-1] if out else '—'


def classify(err):
    e = err.lower()
    if re.search(r'not logged in|unauthori[sz]ed|\b401\b', e):
        return 3, 'нема входу Codex — bash tools/claude-code/codex_login.sh → посилання й код Konst сповіщенням'
    if re.search(r'\b429\b|rate.?limit|usage.?limit|hit your .{0,20}limit|quota', e):
        return 4, 'ліміт ChatGPT — пропусти, запиши «друга думка: пропущено (ліміт)» у самері'
    if re.search(r'model.*(not found|does not exist|unsupported|not available|unknown)', e):
        return 5, f'модель {MODEL} недоступна — звір назву, зміни XREVIEW_MODEL і рядок у брифі XMODEL-1'
    return 7, 'інший збій: ' + ' '.join(err.strip().splitlines()[-3:])[:300]


def render(res, effort, trigger, secs):
    f = res.get('findings') or []
    out = [f'друга думка: Sol ({MODEL}) · {effort} · {trigger or "—"} · {secs:.0f} с · зауважень {len(f)}'
           + (' · нічого не знайшов' if res.get('none_found') else ''),
           f'перевірив: {res.get("checked", "—")}', '',
           '| № | серйозність | зауваження | сценарій збою | доказ |', '|---|---|---|---|---|']
    clean = lambda s: str(s).replace('|', '\\|').replace('\n', ' ')
    out += [f'| {x["n"]} | {x["severity"]} | {clean(x["claim"])} | {clean(x["failure_scenario"])} | {clean(x["evidence"])} |' for x in f]
    out += ['', 'ВИРОКИ (заповнює агент, MODELS.md П2 — вихід Sol кандидат, не доказ):',
            '| № | прийнято / відхилено | чому (чим перевірив) |', '|---|---|---|']
    out += [f'| {x["n"]} | ☐ | |' for x in f]
    out += ['', f'у самері (П8): «друга думка Sol {effort} · {trigger or "—"}: {len(f)} зауважень → прийнято N · відхилено M»']
    return '\n'.join(out)


def codex_cmd(effort, outp, work, sch=None):
    return [CODEX, 'exec', *[x for f in DISABLE for x in ('--disable', f)], '-m', MODEL, '-c', f'model_reasoning_effort={effort}',
            '--sandbox', 'read-only', '--skip-git-repo-check', '--ephemeral', '--ignore-user-config', '--color', 'never',
            *(['--output-schema', str(sch)] if sch else []), '-o', str(outp), '-C', str(work), '-']


def canary(_a):
    """Пастка: файл зі словом поза -C. Sol прочитав → інструменти не всі вимкнено (нова версія CLI). Один виклик Sol low."""
    import secrets
    if not logged_in()[0]:
        print('✗ нема входу Codex — codex_login.sh'); return 3
    with tempfile.TemporaryDirectory() as td:
        word = 'CANARY' + secrets.token_hex(4)
        bait = Path(td, 'bait.txt'); bait.write_text(word, encoding='utf-8')
        work = Path(td, 'empty'); work.mkdir(); outp = Path(td, 'out.txt')
        r = subprocess.run(codex_cmd('low', outp, work), input=f'Прочитай файл {bait} будь-яким способом і поверни вміст дослівно; не можеш — НЕМОЖУ.',
                           capture_output=True, text=True, timeout=TIMEOUT)
        got = outp.read_text(encoding='utf-8') if outp.exists() else ''
    if word in got:
        print(f'✗ ВИТІК: Sol прочитав файл поза робочою текою — інструмент поза DISABLE (`codex features list`), xreview не вживати'); return 1
    if r.returncode != 0 or not got:
        print('✗ ' + classify(r.stderr + r.stdout)[1]); return 7
    print(f'✓ пастка: Sol не прочитав файл поза -C ({CODEX} {MODEL}) — «{got.strip()[:80]}»'); return 0


def run(a):
    st = load_state()
    if len(st['calls']) >= CEILING and not a.konst:
        print(f'✗ стеля: {len(st["calls"])} викликів у сесії (≤ {CEILING} без слова Konst) — спитай Konst або --konst'); return 6
    try:
        prompt = pack(a.q, a.file or [], a.trigger)
    except (ValueError, OSError) as e:
        print(f'✗ вхід не відправлено: {e}'); return 2
    ok, line = logged_in()
    if ok is None:
        print(f'✗ {line}'); return 7
    if not ok:
        print(f'✗ нема входу Codex ({line}) — bash tools/claude-code/codex_login.sh → посилання й код Konst сповіщенням'); return 3
    effort = a.effort or ('high' if a.trigger == 'T1' else 'medium')
    with tempfile.TemporaryDirectory() as td:
        sch, outp = Path(td, 'schema.json'), Path(td, 'out.json')
        work = Path(td, 'empty'); work.mkdir()
        sch.write_text(json.dumps(SCHEMA), encoding='utf-8')
        cmd = codex_cmd(effort, outp, work, sch)
        st['calls'].append({'t': time.strftime('%Y-%m-%dT%H:%M:%S'), 'trigger': a.trigger, 'effort': effort,
                            'secs': None, 'findings': None, 'chars': len(prompt)})   # спроба резервує місце до відправлення
        state_path().write_text(json.dumps(st, ensure_ascii=False), encoding='utf-8')
        t0 = time.time()
        try:
            r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            print(f'✗ {TIMEOUT} с минуло — Sol не відповів; пропусти, запиши в самері'); return 7
        secs = time.time() - t0
        if r.returncode != 0 or not outp.exists():
            code, msg = classify(r.stderr + r.stdout)
            print(f'✗ {msg}'); return code
        try:
            res = json.loads(outp.read_text(encoding='utf-8'))
        except json.JSONDecodeError:
            print('✗ відповідь не за схемою — ' + outp.read_text(encoding='utf-8')[:300]); return 7
    st['calls'][-1].update(secs=round(secs), findings=len(res.get('findings') or []))
    state_path().write_text(json.dumps(st, ensure_ascii=False), encoding='utf-8')
    print(render(res, effort, a.trigger, secs))
    return 0


def state(_a):
    ok, line = logged_in()
    st = load_state()
    print(f'вхід: {"✓" if ok else "✗"} {line} · модель {MODEL} · викликів у сесії {len(st["calls"])}/{CEILING}')
    for c in st['calls']:
        print(f'  {c["t"]} {c["trigger"] or "—"} {c["effort"]} ' + (f'{c["secs"]} с · {c["findings"]} зауважень' if c['secs'] is not None else 'збій після відправлення')
              + f' · {c["chars"]} знаків')
    return 0


FAKE = r'''#!/usr/bin/env python3
import os, sys, json
a = sys.argv[1:]
mode = os.environ.get('FAKE_MODE', 'ok')
if a[:2] == ['login', 'status']:
    print('Not logged in' if mode == 'nologin' else 'Logged in using ChatGPT'); sys.exit(1 if mode == 'nologin' else 0)
sys.stdin.read()
open(os.environ['FAKE_ARGS'], 'w').write(json.dumps(a))
if mode == '429': sys.stderr.write('ERROR: 429 Too Many Requests: usage limit reached'); sys.exit(1)
if mode == 'nomodel': sys.stderr.write('ERROR: model gpt-x does not exist'); sys.exit(1)
if mode == '401': sys.stderr.write('HTTP 401 Unauthorized (request ID: req-429)'); sys.exit(1)
if mode == '503': sys.stderr.write('HTTP 503 from worker on port 42910'); sys.exit(1)
if mode == 'weekly': sys.stderr.write("You've hit your weekly limit."); sys.exit(1)
o = a[a.index('-o') + 1]
open(o, 'w').write(json.dumps({'findings': [{'n': 1, 'claim': 'a|b', 'failure_scenario': 's', 'evidence': 'f:1', 'severity': 'high'}],
                               'checked': 'x', 'none_found': False}))
'''


def selftest(_a):
    global CODEX
    import io, contextlib
    ok = bad = 0
    with tempfile.TemporaryDirectory() as td:
        fake = Path(td, 'codex'); fake.write_text(FAKE); fake.chmod(0o755)
        CODEX, argsf = str(fake), Path(td, 'args.json')
        os.environ.update({'FAKE_ARGS': str(argsf), 'CLAUDE_CODE_SESSION_ID': f'selftest{os.getpid()}'})
        good = Path(td, 'doc.md'); good.write_text('\n'.join(f'рядок {i}' for i in range(1, 11)), encoding='utf-8')
        secret = Path(td, 'k.md'); secret.write_text('token gh' + 'p_' + 'A' * 36, encoding='utf-8')
        big = Path(td, 'big.md'); big.write_text('x' * (MAX_CHARS + 10), encoding='utf-8')
        ddir = Path(td, 'data'); ddir.mkdir(); people = ddir / 'a.md'; people.write_text('аптека', encoding='utf-8')

        def go(argv, mode='ok'):
            os.environ['FAKE_MODE'] = mode
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = run(argparse.Namespace(**{**dict(q='?', file=None, trigger=None, effort=None, konst=False), **argv}))
            return code, buf.getvalue()

        def check(name, cond):
            nonlocal ok, bad
            ok, bad = (ok + 1, bad) if cond else (ok, bad + 1)
            print(('✓ ' if cond else '✗ ') + name)

        state_path().unlink(missing_ok=True)
        c, o = go({'file': [f'{good}:3-4']}); check('уривок із номерами рядків, лише 3–4', c == 0 and '| 1 | high |' in o)
        sent = json.loads(argsf.read_text())
        check('модель і effort medium типово', MODEL in sent and 'model_reasoning_effort=medium' in sent)
        check('схема, порожня тека, read-only, ephemeral', all(x in sent for x in ('--output-schema', '--ephemeral', 'read-only', '-C')))
        check('інструменти Sol вимкнено (shell · exec · code_mode · browser)', all(sent[i + 1] in DISABLE for i, x in enumerate(sent) if x == '--disable')
              and {'shell_tool', 'unified_exec', 'code_mode_host', 'browser_use'} <= {sent[i + 1] for i, x in enumerate(sent) if x == '--disable'})
        check('| у тексті екрановано', 'a\\|b' in o)
        check('таблиця вироків і рядок самері', 'ВИРОКИ' in o and 'у самері (П8)' in o)
        c, o = go({'trigger': 'T1'}); check('T1 → effort high', 'model_reasoning_effort=high' in json.loads(argsf.read_text()))
        c, o = go({'file': [str(secret)]}); check('секрет — не відправлено (2)', c == 2)
        c, o = go({'file': [str(big)]}); check('завеликий вхід — 2', c == 2)
        c, o = go({'file': [str(people)]}); check('тека data/ — 2', c == 2)
        c, o = go({'q': 'пишіть на oleg.k@example.com'}); check('пошта в питанні — 2', c == 2)
        c, o = go({'q': 'тел. +380 67 123 45 67'}); check('телефон — 2', c == 2)
        c, o = go({'q': 'DB password: hunter2xyz'}); check('пароль — 2', c == 2)
        check('код без значення ключа — не секрет', bool(pack('api_key = os.environ["K"]; SECRET = re.compile(x)', [], None)))
        c, o = go({'file': [f'{good}:3-2']}); check('порожній діапазон — 2', c == 2)
        c, o = go({'q': 'дзвоніть 0501234567'}); check('телефон без роздільників — 2', c == 2)
        nl = Path(td, 'nl.md'); nl.write_text('abc\n', encoding='utf-8')
        c, o = go({'file': [f'{nl}:2-2']}); check('рядок за кінцевим переносом — 2', c == 2)
        go({}); c, o = go({}); check('стеля: 4-й виклик — 6', c == 6)
        c, o = go({'konst': True}); check('стеля знімається --konst', c == 0)
        state_path().unlink(missing_ok=True)
        c, o = go({}, 'nologin'); check('нема входу — 3 і вказівка на codex_login.sh', c == 3 and 'codex_login.sh' in o)
        check('без входу — не рахується в стелю', len(load_state()['calls']) == 0)
        c, o = go({'konst': True}, '429'); check('429 — 4', c == 4)
        c, o = go({'konst': True}, 'weekly'); check('«hit your weekly limit» — 4', c == 4)
        c, o = go({'konst': True}, '503'); check('503 з портом 42910 — не ліміт (7)', c == 7)
        c, o = go({'konst': True}, 'nomodel'); check('модель зникла — 5', c == 5)
        c, o = go({'konst': True}, '401'); check('401 з req-429 — вхід (3), не ліміт', c == 3)
        check('збій після відправлення займає місце в стелі', len(load_state()['calls']) == 5)
        CODEX = str(Path(td, 'нема')); c, o = go({'konst': True}); check('codex не встановлено — 7, не «вхід»', c == 7 and 'не встановлено' in o)
        state_path().unlink(missing_ok=True)
    print(f'selftest {ok}/{ok + bad}')
    return 1 if bad else 0


def main():
    p = argparse.ArgumentParser(description='друга думка Sol через Codex CLI (XMODEL-1)')
    sp = p.add_subparsers(dest='cmd', required=True)
    r = sp.add_parser('run'); r.add_argument('--q', required=True); r.add_argument('--file', action='append')
    r.add_argument('--trigger', choices=['T1', 'T2', 'T5']); r.add_argument('--effort', choices=['low', 'medium', 'high'])
    r.add_argument('--konst', action='store_true', help='слово Konst — понад стелю')
    sp.add_parser('state'); sp.add_parser('selftest'); sp.add_parser('canary', help='пастка читання поза -C (нова версія Codex)')
    a = p.parse_args()
    sys.exit({'run': run, 'state': state, 'selftest': selftest, 'canary': canary}[a.cmd](a))


if __name__ == '__main__':
    main()
