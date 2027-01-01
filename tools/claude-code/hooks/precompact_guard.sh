#!/usr/bin/env bash
# precompact_guard.sh · гачок ядра (з чернетки FAB-2, перенесено AE S140) (звіт docs/fab/FAB2_compact.md № 8–9; «так» Konst 12.11.2026) — сторож правила «ревізія → /compact».
# живе доки: діє правило «ревізія → /compact» (lens-governance:tools/claude-code/CLAUDE_CODE.md «Практики»); виклик — диспетчер hooks/lens-hooks.sh, подія PreCompact.
# Що робить: (1) ручне /compact, а в репо сесії є незакомічене або HEAD не на GitHub → вихід 2, стиснення не відбувається, рядок бачить Konst;
#            (2) слово Konst у самій команді — «/compact без ревізії …» — пропускає (обхід з причиною, слід у журналі диспетчера);
#            (3) автоматичне (AE S145, В-373 — було «НЕ блокує ніколи»): не все збережено і контекст < стелі (W − 20 000; ctx_watch hold) →
#                вихід 2 = відкласти: «проактивне автостиснення пропускається, розмова йде нестиснутою» (code.claude.com/docs/en/hooks
#                «PreCompact», 14.11.2026); позначка LENS_HELD → диспетчер щокроку каже агентові «ревізія зараз». Стеля досягнута чи
#                > 40 спроб — пропускає (стиснення-рятунок після помилки ліміту блокувати не можна: запит упаде) і пише незбережене в переказ;
#            (4) у вивід (= інструкції переказу, ≤ 10 000 знаків) — факти git від програми: репо · гілка · HEAD · коміти цієї сесії;
#            (5) при блоці лишає позначку — наступний UserPromptSubmit каже агентові «Konst пробував стиснути: зроби ревізію».
# Помилка самого гачка (вихід не 0 і не 2) стиснення не зупиняє — так влаштовано Claude Code (hooks «Exit code output»): сторож відмовляє «у відкрите».
# Запуск: echo '{"trigger":"manual","custom_instructions":null}' | LENS_ROOT=/home/user LENS_HOOKS=<тека гачків> bash precompact_guard.sh
#         bash precompact_guard.sh selftest     → 17 випадків на тимчасовому репо + обгортка PreCompact (шаблон ENVIRONMENT.md і живий ~/.claude/settings.json)
set -u
guard() {
  local root="${LENS_ROOT:-/home/user}" hooks="${LENS_HOOKS:-.}" sid="${CLAUDE_CODE_REMOTE_SESSION_ID:-}" in trig ci facts="" dirty="" r n hd b cm
  sid="${sid#cse_}"; sid="${sid#session_}"
  in="$(cat)"; trig="$(printf '%s' "$in" | sed -n 's/.*"trigger"[^"]*"\([a-z]*\)".*/\1/p')"
  ci="$(printf '%s' "$in" | sed -n 's/.*"custom_instructions"[^"]*"\(.*\)".*/\1/p')"
  for r in "$root"/*/; do
    [ -d "$r.git" ] || continue; [ -e "$r.git/lens-readonly" ] && continue
    n="$(basename "$r")"; hd="$(git -C "$r" rev-parse --short HEAD 2>/dev/null)"; b="$(git -C "$r" branch --show-current 2>/dev/null)"
    [ -n "$(git -C "$r" status --porcelain 2>/dev/null | head -1)" ] && dirty="$dirty $n:незакомічене($(git -C "$r" status --porcelain | wc -l))"
    # «на GitHub» = HEAD є хоч на одній гілці origin (не лише origin/<поточна>): сесія з гілкою середовища пушить у main — HEAD:main (ядро 07.12)
    [ -n "$b" ] && [ -z "$(git -C "$r" branch -r --contains HEAD 2>/dev/null | head -1)" ] && dirty="$dirty $n:не-на-GitHub"
    cm=""; [ -n "$sid" ] && cm="$(git -C "$r" log -12 --grep="Claude-Session: .*$sid" --format='%h %s' 2>/dev/null | cut -c1-90 | sed 's/^/    /')"
    facts="$facts
- $n · гілка ${b:-(без гілки)} · HEAD $hd${cm:+
$cm}"
  done
  # REV-1 (AE S143, В-361): «можна /compact» — лише після ревізії машиною, не з пам'яті: ✗ handoff_check (брифи · рішення · журнали) і мітка
  #   «ревізію зроблено після останнього стиснення» (пише handoff_check revision — слово Konst, поріг ctx_watch чи сам агент; знімає ctx_watch після стиснення).
  local hc="$hooks/../handoff_check.py" x="" mark="${LENS_REV_MARK:-/tmp/lens-revision-$(printf '%s' "${CLAUDE_CODE_SESSION_ID:-${CLAUDE_CODE_REMOTE_SESSION_ID:-x}}" | tr -cd '[:alnum:]_')}"
  [ -z "$dirty" ] && [ -f "$hc" ] && x="$(python3 "$hc" gate "$root" 2>/dev/null | head -8 | cut -c1-300)"
  [ -n "$x" ] && dirty="$dirty handoff_check:✗($(printf '%s\n' "$x" | wc -l))"
  # REV-8 латка 1 (Р1): не «мітка є», а «ревізію завершено» — печатка ✓ на HEAD + іспит на HEAD + push (handoff_check.py done); мітку пише й гачок порога ДО дій агента
  local dn; [ -f "$hc" ] && { dn="$(LENS_REV_MARK="$mark" python3 "$hc" done "$root" 2>/dev/null)" || dirty="$dirty ревізію-не-завершено(${dn:-печатки ревізії на HEAD нема})"; }
  local held="${LENS_HELD:-/tmp/lens-autocompact-held}" hc_ctx hc_cap tries
  if [ "$trig" = auto ] && [ -n "$dirty" ] && [ "${LENS_AUTO_HOLD:-1}" = 1 ]; then
    read -r hc_ctx hc_cap <<<"$(printf '%s' "$in" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("transcript_path",""))' 2>/dev/null | xargs -r -I{} python3 "$hooks/ctx_watch.py" hold {} 2>/dev/null)"
    tries="$(sed -n 's/^tries=//p' "$held" 2>/dev/null)"; tries=$(( ${tries:-0} + 1 ))
    if [ -n "${hc_ctx:-}" ] && [ "${hc_ctx:-0}" -gt 0 ] && [ "$hc_ctx" -lt "$hc_cap" ] && [ "$tries" -le 40 ]; then
      printf 'tries=%s\nctx=%s\ncap=%s\ndirty=%s\n' "$tries" "$hc_ctx" "$hc_cap" "$dirty" > "$held"
      echo "Автостиснення відкладено ($tries): не все збережено —$dirty. Пропущу саме на $((hc_cap/1000)) тис." >&2; return 2
    fi
  fi
  rm -f "$held"
  if [ "$trig" = manual ] && [ -n "$dirty" ]; then
    case "$ci" in *"без ревізії"*|*"без ревизии"*) echo "$(date -u +%FT%TZ) precompact обхід: $dirty · «$ci»" >> "${LENS_LOG:-/tmp/lens-precompact.log}" ;;
      *) : > "${LENS_FLAG:-/tmp/lens-compact-blocked}"
         echo "Стиснення зупинено — не все збережено:$dirty.${x:+
$x}
Напиши агентові «ревізія» (або агент сам: python3 lens-governance/tools/claude-code/handoff_check.py revision), після виправлень, коміту й push — /compact ще раз. Свідомо стиснути так: /compact без ревізії <чому>." >&2; return 2 ;;
    esac
  fi
  [ -f "$hooks/compact_instructions.txt" ] && cat "$hooks/compact_instructions.txt"
  printf '\nФакти на мить стиснення — від програми, встав дослівно, не пригадуй:%s\n' "$facts" | head -c 4000
  [ -n "$dirty" ] && printf '\nНЕ ЗБЕРЕЖЕНО на мить стиснення:%s%s — у переказі першим рядком: «спершу: ревізія (handoff_check revision), виправити ✗, закомітити й запушити».\n' "$dirty" "${x:+
$x}"
  return 0
}
selftest() {
  local t bad=0 e me; me="$(readlink -f "${BASH_SOURCE[0]}")"; t="$(mktemp -d)"; git init -q --bare "$t/o.git"; git clone -q "$t/o.git" "$t/w/repoA" 2>/dev/null
  mkdir -p "$t/w/repoA/docs/summary"; printf '## §0 ВІДКРИТЕ\n- x\n\n```text\nСТАРТ: x\n```\n' > "$t/w/repoA/docs/summary/A_SUMMARY_X.md"
  ( cd "$t/w/repoA" && git config user.email a@b && git config user.name t && echo 1 > f && git add -A && git commit -qm "c1

Claude-Session: https://claude.ai/code/session_TESTSID" && git push -q origin HEAD 2>/dev/null )
  u() { printf '{"type":"assistant","timestamp":"2026-11-14T10:00:00Z","message":{"role":"assistant","usage":{"input_tokens":%s},"content":[]}}\n' "$1"; }
  u 300000 > "$t/small.jsonl"; u 431000 > "$t/big.jsonl"
  run() { printf '{"hook_event_name":"PreCompact","trigger":"%s","custom_instructions":%s,"transcript_path":"%s"}' "$1" "${2:-null}" "${TR:-$t/small.jsonl}" | CLAUDE_CODE_AUTO_COMPACT_WINDOW=450000 LENS_EXAM_DUO=0 LENS_SELFTEST_LOG="$t/no-selftest.log" CLAUDE_CODE_REMOTE_SESSION_ID=cse_TESTSID CLAUDE_CODE_SESSION_ID=TESTSID LENS_REV_MARK="$t/rev" LENS_ROOT="$t/w" LENS_HOOKS="$t/hooks" LENS_FLAG="$t/flag" LENS_HELD="$t/held" LENS_LOG="$t/log" LENS_TRANSCRIPT="$t/none.jsonl" bash "$me" 2>"$t/err" >"$t/out"; echo $?; }
  say() { [ $# = 1 ] && set -- "" "$1"; [ "$1" = 1 ] && echo "✓ $2" || { echo "✗ $2"; bad=1; }; }   # $# = 1: порожній $(…) без лапок — провал тесту, не «unbound variable» (AE S155)
  sealed() { local h; h="$(git -C "$t/w/repoA" rev-parse HEAD)"; printf '1 %s\nревізія ✓ · HEAD repoA · ✗ 0\n' "$h" > "$t/rev"; printf '%s\nіспит · незрозуміло 0\n' "$h" > "$t/exam"; }   # REV-8: печатка ✓ + іспит на HEAD
  export LENS_EXAM_MARK="$t/exam"   # S87: фікстура без Terra (LENS_EXAM_DUO=0 у run) і без справжнього журналу selftest — інакше codex у контейнері → печатки нема
  mkdir -p "$t/hooks"; cp "$(dirname "$me")/../handoff_check.py" "$(dirname "$me")/../handoff_exam.py" "$(dirname "$me")/../exam_stop.py" "$t/"; cp "$(dirname "$me")/../doc_health.py" "$(dirname "$me")/../deadlines.py" "$t/" 2>/dev/null; cp "$(dirname "$me")/ctx_watch.py" "$t/hooks/"
  e=$(run manual); say $([ "$e" = 2 ] && grep -q "ревізію-не-завершено" "$t/err" && echo 1) "REV-1: чисте, але ревізії після стиснення не було + manual → 2"
  e=$(run auto); say $([ "$e" = 2 ] && grep -q "tries=1" "$t/held" && grep -q "ревізії" "$t/held" && echo 1) "В-373: без ревізії + auto, контекст 300 тис. < стелі 430 → 2 (відкладено), позначка для агента"
  e=$(run auto); say $([ "$e" = 2 ] && grep -q "tries=2" "$t/held" && echo 1) "В-373: друга спроба — лік спроб 2"
  e=$(TR="$t/big.jsonl" run auto); say $([ "$e" = 0 ] && [ ! -e "$t/held" ] && grep -q "НЕ ЗБЕРЕЖЕНО.*ревізії" "$t/out" && echo 1) "В-373: контекст 431 тис. ≥ стелі → 0 (рятунок не блокуємо), позначку знято, у переказі «спершу: ревізія»"
  printf 'tries=40\n' > "$t/held"; e=$(run auto); say $([ "$e" = 0 ] && echo 1) "В-373: 41-ша спроба → 0 (стеля спроб)"
  e=$(LENS_AUTO_HOLD=0 run auto); say $([ "$e" = 0 ] && echo 1) "LENS_AUTO_HOLD=0 → auto не відкладається"
  touch "$t/rev"; e=$(run manual); say $([ "$e" = 2 ] && grep -q "ревізію-не-завершено" "$t/err" && echo 1) "REV-8 Р1: мітка є, печатки ✓ нема (мітку пише гачок порога до дій агента) → 2"
  sealed; e=$(run manual); say $([ "$e" = 0 ] && grep -q "HEAD" "$t/out" && grep -q "c1" "$t/out" && echo 1) "чисте + печатка ✓ + іспит на HEAD + manual → 0; у фактах HEAD і коміт цієї сесії"
  sed -i 's/```text/```txt/' "$t/w/repoA/docs/summary/A_SUMMARY_X.md"; ( cd "$t/w/repoA" && git commit -qam c1b && git push -q origin HEAD 2>/dev/null )
  e=$(run manual); say $([ "$e" = 2 ] && grep -q "handoff_check:✗" "$t/err" && grep -q "стартове повідомлення нема" "$t/err" && echo 1) "REV-1: ✗ handoff_check (самері без стартового) + manual → 2, рядок ✗ бачить Konst"
  sed -i 's/```txt/```text/' "$t/w/repoA/docs/summary/A_SUMMARY_X.md"; ( cd "$t/w/repoA" && git commit -qam c1c && git push -q origin HEAD 2>/dev/null )
  echo x > "$t/w/repoA/new"; e=$(run manual); say $([ "$e" = 2 ] && grep -q "незакомічене" "$t/err" && [ -e "$t/flag" ] && echo 1) "незакомічене + manual → 2, рядок Konst, позначка для агента"
  e=$(run auto); say $([ "$e" = 2 ] && grep -q "незакомічене" "$t/held" && echo 1) "незакомічене + auto під стелею → 2 (відкладено)"
  e=$(TR="$t/big.jsonl" run auto); say $([ "$e" = 0 ] && grep -q "НЕ ЗБЕРЕЖЕНО" "$t/out" && echo 1) "незакомічене + auto на стелі → 0, «НЕ ЗБЕРЕЖЕНО» в інструкціях"
  e=$(run manual '"без ревізії: чернетка, не шкода"'); say $([ "$e" = 0 ] && grep -q "обхід" "$t/log" && echo 1) "«/compact без ревізії …» → 0, слід у журналі"
  e=$(run manual '"збережи рішення про рейку"'); say $([ "$e" = 2 ] && echo 1) "інші слова в /compact обходу не дають → 2"
  ( cd "$t/w/repoA" && git add new && git commit -qm c2 ); e=$(run manual); say $([ "$e" = 2 ] && grep -q "не-на-GitHub" "$t/err" && echo 1) "закомічено, не запушено + manual → 2"
  ( cd "$t/w/repoA" && git push -q origin HEAD 2>/dev/null ); sealed; e=$(run manual); say $([ "$e" = 0 ] && echo 1) "запушено → 0"
  ( cd "$t/w/repoA" && git checkout -qb side && echo s > side && git add side && git commit -qm c3 && git push -q origin HEAD:elsewhere 2>/dev/null ); sealed; e=$(run manual); say $([ "$e" = 0 ] && echo 1) "локальна гілка side, push у іншу гілку origin (HEAD:elsewhere) → 0"
  touch "$t/w/repoA/.git/lens-readonly"; echo y > "$t/w/repoA/z"; e=$(run manual); say $([ "$e" = 0 ] && echo 1) "клон лише для читання (lens-readonly) не судиться → 0"
  # S143 (тест Konst): `/compact` пройшов, бо обгортка в ~/.claude/settings.json закінчувалась «|| true» і ковтала вихід 2. Тест — справжнім шляхом виклику:
  # команда з settings.json (шаблон §3 ENVIRONMENT.md і живий) → обгортка ~/.claude/lens-hooks.sh → підставний диспетчер з виходом 2
  printf '#!/bin/bash\nexit 2\n' > "$t/fake.sh"; sed -n "/^cat > ~\/.claude\/lens-hooks.sh <<'SH'/,/^SH$/p" "$(dirname "$me")/../ENVIRONMENT.md" | sed '1d;$d' > "$t/wrap.sh"
  for s in "$(dirname "$me")/../ENVIRONMENT.md" "$HOME/.claude/settings.json"; do [ -f "$s" ] || continue
    for ev in PreCompact Stop; do c="$(grep -o "\"$ev\":\[{\"hooks\":\[{\"type\":\"command\",\"command\":\"[^\"]*\"" "$s" | sed 's/.*"command":"//; s/"$//')"
      w="$t/wrap.sh"; [ "$(basename "$s")" = settings.json ] && w="$HOME/.claude/lens-hooks.sh"
      e=$(LENS_HOOKS_SH="$t/fake.sh" bash -c "${c//\~\/.claude\/lens-hooks.sh/$w}" </dev/null >/dev/null 2>&1; echo $?)
      want=0; [ $ev = PreCompact ] && want=2
      say "$([ -n "$c" ] && [ "$e" = $want ] && echo 1)" "обгортка $ev ($(basename "$s")): вихід диспетчера 2 → $want ($([ $want = 2 ] && echo '«/compact» справді зупиняється' || echo 'збій гачка Konst не блокує'))"; done; done
  echo "─── precompact_guard selftest: $([ $bad = 0 ] && echo 18+обгортки || echo є ✗) ───"; return $bad
}
if [ "${1:-}" = selftest ]; then selftest; else guard; fi
