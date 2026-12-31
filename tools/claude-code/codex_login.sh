#!/usr/bin/env bash
# живе доки: є підписка ChatGPT — зовнішня модель-рецензент через Codex CLI (archive/summaries/Lens_gov/Lens_kernel_BRIEF_XMODEL-1_closed.md).
# Вхід Codex кодом пристрою для Konst (iPhone): уже ввійшли — рядок стану; ні — запускає `codex login --device-auth` фоном
# і друкує ПОСИЛАННЯ й КОД окремими рядками — агент шле їх Konst ОСТАННІМ текстом ходу, після них хід закінчується (посилання — markdown, код — окремим
#   code block): iOS показує проміжний текст ходу переказом, без посилань і блоків коду (знімок Konst EquipLens S83 15.12.2026 18:53); сповіщення — лише дубль.
# S83 (вада: Konst ввів код, а процес входу вже помер): `pkill -f "codex login --device-auth"` бив і по оболонці агента, чий рядок команди містив
#   той самий текст, — процес умирав разом із нею. Тепер: процес — у своєму сеансі (`setsid`: новий сеанс, сигнали групи оболонки не доходять;
#   `nohup` рятує лише від SIGHUP — xmodulo «detach a Linux process», 15.12.2026), старий зупиняємо за PID зі стану, після видачі — перевірка «живий»
#   (нема — ✗, коду не видаємо). selftest: bash codex_login.sh selftest (зуб CL_INJECT_TEST=1 → ✗).
# Досвід Konst 12.12.2026: посилання відкривати тапом у застосунку Claude (вбудований браузер) — там є поле коду;
#   «відкрити в Safari» показало ChatGPT без поля коду. Код живе 15 хв; новий — повторний запуск (старий процес зупиняється).
# Світ: посилання з уже вписаним кодом (OAuth verification_uri_complete) документація Codex не описує — код вводять руками
#   (developers.openai.com/codex/auth, 12.12.2026).
# Запуск: bash tools/claude-code/codex_login.sh        → «вхід є» | «ПОСИЛАННЯ: …» + «КОД: …» | «✗ …»
set -u
if [ "${1:-}" = selftest ]; then   # підставний codex у PATH; «смерть оболонки агента» — kill групи процесів, з якої кликали скрипт
  T=$(mktemp -d); mkdir -p "$T/bin"; ok=0; n=0
  printf '#!/usr/bin/env bash\ncase "$1 $2" in "login status") echo "Not logged in";; "login --device-auth") echo "open https://a.example/device"; echo "   ABCD-EFGH1"; exec sleep 300;; esac\n' > "$T/bin/codex"; chmod +x "$T/bin/codex"
  run() { PATH="$T/bin:$PATH" TMPDIR="$T" LENS_CODEX_LOGIN_STATE="$T/st.txt" CL_INJECT="${1:-}" setsid bash -c 'bash "$0" >"$1/out.txt" 2>&1; kill -TERM -- -$$ 2>/dev/null' "$0" "$T" & wait $! 2>/dev/null; sleep 1; }
  chk() { n=$((n+1)); if [ "$2" = "$3" ]; then ok=$((ok+1)); echo "✓ $1"; else echo "✗ $1 (є «$3», треба «$2»)"; fi; }
  run; p=$(cut -f4 "$T/st.txt" 2>/dev/null); kill -0 "$p" 2>/dev/null && a=живий || a=мертвий
  chk "процес входу переживає смерть оболонки, що кликала скрипт" живий "$a"
  chk "видано посилання й код" 2 "$(grep -cE '^(ПОСИЛАННЯ|КОД): ' "$T/out.txt")"
  c1=$(grep '^КОД' "$T/out.txt"); run; chk "повторний виклик, поки процес живий, — той самий код" "$c1" "$(grep '^КОД' "$T/out.txt")"
  chk "повторний виклик — той самий процес, новий не запущено" "$p" "$(cut -f4 "$T/st.txt" 2>/dev/null)"
  kill "$p" 2>/dev/null; rm -f "$T/st.txt"; run nosetsid; p2=$(cut -f4 "$T/st.txt" 2>/dev/null); sleep 1; kill -0 "$p2" 2>/dev/null && a=живий || a=мертвий
  printf '#!/usr/bin/env bash\ncase "$1 $2" in "login status") [ -s "$CODEX_HOME/auth.json" ] && echo "Logged in using ChatGPT" || echo "Not logged in";; esac\n' > "$T/bin/codex"
  CODEX_HOME="$T/ch" CODEX_AUTH_JSON_B64=$(printf '{"t":1}' | base64) PATH="$T/bin:$PATH" bash "$0" > "$T/b.txt" 2>&1
  chk "Б: auth.json із CODEX_AUTH_JSON_B64 → «вхід є», файл 600" "вхід є 600" "$(grep -o '^вхід є' "$T/b.txt") $(stat -c %a "$T/ch/auth.json" 2>/dev/null)"
  o=$(CODEX_HOME="$T/ch" bash "$0" export "$T/e.txt"); chk "export: файл 600 ≡ base64 auth.json, значення не у виводі (S83)" "600 так ні" "$(stat -c %a "$T/e.txt") $(base64 -d "$T/e.txt" | grep -q '"t":1' && echo так || echo ні) $(printf %s "$o" | grep -q "$(cat "$T/e.txt")" && echo так || echo ні)"
  if [ "${CL_INJECT_TEST:-}" = 1 ]; then chk "зуб: без setsid процес мав би вижити (очікується ✗)" живий "$a"; else chk "без setsid процес умирає з оболонкою — тест бачить ваду" мертвий "$a"; fi
  kill "$p" "$p2" 2>/dev/null; rm -rf "$T"; echo "─── codex_login selftest: $ok/$n ───"; [ "$ok" = "$n" ]; exit $?
fi
# S83 (Konst ≈ 23:00: «нагадай змінити токен до дати»): export — свіжий auth.json контейнера → base64 у файл для Konst (змінна CODEX_AUTH_JSON_B64).
#   Значення не виводиться — лише шлях і довжина; файл 600; після передачі Konst — видалити. Коли — рядок start_facts «вхід Codex оновився».
if [ "${1:-}" = export ]; then
  A="${CODEX_HOME:-$HOME/.codex}/auth.json"; O="${2:?export <файл>}"
  [ -s "$A" ] || { echo "✗ $A нема — експортувати нічого"; exit 1; }
  (umask 077; base64 -w0 "$A" > "$O") && echo "файл $O ($(wc -c < "$O") знаків, 600) — значення не виводжу; передай Konst файлом, тоді rm $O"; exit $?
fi
command -v codex >/dev/null || { echo "✗ codex не встановлено — npm i -g @openai/codex (хук старту продукту)"; exit 1; }
# Варіант Б (Konst S83 15.12.2026, його рішення й ризик): вхід зі збереженого auth.json — змінна середовища CODEX_AUTH_JSON_B64 (base64 файла).
#   Документація дозволяє копіювати ~/.codex/auth.json на машину без браузера, «як пароль» (developers.openai.com/codex/auth, 15.12.2026).
#   Токен може застаріти (оновлення токенів) — тоді «Not logged in» і звичайний код пристрою нижче.
A="${CODEX_HOME:-$HOME/.codex}/auth.json"
if [ -n "${CODEX_AUTH_JSON_B64:-}" ] && [ ! -s "$A" ]; then mkdir -p "$(dirname "$A")" && (umask 077; printf %s "$CODEX_AUTH_JSON_B64" | base64 -d > "$A" 2>/dev/null) || rm -f "$A"; fi
if codex login status 2>&1 | grep -q "Logged in"; then echo "вхід є: $(codex login status 2>&1 | tail -1)"; exit 0; fi
# S82 (Konst 15.12.2026 «код — першим рядком старту»): видачу пише стан ST (посилання · код · час); start_facts кличе цей скрипт на старті.
#   Повторний виклик, поки процес входу живий і коду < 14 хв, — той самий код (новий скасував би вже виданий Konst).
ST="${LENS_CODEX_LOGIN_STATE:-${TMPDIR:-/tmp}/lens-codex-login.txt}"
alive() { [ -n "${1:-}" ] && kill -0 "$1" 2>/dev/null; }
if [ -s "$ST" ]; then IFS=$'\t' read -r u c t0 pid0 < "$ST"; else pid0=; t0=0; fi
if alive "${pid0:-}" && [ $(( $(date +%s) - ${t0:-0} )) -lt 840 ]; then
  echo "ПОСИЛАННЯ: $u"; echo "КОД: $c"; echo "діє 15 хв — до $(TZ=Europe/Kyiv date -d "@$((t0 + 900))" +%H:%M) за Києвом · той самий код, уже виданий (новий не запускаю)"; exit 0
fi
alive "${pid0:-}" && kill "$pid0" 2>/dev/null   # старий процес входу — за PID, не за текстом рядка команди
L="${TMPDIR:-/tmp}/codex_login.$$.txt"
if [ "${CL_INJECT:-}" = nosetsid ]; then nohup codex login --device-auth >"$L" 2>&1 < /dev/null &   # стара поведінка — для зуба selftest
else setsid nohup codex login --device-auth >"$L" 2>&1 < /dev/null & fi
pid=$!
for i in $(seq 1 20); do sleep 1; grep -q "https://" "$L" 2>/dev/null && grep -qE '[A-Z0-9]{4}-[A-Z0-9]{4,5}' "$L" && break; done
u=$(sed 's/\x1b\[[0-9;]*m//g' "$L" | grep -oE 'https://[^ ]+' | head -1); c=$(sed 's/\x1b\[[0-9;]*m//g' "$L" | grep -oE '\b[A-Z0-9]{4}-[A-Z0-9]{4,5}\b' | head -1)
[ -n "$u" ] && [ -n "$c" ] || { echo "✗ код не прийшов за 20 с — $(sed 's/\x1b\[[0-9;]*m//g' "$L" | tail -3 | tr '\n' ' ')"; exit 1; }
sleep 1; alive "$pid" || { echo "✗ процес входу помер одразу після видачі коду — код не дійсний; $(sed 's/\x1b\[[0-9;]*m//g' "$L" | tail -2 | tr '\n' ' ')"; exit 1; }
printf '%s\t%s\t%s\t%s\n' "$u" "$c" "$(date +%s)" "$pid" > "$ST"
echo "ПОСИЛАННЯ: $u"; echo "КОД: $c"; echo "діє 15 хв — до $(TZ=Europe/Kyiv date -d '+15 min' +%H:%M) за Києвом · відкривати тапом у застосунку Claude, не в Safari · після входу: codex login status"
echo "агенту: посилання (markdown) і код (окремим code block) — ОСТАННІМ текстом ходу, далі хід закінчується (iOS ховає проміжний текст); сповіщення — лише дубль: «push requested» ≠ доставлено (CLAUDE_CODE.md «Що Konst робить руками»)"
