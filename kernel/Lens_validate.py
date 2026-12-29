#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lens_validate.py — єдиний гейт-скрипт сімейства Lens.
живе доки: назавжди (вічне, wsd 1.8)
KERNEL v2 · 31.07.2026

ДВА РЕЖИМИ:

  python3 Lens_validate.py --gov [тека]
      Перевірка governance-шару. Дешева, без залежностей.
      G1 «живе доки» у шапці кожного .md
      G2 збіг штампів KERNEL між файлами ядра
      G3 покриття індексом: кожен .md названий у Lens_INDEX.md
      G4 посилання 14.x з усіх файлів правил (RULE_FILES) резолвляться у Work_Standard_HISTORY.md
      G5 вік буферів: непорожній *_delta_running.md → нагадування про стелю 2-3 сесії
      G6 обсяг — переїхав у tools/claude-code/doc_health.py (DOC-1, 10.10.2026): мірки під Claude Code, лише ⚠ (рядок «документи» в env_check)
      G7 мертвий буфер: «Куди канонити/мерджити» вказує на неіснуючий файл
         АБО цільовий A-запис уже стоїть у томі Cookbook
      G8 сирота-посилання: `Ім'я.md` у канон-файлі, а файлу в теці немає
         + шлях від кореня `тека/Ім'я.md` не існує → ✗ · `Репо:шлях` — лише з --repo
         ІМ'Я=тека (локальний корінь, мережі немає); кореня не дано → ⓘ (REPO_LAYOUT §1 · §3)
      G9 дубль A-номера між томами Cookbook
      G10 перепис самері: >2 на продукт → друкує список найстаріших на архів
      G11 цілісність буфера: (a) оголошене «ЛОТОК: N» ≠ фактичне число записів
         (b) дубль номера запису → слід колізії паралельних сесій (14.29)
      G12 файл-міст: оголошена структура тек ⟂ фактичне дерево archive/
      G13 нумерація секцій усередині файлу: (a) дубль §N → ✗
         (b) діра в послідовності → ⚠ (c) секції не по зростанню → ⚠
         Для дубля додатково називає, ХТО на нього посилається ззовні
      G16 правило без детектора (К2) і без маркера K2:n/a · детектор = мітка
         `**Детектор…**` на початку рядка, не підрядок у тексті (Ф-26, G-R)
      G19 спрацювання правил: правило з нулем згадок у самері й без сліду
         народження — кандидат на виселення (К4-1). Живі самері лежать у
         Project, не в репо — тому тека з ними додається: --gov . --live <тека>
      G21 номер правила з тілом визначений рівно в одному файлі RULE_FILES → інакше ✗
         (розпил wsd, IDX-7: перенос без вирізання дає дубль, якого не бачить ніхто)
         Маршрутна заглушка (G16 · G21) — за структурою, не за словом (Ф-25): тіло до h1 —
         лише цитати, одна з них `> **ROUTING →`. Заглушка ≥ 400 B → ⚠ «виключено як маршрут»
      G22 (з --live) живе самері (у теці --live, не в archive/summaries/) без code block у розділі
         «стартове повідомлення» → ✗ (wsd 1.3 К2; G-J віддало §6 blockquote-ом — не копіюється)
      G23 канон-файл kernel/**/*.md без тригера читання в шапці (перші 12 рядків:
         «читається…» або «AUTO-READ») → ✗ на файл (К6-1: файл вмикається механізмом, не пам'яттю)
      G24 дубль базового імені в живому дереві (поза archive/) → ✗; дублі в archive/ — ⓘ,
         історія не правиться (REPO_LAYOUT §1, детектор Ф1)
      G25 продуктове в ядрі (Р-4′, G-Z): реєстр продуктів — Lens_INDEX §5 «Реєстр продуктів»
         (продукт → репо → теки → префікси). Файл у теці продукту або з його префіксом — не ядро:
         гейти ядра його не судять (G1 G3 G5 G6 G7 G10 G11 G13), згадка в ядрі → ⓘ (G8),
         тека archive/ лише з продуктовим → ⓘ (G12); сам факт «ще лежить у ядрі» → ⚠ на продукт
         (мета — 0; рішення переїзду — Lens_REPO_LAYOUT §4-б). Гейт продукту — у його репо.
         G3 · G6 не судять archive/ (G3-1: архів не читається, §8) · G3 не вимагає README.md (Р-7)
      --repo ІМ'Я=тека (повторюваний) — сусідній локальний корінь для `Репо:шлях` у G8

  python3 Lens_validate.py --product <корінь репо продукту> [--live <тека>]
      Гейт продукту (Р-9, G-Z 7-б): той самий скрипт ядра на корені репо продукту. Оголошення —
      lens/<Продукт>_INDEX.md (шляхи від кореня репо; маска `v*` — живий = найбільший номер).
      G24 дубль імені поза archive/ · G1 «живе доки» у .md поза archive/ · G3 lens/ sessions/ tools/
      ⟂ індекс в обидва боки (неоголошений файл ✗ · оголошений без файлу ✗, у --live — ⚠ транспорт ·
      маска без файлу ✗) · G10 sessions/: стеля 2, кожне самері оголошене · G14 черга: одна,
      існує, стеля — відкриті пункти й вік (Q_MAX · Q_AGE, CQ-1; байти — лише ⓘ)

  python3 Lens_validate.py --html <file.html>
      Перед-видачні гейти білда (wsd Кластер 3 / 10).
      H1 node --check по кожному inline <script> без src
      H2 баланс тегів div/span/button/a/svg/style/script
      H3 A69 dark-твін-паритет: кожне [data-theme="dark"] правило має
         близнюк у @media(prefers-color-scheme:dark)
      H4 порожні класи-гачки та голі імена без префікса (звіт, не помилка)

Код повернення: 0 — усе зелене; 1 — є ✗.

ПРИНЦИП (wsd К2): детектор мусить бути ПРАВИЛЬНИМ. Хибний ✗ шкідливіший за
відсутній детектор. Тому все, що не можна довести регексом однозначно,
рапортується як «⚠ подивись», а не «✗».
"""

import sys, os, re, glob, subprocess, tempfile

KERNEL_FILES = [
    'Lens_INDEX.md', 'Lens_PROFILE.md', 'Work_Standard.md',
    'Lens_governance_protocol.md', 'Lens_verdict_protocol.md', 'Lens_patch_check_protocol.md',
    'Work_Standard_HISTORY.md', 'Lens_NEWPROJECT_bootstrap.md',
    'Lens_cookbook_INDEX.md',
    'Lens_iOS_cookbook_1_platform.md', 'Lens_iOS_cookbook_2_navigation.md',
    'Lens_iOS_cookbook_3_material.md', 'Lens_iOS_cookbook_4_components.md',
    'Lens_iOS_cookbook_5_motion.md', 'Lens_bot_cookbook_6_telegram_workers.md', 'Lens_ARCHIVE_INDEX.md',
]
SIGNAL_KB, RED_KB = 120, 200
LIVE_DIRS = []          # теки живих самері (Project) для G19 — --live
REPO_ROOTS = {}         # ІМ'Я → локальна тека чужого репо для G8 (`Репо:шлях`) — --repo; мережі немає (REPO_LAYOUT §3)
SELF_REPO = 'lens-governance'
# Файли правил — ОГОЛОШЕННЯ, не здогад (wsd 1.10). Новий дім правил = рядок тут
# + рядок у Lens_INDEX. Читають G4 · G16 · G19 · G21. Мітка — у виводі G19/G21.
RULE_FILES = {'Work_Standard.md': 'wsd', 'Lens_governance_protocol.md': 'gov', 'Lens_PROFILE.md': 'prof', 'Lens_verdict_protocol.md': 'verd', 'Lens_patch_check_protocol.md': 'chk'}


def route_body(part):
    """Фрагмент номера без хвоста файлу: зріз на першому h1 (`# …`) — інакше останнє правило
    файлу тягне за собою розділ «# Історія…» і заглушка виглядає тілом (wsd 12.19, G-Q)."""
    return re.split(r'\n(?=# )', part)[0]


def is_route(part):
    """Ф-25: маршрутна заглушка — структурно. Після заголовка кожен непорожній рядок
    (крім `-----`) — цитата, і хоч одна — `> **ROUTING →`. Слово ROUTING у тілі правила
    (заголовок gov 12.11, приклад у тексті) заглушкою його НЕ робить."""
    ls = [l for l in route_body(part).splitlines()[1:] if l.strip() and not re.fullmatch(r'-{3,}', l.strip())]
    return bool(ls) and all(l.startswith('>') for l in ls) and any(re.match(r'>\s*\*\*ROUTING\s*→', l) for l in ls)

ok_n = warn_n = fail_n = 0


def ok(m):
    global ok_n; ok_n += 1; print(f'  ✓ {m}')


def warn(m):
    global warn_n; warn_n += 1; print(f'  ⚠ {m}')


def fail(m):
    global fail_n; fail_n += 1; print(f'  ✗ {m}')


# ─────────────────────────────── GOVERNANCE ───────────────────────────────

_FMAP = {}


def R(root, name):
    """Шлях за базовим іменем. Пласка тека і тека з підтеками — однаково."""
    return _FMAP.get(name, os.path.join(root, name))


def _products(idx_text):
    """Реєстр продуктів з Lens_INDEX §5 (Р-4′): {продукт: (репо, {теки}, (префікси,))}.
    Оголошення, не здогад (wsd 1.10): продукт без рядка — для гейта ядра ядровий."""
    reg = {}
    m = re.search(r'^###\s*Реєстр продуктів.*?$(.*?)(?=^#|\Z)', idx_text, re.M | re.S)
    if not m:
        return reg
    for l in m.group(1).splitlines():
        if not l.lstrip().startswith('|'):
            continue
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if len(c) < 4 or set(c[0]) <= set('-: ') or c[0] == 'продукт':
            continue
        name = re.sub(r'\*\([^)]*\)\*|[*`]', '', c[0]).strip()
        repo = (re.findall(r'`([^`]+)`', c[1]) or [''])[0]
        reg[name] = (repo, set(re.findall(r'`([^`]+)`', c[2])),
                     tuple(re.findall(r'`([^`]+)`', c[3])))
    return reg


def _prod_of(rel, reg):
    """Продукт файлу за шляхом (products/<тека>/ · archive/*/<тека>/) або префіксом імені."""
    parts = rel.replace('\\', '/').split('/')
    base = parts[-1]
    for name, (_, dirs, pref) in reg.items():
        if parts[0] in ('products', 'archive') and any(x in dirs for x in parts[1:-1]):
            return name
        if pref and base.startswith(pref):
            return name
    return None


def _in_archive(root, name):
    return R(root, name).replace('\\', '/').startswith(os.path.join(root, 'archive').replace('\\', '/') + '/')


def _in_reviews(root, name):
    """reviews/ — звіти моделей (review_store.py): їхній індекс — reviews/INDEX.md, не Lens_INDEX (XMODEL-1, S74 12.12.2026)."""
    p = R(root, name).replace('\\', '/')
    return p.startswith(os.path.join(root, 'reviews').replace('\\', '/') + '/') and name in open(os.path.join(root, 'reviews', 'INDEX.md'), encoding='utf-8').read()


# Ім'я, яке задає платформа, а не ми: навичка Claude Code — завжди `<тека>/SKILL.md` (code.claude.com/docs/en/skills, 14.12.2026);
# дубль тут — форма, не неоднозначність (посилання на навичку — завжди з текою). EquipLens S79: друга навичка ядра `external-review`.
PLATFORM_NAMES = {'SKILL.md'}


def _dup_scan(root):
    seen = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in ('.git', 'node_modules', '__pycache__')]
        for fn in fns:
            if fn.endswith(('.md', '.py', '.js')) and fn not in PLATFORM_NAMES:
                seen.setdefault(fn, []).append(os.path.relpath(dp, root))
    return {n: ps for n, ps in seen.items() if len(ps) > 1}


def gov(root):
    print(f'\n=== GOVERNANCE-ГЕЙТИ · {os.path.abspath(root)} ===')
    # Рекурсивний обхід (сесія F). Репо має підтеки kernel/wsd · kernel/cookbook ·
    # kernel/modules, Project після Sync — пласка тека. Гейти мусять давати ОДНАКОВИЙ
    # результат на обох, інакше «зелено в Project / червоно в репо» стає нормою.
    # Ключ усюди — БАЗОВЕ ІМ'Я: канон-посилання пишуться іменем, не шляхом.
    global _FMAP
    _FMAP = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in ('.git', 'node_modules', '__pycache__')]
        for fn in fns:
            _FMAP.setdefault(fn, os.path.join(dp, fn))
    # ── G24 — дубль імені (детектор Ф1, REPO_LAYOUT §1) ──
    # Був безномерним рядком до G1 і валив ✗ на archive/, якого не правлять (gov 12.12, межа):
    # ✗, який не закрити, привчає ігнорувати червоне. Живе дерево → ✗; archive/ → ⓘ.
    print('\n[G24] дубль імені в живому дереві (поза archive/)')
    live_d, arch_d = {}, {}
    for n, ps in _dup_scan(root).items():
        lp = [x for x in ps if not x.replace('\\', '/').split('/')[0] == 'archive']
        (live_d if len(lp) > 1 else arch_d)[n] = ps
    for n, ps in sorted(live_d.items()):
        fail(f'`{n}` лежить у {len(ps)} теках ({", ".join(ps)}) — '
             f'посилання за іменем стає неоднозначним')
    if arch_d:
        print(f'  ⓘ дублі лише в archive/ ({len(arch_d)}): {" ".join(sorted(arch_d))} — історія, не правиться')
    if not live_d:
        ok('дублів імен у живому дереві немає')
    mds = sorted(n for n in _FMAP if n.endswith('.md'))
    if not mds:
        fail('жодного .md не знайдено — не та тека?'); return

    # ── G25 — продуктове в ядрі (Р-4′, G-Z) ──
    # Гейт перевіряє лише свій репо. Продукт упізнається реєстром (Lens_INDEX §5), не здогадом:
    # без рядка реєстру файл лишається ядровим — і гейт ядра далі судить його як ядро.
    print('\n[G25] продуктове в ядрі — реєстр Lens_INDEX §5 (Р-4′)')
    _ip = R(root, 'Lens_INDEX.md')
    PREG = _products(open(_ip, encoding='utf-8').read()) if os.path.exists(_ip) else {}
    if not PREG:
        warn('реєстру продуктів у Lens_INDEX §5 немає — продуктове судиться як ядро')
    here = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in ('.git', 'node_modules', '__pycache__')]
        for fn in fns:
            pr = _prod_of(os.path.relpath(os.path.join(dp, fn), root), PREG)
            if pr:
                here.setdefault(pr, []).append(fn)
    for pr in sorted(here):
        warn(f'{pr} — {len(here[pr])} файл(ів) ще в ядрі; дім — репо `{PREG[pr][0]}` '
             f'(мета — 0, Lens_REPO_LAYOUT §4-б); гейти ядра їх не судять')
    if PREG and not here:
        ok(f'продуктових файлів у ядрі немає ({len(PREG)} продуктів у реєстрі)')
    PROD = {n for fs in here.values() for n in fs}
    mds = [f for f in mds if f not in PROD]

    # G1 — «живе доки» у перших 5 рядках
    print('\n[G1] рядок «живе доки» у шапці')
    bad = []
    for f in mds:
        head = open(R(root, f), encoding='utf-8').read().split('\n')[:5]
        if not any('живе доки' in l for l in head):
            bad.append(f)
    if bad:
        for f in bad:
            fail(f'{f} — немає «живе доки» у перших 5 рядках (wsd 1.8)')
    else:
        ok(f'усі {len(mds)} .md мають «живе доки»')

    # G2 — штампи KERNEL
    print('\n[G2] збіг штампів KERNEL')
    stamps = {}
    for f in KERNEL_FILES:
        p = R(root, f)
        if not os.path.exists(p):
            warn(f'{f} — файла немає в цій теці (ядро неповне або ще не розпиляне)')
            continue
        head = open(p, encoding='utf-8').read().split('\n')[:6]
        m = next((re.search(r'KERNEL\s+(v\d+)', l) for l in head if 'KERNEL' in l), None)
        if m:
            stamps[f] = m.group(1)
        else:
            fail(f'{f} — немає штампа KERNEL vN у шапці')
    if stamps:
        vals = set(stamps.values())
        if len(vals) == 1:
            ok(f'усі файли ядра — {vals.pop()} ({len(stamps)} шт.)')
        else:
            fail(f'ЯДРО РОЗІЙШЛОСЬ: {stamps}')

    # G3 — покриття індексом
    print('\n[G3] покриття Lens_INDEX.md')
    idxp = R(root, 'Lens_INDEX.md')
    if not os.path.exists(idxp):
        fail('Lens_INDEX.md відсутній — маршрутизатора немає (wsd 1.1)')
    else:
        idx = open(idxp, encoding='utf-8').read()
        # G3-1: archive/ не судиться (архів не читається, §8; реєстр — ARCHIVE_INDEX) ·
        # README.md — роль теки за Р-7, у кожній теці, не канон-файл
        miss = [f for f in mds if f not in idx and f != 'Lens_INDEX.md'
                and f != 'README.md' and not _in_archive(root, f) and not _in_reviews(root, f)]
        summaries = [f for f in miss if 'session_summary' in f]
        rest = [f for f in miss if 'session_summary' not in f]
        if rest:
            for f in rest:
                fail(f'{f} — не названий в індексі (wsd 1.1, детектор К2)')
        else:
            ok('усі не-самері файли названі в індексі')
        if summaries:
            warn(f'самері поза індексом: {len(summaries)} шт. — очікувано, '
                 f'якщо їх ≤2 на продукт (wsd 1.8); зараз перевір вручну')

    # G4 — 14.x резолвляться (з G-J — з УСІХ файлів правил, не лише wsd)
    print('\n[G4] посилання 14.x з файлів правил → HISTORY')
    h = R(root, 'Work_Standard_HISTORY.md')
    srcs = [R(root, f) for f in RULE_FILES if os.path.exists(R(root, f))]
    if srcs and os.path.exists(h):
        refs = sorted(set(r for p in srcs for r in
                          re.findall(r'\b14\.\d+\b', open(p, encoding='utf-8').read())))
        ht = open(h, encoding='utf-8').read()
        dead = [r for r in refs if f'## {r} ' not in ht]
        if dead:
            fail(f'висячі посилання: {", ".join(dead)}')
        else:
            ok(f'усі {len(refs)} посилань резолвляться')
    else:
        warn('файли правил або HISTORY відсутні — гейт пропущено')

    # G5 — буфери
    print('\n[G5] буфери')
    for f in [x for x in mds if x.endswith('_delta_running.md')]:
        body = open(R(root, f), encoding='utf-8').read()
        # Службові заголовки («## ✅ Спорожнено…», «## 🟡 Відкриті кандидати»)
        # НЕ є записами. Без цього фільтра G5 роздував число і розходився з G11,
        # який рахує ті самі буфери правильно (сесія E: G5 казав 5, G11 — 3).
        entries = len([h for h in re.findall(r'^## (.+)$', body, re.M)
                       if not re.match(r'[✅🟡🔴⬜🗄]|Спорожнено|Відкриті|ЗАКРИТО', h.strip())])
        if entries:
            warn(f'{f} — {entries} запис(ів); стеля 2–3 сесії, далі мерджити як є')
        else:
            ok(f'{f} — порожній')

    # G6 — обсяг: ПЕРЕЇХАВ у tools/claude-code/doc_health.py (DOC-1, 10.10.2026): межі 120/200 КБ Project-епохи без заміру
    # замінено мірками під Claude Code (щосесійні рядки · старт цілком · розділ · маршрут > 80 КБ). Номер G6 лишається адресою.
    print('\n[G6] обсяг файлів')
    print('  ⓘ переїхав у tools/claude-code/doc_health.py (рядок «документи» в env_check) — DOC-1')

    # ── G7 — мертвий буфер ────────────────────────────────────────────────
    # Тригер: файл несе рядок «Куди канонити» / «Куди мерджити».
    # Самері виключені: там це переказ чужого маршруту, не власна ціль (Д-1).
    print('\n[G7] мертвий буфер — ціль уже закрита')
    vols = {f: open(R(root, f), encoding='utf-8').read()
            for f in mds if re.match(r'Lens_iOS_cookbook_\d', f)}
    g7 = False
    for f in mds:
        # Самері й донор-модулі виключені: там «Куди канонити» — переказ чужого
        # маршруту або точка під'єднання, не власна ціль буфера (Д-1 · сесія E).
        if 'session_summary' in f or f.startswith('Lens_module_'):
            continue
        # Буфер уже в archive/ — «→ архів» виконано; судити його далі = вічне ⚠ (A45, 18.10.2026)
        if os.path.relpath(R(root, f), root).replace('\\', '/').startswith('archive/'):
            continue
        body = open(R(root, f), encoding='utf-8').read()
        lines = [l for l in body.splitlines() if re.search(r'Куди (канонити|мерджити)', l)]
        # секційний заголовок «## Куди канонити» → брати абзац під ним
        if re.search(r'^#+\s*Куди (канонити|мерджити)', body, re.M):
            for m in re.finditer(r'^#+\s*Куди (?:канонити|мерджити).*?$(.*?)(?=^#|\Z)',
                                 body, re.M | re.S):
                lines += m.group(1).splitlines()
        if not lines:
            continue
        head = '\n'.join(body.splitlines()[:12])
        # Закриття, задокументоване у файлі, — правильний стан, не порушення.
        # Без цієї гілки гейт валив би буфер саме за те, що той виконав вимогу (Д-1).
        closed = 'ЗАКРИТО' in head or 'ПЕРЕНАВЕДЕНО' in head
        blob = '\n'.join(lines)
        for tgt in set(re.findall(r'`([^`]+\.md)`', blob)):
            if '/' in tgt and os.path.exists(os.path.join(root, tgt)):
                continue   # шлях від кореня, що існує (Ф1) — не ✗
            if tgt not in mds and not closed:
                fail(f'{f} → ціль `{tgt}` не існує в теці (розпиляна/перейменована)'); g7 = True
        for num in sorted(set(re.findall(r'\bA(\d+)\b', blob))):
            hit = [v for v, t in vols.items() if re.search(rf'^## A{num}\.', t, re.M)]
            if hit and not closed:
                fail(f'{f} → A{num} уже канонізовано ({hit[0]}) — буфер пережив ціль (wsd 1.8)')
                g7 = True
            elif hit:
                warn(f'{f} → ціль A{num} закрито й задокументовано; лишився один прохід → архів')
                g7 = True
    if not g7:
        ok('живих буферів з мертвою ціллю немає')

    # ── G8 — сирота-посилання ─────────────────────────────────────────────
    print('\n[G8] сирота-посилання в канон-файлах')
    canon = [f for f in mds if f in KERNEL_FILES]
    orphans = {}
    for f in canon:
        body = open(R(root, f), encoding='utf-8').read()
        for ref in set(re.findall(r'`([A-Za-zА-Яа-яЇїІіЄєҐґ0-9_\-\.]+\.(?:md|py|js))`', body)):
            if not os.path.exists(R(root, ref)):
                orphans.setdefault(ref, []).append(f)
    # Ф1 (REPO_LAYOUT §1): шлях від кореня свого репо та `Репо:шлях` чужого.
    # Регекс імені вище `/` не бачить — без цього блоку сирота-шлях для G8 не існує.
    path_bad, x_skip, x_n = [], set(), 0
    # G8-1 (GATE, 06.10.2026): шляхи черги ядра — теж координати (рядок черги веде до файла);
    # імена без шляху в черзі не судяться — там історія ідентифікаторів, не посилання.
    path_src = canon + [q for q in ('Lens_governance_CHERGA.md',) if q in mds]
    for f in path_src:
        body = open(R(root, f), encoding='utf-8').read()
        for ref in set(re.findall(r'`((?:[\w.\-]+/)+[\w.\-]+\.(?:md|py|js))`', body)):
            if not os.path.exists(os.path.join(root, ref)):
                path_bad.append((ref, f))
        for rp, ref in set(re.findall(r'`([A-Za-z][\w\-]*):((?:[\w.\-]+/)*[\w.\-]+\.[A-Za-z]+)`', body)):
            x_n += 1
            base = root if rp == SELF_REPO else REPO_ROOTS.get(rp)
            if base is None:
                x_skip.add(rp); continue
            if not os.path.exists(os.path.join(base, ref)):
                path_bad.append((f'{rp}:{ref}', f))
    p_info = [(r, f) for r, f in path_bad if _prod_of(r.split(':', 1)[-1], PREG)]
    path_bad = [x for x in path_bad if x not in p_info]
    if p_info:
        print(f'  ⓘ продуктові шляхи в ядрі ({len(p_info)}) — перевіряє гейт продукту (Р-4′, Р-5): '
              + ' '.join(sorted({r for r, _ in p_info})))
    for ref, f in sorted(path_bad):
        fail(f'`{ref}` — шлях не існує (згадка: {f}); Ф1: шлях несе координату, сирота-шлях = втрата')
    if x_skip:
        print(f'  ⓘ `Репо:шлях` без локального кореня — не перевірено: {" ".join(sorted(x_skip))} '
              f'(додати --repo ІМ\'Я=тека; мережі гейт не має, REPO_LAYOUT §3)')
    if not path_bad:
        ok(f'шляхи й `Репо:шлях` резолвляться (згадок `Репо:шлях` {x_n}, з них без кореня — реп {len(x_skip)})')

    # G8 розпил (сесія E). Раніше гейт давав ⚠ на ВСЕ, чого немає в теці, —
    # і оголошено-живий, і легально-заархівований файл виглядали однаково.
    # Наслідок: `StockCheck_session_summary_b27.md`, оголошений живим у §5,
    # але фізично відсутній, потонув серед 76 ⚠ і не був помічений.
    # Тепер розділено за ОГОЛОШЕННЯМ (1.10), не за наявністю:
    #   ✗ — названий живим у Lens_INDEX §5 → відсутність = справжня втрата
    #   ⚠ — названий у Lens_ARCHIVE_INDEX → відсутність = коректний стан
    #   ⚠ — не названий ніде → невідомий стан, дивитись очима
    if orphans:
        arch = open(R(root, 'Lens_ARCHIVE_INDEX.md'), encoding='utf-8').read() \
               if os.path.exists(R(root, 'Lens_ARCHIVE_INDEX.md')) else ''
        idx8 = open(idxp, encoding='utf-8').read() if os.path.exists(idxp) else ''
        # §5 «Живі білди» — від заголовка §5 до наступного «## §»
        # Дім оголошення = РЯДКИ ТАБЛИЦЬ §5 (живі білди · живі самері), не весь §5.
        # Проза §5 містить історичні згадки («колишній `wsd_TODO_running.md`»), і без
        # цього звуження гейт давав хибний ✗ на файл, який ніхто не оголошував живим.
        # Хибний ✗ шкідливіший за відсутній детектор — привчає ігнорувати червоне.
        m5 = re.search(r'^##\s*§5\b.*?$(.*?)(?=^##\s*§|\Z)', idx8, re.M | re.S)
        rows = [l for l in (m5.group(1) if m5 else '').splitlines() if l.lstrip().startswith('|')]
        live_decl = re.sub(r'\*\([^)]*\)\*', '', '\n'.join(rows))
        lost = named = unknown = 0
        p_orph = sorted(r for r in orphans if _prod_of(r, PREG))
        if p_orph:
            print(f'  ⓘ продуктові файли, названі в ядрі й відсутні тут ({len(p_orph)}) — '
                  f'живуть у репо продукту або в Project; перевіряє гейт продукту (Р-4′)')
        for ref, src in sorted(orphans.items()):
            where = ", ".join(src)
            if ref in p_orph:
                continue
            if ref in live_decl:
                fail(f'`{ref}` — ОГОЛОШЕНИЙ ЖИВИМ у Lens_INDEX §5, файлу в теці немає. '
                     f'Це втрата, не архівація (wsd 1.10)'); lost += 1
            elif ref in arch:
                # Згадка лише в самому покажчику (рядок перенаправлення) чи в історії wsd — так і задумано, ⓘ;
                # згадка в живому файлі — ⚠: там варто чинне ім'я (18.10.2026, AE S91: ⚠ «норма» стояв на рядку §3-б)
                live_src = [x for x in src if x != 'Lens_ARCHIVE_INDEX.md' and not x.endswith('_HISTORY.md')]
                if live_src:
                    warn(f'`{ref}` — в архіві за Lens_ARCHIVE_INDEX (норма), але згадка в живому: {", ".join(live_src)} — чинне ім\'я')
                else:
                    print(f'  ⓘ `{ref}` — в архіві за Lens_ARCHIVE_INDEX; згадка лише там чи в історії: {where}')
                named += 1
            else:
                warn(f'`{ref}` — не названий ні в §5, ні в ARCHIVE_INDEX; згадка: {where}')
                unknown += 1
        if not lost:
            ok(f'жодного оголошено-живого файлу не втрачено '
               f'(в архіві: {named} · без оголошення: {unknown})')
    else:
        ok('усі посилання канон-файлів резолвляться')

    # ── G9 — дубль A-номера між томами ────────────────────────────────────
    print('\n[G9] унікальність A-номерів між томами')
    seen, dup = {}, False
    for v, t in vols.items():
        for num in re.findall(r'^## (A\d+(?:\.\d+)?)\.', t, re.M):
            if num in seen:
                fail(f'{num} — і в {seen[num]}, і в {v}: дубль після розпилу'); dup = True
            else:
                seen[num] = v
    if vols and not dup:
        ok(f'{len(seen)} A-записів, дублів немає')
    elif not vols:
        warn('томів Cookbook у теці немає — гейт пропущено')

    # ── G10 — перепис самері (wsd 1.8: ≤2 на продукт) ─────────────────────
    print('\n[G10] перепис самері — що виселяти')
    groups = {}
    # G3-1 (GATE, 06.10.2026): archive/ — уже виселене; судити його як живе = шум у кожному прогоні
    # («НА АРХІВ 33 з 34» перелічувало файли, що вже в архіві). Живі — поза archive/ (sessions/, Ф2).
    for f in [x for x in mds if not _in_archive(root, x)]:
        m = re.match(r'(.+?)_session_summary', f)
        if m:
            groups.setdefault(m.group(1), []).append(f)
    if not groups:
        ok('самері в теці немає')
    # Живі самері ОГОЛОШУЮТЬСЯ в Lens_INDEX.md §5, не вгадуються за датою:
    # при завантаженні в Project mtime губиться, а алфавіт ставить b27 перед
    # b9 → гейт пропонував би виселити найновіше (клас помилки Д-1).
    idx = open(idxp, encoding='utf-8').read() if os.path.exists(idxp) else ''
    for prod, fs in sorted(groups.items()):
        live = [f for f in fs if f in idx]
        dead = [f for f in fs if f not in idx]
        retired = re.search(rf'\*\*{re.escape(prod)}\*\*[^|]*\|[^|]*АРХІВ-УСІ', idx) \
                  or re.search(rf'{re.escape(prod)}[^\n]*АРХІВ-УСІ', idx)
        if retired:
            warn(f'{prod} — оголошено АРХІВ-УСІ ({len(fs)} шт. на виселення):')
            for f in sorted(fs):
                print(f'      · {f}')
            continue
        if not live and len(fs) > 2:
            warn(f'{prod} — {len(fs)} самері, жодне не оголошене живим у Lens_INDEX.md §5. '
                 f'Оголоси 1–2 → гейт назве решту сам')
            continue
        if len(live) > 2:
            warn(f'{prod} — живими оголошено {len(live)} самері, стеля 2 (wsd 1.8)')
        if dead:
            warn(f'{prod} — НА АРХІВ ({len(dead)} з {len(fs)}); живі: {", ".join(live) or "—"}')
            for f in dead:
                print(f'      · {f}')
        else:
            ok(f'{prod} — {len(fs)} шт., усі оголошені живими')


    # ── G11 — цілісність буфера (14.29) ───────────────────────────────────
    # Буфер — єдина точка, куди пишуть УСІ сесії, і він не має ні блокування,
    # ні контролю версій у момент запису. Дві сесії одного дня затирають одна
    # одну, і запис зникає МОВЧКИ. Тому буфер оголошує власний лічильник, а гейт
    # звіряє оголошене з фактичним (wsd 1.10: детектор не вгадує — звіряє).
    print('\n[G11] цілісність буферів — оголошено ⟂ фактично')
    bufs = [f for f in mds if f.endswith('_delta_running.md')]
    if not bufs:
        ok('буферів у теці немає')
    for f in bufs:
        txt = open(R(root, f), encoding='utf-8').read()
        # записи = H2-заголовки, крім службових (✅ спорожнено / 🟡 відкриті)
        heads = [h.strip() for h in re.findall(r'^##\s+(.+)$', txt, re.M)
                 if not h.lstrip().startswith(('✅', '🟡', '⚠'))]
        decl = re.search(r'ЛОТОК:\s*(\d+)', txt)
        if not decl:
            warn(f'{f} — немає рядка «ЛОТОК: N записів». Без оголошення гейт може '
                 f'лише рахувати, але не може виявити ЗНИКЛИЙ запис (wsd 1.10)')
        elif int(decl.group(1)) != len(heads):
            fail(f'{f} — оголошено ЛОТОК: {decl.group(1)}, фактично {len(heads)}. '
                 f'Або мердж не дописав шапку, або запис затерто паралельною сесією (14.29)')
        else:
            ok(f'{f} — {len(heads)} запис(ів), збігається з оголошенням')
        # дубль номера: «Д-2», «A76» на початку заголовка
        nums = [m.group(1) for h in heads
                if (m := re.match(r'^((?:Д-\d+|A\d+))\b', h))]
        dups = sorted({n for n in nums if nums.count(n) > 1})
        if dups:
            fail(f'{f} — дубль номера запису: {", ".join(dups)}. Слід колізії '
                 f'паралельних сесій — шукати втрачений запис у самері тієї сесії, '
                 f'що писала першою (14.29)')

    # ══════════════════════════════════════════════════════════════════════
    # G12 — файл-МІСТ: оголошена структура ⟂ фактична (сесія F)
    #
    # Клас помилки: файл описує розташування чогось, до чого сам не має доступу
    # (архів поза Project, чужий репозиторій). Опис пишеться З НАМІРУ — «як має
    # бути» — і тихо розходиться з деревом. Ламається рівно та функція, заради
    # якої міст існує: raw-URL за неіснуючою текою дає 404, і файл виглядає
    # ВТРАЧЕНИМ, хоч він на місці. Знайдено 01.08.2026 очима, не гейтом:
    # §2 оголошував benches/ builds/ concepts/ misc/, фактично stands/ superseded/.
    #
    # Ключове рішення — звірка ВСЕРЕДИНІ файлу, §2 (оголошення) ⟂ §4 (реєстр).
    # Мережа не потрібна, доступ до архіву не потрібен, результат детермінований.
    # Гейт, що вимагає мережі, не запуститься саме тоді, коли потрібен.
    print('\n[G12] файли-мости — оголошена структура ⟂ фактична')
    ap = R(root, 'Lens_ARCHIVE_INDEX.md')
    if not os.path.exists(ap):
        warn('Lens_ARCHIVE_INDEX.md не знайдено — звірка структури пропущена')
    else:
        at = open(ap, encoding='utf-8').read()
        m2 = re.search(r'^##\s*§2\b.*?$(.*?)(?=^##\s*§|\Z)', at, re.M | re.S)
        decl = set(re.findall(r'^\s{2,}([a-z_][a-z0-9_]*)/', m2.group(1), re.M)) if m2 else set()
        reg = set(re.findall(r'^###\s+`archive/([a-z0-9_]+)/`', at, re.M))
        if not decl or not reg:
            warn('Lens_ARCHIVE_INDEX: §2 або §4 не розпарсились — перевірити розмітку очима')
        else:
            only2, only4 = decl - reg, reg - decl
            if only2:
                fail(f'Lens_ARCHIVE_INDEX §2 оголошує теки, яких немає в реєстрі §4: '
                     f'{", ".join(sorted(only2))}. raw-URL за ними дасть 404 (П-3)')
            if only4:
                fail(f'Lens_ARCHIVE_INDEX §4 реєструє теки, не оголошені в §2: '
                     f'{", ".join(sorted(only4))}. Структура описана з наміру, не з дерева')
            if not only2 and not only4:
                ok(f'Lens_ARCHIVE_INDEX §2 ⟂ §4 збігаються ({len(reg)} теки)')

        # Другий рівень — ФАКТИЧНЕ дерево, лише якщо архів під рукою.
        # Фолбек тихий: відсутність архіву локально — норма (він не підключений),
        # а не помилка. ✗ тут привчав би ігнорувати червоне (b27 §10).
        cand = [os.path.join(root, 'archive'), os.path.join(root, '..', 'archive')]
        real = next((c for c in cand if os.path.isdir(c)), None)
        if real is None:
            warn('archive/ локально недоступний — звірка з ФАКТИЧНИМ деревом пропущена '
                 '(норма: archive не підключений до Project)')
        else:
            tree = {d for d in os.listdir(real) if os.path.isdir(os.path.join(real, d))}
            extra = set()
            for d in sorted(tree - reg):
                fs = [os.path.relpath(os.path.join(dp, fn), root)
                      for dp, _, fns in os.walk(os.path.join(real, d)) for fn in fns]
                if fs and all(_prod_of(x, PREG) for x in fs):
                    print(f'  ⓘ archive/{d}/ — лише продуктове ({len(fs)} файлів), поза §4 законно: '
                          f'їде з продуктами (Р-4′)')
                else:
                    extra.add(d)
            if reg and extra:
                fail(f'archive/ містить теки, не названі в §4: {", ".join(sorted(extra))}')
            if reg and reg - tree:
                fail(f'§4 називає теки, яких у archive/ немає: {", ".join(sorted(reg - tree))}')
            if reg and not extra and not (reg - tree):
                ok(f'Lens_ARCHIVE_INDEX ⟂ фактичне дерево archive/ ({len(tree)} теки)')

    # ── G13 — нумерація секцій усередині файлу ────────────────────────────
    # ТРИГЕР: файл дописується в кінець кілька сесій поспіль. Автор бере
    # «наступний вільний §», дивлячись на ХВІСТ файлу, а не на весь список,
    # і другий §7 народжується мовчки — markdown дублю не заперечує.
    #
    # ЧОМУ ✗, а не ⚠: посилання «FINDINGS §7» після цього адресує ДВА різні
    # місця. Читач переходить у перше, не знаходить обіцяного, і робить
    # висновок «канон бреше» — найдорожчий сорт втрати довіри до бази знань.
    # Прецедент: Lens_glass_FINDINGS мав §7 «Roadmap» і §7 «Anchored top edge»
    # одночасно; зловлено грепом вручну, гейт мовчав (EquipLens S6).
    #
    # МЕЖА: archive/ не перевіряється — історія написана як написана,
    # правити її = підробляти свідчення (те саме рішення, що в §3-б ARCHIVE_INDEX).
    print('\n[G13] нумерація секцій усередині файлу')
    # Ключ секції = число + необов'язкова літера + необов'язковий «-суфікс».
    # Дві пастки, обидві зловлені на першому ж прогоні по живому канону:
    #   (?!\.\d)  — без нього «§1.1» читається як другий «§1» (підсекція ≠ дубль);
    #   (?:-…)    — без нього «§4», «§4-preset», «§4-port» зливаються в один
    #               ключ, і гейт валить хибним ✗ файл, у якому все правильно.
    # Суфікс береться ЦІЛИМ словом, не першою літерою: інакше «§4-варіанти»
    # і «§4-в» — дві різні секції — знову дають хибний дубль.
    sec_re = re.compile(
        r'^#{1,6}\s*§(\d+(?:[a-zа-яё])?(?:-[^\s.,;:·—]+)?)(?!\.\d)', re.M | re.I)
    live = [f for f in mds if 'archive' not in R(root, f).replace('\\', '/')]
    dirty = False
    for f in live:
        body = open(R(root, f), encoding='utf-8').read()
        hits = [(m.group(1), m.start()) for m in sec_re.finditer(body)]
        if len(hits) < 2:
            continue
        keys = [k for k, _ in hits]

        # (a) ДУБЛЬ — тверде ✗
        dup = sorted({k for k in keys if keys.count(k) > 1}, key=lambda x: (len(x), x))
        for d in dup:
            dirty = True
            # хто на цей §N посилається ззовні — перетворює «є дубль»
            # на «є дубль, і ось хто в нього впирається»
            stem = f[:-3]
            ref = [g for g in live if g != f and
                   re.search(re.escape(stem) + r'[^\n]{0,40}§' + re.escape(d) + r'\b',
                             open(R(root, g), encoding='utf-8').read())]
            tail = f' · посилаються: {", ".join(ref)}' if ref else ' · зовнішніх посилань не знайдено'
            fail(f'{f} — §{d} оголошено {keys.count(d)} рази{tail}')

        # (b)/(c) — лише по верхньому рівню (§N без літери), м'яко
        top = [int(k) for k in keys if k.isdigit()]
        if len(top) >= 3:
            uniq = sorted(set(top))
            gaps = [n for n in range(uniq[0], uniq[-1]) if n not in set(top)]
            # «зарезервовано» знімає діру з підозри (прецедент A74)
            if gaps and 'зарезервован' not in body.lower():
                # стеля друку: без неї один помилковий §77 друкує 67 номерів
                # і топить решту звіту — гейт, який неможливо прочитати,
                # виродиться в гейт, який ігнорують (b27 §10).
                shown = ', §'.join(map(str, gaps[:6]))
                more = f' …та ще {len(gaps) - 6}' if len(gaps) > 6 else ''
                warn(f'{f} — діра в нумерації: немає §{shown}{more} '
                     f'(секцію видалено без перенумерації?)')
            if top != sorted(top):
                warn(f'{f} — секції йдуть не по зростанню: '
                     f'{" ".join("§" + str(n) for n in top)} (дописано не в те місце?)')
    # (d) G13-1 (GATE, 06.10.2026): заголовки `### N.N` БЕЗ «§» (stagebench §8, підрозділи правил) —
    # sec_re їх не бачив, і дубль `### 8.x` проходив мовчки (доведено --inject, G-B3).
    # Лише дубль у межах файлу, ✗; номери правил між файлами — G21.
    sub_re = re.compile(r'^#{2,6}\s*(\d+\.\d+(?:-[^\s.,;:·—]+)?)(?![\d.])', re.M)
    for f in live:
        keys = [m.group(1) for m in sub_re.finditer(open(R(root, f), encoding='utf-8').read())]
        for d in sorted({k for k in keys if keys.count(k) > 1}):
            dirty = True
            fail(f'{f} — підсекцію {d} оголошено {keys.count(d)} рази (G13-1: заголовок без «§»)')
    if not dirty:
        ok(f'дублів §-номерів і підсекцій N.N немає ({len(live)} файлів перевірено)')

    # ── G16 — правило без детектора (К2) ──────────────────────────────────
    # ТРИГЕР: канон дописується роками. Правило без К2 виглядає як правило,
    # займає місце як правило і НЕ ЛОВИТЬ НІЧОГО — воно створює хибне
    # відчуття покриття, що дорожче за відсутнє правило (gov К1/К2).
    #
    # ЧОМУ ⚠, а не ✗: частина правил за природою не потребує детектора —
    # вони САМІ є процедурою перевірки (10.1-10.5) або їх порушення видно
    # негайно у формі відповіді (13.1, 13.3). Механічно відрізнити такі
    # від дірок неможливо, тому вирок виносить людина — один раз, руками,
    # маркером у тілі правила:
    #     <!-- K2:n/a — причина -->
    # Правило з маркером із підрахунку виходить. Маркер без причини не
    # приймається: «n/a» без підстави — це та сама дірка, тільки тихіша.
    #
    # МЕЖА: маршрутні заглушки (тіло виїхало в інший файл) не рахуються —
    # детектор живе разом з тілом, а не з покажчиком.
    #
    # ОЗНАКА (Ф-26, G-R): мітка `**Детектор…**` на початку рядка (відступ і `>`
    # дозволені) будь-де в тілі правила, включно з підрозділами `### N.N-б`.
    # Не підрядок: «правило без детектора» · «**Урок про детектор**» · слово «К2»
    # давали ✓ без детектора (1.15 пастка 5). «Лише до ###» відкинуто: детектор
    # батька часто стоїть після підрозділу (2.3 · 13.2 · 1.19) → хибний ⚠ (12.12).
    DET_LABEL = re.compile(r'(?m)^[ \t>]*\*\*Детектор[^*\n]*\*\*')
    TRIG_LABEL = re.compile(r'(?m)^[ \t>]*\*\*Тригер[^*\n]*\*\*')
    print('\n[G16] правила без детектора (К2)')
    seen_rule_file = False
    for f in sorted(live):
        if not f.endswith(tuple(RULE_FILES)):
            continue
        try:
            body = open(R(root, f), encoding='utf-8').read()
        except OSError:
            continue
        seen_rule_file = True
        parts = re.split(r'\n(?=#{2}\s*\d+\.\d+)', body)
        rules = [x for x in parts if re.match(r'#{2}\s*\d+\.\d+', x)]
        if not rules:
            continue
        naked, na = [], 0
        for r_ in rules:
            num = re.match(r'#{2}\s*(\S+)', r_).group(1)
            # маршрутна заглушка — тіло в іншому файлі; лише за структурою (FAB-1 М1, 18.11.2026):
            # поріг «< 400 байт» ховав правила-рядки без тригера й детектора (3.1 · 3.2 · 3.8)
            if is_route(r_):
                continue
            if re.search(r'K2:n/a\s*—\s*\S', r_):
                na += 1
                continue
            if DET_LABEL.search(r_):
                continue
            naked.append(num)
        with_det = sum(
            1 for r_ in rules
            if not is_route(r_)
            and not re.search(r'K2:n/a\s*—\s*\S', r_)
            and (DET_LABEL.search(r_)))
        total = len(naked) + na + with_det
        # К1-1 (GATE, 06.10.2026) — друга перевірка: правило без тригера — режим провалу №1 (gov К1/К2):
        # його ніхто не викличе, бо не сказано, КОЛИ. Ознака — мітка `**Тригер…**` на початку рядка
        # (як DET_LABEL); виняток — `T:n/a — причина` у тілі (правило-процедура, що діє завжди).
        no_trig = [re.match(r'#{2}\s*(\S+)', r_).group(1) for r_ in rules
                   if not is_route(r_)
                   and not re.search(r'T:n/a\s*—\s*\S', r_) and not TRIG_LABEL.search(r_)]
        if no_trig:
            warn(f'{f} — {len(no_trig)} правил без тригера (К1-1: «**Тригер.** коли …» або `T:n/a — причина`): '
                 + ' '.join(no_trig[:12]) + (f' …та ще {len(no_trig) - 12}' if len(no_trig) > 12 else ''))
        if not naked:
            ok(f'{f} — усі {total} правил мають детектор або маркер K2:n/a')
        else:
            pct = round(100 * len(naked) / total) if total else 0
            shown = ' '.join(naked[:12])
            more = f' …та ще {len(naked) - 12}' if len(naked) > 12 else ''
            warn(f'{f} — {len(naked)} з {total} правил ({pct}%) без детектора '
                 f'і без маркера K2:n/a: {shown}{more}')
    if not seen_rule_file:
        warn('жодного файлу правил не знайдено — гейт не виконався '
             '(дзеркало неповне?), це НЕ зелений результат')

    g21(root)
    g23(root)
    g19(root)
    g22(root)
    g17(root, R(root, 'Lens_governance_CHERGA.md'))
    g20(root)
    g26(root)
    g27(root)

# ─────────────────────────── G21 · ОДИН ДІМ НОМЕРА ──────────────────────────
WSD_VER = re.compile(r'^2\.(?:1[6-9]|[2-9]\d)$')   # «wsd 2.42» — версія файла (правила кластера 2 — до 2.15), не адреса


def g26(root):
    """G26 — зовнішнє джерело без дати (К5-1, H-C 06.10.2026). Рядок живого .md (поза archive/, sessions/ і reviews/)
    із зовнішнім URL, а дати нема ні в рядку, ні в найближчому заголовку вище → ⚠ «звірено коли?».
    URL у бектиках (шаблон адреси, код) і власні адреси Konst (github.com/Konst-Andre, raw, Pages, workers.dev,
    claude.ai) — не судяться. ⚠, не ✗: дата — евристика (рядок-продовження, дата в абзаці вище)."""
    print('\n[G26] зовнішнє джерело без дати (К5-1)')
    own = r'(?!konst-andre\.github\.io|github\.com/Konst-Andre|raw\.githubusercontent\.com/Konst-Andre|[a-z0-9.-]*workers\.dev|claude\.ai/)'
    url = re.compile(r'https?://' + own)
    date = re.compile(r'\d{2}\.\d{2}\.\d{4}|\d{4}-\d{2}|\b20\d\d\b|не перевірено|дати не видно|дат не видно')
    hits = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in ('.git', 'archive', 'sessions', 'reviews', 'node_modules')]   # reviews/ — чужі звіти, не канон (аудит Sol 29.12.2026: 42 хибні рядки)
        for fn in fns:
            if not fn.endswith('.md'):
                continue
            head = ''
            for i, l in enumerate(open(os.path.join(dp, fn), encoding='utf-8').read().split('\n'), 1):
                if l.startswith('#'):
                    head = l
                bare = re.sub(r'`[^`]*`', '', l)
                if url.search(bare) and not date.search(l) and not date.search(head):
                    hits.append(f'{fn}:{i}')
    if hits:
        warn(f'{len(hits)} рядків із зовнішнім джерелом без дати (джерело + дата або «не перевірено»): '
             + ' '.join(hits[:10]) + (f' …та ще {len(hits) - 10}' if len(hits) > 10 else ''))
    else:
        ok('зовнішні джерела в живому каноні мають дату або позначку «не перевірено»')



def g27(root):
    """G27 — таблиця «Маршрут розпилу» wsd ↔ доми (FAB-1 М3, 18.11.2026). Номер у рядку таблиці → у названому
    домі є заголовок `## N` / `### N` з тілом (не заглушка) — інакше ✗ «маршрут веде в нікуди». Навпаки: правило
    з тілом у домі з таблиці, якого нема в таблиці, → ✗ «адреса «wsd N» не знаходить дому». Діапазон
    `12.15`–`12.19` розгортається. Практика — перевірка якорів docs-CI (GitLab internal_anchors, markdownlint
    MD051: ціль посилання — наявний заголовок; 18.11.2026). Без цього таблицю не звіряв ніхто."""
    print('\n[G27] таблиця маршруту wsd ↔ доми (FAB-1 М3)')
    try:
        wtxt = open(R(root, 'Work_Standard.md'), encoding='utf-8').read()
    except OSError:
        warn('Work_Standard.md не знайдено — G27 не виконався, це НЕ зелений результат')
        return
    sec = re.search(r'## Маршрут розпилу.*?\n(.*?)\n-{3,}', wtxt, re.S)
    if not sec:
        fail('у Work_Standard.md нема розділу «## Маршрут розпилу» з таблицею — G27 не має що звіряти')
        return
    nid = r'\d{1,2}\.\d{1,2}(?:-[а-яґ])?'
    routed = {}
    for row in [l for l in sec.group(1).split('\n') if l.startswith('| `')]:
        cells = row.split('|')
        home = re.search(r'`kernel/(?:wsd/)?([^`/]+\.md)`', cells[2])
        ids = re.findall(r'`(' + nid + r')`', cells[1])
        for a, lo, hi in re.findall(r'`(\d+)\.(\d+)`–`\d+\.(\d+)`', cells[1]):
            ids += [f'{a}.{x}' for x in range(int(lo), int(hi) + 1)]
        for n in dict.fromkeys(ids):
            if n in routed:
                fail(f'{n} — у двох рядках таблиці маршруту: дім має бути один')
            routed[n] = home.group(1) if home else '?'
    homes = sorted({h for h in routed.values() if h != '?'})
    have = {}
    for h in homes:
        try:
            txt = open(R(root, h), encoding='utf-8').read()
        except OSError:
            fail(f'маршрут веде в {h}, а файла нема')
            continue
        merged = {}
        for part in re.split(r'\n(?=#{2,3}\s*' + nid + r'[\s·])', txt):
            m = re.match(r'#{2,3}\s*(' + nid + r')[\s·]', part)
            if m and not is_route(part):
                have.setdefault(h, set()).add(m.group(1))
            elif m:   # заглушка «злито в `N`» у тому ж домі — дійсна, якщо N має тіло тут
                to = re.search(r'ROUTING →\*\*\s*злито в `(' + nid + r')`', part)
                if to:
                    merged[m.group(1)] = to.group(1)
        for n, to in merged.items():
            if to in have.get(h, set()):
                have[h].add(n)
    bad = [f'{n} → {h}' for n, h in sorted(routed.items()) if h == '?' or n not in have.get(h, set())]
    lost = [f'{n} ({h})' for h in homes for n in sorted(have.get(h, set())) if n not in routed]
    for b in bad:
        fail(f'маршрут веде {b}, заголовка з тілом там нема')
    for l in lost:
        fail(f'{l} — правило з тілом у домі маршруту, у таблиці маршруту його нема (адреса «wsd N» не знайде дому)')
    if not bad and not lost:
        ok(f'таблиця маршруту ≡ доми: {len(routed)} номерів у {len(homes)} файлах')

def g20(root):
    """G20 — досяжність правила (К3-1, GATE 06.10.2026).
    (а) БИТА АДРЕСА: «wsd N.N» / «gov N.N» у живому .md (поза archive/ і sessions/), а заголовка N.N
        нема в жодному файлі правил (RULE_FILES + Lens_excel_protocol: 5.x · 6.x) → ✗. Не судиться:
        14.x (прецеденти — G4), версія wsd (WSD_VER), дата.
    (б) ВОРОТА INTAKE: правило, якого не було в HEAD (нове), без мітки «**Тригер…**» або без
        «**Детектор…**» (чи маркерів T:n/a · K2:n/a з причиною) → ✗ — правило народжується повним
        (gov К1/К2, INTAKE). Без git — ⓘ «не перевірено»."""
    print('\n[G20] досяжність правила — биті адреси · ворота нового правила (К3-1)')
    hdr = re.compile(r'^##+\s+`?(\d+\.\d+(?:-[а-яґєіїь])?)`?[\s|]', re.M)
    ids = set()
    for f in list(RULE_FILES) + ['Lens_excel_protocol.md']:
        try:
            ids |= {m.group(1) for m in hdr.finditer(open(R(root, f), encoding='utf-8').read())}
        except OSError:
            pass
    bad = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in ('.git', 'archive', 'sessions', 'node_modules')]
        for fn in fns:
            if not fn.endswith('.md'):
                continue
            t = open(os.path.join(dp, fn), encoding='utf-8').read()
            for m in re.finditer(r'\b(?:wsd|gov)\s+(\d+\.\d+(?:-[а-яґєіїь])?)(?![\d.])', t):
                n = m.group(1)
                if n in ids or n.startswith('14.') or WSD_VER.match(n) or re.fullmatch(r'\d{2}\.\d{2}', n):
                    continue
                bad.append((n, fn))
    for n, fn in sorted(set(bad)):
        fail(f'`{n}` — адреса правила без заголовка в жодному файлі правил (згадка: {fn}); перенумеровано чи не влито?')
    if not bad:
        ok(f'адреси wsd/gov N.N резолвляться ({len(ids)} заголовків правил)')
    new_bad, seen_git = [], False
    for f in RULE_FILES:
        path = R(root, f)
        if not os.path.exists(path):
            continue
        rel = os.path.relpath(path, root).replace('\\', '/')
        try:
            h = subprocess.run(['git', '-C', root, 'show', f'HEAD:{rel}'], capture_output=True, text=True, timeout=20)
        except (OSError, subprocess.SubprocessError):
            continue
        if h.returncode != 0:
            continue
        seen_git = True
        old_ids = {m.group(1) for m in hdr.finditer(h.stdout)}
        body = open(path, encoding='utf-8').read()
        for r_ in [x for x in re.split(r'\n(?=#{2}\s*\d+\.\d+)', body) if re.match(r'#{2}\s*\d+\.\d+', x)]:
            num = re.match(r'#{2}\s*`?(\d+\.\d+(?:-[а-яґєіїь])?)', r_).group(1)
            if num in old_ids or is_route(r_):
                continue
            trig = re.search(r'(?m)^[ \t>]*\*\*Тригер', r_) or re.search(r'T:n/a\s*—\s*\S', r_)
            det = re.search(r'(?m)^[ \t>]*\*\*Детектор', r_) or re.search(r'K2:n/a\s*—\s*\S', r_)
            if not (trig and det):
                new_bad.append(f'{num} ({f}: ' + ('' if trig else 'без тригера ') + ('' if det else 'без детектора') + ')')
    for x in new_bad:
        fail(f'нове правило {x} — INTAKE: правило народжується з тригером і детектором')
    if not seen_git:
        print('  ⓘ git HEAD недоступний — ворота нового правила не перевірено')
    elif not new_bad:
        ok('нових правил без тригера чи детектора нема (проти HEAD)')


def g21(root):
    """Номер правила з тілом — рівно в одному файлі RULE_FILES (IDX-7, G-J).
    Маршрут (заглушка за is_route, Ф-25, або <400 B) — не тіло: на старому місці він законний.
    К2 Ф-25: заглушка ≥ 400 B → ⚠ — тихе виключення стає видимим."""
    print('\n[G21] номер правила — один дім (розпил wsd, IDX-7)')
    homes, nfiles, big = {}, 0, []
    for f, kind in RULE_FILES.items():
        try:
            body = open(R(root, f), encoding='utf-8').read()
        except OSError:
            continue
        nfiles += 1
        for part in re.split(r'\n(?=##+\s+`?\d+\.\d+)', body):
            m = re.match(r'##+\s+`?(\d+\.\d+(?:-[а-яґєіїь])?)`?[\s|]', part)
            if not m:
                continue
            if is_route(part):
                nb = len(route_body(part).encode('utf-8'))
                if nb >= 400:
                    big.append(f'{kind} {m.group(1)} ({nb} B)')
                continue
            if len(part.encode('utf-8')) < 400:
                continue
            homes.setdefault(m.group(1), []).append(kind)
    if not nfiles:
        warn('жодного файлу правил не знайдено — G21 не виконався, це НЕ зелений результат')
        return
    if big:
        warn('виключено як маршрут, але ≥ 400 B (Ф-25) — перевір, чи не тіло: ' + ' · '.join(big))
    dups = sorted((k, v) for k, v in homes.items() if len(v) > 1)
    if dups:
        fail('номер з тілом у кількох файлах: ' +
             ' '.join(f'{k}({"+".join(v)})' for k, v in dups))
    else:
        ok(f'{len(homes)} номерів з тілом у {nfiles} файлах — кожен рівно в одному')


# ─────────────────────────── G23 · ТРИГЕР ЧИТАННЯ ФАЙЛУ ─────────────────────
def g23(root):
    """К6-1 (G-H §2): тригер читання на рівні файлу, не лише правила. Канон — kernel/**/*.md.
    Шапка = перші 12 рядків; тригер — рядок з «читається» або «AUTO-READ» (форма вільна)."""
    print('\n[G23] канон-файл має тригер читання в шапці (К6-1)')
    kd = os.path.join(root, 'kernel')
    files = sorted(glob.glob(os.path.join(kd, '**', '*.md'), recursive=True))
    if not files:
        warn('теки kernel/ з .md не знайдено — G23 не виконався, це НЕ зелений результат')
        return
    miss = []
    for p in files:
        head = open(p, encoding='utf-8').read().splitlines()[:12]
        if not any(re.search(r'читається|AUTO-READ', l) for l in head):
            miss.append(os.path.relpath(p, root))
    for m in miss:
        fail(f'`{m}` — у шапці немає тригера читання (К6-1: «читається коли: … · не читається: …»)')
    if not miss:
        ok(f'{len(files)} канон-файлів — у кожного тригер читання в шапці')


# ─────────────────────────── G19 · СПРАЦЮВАННЯ ПРАВИЛ ───────────────────────
# К4-1. Три рішення, на яких тримається чесність числа (перенесено з
# rules_hits.py разом з кодом — без них число бреше):
#   1. ПОРЯДОК СЕСІЙ береться з ОГОЛОШЕННЯ (Lens_ARCHIVE_INDEX.md), а не з дати
#      файлу чи алфавіту: дати губляться при Sync у Project, алфавіт ставить
#      b27 перед b9 (Lens_INDEX §5).
#   2. ЗБІГ СТРОГИЙ + ВИМОГА КОНТЕКСТУ: `12.16`, wsd 1.9, §2.4 — так; голе
#      число в прозі («2.4 KB», «v2.34») — ні. Без вимоги контексту замір дав
#      2 нулі замість 12, тобто 10 хибних ✓ (1.15 пастка 1).
#   3. НАРОДЖЕННЯ ≠ СПРАЦЮВАННЯ: правило, влите вчора, має нуль за визначенням.
#      Слід народження — **N.N** у таблиці злиття самері.
#
# ЧОМУ ⚠, А НЕ ✗ (відхилення від дослівної К2 в rules_hits.py, назване вголос):
#   вирок «виселити» виносить людина, і закрити ці нулі одним ходом неможливо —
#   це робота К3-1. Вісім незакриваних ✗ дали б рівно те, від чого застерігає
#   G3-1: червоне, на яке немає дії, вчить ігнорувати червоне.

_CTX = r'(?:`|wsd\s+|gov\s+|§|\bп\.\s?|\(|правил\w*\s+)'
_GATE_QUOTE = r'(?!\((?:wsd|gov|prof|verd|chk)\))'


def _rule_pat(rid):
    """Строгий якір номера правила з вимогою контексту посилання."""
    tail = r'(?![\d.])' if '-' in rid else r'(?![\d.\-])'
    # Ф-27 (G-S): `N.N(kind)` — форма рядка виводу G19; цитата звіту гейта не є слідом спрацювання
    return re.compile(_CTX + re.escape(rid) + tail + _GATE_QUOTE)


def _rule_ids(path, kind):
    try:
        t = open(path, encoding='utf-8').read()
    except OSError:
        return []
    return [(m.group(1), kind) for m in
            re.finditer(r'^##+\s+`?(\d+\.\d+(?:-[а-яґєіїь])?)`?[\s|]', t, re.M)]


def _declared_order(root):
    """Порядок сесій = порядок рядків реєстру в ARCHIVE_INDEX (оголошення, не здогад)."""
    try:
        t = open(R(root, 'Lens_ARCHIVE_INDEX.md'), encoding='utf-8').read()
    except OSError:
        return []
    names = []
    for m in re.finditer(r'^- `([^`]+\.md)`', t, re.M):
        if m.group(1) not in names:
            names.append(m.group(1))
    return names


def g19(root):
    print('\n[G19] спрацювання правил — нуль згадок без сліду народження (К4-1)')
    R_ = [x for f, kind in RULE_FILES.items() for x in _rule_ids(R(root, f), kind)]
    seen, RU = set(), []
    for r_, k in R_:
        if r_ not in seen:
            seen.add(r_); RU.append((r_, k))
    if not RU:
        warn('файлів правил не знайдено — G19 не виконався, це НЕ зелений результат')
        return

    found = {}
    base = os.path.join(root, 'archive', 'summaries')
    for dp, _, fns in os.walk(base):
        for n in fns:
            if n.endswith('.md'):
                found[n] = os.path.join(dp, n)
    order = _declared_order(root)
    docs = [(n, open(found[n], encoding='utf-8').read()) for n in order if n in found]
    undeclared = sorted(set(found) - set(order))
    for d in LIVE_DIRS:
        if not os.path.isdir(d):
            warn(f'--live: теки немає — {d}')
            continue
        for n in sorted(os.listdir(d)):
            if n.endswith('.md'):
                docs.append((n + ' [live]', open(os.path.join(d, n), encoding='utf-8').read()))
    # G19-1 (GATE, 06.10.2026): корпус продуктів виїхав із ядра (Р-3) — сліди правил у їхніх самері
    # гейт бачить лише з локальних коренів --repo (archive/summaries/** і sessions/** продукту; мережі нема).
    try:
        _preg = _products(open(R(root, 'Lens_INDEX.md'), encoding='utf-8').read())
    except OSError:
        _preg = {}
    prod_repos = {v[0] for v in _preg.values() if v[0]}
    got_repos = sorted(r for r in prod_repos if r in REPO_ROOTS)
    for rp in got_repos:
        for sub in ('archive/summaries', 'sessions'):
            for dp, _, fns in os.walk(os.path.join(REPO_ROOTS[rp], sub)):
                for n in sorted(fns):
                    if n.endswith('.md'):
                        docs.append((f'{rp}:{n}', open(os.path.join(dp, n), encoding='utf-8').read()))
    if not docs:
        warn('корпусу самері не знайдено (archive/summaries порожня, --live не дано) — '
             'G19 не виконався, це НЕ зелений результат')
        return

    zeros, born_zeros = [], []
    for rid, kind in RU:
        p = _rule_pat(rid)
        if any(p.search(t) for _, t in docs):
            continue
        bp = re.compile(r'\*\*' + re.escape(rid) + r'\*\*')
        (born_zeros if any(bp.search(t) for _, t in docs) else zeros).append(f'{rid}({kind})')

    print(f'  правил {len(RU)} · самері в підрахунку {len(docs)}'
          + (f' (+{len(LIVE_DIRS)} тек живих)' if LIVE_DIRS else ''))
    if undeclared:
        warn(f'{len(undeclared)} самері в archive/ не названі в ARCHIVE_INDEX — '
             f'у підрахунок НЕ ввійшли (IDX-13)')
    if born_zeros:
        print(f'  народжені, спрацювати ще не встигли ({len(born_zeros)}): '
              f'{" ".join(born_zeros)}')
    missing = sorted(prod_repos - set(got_repos))
    if zeros and missing:
        # корпус неповний — нуль не доводить смерть правила: ⓘ, не ⚠ (хибний ⚠ вчить ігнорувати G19)
        print(f'  ⓘ {len(zeros)} з {len(RU)} правил без сліду в корпусі ЯДРА: {" ".join(zeros)} — '
              f'корпус неповний (продукти без --repo: {" ".join(missing)}); вирок «виселити» — лише з усіма коренями')
    elif zeros:
        warn(f'{len(zeros)} з {len(RU)} правил без жодного сліду (корпус ядра + {len(got_repos)} продуктів) — '
             f'кандидати на виселення (К3-1): {" ".join(zeros)}')
    else:
        ok(f'усі {len(RU)} правил мають слід у корпусі самері')
    if not LIVE_DIRS:
        print('  ⓘ живі самері (Project) не додані: правило, що спрацювало лише в '
              'останніх сесіях, читається тут як 0. Додати: --live <тека>')


# ─────────────────────────── G22 · СТАРТОВЕ ПОВІДОМЛЕННЯ У CODE BLOCK ──────────
def g22(root):
    """wsd 1.3 К2 (G-K §2): §6 самері — готовий до копіювання текст, тобто fenced code block.
    Перевіряє живі самері: *_session_summary_*.md у теках --live, яких немає в archive/summaries/**
    (варіант Б, G-Q: ловить і свіже самері в outputs до видачі, ще не оголошене в §5)."""
    print('\n[G22] стартове повідомлення самері — у code block (wsd 1.3)')
    if not LIVE_DIRS:
        print('  ⓘ --live не дано — G22 не виконувався (живі самері лежать у Project, не в репо)')
        return
    arc = set()
    for _, _, fns in os.walk(os.path.join(root, 'archive', 'summaries')):
        arc |= set(fns)
    seen, bad = 0, []
    for d in LIVE_DIRS:
        if not os.path.isdir(d):
            continue
        for n in sorted(os.listdir(d)):
            if not (n.endswith('.md') and '_session_summary_' in n) or n in arc:
                continue
            seen += 1
            lines = open(os.path.join(d, n), encoding='utf-8').read().splitlines()
            hs = [i for i, l in enumerate(lines)
                  if re.match(r'#{2,}\s', l) and 'стартове повідомлення' in l.casefold()]
            if not hs:
                bad.append(f'{n} (немає заголовка «стартове повідомлення»)')
                continue
            sec = []
            for l in lines[hs[-1] + 1:]:
                if re.match(r'#{1,2}\s', l):
                    break
                sec.append(l)
            if not any(re.match(r'\s*(```|~~~)', l) for l in sec):
                bad.append(f'{n} (немає code block — blockquote/текст не копіюється)')
    if not seen:
        warn('живих самері в --live не знайдено — G22 не виконався, це НЕ зелений результат')
    elif bad:
        for b in bad:
            fail(f'G22 {b}')
    else:
        ok(f'усі {seen} живих самері мають стартове повідомлення в code block')


# ───────────────────────────── PRODUCT (Р-9 · 7-б) ─────────────────────────────
# Гейт продукту: той самий скрипт ядра, запущений на КОРЕНІ репо продукту. Оголошення —
# з власного індексу продукту `lens/<Продукт>_INDEX.md` (Р-9), не з Lens_INDEX ядра:
# гейт перевіряє лише свій репо (Р-4′). Шляхи в індексі — від кореня репо продукту.
Q_MAX, Q_AGE = 12, 30     # стеля черги — відкритих пунктів і вік у днях; канон — Lens_INDEX §5 ядра (CQ-1, 04.10.2026) · ті самі числа: G17 · Lens_start.py · tools/env_check.sh
Q_CEIL = 8192             # колишня стеля в байтах — лише ⓘ (CQ-1) · CEIL
Q_THR = Q_CEIL * 9 // 10  # колишній поріг Ф-10 — лише ⓘ
Q_ROW = 2000              # рядок черги довший — «наріс шарами»: винести в бриф/план, у черзі — вказівник (BRIEF-1; урок QR CC-4 09.10: QRL-10 3,9 тис. знаків)

Q_ID = r'\*{0,2}`([^`]+)`\*{0,2}(?:\s*·\s*\*{0,2}`[^`]+`\*{0,2})*'   # клітинка `id`; злитий пункт «`AE-PORT` · `AE-HDR`» — за першим (AE S156: такий рядок 31 день був невидимий для стелі й віку)
def queue_open(txt):
    """Відкриті пункти черги (CQ-1): рядок таблиці, де `id` у 1-й або 2-й комірці (як check_cherga.ids), без «| закрито |»
    → [(id, вік у днях або None)]. Дата — остання комірка-дата рядка: dd.mm.yyyy або dd.mm (рік — поточний, у майбутньому — минулий).
    Черга з розділом «## Відкрите» — лише він; без нього — увесь файл. Розділ «… карта кроків» (до заголовка того ж чи вищого рівня) — не пункти."""
    import datetime
    sec = txt.split('## Відкрите', 1)[1].split('\n-----', 1)[0] if '## Відкрите' in txt else txt
    out, today, lvl = [], datetime.date.today(), 0
    for l in sec.splitlines():
        h = re.match(r'(#{1,6})\s', l)   # карта маршруту («… · карта кроків», ROUTE-1) — кроки пунктів, не пункти: судить route_check (EquipLens S41: 13 кроків давали «22 > 12»)
        if h: lvl = len(h[1]) if re.search(r'карта кроків', l, re.I) else (0 if lvl and len(h[1]) <= lvl else lvl)
        if lvl or not l.startswith('|') or '| закрито |' in l: continue
        cells = [c.strip() for c in l.strip().strip('|').split('|')]
        m = next((re.fullmatch(Q_ID, c) for c in cells[:2] if re.fullmatch(Q_ID, c)), None)
        if not m: continue
        age = None
        for c in reversed(cells):
            d = re.fullmatch(r'(\d{2})\.(\d{2})(?:\.(\d{4}))?', c)
            if d:
                y = int(d[3]) if d[3] else today.year
                dt = datetime.date(y, int(d[2]), int(d[1]))
                if not d[3] and dt > today: dt = datetime.date(y - 1, int(d[2]), int(d[1]))
                age = (today - dt).days; break
        out.append((m.group(1), age))
    return out
def q_long(txt, where=''):
    """(ґ) Рядок черги довший за Q_ROW → ✗ «наріс шарами» (BRIEF-1; ⚠ → ✗ 10.10.2026, «так» Konst: агент створює бриф сам, коміт не пройде): спільне для черги ядра (G17) і продукту (G14)."""
    for l in txt.splitlines():
        m = re.search(r'^\|\s*\*{0,2}`([^`]+)`', l) if l.startswith('|') and len(l) > Q_ROW else None
        if m: fail(f'{where}`{m.group(1)}` — рядок черги {len(l)} знаків (> {Q_ROW}): наріс шарами — винести в бриф за шаблоном tools/claude-code/templates/BRIEF_template.md (з прополкою джерел), у черзі — стан і вказівник (BRIEF-1)')
def _q_ids(txt):
    """`id` рядків таблиць черги (1-а або 2-а комірка) — мірка колишнього check_cherga.ids."""
    out = []
    for l in txt.splitlines():
        if not l.startswith('|'):
            continue
        for c in [x.strip() for x in l.strip('|').split('|')][:2]:
            m = re.fullmatch(Q_ID, c)
            if m:
                out.append(m.group(1)); break
    return out


def queue_stray(txt):
    """(д) CQ-3 (08.10.2026; виконано 06.12.2026, REV-7 §5-б п.4): рядок таблиці з `id` у 1-й чи 2-й комірці поза розділом
    «## Відкрите» (і не «закрито») — лічильник стелі його не бачить (подія 08.10: `SUM-1`, `MOD-2`, `AUD-4` після «Склад пакетів»,
    стеля показувала 3 замість 5). Розділ, у заголовку якого «не рахуються» чи «карта кроків», — пропуск (члени пакетів, кроки).
    Без розділу «## Відкрите» черга цілком рахується queue_open → тиша. Готового лінтера на це нема (markdownlint — комірки, не розділи;
    пошук 06.12.2026) → своє правило гейта. → [id]."""
    if '## Відкрите' not in txt: return []
    out, stack = [], []
    for l in txt.splitlines():
        h = re.match(r'(#{1,6})\s+(.*)', l)
        if h:
            n = len(h[1]); stack = [x for x in stack if x[0] < n] + [(n, h[2])]; continue
        if not l.startswith('|') or '| закрито |' in l: continue
        if any('Відкрите' in t or re.search(r'не рахуються|карта кроків', t, re.I) for _, t in stack): continue
        cells = [c.strip() for c in l.strip().strip('|').split('|')]
        m = next((re.fullmatch(Q_ID, c) for c in cells[:2] if re.fullmatch(Q_ID, c)), None)
        if m: out.append(m.group(0).strip('`'))
    return out


def g17(root, qpath):
    """G17 — цілісність черги (IDX-11, GATE 06.10.2026; влито kernel/check_cherga.py).
    (а) стеля — відкриті пункти й вік (Q_MAX · Q_AGE, CQ-1) → ⚠;
    (б) дубль `id` у черзі → ✗ (два рядки одного пункту розходяться);
    (в) загублений `id` — був у черзі в git HEAD, а в новому тексті не згаданий НІДЕ → ✗
        (закритий пункт можна прибрати, але його `id` лишається в рядку, що його закрив, або в «Знято»);
        без git — ⓘ «не перевірено» (Project: tar без .git);
    (г) план із кроками `| **N** |` (черга продукту) — крок без рядка → ✗; черга без плану — не судиться;
    (ґ) рядок відкритого пункту довший за Q_ROW → ⚠ «винести в бриф/план» (BRIEF-1) — черга ядра (G17) і продуктів (G14);
    (д) рядок черги з `id` поза «## Відкрите» → ⚠ (CQ-3; розділи «не рахуються» / «карта кроків» — пропуск)."""
    print('\n[G17] цілісність черги — стеля · дублі · загублені id (IDX-11)')
    if not os.path.exists(qpath):
        warn(f'черги немає: {qpath}'); return
    txt = open(qpath, encoding='utf-8').read()
    q = queue_open(txt)
    old = [i for i, a in q if a is not None and a > Q_AGE]
    if len(q) > Q_MAX or old:
        warn(f'відкритих {len(q)} (стеля {Q_MAX}) · старших за {Q_AGE} дн.: {len(old)} '
             f'({" ".join(old)}) — спершу виконати, розрізати або відкласти з датою (CQ-1)')
    else:
        ok(f'відкритих {len(q)} (стеля {Q_MAX}), старших за {Q_AGE} дн. нема')
    for i in queue_stray(txt):   # (д) CQ-3
        warn(f'`{i}` — рядок черги поза «## Відкрите»: стеля його не рахує — перенеси в «Відкрите» або закрий (CQ-3)')
    q_long(txt)   # (ґ) рядок > Q_ROW → бриф (BRIEF-1 (в); брифи ядра — kernel/Lens_<id>_brief.md, з 19.10)
    ids = _q_ids(txt)
    dup = sorted({i for i in ids if ids.count(i) > 1})
    for d in dup:
        fail(f'`{d}` — два рядки черги з одним id (який із них правда?)')
    rel = os.path.relpath(qpath, root).replace('\\', '/')
    try:
        head = subprocess.run(['git', '-C', root, 'show', f'HEAD:{rel}'], capture_output=True,
                              text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        head = None
    if head is None or head.returncode != 0:
        print('  ⓘ git HEAD недоступний — загублені id не перевірено')
    else:
        lost = sorted(i for i in set(_q_ids(head.stdout)) if f'`{i}`' not in txt)
        for i in lost:
            fail(f'`{i}` — був у черзі (HEAD), зник без сліду: ні рядка, ні згадки в рядку, що його закрив')
        if not lost and not dup:
            ok(f'id: {len(set(ids))} · загублених проти HEAD нема')
    steps = sorted({int(x) for x in re.findall(r'\|\s*\*\*(\d+)\*\*\s*\|', txt)})
    if steps:
        for n in range(1, steps[-1] + 1):
            if n not in steps:
                fail(f'план черги: крок {n} без рядка')


P_LIVE = ('lens', 'sessions', 'tools')   # теки, що оголошуються; archive/ — історія, сайт — не канон


def _walk_rel(root):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in ('.git', 'node_modules', '__pycache__')]
        for fn in fns:
            yield os.path.relpath(os.path.join(dp, fn), root).replace('\\', '/')


def product(root):
    import fnmatch
    root = os.path.abspath(root)
    idxs = sorted(glob.glob(os.path.join(root, 'lens', '*_INDEX.md')))
    print(f'\n=== ГЕЙТ ПРОДУКТУ · {root} ===')
    if len(idxs) != 1:
        fail(f'lens/<Продукт>_INDEX.md: знайдено {len(idxs)}, треба рівно 1 (Р-9)'); return
    ip = idxs[0]
    prod = os.path.basename(ip)[:-len('_INDEX.md')]
    txt = open(ip, encoding='utf-8').read()
    print(f'  ⓘ продукт {prod} · індекс {os.path.relpath(ip, root)}')
    files = sorted(_walk_rel(root))
    live_names = {}
    for d in LIVE_DIRS:
        for r in _walk_rel(d):
            live_names.setdefault(os.path.basename(r), os.path.join(d, r))

    def sect(word):
        m = re.search(rf'^##\s*[^\n]*{word}[^\n]*$(.*?)(?=^##\s|\Z)', txt, re.M | re.S)
        return m.group(1) if m else ''
    pat = r'`((?:[\w.\-]+/)+[\w.\-*]*\.[A-Za-z0-9]+|(?:[\w.\-]+/)*shots/\*)`'   # `*` після імені: файл з крапки (`tools/.gitignore`) теж оголошується (QR 08.10.2026)
    # `<тека>/shots/*` — маска теки примірок (tools/claude-code/SHOTS.md): знімки народжуються й видаляються, їх індекс — shots/README.md (QR CC-9, 11.10.2026); інші `тека/*` — не маски (`claude/*` — гілка)
    decl = sorted(set(re.findall(pat, txt)))
    masks = [d for d in decl if '*' in d]
    exact = [d for d in decl if '*' not in d]

    # G24 — дубль імені поза archive/
    print('\n[G24] дубль імені в живому дереві (поза archive/)')
    seen = {}
    for r in files:
        if r.split('/')[0] != 'archive' and r.endswith(('.md', '.py', '.js', '.html')):
            seen.setdefault(os.path.basename(r), []).append(r)
    dups = {n: ps for n, ps in seen.items() if len(ps) > 1 and n != 'README.md'}
    for n, ps in sorted(dups.items()):
        if n == 'index.html' and sorted(ps) == ['docs/index.html', 'index.html']:
            # перехід Р-7: сайт у docs/ зібрано, старий сайт кореня ще живий до переїзду хостингу (EquipLens S37)
            warn(f'`index.html` — корінь і docs/: перехід Р-7 — старий сайт кореня прибрати з переїздом хостингу')
            continue
        fail(f'`{n}` — {len(ps)} копії: {", ".join(ps)}')
    if not dups:
        ok('дублів імен немає')

    # G1 — «живе доки» у шапці кожного .md поза archive/
    print('\n[G1] рядок «живе доки» у шапці')
    mdl = [r for r in files if r.endswith('.md') and r.split('/')[0] != 'archive']
    badl = [r for r in mdl if not any('живе доки' in l for l in
            open(os.path.join(root, r), encoding='utf-8').read().split('\n')[:5])]
    for r in badl:
        fail(f'{r} — немає «живе доки» у перших 5 рядках (wsd 1.8)')
    if not badl:
        ok(f'усі {len(mdl)} .md поза archive/ мають «живе доки»')

    # G3 — покриття індексом в обидва боки
    print(f'\n[G3] покриття {os.path.basename(ip)} — файл ⟂ оголошення')
    body = [r for r in files if r.split('/')[0] in P_LIVE
            and os.path.basename(r) != 'README.md' and r != os.path.relpath(ip, root)]
    und = [r for r in body if r not in exact and not any(fnmatch.fnmatch(r, m) for m in masks)]
    for r in und:
        fail(f'{r} — не оголошений в індексі продукту (wsd 1.1)')
    g3 = bool(und)
    for d in exact:
        if d not in files:
            where = live_names.get(os.path.basename(d))
            if where:
                warn(f'{d} — оголошений, у репо нема; лежить у --live ({where}) — транспорт у репо')
            else:
                fail(f'{d} — ОГОЛОШЕНИЙ, файлу немає. Втрата, не архівація (wsd 1.10)')
            g3 = True
    for m in masks:
        hit = sorted(r for r in files if fnmatch.fnmatch(r, m))
        if not hit:
            fail(f'маска {m} — жодного файлу (живий = найбільший номер, gov 12.20)'); g3 = True
        else:
            print(f'  ⓘ маска {m} → живий {hit[-1]} (кандидатів {len(hit)})')
    if not g3:
        ok(f'{len(body)} файлів ⟂ {len(exact)} оголошень + {len(masks)} масок — збігаються')

    # G10 — живі самері: стеля 2, кожне оголошене
    print('\n[G10] живі самері — стеля 2 (wsd 1.8)')
    sdecl = re.findall(pat, sect('самері'))
    sfiles = [r for r in files if r.startswith('sessions/') and 'session_summary' in r]
    if len(sdecl) > 2:
        fail(f'оголошено живими {len(sdecl)} самері, стеля 2')
    extra = [r for r in sfiles if r not in sdecl]
    for r in extra:
        fail(f'{r} — у sessions/, але не оголошене живим: на архів (archive/summaries/)')
    if len(sdecl) <= 2 and not extra:
        ok(f'оголошено {len(sdecl)} · у sessions/ {len(sfiles)}')

    # G14 — черга продукту: оголошена, існує, у стелі
    print('\n[G14] черга продукту — стеля Lens_INDEX §5 ядра: пункти й вік (CQ-1) · рядок > Q_ROW знаків (BRIEF-1)')
    qd = re.findall(pat, sect('Черга'))
    if len(qd) != 1:
        fail(f'розділ «Черга» оголошує {len(qd)} файл(ів), треба рівно 1')
    else:
        qp = os.path.join(root, qd[0])
        if not os.path.exists(qp):
            fail(f'{qd[0]} — черги немає')
        else:
            n = os.path.getsize(qp)
            qt = open(qp, encoding='utf-8').read()
            q = queue_open(qt)
            q_long(qt, f'{qd[0]}: ')
            old = [i for i, a in q if a is not None and a > Q_AGE]
            if not q:
                print(f'  ⓘ {qd[0]}: таблиці з `id` нема — лічильник пунктів не застосовний ({n} B, байти — лише ⓘ)')
            elif len(q) > Q_MAX or old:
                warn(f'{qd[0]}: відкритих {len(q)} (стеля {Q_MAX}) · старших за {Q_AGE} дн.: {len(old)} {old[:5]} — спершу виконати, розрізати або відкласти з датою (CQ-1)')
            else:
                ok(f'{qd[0]}: відкритих {len(q)} ≤ {Q_MAX} · старших за {Q_AGE} дн. нема ({n} B — ⓘ)')


# ────────────────────────────────── HTML ──────────────────────────────────

def html(path):
    print(f'\n=== HTML-ГЕЙТИ · {os.path.basename(path)} ===')
    src = open(path, encoding='utf-8').read()

    # H1 — node --check
    print('\n[H1] node --check по inline-скриптах')
    blocks = [m for m in re.finditer(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', src, re.S)]
    if not blocks:
        warn('inline-скриптів не знайдено')
    for i, m in enumerate(blocks, 1):
        code = m.group(1)
        if not code.strip():
            continue
        with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as tf:
            tf.write(code); tmp = tf.name
        r = subprocess.run(['node', '--check', tmp], capture_output=True, text=True)
        os.unlink(tmp)
        if r.returncode == 0:
            ok(f'скрипт #{i} ({len(code.splitlines())} рядків)')
        else:
            fail(f'скрипт #{i}: {r.stderr.strip().splitlines()[0] if r.stderr else "?"}')

    # H2 — баланс тегів
    print('\n[H2] баланс тегів')
    for tag in ('div', 'span', 'button', 'a', 'svg', 'style', 'script'):
        o = len(re.findall(rf'<{tag}[\s>]', src))
        c = len(re.findall(rf'</{tag}>', src))
        if o == c:
            ok(f'{tag}: {o}/{c}')
        else:
            warn(f'{tag}: {o}/{c} — розбіжність. Літерали в JS-шаблонах дають '
                 f'легітимну різницю: звірити з попереднім білдом, не з нулем')

    # H3 — A69 dark-твін
    print('\n[H3] A69 dark-твін-паритет')

    # Г-5: судимо РОЗІБРАНИЙ CSS без коментарів, не сирий src.
    # Причина: пояснювальний коментар, що НАЗИВАЄ селектор, читався як його наявність.
    css = ''.join(re.findall(r'<style[^>]*>(.*?)</style>', src, re.S))
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)

    # Г-3: межа блоку — баланс дужок, не нежадібний регекс.
    # Старий `[\s\S]*?\n}` завершував @media на ПЕРШІЙ дужці з нульової колонки
    # і «ковтав» увесь файл — тому близнюк знаходився завжди (хибний ✓).
    def _media_dark(s):
        out, pat = [], re.compile(r'@media[^{]*prefers-color-scheme\s*:\s*dark[^{]*\{')
        for m in pat.finditer(s):
            i, dep = m.end(), 1
            while i < len(s) and dep:
                if s[i] == '{': dep += 1
                elif s[i] == '}': dep -= 1
                i += 1
            out.append(s[m.end():i-1])
        return ''.join(out)

    media = _media_dark(css)
    dark = set(re.findall(r'\[data-theme=["\']?dark["\']?\]\s*([^\{,]+)\{', css))
    # Г-7: збіг по підрядку != збіг сутності. `.mny` "знаходиться" всередині `.mny-x`,
    # тому близнюк доводиться лише зі знаком межі селектора ({ або ,).
    miss = [s.strip() for s in dark if s.strip()
            and not re.search(re.escape(s.strip()) + r'\s*[{,]', media)]
    if not dark:
        warn('правил [data-theme=dark] не знайдено')
    elif miss:
        for s in miss[:12]:
            fail(f'немає auto-dark близнюка: {s}')
        if len(miss) > 12:
            fail(f'…і ще {len(miss)-12}')
    else:
        ok(f'усі {len(dark)} dark-правил мають близнюк у @media')

    # H4 — голі імена класів
    print('\n[H4] голі класи без префікса (звіт)')
    naked = sorted(set(re.findall(r'\.([a-z]{2,6})\s*\{', src)))
    generic = [c for c in naked if c in ('sec', 'row', 'box', 'item', 'card', 'lbl',
                                         'sweep', 'title', 'val', 'btn', 'list', 'head')]
    if generic:
        warn(f'загальні імена без префікса: {", ".join(generic)} — ризик колізії (b26_1 §4)')
    else:
        ok('загальних імен-гачків не знайдено')


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    if sys.argv[1] == 'selftest':   # зуби окремих правил гейта на фікстурах (CQ-3 G17 (д), 06.12.2026); LV_INJECT=stray — суддя сліпий → ✗
        base = "# Ч\n\n## Відкрите\n\n| id | що | дата |\n|---|---|---|\n| `A-1` | а | 01.12.2026 |\n"
        T = [('G17 (д): рядок у «Відкрите» → тиша', base, []),
             ('G17 (д): рядок поза «Відкрите» → ⚠', base + "\n## Склад пакетів\n\n| `B-2` | б | 01.12.2026 |\n", ['B-2']),
             ('G17 (д): розділ «не рахуються» → тиша', base + "\n## Члени пакетів (не рахуються)\n\n| `C-3` | в |\n", []),
             ('G17 (д): «закрито» поза «Відкрите» → тиша', base + "\n## Архів\n\n| `D-4` | г | закрито |\n", []),
             ('G17 (д): черга без «## Відкрите» → тиша', "| `E-5` | е |\n", []),
             ('G17 (д): карта кроків усередині «Відкрите» → тиша', base + "\n### A-1 · карта кроків\n\n| `A-1` | **1** | крок |\n", [])]
        bad = 0
        for n, t, want in T:
            got = [] if os.environ.get('LV_INJECT') == 'stray' else queue_stray(t); good = got == want; bad += not good
            print(('✓ ' if good else '✗ ') + n + ('' if good else f' (вийшло {got})'))
        print(f'─── Lens_validate selftest: {len(T) - bad}/{len(T)} ───'); sys.exit(1 if bad else 0)
    if sys.argv[1] == '--gov':
        args = sys.argv[2:]
        while '--live' in args:
            i = args.index('--live')
            if i + 1 >= len(args):
                print('--live потребує теки'); sys.exit(2)
            LIVE_DIRS.append(args[i + 1]); del args[i:i + 2]
        while '--repo' in args:
            i = args.index('--repo')
            if i + 1 >= len(args) or '=' not in args[i + 1]:
                print('--repo потребує ІМ\'Я=тека'); sys.exit(2)
            k, v = args[i + 1].split('=', 1); REPO_ROOTS[k] = v; del args[i:i + 2]
        gov(args[0] if args else '.')
    elif sys.argv[1] == '--product':
        args = sys.argv[2:]
        while '--live' in args:
            i = args.index('--live')
            if i + 1 >= len(args):
                print('--live потребує теки'); sys.exit(2)
            LIVE_DIRS.append(args[i + 1]); del args[i:i + 2]
        product(args[0] if args else '.')
    elif sys.argv[1] == '--html':
        if len(sys.argv) < 3:
            print('потрібен шлях до .html'); sys.exit(2)
        html(sys.argv[2])
    else:
        print(__doc__); sys.exit(2)
    print(f'\n─── ПІДСУМОК: ✓ {ok_n} · ⚠ {warn_n} · ✗ {fail_n} ───')
    sys.exit(1 if fail_n else 0)


if __name__ == '__main__':
    main()
