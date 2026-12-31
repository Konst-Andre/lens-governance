#!/bin/bash
# живе доки: UI-кроки (HTML/CSS) робить агент Claude Code. Дім — lens-governance:tools/claude-code/hooks/ (HOOK-1); копій у репо продуктів не тримати — гачки діють з ядра через setup script v3 (стара копія QR дублювала ядро старою логікою, прибрано CC-9).
# Гачок «UI без кукбука — не пиши»: правило «перед UI — індекс кукбука» тримає програма, не пам'ять моделі
# (урок QR-Lens CC-2, 08.10.2026: сторінку звіту зробили без кукбука → «дешево»).
#   mark  — PostToolUse (Read|Bash|Grep|WebSearch|WebFetch): відкрито том кукбуку (AE S95; сам індекс — ні, RECIPE-1) → позначка «кукбук»; WebSearch/WebFetch → позначка «пошук ззовні»
#   check — PreToolUse (Write|Edit|Bash), по черзі: (1) крок — код без пошуку ззовні з останнього коміту → deny (нижче «Крок»);
#     (2) теми — код теми без пошуку саме про неї → deny (нижче «Теми»); (3) UI — запис .html/.css (Write/Edit або Bash із записом) без обох позначок сесії → deny з причиною, що саме бракує;
#     (4) примірка — обидві позначки є, але в shots/README.md репо (lens/shots чи docs/shots) рядок «обрано» / «у роботі», якого не відкривали в сесії → deny
#   (пошук ззовні — з 10.10.2026, слово Konst: правило профілю «ПІДСИЛЕННЯ ІНТЕРНЕТОМ» модель пропускала)
# Позначки (3) — раз на сесію; позначку (1) скидає кожен коміт. Формат — code.claude.com/docs/en/hooks (08.10.2026).
mode="$1"
# Теми (QR CC-8, 11.10.2026, пропуск Konst: лічильник відвідувань зробили без розвідки — «пошук ззовні» відкривався раз на сесію, і перший пошук
# покривав усе до кінця): код, що торкається теми нижче, вимагає рецепт (де він є) і пошук ззовні саме про цю тему в цій сесії — «тема → рецепт → інтернет → план».
#   Запити пошуку пишуться в /tmp/lens-ui-<сесія>-q (mark); check шукає в них слова теми. Мапа тем — TOPICS нижче; нова тема — рядок + випадок у selftest.
# Крок (QR CC-8, 11.10.2026, слово Konst: «звірка з інтернетом — загальне правило, не лише UI»): крок = від коміту до коміту. Перший запис коду в кроці
#   вимагає пошук ззовні з останнього коміту (позначка -step; git commit її скидає). Дрібний оборотний крок (опечатка, одна константа) —
#   `bash ui-guard.sh skip "<чому крок не вирішує форму, ≥ 20 знаків>"` (сесія — CLAUDE_CODE_SESSION_ID): знімає вимогу пошуку кроку (1) і кукбуку / пошуку для запису UI (3); теми (2) і примірку (4) — ні. Причина — у /tmp/lens-ui-<сесія>-skips (читає людина; автоматичного журналу нема).
if [ "$mode" = skip ]; then
  why="${2:-}"; sid="$(printf '%s' "${CLAUDE_CODE_SESSION_ID:-nosession}" | tr -cd 'A-Za-z0-9_-')"
  [ "${#why}" -ge 20 ] || { echo "✗ причина ≥ 20 знаків: чому цей крок не вирішує форму"; exit 1; }
  printf '%s\t%s\n' "$(date -u +%FT%TZ)" "$why" >> "/tmp/lens-ui-$sid-skips"; printf 'skip: %s\n' "$why" > "/tmp/lens-ui-$sid-step"
  echo "✓ крок без пошуку — причину записано (/tmp/lens-ui-$sid-skips)"; exit 0
fi
if [ "$mode" = selftest ]; then
  # зуби не залежать від теки запуску (AE S103: з кореня AE «обрані примірки» docs/shots давали 2 хибні ✗ — і на старій версії теж)
  case "$0" in /*) ;; *) exec bash "$(pwd)/$0" selftest;; esac; cd /   # не /tmp: там відносна ціль — «робочий файл»
  ok=0; n=0; S="selftest$$"; Q="/tmp/lens-ui-$S-q"; rm -f "$Q" "/tmp/lens-ui-$S" "/tmp/lens-ui-$S-web"; touch "/tmp/lens-ui-$S" "/tmp/lens-ui-$S-web" "/tmp/lens-ui-$S-step"   # теми перевіряються в кроці, де звірка вже була
  t() { n=$((n+1)); got=$(python3 -c 'import json,sys; print(json.dumps({"session_id":sys.argv[1],"tool_name":"Write","tool_input":{"file_path":sys.argv[2],"content":sys.argv[3]}}))' "$S" "$2" "$3" | bash "$0" check | grep -c '"deny"'); [ "$got" = "$1" ] && ok=$((ok+1)) || echo "✗ $4 → $got, очікував $1"; }
  t 1 admin/worker.js "self.registration.showNotification(t)" "пуш без пошуку про пуш → стоп"
  echo "пуш iOS Safari" >> "$Q"
  t 0 admin/worker.js "self.registration.showNotification(t)" "пуш після пошуку про пуш → тиша"
  t 1 tools/site.html "navigator.sendBeacon('/hit')" "лічильник, а пошук був лише про пуш → стоп"
  echo "аналітика сайту iphone" >> "$Q"
  t 0 tools/site.html "navigator.sendBeacon('/hit')" "лічильник після пошуку «аналітика» (назва теми кирилицею) → тиша"
  t 0 lens/PLAN.md "navigator.sendBeacon('/hit')" "документ (не код) → тиша"
  t 0 tools/claude-code/hooks/x.sh "showNotification sendBeacon" "файли гачків (мапа тем у тексті) → тиша"
  rm -f "/tmp/lens-ui-$S-step"
  t 1 tools/qr_build.py "x = 1" "крок без пошуку з останнього коміту → стоп"
  echo "{\"session_id\":\"$S\",\"tool_name\":\"WebSearch\",\"tool_input\":{\"query\":\"python openpyxl read merged cells\"}}" | bash "$0" mark
  t 0 tools/qr_build.py "x = 1" "після пошуку в цьому кроці → тиша"
  G="/tmp/lens-ui-$S-git"; rm -rf "$G"; mkdir -p "$G" && git -C "$G" init -q && touch "$G/a" && git -C "$G" add a && GIT_COMMITTER_DATE="2020-01-01T00:00:00" git -C "$G" -c user.email=t@t -c user.name=t commit -qm old
  echo "{\"session_id\":\"$S\",\"cwd\":\"$G\",\"tool_name\":\"Bash\",\"tool_input\":{\"command\":\"python3 t.py  # рядок тесту: git add -A && git commit -m x\"}}" | bash "$0" mark
  t 0 tools/qr_build.py "x = 2" "текст «git … commit» без свіжого коміту (тест, причина skip) крок не скидає → тиша"
  touch "$G/b" && git -C "$G" add b && git -C "$G" -c user.email=t@t -c user.name=t commit -qm new
  echo "{\"session_id\":\"$S\",\"cwd\":\"/\",\"tool_name\":\"Bash\",\"tool_input\":{\"command\":\"cd $G && git commit -m x\"}}" | bash "$0" mark
  t 1 tools/qr_build.py "x = 2" "справжній свіжий коміт (cd у репо) скинув крок → знову стоп"
  rm -rf "$G"
  CLAUDE_CODE_SESSION_ID="$S" bash "$0" skip "опечатка в рядку, форма не змінюється" >/dev/null
  t 0 tools/qr_build.py "x = 2" "пропуск із причиною → тиша"
  rm -f "/tmp/lens-ui-$S-step"
  tb() { n=$((n+1)); got=$(python3 -c 'import json,sys; print(json.dumps({"session_id":sys.argv[1],"tool_name":"Bash","tool_input":{"command":sys.argv[2]}}))' "$S" "$2" | bash "$0" check | grep -c '"deny"'); [ "$got" = "$1" ] && ok=$((ok+1)) || echo "✗ $3 → $got, очікував $1"; }
  tb 0 "python3 - <<X
p='lens/QR_Lens_CHERGA.md'; open(p,'w').write(t)
X
python3 kernel/Lens_validate.py --product ." "правка .md через python (гейт .py лише запускається) → тиша"
  tb 1 "python3 - <<X
p='tools/qr_build.py'; open(p,'w').write(t)
X" "правка .py через python без пошуку → стоп"
  t 0 /tmp/claude-0/x/scratchpad/probe.mjs "x = 1" "робочий файл у /tmp → тиша"
  S0=$S; S="${S}-clean"   # чиста сесія: без позначок «кукбук»/«пошук», інакше UI-перевірка мовчить за будь-якої логіки (зуби: на старій — ✗)
  tb 0 "python3 -c \"import json; d=json.load(open('/root/.claude/settings.json'))\"; grep -c ':root' site/index.html" "читання .html поруч з open() іншого файлу → тиша (хибне S90 AE)"
  tb 0 "cat > notes.md <<X
мітка APP_BUILD у site/index.html
X" "запис .md, що лише згадує .html → тиша (хибне S90 AE)"
  tb 1 "python3 - <<X
p='site/index.html'; open(p,'w').write(t)
X" "запис .html через python без кукбука й пошуку → стоп"
  tb 1 "echo '<b>x</b>' > site/index.html" "запис .html перенаправленням у чистій сесії → стоп"
  # AE S103: скрипт заміру в scratchpad — відносна ціль після cd /tmp, тіло heredoc (cat) з «> \$OUT/x.log», cp і .html у різних рядках → тиша
  tb 0 "cd /tmp/claude-0/x/scratchpad/speed && cat > before.sh <<'EOF'
t a node tools/a.js > \"\$OUT/a.log\" 2>&1
cp -r site \$OUT/sitecopy
t b python3 /tmp/Lens_validate.py --html site/index.html
echo DONE >> \$OUT/times.tsv
EOF
chmod +x before.sh" "скрипт заміру в /tmp: cd + heredoc cat + cp і .html у різних рядках → тиша (хибне ×3 AE S103)"
  tb 1 "cd site && cat > index.html <<X
<b>x</b>
X" "cd у репо + heredoc cat у .html → стоп (зуби S103)"
  tb 1 "cp /tmp/x/new.html site/index.html" "cp нового .html у репо → стоп (зуби S103)"
  # AE S104: копія сайту в scratchpad через змінну — «SP=/tmp/…; cd \$SP/site_fix && python3 - <<EOF p='index.html'» → тиша; змінна на теку репо → стоп
  tb 0 "SP=/tmp/claude-0/x/scratchpad; rm -rf \$SP/site_fix && cp -r /home/u/AE/site \$SP/site_fix && cd \$SP/site_fix && python3 - <<'EOF'
p='index.html'; s=open(p,encoding='utf-8').read()
open(p,'w',encoding='utf-8').write(s)
EOF" "копія сайту в /tmp через змінну теки → тиша (хибне AE S104)"
  tb 1 "D=site; cd \$D && echo '<b>x</b>' > index.html" "змінна на теку репо + запис .html → стоп (зуби S104)"
  tb 0 "cp site/index.html /tmp/x/old.html" "cp .html з репо в /tmp (база для порівняння) → тиша (S103)"
  touch "/tmp/lens-ui-$S-web" "/tmp/lens-ui-$S-step"
  tb 1 "echo '<b>x</b>' > site/index.html" "пошук є, кукбука нема → стоп"
  echo "{\"session_id\":\"$S\",\"tool_name\":\"Bash\",\"tool_input\":{\"command\":\"grep -n щит kernel/cookbook/Lens_cookbook_INDEX.md\"}}" | bash "$0" mark
  tb 1 "echo '<b>x</b>' > site/index.html" "лише індекс, рецепта не відкрито → стоп (RECIPE-1 крок 2)"
  # mk <команда> <вивід-команда>: справжній вивід іде в tool_response — судимо текст рецепта, не назву файла (svitlo-uz S6)
  CB="$(cd "$(dirname "$0")/../../.." && pwd)/kernel/cookbook"
  mk() { rm -f "/tmp/lens-ui-$S"; bash -c "$2" 2>/dev/null | python3 -c 'import json,sys; print(json.dumps({"session_id":sys.argv[1],"tool_name":"Bash","tool_input":{"command":sys.argv[2]},"tool_response":{"stdout":sys.stdin.read()}}))' "$S" "$1" | bash "$0" mark; }
  A18="sed -n '/^## A18\\./,/^## A19\\./p' $CB/Lens_iOS_cookbook_2_navigation.md"
  mk "$A18" "$A18"
  tb 0 "echo '<b>x</b>' > site/index.html" "рецепт прочитано за назвою тома → тиша (дубль AE S95)"
  mk "f=\$(grep -l A18 kernel/cookbook/Lens*.md); sed -n 1,9p \"\$f\"" "$A18"
  tb 0 "echo '<b>x</b>' > site/index.html" "рецепт прочитано маскою чи змінною → тиша (хибне svitlo-uz S6)"
  mk "show(){ awk '/^#+ /{p=0} p' kernel/cookbook/Lens_iOS_cookbook_2_navigation.md; }; show" "$A18"
  tb 0 "echo '<b>x</b>' > site/index.html" "рецепт прочитано функцією оболонки → тиша (хибне svitlo-uz S23)"
  mk "git add kernel/cookbook/Lens_iOS_cookbook_2_navigation.md" "true"
  tb 1 "echo '<b>x</b>' > site/index.html" "том лише названо (git add) → стоп (зуби S6)"
  mk "grep -h '^## ' kernel/cookbook/Lens*cookbook_[1-5]*.md" "grep -h '^## ' $CB/Lens*cookbook_[1-5]*.md"
  tb 1 "echo '<b>x</b>' > site/index.html" "самі заголовки рецептів → стоп (зуби S6)"
  mk "grep -n Safari kernel/cookbook/Lens_iOS_cookbook_*.md" "grep -n Safari $CB/Lens_iOS_cookbook_*.md"
  tb 1 "echo '<b>x</b>' > site/index.html" "греп слова по томах → стоп (проба Sonnet)"
  mk "cat docs/index.html" "$A18"
  tb 1 "echo '<b>x</b>' > site/index.html" "той самий код у файлі продукту → стоп (проба Sonnet)"
  mk "cat kernel/cookbook/Lens_iOS_cookbook_1_platform.md" "cat $CB/Lens_iOS_cookbook_1_platform.md | tail -c +2000 | sed 1,9d | (printf '%2000s\n' x; cat)"
  tb 1 "echo '<b>x</b>' > site/index.html" "том цілком: агент бачить лише початок → стоп"
  mk "sed -n 540,570p kernel/cookbook/Lens_iOS_cookbook_1_platform.md | cut -c1-80" "sed -n 540,570p $CB/Lens_iOS_cookbook_1_platform.md | cut -c1-80"
  tb 0 "echo '<b>x</b>' > site/index.html" "середина рецепта, рядки обрізано → тиша (проба Sonnet)"
  rm -f "/tmp/lens-ui-$S"; bash -c "$A18" | python3 -c 'import json,sys; print(json.dumps({"session_id":sys.argv[1],"agent_id":"a1","tool_name":"Bash","tool_input":{"command":"sed -n 1,9p cookbook/x"},"tool_response":{"stdout":sys.stdin.read()}}))' "$S" | bash "$0" mark
  tb 1 "echo '<b>x</b>' > site/index.html" "рецепт прочитав субагент, не я → стоп (проба Sonnet)"; rm -f "/tmp/lens-ui-$S-agent-a1"
  mk "head -16 kernel/cookbook/Lens_iOS_cookbook_2_navigation.md" "head -16 $CB/Lens_iOS_cookbook_2_navigation.md"
  tb 1 "echo '<b>x</b>' > site/index.html" "вступ тому, рецепта ще нема → стоп (Sol №1)"
  mk "sed -n 80,109p kernel/cookbook/Lens_cookbook_delta_running.md" "sed -n 80,109p $CB/Lens_cookbook_delta_running.md"
  tb 0 "echo '<b>x</b>' > site/index.html" "рецепт із лотка → тиша (Sol №3)"
  rd() { rm -f "/tmp/lens-ui-$S"; bash -c "$A18" | python3 -c 'import json,sys; t=sys.stdin.read(); g=sys.argv[2]=="Grep"; print(json.dumps({"session_id":sys.argv[1],"tool_name":sys.argv[2],"tool_input":{"path":"cookbook/x","-A":20} if g else {"file_path":"cookbook/x"},"tool_response":{"content":t} if g else {"file":{"content":t}}}))' "$S" "$1" | bash "$0" mark; }
  rd Read; tb 0 "echo '<b>x</b>' > site/index.html" "рецепт прочитано через Read → тиша (Sol №10)"
  rd Grep; tb 0 "echo '<b>x</b>' > site/index.html" "рецепт прочитано через Grep з контекстом → тиша (Sol №10)"
  mk "cat kernel/cookbook/Lens_cookbook_INDEX.md" "cat $CB/Lens_cookbook_INDEX.md"
  tb 1 "echo '<b>x</b>' > site/index.html" "увесь індекс прочитано, рецепта ні → стоп (зуби S6)"
  rm -f "/tmp/lens-ui-$S"
  tb 1 "python3 -c \"from pathlib import Path; t = Path('site/index.html'); t.write_text('x')\"" "запис через змінну Path → стоп (Sol №8)"
  tb 0 "cp site/style.css style.bak" "копія .css в інший файл → тиша (Sol №9)"
  mk "$A18" "$A18"; rm -f "/tmp/lens-ui-$S-step"
  tb 1 "echo 'a{}' > site/style.css" ".css на новому кроці без пошуку → стоп (Sol №6)"
  echo "{\"session_id\":\"$S\",\"tool_name\":\"WebSearch\",\"tool_input\":{\"query\":\"q\"},\"tool_response\":{\"results\":[]}}" | bash "$0" mark
  tb 1 "echo 'a{}' > site/style.css" "пошук без жодного джерела → стоп (Sol №5)"
  rm -f "/tmp/lens-ui-$S" "/tmp/lens-ui-$S-web" "/tmp/lens-ui-$S-step"
  tb 0 "python3 - <<X
repo=open('worker/ae-proxy.js',encoding='utf-8').read()
X" "читання .js через open() без режиму запису → тиша (хибне S90 AE, правило «крок»)"
  tb 1 "python3 - <<X
open('tools/qr_build.py','w').write(t)
X" "open(…, 'w') у .py без пошуку → стоп"
  # крок субагента — свій: пошук субагента переживає коміт головної сесії, а його власний коміт крок закриває
  ag() { n=$((n+1)); got=$(printf '%s' "$2" | python3 -c "import json,sys; print(json.dumps({'session_id':'$S','agent_id':'$3','tool_name':'Bash','tool_input':{'command':sys.stdin.read()}}))" | bash "$0" check | grep -c '"deny"'); if [ "$got" = "$1" ]; then ok=$((ok+1)); else echo "✗ $4"; fi; }
  S="${S0}-ag"; rm -f /tmp/lens-ui-$S*; GR="/tmp/lens-ui-$S-git"; mkdir -p "$GR"; git -C "$GR" init -q; git -C "$GR" -c user.name=t -c user.email=t@t commit -q --allow-empty -m x
  cm() { echo "{\"session_id\":\"$S\",$1\"tool_name\":\"Bash\",\"tool_input\":{\"command\":\"cd $GR && git commit -m x\"}}" | bash "$0" mark; }
  echo "{\"session_id\":\"$S\",\"agent_id\":\"a1\",\"tool_name\":\"WebSearch\",\"tool_input\":{\"query\":\"q\"}}" | bash "$0" mark; touch "/tmp/lens-ui-$S-step"
  cm ""; ag 0 "echo x > tools/x.py" a1 "коміт головної сесії не стирає кроку субагента"
  tb 1 "echo x > tools/x.py" "головна сесія після свого коміту — новий крок, стоп"
  cm "\"agent_id\":\"a1\","; ag 1 "echo x > tools/x.py" a1 "коміт субагента закриває його крок → стоп"
  touch "/tmp/lens-ui-$S-step"; ag 0 "echo x > tools/x.py" a2 "пошук головної сесії годиться й субагентові"
  cm ""; ag 0 "echo x > tools/x.py" a2 "…і переживає її коміт"
  rm -rf /tmp/lens-ui-$S*
  S=$S0
  R="/tmp/lens-ui-$S-repo"; rm -rf "$R"; mkdir -p "$R/lens/shots" && git -C "$R" init -q
  printf '| id | стан | що | в | вибір | куди | дата |\n|---|---|---|---|---|---|---|\n| `QRL-1_x` | обрано | x | x | x | x | 11.10.2026 |\n' > "$R/lens/shots/README.md"
  touch "/tmp/lens-ui-$S-step"
  echo "ui css pattern" >> "$Q"
  t 1 "$R/site.html" "<b>x</b>" "UI-код, у репо обрана примірка, README не відкривали → стоп"
  echo "{\"session_id\":\"$S\",\"tool_name\":\"Read\",\"tool_input\":{\"file_path\":\"$R/lens/shots/README.md\"}}" | bash "$0" mark
  t 0 "$R/site.html" "<b>x</b>" "README примірок відкрито → тиша"
  rm -rf "$R" "/tmp/lens-ui-$S-shots"
  rm -f "/tmp/lens-ui-$S-step" "/tmp/lens-ui-$S-skips" "/tmp/lens-ui-$S-shots"
  S="${S0}-skip"; rm -f /tmp/lens-ui-$S*
  tb 1 "echo '<b>x</b>' > site/index.html" "AE S129: без кукбука й без skip → стоп (зуби)"
  CLAUDE_CODE_SESSION_ID="$S" bash "$0" skip "правка лише тексту промпту в <script>, форма не змінюється" >/dev/null
  tb 0 "echo '<b>x</b>' > site/index.html" "AE S129: skip «крок не вирішує форму» знімає і вимогу кукбука → тиша (хибне AE S101)"
  rm -f /tmp/lens-ui-$S*; S=$S0
  rm -f "$Q" "/tmp/lens-ui-$S" "/tmp/lens-ui-$S-web"; echo "ui-guard selftest: $ok/$n"; [ "$ok" = "$n" ]; exit
fi
python3 -c '
import json, sys, re, os
mode = sys.argv[1]
d = json.load(sys.stdin)
sid = re.sub(r"[^A-Za-z0-9_-]", "", str(d.get("session_id") or "nosession"))
mark = f"/tmp/lens-ui-{sid}"
recipe = mark + ("-agent-" + re.sub(r"[^A-Za-z0-9_-]", "", str(d["agent_id"])) if d.get("agent_id") else "")   # субагент має той самий session_id, але свій контекст: його читання — не моє
ti = d.get("tool_input") or {}
tool = d.get("tool_name", "")
# Крок субагента — свій (Світло УЗ S28, 31.12.2026: три субагенти шукали, а коміт головної сесії стирав спільну позначку → стоп удруге на тому самому кроці).
#   Спільна позначка головної сесії годиться й субагентові, та він її собі копіює; його коміт знімає лише його крок. Зуб: UIG_INJECT=shared
step, own = mark + "-step", recipe + "-step"
if os.environ.get("UIG_INJECT") == "shared": own = step
def stepped():
    if own == step: return os.path.exists(step)
    if os.path.exists(own): return True
    sp = own + "-spent"
    if os.path.exists(step) and not (os.path.exists(sp) and os.path.getmtime(sp) >= os.path.getmtime(step)):
        open(own, "w", encoding="utf-8").write(open(step, encoding="utf-8").read()); return True
    return False
raw = json.dumps(ti, ensure_ascii=False)
web = mark + "-web"   # пошук практики ззовні (профіль ЦИКЛ п.4; слово Konst 10.10: правило, що не виконується, — програмою)
DEVNULL = r"\d?>>?&?\s*/dev/null|\d>&\d"   # 2>/dev/null, >/dev/null, 2>&1 — не запис (хибна відмова на «grep … 2>/dev/null», аудит 09.10)
TG = r"(?:\bp\s*=\s*|open\(\s*(?=[\x27\x22][^\x27\x22]+[\x27\x22]\s*,\s*(?:mode\s*=\s*)?[\x27\x22][wax])|Path\(\s*(?=[\x27\x22][^\x27\x22]+[\x27\x22]\s*\)\s*\.write)|>\s*|\btee\s+(?:-a\s+)?|sed\s+-i\S*\s+(?:\x27[^\x27]*\x27|\x22[^\x22]*\x22)\s+)[\x27\x22]?([\w./~-]+\.[A-Za-z]+)"
def segs(cmd):
    # Команда Bash → сегменти (рядок · && · || · ;) з текою, куди вказує попередній `cd` (AE S103, 24.10.2026, хибне ×3 на скрипт заміру в scratchpad:
    #   «cd /tmp/…/scratchpad && cat > before.sh <<EOF» — before.sh вважався файлом репо, а рядки тіла — записами shell).
    # Тіло heredoc для cat / tee — ВМІСТ файлу, не команди: пропускаємо. Тіло для інтерпретатора (python3 - <<X) — код, лишається (його записи справжні).
    out, lines, i = [], cmd.split("\n"), 0   # out: (рядок, тіло heredoc інтерпретатора?) — там «p=\x27…\x27» це код, не змінна shell
    while i < len(lines):
        ln = lines[i]; out.append((ln, False)); m = re.search(r"<<-?\s*[\x27\x22]?(\w+)[\x27\x22]?", ln); i += 1
        if m and re.search(r"\b(cat|tee)\b", ln):
            while i < len(lines) and lines[i].strip() != m.group(1): i += 1
            i += 1
        elif m:
            while i < len(lines) and lines[i].strip() != m.group(1): out.append((lines[i], True)); i += 1
    # Змінні shell, задані в тій самій команді (NAME=значення), розкриваються в cd і в цілях запису (AE S104, 24.10.2026, хибне: «SP=/tmp/…/scratchpad; cd $SP/site_fix &&
    #   python3 - <<EOF p=\x27index.html\x27» — тека копії в scratchpad, а гачок бачив «$SP/site_fix» як відносну теку репо).
    cur, res, env = d.get("cwd") or os.getcwd(), [], {}
    xv = lambda t: re.sub(r"\$\{?([A-Za-z_]\w*)\}?", lambda m: env.get(m.group(1), m.group(0)), t)
    for s, body in ((x, b) for ln, b in out for x in re.split(r"&&|\|\||;", ln)):
        a = not body and re.match(r"\s*(?:export\s+)?([A-Za-z_]\w*)=([\x27\x22]?)([^\s\x27\x22;&|]*)\2\s*$", s)
        if a: env[a.group(1)] = xv(a.group(3)); continue
        s = xv(s); m = not body and re.match(r"\s*cd\s+([^\s;&|]+)\s*$", s)
        if m:
            p = os.path.expanduser(m.group(1).strip("\"\x27")); cur = os.path.normpath(p if os.path.isabs(p) else os.path.join(cur, p)); continue
        res.append((re.sub(DEVNULL, "", s), cur))
    return res
def byvar(cmd):   # шлях у змінній: t = Path(\x27a.html\x27); t.write_text(…) · f = \x27a.html\x27; open(f, \x27w\x27) (Sol №8)
    return [(x, cur) for g, cur in segs(cmd) for v, x in re.findall(r"\b(\w+)\s*=\s*(?:[\w.]*Path\(\s*)?[\x27\x22]([^\x27\x22\n]+\.\w+)[\x27\x22]", g)
            if re.search(r"\b" + v + r"\.write_(?:text|bytes)\(|\bopen\(\s*" + v + r"\s*,\s*(?:mode\s*=\s*)?[\x27\x22][wax]", cmd)]
def absp(x, cur): x = os.path.expanduser(x); return os.path.normpath(x if os.path.isabs(x) else os.path.join(cur, x))
def tmp(x, cur): return absp(x, cur).startswith("/tmp/")   # робочі файли (scratchpad теж під /tmp) — не код репо
def reads(cmd):   # чи є в команді читач файла: grep без контексту, git, ls, wc показують уламки, не рецепт (проба Sonnet 24.12: 20 грепів з 20 відкривали ворота)
    for seg in re.split(r"&&|\|\||;|\n", cmd):
        w = re.sub(r"^\s*(?:(?:do|then|else|time|[({]|\w+\s*\(\)\s*\{)\s+|[A-Za-z_]\w*=(?:\x22[^\x22]*\x22|\x27[^\x27]*\x27|[^\s\x22\x27$]*)\s+)*", "", seg).split("|")[0]
        if re.match(r"(?:cat|sed|awk|head|tail|nl|bat|less|cut|fold|python3?|node|perl)\b", w): return True
        if re.match(r"(?:grep|egrep|rg)\b", w) and re.search(r"\s-[a-zA-Z]*[ABC]\s*\d|--context|--after|--before", w): return True
    return False
def recipe_read(resp):
    def texts(x):
        if isinstance(x, str): yield x
        elif isinstance(x, dict):
            for k, v in x.items():
                if k in ("stdout", "content", "text", "file", "output"): yield from texts(v)   # лише те, що бачить агент, не службові поля
        elif isinstance(x, list):
            for v in x: yield from texts(v)
    if "cookbook" not in raw: return False   # HTML продукту має той самий код, що й рецепт, — це не читання рецепта
    if tool == "Bash" and not reads(str(ti.get("command", ""))): return False
    if tool == "Grep" and not any(ti.get(k) for k in ("-A", "-B", "-C", "context")): return False
    out = "\n".join(texts(resp))
    if tool == "Bash" and (len(out) > 30000 or isinstance(resp, dict) and resp.get("persistedOutputPath")): out = out[:2000]   # завеликий вивід агент бачить лише коротким початком
    import glob
    cb = os.path.join(sys.argv[2], "kernel/cookbook/")
    for f in glob.glob(cb + "*cookbook_[1-9]_*.md") + glob.glob(cb + "*cookbook_delta_running.md"):
        text = open(f, encoding="utf-8").read(); one = r"(?m)^(?=##+ (?:[ABT]|К-)\d)"
        text = "".join(re.split(one, text)[1:])   # вступ тому до першого рецепта — не рецепт (Sol №1)
        # 40 знаків, а не 60: `cut -c1-80` ріже байти, і кирилиці лишається близько 40
        body = [l.strip()[:40] for l in text.split("\n") if len(l.strip()) >= 40 and not l.startswith("#")]
        hits = [i for i, l in enumerate(body) if l in out]
        if any(hits[k + 2] - hits[k] == 2 for k in range(len(hits) - 2)): return True
        for sec in re.split(one, text):   # короткий рецепт: заголовок і його рядки разом, або все тіло без заголовка (Sol №2)
            ls = [l.strip() for l in sec.split("\n")[1:] if len(l.strip()) >= 12 and not l.startswith("#")]
            n = sum(l[:40] in out for l in ls)
            if ls and (sec.split("\n")[0].strip()[:40] in out and n >= min(3, len(ls)) or n == len(ls) and sum(map(len, ls)) >= 120): return True
    return False
if mode == "mark":
    # «кукбук» — індекс АБО сам том (AE S95: том A117 прочитано цілком, а гачок бачив лише індекс → дубль-стоп; рецепт — у томі, індекс — лише маршрут)
    # RECIPE-1 крок 2 (Konst 22.12.2026: нагадування «раз на сесію… дуже дивно»): індекс — маршрут, не рецепт; рахується лише ТОМ. Позначку знімає стиснення контексту (postcompact_check.py): рецепта в контексті вже нема.
    # Доказ — ТЕКСТ рецепта у виводі, не назва файла в команді (svitlo-uz S6 24.12, питання Konst «чи не залишив ти дірок»): за назвою зараховувались `git add` і `wc` тома,
    #   а том, відкритий маскою, — ні. Тепер: ≥ 3 рядки тіла тома поспіль або заголовок рецепта з його рядками — у tool_response; самі заголовки, перелік файлів чи розсип грепу — не читання.
    if recipe_read(d.get("tool_response")):
        open(recipe, "w").close()
    if "shots/README.md" in raw:
        open(mark + "-shots", "w").close()   # примірки репо переглянуто (SHOTS.md §5 «у роботі»)
    if tool == "Bash" and re.search(r"\bgit\b[^;&|]*\bcommit\b", str(ti.get("command", ""))) and stepped():
        # коміт закрив крок — наступний починається зі звірки. Текст команди — лише фільтр: «git … commit» буває в тестових рядках і навіть
        # у причині skip (хибне ×3, QR CC-12 14.10.2026) → скидаємо, лише коли в репо команди останній коміт свіжий (≤ 120 с)
        import subprocess, time
        c = str(ti.get("command", ""))
        dd = [d.get("cwd") or os.getcwd()] + [x.strip("\"\x27") for x in re.findall(r"\bcd\s+(\S+)", c) + re.findall(r"\bgit\s+-C\s+(\S+)", c)]
        fresh = False
        for x in dd:
            r = subprocess.run(["git", "-C", os.path.expanduser(x), "log", "-1", "--format=%ct"], capture_output=True, text=True)
            if r.stdout.strip().isdigit() and time.time() - int(r.stdout.strip()) < 120: fresh = True; break
        if fresh or os.environ.get("UIG_INJECT") == "1":
            os.remove(own)
            if own != step: open(own + "-spent", "w").close()
    if tool in ("WebSearch", "WebFetch") and not (tool == "WebSearch" and d.get("tool_response") and "http" not in json.dumps(d["tool_response"])):   # пошук без жодного джерела — не пошук (Sol №5)
        open(web, "w").close(); open(own, "w").close()
        with open(mark + "-q", "a", encoding="utf-8") as f: f.write(str(ti.get("query") or ti.get("url") or "") + " " + str(ti.get("prompt") or "")[:200] + "\n")
    sys.exit(0)
# ── теми: код теми → рецепт + пошук саме про тему (див. шапку) ──
TOPICS = [   # (назва, слова в коді, слова в запиті пошуку, рецепт / зразок)
    ("пуш і сповіщення", r"PushManager|pushManager|showNotification|applicationServerKey|vapid", r"push|пуш|сповіщ|notif|vapid", "кукбук A111 (том 1: SW лише для пушу, свої ключі, cron, вигляд на iOS) · зразок — QR-Lens `admin/worker.js`"),
    ("service worker", r"serviceWorker\.register|self\.addEventListener\(\s*.(fetch|install|activate)", r"service.?worker|sw\.js", "зразок — QR-Lens `admin/worker.js` SW_JS (без кешу — рішення Konst 08.10)"),
    ("кеш і свіжість сторінки", r"cache-control|location\.reload\(|caches\.(open|match)|if-none-match|[\x27\x22]etag[\x27\x22]", r"cache|кеш|etag|stale|reload|свіж|fresh", "кукбук A115 («мʼяке оновлення»: дані — на місці, код — мʼяко й на те саме місце; QR-адмінка) · A79 (самоперевірка версії) · `kernel/modules/Lens_module_1_maint_v1.md`"),
    ("лічильник і аналітика", r"sendBeacon|[\x27\x22]/hit|cloudflareinsights|rumPageload|workersInvocationsAdaptive", r"analytic|аналіт|beacon|visit|відвід|лічильн|count|track", "`tools/cloudflare/CLOUDFLARE.md` §2 п.16 (Web Analytics з iPhone не доходить; свій лічильник)"),
]
code = ""
if tool in ("Write", "Edit"):
    fp = str(ti.get("file_path", ""))
    if re.search(r"\.(html?|css|m?js|ts|toml|py|sh)$", fp, re.I) and "tools/claude-code/hooks/" not in fp and not fp.startswith("/tmp/"): code = str(ti.get("content") or ti.get("new_string") or "")
elif tool == "Bash":
    cmd = str(ti.get("command", ""))
    # ціль запису — шлях після p='…' / open('…' / > / tee / sed -i; код — лише коли серед цілей є файл коду поза /tmp (правка .md через python — не код; хибне QR CC-8)
    # open: лише з режимом запису w/a/x (читання open без режиму — не запис; хибне S90 AE). Тут без апострофів: код у bash-лапках
    tg = [(x, cur) for s, cur in segs(cmd) for x in re.findall(TG, s)] + byvar(cmd)
    # гачки ядра — свій цикл (selftest), не код продукту; шлях — справжній після cd (AE S103: з теки гачків «… > memory-guard.sh» вважався кодом)
    if "tools/claude-code/hooks/" not in cmd and any(re.search(r"\.(html?|css|m?js|ts|toml|py|sh)$", x, re.I) and not tmp(x, cur) and not os.path.dirname(absp(x, cur)).endswith("tools/claude-code/hooks") for x, cur in tg): code = cmd
if code:
    qs = open(mark + "-q", encoding="utf-8").read() if os.path.exists(mark + "-q") else ""
    miss = [(nm, rc, qw) for nm, cw, qw, rc in TOPICS if re.search(cw, code, re.I) and not re.search(qw, qs, re.I)]
    if not stepped():
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": "Крок без звірки з інтернетом: з останнього коміту не було WebSearch / WebFetch (профіль: ЦИКЛ п.4 «підсилення інтернетом»; слово Konst — загальне правило, не лише UI). "
            "Пошукай, як цю задачу розвʼязують сьогодні (практика · що беремо · що ні + джерело з датою) — і план стане сильнішим. Дрібний оборотний крок (опечатка, одна константа) — "
            "`bash <ядро: ../lens-governance або /tmp/lens-governance>/tools/claude-code/hooks/ui-guard.sh skip \"<чому крок не вирішує форму, ≥ 20 знаків>\"`: причина запишеться в позначку сесії."}}, ensure_ascii=False))
        sys.exit(0)
    if miss:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": "Тема коду — " + "; ".join("«" + nm + "»: " + rc + " (запит пошуку має збігтися з /" + qw + "/)" for nm, rc, qw in miss) + ". Спершу рецепт / зразок, тоді пошук ззовні саме про цю тему (WebSearch / WebFetch) — "
            "як це роблять сьогодні, що в рецепті застаріло, чого ми не бачимо; зважити й скласти план — тоді код (тема → рецепт → інтернет → план; пошук про іншу тему цю не покриває)."}}, ensure_ascii=False))
        sys.exit(0)
need = [x for x, f in (("кукбук", recipe), ("пошук ззовні", web)) if not os.path.exists(f)]
# AE S101 → S129 (кандидат журналу «Відкриті кандидати»): skip «крок не вирішує форму» (правка .html лише в тексті промпту в <script>) знімав пошук, а кукбук — ні → стоп.
#   Крок, що не вирішує форму, рецепта теж не потребує; причина skip — у журналі -skips (той самий слід, що для пошуку).
if stepped() and open(own, encoding="utf-8").read().startswith("skip:"): need = []
ui = re.compile(r"\.(html?|css)\b", re.I)
if tool in ("Write", "Edit"):
    hit = bool(ui.search(str(ti.get("file_path", ""))))
elif tool == "Bash":
    cmd = str(ti.get("command", ""))
    # UI — коли ЦІЛЬ запису .html/.css поза /tmp (ті самі цілі, що в «Крок» вище), або cp/mv, у ТОМУ Ж сегменті якого .html/.css, а ціль — не /tmp.
    # Було: .html будь-де + ознака запису будь-де → хибне S90 AE 18.10: grep site/index.html поруч із json.load(open('settings.json')) · правка env_check.sh, що лише згадує index.html;
    #   cp будь-де + .html будь-де → хибне AE S103: «cp -r site $OUT/x» в одному рядку, «--html site/index.html» в іншому.
    hit = any(ui.search(x) and not tmp(x, cur) for x, cur in byvar(cmd))
    for s, cur in segs(cmd):
        if any(ui.search(x) and not tmp(x, cur) for x in re.findall(TG, s)): hit = True
        m = re.search(r"\b(cp|mv)\b(.*)", s)
        to = m.group(2).split()[-1].strip("\"\x27") if m and m.group(2).split() else ""
        # ціль із розширенням судимо за нею самою: `cp style.css style.bak` — не правка вигляду (Sol №9)
        if to and ui.search(to if re.search(r"\.\w+$", to) else m.group(2)) and not tmp(m.group(2).split()[-1].strip("\"\x27"), cur): hit = True
else:
    hit = False
if hit and not need and not os.path.exists(mark + "-shots"):
    # примірка (tools/claude-code/SHOTS.md §5): у репо є обране, а README примірок у сесії не відкривали → спершу подивитись обране
    import subprocess
    fp = str(ti.get("file_path", "")) if tool in ("Write", "Edit") else ""
    top = subprocess.run(["git", "-C", os.path.dirname(fp) if fp else (d.get("cwd") or "."), "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    live = []
    for dd in ("lens/shots", "docs/shots"):
        f = os.path.join(top, dd, "README.md") if top else ""
        if f and os.path.isfile(f):
            for line in open(f, encoding="utf-8"):
                c = [x.strip() for x in line.strip().strip("|").split("|")]
                if line.startswith("|") and len(c) >= 7 and c[1].strip("*").strip().lower() in ("обрано", "у роботі"):
                    live.append(dd + "/README.md " + c[0].strip("`"))
    if live:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": "UI-крок, а в репо є обрані примірки: " + "; ".join(live[:4]) + ". Спершу відкрий README примірок і знімки обраного варіанта (Read — картинку видно), "
            "звір, чи цей крок їх стосується: так — код за обраним (накладка fit_* — чернетка), стан «у роботі»; ні — далі як є (tools/claude-code/SHOTS.md §5)."}}, ensure_ascii=False))
    sys.exit(0)
if hit and need:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
        "permissionDecisionReason": "UI-крок (HTML/CSS) — бракує: " + " і ".join(need) + ". "
        + ("Кукбук: kernel/cookbook/Lens_cookbook_INDEX.md ядра (../lens-governance/ або /tmp/lens-governance/), §2 «задача → запис» (не видно рядка — `cookbook_check.py find \"що на екрані: що не так\"`) → потрібний рецепт у ТОМІ точково (сам індекс не рахується; після стиснення — знову). Рецепта нема — skip \"рецепта нема: шукав …\". " if "кукбук" in need else "")
        + ("Пошук ззовні (WebSearch / WebFetch): як цю задачу розв\u2019язують сьогодні — патерн, кращий за наш рецепт, чи вада, яку ми не бачимо. " if "пошук ззовні" in need else "")
        + "Рецепт — наш найкращий результат на свою дату, фундамент, а не стеля: знайшов краще — зроби краще й онови рецепт. "
        "Без цього кроку правка UI повторює вже розв\u2019язане сімейством або йде проти рецепта (HOOK-1)."}}, ensure_ascii=False))
sys.exit(0)
' "$mode" "$(cd "$(dirname "$0")/../../.." && pwd)"
