#!/usr/bin/env python3
# живе доки: профіль Konst кладе гачок старту з репо (LENS_PROFILE=1, tools/claude-code/ACCOUNT_MOVE.md п.1-а/1-б). Дім — lens-governance:tools/claude-code/hooks/.
"""Профіль у контекст сесії — частинами, кожна ≤ стелі Claude Code.

Подія (22.10.2026, Routes S1, питання Konst «якщо профіль більший за 10 тисяч — він обрізається?»): так. Claude Code
кожен рядок additionalContext понад 10 000 знаків ховає у файл і дає Claude лише прев'ю на 2 000 знаків, «and doesn't ask
it to read the file» (code.claude.com/docs/en/hooks «JSON output», 22.10.2026). Профіль із шапкою — 12 198 знаків: з
LENS_PROFILE=1 сесії бачили лише прев'ю. Кожен рядок міряється окремо — тож частина 1 іде в SessionStart, частина 2 —
у перше повідомлення Konst (UserPromptSubmit); після стиснення розмови SessionStart(compact) повторює обидві.
Шапка файла (до «```text»: правка, розмір, версія, «де діє») у сесію не йде — це довідка для того, хто правит профіль, не правило
роботи (−3 044 знаки щосесії; 💡 аудиту v23, вирок агента 25.11.2026 — Konst делегував); її єдине правило агентові — рядком у HEAD.

  python3 profile_parts.py 1|2            — текст частини (різ — по межі рядка, частина 1 ≤ PART1)
  python3 profile_parts.py merge '<json>' — stdin: частина 2; аргумент: вивід інших гачків prompt (може бути порожнім) → один JSON
  python3 profile_parts.py test           — зуби: обидві частини ≤ CAP, разом ≡ повному тексту, різ по рядку
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILE = os.path.join(HERE, "..", "PROFILE.md")
CAP, PART1 = 10000, 9000      # стеля Claude Code · запас частині 1 під заголовок; частині 2 — під текст інших гачків prompt
ROOM = 4500                   # запас частини 2 під текст інших гачків першого повідомлення (блок старту; аудит v28, було 1500)
HEAD = ("ПРОФІЛЬ KONST (з репо ядра, бо поле профілю цього акаунта — лише ядро або чуже; діє як user preferences — "
        "мова, цикл, звіт, маркер; шапка — у lens-governance:tools/claude-code/PROFILE.md: правиш профіль чи Konst кинув текст поля "
        "акаунта — звір із файлом). Частина {n}/2{tail}:\n\n")


def full():
    return open(PROFILE, encoding="utf-8").read()


def body(t=None):
    """Те, що йде в сесію: від «```text» до кінця (шапка — лише у файлі); нема маркера — увесь текст."""
    t = full() if t is None else t; i = t.find("\n```text")
    return t[i + 1:] if i >= 0 else t


def split(t, limit=PART1):
    lines, a, n = t.splitlines(keepends=True), [], 0
    head = len(HEAD.format(n=1, tail=" — продовження в першому повідомленні Konst"))
    for l in lines:
        if n + len(l) + head > limit:
            break
        a.append(l); n += len(l)
    return "".join(a), "".join(lines[len(a):])


def part(k, t=None):
    p1, p2 = split(body(t))
    return (HEAD.format(n=1, tail=" — продовження в першому повідомленні Konst") + p1) if k == 1 else \
           (HEAD.format(n=2, tail=" (початок — у контексті старту сесії)") + p2)


def merge(p2, other):
    ctx = ""
    try:
        ctx = json.loads(other)["hookSpecificOutput"].get("additionalContext", "") if other.strip() else ""
    except Exception:
        ctx = ""
    # стелю 10 000 з позначкою тримає finish диспетчера (HOOK-8 а9): тут мовчки не ріжемо
    return json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit",
                       "additionalContext": p2 + ("\n\n" + ctx if ctx else "")}}, ensure_ascii=False)


VER = re.compile(r"> версія: \*\*v\d+\*\* · \d\d\.\d\d\.\d{4} · аудит класу 2 — (?:\d\d\.\d\d\.\d{4}|борг)")   # «борг» — аудит ще не пройдено (AE S142: дату не вигадувати)


def version_ok(t):
    """AE S141 (аудит пакет 1, обидві моделі; 5-й раз): історія версій росте в шапці. Рядок версії до першої «. » —
    лише «**vN** · дата · аудит класу 2 — дата»; історія — kernel/Lens_AUDIT.md і git log."""
    v = [l for l in t.splitlines() if l.startswith("> версія:")]
    if len(v) != 1: return False
    head, _, rest = v[0].partition(". ")
    # аудит S154 (обидві моделі, 6-й раз): історія після першої «. » проходила — друге речення дозволене лише «Історія версій…»
    # HOOK-8 c1: і дописане ПІСЛЯ вказівника — без номера версії й дати
    return bool(VER.fullmatch(head)) and (not rest or rest.startswith("Історія версій") and not re.search(r"\bv\d+\b|\d\d\.\d\d\.\d{4}", rest))


def test():
    t, bad = full(), 0
    p1, p2 = part(1, t), part(2, t)
    a, b = split(body(t))
    checks = [(f"частина 1 ≤ {CAP} знаків ({len(p1)})", len(p1) <= CAP),
              (f"частина 2 + текст інших гачків ≤ {CAP} ({len(p2)} + запас {CAP - len(p2)})", len(p2) <= CAP - ROOM),
              ("разом ≡ тілу профілю від «```text» (нічого не загублено)", a + b == body(t) and body(t).startswith("```text")),
              ("шапка файла в сесію не йде (−3 тис. знаків)", "> **Розмір:**" not in p1 + p2 and "```text" in p1),
              ("різ — по межі рядка", a.endswith("\n") or not b),
              ("зуби: профіль 25 000 знаків → частина 2 понад стелю ловиться", len(part(2, "x\n" * 12500)) > CAP - ROOM),
              ("рядок версії — лише поточна версія (без історії в шапці)", version_ok(t)),
              ("зуби: історія в рядку версії ловиться", not version_ok(t.replace("> версія: **v", "> версія: **v0** · 01.01.2026 (стара) · **v", 1))),
              ("зуби: історія другим реченням рядка версії ловиться (аудит S154)", not version_ok(t.replace(". Історія версій", ". Правки vN — щось (S1). Історія версій", 1))),
              ("HOOK-8 c1: стара версія після вказівника історії ловиться", not version_ok(t.replace("стереже `profile-test`).", "стереже `profile-test`). Стара версія: v33.", 1))),
              ("merge: частина 2 + інший гачок → один JSON, обидва тексти", "ІНШЕ" in merge("P2", json.dumps({"hookSpecificOutput": {"additionalContext": "ІНШЕ"}})))]
    for name, ok in checks:
        bad += not ok; print(("✓ " if ok else "✗ ") + name)
    print(f"─── profile_parts test: {len(checks) - bad}/{len(checks)} ───")
    return 1 if bad else 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["test"]:
        sys.exit(test())
    if a[:1] == ["merge"]:
        print(merge(sys.stdin.read(), a[1] if len(a) > 1 else "")); sys.exit(0)
    print(part(int(a[0]) if a else 1), end="")
