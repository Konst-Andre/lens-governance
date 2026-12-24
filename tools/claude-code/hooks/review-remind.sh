#!/bin/bash
# живе доки: UI-кроки (HTML/CSS, стенди) робить агент Claude Code. Дім — lens-governance:tools/claude-code/hooks/ (черга ARCH-1 (ґ)(д)).
# Нагадування, не заборона: програма не може вимагати огляд, але може покласти факт у контекст агента в потрібну мить.
#   post  — PostToolUse (диспетчер lens-hooks.sh шле Read|Bash|Grep|WebSearch|WebFetch; коміт — лише Bash, позначка маніфесту — будь-який із них): щойно зроблений `git commit` змінив .html/.css, а позначки огляду (ui-review-gate done) на ці файли
#           за останні 2 год нема → «коміт UI обійшов огляд» (раз на SHA). Є позначка — тиша: огляд до коміту вже вимагає ui-review-gate
#           (HOOK-2 п.4, 09.10.2026); тут лишилась страхувальна сітка — гачок-ворота впав, вимкнений чи коміт пройшов повз нього
#           + позначка «маніфест стендів прочитано», якщо виклик згадав Lens_stagebench_manifest
#   stand — PreToolUse (Write|Edit|Bash): [знято 18.11.2026, FAB-1 F1 — запис .html стенда більше не нагадує] запис .html зі «стенд / bench / harness / компер» у шляху, а маніфест у цій сесії не читано → нагадування
#           + ВИДАЧА: `git push` у репо з origin `…/sandbox` (прев'ю для Konst) → пункти чек-листа «Перед видачею» маніфесту, прочитані з самого маніфесту
#           (не копія: копія тухне), раз на коміт. Тригер — подія видачі, не ім'я файла (бриф SB-1 «Х7»: «stand» у konstandre/standalone — 2 хибних)
# Формат — hookSpecificOutput.additionalContext (code.claude.com/docs/en/hooks, 08.10.2026): текст — фактами, не наказами.
mode="$1"
if [ "$mode" = selftest ]; then   # stand: адреса з «stand» усередині слова — тиша; .html стенда чи компера — нагадування (хибне QR CC-8)
  # AE S151 (плаваючий 1 з ~10): позначки тесту жили в /tmp з pid у імені й не прибирались; pid повторюється (pid_max 32768, фоновий прогін стартує біля тих самих
  # номерів — 2804 шість разів) → стара позначка «маніфест читано» глушила випадок 2. Тепер позначки тесту — у своїй теці, а «сміття» в /tmp підкладено навмисно (зуб).
  td="$(mktemp -d)"; export RR_TMP="$td"; [ "${RR_INJECT:-}" = 1 ] && RR_TMP=/tmp   # зуб був на нагадуванні .html (випадок 2) — знято з ним 18.11.2026 (F1); лишився для сумісності, не кусає
  ok=0; n=0; junk="/tmp/lens-stand-selftest2$$"; touch "$junk"
  for c in "0|curl -s https://qr-lens.konstandre.workers.dev/ | grep -o 'x[^>]*'; grep a tools/QR_Lens_zvit_template.html" \
           "0|cat a > kernel/stage/AE_stand_v3.html" "0|cp x tools/compare_v2.htm" "0|echo hi > notes.md" \
           "0|cat > docs/CHERGA.md <<X
джерело — ANC_island_animations_standalone_v1.html
X"; do
    n=$((n+1)); want="${c%%|*}"; cmd="${c#*|}"
    got=$(python3 -c 'import json,sys; print(json.dumps({"session_id":"selftest%s" % sys.argv[2],"tool_name":"Bash","tool_input":{"command":sys.argv[1]}}))' "$cmd" "$n$$" | bash "$0" stand | grep -c 'Стенди')
    [ "$got" = "$want" ] && ok=$((ok+1)) || echo "✗ stand: «$cmd» → $got, очікував $want"
  done
  # видача: push у sandbox → нагадування; push в інше репо і коміт у sandbox → тиша
  sb=$(mktemp -d); ot=$(mktemp -d)
  for r in "$sb|https://github.com/Konst-Andre/sandbox.git" "$ot|https://github.com/Konst-Andre/QR-Lens.git"; do
    d="${r%%|*}"; git -C "$d" init -q; git -C "$d" remote add origin "${r#*|}"; git -C "$d" -c user.name=t -c user.email=t@t commit -q --allow-empty -m x
  done
  for c in "1|cd $sb && git push -u origin main" "1|git -C $sb push origin main" "0|cd $ot && git push origin main" "0|cd $sb && git commit -m x"; do
    n=$((n+1)); want="${c%%|*}"; cmd="${c#*|}"
    got=$(python3 -c 'import json,sys; print(json.dumps({"session_id":"selftest%s" % sys.argv[2],"tool_name":"Bash","tool_input":{"command":sys.argv[1]}}))' "$cmd" "$n$$" | bash "$0" stand | grep -c 'Пункти: 1)')
    [ "$got" = "$want" ] && ok=$((ok+1)) || echo "✗ видача: «$cmd» → $got, очікував $want"
  done
  # коміт: білд перенесено в archive/ без зміни → тиша; новий .html → нагадування (зуб RR_INJECT=arch)
  ar=$(mktemp -d); G="git -C $ar -c user.name=t -c user.email=t@t -c core.hooksPath=/dev/null"; git -C "$ar" init -q; mkdir -p "$ar/archive"; seq 1 60 > "$ar/b67.html"; $G add -A; $G commit -qm x
  for c in "0|$G mv b67.html archive/b67.html" "1|cp $ar/archive/b67.html $ar/b68.html"; do
    n=$((n+1)); want="${c%%|*}"; ${c#*|}; $G add -A; $G commit -qm "y$n"
    got=$(python3 -c 'import json,sys; print(json.dumps({"session_id":"selftest%s" % sys.argv[2],"cwd":sys.argv[3],"tool_name":"Bash","tool_input":{"command":sys.argv[1]}}))' "cd $ar && git commit -m x" "$n$$" "$ar" | bash "$0" post | grep -c 'без позначки огляду')
    [ "$got" = "$want" ] && ok=$((ok+1)) || echo "✗ коміт: «$c» → $got, очікував $want"
  done
  rm -rf "$ar"
  rm -rf "$sb" "$ot" "$td"; rm -f "$junk"
  echo "review-remind selftest: $ok/$n"; [ "$ok" = "$n" ]; exit
fi
export RR_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 -c '
import json, sys, re, os, subprocess, time, ast
mode = sys.argv[1]
d = json.load(sys.stdin)
sid = re.sub(r"[^A-Za-z0-9_-]", "", str(d.get("session_id") or "nosession"))
ti = d.get("tool_input") or {}
raw = json.dumps(ti, ensure_ascii=False)
TMP = os.environ.get("RR_TMP") or "/tmp"   # позначки гачка; selftest — своя тека (AE S151)
seen = f"{TMP}/lens-stand-{sid}"
def say(event, text):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}, ensure_ascii=False))
if mode == "post":
    if "Lens_stagebench_manifest" in raw: open(seen, "w").close()
    cmd = str(ti.get("command", ""))
    ms = list(re.finditer(r"\bgit\b[^;&|]*\bcommit\b", cmd))
    if d.get("tool_name") != "Bash" or not ms: sys.exit(0)
    out = []
    for m in ms:   # кожен коміт команди — зі своєю текою (QR CC-3: два коміти в одній команді, другий — з UI, гачок дивився лише на перший)
        cds = re.findall(r"(?:^|&&|;)\s*cd\s+([^\s;&|]+)", cmd[:m.start()])   # тека коміту — останній cd ПЕРЕД цим git commit
        repo = os.path.expanduser(cds[-1]) if cds else d.get("cwd") or "."
        if not os.path.isabs(repo): repo = os.path.normpath(os.path.join(os.path.expanduser(cds[-2]) if len(cds) > 1 and os.path.isabs(os.path.expanduser(cds[-2])) else d.get("cwd") or ".", repo))
        g = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True).stdout.strip()
        sha, when = g("log", "-1", "--format=%h"), g("log", "-1", "--format=%ct")
        if not sha or not when or time.time() - int(when) > 120: continue          # коміту не було («nothing to commit») — HEAD старий
        mark = f"{TMP}/lens-review-{sid}-{sha}"
        if os.path.exists(mark): continue
        # видалення в shots/ (прийнята примірка прибирається, SHOTS.md) — не UI-правка, як і у воротах ui-review-gate (хибне AE S95: 12 файлів fit_*.css);
        # статус розбирається в коді з --name-status (практика libcamera checkstyle), не --diff-filter
        ui = [l.split("\t")[-1] for l in g("show", "-M", "--name-status", "--format=", sha).splitlines()
              if "\t" in l and re.search(r"\.(html?|css)$", l, re.I) and not (l.startswith("D\t") and re.search(r"(^|/)shots/", l.split("\t")[-1]))
              and not (l.startswith("R100\t") and re.search(r"(^|/)archive/", l.split("\t")[-1]) and os.environ.get("RR_INJECT") != "arch")]   # старий білд в архів байт у байт — як archived() воріт (хибне QR CC-34, 25.12.2026)
        if not ui: continue
        open(mark, "w").close()
        import glob
        seen_ui = set()
        for mk in glob.glob("/tmp/lens-uireview-*"):   # позначки ui-review-gate: рядок огляду + файли диффу
            if time.time() - os.path.getmtime(mk) < 7200: seen_ui |= set(open(mk, encoding="utf-8").read().splitlines()[1:])
        # позначка видачі ЦЬОГО вмісту (ui-review-gate issue) — ворота за нею коміт у sandbox пропускають, тож і тут огляд є (хибне QR CC-29, 22.12.2026)
        ui = [f for f in ui if f not in seen_ui and not os.path.exists("/tmp/lens-issue-" + g("rev-parse", f"{sha}:{f}"))]
        if not ui: continue
        out.append(f"{sha} ({chr(44).join(ui[:5])})")
    if out:
        try:   # чек-лист — один, у воротах ui-review-gate.sh (копія тут відставала — аудит 09.10)
            src = open(os.path.join(os.environ.get("RR_DIR", "."), "ui-review-gate.sh"), encoding="utf-8").read()
            check = ast.literal_eval(re.search(r"CHECK = (\(.*?\))\n\n", src, re.S).group(1))
        except Exception:
            check = "чек-лист — lens-governance:tools/claude-code/hooks/ui-review-gate.sh (CHECK)"
        say("PostToolUse", f"Коміт {chr(59).join(out)} змінив UI-файли без позначки огляду: ворота ui-review-gate його не зупинили "
            "(гачок упав, вимкнений чи коміт пройшов повз). Наступний крок — сказати Konst і зробити огляд, "
            f"окремим проходом, {check}; знахідки → правки → ще прохід → лише тоді прев\u2019ю Konst.")
elif mode == "stand":
    tool = d.get("tool_name", "")
    cmd = str(ti.get("command", "")) if tool == "Bash" else ""
    for m in re.finditer(r"\bgit\b((?:\s+-C\s+\S+)?)[^;&|]*?\bpush\b", cmd):   # видача стенда Konst = push у sandbox
        cds = re.findall(r"(?:^|&&|;)\s*cd\s+([^\s;&|]+)", cmd[:m.start()])
        repo = m.group(1).split()[-1] if m.group(1).strip() else (os.path.expanduser(cds[-1]) if cds else d.get("cwd") or ".")
        url = subprocess.run(["git", "-C", repo, "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
        if not re.search(r"/sandbox(\.git)?$", url): continue
        sha = subprocess.run(["git", "-C", repo, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        mark = f"{TMP}/lens-issue-{sid}-{sha}"
        if os.path.exists(mark): sys.exit(0)
        open(mark, "w").close()
        man = os.path.join(os.environ.get("RR_DIR", "."), "..", "..", "..", "kernel", "Lens_stagebench_manifest.md")
        try:
            sec = open(man, encoding="utf-8").read().split("## Перед видачею", 1)[1].split("\n## ", 1)[0]
            items = [f"{n}) {t}" for n, t in re.findall(r"(?m)^\| (\d) \| \*\*(.+?)\*\*", sec)]
        except Exception:
            items = []
        say("PreToolUse", "Перед видачею стенда Konst (push у sandbox — далі посилання): чек-лист «Перед видачею» маніфесту lens-governance:kernel/Lens_stagebench_manifest.md, "
            "доказ кожного пункту одним блоком у повідомленні Konst (рядок паспорта · вивід смоуку · число · знімок) або «н/з, бо …». "
            + ("Пункти: " + " · ".join(items) + "." if items else "Розділ «Перед видачею» в маніфесті не знайдено — гачок відстав від маніфесту, скажи Konst."))
        sys.exit(0)
    # нагадування «прочитай маніфест» на запис .html стенда знято 18.11.2026 (FAB-1 F1 · Б11): handoff_check tally — справжніх 0, хибних 3;
    # лишилась лише видача (push у sandbox → чек-лист «Перед видачею»): там подія справжня.
    sys.exit(0)
' "$mode"
exit 0
