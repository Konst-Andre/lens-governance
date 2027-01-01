#!/usr/bin/env python3
# «перенос без втрат» (ASSET-1) — чи ресурс, узятий з іншого продукту, той самий, що в джерелі: картинка, шрифт, звук, документ, дані, шматок CSS / руху / шейдера.
# живе доки: продукти Lens беруть ресурси один в одного (марки StockCheck → QR-Lens, рушій іконок ядра → продукти).
# Звідки (QR-Lens CC-34, 25.12.2026, Konst: «якщо б я цього не помітив, ти міг би просто зіпсувати мою роботу»): агент зменшив 15 марок
#   StockCheck 112 → 90 точок, перестиснув, вирізав тло наново й не сказав; звіряв «на око» й лише на білому. Помітив Konst, двічі.
# ПРАВИЛО: ресурс іде рідним файлом, байт у байт. Змінювати (розмір, формат, тло, стиснення) — лише коли рідний справді не підходить, лише зі слова
#   Konst, лише з ОРИГІНАЛУ одним кроком (не з копії копії), з рецептом. Замір «схоже» — не доказ: доказ — рівність.
# Запуск (тека репо — типово поточна):
#   (з теки продукту: python3 ../lens-governance/tools/claude-code/asset_same.py …)
#   python3 asset_same.py add <файл> --from <Репо:шлях> [--commit <хеш>] [--name <ім'я>]   → звіряє й дописує рядок у список; не те саме — ✗, рядка нема.
#     --name — судити лише між мітками `asset:<ім'я>` … `/asset:<ім'я>` (у файлі є й своє вшите: шаблон сайту)
#   python3 asset_same.py add <файл> --from <Репо:шлях> --kind text --name <ім'я>   → шматок коду: CSS, рух, шейдер · --kind data → JSON
#   python3 asset_same.py add <файл> --from <Репо:шлях> --derived "<команда-рецепт>" --word "<слово Konst>"   → свідомо змінене
#   python3 asset_same.py add <файл> --made "<чим зроблено тут і чому>"                               → власний ресурс, джерела нема
#   python3 asset_same.py check [<тека репо>] [--net]  → кожен рядок списку ⟂ файл ІЗ ТОГО коміту джерела; exit 1 — є ✗; --net — нема клону джерела, бере з GitHub
#   python3 asset_same.py look <файл> <вихід.png>  → копія поруч з оригіналом на білому, сірому й темному (дивитись очима: рівність тла не судить)
#   python3 asset_same.py selftest                 (зуби — AS_INJECT, перелік у selftest)
# Список — `tools/asset_sources.json` репо, що ВЗЯЛО ресурс. Хеші в ньому пише лише `add`; число в списку — не доказ, доказ — файл із коміту джерела.
# Види: bytes — файл цілком або все вшите в текст base64 (порівнюються ДЕКОДОВАНІ байти: інший запис у коді — не різниця) · data — JSON за змістом
#   (пробіли й порядок ключів — не різниця) · text — шматок між мітками `asset:<ім'я>` … `/asset:<ім'я>` у коментарях будь-якої мови; у джерелі ті
#   самі рядки поспіль (відступи — не різниця); чи не загублено кінець, прилад бачить лише за дужками або мітками в самому джерелі — звір «рядків: N». Вигляд і рух на екрані судить port_same.py (шейдер — з замороженим часом і зерном), тут — лише код.
# Межі: не бачить, що дві правильні картинки поміняли місцями (це тест продукту) · вшитий у текст `<svg>` — лише видом text · джерело поруч не склоноване —
#   звіряється лише зі списком і так і пише (ⓘ), не ✓.
#   base64, розрізане лапками на шматки ("…" + "…"), не бачить.
# Рецензія Sonnet 5.6 25.12.2026 (8 вад із доказами, всі виправлено): лишилась 1 марка з 15 — було ✓; --made вимикав сторожа для файла назавжди.
# Сторож коміту — hooks/commit_files.py п. 21 (кличе news()): нова картинка чи вшитий файл без рядка в списку.
import base64, binascii, datetime, fnmatch, hashlib, json, os, re, subprocess, sys

LIST = 'tools/asset_sources.json'
INJ = lambda: os.environ.get('AS_INJECT', '')
MEDIA = re.compile(r'\.(png|jpe?g|webp|gif|ico|avif|svg|woff2?|ttf|otf|mp3|wav|m4a|ogg|mp4|glb|wasm|pdf|docx)$', re.I)
TEXT = re.compile(r'\.(html?|js|mjs|cjs|ts|css|scss|less|json|webmanifest|jsonc|py|svg|md|txt|xml|ya?ml|tsx|jsx|vue|svelte)$', re.I)
SHOT = re.compile(r'(^|/)(archive|reviews|sources|shots|fixtures?)/')   # окремі файли-знімки — не перенесений ресурс; вшите base64 у shots/ судимо: саме там лежали зіпсовані марки
OLD = re.compile(r'(^|/)(archive|reviews|sources|fixtures?)/')
B64 = re.compile(rb'[A-Za-z0-9+/]{200,}={0,2}')
WRAP = re.compile(rb'(?<![A-Za-z0-9+/])(?:[A-Za-z0-9+/]{60,199}\r?\n[ \t]*){2,}[A-Za-z0-9+/]{1,199}={0,2}')   # base64, розкладене рядками по 64–76
HEX = re.compile(rb'[0-9a-fA-F]+')
MIN = 150   # байтів після декодування: дрібніше — заглушки 1×1


def git(top, *a):
    r = subprocess.run(['git', '-C', top, *a], capture_output=True)
    return r.stdout if r.returncode == 0 else None

def sha(b): return hashlib.sha256(b).hexdigest()

def atoms(b):
    """Байти файла → {sha256 декодованого} усього вшитого base64."""
    out = {}
    for s in [m.group(0) for m in B64.finditer(b or b'')] + [re.sub(rb'\s', b'', m.group(0)) for m in WRAP.finditer(b or b'')]:
        s = s.rstrip(b'=')
        if len(s) % 4 == 1 or HEX.fullmatch(s): continue   # не base64: довге слово, хеш чи ключ шістнадцятковим
        try: d = base64.b64decode(s + b'=' * (-len(s) % 4))
        except (binascii.Error, ValueError): continue
        if len(d) >= MIN: out[sha(d)] = d
    return out

def parts(path, b, name=None):
    """Що порівнюємо видом bytes: у текстовому файлі — вшите (з --name — лише між мітками); решта — файл цілком."""
    if name: return atoms((fragment(b.decode('utf-8', 'replace'), name) or '').encode())
    if TEXT.search(path) and not path.lower().endswith('.svg'): return atoms(b) or {sha(b): b}   # вшитого нема — файл цілком (`xray.js`, `.md`; аудит Sonnet 29.12.2026)
    return {sha(b): b}

def canon(b): return sha(json.dumps(json.loads(b.decode('utf-8-sig'), parse_float=lambda x: ['#n', x], parse_int=lambda x: ['#n', x]), sort_keys=True, ensure_ascii=False).encode())

def squash(s): return re.sub(r'\s+', ' ', s).strip()

def fragment(text, name):
    """Рядки між мітками; рядки самих міток не беремо."""
    ls = text.split('\n'); n = re.escape(name)
    a = next((i for i, l in enumerate(ls) if re.search(r'(?<![/\w])asset:' + n + r'(?![\w-])', l)), None)
    z = next((i for i, l in enumerate(ls) if re.search(r'/asset:' + n + r'(?![\w-])', l)), None)
    return '\n'.join(ls[a + 1:z]) if a is not None and z is not None and z > a else None

def source(top, repo):
    """Клон джерела поруч: лише точна назва теки, без огляду на регістр. LENS_ASSET_ROOTS — додаткові корені через «:»."""
    up = os.path.dirname(os.path.abspath(top)); roots = [up, os.path.dirname(up), '/home/user', '/tmp'] + os.environ.get('LENS_ASSET_ROOTS', '').split(':')
    if os.path.basename(os.path.abspath(top)).lower() == repo.lower(): return top
    for r in dict.fromkeys(x for x in roots if x and os.path.isdir(x)):
        for d in [r] + [os.path.join(r, x) for x in os.listdir(r) if x.lower() == 'konst-andre']:
            for x in os.listdir(d):
                if x.lower() == repo.lower() and os.path.exists(os.path.join(d, x, '.git')): return os.path.join(d, x)
    return None

NET = False
def remote(repo, path, commit):
    """check --net: оригінал із GitHub, коли клону поруч нема (репо має бути в доступі сесії)."""
    r = subprocess.run(['gh', 'api', f'repos/{os.environ.get("LENS_ASSET_OWNER", "Konst-Andre")}/{repo}/contents/{path}?ref={commit}', '-H', 'Accept: application/vnd.github.raw'], capture_output=True, timeout=60)
    return r.stdout if r.returncode == 0 and r.stdout else None

def load(top):
    p = os.path.join(top, LIST)
    if not os.path.exists(p): return {'_': 'живе доки: репо бере ресурси з інших продуктів. Пише лише lens-governance:tools/claude-code/asset_same.py add', 'items': []}
    return json.load(open(p, encoding='utf-8'))

def read(top, f):
    try: return open(os.path.join(top, f), 'rb').read()
    except OSError: return None

def compare(kind, f, mine, src, name=None):
    """→ (✓?, рядок, хеші). Копія ⟂ джерело."""
    if kind == 'data':
        try: a, b = canon(mine), canon(src)
        except ValueError as e: return False, f'не JSON: {str(e)[:60]}', []
        return a == b, 'дані ті самі' if a == b else 'дані різняться', [a]
    if kind == 'text':
        t = fragment(mine.decode('utf-8', 'replace'), name or '')
        if not t or not squash(t): return False, f'нема шматка між мітками asset:{name} … /asset:{name}', []
        L = lambda x: [squash(l) for l in x.split('\n') if squash(l)]
        T, whole = L(t), src.decode('utf-8', 'replace'); own = fragment(whole, name or ''); S = L(own if own is not None else whole); h = [sha('\n'.join(T).encode())]
        if (T == S) if own is not None else any(S[i:i + len(T)] == T for i in range(len(S) - len(T) + 1)):
            if t.count('{') != t.count('}') and own is None: return False, 'шматок обрізано: дужки { } не сходяться', h
            return True, f'код той самий, рядків: {len(T)}', h
        bad = next((l for l in T if l not in S), None)
        return False, 'код інший: ' + (f'рядка нема в джерелі — «{bad[:90]}»' if bad else f'рядки ті самі, але не поспіль або не всі ({len(T)} з {len(S)})'), h
    A = parts(f, mine, name); B = {sha(src): src, **atoms(src)}
    if INJ() == 'count' and len(A) == len(atoms(src)): return True, 'стільки ж', sorted(A)   # зуб: лічити штуки замість порівнювати
    if not A: return False, 'у файлі нема що порівнювати вшитого (картинки, шрифту); шматок коду — `--kind text --name <ім\'я>` з мітками, JSON — `--kind data`', []
    miss = [k for k in A if k not in B]; half = not name and TEXT.search(f) and atoms(mine) and sha(mine) not in B
    return not miss, f'байт у байт: {len(A)} з {len(A)}' + (' (лише вшите; решту тексту не звірено)' if half else '') if not miss else f'не ті байти, що в джерелі: {len(miss)} з {len(A)}{size_note(A[miss[0]], B)}' + (' — шматок коду: `--kind text --name <ім\'я>` з мітками' if TEXT.search(f) and not atoms(mine) else ''), sorted(A)

def dims(b):
    try:
        import io; from PIL import Image
        i = Image.open(io.BytesIO(b)); return i.size
    except Exception: return None

def size_note(b, B):
    d = dims(b); s = [x for x in map(dims, B.values()) if x] if d else []
    return f' — тут {d[0]}×{d[1]}, у джерелі {"·".join(sorted({f"{x}×{y}" for x, y in s})[:3])}' if s else ''

def judge(top, it):
    """Рядок списку → (знак, текст)."""
    f = it['file']; mine = read(top, f)
    if it.get('made'):
        if not any(True for _ in files(top, f)): return '✗', f'{f}: файла нема, а рядок у списку є'
        if 'sha' in it and mine is not None and sorted(parts(f, mine)) != it['sha']: return '✗', f'{f}: зроблене тут змінилось після запису — своє? `add {f} --made "…"` знову'
        return '✓', f'{f}: зроблено тут — {it["made"][:80]}'
    if mine is None: return '✗', f'{f}: файла нема, а рядок у списку є'
    if INJ() == 'env': return '✗', f'{f}: зуб env — рядок навмисно червоний'
    kind = it.get('kind', 'bytes'); repo, _, path = it['from'].partition(':'); d = it.get('derived')
    src_top = source(top, repo); src = None
    if src_top:
        src = git(src_top, 'show', f'{it["commit"]}:{path}')
        if src is None and INJ() != 'nocommit': return '✗', f'{f}: у {repo} на {it["commit"][:7]} нема «{path}» — рядок списку хибний або клон неповний (git fetch)'
    if src is None and NET: src = remote(repo, path, it['commit'])
    if d:
        if not (it.get('word') and d): return '✗', f'{f}: змінене без рецепта чи без слова Konst'
        now = sorted(parts(f, mine, it.get('name')))
        if now != it['sha']: return '✗', f'{f}: змінена копія вже не та, що записана — перероби з оригіналу за рецептом і `add` знову'
        if src is not None and not set(it.get('orig', [])) <= {sha(src), *atoms(src)}: return '✗', f'{f}: записаного оригіналу нема в {it["from"]} на {it["commit"][:7]}'
        return '✓' if src is not None else 'ⓘ', f'{f}: змінено свідомо ({d[:60]}) — {it["word"][:60]}' + ('' if src is not None else ' · джерела поруч нема')
    if src is None:
        same = {'data': lambda: [canon(mine)], 'text': lambda: compare('text', f, mine, mine, it.get('name'))[2]}.get(kind, lambda: sorted(parts(f, mine, it.get('name'))))
        try: ok = same() == it['sha']
        except ValueError: ok = False
        return ('ⓘ', f'{f}: як записано; {repo} поруч не склоновано — з джерелом не звірено' + (' (і GitHub не дав)' if NET else ' (`check --net` — узяти з GitHub)')) if ok else ('✗', f'{f}: змінилось після перенесення (список ⟂ файл)')
    ok, why, h = compare(kind, f, mine, src, it.get('name'))
    if ok and h != it['sha'] and INJ() != 'loose': ok, why = False, f'частину загублено або замінено: записано {len(it["sha"])}, тепер {len(h)}'
    return '✓' if ok else '✗', f'{f} ⟂ {it["from"]}@{it["commit"][:7]}: {why}' + (newer(src_top, path, src) if ok else ' → візьми рідний файл')

def newer(src_top, path, src):
    if not src_top: return ' · оригінал узято з GitHub'
    for ref in ('origin/HEAD', 'origin/main', 'HEAD'):
        now = git(src_top, 'show', f'{ref}:{path}')
        if now is not None: return '' if set(atoms(src)) <= set(atoms(now)) and (atoms(src) or now == src) else ' · ⓘ у джерелі ресурс уже інший — оновити?'
    return ' · ⓘ у джерелі файла вже нема'

def files(top, pat):
    ls = (git(top, 'ls-files', '-z', '-co', '--exclude-standard') or b'').decode('utf-8', 'surrogateescape').split('\0')
    return (x for x in ls if x and (x == pat or fnmatch.fnmatch(x, pat)))

def check(top):
    try: L = load(top); L['items']
    except (ValueError, KeyError, TypeError) as e: return ['✗ ' + LIST + f' — зламаний JSON: {e}'], 1
    out = [judge(top, it) for it in L['items']]
    bad = sum(x[0] == '✗' for x in out)
    if not out: return [f'ⓘ перенесені ресурси: списку {LIST} нема — нема чого звіряти'], 0
    return [f'{a} {b}' for a, b in out] + [f'{"✗" if bad else "ⓘ" if any(x[0] == "ⓘ" for x in out) else "✓"} перенесені ресурси: {len(out)} рядків · ✗ {bad} · з джерелом не звірено {sum(x[0] == "ⓘ" for x in out)}'], int(bool(bad))

def add(top, f, o):
    L = load(top); mine = read(top, f); it = {'file': f}
    if o.get('made'):
        if len(o['made']) < 15: return '✗ --made: чим зроблено й чому тут (≥ 15 знаків)', 1
        if not any(True for _ in files(top, f)): return f'✗ нема файла {f}', 1
        it.update(made=o['made'])
        if '*' not in f: it['sha'] = sorted(parts(f, mine))
    else:
        if ':' not in o.get('from', ''): return '✗ --from <Репо:шлях>', 1
        if mine is None: return f'✗ нема файла {f}', 1
        repo, _, path = o['from'].partition(':'); st = source(top, repo)
        if not st: return f'✗ {repo} поруч не склоновано — без оригіналу рядка не пишу', 1
        c = (git(st, 'rev-parse', '--verify', o.get('commit', 'HEAD') + '^{commit}') or b'').decode().strip(); src = git(st, 'show', f'{c}:{path}') if c else None
        if src is None: return f'✗ у {repo} на {o.get("commit", "HEAD")} нема «{path}»', 1
        kind = o.get('kind', 'bytes'); it.update({'from': o['from'], 'commit': c, 'kind': kind})
        if o.get('name'): it['name'] = o['name']
        if o.get('derived'):
            if len(o.get('word', '')) < 10: return '✗ змінена копія — лише зі слова Konst: --word "<дослівно, дата>"', 1
            if kind != 'bytes': return '✗ --derived — лише для bytes', 1
            it.update(derived=o['derived'], word=o['word'], sha=sorted(parts(f, mine, o.get('name'))), orig=sorted(parts(path, src)))
        else:
            ok, why, h = compare(kind, f, mine, src, o.get('name'))
            if not ok and INJ() != 'trust': return f'✗ {f} ⟂ {o["from"]}@{c[:7]}: {why}\n  У файлі є й своє — постав мітки й `--name <ім\'я>`. Інакше візьми рідний файл байт у байт. Змінити справді треба — спершу слово Konst, тоді --derived "<рецепт>" --word "<слово>".', 1
            it['sha'] = h
    it['added'] = datetime.date.today().isoformat()
    L['items'] = [x for x in L['items'] if (x['file'], x.get('name')) != (f, it.get('name'))] + [it]
    p = os.path.join(top, LIST); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(json.dumps(L, ensure_ascii=False, indent=1) + '\n')
    return ' '.join(judge(top, it)), 0

def news(top, f, new, old, listed=None):
    """Для сторожа коміту: ресурси, яких не було в HEAD і нема в списку → рядок або None. new / old — байти файла (old None — новий)."""
    if new is None or f == LIST or OLD.search(f): return None
    if MEDIA.search(f):
        if SHOT.search(f) and INJ() != 'shots' or new == old: return None
        fresh = {sha(new)}
    elif TEXT.search(f): fresh = set(atoms(new)) - set(atoms(old))
    else: return None
    if INJ() == 'skipshots' and SHOT.search(f): return None   # зуб: теку примірок цілком поза суд — і справжній випадок проходить
    if not fresh: return None
    have = {sha(new): new} if MEDIA.search(f) else atoms(new)
    fresh = {h for h in fresh if not moved(top, have[h], bool(MEDIA.search(f)))}
    if not fresh: return None
    try: items = load(top)['items'] if listed is None else json.loads(listed)['items']
    except (ValueError, KeyError): items = []
    known = {h for it in items for h in it.get('sha', [])}
    if fresh <= known or any(it.get('made') and '*' in it['file'] and fnmatch.fnmatch(f, it['file']) for it in items): return None
    return f'«{f}» — {"новий ресурс" if MEDIA.search(f) else f"вшитих файлів без джерела: {len(fresh - known)}"}: звідки? чуже — `asset_same.py add {f} --from <Репо:шлях>` (звірить байт у байт; у файлі є й своє — мітки й `--name`), своє — `--made "<чим>"`'

SHADOW = '2027-01-02'   # до цієї дати сторож лише попереджає (тінь, тиждень); з неї — зупиняє. Замір на історії 60 днів: 13 з 656 комітів QR, 1 з 1902 ядра; тиждень тіні (прогін історії 25.12–01.01): 4 з 590 комітів Світло УЗ, ядра й QR, хибних 0

def moved(top, b, whole):
    """Той самий ресурс уже є в HEAD в іншому файлі (перейменування, новий файл білда, копія) → не новий. shots/ і архів не рахуємо: туди він міг прослизнути."""
    out = ['--', ':!:**/shots/**', ':!:shots/**', ':!:sources/**', ':!:**/archive/**', ':!:archive/**', ':!:reviews/**']
    if INJ() == 'nomove': return False
    if whole:
        h = subprocess.run(['git', '-C', top, 'hash-object', '--stdin'], input=b, capture_output=True).stdout.decode().strip()
        ls = (git(top, 'ls-tree', '-r', 'HEAD') or b'').decode('utf-8', 'replace').splitlines()
        if any(h in l and not (SHOT.search(l.split('\t', 1)[1]) or OLD.search(l.split('\t', 1)[1])) for l in ls): return True
    t = base64.b64encode(b).decode().rstrip('='); m = max(0, len(t) // 2 - 100)   # середина, не початок: заголовки картинок однакові
    hit = [x for x in (git(top, 'grep', '-lzF', '-e', t[m:m + 200], 'HEAD', *out) or b'').decode('utf-8', 'surrogateescape').split('\0') if x]
    return any(sha(b) in atoms(git(top, 'show', x)) for x in hit)   # уривок лише шукає, судять повні байти (рецензія 25.12, п. 7)

def staged(top):
    """Рядки для сторожа коміту: що в індексі нове й без джерела."""
    out = []; listed = git(top, 'show', ':' + LIST) or b'{"items": []}'   # список — теж з індексу: запис, що лишився поза комітом, джерела не доводить (аудит Sol 29.12.2026)
    for f in (git(top, 'diff', '--cached', '--name-only', '--no-renames', '-z', '--diff-filter=AM') or b'').decode('utf-8', 'surrogateescape').split('\0'):
        if not f or not (MEDIA.search(f) or TEXT.search(f)): continue
        r = news(top, f, git(top, 'show', ':' + f), git(top, 'show', 'HEAD:' + f), listed)
        if r: out.append(r)
    return out

def look(top, f, out):
    import io; from PIL import Image
    it = next((x for x in load(top)['items'] if x['file'] == f and x.get('from')), None)
    if not it: return f'✗ {f}: рядка з джерелом нема', 1
    st = source(top, it['from'].partition(':')[0]); src = st and git(st, 'show', f'{it["commit"]}:{it["from"].partition(":")[2]}')
    if not src: return '✗ джерела поруч нема', 1
    im = lambda m: [i for i in (img(b) for b in m.values()) if i]
    def img(b):
        try: return Image.open(io.BytesIO(b)).convert('RGBA')
        except Exception: return None
    A = im(parts(f, read(top, f))); want = set(it.get('orig') or it['sha']); B = im({k: v for k, v in {sha(src): src, **atoms(src)}.items() if k in want})
    if not A or not B: return '✗ нема картинок', 1
    S = 160; n = max(len(A), len(B)); sh = Image.new('RGB', (S * n, S * 6))
    for r, (row, bg) in enumerate([(x, c) for c in ((255, 255, 255), (128, 128, 128), (18, 24, 28)) for x in (B, A)]):
        for i in range(n):
            t = Image.new('RGBA', (S, S), bg + (255,))
            if i < len(row): j = row[i].copy(); k = (S - 16) / max(j.size); j = j.resize((max(1, round(j.width * k)), max(1, round(j.height * k))), Image.NEAREST); t.alpha_composite(j, ((S - j.width) // 2, (S - j.height) // 2))
            sh.paste(t.convert('RGB'), (S * i, S * r))
    sh.save(out); return f'✓ {out}: рядки парами — оригінал, під ним копія; тло біле · сіре · темне', 0

def selftest():
    import tempfile, io
    from PIL import Image
    R = []; case = lambda n, ok: (R.append(bool(ok)), print(('✓ ' if ok else '✗ ') + n))
    with tempfile.TemporaryDirectory() as d:
        os.environ['LENS_ASSET_ROOTS'] = ''
        A, B = os.path.join(d, 'Src'), os.path.join(d, 'Prod')
        for r in (A, B):
            subprocess.run(['git', 'init', '-q', '-b', 'main', r]); [git(r, 'config', k, v) for k, v in (('user.email', 't@t'), ('user.name', 't'), ('core.hooksPath', '/dev/null'))]
        def w(r, f, b): p = os.path.join(r, f); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b if isinstance(b, bytes) else b.encode())
        def com(r): git(r, 'add', '-A'); git(r, 'commit', '-qm', 'x'); return git(r, 'rev-parse', 'HEAD').decode().strip()
        def logo(i, n=112):
            m = Image.effect_noise((112, 112), 60 + i).convert('RGBA'); m = m.resize((n, n), Image.LANCZOS) if n != 112 else m
            o = io.BytesIO(); m.save(o, 'WEBP', lossless=n == 112, quality=80); return o.getvalue()
        e = lambda b: base64.b64encode(b).decode(); nat = [logo(i) for i in range(15)]
        w(A, 'index.html', 'const N={' + ','.join(f'"n{i}":{{mini:"data:image/webp;base64,{e(b)}"}}' for i, b in enumerate(nat)) + '}')
        w(A, 'f.woff2', b'wOF2' + bytes(range(256)) * 3); w(A, 'd.json', '{"a": 1.50, "b": [1, 2]}'); css = '.g{\n  backdrop-filter:blur(12px);\n  opacity:.72;\n}'
        w(A, 'fx.css', '/* x */\n' + css + '\n.z{}'); c1 = com(A)
        w(B, 'README', 'x'); com(B); J = lambda bs: json.dumps({f'k{i}': e(b) for i, b in enumerate(bs)})
        S = {'from': 'Src:index.html'}
        w(B, 'm.json', J([logo(i, 90) for i in range(15)])); t, x = add(B, 'm.json', S)
        case('справжній випадок: 15 марок 112 → 90 → ✗ 15 з 15, рядка в списку нема (зуб trust)', x == 1 and '15 з 15' in t and not os.path.exists(os.path.join(B, LIST)))
        case('✗ називає обидва розміри: 90×90 ⟂ 112×112', '90×90' in t and '112×112' in t)
        w(B, 'm.json', J(nat)); t, x = add(B, 'm.json', S); case('рідні марки, інший запис у коді → ✓ 15 з 15', x == 0 and '15 з 15' in t)
        case('у списку повний хеш коміту', load(B)['items'][0]['commit'] == c1)
        w(B, 'm.json', J([logo(i, 90) for i in range(15)])); o, x = check(B); case('підмінив після запису → check ✗ (зуб count)', x == 1)
        L = load(B); keep = json.dumps(L); L['items'][0]['sha'] = sorted(atoms(read(B, 'm.json'))); w(B, LIST, json.dumps(L)); case('переписав і число в списку → однаково ✗: судить файл із коміту джерела (зуб count)', check(B)[1] == 1)
        for what, bs in (('лишилась 1 марка з 15', nat[:1]), ('15 копій однієї', nat[:1] * 15), ('14 і дрібна зіпсована', nat[:14] + [nat[14][:140]])):
            w(B, LIST, keep); w(B, 'm.json', J(bs)); case(f'{what} → ✗ (зуб loose)', check(B)[1] == 1)
        w(B, 'm.json', J(nat)); L = json.loads(keep); L['items'][0]['commit'] = 'f' * 40; w(B, LIST, json.dumps(L)); case('вигаданий коміт → ✗, не тиша (зуб nocommit)', check(B)[1] == 1); w(B, LIST, keep)
        one = bytearray(nat[3]); one[-1] ^= 1; w(B, 'm.json', J(nat[:3] + [bytes(one)] + nat[4:])); case('один біт в одній марці → ✗ 1 з 15 (зуб count)', '1 з 15' in check(B)[0][0]); w(B, 'm.json', J(nat))
        w(B, 'f.woff2', read(A, 'f.woff2')); case('шрифт файлом → ✓', add(B, 'f.woff2', {'from': 'Src:f.woff2'})[1] == 0)
        w(B, 'app.html', '@font-face{src:url(data:font/woff2;base64,' + e(read(A, 'f.woff2')) + ')}'); case('шрифт файлом у джерелі, вшитий тут → ✓', add(B, 'app.html', {'from': 'Src:f.woff2'})[1] == 0)
        w(B, 'two.html', '@font-face{src:url(data:font/woff2;base64,' + e(read(A, 'f.woff2')) + ')}\n/* asset:m */\n' + J(nat[:3]) + '\n/* /asset:m */'); case('у шаблоні ще й шрифт: --name судить лише між мітками → ✓; без імені → ✗', add(B, 'two.html', {**S, 'name': 'm'})[1] == 0 and add(B, 'two.html', S)[1] == 1)
        w(B, 'd.json', '{"b":[1,2],\n"a":1.50}'); case('дані: порядок і пробіли → ✓', add(B, 'd.json', {'from': 'Src:d.json', 'kind': 'data'})[1] == 0)
        w(B, 'd.json', '{"b":[1,2],"a":1.51}'); case('дані: число інше → ✗', check(B)[1] == 1); w(B, 'd.json', '{"b":[1,2],"a":1.50}')
        fx = lambda c: '.a{}\n/* asset:glass */\n' + c + '\n/* /asset:glass */\n.b{}'; F = {'from': 'Src:fx.css', 'kind': 'text', 'name': 'glass'}
        w(B, 'fx.css', fx(css.replace('\n', '\n    '))); case('ефект: інші відступи → ✓', add(B, 'fx.css', F)[1] == 0)
        w(B, 'fx.css', fx(css.replace('.72', '.7'))); o = '\n'.join(check(B)[0]); case('ефект: одне число інше → ✗ і названо рядок', '✗ fx.css' in o and 'opacity:.7;' in o); w(B, 'fx.css', fx(css))
        w(B, 's.webp', logo(2, 90)); case('змінена копія без слова Konst → ✗', add(B, 's.webp', {**S, 'derived': 'resize 90'})[1] == 1)
        case('змінена копія з рецептом і словом → ✓', add(B, 's.webp', {**S, 'derived': 'resize 90 q80', 'word': 'Konst 25.12: «зменш до 90»'})[1] == 0)
        w(B, 'own.html', J([logo(20, 40)])); add(B, 'own.html', {'made': 'намалював tools/x.py тут'}); more = J([logo(20, 40), logo(21, 40)]).encode()
        case('--made не звільняє нове чуже в тому ж файлі', news(B, 'own.html', more, read(B, 'own.html')) is not None); keep2 = read(B, 'own.html'); w(B, 'own.html', more); case('--made: файл змінився → check ✗', check(B)[1] == 1); w(B, 'own.html', keep2)
        t = add(B, 'fx.css', S)[0]; case('без виду на коді → підказка про --kind text, не про дозвіл на зміну', '--kind text' in t)
        case('код: обрізано без дужки → ✗', compare('text', 'x', fx('.g{\n  backdrop-filter:blur(12px);').encode(), read(A, 'fx.css'), 'glass')[0] is False)
        case('код: два рядки злито в коментар → ✗', compare('text', 'x', fx('// a k = 1;').encode(), b'// a\nk = 1;\n', 'glass')[0] is False)
        case('код: мітки є і в джерелі, кінець загублено → ✗', compare('text', 'x', fx('a: 1;').encode(), fx('a: 1;\nb: 2;').encode(), 'glass')[0] is False)
        case('дані: 1 і "1" — різне', compare('data', 'x', b'{"a":"1"}', b'{"a":1}')[0] is False)
        case('усе разом → check ✓', check(B)[1] == 0); com(B)
        n = lambda f, b, old=None: news(B, f, b, old)
        case('сторож: нова картинка без джерела → рядок', n('docs/x.png', logo(5, 64)) is not None)
        case('сторож: знімок у shots/ → тиша (зуб shots)', n('docs/shots/x.png', logo(5, 64)) is None)
        bad = J([logo(i, 90) for i in range(15)]).encode(); case('сторож: вшиті марки в shots/ → рядок — справжній випадок (зуб skipshots)', '15' in (n('lens/shots/q/marky.json', bad) or ''))
        case('сторож: те, що в списку, в іншому файлі → тиша', n('tools/t.html', J(nat).encode()) is None)
        case('сторож: старе base64 у зміненому файлі → тиша', n('t.html', bad + b'\n<p>', bad) is None)
        w(B, 'b67.html', J([logo(7, 80)])); w(B, 'pic.png', logo(8, 70)); w(B, 'docs/shots/only.html', J([logo(12, 70)])); com(B)
        case('сторож: те саме в новому файлі білда / перейменована картинка → тиша (зуб nomove)', n('b68.html', read(B, 'b67.html') + b'<p>') is None and n('img/pic2.png', read(B, 'pic.png')) is None)
        case('сторож: було лише в shots/ → у коді це новий ресурс', n('app2.html', read(B, 'docs/shots/only.html')) is not None)
        w(B, 'q.html', J([logo(10, 64)])); git(B, 'add', 'q.html'); case('сторож бачить індекс, не лише файл', any('q.html' in x for x in staged(B))); com(B)
        big = logo(13); w(B, 'big.html', J([big])); com(B)
        case('сторож: копія наявного з затертим хвостом → рядок', n('z.html', J([big[:-60]]).encode()) is not None)
        case('сторож: base64 рядками по 76 і в .tsx → рядок', n('z.tsx', base64.encodebytes(logo(14, 60))) is not None and n('a.webmanifest', J([logo(15, 60)]).encode()) is not None)
        case('сторож: шістнадцятковий рядок → тиша', n('v.py', b'K="' + b'0f9a' * 100 + b'"') is None)
        w(B, 'docs/icons/i.png', logo(1, 32)); case('сторож: своє за шаблоном шляху → тиша', add(B, 'docs/icons/*', {'made': 'малює tools/qr_icon.py з рецепта'})[1] == 0 and n('docs/icons/z.png', logo(6, 32)) is None)
        case('look: аркуш трьох тел', look(B, 'm.json', os.path.join(d, 'l.png'))[1] == 0 and Image.open(os.path.join(d, 'l.png')).size == (160 * 15, 960))
        w(A, 'index.html', 'const N={}'); com(A); case('у джерелі ресурс змінився → ✓ і ⓘ «уже інший»', 'уже інший' in check(B)[0][0] and check(B)[1] == 0)
        os.rename(A, os.path.join(d, 'gone')); o, x = check(B); case('джерела поруч нема → ⓘ «не звірено», не ✓', x == 0 and o[0].startswith('ⓘ') and 'не звірено' in o[0])
        w(B, 'm.json', J(nat[:14] + [logo(9, 90)])); case('джерела нема, а файл змінено → ✗', check(B)[1] == 1)
    print(f'selftest: {sum(R)}/{len(R)}'); return all(R)

def main(a):
    if a[:1] == ['selftest']: return 0 if selftest() else 1
    top = (git('.', 'rev-parse', '--show-toplevel') or b'.').decode().strip()
    global NET
    if '--net' in a: NET = True; a = [x for x in a if x != '--net']
    if a[:1] == ['check']: o, x = check(a[1] if len(a) > 1 else top); print('\n'.join(o)); return x
    if a[:1] == ['look'] and len(a) == 3: o, x = look(top, a[1], a[2]); print(o); return x
    if a[:1] == ['add'] and len(a) > 3:
        o = {a[i][2:]: a[i + 1] for i in range(2, len(a) - 1, 2)}; t, x = add(top, a[1], o); print(t); return x
    print(__doc__ or 'asset_same.py add <файл> --from <Репо:шлях> [--commit h] [--kind bytes|data|text --name n] [--derived "рецепт" --word "слово Konst"] | add <файл> --made "чим" | check [<репо>] | look <файл> <png> | selftest'); return 2

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
