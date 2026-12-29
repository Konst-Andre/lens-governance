#!/usr/bin/env bash
# Аудит інструкцій за класом правки: /doctor prompt-audit моделями, названими явно псевдонімами (завжди найновіша версія).
# Клас 1 — sonnet --effort high · клас 2 — opus і sonnet --effort high · клас 0 — аудиту нема (скрипт не потрібен).
# Прохід «+» на зовнішніх фактах — AUDIT_MODELS=haiku <клас> <файл> (haiku іде з --effort medium; Haiku 5.5 — Claude Code ≥ 2.1.293, code.claude.com/docs/en/model-config, 07.12.2026).
# Мала правка — AUDIT_SINCE=<коміт останнього аудиту файла> <клас> <файл>: аудитор судить лише змінені рядки (і місця видалення) та їхні суперечності з рештою файла; повний прохід — AUDIT_template.md п.4.
# code — sonnet --effort high: прилад, сторож, тест чи код застосунку замість інструкцій (AUDIT_world_prompt.md п. 8; Konst 25.12.2026); разом з AUDIT_SINCE — лише нове.
# AUDIT_EFFORT=medium — інша глибина, коли її назвав Konst (29.12.2026: Sonnet 5.6 medium).
# AUDIT_THIRD=fable — ще прохід ЛИШЕ за явним словом Konst (Fable — за реальні кошти, 04.10.2026).
# Формула (клас, пакет, перед запуском) — lens-governance:tools/claude-code/templates/AUDIT_template.md «Коли і скільки» (AUD-2).
# Аудит на Sol за тими самими правилами (Konst 27.12.2026) — python3 <ядро>/tools/claude-code/xreview.py audit <файл>[:від-до] [--focus "…"]: репо без мережі, тоді світ без репо; звіт — reviews/audit/.
#
# живе доки: інструкції агента перевіряються аудитом Claude Code. Зразок: lens-governance:tools/claude-code/ — копіювати в tools/ репо як є
# (frame_check ядра порівнює копію з зразком: різниця — ⚠).
#
# Запуск:  bash tools/audit_prompts.sh <1|2|code> <файл> [<файл> …]      (шлях — від кореня репо, у якому лежить файл)
# Файл — лише в теці репо: дочірній claude -p не читає /tmp і скретчпад батька (доступ відхилено → аудит порожній; QR CC-9, 11.10.2026).
#          Розділ великого тому — витяг у <репо>/.audit_tmp/, після аудиту теку прибрати (репо ядра публічне; untracked-тека дає ✗ гейта --gov).
# Звіти:   $AUDIT_OUT (за замовчуванням /tmp/audit)/<репо>__<шлях>__<час UTC>.<модель>.txt (+ .json — сирий вивід) + реєстр MANIFEST.tsv — у репо не комітяться;
#          наявний звіт не перезаписується ніколи (S140: CLAUDE.md ядра й продукту раніше писали в один файл).
# Проходи — ПО ЧЕРЗІ (opus першим); перша відповідь з «limit» або помилкою — стоп, решта не запускається.
# Вартість кожного проходу ($, токени, хвилини) — у підсумку → у колонку «проходи» журналу аудиту.
# Аудит нічого не міняє. Синтез робить агент: знахідка обох моделей — висока впевненість; однієї — звірити грепом;
# застосовується лише підтверджене і лише після «так» Konst; рядок — у журнал аудиту репо (шлях — у CLAUDE.md репо).
# Потрібен Claude Code ≥ 2.1.283 (/doctor prompt-audit).
set -u
# dead (💡 Konst 09.12.2026, ядро AUDIT_0712: прохід sonnet помер мовчки — фоновий процес убив перезапуск сесії; .json порожній, .txt нема, ніхто не сказав).
#   Практика (09.12.2026, огляд dev.to quietpulse-social «background worker failures» · rrqueue test-heartbeat.R): пара «старт / фініш» з вікном
#   запасу і доказ результату, а не живий процес. Беремо: старт = .json (створює прохід), фініш = .txt, вікно = timeout 1500 с + 120 с; мертвий
#   лише доки нема пізнішого .txt того ж файла й моделі (перезапуск = закрито). Не беремо: pid-файли й сторожа-демона — процес міг вмерти з контейнером.
#   Кличе env_check (ядра й продукту) на старті: саме перезапуск сесії вбиває фонові проходи. selftest — зуб AP_INJECT=blind.
dead() {
python3 - "${AUDIT_OUT:-/tmp/audit}" "${AP_NOW:-}" <<'PY'
import glob, os, re, sys, time
out, now = sys.argv[1], float(sys.argv[2] or time.time()); GRACE = 1500 + 120
if os.environ.get('AP_INJECT') == 'blind': sys.exit()
key = lambda f: re.sub(r'__\d{8}T\d{6}Z_*\.', '.', os.path.basename(f)).rsplit('.', 1)[0]   # <репо>__<шлях>.<модель>
stamp = lambda f: re.search(r'__(\d{8}T\d{6}Z)', f).group(1) if re.search(r'__(\d{8}T\d{6}Z)', f) else ''
done = {}
for t in glob.glob(os.path.join(out, '*.txt')): done[key(t)] = max(done.get(key(t), ''), stamp(t))
for j in sorted(glob.glob(os.path.join(out, '*.json'))):
    if os.path.exists(j[:-5] + '.txt') or now - os.path.getmtime(j) < GRACE: continue
    if done.get(key(j), '') > stamp(j): continue
    print(f'⚠ аудит: прохід помер мовчки — {os.path.basename(j)[:-5]} (.json без звіту, {int((now - os.path.getmtime(j)) // 60)} хв) → перезапусти той самий прохід; новий звіт закриє рядок')
PY
}
ap_new() {   # тека репо · коміт · файл: у тому коміті файла нема? (зуб AP_INJECT=new)
  [ "${AP_INJECT:-}" != new ] && ! git -C "$1" cat-file -e "$2:$(realpath --relative-to="$(git -C "$1" rev-parse --show-toplevel)" "$3")" 2>/dev/null
}
ap_ask() {   # запит аудитора: клас · повний шлях
  if [ "$1" = code ] && [ "${AP_INJECT:-}" != ask ]; then echo "Аудит коду (п. 8 правил аудитора): $2 — суди лише цей файл (повний шлях); файли, які він читає чи які його кличуть, — контекст."
  else echo "/doctor prompt-audit $2 — аудитуй лише цей файл (повний шлях); інші CLAUDE.md у контексті — не обсяг."; fi
}
ap_selftest() {
  local T; T=$(mktemp -d); local ok=0 n=0 r
  chk() { n=$((n+1)); if [ "$2" = "$3" ]; then ok=$((ok+1)); echo "✓ $1"; else echo "✗ $1 (вийшло: $3)"; fi; }
  : > "$T/r__f.md__20261207T175533Z.sonnet.json"; touch -d '@1000' "$T/r__f.md__20261207T175533Z.sonnet.json"
  r=$(AUDIT_OUT=$T AP_NOW=5000 dead | grep -c 'помер'); chk 'старт без фінішу, старший за вікно → ⚠ помер (зуб AP_INJECT=blind)' 1 "$r"
  r=$(AUDIT_OUT=$T AP_NOW=1500 dead | grep -c 'помер'); chk 'старт без фінішу, молодший за вікно (ще йде) → тиша' 0 "$r"
  : > "$T/r__f.md__20261207T181129Z.sonnet.txt"
  r=$(AUDIT_OUT=$T AP_NOW=5000 dead | grep -c 'помер'); chk 'пізніший звіт того ж файла й моделі → закрито, тиша' 0 "$r"
  : > "$T/r__g.md__20261207T100000Z.opus.json"; touch -d '@1000' "$T/r__g.md__20261207T100000Z.opus.json"; : > "$T/r__g.md__20261207T100000Z.opus.txt"
  r=$(AUDIT_OUT=$T AP_NOW=5000 dead | grep -c 'помер'); chk 'прохід зі звітом → тиша' 0 "$r"
  r=$(AUDIT_OUT=$T/нема AP_NOW=5000 dead | grep -c 'помер'); chk 'теки звітів нема → тиша' 0 "$r"
  r=$(ap_ask code /r/x.py | grep -c 'Аудит коду.*/r/x.py'); chk 'code → запит про код, не /doctor (зуб AP_INJECT=ask)' 1 "$r"
  r=$(ap_ask code /r/x.py | grep -c '/doctor'); chk 'code → рецепту інструкцій у запиті нема' 0 "$r"
  r=$(ap_ask 2 /r/x.md | grep -c '^/doctor prompt-audit /r/x.md'); chk 'клас 1–2 → /doctor prompt-audit' 1 "$r"
  ( cd "$T" && git init -q g && cd g && echo a > a && git add a && git -c user.email=t@t -c user.name=t commit -qm x && echo b > b )
  r=$(ap_new "$T/g" HEAD "$T/g/b" && echo так || echo ні); chk 'AUDIT_SINCE: новий файл, ще не в git → судимо цілком (зуб AP_INJECT=new)' так "$r"
  r=$(ap_new "$T/g" HEAD "$T/g/a" && echo так || echo ні); chk 'AUDIT_SINCE: файл уже був → лише змінене' ні "$r"
  rm -rf "$T"; echo "─── audit_prompts selftest: $ok/$n ───"; [ "$ok" = "$n" ]
}
case "${1:-}" in dead) dead; exit 0;; selftest) ap_selftest; exit $?;; esac
cls="${1:-}"; shift || true
case "$cls" in 1) models="sonnet";;   # Konst 14.12: «потрібен опус — опусом, потрібен сонет — сонетом»; складний предмет — AUDIT_MODELS=opus
  code) models="sonnet"; [ "${AUDIT_WORLD:-1}" != 0 ] || { echo "code — лише зі світом (AUDIT_WORLD=0 правил аудитора не дає)"; exit 2; };;
  2) models="opus sonnet";; *) echo "перший аргумент — клас правки 1 або 2, чи code (клас 0 — без аудиту)"; exit 2;; esac
[ -n "${AUDIT_MODELS:-}" ] && models="$AUDIT_MODELS"   # явний вибір моделей (Konst 25.11, EquipLens S45: «вирішиш сам, яку модель» — ліміти); назвати в чаті до запуску
[ -n "${AUDIT_THIRD:-}" ] && models="$models $AUDIT_THIRD"
[ $# -ge 1 ] || { echo "вкажіть файл(и)"; exit 2; }
for f in "$@"; do [ -f "$f" ] || { echo "нема файла: $f"; exit 2; }; done
OUT="${AUDIT_OUT:-/tmp/audit}"; mkdir -p "$OUT"
# Аудит зі світом і з руками — типовий з 19.10.2026 (AUD-5, A/B AE S94 на AE CLAUDE.md, opus high: старий $1.47 — 0 знахідок, 2 докази, 0 джерел;
# зі світом $1.56 — 4 знахідки (хибних 0), 15 доказів `файл:рядок`, 8 зовнішніх тверджень звірено з документацією). Аудитор: лише читання
# (Read · Grep · Glob · git log/blame/show/ls-files/diff · grep · ls · wc) + WebSearch · WebFetch; решта — тиха відмова (dontAsk); стеля $ на прохід;
# ядро поруч — доступ на читання (--add-dir); правила — lens-governance:tools/claude-code/templates/AUDIT_world_prompt.md. AUDIT_WORLD=0 — старий режим.
# Після проходу — машинна перевірка доказів `файл:рядок` (практика 2026: знахідка з доказом + детермінована перевірка доказу).
world=()
if [ "${AUDIT_WORLD:-1}" != 0 ]; then
  sd="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  wp=$(for c in "$sd/templates" "$sd/../../lens-governance/tools/claude-code/templates" "$PWD/../lens-governance/tools/claude-code/templates" /tmp/lens-governance/tools/claude-code/templates; do
         [ -f "$c/AUDIT_world_prompt.md" ] && { echo "$c/AUDIT_world_prompt.md"; break; }; done)
  if [ -z "$wp" ]; then echo "⚠ правил аудитора (AUDIT_world_prompt.md) не знайдено — ядро не поруч; аудит у старому режимі"
    [ "$cls" = code ] && { echo "code без правил аудитора — стоп"; exit 2; }
  else
    kd="$(cd "$(dirname "$wp")/../../.." && pwd)"
    # --setting-sources "": без наших налаштувань — гачки (профіль, env_check, ui-guard, Stop) аудиторові не потрібні й заважають; вхід (OAuth) не чіпає,
    # на відміну від --bare (лише ANTHROPIC_API_KEY — у контейнері нема). Замір haiku 19.10: запис у кеш на старті 17.9 → 6.9 тис. ток., профілю в контексті нема.
    world=(--setting-sources "" --tools "Read,Grep,Glob,Bash,WebSearch,WebFetch" --permission-mode dontAsk --max-budget-usd "${AUDIT_BUDGET:-4}"
           --allowedTools "Read" "Grep" "Glob" "WebSearch" "WebFetch" "Bash(git log:*)" "Bash(git blame:*)" "Bash(git show:*)" "Bash(git ls-files:*)" "Bash(git diff:*)" "Bash(grep:*)" "Bash(ls:*)" "Bash(wc:*)"
           --append-system-prompt "$(cat "$wp")")
    [ "$kd" != "$(pwd -P)" ] && world+=(--add-dir "$kd")
  fi
fi
total=0; MADE=()
for f in "$@"; do
  # S140 (Konst: «щоб жодна чернетка аудиту не затерла іншу»): ім'я звіту = репо + шлях + час. Раніше — лише шлях: CLAUDE.md ядра і продукту
  # писали в один /tmp/audit/CLAUDE.md.<модель>.txt, повторний прогін затирав попередній. Тепер новий файл щоразу; наявний — не перезаписується.
  repo=$(basename "$(git -C "$(dirname "$(realpath "$f")")" rev-parse --show-toplevel 2>/dev/null || pwd -P)")
  n="${repo}__$(echo "$f" | tr '/' '_')__$(date -u +%Y%m%dT%H%M%SZ)"
  focus=""   # AUDIT_SINCE=<коміт> — лише змінене (слово Konst 07.12.2026 «аудит після аудиту»; практика: судити лише змінені рядки — dev.to «blame-aware code review»; решта файла як контекст — arxiv 2511.07017; 07.12.2026)
  if [ -n "${AUDIT_SINCE:-}" ]; then
    gd="$(dirname "$(realpath "$f")")"
    git -C "$gd" rev-parse -q --verify "$AUDIT_SINCE^{commit}" >/dev/null || { echo "AUDIT_SINCE=$AUDIT_SINCE: такого коміту в репо $f нема — стоп (не «змін нема»)"; exit 2; }
    # «+b,0» — лише видалення: подаємо місце видалення (рядок b), не пропускаємо (аудит 07.12: правка, що лише прибирає правило, давала «змін нема»)
    rng=$(git -C "$gd" diff -U0 "$AUDIT_SINCE" -- "$(realpath "$f")" | sed -n 's/^@@ -[0-9,]* +\([0-9]*\)\(,\([0-9]*\)\)\{0,1\} @@.*/\1 \3/p' | awk '{s=$1; e=($2=="0"?$1:$1+($2==""?1:$2)-1); if(s<1){s=1;e=1}; printf "%s%s", (n++?", ":""), (s==e?s:s"–"e)}')
    # Файла в тому коміті ще не було (новий чи навіть не доданий у git) — судимо цілком: порожній diff тут не «змін нема» (аудит 25.12.2026)
    ap_new "$gd" "$AUDIT_SINCE" "$(realpath "$f")" && rng=цілком
    [ -n "$rng" ] || { echo "AUDIT_SINCE=$AUDIT_SINCE: у $f змін нема — прохід пропущено"; continue; }
    [ "$rng" = цілком ] || focus=" ОБСЯГ — лише рядки $rng (змінені чи місця видалення ПІСЛЯ коміту $AUDIT_SINCE — git diff $AUDIT_SINCE..робоче дерево; сам цей коміт файла міг не торкатись, це не вада обсягу) і їхні суперечності з рештою файла; решта файла — контекст, знахідки поза цими рядками не давати."
  fi
  for m in $models; do
    while [ -e "$OUT/$n.$m.json" ] || [ -e "$OUT/$n.$m.txt" ]; do n="${n}_"; done   # той самий час — суфікс, не перезапис
    eff="--effort high"; [ "$m" = haiku ] && eff="--effort medium"; [ -n "${AUDIT_EFFORT:-}" ] && eff="--effort $AUDIT_EFFORT"   # haiku — medium (Проба №5, MODELS.md: на фактах ≈ high за пів ціни; аудит ядра 07.12.2026 — документи казали medium, скрипт ставив high). sonnet теж high: 06.10 на wsd знайшов ядро знахідок opus за пів ціни; без --effort думав у 7 разів менше
    timeout 1500 claude -p --model "$m" $eff "${world[@]}" --output-format json "$(ap_ask "$cls" "$(realpath "$f")")$focus" > "$OUT/$n.$m.json" 2> "$OUT/$n.$m.err"   # stderr окремо: попередження CLI (06.10: «Ignoring … permissions») ламали JSON
    line=$(python3 - "$OUT/$n.$m.json" "$OUT/$n.$m.txt" <<'PY'
import json, sys
raw = open(sys.argv[1], encoding='utf-8', errors='replace').read()
try:
    d = json.loads(raw)
except ValueError:
    err = open(sys.argv[1][:-5] + '.err', encoding='utf-8', errors='replace').read() if raw.strip() == '' else raw
    open(sys.argv[2], 'w').write(raw); print('ERR не JSON —', err.strip()[-160:].replace('\n', ' ')); sys.exit()
res = d.get('result') or ''
open(sys.argv[2], 'w').write(res)
u = d.get('usage', {}); tok = sum(u.get(k) or 0 for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))
bad = d.get('is_error') or (len(res) < 400 and 'limit' in res.lower())   # коротка відповідь про ліміт ≠ звіт, що згадує «limit»
print(('ERR ' if bad else 'OK ') + f"${d.get('total_cost_usd', 0):.2f} · вхід {tok // 1000} тис. ток · вихід {(u.get('output_tokens') or 0) // 1000} тис. · {(d.get('duration_ms') or 0) // 60000} хв")
PY
)
    echo "$f · $m → $OUT/$n.$m.txt · ${line#* }"
    MADE+=("$OUT/$n.$m.txt")
    # докази: кожне `файл:рядок` у звіті — файл є, рядок існує (детермінована перевірка; пошук роздуває хибні — HALLMARK 2026)
    python3 - "$OUT/$n.$m.txt" "$OUT/$n.$m.json" <<'PY'
import re, sys, os, json, collections
txt = open(sys.argv[1], encoding='utf-8', errors='replace').read()
refs = set(re.findall(r'`([\w./-]+\.\w+):(\d+)(?:[–-]\d+)?`', txt)); bad = []
for f, n in refs:
    p = f if os.path.isfile(f) else next((x for x in (os.path.join(r, f) for r in ('.', '..')) if os.path.isfile(x)), None)
    if not p:   # коротке ім'я без теки — шукаємо серед файлів репо і сусідніх репо (ядро поруч; лише однозначне). AE S129: рецепт ядра з аудиту AE рахувався «зламаним»
        c = [x for d in ['.'] + sorted(x for x in (os.path.join('..', y) for y in os.listdir('..')) if os.path.isdir(os.path.join(x, '.git')) and os.path.realpath(x) != os.path.realpath('.'))
             for x in (os.path.join(d, y) if d != '.' else y for y in os.popen(f'git -C "{d}" ls-files').read().split('\n') if y)
             if x == f or x.endswith('/' + f)]; p = c[0] if len(c) == 1 else None
    if not p or int(n) > sum(1 for _ in open(p, encoding='utf-8', errors='replace')): bad.append(f'{f}:{n}')
try:
    d = json.load(open(sys.argv[2], encoding='utf-8')); den = collections.Counter(x['tool_name'] for x in d.get('permission_denials') or [])
except Exception:
    den = {}
print(f'   докази: посилань `файл:рядок` {len(refs)}, зламаних {len(bad)}' + (' — ' + ' · '.join(sorted(bad)[:6]) if bad else '') +
      f' · вебадрес {len(set(re.findall(r"https?://[^\s)`|>]+", txt)))} · відмов інструментів {sum(den.values())}' + (f' ({dict(den)})' if den else ''))
PY
    # S124 (AE): обсяг — той файл? Haiku раз узяла CLAUDE.md ядра замість продукту (два CLAUDE.md у контексті) → повний шлях у запиті вище й звірка рядка «Scope» звіту
    python3 - "$OUT/$n.$m.txt" "$(realpath "$f")" "$f" <<'PY'
import re, sys
txt = open(sys.argv[1], encoding='utf-8', errors='replace').read(); full, rel = sys.argv[2], sys.argv[3]
m = re.search(r'(?im)^[\s>*#|-]*\**\s*(scope|обсяг)\b\**\s*[:—-].*$', txt)   # лише рядок-мітка «Scope:» / «Обсяг:» на початку (S124: слово «scope» у таблиці давало хибне ✗)
L = m.group(0) if m else ''; base = rel.split('/')[-1]; repo = full.split('/')[-len(rel.split('/')) - 1]
other = [d for d in re.findall(r'([\w.-]+)/' + re.escape(base), L) if d not in (repo, rel.split('/')[-2] if '/' in rel else repo)]
if m and full not in L and (other or (rel not in L and base not in L)):
    print(f'   ✗ обсяг: рядок «Scope» називає інший файл, ніж {rel} ({repo}) — звіт не про той файл: «{L.strip()[:160]}»')
elif not m: print('   ⓘ обсяг: рядка «Scope» у звіті нема — звірити очима')
PY
    c=$(echo "$line" | grep -oE '\$[0-9.]+' | tr -d '$'); total=$(python3 -c "print(round($total + ${c:-0}, 2))")
    case "$line" in ERR*) echo "СТОП: помилка або ліміт — решту проходів не запущено (сумарно \$$total)"; exit 1;; esac
  done
done
# реєстр пакета (S140): кожен звіт — рядком у $OUT/MANIFEST.tsv; кінець — перелік цього запуску (порожній звіт — ✗)
for x in "${MADE[@]:-}"; do [ -n "$x" ] || continue; s=$(wc -c < "$x" 2>/dev/null || echo 0)
  printf '%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$x" "$s" >> "$OUT/MANIFEST.tsv"; [ "$s" -gt 200 ] && echo "  ✓ $x ($s Б)" || echo "  ✗ $x — порожній або нема"; done
echo "сумарно: \$$total (еквівалент API; на підписці — частка квоти)"
