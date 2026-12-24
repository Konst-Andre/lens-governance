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
#          doors [<репо>] [--dry] — FIND-1 (в): нові файли сесії ⟂ рядки дверей ядра (див. «doors» нижче); авто — `doors_auto` з ревізії
#          python3 tools/claude-code/doc_drift.py selftest
# Вихід: 0 — звірено (⚠ — порада, не гейт) · 1 — відповідь моделі не прочитана · 2 — виклик неправильний.
import json, os, re, shlex, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handoff_check as hc

DOOR_LINE_MAX = 2500   # FIND-1 (в) живий прогін 20.12: рядок дверей 4337 знаків, при зрізі 900 модель "не бачила" сторож lint у тіні → хибне «неповний»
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

def ask(text, model=MODEL, effort=EFFORT, timeout=600):
    cmd = os.environ.get('LENS_DD_CMD')
    argv = shlex.split(cmd) if cmd else model_argv(model, effort)
    r = subprocess.run(argv, input=text, capture_output=True, text=True, timeout=timeout)
    try: out = json.loads(r.stdout); res, cost = out.get('result', ''), out.get('total_cost_usd')   # is_error — збій, не порожній вирок (Sol 23.12 №8)
    except ValueError: out, res, cost = {}, r.stdout, None
    if r.returncode or isinstance(out, dict) and out.get('is_error'): return None, cost   # ненульовий вихід — теж збій (Sol 24.12 №12)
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

# ── doors (FIND-1 (в), Konst QR CC-25 20.12.2026 «створили інструмент — а як про нього дізнається наступний продукт чи агент?»; Sol №7 — ключ кешу від
#   ПОВНОГО запиту). M23 (`doc_health.doors`) ловить «двері нема взагалі»; а коли рядок дверей є, але тригер «коли…» не веде від запиту людини до цього
#   файла (або суперечить шапці) — це судження, не лічба: Haiku у ролі «агент іншого продукту». Лише ядро (є `kernel/Lens_INDEX.md`). Вхід — файли, ДОДАНІ
#   комітами сесії у `tools/` · `kernel/` (не службові: `doc_health.DOOR_SKIP` · `NOT_DOOR`), їхня шапка (30 рядків) і рядки дверей, що їх називають
#   (повний шлях або єдиний у репо basename ≥ 6 знаків — те саме правило, що M23). Файл без жодного рядка дверей модель не питає: ⚠ одразу (це M23).
#   Модель — кандидат, не вирок (MODELS П2): цитата, якої нема дослівно в рядках дверей, — «?», не ⚠. Кеш `/tmp/lens-doors-<ключ>.txt`, ключ = sha1 шаблону
#   й повного тексту запиту: змінилась шапка нового файла чи рядок споживача при тих самих списках — звірка заново (зуб DD_INJECT=dkey: ключ без шапок).
#   Ціна: haiku medium, один виклик, ≈ $0,01–0,03 на ревізію з новими файлами; запускається лише фоном ревізії або вручну.
import hashlib
DOORS_TPL = 'doors-v1'
DOOR_DOCS = ('CLAUDE.md', 'tools/claude-code/CLAUDE_CODE.md', 'kernel/cookbook/Lens_cookbook_INDEX.md', 'kernel/Lens_INDEX.md')

def _dh():
    import doc_health; return doc_health

def new_files(repo, t):
    dh = _dh(); ch = hc.git(repo, '-c', 'core.quotePath=false', 'log', f'--grep=session_{t}', '--diff-filter=AR', '--name-only', '--format=', '--', 'tools', 'kernel').split('\n')   # A + перейменування (Sol №6 · №7: без екранування кирилиці)
    return sorted({f for f in ch if f and os.path.isfile(os.path.join(repo, f)) and not dh.DOOR_SKIP.search(f) and not dh.NOT_DOOR.search(f) and f not in DOOR_DOCS})

def door_lines(repo, f):
    """→ [(двері, №рядка, текст)] — де двері ядра називають файл f (повний шлях або єдиний basename ≥ 6 знаків)."""
    bn = [x for x in hc.git(repo, '-c', 'core.quotePath=false', 'ls-files', 'tools', 'kernel').split('\n') if os.path.basename(x) == os.path.basename(f)]
    b = os.path.basename(f); out = []
    for d in DOOR_DOCS:
        fp = os.path.join(repo, d)
        if not os.path.isfile(fp): continue
        for i, ln in enumerate(open(fp, encoding='utf-8', errors='replace').read().split('\n'), 1):
            if f in ln or (len(bn) == 1 and len(b) >= 6 and re.search(r'(?<![\w.-])' + re.escape(b) + r'(?![\w-])', ln)): out.append((d, i, ln[:DOOR_LINE_MAX]))
    return out

def head_of(repo, f, n=30):
    return ''.join(open(os.path.join(repo, f), encoding='utf-8', errors='replace').readlines()[:n])[:1800]

def doors_items(repo, t, files=None):
    fs = files if files is not None else new_files(repo, t)
    return [{'file': f, 'head': head_of(repo, f), 'lines': door_lines(repo, f)} for f in fs]

def doors_prompt(items):
    blocks = []
    for i, it in enumerate(items, 1):
        dl = '\n'.join(f'[{d}:{n}] {ln}' for d, n, ln in it['lines'])
        blocks.append(f"### Файл {i}: `{it['file']}`\nШапка файла (перші рядки):\n{it['head']}\nРядки дверей ядра, що його називають:\n{dl}")
    return ("Ти — агент ІНШОГО продукту; ядро спільних правил читаєш лише через «двері» (рядки CLAUDE.md «Звідки брати», «Що тут лежить», індекси). "
            "Нижче — нові файли ядра і ті рядки дверей, що їх називають. Для КОЖНОГО файла: (1) за яким запитом людини ти б його шукав; "
            "(2) чи тригер у рядку дверей веде від такого запиту саме до цього файла; (3) чи опис у рядку відповідає шапці файла. "
            "found — одне з: знайшов · ледве · не знайшов. match — одне з: ок · суперечить · неповний. quote — ДОСЛІВНИЙ шматок рядка дверей "
            "(10–25 слів), не переказ: її перевірять пошуком. Відповідь — лише JSON-масив без тексту довкола: "
            '[{"file": 1, "found": "...", "match": "...", "door": "<двері:рядок>", "quote": "...", "why": "одне речення"}]\n\n' + '\n\n'.join(blocks))

def doors_key(items, text):
    if os.environ.get('DD_INJECT') == 'dkey':   # зуб: ключ лише від списків файлів і рядків дверей (без шапок) — selftest «змінилась шапка → новий ключ» червоніє
        text = json.dumps([[i['file'], i['lines']] for i in items], ensure_ascii=False)
    return hashlib.sha1((DOORS_TPL + '\n' + text).encode()).hexdigest()[:12]

def doors_cache(items, text): return os.path.join(os.environ.get('LENS_DRIFT_DIR', '/tmp'), f'lens-doors-{doors_key(items, text)}.txt')

def run_doors(repo='.', dry=False, files=None):
    if not os.path.isfile(os.path.join(repo, 'kernel', 'Lens_INDEX.md')): return 'ⓘ не ядро (kernel/Lens_INDEX.md нема) — двері звіряє лише ядро', 0
    t = tail()
    if not t and files is None: return 'ⓘ сесію не визначено (CLAUDE_CODE_REMOTE_SESSION_ID) — нема з чим звіряти', 0
    items = doors_items(repo, t, files)
    if not items: return 'ⓘ нових файлів tools/ · kernel/ у комітах сесії нема — дверям нічого перевіряти', 0
    noline = [it for it in items if not it['lines']]; asked = [it for it in items if it['lines']]
    m23 = {x[1] for x in _dh().doors(repo)}   # Sol №8: «без дверей» — лише те, що M23 справді не пускає (маршрут через один документ — не вада)
    orphans = [it for it in noline if it['file'] in m23]
    L = [f"⚠ {it['file']} — рядків дверей нема взагалі (M23): агент іншого продукту його не знайде" for it in orphans]
    L += [f"ⓘ {it['file']} — прямих рядків дверей нема, але є маршрут через документ, який двері називають (M23 пускає); модель не питано" for it in noline if it['file'] not in m23]
    if not asked: return '\n'.join([f'звірка дверей: файлів {len(items)} · моделі не кликано'] + L), 0
    text = doors_prompt(asked)
    if dry: return (f'файлів {len(items)} (без дверей {len(orphans)}) · запит ≈ {len(text.encode()) * 10 // 34 // 1000} тис. токенів · ключ кешу {doors_key(asked, text)} — моделі не кличу\n' +
                    '\n'.join(f"  {it['file']} ← " + ' · '.join(f'{d}:{n}' for d, n, _ in it['lines']) for it in asked) + ('\n' + '\n'.join(L) if L else '')), 0
    ans, cost = ask(text)
    if ans is None: return '\n'.join(['✗ відповідь моделі не JSON — звір двері сам (--dry покаже запит)'] + L), 1
    bad = odd = 0; seen = set()
    for a in ans:
        try: ix = int(a.get('file', 0)) - 1; it = asked[ix]; assert ix >= 0
        except (ValueError, IndexError, AssertionError, TypeError): odd += 1; continue
        seen.add(ix)
        f, m, q = a.get('found', ''), a.get('match', ''), norm(a.get('quote'))
        if f == 'знайшов' and m == 'ок': continue
        cited = {f'{d}:{n}': norm(ln) for d, n, ln in it['lines']}.get(str(a.get('door', '')).strip().strip('`'))   # Sol №4: цитата — з названого рядка, не з купи
        if not q or cited is None or q not in cited: odd += 1; L.append(f"? {it['file']} — модель каже «{f} · {m}», але цитати в названому рядку дверей нема дослівно — прочитай рядок сам ({a.get('door', '?')})"); continue
        bad += 1; L.append(f"⚠ {it['file']} — {f} · {m}: «{q[:160]}» — {a.get('why', '')[:200]} ({a.get('door', '?')})")
    miss = [it['file'] for i, it in enumerate(asked) if i not in seen]   # Sol №5: файл, про який модель змовчала, — не «двері ведуть»
    for fl in miss: odd += 1; L.append(f"? {fl} — модель про цей файл не відповіла — прочитай рядки дверей сама")
    head = f"звірка дверей (haiku {EFFORT}): файлів {len(items)} · ⚠ {bad + len(orphans)} · ? {odd}" + (f" · ≈${cost:.3f}" if isinstance(cost, (int, float)) else '')
    tl = '— ⚠ і ? прочитай сам (рядок дверей ⟂ шапка файла) і виправ рядок або назви, чому він правий; модель — кандидат, не вирок' if L else '— двері ведуть до кожного нового файла (кандидат, не вирок)'
    return '\n'.join([head] + L + [tl]), 0

def doors_auto(repo='.', spawn=True):
    """→ (знак, рядок) для ревізії або None. Як `auto`: фоном, кеш за ПОВНИМ запитом; файлів без дверей — ⚠ одразу (без моделі)."""
    if os.environ.get('LENS_DRIFT_AUTO') == '0' or (os.environ.get('LENS_NO_SELFTEST') and not os.environ.get('LENS_DRIFT_FORCE')): return None
    t = tail()
    if not t or not os.path.isfile(os.path.join(repo, 'kernel', 'Lens_INDEX.md')): return None
    items = doors_items(repo, t)
    if not items: return None
    asked = [it for it in items if it['lines']]
    m23 = {x[1] for x in _dh().doors(repo)}
    orph = [it['file'] for it in items if not it['lines'] and it['file'] in m23]
    if os.environ.get('DD_INJECT') == 'orphcache': orph = []   # зуб: сироти ховаються за кешем   # Sol №1: сироти — щоразу наживо, поза кешем звірки
    pre = ('нові файли без жодного рядка дверей: ' + ' · '.join(orph[:6]) + ' — додай рядок у CLAUDE.md «Звідки брати» чи CLAUDE_CODE.md «Що тут лежить» (M23). ') if orph else ''
    if not asked: return ('⚠', pre.strip()) if orph else None
    text = doors_prompt(asked); cp = doors_cache(asked, text)
    if os.path.isfile(cp):
        L = open(cp, encoding='utf-8').read().strip().split('\n'); head = L[0] if L else ''
        hits = [l[2:].split(' — ')[0] for l in L if l.startswith(('⚠ ', '? '))]
        if hits or orph: return ('⚠', pre + (f'{head} → кандидати: ' + ' · '.join(hits[:6]) + f' — прочитай рядки дверей й шапки; модель — кандидат (вивід: `{cp}`)' if hits else head))
        return ('ⓘ', head + ' — двері ведуть до нових файлів (модель — кандидат, не вирок)')
    lock = cp + '.lock'
    if os.path.exists(lock) and time.time() - os.path.getmtime(lock) > 1800: os.remove(lock)   # завислий фон (Sol №3)
    if os.path.exists(lock): return ('⚠' if orph else 'ⓘ', pre + 'звірка дверей Haiku йде фоном — наступна ревізія покаже вердикт')
    if spawn:
        try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY))   # атомарно: другий процес не стартує (Sol №3)
        except FileExistsError: return ('ⓘ', pre + 'звірка дверей Haiku йде фоном — наступна ревізія покаже вердикт')
        try: subprocess.Popen([sys.executable, os.path.abspath(__file__), 'doors', os.path.abspath(repo), '--cache', '--lock', lock], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, start_new_session=True)
        except Exception:
            os.remove(lock); raise
    return ('⚠' if orph else 'ⓘ', pre + f'звірка дверей Haiku запущена фоном ({len(asked)} нових файлів, ≈ $0.02) — наступна ревізія покаже вердикт')

def selftest_doors(ok):
    c = lambda n, v: ok.append((n, bool(v)))
    d = tempfile.mkdtemp(); g = lambda *a: subprocess.run(['git', '-C', d, *a], capture_output=True, text=True)
    g('init', '-q'); g('config', 'user.email', 't@t'); g('config', 'user.name', 't')
    for x in ('tools/claude-code', 'kernel/cookbook'): os.makedirs(f'{d}/{x}')
    open(f'{d}/kernel/Lens_INDEX.md', 'w').write('# індекс\n'); open(f'{d}/kernel/cookbook/Lens_cookbook_INDEX.md', 'w').write('# кукбук\n'); open(f'{d}/tools/claude-code/CLAUDE_CODE.md', 'w').write('# прилади\n')
    open(f'{d}/CLAUDE.md', 'w').write('# ядро\n| коли | звідки |\n|---|---|\n| сезонна іконка чи декор | прилад `tools/claude-code/newtool_x.py` |\n')
    g('add', '.'); g('commit', '-qm', 'base')
    open(f'{d}/tools/claude-code/newtool_x.py', 'w').write('# живе доки: рушій ялинки для PWA\nprint(1)\n'); open(f'{d}/tools/claude-code/orphan_y.py', 'w').write('# живе доки: сирота\n')
    g('add', '.'); g('commit', '-qm', 'нові файли\n\nClaude-Session: x/session_TEST')
    os.environ['LENS_DD_TAIL'] = 'TEST'
    out, rc = run_doors(d, dry=True); c('doors --dry: newtool_x ← CLAUDE.md:4, моделі не кличе; сирота — ⚠ без моделі', 'newtool_x.py ← CLAUDE.md:4' in out and '⚠ tools/claude-code/orphan_y.py — рядків дверей нема' in out and rc == 0)
    out, rc = run_doors(d, files=['tools/claude-code/orphan_y.py']); c('doors: лише файл без дверей → ⚠ M23, модель не потрібна (LENS_DD_CMD нема)', '⚠ tools/claude-code/orphan_y.py' in out and 'моделі не кликано' in out)
    fake = os.path.join(d, 'fake.sh')
    def model(answer):
        open(fake, 'w').write('#!/bin/sh\ncat >/dev/null\nprintf \'%s\' ' + shlex.quote(json.dumps({'result': answer, 'total_cost_usd': 0.001})) + '\n'); os.chmod(fake, 0o755); os.environ['LENS_DD_CMD'] = fake
    Q = 'прилад `tools/claude-code/newtool_x.py`'
    model(json.dumps([{'file': 1, 'found': 'ледве', 'match': 'неповний', 'door': 'CLAUDE.md:4', 'quote': Q, 'why': 'тригер про іконку, а файл — про ялинку'}], ensure_ascii=False))
    out, rc = run_doors(d, files=['tools/claude-code/newtool_x.py']); c('doors: «ледве · неповний» + справжня цитата → ⚠ з рядком дверей', '⚠ tools/claude-code/newtool_x.py — ледве · неповний' in out and 'CLAUDE.md:4' in out)
    model(json.dumps([{'file': 1, 'found': 'не знайшов', 'match': 'ок', 'door': 'CLAUDE.md:4', 'quote': 'вигаданий шматок якого нема', 'why': 'x'}], ensure_ascii=False))
    out, rc = run_doors(d, files=['tools/claude-code/newtool_x.py']); c('doors зуб: вигадана цитата → «?», не ⚠', '? tools/claude-code/newtool_x.py' in out and '⚠ 0' in out)
    model(json.dumps([{'file': 1, 'found': 'знайшов', 'match': 'ок', 'door': 'CLAUDE.md:4', 'quote': Q, 'why': ''}], ensure_ascii=False))
    out, rc = run_doors(d, files=['tools/claude-code/newtool_x.py']); c('doors: «знайшов · ок» → двері ведуть, ⚠ 0', '⚠ 0' in out and 'двері ведуть' in out)
    model('не зміг'); out, rc = run_doors(d, files=['tools/claude-code/newtool_x.py']); c('doors зуб: відповідь не JSON → ✗, вихід 1', out.startswith('✗') and rc == 1)
    its = doors_items(d, 'TEST', ['tools/claude-code/newtool_x.py']); k1 = doors_key(its, doors_prompt(its))
    c('doors: той самий вхід → той самий ключ кешу', k1 == doors_key(its, doors_prompt(its)))
    open(f'{d}/tools/claude-code/newtool_x.py', 'w').write('# живе доки: ІНШИЙ опис — тепер рушій снігу\nprint(1)\n')
    its2 = doors_items(d, 'TEST', ['tools/claude-code/newtool_x.py']); c('doors (Sol №7): змінилась шапка при тих самих списках → НОВИЙ ключ (зуб DD_INJECT=dkey)', doors_key(its2, doors_prompt(its2)) != k1)
    os.environ['LENS_DRIFT_DIR'] = d; os.environ['LENS_DRIFT_FORCE'] = '1'
    model(json.dumps([{'file': 1, 'found': 'ледве', 'match': 'неповний', 'door': 'CLAUDE.md:4', 'quote': Q, 'why': 'x'}], ensure_ascii=False))
    a1 = doors_auto(d, spawn=False); c('doors_auto: кешу нема → «запущена фоном», не чекає моделі', a1 and 'фоном' in a1[1])
    asked = [it for it in doors_items(d, 'TEST') if it['lines']]; cp = doors_cache(asked, doors_prompt(asked))
    open(cp, 'w').write('звірка дверей (haiku medium): файлів 2 · ⚠ 1 · ? 0\n⚠ tools/claude-code/newtool_x.py — ледве · неповний: «x» — y (CLAUDE.md:4)\n— ⚠ і ? прочитай\n')
    a2 = doors_auto(d); c('doors_auto: кеш є → ⚠ з кандидатом', a2 and a2[0] == '⚠' and 'newtool_x.py' in a2[1])
    os.remove(cp); os.remove(f'{d}/CLAUDE.md'); g('rm', '-q', '--cached', 'CLAUDE.md'); open(f'{d}/CLAUDE.md', 'w').write('# ядро без згадок\n')
    a3 = doors_auto(d); c('doors_auto: рядки дверей зникли → ⚠ «без жодного рядка» одразу, без моделі', a3 and a3[0] == '⚠' and 'без жодного рядка дверей' in a3[1])
        # друге репо: рядки дверей є для двох файлів, один — сирота, один — маршрут через документ; кирилиця в назві (Sol №1 · №4 · №5 · №7 · №8)
    e = tempfile.mkdtemp(); h = lambda *x: subprocess.run(['git', '-C', e, *x], capture_output=True, text=True)
    h('init', '-q'); h('config', 'user.email', 't@t'); h('config', 'user.name', 't')
    for x in ('tools/claude-code', 'kernel/cookbook'): os.makedirs(f'{e}/{x}')
    for x in ('kernel/Lens_INDEX.md', 'kernel/cookbook/Lens_cookbook_INDEX.md', 'tools/claude-code/CLAUDE_CODE.md'): open(f'{e}/{x}', 'w').write('# х\n')
    open(f'{e}/CLAUDE.md', 'w').write('# ядро\nприлад `tools/claude-code/alpha_tool.py` — перший рядок про альфу\nприлад `tools/claude-code/beta_tool.py` — інший рядок про бету\nчитай `tools/claude-code/ROUTE.md`\n')
    open(f'{e}/tools/claude-code/ROUTE.md', 'w').write('маршрут: `tools/claude-code/via_route.py`\n'); h('add', '.'); h('commit', '-qm', 'base')
    for x in ('alpha_tool.py', 'beta_tool.py', 'via_route.py', 'Кирилиця_ф.py', 'sirota_z.py'): open(f'{e}/tools/claude-code/{x}', 'w').write(f'# живе доки: {x}\n')
    open(f'{e}/CLAUDE.md', 'a').write('прилад `tools/claude-code/Кирилиця_ф.py` — рядок про кирилицю\n'); h('add', '.'); h('commit', '-qm', 'нові\n\nClaude-Session: x/session_TEST')
    nf = new_files(e, 'TEST'); c('doors: кирилиця в назві нового файла не втрачається (core.quotePath=false, Sol №7)', 'tools/claude-code/Кирилиця_ф.py' in nf and len(nf) == 5)
    fls = ['tools/claude-code/alpha_tool.py', 'tools/claude-code/beta_tool.py']
    Qa = 'перший рядок про альфу'; Qb = 'інший рядок про бету'
    model(json.dumps([{'file': 1, 'found': 'ледве', 'match': 'неповний', 'door': 'CLAUDE.md:2', 'quote': Qb, 'why': 'x'}, {'file': 2, 'found': 'знайшов', 'match': 'ок', 'door': 'CLAUDE.md:3', 'quote': Qb, 'why': ''}], ensure_ascii=False))
    out, rc = run_doors(e, files=fls); c('doors (Sol №4): цитата з ІНШОГО рядка, ніж названий, → «?», не ⚠', '? tools/claude-code/alpha_tool.py' in out and '⚠ 0' in out)
    model('[]'); out, rc = run_doors(e, files=fls)
    c('doors (Sol №5): порожня відповідь моделі → «?» за кожен файл, не «двері ведуть»', out.count('? tools/claude-code/') == 2 and 'двері ведуть' not in out)
    model(json.dumps([{'file': 1, 'found': 'знайшов', 'match': 'ок', 'door': 'CLAUDE.md:2', 'quote': Qa, 'why': ''}], ensure_ascii=False))
    out, rc = run_doors(e, files=fls); c('doors (Sol №5): модель змовчала про другий файл → «?» про нього', '? tools/claude-code/beta_tool.py — модель про цей файл не відповіла' in out)
    out, rc = run_doors(e, files=['tools/claude-code/via_route.py', 'tools/claude-code/sirota_z.py'])
    c('doors (Sol №8): маршрут через документ дверей → ⓘ, не ⚠ M23; справжня сирота — ⚠', 'ⓘ tools/claude-code/via_route.py' in out and '⚠ tools/claude-code/sirota_z.py' in out and '⚠ tools/claude-code/via_route.py' not in out)
    asked = [it for it in doors_items(e, 'TEST') if it['lines']]; cp = doors_cache(asked, doors_prompt(asked))
    open(cp, 'w').write('звірка дверей (haiku medium): файлів 3 · ⚠ 0 · ? 0\n— двері ведуть до кожного нового файла\n')
    a4 = doors_auto(e); c('doors_auto (Sol №1): кеш «двері ведуть» + сирота, що з\'явилась після → ⚠ про сироту, кеш її не ховає (зуб DD_INJECT=orphcache)', a4 and a4[0] == '⚠' and 'sirota_z.py' in a4[1] )
    os.remove(cp); open(cp + '.lock', 'w').close(); a5 = doors_auto(e)
    c('doors_auto (Sol №3): lock існує → другий процес не стартує («йде фоном»)', a5 and 'йде фоном' in a5[1])
    os.utime(cp + '.lock', (1, 1)); a6 = doors_auto(e, spawn=False)
    c('doors_auto (Sol №3): завислий lock (> 30 хв) знімається', a6 and 'запущена фоном' in a6[1] and not os.path.exists(cp + '.lock'))
    os.environ['LENS_DRIFT_AUTO'] = '0'; c('doors_auto: LENS_DRIFT_AUTO=0 → вимкнено', doors_auto(d) is None)
    for k in ('LENS_DD_TAIL', 'LENS_DD_CMD', 'LENS_DRIFT_DIR', 'LENS_DRIFT_FORCE', 'LENS_DRIFT_AUTO'): os.environ.pop(k, None)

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
    selftest_doors(ok)
    for n, v in ok: print(('✓ ' if v else '✗ ') + n)
    bad = sum(1 for _, v in ok if not v); print(f'─── doc_drift selftest: {len(ok) - bad}/{len(ok)} ───'); return 1 if bad else 0

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['selftest']: sys.exit(selftest())
    if a[:1] == ['doors']:
        lock = a[a.index('--lock') + 1] if '--lock' in a else None
        rest = [x for x in a[1:] if not x.startswith('--') and x != lock]; repo = rest[0] if rest else '.'
        if '--cache' in a:   # фон (Sol №2 · №3 · №5): ключ рахує САМ дочірній процес зі свого запиту; запис — атомарно, лише за успіху; lock знімається завжди
            try:
                out, rc = run_doors(repo)
                if rc == 0 and not out.startswith('ⓘ'):
                    its = [it for it in doors_items(repo, tail()) if it['lines']]
                    if its:
                        cp = doors_cache(its, doors_prompt(its)); tmp = f'{cp}.{os.getpid()}.tmp'
                        open(tmp, 'w', encoding='utf-8').write(out + '\n'); os.replace(tmp, cp)
            finally:
                if lock and os.path.exists(lock): os.remove(lock)
            sys.exit(0)
        out, rc = run_doors(repo, '--dry' in a); print(out); sys.exit(rc)
    if a[:1] != ['run']: print('doc_drift.py run [<репо>] [--dry] [--max N] | doors [<репо>] [--dry] | selftest'); sys.exit(2)
    mx = int(a[a.index('--max') + 1]) if '--max' in a else MAX
    rest = [x for x in a[1:] if not x.startswith('--') and x != str(mx)]
    out, rc = run(rest[0] if rest else '.', '--dry' in a, mx); print(out); sys.exit(rc)
