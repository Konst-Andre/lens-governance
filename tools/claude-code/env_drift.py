#!/usr/bin/env python3
# живе доки: є аркуш середовища tools/claude-code/ENVIRONMENT.md (ENV-1). Дім — lens-governance:tools/claude-code/.
"""Звірка живого хмарного середовища з аркушем ENVIRONMENT.md (ENV-1, підсилення 22.10.2026 — слово Konst:
«гачок лише нагадує — замало, агент має сам пропонувати й допомагати»).

Модель — drift detection: задекларований стан (аркуш у git) ⟂ живий (сесія); кожна розбіжність — два шляхи ліків:
повернути живе до аркуша (рядок, що й куди вставити) або, якщо живу зміну зроблено свідомо, — внести її в аркуш
(firefly.ai «Drift detection», cloudposse «Drift detection», 22.10.2026).

Що звіряє (значень секретів НЕ читає й не друкує — лише чи є змінна):
  1. змінні з §2 аркуша (рядки НАЗВА=…) — є в середовищі сесії чи ні;
  2. setup script з §3 — чи ~/.claude/settings.json ≡ JSON, який він пише (старий setup script = розбіжність);
  3. мережа — github.com, api.cloudflare.com, pypi.org (HEAD, 4 с);
  4. профіль з репо — LENS_PROFILE=1, якщо аркуш його вимагає;
  5. версія setup script (09.12.2026, Konst: «шапка досі v5 — я втрачаю розуміння, яка версія в мене»): рядок скрипту
     `echo 'vN · дд.мм.рррр · #хеш' > ~/.claude/lens-setup-version` — (а) заголовок §3 ≡ рядку; (б) хеш тіла скрипту ≡ хешу в рядку
     (змінив скрипт, а версію не підняв → ⚠ з готовим рядком `--stamp`); (в) живий ~/.claude/lens-setup-version ≡ аркушу.
     Підсумок друкує версію: «середовище ≡ аркушу … ✓ · setup vN (дата)». Світ (09.12.2026): версія — намір, хеш вмісту — факт,
     розбіжність — дрейф (R `stamp` «Hashing, Change Detection and Versions»; forjar tripwire drift); не беремо SHA-256 і маніфест на файл — файл один.

Запуск: python3 tools/claude-code/env_drift.py [--sheet <ENVIRONMENT.md>] [--short]   (--short — лише підсумок і ⚠)
        python3 tools/claude-code/env_drift.py --stamp vN     — готовий рядок версії для §3 (сьогоднішня дата, хеш тіла)
        python3 tools/claude-code/env_drift.py selftest
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HOSTS = ("https://github.com", "https://api.cloudflare.com", "https://pypi.org")


def parse(sheet_text):
    """→ (імена змінних §2, очікуваний JSON налаштувань із §3 або None)."""
    names = []
    m = re.search(r"## 2 .*?```text\n(.*?)```", sheet_text, re.S)
    if m:
        names = [l.split("=", 1)[0].strip() for l in m.group(1).splitlines() if "=" in l]
    j = re.search(r"<<'JSON'\n(.*?)\nJSON\n", sheet_text, re.S)
    return names, (json.loads(j.group(1)) if j else None)


STAMP = re.compile(r"^echo '(v\d+) · (\d{2}\.\d{2}\.\d{4}) · #([0-9a-f]{8})' > ~/\.claude/lens-setup-version[^\n]*$", re.M)
LIVE_VER = os.path.expanduser("~/.claude/lens-setup-version")


def script_of(sheet_text):
    m = re.search(r"## 3 .*?```bash\n(.*?)```", sheet_text, re.S)
    return m.group(1) if m else None


def body_hash(script):
    """md5 тіла скрипту без рядка версії (рядки без хвостових пробілів) — перші 8 знаків."""
    import hashlib
    body = "\n".join(l.rstrip() for l in STAMP.sub("", script).splitlines() if l.strip())
    return hashlib.md5(body.encode("utf-8")).hexdigest()[:8]


def version(sheet_text, live):
    """→ (⚠, ✓-рядок або None). Скрипту в аркуші нема — не судимо (тестові аркуші без §3)."""
    s = script_of(sheet_text)
    if s is None or not re.search(r"## 3 [^\n]*?\bv\d+", sheet_text): return [], None   # аркуш без версії в заголовку §3 — не судимо
    m = STAMP.search(s)
    if not m: return ["⚠ §3 без рядка версії (`echo 'vN · дата · #хеш' > ~/.claude/lens-setup-version`) → `env_drift.py --stamp v<N>`"], None
    v, d, h = m.groups(); w = []
    hd = re.search(r"## 3 [^\n]*?\b(v\d+) \((\d{2}\.\d{2}\.\d{4})", sheet_text)
    if not hd or hd.groups() != (v, d):
        w.append(f"⚠ заголовок §3 ({' '.join(hd.groups()) if hd else 'без версії'}) ≠ рядку версії скрипту ({v} {d}) — піднімаються разом")
    if body_hash(s) != h:
        w.append(f"⚠ §3 змінено, а версію не піднято ({v} {d}) → `python3 tools/claude-code/env_drift.py --stamp v{int(v[1:]) + 1}`: "
                 "рядок версії й заголовок §3 — тим самим комітом")
    if live is None:
        w.append(f"⚠ живе середовище без рядка версії — setup script старший за аркуш ({v}) → Edit → Setup script: §3 цілком")
    elif live.strip() != f"{v} · {d} · #{h}":
        w.append(f"⚠ живе середовище {live.strip()} ≠ аркушу {v} · {d} · #{h} → Edit → Setup script: §3 цілком (діє з нової сесії)")
    return w, f"setup {v} ({d})"


def check(sheet_text, environ, settings_text, net, live=None):
    names, want = parse(sheet_text)
    warn, ok = [], []
    vw, vok = version(sheet_text, live)
    warn += vw
    if vok and not vw: ok.append("✓ " + vok)
    miss = [n for n in names if not environ.get(n)]
    if miss:
        warn.append(f"⚠ змінних бракує: {', '.join(miss)} → Edit → Environment variables, рядки: "
                    + " · ".join(f"`{n}=<…>`" for n in miss))
    else:
        ok.append(f"✓ змінні аркуша є ({len(names)})")
    if want is None:
        warn.append("⚠ в аркуші не знайдено JSON setup script (§3) — звірка гачків пропущена")
    elif settings_text is None:
        warn.append("⚠ ~/.claude/settings.json нема — setup script не спрацював → Edit → Setup script: вставити §3 аркуша цілком")
    else:
        try:
            same = json.loads(settings_text) == want
        except ValueError:
            same = False
        if same:
            ok.append("✓ setup script ≡ аркушу")
        else:
            warn.append("⚠ setup script ≠ аркушу (~/.claude/settings.json ≠ §3) → Edit → Setup script: замінити §3 цілком, "
                        "діє з нової сесії; або, якщо живий новіший і свідомий, — внести його в аркуш")
    bad = [h for h, up in net.items() if not up]
    if bad:
        warn.append(f"⚠ мережа: не відповідає {', '.join(bad)} → Edit → Network")
    else:
        ok.append("✓ мережа")
    if "LENS_PROFILE" in names and environ.get("LENS_PROFILE") == "1":
        ok.append("✓ профіль з репо (LENS_PROFILE=1)")
    elif "LENS_PROFILE" in names and environ.get("LENS_PROFILE"):
        warn.append("⚠ LENS_PROFILE не 1 — повний профіль у сесію не кладеться → рядок `LENS_PROFILE=1`")
    tools = re.findall(r"^- `([\w.-]+)` —", sheet_text.split("## 4 ", 1)[1], re.M) if "## 4 " in sheet_text else []
    lost = [x for x in tools if not which(x)]
    if lost:
        warn.append(f"⚠ інструментів нема: {', '.join(lost)} → setup script застарів: Edit → Setup script, §3 аркуша цілком")
    elif tools:
        ok.append(f"✓ інструменти ({', '.join(tools)})")
    return warn, ok


def which(x):
    """Програма в PATH або модуль Python верхнього рівня (§4: `shellcheck` — програма, `zxingcpp` — модуль; 09.12.2026, ядро SYN1_0912).
    find_spec шукає, не імпортуючи (ім'я без крапки; docs.python.org «importlib.util.find_spec», 09.12.2026)."""
    import importlib.util, shutil
    if shutil.which(x): return True
    try: return importlib.util.find_spec(x) is not None
    except (ImportError, ValueError): return False


def probe():
    out = {}
    for h in HOSTS:
        r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-I", "-m", "4", "-w", "%{http_code}", h],
                           capture_output=True, text=True)
        out[h.split("//")[1]] = r.stdout.strip() not in ("", "000")
    return out


def selftest():
    sheet = ("## 2 · Змінні\n\n```text\nA_TOKEN=<…>\nLENS_PROFILE=1\n```\n\n## 3 · Setup\n\n```bash\n"
             "cat > ~/.claude/settings.json <<'JSON'\n{\"hooks\":{\"Stop\":[]}}\nJSON\n```\n")
    env, st, net = {"A_TOKEN": "s3cr3t-value", "LENS_PROFILE": "1"}, '{"hooks":{"Stop":[]}}', {"github.com": True}
    cases = [("усе ≡ аркушу → ✓", env, st, net, 0, None),
             ("бракує змінної → ⚠ з рядком для вставки", {"LENS_PROFILE": "1"}, st, net, 1, "`A_TOKEN=<…>`"),
             ("setup script старий → ⚠ замінити §3", env, '{"hooks":{}}', net, 1, "замінити §3"),
             ("settings.json нема → ⚠ setup script не спрацював", env, None, net, 1, "не спрацював"),
             ("мережа впала → ⚠", env, st, {"github.com": False}, 1, "мережа"),
             ("LENS_PROFILE=0 → ⚠", dict(env, LENS_PROFILE="0"), st, net, 1, "LENS_PROFILE не 1"),
             ("інструмента з §4 нема → ⚠", env, st, net, 1, "інструментів нема"),
             ("модуль Python з §4 є (`json`) → не ⚠", env, st, net, 0, None)]
    sc = "pip install -q x || true\n"
    def vsheet(ver="v8", date="09.12.2026", body=sc, hv=None, hd=None):
        line = f"echo '{ver} · {date} · #{hv or body_hash(body)}' > ~/.claude/lens-setup-version   # версія\n"
        return f"## 3 · Setup script, {hd or ver} ({date}: тест)\n\n```bash\n{line}{body}```\n", f"{ver} · {date} · #{hv or body_hash(body)}"
    good, live = vsheet()
    vcases = [("версія: аркуш ≡ живому → ✓ setup v8", good, live, 0, None),
              ("версія: скрипт змінено, хеш старий → ⚠ «версію не піднято» з --stamp v9", vsheet(hv="0" * 8)[0], live, 2, "--stamp v9"),
              ("версія: заголовок §3 v7, рядок v8 → ⚠ «піднімаються разом»", vsheet(hd="v7")[0], live, 1, "разом"),
              ("версія: живе без рядка версії → ⚠ «старший за аркуш»", good, None, 1, "старший"),
              ("версія: живе v7 ≠ аркушу v8 → ⚠", good, "v7 · 01.12.2026 · #12345678", 1, "≠ аркушу")]
    sheet_tools = sheet + "\n## 4 · Інструменти\n\n- `no-such-tool-xyz` — тест\n"
    bad = 0
    for name, e, s, n, want_n, want_s in cases:
        sh = sheet_tools if name.startswith("інструмента") else sheet + "\n## 4 · Інструменти\n\n- `json` — модуль\n" if name.startswith("модуль") else sheet
        w, o = check(sh, e, s, n)
        good = (len(w) == want_n and (want_s is None or any(want_s in x for x in w))
                and not any("s3cr3t-value" in x for x in w + o))   # значення секрету — ніколи у виводі
        bad += not good
        print(("✓ " if good else "✗ ") + name)
    for name, sh, lv, want_n, want_s in vcases:
        w, o = version(sh, lv)
        good = len(w) == want_n and (want_s is None or any(want_s in x for x in w)) and (want_n or o == "setup v8 (09.12.2026)")
        bad += not good; print(("✓ " if good else "✗ ") + name)
    cases = cases + vcases
    print(f"─── env_drift selftest: {len(cases) - bad}/{len(cases)} ───")
    return 1 if bad else 0


def main():
    a = sys.argv[1:]
    if a[:1] == ["selftest"]:
        return selftest()
    sheet = a[a.index("--sheet") + 1] if "--sheet" in a else os.path.join(HERE, "ENVIRONMENT.md")
    sp = os.path.expanduser("~/.claude/settings.json")
    st = open(sheet, encoding="utf-8").read()
    if "--stamp" in a:
        import datetime
        v = a[a.index("--stamp") + 1]; s = script_of(st) or ""
        print(f"echo '{v} · {datetime.date.today():%d.%m.%Y} · #{body_hash(s)}' > ~/.claude/lens-setup-version   # версія для env_drift — щоразу з §3")
        return 0
    w, o = check(st, os.environ, open(sp, encoding="utf-8").read() if os.path.exists(sp) else None, probe(),
                 open(LIVE_VER, encoding="utf-8").read() if os.path.exists(LIVE_VER) else None)
    name = os.path.relpath(sheet); ver = next((x[2:] for x in o if x.startswith("✓ setup v")), "")
    print(f"середовище ≡ аркушу ({name}) ✓" + (f" · {ver}" if ver else "") if not w else f"⚠ середовище ≠ аркушу ({len(w)}) — {name}")
    for l in w + ([] if "--short" in a else o):
        print("  " + l)
    return 0


if __name__ == "__main__":
    sys.exit(main())
