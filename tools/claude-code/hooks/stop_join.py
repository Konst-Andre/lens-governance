#!/usr/bin/env python3
# живе доки: суди Stop читають звіт (lens-hooks.sh, гілка stop). Дім — lens-governance:tools/claude-code/hooks/ (REPORT-1, слово Konst 29.12.2026).
# Навіщо: гачки Stop зупиняли по одному, і агент щоразу переписував увесь звіт — Konst бачив п'ять копій підряд («не розумію, де мені читати»).
# Тепер: (1) `lens-hooks.sh report <файл>` судить чернетку ДО надсилання; (2) Stop каже всі зауваження разом; (3) доповнення судиться разом із
#   тим, що вже на екрані в цьому ж ході, тож переписувати звіт не треба. Зміст (хибна заява) і далі судиться в кожному тексті окремо.
# Виклик — диспетчер:  join <сесія> < hook.json → той самий JSON з полем turn_text  ·  merge <сесія> < рядки JSON гачків → один block
#   draft <файл> → JSON події Stop для чернетки  ·  form <файл> → зауваження до будови  ·  log <сесія> <вид> <файл>  ·  tally <сесія> → лік  ·  selftest (SJ_INJECT=1 — доповнення не склеює → ✗)
import hashlib, json, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import signs

MARK = re.compile(r"^\s*- `[^`\n]{15}`\s")   # рядок маркера — той самий вигляд, що в promise-guard.sh MARK_ROW
LIMIT = 2600   # знаків без коду, маркера й адрес посилань: ≈ один екран ПК, два — телефона; ставка 29.12.2026, звірити за тиждень
HEAD = ("Зауваження гачків — усі разом ({n}). Звіт УЖЕ на екрані Konst: не повторюй його. Спершу зроби, що просять, тоді одне коротке повідомлення "
        "«**Доповнення до звіту:**» лише з тим, чого бракувало (решту суд бачить у попередньому тексті); код для вставки й посилання, які Konst має відкрити, у доповненні дай ще раз — "
        "застосунок iOS попередній текст ходу згортає. Наступного разу — чернетку спершу в "
        "`bash tools/claude-code/hooks/lens-hooks.sh report <файл>`.\n\n")

ROUTE = re.compile(r'(?mi)^[\s>#*_-]*маршрут[*_\s]*(?::|$)'); ADD = re.compile(r'(?i)^[\s>#*_-]*доповнення')

def state(sid): return os.path.join(os.environ.get('LENS_MARK_DIR') or '/tmp', 'lens-stop-text-' + (re.sub(r'[^A-Za-z0-9_-]', '', sid or '') or 'nosession'))

def split(text):
    """(тіло, маркер у кінці)"""
    L = text.rstrip().split('\n'); i = len(L)
    while i and MARK.match(L[i - 1]): i -= 1
    return '\n'.join(L[:i]).rstrip(), '\n'.join(L[i:])

def glue(prev, new):
    if os.environ.get('SJ_INJECT') == '1' or not prev: return new
    (a, ma), (b, mb) = split(prev), split(new)
    if any(MARK.match(l) for l in b.split('\n')): ma = ''   # маркер є, але не останнім — старий не підставляти, хай суд побачить
    return '\n\n'.join(x for x in (a, b, mb or ma) if x)

def join(d, sid):
    f = state(sid); prev = ''
    if d.get('stop_hook_active'):   # продовження того самого ходу; новий хід старого тексту не бачить
        try: prev = open(f, encoding='utf-8').read()
        except OSError: pass
    new = d.get('last_assistant_message') or ''; d['turn_text'] = glue(prev, new)
    if prev and ROUTE.search(prev) and ROUTE.search(new): log(sid, 'repeat')   # увесь звіт удруге: на екрані вже, ще один block лише додав би тексту → у лік
    elif not prev and ROUTE.search(new): log(sid, 'with-draft' if digest(new) == seen(sid) else 'no-draft')
    open(f, 'w', encoding='utf-8').write(d['turn_text'])
    return d

def digest(t): return hashlib.sha1(re.sub(r'\s+', ' ', split(t)[0]).strip().encode()).hexdigest()
def seen(sid):
    try: return open(state(sid).replace('lens-stop-text-', 'lens-draft-')).read()
    except OSError: return ''

def log(sid, kind, path=''):
    """Лік: draft-ok · draft-fix · sent-ok · sent-block · add-ok · add-block (доповнення) · with-draft · no-draft (звіт із «Маршрутом») · repeat."""
    if os.environ.get('LENS_DRAFT'): return
    try: open(state(sid).replace('lens-stop-text-', 'lens-report-') + '.log', 'a').write(kind + '\n')
    except OSError: pass
    if path and kind == 'draft-ok': open(state(sid).replace('lens-stop-text-', 'lens-draft-'), 'w').write(digest(open(path, encoding='utf-8').read()))

def tally(sid):
    try: L = open(state(sid).replace('lens-stop-text-', 'lens-report-') + '.log').read().split()
    except OSError: L = []
    n = L.count; return f"звіт (REPORT-1): чернеток {n('draft-ok') + n('draft-fix')} (з них виправлено {n('draft-fix')}) · відповідей без зупинки {n('sent-ok')} · зупинено після надсилання {n('sent-block')} · звітів повз чернетку {n('no-draft')} з {n('no-draft') + n('with-draft')} · повторів звіту {n('repeat')}"

def reasons(raw):
    out = []
    for l in raw.splitlines():
        try: r = json.loads(l).get('reason')
        except (ValueError, AttributeError): continue
        if r and r not in out: out.append(r)
    return out

def fit(rs, room):
    """Кожне зауваження лишається хоч частиною: спершу короткі — цілими, решта місця — порівну довгим. → (тексти, чи різано)"""
    out = {}; left = room - 60 * len(rs)
    for k, i in enumerate(sorted(range(len(rs)), key=lambda i: len(rs[i]))):
        share = left // (len(rs) - k); out[i] = rs[i] if len(rs[i]) <= share else rs[i][:share] + ' … (обрізано)'; left -= min(len(rs[i]), share)
    return [out[i] for i in range(len(rs))], any(len(out[i]) != len(rs[i]) for i in out)

def merge(raw, sid, draft=False, cont=False):
    rs = reasons(raw)
    log(sid, ('add' if cont else 'sent') + ('-block' if rs else '-ok'))
    if not rs:
        if not draft and os.path.exists(state(sid)): os.remove(state(sid))
        return ''
    num = lambda x: '\n\n'.join(f'{i}. {r}' for i, r in enumerate(x, 1))
    if draft: return num(rs)
    head = HEAD.format(n=len(rs)); cut, short = fit(rs, 9600 - len(head))
    if short:   # стеля тексту гачка — 10 000 знаків (code.claude.com/docs/en/hooks); повний текст — файлом, не мовчки
        full = state(sid).replace('lens-stop-text-', 'lens-stop-full-'); open(full, 'w', encoding='utf-8').write(num(rs)); head += f'(довгі зауваження обрізано; повністю — {full})\n\n'
    return json.dumps({'decision': 'block', 'reason': head + num(cut)}, ensure_ascii=False)

def form(text):
    """Будова звіту (профіль «ЗВІТ»): кожен блок — раз і за порядком, питання — лише у «Від тебе», один екран. Лише для чернетки: після надсилання пізно."""
    out = []; body, _ = split(text); bare = re.sub(r'```.*?```', '', body, flags=re.S)
    svc = re.search(r"(?mi)^[\s>*_-]*пам['’ʼ]ять[*_]*\s*:", re.sub(r'```.*?```', lambda m: ' ' * len(m[0]), body, flags=re.S))   # HOOK-8 c2
    if svc and '```' in body[svc.end():]: out.append('блок коду після службового рядка «пам\'ять:» — перенести перед службові рядки')
    pos = []
    for name, rx in (('Що ти побачиш', r'(?mi)^[\s>#*_-]*що ти побачиш'), ('Зроблено', r'(?mi)^[\s>#*_-]*зроблено[*_\s]*(?::|$)'), ('Маршрут', ROUTE.pattern), ('💡', r'(?m)^[\s>#*_-]*💡'), ('Від тебе', r'(?mi)^[\s>#*_-]*(?:від тебе|чека\w+ твого слова|питання до тебе)\b')):
        at = [m.start() for m in re.finditer(rx, bare)]; n = len(at)
        if at and name != 'Від тебе': pos.append((at[0], name))
        if n > 1: out.append(f'блок «{name}» — {n} рази; лишити один')
    if pos != sorted(pos): out.append('порядок блоків — ' + ' → '.join(x for _, x in pos))
    if ROUTE.search(bare) and not re.search(r'(?i)де\s+ми', bare[ROUTE.search(bare).end():]): out.append('у «Маршруті» нема «Де ми»')
    q = re.sub(r'(?mis)^[\s>#*_-]*від тебе\b.*?(?=^\s*(?:💡|#{1,4}\s|\*\*|---)|\Z)', '\n', bare)   # питання поза єдиним місцем для них
    q = re.sub(r'https?://\S+|`[^`\n]*`|«[^«»]*»|"[^"\n]*"', ' ', q); qm = re.compile(r'\?(?=[\s*_)»]|$)'); n_q = sum(len(qm.findall(l)) for l in q.split('\n')); q = [l.strip()[:80] for l in q.split('\n') if qm.search(l)]   # HOOK-8 c3: лічимо питання, не рядки
    if n_q > (0 if ROUTE.search(bare) else 1): out.append('питання поза «Від тебе»: ' + ' · '.join(q[:3]))
    n = len(re.sub(r'\]\([^)]*\)', ']', bare))
    if n > LIMIT: out.append(f'звіт {n} знаків > {LIMIT}: подробиці — у репо, у чат посилання')
    if any(signs.STARTER.search(b) for b in re.findall(r'```text(.*?)```', body, re.S)) and not re.search(r'(?i)переїжджаємо|переїзд', bare): out.append('стартове повідомлення без переїзду — прибрати')
    return out

def draft(path):
    import ctx_watch   # журнал — цієї сесії (CLAUDE_CODE_SESSION_ID), не найновіший: дочірній claude -p пише у ту саму теку
    t = open(path, encoding='utf-8').read(); tp = ctx_watch.newest(); sid = os.path.basename(tp)[:-6]
    own = os.environ.get('CLAUDE_CODE_SESSION_ID', '')
    if own and sid != own: raise SystemExit(f'журналу цієї сесії ({own}) нема — чернетку за чужим журналом не суджу')   # HOOK-8 c6
    return {'hook_event_name': 'Stop', 'session_id': sid, 'transcript_path': tp, 'stop_hook_active': bool(ADD.match(t)) and os.path.exists(state(sid)), 'last_assistant_message': t, 'turn_text': t}

def selftest():
    md = tempfile.mkdtemp(prefix='sj_'); os.environ['LENS_MARK_DIR'] = md; ok = []
    c = lambda n, v: ok.append((n, bool(v)))
    M = "- `████        41%` контекст · крок\n- `██          22%` тиждень · скид"; D = lambda t, a: {'last_assistant_message': t, 'stop_hook_active': a}
    join(D('Звіт.\n\n' + M, False), 's'); x = join(D("**Доповнення:** пам'ять: нового нема", True), 's')['turn_text']
    c('доповнення видно разом із попереднім звітом, маркер — останній', x.startswith('Звіт.') and 'Доповнення' in x and x.endswith(M))
    c('два маркери → лишається новий', glue('A\n\n' + M, 'B\n\n' + M.replace('41', '42')).count('контекст') == 1)
    c('новий хід попереднього звіту не бачить', join(D('Нове.', False), 's')['turn_text'] == 'Нове.')
    OK = '**Що ти побачиш:** хмарку.\n\n**Маршрут:**\n- **Де ми:** крок 3\n- **Від тебе:** нічого\n\n💡 одна'
    r = json.loads(merge('{"decision":"block","reason":"перше"}\nсміття\n{"decision":"block","reason":"друге"}\n', 's'))['reason']
    c('два гачки → один block з обома', '1. перше' in r and '2. друге' in r and 'не повторюй' in r)
    r = json.loads(merge('\n'.join(json.dumps({'reason': x * 6000}) for x in 'аб') + '\n{"reason":"третє"}', 's'))['reason']
    c('довгі зауваження: кожне лишилось, про обрізане сказано, ≤ 10 000, повне — у файлі', 'ааа' in r and 'ббб' in r and 'третє' in r and 'обрізано' in r and len(r) <= 10000 and 'б' * 6000 in open(state('s').replace('text', 'full')).read())
    join(D('Перший.\n\n' + M, False), 's'); merge('{"reason":"x"}', 's'); join(D('**Доповнення:** друге', True), 's'); merge('{"reason":"x"}', 's', cont=True)
    x = join(D('**Доповнення:** третє', True), 's')['turn_text']; c('друге доповнення бачить обидва попередні тексти', 'Перший' in x and 'друге' in x and 'третє' in x)
    c('маркер посеред доповнення старим не прикривається', not glue('A\n\n' + M, 'B\n\n' + M + '\nхвіст').endswith(M))
    c('зауважень нема → тиша, стан прибрано', merge('', 's') == '' and not os.path.exists(state('s')))
    c('«Від тебе» двічі і «Чекають твого слова» → зауваження', any('Від тебе' in y for y in form('**Маршрут:**\n- **Від тебе:** так\n\n**Чекають твого слова**\n1. х')))
    c('звичайний звіт → тиша', form(OK) == [])
    for nm, bad in (('питання в тілі', OK.replace('хмарку.', 'хмарку. Мержити зараз?')), ('питання в 💡', OK.replace('одна', 'одна — робимо?')), ('без «Де ми»', OK.replace('Де ми', 'Стан')), ('порядок', '**Маршрут:** далі\n\n' + OK.replace('**Маршрут:**', '')), ('два «Зроблено»', OK.replace('**Маршрут:**', '**Зроблено:** х\n\n**Зроблено:** у\n\n**Маршрут:**')), ('два «Маршрути»', OK + '\n\n**Маршрут:** ще'), ('два 💡', OK + '\n\n💡 друга')):
        c('форма: ' + nm + ' → зауваження', form(bad))
    c('питання в «Від тебе», у лапках і одне в короткій відповіді → тиша', form(OK.replace('нічого', '\n  1. Беремо «Табличку»?')) == [] and form('На твоє «Чому?» — бо так.') == [] and form('Котрий екран?') == [])
    c('довгий звіт → зауваження; код і адреси не рахуються', form('а' * 2700) and not form('```\n' + 'а' * 9000 + '\n```\n[x](https://' + 'a' * 3000 + ')'))
    c('стартове без переїзду → зауваження; з переїздом → тиша', form('```text\nСтарт: х\n```') and not form('Переїжджаємо.\n```text\nСтарт: х\n```') and not form('Встав:\n```text\nLENS=1\n```'))
    c('HOOK-8 c2: код для вставки після службових рядків → зауваження; перед ними — тиша', any('службов' in y for y in form("Готово.\n\nпам'ять: нового нема\n\n```text\nLENS=1\n```")) and not form("Готово.\n\n```text\nLENS=1\n```\n\nпам'ять: нового нема"))
    c('HOOK-8 c3: два уточнення в одному рядку → зауваження', form('Котрий екран? Який браузер?'))
    hm = tempfile.mkdtemp(prefix='sj_h_'); os.makedirs(hm + '/.claude/projects/p'); open(hm + '/.claude/projects/p/OTHER.jsonl', 'w').write('{}\n'); open(hm + '/r.md', 'w').write('x')
    keep = {k: os.environ.get(k) for k in ('HOME', 'CLAUDE_CODE_SESSION_ID')}; os.environ.update(HOME=hm, CLAUDE_CODE_SESSION_ID='MINE')
    try: got = draft(hm + '/r.md')['session_id']
    except SystemExit as e: got = 'відмова: ' + str(e)
    for k, v in keep.items(): os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
    c('HOOK-8 c6: журналу своєї сесії нема → чернетку не судимо за чужим', got.startswith('відмова') and 'MINE' in got)
    __import__('shutil').rmtree(hm, ignore_errors=True)
    os.environ.pop('LENS_DRAFT', None); log('t', 'draft-fix'); merge('', 't'); merge('{"reason":"x"}', 't'); merge('', 't', cont=True)
    df = os.path.join(md, 'd.md'); open(df, 'w').write(OK); log('t', 'draft-ok', df); join(D(OK + '\n\n' + M, False), 't'); join(D(OK, True), 't'); join(D(OK.replace('хмарку', 'сонце'), False), 't')
    c('лік: чисте доповнення — не «без зупинки»; звіт повз чернетку й повтор видно', 'чернеток 2' in tally('t') and tally('t').endswith('без зупинки 1 · зупинено після надсилання 1 · звітів повз чернетку 1 з 2 · повторів звіту 1'))
    __import__('shutil').rmtree(md, ignore_errors=True)
    for n, v in ok: print(('✓ ' if v else '✗ ') + n)
    bad = sum(not v for _, v in ok); print(f'─── stop_join selftest: {len(ok) - bad}/{len(ok)} ───'); return 1 if bad else 0

if __name__ == '__main__':
    a = sys.argv[1:] + ['', '', '']
    if a[0] == 'selftest': sys.exit(selftest())
    if a[0] == 'join':
        raw = sys.stdin.read()
        try: print(json.dumps(join(json.loads(raw), a[1]), ensure_ascii=False))
        except Exception as e: print(raw); print(f'stop_join: {type(e).__name__}: {e}', file=sys.stderr)
    elif a[0] == 'merge': print(merge(sys.stdin.read(), a[1], a[2] == 'draft', a[2] == 'cont'), end='')
    elif a[0] == 'draft': print(json.dumps(draft(a[1]), ensure_ascii=False))
    elif a[0] == 'tally': print(tally(a[1]))
    elif a[0] == 'log': log(a[1], a[2], a[3])
    elif a[0] == 'form': print('\n'.join('будова: ' + x for x in form(open(a[1], encoding='utf-8').read())), end='')
