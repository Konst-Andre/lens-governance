#!/usr/bin/env python3
# живе доки: живий реєстр kernel/Lens_fx_candidates.md (рядок «стан:» у кандидатів)
"""fx_state — стан кандидатів реєстру зовнішніх ефектів ⟂ продукти (💡 EquipLens S57, «приймаю з підсиленням» Konst 03.12.2026).

Питання Konst S57: «за яким правилом дивимось у FX Candidates, коли кандидати переносяться в домівки?» — правило є (§ «Правило відбору»: чотири ворота),
але реєстр не знав, хто кандидата вже взяв: Glisse (FX-8) жив у примірці EquipLens, а в реєстрі — лише 🔴/🟡.

Що перевіряє:
  ✗  рядок «стан:» веде на `Репо:шлях`, якого нема (репо склоноване поруч з ядром);
  ✗  стан «📗 кукбук A<N>», а рецепта A<N> нема в `kernel/cookbook/Lens_cookbook_INDEX.md`;
  ⚠  продукт поруч посилається на FX-<N> у коді чи примірці (src/ · */shots/ · tools/), а в реєстрі в цього FX нема стану з цим репо — реєстр відстає;
  ⚠  усі чотири ворота ✓, а стан ще не «кукбук» — пора переносити (правило відбору виконано).
Формат рядка (у записі кандидата, будь-де після заголовка):
  - **стан:** 🧪 примірка `EquipLens:lens/shots/DES-1_head/fit_head.js` (ряд «Кант») · ворота 1✓ 2✓ 3☐ 4☐
  стани: 🧪 примірка · 🔧 білд · ✅ пристрій (обидві теми) · 📗 кукбук A<N> · 🔴 відкинуто.  Ворота — з «Правила відбору» (1 механіка · 2 vanilla · 3 вартість кадру · 4 device обидві теми).

Запуск: python3 tools/claude-code/fx_state.py [<корінь ядра>] [--inject] [--quiet]
  --inject — зуб: ті самі продукти, але з реєстру вирізано всі рядки «стан:» → мусить дати ⚠ «реєстр відстає» (ЗЛОВИВ), інакше «НЕ ЗЛОВИВ» і exit 1.
  selftest — синтетичні реєстр і продукт у тимчасовій теці.
"""
import os, re, sys, tempfile

REG = 'kernel/Lens_fx_candidates.md'
IDX = 'kernel/cookbook/Lens_cookbook_INDEX.md'
HEAD = re.compile(r'^#{2,3} (FX-\d+[a-z]?)\b', re.M)
STATE = re.compile(r'^\s*-\s*\*\*стан:\*\*(.*)$', re.M)
REF = re.compile(r'`([A-Za-z][\w-]*):([^`\s]+)`')
GATES = re.compile(r'ворота\s+1([✓☐])\s*2([✓☐])\s*3([✓☐])\s*4([✓☐])')
FXREF = re.compile(r'\bFX-(\d+[a-g]?)\b')
SCAN_DIRS = ('src', 'tools')
SCAN_EXT = ('.js', '.css', '.html', '.py', '.md', '.json', '.sh')


def entries(text):
    """{FX-id: [рядки стану]} — запис триває до наступного заголовка FX чи ## розділу."""
    out, marks = {}, [(m.start(), m.group(1)) for m in HEAD.finditer(text)]
    for i, (pos, fx) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(text)
        nxt = re.search(r'^## (?!FX-)', text[pos + 1:end], re.M)
        body = text[pos:pos + 1 + nxt.start()] if nxt else text[pos:end]
        out.setdefault(fx, []).extend(m.group(1).strip() for m in STATE.finditer(body))
    return out


def products(root):
    """Репо поруч з ядром, що мають CLAUDE.md (крім самого ядра)."""
    par = os.path.dirname(os.path.abspath(root))
    me = os.path.basename(os.path.abspath(root))
    return {d: os.path.join(par, d) for d in sorted(os.listdir(par))
            if d != me and os.path.isfile(os.path.join(par, d, 'CLAUDE.md'))}


def refs_in(repo):
    """{FX-id: {шлях: …}} — посилання FX-<N> у коді й примірках продукту."""
    hits = {}
    roots = [os.path.join(repo, d) for d in SCAN_DIRS]
    for top in os.listdir(repo):   # <документація>/shots/ — тека примірок (SHOTS.md)
        sh = os.path.join(repo, top, 'shots')
        if os.path.isdir(sh): roots.append(sh)
    for r in roots:
        for dp, dn, fn in os.walk(r):
            dn[:] = [d for d in dn if d not in ('node_modules', '.git')]
            for f in fn:
                if not f.endswith(SCAN_EXT): continue
                p = os.path.join(dp, f)
                try: t = open(p, encoding='utf-8', errors='ignore').read()
                except OSError: continue
                for m in FXREF.finditer(t):
                    hits.setdefault('FX-' + m.group(1), set()).add(os.path.relpath(p, repo))
    return hits


def check(root, text, cookbook, prods):
    bad, warn, info = [], [], []
    E = entries(text)
    for fx, st in E.items():
        for s in st:
            for repo, path in REF.findall(s):
                if repo in prods and not os.path.exists(os.path.join(prods[repo], path)):
                    bad.append(f'✗ {fx}: стан веде на `{repo}:{path}` — файла нема')
                elif repo not in prods and repo != 'lens-governance':
                    info.append(f'ⓘ {fx}: `{repo}:…` не звірено (репо нема поруч)')
            a = re.search(r'кукбук\s+(A\d+)', s)
            if a and not re.search(r'\b' + a.group(1) + r'\b', cookbook):
                bad.append(f'✗ {fx}: стан «кукбук {a.group(1)}», а в мапі кукбуку {a.group(1)} нема')
            g = GATES.search(s)
            if g and all(x == '✓' for x in g.groups()) and 'кукбук' not in s and '🔴' not in s:
                warn.append(f'⚠ {fx}: усі чотири ворота ✓ — пора в кукбук (правило відбору виконано), стан ще «{s[:40]}…»')
    for name, repo in prods.items():
        for fx, where in sorted(refs_in(repo).items()):
            base = fx if fx in E else re.sub(r'[a-g]$', '', fx)
            if base not in E:
                warn.append(f'⚠ {name} посилається на {fx} ({sorted(where)[0]}), а в реєстрі такого запису нема')
                continue
            if not any(name in s for s in E.get(fx, []) + (E.get(base, []) if base != fx else [])):
                warn.append(f'⚠ реєстр відстає: {name} бере {fx} ({", ".join(sorted(where)[:2])}), а стану «{name}» у записі нема — допиши рядок «- **стан:** …»')
    return bad, warn, info


def run(root, inject=False, quiet=False):
    text = open(os.path.join(root, REG), encoding='utf-8').read()
    cook = open(os.path.join(root, IDX), encoding='utf-8').read() if os.path.exists(os.path.join(root, IDX)) else ''
    prods = products(root)
    if inject:
        b, w, _ = check(root, STATE.sub('', text), cook, prods)
        lag = [x for x in w if 'реєстр відстає' in x]
        b0, w0, _ = check(root, text, cook, prods)
        ok = bool(lag) and not [x for x in w0 if 'реєстр відстає' in x]
        print(f'fx_state зуб: без рядків «стан:» → {len(lag)} ⚠ «реєстр відстає»' + (' — ЗЛОВИВ' if ok else ' — НЕ ЗЛОВИВ (або чистий прогін уже ⚠)'))
        return 0 if ok else 1
    b, w, i = check(root, text, cook, prods)
    if not quiet:
        for x in b + w + i: print(x)
    n = sum(len(v) for v in entries(text).values())
    print(f'fx_state: кандидатів {len(entries(text))} · рядків стану {n} · продуктів поруч {len(prods)} ({", ".join(prods) or "—"}) · ✗ {len(b)} · ⚠ {len(w)}')
    return 1 if b else 0


def selftest():
    with tempfile.TemporaryDirectory() as d:
        core = os.path.join(d, 'lens-governance'); prod = os.path.join(d, 'Demo')
        os.makedirs(os.path.join(core, 'kernel/cookbook')); os.makedirs(os.path.join(prod, 'src')); os.makedirs(os.path.join(prod, 'docs/shots/X'))
        open(os.path.join(prod, 'CLAUDE.md'), 'w').write('x')
        open(os.path.join(prod, 'docs/shots/X/fit.js'), 'w').write('// обідок — FX-8 (Glisse)\n')
        open(os.path.join(core, IDX), 'w').write('| A12 | рецепт |\n')
        reg = ('## FX-8 · Glisse\n- **вердикт:** 🟡\n- **стан:** 🧪 примірка `Demo:docs/shots/X/fit.js` · ворота 1✓ 2✓ 3☐ 4☐\n\n'
               '## FX-9 · Інше\n- **стан:** 📗 кукбук A99 · ворота 1✓ 2✓ 3✓ 4✓\n\n## FX-10 · Готове\n- **стан:** ✅ пристрій · ворота 1✓ 2✓ 3✓ 4✓\n\n## §Н · Нерозібрані\n')
        open(os.path.join(core, REG), 'w').write(reg)
        cook = open(os.path.join(core, IDX)).read(); P = products(core)
        cases = []
        b, w, _ = check(core, reg, cook, P)
        cases.append(('чистий FX-8 зі станом → без «відстає»', not [x for x in w if 'відстає' in x]))
        cases.append(('кукбук A99 без рецепта → ✗', any('A99' in x for x in b)))
        cases.append(('усі ворота ✓ без кукбуку → ⚠ «пора»', any('FX-10' in x and 'пора' in x for x in w)))
        b2, w2, _ = check(core, STATE.sub('', reg), cook, P)
        cases.append(('без стану FX-8 → ⚠ «реєстр відстає»', any('відстає' in x and 'FX-8' in x for x in w2)))
        reg3 = reg.replace('fit.js` ·', 'gone.js` ·')
        b3, _, _ = check(core, reg3, cook, P)
        cases.append(('мертвий Репо:шлях → ✗', any('gone.js' in x for x in b3)))
        open(os.path.join(prod, 'src/a.js'), 'w').write('// FX-42\n')
        _, w4, _ = check(core, reg, cook, P)
        cases.append(('посилання на неіснуючий FX-42 → ⚠', any('FX-42' in x for x in w4)))
        for name, ok in cases: print(('✓ ' if ok else '✗ ') + name)
        k = sum(ok for _, ok in cases); print(f'─── fx_state selftest: {k}/{len(cases)} ───'); return 0 if k == len(cases) else 1


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['selftest']: sys.exit(selftest())
    root = next((x for x in a if not x.startswith('--')), '.')
    sys.exit(run(root, inject='--inject' in a, quiet='--quiet' in a))
