#!/usr/bin/env python3
# живе доки: агент Claude Code читає канон ядра й продуктів. Дім — lens-governance:tools/claude-code/ (бриф DOC-1, «так» Konst 10.10.2026, QR CC-7).
"""Здоров'я документів — скільки коштує їх ЧИТАТИ в Claude Code (не цілісність канону: її тримає гейт kernel/Lens_validate.py).
Мірки (замінили G6 «120 / 200 КБ» Project-епохи, взяті без заміру):
  M1 щосесійне — CLAUDE.md кореня і профіль (tools/claude-code/PROFILE.md) ≤ 200 рядків (code.claude.com/docs/en/memory, 10.10.2026)
     і ≤ 20 000 знаків (AE S134, пропуск Konst: «чому я дізнаюсь лише з аудиту?» — CLAUDE.md AE мав 120 рядків, але 33 тис. знаків: рядок-абзац
     по 1–3 тис. знаків, мірка рядками сліпла; 20 000 ≈ 200 рядків по 100 знаків — число агента, не замір). Стеля документації: файл, що
     вантажиться за потребою (CLAUDE.md репо в підтеці робочої теки — так у хмарній сесії з кількома репо), обрізається понад 40 000 знаків
     у вікні 200K і 150 000 у вікні 1M (code.claude.com/docs/en/memory «Claude ignores the end of my subdirectory CLAUDE.md», 07.11.2026).
  M2 старт цілком — черга (*_CHERGA.md), живі самері (sessions/*summary*.md) і найновіше самері не-Lens (docs/summary/) ≤ 25 КБ
  M3 розділ (# / ## / ###) ≤ 16 КБ ≈ 5 тис. токенів — точкове читання платить за розділ; не міряє історію (той самий список, що M5)
     · від 95 % стелі — ⓘ «розділів біля стелі N, найтісніший — запас N Б» одним рядком (SYN-1 т4, 07.12.2026: правка на 1 Б ламала гейт без попередження)
     і розділ, що на ≥ 80 % — один блок коду для копіювання (блок неподільний, його беруть цілим)
     (M2 · M3 — числа агента 10.10; звірено 10–18.10: 8+ сесій QR · AE · ядра, точність doc_health 84 % — журнал гачків §0;
     ліміт Read CLI 25 тис. токенів, застосунок ПК — 10 тис.: github.com/anthropics/claude-code/issues/40357, 19.10.2026 — звіт користувачів)
  M4 файл > 80 КБ — лише з «читається коли» в шапці: одним Read його не взяти (ліміт 25 тис. токенів ≈ 80–100 КБ укр. тексту, замір 10.10)
  M5 мертві шляхи — `шлях/зі/слешем.розш` у живому .md, якого нема в репо (ні від кореня, ні від теки документа, ні як хвіст
     наявного шляху: `data/x.json` = `site/data/x.json`). Не перевіряє: історію (archive/ · sessions/ · summary/ · journal/ · DECISIONS ·
     AUDIT · HOOK_JOURNAL · ADOPTIONS · FINDINGS; розділи із заголовком «переїзд/старий/історія/було»), блоки коду ```, `Репо:шлях`,
     голі назви (їх ловить handoff_check у самері), у ядрі — tools/claude-code/ (описує шляхи продуктів). Майбутній файл — у «лапках», не в бектиках.
     Чому (пропуск Konst 18.10.2026, AE S90): README і ARCHITECTURE протухли з 02.10, і жодна перевірка не бачила; практика — детермінована
     перевірка посилань у документах (hyperhive check-doc-refs; lychee: виключення за шляхом, блоки коду не перевіряються, 18.10.2026).
  M6 черга відстала — пункт, який живе самері позначило закритим (`ID` ✅ · `ID` — закрито), у черзі досі відкритий (`queue_open`
     ядра). Позначка — одразу після `id`, як ключове слово «closes #N» у GitHub/GitLab: «`ID`: підкрок ✅» — не закриття
     (пропозиція агента, «так» Konst 18.10.2026, AE S90).
  M7 мертва адреса в межах файла — складена `§N-x` / `§N.M` / `§N(…)` у живому .md з ≥ 3 заголовками «§N», а заголовка §N нема і поруч не названо
     чужого документа (ім'я файла, wsd, самері, «Бібліотека §…»). Чому (аудит маніфесту стендів 19.10.2026): п'ять `§13-*` вели в нікуди — M5 бачить шляхи,
     не адреси; практика — звірка адреси з заголовками того ж файла, блоки коду — геть (lychee «anchors», 19.10.2026; наші § — текст, не посилання).
  M8 правило без перевірки — у документі, що оголошує форму «Кожне правило — **Правило** · … **Як перевірити**» (маніфест стендів §3), розділ
     (## / ###), де «**Правило» більше, ніж «Як перевірити», і нема `K2:n/a`. Чому (💡 Konst 19.10.2026, бриф SB-1 Х6): правило без способу
     перевірки виконується «на око»; Х3–Х4 перепису пропустили шість таких (§1 · §3-п.15 · §8.1 · §8.2 · §8.9 · §8.10) — побачив лише замір.
     Практика — системна інженерія NASA: метод перевірки (inspection · analysis · demonstration · test) називається, коли вимогу пишуть
     (LSU / NASA «Writing Requirements» L22.02; NTRS 20110008330 Ares I-X, 19.10.2026).
  M9 прилад без згадки — файл приладу (tools/ · .claude/ · .github/, не .md), чиє ім'я (без розширення) не згадує жоден живий .md.
     Чому (Konst AE S103: «чи знала б наступна сесія про все, що ми зробили?»): M5 ловить документ без файла, а файл без документа —
     ні; новий прилад, не вписаний у карту репо, наступний агент не знайде й збудує вдруге. Перший прогін 24.10: ядро 0, AE 2 справжні.
  M23 файл ядра без дверей — tools/ · kernel/, який не називають двері ядра (CLAUDE.md · CLAUDE_CODE.md · індекс кукбуку · Lens_INDEX.md) ні прямо,
     ні через документ, на який вони ведуть (не черга · аудит · бриф · самері). Чому (Konst QR-Lens CC-25, 20.12.2026, FIND-1): M9 пускає згадку
     будь-де, а агент іншого продукту заходить лише дверима. Ескізи Sonnet і Sol (QR-Lens:reviews/xreview/), зведення — doc_health:doors.
  M25 прилад без моменту запуску — описаний, але його не кличе ні код, ні гейт CLAUDE.md, ні команда в живому .md (`unlaunched`); тест без гейту — ⚠
     скрізь, ручний прилад — ⚠ у ядрі, ⓘ одним рядком у продукті; новий — ✗ у коміті (`commit_files.py` п. 9). Konst QR CC-28, 22.12.2026; ідея Routes.
  M10–M12 кукбук машиною (Konst AE S129: «машина, яка працює на нас»; замір 05.11.2026 — 132 рецепти, без дати джерела 88; черга ядра AUTO-1 (г)).
     Рецепт — розділ «## A<N>.» / «## T<N>.» у файлі *cookbook*.md теки cookbook/; вік рядка — git blame --line-porcelain (час коміту), зведений
     по розділу, не ручне поле (Mintlify «Documentation linting», червень 2026; blame line-porcelain — oneuptime 24.01.2026, звірено 05.11.2026).
  M10 рецепт без дати джерела — лише свіжозмінений (≤ 14 днів); «**Прецедент:** <продукт · batch>» — внутрішнє джерело, дати не треба (Konst AE S129): правиш рецепт — додай «джерело, ДД.ММ.РРРР»; старі 88 разом — шум
     (hve-core documentation-maintenance: на зміні — лише змінені файли, повний прохід — окремо, 05.11.2026).
  M10–M11 — лише рядки з відомим віком: обрізаний клон (shallow) дає граничний коміт на все старше → такі рядки не міряються.
  M11 рецепт не чіпали > 180 днів → «звір зі світом» (платформи міняються; 180 — число агента S129, не замір; hve-core типово 90).
  M12 посилання A<N> / T<N> у томах і індексі кукбука (не в лотку delta_running) на рецепт, якого нема й не названо «зарезерв…» поруч з номером.
  M13 копія між щосесійними файлами — те саме речення (≥ 4 спільні послідовності по 5 слів, тобто ≥ 8 слів поспіль) у двох різних файлах,
     що приходять у кожну сесію: профіль (блок text у tools/claude-code/PROFILE.md) · CLAUDE.md ядра · CLAUDE.md репо · .claude/rules/*.md без
     `paths:`; у ядрі ще й шаблон tools/claude-code/templates/CLAUDE_template.md (з нього народжуються нові CLAUDE.md). Дім — загальніший файл
     (профіль → CLAUDE.md ядра → репо); свідомий виняток — `<!-- copy-ok: причина -->` у тому ж рядку. Плюс: правило з `paths:`, на яке не
     вказує CLAUDE.md репо → ⚠ (вантажиться лише на Read · Write · Edit і `cat` / `head` одного файла, не на Grep — code.claude.com/docs/en/memory,
     12.11.2026; агент, що лише грепає, правила не отримає). Ядра поруч нема (../lens-governance, /tmp/lens-governance, $LENS_KERNEL) → ⓘ, не ✓.
     Чому (Konst AE S142: «дивно, що ми цього раніше не помічали»): Fable FAB-1 10.11 знайшов правило аудиту в 6 місцях і «іншу модель» у 5
     (sessions/FAB-1/FAB-1_frame.md Б1 · Б3 · Б4) — рецепт дав, приладу ні; за 2 дні нічого не внесено, а CLAUDE.md AE переріс 20 тис. знаків.
     Практика — w-shingling (Broder; «Mining of Massive Datasets» гл. 3: шингл 5–9 слів, менший дає хибні збіги — infolab.stanford.edu/~ullman/mmds/ch3.pdf,
     12.11.2026); беремо шингли без minhash / LSH — файлів кілька, пряме порівняння миттєве. Замір 12.11 на ядрі й AE (кожне влучання
     переглянуто): шингл 5 і поріг 4 — 8 справжніх, 0 хибних; поріг 3 — ще 2 справжніх і 2 хибних (усталений зворот «у звіті одразу після «що ти
     побачиш»» — 7 слів; перелік тих самих шляхів-вказівників); порівняння трьох способів на стані «до» (294c7c5): звичайні слова · поріг 4 — 14 справжніх, 0 хибних;
     бектик одним словом · поріг 3 — 3–4 хибних і 4 пропуски; заглушка замість бектика — губить копії, де код щільно в тексті. Перефраз і збіг ≤ 7 слів не ловить.
  M14 копія щосесійного шару (як у M13) у будь-якому документі репо (.md з git ls-files) — ⚠: шар і так приходить щосесії, тут вказівник.
  M15 дослівний дубль між двома документами — ⓘ у рядку (старий борг; дім — назвати одному), перелік — --list. Обидва — без знімків і журналів
     (SNAP: самері, аудит, рішення, черга, журнал гачків, файли з датою в імені, archive/ · sessions/ · site/), без `коду`, шляхів і заголовків
     (вказівник на дім — не копія). Сторож коміту commit_files п. 12 — ✗ на нову копію в доданих рядках. Замір 13.11 (AE S143): ядро — M14 8 · M15 65,
     AE — M14 6 · M15 38; хибні до зрізу шляхів — 12 (усі «`шлях` «розділ»»), після — 0 у вибірці 9 з 14. Konst AE S143: «думав, що він працює на весь репо».
  M17 черга не-Lens (`docs/CHERGA.md`) — та сама мірка CQ-1, що G17 / G14 для ядра й Lens (`Lens_validate`: queue_open · Q_MAX · Q_AGE · Q_ROW):
     пункт «Відкрите» старший за 30 дн., пунктів > 12, рядок > 2000 знаків → ⚠. Чому (AE S156, іспит нового агента): черга AE виросла до 67 КБ, злитий пункт
     `AE-PORT` · `AE-HDR` — 31 день без ⚠: `--gov` AE не бачить (AE поза Lens), env_check AE черги не міряв, `queue_open` злитого рядка не бачив.
  M18 вказівник «S<N> §0 п.K» — у §0 самері S<N> цього репо такого пункту нема (WARN-1 (4-б), іспит 27 EquipLens S41: нове самері рве нумерацію).
  M19 шапка живого .md (до першого «## ») називає більше однієї версії «vN · дата» / «версія: N · дата» — історія в журнал змін чи git log (Konst 24.11.2026; зразок Routes:tools/lint_repo.py правило 16).
  M20 дерево «## Дерево» карти репо ≠ верхній рівень git ls-files (обидва боки; друге коло — лише «назване існує»; `<!-- tree-skip: … -->`) (EquipLens S45, TREE).
  M22 наголос великими (НЕ · ЛИШЕ · ДО …) у файлах правил — ⚠ у ядрі, ⓘ у продукті; ліки `caps --fix` (Konst EquipLens S69, 10.12.2026).
  M24 (ARCH-1, Konst 20.12.2026, варіант В) PWA-білд продукту (`docs/index.html` поруч із `manifest.json`) > PWA_TREE_KB без дерева джерел
     (теки `src/` чи рядка «джерела:» в ARCHITECTURE) — лише ⓘ «див. рецепт A133», не ⚠. Реєстр винятків PWA_TREE_EXEMPT (QR-Lens — Konst 18.10:
     «не чіпай те, що працює»); продукт без реєстру — рядок «дерево: виняток — причина» у CLAUDE.md чи ARCHITECTURE.
  M26 мертва адреса `Репо:шлях` — файла нема в репо, що є поруч (робоче дерево чи origin/main) → ⓘ на старті з новою адресою; ліки — `links --fix`
     (міняє лише певне: закритий бриф `…BRIEF_<ID>_closed.md` чи той самий файл в archive/; решта — кандидат, руками). Чому (EquipLens S89, 22.12.2026,
     Konst «приймемо з підсиленням»): ядро перенесло 3 брифи в архів, 4 адреси в продукті вели в нікуди, гейт мовчав — M5 пропускав усе з двокрапкою.
     Світ: lychee судить посилання на головну гілку й каже, коли файл переїхав (lychee.cli.rs/recipes/remap-github-commit, 22.12.2026); нову адресу
     між репо не підказує ніхто — беремо іменну формулу архіву. Нову мертву адресу в коміті спиняє commit_files п. 19.
  ⓘ самері ≥ 80 % стелі M2 — «на переїзді нове самері» (WARN-1 (3)).
Лише ⚠ (не блокує): один рядок для env_check; адреси — --list.
  python3 doc_health.py [<репо>] [--list] | links [<репо>] [--fix] | selftest
"""
import os, re, shutil, subprocess, sys, tempfile

M1_LINES, M2_KB, M3_KB, M4_KB = 200, 25, 16, 80
M3_NEAR = 0.95   # SYN-1 т4: від цієї частки стелі розділу — «ⓘ запас N Б»
M2_EARLY = 0.8   # WARN-1 (3), EquipLens S41: самері ≥ 80 % стелі → ⓘ «на переїзді — нове самері» (S40 росло до 132 КБ: ⚠ прийшло запізно)
M1_CHARS, M1_CAP = 20000, 40000
M10_DAYS, M11_DAYS = 14, 180
PWA_TREE_KB = 200   # M24: ставка агента — QR: шаблон сайту 577 КБ (замір 18.10 і 20.12), сторінка з даними 2,8 МБ; EquipLens не міряно (нема доступу) — уточнити заміром
PWA_TREE_EXEMPT = {'qr-lens': 'Konst 18.10.2026: «не чіпай те, що працює» (ARCH-1)'}   # реєстр свідомих винятків: ім'я теки репо (нижній регістр) → причина


def files(root):
    out = subprocess.run(['git', '-c', 'core.quotePath=false', 'ls-files', '*.md'], cwd=root, capture_output=True, text=True).stdout.split()
    return [f for f in out if not f.startswith(('archive/', 'reviews/')) and '/journal/' not in '/' + f]   # reviews/ — звіти моделей (review_store.py), не документи   # journal/ — архів ротації журналу гачків, читається грепом (18.10.2026: 73 КБ дало хибне M3)


def scan(root):
    found = []   # (мірка, файл, що)
    nl = sorted(f for f in files(root) if f.startswith('docs/summary/') and f.endswith('.md'))
    newest_nl = max(nl, key=lambda f: (re.findall(r'\d{4}-\d{2}-\d{2}', f) or [''])[0] + (re.findall(r'_s(\d+)\.md$', f) or ['0'])[0].zfill(3)) if nl else None
    ss = [f for f in files(root) if f.startswith('sessions/') and 'summary' in f]   # EquipLens S42: ранній ⓘ — лише найновішому самері (попереднє вже має наступника)
    newest_ss = max(ss, key=lambda f: int((re.findall(r'_(?:S|CC)(\d+)', f) or ['0'])[0])) if ss else None
    for f in files(root):
        p = os.path.join(root, f)
        if not os.path.isfile(p): continue
        txt = open(p, encoding='utf-8', errors='replace').read(); kb = len(txt.encode()) / 1024
        if f in ('CLAUDE.md', 'tools/claude-code/PROFILE.md'):
            n = txt.count('\n') + 1
            if n > M1_LINES: found.append(('M1', f, f'{n} рядків > {M1_LINES}'))
            elif len(txt) > M1_CHARS: found.append(('M1', f, f'{len(txt)} знаків > {M1_CHARS} ({n} рядків — довгі рядки-абзаци; стеля обрізання {M1_CAP})'))
        whole = f in ('CLAUDE.md', 'tools/claude-code/PROFILE.md') or bool(WHOLE_Q.search(f)) or (f.startswith('sessions/') and 'summary' in f) or f == newest_nl   # не-Lens: лише найновіше самері читається на старті (AE S91)
        if whole and f not in ('CLAUDE.md', 'tools/claude-code/PROFILE.md') and kb > M2_KB:
            found.append(('M2', f, f'{kb:.0f} КБ > {M2_KB} — читається цілком на старті'))
        elif whole and 'summary' in f and kb >= M2_KB * M2_EARLY and (not f.startswith('sessions/') or f == newest_ss):   # WARN-1 (3): ранній поріг — нове самері плануємо, а не вимушує ✗ храповика (commit_files п.14)
            found.append(('ⓘ', f, f'самері {kb:.1f} КБ ≥ {M2_EARLY:.0%} стелі {M2_KB} — на переїзді нове самері (`sessions/README.md`)'))
        if whole: continue   # читається цілком за задумом — розмір розділу не важить, стережуть M1/M2 (перший прогін 10.10: профіль і черга — 2 хибних M3)
        for head, b in m3_sections(f, txt):
            if b / 1024 > M3_KB: found.append(('M3', f, f'розділ {b / 1024:.0f} КБ «{head[:60].strip()}»'))
            elif b >= M3_NEAR * M3_KB * 1024 and not os.environ.get('DH_INJECT') == 'near':   # SYN-1 т4 (07.12): правка на 1 Б ламала гейт без попередження → запас наперед; зуб DH_INJECT=near
                found.append(('M3N', f, f'запас розділу {M3_KB * 1024 - b} Б «{head[:40].strip()}» (≥ {M3_NEAR:.0%} стелі {M3_KB} КБ)'))
        if kb > M4_KB and 'читається' not in '\n'.join(txt.splitlines()[:12]).lower():
            found.append(('M4', f, f'{kb:.0f} КБ без «читається коли» — одним Read не взяти'))
    found += dead_paths(root)
    found += history_route(root)
    found += tree_check(root)
    found += queue_behind(root)
    found += queue_ceiling(root)
    found += dead_sections(root)
    found += unchecked_rules(root)
    found += orphan_tools(root)
    found += doors(root)
    found += launches(root)
    found += hook_rows(root)
    found += cookbook(root)
    found += copies(root)
    found += s0_pointers(root)
    found += pwa_tree(root)
    found += spread(root)
    found += head_versions(root)
    found += caps_emphasis(root)
    return found


def head_versions(root):
    """M19 (Konst 24.11.2026, ядро AUDIT: «шапки не роздувались»; зразок — Routes:tools/lint_repo.py правило 16, 24.11; практика — історія
    версій у журналі змін і VCS, не в шапці: keepachangelog.com 1.1.0, gnu.org «Change Log Concepts», 24.11.2026): шапка живого .md (рядки
    до першого «## »: #, >, _…_, порожні) називає лише поточну версію. Версія — «v<N>» або «версія: <N>» з датою поруч; > 1 → ⚠.
    Архів, самері, журнали — не судяться."""
    out = []
    for f in files(root):
        if not f.endswith('.md') or f.startswith(('archive/', 'sessions/', 'docs/summary/', 'reviews/')) or '/journal/' in f or re.search(r'(?i)HISTORY|CHANGELOG', f): continue
        head = []
        try:
            for ln in open(os.path.join(root, f), encoding='utf-8', errors='replace'):
                if ln.startswith('## ') or not (ln.strip() == '' or ln.lstrip().startswith(('#', '>', '_'))): break
                head.append(ln)
        except OSError: continue
        h = re.sub(r'`[^`]*`|KERNEL v\d+', '', ''.join(head))   # штамп ядра «KERNEL vN» — не версія документа
        vs = re.findall(r'(?i)(?<![\w.])(?:v|версія:?\s*\**)\s*\d+(?:\.\d+)?\**\s*(?:·|\()\s*\d{2}\.\d{2}', h)
        if len(vs) > 1: out.append(('M19', f, f'у шапці {len(vs)} версій — лишити поточну, історію — у журнал змін чи git log'))
    return out


SH_N, SH_MIN = 5, 4
def _kernel(root):
    none = os.environ.get('LENS_KERNEL') == 'none'   # selftest: детерміновано — лише саме репо
    for k in ((root,) if none else (os.environ.get('LENS_KERNEL', ''), root, os.path.join(root, '..', 'lens-governance'), '/tmp/lens-governance')):
        if k and os.path.isfile(os.path.join(k, 'tools/claude-code/PROFILE.md')): return os.path.realpath(k)
    return None

def _units(path, text_block=False):
    """(номер рядка, рядок) — без блоків коду; профіль — лише вміст блоку ```text."""
    out, code = [], False
    for i, l in enumerate(open(path, encoding='utf-8', errors='replace').read().split('\n'), 1):
        if l.startswith('```'):
            code = not code; continue
        if code == text_block: out.append((i, l))
    return out

def _sh(l):
    w = re.findall(r'\w+', re.sub(r'<!--.*?-->', ' ', l).lower())
    return {' '.join(w[i:i + SH_N]) for i in range(len(w) - SH_N + 1)}

def copies(root):
    """M13: копії між файлами, що приходять у кожну сесію (правила — шапка файла)."""
    k = _kernel(root); found = []
    own = os.path.realpath(root) == k
    src = []   # (ранг дому: менший — загальніший, ім'я, шлях, профіль?)
    if k:
        src += [(0, 'профіль', os.path.join(k, 'tools/claude-code/PROFILE.md'), True), (1, 'CLAUDE.md ядра', os.path.join(k, 'CLAUDE.md'), False)]
        if own: src.append((2, 'шаблон CLAUDE.md', os.path.join(k, 'tools/claude-code/templates/CLAUDE_template.md'), False))
    top_p = os.path.join(root, 'CLAUDE.md'); top = open(top_p, encoding='utf-8').read() if os.path.isfile(top_p) else ''
    if not own and top: src.append((2, 'CLAUDE.md', top_p, False))
    rd = os.path.join(root, '.claude', 'rules')
    for f in sorted(os.listdir(rd)) if os.path.isdir(rd) else []:
        if not f.endswith('.md'): continue
        t = open(os.path.join(rd, f), encoding='utf-8').read()
        if re.match(r'---\n(?:.*\n)*?paths:', t):
            if f not in top: found.append(('M13', f'.claude/rules/{f}', 'правило з paths: — на нього не вказує CLAUDE.md (вантажиться лише на Read · Edit · cat, не на Grep)'))
        else: src.append((2, f'.claude/rules/{f}', os.path.join(rd, f), False))
    U = [(r, n, [(i, _sh(l)) for i, l in _units(p, prof) if 'copy-ok' not in l]) for r, n, p, prof in src if os.path.isfile(p)]
    for a in range(len(U)):
        for b in range(a + 1, len(U)):
            (ra, na, ua), (rb, nb, ub) = U[a], U[b]
            if not own and rb < 2: continue   # профіль ⟂ CLAUDE.md ядра — справа сесії ядра, не продукту
            for i, sa in ub:
                best = max(((len(sa & sb), j) for j, sb in ua if sa & sb), default=(0, 0))
                if best[0] >= SH_MIN: found.append(('M13', f'{nb}:{i}', f'копія {na}:{best[1]} ({best[0]} збігів по {SH_N} слів) — дім: {na}, тут — вказівник'))
    if not k: found.append(('ⓘ', '', 'ядра поруч нема — копії з профілем і CLAUDE.md ядра не міряно'))
    return found

# M14 · M15 (AE S143, Konst: «думав, що він працює на весь репозиторій — і на продукт, і на ядро»): M13 бачив лише щосесійні файли, а копії профілю
# в REPO_FRAME.md і CLAUDE_CODE.md знайшов лише аудит за $25. Тепер — кожен документ репо (.md з git ls-files), крім знімків і журналів, де цитата — норма.
# Практика: mdsmith MDS037 (pkg.go.dev/github.com/jeduden/mdsmith, 04.2026; звірено 13.11.2026) — ті самі 5-слівні шматки з нормалізацією; MinHash / LSH не беремо
# (корпус малий, прохід 0,2 с), поріг «80 % абзацу» — теж ні: шукаємо дослівний фрагмент ≥ 8 слів усередині різних рядків, не абзац-двійник.
SNAP = re.compile(r'(^|/)(archive|reviews|sessions|node_modules|\.audit_tmp|site|docs/(summary|audit|fab|e2e)|hooks/journal)/'   # історія · звіти · дані Олі
                  r'|(AUDIT|DECISIONS|CHERGA|HOOK_JOURNAL|_HISTORY|_INDEX|_delta_running)[^/]*\.md$|SUMMARY|summary'
                  r'|20\d\d-\d\d-\d\d|(^|/)review_v\d+\.md$')   # дата в імені — знімок дня, не правило; review_vN — нотатки огляду примірки
def _docs(root):
    out = subprocess.run(['git', '-c', 'core.quotePath=false', 'ls-files', '--', '*.md'], cwd=root, capture_output=True, text=True).stdout.split('\n')
    return [f for f in out if f and not SNAP.search(f)]

def _layers(root):
    """Щосесійні шари (як у M13): профіль · CLAUDE.md ядра · CLAUDE.md репо · .claude/rules без paths:. (ім'я, шлях, профіль?)"""
    k = _kernel(root); own = k and os.path.realpath(root) == k; L = []
    if k: L += [('профіль', os.path.join(k, 'tools/claude-code/PROFILE.md'), True), ('CLAUDE.md ядра', os.path.join(k, 'CLAUDE.md'), False)]
    if not own and os.path.isfile(os.path.join(root, 'CLAUDE.md')): L.append(('CLAUDE.md', os.path.join(root, 'CLAUDE.md'), False))
    rd = os.path.join(root, '.claude', 'rules')
    for f in sorted(os.listdir(rd)) if os.path.isdir(rd) else []:
        p = os.path.join(rd, f)
        if f.endswith('.md') and not re.match(r'---\n(?:.*\n)*?paths:', open(p, encoding='utf-8').read()): L.append((f'.claude/rules/{f}', p, False))
    return [x for x in L if os.path.isfile(x[1])]

def _shp(l):
    """Шматки для M14 · M15: без `коду в бектиках`, шляхів і заголовків — посилання на дім і є бажаний вказівник, не копія (калібрування AE S143:
    «`tools/claude-code/templates/AUDIT_template.md` «Коли і скільки»» у 4 файлах давало хибне M14)."""
    if l.lstrip().startswith('#'): return set()
    return _sh(re.sub(r'`[^`]*`|\S*[\w-]/\S*|\S+\.(md|py|sh|mjs|js|json|html)\b', ' ', l))

def spread(root, only=None, old=None):
    """M14 — копія щосесійного шару в будь-якому документі репо (⚠: шар і так у контексті щосесії — тут вказівник).
    M15 — дослівний дубль між двома документами (ⓘ у рядку старту, перелік — --list: старий борг, дім — назвати одному з двох).
    only = {файл: {номери рядків}} — лише ці рядки (сторож коміту: додані рядки диффу); old = {файл: шматки файла на HEAD} — рахуються лише
    шматки, яких у файлі ще не було (правка старого рядка зі старим дублем — не нова копія; хибне AE S143 на власному коміті)."""
    import collections
    lay = _layers(root); lp = {os.path.realpath(p) for _, p, _ in lay}
    idx = collections.defaultdict(set)
    for n, p, prof in lay:
        for i, l in _units(p, prof):
            if 'copy-ok' not in l:
                for s in _shp(l): idx[s].add((n, i))
    docs = [f for f in _docs(root) if os.path.realpath(os.path.join(root, f)) not in lp]
    U = {f: [(i, _shp(l)) for i, l in _units(os.path.join(root, f)) if 'copy-ok' not in l] for f in docs if os.path.isfile(os.path.join(root, f))}
    SN = {f: {i for i, l in _units(os.path.join(root, f)) if re.match(r'\s*(?:[-*]\s+)?\*{0,2}S\d{2,3}\b|\|\s*\d{2}\.\d{2}(?:\.\d{4})?\s*\||\*\*Іспит рецепту:\*\*', l)} for f in U}   # записи-знімки (див. нижче)
    # шапка (рядки до першого «## ») — з шаблону (BRIEF_template: «живе доки · читається коли · дім»), однакова в усіх брифах: для M15 не дубль правила
    #   (AE S143: 14 із 44; практика — jscpd пропускає шаблонні блоки маркером чи регуляркою, front matter — окремо: jscpd README 4.x, cspell #3456, 13.11.2026)
    # запис-знімок у тілі (рядок сесії «- **S112 (28.10)…» · рядок журналу рішень «| 06.11 | …») — історія, як файли SNAP, не правило: для M15 не дубль (AE S143: 15 із 31)
    hd = {f: next((n for n, l in enumerate(open(os.path.join(root, f), encoding='utf-8', errors='replace'), 1) if l.startswith('## ')), 0) for f in U}
    di = collections.defaultdict(set)
    for f, us in U.items():
        for i, sh in us:
            if i >= hd[f] and i not in SN[f]:
                for s in sh: di[s].add((f, i))
    found = []
    for f, us in U.items():
        if only is not None and f not in only: continue
        for i, sh in us:
            if only is not None and i not in only[f]: continue
            if old and f in old: sh = sh - old[f]
            c = collections.Counter(h for s in sh for h in idx.get(s, ()))
            if c and c.most_common(1)[0][1] >= SH_MIN:
                (n, j), m = c.most_common(1)[0]
                found.append(('M14', f'{f}:{i}', f'копія {n}:{j} ({m} збігів по {SH_N} слів) — шар і так приходить щосесії: тут вказівник або <!-- copy-ok: причина -->')); continue
            if i < hd[f] or i in SN[f]: continue   # шапка й запис-знімок — не M15 (M14 вище їх судить)
            d = collections.Counter(h for s in sh if len(di[s]) <= 30 for h in di[s] if h[0] != f)   # > 30 місць — шаблонна фраза, не копія правила
            if d and d.most_common(1)[0][1] >= SH_MIN:
                (g, j), m = d.most_common(1)[0]
                if only is not None or (f, i) < (g, j): found.append(('M15', f'{f}:{i}', f'дубль {g}:{j} ({m} збігів по {SH_N} слів) — одне правило, один дім: другому — вказівник'))
    return found

REC = re.compile(r'(?m)^## ([AT]\d+)\.')
PREC = re.compile(r'\*{1,2}\(?Прецедент')   # і курсивом «*Прецедент: …*» — та сама форма (EquipLens S38: A63 мав курсив, M10 бив хибно)   # внутрішнє джерело — наш випадок (продукт · batch / сесія), не зовнішня сторінка: дата не обов'язкова (Konst AE S129, варіант Б — A45)
DATED = re.compile(r'\b\d{2}\.\d{2}\.20\d{2}\b|\b20\d{2}-\d{2}-\d{2}\b')
def cookbook(root, now=None):
    """M10–M12: рецепти кукбука — свіжість (git blame) і посилання між рецептами."""
    import time
    now = now or time.time(); out = []
    cb = [f for f in files(root) if '/cookbook/' in '/' + f and 'cookbook' in os.path.basename(f).lower()]
    recs, reserved, refs = set(), set(), []
    sp = subprocess.run(['git', 'rev-parse', '--git-path', 'shallow'], cwd=root, capture_output=True, text=True).stdout.strip()
    sp = sp if os.path.isabs(sp) else os.path.join(root, sp)
    shallow = set(open(sp).read().split()) if sp and os.path.isfile(sp) else set()   # граничні коміти обрізаного клону (AE S129: 52 коміти) — вік рядка з них невідомий
    for f in cb:
        txt = open(os.path.join(root, f), encoding='utf-8', errors='replace').read(); lines = txt.split('\n')
        for m in re.finditer(r'\b([AT]\d+)\b\**\s*[—–-]\s*зарезерв', txt): reserved.add(m[1])
        for m in re.finditer(r'(?m)^#{2,4} ([AT]\d+) \(cand\.\)', txt): reserved.add(m[1])   # кандидат лотка delta_running — номер зайнятий, посилання «`A121` (cand.)» живе (EquipLens S38: M12 бив хибно)
        if re.search(r'cookbook_(\d|INDEX)', f):   # тома й індекс; лоток delta_running тримає кандидатів і старі номери свідомо
            for i, l in enumerate(lines): refs += [(f, i + 1, r) for r in re.findall(r'\b([AT]\d{1,3})\b', l)]
        heads = [(i, m[1]) for i, l in enumerate(lines) for m in [REC.match(l)] if m]
        if not heads: continue
        recs.update(k for _, k in heads)
        bl = subprocess.run(['git', 'blame', '--root', '--line-porcelain', '--', f], cwd=root, capture_output=True, text=True).stdout
        ts, cur = [], {}
        for l in bl.split('\n'):   # блок рядка: шапка «<sha> …» · поля (committer-time) · «\t<текст>»
            if l.startswith('\t'): ts.append(None if cur.get('s') in shallow else cur.get('t')); cur = {}
            elif re.match(r'^[0-9a-f]{40} ', l): cur['s'] = l[:40]
            elif l.startswith('committer-time '): cur['t'] = int(l.split()[1])
        if len(ts) < len(lines) - 1: continue   # файл не в історії (новий, не закомічений) — свіжість не міряємо
        ends = [i for i, l in enumerate(lines) if re.match(r'^#{1,2} ', l)] + [len(lines)]
        for i, k in heads:
            j = min(e for e in ends if e > i); body = '\n'.join(lines[i:j]); known = [t for t in ts[i:j] if t]
            if not known: continue   # увесь рецепт — з граничного коміту: вік невідомий, не міряємо (хибне M10/M11 гірше за мовчання)
            age = (now - max(known)) / 86400
            if age > M11_DAYS: out.append(('M11', f, f'{k} не чіпали {age:.0f} дн. — звір зі світом (джерела, платформа)'))
            elif age <= M10_DAYS and not DATED.search(body) and not PREC.search(body): out.append(('M10', f, f'{k} змінено {age:.0f} дн. тому, а дати джерела нема — «джерело, ДД.ММ.РРРР»'))
    for f, n, r in refs:
        if r not in recs and r not in reserved and recs: out.append(('M12', f, f'рядок {n}: {r} — такого рецепта нема'))
    return out


def hook_rows(root):
    """M16: гачок, якого кличе диспетчер, без рядка в реєстрі «Гачки» `tools/claude-code/CLAUDE_CODE.md` (FAB-1 F3, 18.11.2026:
    реєстр відстав від шапок мовчки — рядок `review-remind` описував зняте нагадування). Лише в ядрі (є диспетчер і реєстр)."""
    disp, reg = os.path.join(root, 'tools/claude-code/hooks/lens-hooks.sh'), os.path.join(root, 'tools/claude-code/CLAUDE_CODE.md')
    if not (os.path.isfile(disp) and os.path.isfile(reg)): return []
    code = '\n'.join(l for l in open(disp, encoding='utf-8', errors='replace') if not l.lstrip().startswith('#'))
    names = sorted({n for n in re.findall(r'([A-Za-z_-]+\.(?:sh|py))', code) if os.path.isfile(os.path.join(root, 'tools/claude-code/hooks', n))})
    sec = re.search(r'(?ms)^## Гачки.*?(?=^## |\Z)', open(reg, encoding='utf-8', errors='replace').read())
    t = sec.group(0) if sec else ''
    return [('M16', f'tools/claude-code/hooks/{n}', 'гачок диспетчера без рядка в реєстрі «Гачки» CLAUDE_CODE.md — рядок: подія · що робить · зуби')
            for n in names if f'hooks/{n}' not in t]


def orphan_tools(root):
    """M9: прилад (tools/ · .claude/ · .github/), про який не каже жоден живий .md — ім'я без розширення."""
    ls = subprocess.run(['git', '-c', 'core.quotePath=false', 'ls-files', 'tools', '.claude', '.github'], cwd=root, capture_output=True, text=True).stdout.split('\n')
    tl = [f for f in ls if f and not f.endswith('.md') and '__pycache__' not in f and '/journal/' not in f and not f.startswith(('archive/', 'reviews/'))]
    if not tl: return []
    text = '\n'.join(open(os.path.join(root, f), encoding='utf-8', errors='replace').read() for f in files(root) if os.path.isfile(os.path.join(root, f)))
    return [('M9', f, 'про прилад не каже жоден живий документ — рядок у карту репо (REPO_LAYOUT / CLAUDE_CODE.md), або в archive/')
            for f in tl if os.path.splitext(os.path.basename(f))[0] not in text and not (os.path.dirname(f) + '/') in text]   # AE S147: тека зразків названа повним шляхом — її файли згадані (15 сторінок АНЦ — не прилади)


RUN_SKIP = re.compile(r'(^|/)(archive|journal|__pycache__|fixtures?|templates|stand|shots|lab|node_modules)/|(^|/)s\d+_|(^|/)(sitecustomize|conftest|__init__)\.py$')
RUN_TEST = re.compile(r'(^|[_.-])(test|smoke)([_.-]|$)', re.I)
RUN_NOTE = re.compile(r'(^|/)(archive|sessions|summary|journal|reviews|shots)/|_AUDIT|AUDIT\.md$|CHERGA\.md$|_brief\.md$|_PLAN\.md$|HOOK_JOURNAL|DECISIONS')


def unlaunched(root, only=None):
    """M25: прилад описаний, але ніхто його не запускає. → [(файл, тест?)].
    Чому (Konst QR CC-28 22.12.2026; ідея — `Routes:tools/doc_health.py` `moments`): M9 і M23 питають «чи знайде», не «чи запустить». Перший прогін:
    QR-Lens `qr_history_test.mjs` мав рядок в індексі й тихо був червоний 7/8 — його не кликав ні гачок, ні гейт, ні CLAUDE.md.
    Момент = (1) кличе інший код (не коментар) · (2) названо в CLAUDE.md чи .claude/*.md · (3) команда запуску в живому .md — лише для не-тестів:
    тест мусить мати гейт (CLAUDE.md, код або README у своїй теці). Поза міркою — разові стенди (`stand/` · `s96_…`), архів, шаблони. `only` — судити лише ці файли (сторож коміту)."""
    ls = [x for x in subprocess.run(['git', '-c', 'core.quotePath=false', 'ls-files'] + (['--cached', '--others', '--exclude-standard'] if only else []), cwd=root, capture_output=True, text=True).stdout.split('\n') if x]
    def rd(f):
        p = os.path.join(root, f)
        return open(p, encoding='utf-8', errors='replace').read() if os.path.isfile(p) and os.path.getsize(p) < 600_000 else ''
    tl = [f for f in ls if re.match(r'(tools|\.claude)/.+\.(py|sh|mjs)$', f) and not RUN_SKIP.search(f) and (only is None or f in only) and os.path.isfile(os.path.join(root, f))]
    if not tl: return []
    code = {f: '\n'.join(l for l in rd(f).split('\n') if not re.match(r'\s*(#|//|\*|/\*)', l)) for f in ls
            if re.search(r'\.(py|sh|mjs|cjs|js|ts|ya?ml|json|toml)$', f) and not re.search(r'(^|/)(archive|shots|node_modules|reviews)/|package-lock', f)}
    rules = '\n'.join(rd(f) for f in ls if f == 'CLAUDE.md' or (f.startswith('.claude/') and f.endswith('.md')))
    docs = '\n'.join(rd(f) for f in ls if f.endswith('.md') and not RUN_NOTE.search(f))
    out = []
    for f in tl:
        b = os.path.basename(f); st = b.rsplit('.', 1)[0]; nm = re.compile(r'(?<![\w-])' + re.escape(b) + r'(?!\w)')
        imp = re.compile(r'(?m)\b(?:import|from)\s[^\n]*\b' + re.escape(st) + r'\b')
        if any(o != f and (nm.search(x) or imp.search(x)) for o, x in code.items()) or nm.search(rules): continue
        test = bool(RUN_TEST.search(st))
        own = '\n'.join(rd(o) for o in ls if o.endswith('.md') and os.path.dirname(o) == os.path.dirname(f) and os.path.dirname(f) != 'tools')   # README поруч із приладом — його гейт
        if re.search(r'\b(python3|node|bash|sh)\s[^\n`]{0,80}' + re.escape(b), own if test else docs): continue
        out.append((f, test))
    return out


def launches(root):
    if os.environ.get('DH_INJECT') == 'launch': return []
    u, kern = unlaunched(root), os.path.isfile(os.path.join(root, 'tools/claude-code/PROFILE.md'))
    out = [('M25', f, 'прилад описано, але ніхто не запускає: дай момент — гачок · env_check · інший прилад · рядок гейту в CLAUDE.md' + ('' if x else ' · команда запуску в документі') + ' — або прибери в archive/') for f, x in u if x or kern]
    rest = [f for f, x in u if not x and not kern]   # продукт: ручний прилад без команди — не вада дня, одним рядком
    return out + ([('ⓘ', rest[0], f'приладів без моменту запуску {len(rest)} (M25): {", ".join(os.path.basename(f) for f in rest[:4])}{"…" if len(rest) > 4 else ""} — команда запуску в документ або archive/')] if rest else [])


DOORS = ('CLAUDE.md', 'tools/claude-code/CLAUDE_CODE.md', 'kernel/cookbook/Lens_cookbook_INDEX.md', 'kernel/Lens_INDEX.md')
NOT_DOOR = re.compile(r'(^|/)(archive|sessions|reviews|journal)/|_CHERGA\.md$|_AUDIT\.md$|_ARCHIVE_INDEX\.md$|_brief\.md$|summary')
DOOR_SKIP = re.compile(r'(^|/)(archive|journal|__pycache__|fixtures?|templates)/|selftest|\.(json|png|webp|svg|jpe?g|gif)$')

def doors(root):
    """M23 (FIND-1, Konst QR-Lens CC-25 20.12.2026 «чи знайдуть інструмент нові агенти й наступний продукт»): файл ядра (tools/ · kernel/)
    досяжний з дверей — CLAUDE.md ядра · CLAUDE_CODE.md · індекс кукбуку · Lens_INDEX.md — прямо або через один живий .md, який двері називають
    (TESTER.md, README приладу). Черга, аудит, бриф, самері, архів — не двері: згадка там не веде агента іншого продукту (відмінність від M9).
    Практика — перевірка «на диску, а в навігації нема» (Zenzic `check orphans`, zenzic.pages.dev/docs/reference/checks, 20.12.2026); досяжність
    усім графом посилань (mdite, lint-ai) не беремо — через чергу й самері досяжне все. Глибина — один крок.
    Збіг — повний шлях або basename, лише коли basename єдиний у репо (Sol №2: `tools/lab/season.js` не зараховує рядок про `tools/claude-code/season.js`).
    Без мітки сесії (Sol №1): дивимось усе дерево, борг ядра на 20.12 — 0 із 159, тож ⚠ — лише нове. Перейменування = новий шлях без дверей (Sol №3);
    старий шлях у дверях ловить M5. Зуб: DH_INJECT=door — усе «досяжне». Лише ядро (продукти — M9 і гейт G3 індексу)."""
    if not os.path.isfile(os.path.join(root, 'kernel', 'Lens_INDEX.md')): return []
    fs = [f for f in subprocess.run(['git', '-c', 'core.quotePath=false', 'ls-files', 'tools', 'kernel'], cwd=root, capture_output=True, text=True).stdout.split('\n') if f]
    rd = lambda f: open(os.path.join(root, f), encoding='utf-8', errors='replace').read() if os.path.isfile(os.path.join(root, f)) else ''
    bn = {}
    for f in fs: bn.setdefault(os.path.basename(f), []).append(f)
    def men(f, t):
        b = os.path.basename(f)
        return f in t or (len(bn.get(b, [])) == 1 and len(b) >= 6 and re.search(r'(?<![\w.-])' + re.escape(b) + r'(?![\w-])', t) is not None)
    T = {d: rd(d) for d in DOORS}
    sub = {f: rd(f) for f in fs if f.endswith('.md') and f not in T and not NOT_DOOR.search(f) and not DOOR_SKIP.search(f) and any(men(f, t) for t in T.values())}
    if os.environ.get('DH_INJECT') == 'door': return []
    out = []
    for f in fs:
        if f in T or DOOR_SKIP.search(f) or any(men(f, t) for t in T.values()): continue
        if any(s != f and men(f, t) for s, t in sub.items()): continue
        out.append(('M23', f, 'агент іншого продукту цей файл не знайде: його не називають двері ядра (CLAUDE.md «Звідки брати» — тригер «коли…» · CLAUDE_CODE.md «Що тут лежить» · індекс кукбуку · Lens_INDEX.md) і жоден документ, на який вони ведуть — рядок у двері'))
    return out


def queue_behind(root):
    """M6: `ID` ✅ / закрито в живому самері, а в черзі пункт відкритий."""
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        sys.path.insert(0, os.path.join(here, '..', '..', 'kernel')); sys.path.insert(0, here)
        from Lens_validate import queue_open
        from handoff_check import live_summary
    except Exception:
        return []
    import glob
    q = next((os.path.join(root, p) for p in ['docs/CHERGA.md', 'kernel/Lens_governance_CHERGA.md'] if os.path.isfile(os.path.join(root, p))), None) \
        or next(iter(glob.glob(os.path.join(root, 'lens', '*_CHERGA.md'))), None)
    sm = live_summary(root)
    if not q or not sm: return []
    ids = [i for i, _ in queue_open(open(q, encoding='utf-8').read())]
    txt = open(os.path.join(root, sm), encoding='utf-8', errors='replace').read()
    return [('M6', sm, f'`{i}` закрито в самері, у черзі ({os.path.relpath(q, root)}) — відкритий') for i in ids
            if re.search(r'`' + re.escape(i) + r'`\**\s*[·—–-]?\s*(✅|закрит(?:о|ий|а|і)(?!\w))', txt)]
    # QR CC-21 06.12.2026: основа «закрит» ловила план («`QRL-23` — закриття: …», «закрити») — хибне ⚠ щостарту. Цілі форми, як ключові слова
    # GitHub (close · closes · closed — docs.github.com «Linking a pull request to an issue», 06.12.2026); замір на 41 самері QR + ядра: губить лише «закриття» 1 · «закрити» 1


def queue_ceiling(root):
    """M17: черга не-Lens `docs/CHERGA.md` — вік · стеля · довжина рядка (CQ-1; Lens і ядро — G17 / G14 гейта, тут не дублюємо)."""
    q = os.path.join(root, 'docs', 'CHERGA.md')
    if not os.path.isfile(q): return []
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kernel'))
        from Lens_validate import queue_open, Q_MAX, Q_AGE, Q_ROW, Q_ID
    except Exception:
        return []
    txt = open(q, encoding='utf-8').read(); rows = queue_open(txt); f = 'docs/CHERGA.md'
    out = [('M17', f, f'`{i}` відкритий {a} дн. (> {Q_AGE}) — виконати, розрізати або відкласти з датою перегляду') for i, a in rows if a is not None and a > Q_AGE]
    if len(rows) > Q_MAX: out.append(('M17', f, f'відкритих {len(rows)} > {Q_MAX} — новий пункт спершу виштовхує старий'))
    sec = txt.split('## Відкрите', 1)[1].split('\n-----', 1)[0] if '## Відкрите' in txt else txt
    for l in sec.splitlines():
        m = re.match(r'\|\s*' + Q_ID, l) if l.startswith('|') and len(l) > Q_ROW else None
        if m: out.append(('M17', f, f'`{m.group(1)}` — рядок {len(l)} знаків > {Q_ROW}: у черзі — стан · далі · дім, історія — у бриф'))
    return out


M5_HIST = re.compile(r'(^|/)(archive|reviews|sessions|summary|journal)/|DECISIONS|AUDIT|HOOK_JOURNAL|ADOPTIONS|FINDINGS|ARCHIVE_INDEX')
M5_SECT = re.compile(r'(?i)переїзд|старий|старі|істор|було|history')
M5_PLAN = re.compile(r'\s*\((?:буде|ще нема|створить|planned)', re.I)   # позначка запланованого файла одразу після шляху
M5_PATH = re.compile(r'^[\w.-]+(/[\w.-]+)+\.(md|js|mjs|py|sh|html|json|toml|yml|yaml|css|txt)$')


WHOLE_Q = re.compile(r'(^|/|_)CHERGA\.md$')   # черга читається цілком на старті: Lens `lens/*_CHERGA.md`, не-Lens `docs/CHERGA.md` (AE S156: 67 КБ черги AE M2 не бачив — регекс знав лише «_CHERGA»)

def m3_sections(f, txt):
    """M3 — розділи документа, які міряємо: [(заголовок, байти)]. Одна мірка для старту (M3 ⚠) і для «храповика» сторожа коміту
    (hooks/commit_files.py п. 13, AE S156). До ### — найменший розділ, який агент бере окремо (грепом «§3-г»; до ## давало хибне: план адмінки
    QR §3 — 12 КБ таблиця); історія — грепом (як M5); блок коду — неподільний (Twig «code splitting», MDKeyChunker arXiv 2603.23533, 19.10.2026)."""
    if M5_HIST.search(f) or WHOLE_Q.search(f) or f in ('CLAUDE.md', 'tools/claude-code/PROFILE.md'): return []   # цілком — M1 / M2, не M3
    out = []
    for s in re.split(r'(?m)^(?=#{1,3} )', txt):
        if not s.lstrip().startswith('#'): continue
        code = sum(len(b.encode()) for b in re.findall(r'(?ms)^```.*?^```', s))
        if code < 0.8 * len(s.encode()): out.append((s.splitlines()[0], len(s.encode())))
    return out


X_REF = re.compile(r'^([A-Za-z][\w.-]*):((?:[\w.-]+/)*[\w.-]+\.(?:md|js|mjs|py|sh|html|json|jsonc|toml|yml|yaml|css|txt|ts|tsx|jsx|sql|svg|csv))$')
def _sib(root, name):
    """Тека репо `name` поруч (регістр імені не важить) або None. Ядро — `_kernel`; selftest (LENS_KERNEL=none) шукає лише поруч."""
    if name.lower() == 'lens-governance':
        k = _kernel(root)
        if k and os.path.realpath(root) != k: return k
    up = os.path.dirname(os.path.realpath(root))
    for d in (sorted(os.listdir(up)) if os.path.isdir(up) else []):
        p = os.path.join(up, d)
        if d.lower() == name.lower() and p != os.path.realpath(root) and os.path.exists(os.path.join(p, '.git')): return p
    return None

def _has(repo, p, cache):
    """Файл p є в репо: у робочому дереві або в origin/main (клон поруч буває старіший за main)."""
    key = (repo, p)
    if key not in cache:
        cache[key] = os.path.exists(os.path.join(repo, p)) or subprocess.run(['git', 'cat-file', '-e', f'origin/main:{p}'], cwd=repo, capture_output=True).returncode == 0
    return cache[key]

def _moved(repo, p, cache):
    """→ (нова адреса | '', певно). Певно (міняє `--fix`) — закритий бриф `…BRIEF_<ID>_closed.md` для `Lens_<ID>_brief.md` або той самий файл в
    archive/; єдиний збіг за іменем деінде — лише кандидат (Sol S89 №4: `prod/telemetry.md` видалено, лишився чужий `demo/telemetry.md`)."""
    if ('ls', repo) not in cache:
        cache['ls', repo] = [x for x in subprocess.run(['git', '-c', 'core.quotePath=false', 'ls-files'], cwd=repo, capture_output=True, text=True).stdout.split('\n') if x]
    b = os.path.basename(p); m = re.match(r'(?:Lens_)?(.+)_brief\.md$', b); ls = cache['ls', repo]
    if re.match(r'(?i)(index|main|readme|claude|config|manifest|package|style|app|test)s?\.', b): return '', False   # загальне ім'я — не доказ
    c = [x for x in ls if os.path.basename(x) == b] or [x for x in ls if m and x.endswith(f'BRIEF_{m[1]}_closed.md')]
    return (c[0], c[0].startswith('archive/')) if len(c) == 1 else ('', False)

def x_dead(root, t, cache):
    """M26 у тексті t: [(початок, кінець, адреса, нова | '', певно)] — `Репо:шлях` без файла в репо, що є поруч. Блоки коду й «(буде)» — ні.
    Одна мірка для старту, `--fix` і сторожа коміту (Sol S89 №2, №3: старе й нове порівнюємо після того самого фільтра, міняємо за місцем)."""
    if os.environ.get('DH_INJECT') == 'xrepo': return []   # зуб: як до S89
    t = re.sub(r'(?ms)^```.*?^```', lambda m: re.sub(r'[^\n]', ' ', m[0]), t); out = []   # місця лишаються
    for m in re.finditer(r'`([^`\s]+)`', t):
        x = X_REF.match(re.sub(r':\d+(-\d+)?$', '', m[1]).rstrip('.,;:)'))
        r2 = _sib(root, x[1]) if x else None
        if not r2 or M5_PLAN.match(t, m.end()) or _has(r2, x[2], cache): continue
        to, sure = _moved(r2, x[2], cache); out.append((m.start(1), m.end(1), m[1], f'{x[1]}:{to}' if to else '', sure))
    return out

def x_links(root):
    """M26 (EquipLens S89): `Репо:шлях` у живому .md, файла якого в сусідньому репо нема → ⓘ [(файл, початок, кінець, адреса, нова | '', певно)],
    ліки — `links --fix`. ⓘ, не ⚠: ⚠ без власника = ✗ env_check, і перенесений у ядрі бриф зупинив би чужий продукт. Нову мертву адресу
    спиняє commit_files п. 19. Живе — як M5, плюс CLAUDE.md і §0 живого самері (решта самері — історія, її не переписуємо)."""
    out, cache = [], {}
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from handoff_check import live_summary
        sm = live_summary(root)
    except Exception: sm = None
    for f in [f for f in files(root) if f.endswith('.md') and not M5_HIST.search(f)] + ([sm] if sm else []):
        p_ = os.path.join(root, f)
        if not os.path.isfile(p_): continue
        t = open(p_, encoding='utf-8', errors='replace', newline='').read(); a, b = 0, len(t)
        if f == sm:
            m = re.search(r'(?ms)^## §0\b.*?(?=^## |\Z)', t)
            if not m: continue
            a, b = m.span()
        out += [(f, a + i, a + j, *z) for i, j, *z in x_dead(root, t[a:b], cache)]
    return out

def x_fix(root):
    """`links --fix`: замінити певні адреси — рівно знайдені місця; решта друкується, рішення за агентом. → (замінено, [(файл, адреса, кандидат)])."""
    done, left, by = 0, [], {}
    for f, i, j, ref, to, sure in x_links(root):
        if sure: by.setdefault(f, []).append((i, j, to + (re.search(r':\d+(-\d+)?$', ref) or [''])[0]))
        else: left.append((f, ref, to))
    for f, L in by.items():
        p = os.path.join(root, f); t = open(p, encoding='utf-8', newline='').read()
        for i, j, new in sorted(L, reverse=True): t = t[:i] + new + t[j:]; done += 1
        open(p, 'w', encoding='utf-8', newline='').write(t)
    return done, left

def dead_paths(root):
    """M5: `шлях/до/файла.розш` у живому .md, якого нема в репо (правила — шапка файла); `Репо:шлях` — M26 (x_links)."""
    # --others: новий файл, ще не доданий у git, — живий (ворота коміту бачать стан ДО `git add` тієї ж команди: хибне ✗ Світло УЗ S2 і QR CC-31, 23.12.2026)
    known = [k for k in subprocess.run(['git', '-c', 'core.quotePath=false', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=root, capture_output=True, text=True).stdout.split('\n') if k]
    ks, alld = set(known), set()
    for k in known:
        d = os.path.dirname(k)
        while d: alld.add(d); d = os.path.dirname(d)
    kernel = os.path.isfile(os.path.join(root, 'kernel/Lens_INDEX.md'))
    out = []
    for f in known:
        if not f.endswith('.md') or M5_HIST.search(f) or (kernel and f.startswith('tools/claude-code/')): continue
        p_ = os.path.join(root, f)
        if not os.path.isfile(p_): continue
        txt = re.sub(r'(?ms)^```.*?^```', '', open(p_, encoding='utf-8', errors='replace').read())
        for s in re.split(r'(?m)^(?=#{1,4} )', txt):
            if s.startswith('#') and M5_SECT.search(s.splitlines()[0]): continue
            for m in re.finditer(r'`([^`\s]+)`', s):
                p = re.sub(r':\d+(-\d+)?$', '', m.group(1)).rstrip('/').rstrip('.,;:)')
                if re.match(r'^[A-Za-z][\w.-]*:', p) or not M5_PATH.match(p): continue
                if any(c in ks or c in alld for c in (p, os.path.normpath(os.path.join(os.path.dirname(f), p)))): continue
                if any(k.endswith('/' + p) for k in known): continue
                if M5_PLAN.match(s, m.end()): continue   # «`шлях` (буде)» — запланований файл, не мертвий (AE S156: `site/data/models.json` (буде), В-408 п. 6)
                out.append(('M5', f, p))
    return out


M7_OTHER = re.compile(r'(\.md|\.py|\.sh|\.mjs|\.js|wsd|gov|INDEX|самері|CLAUDE|ядра|профіл|PROFILE|бриф|том|кукбук|Cookbook|REPO_FRAME|ADOPT|SHOTS|PREVIEW|ADAPT|CHAT_TOOLS|CLOUDFLARE|HOOK_JOURNAL|маніфест|manifest|`[A-Za-z-]+:|\bS\d+|\bCC-\d+)', re.I)
def dead_sections(root):
    """M7: складена адреса `§N-x` / `§N.M` / `§N(…)` без заголовка §N у тому ж файлі (правила — шапка файла)."""
    out = []
    for f in files(root):
        if re.search(r'(^|/)(sessions|summary|journal)/|DECISIONS|AUDIT|HOOK_JOURNAL|ADOPTIONS|_HISTORY|CHERGA|delta_running|INDEX', f): continue
        p_ = os.path.join(root, f)
        if not os.path.isfile(p_): continue
        t = re.sub(r'(?ms)^```.*?^```', '', open(p_, encoding='utf-8', errors='replace').read())
        heads = {m.group(1) for m in re.finditer(r'(?m)^#{1,4}\s+.*?§\s?(\d+)', t)}
        if len(heads) < 3: continue
        for m in re.finditer(r'(?<![\w`])§\s?(\d+)(?=[-.(])(?!\.\d{2,})', t):
            if m.group(1) == '0' or m.group(1) in heads: continue
            ls = t.rfind('\n', 0, m.start()) + 1
            if t[ls:].lstrip().startswith('#'): continue
            pre = t[max(ls, m.start() - 70):m.start()]
            if M7_OTHER.search(pre) or re.search(r"[А-ЯҐЄІЇA-Z][\w’'-]{2,}\s+$", pre): continue   # «Бібліотека §7.1» — чужий документ
            out.append(('M7', f, t[m.start():m.start() + 12].split()[0].rstrip(').,;:')))
    return out


M8_FORM = 'Кожне правило — **Правило**'
def unchecked_rules(root):
    """M8: у документі з оголошеною формою правила — розділ, де «**Правило» більше, ніж «Як перевірити» (правила — шапка файла)."""
    out = []
    for f in files(root):
        p_ = os.path.join(root, f)
        if not f.endswith('.md') or not os.path.isfile(p_): continue
        t = open(p_, encoding='utf-8', errors='replace').read()
        if M8_FORM not in t: continue
        for s in re.split(r'(?m)^(?=#{2,3} )', re.sub(r'(?ms)^```.*?^```', '', t)):
            if not s.startswith('#') or 'K2:n/a' in s: continue
            r, c = len(re.findall(r'\*\*Правило', s)), s.count('Як перевірити')
            if r > c: out.append(('M8', f, f'«{s.splitlines()[0][:50].strip()}» — правил {r}, перевірок {c}'))
    return out



S0_PTR = re.compile(r'\bS(\d+) §0 п\. ?(\d+(?:-[а-яa-z0-9]+)?)')


def s0_pointers(root):
    """M18 (WARN-1 (4-б), іспит 27 EquipLens S41): вказівник «S<N> §0 п.K» веде на пункт, якого в §0 того самері нема
    (перехід на нове самері рве нумерацію). Самері шукається в цьому репо (`sessions/` · `archive/summaries/`, ім'я `*_S<N>_*`);
    нема тут (чуже репо, давнє) — не судиться. Пункт §0 — рядок «K.» або «K-x.» (з `- ` чи `**` попереду) від «## §0» до наступного «## »."""
    import glob
    out, cache = [], {}
    def items(n):
        if n not in cache:
            fs = [x for d in ('sessions', 'archive/summaries') for x in glob.glob(os.path.join(root, d, f'*_S{n}_*.md'))]
            if not fs: cache[n] = None
            else:
                s = open(fs[0], encoding='utf-8', errors='replace').read(); s = s.split('\n## §0', 1)[1] if '\n## §0' in s else ''
                s = re.split(r'\n## ', s, maxsplit=1)[0]
                cache[n] = {m[1] for m in re.finditer(r'^\s*(?:- )?\**(\d+(?:-[а-яa-z0-9]+)?)\.', s, re.M)}
        return cache[n]
    for f in files(root):
        if f.startswith('archive/'): continue
        p = os.path.join(root, f)
        if not f.endswith('.md') or not os.path.isfile(p): continue
        for i, l in enumerate(open(p, encoding='utf-8', errors='replace'), 1):
            for m in S0_PTR.finditer(l):
                have = items(m[1])
                if have is not None and m[2] not in have:
                    out.append(('M18', f'{f}:{i}', f'«S{m[1]} §0 п.{m[2]}» — у §0 самері S{m[1]} такого пункту нема (нове самері перенумерувало? вказівник — на живий пункт)'))
    return out

def pwa_tree(root):
    """M24 (ARCH-1, варіант В): PWA-білд завеликий, а дерева джерел нема → ⓘ (не ⚠: підказка «див. рецепт A133», не вимога).
    Білд = `<тека>/index.html` поруч із `manifest.json` (обидва в git); джерела = `src/` у git або рядок «джерела:» у *ARCHITECTURE*.md.
    Виняток — PWA_TREE_EXEMPT за ім'ям теки репо чи рядок «дерево: виняток» у CLAUDE.md / ARCHITECTURE."""
    try: ls = subprocess.run(['git', '-c', 'core.quotePath=false', 'ls-files'], cwd=root, capture_output=True, text=True).stdout.split('\n')
    except Exception: return []
    ls = [x for x in ls if x]
    tracked = set(ls)
    arch = [x for x in ls if x.endswith('.md') and 'ARCHITECTURE' in os.path.basename(x) and not x.startswith('archive/')]
    docs = [os.path.join(root, x) for x in arch + ['CLAUDE.md'] if os.path.isfile(os.path.join(root, x))]
    txt = '\n'.join(open(p, encoding='utf-8', errors='replace').read() for p in docs)
    big = []
    for m in (x for x in ls if os.path.basename(x) == 'manifest.json' and not re.search(r'(^|/)(tests?|fixtures?|node_modules|archive|examples?|reviews)/', x)):   # Sol №1: фікстури й архів — не продукт
        d = os.path.dirname(m); h = (d + '/' if d else '') + 'index.html'
        if h in tracked and os.path.isfile(os.path.join(root, h)):
            kb = os.path.getsize(os.path.join(root, h)) / 1024
            if kb > PWA_TREE_KB: big.append((h, kb))
    if not big: return []
    name = os.path.basename(os.path.realpath(root)).lower()
    if name in PWA_TREE_EXEMPT or re.search(r'(?im)^[\s>*\-|]*\**дерево\**\s*:\s*виняток\s*[—-]\s*\S.{4,}', re.sub(r'(?s)```.*?```', '', txt)): return []   # Sol №3: потрібна причина, не в блоці коду
    # Sol №2: src/ має містити веб-джерела
    if any(x.startswith('src/') and x.endswith(('.js', '.mjs', '.css', '.svg', '.html', '.json')) for x in ls) or \
            re.search(r'(?im)^[\s>*\-|]*\**джерела\**\s*:', txt): return []
    h, kb = max(big, key=lambda x: x[1])
    return [('ⓘ', h, f'PWA-білд {h} {kb:.0f} КБ > {PWA_TREE_KB} без теки джерел (`src/` чи рядка «джерела:» в ARCHITECTURE) — дерево джерел → один HTML: кукбук A133; свідомий виняток — рядок «дерево: виняток — причина» (M24)')]


def line(root):
    f = scan(root)
    sh = subprocess.run(['git', 'rev-parse', '--is-shallow-repository'], cwd=root, capture_output=True, text=True).stdout.strip() == 'true'
    note = ' · ⓘ свіжість рецептів не міряна — клон обрізаний (git fetch --unshallow)' if sh and any('/cookbook/' in '/' + x for x in files(root)) else ''
    note += ''.join(' · ⓘ ' + x[2] for x in f if x[0] == 'ⓘ' and x[2])
    m15 = sum(x[0] == 'M15' for x in f)
    xl = x_links(root)
    if xl: note += f' · ⓘ мертвих адрес у сусідніх репо {len(xl)} — {xl[0][0]}: {xl[0][3]} → {xl[0][4] or "?"} (M26; ліки зараз: doc_health.py links --fix)'
    c22 = sum(x[0] == 'ⓘ22' for x in f)
    if c22: note += f' · ⓘ наголосів великими в правилах {c22} (M22 — doc_health.py --list; ліки — caps --fix)'
    if m15: note += f' · ⓘ дублів між документами {m15} (M15 — doc_health.py --list)'
    near = [x for x in f if x[0] == 'M3N']   # SYN-1 т4: одним рядком — скільки біля стелі й найтісніший (5 рядків ⓘ на старті — шум)
    if near:
        t = min(near, key=lambda x: int(re.search(r'запас розділу (\d+)', x[2])[1]))
        note += f' · ⓘ розділів біля стелі {M3_KB} КБ: {len(near)}, найтісніший — {t[1]} {t[2].split(" (≥")[0]} (doc_health.py --list)'
    f = [x for x in f if x[0] not in ('ⓘ', 'M15', 'M3N', 'ⓘ22')]
    if not f: return '✓', f'документи: ✓ щосесійні ≤ {M1_LINES} рядків і {M1_CHARS} знаків · старт ≤ {M2_KB} КБ · розділи ≤ {M3_KB} КБ · великі з маршрутом · копій нема' + note
    by = {}
    for m, *_ in f: by[m] = by.get(m, 0) + 1
    name = {'M25': 'приладів ніхто не запускає', 'M1': 'щосесійні задовгі', 'M2': 'файли старту завеликі', 'M3': f'розділів > {M3_KB} КБ', 'M4': f'> {M4_KB} КБ без маршруту', 'M5': 'мертвих шляхів', 'M22': 'наголосів великими', 'M21': f'історія > {M4_KB} КБ без способу читання', 'M20': 'дерево карти ≠ git', 'M9': 'приладів без згадки', 'M23': 'файлів ядра без дверей', 'M16': 'гачків без рядка в реєстрі', 'M6': 'черга відстала від самері', 'M17': 'черга: вік · стеля · довгий рядок', 'M7': 'мертвих адрес §', 'M8': 'правил без «Як перевірити»', 'M10': 'свіжих рецептів без дати джерела', 'M11': f'рецептів > {M11_DAYS} дн. без звірки', 'M13': 'копій між щосесійними', 'M14': 'копій щосесійного шару в документах', 'M12': 'посилань на неіснуючий рецепт', 'M19': 'шапок з кількома версіями', 'M18': 'вказівників «S<N> §0 п.K» у нікуди'}
    worst = max((x for x in f if x[0] == 'M3'), key=lambda x: float(re.search(r'(\d+) КБ', x[2])[1]), default=None)
    return '⚠', 'документи: ' + ' · '.join(f'{name[m]} {n}' for m, n in sorted(by.items())) + (f' (найбільший — {worst[1]} {worst[2]})' if worst else '') + ' — деталі: doc_health.py --list' + note


def tree_check(root):
    # M20 TREE (EquipLens S45, 25.11.2026; ідея лінту дерева — паралельна сесія Konst): блок «## Дерево» карти репо
    #   (`REPO_LAYOUT.md` · `docs/REPO_LAYOUT.md`) ≡ верхній рівень `git ls-files`: у git є, у дереві нема — ⚠; у дереві є, у git нема — ⚠.
    #   Друге коло (`│  ├─ shots/`) — лише в один бік: назване має існувати (повний перелік глибше — не мета карти). Блоку нема — тиша.
    #   Свідомо поза деревом — `<!-- tree-skip: ім'я … -->` у карті. Світ (25.11.2026): Chromium OS `common-mk/check-readme.py` — верхній рівень
    #   з git (`ls-tree HEAD`) ≡ перелік у README, інакше «out of sync»; беремо `ls-files` (індекс бачить і додане до коміту), сортування — ні.
    p = next((os.path.join(root, x) for x in ('REPO_LAYOUT.md', 'docs/REPO_LAYOUT.md') if os.path.isfile(os.path.join(root, x))), None)
    if not p: return []
    t = open(p, encoding='utf-8', errors='replace').read()
    m = re.search(r'^## Дерево[^\n]*\n+```[^\n]*\n(.*?)\n```', t, re.S | re.M)
    if not m: return []
    try: ls = [x for x in subprocess.run(['git', '-c', 'core.quotePath=false', 'ls-files'], cwd=root, capture_output=True, text=True).stdout.split('\n') if x]
    except Exception: return []
    skip = set(' '.join(re.findall(r'<!--\s*tree-skip:([^>]*)-->', t)).split())
    top = {x.split('/')[0] + ('/' if '/' in x else '') for x in ls}
    one, two = set(), []
    for ln in m.group(1).splitlines():
        lv = re.match(r'^(│\s+|\s{3,})?[├└]─\s+(.*)$', ln)
        if not lv: continue
        names = []
        for tok in re.split(r'\s+', lv.group(2).strip()):
            if re.fullmatch(r'[A-Za-z0-9_.\-]+/|[A-Za-z0-9_\-]*\.[A-Za-z0-9_.\-]+', tok): names.append(tok)   # тека — «/» у кінці, файл — з крапкою; слово опису — ні
            else: break
        (two.extend if lv.group(1) else one.update)(names)
    rel = os.path.relpath(p, root); out = []
    for n in sorted(top - one - skip): out.append(('M20', rel, f'дерево не називає `{n}` (є в git) — рядок у «## Дерево» або <!-- tree-skip: {n} -->'))
    for n in sorted(one - top - skip): out.append(('M20', rel, f'дерево називає `{n}`, а в git його нема — прибрати рядок'))
    dirs = {'/'.join(x.split('/')[:k]) + '/' for x in ls for k in range(1, x.count('/') + 1)}
    for n in two:   # друге коло — в один бік: шукаємо під будь-якою текою
        if n not in skip and not any(d.endswith('/' + n) for d in dirs) and not any(x.endswith('/' + n) for x in ls):
            out.append(('M20', rel, f'дерево (друге коло) називає `{n}`, а в git його нема'))
    return out


def history_route(root):
    # M21 (EquipLens S45, 25.11.2026; Konst: «щоб це контролювалося машиною, а не вручну»): історія (archive/ · journal/) M4 не бачить — її
    #   пропускає вибірка файлів (рядок «journal/ — читається грепом»), і листопадовий архів журналу (202 КБ) народився без способу читання,
    #   бо шапку писав journal_rotate.py, а жовтневу — рука. Тут: файл історії > M4_KB — у шапці (12 рядків) «читається» або «грепом».
    #   Світ: Adobe ai-repo-harness-guide гл.04 (25.11.2026) — великий файл без виходу назовні судять.
    try: ls = subprocess.run(['git', '-c', 'core.quotePath=false', 'ls-files', '*.md'], cwd=root, capture_output=True, text=True).stdout.split('\n')
    except Exception: return []
    out = []
    for f in ls:
        if not f or not (f.startswith('archive/') or '/journal/' in '/' + f): continue
        fp = os.path.join(root, f)
        if not os.path.isfile(fp) or os.path.getsize(fp) <= M4_KB * 1024: continue
        h = ''.join(open(fp, encoding='utf-8', errors='replace').readlines()[:12]).lower()
        if 'читається' not in h and 'грепом' not in h: out.append(('M21', f, f'{os.path.getsize(fp) // 1024} КБ історії без «читати грепом / читається коли» у шапці'))
    return out


# M22 «наголос великими» (Konst EquipLens S69, 10.12.2026: «я свідомо не пишу великими літерами… це вигадка агента»): у файлах правил
#   слово-наголос великими (НЕ · ЛИШЕ · ДО · ЗАВЖДИ …) → ⚠ у ядрі (гейт: без власника — ✗), ⓘ у продукті (чужі CLAUDE.md не валимо).
#   Світ (10.12.2026): platform.claude.com «Prompting best practices» — «CRITICAL: You MUST…» → «Use this tool when…» (наголос дає причина, не регістр);
#   GitLab docs, Vale-правило Uppercase — «This is NOT important» ловить, абревіатури — у винятках. Беремо ідею; не беремо Vale (нова залежність) і
#   «усе великими + винятки» — у нас навпаки, список слів-наголосів: абревіатури (ПК · КБ · АНЦ) не чіпаються без переліку.
#   Не судить: заголовки, `код`, «цитати» (вивід приладів, слова людей), назви з великих літер (ряд, де є слово поза списком: «ОДИН ГОДИННИК», «ПАТЧ / ЗАМІНА / НОВИЙ»).
#   ЗАРАЗ · ПЕРШИМ — не наголос, а мітки, які читає `handoff_check` (NOW_RE: пункт «зараз» у §0 самері) — поза списком.
#   Ліки: `doc_health.py caps --fix <тека>` — те саме, з малої (на початку речення — з великої).
CAPS_W = set(("НЕ ЛИШЕ ДО ПІСЛЯ БЕЗ ТОЧКОВО ОБОВ'ЯЗКОВО ОБОВ’ЯЗКОВО НІКОЛИ АБО ЦЕЙ ЦЯ ЦЕ ОДИН ОДНА ТОМУ САМ САМА ЗАВЖДИ НОВИЙ НОВИМ ТІЛЬКИ "
          "ПОВНИЙ ПОВНІСТЮ ВСІХ ВСІ УСІ ПЕРЕД ВСЕРЕДИНІ ОБОХ ЄДИНИЙ МУСИТЬ ОДНУ ОБИДВА НЕМА НІЧОГО КОЖЕН КОЖНИМ КОЖНОГО КОЖНОЇ КІНЦІ ТЕЖ ТАКОЖ "
          "ЖОДНОГО ЖОДЕН ТІЙ САМІЙ САМЕ МАЄ ПОВИНЕН ЗАБОРОНЕНО МОЖНА У В Ж").split())
CAPS_RUN = re.compile(r"(?<![\w`'’])[А-ЯІЇЄҐ][А-ЯІЇЄҐ'’]*(?:(?:\s+|\s*/\s*)[А-ЯІЇЄҐ][А-ЯІЇЄҐ'’]*)*(?![\w`'’])")
CAPS_F = re.compile(r'^(CLAUDE\.md|REPO_LAYOUT\.md|docs/REPO_LAYOUT\.md|\.claude/rules/[^/]+\.md|kernel/wsd/(?!.*HISTORY)[^/]+\.md|kernel/Lens_INDEX\.md|tools/[^/]+\.md|tools/claude-code/[^/]+\.md|tools/claude-code/templates/[^/]+\.md)$')

def _caps_spans(l):
    """(початок, кінець) слів-наголосів у рядку; код і «цитати» не судить; ряд великих зі словом поза списком — назва; одна літера — не наголос."""
    if l.lstrip().startswith('#'): return []
    s = re.sub(r'`[^`]*`', lambda m: ' ' * len(m.group()), l); s = re.sub(r'«[^»]*»', lambda m: ' ' * len(m.group()), s)
    out = []
    for m in CAPS_RUN.finditer(s):
        ws = re.findall(r"[А-ЯІЇЄҐ][А-ЯІЇЄҐ'’]*", m.group())
        if all(w in CAPS_W for w in ws) and any(len(w) > 1 for w in ws): out.append((m.start(), m.end()))
    return out

def caps_emphasis(root, fix=False):
    own = os.path.isfile(os.path.join(root, 'tools/claude-code/PROFILE.md')) and os.path.isdir(os.path.join(root, 'kernel'))
    out = []
    for f in files(root):
        if not CAPS_F.match(f): continue
        p = os.path.join(root, f)
        if not os.path.isfile(p): continue
        L = open(p, encoding='utf-8').read().split('\n'); ch = False
        for i, l in enumerate(L):
            sp = _caps_spans(l)
            if not sp: continue
            if fix:
                for a, b in reversed(sp):
                    w = l[a:b].lower(); pre = re.sub(r'[\s*_>|]+$', '', l[:a])
                    if not pre or pre.endswith(('.', '!', '?')) or re.fullmatch(r'[\s*_>|-]*(\d+\.|[-·])?[\s*_]*', l[:a]): w = w[0].upper() + w[1:]
                    l = l[:a] + w + l[b:]
                L[i] = l; ch = True
            else: out.append(('M22' if own else 'ⓘ22', f'{f}:{i + 1}', '«' + ' · '.join(l[a:b] for a, b in sp) + '» — наголос великими: звичайними, причина замість регістру'))
        if ch: open(p, 'w', encoding='utf-8').write('\n'.join(L))
    return out


def selftest():
    bad = 0; ENV = {}; os.environ['LENS_KERNEL'] = 'none'
    def repo(fs):
        d = tempfile.mkdtemp(prefix='dh-'); subprocess.run(['git', 'init', '-q'], cwd=d, check=True)
        for f, t in fs.items():
            os.makedirs(os.path.dirname(os.path.join(d, f)) or d, exist_ok=True); open(os.path.join(d, f), 'w').write(t)
        subprocess.run(['git', 'add', '-A'], cwd=d, check=True)
        subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 't', '--allow-empty'], cwd=d, check=True, env=dict(os.environ, **ENV)); return d
    sec = lambda kb: '## Розділ\n' + 'х' * (kb * 512) + '\n'   # кирилиця — 2 байти на знак
    import datetime; D = datetime.date.today().strftime('%d.%m.%Y'); OLD = (datetime.date.today() - datetime.timedelta(days=40)).strftime('%d.%m.%Y')   # M17: фікстура M6 — свіжа дата, інакше старіє з календарем
    Q = '## Відкрите\n| id | предмет | відкрито | умова |\n|---|---|---|---|\n| `AE-X` | x | D | y |\n| `AE-Y` | y | D | z |\n\n-----\n'.replace('| D |', '| ' + D + ' |')
    cases = [('чисте репо → ✓', {'CLAUDE.md': 'x\n' * 50, 'lens/A.md': sec(4)}, '✓', ''),
             ('CLAUDE.md 250 рядків → ⚠ M1', {'CLAUDE.md': 'x\n' * 250}, '⚠', 'щосесійні задовгі 1'),
             ('CLAUDE.md 120 рядків по 300 знаків (36 тис.) → ⚠ M1 (AE S134: мірка рядками сліпла)', {'CLAUDE.md': ('ж' * 299 + '\n') * 120}, '⚠', 'щосесійні задовгі 1'),
             ('CLAUDE.md 120 рядків по 100 знаків → ✓', {'CLAUDE.md': ('ж' * 99 + '\n') * 120}, '✓', ''),
             ('черга 30 КБ → ⚠ M2', {'lens/P_CHERGA.md': sec(30)}, '⚠', 'файли старту завеликі 1'),
             ('черга не-Lens docs/CHERGA.md 30 КБ → ⚠ M2, не M3 (AE S156: 67 КБ не бачив)', {'docs/CHERGA.md': sec(30)}, '⚠', 'файли старту завеликі 1'),
             ('M5: `lens/Z.md` (буде) — запланований файл → ✓ (AE S156); той самий без позначки → ⚠', {'lens/A.md': 'див. `lens/Z.md` (буде)\n'}, '✓', ''),
             ('M5: мертвий `lens/Z.md` без позначки → ⚠', {'lens/A.md': 'див. `lens/Z.md` тут\n'}, '⚠', 'мертвих шляхів 1'),
             ('розділ 20 КБ → ⚠ M3', {'lens/B.md': sec(20)}, '⚠', 'розділів > 16 КБ 1'),
             ('SYN-1 т4: розділ 15,6 КБ → ✓ і «ⓘ запас розділу N Б» (зуб DH_INJECT=near)', {'lens/B.md': '## Розділ\n' + 'х' * int(15.6 * 512) + '\n'}, '✓', 'запас розділу'),
             ('M21: архів 90 КБ без «грепом» → ⚠ (історію M4 не бачить)', {'archive/old.md': '# old\n' + ''.join(sec(9) for _ in range(10))}, '⚠', 'історія > 80 КБ без способу читання 1'),
             ('M20: дерево ≡ git → ✓', {'REPO_LAYOUT.md': '## Дерево\n\n```\nR/\n├─ REPO_LAYOUT.md   карта\n├─ a/  b/   теки\n│  └─ s/   підтека\n└─ c/   ще\n```\n', 'a/s/x.md': '', 'b/y.md': '', 'c/z.md': ''}, '✓', ''),
             ('M20: кирилична назва файлу (git бере шлях у лапки) → ✓ — Світло УЗ S3', {'REPO_LAYOUT.md': '## Дерево\n\n```\nR/\n├─ REPO_LAYOUT.md   карта\n├─ a/  b/   теки\n│  └─ s/   підтека\n└─ c/   ще\n```\n', 'a/s/x.md': '', 'a/звіт.md': '', 'b/y.md': '', 'c/z.md': ''}, '✓', ''),
             ('M20: тека в git без рядка дерева → ⚠ (зуб)', {'REPO_LAYOUT.md': '## Дерево\n\n```\nR/\n├─ REPO_LAYOUT.md   карта\n├─ a/  b/   теки\n│  └─ s/   підтека\n└─ c/   ще\n```\n', 'a/s/x.md': '', 'b/y.md': '', 'c/z.md': '', 'd/n.md': ''}, '⚠', 'дерево карти ≠ git 1'),
             ('M20: дерево називає теку, якої нема → ⚠', {'REPO_LAYOUT.md': '## Дерево\n\n```\nR/\n├─ REPO_LAYOUT.md   карта\n├─ a/  b/   теки\n│  └─ s/   підтека\n└─ c/   ще\n```\n', 'a/s/x.md': '', 'b/y.md': ''}, '⚠', 'дерево карти ≠ git 1'),
             ('M20: друге коло без теки → ⚠; tree-skip — тиша', {'REPO_LAYOUT.md': '## Дерево\n\n```\nR/\n├─ REPO_LAYOUT.md   карта\n├─ a/  b/   теки\n│  └─ s/   підтека\n└─ c/   ще\n```\n' + '<!-- tree-skip: d/ -->\n', 'a/x.md': '', 'b/y.md': '', 'c/z.md': '', 'd/n.md': ''}, '⚠', 'дерево карти ≠ git 1'),
             ('M21: архів 90 КБ з «читати грепом» → ✓', {'archive/old.md': '# old\n> читати грепом\n' + ''.join(sec(9) for _ in range(10))}, '✓', ''),
             ('файл 90 КБ без маршруту (розділи малі) → ⚠ M4', {'lens/C.md': ''.join(sec(9) for _ in range(10))}, '⚠', '> 80 КБ без маршруту 1'),
             ('файл 90 КБ з «Читається ТОЧКОВО» → ✓', {'lens/C.md': '> Читається ТОЧКОВО\n' + ''.join(sec(9) for _ in range(10))}, '✓', ''),
             ('## з двома ### по 10 КБ → ✓ (точково береться ###)', {'lens/D.md': '## Великий\n' + sec(1) + '### А\n' + 'х' * 5120 + '\n### Б\n' + 'х' * 5120 + '\n'}, '✓', ''),
             ('профіль 18 КБ одним розділом (читається цілком) → ✓, не M3', {'tools/claude-code/PROFILE.md': sec(18)}, '✓', ''),
             ('архів не рахується → ✓', {'archive/X_CHERGA.md': sec(40)}, '✓', ''),
             ('гачок диспетчера без рядка в реєстрі → ⚠ M16 (FAB-1 F3; коментар — не виклик)', {'tools/claude-code/hooks/lens-hooks.sh': 'bash "$d/foo-guard.sh"\n# bar.sh — лише коментар\n', 'tools/claude-code/hooks/foo-guard.sh': 'x', 'tools/claude-code/hooks/bar.sh': 'x', 'tools/claude-code/CLAUDE_CODE.md': '## Гачки\n| `hooks/lens-hooks.sh` | — |\n## Інше\nfoo-guard bar\n'}, '⚠', 'гачків без рядка в реєстрі 1'),
             ('гачок з рядком у реєстрі → ✓', {'tools/claude-code/hooks/lens-hooks.sh': 'bash "$d/foo-guard.sh"\n# bar.sh — лише коментар\n', 'tools/claude-code/hooks/foo-guard.sh': 'x', 'tools/claude-code/hooks/bar.sh': 'x', 'tools/claude-code/CLAUDE_CODE.md': '## Гачки\n| `hooks/lens-hooks.sh` | — |\n| `hooks/foo-guard.sh` | Stop |\n## Інше\nbar\n'}, '✓', ''),
             ('M3: журнал історії (AUDIT) 20 КБ одним розділом → ✓', {'lens/P_AUDIT.md': sec(20)}, '✓', ''),
             ('M3: розділ — блок коду 20 КБ → ✓; той самий обсяг текстом → ⚠', {'lens/M.md': '## Код\n```css\n' + 'a' * 20480 + '\n```\n', 'lens/T.md': sec(20)}, '⚠', 'розділів > 16 КБ 1'),
             ('не-Lens: найновіше самері 30 КБ → ⚠ M2', {'docs/summary/P_SUMMARY_2026-10-01.md': sec(3), 'docs/summary/P_SUMMARY_2026-10-18_s2.md': sec(30)}, '⚠', 'файли старту завеликі 1'),
             ('не-Lens: старе самері 30 КБ, найновіше мале → ✓', {'docs/summary/P_SUMMARY_2026-10-01.md': sec(10) * 3, 'docs/summary/P_SUMMARY_2026-10-18_s2.md': sec(3)}, '✓', ''),
             ('архів ротації journal/ не рахується → ✓', {'tools/claude-code/hooks/journal/HOOK_JOURNAL_2026-10.md': sec(40)}, '✓', ''),
             ('M5: мертвий шлях у живому .md → ⚠', {'README.md': 'див. `tools/gone_v1.py`\n'}, '⚠', 'мертвих шляхів 1'),
             ('M5: хвіст наявного шляху (`data/x.json` = `site/data/x.json`) → ✓', {'site/data/x.json': '{}', 'README.md': 'дані — `data/x.json`\n'}, '✓', ''),
             ('M5: кириличний шлях (git бере його в лапки без core.quotePath=false) → ✓ — пропуск AE S99', {'ДЛЯ_ОЛІ/HANDOFF_для_Claude.md': 'x', 'README.md': 'див. `ДЛЯ_ОЛІ/HANDOFF_для_Claude.md`\n'}, '✓', ''),
             ('M5: шлях від теки документа → ✓', {'docs/a/b.md': 'поруч — `c/d.md`\n', 'docs/a/c/d.md': 'x'}, '✓', ''),
             ('M5: блок коду, розділ історії, Репо:шлях, гола назва, DECISIONS → ✓', {'README.md': '```\n`tools/x/y.py`\n```\n## Переїзд — старий шлях\n`old/a.md`\n## Далі\n`QR-Lens:tools/q.py` · `gone.py`\n', 'docs/DECISIONS.md': '`tools/dead/z.py`\n'}, '✓', ''),
             ('M6: `AE-X` ✅ у самері, у черзі відкритий → ⚠', {'docs/CHERGA.md': Q, 'docs/summary/P_SUMMARY_2026-10-18.md': '## §0\n- `AE-X` ✅ зроблено\n'}, '⚠', 'черга відстала від самері 1'),
             ('M6: «`AE-X`: підкрок ✅» і закритий у черзі `AE-Y` → ✓', {'docs/CHERGA.md': Q.replace('| `AE-Y` | y | ' + D + ' | z |', '| `AE-Y` | y | закрито | z |'), 'docs/summary/P_SUMMARY_2026-10-18.md': '## §0\n- `AE-X`: знімок ✅\n- `AE-Y` ✅\n'}, '✓', ''),
             ('M6: «`AE-X` — закриття: …» і «`AE-X` — закрити» (план, не стан) → ✓', {'docs/CHERGA.md': Q, 'docs/summary/P_SUMMARY_2026-10-18.md': '## §0\n- `AE-X` — закриття: чекаємо файл\n- `AE-X` — закрити після PR\n'}, '✓', ''),
             ('M6: «`AE-X` — закрито» → ⚠', {'docs/CHERGA.md': Q, 'docs/summary/P_SUMMARY_2026-10-18.md': '## §0\n- `AE-X` — закрито 06.12\n'}, '⚠', 'черга відстала від самері 1')]
    QH = '## Відкрите\n| id | предмет | відкрито | умова |\n|---|---|---|---|\n'; QT = '\n-----\n## Відкладено\n| `AE-Z` | старе | 01.01.2020 | x |\n'
    cases += [('M17: злитий пункт «`AE-P` · `AE-H`» 40 дн. → ⚠ (AE S156: був невидимий)', {'docs/CHERGA.md': QH + f'| `AE-P` · `AE-H` | x | {OLD} | y |' + QT}, '⚠', 'черга: вік · стеля · довгий рядок 1'),
              ('M17: рядок 2100 знаків → ⚠', {'docs/CHERGA.md': QH + f'| `AE-L` | {"ж" * 2100} | {D} | y |' + QT}, '⚠', 'черга: вік · стеля · довгий рядок 1'),
              ('M17: 13 кроків карти маршруту («### … карта кроків») — не пункти → ✓ (EquipLens S41: «22 > 12» хибне)', {'docs/CHERGA.md': QH + f'| `AE-1` | x | {D} | y |\n### Маршрут · карта кроків\n| крок | що |\n|---|---|\n' + ''.join(f'| `S-{n}` | x | {D} | y |\n' for n in range(13)) + '### Далі\n| `AE-2` | x | {D} | y |'.replace('{D}', D) + QT}, '✓', ''),
              ('WARN-1 (3): самері 21 КБ (≥ 80 % стелі) → ⓘ «на переїзді нове самері», не ⚠', {'sessions/X_summary_S1.md': 'ж' * 10900}, '✓', 'на переїзді нове самері'),
              ('M19: шапка з двома версіями → ⚠ (зуб; Routes правило 16)', {'tools/X.md': '# X\n\n> версія: 1.3 · 22.11.2026 (v1.2 · 09.10.2026)\n\n## 1\nтекст\n'}, '⚠', 'шапок з кількома версіями'),
              ('M19: одна версія · KERNEL-штамп · історія після «## » — ✓', {'tools/Y.md': '# Y\n> KERNEL v2 · 31.07.2026\n> версія: 2 · 01.11.2026\n\n## Історія\n- v1 · 01.10.2026\n'}, '✓', ''),
              ('M18: «S7 §0 п.4» — у §0 самері S7 лише п.1–3 → ⚠ (іспит 27 S41)', {'sessions/X_summary_S7_T.md': '# x\n\n## §0 · ВІДКРИТЕ\n\n1. a\n2. b\n3. c\n\n## §1\n4. не §0\n', 'lens/B.md': 'див. S7 §0 п.4\n'}, '⚠', 'вказівників «S<N> §0 п.K» у нікуди 1'),
              ('M18: «S7 §0 п.1-в» живий, «S9 §0 п.2» — самері нема тут → ✓', {'sessions/X_summary_S7_T.md': '# x\n\n## §0\n\n1. a\n1-в. b\n', 'lens/B.md': 'див. S7 §0 п.1-в і S9 §0 п.2\n'}, '✓', ''),
              ('M17: 13 пунктів → ⚠', {'docs/CHERGA.md': QH + ''.join(f'| `AE-{n}` | x | {D} | y |\n' for n in range(13)) + QT}, '⚠', 'черга: вік · стеля · довгий рядок 1'),
              ('M17: свіжі короткі 12 · старе й довге лише у «Відкладено» → ✓', {'docs/CHERGA.md': QH + ''.join(f'| `AE-{n}` | x | {D} | y |\n' for n in range(12)) + QT + f'| `AE-W` | {"ж" * 2100} | 01.01.2020 | y |\n'}, '✓', '')]
    cases += [('M7: «§13-д» без заголовка §13 → ⚠', {'lens/S.md': '## §1 А\nx\n## §2 Б\nx\n## §3 В\nдив. §13-д\n'}, '⚠', 'мертвих адрес § 1'),
              ('M7: «§3-п.2» є заголовок · «gov §12.4» · «Бібліотека §7.1» → ✓', {'lens/S.md': '## §1 А\nx\n## §2 Б\nx\n## §3 В\nдив. §3-п.2 · gov §12.4 · Бібліотека §7.1\n'}, '✓', '')]
    cases += [('M9: прилад, про який не каже жоден .md → ⚠', {'tools/gone_v1.py': 'x', 'README.md': 'нічого\n'}, '⚠', 'приладів без згадки 1'),
              ('M9: файли теки, яку .md називає повним шляхом зі слешем → згадані', {'tools/cases/pg/1.page.txt': 'x', 'README.md': 'зразки — `tools/cases/pg/`\n'}, '✓', ''),
              ('M9: прилад згаданий іменем без розширення → ✓', {'tools/stand/walk_v2.py': 'x', 'docs/REPO_LAYOUT.md': 'прохід walk_v2 — чинний\n'}, '✓', '')]
    cases += [('M25: тест з рядком в індексі, але без гейту → ⚠ (QR qr_history_test, зуб DH_INJECT=launch)', {'tools/x_test.mjs': 'x', 'lens/I.md': '`node tools/x_test.mjs` — запуск, коли змінив\n'}, '⚠', 'приладів ніхто не запускає 1'),
              ('M25: той самий тест у гейтах CLAUDE.md → ✓', {'tools/x_test.mjs': 'x', 'CLAUDE.md': 'node tools/x_test.mjs\n'}, '✓', ''),
              ('M25: ручний прилад продукту лише названо → ✓ з ⓘ · згадка в коментарі коду — не запуск', {'tools/hand.py': 'x', 'tools/o.py': '# див. hand.py\n', 'CLAUDE.md': 'o.py\n', 'lens/I.md': '`tools/hand.py` — опис\n'}, '✓', 'ⓘ приладів без моменту запуску 1')]
    KD = {'kernel/Lens_INDEX.md': 'карта\n', 'CLAUDE.md': 'двері: `tools/claude-code/TESTER.md` · `kernel/Lens_governance_CHERGA.md`\n', 'tools/claude-code/TESTER.md': 'прохід `explore_x.py`\n', 'kernel/Lens_governance_CHERGA.md': 'черга\n'}
    cases += [('M23: новий прилад ядра без дверей (згадка лише в черзі) → ⚠', dict(KD, **{'tools/claude-code/new_tool.py': 'x', 'kernel/Lens_governance_CHERGA.md': '`new_tool.py`\n'}), '⚠', 'файлів ядра без дверей 1'),
              ('M23: через документ, на який ведуть двері → ✓', dict(KD, **{'tools/claude-code/explore_x.py': 'x'}), '✓', ''),
              ('M23: чужий basename (tools/lab/season.js при рядку про tools/claude-code/season.js) → ⚠ (Sol №2)', dict(KD, **{'CLAUDE.md': 'рушій `tools/claude-code/season.js` · `tools/claude-code/TESTER.md` · `kernel/Lens_governance_CHERGA.md`\n', 'tools/claude-code/season.js': 'x', 'tools/lab/season.js': 'y'}), '⚠', 'файлів ядра без дверей 1')]
    F = 'Кожне правило — **Правило** · **Чому** · **Як перевірити**.\n'
    cases += [('M8: форма оголошена, розділ з правилом без перевірки → ⚠', {'lens/F.md': F + '### 1 А\n**Правило.** x\n**Як перевірити.** y\n### 2 Б\n**Правило.** z\n'}, '⚠', 'правил без «Як перевірити» 1'),
              ('M8: без оголошеної форми · K2:n/a · перевірка є → ✓', {'lens/G.md': '### 1\n**Правило.** x\n', 'lens/F.md': F + '### 1\n**Правило.** x\n<!-- K2:n/a -->\n### 2\n**Правило.** y **Як перевірити:** z\n'}, '✓', '')]
    C = 'kernel/cookbook/X_cookbook_1.md'
    cases += [('M10: свіжий рецепт без дати джерела → ⚠', {C: '# Том\n## A1. Кнопка\nтекст без дати\n## A2. Поле\nджерело web.dev, 05.11.2026\n'}, '⚠', 'свіжих рецептів без дати джерела 1'),
              ('M10–M12: дати є · посилання живе · A9 зарезервовано → ✓', {C: '# Том\n## A1. Кнопка\nпара — A2; A9 — зарезервований номер\n(2026-11-05)\n## A2. Поле\nweb.dev, 05.11.2026\n'}, '✓', ''),
              ('M10: рецепт з «**Прецедент:**» (наш випадок) без дати → ✓ (Konst S129, варіант Б)', {C: '# Том\n## A1. Кнопка\nтекст\n**Прецедент:** Drive Lens Batch 26.\n'}, '✓', ''),
              ('M12: посилання на рецепт, якого нема → ⚠', {C: '# Том\n## A1. Кнопка\nдив. A77 · 05.11.2026\n'}, '⚠', 'посилань на неіснуючий рецепт 1'),
              ('M10: «*Прецедент: …*» курсивом без дати → ✓ · M12: кандидат лотка «A121 (cand.)» → живе (S38)', {C: '# Том\n## A1. Кнопка\nтекст; лоток — A121 (cand.)\n*Прецедент: QR Lens Batch 25.2.*\n', 'kernel/cookbook/Lens_cookbook_delta_running.md': '# Лоток\n### A121 (cand.) · Пружина\nx\n'}, '✓', '')]
    S = 'перед будь-якою правкою покажи план мікроскоп і дочекайся слова так від konst'
    PR = {'tools/claude-code/PROFILE.md': '# Профіль\n```text\n· ' + S + '\n```\n'}
    R = '---\npaths:\n  - "site/**"\n---\nправило\n'
    cases += [('M13: речення профілю дослівно в CLAUDE.md ядра → ⚠', dict(PR, **{'CLAUDE.md': '- ' + S.capitalize() + '.\n'}), '⚠', 'копій між щосесійними 1'),
              ('M13: те саме правило іншими словами → ✓', dict(PR, **{'CLAUDE.md': '- план і мікроскоп показати до правки; чекати згоди konst\n'}), '✓', ''),
              ('M13: дослівно, але з <!-- copy-ok: причина --> → ✓', dict(PR, **{'CLAUDE.md': '- ' + S + ' <!-- copy-ok: тест -->\n'}), '✓', ''),
              ('M13: правило з paths:, на яке не вказує CLAUDE.md → ⚠', {'CLAUDE.md': 'x\n', '.claude/rules/ui.md': R}, '⚠', 'копій між щосесійними 1'),
              ('M13: правило з paths: і вказівник у CLAUDE.md → ✓', {'CLAUDE.md': 'UI — `.claude/rules/ui.md`\n', '.claude/rules/ui.md': R}, '✓', ''),
              ('M13: спільний зворот 7 слів у різних правилах → ✓', dict(PR, **{'CLAUDE.md': '- тривога cloudflare у звіті одразу після «що ти побачиш» першою\n', 'tools/claude-code/PROFILE.md': '```text\n· рядки frame_check у звіті одразу після «що ти побачиш» з пропозицією\n```\n'}), '✓', ''),
              ('M13: ядра нема → ⓘ, не мовчазне ✓', {'CLAUDE.md': 'x\n'}, '✓', 'ⓘ ядра поруч нема')]
    cases += [('M14: речення профілю дослівно в документі репо (не щосесійному) → ⚠', dict(PR, **{'tools/G.md': '- ' + S + '\n'}), '⚠', 'копій щосесійного шару в документах 1'),
              ('M14: те саме в знімку (самері, журнал, файл з датою) → ✓', dict(PR, **{'docs/summary/P_SUMMARY_2026-11-13.md': '- ' + S + '\n', 'docs/AUDIT.md': S + '\n', 'docs/e/R_2026-11-13.md': S + '\n'}), '✓', ''),
              ('M14: лише вказівник-шлях на дім (`tools/claude-code/PROFILE.md` «ЦИКЛ») → ✓', dict(PR, **{'tools/G.md': '- цикл — `tools/claude-code/PROFILE.md` «ЦИКЛ ПЛАНУВАННЯ», тут не повторюємо\n'}), '✓', ''),
              ('M14: дослівно з <!-- copy-ok: причина --> → ✓', dict(PR, **{'tools/G.md': '- ' + S + ' <!-- copy-ok: повна версія -->\n'}), '✓', ''),
              ('M15: те саме речення у двох документах → ⓘ (не ⚠: старий борг)', {'tools/A.md': '- кожен крок звіряти з журналом рішень і писати причину в коміт\n', 'tools/B.md': 'кожен крок звіряти з журналом рішень і писати причину в коміт\n'}, '✓', 'ⓘ дублів між документами 1')]
    KP = {'tools/claude-code/PROFILE.md': 'профіль\n', 'kernel/A.md': 'x\n'}   # ознака ядра для M22
    cases += [('M22: «НЕ питає дозволу» у правилах ядра → ⚠', dict(KP, **{'CLAUDE.md': 'Агент НЕ питає дозволу.\n'}), '⚠', 'наголосів великими 1'),
              ('M22: заголовок · `КОД НЕ` · «НЕ цитата» · назви «ОДИН ГОДИННИК», «ПАТЧ / ЗАМІНА / НОВИЙ» · абревіатура ПК · «У» → ✓', dict(KP, **{'CLAUDE.md': '## §3 НЕ в черзі\n`НЕ` код; «НЕ чіпати» — слова; суддя ОДИН ГОДИННИК; типи ПАТЧ / ЗАМІНА / НОВИЙ; на ПК; У черзі\n'}), '✓', ''),
              ('M22: той самий наголос у продукті → ⓘ, не ⚠', {'CLAUDE.md': 'Агент НЕ питає дозволу.\n'}, '✓', 'ⓘ наголосів великими в правилах 1'),
              ('M22: наголос у файлі поза правилами (lens/X.md) → ✓', dict(KP, **{'lens/X.md': 'Агент НЕ питає.\n'}), '✓', '')]
    PW = {'docs/index.html': '<html>' + 'x' * (300 * 1024), 'docs/manifest.json': '{}'}
    cases += [('M24: PWA-білд 300 КБ без src/ і «джерела:» → ✓ з ⓘ A133 (не ⚠)', dict(PW, **{'CLAUDE.md': 'x\n'}), '✓', 'ⓘ PWA-білд docs/index.html 300 КБ'),
              ('M24: те саме, але є src/ → тиша', dict(PW, **{'src/app.js': 'x'}), '✓', ''),
              ('M24: рядок «джерела:» в ARCHITECTURE → тиша', dict(PW, **{'lens/X_ARCHITECTURE.md': '- **Джерела:** `parts/`\n'}), '✓', ''),
              ('M24: рядок «дерево: виняток — причина» → тиша', dict(PW, **{'CLAUDE.md': 'дерево: виняток — один HTML свідомо\n'}), '✓', ''),
              ('M24: білд 100 КБ (< стелі) → тиша', {'docs/index.html': 'x' * 102400, 'docs/manifest.json': '{}'}, '✓', ''),
              ('M24: HTML без manifest.json (не PWA) → тиша', {'docs/index.html': 'x' * (300 * 1024)}, '✓', '')]
    for name, fs, want, part in cases:
        g, t = line(repo(fs)); ok = g == want and part in t
        print(('✓' if ok else '✗') + ' ' + name + ('' if ok else f' → {t}')); bad += not ok
    for n_, fs_ in (('src/', dict(PW, **{'src/app.js': 'x'})), ('джерела:', dict(PW, **{'lens/X_ARCHITECTURE.md': '- **Джерела:** `parts/`\n'})), ('виняток', dict(PW, **{'CLAUDE.md': 'дерево: виняток — один HTML свідомо\n'})), ('100 КБ', {'docs/index.html': 'x' * 102400, 'docs/manifest.json': '{}'}), ('без manifest', {'docs/index.html': 'x' * (300 * 1024)})):   # Sol №5: тиша — явно «M24 немає», не порожній підрядок
        ok_ = not pwa_tree(repo(fs_)); print(('✓' if ok_ else '✗') + f' M24 тиша ({n_}): pwa_tree порожній'); bad += not ok_; cases.append(None)
    for n_, fs_ in (('фікстура tests/', {'tests/fixtures/index.html': 'x' * (300 * 1024), 'tests/fixtures/manifest.json': '{}'}), ('src/ без веб-файлів', dict(PW, **{'src/cli.py': 'x'})), ('виняток у блоці коду', dict(PW, **{'CLAUDE.md': '```\nдерево: виняток — причина\n```\n'})), ('виняток без причини', dict(PW, **{'CLAUDE.md': 'дерево: виняток\n'}))):
        got_ = pwa_tree(repo(fs_)) if not n_.startswith('фікстура') else pwa_tree(repo(fs_)); want_ = n_.startswith('фікстура')
        ok_ = (not got_) if want_ else bool(got_); print(('✓' if ok_ else '✗') + f' M24 ({n_}): ' + ('тиша' if want_ else 'ⓘ лишається')); bad += not ok_; cases.append(None)
    d24x = os.path.join(tempfile.mkdtemp(prefix='dh-'), 'QR-Lens'); os.makedirs(os.path.join(d24x, 'docs'))
    subprocess.run(['git', 'init', '-q'], cwd=d24x)
    for f_, t_ in PW.items(): open(os.path.join(d24x, f_), 'w').write(t_)
    subprocess.run(['git', 'add', '-A'], cwd=d24x)
    g, t = line(d24x); ok = g == '✓' and 'PWA-білд' not in t
    print(('✓' if ok else '✗') + ' M24: реєстр винятків (тека QR-Lens) → тиша' + ('' if ok else f' → {t}')); bad += not ok; cases.append(None)
    g, t = line(repo({'sessions/X_summary_S1.md': 'ж' * 10900, 'sessions/X_summary_S2.md': 'ж' * 100})); ok = g == '✓' and 'на переїзді' not in t; bad += not ok; cases.append(None)   # EquipLens S42
    g2, t2 = line(repo({'lens/B.md': sec(10)})); ok2 = g2 == '✓' and 'запас' not in t2; bad += not ok2; cases.append(None)
    print(('✓' if ok2 else '✗') + ' SYN-1 т4: розділ 10 КБ → без «запас» (шуму нема)' + ('' if ok2 else f' → {t2}'))
    print(('✓' if ok else '✗') + ' EquipLens S42: самері S1 21 КБ, але є новіше S2 → без ⓘ «на переїзді» (наступник уже є)' + ('' if ok else f' → {t}'))
    H = '> живе доки: пункт відкритий; закрито — файл переноситься в архів брифів\n'
    r1 = [x for x in spread(repo({'docs/A_brief.md': '# A\n' + H + '## §0\nа\n', 'docs/B_brief.md': '# B\n' + H + '## §0\nб\n'})) if x[0] == 'M15']
    r2 = [x for x in spread(repo({'docs/A_brief.md': '# A\n## §0\n' + H, 'docs/B_brief.md': '# B\n## §0\n' + H})) if x[0] == 'M15']
    ok = not r1 and len(r2) == 1; bad += not ok; cases.append(None)
    R = 'робот бере діючу речовину з розділу склад сторінки коли рядка нема\n'
    r3 = [x for x in spread(repo({'docs/A_brief.md': '## §1\n- **S113 (28.10):** ' + R, 'docs/B_brief.md': '## §1\n| 06.11 | ' + R}))if x[0] == 'M15']
    r4 = [x for x in spread(repo({'docs/A_brief.md': '## §1\n- **Крок 7:** ' + R, 'docs/B_brief.md': '## §1\n| 7.11 | ' + R})) if x[0] == 'M15']
    r5 = [x for x in spread(repo({'docs/A_brief.md': '## §1\n**Іспит рецепту:** 31.12.2026 · ' + R, 'docs/B_brief.md': '## §1\n**Іспит рецепту:** 30.12.2026 · ' + R})) if x[0] == 'M15']   # 31.12.2026: два рецепти з однаковим рядком іспиту
    r3 += r5
    ok = not r3 and len(r4) == 1; bad += not ok; cases.append(None)
    print(('✓' if ok else '✗') + ' M15: запис-знімок («- **S113 (28.10)…» · «| 06.11 |») — не дубль; звичайний пункт і номер перевірки «| 7.11 |» — дубль (AE S143)' + ('' if ok else f' → {r3} {r4}'))
    print(('✓' if ok else '✗') + ' M15: шапка з шаблону (до першого «## ») — не дубль; те саме речення в тілі — дубль (AE S143)' + ('' if ok else f' → {r1} {r2}'))
    ENV.update(GIT_AUTHOR_DATE='2025-01-01T00:00:00', GIT_COMMITTER_DATE='2025-01-01T00:00:00')
    g, t = line(repo({'kernel/cookbook/X_cookbook_1.md': '# Том\n## A1. Кнопка\nweb.dev, 01.01.2025\n'})); ENV.clear(); ok = g == '⚠' and 'рецептів > 180 дн. без звірки 1' in t
    print(('✓' if ok else '✗') + ' M11: рецепт не чіпали > 180 днів → ⚠' + ('' if ok else f' → {t}')); bad += not ok; cases.append(None)
    src = repo({'kernel/cookbook/X_cookbook_1.md': '# Том\n## A1. Кнопка\nбез дати\n'}); open(os.path.join(src, 'n.txt'), 'w').write('x')
    subprocess.run(['git', 'add', '-A'], cwd=src); subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 't2'], cwd=src)
    d = tempfile.mkdtemp(prefix='dh-'); subprocess.run(['git', 'clone', '-q', '--depth', '1', 'file://' + src, d], check=True)
    g, t = line(d); ok = 'свіжих рецептів' not in t and 'ⓘ свіжість рецептів не міряна' in t
    print(('✓' if ok else '✗') + ' M10: обрізаний клон — рецепт з граничного коміту не міряється' + ('' if ok else f' → {t}')); bad += not ok; cases.append(None)
    # M26: адреса сусіднього репо — на парі репо поруч (EquipLens S89)
    up = tempfile.mkdtemp(prefix='dh-x-')
    def two(prod, core):
        for n, fs in (('Prod', prod), ('Core', core)):
            shutil.rmtree(os.path.join(up, n), ignore_errors=True); shutil.move(repo(fs), os.path.join(up, n))
        return os.path.join(up, 'Prod')
    core = {'archive/s/Lens_kernel_BRIEF_AB-1_closed.md': 'x', 'kernel/live.md': 'x', 'docs/index.html': 'x', 'a/dup.md': 'x', 'b/dup.md': 'x', 'demo/tele.md': 'x', 'archive/s/moved.md': 'x'}
    def m26(name, md, want, prod=None):
        nonlocal bad
        d = two(prod or {'lens/A.md': md}, core); got = [(x[3], x[4]) for x in x_links(d)]; ok = got == want
        print(('✓ ' if ok else '✗ ') + 'M26: ' + name + ('' if ok else f' → {got}')); bad += not ok; cases.append(None); return d
    d = m26('закритий бриф → нова адреса в архіві (зуб DH_INJECT=xrepo)', 'див. `Core:kernel/Lens_AB-1_brief.md` §6\n', [('Core:kernel/Lens_AB-1_brief.md', 'Core:archive/s/Lens_kernel_BRIEF_AB-1_closed.md')])
    g, t = line(d); ok = g == '✓' and 'мертвих адрес у сусідніх репо 1' in t
    print(('✓' if ok else '✗') + ' M26: на старті — ⓘ, не ⚠ (⚠ без власника = ✗: чуже перенесення спинило б продукт)' + ('' if ok else f' → {g} {t}')); bad += not ok; cases.append(None)
    n, left = x_fix(d); s = open(os.path.join(d, 'lens/A.md')).read(); ok = (n, left) == (1, []) and '`Core:archive/s/Lens_kernel_BRIEF_AB-1_closed.md` §6' in s and not x_links(d)
    print(('✓' if ok else '✗') + ' M26: links --fix міняє адресу, текст навколо цілий, повторний прогін — чисто' + ('' if ok else f' → {n} {left} {s}')); bad += not ok; cases.append(None)
    m26('живий файл, рядок `:12`, репо не поруч, (буде), блок коду → тиша', '`core:kernel/live.md:12` · `Nema:x/y.md` · `Core:kernel/new.md` (буде)\n```\n`Core:kernel/no.md`\n```\n', [])
    m26('два файли з тим самим іменем і загальне ім\'я → нової адреси не вгадує', '`Core:dup.md` · `Core:index.html`\n', [('Core:dup.md', ''), ('Core:index.html', '')])
    m26('архів і §1 самері — історія, §0 живого самері судиться', '', [('Core:kernel/no.md', '')],
        {'archive/old.md': '`Core:kernel/no.md`\n', 'sessions/P_session_summary_S1_X.md': '## §0 ВІДКРИТЕ\n`Core:kernel/no.md`\n## §1 Що зроблено\n`Core:kernel/gone.md`\n'})
    d = m26('збіг лише за іменем → кандидат; суфікс .ts судиться (Sol №4, №5)', '`Core:prod/tele.md` · `Core:src/store.ts`\n', [('Core:prod/tele.md', 'Core:demo/tele.md'), ('Core:src/store.ts', '')])
    n, left = x_fix(d); ok = n == 0 and len(left) == 2
    print(('✓' if ok else '✗') + ' M26: --fix кандидата не міняє (Sol №4)' + ('' if ok else f' → {n} {left}')); bad += not ok; cases.append(None)
    R = '`Core:kernel/moved.md`'; S1 = f'## §0 ВІДКРИТЕ\n{R}\n```\n{R}\n```\n## §1 Що зроблено\n{R}\n'
    d = two({'sessions/P_session_summary_S1_X.md': S1}, core); n, left = x_fix(d); s = open(os.path.join(d, 'sessions/P_session_summary_S1_X.md')).read()
    ok = n == 1 and s == S1.replace(R, '`Core:archive/s/moved.md`', 1)
    print(('✓' if ok else '✗') + ' M26: --fix міняє лише §0, а §1 (історія) й блок коду — ні (Sol №3)' + ('' if ok else f' → {n} {s}')); bad += not ok; cases.append(None)
    shutil.rmtree(up, ignore_errors=True)
    print(f'selftest: {len(cases) - bad}/{len(cases)}'); return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'selftest': sys.exit(selftest())
    if a and a[0] == 'caps':   # M22: перелік або --fix
        r = next((x for x in a[1:] if not x.startswith('--')), '.'); res = caps_emphasis(r, fix='--fix' in a)
        for m, f, w in res: print(f'{m} {f} — {w}')
        if '--fix' in a: print('caps --fix: виправлено; перевір git diff')
        sys.exit(0)
    if a and a[0] == 'links':   # M26: перелік або --fix
        r = next((x for x in a[1:] if not x.startswith('--')), '.')
        if '--fix' in a:
            n, left = x_fix(r); print(f'links --fix: замінено {n}, без нової адреси {len(left)}; перевір git diff')
            for f, w, to in left: print(f'M26 {f} — {w} → ' + (f'можливо {to} (збіг лише за іменем) — звір руками' if to else '?'))
        else:
            for f, _, _, w, to, sure in x_links(r): print(f'M26 {f} — {w} → {to or "?"}' + ('' if sure or not to else ' (кандидат)'))
        sys.exit(0)
    root = a[0] if a and not a[0].startswith('--') else '.'
    if '--list' in a:
        for m, f, w in scan(root): print(f'{m} {f} — {w}')
        for f, _, _, w, to, _ in x_links(root): print(f'M26 {f} — {w} → {to or "?"}')
    g, t = line(root); print((g + ' ' if g == '⚠' else '') + t)
