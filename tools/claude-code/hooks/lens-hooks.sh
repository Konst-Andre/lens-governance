#!/bin/bash
# живе доки: гачки Lens вмикаються через налаштування користувача (tools/claude-code/CLAUDE_CODE.md «Гачки»).
# Диспетчер: setup script середовища (tools/claude-code/ENVIRONMENT.md §3, версія — у заголовку) реєструє ВСІ 9 подій без фільтра інструментів на обгортку ~/.claude/lens-hooks.sh, а та кличе цей файл (HOOK-4).
# Новий гачок на одну з 9 подій — рядок тут (подія → файл, фільтр інструмента — тут же), setup script не чіпати; нова подія поза 9 — тоді й setup script.
# Аргумент — подія (setup script v2–v4) або старе ім'я v1 (pre · post · stop — середовища з текстом 08.10 працюють і далі):
#   pre  | PreToolUse          — Write|Edit|Bash: по черзі secret-guard (HOOK-2 (4): значення секрету в записі — відмова) · run-guard (фоновий прогін судить теку — не правити, AE S156; `claude -p` без моделі чи рівня — відмова) · brief-guard (BRIEF-2) · ui-guard check · commit-gate · ui-review-gate (HOOK-2 п.4) · review-remind stand — перший з відповіддю (deny/ask) перемагає; далі rules-guard (S142) — останнім. Read|Grep|Glob — лише rules-guard
#   post | PostToolUse         — будь-який інструмент: held (сторож стиснення, В-373); Read|Bash|Grep|WebSearch|WebFetch: ui-guard mark · після коміту review-remind post + brief-guard post одним повідомленням, інакше на Bash handoff-remind post / env-remind post · ctx_watch після коміту (В-352)
#   stop | Stop                — тінь promise-guard shadow (лише пише вирок у /tmp/lens-shadow-<сесія>.tsv), далі всі суди одним block (REPORT-1, stop_join.py; чернетка — `report <файл>`): гачок пам'яті (memory-guard, HOOK-3) · перевірка перед переїздом (handoff-remind stop, HOOK-3.2) · «сказав — перевір» (promise-guard, AE S146) · «план без світу» (plan-web, HOOK-2.5)
#   UserPromptSubmit           — перший з відповіддю: handoff-remind (HOOK-3.2) · env-remind (ENV-1) · konst-miss (HOOK-5, лише на слово-тригер; Python — grep -i на кирилиці залежить від локалі); додаються: konst-miss yes (В-372) · held (В-373) · promise-guard open (AE S146) · route-remind (AE S135) · ctx_watch (В-352) · ⚠ / ✗ env_check зі старту й частина 2 профілю — у перше повідомлення. Стеля події — 30 с на весь диспетчер (code.claude.com/docs/en/hooks, 19.11.2026)
#   SessionStart               — профіль Konst з репо (tools/claude-code/PROFILE.md) як контекст сесії, ЛИШЕ коли в середовищі LENS_PROFILE=1 (ACC-1, обидва акаунти; ACCOUNT_MOVE.md п.1-а):
#                                у полі акаунта — лише ядро (6 рядків), інакше профіль двічі. Старт і повтор після стиснення (без matcher; на resume · fork — без повтору). Зуби: bash lens-hooks.sh profile-test
#                                Після стиснення (source compact) — ще ctx_watch (рядок контексту) і postcompact_check (переказ ⟂ факти git, Ж3, AE S153).
#   PreCompact — сторож стиснення (precompact_guard.sh, нижче) · PostToolUseFailure · SubagentStop · SessionEnd — поки без гачків: вихід одразу
# Ціна: подія без гачка й інструмент поза фільтром — лише bash, без Python (заміряно 09.10: подія без гачка ~6 мс, інструмент поза фільтром ~13 мс, повний ланцюг тоді ~140 мс; відтоді ланцюг виріс — переміряти).
h="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ev="$1"
mrg() {   # AE S141: два виводи гачків (JSON hookSpecificOutput) → один; additionalContext — через порожній рядок; подія — з першого
  [ -z "$1" ] && { printf '%s' "$2"; return; }; [ -z "$2" ] && { printf '%s' "$1"; return; }
  python3 -c 'import json,sys
x=json.loads(sys.argv[1]); y=json.loads(sys.argv[2]); h=x.setdefault("hookSpecificOutput",{}); h["additionalContext"]=(h.get("additionalContext","")+"\n\n"+y["hookSpecificOutput"]["additionalContext"]).strip(); print(json.dumps(x,ensure_ascii=False))' "$1" "$2" 2>/dev/null || printf '%s' "$1"
}
# Хуки старту репо сесії (AE S90 18.10.2026): у сесії з кількома репо Claude Code бере налаштування лише з кореня (/home/user), і
# <репо>/.claude/hooks/session-start.sh не запускається — інструменти гейтів (Playwright, валідатор) тихо відсутні. Диспетчер кличе їх
# сам: кожен репо, крім свого репо сесії (його кличе Claude Code) і ядра; вивід — у журнал (SessionStart чекає JSON), змінні — через
# CLAUDE_ENV_FILE, як у самих хуків. Зуби — `lens-hooks.sh repo-hooks-test`.
repo_hooks() {
  local root="${LENS_REPOS_ROOT:-/home/user}" k f r; k="$(cd "$h/../../.." && pwd)"
  for f in "$root"/*/.claude/hooks/session-start.sh; do
    [ -f "$f" ] || continue; r="${f%/.claude/hooks/session-start.sh}"
    [ "$r" = "${CLAUDE_PROJECT_DIR:-}" ] || [ "$r" = "$k" ] && continue
    ( cd "$r" && timeout 300 bash "$f" ) < /dev/null >> "${LENS_REPO_HOOKS_LOG:-/tmp/lens-repo-hooks.log}" 2>&1 || echo "$(date +%T) ✗ $f" >> "${LENS_REPO_HOOKS_LOG:-/tmp/lens-repo-hooks.log}"
  done
}
if [ "$ev" = repo-hooks-test ]; then
  t=$(mktemp -d); mkdir -p "$t/a/.claude/hooks" "$t/b/.claude/hooks"
  printf 'echo a >> %s/ran\n' "$t" > "$t/a/.claude/hooks/session-start.sh"; printf 'echo b >> %s/ran\n' "$t" > "$t/b/.claude/hooks/session-start.sh"
  LENS_REPOS_ROOT="$t" CLAUDE_PROJECT_DIR="$t/b" LENS_REPO_HOOKS_LOG="$t/log" repo_hooks
  got="$(cat "$t/ran" 2>/dev/null | tr '\n' ' ')"; rm -rf "$t"
  [ "$got" = "a " ] && { echo "✓ хук репо поза сесією запущено, свій репо сесії — ні"; exit 0; } || { echo "✗ repo_hooks: запущено «$got», чекали «a »"; exit 1; }
fi
# env_check кожного репо сесії — сам, на старті (HOOK-2 (5), FAB-1 10.11.2026): у сесії з кількома репо його запускав агент руками, і стартове
# щоразу це нагадувало. Тут — прогін у файл (SessionStart: стеля гачка 600 с; UserPromptSubmit — лише 30 с, code.claude.com/docs/en/hooks
# «Common fields», 10.11.2026), а рядки ⚠ / ✗ кладе в контекст перше повідомлення (гілка prompt нижче). Зеленого не друкуємо — лише перелік репо.
env_all() {   # $1 — ідентифікатор сесії
  local root="${LENS_REPOS_ROOT:-/home/user}" r o="${LENS_ENV_DIR:-/tmp}/lens-env-${1:-nosession}.txt" bad names=""
  [ "${LENS_ENV_AUTO:-1}" = 0 ] && return 0   # вимикач без правки коду: змінна середовища LENS_ENV_AUTO=0 → як раніше, env_check руками
  : > "$o" 2>/dev/null || return 0
  # START-1 (Konst EquipLens S74 12.12.2026): перший хід — машина, ДО env_check (гейти судять уже перемотане дерево): гілка харнеса ⟂
  # гілка попередньої сесії (fast-forward сам), «народи S<N+1>», іспит фоном. Лише справжній старт — не тести диспетчера.
  # Тест диспетчера (start-test) підставляє прилад: LENS_START_PY · LENS_START_TIMEOUT (аудит Sonnet 12.12 №13 — блок був без тесту).
  if { [ -z "${LENS_REPOS_ROOT:-}" ] || [ -n "${LENS_START_PY:-}" ]; } && [ "${LENS_START_AUTO:-1}" != 0 ]; then
    local sf; sf="${LENS_START_PY:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)/tools/claude-code/start_facts.py}"
    bad="$(timeout "${LENS_START_TIMEOUT:-120}" python3 "$sf" start "$root" 2>&1 < /dev/null; echo "rc=$?")"   # аудит 3 №2: падіння й таймаут — ✗, не тиша
    case "$bad" in *Traceback*|*rc=124) bad="✗ перший хід (start_facts) впав чи не вклався в 120 с — python3 <ядро>/tools/claude-code/start_facts.py start";; *) bad="$(printf '%s\n' "$bad" | grep -E '^(──|✓|⚠|✗|ⓘ)' | cut -c1-500)";; esac
    [ -n "$bad" ] && printf '%s\n' "$bad" >> "$o"
  fi
  for r in "$root"/*/; do r="${r%/}"; [ -f "$r/tools/env_check.sh" ] || continue
    [ -e "$r/.git/lens-readonly" ] && continue   # клон лише для читання (звірка іншого продукту) — не судимо, як handoff-remind
    # тривога — рядок, що ПОЧИНАЄТЬСЯ з ⚠ / ✗, або несе «✗ N» з N > 0, «ПОРА», «треба pull», «розібратись»; підсумки на кшталт «✓19 · ⚠24 · ✗0» — не тривога
    # ENV_START=1 (S82, Konst EquipLens 15.12.2026 «навіщо на старті судді?»): старт бере лише рядки стану (⚠ / ✗) — браузерні судді судять
    #   зміну коду й біжать перед комітом; на старті вони не вкладались у 180 с (повний прогін ≈ 12 хв) і гинули на півдорозі. Продукт без
    #   підтримки змінну ігнорує.
    local alarm='^[[:space:]]*(⚠|✗)|✗ ?[1-9]|ПОРА|треба pull|розібратись' gs jr jc
    gs="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)/tools/claude-code/gate_stamp.py"
    # ENVBG-1 крок 3 (Sol-Е №4): env_check без режиму старту (ядро) диспетчер ганяв двічі — тут синхронно і фоном повний. Тепер такий — один
    #   прогін через чергу gate_stamp.job: чекаємо до 170 с (як була стеля 180), не вклався — ⓘ і доробляє фоном, ревізія візьме код.
    if ! grep -q ENV_START "$r/tools/env_check.sh" && git -C "$r" rev-parse --git-dir >/dev/null 2>&1 && [ "${LENS_INJECT:-}" != envjob ]; then
      jr="$(timeout 175 python3 "$gs" job "$r" 170 2>/dev/null < /dev/null)"
      case "$jr" in
        "stamp 0 "*) bad="";;
        stamp*) bad="✗ env_check — печатка цього дерева червона (${jr#stamp }) — bash tools/env_check.sh";;
        done*) bad="$(grep -E "$alarm" "$(git -C "$r" rev-parse --absolute-git-dir)/lens-env-job.log" 2>/dev/null | cut -c1-400)"
               jc="$(printf '%s' "$jr" | cut -d' ' -f2)"; [ -z "$bad" ] && [ "$jc" != 0 ] && bad="✗ env_check — exit $jc (лог .git/lens-env-job.log)";;
        *) bad="ⓘ env_check іде фоном (черга; за 170 с не вклався) — рядки ⚠ / ✗ візьме ревізія";;
      esac
      names="$names $(basename "$r")"; [ -n "$bad" ] && printf '── %s ──\n%s\n' "$(basename "$r")" "$bad" >> "$o"
      continue
    fi
    out="$( (cd "$r" && ENV_START=1 timeout 180 bash tools/env_check.sh 2>&1) < /dev/null)"; jc=$?
    bad="$(printf '%s\n' "$out" | grep -E "$alarm" | cut -c1-400)"
    [ -z "$bad" ] && [ "$jc" != 0 ] && bad="✗ env_check — exit $jc, без жодного рядка ⚠ / ✗: прогін обірвався — запусти руками"   # аудит Sol 29.12.2026: збій виглядав як «чисто»
    names="$names $(basename "$r")"
    # S83 (💡 агента, Konst «виріши сам, не послабивши»): повний env_check — фоном одразу після старту (свій сеанс), щоб печатка на дерево
    #   була до першого коміту: перший коміт S83 чекав 2 × ≈ 20 хв. Не слабше: печатка — на дерево; змінилось не лише .md — коміт ганяє повний сам.
    #   Вимикач LENS_ENV_BG=0; лише справжній старт (не тести диспетчера з LENS_REPOS_ROOT).
    if [ "${LENS_ENV_BG:-1}" != 0 ] && [ -z "${LENS_REPOS_ROOT:-}" ]; then
      # ENVBG-1 крок 2: через чергу gate_stamp.job — та сама, що в ревізії: одне дерево — один прогін, лог і код — .git/lens-env-job.{log,rc}
      python3 "$gs" job "$r" > /dev/null 2>&1 < /dev/null || true
    fi
    [ -n "$bad" ] && printf '── %s ──\n%s\n' "$(basename "$r")" "$bad" >> "$o"
  done
  # Звірка з ядром — і для продуктів, чий env_check її не кличе (EquipLens S89, Konst 22.12.2026: «щоб про них дізнались і інші продукти»)
  bad="$(timeout 20 python3 "$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)/tools/claude-code/core_sync.py" start "$root" 2>/dev/null < /dev/null | cut -c1-400)"
  [ -n "$bad" ] && printf '── звірка з ядром ──\n%s\n' "$bad" >> "$o"
  # Друга думка й звіти моделей (XMODEL-1, Konst S74 12.12.2026: «щоб інший продукт при старті сам звірив, чого бракує, і довстановив»):
  # xreview.py setup — Codex найновіший у хмарі, вхід, модель (⚠ → у перше повідомлення); review_store.py check — reviews/ кожного репо.
  # Лише справжній старт (не тести диспетчера з LENS_REPOS_ROOT); стеля 150 с з 600 гачка (таймаути setup усередині: 15 + 90 + 15 + 20).
  # Traceback чи вбивство таймаутом — рядок ✗, не тиша (аудит Sonnet 12.12 №1 · №10).
  if { [ -z "${LENS_REPOS_ROOT:-}" ] || [ -n "${LENS_XREVIEW_PY:-}" ]; } && [ "${LENS_XMODEL_AUTO:-1}" != 0 ]; then   # тест — LENS_XREVIEW_PY (№13)
    local k; k="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
    bad="$(timeout "${LENS_XREVIEW_TIMEOUT:-150}" python3 "${LENS_XREVIEW_PY:-$k/tools/claude-code/xreview.py}" setup 2>&1 < /dev/null; echo "rc=$?")"
    case "$bad" in *Traceback*|*rc=124) bad="✗ xreview setup впав чи не вклався в 150 с — python3 <ядро>/tools/claude-code/xreview.py setup руками";; *) bad="$(printf '%s\n' "$bad" | grep -E '^⚠|^✗|^ⓘ|^друга думка:' | sed 's/^друга думка:/ⓘ Sol доступний (кожен продукт, Konst 14.12 S79):/' | cut -c1-300)";; esac
    [ -n "$bad" ] && printf '── друга думка (Codex) ──\n%s\n' "$bad" >> "$o"
    for r in "$root"/*/; do r="${r%/}"; [ -d "$r/reviews" ] || continue
      [ -e "$r/.git/lens-readonly" ] && continue   # клон лише для читання — як env_check вище (аудит №8)
      bad="$(timeout 30 python3 "$k/tools/claude-code/review_store.py" check "$r" 2>&1 < /dev/null; echo "rc=$?")"
      case "$bad" in *Traceback*|*rc=124) bad="✗ review_store check впав — python3 <ядро>/tools/claude-code/review_store.py check $r";; *) bad="$(printf '%s\n' "$bad" | grep -E '^⚠|^✗' | cut -c1-300)";; esac
      [ -n "$bad" ] && printf '── %s · reviews ──\n%s\n' "$(basename "$r")" "$bad" >> "$o"
    done
  fi
  [ -n "$names" ] || [ -s "$o" ] || { rm -f "$o"; return 0; }   # аудит 3 №1: START-1 і xreview — і без env_check.sh
  awk '/^── /||!s[$0]++' "$o" > "$o.t" 2>/dev/null && mv "$o.t" "$o"   # однаковий рядок двох репо (спільний Cloudflare) — один раз
  [ -s "$o" ] || printf 'env_check: ⚠ / ✗ нема (репо:%s)\n' "$names" >> "$o"
}
# Копія ядра поза репо сесії (/tmp/lens-governance: setup script клонує її раз, коли збирає контейнер) — fast-forward з main на кожному старті
# й стисненні (24.11.2026, Konst «новий маркер — і в Routes»: живий контейнер жив зі старою копією, правка ядра до нього не доходила). ≤ 10 с, мовчки;
# ядро серед репо сесії — робоча копія агента, не чіпаємо (там правило ядра: git pull перед правкою). Зуби — start-test «копія ядра».
# Практика (24.11.2026): pull на старті з короткою стелею й вимикачем — Wyren (ssm-08.github.io/wyren/reference/hooks: 1,5 с, WYREN_SKIP_PULL);
#   не беремо тротлінг (agentteamland: раз на 30 хв — у нас лише старт і стиснення) і --rebase (chezmoi — копія лише для читання). Заміряно: 0,3 с.
kpull() { [ -n "${LENS_NO_KPULL:-}" ] && return 0; case "$1" in "${LENS_REPOS_ROOT:-/home/user}"/*) return 0;; esac; [ -d "$1/.git" ] || return 0; timeout 10 git -C "$1" pull -q --ff-only >/dev/null 2>&1 || true; }
if [ "$ev" = start-test ]; then export LENS_NO_SELFTEST=1   # AE S143: старти тесту не запускають фоновий прогін усіх selftest (було 9 процесів)   # зуби FAB-1: пауза не дублює профіль · стиснення повторює · env_check у файл і в перше повідомлення · текст для стиснення
  t=$(mktemp -d); mkdir -p "$t/repos/a/tools" "$t/repos/b/tools" "$t/repos/c"; bad=0
  printf 'echo "база: ok"\necho "env: гейт ✓19 · ⚠24 · ✗0"\necho "⚠ тест: увага"\necho "✗ тест: червоне"\necho "гейт: ✓ 5 · ✗ 3 — глянь"\necho "⚠ спільне: хмара"\n' > "$t/repos/a/tools/env_check.sh"; printf 'echo "усе гаразд"\necho "⚠ спільне: хмара"\n' > "$t/repos/b/tools/env_check.sh"
  go() { printf '{"session_id":"%s","source":"%s"}' "$1" "$2" | LENS_PROFILE=1 LENS_REPOS_ROOT="$t/repos" LENS_ENV_DIR="$t" LENS_MARK_DIR="$t" LENS_SKILLS_DIR="$t/skills" bash "${BASH_SOURCE[0]}" SessionStart; }
  o="$(go s1 resume)";  [ -z "$o" ] && [ ! -e "$t/lens-profile-part2-s1" ] && echo "✓ пауза (resume): профілю й позначки частини 2 нема" || { echo "✗ resume: профіль або позначка є"; bad=1; }
  o="$(go s2 fork)";    [ -z "$o" ] && [ ! -e "$t/lens-profile-part2-s2" ] && echo "✓ копія розмови (fork): так само" || { echo "✗ fork: профіль або позначка є"; bad=1; }
  o="$(go s3 compact)"; case "$o" in *'Частина 1/2'*) [ -e "$t/lens-profile-part2-s3" ] && [ ! -e "$t/lens-env-s3.txt" ] && echo "✓ стиснення (compact): профіль повторено, env_check не ганяється" || { echo "✗ compact: позначки нема або env_check ганявся"; bad=1; };; *) echo "✗ compact: профілю нема"; bad=1;; esac
  o="$(go s4 startup)"; case "$o" in *'Частина 1/2'*) grep -q '⚠ тест: увага' "$t/lens-env-s4.txt" 2>/dev/null && grep -q '✗ тест: червоне' "$t/lens-env-s4.txt" && grep -q '✗ 3 — глянь' "$t/lens-env-s4.txt" && ! grep -q 'база: ok' "$t/lens-env-s4.txt" && ! grep -q '⚠24' "$t/lens-env-s4.txt" && [ "$(grep -c 'спільне: хмара' "$t/lens-env-s4.txt")" = 1 ] && echo "✓ старт (startup): профіль + файл env_check — лише тривоги (підсумок «⚠24 · ✗0» мовчить, «✗ 3» — ні), однаковий рядок двох репо — раз" || { echo "✗ startup: файл env_check не той: $(tr '\n' '|' < "$t/lens-env-s4.txt" 2>/dev/null | cut -c1-200)"; bad=1; };; *) echo "✗ startup: профілю нема"; bad=1;; esac
  p="$(printf '{"session_id":"s4","prompt":"працюємо"}' | LENS_PROFILE=1 LENS_REPOS_ROOT="$t/repos" LENS_ENV_DIR="$t" LENS_MARK_DIR="$t" bash "${BASH_SOURCE[0]}" UserPromptSubmit)"
  case "$p" in *'Частина 2/2'*'✗ тест: червоне'*) [ ! -e "$t/lens-env-s4.txt" ] && echo "✓ перше повідомлення: частина 2 профілю + рядки env_check; файл спожито" || { echo "✗ файл env_check не спожито"; bad=1; };; *) echo "✗ перше повідомлення без рядків env_check: $(printf '%s' "$p" | cut -c1-160)"; bad=1;; esac
  mkdir -p "$t/repos/a/.git"; : > "$t/repos/a/.git/lens-readonly"; printf 'echo "усе гаразд"\n' > "$t/repos/b/tools/env_check.sh"; o="$(go s5 startup)"; grep -q 'нема (репо: b)' "$t/lens-env-s5.txt" 2>/dev/null && echo "✓ усе зелене → один рядок «⚠ / ✗ нема (репо: …)»; клон лише для читання (з тривогами) не ганяється" || { echo "✗ зелений підсумок: $(cat "$t/lens-env-s5.txt" 2>/dev/null)"; bad=1; }
  # ENVBG-1 крок 3: env_check без ENV_START (ядро) — один прогін через чергу (файл .rc у .git), ✗ із його логу; зуб LENS_INJECT=envjob — стара поведінка
  mkdir -p "$t/repos/g/tools"; git -C "$t/repos/g" init -q; printf 'echo "✗ черга: червоне"\nexit 1\n' > "$t/repos/g/tools/env_check.sh"
  o="$(go s5g startup)"; grep -q '✗ черга: червоне' "$t/lens-env-s5g.txt" 2>/dev/null && [ -e "$t/repos/g/.git/lens-env-job.rc" ] && echo "✓ env_check без режиму старту → один прогін через чергу (gate_stamp job), ✗ із логу — у стані старту" || { echo "✗ черга на старті: $(tr '\n' '|' < "$t/lens-env-s5g.txt" 2>/dev/null | cut -c1-200)"; bad=1; }
  rm -rf "$t/repos/g"
  mkdir -p "$t/repos/h/tools"; printf '# ENV_START\nexit 7\n' > "$t/repos/h/tools/env_check.sh"; go s5h startup >/dev/null; grep -q 'exit 7' "$t/lens-env-s5h.txt" 2>/dev/null && echo "✓ зуби: env_check обірвався мовчки → ✗ з кодом, не «чисто»" || { echo "✗ env_check мовчки впав, а старт каже «чисто»"; bad=1; }; rm -rf "$t/repos/h"
  o="$(printf '{"session_id":"s7","source":"startup"}' | LENS_ENV_AUTO=0 LENS_PROFILE=1 LENS_REPOS_ROOT="$t/repos" LENS_ENV_DIR="$t" LENS_MARK_DIR="$t" LENS_SKILLS_DIR="$t/skills" bash "${BASH_SOURCE[0]}" SessionStart)"
  [ ! -e "$t/lens-env-s7.txt" ] && case "$o" in *'Частина 1/2'*) true;; *) false;; esac && echo "✓ вимикач LENS_ENV_AUTO=0: env_check не ганяється, профіль на місці" || { echo "✗ вимикач LENS_ENV_AUTO=0 не спрацював"; bad=1; }
  rm -rf "$t/skills"; o="$(go s8 startup)"; case "$o" in *'"reloadSkills": true'*'Частина 1/2'*|*'Частина 1/2'*'"reloadSkills": true'*) [ -f "$t/skills/night/SKILL.md" ] && [ -f "$t/skills/external-review/SKILL.md" ] && echo "✓ навички ядра: скопійовано в теку навичок, reloadSkills у тому ж JSON, що й профіль" || { echo "✗ навички: файла нема"; bad=1; };; *) echo "✗ навички: reloadSkills нема у виводі"; bad=1;; esac
  mkdir -p "$t/sfk"; printf 'print("── Prod · перший хід ──")\nprint("⚠ народи S9 тест")\n' > "$t/sfk/ok.py"; printf 'import x_nonexistent_sf\n' > "$t/sfk/boom.py"; printf 'import time\ntime.sleep(5)\n' > "$t/sfk/slow.py"; printf 'print("⚠ Codex: тест")\n' > "$t/sfk/xr.py"
  gs() { local sid="$1"; shift; printf '{"session_id":"%s","source":"startup"}' "$sid" | env "$@" LENS_PROFILE=1 LENS_REPOS_ROOT="$t/repos" LENS_ENV_DIR="$t" LENS_MARK_DIR="$t" LENS_SKILLS_DIR="$t/skills" bash "${BASH_SOURCE[0]}" SessionStart >/dev/null; }
  gs sf1 LENS_START_PY="$t/sfk/ok.py" LENS_XREVIEW_PY="$t/sfk/xr.py"; grep -q 'народи S9 тест' "$t/lens-env-sf1.txt" 2>/dev/null && grep -q 'Codex: тест' "$t/lens-env-sf1.txt" && echo "✓ START-1 і xreview: рядки приладу — у «СТАН РЕПО НА СТАРТІ» (аудит №13)" || { echo "✗ START-1 / xreview: рядків приладу нема в стані старту"; bad=1; }
  gs sf2 LENS_START_PY="$t/sfk/boom.py"; grep -q '^✗ перший хід' "$t/lens-env-sf2.txt" 2>/dev/null && echo "✓ START-1 впав (Traceback) → ✗ рядком, не тиша" || { echo "✗ START-1 впав — тиша"; bad=1; }
  gs sf3 LENS_START_PY="$t/sfk/slow.py" LENS_START_TIMEOUT=1; grep -q '^✗ перший хід' "$t/lens-env-sf3.txt" 2>/dev/null && echo "✓ START-1 не вклався в таймаут → ✗" || { echo "✗ START-1 таймаут — тиша"; bad=1; }
  gs sf4 LENS_START_PY="$t/sfk/ok.py" LENS_START_AUTO=0; ! grep -q 'народи S9 тест' "$t/lens-env-sf4.txt" 2>/dev/null && echo "✓ вимикач LENS_START_AUTO=0 → START-1 не біжить" || { echo "✗ LENS_START_AUTO=0 не вимикає"; bad=1; }
  gs sf5 LENS_XREVIEW_PY="$t/sfk/boom.py"; grep -q '^✗ xreview setup впав' "$t/lens-env-sf5.txt" 2>/dev/null && echo "✓ xreview впав → ✗ рядком" || { echo "✗ xreview впав — тиша"; bad=1; }
  o="$(go s9 startup)"; case "$o" in *reloadSkills*) echo "✗ навички без змін → reloadSkills зайвий"; bad=1;; *'Частина 1/2'*) echo "✓ навички без змін → без reloadSkills, профіль на місці";; *) echo "✗ навички без змін: профілю нема"; bad=1;; esac
  c="$(printf '{}' | LENS_ROOT="$t/none" LENS_FLAG="$t/pcf" LENS_HELD="$t/pch" bash "${BASH_SOURCE[0]}" PreCompact)"; n=${#c}; [ "$n" -gt 200 ] && [ "$n" -le 10000 ] && echo "✓ PreCompact: інструкції для переказу ($n знаків ≤ 10 000)" || { echo "✗ PreCompact: $n знаків"; bad=1; }   # AE S146: LENS_ROOT тимчасовий — не справжні репо (коло: сторож → handoff_check → selftest start-test, 161 с)
  s="$(printf '{"session_id":"s6","last_assistant_message":"Готово, без рядка."}' | LENS_JOURNAL="$t/none.md" LENS_SHADOW_DIR="$t" LENS_MARK_DIR="$t" bash "${BASH_SOURCE[0]}" Stop)"
  case "$s" in *'"decision": "block"'*"пам'ять"*) blk=1;; *) blk=0;; esac   # REV-7 Г1 (S62): судді тіні тепер у блоці — тінь лишилась лічильником ходів
  [ "$blk" = 1 ] && grep -q 'memory-line	no-line' "$t/lens-shadow-s6.tsv" 2>/dev/null && echo "✓ Stop: тінь записала вирок memory-line, блок «пам'ять» (REV-7 Г1) зупинив відповідь без рядка" || { echo "✗ тінь / блок Г1: вивід «$(printf '%s' "$s" | python3 -c 'import sys; print(sys.stdin.read()[:120])')», файл: $(python3 -c 'import sys; print(open(sys.argv[1], errors="replace").read()[:120])' "$t/lens-shadow-s6.tsv" 2>/dev/null)"; bad=1; }
  # AE S141 (В-352): ctx_watch у трьох місцях — після коміту · повідомлення Konst · після стиснення; кожне — один чинний JSON
  python3 -c 'import json,sys
u=lambda c:{"input_tokens":2,"cache_read_input_tokens":c-1002,"cache_creation_input_tokens":1000,"cache_creation":{"ephemeral_1h_input_tokens":1000}}
r=[{"type":"assistant","timestamp":"2099-01-01T00:00:00Z","message":{"id":"m1","content":[],"usage":u(330000)}},{"type":"system","subtype":"compact_boundary","compactMetadata":{"trigger":"auto","preTokens":371723,"postTokens":14494}}]
open(sys.argv[1],"w").write(json.dumps(r[0])+"\n"); open(sys.argv[2],"w").write("\n".join(json.dumps(x) for x in r)+"\n")' "$t/big.jsonl" "$t/cmp.jsonl"
  ok() { printf '%s' "$1" | python3 -c 'import json,sys; d=json.loads(sys.stdin.read()); a=d["hookSpecificOutput"]["additionalContext"]; sys.exit(0 if all(x in a for x in sys.argv[1:]) else 1)' "${@:2}" 2>/dev/null; }
  e="CLAUDE_CODE_AUTO_COMPACT_WINDOW=450000 CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=92 LENS_ROOT=$t/none LENS_REV_MARK=$t/revmark"   # REV-1: тест не ганяє ревізію справжніх репо й не чіпає справжню мітку
  o="$(printf '{"session_id":"c1","hook_event_name":"PostToolUse","tool_name":"Bash","tool_input":{"command":"git commit -m x"},"transcript_path":"%s"}' "$t/big.jsonl" | env $e LENS_ROOT="$t/none" bash "${BASH_SOURCE[0]}" PostToolUse)"
  ok "$o" "⚠ контекст 330 тис." "ревізія на 315 тис." && echo "✓ ctx_watch після коміту: 330 тис. → ⚠ одним JSON" || { echo "✗ ctx_watch після коміту: «$(printf '%s' "$o" | cut -c1-120)»"; bad=1; }
  o="$(printf '{"session_id":"c1b","hook_event_name":"PostToolUse","tool_name":"Edit","tool_input":{},"transcript_path":"%s"}' "$t/big.jsonl" | env $e LENS_MARK_DIR="$t/nomark" LENS_HELD="$t/nh" LENS_FLAG="$t/nf0" bash "${BASH_SOURCE[0]}" PostToolUse)"
  ok "$o" "⚠ контекст 330 тис." && echo "✓ ctx_watch на перетині порога: Edit без коміту → ⚠ (S7 Світла УЗ)" || { echo "✗ ctx_watch на перетині: «$(printf '%s' "$o" | cut -c1-120)»"; bad=1; }
  o="$(printf '{"session_id":"c2","hook_event_name":"UserPromptSubmit","prompt":"далі","transcript_path":"%s"}' "$t/big.jsonl" | env $e LENS_REPOS_ROOT="$t/repos" LENS_ENV_DIR="$t" LENS_MARK_DIR="$t" bash "${BASH_SOURCE[0]}" UserPromptSubmit)"
  ok "$o" "⚠ контекст 330 тис." && echo "✓ ctx_watch на повідомлення Konst: ⚠ у контексті" || { echo "✗ ctx_watch на повідомлення: «$(printf '%s' "$o" | cut -c1-120)»"; bad=1; }
  o="$(printf '{"session_id":"c3","hook_event_name":"SessionStart","source":"compact","transcript_path":"%s"}' "$t/cmp.jsonl" | env $e LENS_PROFILE=1 LENS_REPOS_ROOT="$t/repos" LENS_ENV_DIR="$t" LENS_MARK_DIR="$t" LENS_SKILLS_DIR="$t/skills" bash "${BASH_SOURCE[0]}" SessionStart)"
  ok "$o" "Частина 1/2" "371 тис. → 14 тис." "Факти від програми (postcompact_check" && echo "✓ ctx_watch і postcompact_check після стиснення: «371 тис. → 14 тис.», факти git і профіль в одному JSON" || { echo "✗ ctx_watch після стиснення: «$(printf '%s' "$o" | tail -c 160)»"; bad=1; }
  # В-373 (AE S145): сторож відклав автостиснення → агент чує на наступному кроці (будь-який інструмент) і лише раз на спробу
  printf 'tries=1\nctx=400000\ncap=430000\ndirty= ревізії-після-стиснення-не-було\n' > "$t/held"
  o="$(printf '{"session_id":"c4","hook_event_name":"PostToolUse","tool_name":"Edit","tool_input":{}}' | env $e LENS_HELD="$t/held" LENS_FLAG="$t/nf" LENS_MARK_DIR="$t" bash "${BASH_SOURCE[0]}" PostToolUse)"
  o2="$(printf '{"session_id":"c4","hook_event_name":"PostToolUse","tool_name":"Edit","tool_input":{}}' | env $e LENS_HELD="$t/held" LENS_FLAG="$t/nf" LENS_MARK_DIR="$t" bash "${BASH_SOURCE[0]}" PostToolUse)"
  ok "$o" "АВТОСТИСНЕННЯ ВІДКЛАДЕНО" "400 тис." "430 тис." && [ -z "$o2" ] && echo "✓ відкладене автостиснення: агент чує на Edit, повтор без нової спроби — тиша" || { echo "✗ відкладене автостиснення: «$(printf '%s' "$o" | cut -c1-120)» · повтор «$(printf '%s' "$o2" | cut -c1-60)»"; bad=1; }
  sleep 1; touch "$t/nf"; o="$(printf '{"session_id":"c5","hook_event_name":"UserPromptSubmit","prompt":"далі"}' | env $e LENS_HELD="$t/none-held" LENS_FLAG="$t/nf" LENS_MARK_DIR="$t" LENS_REPOS_ROOT="$t/repos" LENS_ENV_DIR="$t" bash "${BASH_SOURCE[0]}" UserPromptSubmit)"
  ok "$o" "Konst пробував /compact" && [ ! -e "$t/nf" ] && echo "✓ зупинений /compact: агент чує на наступне повідомлення, позначку знято" || { echo "✗ зупинений /compact: «$(printf '%s' "$o" | cut -c1-120)»"; bad=1; }
  # 24.11.2026: копія ядра в /tmp тягнеться з main; ядро серед репо сесії — ні
  git init -q "$t/o" && git -C "$t/o" -c user.email=t@t -c user.name=t commit -q --allow-empty -m a && git clone -q "$t/o" "$t/copy" && git clone -q "$t/o" "$t/repos/kern"
  git -C "$t/o" -c user.email=t@t -c user.name=t commit -q --allow-empty -m b; want="$(git -C "$t/o" rev-parse HEAD)"
  LENS_REPOS_ROOT="$t/repos" kpull "$t/copy"; LENS_REPOS_ROOT="$t/repos" kpull "$t/repos/kern"
  [ "$(git -C "$t/copy" rev-parse HEAD)" = "$want" ] && echo "✓ копія ядра поза репо сесії: підтягнуто з main" || { echo "✗ копію ядра не підтягнуто"; bad=1; }
  [ "$(git -C "$t/repos/kern" rev-parse HEAD)" != "$want" ] && echo "✓ ядро серед репо сесії: не чіпаємо (робоча копія агента)" || { echo "✗ kpull чіпав робочу копію агента"; bad=1; }
  # REPORT-1: два суди за один раз; доповнення без повтору звіту проходить
  rp() { printf '{"session_id":"rp1","last_assistant_message":"%s","stop_hook_active":%s}' "$1" "$2" | LENS_JOURNAL="$t/none.md" LENS_SHADOW_DIR="$t" LENS_MARK_DIR="$t" LENS_ROOT="$t/none" bash "${BASH_SOURCE[0]}" Stop; }
  mk='- `████        41%` контекст · x\n- `████        41%` 5 год · x\n- `████        41%` тиждень · x'
  o="$(rp "Готово, без рядка." false)"; [ "$(printf '%s' "$o" | grep -c .)" = 1 ] && case "$o" in *"«пам'ять»"*"«маркер»"*) true;; *) false;; esac && echo "✓ REPORT-1: бракує двох рядків → один block з обома" || { echo "✗ REPORT-1: «$(printf '%s' "$o" | cut -c1-300)»"; bad=1; }
  o="$(rp "Доповнення:\nпам'ять: нового нема\n\n$mk" true)"; [ -z "$o" ] && echo "✓ REPORT-1: доповнення лише з бракованим → тиша" || { echo "✗ REPORT-1 доповнення: «$(printf '%s' "$o" | cut -c1-300)»"; bad=1; }
  mkdir -p "$t/home/.claude/projects/p"; printf '{"type":"user","message":{"content":"Котрий час"}}\n' > "$t/home/.claude/projects/p/rp2.jsonl"
  rd() { env HOME="$t/home" CLAUDE_CODE_SESSION_ID=rp2 LENS_JOURNAL="$t/none.md" LENS_MARK_DIR="$t" LENS_ROOT="$t/none" bash "${BASH_SOURCE[0]}" report "$1"; }
  printf "%b" "Готово.\n\nпам'ять: нового нема\n\n$mk" > "$t/ok.md"; printf "%b" "Готово.\n\n**Маршрут:** далі. Мержити?" > "$t/no.md"; printf '\300\n' > "$t/bin.md"
  o="$(rd "$t/ok.md")"; r1=$?; o2="$(rd "$t/no.md")"; r2=$?; o3="$(rd "$t/bin.md")"; r3=$?
  case "$r1$r2$r3:$o2:$o3" in 012:*«маркер»*будова:*:*"суд не відбувся"*) echo "✓ REPORT-1: report — чиста чернетка ✓, хибна → і суди, і будова, нечитна → не ✓";; *) echo "✗ REPORT-1 report: $r1 $r2 $r3 «$(printf '%s · %s · %s' "$o" "$o2" "$o3" | cut -c1-500)»"; bad=1;; esac
  rm -rf "$t"; exit $bad
fi
if [ "$ev" = SessionStart ] || [ "$ev" = profile-test ]; then
  ss_in=""; [ "$ev" = SessionStart ] && ss_in="$(cat 2>/dev/null)"   # JSON події — читаємо ПЕРШИМ: хук репо міг би з'їсти stdin
  [ "$ev" = SessionStart ] && kpull "$(cd "$h/../../.." && pwd)"   # 24.11.2026: копія ядра в /tmp — свіжа з main (профіль і маркер беруться вже з неї)
  [ "$ev" = SessionStart ] && repo_hooks
  [ "$ev" = SessionStart ] && [ -z "${LENS_NO_SELFTEST:-}" ] && python3 "$h/selftest_all.py" bg 2>/dev/null   # AE S143: усі selftest у фоні (~60 с, старт не чекає); ✗ — у handoff_check і після першого коміту
  [ "$ev" = SessionStart ] && [ -z "${LENS_NO_WEBKIT:-}" ] && bash "$h/../webkit_ensure.sh" bg 2>/dev/null   # EquipLens S40: WebKit (родина Safari) — сам, як Chromium; лише в хмарі, у фоні (≈15 с), пара до Playwright образу
  # профіль — двома частинами ≤ 10 000 знаків кожна (стеля additionalContext Claude Code; понад — лише прев'ю 2 000): 1 — тут, 2 — у перше повідомлення Konst (profile_parts.py)
  prof() { [ "${LENS_PROFILE:-}" = 1 ] && [ -f "$h/../PROFILE.md" ] || return 0
    python3 -c 'import json,sys,subprocess; t=subprocess.run([sys.executable,sys.argv[1],"1"],capture_output=True,text=True).stdout; print(json.dumps({"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":t}},ensure_ascii=False))' "$h/profile_parts.py"; }
  if [ "$ev" = profile-test ]; then
    on="$(LENS_PROFILE=1 prof)"; off="$(LENS_PROFILE= prof)"; bad=0
    case "$on" in *'"hookEventName": "SessionStart"'*'Частина 1/2'*) echo "✓ LENS_PROFILE=1 → профіль у контексті (частина 1: $(printf '%s' "$on" | python3 -c 'import json,sys; print(len(json.load(sys.stdin)["hookSpecificOutput"]["additionalContext"]))') знаків)";; *) echo "✗ LENS_PROFILE=1 → профілю нема"; bad=1;; esac
    python3 "$h/profile_parts.py" test | sed 's/^/  /'; [ "${PIPESTATUS[0]}" = 0 ] || bad=1
    [ -z "$off" ] && echo "✓ без LENS_PROFILE → тиша (профіль — у полі налаштувань акаунта)" || { echo "✗ без LENS_PROFILE → профіль усе одно"; bad=1; }
    exit $bad
  fi
  ss_sid="$(printf '%s' "$ss_in" | grep -o '"session_id" *: *"[^"]*"' | head -1 | sed 's/.*"\([^"]*\)"$/\1/' | tr -cd 'A-Za-z0-9_-')"
  ss_src="$(printf '%s' "$ss_in" | grep -o '"source" *: *"[^"]*"' | head -1 | sed 's/.*"\([^"]*\)"$/\1/')"
  # FAB-1 (10.11.2026): після паузи машини (resume) і при копії розмови (fork) профіль уже в розмові — позначку частини 2 не ставимо. Замір: за 2,5 год
  #   сесії частина 2 прийшла 5 разів при одній частині 1 (4 дублі по 3 899 знаків). Після стиснення (compact) повтор потрібен — лишається.
  #   source — code.claude.com/docs/en/hooks «SessionStart input» (startup · resume · clear · compact · fork), 10.11.2026.
  [ "$ss_src" = compact ] && rm -f "${LENS_MARK_DIR:-/tmp}/lens-rules-${ss_sid:-nosession}-"* 2>/dev/null   # S142: переказ не несе правил з paths: — rules-guard дасть їх знову
  case "$ss_src" in resume|fork) exit 0 ;; esac
  case "$ss_src" in startup|"") env_all "${ss_sid:-nosession}" ;; esac
  # REV-7 Д2 (EquipLens S62, 06.12.2026): git pre-commit у кожному репо сесії — сторож файлів коміту по ІНДЕКСУ (гачок PreToolUse бачить стан до
  #   команди: «правка && git commit» його обходили). Чужий pre-commit не перезаписуємо (install каже ⚠). Мовчки, ≤ 1 с; вимикач LENS_NO_PRECOMMIT=1.
  [ -z "${LENS_NO_PRECOMMIT:-}" ] && for r in "${LENS_REPOS_ROOT:-/home/user}"/*/; do [ -e "${r}.git" ] && [ ! -e "${r}.git/lens-readonly" ] && python3 "$h/commit_files.py" install "${r%/}" >/dev/null 2>&1; done
  md="${LENS_MARK_DIR:-/tmp}"
  # AE S141 (В-351, «так» Konst на /night): навички ядра (tools/claude-code/skills/*/SKILL.md) → ~/.claude/skills/; навички репо в хмарній сесії
  #   з кількома репо самі не вантажаться (тека сесії — не репо; code.claude.com/docs/en/skills «Where skills live», 12.11.2026) → копія + reloadSkills
  #   (hooks «Reload skills that a hook installs»: без нього навичка, записана гачком, може не з'явитися до першого повідомлення). Ключ — у той самий JSON.
  rs=0; for d in "$h"/../skills/*/; do [ -f "$d/SKILL.md" ] || continue; sd="${LENS_SKILLS_DIR:-$HOME/.claude/skills}/$(basename "$d")"
    cmp -s "$d/SKILL.md" "$sd/SKILL.md" 2>/dev/null || { mkdir -p "$sd" && cp "$d/SKILL.md" "$sd/SKILL.md" && rs=1; }; done 2>/dev/null
  o="$(prof)"; [ "$ss_src" = compact ] && o="$(mrg "$o" "$(printf '%s' "$ss_in" | python3 "$h/ctx_watch.py" hook 2>/dev/null)")"   # AE S141 (В-352): після стиснення — рядок «контекст · стиснення на · ревізія на»
  [ "$ss_src" = compact ] && o="$(mrg "$o" "$(printf '%s' "$ss_in" | python3 "$h/postcompact_check.py" hook 2>/dev/null)")"   # AE S153 (Ж3 FAB-2, «так» Konst 18.11): переказ ⟂ факти git — «✓ тримає» або «⚠ БРАКУЄ …»
  if [ "$rs" = 1 ]; then [ -n "$o" ] || o='{"hookSpecificOutput":{"hookEventName":"SessionStart"}}'; printf '%s' "$o" | python3 -c 'import json,sys; d=json.load(sys.stdin); d["hookSpecificOutput"]["reloadSkills"]=True; print(json.dumps(d,ensure_ascii=False))'
  elif [ -n "$o" ]; then printf '%s\n' "$o"; fi; [ "${LENS_PROFILE:-}" = 1 ] && { date +%H:%M > /tmp/lens-profile-loaded; : > "$md/lens-profile-part2-${ss_sid:-nosession}"; } 2>/dev/null; exit 0   # позначка для profile_check.sh (рядок «профіль» в env_check)
fi
# PreCompact (CTX-1, FAB-1 10.11.2026): stdout гачка Claude Code бере як інструкції для переказу при стисненні (code.claude.com/docs/en/hooks «PreCompact output»,
#   10.11.2026; ≤ 10 000 знаків) — один файл ядра на всі репо замість розділу «Compact instructions» у кожному CLAUDE.md
[ "$ev" = PreCompact ] && { LENS_HOOKS="$h" bash "$h/precompact_guard.sh"; exit $?; }   # AE S140 (FAB-2, «так» Konst): сторож «ревізія → /compact» — ручне стиснення з незакоміченим / незапушеним → вихід 2 (зупинено), авто — відкладає до ревізії, нижче стелі (AE S145, В-373); інструкції переказу + факти git — його stdout
if [ "$ev" = report ]; then   # REPORT-1: чернетка звіту → усі зауваження ДО надсилання; вихід 1 — є що виправити
  [ -f "${2:-}" ] || { echo "Запуск: bash lens-hooks.sh report <файл чернетки>"; exit 2; }
  t="$(mktemp -d)"; e="$(python3 "$h/stop_join.py" draft "$2" 2>"$t/draft-errors.log")" || { echo "✗ суд не відбувся: $(tail -n1 "$t/draft-errors.log")"; rm -rf "$t"; exit 2; }; s="$(printf '%s' "$e" | python3 -c 'import json,sys; print(json.load(sys.stdin)["session_id"])')"
  cp "${LENS_MARK_DIR:-/tmp}/lens-reach-owe-$s" "${LENS_MARK_DIR:-/tmp}/lens-stop-text-$s" "${LENS_MARK_DIR:-/tmp}/lens-exam-auto-$(printf '%s' "$s" | tr -cd 'A-Za-z0-9_').json" "$t/" 2>/dev/null   # EXAM-3, Sol №21: чернетка бачить живий іспит
  r="$(printf '%s' "$e" | LENS_MARK_DIR="$t" LENS_SHADOW_DIR="$t" LENS_DRAFT=1 bash "${BASH_SOURCE[0]}" Stop)"; f=""; [ "$(printf '%s' "$e" | python3 -c 'import json,sys; print(json.load(sys.stdin)["stop_hook_active"])')" = True ] || f="$(python3 "$h/stop_join.py" form "$2" 2>>"$t/draft-errors.log")"
  x="$(grep -E 'Traceback|[Ss]yntax ?[Ee]rror|Error:|command not found' "$t/draft-errors.log" 2>/dev/null | grep -v Traceback | sort -u | head -3)"; rm -rf "$t"
  [ -n "$x" ] && { printf '%s\n' "$r" "$f" | sed '/^$/d'; echo "✗ суд неповний — впав суддя: $x"; exit 2; }
  k=draft-fix; [ -z "$r$f" ] && k=draft-ok; python3 "$h/stop_join.py" log "$s" "$k" "$2"; python3 "$h/stop_join.py" tally "$s"
  [ -z "$r$f" ] && { echo "✓ звіт готовий — надсилай один раз"; exit 0; }
  printf '%s\n' "$r" "$f" | sed '/^$/d'; exit 1
fi
case "$ev" in pre|PreToolUse) ev=pre;; post|PostToolUse) ev=post;; stop|Stop) ev=stop;; UserPromptSubmit) ev=prompt;; *) exit 0;; esac
# REV-5 Л5 (AE S156): ревізія судить і свіжий env_check кожного репо (handoff_check.py (16)) — на UserPromptSubmit стеля 30 с на ВЕСЬ диспетчер
#   (code.claude.com/docs/en/hooks «Common fields», 19.11.2026), а ревізія сама 7,7 с, env_check AE 12 с → бюджет 8 с: не встиг — ⓘ «не перевірено», агент — руками.
[ "$ev" = prompt ] && export HC_ENV_TIMEOUT="${HC_ENV_TIMEOUT:-8}"
in="$(cat)"
tool="$(printf '%s' "$in" | grep -o '"tool_name" *: *"[^"]*"' | head -1 | sed 's/.*"\([^"]*\)"$/\1/')"
sid="$(printf '%s' "$in" | grep -o '"session_id" *: *"[^"]*"' | head -1 | sed 's/.*"\([^"]*\)"$/\1/' | tr -cd 'A-Za-z0-9_-')"
E="/tmp/lens-hook-errors-${sid:-nosession}.log"   # AE S143: падіння гачка — не тиша; stderr гачків сюди, handoff_check рахує «Traceback» → ✗ (було 2>/dev/null: впалий гачок виглядав як «нема що сказати»)
[ -n "${LENS_DRAFT:-}" ] && E="${LENS_MARK_DIR:-/tmp}/draft-errors.log"   # чернетка: падіння судді видно в самому report
# журнал спрацювань (HOOK-5, 10.10.2026): кожна відповідь гачка — рядок у /tmp/lens-hooks-<сесія>.tsv (час · подія · гачок · суть);
# на переїзді handoff_check рахує їх і вимагає вердикти в tools/claude-code/hooks/HOOK_JOURNAL.md (справжнє · хибне · дубль · пропуск)
fire() {   # $1 — гачок, $2 — його вивід (не порожній)
  [ -n "${LENS_DRAFT:-}" ] && { printf '%s\n' "$2"; return; }   # REPORT-1: чернетка — не спрацювання, вердикту в журналі не просить
  # стеля Claude Code: текст гачка понад 10 000 знаків модель бачить лише прев'ю на 2 000 (docs hooks «JSON output», 22.10.2026) → рядок «⚠ стеля» у журнал спрацювань
  n="$(printf '%s' "$2" | python3 -c 'import json,sys
try:
    d=json.load(sys.stdin); h=d.get("hookSpecificOutput") or {}; print(max(len(str(h.get(k,""))) for k in ("additionalContext","permissionDecisionReason")) if h else len(str(d.get("reason",""))))
except Exception: print(0)' 2>/dev/null)"
  [ "${n:-0}" -gt 10000 ] && printf '%s	%s	%s	%s
' "$(date -u +%FT%TZ)" "$ev" "$1" "⚠ СТЕЛЯ: текст гачка $n знаків > 10 000 — модель бачить лише прев'ю 2 000; розбити (profile_parts.py) або скоротити" >> "/tmp/lens-hooks-${sid:-nosession}.tsv" 2>/dev/null
  printf '%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$ev" "$1" "$(printf '%s' "$2" | tr '\n\t' '  ' | sed 's/"permissionDecisionReason": *"//;s/"reason": *"//;s/"additionalContext": *"//' | cut -c1-200)" >> "/tmp/lens-hooks-${sid:-nosession}.tsv" 2>/dev/null
  printf '%s\n' "$2"
}
held() {   # AE S145 (В-373): сторож стиснення відклав автостиснення / зупинив /compact → агент чує одразу, на кожній новій спробі (не раз на сесію)
  local f="${LENS_HELD:-/tmp/lens-autocompact-held}" b="${LENS_FLAG:-/tmp/lens-compact-blocked}" seen="${LENS_MARK_DIR:-/tmp}/lens-held-seen" t="" hc="$(cd "$h/.." && pwd)/handoff_check.py"   # справжній шлях у підказці агентові, не «<ядро>» (аудит S156 №11)
  if [ -s "$f" ] && [ "$f" -nt "$seen" ]; then
    t="АВТОСТИСНЕННЯ ВІДКЛАДЕНО сторожем (спроба $(sed -n 's/^tries=//p' "$f"); контекст $(( $(sed -n 's/^ctx=//p' "$f") / 1000 )) тис., стеля $(( $(sed -n 's/^cap=//p' "$f") / 1000 )) тис. — там пропущу саме): не все збережено —$(sed -n 's/^dirty=//p' "$f"). Зараз, до нової роботи: python3 $hc revision → виправ ✗ → коміт → push. Після ревізії ✓ стиснення пройде на наступній спробі. Konst — одним рядком у звіті."
  elif [ -e "$b" ] && [ "$b" -nt "$seen" ]; then
    t="Konst пробував /compact — сторож зупинив: не все збережено. Ревізія (python3 $hc revision) → виправ ✗ → коміт → push, тоді скажи Konst «можна /compact»."; rm -f "$b"
  fi
  [ -n "$t" ] && { touch "$seen"; python3 -c 'import json,sys; print(json.dumps({"hookSpecificOutput":{"hookEventName":sys.argv[1],"additionalContext":sys.argv[2]}},ensure_ascii=False))' "$1" "$t"; }
}
run() { out="$(printf '%s' "$in" | bash "$h/$1" $2 2>>"$E")"; [ -n "$out" ] && { fire "${1%.sh}" "$out"; return 0; }; return 1; }
case "$ev" in
  pre)
    # S142 (Konst: «50 на 50, що агент знайде ui.md»): правило з paths: — текстом у контекст, коли виклик зачіпає його шляхи (rules-guard.py);
    #   Read · Grep · Glob — лише сторож правил; Write · Edit · Bash — він останнім, щоб не затулити гачки, що блокують
    case "$tool" in Write|Edit|Bash) ;; Read|Grep|Glob) o="$(printf '%s' "$in" | python3 "$h/rules-guard.py" pre 2>>"$E")"; [ -n "$o" ] && fire rules-guard "$o"; exit 0;; *) exit 0;; esac
    for g in "secret-guard.sh pre" "run-guard.sh pre" "brief-guard.sh pre" "ui-guard.sh check" "commit-gate.sh" "ui-review-gate.sh gate" "review-remind.sh stand"; do
      read -r f a <<<"$g"
      run "$f" "$a" && exit 0
    done
    o="$(printf '%s' "$in" | python3 "$h/rules-guard.py" pre 2>>"$E")"; [ -n "$o" ] && fire rules-guard "$o"; exit 0 ;;
  post)
    hm="$(held PostToolUse)"; [ -n "$hm" ] && hm="$(fire held "$hm")"
    case "$tool" in Read|Bash|Grep|WebSearch|WebFetch) ;; *) c="$(printf '%s' "$in" | python3 "$h/ctx_watch.py" hook 2>>"$E")"; [ -n "$c" ] && hm="$(mrg "$(fire ctx-watch "$c")" "$hm")"; [ -n "$hm" ] && printf '%s\n' "$hm"; exit 0;; esac   # S7 Світла УЗ: поріг — на будь-якому інструменті
    printf '%s' "$in" | bash "$h/ui-guard.sh" mark 2>>"$E"
    # після коміту — два нагадування можуть збігтись (огляд UI · бриф, BRIEF-2 19.10.2026): одне повідомлення, обидва тексти
    o1="$(printf '%s' "$in" | bash "$h/review-remind.sh" post 2>>"$E")"; o2="$(printf '%s' "$in" | bash "$h/brief-guard.sh" post 2>>"$E")"
    po=""   # AE S141: вивід збирається в одне повідомлення — після коміту до нього додається рядок ctx_watch (один JSON на подію)
    [ -n "$o1" ] && [ -z "$o2" ] && po="$(fire review-remind "$o1")"
    [ -z "$o1" ] && [ -n "$o2" ] && po="$(fire brief-guard "$o2")"
    [ -n "$o1" ] && [ -n "$o2" ] && po="$(fire "review-remind+brief-guard" "$(python3 -c 'import json,sys; a,b=(json.loads(x)["hookSpecificOutput"] for x in sys.argv[1:3]); print(json.dumps({"hookSpecificOutput":{"hookEventName":"PostToolUse","additionalContext":a["additionalContext"]+"\n\n"+b["additionalContext"]}},ensure_ascii=False))' "$o1" "$o2")")"
    [ -z "$o1" ] && [ -z "$o2" ] && [ "$tool" = Bash ] && po="$(run handoff-remind.sh post || run env-remind.sh post)"   # пам'ять після коміту (AE S109): нові ✗ / ⚠ handoff_check · коміт змінив аркуш середовища → запропонувати оновити (ENV-1)
    # AE S141 (В-352): після кожного `git commit` — ctx_watch: ⚠, коли контекст ≥ порога ревізії (крок нічної зміни закінчується комітом, а повідомлень Konst уночі нема)
    c="$(printf '%s' "$in" | python3 "$h/ctx_watch.py" hook 2>>"$E")"; [ -n "$c" ] && po="$(mrg "$po" "$(fire ctx-watch "$c")")"
    # EquipLens S89 (Konst 22.12.2026: «пиши, де що діє»): коміт ядра → рядок «діє: …» (core_sync.py post; не коміт — без Python)
    r=""; [ "$tool" = Bash ] && case "$in" in *git*commit*) r="$(printf '%s' "$in" | python3 "$h/../core_sync.py" post 2>>"$E")";; esac; [ -n "$r" ] && po="$(mrg "$po" "$(fire core-reach "$r")")"
    po="$(mrg "$po" "$hm")"; [ -n "$po" ] && printf '%s\n' "$po" ;;
  stop)   # усі суди разом: гачок пам'яті, перевірка перед переїздом (HOOK-3.2), «сказав — перевір» (promise-guard, AE S146), «план без світу» (HOOK-2.5)
    # тінь (FAB-1 10.11 · В-377 14.11.2026): «заява дії = доказ» + рядок «пам'ять: …» (злито з memory_line.py) проти стану git. Лише пише вирок у
    #   /tmp/lens-shadow-<сесія>.tsv, нічого не друкує й не блокує; підсумок сесії — bash promise-guard.sh tally <сесія> (рядком у журнал гачків щосамері)
    [ -n "${LENS_DRAFT:-}" ] || printf '%s' "$in" | bash "$h/promise-guard.sh" shadow "${sid:-nosession}" > /dev/null 2>&1
    ks() { o="$(printf '%s' "$in" | bash "$h/konst-miss.sh" stop 2>>"$E")"; [ -n "$o" ] && { fire konst-yes-stop "$o"; return 0; }; return 1; }   # EquipLens S45: прийнята 💡 без блоку «Підсилення» → block
    rj() { o="$(printf '%s' "$in" | python3 "$h/rejected-guard.py" stop 2>>"$E")"; [ -n "$o" ] && { fire rejected-guard "$o"; return 0; }; return 1; }   # EquipLens S45: 💡 повторює відхилене (REJECTED_IDEAS.md)
    cr() { o="$(printf '%s' "$in" | python3 "$h/../core_sync.py" stop 2>>"$E")"; [ -n "$o" ] && { fire core-reach-stop "$o"; return 0; }; return 1; }   # QR CC-31: коміт ядра без «діє: …» у звіті → block
    ex() { o="$(printf '%s' "$in" | python3 "$h/../exam_auto.py" stop 2>>"$E")"; [ -n "$o" ] && { fire exam-stop "$o"; return 0; }; return 1; }   # EXAM-3 крок 6: іспит у фоні йде, без вироку чи не вдався → block
    # REPORT-1 (Konst 29.12.2026: п'ять копій звіту підряд — «не розумію, де мені читати»): усі суди за один раз, одним block; доповнення судиться з
    #   текстом, що вже на екрані (stop_join.py). `report <файл>` — той самий суд для чернетки, без журналу спрацювань і без позначок сесії.
    judges() { run memory-guard.sh stop; run handoff-remind.sh stop; run promise-guard.sh stop; ks; rj; run plan-web.sh stop; cr; ex; }
    in="$(printf '%s' "$in" | python3 "$h/stop_join.py" join "${sid:-nosession}" 2>>"$E")"
    m=""; case "$in" in *'"stop_hook_active": true'*) m=cont;; esac; [ -n "${LENS_DRAFT:-}" ] && m=draft
    judges | python3 "$h/stop_join.py" merge "${sid:-nosession}" $m 2>>"$E" ;;   # promise-guard (AE S146): «можна /compact» — сам проганяє сторож; «пропуск Konst» — лише з хешем і зубом
  prompt)   # перевірка перед переїздом (HOOK-3.2), інакше — аркуш середовища на прохання (ENV-1), інакше — «пропуск, знайдений Konst» (HOOK-5)
    o="$(run handoff-remind.sh "" || run env-remind.sh "" || run konst-miss.sh "")"
    y="$(printf '%s' "$in" | bash "$h/konst-miss.sh" yes 2>>"$E")"; [ -n "$y" ] && o="$(mrg "$o" "$(fire konst-yes "$y")")"
    w="$(printf '%s' "$in" | bash "$h/konst-miss.sh" word 2>>"$E")"; [ -n "$w" ] && o="$(mrg "$o" "$(fire konst-word "$w")")"   # EquipLens S47: слово Konst → прилад (konst-miss.sh WORDS); додається   # В-372 (AE S145): Konst приймає 💡 → чек-лист підсилення; додається, не витісняє
    hm="$(held UserPromptSubmit)"; [ -n "$hm" ] && o="$(mrg "$o" "$(fire held "$hm")")"   # В-373: стиснення відкладено / зупинено
    pg="$(run promise-guard.sh open)"; [ -n "$pg" ] && o="$(mrg "$o" "$pg")"   # AE S146: відкриті «НЕ ЗРОБЛЕНО» журналу — щоходу, доки не закрито
    r="$(run route-remind.sh "")"   # AE S135 · маршрут для Konst — додається до будь-якого іншого гачка, не витісняє (route-remind.sh)
    [ -n "$r" ] && o="$(python3 -c 'import json,sys
a,b=sys.argv[1],sys.argv[2]
if not a.strip(): print(b); sys.exit()
x=json.loads(a); y=json.loads(b); h=x.setdefault("hookSpecificOutput",{"hookEventName":"UserPromptSubmit"})
h["additionalContext"]=(h.get("additionalContext","")+"\n\n"+y["hookSpecificOutput"]["additionalContext"]).strip(); print(json.dumps(x,ensure_ascii=False))' "$o" "$r" 2>/dev/null || printf '%s' "$o")"
    c="$(printf '%s' "$in" | python3 "$h/ctx_watch.py" hook 2>>"$E")"; [ -n "$c" ] && o="$(mrg "$o" "$(fire ctx-watch "$c")")"   # AE S141 (В-352): контекст ≥ порогів ревізії / кеш холодний
    ef="${LENS_ENV_DIR:-/tmp}/lens-env-${sid:-nosession}.txt"   # FAB-1: ⚠ / ✗ env_check кожного репо, зібрані на старті (env_all) — раз, у перше повідомлення
    if [ -s "$ef" ]; then
      o="$(python3 -c 'import json,sys
a=sys.argv[1]; e=open(sys.argv[2],encoding="utf-8",errors="replace").read()[:4000]
txt="СТАН РЕПО НА СТАРТІ (прогнав гачок старту). Блоки «── <репо> · перший хід ──» — команди ТОБІ (start_facts: народи самері першим комітом, push перемотаної гілки, вироки іспиту; ⚠ гілки — правило в рядку start_facts.py CLAUDE_CODE.md ядра), не переказ Konst. Решта — рядки ⚠ / ✗ env_check і Codex (повний вивід — bash tools/env_check.sh у репо): скажи про них Konst одразу після «що ти побачиш» (вхід Codex — за самим його рядком):\n"+e
try: x=json.loads(a) if a.strip() else {}
except Exception: x={}
h=x.setdefault("hookSpecificOutput",{"hookEventName":"UserPromptSubmit"}); h["additionalContext"]=(txt+"\n\n"+h.get("additionalContext","")).strip(); print(json.dumps(x,ensure_ascii=False))' "$o" "$ef" 2>/dev/null || printf '%s' "$o")"
      rm -f "$ef"
    fi
    pf="${LENS_MARK_DIR:-/tmp}/lens-profile-part2-${sid:-nosession}"
    if [ "${LENS_PROFILE:-}" = 1 ] && [ -f "$pf" ]; then rm -f "$pf"; python3 "$h/profile_parts.py" 2 | python3 "$h/profile_parts.py" merge "$o"   # частина 2 профілю — у перше повідомлення після старту чи стиснення
    elif [ -n "$o" ]; then printf '%s\n' "$o"; fi ;;
esac
exit 0
