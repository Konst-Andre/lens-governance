#!/usr/bin/env bash
# живе доки: XMODEL-1 — зовнішня модель-рецензент через Codex CLI (kernel/Lens_XMODEL-1_brief.md).
# Вхід Codex кодом пристрою для Konst (iPhone): уже ввійшли — рядок стану; ні — запускає `codex login --device-auth` фоном
# і друкує ПОСИЛАННЯ й КОД окремими рядками — агент шле їх Konst у чат цим ходом (посилання — markdown, код — окремим code block); сповіщення — лише дубль.
# Досвід Konst 12.12.2026: посилання відкривати тапом у застосунку Claude (вбудований браузер) — там є поле коду;
#   «відкрити в Safari» показало ChatGPT без поля коду. Код живе 15 хв; новий — повторний запуск (старий процес зупиняється).
# Світ: посилання з уже вписаним кодом (OAuth verification_uri_complete) документація Codex не описує — код вводять руками
#   (developers.openai.com/codex/auth, 12.12.2026).
# Запуск: bash tools/claude-code/codex_login.sh        → «вхід є» | «ПОСИЛАННЯ: …» + «КОД: …» | «✗ …»
set -u
command -v codex >/dev/null || { echo "✗ codex не встановлено — npm i -g @openai/codex (хук старту продукту)"; exit 1; }
if codex login status 2>&1 | grep -q "Logged in"; then echo "вхід є: $(codex login status 2>&1 | tail -1)"; exit 0; fi
# S82 (Konst 15.12.2026 «код — першим рядком старту»): видачу пише стан ST (посилання · код · час); start_facts кличе цей скрипт на старті.
#   Повторний виклик, поки процес входу живий і коду < 14 хв, — той самий код (новий скасував би вже виданий Konst).
ST="${LENS_CODEX_LOGIN_STATE:-${TMPDIR:-/tmp}/lens-codex-login.txt}"
if [ -s "$ST" ] && pgrep -f "codex login --device-auth" >/dev/null 2>&1 && [ $(( $(date +%s) - $(cut -f3 "$ST") )) -lt 840 ]; then
  IFS=$'\t' read -r u c t0 < "$ST"
  echo "ПОСИЛАННЯ: $u"; echo "КОД: $c"; echo "діє 15 хв — до $(TZ=Europe/Kyiv date -d "@$((t0 + 900))" +%H:%M) за Києвом · той самий код, уже виданий (новий не запускаю)"; exit 0
fi
pkill -f "codex login --device-auth" 2>/dev/null; L="${TMPDIR:-/tmp}/codex_login.$$.txt"
nohup codex login --device-auth >"$L" 2>&1 &
for i in $(seq 1 20); do sleep 1; grep -q "https://" "$L" 2>/dev/null && grep -qE '[A-Z0-9]{4}-[A-Z0-9]{4,5}' "$L" && break; done
u=$(sed 's/\x1b\[[0-9;]*m//g' "$L" | grep -oE 'https://[^ ]+' | head -1); c=$(sed 's/\x1b\[[0-9;]*m//g' "$L" | grep -oE '\b[A-Z0-9]{4}-[A-Z0-9]{4,5}\b' | head -1)
[ -n "$u" ] && [ -n "$c" ] || { echo "✗ код не прийшов за 20 с — $(sed 's/\x1b\[[0-9;]*m//g' "$L" | tail -3 | tr '\n' ' ')"; exit 1; }
printf '%s\t%s\t%s\n' "$u" "$c" "$(date +%s)" > "$ST"
echo "ПОСИЛАННЯ: $u"; echo "КОД: $c"; echo "діє 15 хв — до $(TZ=Europe/Kyiv date -d '+15 min' +%H:%M) за Києвом · відкривати тапом у застосунку Claude, не в Safari · після входу: codex login status"
echo "агенту: посилання (markdown) і код (окремим code block) — у чат цим ходом; сповіщення — лише дубль: «push requested» ≠ доставлено (CLAUDE_CODE.md «Що Konst робить руками»)"
