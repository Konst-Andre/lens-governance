# Середовище Claude Code ядра й продуктів Lens — аркуш для відтворення

> живе доки: Konst працює з хмарними сесіями Claude Code. Дім тексту setup script — цей файл (`ENV-1`, ідея Konst 22.10.2026, Routes S1); змінився setup script, змінна чи мережа — правиться тут, тим самим комітом.
> **Як оновлювати (Konst AE S143):** аркуш змінився → (1) середовище **цієї** сесії агент оновлює сам інструментом `update_environment`, Konst лише підтверджує в застосунку (з iOS теж); (2) середовище **другого** акаунта (основний ⟂ резервний — у кожного своє) — агент завжди видає змінений блок: у чат (code block) і файлом (`SendUserFile`, поле setup script приймає вставку документом); гачок `env-remind` це вимагає; (3) з наступної сесії `env_drift.py` звіряє живе з аркушем на кожному акаунті.
> **Секретів тут нема й не буде** — лише імена із заглушками `<…>`. Приватний чи публічний репо — не сейф: історія git зберігає все назавжди.
> **Видача:** Konst пише «дай налаштування середовища» (чи «setup script», «відтворити середовище») → агент видає блоки нижче **цілком** у чат, кожен — окремим code block, з підписом, у яке поле вставляти. Нагадує гачок `tools/claude-code/hooks/env-remind.sh` і додає живу звірку `tools/claude-code/env_drift.py`: агент починає з «що вже ≡ аркушу · чого бракує» і пропонує рівно ті рядки, яких бракує. Щостарту звірка — рядок у `tools/env_check.sh` (⚠ лише при розбіжності); коміт, що змінив цей аркуш, — гачок сам пропонує Konst оновити середовище.

Одне середовище — на ядро й усі продукти Lens (`tools/claude-code/CLAUDE_CODE.md` «Середовища»). **Свідомий виняток — Routes** (22.10.2026): інші гачки й без ключів; його аркуш — `Routes:tools/ENVIRONMENT.md`.

## 1 · Назва і мережа

- **Назва:** `Lens` (будь-яка; вона лише для вибору в меню під полем повідомлення).
- **Мережа:** Limited, «Allow package managers» (npm, PyPI) + дозволений хост `api.cloudflare.com` (рівень «Trusted» у діалозі тепер відкривається як Limited з package managers — code.claude.com/docs/en/cloud-environments, 13.11.2026) (`tools/claude-code/ACCOUNT_MOVE.md` п.3в).

## 2 · Змінні середовища (поле «Environment variables», по рядку `НАЗВА=значення`, без лапок)

```text
CLOUDFLARE_API_TOKEN=<токен Cloudflare — у Konst>   # змінна, не Network secret: значення потрібне скриптам усередині сесії (env_check, cf_budget, env_drift); середовище — особисте
CLOUDFLARE_ACCOUNT_ID=<id акаунта Cloudflare — у Konst>
LENS_PROFILE=1
CLAUDE_CODE_AUTO_COMPACT_WINDOW=450000
AE_EDIT_CODE=<код дверей куратора AE — у Konst>   # AE: env_check і детектори дверей (AE-Simulator:CLAUDE.md «Секрети»)
```

- **Network secret (не змінна):** ключ Gemini для AE — хост `generativelanguage.googleapis.com`, заголовок `Authorization` (назва «Gemini API key (AE)»; меню середовища → Network secrets; `AE-Simulator:docs/DECISIONS.md` В-407).

- `LENS_PROFILE=1` — профіль з репо (`tools/claude-code/PROFILE.md`) кладе гачок старту. **З 22.10.2026 — і на своєму акаунті** (рішення `ACC-1`, `tools/claude-code/ACCOUNT_MOVE.md`): у полі акаунта тоді лише ядро (6 рядків). <!-- copy-ok: перелік змінних; дім рішення — ACCOUNT_MOVE.md ACC-1 -->
- **Які середовища в роботі** (Konst 24.11.2026): основний акаунт — **PWA_WEB** (усе Lens; репо сесії міняються в одному середовищі, тому окремі середовища на продукт не потрібні) і **Routes** — автономне: свій репо й свій профіль під роботу (Excel-маршрути аптек), без `LENS_PROFILE`; ядро туди підключають лише щоб перейняти практику, читаючи (тимчасова копія або Haiku-розвідка). AE-Simulator, AirLens — не використовуються: відсутність змінних там — не дірка.
- `CLAUDE_CODE_AUTO_COMPACT_WINDOW=450000` — **лише руками в Settings** (з сесії `update_environment` відхиляє: змінна керує сесією; AE S141) — межа автостиснення 450 тис. токенів (типово в хмарі 1 млн); стиснення спрацьовує на 92 % від (межа − 20 тис.) = 395,6 тис. — 92 ставить платформа (`CLAUDE_AUTOCOMPACT_PCT_OVERRIDE`, у змінних середовища його нема); одна на день і ніч; діє з перезапуску процесу Claude Code (AE S141 — уже в тій самій сесії); перевірка — `get_session` → `autocompact_state.threshold`, контекст — `hooks/ctx_watch.py line` (AE S141, В-351; `tools/claude-code/CLAUDE_CODE.md` «Ревізія → `/compact`»).
- Навички ядра (`/night`) ставить не setup script, а диспетчер `hooks/lens-hooks.sh` на старті (`tools/claude-code/skills/`).
- `GH_TOKEN` руками не ставити: доступ до GitHub дає під'єднаний GitHub (п.3б там же).

## 3 · Setup script (поле «Setup script»), v8 (09.12.2026: + рядок версії `~/.claude/lens-setup-version` — Konst «шапка досі v5, втрачаю розуміння, яка версія»; `env_drift.py` звіряє заголовок ≡ рядку ≡ хешу тіла ≡ живому, змінив скрипт — `env_drift.py --stamp vN+1`; v7 09.12.2026: + `zxing-cpp` — QR-пункт `tools/claude-code/xray_selftest.mjs`, Konst «так з підсиленням»; v6 25.11.2026: + Python-Playwright версії образу до старту Claude — Konst: «системне — автоматично», гачок — друга лінія; v5 19.11.2026, AE S157 В-416: + вузькі `permissions.allow` приладам ядра — Auto не відхиляє їх у сесії з одним репо; v4 13.11 — обгортка у файлі, PreCompact пропускає вихід 2; рядки ≤ 200 байт)

```bash
# Lens setup script — версія: рядок `echo … > ~/.claude/lens-setup-version` нижче (аркуш: lens-governance:tools/claude-code/ENVIRONMENT.md §3)
# Гачки Lens (з v5, 19.11.2026, AE S157): 9 подій → обгортка ~/.claude/lens-hooks.sh → диспетчер ядра
# + вузькі правила дозволу приладам ядра (Auto відхиляв скрипти ядра в сесії з одним репо — EquipLens S36, В-416)
# Ядро — серед репо сесії або в /tmp/lens-governance (гачки діють і в сесії лише з продуктом)
pip install -q shellcheck-py 2>/dev/null || true   # shellcheck для сторожа коміту, 22.10.2026
pip install -q zxing-cpp 2>/dev/null || true   # QR-пункт xray_selftest (без нього ⚠, 41/42), 09.12.2026
# Python-Playwright тієї ж версії, що Playwright образу (25.11.2026: «системне — автоматично»; гачки — друга лінія)
PWV=$(python3 -c "import json;print(json.load(open('/opt/node-tools/node_modules/playwright/package.json'))['version'])" 2>/dev/null) && \
  { python3 -c "import importlib.metadata as m,sys;sys.exit(m.version('playwright')!='$PWV')" 2>/dev/null || \
    pip install -q --break-system-packages "playwright==$PWV" || true; }
K=https://github.com/Konst-Andre/lens-governance
[ -d /home/user/lens-governance ] || [ -d /tmp/lens-governance ] || git clone -q --depth 1 $K /tmp/lens-governance || true
mkdir -p ~/.claude
echo 'v8 · 09.12.2026 · #5c4128f1' > ~/.claude/lens-setup-version   # версія для env_drift — щоразу з §3
# Обгортка: збій гачка не блокує Konst (вихід 0), крім PreCompact — його вихід 2 = «стиснення зупинено» (AE S143)
cat > ~/.claude/lens-hooks.sh <<'SH'
f=${LENS_HOOKS_SH:-/home/user/lens-governance/tools/claude-code/hooks/lens-hooks.sh}
[ -f "$f" ] || f=/tmp/lens-governance/tools/claude-code/hooks/lens-hooks.sh
[ -f "$f" ] || exit 0
bash "$f" "$1"; e=$?
[ "$1" = PreCompact ] && exit $e
exit 0
SH
cat > ~/.claude/settings.json <<'JSON'
{"hooks":{
"SessionStart":[{"hooks":[{"type":"command","command":"bash ~/.claude/lens-hooks.sh SessionStart"}]}],
"UserPromptSubmit":[{"hooks":[{"type":"command","command":"bash ~/.claude/lens-hooks.sh UserPromptSubmit"}]}],
"PreToolUse":[{"hooks":[{"type":"command","command":"bash ~/.claude/lens-hooks.sh PreToolUse"}]}],
"PostToolUse":[{"hooks":[{"type":"command","command":"bash ~/.claude/lens-hooks.sh PostToolUse"}]}],
"PostToolUseFailure":[{"hooks":[{"type":"command","command":"bash ~/.claude/lens-hooks.sh PostToolUseFailure"}]}],
"Stop":[{"hooks":[{"type":"command","command":"bash ~/.claude/lens-hooks.sh Stop"}]}],
"SubagentStop":[{"hooks":[{"type":"command","command":"bash ~/.claude/lens-hooks.sh SubagentStop"}]}],
"PreCompact":[{"hooks":[{"type":"command","command":"bash ~/.claude/lens-hooks.sh PreCompact"}]}],
"SessionEnd":[{"hooks":[{"type":"command","command":"bash ~/.claude/lens-hooks.sh SessionEnd"}]}]
},
"permissions":{"allow":[
"Bash(bash tools/env_check.sh)",
"Bash(bash /tmp/lens-governance/tools/claude-code/frame_check.sh *)",
"Bash(python3 /tmp/lens-governance/kernel/Lens_validate.py *)",
"Bash(python3 /tmp/lens-governance/tools/claude-code/doc_health.py *)",
"Bash(python3 /tmp/lens-governance/tools/claude-code/shots_check.py *)",
"Bash(python3 /tmp/lens-governance/tools/claude-code/handoff_check.py *)",
"Bash(python3 /tmp/lens-governance/tools/claude-code/hooks/ctx_watch.py *)"
]}}
JSON
```

## 4 · Інструменти, які ставить setup script

- `shellcheck` — сторож коміту перевіряє ним змінені `.sh` (без нього — лише `bash -n`). Звіряє `env_drift.py`.
- Python-пакет `playwright` версії Playwright образу — з v6 (25.11.2026): до старту Claude, не залежить від гачків. Друга лінія — диспетчер (`tools/claude-code/webkit_ensure.sh`, у фоні щостарту) і гачок старту EquipLens: вони ж ставлять його там, де setup script ще v5 (резервний акаунт).
- `zxingcpp` — Python-модуль (пакет `zxing-cpp`, ~2 МБ, з v7 09.12.2026): розкодовує QR зі знімка в `tools/claude-code/xray_selftest.mjs` — чи код, який малює Рентген, читається. Нема — пункт QR стає ⚠, лічильник 41 < 42 щостарту. У контекст не вантажиться: лише тест його імпортує. `env_drift.py` звіряє і модулі Python.
- **Не тут:** WebKit ставить диспетчер (`tools/claude-code/webkit_ensure.sh`, у фоні щостарту) — версію бере з Playwright образу, діє в кожній сесії й на обох акаунтах (24.11.2026).

## Перевірка після відтворення (перша сесія)

`bash tools/env_check.sh` з кореня ядра → рядки `env:` (`CLOUDFLARE_API_TOKEN=так`) і `профіль: з репо (LENS_PROFILE=1) ✓`; `bash tools/claude-code/hooks/lens-hooks.sh profile-test` → усі рядки ✓, жодного ✗.
