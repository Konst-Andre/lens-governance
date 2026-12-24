#!/usr/bin/env python3
# живе доки: Konst дає рішення й доручення голосом у чаті сесії, а пам'ять — лише репо (профіль «ДЖЕРЕЛА ПРАВДИ»).
# Сторож слів Konst (💡 Б2, «так з підсиленням» Konst 07.12.2026, ядро REV7_0612: «зараз про це згадали, завтра вже не згадаємо»).
#   Haiku читає ЛИШЕ повідомлення Konst цієї сесії (без відповідей агента й гачків — дешево: ≈ 5–20 тис. токенів) і витягає рішення,
#   доручення, правила й питання: ДОСЛІВНА цитата + 2–4 ключі сліду (id черги, ім'я файла, термін). Далі — машина, не модель:
#   цитати немає дослівно в словах Konst → «?» (вигадка моделі не стає тривогою); жодного ключа в комітах сесії (git log -p) → ⚠ «без сліду».
# Чому так: (21) handoff_check ловить лише «слово-рішення без коміту в тому ж ході» регулярним виразом — не бачить доручень, розтягнутих на
#   кілька ходів («REV-5, WARN-1… вирішити зараз»); модель розуміє голосову мову, а перевірку цитати й сліду лишаємо машині
#   (практика 24.11 для doc_drift: «LLM не годиться як самостійний детектор» — arxiv 2604.03447 → модель позначає, машина звіряє, вирок — Opus).
# Ревізія кличе `auto` фоном з кешем за вмістом слів Konst (той самий спосіб, що doc_drift.auto): ≈ $0.01, лише коли Konst сказав нове.
# Запуск:  python3 tools/claude-code/konst_words.py run [<репо>] [--dry]   (модель — haiku medium, ціна ≈ $0.01 — «так» Konst 07.12)
#          python3 tools/claude-code/konst_words.py selftest   (зуб — KW_INJECT=trace: суд сліду сліпий → червоніє)
# Вихід: 0 — звірено (⚠ — порада, не гейт) · 1 — відповідь моделі не прочитана · 2 — виклик неправильний.
import hashlib, json, os, re, shlex, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handoff_check as hc
import doc_drift as dd

TAG = re.compile(r'<(system-reminder|command-[\w-]+|local-command-[\w-]+)>.*?</\1>', re.S)


def konst_texts(tr=None):
    """Повідомлення Konst із журналу сесії — той самий фільтр, що (21) handoff_check: без isMeta, результатів інструментів, службових тегів."""
    tr = tr or hc.session_transcript()
    if not tr or not os.path.isfile(tr): return None
    out = []
    for ln in open(tr, encoding='utf-8', errors='replace'):
        try: r = json.loads(ln)
        except ValueError: continue
        if r.get('type') != 'user' or r.get('isMeta') or r.get('isCompactSummary'): continue
        c = (r.get('message') or {}).get('content')
        if isinstance(c, list):
            if any(isinstance(x, dict) and x.get('type') == 'tool_result' for x in c): continue
            c = ' '.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text')
        if not isinstance(c, str): continue
        c = TAG.sub(' ', c).strip()
        if c and not c.startswith('<') and len(c) > 15: out.append(c)
    return out


def prompt(texts):
    body = '\n\n'.join(f'### Повідомлення {i}\n{t[:6000]}' for i, t in enumerate(texts, 1))
    return ("Нижче — повідомлення людини (Konst) агенту за одну робочу сесію; Konst пише голосом, тож слова можуть плавати.\n"
            "Випиши кожне РІШЕННЯ (вибрав варіант, «так» / «ні»), ДОРУЧЕННЯ (зроби, вирішимо, перевір), ПРАВИЛО («завжди / ніколи / відтепер») і "
            "ПИТАННЯ, на яке Konst чекає відповіді. Звичайну розмову, емоції й голі дозволи без змісту («роби», «приступай», «делегую», «підтверди, що зрозумів») — пропусти (живий прогін 07.12: 4 з 5 хибних — такі). Для кожного: цитата — ДОСЛІВНИЙ шматок повідомлення "
            "(10–200 знаків, без переказу: її перевірять пошуком), що — одним реченням, ключі — 2–4 слова чи позначки, які мусять з'явитися в репо, "
            "якщо це записано (id на кшталт `REV-5`, ім'я файла, рідкісний термін) — так, як їх запише агент у репо, а не як почуто голосом (Haiku, не «Хаука»; англійські назви приладів). Відповідь — лише JSON-масив без тексту довкола: "
            '[{"msg": <номер повідомлення>, "kind": "рішення|доручення|правило|питання", "quote": "...", "what": "...", "keys": ["...", "..."]}]\n\n' + body)


def ask(text):
    cmd = os.environ.get('LENS_KW_CMD')
    argv = shlex.split(cmd) if cmd else dd.model_argv()
    r = subprocess.run(argv, input=text, capture_output=True, text=True, timeout=600)
    try: out = json.loads(r.stdout); res, cost = out.get('result', ''), out.get('total_cost_usd')
    except ValueError: res, cost = r.stdout, None
    m = re.search(r'\[.*\]', res or '', re.S)
    try: return (json.loads(m.group(0)) if m else None), cost
    except ValueError: return None, cost


def trail(repo, t):
    """Текст сліду: повідомлення й дифи комітів цієї сесії + робоче дерево (ще не закомічене теж слід, але ревізія скаже «закоміть»).
    Слід — у ВСІХ репо сесії (продукт + ядро), не лише в першому: рішення Konst про ядро живуть у комітах ядра (EquipLens S75, 12.12.2026)."""
    rs = [repo] + [r for r in hc.session_repos(os.path.dirname(os.path.abspath(repo))) if os.path.abspath(r) != os.path.abspath(repo)]
    return ''.join((hc.git(r, 'log', f'--grep=session_{t}', '-p', '--format=%B') if t else '') + hc.git(r, 'diff') for r in rs).lower()


def run(repo='.', dry=False, tr=None, got=None):
    """got — (витяг, ціна) з кешу: модель не кличемо, а слід у репо звіряємо заново (аудит 24.12: після коміту з рішенням ⚠ лишався старим)."""
    texts = konst_texts(tr)
    if texts is None: return 'ⓘ журналу сесії нема — слова Konst не перевірено', 0
    if not texts: return 'ⓘ повідомлень Konst у журналі нема', 0
    p = prompt(texts)
    if dry: return f'повідомлень Konst {len(texts)} · запит ≈ {len(p.encode()) * 10 // 34 // 1000} тис. токенів — моделі не кличу', 0
    ans, cost = got or ask(p)
    if ans is not None and not got:
        try: json.dump([ans, cost], open(cache_path(texts) + '.json', 'w', encoding='utf-8'), ensure_ascii=False)
        except OSError: pass
    if ans is None: return '✗ відповідь моделі не JSON — звір слова Konst сам (самері §0)', 1
    if not dd.tail(): return 'ⓘ ключа сесії нема (CLAUDE_CODE_REMOTE_SESSION_ID) — слід у комітах не перевірено', 0   # S75: без ключа всі пункти ставали ⚠ «без сліду»
    joined = dd.norm(' '.join(texts)); tr_text = trail(repo, dd.tail()); L, ok, odd = [], 0, 0
    for a in ans:
        q, keys = dd.norm(a.get('quote')), [k for k in (a.get('keys') or []) if isinstance(k, str) and len(k.strip()) >= 3][:4]
        if not q or q not in joined: odd += 1; L.append(f"? «{(a.get('quote') or '')[:80]}» — цитати в словах Konst нема дослівно (модель переказала) — перевір сам"); continue
        hit = [k for k in keys if k.lower().strip('`') in tr_text]
        if not hit:   # живий прогін 07.12: 8 з 8 ⚠ хибні (ключі з голосу) → слід — і шматок цитати: 3 слова поспіль, ≥ 15 знаків, без регістру
            # (QUIP-Score, arxiv 2305.13252 — дослівні n-грами ≈ 25 знаків як мірка обґрунтованості; 07.12.2026). Самері «Від Konst» цитує дослівно.
            w = re.findall(r'\w+', q.lower()); sh = [' '.join(w[i:i + 3]) for i in range(len(w) - 2)]
            hit = [s for s in sh if len(s) >= 15 and s in tr_text][:1]
        if os.environ.get('KW_INJECT') == 'trace': hit = []
        if hit: ok += 1; continue
        L.append(f"⚠ {a.get('kind', '?')} без сліду в комітах сесії: «{q[:140]}» — {(a.get('what') or '')[:120]} (ключі: {', '.join(keys) or '—'})")
    bad = sum(l.startswith('⚠') for l in L)
    head = f"слова Konst (haiku {dd.EFFORT}): повідомлень {len(texts)} · пунктів {len(ans)} · зі слідом {ok} · ⚠ {bad} · ? {odd}" + \
           (f" · ≈${cost:.3f}" if isinstance(cost, (int, float)) else '')
    tl = '— ⚠: запиши рішення в дім (самері §0 «Від Konst» · черга · бриф) або назви, де воно вже є; ? — модель, не вирок' if L else '— кожне слово має слід'
    return '\n'.join([head] + L + [tl]), 0


def cache_path(texts):
    k = hashlib.sha1('\n'.join(texts).encode()).hexdigest()[:12]
    return os.path.join(os.environ.get('LENS_DRIFT_DIR', '/tmp'), f'lens-kwords-{k}.txt')


def auto(repo='.', spawn=True, tr=None):
    """→ (знак, рядок) для ревізії або None. Як doc_drift.auto: кеш є — читає, нема — пускає фоном, не чекає моделі."""
    if os.environ.get('LENS_DRIFT_AUTO') == '0' or (os.environ.get('LENS_NO_SELFTEST') and not os.environ.get('LENS_DRIFT_FORCE')): return None
    texts = konst_texts(tr)
    if not texts: return None
    cp = cache_path(texts)
    if os.path.isfile(cp):
        out = open(cp, encoding='utf-8').read()
        try: out = run(repo, tr=tr, got=json.load(open(cp + '.json', encoding='utf-8')))[0]; open(cp, 'w', encoding='utf-8').write(out + '\n')
        except (OSError, ValueError): pass
        L = out.strip().split('\n'); head = L[0] if L else ''
        hits = [l for l in L if l.startswith('⚠ ')]
        if hits: return ('⚠', f'{head} → ' + ' · '.join(h[2:90] for h in hits[:4]) + f' (вивід: `{cp}`)')
        return ('ⓘ', head)
    if os.path.exists(cp + '.lock'): return ('ⓘ', 'звірка слів Konst (Haiku) йде фоном — наступна ревізія покаже')
    if spawn:
        open(cp + '.lock', 'w').close(); q = shlex.quote
        sh = f'LENS_DD_TAIL={q(dd.tail())} {q(sys.executable)} {q(os.path.abspath(__file__))} run {q(os.path.abspath(repo))} > {q(cp)}.tmp 2>&1; mv {q(cp)}.tmp {q(cp)}; rm -f {q(cp)}.lock'   # ключ сесії — явно (S75: фоном без нього «зі слідом 0»)
        subprocess.Popen(['sh', '-c', sh], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, start_new_session=True)
    return ('ⓘ', f'звірка слів Konst (Haiku) запущена фоном ({len(texts)} повідомлень, ≈ $0.01) — наступна ревізія покаже')


def selftest():
    ok = []; c = lambda n, v: ok.append((n, bool(v)))
    d = tempfile.mkdtemp(); g = lambda *a: subprocess.run(['git', '-C', d, *a], capture_output=True, text=True)
    g('init', '-q'); g('config', 'user.email', 't@t'); g('config', 'user.name', 't')
    open(f'{d}/q.md', 'w').write('черга\n'); g('add', '.'); g('commit', '-qm', 'base')
    open(f'{d}/q.md', 'a').write('`PRJ-1` закрито\n'); g('commit', '-qam', 'PRJ-1 закрито\n\nClaude-Session: x/session_TEST')
    tr = os.path.join(d, 'tr.jsonl'); rows = [
        {'type': 'user', 'message': {'content': 'Стосовно PRJ-1 — закрити за твоєю ставкою. А ROUTE-1 віддай сесії EquipLens, вирішимо зараз.'}},
        {'type': 'user', 'isMeta': True, 'message': {'content': 'службове — не слово Konst'}},
        {'type': 'user', 'message': {'content': [{'type': 'tool_result', 'content': 'вивід інструмента'}]}},
        {'type': 'user', 'message': {'content': '<system-reminder>нагадування</system-reminder> Окей, роби далі все за планом. Підсиль її за можливістю.'}}]
    open(f'{d}/s.md', 'w').write('Від Konst: «підсиль її за можливістю»\n'); g('add', '.'); g('commit', '-qm', 'самері\n\nClaude-Session: x/session_TEST')
    open(tr, 'w').write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows))
    ts = konst_texts(tr); c('журнал: лише слова Konst (без isMeta, tool_result, тегів)', ts and len(ts) == 2 and 'службове' not in ' '.join(ts) and 'нагадування' not in ' '.join(ts))
    fake = os.path.join(d, 'fake.sh')
    def model(ans):
        open(fake, 'w').write('#!/bin/sh\ncat >/dev/null\nprintf \'%s\' ' + shlex.quote(json.dumps({'result': json.dumps(ans, ensure_ascii=False), 'total_cost_usd': 0.002})) + '\n')
        os.chmod(fake, 0o755); os.environ['LENS_KW_CMD'] = fake
    os.environ['LENS_DD_TAIL'] = 'TEST'
    model([{'msg': 1, 'kind': 'рішення', 'quote': 'PRJ-1 — закрити за твоєю ставкою', 'what': 'закрити PRJ-1', 'keys': ['PRJ-1']},
           {'msg': 1, 'kind': 'доручення', 'quote': 'ROUTE-1 віддай сесії EquipLens', 'what': 'власник ROUTE-1', 'keys': ['ROUTE-1']},
           {'msg': 1, 'kind': 'правило', 'quote': 'завжди пиши вірші', 'what': 'вигадка', 'keys': ['вірші']},
           {'msg': 2, 'kind': 'доручення', 'quote': 'Підсиль її за можливістю', 'what': 'підсилити роль', 'keys': ['Хаука']}])
    out, rc = run(d, tr=tr)
    c('слід є (PRJ-1 у коміті сесії) → не тривога', 'PRJ-1 — закрити' not in out and 'зі слідом 2' in out)
    c('ключ із голосу хибний, але 3 слова цитати є в коміті → слід є (живий прогін 07.12)', 'Підсиль її' not in out and 'зі слідом 2' in out)
    c('сліду нема (ROUTE-1) → ⚠ з цитатою', '⚠ доручення без сліду' in out and 'ROUTE-1 віддай' in out)
    c('цитата, якої Konst не казав → «?», не ⚠', '? «завжди пиши вірші»' in out and '⚠ 1' in out)
    sib = os.path.join(os.path.dirname(d), f'kw-sib-{os.getpid()}'); os.makedirs(os.path.join(sib, 'sessions'), exist_ok=True)
    gs = lambda *a: subprocess.run(['git', '-C', sib, *a], capture_output=True, text=True)
    gs('init', '-q'); gs('config', 'user.email', 't@t'); gs('config', 'user.name', 't'); open(os.path.join(sib, 'q.md'), 'w').write('`ROUTE-1` віддано\n')
    gs('add', '.'); gs('commit', '-qm', 'ROUTE-1 віддано\n\nClaude-Session: x/session_TEST')
    out_s, _ = run(d, tr=tr); import shutil; shutil.rmtree(sib, ignore_errors=True)
    c('слід у сусідньому репо сесії (ядро) — теж слід (S75: шукали лише в першому)', 'ROUTE-1 віддай' not in out_s and 'зі слідом 3' in out_s)
    _rs = os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID'); os.environ['LENS_DD_TAIL'] = ''; os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = ''
    out_n, _ = run(d, tr=tr); os.environ['LENS_DD_TAIL'] = 'TEST'
    if _rs is None: os.environ.pop('CLAUDE_CODE_REMOTE_SESSION_ID', None)
    else: os.environ['CLAUDE_CODE_REMOTE_SESSION_ID'] = _rs
    c('ключа сесії нема → ⓘ «не перевірено», не ⚠ на кожен пункт (S75: фоном «зі слідом 0 · ⚠ 68»)', out_n.startswith('ⓘ ключа сесії нема'))
    model('не можу'); out, rc = run(d, tr=tr); c('відповідь не JSON → ✗, вихід 1', out.startswith('✗') and rc == 1)
    c('журналу нема → ⓘ, не ✓', run(d, tr=os.path.join(d, 'none.jsonl'))[0].startswith('ⓘ'))
    os.environ.update(LENS_DRIFT_DIR=d, LENS_DRIFT_FORCE='1')
    a1 = auto(d, spawn=False, tr=tr); c('auto: кешу нема → «запущена фоном», не чекає моделі', a1 and 'фоном' in a1[1])
    model([{'msg': 1, 'kind': 'доручення', 'quote': 'ROUTE-1 віддай сесії EquipLens', 'what': 'x', 'keys': ['ROUTE-1']}])
    open(cache_path(ts), 'w').write(run(d, tr=tr)[0]); a2 = auto(d, tr=tr); c('auto: кеш з ⚠ → ⚠ у ревізії', a2 and a2[0] == '⚠')
    os.remove(fake)   # модель далі недоступна: витяг — лише з кешу
    open(f'{d}/q.md', 'a').write('`ROUTE-1` — EquipLens\n'); g('commit', '-qam', 'ROUTE-1\n\nClaude-Session: x/session_TEST'); a3 = auto(d, tr=tr)
    c('auto: рішення закомічено після кешу → ⚠ гасне без нового виклику (аудит 24.12)', a3 and a3[0] == 'ⓘ' and 'зі слідом 1' in a3[1])
    os.environ['LENS_DRIFT_AUTO'] = '0'; c('auto: LENS_DRIFT_AUTO=0 → вимкнено', auto(d, tr=tr) is None)
    for k in ('LENS_KW_CMD', 'LENS_DD_TAIL', 'LENS_DRIFT_DIR', 'LENS_DRIFT_FORCE', 'LENS_DRIFT_AUTO'): os.environ.pop(k, None)
    for n, v in ok: print(('✓ ' if v else '✗ ') + n)
    bad = sum(1 for _, v in ok if not v); print(f'─── konst_words selftest: {len(ok) - bad}/{len(ok)} ───'); return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['selftest']: sys.exit(selftest())
    if a[:1] != ['run']: print('konst_words.py run [<репо>] [--dry] | selftest'); sys.exit(2)
    rest = [x for x in a[1:] if not x.startswith('--')]
    out, rc = run(rest[0] if rest else '.', '--dry' in a); print(out); sys.exit(rc)
