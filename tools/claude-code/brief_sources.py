#!/usr/bin/env python3
# живе доки: прийняте з рецензій моделей (reviews/) переходить у брифи руками агента, а Konst брифи не читає.
# Сторож повноти брифу — EXAM-2 кроки 14 і 18 (`archive/summaries/Lens_gov/Lens_kernel_BRIEF_EXAM-2_closed.md` §5). Слово Konst (EquipLens S82 ≈ 17:00): «брифи не читаю —
#   розраховую, що там усе»; S83 ≈ 23:00: «обов'язково дороби сторожа повноти брифів — ми кожної сесії щось дописуємо в бриф».
# Що звіряє (детерміновано, $0, без моделі — рецензія Sol-К №5):
#   (а) бриф → звіт: шапка брифу (текст до першого «## ») «джерела: … `reviews/<вид>/<файл>.md` … («<мітка> №N»)» — машина читає таблицю
#       ВИРОКИ звіту (заповнює агент, MODELS.md П2); кожне «прийнято» / «прийнято частково» №k має стояти в §3 «Рішення» або §5 «Кроки»
#       брифу з міткою звіту («Sol 3» · «Sol-К №1 · №4» · «Sol №1–№3»); нема → ✗ з текстом знахідки. Згадка лише в шапці чи §0 не рахується:
#       прийняте мусить стати рішенням або кроком (Sol-К №1). Бриф без §3 / §5 (стара форма) — звіряється все тіло після шапки.
#       Мітка — «…» перед «№N» у тому ж пункті шапки; нема — «Sol». Два джерела з однаковою міткою → ⚠: «Sol №5» неоднозначне (Sol-К №4).
#   (б) звіт → нікуди: звіт `reviews/*/*.md` із прийнятими знахідками, ім'я якого не стоїть у жодному .md поза `reviews/` → ⚠ (прийняте
#       могло загубитися; замір 15.12: EquipLens `…ф3-1д-повернення-квадрат-коло.md` — 4 прийняті, згадок 0).
#   Таблиці вироків нема чи вирок «☐» → ⓘ «не звірено» (старий формат звіту — не тривога).
# Світ (15.12.2026): трасування вимог у CI — jamb (jamb.readthedocs.io «CI/CD Integration»), spec-check (github.com/TradeMe/spec-check):
#   кожен ID вимоги має слід, інакше перевірка червоніє. Беремо: різницю множин «прийняті − згадані» і ✗. Не беремо: окремий інструмент і
#   файл матриці — джерело ID у нас уже є (таблиця ВИРОКИ звіту), друга копія розійдеться.
# Чого не бачить (межа): чи суть знахідки передано правильно — лише що її номер став рішенням або кроком; слова Konst — konst_words.py;
#   аудит Sonnet у чаті (без файла в reviews/) — поза сторожем. Число після мітки, що не номер знахідки («Sol 5 зауважень»), зарахується.
# Де працює: handoff_check (9б) на ревізії · гачок brief-guard після коміту брифу чи звіту.
# Запуск:  python3 tools/claude-code/brief_sources.py check [<репо>…]   ·   brief <файл брифу>   ·   selftest (зуб — BS_INJECT=blind)
# Вихід: 0 — ✗ нема · 1 — є ✗ · 2 — виклик неправильний.
import glob, os, re, subprocess, sys, tempfile

BRIEF = re.compile(r'(^|/)briefs/[^/]+\.md$|_brief\.md$|BRIEF[^/]*\.md$')
REV = re.compile(r'`?((?:[\w-]+:)?reviews/[^`\s;)]+?\.md)`?')
ACC = re.compile(r'прийнят', re.I)


def git(repo, *a):
    r = subprocess.run(['git', '-C', repo, *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ''


def live_brief(rel):
    return bool(BRIEF.search(rel)) and not rel.startswith('archive/') and '/archive/' not in rel and 'templates/' not in rel and 'session_summary' not in rel


def verdicts(text):
    """→ {№: (вирок, зауваження)} з таблиці ВИРОКИ звіту; None — таблиці нема."""
    i = text.find('ВИРОКИ')
    if i < 0: return None
    finds = {int(m.group(1)): m.group(2).strip() for m in re.finditer(r'^\|\s*(\d+)\s*\|[^|\n]*\|([^|\n]*)\|', text[:i], re.M)}
    return {int(m.group(1)): (m.group(2).strip(), finds.get(int(m.group(1)), '')) for m in re.finditer(r'^\|\s*(\d+)\s*\|([^|\n]*)\|', text[i:], re.M)}


def accepted(v):
    return sorted(n for n, (w, _) in v.items() if ACC.search(w) and '☐' not in w)


def sources(text):
    """→ [(шлях, мітка)] зі шапки брифу (до першого «## »)."""
    head = text.split('\n## ', 1)[0]
    out = []
    for part in re.split(r';|\n', head):
        for m in REV.finditer(part):
            al = re.search(r'«([^«»]{1,24}?)\s*№\s*N»', part[m.end():])
            out.append((m.group(1), al.group(1).strip() if al else 'Sol'))
    return list(dict.fromkeys(out))


def body(text):
    """Текст, де прийняте має стати рішенням чи кроком: §3 + §5; нема їх — усе після шапки."""
    secs = re.split(r'(?m)^## ', text)
    keep = [s for s in secs[1:] if re.match(r'§\s*[35]\b', s)]
    return '\n'.join(keep) if keep else '\n'.join(secs[1:])


def cited(text, alias):
    if os.environ.get('BS_INJECT') == 'blind': return set()   # зуб: сліпа звірка — selftest червоніє
    got = set()
    for m in re.finditer(r'(?<![\w-])' + re.escape(alias) + r'(?![-\w])\s*((?:№?\s*\d+\s*(?:(?:·|,|і|та|–|-)\s*)?)+)', text):
        prev = None; rng = False
        for t in re.findall(r'\d+|[–-]', m.group(1)):
            if t in '–-': rng = prev is not None; continue
            n = int(t)
            got |= set(range(prev + 1, n + 1)) if rng and n > prev and n - prev < 30 else {n}
            prev, rng = n, False
    return got


def review_text(repo, rel):
    """Звіт з дерева; прибраний prune — з історії git (останній стан до видалення)."""
    if ':' in rel:
        r, rel = rel.split(':', 1)
        repo = os.path.join(os.path.dirname(os.path.abspath(repo)), r)
    p = os.path.join(repo, rel)
    if os.path.isfile(p): return open(p, encoding='utf-8', errors='replace').read()
    c = git(repo, 'log', '-1', '--format=%H', '--', rel).strip()
    return (git(repo, 'show', f'{c}^:{rel}') or None) if c else None


def check_brief(repo, rel):
    text = open(os.path.join(repo, rel), encoding='utf-8', errors='replace').read()
    srcs = sources(text); L = []
    if not srcs: return L
    al = [a for _, a in srcs]
    for a in sorted({a for a in al if al.count(a) > 1}):
        L.append(('⚠', f'бриф {rel}: {al.count(a)} звіти з однаковою міткою «{a}» — «{a} №N» неоднозначне; дай кожному свою мітку в шапці «джерела:» («{a}-К №N», Sol-К №4)'))
    b = body(text)
    for src, a in srcs:
        t = review_text(repo, src)
        if t is None: L.append(('ⓘ', f'бриф {rel}: джерело {src} не знайдено ні в дереві, ні в історії — не звірено')); continue
        v = verdicts(t)
        if v is None: L.append(('ⓘ', f'бриф {rel}: у {src} нема таблиці ВИРОКИ — не звірено')); continue
        todo = [n for n, (w, _) in v.items() if '☐' in w or not w]
        if todo: L.append(('ⓘ', f'бриф {rel}: у {src} вироки не заповнено (№{", ".join(map(str, todo))}) — не звірено'))
        got = cited(b, a)
        for n in accepted(v):
            if n not in got:
                L.append(('✗', f'бриф {rel}: прийняте «{a} №{n}» ({src.rsplit("/", 1)[-1][:50]}) не стоїть у §3 «Рішення» чи §5 «Кроки»: «{v[n][1][:110]}» '
                                f'→ рішення чи крок з адресою «{a} №{n}», або вирок у звіті «відхилено — чому»'))
    return L


def orphans(repo):
    revs = sorted(glob.glob(os.path.join(repo, 'reviews', '*', '*.md')))
    if not revs: return []
    blob = []; own = glob.glob(os.path.join(repo, '**', '*.md'), recursive=True); up = os.path.dirname(os.path.abspath(repo))
    # Звіт ядра з сесії продукту названо в самері продукту (її хід — там), а ядро про це не знало: ⚠ на справжньому сліді (Світло УЗ S30, 01.01.2027)
    if os.path.basename(os.path.abspath(repo)) == 'lens-governance':
        own += [p for d in ('sessions', 'docs', 'archive/summaries') for p in glob.glob(os.path.join(up, '*', d, '**', '*SUMMARY*.md'), recursive=True) + glob.glob(os.path.join(up, '*', d, '**', '*session_summary*.md'), recursive=True)]
    for p in own:
        if os.path.relpath(p, repo).replace(os.sep, '/').startswith('reviews/'): continue
        try: blob.append(open(p, encoding='utf-8', errors='replace').read())
        except OSError: pass
    blob = '\n'.join(blob); L = []
    for p in revs:
        v = verdicts(open(p, encoding='utf-8', errors='replace').read())
        acc = accepted(v) if v else []
        if acc and os.path.basename(p) not in blob:
            L.append(('⚠', f'звіт reviews/{os.path.relpath(p, os.path.join(repo, "reviews"))}: прийнято {len(acc)} (№{", ".join(map(str, acc))}), а звіт не названо ніде поза reviews/ '
                            f'→ у шапку «джерела:» брифу, куди пішли рішення (тоді (а) звірить кожне), або рядком у самері з комітом, що їх застосував'))
    return L


def check(repo='.'):
    repo = os.path.abspath(repo); L = []; nos = []
    for p in sorted(glob.glob(os.path.join(repo, '**', '*.md'), recursive=True)):
        rel = os.path.relpath(p, repo).replace(os.sep, '/')
        if live_brief(rel):
            L += check_brief(repo, rel)
            if not re.search(r'джерела\s*:', open(p, encoding='utf-8', errors='replace').read().split('\n## ', 1)[0]): nos.append(rel)
    if nos: L.append(('ⓘ', f'брифів без рядка «джерела:» у шапці — {len(nos)} (сторож їх не звіряє; новий бриф без нього не пропустить brief-guard): ' + ' · '.join(nos[:4]) + (' …' if len(nos) > 4 else '')))
    return L + orphans(repo)


def selftest():
    ok = []; c = lambda n, v: ok.append((n, bool(v)))
    d = tempfile.mkdtemp(); R = os.path.join(d, 'r'); os.makedirs(os.path.join(R, 'reviews', 'xreview')); os.makedirs(os.path.join(R, 'kernel'))
    W = lambda f, t: open(os.path.join(R, f), 'w', encoding='utf-8').write(t)
    rv = ('| № | серйозність | зауваження |\n|---|---|---|\n| 1 | high | ключ перевірки |\n| 2 | medium | дім звіту |\n| 3 | low | зайве |\n| 4 | low | діапазон |\n\n'
          'ВИРОКИ (заповнює агент):\n| № | прийнято / відхилено | чому |\n|---|---|---|\n| 1 | прийнято | так |\n| 2 | прийнято частково | так |\n| 3 | відхилено | ні |\n| 4 | прийнято | так |\n')
    for f in ('a', 'b', 'lost'): W(f'reviews/xreview/2026-12-15_{f}.md', rv)
    W('reviews/xreview/2026-12-15_old.md', '| 1 | x | y |\n')
    head = '# X\n> джерела: рецензія `reviews/xreview/2026-12-15_a.md` («Sol-К №N»); `reviews/xreview/2026-12-15_old.md`\n\n## §0 Коротко\nSol-К №2\n'
    W('kernel/Lens_X_brief.md', head + '## §3 Рішення\n- Р1 — ключ (Sol-К №1)\n## §5 Кроки\n| 1 | крок | Sol-К №2 · №4 |\n')
    subprocess.run(['git', '-C', R, 'init', '-q'])
    L = check(R)
    c('бриф цитує всі прийняті (№1 · №2 частково · №4) у §3/§5 → ✗ нема (зуб BS_INJECT=blind)', not [x for x in L if x[0] == '✗'])
    c('звіт без таблиці ВИРОКИ → ⓘ «не звірено», не ✗', any(x[0] == 'ⓘ' and 'old.md' in x[1] for x in L))
    c('звіт з прийнятими, ніде не названий → ⚠ сирота', any(x[0] == '⚠' and 'lost.md' in x[1] for x in L))
    c('звіт, названий у брифі, — не сирота', not any('_a.md: прийнято' in x[1] for x in L))
    W('kernel/Lens_X_brief.md', head + '## §3 Рішення\n- Р1 — ключ (Sol-К №1)\n## §5 Кроки\n| 1 | крок | Sol-К №4 |\n')
    L = check(R)
    c('прийняте №2 лише в §0, не в §3/§5 → ✗ з текстом знахідки (Sol-К №1)', any(x[0] == '✗' and '№2' in x[1] and 'дім звіту' in x[1] for x in L))
    c('відхилене №3 не вимагається', not any('№3' in x[1] and x[0] == '✗' for x in L))
    W('kernel/Lens_X_brief.md', head + '## §3 Рішення\n- Р1 (Sol-К №1–№2)\n## §5 Кроки\n| 1 | Sol-К 4 |\n')
    c('діапазон «№1–№2» і число без «№» рахуються', not [x for x in check(R) if x[0] == '✗'])
    W('kernel/Lens_Y_brief.md', '# Y\n> джерела: `reviews/xreview/2026-12-15_a.md`; `reviews/xreview/2026-12-15_b.md`\n\n## §3 Рішення\nSol 1, 2, 4\n')
    c('два звіти з однаковою міткою «Sol» → ⚠ неоднозначне (Sol-К №4)', any(x[0] == '⚠' and 'однаковою міткою' in x[1] for x in check(R)))
    c('мітка «Sol» не зараховує «Sol-К №…» (межа слова)', cited('Sol-К №1', 'Sol') == set())
    os.remove(os.path.join(R, 'kernel/Lens_Y_brief.md'))
    W('kernel/Lens_Z_brief.md', '# Z\n> джерела: `reviews/xreview/2026-12-15_gone.md`\n\n## §3 Рішення\nSol 1\n')
    W('reviews/xreview/2026-12-15_gone.md', rv)
    G = lambda *a: subprocess.run(['git', '-C', R, '-c', 'user.email=t@t', '-c', 'user.name=t', *a], capture_output=True)
    G('add', '-A'); G('commit', '-qm', 'a'); G('rm', '-q', 'reviews/xreview/2026-12-15_gone.md'); G('commit', '-qm', 'prune')
    c('звіт прибрано prune — читається з історії git, пропуски №2 · №4 видно', sum(1 for x in check(R) if x[0] == '✗' and 'Z_brief' in x[1]) == 2)
    c('бриф без «джерела:» → ⓘ лічильник (💡 S83)', any(x[0] == 'ⓘ' and 'без рядка «джерела:»' in x[1] for x in check(R)) is False and (W('kernel/Lens_N_brief.md', '# N\n## §3 Рішення\n') or True) and any('без рядка «джерела:»' in x[1] for x in check(R)))
    c('archive/ і шаблони — не живі брифи', not live_brief('archive/a_brief.md') and not live_brief('tools/claude-code/templates/BRIEF_template.md'))
    K = os.path.join(d, 'lens-governance'); os.makedirs(os.path.join(K, 'reviews/xreview')); os.makedirs(os.path.join(d, 'Prod/docs/summary'))
    for f in ('named', 'lone'): open(os.path.join(K, f'reviews/xreview/2027-01-01_{f}.md'), 'w', encoding='utf-8').write(rv)
    open(os.path.join(d, 'Prod/docs/summary/P_SUMMARY_0101.md'), 'w', encoding='utf-8').write('| 4 | `lens-governance:reviews/xreview/2027-01-01_named.md` |\n')
    o = ' '.join(x[1] for x in orphans(K)); c('звіт ядра, названий у самері продукту поруч, — не сирота; неназваний — сирота', '_lone.md' in o and '_named.md' not in o)
    subprocess.run(['rm', '-rf', d])
    for n, v in ok: print(('✓ ' if v else '✗ ') + n)
    bad = sum(1 for _, v in ok if not v); print(f'─── brief_sources selftest: {len(ok) - bad}/{len(ok)} ───'); return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]; cmd = a[0] if a else ''
    if cmd == 'selftest': sys.exit(selftest())
    if cmd in ('check', 'brief'):
        if cmd == 'brief':
            if len(a) < 2: print('brief <файл брифу>'); sys.exit(2)
            f = os.path.abspath(a[1]); top = git(os.path.dirname(f), 'rev-parse', '--show-toplevel').strip() or os.path.dirname(f)
            L = check_brief(top, os.path.relpath(f, top))
        else:
            L = [x for r in (a[1:] or ['.']) for x in check(r)]
        for s, m in L: print(f'{s} {m}')
        if not L: print('✓ брифи ⟂ джерела: прийняте з рецензій стоїть у рішеннях і кроках, сиріт нема')
        sys.exit(1 if any(s == '✗' for s, _ in L) else 0)
    print('brief_sources.py check [<репо>…] | brief <файл> | selftest'); sys.exit(2)
