#!/usr/bin/env python3
# живе доки: рецепти кукбуку пропонують узяти готовий код з продукту (`Репо:шлях` + «узяти готове», «готовий код», «--kind text»).
"""Збірка рецепту: рецепт із готовим кодом доводиться збіркою за його текстом, не запитаннями до моделі.
Чому (Konst 25.12.2026: «якщо б вона його прочитала би, то зайшла би в тупік»): A140 пройшов два іспити запитаннями, агент сказав «можна передавати», а зібране рівно за
текстом не показувало обраної сцени — двох викликів у рецепті не було. Світ: блок коду зветься перевіреним, лише коли його виконує машина (docs.ray.io «How to write code snippets»; temporal.io «how to keep docs code examples from breaking», 25.12.2026).
  python3 tools/claude-code/cookbook_build.py run A140    → збірка + кожна вада мусить почервоніти → печатка в kernel/cookbook/build/stamps.json
  python3 tools/claude-code/cookbook_build.py check [A140] [--quiet]  → печатка ≡ тексту рецепту, тесту й коду продукту (продукту поруч нема — «код не звірено»)
  python3 tools/claude-code/cookbook_build.py blind A140 [--model claude-sonnet-5-6] [--effort high]  → сліпа збірка: модель у порожній теці має лише текст рецепту й завдання
      (тест --task), складає сама; готове міряє той самий тест (--app=<тека>), не її звіт. Вислід — у печатці поруч (blind). Konst 02.01.2027: «механізм, який імітує
      самостійне збирання рецепту… щоб інший проєкт зміг його дійсно перевикористати». Світ: агент як «синтетичний користувач» документації — Drasi; суддя окремий від
      складача — vercel.com/academy «Verify in fresh context» (02.01.2027). Запуск іншої моделі — рядком у чат наперед (MODELS.md П1)
  python3 tools/claude-code/cookbook_build.py selftest    → зуби без браузера
Тест рецепта — kernel/cookbook/build/<номер>.mjs: бере каркас І правила з тексту рецепту (--recipe=), код — з продукту (--src=), знає --teeth, --drop=<вада>, --code (хеш узятого коду);
перший рядок з «// продукт: <Репо>» — звідки код (типово QR-Lens). Стережуть: commit_files.py п. 23 (коміт) · promise-guard.sh ⑪ (заява «рецепт готовий») · cookbook_check.py п. 8 (старт)."""
import datetime, hashlib, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'hooks'))
from commit_files import cb_recipes, cb_rewritten, CB_VOL
ROOT = os.path.dirname(os.path.dirname(HERE)); DIR = 'kernel/cookbook/build'; STAMPS = DIR + '/stamps.json'
CODE = re.compile(r'(?<![\w/.-])[A-Za-z][\w-]*:(?!//)[^`\s]+\.(?:html?|css|[mc]?jsx?|tsx?|py|sh|sql|toml|ya?ml)(?![\w])')
TAKE = re.compile(r'(?i)(?<!не )(?:(?:бери|візьми|(?:у|в)зяти)\s+(?:як є|готов\w+)|готов\w{2,3} код|--kind text|скопію\w+|(?<![\w-])код\s*[—–:-]\s*`[A-Za-z][\w-]*:(?!//))')
MODEL = re.compile(r'(?i)код лише зразок')   # новий рецепт з адресою коду мусить сказати, чи його беруть, чи тільки дивляться
OWN = re.compile(r'^\*\*Іспит рецепту:\*\* \d\d\.\d\d\.\d{4}')   # лише сам запис про іспит і лише поза кодом: рядок коду з цими словами — код (Sonnet 25.12.2026 №2)
FIELDS = ('text', 'test', 'code', 'date', 'teeth')

def takes(text):   # «код лише зразок» у рядку з адресою стосується лише її; окремим рядком — усього рецепта (Sol 26.12.2026 №2: один зразок ховав готовий код поруч)
    if re.search(r'(?m)^\*\*Готовий код:\*\*', re.sub(r'(?ms)^```.*?^```', '', text)): return True   # каркас у самому рецепті — теж готовий код (Sol 29.12.2026)
    ls = text.split('\n'); fence = [sum(x.startswith('```') for x in ls[:i]) % 2 for i in range(len(ls))]
    if any(MODEL.search(l) and not CODE.search(l) and not f for l, f in zip(ls, fence)): return False
    t = '\n'.join(l for l in ls if not MODEL.search(l)); return bool(CODE.search(t) and TAKE.search(t))
def h(s): return hashlib.sha256((s if isinstance(s, bytes) else s.encode())).hexdigest()[:12]
def text_hash(t):   # переноси рядків — частина коду: «// …» перед «});» ламає каркас (Sol 25.12.2026 №1)
    out, code = [], False
    for l in t.strip().split('\n'):
        if l.startswith('```'): code = not code
        if code or not OWN.match(l): out.append(l if code else l.rstrip())   # пробіл у кінці рядка коду — теж код (Sol 02.01.2027 №3)
    return h('\n'.join(out).strip())

def gap(k, text, stamps, test):
    """Рецепт ⟂ печатка → чого бракує, або ''. test — байти тесту чи None."""
    if test is None: return 'пропонує готовий код, а тесту збірки нема' if takes(text) else ''
    s = stamps.get(k)
    if not isinstance(s, dict) or any(not s.get(f) for f in FIELDS): return 'збірку не проганяли'   # печатка без усіх полів — не від run
    if s.get('text') != text_hash(text): return 'текст змінився після збірки'
    if s.get('test') != h(test): return 'тест змінився після збірки'
    return ''

def judge(old, new, stamps, tests, had=()):
    """Сторож коміту: old / new — {номер: текст}. Мовчить про рецепти, яких коміт не чіпав; рецепт без тесту, що вже пропонував код, — борг (⚠ старту), не ✗, доки не переписаний (поріг — п. 18).
    Новий чи змінений текст із тестом — ще й сліпа збірка ✓ на цьому ж тексті й тесті (Konst 02.01.2027: «щоб він одразу підлягав іспиту і сліпій збірки», «дефолтом»)."""
    bad = [f'{k}: тест збірки прибрано, а рецепт лишився — поверни {DIR}/{k}.mjs' for k in had if k not in tests and k in new and takes(new[k])]   # had — тести в HEAD (Sol №3); готового коду вже не пропонує — збирати нічого (Sol 02.01.2027 №8)
    for k, t in new.items():
        if k in had and k not in tests: continue
        if k not in old and k not in tests and CODE.search(t) and not TAKE.search(t) and not MODEL.search(t):
            bad.append(f'{k}: новий рецепт веде на код продукту й не каже, чи його беруть, — рядок «**Готовий код:** `Репо:шлях`» (тоді й тест збірки) або «код лише зразок»'); continue
        g = gap(k, t, stamps, tests.get(k))
        if not g and k in tests and (k not in old or text_hash(old[k]) != text_hash(t)):
            w = blind_word(k, t, stamps.get(k), tests[k])
            if not w.endswith('✓'): bad.append(f'{k}: {w}' + ('' if 'cookbook_build' in w or 'не вміє' in w else f' — python3 tools/claude-code/cookbook_build.py blind {k}'))
            continue
        if not g or (k not in tests and k in old and takes(old[k]) and not (cb_rewritten(old[k], t) or cb_rewritten(t, old[k]))): continue   # друге — вирізано стільки ж (Sol 02.01.2027 №4)
        if old.get(k) == t and stamps.get(k, {}).get('test') == h(tests.get(k) or b''): continue
        bad.append(f'{k}: {g} — ' + (f'python3 tools/claude-code/cookbook_build.py run {k}' if k in tests else f'напиши {DIR}/{k}.mjs (зразок — A140.mjs), тоді cookbook_build.py run {k}'))
    return bad

def recipes(root):
    out = {}; d = os.path.join(root, 'kernel/cookbook')
    for f in sorted(os.listdir(d)):
        if CB_VOL.match('kernel/cookbook/' + f): out.update(cb_recipes(open(os.path.join(d, f), encoding='utf-8').read()))
    return out
def tests(root):
    d = os.path.join(root, DIR); return {f[:-4]: open(os.path.join(d, f), 'rb').read() for f in os.listdir(d) if re.fullmatch(r'[ABT]\d+\.mjs', f)} if os.path.isdir(d) else {}
def stamps(root):
    try: return json.load(open(os.path.join(root, STAMPS), encoding='utf-8'))
    except (OSError, ValueError): return {}
def product(root, test):
    m = re.search(r'// продукт: ([\w-]+)', (test or b'').decode('utf-8', 'replace')); n = m.group(1) if m else 'QR-Lens'
    p = os.path.join(os.path.dirname(os.path.abspath(root)), n); return n, p if os.path.isdir(p) else None

def code_hash(root, k, text, src):
    with tempfile.NamedTemporaryFile('w', suffix='.md', encoding='utf-8') as f:   # той самий текст, що й у run (Sol №8)
        f.write(text); f.flush()
        r = subprocess.run(['node', os.path.join(root, DIR, k + '.mjs'), '--code', '--recipe=' + f.name, '--src=' + src], capture_output=True, text=True, timeout=30)
    return r.stdout.strip() if not r.returncode else 'код не читається'

def state(root, k, R=None):
    """→ (мітка, слово): ✓ зібрано · ✗ бракує · ⚠ сліпої збірки ✓ на цьому тексті нема · ⓘ коду продукту поруч нема."""
    R = R or recipes(root); T = tests(root); S = stamps(root)
    if k not in R: return '✗', 'такого рецепта нема'
    g = gap(k, R[k], S, T.get(k))
    if g and not (k not in T and k in S): return '✗', g
    if k not in T and k in S: return '✗', 'тест збірки зник, а печатка лишилась'
    if k not in T: return '✓', 'готового коду не пропонує — збирати нічого'
    n, src = product(root, T[k]); d = f'зібрано {S[k]["date"]}, вад спіймано {S[k]["teeth"]}'
    bw = blind_word(k, R[k], S[k], T[k]); bad = not bw.endswith('✓')   # не вийшла, не було, на старішому тексті — не готовність: чути на старті й тоді, коли продукту поруч нема (аудит Sonnet, Konst «дефолтом», 02.01.2027)
    if not src: return '⚠' if bad else 'ⓘ', f'{d}; код {n} не звірено — репо поруч нема; {bw}'
    try: now = code_hash(root, k, R[k], src)
    except (OSError, subprocess.SubprocessError) as e: return 'ⓘ', f'{d}; код {n} не звірено — {type(e).__name__}'
    if now != S[k].get('code'): return '✗', f'код {n} змінився після збірки — run {k}'
    return '⚠' if bad else '✓', d + '; ' + bw

def run(root, k):
    R, T = recipes(root), tests(root)
    if k not in R or k not in T: sys.exit(f'✗ {k}: ' + ('рецепта нема в томах' if k not in R else f'нема {DIR}/{k}.mjs'))
    n, src = product(root, T[k])
    if not src: sys.exit(f'✗ {k}: код — у {n}, а репо поруч нема (add_repo, лише читання)')
    with tempfile.NamedTemporaryFile('w', suffix='.md', encoding='utf-8') as f:
        f.write(R[k]); f.flush()
        go = lambda *a: subprocess.run(['node', os.path.join(root, DIR, k + '.mjs'), '--recipe=' + f.name, '--src=' + src, *a], capture_output=True, text=True, timeout=120)
        teeth = dict(x.split(':') for x in go('--teeth').stdout.split() if ':' in x); c = go('--code'); code = c.stdout.strip() if c.returncode == 0 else ''   # впав, хоч щось і надрукував, — хешу нема (аудит Sol 29.12.2026)
        if len(teeth) < 2 or not code: sys.exit(f'✗ {k}: тест без вад (--teeth друкує «вада:номер перевірки») чи хешу коду (--code) — печатки не буде')
        base = go(); print(base.stdout + base.stderr[-600:], end='')
        if base.returncode: sys.exit(f'✗ {k}: за текстом рецепту не збирається — правити рецепт, не тест')
        with ThreadPoolExecutor(min(4, os.cpu_count() or 2)) as ex: res = list(ex.map(lambda x: go('--drop=' + x), teeth))
        hit = lambda x, r: next((l for l in r.stdout.splitlines() if l.startswith(f'✗ {teeth[x]} ')), '')   # саме та перевірка, не будь-який ✗ (Sol №10)
        blind = [x for x, r in zip(teeth, res) if r.returncode != 1 or not hit(x, r) or 'збірка не склалась' in r.stdout]
        for i, x in enumerate(teeth):   # промовчала під навантаженням — ще до двох спроб самотньо: сама перевірка на здоровому коді зелена, тож ✗ тут може дати лише вада (QR S36, 26.12: edit400 тримається на 100 мс)
            for _ in range(2):
                if x in blind: res[i] = go('--drop=' + x); blind = [y for y in blind if y != x] if res[i].returncode == 1 and hit(x, res[i]) and 'збірка не склалась' not in res[i].stdout else blind
    for x, r in zip(teeth, res): print(f'вада «{x}»: ' + ('✗ як і треба — ' + hit(x, r)[2:90] if x not in blind else 'НЕ спіймано ' + (r.stdout + r.stderr)[-200:]))
    if blind: sys.exit(f'✗ {k}: тест не бачить вад: {", ".join(blind)}')
    S = stamps(root); S[k] = {'date': datetime.date.today().strftime('%d.%m.%Y'), 'text': text_hash(R[k]), 'test': h(T[k]), 'code': code, 'teeth': len(teeth), **({'blind': S[k]['blind']} if S.get(k, {}).get('blind') else {})}
    open(os.path.join(root, STAMPS), 'w', encoding='utf-8').write(json.dumps(S, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    print(f'✓ {k}: зібрано за каркасом, правками й адресами з тексту (пояснення прозою машина не судить), вад спіймано {len(teeth)} — печатка в {STAMPS}\nⓘ далі — сліпа збірка: cookbook_build.py blind {k} (кукбук INDEX «Як читати» п. 7)')

can_blind = lambda test: all(re.search(rb'--' + x + rb'|arg\(.' + x + rb'.\)|has\(.' + x, test or b'') for x in (b'task', b'app'))   # без --app прилад зміряв би свій каркас, не складене моделлю

def blind_word(k, text, s, test):
    """Сліпа збірка ⟂ теперішній текст → слово для check."""
    if not can_blind(test): return 'сліпої збірки тест ще не вміє (--task, --app; зразок — A140.mjs)'
    b = (s or {}).get('blind')
    if not b: return f'сліпої збірки не було — cookbook_build.py blind {k}'
    w = f'сліпа збірка {b["date"]} · {b["model"]}: ' + ('✓' if b['ok'] else '✗ НЕ ВИЙШЛО')
    old = [x for x, same in (('тексті', b['text'] == text_hash(text)), ('тесті', b.get('test') == h(test))) if not same]   # послаблений тест старого ✓ не тримає
    return w + (f' — на старішому {" і ".join(old)}, повтори' if old else '')

# Сліпа — машиною, не проханням: голе «Read» у --allowedTools відкривало б увесь диск (code.claude.com/docs/en/permissions, 02.01.2027). Читати у своїй теці dontAsk дає й так, поза нею — відмова.
ALONE = ['--tools', 'Read,Write,Edit,Glob,Grep', '--allowedTools', 'Edit(./**)', '--permission-mode', 'dontAsk', '--setting-sources', 'local', '--disable-slash-commands', '--no-session-persistence']

def bites(js, rf, src):
    """Порожня тека в --app мусить почервоніти: інакше тест міряє свій каркас, і ✓ сліпої збірки нічого не каже (Sol 02.01.2027 №1)."""
    with tempfile.TemporaryDirectory() as e: return subprocess.run(['node', js, '--recipe=' + rf, '--src=' + (src or ''), '--app=' + e], capture_output=True, text=True, timeout=120).returncode != 0

def blind(root, k, model, effort):
    R, T = recipes(root), tests(root); n, src = product(root, T.get(k))
    if k not in R or not can_blind(T.get(k)): sys.exit(f'✗ {k}: ' + ('рецепта нема в томах' if k not in R else 'тест не вміє --task / --app — допиши (зразок — A140.mjs)'))
    d = tempfile.mkdtemp(prefix=f'blind-{k}-'); app = os.path.join(d, 'app'); os.mkdir(app); rf = os.path.join(d, 'RECIPE.md'); open(rf, 'w', encoding='utf-8').write(R[k]); js = os.path.join(root, DIR, k + '.mjs')
    task = subprocess.run(['node', js, '--task'], capture_output=True, text=True, timeout=30).stdout.strip()
    if len(task) < 80: sys.exit(f'✗ {k}: --task нічого не сказав')
    if not bites(js, rf, src): sys.exit(f'✗ {k}: тест дає ✓ порожній теці — міряє не складене (--app не читає); модель не кличу')
    q = ('Ти — агент іншого продукту. У теці — лише RECIPE.md; ні ядра, ні продукту, де це вже зроблено, у тебе нема й не шукай їх. Прочитай рецепт і збери за ним у теці app/ те, що просить завдання. '
         'Чого рецепт не каже — зроби на свій розсуд і запиши.\n\nЗАВДАННЯ:\n' + task + '\n\nНаприкінці відповідай українською, коротко: (1) де рецепт змусив здогадуватись чи суперечив собі — рядок рецепта · що ти вирішив · що дописати; '
         '(2) що в рецепті зайве для цього завдання; (3) чого боїшся у своїй збірці.')
    r = subprocess.run(['claude', '-p', q, '--model', model, '--effort', effort, *ALONE, '--max-budget-usd', '3'], cwd=d, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=1500)
    open(os.path.join(d, 'REPORT.md'), 'w', encoding='utf-8').write(r.stdout + r.stderr); print(f'===== {model} · {effort} · вихід {r.returncode} · {d}\n' + r.stdout.strip())
    if r.returncode: sys.exit('✗ модель не закінчила — вироку нема')
    m = subprocess.run(['node', js, '--recipe=' + rf, '--src=' + (src or ''), '--app=' + app], capture_output=True, text=True, timeout=120); print('===== прилад\n' + m.stdout + m.stderr[-600:], end='')
    good = m.returncode == 0 and '✓ ' in m.stdout   # мовчазний прилад — не ✓
    S = stamps(root); S.setdefault(k, {})['blind'] = {'date': datetime.date.today().strftime('%d.%m.%Y'), 'model': model, 'ok': good, 'text': text_hash(R[k]), 'test': h(T[k])}
    open(os.path.join(root, STAMPS), 'w', encoding='utf-8').write(json.dumps(S, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    print(('✓' if good else '✗') + f' {k}: сліпа збірка ' + ('працює за виміром приладу' if good else 'НЕ працює — правити рецепт (чи тест, якщо винен він)') + '; зауваження моделі — кандидати, вирок кожному')
    return 0 if good else 1

def selftest():
    A = '## A9. Х\n**Узяти готове:** `QR-Lens:tools/a.html`\n'; P = '## A8. Y\nпроза\n'; t = b'--task --app'; s = lambda x, ok=True: {'A9': {'text': text_hash(x), 'test': h(t), 'code': 'c', 'date': '25.12.2026', 'teeth': 2, 'blind': {'date': '02.01.2027', 'model': 'm', 'ok': ok, 'text': text_hash(x), 'test': h(t)}}}
    C = [('новий рецепт з кодом, тесту нема → ✗', bool(judge({}, {'A9': A}, {}, {}))),
         ('новий рецепт без коду → тиша', judge({}, {'A8': P}, {}, {}) == []),
         ('тест є, збірки не було → ✗', bool(judge({}, {'A9': A}, {}, {'A9': t}))),
         ('печатка на цьому тексті → тиша', judge({}, {'A9': A}, s(A), {'A9': t}) == []),
         ('рядок зник після збірки → ✗ (справжній випадок A140)', 'текст змінився' in ''.join(judge({'A9': A + 'QRZ.sharp()\n'}, {'A9': A}, s(A + 'QRZ.sharp()\n'), {'A9': t}))),
         ('тест послаблено після збірки → ✗', 'тест змінився' in ''.join(judge({'A9': A}, {'A9': A}, s(A), {'A9': b'x'}))),
         ('дописано лише рядок іспиту → тиша', judge({'A9': A}, {'A9': A + '**Іспит рецепту:** 25.12.2026 · Haiku\n'}, s(A), {'A9': t}) == []),
         ('старий рецепт з кодом без тесту, дрібна правка → тиша (борг — на старті)', judge({'A9': A}, {'A9': A + 'слово\n'}, {}, {}) == []),
         ('у старий рецепт дописали готовий код → ✗', bool(judge({'A9': P}, {'A9': A}, {}, {}))),
         ('зник лише перенос рядка → ✗ (Sol №1)', 'текст змінився' in ''.join(judge({'A9': A + '// x\n});\n'}, {'A9': A + '// x });\n'}, s(A + '// x\n});\n'), {'A9': t}))),
         ('тест прибрано, рецепт лишився → ✗ (Sol №3)', 'прибрано' in ''.join(judge({'A9': A}, {'A9': A}, s(A), {}, {'A9'}))),
         ('рядок коду зі словами «Іспит рецепту» → текст змінився (Sonnet №2)', text_hash(A + '```\nx\n```') != text_hash(A + '```\nx\n**Іспит рецепту:** 25.12.2026\n```')),
         ('печатка без усіх полів → ✗ (Sonnet №12)', bool(judge({}, {'A9': A}, {'A9': {'text': text_hash(A), 'test': h(t)}}, {'A9': t}))),
         ('«Бери як є: шлях без лапок», «Візьми готовий блок» → упізнано; «не скопіюй» → ні (Sonnet №9, 11)', takes('Бери як є: QR-Lens:a.js') and takes('Візьми готовий блок із `QR-Lens:a.js`') and not takes('Не скопіюй `QR-Lens:a.js`')),
         ('«джерело готового коду», «код — `Репо:…`», .sh → упізнано (Sol №2)', all(takes(x) for x in ('Джерело готового коду — `QR-Lens:a.js`', 'код — `QR-Lens:a.html` `f`', 'Скопіюй `QR-Lens:a.sh`'))),
         ('готовий код в одному рядку, зразок — у другому → збірка потрібна (Sol 26.12 №2)', takes('Готовий код: `QR-Lens:a.html`\nВигляд — `QR-Lens:b.html`, код лише зразок') and not takes('Готовий код: `QR-Lens:a.html`\nТут код лише зразок')),
         ('репо з малої літери: `svitlo-uz:…` → готовий код, https:// → ні (Sonnet 26.12)', takes('Готовий код: `svitlo-uz:site/a.mjs`') and not takes('Готовий код: https://x.io/a.js')),
         ('«код лише зразок» → не готовий код', not takes('Скопіюй `QR-Lens:a.sh`; код лише зразок')),
         ('новий рецепт з адресою коду й без слова, що з ним робити → ✗', 'не каже' in ''.join(judge({}, {'A9': '## A9. X\nЗразок — `QR-Lens:a.js`\n'}, {}, {})))]
    C += [('«**Готовий код:** каркас нижче» без адреси → збірка потрібна (Sol 29.12)', takes('**Готовий код:** каркас нижче\n```html\n<p>\n```') and not takes('```\n**Готовий код:** x\n```')),
          ('«код лише зразок» у коментарі коду — не виняток (Sol 29.12)', takes('```css\n/* код лише зразок */\n```\nСкопіюй `QR-Lens:a.css`'))]
    bt = b'--task --app'; bs = {'blind': {'date': '02.01.2027', 'model': 'm', 'ok': True, 'text': text_hash(A), 'test': h(bt)}}
    C += [('сліпа збірка: тест не вміє · не було · на старому тексті · чинна — чотири різні слова', 'не вміє' in blind_word('A9', A, bs, b'x') and 'не було' in blind_word('A9', A, {}, bt) and 'повтори' in blind_word('A9', A + 'y', bs, bt) and blind_word('A9', A, bs, bt).endswith('✓'))]
    fail = {'blind': {**bs['blind'], 'ok': False}}; N = A + 'новий рядок\n'; nb = {k: v for k, v in s(N)['A9'].items() if k != 'blind'}; J = lambda o, n, st, tt=t: ''.join(judge(o, {'A9': n}, {'A9': st} if st else {}, {'A9': tt} if tt else {}))
    big = A + ' '.join(f'слово{i} крок' for i in range(90)); old = {'A9': A}
    C += [('змінений рецепт: сліпої збірки не було → ✗', 'не було' in J(old, N, nb) and 'не було' in J({}, N, nb)),
          ('змінений рецепт: сліпа збірка на старішому тексті → ✗', 'повтори' in J(old, N, {**nb, 'blind': s(A)['A9']['blind']})),
          ('змінений рецепт: сліпа збірка не вийшла → ✗', 'НЕ ВИЙШЛО' in J(old, N, s(N, False)['A9'])),
          ('змінений рецепт: тест не вміє --task / --app → ✗', 'не вміє' in J(old, N, {**nb, 'test': h(b'x')}, b'x')),
          ('змінений рецепт: сліпа збірка ✓ на цьому тексті → тиша', J(old, N, s(N)['A9']) == ''),
          ('змінено лише тест чи рядок іспиту, збірка ✓ → сліпої не вимагаю', J(old, A, {**s(A)['A9'], 'blind': None}) == '' and J(old, A + '**Іспит рецепту:** 02.01.2027 · x\n', {**s(A)['A9'], 'blind': None}) == ''),
          ('старий рецепт із кодом без тесту: переписано → ✗, дрібна правка → тиша', 'тесту збірки нема' in J(old, big, None, None) and J(old, N, None, None) == ''),
          ('старий рецепт без тесту: вирізано майже все → ✗ (Sol 02.01.2027 №4)', 'тесту збірки нема' in J({'A9': big}, A, None, None)),
          ('готового коду вже не пропонує, тест прибрано → тиша (Sol 02.01.2027 №8)', judge(old, {'A9': P}, {}, {}, {'A9'}) == []),
          ('пробіл у кінці рядка коду → текст змінився; у прозі → ні (Sol 02.01.2027 №3)', text_hash(A + '```\nx \ny\n```') != text_hash(A + '```\nx\ny\n```') and text_hash(A + 'x \ny') == text_hash(A + 'x\ny'))]
    with tempfile.TemporaryDirectory() as t:
        def bite(code): open(t + '/t.mjs', 'w').write(code); return bites(t + '/t.mjs', t + '/r.md', None)
        C += [('тест, що --app не читає, дає ✓ порожній теці → не приймаю (Sol 02.01.2027 №1)', not bite('// --task --app\nconsole.log("✓ 1")') and bite('process.exit(1)'))]
    def mark(st):   # ціла теперішня перевірка на підставному ядрі: продукту поруч нема
        with tempfile.TemporaryDirectory() as t:
            os.makedirs(os.path.join(t, DIR)); open(os.path.join(t, DIR, 'A9.mjs'), 'wb').write(bt); open(os.path.join(t, STAMPS), 'w').write(json.dumps({'A9': {**{k: v for k, v in s(A)['A9'].items() if k != 'blind'}, 'test': h(bt), **st}}))
            return state(t, 'A9', {'A9': A})
    C += [('сліпа збірка не вийшла → ⚠, не ✓ і не тиша (Sonnet 02.01.2027)', mark(fail)[0] == '⚠' and 'НЕ ВИЙШЛО' in mark(fail)[1] and mark(bs)[0] == 'ⓘ'),
          ('сліпої збірки не було чи вона на старішому тексті → ⚠ на старті', mark({})[0] == '⚠' and mark({'blind': {**bs['blind'], 'text': 'x'}})[0] == '⚠'),
          ('тест уміє --task, та не --app → «не вміє» (Haiku 02.01.2027)', 'не вміє' in blind_word('A9', A, bs, b'--task')),
          ('тест змінили після сліпої збірки → «повтори»', 'тесті, повтори' in blind_word('A9', A, bs, bt + b' ') and 'повтори' not in blind_word('A9', A, bs, bt)),
          ('сліпій моделі відкрито лише її теку: голих Read · Glob · Grep · Write у дозволах нема', ALONE[ALONE.index('--allowedTools') + 1:ALONE.index('--permission-mode')] == ['Edit(./**)'])]
    if os.environ.get('CB_INJECT') == '1': C = [(n, False) for n, _ in C[:1]] + C[1:]
    for n, ok in C: print('✓' if ok else '✗', n)
    print(f'пунктів ✓ {sum(o for _, o in C)} з {len(C)}'); return 0 if all(o for _, o in C) else 1

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--quiet']; quiet = '--quiet' in sys.argv; cmd = a[0] if a else ''
    if cmd == 'selftest': sys.exit(selftest())
    if cmd == 'run' and len(a) == 2: run(ROOT, a[1]); sys.exit(0)
    if cmd == 'blind' and len(a) >= 2:
        o = lambda n, d: a[a.index(n) + 1] if n in a else d
        sys.exit(blind(ROOT, a[1], o('--model', 'claude-sonnet-5-6'), o('--effort', 'high')))
    if cmd == 'check':
        R = recipes(ROOT); T = tests(ROOT); rc = 0
        for k in a[1:] or [k for k in R if k in T or takes(R[k])]:
            m, w = state(ROOT, k, R); debt = m == '✗' and k not in T and k in R; rc |= m == '✗' and (not debt or bool(a[1:]))
            if not (quiet and m in '✓ⓘ'): print('⚠' if debt and not a[1:] else m, f'{k}: {w}')
        sys.exit(rc)
    sys.exit(__doc__)
