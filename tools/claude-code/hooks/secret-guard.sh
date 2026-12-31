#!/usr/bin/env bash
# живе доки: репо Lens пишуть агенти Claude Code, а ядро публічне. Дім — lens-governance:tools/claude-code/hooks/ (HOOK-2 (4), ядро SYN1_0912, 09.12.2026).
# secret-guard — значення секрету не потрапляє в запис (PreToolUse: Write · Edit · Bash — їх пропускає диспетчер `lens-hooks.sh`).
# Чому: `tools/claude-code/hooks/commit_files.py` ловить приватний ключ і файл-секрет за іменем лише на коміті; значення токена,
#   вставлене у файл чи в команду, не ловило ніщо (HOOK-2 (4), відкладено 06.12; 💡 агента 09.12, «так, бери» Konst).
# Суд (тиша при будь-якому сумніві щодо значення; а збій самого гачка — Traceback чи ненульовий вихід — диспетчер перетворює на deny, HOOK-8):
#   ① значення змінних середовища з іменем-секретом (TOKEN · SECRET · PASSWORD · PASSWD · API_KEY · ACCESS_KEY · PRIVATE_KEY; не *_FILE · *_KEYS · *_PATH ·
#      *_DIR · *_URL · *_FACT), ≥ 16 знаків, без пробілів і не шлях (багаторядковий PEM — ні: його ловить коміт, `commit_files.py` п. 4) — дослівно у вмісті запису / тексті команди → deny. Згадка `$GH_TOKEN` — не значення, тиша.
#   ② шаблони токенів провайдерів (GitHub ghp_/gho_/ghu_/ghs_/ghr_/github_pat_ і новий ghs_<APPID>_<JWT> (github.blog 24.04.2026) · Anthropic sk-ant- · AWS AKIA · Slack xox? · GitLab glpat-);
#      заглушка (8+ однакових знаків поспіль: ghp_XXXX…) — тиша.
#   Повідомлення називає ім'я змінної чи провайдера й перші 4 знаки — значення не друкує ніколи.
# Практика (09.12.2026): PreToolUse на Write|Edit + окремо Bash, відмова до запису (code.claude.com/docs/en/hooks-guide · aitmpl.com/blog/security-hooks-secrets);
#   gitleaks — на коміті (dev.classmethod.jp «precommit-gitleaks-secret»). Беремо: PreToolUse на запис і команду, шаблони провайдерів.
#   Не беремо: gitleaks як залежність (у середовищі нема, ставити щостарту — вага). Своє: звірка зі значеннями змінних — майже без хибних.
# Секрет, що приходить через проксі сесії (його значення в змінних нема), агент не бачить — і засвітити не може (прийнятий ризик).
# Запуск: bash secret-guard.sh pre < hook.json → deny-JSON або нічого · bash secret-guard.sh selftest (SG_INJECT=1 — суд «завжди мовчить» → ✗)
# Вхід — stdin, не змінна середовища: одна змінна в Linux ≤ 128 КБ, більший запис давав E2BIG — python не стартував, запис проходив (аудит sonnet 09.12).
export SG_MODE="${1:-pre}" SG_SELF="${BASH_SOURCE[0]}"
exec python3 <(cat <<'PY'
import json, os, re, subprocess, sys, traceback

NAME = re.compile(r'(TOKEN|SECRET|PASSWORD|PASSWD|API_KEY|ACCESS_KEY|PRIVATE_KEY)', re.I)
NOT_NAME = re.compile(r'_(FILE|KEYS|PATH|DIR|URL|FACT)$', re.I)
PROVIDERS = [('GitHub', r'\b(?:gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{60,})\b|\bghs_\d+_[A-Za-z0-9_.-]{40,}'),
             ('Anthropic', r'\bsk-ant-[A-Za-z0-9_-]{20,}'),
             ('AWS', r'\bAKIA[0-9A-Z]{16}\b'),
             ('Slack', r'\bxox[baprs]-[A-Za-z0-9-]{10,}'),
             ('GitLab', r'\bglpat-[A-Za-z0-9_-]{20,}')]
DUMMY = re.compile(r'(.)\1{7,}')


def secrets(env):
    return [(k, v) for k, v in env.items() if NAME.search(k) and not NOT_NAME.search(k) and len(v) >= 16 and not v.startswith('/') and not re.search(r'\s', v)]


def texts(d):
    t = d.get('tool_input') or {}
    out = [t.get(k) for k in ('content', 'new_string', 'command') if isinstance(t.get(k), str)]
    return '\n'.join(out)


def verdict(d, env):
    if os.environ.get('SG_INJECT') == '1': return None
    s = texts(d)
    if not s: return None
    for k, v in secrets(env):
        if v in s: return f"значення змінної {k} (починається «{v[:4]}…»)"
    for name, pat in PROVIDERS:
        for m in re.finditer(pat, s):
            if not DUMMY.search(m.group(0)): return f"токен {name} (починається «{m.group(0)[:4]}…»)"
    return None


def deny(why):
    return json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
        "permissionDecisionReason": f"Секрет у записі — зупинено (HOOK-2 (4), secret-guard): {why}. Як далі: заміни значення ім'ям змінної "
        "(`$ІМ'Я` у команді; у файлі — лише назва), повтори запис. Профіль Konst: секрет — ніколи в репо, коді, логах (ядро ще й публічне). "
        "Значення вже засвітилось у розмові — скажи Konst: ключ під заміну. Хибне (це не секрет) — вердикт у "
        "`tools/claude-code/hooks/HOOK_JOURNAL.md` §1 (ядро) + тест у `secret-guard.sh selftest`, тоді правка гачка."}}, ensure_ascii=False)


def selftest():
    tok = 'gh' + 'p_' + 'a1B2c3D4' * 4 + 'e5F6'            # 36 знаків після префікса — збирається тут, у файлі шаблону нема
    env = {'GH_TOKEN': 'Zq' + '9x7Wv5Tt3Rr1Pp0Oo8', 'CLAUDE_SESSION_INGRESS_TOKEN_FILE': 'token-file-name-not-a-path',
           'MY_API_KEYS': 'some-long-list-value-here', 'SHORT_TOKEN': 'abc'}
    W = lambda c: {'tool_name': 'Write', 'tool_input': {'file_path': 'x.md', 'content': c}}
    B = lambda c: {'tool_name': 'Bash', 'tool_input': {'command': c}}
    cases = [('значення GH_TOKEN у Write → deny', W('key = ' + env['GH_TOKEN']), True),
             ('значення GH_TOKEN у Bash (heredoc) → deny', B("cat > f <<'E'\n" + env['GH_TOKEN'] + "\nE"), True),
             ('значення в Edit new_string → deny', {'tool_name': 'Edit', 'tool_input': {'new_string': 'a ' + env['GH_TOKEN']}}, True),
             ('новий формат ghs_<APPID>_<JWT> (github.blog 24.04.2026) → deny', W('gh' + 's_123456_' + 'eyJhbGciOi.' + 'Jxa1B2c3D4' * 5 + '.sig_Q9w8E7'), True),
             ('згадка $GH_TOKEN у команді → тиша', B('curl -H "Authorization: Bearer $GH_TOKEN" https://api.github.com'), False),
             ('ім\'я змінної в тексті → тиша', W('Ключ — лише назвою: GH_TOKEN, CLOUDFLARE_API_TOKEN.'), False),
             ('шаблон GitHub-токена (чужий ключ) → deny', W('token: ' + tok), True),
             ('заглушка ghp_XXXX… → тиша', W('gh' + 'p_' + 'X' * 36), False),
             ('значення *_FILE і *_KEYS (ім\'я-секрет, не шлях) — не секрет → тиша', W('token-file-name-not-a-path some-long-list-value-here'), False),
             ('коротке значення (< 16) → тиша', W('abc'), False),
             ('Read без вмісту → тиша', {'tool_name': 'Read', 'tool_input': {'file_path': 'x'}}, False)]
    bad = 0
    for name, d, want in cases:
        ok = (verdict(d, env) is not None) == want; bad += not ok; print(('✓ ' if ok else '✗ ') + name)
    v = verdict(W('key = ' + env['GH_TOKEN']), env) or ''
    ok = env['GH_TOKEN'] not in v and env['GH_TOKEN'] not in deny(v); bad += not ok
    print(('✓ ' if ok else '✗ ') + 'повідомлення не містить значення секрету')
    big = json.dumps(W('x' * 300_000 + ' ' + env['GH_TOKEN']))   # наскрізь через bash: 300 КБ > межі змінної середовища
    r = subprocess.run(['bash', os.environ['SG_SELF'], 'pre'], input=big, capture_output=True, text=True, env={**os.environ, 'GH_TOKEN': env['GH_TOKEN'], 'SG_MODE': 'pre'})
    ok = 'deny' in r.stdout; bad += not ok
    print(('✓ ' if ok else '✗ ') + 'запис 300 КБ із секретом через bash → deny (E2BIG, аудит 09.12)')
    n = len(cases) + 2
    print(f'─── secret-guard selftest: {n - bad}/{n} ───'); return bad == 0


if os.environ.get('SG_MODE') == 'selftest': sys.exit(0 if selftest() else 1)
try:
    d = json.loads(sys.stdin.read() or '{}')
    v = verdict(d, dict(os.environ))
    if v: print(deny(v))
except Exception:
    traceback.print_exc()   # traceback — щоб handoff_check бачив падіння гачка (аудит sonnet 09.12)
PY
)
