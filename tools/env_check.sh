#!/usr/bin/env bash
# lens-governance (ядро) — перевірка середовища на старті сесії ядра: база · гейт · ручні завантаження · аудит · черга · каркас репо сесії · Cloudflare.
# живе доки: існує ядро (перший крок сесії ядра — CLAUDE.md, «Старт»; хук `.claude/hooks/session-start.sh` викликає його сам).
# ⚠ Змінив гейт, журнал аудиту, чергу чи `frame_check` — правиш цей файл ТИМ САМИМ комітом.
# Зразок — tools/claude-code/templates/env_check_template.sh. Значення змінних НЕ друкуються ніколи. Нічого не пише.
# Вихід: 1 — розібратись до роботи (мережа, гейт ✗, файл-«404»); ⚠ без exit 1 — сказати Konst одразу після «що ти побачиш».
set -u
cd "$(dirname "$0")/.."
code() { curl -sS -m 10 -o /dev/null -w '%{http_code}' "$1" 2>/dev/null || true; }
rc=0
# WARN-1 (EquipLens S41): увесь вивід — через фільтр власників ⚠ (`tools/claude-code/warn_owner.py`, реєстр `tools/claude-code/WARN_OWNERS.md`):
#   ⚠ без власника / прострочене → ✗ і exit 1; прийняте → ⓘ. Себе викликає вдруге з WO_INNER=1. Зуб — ENV_INJECT=1 → «--inject ЗЛОВИВ».
if [ -z "${WO_INNER:-}" ] && [ -f tools/claude-code/warn_owner.py ]; then
  out="$(WO_INNER=1 bash tools/env_check.sh "$@" 2>&1)"; rc=$?
  printf '%s\n' "$out" | python3 tools/claude-code/warn_owner.py filter lens-governance --repo . --kernel . ${ENV_INJECT:+--inject}; wo=$?
  [ "$rc" -ne 0 ] && exit "$rc"; exit "$wo"
fi

# база
git fetch -q origin main 2>/dev/null || true
echo "база: $(git branch --show-current) HEAD $(git rev-parse --short HEAD) · origin/main $(git rev-parse --short origin/main 2>/dev/null) (origin/main попереду на $(git rev-list --count HEAD..origin/main 2>/dev/null))"

# мережа · змінні · гейт · аудит
g=$(code https://api.github.com/); c=$(code https://api.cloudflare.com/client/v4/)
vars=""; for v in CLOUDFLARE_API_TOKEN CLOUDFLARE_ACCOUNT_ID GH_TOKEN; do [ -n "${!v:-}" ] && vars+="$v=так " || vars+="$v=ні "; done
gout=$(python3 kernel/Lens_validate.py --gov . 2>&1); gate=$(echo "$gout" | tail -1 | sed 's/─//g; s/^ *//; s/ *$//')
# ⚠ гейта — це здоров'я файлів ядра (G5 буфери · G6 обсяг · G7 мертвий буфер · G8 сироти…): назвати, які висять, а не лише число (Konst 10.10, QR CC-7)
gw=$(echo "$gout" | awk '/^\[G[0-9]+\]/{g=$1} /^  ⚠/{c[g]++} END{for(k in c) printf "%s×%d ", k, c[k]}' | tr -d '[]'); [ -n "$gw" ] && gate="$gate (⚠: ${gw% })"
x=$(echo "$gate" | grep -oE '✗ [0-9]+' | grep -oE '[0-9]+'); [ "${x:-1}" -gt 0 ] && { gate="$gate ← ✗ > 0, розібратись"; rc=1; }
last=$(grep -E "^(\| 20[0-9]{2}-[0-9]{2}-[0-9]{2}|\*\*[0-9]{2}\.[0-9]{2}\.20[0-9]{2})" kernel/Lens_AUDIT.md 2>/dev/null | grep -v AUDIT_SINCE | sed -E "s/^\| (20[0-9]{2}-[0-9]{2}-[0-9]{2}).*/\1/; s/^\*\*([0-9]{2})\.([0-9]{2})\.(20[0-9]{2}).*/\3-\2-\1/" | sort | tail -1)   # найновіший повний аудит: рядок таблиці «| рррр-мм-дд» або абзац «**дд.мм.рррр» (ядро — абзацами з 26.11); запис «лише змінене» (AUDIT_SINCE) не лічиться — 30 днів — строк повного проходу (ядро 07.12.2026)
if [ -n "$last" ]; then days=$(( ( $(date +%s) - $(date -d "$last" +%s) ) / 86400 )); [ "$days" -gt 30 ] && aud="аудит правил: $days дн. — ПОРА" || aud="аудит правил: $days дн. тому"; else aud="аудит правил: журналу нема"; fi
AUDITF="kernel/Lens_AUDIT.md"
INSTR="CLAUDE.md tools/claude-code/PROFILE.md tools/claude-code/REPO_FRAME.md tools/claude-code/ADOPT.md tools/claude-code/CLAUDE_CODE.md tools/claude-code/templates tools/cloudflare/CLOUDFLARE.md kernel/wsd tools/PREVIEW.md tools/claude-code/SHOTS.md tools/claude-code/VERSIONS.md tools/claude-code/ACCOUNT_MOVE.md kernel/Lens_stagebench_manifest.md"
# AUD-2 · AUD-4 (19.10.2026): борг пакетного аудиту — коміти в інструкціях ПІСЛЯ останнього коміту журналу аудиту (той самий день теж видно).
# Не борг: позначка «аудит: клас 0» / «за аудитом» у будь-якому рядку повідомлення (будь-який регістр) · межа неглибокого клону — $GIT_DIR/shallow,
# по одному коміту в рядку; без батька її дифф «додає» всі файли (git-scm.com/docs/shallow, 18.10.2026; AE S90 — хибні 22 файли).
# «ПОРА» — ≥ 5 файлів у борзі або найстаріший коміт боргу ≥ 7 дн. (числа — пропозиція AUD-4 08.10, «так» Konst 19.10; переглянути після 2–3 пакетів).
shallow="$(git rev-parse --git-path shallow)"; jc=$(git log -1 --format=%H -- "$AUDITF" 2>/dev/null); debt=0; dfiles=""; oldest=""
[ -n "$jc" ] && for h in $(git rev-list "$jc"..HEAD -- $INSTR 2>/dev/null); do
  grep -qx "$h" "$shallow" 2>/dev/null && continue
  git show -s --format=%B "$h" | grep -qiE 'аудит: клас 0|за аудитом' && continue
  debt=$((debt+1)); dfiles="$dfiles $(git show --name-only --format= "$h" -- $INSTR | tr '\n' ' ')"; oldest=$(git show -s --format=%ct "$h")
  acl=$(git show -s --format=%B "$h" | grep -oiE 'аудит: клас [12]' | grep -oE '[12]' | head -1); [ "${acl:-1}" -gt "${dcl:-0}" ] && dcl=${acl:-1}
done
# клас і моделі — у самому рядку (Konst 07.12.2026: «не пам'ятаю, на якому класі яка модель — пройде час, теж забуду»); канон — AUDIT_template «Коли і скільки»
case "${dcl:-1}" in 2) dmod="клас 2 → opus high, потім sonnet high (≈ \$2–4 на файл)";; *) dmod="клас 1 → opus high, 1 прохід на файл (≈ \$1,3–3)";; esac
if [ "$debt" -gt 0 ]; then nf=$(printf '%s\n' $dfiles | sort -u | grep -c .); age=$(( ( $(date +%s) - oldest ) / 86400 ))
  aud="$aud · ⚠ борг аудиту: $debt коміт(ів), $nf файл(ів), найстаріший $age дн. ($dmod; файли із зовнішніми фактами — + Haiku medium третім ≈ \$0,2; запуск — лише словом Konst)"
  { [ "$nf" -ge 5 ] || [ "$age" -ge 7 ]; } && aud="$aud — ПОРА пакет за класом (lens-governance:tools/claude-code/templates/AUDIT_template.md)"; fi
echo "env: github=${g:-000} cloudflare=${c:-000} · ${vars% } · гейт --gov: $gate · $aud"
echo "$gout" | awk '/^\[G[0-9]+\]/{h=$0} /^  ⚠/{sub(/^[[:space:]]+/,""); sub(/^⚠ /,""); print "⚠ гейт: " h " — " $0}' | cut -c1-300   # текст ⚠ гейта окремим рядком — власника шукає warn_owner
bash tools/claude-code/profile_check.sh   # профіль: звідки в цій сесії (як git config --show-origin) — з репо (LENS_PROFILE=1) чи з налаштувань; ACC-1 (ACCOUNT_MOVE.md)
python3 tools/claude-code/env_drift.py --short   # середовище ⟂ аркуш tools/claude-code/ENVIRONMENT.md (ENV-1): змінні · setup script · мережа; ⚠ — з рядком, що вставити

# ручні завантаження (Konst 04.10: «рідко, але буває») — тіло-«404» замість файла (так зламався модуль, MOD-1) · ім'я з пробілом
f404=$(git grep -l -E '^(404: Not Found|404 Not Found)$' -- . 2>/dev/null | tr '\n' ' ')
spc=$(git ls-files | grep ' ' | grep -v '^archive/' | tr '\n' ';')
[ -n "$f404" ] && { echo "✗ файл-«404» замість вмісту: $f404— відновити з історії git"; rc=1; }
[ -n "$spc" ] && echo "⚠ ім'я з пробілом (ручне завантаження?): ${spc%;} — перейменувати через _"
[ -z "$f404$spc" ] && echo "файли: ✓ тіл-«404» нема · імен із пробілом нема"

# черга ядра — відкриті рядки й вік (CQ-1: стеля — кількість і вік, не байти)
python3 - <<'PY'
import sys; sys.path.insert(0, 'kernel'); from Lens_validate import queue_open, Q_MAX, Q_AGE
q = queue_open(open('kernel/Lens_governance_CHERGA.md', encoding='utf-8').read())
old = sorted(((a, i) for i, a in q if a is not None and a > Q_AGE), reverse=True)
s = f"черга ядра: відкритих {len(q)} (стеля {Q_MAX})" + (f" · старші за {Q_AGE} дн.: {len(old)} (найстаріший {old[0][1]} — {old[0][0]} дн.)" if old else f" · старших за {Q_AGE} дн. нема")
print(("⚠ " + s + " — спершу виконати, розрізати або відкласти з датою (CQ-1)") if len(q) > Q_MAX or old else s)
PY
python3 tools/claude-code/deadlines.py check . || rc=1   # ⏰ строки: «⏰ ДД.ММ.РРРР — що · хто» у .md і «перегляд — …» черги → ⚠ за 7 дн., ✗ прострочено (Konst 07.12)
bash tools/claude-code/audit_prompts.sh dead   # мертві фонові проходи аудиту (💡 Konst 09.12): перезапуск сесії вбиває фон мовчки — старт каже

# документи — ціна читання в Claude Code (DOC-1: щосесійні ≤ 200 рядків · старт ≤ 25 КБ · розділ ≤ 16 КБ · > 80 КБ з маршрутом); цілісність — гейт
# свіжість рецептів (doc_health M10–M11) міряє git blame — на обрізаному клоні хмарної сесії (AE S129: 52 коміти) вона мовчить → добрати історію (≈ 800 комітів, секунди)
[ "$(git rev-parse --is-shallow-repository 2>/dev/null)" = true ] && timeout 60 git fetch -q --unshallow origin 2>/dev/null
python3 tools/claude-code/doc_health.py .
python3 tools/claude-code/cookbook_check.py --quiet . | grep -E '^(⚠|✗)' | sed 's/^/кукбук: /'   # мапа §3 ≡ томи, номери wsd (FAB-1 K6); ✓ мовчить
python3 tools/claude-code/shots_check.py .   # примірка: ядро публічне — тека shots/ тут ✗ (знімки з реальними даними лише в приватному репо продукту)
python3 tools/claude-code/fx_state.py --quiet . | grep -vE '^fx_state:' ; python3 tools/claude-code/fx_state.py --quiet . | tail -1   # реєстр зовнішніх ефектів ⟂ продукти поруч: хто взяв FX-<N> (💡 EquipLens S57); ✗ мертвий Репо:шлях · ⚠ реєстр відстає / пора в кукбук

# журнал гачків і перевірок — ріст (≤ 30 дн. у §1, ≤ 24 КБ, рядок ≤ 700 знаків; ротація — шапка журналу)
python3 tools/claude-code/handoff_check.py journal

# каркас Claude Code — кожне репо сесії (сусідні теки з .git), включно з ядром
for d in ../*/; do [ -d "$d/.git" ] && bash tools/claude-code/frame_check.sh "$d"; done

# Cloudflare — СПІЛЬНИЙ акаунт усіх проєктів (tools/cloudflare/CLOUDFLARE.md). Лише читає; без токена — рядок «—».
[ -f tools/cloudflare/cf_budget.sh ] && bash tools/cloudflare/cf_budget.sh || echo "cloudflare: — (cf_budget.sh нема)"

[ "${g:-000}" = "000" ] && rc=1
exit $rc
