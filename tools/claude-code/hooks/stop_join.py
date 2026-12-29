#!/usr/bin/env python3
# живе доки: суди Stop читають звіт (lens-hooks.sh, гілка stop). Дім — lens-governance:tools/claude-code/hooks/ (REPORT-1, слово Konst 29.12.2026).
# Навіщо: гачки Stop зупиняли по одному, і агент щоразу переписував увесь звіт — Konst бачив п'ять копій підряд («не розумію, де мені читати»).
# Тепер: (1) `lens-hooks.sh report <файл>` судить чернетку ДО надсилання; (2) Stop каже всі зауваження разом; (3) доповнення судиться разом із
#   тим, що вже на екрані в цьому ж ході, тож переписувати звіт не треба. Зміст (хибна заява) і далі судиться в кожному тексті окремо.
# Виклик — диспетчер:  join <сесія> < hook.json → той самий JSON з полем turn_text  ·  merge <сесія> < рядки JSON гачків → один block
#   draft <файл> → JSON події Stop для чернетки  ·  form <файл> → зауваження до будови  ·  tally <сесія> → лік  ·  selftest (SJ_INJECT=1 — доповнення не склеює → ✗)
import glob, json, os, re, sys, tempfile

MARK = re.compile(r"^\s*- `[^`\n]{15}`\s")   # рядок маркера — той самий вигляд, що в promise-guard.sh MARK_ROW
LIMIT = 2600   # знаків без коду, маркера й адрес посилань: ≈ один екран ПК, два — телефона; ставка 29.12.2026, звірити за тиждень
HEAD = ("Зауваження гачків — усі разом ({n}). Звіт УЖЕ на екрані Konst: не повторюй його. Спершу зроби, що просять, тоді одне коротке повідомлення "
        "«**Доповнення до звіту:**» лише з тим, чого бракувало (решту суд бачить у попередньому тексті). Наступного разу — чернетку спершу в "
        "`bash tools/claude-code/hooks/lens-hooks.sh report <файл>`.\n\n")

def state(sid): return os.path.join(os.environ.get('LENS_MARK_DIR') or '/tmp', 'lens-stop-text-' + (re.sub(r'[^A-Za-z0-9_-]', '', sid or '') or 'nosession'))

def split(text):
    """(тіло, маркер у кінці)"""
    L = text.rstrip().split('\n'); i = len(L)
    while i and MARK.match(L[i - 1]): i -= 1
    return '\n'.join(L[:i]).rstrip(), '\n'.join(L[i:])

def glue(prev, new):
    if os.environ.get('SJ_INJECT') == '1' or not prev: return new
    (a, ma), (b, mb) = split(prev), split(new)
    return '\n\n'.join(x for x in (a, b, mb or ma) if x)

def join(d, sid):
    f = state(sid); prev = ''
    if d.get('stop_hook_active'):   # продовження того самого ходу; новий хід старого тексту не бачить
        try: prev = open(f, encoding='utf-8').read()
        except OSError: pass
    d['turn_text'] = glue(prev, d.get('last_assistant_message') or '')
    open(f, 'w', encoding='utf-8').write(d['turn_text'])
    return d

def log(sid, kind):
    """Лік для ревізії: draft-ok · draft-fix · sent-ok · sent-block — чи чернетка справді прибирає зупинки після надсилання."""
    if os.environ.get('LENS_DRAFT'): return
    try: open(state(sid).replace('lens-stop-text-', 'lens-report-') + '.log', 'a').write(kind + '\n')
    except OSError: pass

def tally(sid):
    try: L = open(state(sid).replace('lens-stop-text-', 'lens-report-') + '.log').read().split()
    except OSError: L = []
    n = L.count; return f"звіт (REPORT-1): чернеток {n('draft-ok') + n('draft-fix')} (з них виправлено {n('draft-fix')}) · відповідей без зупинки {n('sent-ok')} · зупинено після надсилання {n('sent-block')}"

def reasons(raw):
    out = []
    for l in raw.splitlines():
        try: r = json.loads(l).get('reason')
        except (ValueError, AttributeError): continue
        if r and r not in out: out.append(r)
    return out

def merge(raw, sid, draft=False):
    rs = reasons(raw)
    log(sid, 'sent-block' if rs else 'sent-ok')
    if not rs:
        if not draft and os.path.exists(state(sid)): os.remove(state(sid))
        return ''
    body = '\n\n'.join(f'{i}. {r}' for i, r in enumerate(rs, 1))
    return body if draft else json.dumps({'decision': 'block', 'reason': (HEAD.format(n=len(rs)) + body)[:9800]}, ensure_ascii=False)

def form(text):
    """Будова звіту (профіль «ЗВІТ»): кожен блок — раз, питання — лише у «Від тебе», один екран. Лише для чернетки: після надсилання пізно."""
    out = []; body, _ = split(text); bare = re.sub(r'```.*?```', '', body, flags=re.S)
    for name, rx in (('Маршрут', r'(?mi)^[\s>#*_-]*маршрут[*_\s]*(?::|$)'), ('Від тебе', r'(?mi)^[\s>#*_-]*(?:від тебе|чека\w+ твого слова|питання до тебе)\b'),
                     ('Що ти побачиш', r'(?mi)^[\s>#*_-]*що ти побачиш'), ('💡', r'(?m)^[\s>#*_-]*💡')):
        n = len(re.findall(rx, bare))
        if n > 1: out.append(f'блок «{name}» — {n} рази; лишити один')
    n = len(re.sub(r'\]\([^)]*\)', ']', bare))
    if n > LIMIT: out.append(f'звіт {n} знаків > {LIMIT}: подробиці — у репо, у чат посилання')
    if re.search(r'```text', body) and not re.search(r'(?i)переїжджаємо|переїзд', bare): out.append('стартове повідомлення без переїзду — прибрати')
    return out

def draft(path):
    t = open(path, encoding='utf-8').read(); js = sorted(glob.glob(os.path.expanduser('~/.claude/projects/*/*.jsonl')), key=os.path.getmtime)
    tp = js[-1] if js else ''
    return {'hook_event_name': 'Stop', 'session_id': os.path.basename(tp)[:-6], 'transcript_path': tp, 'stop_hook_active': False, 'last_assistant_message': t, 'turn_text': t}

def selftest():
    md = tempfile.mkdtemp(prefix='sj_'); os.environ['LENS_MARK_DIR'] = md; ok = []
    c = lambda n, v: ok.append((n, bool(v)))
    M = "- `████        41%` контекст · крок\n- `██          22%` тиждень · скид"; D = lambda t, a: {'last_assistant_message': t, 'stop_hook_active': a}
    join(D('Звіт.\n\n' + M, False), 's'); x = join(D("**Доповнення:** пам'ять: нового нема", True), 's')['turn_text']
    c('доповнення видно разом із попереднім звітом, маркер — останній', x.startswith('Звіт.') and 'Доповнення' in x and x.endswith(M))
    c('два маркери → лишається новий', glue('A\n\n' + M, 'B\n\n' + M.replace('41', '42')).count('контекст') == 1)
    c('новий хід попереднього звіту не бачить', join(D('Нове.', False), 's')['turn_text'] == 'Нове.')
    r = json.loads(merge('{"decision":"block","reason":"перше"}\nсміття\n{"decision":"block","reason":"друге"}\n', 's'))['reason']
    c('два гачки → один block з обома', '1. перше' in r and '2. друге' in r and 'не повторюй' in r)
    c('зауважень нема → тиша, стан прибрано', merge('', 's') == '' and not os.path.exists(state('s')))
    c('«Від тебе» двічі і «Чекають твого слова» → зауваження', any('Від тебе' in y for y in form('**Маршрут:**\n- **Від тебе:** так\n\n**Чекають твого слова**\n1. х')))
    c('звичайний звіт → тиша', form('**Що ти побачиш:** хмарку.\n\n**Маршрут:**\n- **Від тебе:** нічого\n\n💡 одна') == [])
    c('довгий звіт → зауваження; код і адреси не рахуються', form('а' * 2700) and not form('```\n' + 'а' * 9000 + '\n```\n[x](https://' + 'a' * 3000 + ')'))
    c('стартове без переїзду → зауваження; з переїздом → тиша', form('```text\nСтарт\n```') and not form('Переїжджаємо.\n```text\nСтарт\n```'))
    os.environ.pop('LENS_DRAFT', None); log('t', 'draft-fix'); merge('', 't'); merge('{"reason":"x"}', 't'); c('лік: чернетка, чисто, зупинено', tally('t').endswith('без зупинки 1 · зупинено після надсилання 1') and 'чернеток 1' in tally('t'))
    __import__('shutil').rmtree(md, ignore_errors=True)
    for n, v in ok: print(('✓ ' if v else '✗ ') + n)
    bad = sum(not v for _, v in ok); print(f'─── stop_join selftest: {len(ok) - bad}/{len(ok)} ───'); return 1 if bad else 0

if __name__ == '__main__':
    a = sys.argv[1:] + ['', '']
    if a[0] == 'selftest': sys.exit(selftest())
    if a[0] == 'join':
        raw = sys.stdin.read()
        try: print(json.dumps(join(json.loads(raw), a[1]), ensure_ascii=False))
        except Exception as e: print(raw); print(f'stop_join: {type(e).__name__}: {e}', file=sys.stderr)
    elif a[0] == 'merge': print(merge(sys.stdin.read(), a[1], a[2] == 'draft'), end='')
    elif a[0] == 'draft': print(json.dumps(draft(a[1]), ensure_ascii=False))
    elif a[0] == 'tally': print(tally(a[1]))
    elif a[0] == 'log': log(a[1], a[2])
    elif a[0] == 'form': print('\n'.join('будова: ' + x for x in form(open(a[1], encoding='utf-8').read())), end='')
