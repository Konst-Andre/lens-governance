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
      межа неглибокого клону. Рядок таблиці з 10.12.2026 — лише файли другої колонки. «судили на `sha`» у заголовку → лічба від sha.
      Файл, якого не судили ніколи, — борг від появи журналу. Зуби: AC_INJECT=all|oldrow|base|mixed|class.
  python3 audit_class.py rules <репо>         → файли правил репо, по рядку: щосесійні, навички, шаблони, wsd і куди відсилають `CLAUDE.md`, профіль, шаблон `CLAUDE.md`
  python3 audit_class.py pending <репо> <журнал> → записи «аудит є, правки чекають «так»»
  python3 audit_class.py line <репо> <журнал> → хвіст рядка env_check (борг · клас · ПОРА · чекають); його кличе кожен env_check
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


def candidate(repo, sha):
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


def hint(repo, shas):
    c = [(s[:7], candidate(repo, s)) for s in shas]
    ok = [(s, p) for s, p in c if p]
    if not ok or len(ok) != len(c): return ''   # лише коли кожен коміт боргу — кандидат
    return ('кандидат у клас 0: ' + ' · '.join(f'{s} → канон {", ".join(p)}' for s, p in ok) +
            ' (≤ 3 рядки, нові слова — з канону) — звір і запиши рядок класу 0 у журнал аудиту')


REC = re.compile(r'^\*\*\d\d\.\d\d\.20\d\d')
OLDROW = re.compile(r'^\| 20\d\d-\d\d-\d\d')


PATHTOK = re.compile(r'`([^`\s]+)`')
STRICT = '2026-12-10'          # рядок таблиці з цієї дати знімає борг лише з названих файлів; старіші — з усіх, як писались
MIXED = 1798070400             # 24.12.2026 00:00 UTC: відтоді «клас 0» у коміті з кількома файлами правил гасить лише названі (дірка 3)
CLASS2 = re.compile(r'(^|/)(CLAUDE|PROFILE)\.md$')   # вантажиться щосесії — завжди клас 2, що б не казав коміт (дірка 7)
SKIPDOC = re.compile(r'(^|/)(archive|sessions|reviews|journal|shots)/|_brief|_plan|PLAN|AUDIT(?!_)|CHERGA|FINDINGS|_delta_|fx_candidates|_cookbook_\d|HISTORY|LOCK|whitelist|summary|ARCHIVE_INDEX|^(lens|docs)/[^/]*INDEX', re.I)   # мапа файлів продукту росте щокоміту — не правило


def names(s): return [t for t in PATHTOK.findall(s) if '.' in t or '/' in t]


def same(f, t): return f == t or f.endswith('/' + t) or (t.endswith('/') and f.startswith(t))


def covers(repo, auditf):
    """→ ({токен-файл: [sha, …]}, [sha «з усіх»…], {sha запису: {файли, названі в ньому}}). sha — коміт, НА ЯКОМУ судили («судили на `sha`»),
    а без нього — коміт запису (дірка 6: правка між запуском аудиту й записом вважалась перевіреною). Практика 24.12.2026: cargo-vet пише
    аудит як «X -> Y» (mozilla.github.io/cargo-vet/audit-entries.html), Reviewable — остання переглянута ревізія на кожен файл."""
    cov, allc, own = {}, [], {}
    for a in git(repo, 'log', '--format=%H', '--', auditf).split():
        dl = git(repo, 'show', '-U0', '--format=', a, '--', auditf).splitlines()
        old = {l[1:41] for l in dl if l.startswith('-') and not l.startswith('---')}   # правка наявного запису — не новий запис
        for l in dl:
            if not l.startswith('+') or l.startswith('+++'): continue
            l = l[1:]
            if l[:40] in old: continue
            if OLDROW.match(l):
                if l[2:12] < STRICT or os.environ.get('AC_INJECT') == 'oldrow': allc.append(a); continue
                head = l.split('|')[2] if l.count('|') > 2 else ''   # друга колонка — «файл»; назв нема — не знімає нічого (дірка 1)
                if not names(head): continue
            elif REC.match(l): head = l.split('**')[1]
            else: continue
            m = re.search(r'судили на `([0-9a-f]{7,40})`', head); at = a
            if m and os.environ.get('AC_INJECT') != 'base': at = git(repo, 'rev-parse', '--verify', '-q', m[1] + '^{commit}').strip() or a
            toks = [t for t in names(re.sub(r'судили на `[0-9a-f]+`', '', head)) if not re.fullmatch(r'[0-9a-f.^]+', t)]
            if not toks or os.environ.get('AC_INJECT') == 'all': allc.append(at)
            for t in toks: cov.setdefault(t, []).append(at); own.setdefault(a, set()).add(t)
    return cov, allc, own


def quiet(msg, files, ct, named):
    """Файли коміту, чий борг гасить саме повідомлення: «за аудитом» — названі в записі журналу того ж коміту чи в повідомленні;
    «клас 0» — названі в його рядку; назв нема — лише коли файл правил у коміті один (дірка 3)."""
    out = set()
    for l in msg.splitlines():
        if not re.search(r'аудит: клас 0|за аудитом', l, re.I): continue
        t = names(l) + (list(named) if re.search('за аудитом', l, re.I) else [])
        hit = {f for f in files if any(same(f, x) for x in t)}
        out |= hit if t else set(files) if len(files) == 1 or int(ct) < MIXED or os.environ.get('AC_INJECT') == 'mixed' else set()
    return out


def debt(repo, auditf, instr):
    pos = {h: i for i, h in enumerate(git(repo, 'rev-list', '--topo-order', 'HEAD').split())}   # менше — новіше
    cov, allc, own = covers(repo, auditf)
    first = [h for h in git(repo, 'log', '--format=%H', '--', auditf).split() if h in pos][-1:]
    def cover(f):
        c = [s for t, ss in cov.items() if same(f, t) for s in ss] + allc
        c = [s for s in c if s in pos] or first    # файла не судили ніколи → лічба від появи журналу, не «боргу нема» (cargo-vet: без аудиту — збій)
        return min(c, key=pos.get) if c else None   # найновіший запис, що знімає борг із файла
    try: shallow = set(open(os.path.join(repo, git(repo, 'rev-parse', '--git-path', 'shallow').strip())).read().split())
    except OSError: shallow = set()
    out, cur = [], None
    for l in git(repo, '-c', 'core.quotePath=false', 'log', '--format=@%H %ct', '--name-only', '--', *instr).splitlines():
        if l.startswith('@'): h, ct = l[1:].split(); cur = [h, ct, []]; out.append(cur); continue
        if l.strip() and cur: cur[2].append(l.strip())
    rows = []
    for h, ct, files in out:
        if h in shallow or h not in pos: continue
        late = [f for f in files if (c := cover(f)) and pos[h] < pos[c] and os.path.isfile(os.path.join(repo, f))]   # прибраного файла судити нема кому
        if not late: continue
        msg = git(repo, 'show', '-s', '--format=%B', h)
        q = quiet(msg, files, ct, own.get(h, ())); late = [f for f in late if f not in q]
        if not late: continue
        m = re.search(r'аудит: клас ([12])', msg, re.I)
        cl = 2 if any(CLASS2.search(f) for f in late) and os.environ.get('AC_INJECT') != 'class' else m.group(1) if m else 1
        rows.append(f"{h}\t{ct}\t{cl}\t{' '.join(late)}")
    return rows


def rules(repo):
    """Файли правил репо — самі, не ручним списком (дірка 2: MODELS.md, VOICE.md, skills/ у списку не було, і борг їхній не рахувався ніколи):
    куди `CLAUDE.md` відсилає агента (`шлях.md` у бектиках) + щосесійні + навички й шаблони. Без журналів, черг, брифів, лотків, томів кукбуку."""
    have = set(git(repo, '-c', 'core.quotePath=false', 'ls-files', '*.md').splitlines())
    always = re.compile(r'(^|/)CLAUDE\.md$|^\.claude/(rules|skills)/|(^|/)skills/[^/]+/SKILL\.md$|^tools/claude-code/templates/|^kernel/wsd/|^tools/claude-code/PROFILE\.md$')
    out = {f for f in have if always.search(f) and not re.search(r'(^|/)(archive|sessions|reviews|shots)/', f)}
    me = os.path.basename(os.path.realpath(repo))
    for src in ('CLAUDE.md', 'tools/claude-code/PROFILE.md', 'tools/claude-code/templates/CLAUDE_template.md'):   # щосесійне й шаблон, з якого живуть продукти: куди вони відсилають — теж правило
        try: t = open(os.path.join(repo, src), encoding='utf-8').read()
        except OSError: continue
        for p in PATHTOK.findall(t):
            r, _, q = p.rpartition(':')
            if r and r not in (me, 'lens-governance'): continue
            if q in have and not SKIPDOC.search(q.replace('AUDIT_', '')): out.add(q)
    return sorted(out)


def pending(repo, auditf):
    """Записи журналу, де аудит є, а правки чекають слова (дірка 4): «чекає «так»» без ✅ у тому ж записі → [початок запису]."""
    try: t = open(os.path.join(repo, auditf), encoding='utf-8').read()
    except OSError: return []
    return [re.sub(r'[*|]', '', l)[:90].strip() for l in t.splitlines()
            if (REC.match(l) or OLDROW.match(l)) and re.search(r'чека\w*\s+(?:на\s+)?«так»', l, re.I) and '✅' not in l]


def line(repo, auditf, now=None):
    """Хвіст рядка env_check — один дім на ядро й усі продукти (24.12.2026: три копії в bash розходились, у QR її не було зовсім).
    Борг нуль і нічого не чекає → порожньо. Журналу нема → так і каже: мовчання читалось би як «боргу нема»."""
    import time
    if not git(repo, 'log', '-1', '--format=%H', '--', auditf).strip(): return f' · ⚠ борг аудиту не лічено: журналу {auditf} нема в git'
    out, rows = '', [x.split('\t') for x in debt(repo, auditf, rules(repo))]
    if rows:
        files = sorted({f for x in rows for f in x[3].split(' ')}); age = int(((now or time.time()) - min(int(x[1]) for x in rows)) // 86400)
        cl = max(int(x[2]) for x in rows)
        show = ', '.join(f'`{f}`' for f in files[:6]) + (f' і ще {len(files) - 6}' if len(files) > 6 else '')
        out = (f" · ⚠ борг аудиту: {len(rows)} коміт(ів), {len(files)} файл(ів), найстаріший {age} дн. — {show} (клас {cl} → "
               + ('дві моделі: opus + sonnet high або sonnet + Sol (так Konst 23 і 24.12)' if cl == 2 else 'sonnet high, 1 прохід на файл')
               + ', ціна — lens-governance:tools/claude-code/MODELS.md; запуск — лише словом Konst)')
        h = hint(repo, [x[0] for x in rows]); out += f' · ⓘ {h}' if h else ''
        if len(files) >= 5 or age >= 7: out += ' — ПОРА пакет за класом (lens-governance:tools/claude-code/templates/AUDIT_template.md)'
    p = pending(repo, auditf)
    if p: out += f' · ⚠ аудит є, правки чекають «так»: {len(p)} — {p[0][:60]}…'
    return out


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
        put('AUDIT.md', '**10.12.2026 · пакет без переліку**', 'аудит усього')
        say(files() == [], 'запис без переліку → як раніше, з усіх')
        def both(msg):
            for f in ('A.md', 'B.md'): open(os.path.join(d, f), 'a').write(msg + '\n')
            g('commit', '-qam', msg)
        both('нове правило A і число B. Аудит: клас 0'); say(files() == ['A.md', 'B.md'], '24.12 дірка 3: «клас 0» без назв у мішаному коміті → борг лишається')
        put('AUDIT.md', '**11.12.2026 · пакет**', 'з'); both('мішаний\n\nаудит: клас 0 — `B.md`'); say(files() == ['A.md'], '24.12 дірка 3: «клас 0 — `B.md`» → гасне лише B')
        put('AUDIT.md', '**12.12.2026 · пакет**', 'з'); at = git(d, 'rev-parse', '--short', 'HEAD').strip()
        put('A.md', 'поки аудит ішов', 'правка під час аудиту'); put('AUDIT.md', f'**13.12.2026 · судили на `{at}` · `A.md`**', 'запис'); say(files() == ['A.md'], '24.12 дірка 6: правка між запуском аудиту й записом → борг')
        open(os.path.join(d, 'AUDIT.md'), 'a').write(f'**14.12.2026 · судили на `{git(d, "rev-parse", "HEAD").strip()}` · `A.md` · `B.md`**\n'); both('пакет\n\nза аудитом'); say(files() == [], '24.12: «за аудитом» із записом, що називає файли, тим самим комітом → не борг')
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
        r = debt(a[1], a[2], a[3:]); r and print('\n'.join(r)); sys.exit(0)
    if a[:1] == ['rules'] and len(a) == 2: print('\n'.join(rules(a[1]))); sys.exit(0)
    if a[:1] == ['line'] and len(a) == 3: print(line(a[1], a[2])); sys.exit(0)
    if a[:1] == ['pending'] and len(a) == 3: p = pending(a[1], a[2]); p and print('\n'.join(p)); sys.exit(0)
    if a[:1] == ['hint'] and len(a) >= 3:
        h = hint(a[1], a[2:]); h and print(h); sys.exit(0)
    print(__doc__, file=sys.stderr if a else sys.stdout); sys.exit(2 if a else 0)   # невідома команда — збій, а не довідка в рядку env_check
