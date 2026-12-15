#!/bin/bash
# живе доки: пункти черги, що наросли рішеннями, ведуться брифами (tools/claude-code/templates/BRIEF_template.md; черга ядра BRIEF-2).
# Гачок «бриф — з шаблону і не протухає» (BRIEF-2, «так» Konst 19.10.2026, AE S93). Причина: бриф AE-PORT народився повз шаблон
# (скопіював форму kernel/Lens_kernel_BRIEFS.md; правило про шаблон жило лише в REPO_LAYOUT, далеко від дії) і за день мав 6 зроблених
# знахідок зі статусом «на вирок». Світ: «документ — тим самим PR, що й код» (docs-as-code) + шар «код → документ» (19.10.2026).
#   pre  — PreToolUse Write: НОВИЙ файл брифу (…/briefs/*.md, *_brief.md, *BRIEF*.md; не шаблон, не archive/) без «§0 Коротко»
#          → deny: «бриф — лише з шаблону». Правка наявного брифу — тиша (стару форму лікує перебудова, не блок).
#          + ознака за змістом (BRIEF-2 5г, AE S94): новий .md із «## §1 Навіщо» і «## §5 Кроки», але не з назвою брифу → deny «назви
#          `<id>_brief.md`» — інакше бриф не бачать ні цей гачок, ні handoff_check (8)/(9). Замір 19.10: обидва заголовки мають лише брифи (6 файлів).
#   post — PostToolUse Bash з `git commit`: коміт змінив не лише .md, а живий бриф репо в коміт не потрапив і в повідомленні нема
#          «бриф:» → нагадування (не блок): онови §0 «Коротко» брифу або напиши в коміті «бриф: без змін — <чому>».
#          AE S116: називає лише бриф, чий текст згадує змінений файл (шлях або ім'я) — хибне ×4 (AE S111–S113, S116: брифи ядра MOTION-1 /
#          ARCH-1 на кожен коміт приладу, жоден з них приладу не згадує); бриф без згадки — тиша (свідомий ризик: бриф кроку зазвичай називає свій файл).
#   selftest — зуби.
# Формат — hookSpecificOutput (code.claude.com/docs/en/hooks): pre — permissionDecision deny; post — additionalContext, фактами.
mode="${1:-pre}"
if [ "$mode" = selftest ]; then
  t=$(mktemp -d); n=0; ok=0; me="${BASH_SOURCE[0]}"
  chk() { n=$((n+1)); if [ "$2" = "$3" ]; then ok=$((ok+1)); echo "✓ $1"; else echo "✗ $1 — чекали «$3», маємо «$2»"; fi; }
  j() { python3 -c 'import json,sys; print(json.dumps({"tool_name":sys.argv[1],"cwd":sys.argv[2],"tool_input":{"file_path":sys.argv[3],"content":sys.argv[4],"command":sys.argv[3]}}))' "$@"; }
  mkdir -p "$t/r/docs/briefs" "$t/r/site"; git -C "$t/r" init -q; git -C "$t/r" config user.email t@t; git -C "$t/r" config user.name t
  printf '# B\n## §0 Коротко\n- **Стан:** x · `site/a.js`\n' > "$t/r/docs/briefs/X_brief.md"; printf '# W\n## §0 Коротко\n- **Стан:** інше\n' > "$t/r/docs/briefs/W_brief.md"; echo a > "$t/r/site/a.js"; echo a > "$t/r/site/b.js"; git -C "$t/r" add -A; git -C "$t/r" commit -qm init
  r=$(j Write "$t/r" "$t/r/docs/briefs/Y_brief.md" "# Y\n## Курс" | bash "$me" pre | grep -c deny); chk "новий бриф без «§0 Коротко» → deny" "$r" 1
  r=$(j Write "$t/r" "$t/r/docs/briefs/Y_brief.md" "# Y
> джерела: —
## §0 Коротко
- **Стан:** y" | bash "$me" pre | grep -c deny); chk "новий бриф із шаблону → тиша" "$r" 0
  r=$(j Write "$t/r" "$t/r/docs/briefs/Y_brief.md" "# Y
## §0 Коротко
- **Стан:** y" | bash "$me" pre | grep -c "джерела"); chk "💡 S83: новий бриф без «джерела:» у шапці → deny" "$r" 1
  r=$(j Write "$t/r" "$t/r/docs/briefs/X_brief.md" "# стара форма" | bash "$me" pre | grep -c deny); chk "правка наявного брифу → тиша" "$r" 0
  r=$(j Write "$t/r" "$t/r/archive/briefs/Z_brief.md" "# Z" | bash "$me" pre | grep -c deny); chk "archive/ → тиша" "$r" 0
  r=$(j Write "$t/r" "$t/r/sessions/P_session_summary_S70_BRIEFS.md" "# S70" | bash "$me" pre | grep -c deny); chk "самері з «BRIEF» у тезі → тиша (EquipLens S70)" "$r" 0
  r=$(j Write "$t/r" "$t/r/docs/plan_X.md" "# X
## §0 Коротко
## §1 Навіщо
## §5 Кроки" | bash "$me" pre | grep -c deny); chk "бриф за змістом під чужою назвою → deny (5г)" "$r" 1
  r=$(j Write "$t/r" "$t/r/docs/notes.md" "# N
## Навіщо
текст" | bash "$me" pre | grep -c deny); chk "лише «Навіщо» без «Кроки» → тиша" "$r" 0
  echo b > "$t/r/site/a.js"; git -C "$t/r" commit -qam "код без брифу"
  r=$(j Bash "$t/r" "git commit -m x" "" | bash "$me" post | grep -c additionalContext); chk "коміт коду без брифу → нагадування" "$r" 1
  echo c > "$t/r/site/a.js"; git -C "$t/r" commit -qam "код; бриф: без змін — дрібниця"
  r=$(j Bash "$t/r" "git commit -m x" "" | bash "$me" post | grep -c additionalContext); chk "«бриф: без змін — …» у коміті → тиша" "$r" 0
  echo d > "$t/r/site/a.js"; printf '\n- **Далі:** z\n' >> "$t/r/docs/briefs/X_brief.md"; git -C "$t/r" commit -qam "код + бриф"
  r=$(j Bash "$t/r" "git commit -m x" "" | bash "$me" post | grep -c additionalContext); chk "код + бриф одним комітом → тиша" "$r" 0
  echo e > "$t/r/site/b.js"; git -C "$t/r" commit -qam "код, якого жоден бриф не згадує"
  r=$(j Bash "$t/r" "git commit -m x" "" | bash "$me" post | grep -c additionalContext); chk "код, якого бриф не згадує → тиша (S116)" "$r" 0
  echo f > "$t/r/site/a.js"; git -C "$t/r" commit -qam "код зі згадкою"
  r=$(j Bash "$t/r" "git commit -m x" "" | bash "$me" post | grep -o 'X_brief[^,)]*\|W_brief' | sort -u | tr '\n' ' '); chk "названо лише бриф, що згадує файл (S116)" "$r" "X_brief.md "
  printf 'x\n' >> "$t/r/docs/briefs/X_brief.md"; git -C "$t/r" commit -qam "лише документ"
  r=$(j Bash "$t/r" "git commit -m x" "" | bash "$me" post | grep -c additionalContext); chk "коміт лише .md → тиша" "$r" 0
  K="$t/k"; mkdir -p "$K/kernel" "$K/tools/claude-code"; git -C "$K" init -q; echo i > "$K/kernel/Lens_INDEX.md"; echo a > "$K/tools/claude-code/start_facts.py"
  git -C "$K" add -A; git -C "$K" -c user.email=a@b -c user.name=a commit -qm "механізм; бриф: без змін"
  r=$(j Bash "$K" "git commit -m x" "" | bash "$me" post | grep -c "Продукти"); chk "S83: ядро змінило механізм без «Продукти:» → нагадування" "$r" 1
  echo b > "$K/tools/claude-code/start_facts.py"; git -C "$K" -c user.email=a@b -c user.name=a commit -qam "механізм; бриф: без змін

Продукти: не стосується — тест"
  r=$(j Bash "$K" "git commit -m x" "" | bash "$me" post | grep -c "Продукти"); chk "S83: рядок «Продукти:» у тілі → тиша" "$r" 0
  echo n > "$K/tools/claude-code/new_tool.py"; git -C "$K" add -A; git -C "$K" -c user.email=a@b -c user.name=a commit -qm "новий прилад; бриф: без змін"
  r=$(j Bash "$K" "git commit -m x" "" | bash "$me" post | grep -c "settings.json"); chk "S83: новий прилад ядра без «Продукти:» → нагадування (правило дозволу)" "$r" 1
  mkdir -p "$K/tools/claude-code/hooks"; echo h > "$K/tools/claude-code/hooks/ctx_watch.py"; git -C "$K" add -A; git -C "$K" -c user.email=a@b -c user.name=a commit -qm "x; бриф: без змін"
  echo h2 > "$K/tools/claude-code/hooks/ctx_watch.py"; git -C "$K" -c user.email=a@b -c user.name=a commit -qam "гачок з клону ядра; бриф: без змін"
  r=$(j Bash "$K" "git commit -m x" "" | bash "$me" post | grep -c "Продукти"); chk "S83: правка гачка, який продукт кличе з клону ядра → тиша" "$r" 0
  B="$t/b"; mkdir -p "$B/reviews/xreview" "$B/lens"; git -C "$B" init -q
  printf '| № | с | зауваження |\n| 1 | h | ключ |\nВИРОКИ\n| № | вирок | чому |\n| 1 | прийнято | так |\n' > "$B/reviews/xreview/r.md"
  printf '# X\n> джерела: `reviews/xreview/r.md`\n\n## §0 Коротко\n## §3 Рішення\n- інше\n' > "$B/lens/X_brief.md"
  git -C "$B" add -A; git -C "$B" -c user.email=a@b -c user.name=a commit -qm "бриф"
  r=$(j Bash "$B" "git commit -m x" "" | bash "$me" post | grep -c "Бриф ⟂ джерела"); chk "EXAM-2 к.14: коміт брифу, прийняте Sol №1 не в §3/§5 → нагадування" "$r" 1
  printf '# X\n> джерела: `reviews/xreview/r.md`\n\n## §0 Коротко\n## §3 Рішення\n- ключ (Sol 1)\n' > "$B/lens/X_brief.md"; git -C "$B" -c user.email=a@b -c user.name=a commit -qam "бриф 2"
  r=$(j Bash "$B" "git commit -m x" "" | bash "$me" post | grep -c "Бриф ⟂ джерела"); chk "EXAM-2 к.14: прийняте стоїть у §3 → тиша" "$r" 0
  rm -rf "$t"; echo "brief-guard selftest: $ok/$n"; [ "$ok" = "$n" ]; exit
fi
python3 -c '
import json, sys, os, re, subprocess
mode = sys.argv[1]; d = json.load(sys.stdin); ti = d.get("tool_input") or {}
BRIEF = re.compile(r"(/briefs/[^/]+\.md$|_brief\.md$|BRIEF[^/]*\.md$)")
def live(p): return BRIEF.search(p) and "/archive/" not in p and "templates/" not in p and "session_summary" not in p
if mode == "pre":
    if d.get("tool_name") != "Write": sys.exit(0)
    p = str(ti.get("file_path", "")); c = str(ti.get("content", ""))
    if os.path.exists(p) or not p.endswith(".md") or "/archive/" in p or "templates/" in p: sys.exit(0)
    if not live(p):
        if re.search(r"(?m)^##\s*(?:§1\s+)?Навіщо", c) and re.search(r"(?m)^##\s*(?:§5\s+)?Кроки", c):
            print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason":
                "За змістом це бриф (§1 Навіщо + §5 Кроки), а назва — ні: назви файл `<id>_brief.md` (і в теці `briefs/` — теж так) — інакше його не бачать ні цей гачок, ні handoff_check (8)/(9), і він протухне непомітно (BRIEF-2 5г)."}}, ensure_ascii=False))
        sys.exit(0)
    if re.search(r"§0\s+Коротко", c):
        # 💡 S83 («приймаю з підсиленням» Konst 15.12): без рядка «джерела:» у шапці сторож повноти (brief_sources.py) бриф не бачить
        if re.search(r"джерела\s*:", c.split("\n## ", 1)[0]): sys.exit(0)
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason":
            "Новий бриф без рядка «джерела:» у шапці (до першого «## »): звіти рецензій `reviews/…` з міткою («Sol-К №N»), слова Konst з датою, самері — або «джерела: —». Без нього сторож повноти (tools/claude-code/brief_sources.py, EXAM-2 крок 14) не звірить, чи прийняте з рецензій стало рішенням чи кроком (S83)."}}, ensure_ascii=False))
        sys.exit(0)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason":
        "Новий бриф — лише з шаблону: скопіюй lens-governance:tools/claude-code/templates/BRIEF_template.md (§0 Коротко: Стан · Далі · Чекає → §1 Навіщо → §2 Готово, коли → §3 Рішення → §4 Що є → §5 Кроки → §6 Відкрите → §7 Як спрацював) і заповни. Бриф AE-PORT народився повз шаблон і за день протух (BRIEF-2, AE S93)."}}, ensure_ascii=False))
    sys.exit(0)
if d.get("tool_name") != "Bash" or not re.search(r"\bgit\b[^\n;&|]*\bcommit\b", str(ti.get("command", ""))): sys.exit(0)
cwd = d.get("cwd") or os.getcwd()
m = re.findall(r"\bcd\s+(\S+)", str(ti.get("command", "")))
if m: cwd = os.path.join(cwd, os.path.expanduser(m[-1]))
top = subprocess.run(["git", "-C", cwd, "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
if not top: sys.exit(0)
msg = subprocess.run(["git", "-C", top, "log", "-1", "--format=%B"], capture_output=True, text=True).stdout
files = [x for x in subprocess.run(["git", "-C", top, "show", "--name-only", "--format=", "HEAD"], capture_output=True, text=True).stdout.split("\n") if x.strip()]
# S83 (Konst EquipLens 15.12: «як інші продукти дізнаються? хтось має нагадувати»): коміт ядра міняє те, що продукт мусить адаптувати в
#   СВОЇХ файлах, а рядка «Продукти: …» нема → core_sync.py продуктів зміни не побачить. Перелік — один дім: core_sync.py `needs_signal`.
if os.path.exists(os.path.join(top, "kernel/Lens_INDEX.md")) and not re.search(r"(?m)^Продукти\s*:", msg):
    sys.path.insert(0, os.path.join(sys.argv[2], ".."))
    try:
        import core_sync
        mech = core_sync.needs_signal(subprocess.run(["git", "-C", top, "show", "--name-status", "--format=", "HEAD"], capture_output=True, text=True).stdout)
    except Exception as e: mech = []; print(f"brief-guard: core_sync недоступний ({type(e).__name__}) — сигнал продуктам не перевірено", file=sys.stderr)
    if mech:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext":
            "Коміт ядра змінив те, що продукти мусять адаптувати у своїх файлах (" + ", ".join(mech)[:200] + "), а в тілі коміту нема рядка «Продукти: …». Без нього "
            "tools/claude-code/core_sync.py не підніме ⚠ на старті інших продуктів — вони не дізнаються. Наступним комітом ядра: рядок «Продукти: що "
            "адаптувати» (новий прилад — вузьке правило дозволу в .claude/settings.json продукту) або «Продукти: не стосується — чому» (S83)."}}, ensure_ascii=False)); sys.exit(0)
# EXAM-2 кроки 14 і 18 (Konst EquipLens S83 ≈ 23:00: «обовʼязково дороби сторожа повноти брифів»): коміт брифу або звіту reviews/ →
#   brief_sources.py звіряє: прийняте з рецензій стоїть у §3 «Рішення» / §5 «Кроки» брифу; ✗ → нагадування (той самий суд — на ревізії, (9б)).
if any(live(f) or f.startswith("reviews/") for f in files):
    sys.path.insert(0, os.path.join(sys.argv[2], ".."))
    try:
        import brief_sources
        bad = [m for s_, m in brief_sources.check(top) if s_ == "✗"]
    except Exception as e: bad = []; print(f"brief-guard: brief_sources недоступний ({type(e).__name__})", file=sys.stderr)
    if bad:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext":
            f"Бриф ⟂ джерела — пропущено прийняте з рецензій ({len(bad)}): " + " · ".join(bad[:3])[:900] + " — наступним комітом: рішення чи крок з адресою, "
            "або вирок у звіті «відхилено — чому». Konst брифи не читає — прийняте, що не стало кроком, загубиться (EXAM-2 крок 14)."}}, ensure_ascii=False)); sys.exit(0)
if not files or all(f.endswith(".md") for f in files) or re.search(r"бриф\s*:", msg, re.I): sys.exit(0)
briefs = [os.path.relpath(os.path.join(r, f), top) for r, _, fs in os.walk(top) if "/.git" not in r for f in fs if live(os.path.join(r, f).replace(os.sep, "/"))]
if not briefs or any(b in files for b in briefs): sys.exit(0)
code = [f for f in files if not f.endswith(".md")]
def names(b):   # AE S116: бриф стосується коміту, лише якщо згадує змінений файл — шляхом або іменем
    try: t = open(os.path.join(top, b), encoding="utf-8", errors="replace").read()
    except OSError: return False
    return any(f in t or os.path.basename(f) in t for f in code)
briefs = [b for b in briefs if names(b)]
if not briefs: sys.exit(0)
print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext":
    "Коміт змінив код (" + ", ".join(f for f in files if not f.endswith(".md"))[:120] + "), а живий бриф (" + ", ".join(briefs[:3]) + ") у нього не потрапив. Якщо коміт закриває чи змінює крок — §0 «Коротко» і рядок «Кроки» брифу правляться тим самим або наступним комітом; якщо бриф не стосується — рядок «бриф: без змін — <чому>» у повідомленні коміту (BRIEF-2)."}}, ensure_ascii=False))
' "$mode" "$(dirname "${BASH_SOURCE[0]}")"
