#!/usr/bin/env bash
# Гейт продукту з пам'яттю про падіння: ✗ не губиться, хиткий тест називає себе сам.
# живе доки: env_check продуктів і ядра кличуть гейт через нього (💡 Konst 31.12.2026: «пропозицію приймаю з підсиленням», Світло УЗ S28).
# Навіщо: env_check лишав від гейта один підсумок. 31.12 фоновий прогін дав ✗ 1, п'ять наступних — ✓: який тест упав, уже не дізнатись.
# Чистий гейт = останній рядок «✗ 0» І вихід 0 (QUEUE-1, 01.01.2027). «✗ 0», а вийшов не з 0 → ✗: в останньому рядку «✗ 1 · вихід N».
# Що робить: чистий гейт — вивід як є. ✗ — (1) повний вивід у файл; (2) один повтор; (3) перед підсумком рядки «✗ гейт: …» з назвами й шляхом.
#   Повтор чистий → «хиткий», і ✗ ЛИШАЄТЬСЯ: зелений повтор — ознака вади, не вирок (testingexperience.com «Flaky tests», deflaky.com, 31.12.2026).
# Останній рядок — підсумок ПЕРШОГО прогону: його читає env_check. Запуск: gate_run.sh "<команда гейта>" · gate_run.sh selftest
#   GATE_LOGS — тека виводів (типово /tmp/lens-gate) · GATE_RETRY_MAX — скільки секунд дати повторові (типово 150) · зуби: GR_INJECT=green|nolog|rc
set -u
clean() { [ "${2:-0}" = 0 ] || [ "${GR_INJECT:-}" = rc ] || return 1; case "$(printf '%s\n' "$1" | tail -1)" in *"✗ 0"*) return 0 ;; esac; return 1; }   # $1 — вивід, $2 — код виходу
names() { printf '%s\n' "$1" | sed '$d' | grep -E '^[[:space:]]*(✗|not ok)' | sed -E 's/^[[:space:]]+//; s/ # .*$//' | cut -c1-160 | head -"${2:-4}" | paste -sd'|' - | sed 's/|/ · /g'; }
gate_run() {
  local cmd="$1" dir="${GATE_LOGS:-/tmp/lens-gate}" o1 o2 log rc rc1 st n last
  o1="$(bash -c "$cmd" 2>&1)"; rc1=$?
  if clean "$o1" "$rc1"; then printf '%s\n' "$o1"; return 0; fi
  log="$dir/$(basename "$PWD")-$(git rev-parse --short HEAD 2>/dev/null || echo x)-$(date -u +%H%M%S)-$$.log"
  mkdir -p "$dir" 2>/dev/null; [ "${GR_INJECT:-}" = nolog ] || { printf '# %s · %s · вихід %s\n%s\n' "$(date -u +%FT%TZ)" "$cmd" "$rc1" "$o1" > "$log"; } 2>/dev/null
  [ -s "$log" ] || log="не збережено — нема куди писати ($dir)"
  o2="$(timeout "${GATE_RETRY_MAX:-150}" bash -c "$cmd" 2>&1)"; rc=$?
  if [ "$rc" = 124 ]; then st="повтор не вклався у строк — чи хиткий, невідомо"
  elif clean "$o2" "$rc"; then st="ХИТКИЙ: повтор чистий. Зелений повтор — не вирок: полагодь тест або запиши в чергу"
  else st="повтор теж ✗ — справжня вада"; [ -f "$log" ] && printf '\n# повтор\n%s\n' "$o2" >> "$log"; fi
  [ "${GR_INJECT:-}" = green ] && clean "$o2" "$rc" && { printf '%s\n' "$o2"; return 0; }
  printf '%s\n' "$o1" | sed '$d'
  n="$(names "$o1")"; n="${n:-назви в виводі нема}"; last="$(printf '%s\n' "$o1" | tail -1)"
  if [ "$rc1" != 0 ] && clean "$o1"; then   # підсумок каже «чисто», а код виходу — ні: env_check читає останній рядок, тож він теж ✗
    n="вихід $rc1 при чистому підсумку · $n"; last="${last//✗ 0/✗ 1} · вихід $rc1"; fi
  printf '✗ гейт: %s · %s · повний вивід: %s\n' "$n" "$st" "$log"
  printf '%s\n' "$last"
}
if [ "${1:-}" = selftest ]; then
  T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT; export GATE_LOGS="$T/logs"; ok=0; n=0
  t() { n=$((n+1)); if [ "$1" = 0 ]; then ok=$((ok+1)); else echo "✗ $2"; fi; }
  has() { case "$1" in *"$2"*) return 0 ;; esac; return 1; }
  o="$(gate_run 'echo "✓ а"; echo "ПІДСУМОК: ✓ 1 · ✗ 0"')"; [ "$o" = $'✓ а\nПІДСУМОК: ✓ 1 · ✗ 0' ] && [ ! -d "$T/logs" ]; t $? "чистий гейт — вивід як є, файла нема"
  F='if [ -f '"$T"'/once ]; then echo "✓ а"; echo "ПІДСУМОК: ✓ 1 · ✗ 0"; else touch '"$T"'/once; echo "✗ сайт: 9 пройшло, 1 ні"; echo "not ok 7 - складка"; echo "подробиця"; echo "ПІДСУМОК: ✓ 9 · ✗ 1"; fi'
  o="$(gate_run "$F")"; has "$o" "ХИТКИЙ" && has "$o" "not ok 7 - складка"; t $? "упав раз, повтор чистий — «ХИТКИЙ» з назвою тесту"
  [ "$(printf '%s\n' "$o" | tail -1)" = "ПІДСУМОК: ✓ 9 · ✗ 1" ]; t $? "хиткий лишається ✗: останній рядок — перший прогін"
  grep -q "подробиця" "$T"/logs/*.log 2>/dev/null; t $? "повний вивід падіння — у файлі"
  o="$(gate_run 'echo "✗ пуші: 0"; echo "ПІДСУМОК: ✓ 0 · ✗ 1"')"; has "$o" "справжня вада" && [ "$(printf '%s\n' "$o" | grep -c '^✗ гейт:')" = 1 ]; t $? "двічі ✗ — справжня вада, один рядок"
  o="$(GATE_RETRY_MAX=1 gate_run "$(printf 'if [ -f %s/slow ]; then sleep 5; fi; touch %s/slow; echo "✗ а"; echo "✗ 1"' "$T" "$T")")"; has "$o" "невідомо"; t $? "повтор завис — «невідомо», не «чисто»"
  o="$(gate_run 'echo крах без підсумку')"; has "$o" "✗ гейт: назви в виводі нема"; t $? "гейт помер без підсумку — видимий рядок"
  o="$(GATE_LOGS=/proc/нема gate_run 'echo "✗ а"; echo "✗ 1"')"; has "$o" "не збережено"; t $? "нема куди писати — каже, не мовчить"
  o="$(gate_run 'echo "✓ а"; echo "ПІДСУМОК: ✓ 1 · ✗ 0"; exit 3')"; l="$(printf '%s\n' "$o" | tail -1)"
  has "$o" "✗ гейт: вихід 3 при чистому підсумку" && has "$o" "справжня вада" && [ "$l" = "ПІДСУМОК: ✓ 1 · ✗ 1 · вихід 3" ]; t $? "«✗ 0», а вихід не 0 — не чистий: рядок з кодом, останній рядок не каже «✗ 0»"
  o="$(gate_run "$(printf 'echo "ПІДСУМОК: ✓ 1 · ✗ 0"; [ -f %s/rc ] && exit 0; touch %s/rc; exit 2' "$T" "$T")")"; has "$o" "ХИТКИЙ" && has "$o" "вихід 2" && ! has "$(printf '%s\n' "$o" | tail -1)" "✗ 0"; t $? "вихід не 0 лише раз — «ХИТКИЙ», і ✗ лишається"
  echo "─── gate_run selftest: $ok/$n ───"; [ "$ok" = "$n" ]; exit
fi
[ -n "${1:-}" ] || { echo 'gate_run.sh "<команда гейта>"' >&2; exit 2; }
gate_run "$1"
