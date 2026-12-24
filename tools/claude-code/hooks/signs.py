#!/usr/bin/env python3
# живе доки: два й більше гачків розпізнають ту саму ознаку в тексті (💡 · стартове повідомлення). Дім — lens-governance:tools/claude-code/hooks/.
"""Спільні ознаки тексту для гачків — одна ознака, один дім (SYN-1 т7 · т9, 09.12.2026, ядро SYN1_0912, «так з підсиленням» Konst).

Чому: три гачки шукали «💡 Пропоную» кожен своїм виразом і розходились на «нового … нема» / «нічого нового» (т7);
`memory-guard` впізнавав стартове за «СТАРТ:» великими, `handoff-remind` — «старт…:» будь-якого регістру, шаблон пише «Старт:»,
а стартове SYN1_0912 не мало жодного → хибне спрацювання (т9, 09.12). Світ (09.12.2026): спільний модуль детектора, який імпортує
кожен гачок, і тести на спільному джерелі (dev.to «riskiest regex… regressed three times»: та сама логіка у двох файлах — дрейф;
ajhahnde/eeco commitguard: «shared detector… patterns stay one source of truth»). Не беремо YAML-файл правил: ознак дві.

  idea(text)             → суть 💡 (текст після «💡 Пропоную:») або None — нема 💡 чи чесне «ідей нема»
  is_starter(text, repo) → True: рядок «старт…:» (будь-який регістр) або ≥ 60 % рядків тексту — з блоку «Стартове повідомлення» найновішого самері
  python3 signs.py selftest

Імпорт із вбудованого Python гачка `.sh`: `sys.path.insert(0, os.environ['LENS_HOOKS_DIR'])` (тека гачків експортує сам `.sh`).
Імпорт упав — гачок падає голосно (журнал падінь гачків, `handoff_check`), а не мовчить зі старою копією.
"""
import os, re, sys

IDEA_HEAD = re.compile(r'💡\s*\**\s*Пропоную\s*\**\s*[:—–-]?\s*\**\s*')
# «ідей нема» — чесна відповідь, не 💡: перше речення починається з «ідей/нових/нового/нічого/нема» і має «нема/немає»,
#   або в перших 80 знаках «нічого нового» / «ідей … нема». Об'єднання ознак handoff-remind (AE S146) і konst-miss (REV-7 Г4, S62).
NO_IDEA_START = re.compile(r'(?:ідей|нових|нового|нічого|нема|немає)(?![\w\'’])[^.!?\n]{0,60}?(?<![\w\'’])(?:нема|немає|нового)(?![\w\'’])|(?:нема|немає)(?![\w\'’])', re.I)
NO_IDEA_ANY = re.compile(r'нічого\s+нового|ідей[^\n]{0,30}?(?<![\w\'’])(?:нема|немає)(?![\w\'’])', re.I)
STARTER = re.compile(r'(?im)^\s*\**\s*старт\w*\s*\**\s*:')
BLOCK = re.compile(r'(?ims)^#+[^\n]*стартов[^\n]*\n.*?```\w*\n(.*?)```')


def idea(text):
    m = IDEA_HEAD.search(text or '')
    if not m: return None
    rest = text[m.end():]
    head = rest.strip().split('\n', 1)[0]
    if NO_IDEA_START.match(head) or NO_IDEA_ANY.search(head[:80]): return None
    return rest.strip() or None


def _lines(t):
    return {re.sub(r'\s+', ' ', l).strip() for l in (t or '').splitlines() if len(l.strip()) > 10}


def starter_block(summary_text):
    m = BLOCK.search(summary_text or '')
    return m.group(1) if m else ''


def is_starter(text, repo=None, summary_path=None):
    if STARTER.search(text or ''): return True
    if summary_path is None and repo:
        try:
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            import handoff_check
            summary_path = handoff_check.latest_summary(repo)
        except Exception:
            summary_path = None
    if not summary_path or not os.path.isfile(summary_path): return False
    want = _lines(starter_block(open(summary_path, encoding='utf-8').read()))
    got = _lines(text)
    return bool(want and got) and len(got & want) >= 0.6 * len(got)


IDEAS = [   # (текст, чи це 💡) — спільні випадки; syn_selftest т7 жене їх через усі три гачки
    ('💡 Пропоную: зробити мапу продукту.', True),
    ('💡 **Пропоную:** зробити мапу продукту.', True),
    ('**💡 Пропоную:** зробити мапу продукту.', True),
    ('💡 Пропоную — винести ознаку в один дім.', True),
    ('💡 Пропоную: ідей нема.', False),
    ('💡 **Пропоную:** нового поза твоїм питанням нема.', False),   # розходились: konst-miss казав «ідея»
    ('💡 Пропоную: нових ідей поза планом нема', False),
    ('💡 Пропоную — нічого нового', False),                         # розходились: handoff-remind казав «ідея»
    ('Готово, без 💡.', False),
]
START_TODAY = ('Ядро lens-governance, гілка main. Самері — sessions/Lens_gov/Lens_governance_session_summary_SYN1_0912.md, §0 — що відкрите.\n'
               'Попередня сесія AUDIT_0712 закрила аудит пакетом, FAB-1, EXAM-3R, печатку ядра (tools/claude-code/core_sync.py) і детектор мертвих проходів.\n'
               'Далі: ⏰ 15.12 суддя Г1 · ⏰ 16.12 звірка суддів SYN-1 · черга ядра. Межі: продукти лише читання, Fable — ні, кожен крок — коміт + read-back.')


# ── RECIPE-1 крок 1 (Konst 22.12.2026: «рецепти повинні виникати, коли вони потрібні»): план кроку з інтерфейсом мусить мати слід рецепта —
#   номер (A58, B3.2, T7) або «рецепта нема: шукав …». Поки ТІНЬ (promise-guard.sh shadow «recipe-plan»): лише пише, не блокує; вирок — ⏰ у черзі ядра.
R_PLAN = re.compile(r"(^|\n)\s*(#+\s*)?(\*\*)?\s*(План\b|Мікроскоп\b)", re.I)
R_UI = re.compile(r"(?<![\w'’])(щит\w*|шіт\w*|екран\w*|кнопк\w*|картк\w*|плитк\w*|вкладк\w*|шапк\w*|анімац\w*|інтерфейс\w*|css|html)(?![\w'’])", re.I)
R_NUM = re.compile(r"(?<![\w-])[AАBВTТ]\d{1,3}(\.\d+)?(?![\w])")
R_NONE = re.compile(r"рецепта\s+нема\s*:\s*шукав|рецепт не стосується|крок не вирішує форму", re.I)
def recipe_gap(msg):
    """План з інтерфейсом, а рецепта не названо й не сказано, що його нема → ('recipe-none', перше слово-ознака)."""
    if os.environ.get('SIGNS_INJECT') == 'recipe': return None   # зуб
    m = R_PLAN.search(msg or '')
    if not m or R_NONE.search(msg) or R_NUM.search(msg): return None
    u = R_UI.search(msg[m.start():]); return ('recipe-none', f'план з «{u.group(0)}», рецепта не названо') if u else None
RECIPE_CASES = [('план щита без рецепта → тінь пише', '## План\nНовий щит адмінки з плитками', True), ('план з A58 → тиша', '## План\nЩит за `A58`', False),
 ('план з T7 (бот) → тиша', '**План**\nкнопка за T7', False), ('«рецепта нема: шукав …» → тиша', '## План\nКартка. Рецепта нема: шукав «плитки», A не знайшов', False),
 ('план гачка, не інтерфейс → тиша', '## План\nПравлю регекс гачка', False), ('звіт без плану → тиша', 'Щит готовий, кнопка працює', False)]

# Тінь «id без пояснення» (Konst 23.12.2026: «Це що таке? Чи міг би ти пояснювати брифи, які ти згадуєш?… щоб це не був якийсь зайвий шум та стіна тексту»):
# пункт черги у звіті хоч раз іде як `id` «назва» — кілька слів, що це дасть. Судить лише наявність, не якість; id — за формою СЛОВО-ЧИСЛО в бектиках, коди в блоках ``` не рахуються.
ID = re.compile(r"`([A-Z][A-Z0-9]*(?:-[A-Z]+)*-\d+)`")
def id_bare(msg):
    body = re.sub(r"```.*?```", " ", msg, flags=re.S); bare = []
    for i in dict.fromkeys(ID.findall(body)):
        first = body[body.find('`' + i + '`'):]   # судимо першу згадку: пояснення нижче читача вже не рятує; кінець тексту після пояснення — теж пояснення (аудит v28)
        if not re.match(r"`" + re.escape(i) + r"`[\s*_]*«[^»\n]{2,80}»[\s*_]*(?:[—–:(|,]|це)[\s*_]*(?:[^\s|]+(?:\s+|$)){2,}", first): bare.append(i)
    return ('id-bare', ', '.join(bare)) if bare else None
ID_CASES = [('голий id першим, пояснення нижче → тінь пише', '`UI-1` готово.\n`UI-1` «Вікно адреси» — простіше знайти свій дім.', True), ('пояснення — останні слова тексту → тиша', 'Далі `UI-1` «Вікно адреси» — знайти дім', False),
 ('голий id → тінь пише (зуб)', 'Далі — `BOARD-1` і вирок.', True), ('id з назвою без пояснення → тінь пише', 'Далі `BOARD-1` «Графік з сервера».', True),
 ('id, назва, пояснення → тиша', '`BOARD-1` «Графік з сервера» — години бере наш сервер, не телефон', False), ('пояснено раз, далі голий → тиша', '**`UI-1` «Вікно адреси»** (простіше знайти свій дім).\nПотім `UI-1`.', False),
 ('рядок таблиці → тиша', '| `UI-1` «Вікно адреси» | простіше знайти свій дім |', False), ('код і стартове в блоці → тиша', '```\n`UI-1` далі\n```', False), ('рецепт A42, файл UI-2_card → тиша', 'за `A42`, тека `UI-2_card`', False)]

def selftest():
    import tempfile
    cases = [(f'idea: {t[:44]}… → {"ідея" if want else "не ідея"}', bool(idea(t)) == want) for t, want in IDEAS]
    d = tempfile.mkdtemp(prefix='signs_'); sp = os.path.join(d, 's.md')
    open(sp, 'w', encoding='utf-8').write('# S\n\n## Стартове повідомлення (переїзд)\n\n```text\n' + START_TODAY + '\n```\n')
    cases += [('starter: «Старт:» з шаблону → так', is_starter('Продукт.\nСтарт: рядки env_check')),
              ('starter: «СТАРТ:» старих самері → так', is_starter('x\nСТАРТ:\ny')),
              ('starter: стартове SYN1_0912 без «старт:» ≡ блоку самері → так (хибне memory-guard 09.12)', is_starter(START_TODAY, summary_path=sp)),
              ('starter: звичайне повідомлення Konst → ні', not is_starter('Так, роби крок 2 з підсиленням, поїхали.', summary_path=sp)),
              ('starter: стартове + новий рядок-рішення Konst зверху — більшість рядків з блоку → так (прийнятий ризик AE S106)',
               is_starter('Ще: Fable — ні, opus — так.\n' + START_TODAY, summary_path=sp))]
    bad = 0
    for n, ok in cases: bad += not ok; print(f'{"✓" if ok else "✗"} {n}')
    print(f'─── signs selftest: {len(cases) - bad}/{len(cases)} ───'); return 1 if bad else 0


if __name__ == '__main__':
    if sys.argv[1:2] == ['selftest']: sys.exit(selftest())
    print(__doc__); sys.exit(2)
