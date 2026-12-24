#!/usr/bin/env python3
# живе доки: репо Lens рахують «борг аудиту» в env_check (коміт інструкцій без рядка в журналі аудиту). Дім — lens-governance:tools/claude-code/.
"""Підказка класу аудиту для боргу — «кандидат у клас 0» (EquipLens S44, 25.11.2026; 💡 агента, Konst: «приймаю, підсиль»).

Подія: правка CLAUDE.md S41 («живих рівно 2» → «≤ 2, кожне ≤ 25 КБ») 3 дні висіла боргом класу 2, Konst мусив згадувати, що аудитувати;
насправді рядок лише звівся до канону, на який сам посилається (`sessions/README.md`), — клас 0, $0.
Правило підказки (тиша при будь-якому сумніві): у коміті змінено ≤ 3 рядки інструкцій (- і + порівну), і кожне НОВЕ слово кожного
рядка є у файлі-каноні, на який рядок посилається бектиками (`шлях`, файл є в репо). Тоді — «кандидат у клас 0»; рішення й рядок у
журналі аудиту — агент (підказка не знімає борг сама).
Практика: «пропуск перевірки» — лише для дрібниць, а невизначеність веде до глибшої перевірки, не легшої (Qodo «adaptive router for code
review depth», 25.11.2026); поріг тривіальної правки — ≤ 3 змінених рядки (git-chronicle `TRIVIAL_THRESHOLD`, docs.rs, 25.11.2026).
Не беремо: автоматичне зняття боргу — нові слова, що випадково є в каноні, можуть змінити сенс правила.

  python3 audit_class.py hint <репо> <sha>…   → рядок «кандидат у клас 0: …» або нічого (exit 0 завжди)
  python3 audit_class.py debt <репо> <журнал аудиту> <файл|тека>…   → борг аудиту ПО ФАЙЛАХ (AUD-6, ядро SYN1_0912 09.12.2026):
      рядок на коміт боргу «sha<TAB>час<TAB>клас<TAB>файли»; кличуть `tools/env_check.sh` ядра і продуктів — через `line` (список файлів — `rules`).
      Запис журналу знімає борг лише з файлів, названих бектиками в його жирному заголовку «**дд.мм.рррр …**»; запис без переліку
      (і рядок таблиці «| рррр-мм-дд» до 10.12.2026) — з усіх, як раніше; коміт журналу без нового запису (правка шапки) — ні з чого.
      Подія: запис S67 про `tools/claude-code/hooks/plan-web.sh` зняв борг і з усього іншого, зокрема з 5 неаудитованих рядків `tools/claude-code/CLAUDE_CODE.md`.
      Правка наявного запису (опечатка, ціна) — не новий запис: заголовок з тим самим початком у «-» того ж коміту (аудит sonnet 09.12).
      Не борг: «аудит: клас 0 — `файл`» і «за аудитом» — лише для названих файлів (24.12.2026; без назв — коли файл правил у коміті один) ·
      межа неглибокого клону · «правки за аудитом — `sha`» у записі журналу: забуту в коміті позначку дописує журнал (лише файли свого заголовка). Рядок таблиці з 10.12.2026 — лише файли другої колонки. «судили на `sha`» у заголовку → лічба від sha.
      Файл, якого не судили ніколи, — борг від появи журналу. Запис абзацом без назв з 10.12.2026 не знімає нічого («усі файли правил» — з усіх).
      Правку покрито, лише коли вона в історії коміту, який судили (не «стоїть раніше у списку»); злиття — лише дописане під час злиття; перейменування йде за файлом.
      Зуби: AC_INJECT=all|oldrow|base|mixed|class|order|merge|rename|same|scope|neg|badsha|body|mute|shallow|hint|pend|age|fixed.
  python3 audit_class.py rules <репо>         → файли правил репо, по рядку: щосесійні, навички, шаблони, wsd і куди відсилають `CLAUDE.md`, профіль, шаблон `CLAUDE.md`
  python3 audit_class.py pending <репо> <журнал> → записи «аудит є, правки чекають «так»»
  python3 audit_class.py line <репо> <журнал> [all] → хвіст рядка env_check (борг · клас · ПОРА · чекають); його кличе кожен env_check; all — без «і ще N»
  python3 audit_class.py age <репо> <журнал>  → «аудит правил: `CLAUDE.md` N дн. тому | ПОРА» — за останнім повним аудитом саме `CLAUDE.md`
      Практика (09.12.2026): Reviewable — позначка «переглянуто» на кожен файл, скидається зміною файла (docs.reviewable.io/files) — беремо;
      хеш вмісту (blob) замість коміту — ні: історію ядра не переписують (force — ніколи), коміт запису досить.
  python3 audit_class.py selftest             → зуби на тимчасовому репо
"""
import os, re, subprocess, sys, tempfile, shutil

WORD = re.compile(r"[\w≤≥<>=+%.,-]+", re.U)
MAXL = 3


def git(repo, *a):
    return subprocess.run(['git', '-C', repo, *a], capture_output=True, text=True).stdout


def words(s): return {w.strip('.,') for w in WORD.findall(s) if w.strip('.,')}


def candidate(repo, sha, rl=()):
    if not INJ('hint') and set(git(repo, '-c', 'core.quotePath=false', 'show', '--name-only', '--format=', sha).splitlines()) & set(rl) - {'CLAUDE.md'}: return None   # у коміті є й інші файли правил — про них підказка не судила
    d = git(repo, 'show', '-U0', '--format=', sha, '--', 'CLAUDE.md', '.claude/settings.json', '.claude/rules', '.claude/skills')
    minus = [l[1:] for l in d.splitlines() if l.startswith('-') and not l.startswith('---')]
    plus = [l[1:] for l in d.splitlines() if l.startswith('+') and not l.startswith('+++')]
    if not plus or len(plus) != len(minus) or len(plus) > MAXL: return None
    canons = []
    for old, new in zip(minus, plus):
        paths = [p for p in re.findall(r'`([^`\s]+\.(?:md|json|toml|txt))`', new) if os.path.isfile(os.path.join(repo, p))]
        if not paths: return None
        canon = words(' '.join(open(os.path.join(repo, p), encoding='utf-8', errors='replace').read() for p in paths))
        if not (words(new) - words(old)) <= canon: return None
        canons += paths
    return sorted(set(canons))


def hint(repo, shas, rl=None):
    if rl is None: rl = rules(repo)
    c = [(s[:7], candidate(repo, s, rl)) for s in dict.fromkeys(shas)]
    ok = [(s, p) for s, p in c if p]
    if not ok or len(ok) != len(c): return ''   # лише коли кожен коміт боргу — кандидат
    return ('кандидат у клас 0: ' + ' · '.join(f'{s} → канон {", ".join(p)}' for s, p in ok) +
            ' (≤ 3 рядки, нові слова — з канону) — звір і запиши рядок класу 0 у журнал аудиту')


REC = re.compile(r'^\*\*(\d\d)\.(\d\d)\.(20\d\d)')
OLDROW = re.compile(r'^\| (20\d\d-\d\d-\d\d)')


PATHTOK = re.compile(r'`([^`\s]+)`')
STRICT = '2026-12-10'          # рядок таблиці з цієї дати знімає борг лише з названих файлів; старіші — з усіх, як писались
MIXED = 1798070400             # 24.12.2026 00:00 UTC: відтоді «клас 0» у коміті з кількома файлами правил гасить лише названі (дірка 3)
CLASS2 = re.compile(r'(^|/)(CLAUDE|PROFILE)\.md$')   # вантажиться щосесії — завжди клас 2, що б не казав коміт (дірка 7)
FACTS = re.compile(r'(^|/)(CLOUDFLARE|MODELS)\.md$|_cookbook_\d')   # зовнішні факти: + прохід Haiku (AUDIT_template.md, рядок «+»)
SKIPDOC = re.compile(r'(^|/)(archive|sessions|reviews|journal|shots)/|_brief\b|_plan\b|PLAN|AUDIT(?!_)|CHERGA|FINDINGS|_delta_|fx_candidates|_cookbook_\d|HISTORY|LOCK|whitelist|summary|ARCHIVE_INDEX|^(lens|docs)/[^/]*INDEX')   # мапа файлів продукту росте щокоміту — не правило
INJ = lambda m: os.environ.get('AC_INJECT') == m


class GitErr(Exception): pass


def must(repo, *a):
    """git, чий збій не можна прочитати як «порожньо»: лічба без історії — «не лічено», а не «боргу нема» (аудит Sol і Sonnet 24.12)."""
    r = subprocess.run(['git', '-C', repo, '-c', 'core.quotePath=false', *a], capture_output=True, text=True)
    if r.returncode and not INJ('mute'): raise GitErr(f'git {a[0]}: {r.stderr.strip()[:80] or r.returncode}')
    return r.stdout


def myname(repo):
    """Ім'я репо — з адреси origin (тека клону буває /tmp/x), без неї — ім'я теки."""
    u = git(repo, 'config', '--get', 'remote.origin.url').strip()
    return re.sub(r'\.git$', '', os.path.basename(u or os.path.realpath(repo))).lower()


def names(s): return [t for t in PATHTOK.findall(s) if '.' in t or '/' in t]


def resolve(tok, universe, me):
    """Токен із бектиків → файли: точний шлях · тека · кінець шляху, коли він один. `інше-репо:шлях` — не наш файл; однойменних кілька → нічого
    (запис про `A.md` не гасить `docs/A.md` і `lens/A.md` разом). Краще показати зайвий борг, ніж сховати справжній."""
    r, _, t = tok.rpartition(':')
    if r and r.lower() != me: return set()
    if t in universe and not INJ('same'): return {t}
    if t.endswith('/'): return {f for f in universe if f.startswith(t)}
    hit = {f for f in universe if f == t or f.endswith('/' + t)}
    return hit if len(hit) == 1 or INJ('same') else set()


class History:
    """Уся історія двома викликами git (було 178): граф батьків, файли кожного коміту з перейменуваннями, повідомлення.
    Злиття — `--remerge-diff`: лише те, що дописано під час самого злиття, а не зміни гілок, уже враховані (git-scm.com/docs/git-log, git ≥ 2.35)."""
    def __init__(s, repo):
        s.repo, s.rows, s.par, s.at = repo, [], {}, {}
        merge = [] if INJ('merge') else ['--remerge-diff']
        for l in must(repo, 'log', '--topo-order', *merge, '-M', '--name-status', '--format=@%H %ct %P', 'HEAD').splitlines():
            if l.startswith('@'):
                h, ct, *p = l[1:].split(); s.par[h] = p; s.at[h] = int(ct); s.rows.append((h, int(ct), [])); continue
            c = l.split('\t')
            if len(c) > 1 and s.rows: s.rows[-1][2].append(c)
        try: s.shallow = set(open(os.path.join(repo, must(repo, 'rev-parse', '--git-path', 'shallow').strip())).read().split())
        except OSError: s.shallow = set()
        s._anc = {}; s.order = {h: i for i, (h, _, _) in enumerate(s.rows)}

    def full(s, sha):
        c = [h for h in s.par if h.startswith(sha)]
        return c[0] if len(c) == 1 else None   # коміт не в історії HEAD (переписаний, чужий) — судити з нього не можна

    def anc(s, sha):
        """Коміт і всі його предки: «правку бачив аудит» = вона в історії того, що судили. Порядок обходу про це не каже (паралельні гілки)."""
        if INJ('order'): return {h for h in s.par if s.order[h] >= s.order[sha]}
        if sha not in s._anc:
            seen, todo = set(), [sha]
            while todo:
                h = todo.pop()
                if h in seen or h not in s.par: continue
                seen.add(h); todo += s.par[h]
            s._anc[sha] = seen
        return s._anc[sha]

    def touched(s, files):
        """→ ([(коміт, час, {нинішні імена змінених файлів})], {колишнє ім'я: нинішнє}); чисте перейменування (R100) — не правка."""
        now, out = {f: f for f in files}, []
        for h, ct, ch in s.rows:
            hit = set()
            for c in ch:
                f = c[-1]
                if f not in now or c[0].startswith('D'): continue
                if c[0].startswith('R'):
                    if not INJ('rename'): now.setdefault(c[1], now[f])
                    if c[0] == 'R100': continue
                hit.add(now[f])
            if hit: out.append((h, ct, hit))
        return out, now


def heading(l):
    """Рядок журналу — початок запису? → (дата ISO, де названо файли) або None."""
    m = OLDROW.match(l)
    if m: return m[1], (l.split('|')[2] if l.count('|') > 2 else '')
    m = REC.match(l)
    return (f'{m[3]}-{m[2]}-{m[1]}', l.split('**')[1]) if m else None


def fresh(minus, plus):
    """Нові записи коміту журналу. Правка наявного (ціна, опечатка) — не новий аудит: прибраний рядок бере собі найсхожіший доданий тієї самої
    дати, один до одного. За першими 40 знаками плутались два записи одного дня (аудит 24.12). Дописав у старий запис назву файла — вона рахується."""
    from difflib import SequenceMatcher as S
    pairs = sorted(((S(None, a, b, False).ratio(), i, j) for i, a in enumerate(minus) for j, b in enumerate(plus) if heading(a)[0] == heading(b)[0]), reverse=True)
    was, used = {}, set()
    for r, i, j in pairs:
        if r < .5 or i in used or j in was: continue
        used.add(i); was[j] = set(names(heading(minus[i])[1]))
    return [(l, was.get(j)) for j, l in enumerate(plus)]


def covers(repo, auditf, hist=None, universe=(), me=''):
    """→ ({файл: [sha, …]}, [sha «з усіх»…], {sha запису: {токени}}, [невідомі sha]). sha — коміт, НА ЯКОМУ судили («судили на `sha`»),
    а без нього — коміт запису (дірка 6: правка між запуском аудиту й записом вважалась перевіреною). Практика 24.12.2026: cargo-vet пише
    аудит як «X -> Y» (mozilla.github.io/cargo-vet/audit-entries.html), Reviewable — остання переглянута ревізія на кожен файл."""
    hist = hist or History(repo); cov, allc, own, bad = {}, [], {}, []
    for part in ('\n' + must(repo, 'log', '--follow', '-M', '-p', '-U0', '--format=@@@%H', '--', auditf)).split('\n@@@')[1:]:
        dl = part.splitlines(); a = dl[0].strip()
        if a not in hist.par: continue
        rec = lambda sign, skip: [l[1:] for l in dl[1:] if l.startswith(sign) and not l.startswith(skip) and heading(l[1:])]
        body = {}   # запис → його тіло: у старих записів перелік файлів стоїть після жирного заголовка
        cur = None
        for l in dl[1:]:
            if not l.startswith('+') or l.startswith('+++'): continue
            if heading(l[1:]): cur = l[1:]; body[cur] = l[1:]
            elif cur: body[cur] += '\n' + l[1:]
        for l, was in fresh(rec('-', '---'), rec('+', '+++')):
            day, head = heading(l)
            m = re.search(r'судили на `([0-9a-f]{7,40})`', head if INJ('body') else l.split('|')[2] if OLDROW.match(l) and l.count('|') > 2 else l); at = a
            if m and not INJ('base'):
                at = hist.full(m[1])
                if not at: bad.append(m[1]); at = a if INJ('badsha') else None
                if not at: continue
            clean = lambda s: [t for t in names(re.sub(r'судили на `[0-9a-f]+`', '', s)) if not re.fullmatch(r'[0-9a-f.^]+', t)]
            toks = clean(head)
            if not toks and REC.match(l) and not INJ('body'): toks = [t for t in clean(body[l]) if resolve(t, set(universe), me)]
            if not toks and was is None and (day < STRICT or INJ('oldrow') or 'усі файли правил' in head): allc.append(at); continue
            if INJ('all'): allc.append(at)
            for t in toks:
                if was is not None and t in was: continue
                own.setdefault(a, set()).add(t)
                for f in resolve(t, set(universe), me) if universe else {t}: cov.setdefault(f, []).append(at)
    return cov, allc, own, bad


MARK = re.compile(r'аудит:?\s*клас\s*([012])|за аудитом', re.I)


def marks(msg):
    """Позначки повідомлення: [(вид, [файли])] — область позначки до наступної позначки чи кінця рядка (рядок, що кінчається комою, триває);
    «не клас 0», «без „за аудитом“» — не позначка."""
    out = []
    for l in re.sub(r'([,·])\s*\n\s*', r'\1 ', msg).splitlines():
        ms = list(MARK.finditer(l))
        for i, m in enumerate(ms):
            if re.search(r'\b(не|ні|без|ще не)\W*$', l[:m.start()], re.I) and not INJ('neg'): continue
            end = len(l) if INJ('scope') or i + 1 == len(ms) else ms[i + 1].start()
            out.append((m[1] or 'за', names(l[m.start():end])))
    return out


def quiet(msg, files, ct, named, me=''):
    """Файли коміту, чий борг гасить саме повідомлення: «за аудитом» — названі в записі журналу того ж коміту чи в повідомленні;
    «клас 0» — названі в його рядку; назв нема — лише коли файл правил у коміті один (дірка 3)."""
    out = set()
    for k, t in marks(msg):
        if k not in ('0', 'за'): continue
        t = t + (list(named) if k == 'за' else [])
        out |= {f for x in t for f in resolve(x, set(files), me)} if t else set(files) if len(files) == 1 or ct < MIXED or INJ('mixed') else set()
    return out


def klass(msg, files, me=''):
    """Клас кожного файла: щосесійний — 2; названий у позначці — її клас; позначка «клас 2» без назв — про щосесійний файл коміту, а нема його — про всі."""
    out = {f: 2 if CLASS2.search(f) and not INJ('class') else 1 for f in files}
    for k, t in marks(msg):
        if k != '2': continue
        for f in ({f for x in t for f in resolve(x, set(files), me)} if t else set() if any(CLASS2.search(f) for f in files) else set(files)): out[f] = 2
    return out


FIXED = re.compile(r'правки за аудитом — ((?:`[0-9a-f]{7,40}`[\s,·]*)+)')


def fixes(repo, auditf):
    """Коміти правок, які назвав журнал: {sha: [файли заголовка запису]} — коли в повідомленні коміту забуто «за аудитом», а він уже запушений
    (QR 3df8766, 24.12.2026). Гасить лише файли, названі в заголовку того самого запису, і лише цей коміт."""
    try: t = open(os.path.join(repo, auditf), encoding='utf-8').read()
    except OSError: return {}
    out = {}
    for e in entries(t) + [l for l in t.splitlines() if l.startswith('|') and heading(l)]:
        for m in FIXED.finditer(e):
            for h in re.findall(r'[0-9a-f]{7,40}', m[1]): out.setdefault(h, []).extend(names(heading(e.split('\n')[0])[1]))
    return {} if INJ('fixed') else out


def debt(repo, auditf, instr, hist=None, bad=None):
    """Рядки боргу; `bad` (список) добирає sha з «судили на», яких нема в історії."""
    have = must(repo, 'ls-files').splitlines()
    files = {f for f in have if any(f == i.rstrip('/') or f.startswith(i.rstrip('/') + '/') for i in instr)}
    if not files: return []   # порожній перелік — порожній борг, а не «зміни будь-чого»
    hist = hist or History(repo); me = myname(repo)
    rows, now = hist.touched(files); uni = set(now)   # колишні імена теж: запис про `A.md` судив файл, що тепер `B.md`
    cov, allc, own, unknown = covers(repo, auditf, hist, uni, me)
    if bad is not None: bad += unknown
    first = [h for h in must(repo, 'log', '--follow', '--format=%H', '--', auditf).split() if h in hist.par][-1:]
    seen = {f: set().union(*(hist.anc(a) for a in {a for t, aa in cov.items() if now.get(t) == f for a in aa} | set(allc))) for f in files}
    for f in files:
        if not seen[f] and first: seen[f] = hist.anc(first[0])   # файла не судили ніколи → лічба від появи журналу, не «боргу нема» (cargo-vet: без аудиту — збій)
    msgs, out = {}, []
    late = [(h, ct, {f for f in fs if h not in seen[f]}) for h, ct, fs in rows if h not in hist.shallow]
    late = [(h, ct, fs) for h, ct, fs in late if fs]
    if late:
        for p in must(repo, 'show', '-s', '--format=%x00%H%n%B', *[h for h, _, _ in late]).split('\0')[1:]:
            h, _, b = p.partition('\n'); msgs[h.strip()] = b
    fx = fixes(repo, auditf) if late else {}
    for h, ct, fs in late:
        every = next(x[2] for x in rows if x[0] == h); q = quiet(msgs[h], every, ct, own.get(h, ()), me); kl = klass(msgs[h], every, me)
        q |= {f for s, t in fx.items() if h.startswith(s) for x in t for f in resolve(x, set(every), me)}
        left = sorted(fs - q)
        for k in sorted({kl[f] for f in left}, reverse=True): out.append(f"{h}\t{ct}\t{k}\t{' '.join(f for f in left if kl[f] == k)}")
    return out


def rules(repo):
    """Файли правил репо — самі, не ручним списком (дірка 2: MODELS.md, VOICE.md, skills/ у списку не було, і борг їхній не рахувався ніколи):
    куди `CLAUDE.md` відсилає агента (`шлях.md` у бектиках) + щосесійні + навички й шаблони (і `.sh`: з них живуть продукти). Без журналів, черг, брифів, лотків, томів кукбуку."""
    have = {f for f in must(repo, 'ls-files').splitlines() if f.endswith('.md') or (f.endswith('.sh') and '/templates/' in f)}
    always = re.compile(r'(^|/)CLAUDE\.md$|^\.claude/(rules|skills)/|(^|/)skills/[^/]+/SKILL\.md$|^tools/claude-code/templates/|^kernel/wsd/|^tools/claude-code/(PROFILE|REPO_FRAME)\.md$')
    out = {f for f in have if always.search(f) and not re.search(r'(^|/)(archive|sessions|reviews|shots)/', f)}
    me = myname(repo)
    for src in ('CLAUDE.md', 'tools/claude-code/PROFILE.md', 'tools/claude-code/templates/CLAUDE_template.md'):   # щосесійне й шаблон, з якого живуть продукти: куди вони відсилають — теж правило
        try: t = open(os.path.join(repo, src), encoding='utf-8').read()
        except OSError: continue
        for p in PATHTOK.findall(t):
            r, _, q = p.rpartition(':')
            if r and r.lower() != me: continue   # `lens-governance:tools/X.md` у продукті — файл ядра, а не однойменний свій
            if q in have and not SKIPDOC.search(q.replace('AUDIT_', '')): out.add(q)
    return sorted(out)


def entries(t):
    """Журнал → записи цілком: заголовок і рядки під ним до наступного запису чи розділу."""
    out = []
    for l in t.splitlines():
        if heading(l): out.append(l)
        elif l.startswith('#') or l.startswith('|') or l.startswith('-----'): out.append(None)
        elif out and out[-1] is not None: out[-1] += '\n' + l
    return [e for e in out if e]


WAIT = re.compile(r'чека(?:є|ють)\s+(?:на\s+)?«так»', re.I)   # минулий час («чекало») — уже історія


def pending(repo, auditf):
    """Записи журналу, де аудит є, а правки чекають слова (дірка 4). Закрите — лише коли ✅ стоїть ПІСЛЯ «чекає «так»» і до «;»:
    «✅ №1; №2 чекає «так»» ще чекає. Читається весь запис, не його перший рядок."""
    try: t = open(os.path.join(repo, auditf), encoding='utf-8').read()
    except OSError: return []
    def waits(e):
        ms = list(WAIT.finditer(e))
        return any('✅' not in re.split(r'[;\n]', e[m.end():ms[i + 1].start() if i + 1 < len(ms) else len(e)])[0] for i, m in enumerate(ms))
    if INJ('pend'): waits = lambda e: WAIT.search(e.split('\n')[0]) and '✅' not in e.split('\n')[0]
    return [re.sub(r'[*|]', '', e.split('\n')[0])[:90].strip() for e in entries(t) if waits(e)]


def age(repo, auditf, now=None):
    """Дні від останнього ПОВНОГО аудиту `CLAUDE.md` (30 днів — строк саме його; запис про інший файл чи «лише змінене» його не відкладає)."""
    import time, datetime
    try: es = entries(open(os.path.join(repo, auditf), encoding='utf-8').read())
    except OSError: return 'аудит правил: журналу нема'
    me = myname(repo); best = ''
    for e in es:
        day, head = heading(e); toks = names(head)
        mine = [t for t in toks if t == 'CLAUDE.md' or t.lower() == me + ':claude.md'] or (not toks and day < STRICT)
        if INJ('age'): mine = True
        if mine and 'AUDIT_SINCE' not in e.split('\n')[0] and 'лише змінене' not in head: best = max(best, day)
    if not best: return 'аудит правил: повного аудиту `CLAUDE.md` у журналі нема — ПОРА'
    d = int(((now or time.time()) - datetime.datetime.fromisoformat(best).timestamp()) // 86400)
    return f'аудит правил: `CLAUDE.md` {d} дн. ' + ('— ПОРА' if d > 30 else 'тому')


def line(repo, auditf, now=None):
    """Хвіст рядка env_check — один дім на ядро й усі продукти (24.12.2026: три копії в bash розходились, у QR її не було зовсім).
    Борг нуль і нічого не чекає → порожньо. Не вдалось порахувати — так і каже: мовчання читалось би як «боргу нема»."""
    import time
    no = ' · ⚠ борг аудиту не лічено: '
    try:
        if not must(repo, 'log', '-1', '--format=%H', '--', auditf).strip(): return f'{no}журналу {auditf} нема в git'
        rl = rules(repo); hist = History(repo); bad = []
        if not rl: return f'{no}файлів правил не знайдено (нема CLAUDE.md?)'
        rows = [x.split('\t') for x in debt(repo, auditf, rl, hist, bad)]
    except GitErr as e: return no + str(e)
    out = ''
    if hist.shallow and not INJ('shallow'): out += ' · ⚠ борг аудиту неповний: історія обрізана — `git fetch --unshallow`'
    if rows:
        kl = {}
        for x in rows:
            for f in x[3].split(' '): kl[f] = max(int(x[2]), kl.get(f, 0))
        old = int(((now or time.time()) - min(int(x[1]) for x in rows)) // 86400); parts = []
        how = {2: 'дві моделі: opus + sonnet high або sonnet + Sol (так Konst 23 і 24.12)', 1: 'sonnet high, 1 прохід на файл'}
        for k in (2, 1):
            fs = sorted(f for f in kl if kl[f] == k)
            if fs: parts.append(f'клас {k} ({how[k]}): ' + ', '.join(f'`{f}`' + (' + Haiku на факти' if FACTS.search(f) else '') for f in fs[:6]) + (f' і ще {len(fs) - 6} — перелік: `audit_class.py line . {auditf} all`' if len(fs) > 6 and not os.environ.get('AC_ALL') else ', '.join([''] + [f'`{f}`' for f in fs[6:]])))
        out += (f" · ⚠ борг аудиту: {len({x[0] for x in rows})} коміт(ів), {len(kl)} файл(ів), найстаріший {old} дн. — " + '; '.join(parts)
                + ' — ціна: lens-governance:tools/claude-code/MODELS.md; запуск — лише словом Konst')
        h = hint(repo, [x[0] for x in rows], rl); out += f' · ⓘ {h}' if h else ''
        if len(kl) >= 5 or old >= 7: out += ' — ПОРА пакет за класом (lens-governance:tools/claude-code/templates/AUDIT_template.md)'
    if bad: out += ' · ⚠ борг аудиту: у журналі «судили на» невідомий коміт — ' + ', '.join(f'`{b}`' for b in bad[:3]) + ' — такий запис боргу не знімає, виправ sha'
    p = pending(repo, auditf)
    if p: out += f' · ⚠ аудит є, правки чекають «так»: {len(p)} — {p[0][:60]}…'
    return out


class Work:
    """Тимчасове репо для одного випадку."""
    def __init__(s):
        s.d = tempfile.mkdtemp(); s.t = 1798200000; s.g('init', '-q', '-b', 'main')
    def g(s, *a):
        s.t += 60; e = dict(os.environ, GIT_AUTHOR_DATE=f'{s.t} +0000', GIT_COMMITTER_DATE=f'{s.t} +0000')
        r = subprocess.run(['git', '-C', s.d, '-c', 'user.email=t@t', '-c', 'user.name=t', *a], capture_output=True, text=True, env=e)
        if r.returncode: raise GitErr(' '.join(a) + ': ' + r.stderr + r.stdout)
        return r.stdout.strip()
    def put(s, msg='правка', **f):
        for k, v in f.items(): s.write(k, v)
        s.g('add', '-A'); s.g('commit', '-qm', msg); return s.g('rev-parse', 'HEAD')
    def write(s, k, v, mode='a'):
        k = PATHS.get(k, k); os.makedirs(os.path.dirname(os.path.join(s.d, k)), exist_ok=True); open(os.path.join(s.d, k), mode).write(v + '\n')
    def files(s, *f): return sorted({x for r in debt(s.d, 'AUDIT.md', f or ('A.md', 'B.md', 'docs/', 'lens/')) for x in r.split('\t')[3].split()})
    def base(s): return s.put(A='правило один\nправило два\nправило три\n', B='b', J='**24.12.2026 · усі файли правил**')


PATHS = {'A': 'A.md', 'B': 'B.md', 'J': 'AUDIT.md', 'DA': 'docs/A.md', 'LA': 'lens/A.md', 'DB': 'docs/B.md', 'C': 'CLAUDE.md'}


def c_parallel(w):
    got = []
    for k in (0, 1):   # судили то на main, то на гілці: у списку комітів правка стоїть то «пізніше», то «раніше» — відповідь та сама
        v = Work()
        try:
            v.base(); v.g('checkout', '-qb', 'h'); x = v.put(**{'BA'[k]: 'на гілці'}); v.g('checkout', '-q', 'main'); y = v.put(**{'AB'[k]: 'на main'})
            v.g('merge', '-q', '--no-ff', '--no-edit', 'h'); v.put(J=f'**24.12.2026 · судили на `{(x, y)[k][:9]}` · `A.md` · `B.md`**'); got.append(v.files())
        finally: shutil.rmtree(v.d)
    return got == [['A.md'], ['A.md']], f'№1 паралельна гілка, злита після аудиту → борг, де б вона не стояла у списку ({got})'
def c_judged_all(w):
    w.base(); w.g('checkout', '-qb', 'h'); w.put(A='з гілки'); w.g('checkout', '-q', 'main'); w.put(B='x'); w.g('merge', '-q', '--no-ff', '--no-edit', 'h')
    w.put(J=f'**24.12.2026 · судили на `{w.g("rev-parse", "HEAD")[:9]}` · `A.md` · `B.md`**')
    return w.files() == [], '№1 судили на самому злитті → обидві гілки перевірені'
def c_shallow(w):
    w.put(C='див. `A.md`', A='a', J='**24.12.2026 · усі файли правил**'); w.put(A='a2'); d2 = w.d + '_s'
    subprocess.run(['git', 'clone', '-q', '--depth', '1', 'file://' + w.d, d2], check=True, capture_output=True)
    try: L = line(d2, 'AUDIT.md')
    finally: shutil.rmtree(d2)
    return 'неповний' in L and 'unshallow' in L, '№2 обрізана історія → «борг неповний», не тиша'
def c_giterr(w):
    w.put(C='x', J='**24.12.2026 · усі файли правил**'); w.put(C='y')
    real = subprocess.run; n = []
    def fake(a, **k):
        if 'log' in a and '--topo-order' in a: n.append(1); return subprocess.CompletedProcess(a, 128, '', 'fatal: bad object')
        return real(a, **k)
    subprocess.run = fake
    try: L = line(w.d, 'AUDIT.md')
    finally: subprocess.run = real
    return n and 'не лічено' in L and 'bad object' in L, '№3 збій git → «не лічено: причина», не тиша'
def c_evil(w):
    w.base(); w.g('checkout', '-qb', 'h'); w.put(B='гілка'); w.g('checkout', '-q', 'main'); w.write('J', 'шапка'); w.put()
    w.g('merge', '-q', '--no-ff', '--no-commit', 'h'); w.write('A', 'дописано під час злиття'); w.g('add', '-A'); w.g('commit', '-qm', 'злиття')
    return w.files('A.md') == ['A.md'], '№4 правка, зроблена під час злиття → борг'
def c_clean_merge(w):
    w.base(); w.put('довгий файл\n\nаудит: клас 0', A='\n'.join(f'правило {i}' for i in range(20))); w.g('checkout', '-qb', 'h'); w.put('з гілки\n\nаудит: клас 0', A='кінець'); w.g('checkout', '-q', 'main')
    t = open(w.d + '/A.md').read(); w.write('A', 'початок\n' + t.rstrip(), 'w'); w.put('main\n\nаудит: клас 0'); w.g('merge', '-q', '--no-ff', '--no-edit', 'h')
    return w.files('A.md') == [], '№4 чисте злиття двох правок одного файла → саме злиття не борг'
def c_rename(w):
    w.base(); w.put(J='**24.12.2026 · `A.md`**'); os.makedirs(w.d + '/docs'); w.g('mv', 'A.md', 'docs/N.md'); w.put('перейменовано')
    return w.files() == [], '№5 файл аудитовано й перейменовано байт у байт → не борг'
def c_rename_debt(w):
    w.base(); a = w.put(A='не судили'); os.makedirs(w.d + '/docs'); w.g('mv', 'A.md', 'docs/N.md'); w.put('перейменовано')
    r = debt(w.d, 'AUDIT.md', ['docs/']); return [x.split('\t')[0] for x in r] == [a] and r[0].endswith('docs/N.md'), '№5 борг до перейменування йде за файлом'
def c_rename_journal(w):
    w.write('J', '\n'.join(f'шапка журналу {i}' for i in range(20))); w.put(A='a', B='b', J='**24.12.2026 · `A.md`**'); w.put(A='a2', B='b2')
    w.put(J='**24.12.2026 · усі файли правил · другий**'); w.put(A='a3'); os.makedirs(w.d + '/lens'); w.g('mv', 'AUDIT.md', 'lens/J.md'); w.put('журнал переїхав')
    got = sorted({x for r in debt(w.d, 'lens/J.md', ['A.md', 'B.md']) for x in r.split('\t')[3].split()})
    return got == ['A.md'], f'№5 журнал переїхав → старі записи діють, переїзд нічого не знімає ({got})'
def c_two_same_day(w):
    h = '24.12.2026 · сесія S90 · клас 1 · sonnet high, 1 прохід · '
    w.put(A='a', B='b', J=f'**{h}`A.md` · $1**'); w.put(B='b2')
    t = open(w.d + '/AUDIT.md').read().replace('$1', '$2'); w.write('J', t + f'\n**{h}`B.md` · $1**', 'w'); w.put('ціна і новий запис')
    return w.files() == [], '№6 новий запис дня поруч із правкою старого → новий рахується'
def c_typo_head(w):
    w.put(A='a', B='b', J='**24.12.2026 · сессія S90 · `A.md`**'); w.put(A='a2')
    t = open(w.d + '/AUDIT.md').read().replace('сессія', 'сесія'); w.write('J', t.rstrip(), 'w'); w.put('опечатка')
    return w.files() == ['A.md'], '№6 опечатка на початку старого запису → не новий аудит'
def c_badsha(w):
    w.put(C='див. `A.md`', A='a', J='**24.12.2026 · усі файли правил**'); w.put(A='a2'); w.put(J='**24.12.2026 · судили на `deadbeef1` · `A.md`**')
    return w.files() == ['A.md'] and 'deadbeef1' in line(w.d, 'AUDIT.md'), '№7 «судили на» невідомий коміт → нічого не знімає, ⚠ з його назвою'
def c_scope(w):
    w.base(); w.put('дві правки\n\nаудит: клас 0 — `B.md`; аудит: клас 1 — `A.md`', A='нове правило', B='число')
    return w.files() == ['A.md'], '№8 «клас 0 — B; клас 1 — A» в одному рядку → гасне лише B'
def c_neg(w):
    w.base(); w.put('правка — не «аудит: клас 0», тут нове правило', A='нове')
    return w.files() == ['A.md'], '№8 «не аудит: клас 0» → не позначка'
def c_same_name(w):
    w.put(A='a', DA='a', LA='a', J='шапка\n**24.12.2026 · усі файли правил**'); w.put(A='1', DA='1', LA='1'); w.put(J='**24.12.2026 · `A.md`**')
    return w.files() == ['docs/A.md', 'lens/A.md'], '№9 запис про `A.md` → лише кореневий, не однойменні в теках'
def c_tail_name(w):
    w.put(DB='b', J='**24.12.2026 · усі файли правил**'); w.put(DB='b2'); w.put(J='**24.12.2026 · `B.md`**')
    return w.files() == [], '№9 коротке ім\'я, файл такий один → знімає'
def c_repo_prefix(w):
    w.base(); w.g('remote', 'add', 'origin', 'https://x/Konst/lens-governance.git'); w.put(A='1', B='1'); w.put(J='**24.12.2026 · `lens-governance:A.md` · `QR-Lens:B.md`**')
    return w.files() == ['B.md'], '№9 `своє-репо:шлях` → свій файл, `чуже:шлях` → ні'
def c_rules_prefix(w):
    w.g('remote', 'add', 'origin', 'https://x/Konst/QR-Lens.git'); w.put(C='`lens-governance:tools/X.md` · `qr-lens:docs/A.md`', DA='a', **{'tools/X.md': 'своє'})
    return rules(w.d) == ['CLAUDE.md', 'docs/A.md'], '№9 `lens-governance:шлях` у продукті → не однойменний свій файл'
def c_body(w):
    w.put(A='a', B='b', J='**01.12.2026 · усі файли правил**'); w.put(A='1', B='1'); w.put(J='**07.12.2026 · борг ходів · 4 проходи $3**\n\nФайли: `A.md` — 2 знахідки')
    return w.files() == ['B.md'], '№9 старий запис: файли після жирного заголовка → лише вони'
def c_pending(w):
    w.write('J', '**24.12.2026 · перший**\n\nДовгий розбір.\nПравки чекають «так»\n\n**24.12.2026 · другий** ✅ №1; №2 чекає «так»\n\n**24.12.2026 · третій** чекає «так» Konst — ✅ `abc`\n| 2026-12-24 | `A.md` | перевірено ✅, правки чекають «так» |')
    return len(pending(w.d, 'AUDIT.md')) == 3, '№10 «чекає «так»» — на будь-якому рядку запису, і попри ✅ на іншому'
def c_empty(w):
    w.base(); w.put(A='1')
    return debt(w.d, 'AUDIT.md', []) == [] and debt(w.d, 'AUDIT.md', ['нема.md']) == [] and 'не знайдено' in line(w.d, 'AUDIT.md'), '№11 порожній перелік правил → порожній борг, а рядок каже «не знайдено»'
def c_sh_rules(w):
    w.put(C='x', **{'tools/claude-code/templates/env_check_template.sh': 'x', 'tools/claude-code/REPO_FRAME.md': 'x', 'docs/planning.md': 'x', 'docs/X_plan.md': 'x'}); w.put(C='`docs/planning.md` `docs/X_plan.md`')
    return rules(w.d) == ['CLAUDE.md', 'docs/planning.md', 'tools/claude-code/REPO_FRAME.md', 'tools/claude-code/templates/env_check_template.sh'], '№12 шаблони .sh, REPO_FRAME і `planning.md` — у списку, план — ні'
def c_hint(w):
    w.put(C='- Живих рівно 2 (`docs/B.md`), решта — `A.md`.', DB='Живих ≤ 2.', A='a'); w.write('C', '- Живих ≤ 2 (`docs/B.md`), решта — `A.md`.', 'w'); s = w.put(A='нове правило')
    return hint(w.d, [s]) == '', '№13 у коміті ще й інший файл правил → підказка «клас 0» мовчить'
def c_class(w):
    w.put(C='x', J='**24.12.2026 · усі файли правил**', **{'docs/CLOUDFLARE.md': 'x'}); w.write('C', 'див. `docs/CLOUDFLARE.md`'); w.put('правило\n\nаудит: клас 2', **{'docs/CLOUDFLARE.md': 'y'})
    one = line(w.d, 'AUDIT.md'); w.put(J=f'**24.12.2026 · судили на `{w.g("rev-parse", "HEAD")}` · `CLAUDE.md`**'); two = line(w.d, 'AUDIT.md')
    return re.search(r'клас 2 [^;]*`CLAUDE.md`; клас 1 [^;]*`docs/CLOUDFLARE.md` \+ Haiku', one) and 'клас 2' not in two and 'клас 1' in two, '№14 клас — за файлом: `CLAUDE.md` 2, решта коміту 1, зовнішні факти + Haiku'
def c_age(w):
    w.put(J='**01.10.2026 · `CLAUDE.md` повний**\n\n**20.12.2026 · `CLAUDE.md` · AUDIT_SINCE=abc**\n\n**24.12.2026 · `MODELS.md`**')
    a = age(w.d, 'AUDIT.md', 1798200000); return 'ПОРА' in a and ' 85 дн.' in a, f'№17 вік — за повним аудитом `CLAUDE.md`, не будь-якого файла ({a})'
def c_many(w):
    f = {f'.claude/rules/r{i}.md': 'x' for i in range(8)}; w.put(C='x', J='**24.12.2026 · усі файли правил**', **f); w.put(**f)
    L = line(w.d, 'AUDIT.md'); os.environ['AC_ALL'] = '1'
    try: A = line(w.d, 'AUDIT.md')
    finally: del os.environ['AC_ALL']
    return 'і ще 2' in L and 'AUDIT.md all' in L and 'r7.md' in A and 'і ще' not in A, '№16 більш як 6 файлів → «і ще N» і команда на повний перелік'


CASES = [v for k, v in list(globals().items()) if k.startswith('c_') and callable(v)]


def selftest_debt():
    d = tempfile.mkdtemp(); ok = n = 0
    def say(c, m):
        nonlocal ok, n; n += 1; ok += bool(c); print(('✓ ' if c else '✗ ') + m)
    g = lambda *a: subprocess.run(['git', '-C', d, '-c', 'user.email=t@t', '-c', 'user.name=t', *a], capture_output=True, check=True)
    def put(f, t, msg):
        open(os.path.join(d, f), 'a').write(t + '\n'); g('add', '.'); g('commit', '-qm', msg)
    files = lambda: sorted({f for r in debt(d, 'AUDIT.md', ['A.md', 'B.md']) for f in r.split('\t')[3].split()})
    try:
        g('init', '-q'); put('A.md', 'a', 'i'); put('B.md', 'b', 'i'); put('AUDIT.md', '**01.12.2026 · старий запис без переліку**', 'i')
        put('A.md', 'a2', 'правка A'); put('B.md', 'b2', 'правка B')
        say(files() == ['A.md', 'B.md'], 'дві правки після запису → борг A і B')
        put('AUDIT.md', '**09.12.2026 · клас 1 — `A.md`**', 'аудит A')
        say(files() == ['B.md'], 'запис називає `A.md` → борг лише B (подія S67)')
        put('AUDIT.md', '> шапка журналу: найновіша дата', 'правка шапки')
        say(files() == ['B.md'], 'правка шапки журналу без запису → борг не знято')
        put('B.md', 'b3', 'дрібне. Аудит: клас 0')
        say(len(debt(d, 'AUDIT.md', ['A.md', 'B.md'])) == 1, '«аудит: клас 0» — не новий борг: рядок боргу один (правка B), b3 не додає')
        s = open(os.path.join(d, 'AUDIT.md')).read().replace('**01.12.2026 · старий запис без переліку**', '**01.12.2026 · старий запис без переліку, ціна $1**')
        open(os.path.join(d, 'AUDIT.md'), 'w').write(s); g('commit', '-qam', 'правка старого запису')
        say(files() == ['B.md'], 'правка наявного запису без переліку (ціна) → борг не знято (аудит sonnet 09.12)')
        put('A.md', 'a4', 'правка A2')
        say(files() == ['A.md', 'B.md'], 'нова правка A після запису → A знову в борзі')
        put('AUDIT.md', '| 2026-12-11 | рядок таблиці без назв |', 'таблиця')
        say(files() == ['A.md', 'B.md'], '24.12 дірка 1: рядок таблиці з 10.12 без назв файлів → не знімає нічого')
        put('AUDIT.md', '| 2026-12-12 | `A.md` | sonnet |', 'таблиця A')
        say(files() == ['B.md'], '24.12 дірка 1: рядок називає `A.md` → борг лише B')
        put('AUDIT.md', '| 2026-12-01 | старий рядок таблиці |', 'таблиця стара')
        say(files() == [], 'рядок таблиці до 10.12 → з усіх, як писався')
        put('B.md', 'b5', 'правка B2')
        put('AUDIT.md', '**10.12.2026 · пакет без переліку**', 'аудит без назв')
        say(files() == ['B.md'], 'запис абзацом з 10.12 без назв → не знімає нічого (Sol №1, 24.12)')
        put('AUDIT.md', '**10.12.2026 · усі файли правил**', 'аудит усього')
        say(files() == [], 'запис «усі файли правил» → з усіх')
        def both(msg):
            for f in ('A.md', 'B.md'): open(os.path.join(d, f), 'a').write(msg + '\n')
            g('commit', '-qam', msg)
        both('нове правило A і число B. Аудит: клас 0'); say(files() == ['A.md', 'B.md'], '24.12 дірка 3: «клас 0» без назв у мішаному коміті → борг лишається')
        put('AUDIT.md', '**11.12.2026 · усі файли правил**', 'з'); both('мішаний\n\nаудит: клас 0 — `B.md`'); say(files() == ['A.md'], '24.12 дірка 3: «клас 0 — `B.md`» → гасне лише B')
        put('AUDIT.md', '**12.12.2026 · усі файли правил**', 'з'); at = git(d, 'rev-parse', '--short', 'HEAD').strip()
        put('A.md', 'поки аудит ішов', 'правка під час аудиту'); put('AUDIT.md', f'**13.12.2026 · судили на `{at}` · `A.md`**', 'запис'); say(files() == ['A.md'], '24.12 дірка 6: правка між запуском аудиту й записом → борг')
        open(os.path.join(d, 'AUDIT.md'), 'a').write(f'**14.12.2026 · судили на `{git(d, "rev-parse", "HEAD").strip()}` · `A.md` · `B.md`**\n'); both('пакет\n\nза аудитом'); say(files() == [], '24.12: «за аудитом» із записом, що називає файли, тим самим комітом → не борг')
        both('правки, позначку забуто'); fs = git(d, 'rev-parse', '--short', 'HEAD').strip()
        put('AUDIT.md', f'**14.12.2026 · судили на `{git(d, "rev-parse", "--short", "HEAD~1").strip()}` · `A.md`** правки за аудитом — `{fs}`', 'з')
        say(files() == ['B.md'], 'журнал назвав коміт правок → гасне файл заголовка, решта коміту — ні (QR 3df8766)')
        put('AUDIT.md', '**14.12.2026 · усі файли правил**', 'з')
        open(os.path.join(d, 'CLAUDE.md'), 'w').write('див. `docs/R.md`, `docs/X_brief.md`, `нема.md`\n'); os.makedirs(d + '/docs')
        for f in ('R.md', 'X_brief.md', 'Z.md'): open(f'{d}/docs/{f}', 'w').write('x\n')
        g('add', '.'); g('commit', '-qm', 'правила'); say(rules(d) == ['CLAUDE.md', 'docs/R.md'], '24.12 дірка 2: список — з `CLAUDE.md`: бриф і файл, на який не посилаються, — ні')
        put('CLAUDE.md', 'ще правило', 'аудит: клас 1')
        put('docs/N.md', 'новий файл правил', 'нове'); say(any('docs/N.md' in r for r in debt(d, 'AUDIT.md', ['docs/N.md'])), '24.12: новий файл правил після журналу → борг')
        say({r.split('\t')[2] for r in debt(d, 'AUDIT.md', ['CLAUDE.md'])} <= {2, '2'}, '24.12 дірка 7: `CLAUDE.md` — завжди клас 2')
        put('AUDIT.md', '**15.12.2026 · `A.md`.** Пропоную пакет (чекає «так» Konst)', 'з'); put('AUDIT.md', '**15.12.2026 · `B.md`.** чекало «так»; чекає «так» — ✅ `abc`', 'з')
        L = line(d, 'AUDIT.md', now=int(git(d, 'show', '-s', '--format=%ct', 'HEAD')) + 8 * 86400)
        say('`docs/R.md`' in L and '`CLAUDE.md`' in L and 'клас 2' in L and 'ПОРА' in L and 'чекають «так»: 1' in L, 'рядок env_check: файли, найвищий клас, ПОРА на 8-й день, що чекає «так»')
        say('не лічено' in line(d, 'NEMA.md'), 'журналу нема → «не лічено», а не тиша')
        say(len(pending(d, 'AUDIT.md')) == 1, '24.12 дірка 4: запис із правками, що чекають «так», — рядком; із ✅ — тиша')
    finally:
        shutil.rmtree(d)
    for case in CASES:   # кожен — своє тимчасове репо: зведення Sol (19) і Sonnet (14) 24.12.2026
        w = Work()
        try: c, m = case(w)
        except Exception as e: c, m = False, f'{case.__name__}: {type(e).__name__} {e}'
        finally: shutil.rmtree(w.d)
        say(c, m)
    print(f'─── audit_class debt selftest: {ok}/{n} ───'); return ok == n


def selftest():
    d = tempfile.mkdtemp(); ok = n = 0
    def say(c, m):
        nonlocal ok, n; n += 1; ok += bool(c); print(('✓ ' if c else '✗ ') + m)
    g = lambda *a: subprocess.run(['git', '-C', d, '-c', 'user.email=t@t', '-c', 'user.name=t', *a], capture_output=True, check=True)
    def commit(text):
        open(d + '/CLAUDE.md', 'w').write(text); g('commit', '-qam', 'x'); return git(d, 'rev-parse', 'HEAD').strip()
    try:
        g('init', '-q'); os.makedirs(d + '/sessions')
        open(d + '/sessions/README.md', 'w').write('Живих самері ≤ 2, кожне ≤ 25 КБ.\n')
        open(d + '/CLAUDE.md', 'w').write('- Самері — живих рівно 2 (`sessions/README.md`); витіснене — в архів.\n'); g('add', '.'); g('commit', '-qm', 'i')
        a = commit('- Самері — живих ≤ 2, кожне ≤ 25 КБ (`sessions/README.md`); витіснене — в архів.\n')
        say('кандидат' in hint(d, [a]), 'рядок звівся до канону (подія S41) → кандидат у клас 0')
        b = commit('- Самері — живих ≤ 2, кожне ≤ 25 КБ і без історії (`sessions/README.md`); витіснене — в архів.\n')
        say(hint(d, [b]) == '', 'нові слова, яких нема в каноні («без історії») → тиша')
        c = commit('- Самері — живих ≤ 2, кожне ≤ 25 КБ; витіснене — в архів.\n')
        say(hint(d, [c]) == '', 'рядок без посилання на канон → тиша')
        e = commit('- Самері — живих ≤ 2, кожне ≤ 25 КБ (`sessions/README.md`); витіснене — в архів.\n- новий рядок\n')
        say(hint(d, [e]) == '', 'доданий рядок (+ без -) → тиша')
        say(hint(d, [a, b]) == '', 'не кожен коміт боргу — кандидат → тиша')
    finally:
        shutil.rmtree(d)
    print(f'─── audit_class selftest: {ok}/{n} ───'); return ok == n


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['selftest']: r1 = selftest(); r2 = selftest_debt(); sys.exit(0 if r1 and r2 else 1)
    if a[:1] == ['debt']:
        if len(a) < 4: print('debt <репо> <журнал> <файл|тека>…', file=sys.stderr); sys.exit(2)   # stdout читають як рядки боргу — usage туди не можна
        try: r = debt(a[1], a[2], a[3:])
        except GitErr as e: print(f'борг не лічено: {e}', file=sys.stderr); sys.exit(2)
        r and print('\n'.join(r)); sys.exit(0)
    if a[:1] == ['rules'] and len(a) == 2: print('\n'.join(rules(a[1]))); sys.exit(0)
    if a[:1] == ['line'] and len(a) == 4 and a[3] == 'all': os.environ['AC_ALL'] = '1'; a = a[:3]
    if a[:1] == ['age'] and len(a) == 3: print(age(a[1], a[2])); sys.exit(0)
    if a[:1] == ['line'] and len(a) == 3: print(line(a[1], a[2])); sys.exit(0)
    if a[:1] == ['pending'] and len(a) == 3: p = pending(a[1], a[2]); p and print('\n'.join(p)); sys.exit(0)
    if a[:1] == ['hint'] and len(a) >= 3:
        h = hint(a[1], a[2:]); h and print(h); sys.exit(0)
    print(__doc__, file=sys.stderr if a else sys.stdout); sys.exit(2 if a else 0)   # невідома команда — збій, а не довідка в рядку env_check
