#!/bin/bash
# живе доки: агент звітує Konst словами «можна /compact» і рядками «пропуск Konst» у журналі гачків. Дім — lens-governance:tools/claude-code/hooks/ (AE S146, «так» Konst 14.11.2026).
# Чому (Konst S146: «мені мало того, що ти просто записав… щоб ти виконував те, що пишеш, а не просто написав»): двічі за сесію агент
#   (1) сказав «можна /compact», не прогнавши сторож стиснення, і (2) звітував рядком «пропуск Konst» у журналі як дією, хоча виправлення ще не було.
#   Правило «будь уважнішим» не спрацювало двічі → машина судить лише вимірне: сторож · хеш коміту · зуб.
# Подія Stop (code.claude.com/docs/en/hooks «Stop»: last_assistant_message, decision block + reason, stop_hook_active; 14.11.2026):
#   ① у відповіді «можна /compact» → сам проганяє сторож стиснення (precompact_guard.sh, «ручне», позначки — у тимчасову теку) → зупинив би → block з його причиною;
#   ② рядок «пропуск Konst», доданий у HOOK_JOURNAL.md цією сесією (комітами з міткою сесії + незакомічене), без хешу коміту, що є в git, або без зуба
#      (selftest · --inject · INJECT · чек-лист) → block; виняток — «НЕ ЗРОБЛЕНО: чому · коли» в рядку;
#   ③ є такий відкритий рядок цієї сесії, а у відповіді нема слів «не зроблено» в перших 1500 знаках → block (Konst бачить невиконане першим, не «записано»).
#   ④ (REV-4, AE S148) «ревізія ✓ / пройдена / зроблена / чиста» поза лапками й кодом → у відповіді печатка handoff_check.py revision
#      «ревізія ✓ · HEAD <репо>@<h7> … · ✗ 0 · …» (✓ — лише машина ✗ 0 і іспит handoff_exam «незрозуміло 0» або вирок «справжніх 0 з K» на цьому HEAD) саме на поточному HEAD, і та сама — у мітці
#      ревізії (пише лише revision) → інакше block. Та сама заява — «все записано», «пам'ять повна / ціла», «нічого не загубили» (REV-5 Л3).
#   stop_hook_active не пропускає (інакше друга спроба обходила б суд), але стеля — 3 зупинки поспіль, далі пропуск і рядок «⚠ обійдено» у stderr (журнал помилок диспетчера /tmp/lens-hook-errors-<сесія>.log, не журнал спрацювань).
#   ⑤ (REV-7 Г1, EquipLens S62 06.12.2026 — рішення агента за дорученням Konst; тінь 2/2 сесій, хибних 0) судді тіні нижче — «заява дії = доказ» і рядок
#      «пам'ять: …» — тепер і в блоці stop() (proof_gap); запобіжник — вердикти «хибне» в журналі гачків, знаменник — ходи тіні (`tally`): хибних > 1 на 10 ходів → назад у тінь. Зуб: PG_INJECT=6.
#   ⑥ (пропуск Konst 06.12.2026, ядро REV-7: «чому ти не видав мені таблицю лімітів») маркер — останнім блоком: нема · не останній · неповний
#      → block (marker_verdict); цифра «5 год» ≡ останній замір list_events у журналі — тінь (mark_numbers): Stop буває раніше за запис журналу. Зуб: PG_INJECT=7.
#   ⑫ (ROUTE-7, Konst 29.12.2026: «після кожної відповіді твоєї роботи… Маршрут, що потребується від мене, що не зроблено») звіт про роботу
#      (≥ 400 знаків без маркера й рядка «пам'ять» і ≥ 2 робочі інструменти в ході) без блоку «Маршрут» або без його рядків «далі», «не зроблено»,
#      «від тебе» → block (route_verdict); коротка відповідь чи відповідь без роботи — тиша. Зуб: PG_INJECT=14.
#   ⑦ (REV-7 Г10, EquipLens S63: агент відклав роботу «до стиснення»; Konst 21.11 — стиснення автоматичне) звіт обіцяє роботу
#      «після стиснення» / «чекаю стиснення» / «відкладаю до стиснення» (поза «…» і кодом; «після скиду» — ні: це ліміт) → block «працюй далі». Зуб: PG_INJECT=8.
#   ⑪ (пропуск Konst 25.12.2026: «довірився б на слово… це був би фейл») «рецепт A140 готовий / перевірено / можна передавати» — лише коли
#      `cookbook_build.py` каже, що за цим текстом рецепта його зібрано (готового коду в рецепті нема — тиша) → інакше block. Зуб: PG_INJECT=13.
# Подія UserPromptSubmit (режим open): кожен рядок таблиці журналу з міткою «НЕ ЗРОБЛЕНО:» (з двокрапкою, не в лапках; будь-якої сесії) → нагадування агентові на початку ходу, доки не закрито.
# Розмиті слова («записав») не судить — зупиняв би даремно. Помилка розбору → тиша (stderr — у журнал помилок диспетчера).
# Зуби: bash promise-guard.sh selftest — на тимчасових репо; PG_INJECT=1|2|3|4|5|6|7|8|9|10 bash promise-guard.sh selftest — кожен ✗ (10 — суддю тіні code-chat вимкнено; зламаний суд червоніє; 9 — голе ім'я файла не шукається в підтеках; 4 — будь-який хеш «народився в ході»; 5 — заяву ревізії не бачить; 6 — судді блоку REV-7 Г1 вимкнено; 8 — суддю «після стиснення» вимкнено).
# Подія Stop (режим shadow, В-377 «так» Konst 14.11.2026 — тінь 2 сесії, далі блок при ≤ 1 хибній на 10 ходів): «заява дії = доказ» — у звіті
#   «записав · закомітив · запушив · виправив · додав · зробив · готово · зроблено · ✅» (не в лапках «…», не в коді, не «не …», не «у ході N» / «S1xx»)
#   → хоч один хеш коміту, що є в git і народився після останнього справжнього повідомлення Konst (transcript_path); «запушив» → він уже в origin/*;
#   кожен хеш звіту — є в git; кожне `файл:рядок` — рядок існує. + злитий сюди memory_line (FAB-1): рядок «пам'ять: …» проти стану git.
#   Вирок — рядком у /tmp/lens-shadow-<сесія>.tsv, нічого не друкує; підсумок — bash promise-guard.sh tally <сесія> (рядком у журнал гачків щосамері).
mode="${1:-stop}"
case "$mode" in selftest|tally) HOOK_IN="{}" ;; *) HOOK_IN="$(cat)" ;; esac
export HOOK_IN PG_SELF="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 - "$mode" "${@:2}" <<'PY'
import json, os, re, subprocess, sys, tempfile, time
HERE = os.environ['PG_SELF']
CLAIM = re.compile(r"(?<![«\"„])(?<!не )(?<!не\s\s)можна\s+(?:робити\s+|запускати\s+)?/compact", re.I)   # у лапках — цитата правила, не заява (хибне S146, хід 11: стартове цитувало сторож)
MISS = re.compile(r"пропуск Konst", re.I)
OPEN = re.compile(r"(?<!«)НЕ ЗРОБЛЕНО:")   # мітка — з двокрапкою; згадка правила «НЕ ЗРОБЛЕНО» в лапках — не обіцянка (хибне S146, хід 9)
HASH = re.compile(r"`(?:[A-Za-z][\w-]*[@:])?([0-9a-f]{7,40})`")   # і `Репо@sha` · `Репо:sha` — чинна адреса ядра (хибне QR CC-34, 24.12: виправлене читалось як незроблене)
TEETH = re.compile(r"зуб|selftest|--inject|INJECT|чек-лист", re.I)
SAID = re.compile(r"не зроблено", re.I)
env = lambda k, d: os.environ.get(k) or d

def git(repo, *a):
    r = subprocess.run(['git', '-C', repo, *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None

def repos():
    root = env('LENS_ROOT', '/home/user')
    return [os.path.join(root, n) for n in sorted(os.listdir(root)) if os.path.exists(os.path.join(root, n, '.git'))] if os.path.isdir(root) else []   # .git-файл — тека worktree (../AE-main)

INJ = os.environ.get('PG_INJECT', '')   # зуби selftest: 10 — тінь code-chat вимкнено; 1 — будь-який хеш «є в git»; 2 — заяву «можна /compact» не бачить; 3 — коміти сесії не рахуються; 4 — будь-який хеш «народився в ході»; 5 — заяву ревізії не бачить; 7 — маркер не судить
def exists(h):
    if INJ == '1': return True
    return any(git(r, 'cat-file', '-e', h + '^{commit}') is not None for r in repos())

def sid(d):
    s = env('CLAUDE_CODE_REMOTE_SESSION_ID', '') or d.get('session_id') or ''
    for p in ('cse_', 'session_'): s = s[len(p):] if s.startswith(p) else s
    return re.sub(r'[^A-Za-z0-9_-]', '', s)

def added_rows(d):
    """Рядки «пропуск Konst», додані в журнал САМЕ цією сесією: «+» рядки її комітів (мітка Claude-Session) і незакоміченого, що й досі є у файлі.
    Не дифф від першого коміту сесії: туди потрапляли рядки інших сесій, злиті з main (хибне ядро AUDIT_0712 07.12: відкритий рядок EquipLens S65 — «цієї сесії»)."""
    j = env('LENS_JOURNAL', os.path.join(HERE, 'HOOK_JOURNAL.md')); repo = os.path.dirname(j)
    s = sid(d); hs = []
    if s and INJ != '3':
        hs = (git(repo, 'log', '--format=%H', f'--grep=Claude-Session: .*{s}', '--', j) or '').split()
    diffs = [git(repo, 'show', '--format=', h, '--', j) or '' for h in hs] + [git(repo, 'diff', 'HEAD', '--', j) or '']
    try: cur = set(l.rstrip('\n') for l in open(j, encoding='utf-8'))
    except OSError: cur = set()
    out = [l[1:] for diff in diffs for l in diff.split('\n') if l.startswith('+') and not l.startswith('+++') and MISS.search(l) and l[1:] in cur]
    return list(dict.fromkeys(out))

def journal_open():
    j = env('LENS_JOURNAL', os.path.join(HERE, 'HOOK_JOURNAL.md'))
    try: return [l for l in open(j, encoding='utf-8') if OPEN.search(l) and l.startswith('|')]
    except OSError: return []

def guard_says():
    t = tempfile.mkdtemp()
    e = dict(os.environ, LENS_FLAG=os.path.join(t, 'flag'), LENS_LOG=os.path.join(t, 'log'), LENS_HELD=os.path.join(t, 'held'), LENS_HOOKS=HERE)
    try:
        r = subprocess.run(['bash', env('LENS_PC_GUARD', os.path.join(HERE, 'precompact_guard.sh'))], input='{"trigger":"manual","custom_instructions":null}',
                           capture_output=True, text=True, errors='replace', env=e, timeout=float(env('PG_TIMEOUT', '45')))   # сторож ріже вивід head -c посеред літери — падіння S146
    except subprocess.TimeoutExpired:   # не встиг — не «пропустив»: заява лишається неперевіреною
        return ("сторож не відповів за " + env('PG_TIMEOUT', '45') + " с — прожени сам: echo '{\"trigger\":\"manual\"}' | LENS_HOOKS=<ядро>/tools/claude-code/hooks "
                "bash <ядро>/tools/claude-code/hooks/precompact_guard.sh; echo $? — «можна /compact» лише після виходу 0 у цьому ході")
    return (r.stderr.strip() or 'вихід 2')[:1500] if r.returncode == 2 else None

_C = r"(?:(?:авто)?стисненн(?:я|ям)|/?compact\w*)"
_F = r"(?:продовжу|зроблю|візьмусь|візьмуся|закінчу|допишу|доведу|закомічу|повернусь|повернуся|решт[ау])"
DEFER = re.compile(rf"{_F}[^.\n]{{0,40}}?після\s+{_C}|після\s+{_C}[^.\n]{{0,40}}?{_F}|(?:чекаю|дочекаюсь|дочекаюся)\s+{_C}|відклада\w*[^.\n]{{0,30}}?до\s+{_C}"
                   r"|\b(?:continue|resume|finish)\b[^.\n]{0,40}?after\s+(?:auto-?)?compact", re.I)
def defer_verdict(msg):
    """⑦ REV-7 Г10: обіцянка роботи «після стиснення» замість роботи зараз. → причина або None."""
    if INJ == '8': return None
    m = DEFER.search(re.sub(r"«[^»\n]*»|„[^“\n]*“|`[^`\n]*`|```.*?```", ' ', msg, flags=re.S))
    if not m: return None
    return ("Ворота «працюй далі» (REV-7 Г10, EquipLens S63; Konst 21.11 — стиснення автоматичне): у звіті «" + m.group(0)[:80] + "».\n"
            "Стиснення не потребує паузи й не чекає тебе: закоміть стан (самері §0) і продовжуй роботу в цьому ж ході. "
            "Стоп — лише за лімітом (`tools/claude-code/CLAUDE_CODE.md` «Паралельні сесії» п.(5)) або словом Konst; тоді пиши «після скиду», не «після стиснення».")

_OK = r"(?:готов(?:ий|о|а|і)(?!\w)|перевірен\w*|зібран\w*|доведен\w*|іспит\w*\s+(?:рецепту\s+)?склад\w+|можна\s+(?:сміливо\s+|безпечно\s+)?(?:переда\w+|брати|відда\w+)|передай\w*|віддаю|хай\s+(?:чита|бере)\w*|✅)"
RECIPE_OK, OK_HEAD = re.compile(r"(?<!\w)" + _OK + "|✅", re.I), re.compile(r"^[\W_]*" + _OK, re.I)
RECIPE_NO = re.compile(r"(?<!\w)(?:не|ні|нема|чи|коли|якщо|буде|ще|доки|поки|щойно)(?!\w)|\?|зламан|бракує|борг", re.I)   # заперечення, питання, майбутнє — не заява
RECIPE_ID = re.compile(r"(?<![\w-])([ABT]\d{1,3})(?!\w|\.\d)")
def recipe_claims(msg):
    """→ (номери, про які сказано «готово», чи є заява про рецепт без номера). Суд — за частиною речення: «A140 готовий, A137 ще збираємо» — лише A140."""
    body = re.sub(r"```.*?```", ' ', msg, flags=re.S); body = re.sub(r"[АВТ](?=\d)", lambda m: 'ABT'['АВТ'.index(m.group(0))], body)   # кирилична «А140» — той самий номер
    body = re.sub(r"«[^«»]*»", ' ', re.sub(r"«\s*`?([ABT]\d{1,3})`?\s*»", r"\1", body)).replace('`', '')
    ids, bare, carry = [], False, []
    for line in body.split('\n'):
        seen = carry
        for part in re.split(r"(?<=[.!?;,])\s+|\s—\s(?=передай)", line):
            mine = RECIPE_ID.findall(part)
            if mine: seen = mine
            if RECIPE_OK.search(part) and not RECIPE_NO.search(re.sub(r'(?i)не потребу\w+', '', part)):   # «готовий і не потребує правок» — заява (Sol 29.12.2026)
                if mine or (seen and OK_HEAD.search(part)): ids += mine or seen
                elif re.search(r"рецепт(?!ор)", part, re.I): bare = True
        carry = seen if line.rstrip().endswith(':') else []
    return list(dict.fromkeys(ids)), bare
def recipe_verdict(msg):
    """⑪ заява «рецепт готовий» без збірки за його текстом. → причина або None."""
    if INJ == '13': return None
    ids, bare = recipe_claims(msg)
    root = os.environ.get('PG_CORE') or os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
    if not (ids or bare) or not os.path.isdir(os.path.join(root, 'kernel/cookbook')): return None
    sys.path.insert(0, os.path.dirname(HERE)); import cookbook_build as bld
    for k in ids or sorted(set(bld.tests(root)) | set(bld.stamps(root))):   # номера нема — мова про рецепт, що має збірку
        mark, why = bld.state(root, k)
        if 'такого рецепта' in why or mark == '✓' or (mark == 'ⓘ' and re.search(r"не\s+звірен", msg)): continue
        return (f"Ворота «сказав — перевір» (Konst 25.12.2026): у звіті рецепт {k} названо готовим, а доказу нема: {why}. "
                + (f"Підключи репо продукту й прожени `python3 tools/claude-code/cookbook_build.py check {k}`, або напиши «код продукту не звірено»." if mark == 'ⓘ' else
                   f"Прожени `python3 tools/claude-code/cookbook_build.py run {k}` (з кореня ядра) або напиши прямо «{k} ще не зібрано»."))
    return None

def verdict(d):
    msg = d.get('last_assistant_message') or ''
    if CLAIM.search(msg) and INJ != '2':
        g = guard_says()
        if g: return ("Ворота «сказав — перевір» (Konst S146): у відповіді «можна /compact», а сторож стиснення на цьому стані зупинить. Його слова:\n" + g +
                      "\nВиправ ✗ (ревізія → коміт → push), тоді пиши «можна /compact». ✗ не пояснювати — виправляти.")
    dv = defer_verdict(msg)
    if dv: return dv
    rv = recipe_verdict(msg)
    if rv: return rv
    sg = seal_gap(msg)   # ④ REV-4: «ревізія ✓» лише з печаткою revision на поточному HEAD
    if sg: return sg
    rows = added_rows(d); bad = []; opened = []
    for r in rows:
        if OPEN.search(r): opened.append(r); continue
        hs = [h for h in HASH.findall(r) if exists(h)]
        if not hs or not TEETH.search(r): bad.append(r)
    if bad:
        return ("Ворота «записав ≠ зробив» (Konst S146): рядок «пропуск Konst» без виправлення — " + bad[0].strip()[:160] + "…\n"
                "Рядок закритий лише з хешем коміту виправлення в бектиках (`abc1234`, що є в git) і зубом (selftest · --inject · пункт чек-листа). "
                "Не встигаєш виправити в цьому ході — напиши в рядку «НЕ ЗРОБЛЕНО: чому · коли» і першими рядками звіту «не зроблено: …». Запис — не дія.")
    if opened and not (SAID.search(msg[:1500]) or SAID.search((d.get('turn_text') or '')[:1500])):   # REPORT-1: «не зроблено» вже на екрані в цьому ж ході
        return ("Ворота «записав ≠ зробив» (Konst S146): у журналі є відкритий рядок цієї сесії «НЕ ЗРОБЛЕНО» (" + opened[0].strip()[:120] +
                "…), а у звіті нема «не зроблено: …» на початку. Konst має бачити невиконане першим — допиши блок «не зроблено: що · чому · коли».")
    return None

REVCLAIM = re.compile(r"ревізі[яюї]\s*(?:[:—–-]\s*)?(?:✓|пройден|пройшл|зроблен|виконан|заверш|проведен|закрит|чист)|(?:все|усе|всё)\s+записан|пам'ять\s+(?:повн|ціл)|нічого\s+не\s+загубил", re.I)   # заява «ревізія ✓ / пройдена / зроблена / чиста»; REV-5 Л3 (AE S155): і «все записано», «пам'ять повна / ціла», «нічого не загубили» — та сама заява повноти; «ревізія ✗» і «не зроблено» — ні   # REV-8 Р6 (Sonnet B5): і «виконана · завершена · проведена · пройшла · закрита»
def hck():
    sys.path.insert(0, os.path.dirname(HERE)); import handoff_check; return handoff_check
def seal_gap(msg):
    """④ REV-4 (Konst AE S148): заява ревізії поза лапками й кодом → у відповіді має бути печатка handoff_check revision на поточному HEAD
    усіх репо сесії, і та сама печатка — у мітці ревізії (її пише лише revision: печатку не надрукуєш руками)."""
    if INJ == '5' or not REVCLAIM.search(plain(msg)): return None
    h = hck(); rs = h.session_repos(env('LENS_ROOT', '/home/user'))
    if not rs: return None
    want = h.stored_seal(rs) or h.seal(rs, 0)   # REV-5 Л3: печатка з мітки revision (у ній «машина: N» і стан іспиту), інакше — очікувана форма
    if want in msg and h.done(rs)[0]: return None   # REV-8 латка 1: печатка ✓ + іспит + push — та сама перевірка, що PreCompact і REV-2
    return ("Ворота «ревізія ✓ = печатка» (REV-4, Konst AE S148): у відповіді заява ревізії, а печатки на поточному HEAD нема"
            + (" (у тексті є, але revision її не ставив — прогін на цьому HEAD дав ✗ або його не було)" if want in msg else "") +
            ".\nПрожени python3 <ядро>/tools/claude-code/handoff_check.py revision на фінальному стані (після останньої правки самері й стартового), "
            "виправ ✗, закоміть, запуш; іспит нового агента — handoff_exam.py run на цьому HEAD (REV-5 Л2: «ревізія ✓» лише з іспитом «незрозуміло 0» або вироком «справжніх 0 з K» — handoff_exam.py verdict); "
            "ще раз revision — і встав його останній рядок як є. Без іспиту чи з «незрозуміло K» заява «✓ / все записано» — неправда: пиши печатку «ревізія ⚠ …» як є. Очікую: " + want)

def counter(d, blocked):
    f = os.path.join(env('LENS_MARK_DIR', '/tmp'), f"lens-promise-{sid(d) or 'x'}.n")
    try: n = int(open(f).read() or 0)
    except (OSError, ValueError): n = 0
    n = n + 1 if blocked else 0
    open(f, 'w').write(str(n)); return n

BLOCK_HINT = {'claim-no-hash': "заява дії — лише з хешем коміту цього ходу в тексті (`abc1234`); дії не було — не пиши дієслово, пиши «план» / «наступним ходом»",
              'claim-old-hash': "доказ — хеш, народжений після останнього повідомлення Konst; старий коміт — історія, не доказ цього ходу",
              'fake-hash': "хеш — лише прогоном (git log), не з голови", 'bad-ref': "`файл:рядок` — лише такий, що існує (греп / wc -l)",
              'unpushed': "«запушив» — лише після push і read-back (git ls-remote ≡ HEAD)",
              'no-line': "профіль «ЗВІТ»: перед маркером — рядок «пам'ять: <коміт> (самері §0 · доми)» або «пам'ять: нового нема»",
              'none-dirty': "«нового нема» — лише коли дерево чисте й HEAD на GitHub: закоміть і запуш або назви коміт",
              'no-sha': "у рядку «пам'ять: …» — хеш коміту або «нового нема»", 'fake-sha': "хеш у «пам'ять: …» — з git, не з голови",
              'no-route': "профіль «ЗВІТ»: перед 💡 — «**Маршрут:**» рядками «Де ми · Далі · Не зроблено · Від тебе» з самері §0 і черги, не з пам'яті чату",
              'route-part': "допиши названий рядок; нема чого сказати — «Не зроблено: нема», «Від тебе: нічого»",
              'no-mark': "останнім блоком — маркер: list_events (rate_limit_event) → python3 <ядро>/tools/claude-code/hooks/ctx_watch.py marker \"<причина>\", блок як є",
              'mark-not-last': "маркер — останнім: після нього нічого (рядок «пам'ять» і 💡 — перед ним)",
              'mark-partial': "маркер — цілим блоком з ctx_watch.py marker, не вручну"}
CLAIM_BLOCK = False   # EquipLens S68 09.12: хибних 2 за ≈ 8 ходів (версія прев'ю Cloudflare `hex` прийнята за коміт) > 1 на 10 → назад у тінь (правило Konst 09.12). Було: 09.12.2026 ядро (рішення агента за дорученням Konst): тінь даних не накопичує (tsv у /tmp гине з контейнером, tally ніхто не пише) → блок; хибні DIGEST 06.12 виправлено тестом; запобіжник — хибних > 1 на 10 ходів → False (журнал гачків)
def proof_gap(d):
    """REV-7 Г1 (рішення агента за дорученням Konst 06.12, EquipLens S62): судді тіні В-377 — у блок. → причина або None."""
    if INJ == '6': return None
    e = dict(d, last_assistant_message=d.get('turn_text') or d.get('last_assistant_message') or ''); bad = []   # REPORT-1: рядок шукаємо в усьому, що Konst бачить у цьому ході
    for name, fn, x in (('маршрут', route_verdict, e), ('пам\'ять', mem_verdict, e), ('маркер', marker_verdict, e)) + ((('заява = доказ', claim_verdict, d),) if CLAIM_BLOCK else ()):
        v = fn(x)
        if v: bad.append(f"Ворота «{name}» (В-377 · REV-7 Г1): {v[1]}\nЯк виправити: {BLOCK_HINT.get(v[0], '')}.")
    if bad: return '\n'.join(bad) + ("\nХибне — вердикт «хибне» в HOOK_JOURNAL.md §1 + тест; хибних > 1 на 10 ходів — назад у тінь (`archive/summaries/Lens_gov/Lens_kernel_BRIEF_REV-7_closed.md` Г1).")
    return None

def stop(d):
    v = '\n\n'.join(x for x in (verdict(d), proof_gap(d)) if x) or None   # REPORT-1: зміст і форма — разом
    if v and counter(d, True) > 3:
        counter(d, False); print("⚠ обійдено: 3 зупинки поспіль — " + v[:120].replace('\n', ' '), file=sys.stderr); return None
    if not v: counter(d, False)
    return v

def open_ctx():
    o = journal_open()
    if not o: return None
    return ("Відкриті обіцянки «НЕ ЗРОБЛЕНО» в журналі гачків (" + str(len(o)) + "): спершу їх — виправлення з хешем і зубом, тоді рядок закрити; "
            "не встигаєш — у звіті першими рядками «не зроблено: …».\n" + "\n".join("· " + l.strip()[:220] for l in o[:5]))

# ── «заява дії = доказ» (В-377) і рядок «пам'ять: …» (злито з memory_line.py, FAB-1) — у блоці (proof_gap); shadow() рахує їм ходи — знаменник запобіжника ──
VERB = re.compile(r"(?<![\w-])(?<!не )(?:записав|закомітив|запушив|виправив|додав|зробив|готово|зроблено)(?![\w-])|✅", re.I)
PUSHED = re.compile(r"(?<![\w-])(?<!не )запушив", re.I)
PAST = re.compile(r"у\s+ході\s+\d+|(?<![\w-])S\d{2,3}(?![\w-])", re.I)   # «у ході 4 записав», «S145: додав» — історія, не заява цього ходу
ANYHASH = re.compile(r"(?<![\w/#.-])(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)([0-9a-f]{7,12}|[0-9a-f]{40})(?![\w/.-])")   # і літера, і цифра: не число, не слово
TICKHASH = re.compile(r"`([0-9a-f]{7,12}|[0-9a-f]{40})`")   # у бектиках — будь-який (S147: ≈ 4 % коротких хешів — самі цифри, голими їх не впізнати)
DIGEST = re.compile(r"(?i)\b(md5|sha-?1|sha-?256|crc32?)\b[^0-9a-f`\n]{0,24}`?[0-9a-f]{7,64}`?|`?[0-9a-f]{7,64}`?(?=[^`\n]{0,24}\b(md5|sha-?1|sha-?256|crc32?)\b)")   # EquipLens S62: md5 сторінки прев'ю (`180506db8014`) — не коміт; хибне «хеш з голови»
PREVIEW = re.compile(r"\[([0-9a-f]{7,12})\]\(https?://\1-[^)\s]+\)")   # EquipLens S68: [e0f14181](https://e0f14181-<воркер>.workers.dev) — версія прев'ю Cloudflare, не коміт; хибне «хеш з голови»
def hashes(body): body = DIGEST.sub(' ', PREVIEW.sub(' ', body)); return list(dict.fromkeys(TICKHASH.findall(body) + ANYHASH.findall(body)))[:10]
REF = re.compile(r"`(?:([A-Za-z][\w.-]*):)?((?:[\w.-]+/)*[\w.-]+\.[A-Za-z0-9]{1,8}):(\d+)(?:[-–]\d+)?`")
MLINE = re.compile(r"(?mi)^[\s>*_`-]*пам['’ʼ]ять\s*[:—-]\s*(.+)$")
MNONE = re.compile(r"(?i)нового\s+нема")

def plain(msg):
    """Текст без коду й цитат: ```…```, `…`, «…», "…" — там дієслово не заява."""
    t = re.sub(r"```.*?```", " ", msg, flags=re.S)
    t = re.sub(r"`[^`\n]*`", " ", t)
    for _ in range(3): t = re.sub(r"«[^«»]*»", " ", t)
    return re.sub(r'"[^"\n]*"|„[^“”\n]*[“”]', " ", t)

def konst_ts(path):
    """Час останнього справжнього повідомлення (рядок, не tool_result) основної гілки запису; нема — None."""
    last = None
    try:
        for l in open(path, encoding='utf-8', errors='replace'):
            if '"user"' not in l: continue
            try: r = json.loads(l)
            except ValueError: continue
            if r.get('type') != 'user' or r.get('isSidechain') or r.get('isMeta'): continue
            c = (r.get('message') or {}).get('content')
            real = isinstance(c, str) or (isinstance(c, list) and any(isinstance(x, dict) and x.get('type') == 'text' for x in c)
                                          and not any(isinstance(x, dict) and x.get('type') == 'tool_result' for x in c))
            if real and r.get('timestamp'): last = r['timestamp']
    except OSError: return None
    if not last: return None
    import datetime; return datetime.datetime.fromisoformat(last.replace('Z', '+00:00')).timestamp()

def where(h):
    for r in repos():
        if git(r, 'cat-file', '-e', h + '^{commit}') is not None: return r
    return None

def claim_verdict(d):
    """→ (вид, текст) або None. Вид: fake-hash · bad-ref · claim-no-hash · claim-old-hash · unpushed."""
    msg = d.get('last_assistant_message') or ''
    body = re.sub(r"```.*?```", " ", msg, flags=re.S)
    hs = hashes(body)
    found = {h: where(h) for h in hs}
    fake = [h for h, r in found.items() if r is None and INJ != '1']
    if fake: return ('fake-hash', f"коміту {fake[0]} зі звіту нема в жодному репо сесії — хеш з голови?")
    for m in REF.finditer(body):
        pre, path, n = m.group(1), m.group(2), int(m.group(3))
        roots = [r for r in repos() if pre and os.path.basename(r).lower() == pre.lower()] if pre else repos()
        if pre and not roots: roots = repos()   # префікс — не назва репо сесії: шукати в усіх
        cands = [path] if os.path.isabs(path) else [os.path.join(r, path) for r in roots]
        if '/' not in path and INJ != '9':   # голе ім'я (`HOOK_JOURNAL_2026-11.md:400`) — файл у підтеці; одне таке ім'я в репо → він (хибне тіні 09.12, ядро SYN1_0912)
            for r in roots:
                hit = [l for l in subprocess.run(['git', '-C', r, 'ls-files'], capture_output=True, text=True).stdout.splitlines() if os.path.basename(l) == path]
                if len(hit) == 1: cands.append(os.path.join(r, hit[0]))
        ok = any(os.path.isfile(c) and sum(1 for _ in open(c, encoding='utf-8', errors='replace')) >= n for c in cands)
        if not ok: return ('bad-ref', f"посилання `{m.group(0).strip('`')}` — такого рядка нема в жодному репо сесії")
    lines = [l for l in plain(msg).split('\n') if VERB.search(l) and not PAST.search(l)]
    if not lines: return None
    if not hs: return ('claim-no-hash', "заява «" + VERB.search(lines[0]).group(0) + "» без хешу коміту: «" + lines[0].strip()[:100] + "»")
    t0 = konst_ts(d.get('transcript_path') or '')
    new = [h for h, r in found.items() if INJ == '4' or t0 is None or int(git(r, 'log', '-1', '--format=%ct', h).strip() or 0) >= t0]
    if not new: return ('claim-old-hash', "заява дії, а жоден хеш звіту (" + ', '.join(hs[:3]) + ") не народився в цьому ході — старий коміт за доказ")
    if any(PUSHED.search(l) for l in lines):
        un = [h for h in new if not (git(found[h], 'branch', '-r', '--contains', h) or '').strip()]
        if un: return ('unpushed', f"«запушив», а коміту {un[0]} ще нема в origin — push і read-back")
    return None

def mem_verdict(d):
    """Рядок «пам'ять: …» проти стану git (з memory_line.py, FAB-1). → (вид, текст) або None. Вид: no-line · none-dirty · no-sha · fake-sha · unpushed."""
    m = MLINE.findall(d.get('last_assistant_message') or '')
    if not m: return ('no-line', "у відповіді нема рядка «пам'ять: <коміт> (доми)» або «пам'ять: нового нема» (профіль, ЗВІТ)")
    rs = [r for r in repos() if not os.path.exists(os.path.join(r, '.git', 'lens-readonly'))]
    dirty = [os.path.basename(r) for r in rs if (git(r, 'status', '--porcelain') or '').strip()]
    ahead = [os.path.basename(r) for r in rs if (git(r, 'rev-parse', '--abbrev-ref', '@{u}') or '').strip()
             and (git(r, 'rev-list', '--count', '@{u}..HEAD') or '0').strip() not in ('', '0')]
    claim = m[-1]
    if MNONE.search(claim):
        return ('none-dirty', "«нового нема», а незакомічене: " + (', '.join(dirty) or '—') + "; не на GitHub: " + (', '.join(ahead) or '—')) if dirty or ahead else None
    shas = re.findall(r"\b[0-9a-f]{7,40}\b", claim)
    if not shas: return ('no-sha', "у рядку «пам'ять: …» нема ні хешу коміту, ні «нового нема»")
    for x in shas:
        if where(x) is None: return ('fake-sha', f"коміту {x} з рядка «пам'ять: …» нема в жодному репо сесії")
    if ahead: return ('unpushed', "коміт названо, але HEAD ще не на GitHub у: " + ', '.join(ahead))
    return None

MARK_ROW = re.compile(r"^\s*- `[^`\n]{15}`\s")   # плашка ctx_watch — рівно 15 знаків (аудит 06.12: звичайний пункт «- `a.py` — …» не маркер)
def marker_verdict(d):
    """Маркер — останній блок відповіді (профіль «ЗВІТ», S147; пропуск Konst 06.12.2026, ядро REV-7: звіт без маркера — гачки бачили лише
    рядок «пам'ять»). → (вид, текст) або None. Вид: no-mark · mark-not-last · mark-partial. Цифри маркера — у тіні (mark_numbers)."""
    if INJ == '7': return None
    lines = [l for l in (d.get('last_assistant_message') or '').rstrip().split('\n')]
    if not any(l.strip() for l in lines): return None
    tail = []
    for l in reversed(lines):
        if MARK_ROW.match(l): tail.append(l)
        elif tail or l.strip(): break
    if not tail:
        if any(MARK_ROW.match(l) and 'контекст' in l for l in lines):
            return ('mark-not-last', "маркер є, але не останнім блоком — після нього текст")
        return ('no-mark', "у відповіді нема маркера (контекст · 5 год · тиждень · кеш) останнім блоком")
    t = ' '.join(tail)
    if 'контекст' not in t or not (('5 год' in t and 'тиждень' in t) or 'зміряй' in t):
        return ('mark-partial', "маркер неповний: потрібні рядки «контекст» і «5 год» + «тиждень» (або «ліміти — зміряй»)")
    return None

ROUTE_HEAD = re.compile(r"(?mi)^[\s>#*_-]*маршрут[*_\s]*(?::|$)")
def work_tools(path):
    """Робочі інструменти ходу (після останнього справжнього повідомлення Konst); list_events і ctx_watch — збірка маркера, не робота.
    Журналу нема — None. Сповіщення фонового завдання ходу не починає: робота до нього й після — один звіт."""
    n = 0
    try: L = open(path, encoding='utf-8', errors='replace').read().splitlines()
    except OSError: return None
    for l in reversed(L):
        try: r = json.loads(l)
        except ValueError: continue
        if r.get('isSidechain'): continue
        c = (r.get('message') or {}).get('content')
        if r.get('type') == 'user' and not r.get('isMeta'):
            tx = c if isinstance(c, str) else ' '.join(x.get('text', '') for x in c or [] if isinstance(x, dict) and x.get('type') == 'text')
            if tx.strip() and not tx.lstrip().startswith(('<task-notification', '[SYSTEM NOTIFICATION')): break
        if r.get('type') == 'assistant' and isinstance(c, list):
            n += sum(1 for x in c if isinstance(x, dict) and x.get('type') == 'tool_use'
                     and not str(x.get('name')).endswith('list_events') and not re.search(r'ctx_watch\.py marker|lens-hooks\.sh\S* report', json.dumps(x.get('input') or {})))
    return n

def route_verdict(d):
    """⑫ ROUTE-7: звіт про роботу без повного «Маршруту». → (вид, текст) або None. Вид: no-route · route-part."""
    if INJ == '14': return None
    msg = re.sub(r"```.*?```", " ", d.get('last_assistant_message') or '', flags=re.S)
    body = '\n'.join(l for l in msg.split('\n') if not MARK_ROW.match(l) and not MLINE.match(l))
    if len(body.strip()) < 400 or (work_tools(d.get('transcript_path') or '') or 0) < 2: return None
    m = ROUTE_HEAD.search(body)
    if not m: return ('no-route', "звіт про роботу без блоку «Маршрут»: Konst не бачить, де ми, що далі, що не зроблено й що потрібно від нього")
    part = body[m.end():].lstrip('*_ '); end = re.search(r"(?m)^\s*(?:#{1,4}\s|\*\*(?!\s*(?:де ми|далі|не зроблено|від тебе|попутно))|💡|---)", part, re.I)
    part = part[:end.start()] if end else part
    add = re.search(r"(?mi)^[\s>#*_-]*доповнення", body[m.end():]); part += body[m.end():][add.start():] if add else ''   # REPORT-1: рядок, дописаний доповненням, — до того самого «Маршруту»
    miss = [k for k, rx in (('Далі', r"(?<!\w)далі(?!\w)"), ('Не зроблено', r"не\s+зроблено"), ('Від тебе', r"від\s+тебе")) if not re.search(rx, part, re.I)]
    return ('route-part', "у «Маршруті» бракує: " + ', '.join(miss)) if miss else None

def mark_numbers(d):
    """Тінь: відсоток «5 год» у маркері ≡ останній замір list_events у журналі сесії (рука чи старий маркер — розбіжність).
    Лише тінь: Stop може прийти раніше, ніж журнал дописано (issues anthropics/claude-code #15812 · #74340 — через дзеркало claudeissues.com, оригінал не відкрився; 06.12.2026) — свіжий замір ще не видно."""
    m = re.search(r"`[^`]*?(\d{1,3})%`[^\n]*5 год", d.get('last_assistant_message') or '')
    tp = d.get('transcript_path') or ''
    if not m or not tp or not os.path.exists(tp): return None
    try:
        sys.path.insert(0, HERE); import ctx_watch; rs = ctx_watch.rates(tp)
    except Exception: return None
    if not rs: return None
    want = round(rs[-1][1] * 100)
    return None if int(m.group(1)) == want else ('mark-numbers', f"5 год у маркері {m.group(1)}%, останній замір {want}%")

URLRX = re.compile(r'https?://[^\s"\\)\]]+'); CODERX = re.compile(r'\b[A-Z0-9]{4,}-[A-Z0-9]{4,}\b')

def push_items(path):
    """Посилання й коди з PushNotification цього ходу (після останнього справжнього повідомлення Konst).
    Транскрипт пишеться асинхронно й може відставати (code.claude.com/docs/en/hooks, 14.12.2026): свіжий PushNotification ще не видно → «тиша» ≠ «чисто»
    (аудит S77 P1). Код без кінцевої пунктуації й поза URL, без повторів (P2 · P4)."""
    out = []
    try: L = open(path, encoding='utf-8', errors='replace').read().splitlines()
    except OSError: return out
    for l in reversed(L):
        try: r = json.loads(l)
        except ValueError: continue
        if r.get('isSidechain'): continue
        c = (r.get('message') or {}).get('content')
        if r.get('type') == 'user' and not r.get('isMeta') and (isinstance(c, str) or (isinstance(c, list) and any(isinstance(x, dict) and x.get('type') == 'text' for x in c)
                and not any(isinstance(x, dict) and x.get('type') == 'tool_result' for x in c))): break
        if r.get('type') == 'assistant' and isinstance(c, list):
            for x in c:
                if isinstance(x, dict) and x.get('type') == 'tool_use' and x.get('name') == 'PushNotification':
                    t = json.dumps(x.get('input') or {}, ensure_ascii=False); out += [u.rstrip(".,;:!?'»…") for u in URLRX.findall(t)] + CODERX.findall(URLRX.sub(' ', t))
    return list(dict.fromkeys(out))

def code_chat(d):
    """Тінь «код у чат» (EquipLens S76–S77, Konst 14.12: «у тіні; повториться — постійний»): сповіщення несло посилання чи код, а відповідь у чаті — ні.
    Правило — tools/claude-code/CLAUDE_CODE.md «Що Konst робить руками — у чат»; підсумок — tally (рядком у журнал гачків на ревізії)."""
    if INJ == '10': return None   # зуб selftest: суддю вимкнено → «(зуб)» червоніє
    it = push_items(d.get('transcript_path') or '')
    msg = d.get('last_assistant_message') or ''; miss = [x for x in it if x not in msg]
    return ('code-chat', 'у сповіщенні, не в чаті: ' + ', '.join(miss)[:120]) if miss else None

REF0 = re.compile(r'§0\s*п\.\s*(\d+)')
def subpoints(s0, n):
    """Число пунктів першого рівня під пунктом n §0 («п.n» у рядку чи «- **n.»): нумеровані рядки з глибшим відступом до кінця пункту."""
    L = s0.splitlines(); i = next((k for k, l in enumerate(L) if re.search(rf'п\.\s*{n}\b|^\s*[-*]\s*\*\*{n}\.', l)), None)
    if i is None: return 0
    base = len(L[i]) - len(L[i].lstrip()); kids, lvl = 0, None
    for l in L[i + 1:]:
        if not l.strip(): continue
        ind = len(l) - len(l.lstrip())
        if ind <= base: break
        if re.match(r'\s*\d+[.)]\s', l):
            lvl = ind if lvl is None else lvl
            kids += ind == lvl
    return kids

def retell(d):
    """Тінь «переказ не коротший за §0» (💡 EquipLens S82, Konst 15.12.2026 «приймаю з підсиленням»): звіт посилається на «§0 п.N» —
    пунктів у звіті не менше, ніж підпунктів першого рівня в п.N живого самері; виняток — «коротко — бо …». Причина: агент переказав доручення
    з пам'яті вужче, ніж записано, — Konst пояснював удруге. Практика (15.12.2026): дотримання меряють бінарними пунктами чек-листа, не враженням
    (OctoBench, arXiv 2601.10343); суддю-модель не беремо — дорого; спершу тінь (В-377): блок — після заміру хибних. Зуб — PG_INJECT=11."""
    if INJ == '11': return None
    msg = d.get('last_assistant_message') or ''
    refs = sorted(set(REF0.findall(msg)))
    if not refs or re.search(r'коротко\s*[—-]\s*бо', msg): return None
    try:
        h = hck(); rs = h.session_repos(env('LENS_ROOT', '/home/user')); f = next(filter(None, (h.latest_summary(r) for r in rs)), None)
        s0 = h.section(open(f, encoding='utf-8').read(), r'^## §0') or '' if f else ''
    except Exception: return None
    m = len(re.findall(r'(?m)^\s*(?:\d+[.)]|[-*•])\s+\S', msg))
    short = [(n, k) for n in refs for k in [subpoints(s0, n)] if k and m < k]
    return ('retell-short', '; '.join(f'§0 п.{n}: підпунктів {k}, пунктів у звіті {m}' for n, k in short)) if short else None

def codex_first(d):
    """Тінь «вхід Codex — останнім текстом ходу» (Konst EquipLens S83 15.12.2026, знімок iOS 18:53: проміжний текст ходу застосунок iOS
    показує переказом — markdown-посилання й блок коду губляться; дослівно видно лише фінальний текст ходу; S82 «першим текстом, до інструмента» — вада).
    Старт чи агент видав код (стан codex_login.sh: посилання · код · час) → у транскрипті код має стояти в тексті, після якого до наступного
    повідомлення Konst нема жодного інструмента (хід закінчився на коді). Судиться раз на видачу (позначка <стан>.judged).
    → None (тиша) · ('codex-buried', 'інструментів після коду N') · ('codex-missed', …). Лише тінь: блок — після заміру (⏰ у черзі ядра)."""
    st = env('LENS_CODEX_LOGIN_STATE', os.path.join(env('TMPDIR', '/tmp'), 'lens-codex-login.txt')); done = st + '.judged'
    tp = d.get('transcript_path') or ''
    if not os.path.exists(st) or os.path.exists(done) or not tp or not os.path.exists(tp): return None
    try:
        url, code, t0 = open(st, encoding='utf-8').read().strip().split('\t')[:3]; t0 = float(t0)
    except Exception: return None
    import datetime; hit, after, sec, closed = False, 0, None, False
    def human(e):   # справжнє повідомлення Konst, не результат інструмента
        c = (e.get('message') or {}).get('content')
        return isinstance(c, str) or (isinstance(c, list) and c and not any(isinstance(x, dict) and x.get('type') == 'tool_result' for x in c))
    for l in open(tp, encoding='utf-8', errors='replace'):
        try: e = json.loads(l)
        except Exception: continue
        try: ts = datetime.datetime.fromisoformat(str(e.get('timestamp', '')).replace('Z', '+00:00')).timestamp()
        except Exception: continue
        if ts < t0: continue
        if e.get('type') == 'user' and hit and human(e): closed = True; break
        if e.get('type') != 'assistant': continue
        for c in (e.get('message') or {}).get('content') or []:
            if c.get('type') == 'tool_use' and hit: after += 1
            elif c.get('type') == 'text' and code in (c.get('text') or ''): hit, after = True, 0; sec = sec if sec is not None else int(ts - t0)
    if not hit and time.time() - t0 < 900: return None   # код ще живий — судимо на наступному Stop
    if hit and not closed: return None   # Konst ще не відповів — код може ще повторитись фінальним текстом; судимо після його відповіді
    open(done, 'w').write(f'{"missed" if not hit else "buried" if after else "ok"}\t{after}\t{sec}\n')
    if not hit: return ('codex-missed', f'код {code[:4]}… не віддано текстом за 15 хв')
    return ('codex-buried', f'інструментів після коду {after} · код через {sec} с — iOS покаже переказ без коду') if after else None

def recipe_plan(d):
    """Тінь «план з інтерфейсом без рецепта» (RECIPE-1 крок 1, Konst 22.12.2026): ознака — signs.recipe_gap; блок — після вироку за ⏰ у черзі ядра."""
    try:
        sys.path.insert(0, HERE); import signs; return signs.recipe_gap(d.get('last_assistant_message') or '')
    except Exception: return None

def id_note(d):
    """Тінь «id без пояснення» (Konst 23.12.2026, Світло УЗ S3): ознака — signs.id_bare; блок — після заміру хибних (В-377). Зуб — PG_INJECT=12."""
    if INJ == '12': return None
    try:
        sys.path.insert(0, HERE); import signs; return signs.id_bare(d.get('last_assistant_message') or '')
    except Exception: return None

def shadow_path(s): return os.path.join(env('LENS_SHADOW_DIR', '/tmp'), f'lens-shadow-{s}.tsv')

def shadow(d, s):
    if d.get('stop_hook_active'): return
    import time; ts = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    with open(shadow_path(s), 'a', encoding='utf-8') as f:
        for name, fn in (('memory-line', mem_verdict), ('claim', claim_verdict), ('mark-numbers', mark_numbers), ('code-chat', code_chat), ('retell', retell), ('codex-first', codex_first), ('recipe-plan', recipe_plan), ('id-note', id_note)):
            v = fn(d); f.write('\t'.join([ts, name, v[0] if v else 'тиша', (v[1][:160].replace('\t', ' ').replace('\n', ' ') if v else '')]) + '\n')

def tally(s):
    rows = [l.rstrip('\n').split('\t') for l in open(shadow_path(s), encoding='utf-8')] if os.path.exists(shadow_path(s)) else []
    out = []
    for name in ('memory-line', 'claim', 'mark-numbers', 'code-chat', 'retell', 'codex-first', 'recipe-plan', 'id-note'):
        rr = [r for r in rows if len(r) > 2 and r[1] == name]; k = {}
        for r in rr:
            if r[2] != 'тиша': k[r[2]] = k.get(r[2], 0) + 1
        out.append(f"{name}: ходів {len(rr)} · блокував би {sum(k.values())} (" + (' · '.join(f'{a} {b}' for a, b in sorted(k.items())) or '—') + ")")
    log = os.path.join(env('LENS_SHADOW_DIR', '/tmp'), f'lens-hooks-{s}.tsv')
    old = sum(1 for l in open(log, encoding='utf-8', errors='replace') if '\tmemory-guard\t' in l) if os.path.exists(log) else 0
    return "тінь promise-guard — " + ' | '.join(out) + f" | старий memory-guard блокував {old}"

def selftest_claim():
    """Тінь на тимчасовому репо з віддаленим: старий коміт (до повідомлення Konst) · новий запушений · новий не запушений."""
    import time
    T = tempfile.mkdtemp(); root = os.path.join(T, 'w'); os.makedirs(root); o = os.path.join(T, 'o.git'); r = os.path.join(root, 'Repo')
    sh = lambda c, **e: subprocess.run(c, shell=True, cwd=r, capture_output=True, text=True, env=dict(os.environ, **e)).stdout.strip()
    subprocess.run(['git', 'init', '-q', '--bare', o]); subprocess.run(['git', 'clone', '-q', o, r], capture_output=True)
    now = int(time.time()); old_d = f'@{now - 1000} +0000'
    sh('git config user.email a@b; git config user.name t; printf "a\\nb\\nc\\n" > f.txt; git add f.txt; git commit -qm old', GIT_COMMITTER_DATE=old_d, GIT_AUTHOR_DATE=old_d)
    old = sh('git rev-parse --short HEAD')
    for _ in range(40):   # AE S151 (плаваючий ≈ 4 %): голий хеш впізнається лише з літерою й цифрою (ANYHASH) — хеш із самих цифр валив випадок «✅ … голим словом»
        sh('echo 2 >> f.txt; git commit -qam new'); new = sh('git rev-parse --short HEAD')
        if ANYHASH.fullmatch(new): break
    sh('git push -q -u origin HEAD')
    tp = os.path.join(T, 't.jsonl'); iso = lambda x: time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(x))
    with open(tp, 'w') as f:
        f.write(json.dumps({'type': 'user', 'timestamp': iso(now - 100), 'message': {'content': 'Konst: роби'}}) + '\n')
        f.write(json.dumps({'type': 'user', 'timestamp': iso(now - 10), 'message': {'content': [{'type': 'tool_result', 'content': 'x'}]}}) + '\n')
    save = {k: os.environ.get(k) for k in ('LENS_ROOT', 'LENS_SHADOW_DIR')}; os.environ.update(LENS_ROOT=root, LENS_SHADOW_DIR=T)
    D = lambda m, **k: dict({'last_assistant_message': m, 'transcript_path': tp}, **k)
    cases = []
    def c(name, fn, msg, want, **k):
        v = fn(D(msg, **k)); got = v[0] if v else None
        cases.append((name + ('' if got == want else f' (вийшло: {got})'), got == want))
    C, M = claim_verdict, mem_verdict
    cases.append(('S62: значення, за яким слідує «md5», — не хеш коміту', hashes('`abc1234def0` — це md5 сторінки') == []))
    cases.append(('S62: md5 прев\'ю після слова «md5» — не хеш коміту', hashes('md5 `180506db8014` ≡ на обох; коміт `a6def7e`') == ['a6def7e']))
    cases.append(('фікстура: новий хеш — з літерою й цифрою (хеш із самих цифр голим не впізнати — плаваючий AE S151)', bool(ANYHASH.fullmatch(new))))
    c('claim: дії нема, хешу нема → тиша', C, 'План: зроблю наступним ходом.', None)
    cases.append(('claim: хеш із самих цифр у бектиках впізнано, голе число — ні (плаваючий selftest S147)', hashes('`1234567` · 7654321 · abc1234') == ['1234567', 'abc1234']))
    c('claim: «записав» без хешу → claim-no-hash', C, 'Записав у бриф.', 'claim-no-hash')
    c('claim: «записав» + новий хеш → тиша', C, f'Записав у бриф, `{new}`.', None)
    c('claim: «✅» + новий хеш голим словом → тиша', C, f'✅ П4 — ядро {new}', None)
    c('claim: «готово» лише зі старим хешем → claim-old-hash', C, f'Готово: `{old}`.', 'claim-old-hash')
    c('claim: старий + новий хеш → тиша (історія поруч з доказом)', C, f'✅ П3 `{old}` · виправив `{new}`', None)
    c('claim: «записав» у лапках → тиша', C, 'Ти просив, щоб «записав» означало слід у git.', None)
    c('claim: «не записав» → тиша', C, 'Ще не записав — наступний хід.', None)
    c('claim: «у ході 4 записав» → тиша', C, 'У ході 4 записав правило.', None)
    c('claim: «S145: додав» → тиша', C, 'S145: додав гачок.', None)
    c('claim: дієслово в коді → тиша', C, 'Сторож шукає `записав`.', None)
    c('claim: хеш з голови → fake-hash', C, 'Прилад `d00df00d1` дав ✓.', 'fake-hash')
    c('claim: версія прев\'ю [e0f14181](https://e0f14181-x.workers.dev) → тиша (хибне EquipLens S68)', C, 'Відкрий [e0f14181](https://e0f14181-equiplens.konstandre.workers.dev).', None)
    c('claim: той самий хеш посиланням не на прев\'ю → fake-hash', C, 'Коміт [e0f14181](https://github.com/x/y/commit/e0f14181).', 'fake-hash')
    c('claim: `файл:рядок` існує → тиша', C, 'Див. `f.txt:3`.', None)
    c('claim: `Репо:файл:рядок` існує → тиша', C, 'Див. `Repo:f.txt:2`.', None)
    c('claim: `файл:рядок` за кінцем файла → bad-ref', C, 'Див. `f.txt:99`.', 'bad-ref')
    c('claim: `файл:рядок` файла нема → bad-ref', C, 'Див. `nope.md:1`.', 'bad-ref')
    sh('mkdir -p d && printf "a\\nb\\n" > d/g.txt && git add d && git commit -qm sub')
    c('claim: голе ім\'я `g.txt:2` файла в підтеці → тиша (хибне тіні 09.12; зуб PG_INJECT=9)', C, 'Див. `g.txt:2`.', None)
    sh('echo 3 >> f.txt; git commit -qam local'); loc = sh('git rev-parse --short HEAD')
    c('claim: «запушив» + новий, але не в origin → unpushed', C, f'Закомітив і запушив `{loc}`.', 'unpushed')
    c('claim: «закомітив» + новий не в origin → тиша (push не заявлено)', C, f'Закомітив `{loc}`.', None)
    c('memory: нема рядка → no-line', M, 'Готово.', 'no-line')
    c('memory: «нового нема», а не запушено → none-dirty', M, "пам'ять: нового нема", 'none-dirty')
    sh('git push -q')
    c('memory: «нового нема», дерево чисте → тиша', M, "пам'ять: нового нема", None)
    c('memory: хеш є і на GitHub, жирним і з ’ → тиша', M, f"**пам’ять:** `{loc}` (ядро)", None)
    c('memory: рядок без хешу → no-sha', M, "пам'ять: записав у самері", 'no-sha')
    c('memory: хеш з голови → fake-sha', M, "пам'ять: deadbee (самері)", 'fake-sha')
    sh('echo n > new.md')
    c('memory: «нового нема», новий файл → none-dirty', M, "пам'ять: нового нема", 'none-dirty')
    sh('rm new.md; echo 4 >> f.txt; git commit -qam c5')
    c('memory: коміт є, не запушено → unpushed', M, f"пам'ять: {loc}", 'unpushed')
    shadow(D('Записав.'), 'st'); shadow(D(f"✅ `{new}`\nпам'ять: {new}"), 'st'); shadow(D('x', stop_hook_active=True), 'st')
    open(os.path.join(T, 'lens-hooks-st.tsv'), 'w', encoding='utf-8').write("t\tstop\tmemory-guard\tx\n")
    s = tally('st'); ok = 'memory-line: ходів 2' in s and 'claim: ходів 2 · блокував би 1 (claim-no-hash 1)' in s and 'блокував 1' in s
    cases.append(('тінь: два ходи (третій — повтор гачка) → підсумок обох суддів і старого гачка' + ('' if ok else f' ({s})'), ok))
    tp = os.path.join(T, 'tr.jsonl'); open(tp, 'w', encoding='utf-8').write(json.dumps({'type': 'user', 'message': {'content': 'дай код'}}) + '\n' + json.dumps({'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': 'PushNotification', 'input': {'message': 'Codex: https://auth.openai.com/codex/device код ABCD-12345'}}]}}) + '\n')
    sys.path.insert(0, HERE); import signs
    for nm, tx, want in signs.ID_CASES: cases.append(('тінь id-note: ' + nm, (id_note({'last_assistant_message': tx}) is not None) == want))
    for nm, tx, want in signs.RECIPE_CASES: cases.append(('тінь recipe-plan: ' + nm, (recipe_plan({'last_assistant_message': tx}) is not None) == want))
    cases.append(('тінь code-chat: посилання й код лише в сповіщенні → вердикт (зуб)', code_chat({'last_assistant_message': 'Код надіслано.', 'transcript_path': tp}) is not None))
    cases.append(('тінь code-chat: посилання й код у чаті → тиша', code_chat({'last_assistant_message': '[вхід](https://auth.openai.com/codex/device)\n```\nABCD-12345\n```', 'transcript_path': tp}) is None))
    tq = os.path.join(T, 'trq.jsonl'); open(tq, 'w', encoding='utf-8').write(json.dumps({'type': 'user', 'message': {'content': 'вхід'}}) + '\n' + json.dumps({'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': 'PushNotification', 'input': {'message': 'Відкрий https://a.b/c.'}}]}}) + '\n')
    cases.append(('тінь code-chat: кінцева крапка URL у сповіщенні, markdown-посилання в чаті → тиша (P2)', code_chat({'last_assistant_message': '[вхід](https://a.b/c)', 'transcript_path': tq}) is None))
    tb = os.path.join(T, 'trb.jsonl'); open(tb, 'w', encoding='utf-8').write(json.dumps({'type': 'user', 'message': {'content': 'дай код'}}) + '\n' + json.dumps({'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': 'PushNotification', 'input': {'message': 'https://a.b/d ABCD-12345'}}]}}) + '\n'
        + json.dumps({'type': 'user', 'message': {'content': 'далі'}}) + '\n' + json.dumps({'type': 'assistant', 'isSidechain': True, 'message': {'content': [{'type': 'tool_use', 'name': 'PushNotification', 'input': {'message': 'https://a.b/e WXYZ-98765'}}]}}) + '\n')
    cases.append(('тінь code-chat: сповіщення минулого ходу й побічної гілки не рахуються → тиша (P3)', code_chat({'last_assistant_message': 'Готово.', 'transcript_path': tb}) is None))
    for k, v in save.items():
        if v is None: os.environ.pop(k, None)
        else: os.environ[k] = v
    return cases

def selftest_retell():
    """Тінь «переказ не коротший за §0» (S82): §0 п.0 має 3 підпункти першого рівня (вкладені не рахуються)."""
    T = tempfile.mkdtemp(); r = os.path.join(T, 'w', 'Q'); os.makedirs(os.path.join(r, 'sessions'))
    G = lambda *a: subprocess.run(['git', '-C', r, *a], capture_output=True, text=True)
    G('init', '-q'); G('config', 'user.email', 't@t'); G('config', 'user.name', 't')
    open(os.path.join(r, 'sessions', 'Q_session_summary_S1_X.md'), 'w').write('# S\n## §0 ВІДКРИТЕ\n- **0. Черга (п.0):**\n   1. латки\n      - (а) вкладене\n   2. іспит\n   3. ліміти\n- **1. Інше:** x\n## §1\n')
    G('add', '-A'); G('commit', '-qm', 's')
    D = lambda m: {'last_assistant_message': m, 'session_id': 'rt'}
    keep = os.environ.get('LENS_ROOT'); os.environ['LENS_ROOT'] = os.path.join(T, 'w'); out = []
    try:
        out.append(('S82 тінь retell: підпунктів п.0 — 3 (вкладене «(а)» не рахується)', subpoints(open(os.path.join(r, 'sessions', 'Q_session_summary_S1_X.md')).read(), '0') == 3))
        v = retell(D('Черга §0 п.0:\n1. латки\n2. іспит\n'))
        out.append(('S82 тінь retell: переказ §0 п.0 двома пунктами з трьох → retell-short (зуб PG_INJECT=11)', bool(v) and v[0] == 'retell-short' and 'підпунктів 3' in v[1]))
        out.append(('S82 тінь retell: три пункти → тиша; «коротко — бо …» → тиша; без «§0 п.N» → тиша',
                    retell(D('§0 п.0:\n1. латки\n2. іспит\n3. ліміти\n')) is None and retell(D('§0 п.0 — коротко — бо Konst просив одним рядком')) is None and retell(D('1. а')) is None))
    finally:
        if keep is None: os.environ.pop('LENS_ROOT', None)
        else: os.environ['LENS_ROOT'] = keep
    return out

def selftest_codex_first():
    """Тінь codex-first (S83): код останнім текстом ходу → тиша; інструмент після коду → codex-buried; код знову в кінці → тиша; судиться раз; без стану — тиша."""
    T = tempfile.mkdtemp(); st = os.path.join(T, 'st.txt'); tp = os.path.join(T, 't.jsonl'); keep = os.environ.get('LENS_CODEX_LOGIN_STATE')
    os.environ['LENS_CODEX_LOGIN_STATE'] = st; out = []
    iso = lambda t: time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime(t)); t0 = time.time() - 30
    A = lambda t, *c: json.dumps({'type': 'assistant', 'timestamp': iso(t), 'message': {'content': list(c)}}) + '\n'
    U = lambda t, c: json.dumps({'type': 'user', 'timestamp': iso(t), 'message': {'content': c}}) + '\n'
    txt = lambda x: {'type': 'text', 'text': x}; tool = {'type': 'tool_use', 'name': 'Bash', 'input': {}}
    res = [{'type': 'tool_result', 'content': 'ok'}]
    try:
        out.append(('S83 тінь codex-first: стану нема — тиша', codex_first({'transcript_path': tp}) is None))
        open(st, 'w').write(f'https://a.example/d\tWXYZ-98765\t{t0}\n')
        open(tp, 'w').write(A(t0 - 5, txt('старе WXYZ-98765 до видачі')) + A(t0 + 2, tool) + U(t0 + 3, res) + A(t0 + 9, txt('Вхід Codex: код'), txt('WXYZ-98765')) + U(t0 + 20, 'увійшов'))
        v = codex_first({'transcript_path': tp})
        out.append(('S83 тінь codex-first: робота, тоді код останнім текстом ходу → тиша; позначка «ok»', v is None and open(st + '.judged').read().startswith('ok\t0')))
        out.append(('S83 тінь codex-first: судиться раз — повторний Stop тиша', codex_first({'transcript_path': tp}) is None))
        os.remove(st + '.judged'); open(tp, 'w').write(A(t0 + 2, txt('код WXYZ-98765')) + A(t0 + 4, tool) + U(t0 + 5, res) + A(t0 + 6, tool) + U(t0 + 30, 'де код?'))
        v = codex_first({'transcript_path': tp})
        out.append(('S83 тінь codex-first: код першим, далі 2 інструменти в тому ж ході → codex-buried', bool(v) and v[0] == 'codex-buried' and 'інструментів після коду 2' in v[1]))
        os.remove(st + '.judged'); open(tp, 'w').write(A(t0 + 2, txt('код WXYZ-98765')) + A(t0 + 4, tool) + U(t0 + 5, res) + A(t0 + 8, txt('ще раз: WXYZ-98765')) + U(t0 + 30, 'так'))
        out.append(('S83 тінь codex-first: код повторено фінальним текстом → тиша', codex_first({'transcript_path': tp}) is None))
        os.remove(st + '.judged'); open(tp, 'w').write(A(t0 + 2, txt('код WXYZ-98765')) + A(t0 + 4, tool))
        out.append(('S83 тінь codex-first: хід ще йде (Konst не відповів) → тиша, без позначки', codex_first({'transcript_path': tp}) is None and not os.path.exists(st + '.judged')))
        open(tp, 'w').write(A(t0 + 2, tool)); r1 = codex_first({'transcript_path': tp})
        open(st, 'w').write(f'https://a.example/d\tWXYZ-98765\t{time.time() - 1000}\n'); r2 = codex_first({'transcript_path': tp})
        out.append(('S83 тінь codex-first: коду нема, ще живий → тиша; минуло 15 хв → codex-missed', r1 is None and bool(r2) and r2[0] == 'codex-missed'))
    finally:
        if keep is None: os.environ.pop('LENS_CODEX_LOGIN_STATE', None)
        else: os.environ['LENS_CODEX_LOGIN_STATE'] = keep
    return out

def selftest_seal():
    """④ REV-4: заява ревізії без печатки · печатка без прогону · стара печатка → block; свіжа печатка revision → тиша; «ревізія ✗» і цитата — тиша."""
    t = tempfile.mkdtemp(); root = os.path.join(t, 'w'); r = os.path.join(root, 'P'); os.makedirs(os.path.join(r, 'docs', 'summary'))
    G = lambda *a: subprocess.run(['git', '-C', r, *a], capture_output=True, text=True, check=True).stdout.strip()
    G('init', '-q'); G('config', 'user.email', 't@t'); G('config', 'user.name', 't')
    open(os.path.join(r, 'docs', 'summary', 'P_SUMMARY_X.md'), 'w').write('# s\n## §0 ВІДКРИТЕ\n- далі x\n## Стартове\n```text\nСтарт: x\n```\n'); G('add', '.'); G('commit', '-qm', 'base')
    old = {k: os.environ.get(k) for k in ('LENS_ROOT', 'LENS_REV_MARK', 'LENS_SELFTEST_LOG', 'LENS_KERNEL_TMP', 'CLAUDE_CODE_SESSION_ID', 'LENS_EXAM_DUO')}
    os.environ.update(LENS_ROOT=root, LENS_REV_MARK=os.path.join(t, 'mark'), LENS_SELFTEST_LOG=os.path.join(t, 'no-selftest.log'), LENS_KERNEL_TMP=os.path.join(t, 'no-kernel'), CLAUDE_CODE_SESSION_ID='pgsealfixture', LENS_TRANSCRIPT=os.path.join(t, 'no-transcript.jsonl'), LENS_EXAM_DUO='0')   # REV-5 (12): фікстура не бачить справжній журнал сесії (там зображення Konst)   # AE S150: revision у фікстурі читав справжні журнали сесії — selftest (там ✗) і спрацювання гачків (ui-guard без вердикту) → печатка ✗ ≠ очікуваної; тепер фікстура свого журналу не має
    h = hck(); want = h.seal([r], 0); v = lambda m: seal_gap(m) is not None
    out = []
    out.append(('④ «ревізія ✓» без печатки → block', v('Що ти побачиш: ревізія ✓, усе в домах.')))
    out.append(('④ REV-8 Р6: «ревізію виконано» · «ревізія завершена» без печатки → block', v('Ревізію виконано, усе в домах.') and v('Ревізія завершена.')))
    out.append(('④ печатка в тексті, але revision її не ставив → block', v('ревізія ✓\n' + want)))
    os.environ['LENS_EXAM_MARK'] = os.path.join(t, 'exam')
    h.revision(root); w0 = h.stored_seal([r]) or ''   # REV-5 Л3: машина ✓, іспиту нема → печатка «ревізія ⚠ … іспит не робився»
    out.append(('④ REV-5: машина ✓, іспиту нема → «ревізія пройдена» навіть з печаткою → block', v('Ревізія пройдена:\n' + w0) and w0.startswith('ревізія ⚠')))
    out.append(('④ REV-5: «все записано» без печатки ✓ → block', v('Що ти побачиш: все записано як слід, переїжджаємо.')))
    open(os.environ['LENS_EXAM_MARK'], 'w').write(h.heads([r]) + '\nіспит · незрозуміло 0\n{}\n')
    os.environ['HC_INJECT'] = 'unver'; h.revision(root); want = h.stored_seal([r]) or want   # прогін ставить печатку в мітку (чисте репо + іспит на HEAD → ✓); фікстура без логів гачків і selftest дає «не перевірено 3» — REV-8 Р2 тут не предмет (його зуб — handoff_check selftest)
    out.append(('④ печатка revision на поточному HEAD (машина + іспит) → тиша', not v('Ревізія пройдена:\n' + want) and want.startswith('ревізія ✓')))
    os.environ.pop('HC_INJECT')   # EXAM-2 крок 7: печатку перераховує stored_seal з кешу — вимикач «не перевірено» мусить жити й на читанні
    out.append(('④ «ревізія ✗», цитата «ревізія ✓» і печатка в коді не є заявою → тиша', not v('ревізія ✗ — виправляю; правило: «ревізія ✓» лише з печаткою; `ревізія ✓`')))
    open(os.path.join(r, 'x.md'), 'w').write('x'); G('add', '.'); G('commit', '-qm', 'x')
    out.append(('④ новий коміт після ревізії → печатка стара → block', v('ревізія ✓\n' + want)))
    os.environ.pop('LENS_EXAM_MARK', None)
    for k, x in old.items():
        if x is None: os.environ.pop(k, None)
        else: os.environ[k] = x
    return out

def selftest_block():
    """REV-7 Г1: судді тіні в блоці stop() — на тимчасовому репо з віддаленим (коміт запушено, дерево чисте)."""
    import time
    T = tempfile.mkdtemp(); root = os.path.join(T, 'w'); os.makedirs(root); o = os.path.join(T, 'o.git'); r = os.path.join(root, 'Repo')
    sh = lambda c: subprocess.run(c, shell=True, cwd=r, capture_output=True, text=True).stdout.strip()
    subprocess.run(['git', 'init', '-q', '--bare', o]); subprocess.run(['git', 'clone', '-q', o, r], capture_output=True)
    for _ in range(40):
        sh('git config user.email a@b; git config user.name t; date +%N >> f.txt; git add f.txt; git commit -qm c'); h = sh('git rev-parse --short HEAD')
        if ANYHASH.fullmatch(h): break
    sh('git push -q -u origin HEAD')
    save = {k: os.environ.get(k) for k in ('LENS_ROOT', 'LENS_JOURNAL', 'LENS_MARK_DIR')}
    j = os.path.join(T, 'J.md'); open(j, 'w').write('| дата | рядок |\n|---|---|\n')
    os.environ.update(LENS_ROOT=root, LENS_JOURNAL=j, LENS_MARK_DIR=T)
    D = lambda m: {'last_assistant_message': m, 'session_id': 'blk'}
    MK = "\n\n- `████        41%` контекст · крок\n- `█████████▎  93%` **5 год · скид 21:50**\n- `██▏         22%` тиждень · скид пн 22:00\n- `       до 21:09` кеш"
    out = [('Г1 (EquipLens S68: знову тінь) «записав» без хешу — суддя заяв у тіні → тиша, у блоці → block', ('Ворота «заява = доказ»' in (proof_gap(D("Записав у бриф.\nпам'ять: нового нема" + MK)) or '')) == CLAIM_BLOCK),
           ('Г1 блок: відповідь без рядка «пам\'ять: …» → block', proof_gap(D(f'План: наступним ходом.')) is not None),
           ('Г1 блок: «✅» + новий хеш + рядок пам\'яті → тиша', proof_gap(D(f"✅ `{h}`\nпам'ять: {h} (самері)" + MK)) is None),
           ('Г1 блок: план без дій + «пам\'ять: нового нема», дерево чисте → тиша', proof_gap(D("План: зроблю наступним ходом.\nпам'ять: нового нема" + MK)) is None),
           ('Г1 блок: stop() віддає block з порадою', 'Як виправити' in (stop(D('Готово.')) or '')),
           ('маркер (06.12): рядок пам\'яті є, маркера нема → block «маркер»', 'Ворота «маркер»' in (proof_gap(D("Звіт.\nпам'ять: нового нема")) or '')),
           ('маркер: після маркера ще текст → block (не останнім)', 'не останнім' in (proof_gap(D("пам'ять: нового нема" + MK + "\n\nP.S. ще одне")) or '')),
           ('маркер: лише рядок контексту → block (неповний)', 'неповний' in (proof_gap(D("пам'ять: нового нема\n\n- `████        41%` контекст · крок")) or '')),
           ('маркер: «ліміти — зміряй» замість 5 год і тижня → тиша', proof_gap(D("пам'ять: нового нема\n\n- `████        41%` контекст · крок\n- `              ?` ліміти — зміряй")) is None),
           ('маркер: порожні рядки в кінці не ламають «останнім» → тиша', proof_gap(D("пам'ять: нового нема" + MK + "\n\n")) is None),
           ('маркер: після маркера пункт «- `a.py` — змінено» → block «не останнім» (аудит 06.12)', 'не останнім' in (proof_gap(D("пам'ять: нового нема" + MK + "\n\n- `a.py` — змінено")) or '')),
           *route_cases(T, D, MK),
           ('маркер-тінь: без журналу сесії — тиша (не вигадує замір)', mark_numbers(D("пам'ять: нового нема" + MK)) is None)]
    for k, v in save.items():
        if v is None: os.environ.pop(k, None)
        else: os.environ[k] = v
    return out

def route_cases(T, D, MK):
    """⑫ ROUTE-7: журнал ходу з роботою (Edit + Bash), з самим лише маркером, зі сповіщенням посередині."""
    def tr(name, *rows):
        p = os.path.join(T, name); open(p, 'w', encoding='utf-8').write('\n'.join(json.dumps(r) for r in rows) + '\n'); return p
    user = lambda t: {'type': 'user', 'message': {'content': t}}
    use = lambda *n: {'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': x, 'input': {'command': y}} for x, y in n]}}
    work = tr('r1.jsonl', user('роби'), use(('Edit', ''), ('Bash', 'git commit')))
    mark = tr('r2.jsonl', user('роби'), use(('Edit', ''), ('Bash', 'x')), user('скільки?'), use(('mcp__x__list_events', ''), ('Bash', 'python3 a/ctx_watch.py marker "x"')))
    wake = tr('r3.jsonl', user('роби'), use(('Edit', ''), ('Bash', 'x')), user('<task-notification>\nготово\n</task-notification>'))
    end, long = "\n\nпам'ять: нового нема" + MK, 'Що ти побачиш: ' + 'зміна на екрані. ' * 40
    full = '\n\n**Маршрут:**\n- **Де ми** — `X-1`\n- **Далі** — крок 2\n- **Не зроблено** — нема\n- **Від тебе** — нічого\n\n**💡 Пропоную:** ідей нема'
    R = lambda m, tp: route_verdict(dict(D(m + end), transcript_path=tp))
    kind = lambda v: v[0] if v else None
    return [('⑫ довгий звіт про роботу без «Маршруту» → block', kind(R(long, work)) == 'no-route'),
            ('⑫ той самий звіт іде в блок stop()', 'Ворота «маршрут»' in (proof_gap(dict(D(long + end), transcript_path=work)) or '')),
            ('⑫ повний «Маршрут» → тиша', R(long + full, work) is None),
            ('⑫ без «Від тебе» → block; «від тебе» поза блоком не рахується', kind(R('Від тебе: код. ' + long + full.replace('- **Від тебе** — нічого\n', ''), work)) == 'route-part'),
            ('⑫ заголовком «## Маршрут» і без жирного → тиша', R(long + '\n\n## Маршрут\nДе ми: X. Далі: Y. Не зроблено: нема. Від тебе: нічого.', work) is None),
            ('⑫ рядок «Від тебе» дописано доповненням → тиша (REPORT-1)', kind(R(long + full.replace('- **Від тебе** — нічого\n', '') + '\n\n**Доповнення до звіту:**\n- **Від тебе:** нічого\n', work)) is None),
            ('⑫ слово «маршрут» у реченні — не блок → block', kind(R(long + '\nМаршрут пішохода змінено, далі, не зроблено, від тебе.', work)) == 'no-route'),
            ('⑫ коротка відповідь після роботи → тиша', R('Готово, перевірено.', work) is None),
            ('⑫ довга відповідь на питання без роботи (лише маркер) → тиша', R(long, mark) is None),
            ('⑫ сповіщення фонового завдання хід не обриває → block', kind(R(long, wake)) == 'no-route'),
            ('⑫ журналу нема → тиша', R(long, '') is None)]

def selftest_recipe():
    """⑪: тимчасове ядро — A9 з готовим кодом без збірки, A8 без коду."""
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(t + '/kernel/cookbook')
        open(t + '/kernel/cookbook/Lens_iOS_cookbook_1_platform.md', 'w', encoding='utf-8').write('## A9. Х\n**Узяти готове:** `QR-Lens:tools/a.html`\n## A8. Y\nпроза\n')
        was = os.environ.get('PG_CORE'); os.environ['PG_CORE'] = t
        try:
            yes = ('Рецепт `A9` готовий, можна передавати сесії.', '- рецепт A9 перевірено двома моделями', 'A9 готовий, можна передавати.', 'Готовий рецепт — A9.', 'Рецепт А9 готовий', 'Рецепт A9:\nготовий і чекає',
                   'Рецепти A8 і A9 готові.', 'A9 зібрано й працює', 'Рецепт «A9» готовий.', 'Рецепт A9 готовий і не потребує правок.', 'К7 ✅: рецепт `A9` переписано, іспит складено, повідомлення для сесії — нижче', 'Так, упевнений: `A9` — готовий шлях.', 'Рецепт A9 — можна віддати іншому агентові')
            no = ('Рецепт `A8` готовий.', 'Рецепт `A9` ще не готовий: збірки нема.', 'Я сказав «рецепт A9 готовий» зарано.', 'Дописав у рецепт `A9` рядок.', 'Рецепт A8 готовий, A9 ще збираємо.', 'Перевірено: рецепт A9 зараз не збирається.',
                  'Чи готовий рецепт A9? Ні.', 'Коли рецепт A9 буде готовий, напишу.', 'Підтверджую твою знахідку: рецепт A9 зламаний.', 'Рецепт A9 у черзі, сайт готовий.', 'Звіт готовий.')
            out = [('⑪ заява → block: ' + m.replace('\n', ' ⏎ '), bool(recipe_verdict(m))) for m in yes] + [('⑪ не заява → тиша: ' + m, not recipe_verdict(m)) for m in no]
            os.makedirs(t + '/kernel/cookbook/build'); open(t + '/kernel/cookbook/build/A9.mjs', 'w').write('x')
            return out + [('⑪ «рецепт завіси готовий» без номера, збірка не чинна → block', bool(recipe_verdict('Рецепт завіси готовий, передай сесії.')))]
        finally:
            if was is None: os.environ.pop('PG_CORE')
            else: os.environ['PG_CORE'] = was

def selftest():
    t = tempfile.mkdtemp(); root = os.path.join(t, 'w'); k = os.path.join(root, 'k'); os.makedirs(k)
    G = lambda *a: subprocess.run(['git', '-C', k, *a], capture_output=True, text=True, check=True).stdout.strip()
    G('init', '-q'); G('config', 'user.email', 't@t'); G('config', 'user.name', 't')
    j = os.path.join(k, 'HOOK_JOURNAL.md'); open(j, 'w').write('| дата | рядок |\n|---|---|\n| 01.01 | старий **пропуск Konst** без хешу |\n')
    G('add', '.'); G('commit', '-qm', 'base')
    open(os.path.join(k, 'fix.py'), 'w').write('x=1\n'); G('add', '.'); G('commit', '-qm', 'fix\n\nClaude-Session: https://x/session_TESTSID')
    fix = G('rev-parse', '--short', 'HEAD')
    ok_g = os.path.join(t, 'g0.sh'); open(ok_g, 'w').write('exit 0\n')
    no_g = os.path.join(t, 'g2.sh'); open(no_g, 'w').write('echo "Стиснення зупинено — не все збережено: k:незакомічене(1)" >&2; exit 2\n')
    os.environ.update(LENS_ROOT=root, LENS_JOURNAL=j, LENS_MARK_DIR=t, CLAUDE_CODE_REMOTE_SESSION_ID='cse_TESTSID')
    def row(text):
        open(j, 'w').write('| дата | рядок |\n|---|---|\n| 01.01 | старий **пропуск Konst** без хешу |\n' + text)
    D = lambda m: {'last_assistant_message': m, 'session_id': 'x'}
    cases = []
    def case(name, setup, msg, want, guard=ok_g):
        os.environ['LENS_PC_GUARD'] = guard; setup(); got = verdict(D(msg)) is not None
        cases.append((name, got == want))
    case('без заяви й без нових рядків → тиша', lambda: row(''), 'Готово, коміт.', False)
    case('«можна /compact», сторож пропускає → тиша', lambda: row(''), 'Від тебе: можна /compact', False)
    case('«можна /compact», сторож зупинив би → block', lambda: row(''), 'Від тебе: можна /compact', True, no_g)
    sl = os.path.join(t, 'gs.sh'); open(sl, 'w').write('sleep 5; exit 0\n'); os.environ['PG_TIMEOUT'] = '1'
    case('«можна /compact», сторож не встиг → block (не перевірено ≠ можна)', lambda: row(''), 'можна /compact', True, sl); os.environ.pop('PG_TIMEOUT')
    cut = os.path.join(t, 'gu.sh'); open(cut, 'w').write("printf 'ab\\342\\200' ; printf 'Стиснення зупинено' >&2; exit 2\n")
    case('сторож дав обрізану літеру UTF-8 → не падає, block', lambda: row(''), 'можна /compact', True, cut)
    case('цитата «можна /compact» у лапках → тиша', lambda: row(''), 'Сторож не дасть закінчити відповідь із «можна /compact» без прогону', False, no_g)
    case('«не можна /compact», сторож зупинив би → тиша', lambda: row(''), 'Поки не можна /compact: ревізія.', False, no_g)
    for nm, msg, want in (('Г10: «продовжу після стиснення» → block', 'Решта плану: продовжу після стиснення.', True),
                          ('Г10: «після автостиснення візьмусь за Г10» → block', 'Після автостиснення візьмусь за Г10.', True),
                          ('Г10: «чекаю стиснення» → block', 'Чекаю стиснення, далі — п.5.', True),
                          ('Г10: «відкладаю до стиснення» → block', 'CF-CPU відкладаю до стиснення.', True),
                          ('Г10: у лапках «продовжу після стиснення» → тиша', 'Сторож ловить «продовжу після стиснення».', False),
                          ('Г10: «після скиду продовжу» (ліміт) → тиша', 'Стоп за лімітом; після скиду продовжу.', False),
                          ('Г10: «закомічу до стиснення» → тиша', 'Усе закомічу до стиснення і працюю далі.', False),
                          ('Г10: «стиснення 2: переказ ✓» (минуле) → тиша', 'Після стиснення 2 переказ звірено з §0.', False)):
        case(nm, lambda: row(''), msg, want)
    case('старий рядок без хешу (до сесії) → тиша', lambda: row(''), 'ок', False)
    case('новий «пропуск Konst» без хешу → block', lambda: row('| 14.11 | **пропуск Konst** — рішення: зроблю потім |\n'), 'ок', True)
    case('новий з хешем, якого нема в git → block', lambda: row('| 14.11 | **пропуск Konst** — `deadbee` selftest |\n'), 'ок', True)
    case('новий з хешем, що є, без зуба → block', lambda: row(f'| 14.11 | **пропуск Konst** — виправлено `{fix}` |\n'), 'ок', True)
    case('новий з хешем, що є, і зубом → тиша', lambda: row(f'| 14.11 | **пропуск Konst** — виправлено `{fix}`, selftest 5/5 |\n'), 'ок', False)
    case('QR CC-34: виправлено `Репо@sha` і зуб → тиша (була хибна зупинка)', lambda: row(f'| 24.12 | **пропуск Konst** — виправлено `QR-Lens@{fix}`: `--inject` ✗ |\n'), 'ок', False)
    case('`Репо@sha`, якого нема в git → block', lambda: row('| 24.12 | **пропуск Konst** — виправлено `QR-Lens@deadbee`, selftest |\n'), 'ок', True)
    case('новий «НЕ ЗРОБЛЕНО», звіт мовчить → block', lambda: row('| 14.11 | **пропуск Konst** — НЕ ЗРОБЛЕНО: чому · коли |\n'), 'Готово.', True)
    case('новий «НЕ ЗРОБЛЕНО», звіт каже «не зроблено» → тиша', lambda: row('| 14.11 | **пропуск Konst** — НЕ ЗРОБЛЕНО: чому · коли |\n'), 'Що ти побачиш: …\nне зроблено: центр — наступний хід', False)
    case('«не зроблено» лише в кінці довгого звіту → block', lambda: row('| 14.11 | **пропуск Konst** — НЕ ЗРОБЛЕНО: x |\n'), 'а' * 1600 + ' не зроблено', True)
    row('| 14.11 | **пропуск Konst** — зроблю потім |\n'); G('add', '.'); G('commit', '-qm', 'row\n\nClaude-Session: https://x/session_TESTSID')
    cases.append(('рядок без хешу вже ЗАКОМІЧЕНО цією сесією → block', verdict(D('ок')) is not None))
    G('reset', '-q', '--hard', 'HEAD~1')
    mine = f'| 14.11 | **пропуск Konst** — виправлено `{fix}`, selftest 5/5 |\n'
    row(mine); G('add', '.'); G('commit', '-qm', 'свій\n\nClaude-Session: https://x/session_TESTSID')
    row(mine + '| 15.11 | **пропуск Konst** — НЕ ЗРОБЛЕНО: x |\n'); G('add', '.'); G('commit', '-qm', 'чужий\n\nClaude-Session: https://x/session_OTHER')
    cases.append(('після свого коміту в журнал — рядок «НЕ ЗРОБЛЕНО» з коміту ІНШОЇ сесії (злито з main) не «цієї сесії» → тиша (хибне AUDIT_0712)', verdict(D('Готово.')) is None))
    G('reset', '-q', '--hard', 'HEAD~2')
    row('| 14.11 | **пропуск Konst** — НЕ ЗРОБЛЕНО: x |\n')
    oc = open_ctx(); cases.append(('open: відкритий рядок → нагадування', bool(oc) and 'НЕ ЗРОБЛЕНО' in oc))
    row(f'| 14.11 | **пропуск Konst** — правило: або «НЕ ЗРОБЛЕНО» + звіт; виправлено `{fix}`, selftest |\n'); cases.append(('open: згадка «НЕ ЗРОБЛЕНО» в лапках — не обіцянка → тиша', open_ctx() is None and verdict(D('ок')) is None))
    row(''); cases.append(('open: відкритих нема → тиша', open_ctx() is None))
    row('| 14.11 | **пропуск Konst** — без хешу |\n'); n = [stop(D('ок')) is not None for _ in range(5)]
    cases.append(('стеля: 3 зупинки поспіль, 4-та пропускає, далі знову суд', n == [True, True, True, False, True]))
    cases += selftest_recipe()
    cases += selftest_block()
    cases += selftest_claim()
    cases += selftest_seal()
    cases += selftest_retell()
    cases += selftest_codex_first()
    bad = 0
    for name, ok in cases:
        bad += not ok; print(('✓ ' if ok else '✗ ') + name)
    print(f'─── promise-guard selftest: {len(cases) - bad}/{len(cases)} ───'); return 1 if bad else 0

m = sys.argv[1]
if m == 'selftest': sys.exit(selftest())
if m == 'tally': print(tally(re.sub(r'[^A-Za-z0-9_-]', '', sys.argv[2] if len(sys.argv) > 2 else '') or 'nosession')); sys.exit(0)
try:
    d = json.loads(os.environ.get('HOOK_IN') or '{}')
    if m == 'shadow':
        shadow(d, re.sub(r'[^A-Za-z0-9_-]', '', sys.argv[2] if len(sys.argv) > 2 else '') or 'nosession')
    elif m == 'open':
        o = open_ctx()
        if o: print(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': o}}, ensure_ascii=False))
    else:
        v = stop(d)
        if v: print(json.dumps({'decision': 'block', 'reason': v}, ensure_ascii=False))
except Exception:
    __import__('traceback').print_exc()
PY
