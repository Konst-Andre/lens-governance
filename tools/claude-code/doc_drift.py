#!/usr/bin/env python3
# doc_drift — Haiku-звірка описів на ревізії: пари «опис ↔ змінений у сесії код» → «суперечить / застаріло / ок» з ДОСЛІВНОЮ цитатою опису.
# живе доки: ревізія (`handoff_check revision`) дає ⚠ «описи, що згадують змінений код, але не мінялись», і хтось має їх прочитати
#   (Konst 24.11.2026, ядро AUDIT: «крок ревізії — найсильніше місце для Haiku… розвинь у чітку дію інструментом»).
# Чому так (практика 24.11.2026): дешевий детермінований відбір кандидатів + LLM-суддя + рішення людини — DocPulse (github.com/YoniRaviv/DocPulse:
#   граф зв'язків → підозрілі розділи → LLM-верифікатор; режим `--suspects-only` без моделі = наш `--dry`), understandingdata.com «Doc Drift
#   Detection in CI»; «LLM не годиться як самостійний детектор дрейфу» (arxiv 2604.03447) → Haiku лише позначає, вирок — Opus, читаючи свої рядки.
#   Не беремо: автоправки (DocPulse комітить сам) — правка опису йде звичайним ходом агента.
# Відбір пар — `handoff_check.stale_docs` (одне правило з ⚠ ревізії). Модель — haiku effort medium (замовчування; low — лише механіка), без інструментів, один виклик на всі пари
#   (податок старту ≈ 17 тис. без інструментів — замір 24.11); цитата, якої нема в описі дослівно, — «?», не ⚠ (зуб на вигадку моделі).
# Запуск:  python3 tools/claude-code/doc_drift.py run [<репо>] [--dry] [--max N]   (перед run — у чат: модель · effort · навіщо)
#          auto — кличе handoff_check revision сам (фоном, кеш за вмістом пар; «так» Konst 07.12 — модель і ціна названі тут: haiku medium, ≈ $0.01)
#          python3 tools/claude-code/doc_drift.py selftest
# Вихід: 0 — звірено (⚠ — порада, не гейт) · 1 — відповідь моделі не прочитана · 2 — виклик неправильний.
import json, os, re, shlex, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handoff_check as hc

MODEL, EFFORT, MAX = 'haiku', 'medium', 25   # medium — замовчування Haiku; звірка — судження, не механіка (Konst 24.11: «low обрізав їй міркування»)
VERDICTS = ('суперечить', 'застаріло', 'ок', 'не стосується')

def tail():
    return os.environ.get('LENS_DD_TAIL') or hc.mine_tail()

def snippets(text, c, n=2, width=700):
    out = []
    for i, ln in enumerate(text.split('\n'), 1):
        k = ln.find(c) if c in ln else ln.find(os.path.basename(c))
        if k < 0: continue
        a = max(0, k - width // 2); out.append((i, ln[a:a + width]))
        if len(out) >= n: break
    return out

def change(repo, t, c):
    subj = hc.git(repo, 'log', f'--grep=session_{t}', '--format=%h %s', '--', c).split('\n')
    shas = [x.split()[0] for x in subj if x]
    diff = ''
    if shas:
        d = hc.git(repo, 'diff', f'{shas[-1]}^', shas[0], '--', c)
        diff = '\n'.join(l for l in d.split('\n') if l[:1] in '+-' and not l.startswith(('+++', '---')))[:2500]
    return [x[:300] for x in subj if x][:6], diff

def pairs(repo, t, mx=MAX):
    code, stale = hc.stale_docs(repo, t)
    out = []
    for d in sorted(stale, key=lambda d: -len(stale[d])):
        txt = open(os.path.join(repo, d), encoding='utf-8').read()
        for c in stale[d]:
            sn = snippets(txt, c)
            if sn: out.append({'doc': d, 'code': c, 'lines': sn})
            if len(out) >= mx: return code, out
    return code, out

def prompt(repo, t, ps):
    ch, blocks = {}, []
    for p in ps:
        if p['code'] not in ch: ch[p['code']] = change(repo, t, p['code'])
    for c, (subj, diff) in ch.items():
        blocks.append(f"### Код `{c}` — коміти сесії:\n" + '\n'.join(subj) + f"\nЗміни (+/−):\n{diff or '(дифу нема)'}")
    for i, p in enumerate(ps, 1):
        blocks.append(f"### Пара {i}: опис `{p['doc']}` згадує `{p['code']}`\n" + '\n'.join(f"[рядок {n}] {s}" for n, s in p['lines']))
    return ("Ти звіряєш описи з кодом. Нижче — що змінилось у коді за сесію, і рядки документів, що цей код згадують.\n"
            "Для КОЖНОЇ пари: чи рядок опису після цих змін іще правдивий? Вердикт одне з: суперечить · застаріло · ок · не стосується "
            "(«не стосується» — рядок згадує файл, але не описує змінену поведінку). Цитата — ДОСЛІВНИЙ шматок рядка опису (10–25 слів), "
            "не переказ: її перевірять пошуком. Відповідь — лише JSON-масив без тексту довкола: "
            '[{"pair": 1, "line": <номер рядка>, "verdict": "...", "quote": "...", "why": "одне речення"}]\n\n' + '\n\n'.join(blocks))

def model_argv(model=MODEL, effort=EFFORT):
    return ['claude', '-p', '--model', model, '--effort', effort, '--tools', '', '--output-format', 'json',
            '--max-turns', '1', '--setting-sources', 'local', '--no-session-persistence']

def ask(text, model=MODEL, effort=EFFORT):
    cmd = os.environ.get('LENS_DD_CMD')
    argv = shlex.split(cmd) if cmd else model_argv(model, effort)
    r = subprocess.run(argv, input=text, capture_output=True, text=True, timeout=600)
    try: out = json.loads(r.stdout); res, cost = out.get('result', ''), out.get('total_cost_usd')
    except ValueError: res, cost = r.stdout, None
    m = re.search(r'\[.*\]', res or '', re.S)
    try: return json.loads(m.group(0)) if m else None, cost
    except ValueError: return None, cost

def norm(s): return re.sub(r'\s+', ' ', s or '').strip().strip('`«»"\'').strip()

# Реєстр вироків (ядро 07.12.2026, самері AUDIT_0712 §0.1 п.3-а — слово Konst «одне й те саме декілька разів»): хибний кандидат, уже
#   прочитаний, не повертається щоревізії. Рядок `| `опис` | `код` | якір | чому · дата |` у REG репо; знімає кандидата, лише коли опис і код
#   ті самі, а якір дослівно є і в описі, і в цитаті моделі — змінився опис (якір зник) → кандидат вертається. Як «Вирішено — не пропонувати»
#   аудиту (`kernel/Lens_AUDIT.md`). Практика 07.12.2026: detect-secrets `.secrets.baseline` — розібрані знахідки з позначкою `is_secret: false`
#   за хешем, нові не позначені ловляться далі (github.com/Yelp/detect-secrets; IBM/networking-go-sdk #152). Беремо: файл у репо з причиною,
#   якір замість хешу; не беремо: вимкнення пари чи правила цілком.
REG = os.path.join('.claude', 'doc_drift_verdicts.md')

def registry(repo):
    f = os.path.join(repo, REG)
    if not os.path.isfile(f) or os.environ.get('DD_INJECT') == 'reg': return []   # зуб: реєстр не читається
    out = []
    for ln in open(f, encoding='utf-8'):
        c = [x.strip() for x in ln.strip().strip('|').split('|')]
        if len(c) >= 4 and c[0].startswith('`') and c[1].startswith('`'): out.append((c[0].strip('`'), c[1].strip('`'), norm(c[2])))
    return out

def run(repo='.', dry=False, mx=MAX):
    t = tail()
    if not t: return 'ⓘ сесію не визначено (CLAUDE_CODE_REMOTE_SESSION_ID) — нема з чим звіряти', 0
    code, ps = pairs(repo, t, mx)
    if not code: return 'ⓘ змін коду в комітах сесії нема — описам нема від чого відставати', 0
    if not ps: return f'✓ описів, що згадують змінений код ({len(code)} файлів) і не мінялись, нема', 0
    text = prompt(repo, t, ps)
    if dry:
        return (f'пар {len(ps)} (код {len(code)} файлів) · запит ≈ {len(text.encode()) * 10 // 34 // 1000} тис. токенів (3,4 байта на токен) — моделі не кличу\n' +
                '\n'.join(f"  {p['doc']}:{p['lines'][0][0]} ↔ {p['code']}" for p in ps)), 0
    ans, cost = ask(text)
    if ans is None: return '✗ відповідь моделі не JSON — звір описи сам (пари: --dry)', 1
    L, bad, odd, known, reg = [], 0, 0, 0, registry(repo)
    for a in ans:
        try: p = ps[int(a.get('pair', 0)) - 1]
        except (ValueError, IndexError): odd += 1; continue
        v, q = a.get('verdict', ''), norm(a.get('quote'))
        if v not in ('суперечить', 'застаріло'): continue
        body = norm(open(os.path.join(repo, p['doc']), encoding='utf-8').read())
        if not q or q not in body:
            odd += 1; L.append(f"? {p['doc']}:{a.get('line', '?')} — модель каже «{v}», але цитати в описі нема дослівно — прочитай рядок сам ({p['code']})"); continue
        if any(d == p['doc'] and c == p['code'] and k and k in body and k in q for d, c, k in reg): known += 1; continue
        bad += 1; L.append(f"⚠ {p['doc']}:{a.get('line', '?')} — {v}: «{q[:160]}» — {a.get('why', '')[:200]} (код: {p['code']})")
    head = f"звірка описів (haiku {EFFORT}): пар {len(ps)} · ⚠ {bad} · ? {odd}" + (f" · знято реєстром {known} ({REG})" if known else '') + (f" · ≈${cost:.3f}" if isinstance(cost, (int, float)) else '')
    tailline = '— ⚠ і ? прочитай сам (Read offset/limit) і виправ опис або назви, чому він правий; модель — кандидат, не вирок' if L else '— суперечностей не знайдено'
    return '\n'.join([head] + L + [tailline]), 0

# ── auto (Konst 07.12.2026, 💡 Б1 «так»): ревізія сама кличе звірку — ⚠ «описи відстають» більше не лишається «не перевіряв» (урок REV7_0612 хід 28).
#   Гачки мають стелю 30 с, Haiku — до хвилини → фоном: ключ — вміст файлів пар (git hash-object опису й коду), кеш у /tmp; той самий ключ —
#   нового виклику нема (≈ $0.01 лише коли змінився опис чи код пари). Практика 07.12.2026: хеш вмісту перед LLM — кличемо лише на зміні
#   (dev.to rickcogley «Who moved my settings»); спершу дешевий скрипт, потім LLM-суддя (tessl.io «stop your docs drifting»). Не беремо: блок
#   злиття на розбіжності — Haiku лише позначає. Вимкнути: LENS_DRIFT_AUTO=0 (у selftest-ах вимкнено через LENS_NO_SELFTEST).
def cache_path(repo, ps):
    import hashlib
    files = sorted({p['doc'] for p in ps} | {p['code'] for p in ps} | {REG})   # реєстр — у ключі: новий вирок діє одразу
    blobs = hc.git(repo, 'hash-object', *[f for f in files if os.path.isfile(os.path.join(repo, f))]) if files else ''
    k = hashlib.sha1((json.dumps([[p['doc'], p['code']] for p in ps]) + blobs).encode()).hexdigest()[:12]
    return os.path.join(os.environ.get('LENS_DRIFT_DIR', '/tmp'), f'lens-drift-{k}.txt')

def auto(repo='.', spawn=True):
    """→ (знак, рядок) для ревізії або None (вимкнено / пар нема). Не чекає моделі: є кеш — читає, нема — пускає фоном."""
    if os.environ.get('LENS_DRIFT_AUTO') == '0' or (os.environ.get('LENS_NO_SELFTEST') and not os.environ.get('LENS_DRIFT_FORCE')): return None
    t = tail()
    if not t: return None
    _, ps = pairs(repo, t)
    if not ps: return None
    cp = cache_path(repo, ps)
    if os.path.isfile(cp):
        L = open(cp, encoding='utf-8').read().strip().split('\n'); head = L[0] if L else ''
        hits = [l[2:].split(' — ')[0] for l in L if l.startswith(('⚠ ', '? '))]
        if os.environ.get('DD_INJECT') == 'auto': hits = []   # зуб: кеш не читається
        if hits: return ('⚠', f'{head} → кандидати: ' + ' · '.join(hits[:6]) + f' — прочитай рядки й виправ або назви, чому правий (вивід: `{cp}`)')
        return ('ⓘ', head + ' — суперечностей не знайдено (модель — кандидат, не вирок)')
    if os.path.exists(cp + '.lock'): return ('ⓘ', 'звірка описів Haiku йде фоном — наступна ревізія покаже вердикт')
    if spawn:
        open(cp + '.lock', 'w').close(); q = shlex.quote
        sh = f'{q(sys.executable)} {q(os.path.abspath(__file__))} run {q(os.path.abspath(repo))} > {q(cp)}.tmp 2>&1; mv {q(cp)}.tmp {q(cp)}; rm -f {q(cp)}.lock'
        subprocess.Popen(['sh', '-c', sh], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, start_new_session=True)
    return ('ⓘ', f'звірка описів Haiku запущена фоном ({len(ps)} пар, ≈ $0.01) — наступна ревізія покаже вердикт')

def selftest():
    ok = []; c = lambda n, v: ok.append((n, bool(v)))
    d = tempfile.mkdtemp(); g = lambda *a: subprocess.run(['git', '-C', d, *a], capture_output=True, text=True)
    g('init', '-q'); g('config', 'user.email', 't@t'); g('config', 'user.name', 't')
    os.makedirs(f'{d}/tools'); open(f'{d}/tools/run_me.sh', 'w').write('echo a\n')
    open(f'{d}/B.md', 'w').write('# Опис\nЗапуск — `tools/run_me.sh` без аргументів друкує літеру a.\n')
    g('add', '.'); g('commit', '-qm', 'old')
    open(f'{d}/tools/run_me.sh', 'w').write('echo "${1:?аргумент обовʼязковий}"\n'); g('commit', '-qam', 'тепер з аргументом\n\nClaude-Session: x/session_TEST')
    os.environ['LENS_DD_TAIL'] = 'TEST'
    c('модель: haiku з effort medium явно (пропуск Konst 24.11: low обрізав міркування)', model_argv()[3:6] == ['haiku', '--effort', 'medium'])
    out, rc = run(d, dry=True); c('--dry: пара B.md ↔ tools/run_me.sh, моделі не кличе', 'B.md:2 ↔ tools/run_me.sh' in out and rc == 0)
    fake = os.path.join(d, 'fake.sh')
    def model(answer):
        open(fake, 'w').write('#!/bin/sh\ncat >/dev/null\nprintf \'%s\' ' + shlex.quote(json.dumps({'result': answer, 'total_cost_usd': 0.001})) + '\n'); os.chmod(fake, 0o755)
        os.environ['LENS_DD_CMD'] = fake
    model(json.dumps([{'pair': 1, 'line': 2, 'verdict': 'суперечить', 'quote': 'Запуск — `tools/run_me.sh` без аргументів друкує літеру a', 'why': 'тепер аргумент обовʼязковий'}], ensure_ascii=False))
    out, rc = run(d); c('справжня цитата + «суперечить» → ⚠ з рядком', '⚠ B.md:2 — суперечить' in out and '⚠ 1' in out)
    model(json.dumps([{'pair': 1, 'line': 2, 'verdict': 'суперечить', 'quote': 'скрипт приймає прапор --force', 'why': 'x'}], ensure_ascii=False))
    out, rc = run(d); c('зуб: вигадана цитата → «?», не ⚠', '? B.md:2' in out and '⚠ 0' in out)
    model(json.dumps([{'pair': 1, 'line': 2, 'verdict': 'ок', 'quote': 'Запуск', 'why': ''}], ensure_ascii=False))
    out, rc = run(d); c('«ок» → суперечностей не знайдено', 'суперечностей не знайдено' in out and rc == 0)
    model('я не зміг'); out, rc = run(d); c('зуб: відповідь не JSON → ✗, вихід 1', out.startswith('✗') and rc == 1)
    q1 = 'Запуск — `tools/run_me.sh` без аргументів друкує літеру a'
    model(json.dumps([{'pair': 1, 'line': 2, 'verdict': 'застаріло', 'quote': q1, 'why': 'x'}], ensure_ascii=False))
    os.makedirs(f'{d}/.claude', exist_ok=True); open(f'{d}/{REG}', 'w').write('| опис | код | якір | чому |\n|---|---|---|---|\n| `B.md` | `tools/run_me.sh` | друкує літеру a | хибне: опис про стару версію (тест) |\n')
    out, rc = run(d); c('реєстр: прочитаний хибний кандидат знято, «знято реєстром 1» (зуб DD_INJECT=reg)', '⚠ 0' in out and 'знято реєстром 1' in out)
    open(f'{d}/{REG}', 'w').write('| `B.md` | `tools/run_me.sh` | друкує літеру b | якоря в описі нема |\n')
    out, rc = run(d); c('реєстр: якоря в описі нема (опис змінився) → кандидат вертається', '⚠ 1' in out)
    os.remove(f'{d}/{REG}')
    os.environ['LENS_DD_TAIL'] = 'NONE'; out, rc = run(d); c('комітів сесії нема → ⓘ', out.startswith('ⓘ змін коду'))
    os.environ['LENS_DD_TAIL'] = 'TEST'; os.environ['LENS_DRIFT_DIR'] = d; os.environ['LENS_DRIFT_FORCE'] = '1'
    model(json.dumps([{'pair': 1, 'line': 2, 'verdict': 'суперечить', 'quote': 'Запуск — `tools/run_me.sh` без аргументів друкує літеру a', 'why': 'x'}], ensure_ascii=False))
    a1 = auto(d, spawn=False); c('auto: кешу нема → «запущена фоном», не чекає моделі', a1 and 'фоном' in a1[1])
    _, ps = pairs(d, 'TEST'); cp = cache_path(d, ps); open(cp, 'w').write(run(d)[0])
    a2 = auto(d); c('auto: кеш є → ⚠ з кандидатом B.md:2 (зуб DD_INJECT=auto)', a2 and a2[0] == '⚠' and 'B.md:2' in a2[1])
    open(f'{d}/B.md', 'a').write('Нове речення.\n'); c('auto: опис змінився → новий ключ (звіряти заново)', cache_path(d, pairs(d, 'TEST')[1]) != cp)
    os.environ['LENS_DRIFT_AUTO'] = '0'; c('auto: LENS_DRIFT_AUTO=0 → вимкнено', auto(d) is None)
    for k in ('LENS_DD_TAIL', 'LENS_DD_CMD', 'LENS_DRIFT_DIR', 'LENS_DRIFT_FORCE', 'LENS_DRIFT_AUTO'): os.environ.pop(k, None)
    for n, v in ok: print(('✓ ' if v else '✗ ') + n)
    bad = sum(1 for _, v in ok if not v); print(f'─── doc_drift selftest: {len(ok) - bad}/{len(ok)} ───'); return 1 if bad else 0

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['selftest']: sys.exit(selftest())
    if a[:1] != ['run']: print('doc_drift.py run [<репо>] [--dry] [--max N] | selftest'); sys.exit(2)
    mx = int(a[a.index('--max') + 1]) if '--max' in a else MAX
    rest = [x for x in a[1:] if not x.startswith('--') and x != str(mx)]
    out, rc = run(rest[0] if rest else '.', '--dry' in a, mx); print(out); sys.exit(rc)
