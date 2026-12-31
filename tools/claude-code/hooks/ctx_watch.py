#!/usr/bin/env python3
# ctx_watch.py · гачок ядра (чернетка FAB-2 AE S140 `AE-Simulator:docs/fab/drafts/ctx_watch.py` → перенесено AE S141, «так» Konst 12.11.2026, В-352)
# живе доки: діє правило «ревізія на порозі, стиснення — автоматичне» (`tools/claude-code/CLAUDE_CODE.md` «Практики»; /compact агент не просить — Konst 21.11, підтверджено 24.11) і поріг контексту нічної зміни (`tools/claude-code/NIGHT_SHIFT.md` §3);
#   виклик — диспетчер `hooks/lens-hooks.sh` (UserPromptSubmit · PostToolUse: після `git commit` — завжди, після будь-якого інструмента — на перетині порога · SessionStart compact).
# Що робить: лічить контекст із журналу сесії й каже, коли пора ревізія — раніше, ніж Claude Code стисне сам. Нічого не блокує («тінню», FAB-2 рядок 4).
#   контекст = остання відповідь основної гілки: usage.input + cache_read + cache_creation (формула statusline). Звірено AE S141: 371 612 проти
#     preTokens 371 723, які Claude Code записав на стисненні; get_session → context_usage у ту саму мить казав 158 731 — відстає, для порогів не годиться.
#   поріг стиснення T = PCT/100 × (W − 20 000): W — CLAUDE_CODE_AUTO_COMPACT_WINDOW (без неї — 1 000 000), PCT — CLAUDE_AUTOCOMPACT_PCT_OVERRIDE
#     (у хмарі 92 ставить платформа, серед змінних середовища Konst його нема). Звірено з get_session → autocompact_state.threshold на двох точках
#     (AE S141): W 1 млн → 901 600 · W 450 тис. → 395 600 (effective_window 430 000).
#   поріг ревізії R = T − найбільший крок − 25 000 (ціна самої ревізії; AE S145, В-373: було 15 000 — заміряно ≥ 24 тис.: ревізія з ✗ почалась ≈ 372 тис.
#   і не закінчилась до автостиснення на 396 тис.). Крок — приріст контексту між двома `git commit` після останнього стиснення,
#     не менше 55 000 (найбільший крок AE S141 — 55 400). Ⓘ «на межі предмета» — від min(250 000, R − 70 000).
# Вироки: на повідомлення Konst — завжди рядок «контекст · % вікна · ревізія на · стиснень у сесії» (з нього маркер, В-353) або ⓘ межа предмета · ⚠ ревізія зараз ·
#   ⚠ кеш холодний (пауза > TTL при ≥ 250 тис.); після коміту — лише ⚠; лік стиснень (compact_boundary) ≥ 2 / ≥ 3 → вимога переїзду (вдень · вночі).
# Ліміти (В-364 п. 2 AE, «так» Konst з підсиленням 13.11.2026): до рядка на повідомлення Konst — «ліміти ЧЧ:ХХ: 5 год X · тиждень Y (сесія: +…)».
#   Джерело — лише результати list_events (rate_limit_event) у журналі сесії: гачок сам лімітів не бачить, тому це ОСТАННІЙ ЗАМІР агента з часом, не «живі» цифри;
#   замір > 60 хв або вікно 5 год уже скинулось → «зміряй», старих цифр не показує; «сесія» — різниця від першого заміру в тому ж вікні (ціна кроку — різницею);
#   стиснення не губить (той самий журнал); пороги нічної зміни — NIGHT_SHIFT.md §3, тут не дублюються. Звірено AE S144: list_events 0,10 · 0,25 о 00:33 ≡ застосунок «Використання» 10 % · 25 % о 00:27.
# Після стиснення (AE S144): перше повідомлення Konst ще без відповіді агента → рядок «≈ переказ + постійна база» замість тиші (база — BASE).
# Запуск: echo '<json гачка>' | python3 ctx_watch.py hook   ·   python3 ctx_watch.py line [журнал]   ·   python3 ctx_watch.py selftest
import datetime, glob, json, os, re, sys, time, tempfile

RESERVE_OUT, STEP_MIN, REV_COST, SOFT, TTL_S = 20_000, 55_000, 25_000, 250_000, 3600
CAP_DAY, CAP_NIGHT = 2, 3
LIM5, LIM7 = 0.85, 0.97   # REV-8 Р5 (Sonnet B7 ⟂ Sol 10): пороги ліміту — у коді (CLAUDE_CODE.md «Вікно ліміту»: важкий крок ≈ 9 % 5 год → 0,85; тиждень — формула ≈ 0,97;
                          #   аудит Terra S82 №3: було 0,90 — це нічний поріг NIGHT_SHIFT.md §3, денне правило він бив). Ніч — текстом NIGHT_SHIFT §3 (прапорця ночі машина не має).
STALE_S = 3600     # В-364 п. 2 (б): замір лімітів старший за годину — «зміряй»
BASE = 80_000      # постійна база контексту (AE S144, застосунок «Використання» після стиснення № 2: 95,5 тис. = інструменти MCP 35,2 · системні 20,8 · CLAUDE.md двох репо 11,5 ·
                   #   навички 5,6 · системний промпт 5,6 · інструкції MCP 1,5 + переказ і профіль ≈ 15; відкладені інструменти (108 тис.) у вікно не входять)   # стиснень на сесію до переїзду: вдень · у нічну зміну (В-353, `tools/claude-code/CLAUDE_CODE.md` «Скільки стиснень»)

def limits(env=os.environ):
    w = int(env.get('CLAUDE_CODE_AUTO_COMPACT_WINDOW') or 1_000_000); pct = int(env.get('CLAUDE_AUTOCOMPACT_PCT_OVERRIDE') or 92)
    return w, int(pct * (w - RESERVE_OUT) / 100)

def ctx_of(u): return u.get('input_tokens', 0) + u.get('cache_creation_input_tokens', 0) + u.get('cache_read_input_tokens', 0)

def read(path):
    """→ (останній запит (час, usage) | None, найбільший крок між комітами після останнього стиснення)."""
    last, commits, seen = None, [], set(); read.boundary = {}; read.comp = 0; read.ttl = TTL_S
    for ln in open(path, encoding='utf-8', errors='replace'):
        try: r = json.loads(ln)
        except ValueError: continue
        if r.get('subtype') == 'compact_boundary': last, commits, read.boundary = None, [], r.get('compactMetadata') or {}; read.comp += 1; continue
        if r.get('isSidechain'): continue
        m = r.get('message') if isinstance(r.get('message'), dict) else {}
        u = m.get('usage')
        if r.get('type') == 'assistant' and u:
            last = (r.get('timestamp'), u); cc = u.get('cache_creation') or {}   # В-377 Б: тривалість кешу — з останньої відповіді, що його писала
            if os.environ.get('CTX_INJECT') != '1':   # зуб selftest: тип кешу не читається → «5 хв» зникає
                if cc.get('ephemeral_1h_input_tokens', 0) > 0: read.ttl = 3600
                elif cc.get('ephemeral_5m_input_tokens', 0) > 0: read.ttl = 300
            for c in m.get('content') or []:
                if isinstance(c, dict) and c.get('type') == 'tool_use' and c.get('id') not in seen and 'git commit' in str((c.get('input') or {}).get('command', '')):
                    seen.add(c.get('id')); commits.append(ctx_of(u))
    step = max([b - a for a, b in zip(commits, commits[1:]) if b > a] + [0])
    return last, step

def ts_of(iso): return datetime.datetime.fromisoformat(iso.replace('Z', '+00:00')).timestamp()

def rates(path):
    """В-364 п. 2 (а): заміри лімітів з результатів list_events у журналі → [(час, 5 год, скид 5 год, тиждень, скид тижня)], упорядковано за ЧАСОМ ПОДІЇ
    (не за порядком у журналі: list_events з курсором повертає старі події пізніше за нові — AE S144)."""
    out = {}
    try:
        for ln in open(path, encoding='utf-8', errors='replace'):
            if 'unifiedWindows' not in ln: continue   # швидкий відсів: журнал — мегабайти
            try: r = json.loads(ln)
            except ValueError: continue
            if r.get('type') != 'user' or r.get('isSidechain'): continue
            for c in (r.get('message') or {}).get('content') or []:
                if not isinstance(c, dict) or c.get('type') != 'tool_result': continue
                cc = c.get('content'); texts = [x.get('text', '') for x in cc if isinstance(x, dict)] if isinstance(cc, list) else [str(cc)]
                for t in texts:
                    try: data = (json.loads(t).get('ccr') or {}).get('data') or []
                    except (ValueError, AttributeError): continue
                    for e in data:
                        i = ((e.get('rate_limit_event') or {}).get('internal_anthropic_catchall') or {}).get('rate_limit_info') or {}
                        w = i.get('unifiedWindows') or {}; f, s = w.get('five_hour') or {}, w.get('seven_day') or {}
                        if 'utilization' in f and 'utilization' in s and e.get('created_at'):
                            out[e['created_at']] = (ts_of(e['created_at']), f['utilization'], f.get('resetsAt', 0), s['utilization'], s.get('resetsAt', 0))
    except OSError: return []
    return sorted(out.values())

def kyiv(t):
    try:
        from zoneinfo import ZoneInfo; return datetime.datetime.fromtimestamp(t, ZoneInfo('Europe/Kyiv')).strftime('%H:%M')
    except Exception: return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime('%H:%M UTC')

def lim(path, now):
    """Хвіст рядка: останній замір лімітів (київський час) і різниця за сесію — або «зміряй»."""
    rs = rates(path) if path and os.path.exists(path) else []
    if not rs: return ' · ліміти: заміру нема — list_events kinds ["rate_limit_event"]'
    t, f, fr, s, sr = rs[-1]; d = lambda x: f'{x:.2f}'.replace('.', ',')
    if now >= fr > 0: return f' · ліміти: замір {kyiv(t)} застарів (вікно 5 год скинулось о {kyiv(fr)}) — зміряй (list_events)'
    if now - t > STALE_S: return f' · ліміти: замір {kyiv(t)} застарів ({(now - t) / 60:.0f} хв) — зміряй (list_events)'
    w5 = [x for x in rs if x[2] == fr][0][1]; w7 = [x for x in rs if x[4] == sr][0][3]
    if now >= sr > 0: return f' · ліміти {kyiv(t)}: 5 год {d(f)} · тиждень — зміряй (вікно тижня вже скинулось; це вікно 5 год +{d(f - w5)}; скид 5 год {kyiv(fr)})'   # HOOK-8 c7
    return f' · ліміти {kyiv(t)}: 5 год {d(f)} · тиждень {d(s)} (сесія: тиждень +{d(s - w7)}; це вікно 5 год +{d(f - w5)}; скид 5 год {kyiv(fr)})'

def marker(path, now, why='<причина>'):
    """Маркер — останній блок звіту, зібраний машиною (Konst S147: «щоб я не шукав його в тексті відповіді»): список, рядок на показник —
    зліва плашка інлайн-коду однакової ширини (смуга + відсоток), справа пояснення; погляд іде вниз одним стовпчиком.
    КАТАЛОГ ВИГЛЯДІВ (проба на iPhone, Konst 24.11.2026, ядро AUDIT) — щоб наступна зміна почалась з готового, а не з нуля:
      А таблиця «плашка | пояснення» — читається легко, «надто масивно» (5–6 рядків екрана щовідповіді);
      Б стовпчик-список «плашка — пояснення» — ОБРАНО: «за один погляд сканую всі показники», ієрархія;
      В один рядок, кожне число плашкою — «очима бігати вліво-вправо»; до 24.11 — один рядок, плашка лише контексту (v23);
      до v23 — 12 клітинок █▓░ одним рядком зі словом «ctx» і емодзі — «зайвий шум, слова інструменту».
    Посилення Б (24.11): усі плашки однієї ширини (15 знаків) — пояснення стоять рівно; 5 год і тиждень — теж смугою: відсотки порівнюються
    оком (практика рядків стану Claude Code — смуги 5h / 7d зі скидом поруч: github dantereve/claude-code-usage-statusline, leeguooooo/
    claude-code-usage-bar, 24.11.2026; кольору markdown не має — тривога жирним). Дешева розвідка нового вигляду: намалювати 2–3 варіанти
    прямо в чаті → скрін Konst з iPhone → вибір; смуга — Block Elements (█ і восьмі ▏…▉: найширша підтримка шрифтів; ▰▱ / ■□ — ризик
    у мобільних шрифтах), порожнє — пробіли (фон плашки = доріжка).
    Тривога — жирним поясненням: ліміт ≥ 0,75 (поріг allowed_warning API), контекст ≥ порогу ревізії. Замір лімітів старший за 10 хв —
    з часом заміру; за годину — «зміряй» (24.11: старий замір 48 % показано, коли API вже давав 0,90)."""
    n = numbers(path); pct = n['ctx'] * 100 // n['w'] if n['w'] else 0
    def plate(p):
        c = min(p, 100) * 10 / 100; f = int(c); part = ' ▏▎▍▌▋▊▉'[int((c - f) * 8)] if f < 10 else ''
        return f"`{('█' * f + part).rstrip().ljust(10)} {f'{p}%':>4}`"
    def text(t, x): return f"**{t}**" if x else t
    rows = [f"- {plate(pct)} " + text('контекст — пора ревізія' if n['w'] and n['ctx'] >= n['r'] else 'контекст', n['w'] and n['ctx'] >= n['r']) + f" · {why}"]
    rs = rates(path) if path and os.path.exists(path) else []
    if rs and now - rs[-1][0] <= STALE_S and not (now >= rs[-1][2] > 0):
        t, f5, r5, w7, r7 = rs[-1]
        try:
            from zoneinfo import ZoneInfo; day = ['пн', 'вт', 'ср', 'чт', 'пт', 'сб', 'нд'][datetime.datetime.fromtimestamp(r7, ZoneInfo('Europe/Kyiv')).weekday()] + ' '
        except Exception: day = ''
        old = f" (замір {kyiv(t)})" if now - t > 600 else ''
        rows.append(f"- {plate(round(f5 * 100))} " + text(f"5 год · скид {kyiv(r5)}", f5 >= 0.75) + old)
        rows.append(f"- `{'?':>15}` тиждень — зміряй" if now >= r7 > 0 else f"- {plate(round(w7 * 100))} " + text(f"тиждень · скид {day}{kyiv(r7)}", w7 >= 0.75) + old)
    else: rows.append(f"- `{'?':>15}` ліміти — зміряй")
    cc = cache(n, now)
    if cc: rows.append(f"- `{('до ' + cc.split('теплий до ≈', 1)[1].split(' ')[0]) if 'теплий до' in cc else 'холодний':>15}` кеш" + ('' if 'теплий до' in cc else ' — перший запит перепише контекст'))
    return '\n'.join(rows)

def numbers(path, env=os.environ):
    last, step = read(path) if path and os.path.exists(path) else (None, 0)
    w, t = limits(env); step = max(step, STEP_MIN); r = t - step - REV_COST
    return dict(path=path, wset=bool(env.get('CLAUDE_CODE_AUTO_COMPACT_WINDOW')), last=last, ctx=ctx_of(last[1]) if last else 0, w=w, t=t, r=r, soft=min(SOFT, r - 70_000), step=step, comp=getattr(read, 'comp', 0) if last or path else 0,
                post=(getattr(read, 'boundary', {}) or {}).get('postTokens', 0) if path else 0, ttl=getattr(read, 'ttl', TTL_S) if last else TTL_S)

def cache(n, now):
    """В-377 Б (Konst S146: «знати наперед, до котрої відповідь дешевша»): «кеш 1 год: теплий до ≈HH:MM (Київ)» = остання відповідь основної гілки
    (будь-якого типу — і та, що на фонову задачу) + TTL її кешу. Рядок приходить на повідомлення Konst і після коміту, тож похибка — хвилини: «≈».
    Кожне читання кешу продовжує йому життя (platform.claude.com «Prompt caching», 14.11.2026 — В-377 AE) — тому від останньої відповіді, не від першої."""
    if not n['last']: return ''
    until = ts_of(n['last'][0]) + n['ttl']; lab = '1 год' if n['ttl'] >= 3600 else f"{n['ttl'] // 60} хв"; t = kyiv(until)
    z = '' if 'UTC' in t else ' (Київ)'
    return f" · кеш {lab}: теплий до ≈{t}{z}" if now < until else f" · кеш {lab}: холодний з ≈{t}{z} — перший запит перепише контекст"


def cap(n):
    c = n['comp']
    if c >= CAP_NIGHT: return f" · ⚠ стиснень {c} ≥ {CAP_NIGHT} — переїзд на межі найближчого кроку (вдень і вночі; CLAUDE_CODE.md «Скільки стиснень»), вночі — (ревізія → ранковий звіт → стоп)"
    if c >= CAP_DAY: return f" · стиснень {c} — вдень переїзд на найближчій межі предмета — доручення Konst закрите, не пачка комітів (вночі — до {CAP_NIGHT})"
    return ''

def limit_warn(n, now):
    """REV-8 Р5: свіжий замір лімітів ≥ LIM5 (5 год) чи ≥ LIM7 (тиждень) → ⚠ «ревізія зараз» (той самий шлях, що поріг контексту: гачок додає revise()).
    Нема змінної вікна → ⚠ теж: без CLAUDE_CODE_AUTO_COMPACT_WINDOW вікно 1 млн, поріг ревізії вищий за справжнє стиснення платформи — ревізія мовчить."""
    if os.environ.get('CW_INJECT') == 'lim': return ''   # зуб: стара поведінка — пороги лише текстом
    out = []   # аудит Terra S82 №2: обидва попередження — нема змінної вікна не ховає порога ліміту
    rs = rates(n['path']) if n.get('path') and os.path.exists(n['path']) else []
    if rs and now - rs[-1][0] <= STALE_S and not (now >= rs[-1][2] > 0):
        t, f5, r5, w7, r7 = rs[-1]; d = lambda x: f'{x:.2f}'.replace('.', ',')
        if now >= r7 > 0: w7 = 0   # HOOK-8 c7: тиждень уже скинувся — старе число не поріг і не друкується
        if f5 >= LIM5 or w7 >= LIM7:
            out.append(f"⚠ ліміт {kyiv(t)}: 5 год {d(f5)} · тиждень {d(w7)} ≥ порога ({d(LIM5)} / {d(LIM7)}) — новий крок не починати: ревізія зараз → коміт → push "
                       f"(CLAUDE_CODE.md «Вікно ліміту»; вночі — NIGHT_SHIFT.md §3: далі send_later на скид {kyiv(r5)})")
    if not n.get('wset'): out.append(('⚠ ліміт: ' if not out else '') + 'змінної CLAUDE_CODE_AUTO_COMPACT_WINDOW нема — пороги ctx_watch від вікна 1 млн, ревізія може не встигнути до стиснення; задай змінну середовища (CLAUDE_CODE.md «Скільки стиснень»)')
    return ' · '.join(out)

def verdict(n, now, event):
    if not n['last']:   # AE S144: перше повідомлення після стиснення — відповіді ще нема; було тихо, Konst дивився в застосунок
        if event == 'UserPromptSubmit' and n['comp'] and n['post']:
            e = n['post'] + BASE
            return f"контекст ≈ {e // 1000} тис. (переказ {n['post'] // 1000} + постійна база ≈ {BASE // 1000}; точне — після першої відповіді) · {e * 100 // n['w']}% вікна {n['w'] // 1000} тис. · ревізія на {n['r'] // 1000} тис. · стиснень у сесії {n['comp']} (ctx_watch)" + cap(n)
        return None
    ctx, u = n['ctx'], n['last'][1]
    gap = now - datetime.datetime.fromisoformat(n['last'][0].replace('Z', '+00:00')).timestamp()
    ttl = n['ttl']
    k = lambda x: f'{x // 1000} тис.'
    tail = f"(стиснення на {k(n['t'])}, ревізія на {k(n['r'])}; найбільший крок {k(n['step'])} — ctx_watch)"
    if event == 'UserPromptSubmit' and gap > ttl and ctx >= SOFT:
        return f"⚠ кеш холодний (пауза {gap / 60:.0f} хв > {ttl // 60}) · контекст {k(ctx)} — перший запит перепише його весь. Ревізію зроблено → нова сесія зі стартового; ні → ревізія однаково (Konst 24.11) → рядок «ревізію зроблено»; /compact — рішення Konst {tail}"
    lw = limit_warn(n, now)
    if lw and ctx < n['r']: return lw + cap(n)   # HOOK-8 c8: ліміт не ховає вимогу переїзду за числом стиснень
    if ctx >= n['r']:
        return f"⚠ контекст {k(ctx)} ≥ порога ревізії — зараз: ревізія (усе в коміти, самері §0) → працюй далі: стиснення — автоматичне, /compact не проси (Konst 21.11); вночі — за NIGHT_SHIFT §3 {tail}" + cap(n)
    if event == 'UserPromptSubmit' and ctx >= n['soft']:
        return f"ⓘ контекст {k(ctx)} — на найближчій межі предмета: ревізія (стиснення прийде саме) {tail}" + cap(n)
    if event == 'UserPromptSubmit':   # В-353: рядок щоповідомлення — маркер навантаження береться з нього, без окремого виклику інструмента
        return f"контекст {k(ctx)} · {ctx * 100 // n['w']}% вікна {k(n['w'])} · ревізія на {k(n['r'])} · стиснень у сесії {n['comp']} (ctx_watch)" + cache(n, now) + cap(n)
    return None

def newest(home='~'):
    # S141: найновіший журнал — не обов'язково свій: дочірній `claude -p` (аудит) пише свій у ту саму теку → чужі числа (108 тис. і 0 стиснень
    #   замість 243 тис. і 1). Свій — за CLAUDE_CODE_SESSION_ID (= ім'я файла журналу, звірено 12.11.2026); нема — найновіший.
    sid = os.environ.get('CLAUDE_CODE_SESSION_ID', '')
    own = glob.glob(os.path.expanduser(f'{home}/.claude/projects/*/{sid}.jsonl')) if sid else []
    fs = own or glob.glob(os.path.expanduser(f'{home}/.claude/projects/*/*.jsonl'))
    return max(fs, key=os.path.getmtime) if fs else ''

def line(path):
    n = numbers(path); k = lambda x: f'{x // 1000} тис.'
    return f"контекст {k(n['ctx'])} · {n['ctx'] * 100 // n['w']}% вікна {k(n['w'])} · стиснення на {k(n['t'])} · ревізія на {k(n['r'])} (найбільший крок {k(n['step'])}) · стиснень у сесії {n['comp']}" + cache(n, time.time()) + lim(path, time.time())

GPT_RE = re.compile(r'xreview\.py\s+(?:run|ask)\b|\bcodex\s+exec\b|handoff_exam\.py\s+run\b(?![^\n]*--model\s+haiku)')
def chatgpt_used(path):
    """S82 (Konst 15.12.2026: «щоб наступний агент вмів це автоматично… доповнити наявний механізм… як з маркером»): у цьому ході (від останнього
    повідомлення Konst) агент кликав модель ChatGPT — Bash з `xreview.py run`, `codex exec` чи `handoff_exam.py run` (без `--model` — удвох; лише Haiku — ні).
    Тоді `marker` сам ставить над маркером рядок залишку ChatGPT (прапорець `--chatgpt` лишається — на випадок виклику поза Bash). Зуб — CW_INJECT=gpt."""
    if os.environ.get('CW_INJECT') == 'gpt' or not path or not os.path.exists(path): return False
    hit = False
    for ln in open(path, encoding='utf-8', errors='replace'):
        try: r = json.loads(ln)
        except ValueError: continue
        if r.get('isSidechain'): continue
        c = (r.get('message') or {}).get('content')
        if r.get('type') == 'user' and (isinstance(c, str) or (isinstance(c, list) and c and not any(isinstance(x, dict) and x.get('type') == 'tool_result' for x in c))):
            hit = False   # нове повідомлення Konst — новий хід
        elif r.get('type') == 'assistant' and isinstance(c, list):
            for x in c:
                if isinstance(x, dict) and x.get('type') == 'tool_use' and GPT_RE.search(str((x.get('input') or {}).get('command', ''))): hit = True
    return hit

def _hc():
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import handoff_check; return handoff_check

def revise():
    """REV-1 (AE S143, В-361): поріг ревізії сам запускає handoff_check revision (повний прохід + чек-лист + мітка для precompact_guard),
    раз на стан HEAD усіх репо сесії (повтор без нових комітів — короткий рядок). Помилка — рядок, не падіння гачка."""
    try:
        hc = _hc(); once = f'/tmp/lens-ctxrev-{hc.sid()}'
        t, _ = hc.revision(os.environ.get('LENS_ROOT') or '/home/user', once)
        if not t: return ' · ревізію на цьому HEAD уже дано (ctx_watch) — після виправлень і коміту дасть знову'
        # AE S154 (💡 ретро нічної зміни, «так» Konst): за порогом кожен коміт давав повний звіт ≈ 3 тис. токенів (3 рази поспіль,
        # незмінний, крім одного ✗). Повний — перший раз; далі — лише ✗ і рядки, яких не було в попередньому прогоні, + печатка.
        prev_p = once + '.txt'; prev = open(prev_p, encoding='utf-8').read() if os.path.exists(prev_p) else None
        open(prev_p, 'w', encoding='utf-8').write(t)
        body, seal = t.split('\n\n' + hc.CHECKLIST)[0], t.rstrip().splitlines()[-1]
        body, head, sheet = body.partition('\n\nАркуш рук (EXAM-3' if os.environ.get('CW_INJECT') != 'sheetcut' else '\0')   # крок 8: аркуш — цілим, поза обрізанням і «лише нове»
        sheet = head + sheet; room = 5000 - len(sheet)
        if prev is None:   # REV-8 Р3 (Sonnet B3 ⟂ Sol 6): `t[:6000]` різав хвіст — печатку й кінець CHECKLIST; тіло ріжемо, хвіст — завжди
            if os.environ.get('CW_INJECT') == 'cut': return '\n\nРЕВІЗІЯ — сама, на порозі:\n' + t[:6000]   # зуб: стара поведінка
            return ('\n\nРЕВІЗІЯ — сама, на порозі (REV-1; той самий прохід, що на слово Konst «ревізія»):\n' + body[:room]
                    + ('\n… (обрізано — повний: python3 <ядро>/tools/claude-code/handoff_check.py revision)' if len(body) > room else '') + sheet + '\n\n' + hc.CHECKLIST + '\n\n' + seal)
        old = set(prev.splitlines())
        new = [l for l in body.splitlines() if l.strip() and (l not in old or l.strip().startswith('✗')) and l != seal]
        return ('\n\nРЕВІЗІЯ на порозі — лише ✗ і нове проти попереднього прогону (повний звіт і чек-лист — '
                'python3 <ядро>/tools/claude-code/handoff_check.py revision):\n' + '\n'.join(new[:60]) + ('\n' if new else '') + (sheet.strip() + '\n' if sheet else '') + seal)
    except Exception as e: return f' · ревізія сама не запустилась ({type(e).__name__}) — python3 <ядро>/tools/claude-code/handoff_check.py revision'

def step_mark():
    """Мітка «на якому контексті поріг уже сказано» — своя на сесію."""
    return os.path.join(os.environ.get('LENS_MARK_DIR') or '/tmp', 'lens-ctxstep-' + re.sub(r'\W', '', os.environ.get('CLAUDE_CODE_SESSION_ID') or 'x'))

def hook(inp, now=None):
    """Рядок ctx_watch + EXAM-3 крок 4: за exam_auto.LEAD до порога ревізії іспит іде фоном сам (і його кінець чи збій — рядком)."""
    out = _hook(inp, now)
    ev = inp.get('hook_event_name')
    if inp.get('agent_id') or ev not in ('PostToolUse', 'UserPromptSubmit') and not (ev == 'SessionStart' and inp.get('source') == 'compact'): return out
    try:
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import exam_auto
        exam_auto.use(inp.get('session_id'))   # Sol №4: сесія — зі входу гачка
        n = numbers(inp.get('transcript_path', '')); live = n['last'] and ev != 'SessionStart'   # Sol №2: одразу після стиснення лічби контексту ще нема — кінець чи збій фону кажемо й тоді, нового не запускаємо
        x = exam_auto.tick(n['ctx'] if live else 0, n['r'], limit_warn(n, now or time.time()) if live else None)
    except Exception as e: x = f'✗ автозапуск іспиту: {e!r} — запусти руками `handoff_exam.py run`' if os.path.exists(inp.get('transcript_path') or '') else ''
    if not x: return out
    d = json.loads(out) if out else {'hookSpecificOutput': {'hookEventName': inp['hook_event_name'], 'additionalContext': ''}}
    d['hookSpecificOutput']['additionalContext'] = (d['hookSpecificOutput']['additionalContext'] + '\n\n' + x).strip(); return json.dumps(d, ensure_ascii=False)

def _hook(inp, now=None):
    ev = inp.get('hook_event_name') or 'UserPromptSubmit'
    n = numbers(inp.get('transcript_path', '')); sm = step_mark()
    if ev == 'PostToolUse' and 'git commit' not in str((inp.get('tool_input') or {}).get('command', '')):
        # Світло УЗ S7 24.12.2026: поріг 315 тис. перетнуто між комітами й повідомленнями (о 20:29), сторож озвався аж на 382 тис. (20:33) — на ревізію вже не лишилось місця.
        #   Тепер поріг ловить будь-який інструмент: перший раз — на перетині, далі — кожні REV_COST (25 тис.), щоб не шуміти. Зуб: CW_INJECT=gap — стара тиша.
        if os.environ.get('CW_INJECT') == 'gap' or not n['last'] or n['ctx'] < n['r']: return ''
        try: said = int(open(sm).read())
        except (OSError, ValueError): said = 0
        if said and n['ctx'] < said + REV_COST: return ''
    if ev != 'SessionStart' and n['last'] and n['ctx'] >= n['r']:
        try: open(sm, 'w').write(str(n['ctx']))
        except OSError: pass
    if ev == 'SessionStart':
        if inp.get('source') != 'compact': return ''
        b, k = getattr(read, 'boundary', {}), lambda x: f'{x // 1000} тис.'
        if n['last']:   # EquipLens S61 05.12: SessionStart (compact) іде раніше, ніж Claude Code допише нову межу в журнал (гачок 21:38:28.006, межа .056) — відповідь моделі після останньої межі = нова межа ще не записана: лік +1, числа старої межі не беремо
            n['comp'] += 1; v = f"Після стиснення № {n['comp']}: контекст ≈ {k(n['ctx'])} → лише переказ (межа ще не дописана в журнал; точне — у рядку ctx_watch після першої відповіді) · "
        else: v = (f"Після стиснення № {n['comp']} ({b.get('trigger', '?')}): контекст {k(b.get('preTokens', 0))} → {k(b.get('postTokens', 0))} (лише переказ; разом із постійною базою ≈ {k(b.get('postTokens', 0) + BASE)}, точне — у рядку ctx_watch після першої відповіді) · " if b else 'Після стиснення: ')
        v += \
            f"наступне стиснення на {k(n['t'])}, ревізія на {k(n['r'])} (ctx_watch). Перша відповідь — звір переказ із самері §0 і допиши в §1 рядок «стиснення N: переказ ✓ / що загубив»." + cap(n)
        if os.path.exists(sm): os.remove(sm)   # після стиснення поріг знову скаже з першого перетину
        try: os.remove(_hc().rev_mark())   # REV-1: мітка «ревізію зроблено» — до стиснення; після нього для ручного /compact потрібна нова
        except (OSError, ImportError): pass
        try:   # REV-8 Р3 (Sol 5): після стиснення перший звіт порога — знову повний, з CHECKLIST (раніше — лише дельта назавжди)
            for f_ in (f'/tmp/lens-ctxrev-{_hc().sid()}', f'/tmp/lens-ctxrev-{_hc().sid()}.txt'): os.path.exists(f_) and os.remove(f_)
        except (OSError, ImportError): pass
    else:
        v = verdict(n, now or time.time(), ev)
        if v and v.startswith(('⚠ контекст', '⚠ кеш холодний', '⚠ ліміт ')): v += revise()   # REV-8 Р5: і ліміт — «⚠ ліміт: змінної …» (без пробілу перед двокрапкою) ревізію не ганяє   # REV-1: на порозі — та сама ревізія, що й на слово Konst (і вночі: після коміту)
        if ev == 'UserPromptSubmit' and os.path.exists(inp.get('transcript_path') or ''):   # В-364 п. 2: ліміти — лише на повідомлення Konst, не після коміту
            v = (v or 'ctx_watch') + lim(inp.get('transcript_path', ''), now or time.time()) + \
                '\nмаркер (S147) — наприкінці відповіді: list_events kinds ["rate_limit_event"] → python3 <ядро>/tools/claude-code/hooks/ctx_watch.py marker "<причина>" → останнім блоком звіту як є (4 рядки, вигляд Б)'
    return json.dumps({'hookSpecificOutput': {'hookEventName': ev, 'additionalContext': v}}, ensure_ascii=False) if v else ''

def selftest():
    d = tempfile.mkdtemp(); bad = 0; total = 0; T0 = 1_800_000_000
    iso = lambda s: datetime.datetime.fromtimestamp(s, datetime.timezone.utc).isoformat().replace('+00:00', 'Z')
    def a(ctx, ago=60, commit=False, side=False, h1=True, tid='x'):
        c = [{'type': 'tool_use', 'id': f'{tid}{ctx}', 'input': {'command': 'git commit -m x'}}] if commit else []
        return {'type': 'assistant', 'isSidechain': side, 'timestamp': iso(T0 - ago), 'message': {'id': f'm{ctx}{side}', 'content': c,
                'usage': {'input_tokens': 2, 'cache_read_input_tokens': ctx - 1002, 'cache_creation_input_tokens': 1000,
                          'cache_creation': {'ephemeral_1h_input_tokens': 1000 if h1 else 0, 'ephemeral_5m_input_tokens': 0 if h1 else 1000}}}}
    def tr(name, rows):
        p = f'{d}/{name}.jsonl'; open(p, 'w').write('\n'.join(json.dumps(r) for r in rows) + '\n'); return p
    E = {'CLAUDE_CODE_AUTO_COMPACT_WINDOW': '450000', 'CLAUDE_AUTOCOMPACT_PCT_OVERRIDE': '92'}
    def case(name, ok):
        nonlocal bad, total; print(('✓ ' if ok else '✗ ') + name); bad += not ok; total += 1
    case('поріг стиснення: W 450 тис. → 395 600, W 1 млн → 901 600 (обидва = autocompact_state.threshold, AE S141)',
         limits(E)[1] == 395_600 and limits({'CLAUDE_AUTOCOMPACT_PCT_OVERRIDE': '92'})[1] == 901_600)
    os.environ.update(E, LENS_ROOT=f'{d}/empty', LENS_REV_MARK=f'{d}/revmark', LENS_MARK_DIR=d)   # REV-1: тест не ганяє ревізію справжніх репо й не ставить справжню мітку
    v = lambda p, ev='UserPromptSubmit', ago=0: verdict(numbers(p), T0 + ago, ev)
    case('120 тис., повідомлення Konst — інформаційний рядок (маркер без виклику інструмента)', (v(tr('a', [a(120_000)])) or '').startswith('контекст 120 тис. · 26% вікна'))
    case('120 тис. після коміту — тиша', v(tr('a2', [a(120_000)]), 'PostToolUse') is None)
    case('260 тис. — ⓘ межа предмета', (v(tr('b', [a(260_000)])) or '').startswith('ⓘ'))
    case('320 тис. (> 395,6 − 55 − 25 = 315,6) — ⚠ ревізія зараз', (v(tr('c', [a(320_000)])) or '').startswith('⚠ контекст'))
    case('поріг ревізії: /compact не просить (Konst 21.11 · 24.11)', '/compact не проси' in (v(tr('c', [a(320_000)])) or ''))
    p = tr('d', [a(100_000, commit=True), a(190_000, commit=True), a(300_000)])
    case('крок 90 тис. між комітами → поріг ревізії 280,6 тис.; 300 тис. — ⚠', numbers(p)['r'] == 280_600 and (v(p) or '').startswith('⚠ контекст'))
    p = tr('e', [a(100_000, commit=True), a(300_000, commit=True), {'type': 'system', 'subtype': 'compact_boundary'}, a(110_000, commit=True), a(120_000)])
    case('після стиснення кроки рахуються наново; 120 тис. — без ⚠', numbers(p)['step'] == STEP_MIN and not (v(p) or '').startswith('⚠'))
    case('відповідь субагента (isSidechain) не рахується', (v(tr('f', [a(120_000), a(390_000, side=True)])) or '').startswith('контекст 120 тис.'))
    B = {'type': 'system', 'subtype': 'compact_boundary'}
    case('2 стиснення — «переїзд на межі предмета»', 'стиснень 2 — вдень переїзд' in (v(tr('n', [a(300_000), B, a(300_000), B, a(120_000)])) or ''))
    case('3 стиснення — ⚠ переїзд і вночі', '⚠ стиснень 3' in (v(tr('o', [B, B, B, a(120_000)])) or ''))
    case('1 стиснення — без вимоги переїзду', 'переїзд' not in (v(tr('q', [B, a(120_000)])) or 'переїзд'))
    case('300 тис., пауза 70 хв — ⚠ кеш холодний', (v(tr('g', [a(300_000, ago=4200)])) or '').startswith('⚠ кеш холодний'))
    case('кеш 5 хв (кредити), пауза 6 хв — ⚠ кеш холодний', (v(tr('h', [a(300_000, ago=360, h1=False)])) or '').startswith('⚠ кеш холодний'))
    case('після коміту (PostToolUse): ⓘ мовчить, ⚠ каже', v(tr('i', [a(260_000)]), 'PostToolUse') is None and (v(tr('j', [a(330_000)]), 'PostToolUse') or '').startswith('⚠'))
    ls = lambda nm, c: hook({'hook_event_name': 'PostToolUse', 'tool_input': {'command': 'ls'}, 'transcript_path': tr(nm, [a(c)])}, T0)
    case('не коміт, під порогом (300 тис.) — тиша', ls('k0', 300_000) == '')
    case('перетин порога між комітами (не коміт, 330 тис.) — ⚠ одразу (S7: мовчав до 382 тис.)', '⚠ контекст 330 тис.' in ls('k', 330_000))
    case('повтор без приросту 25 тис. — тиша; з приростом — ⚠ знову', ls('k2', 340_000) == '' and '⚠ контекст 356 тис.' in ls('k3', 356_000))
    hook({'hook_event_name': 'SessionStart', 'source': 'compact', 'transcript_path': tr('k4', [a(120_000)])})
    case('після стиснення поріг скаже знову з першого перетину', '⚠ контекст 330 тис.' in ls('k5', 330_000))
    case('PostToolUse коміт — JSON з additionalContext', '"additionalContext"' in hook({'hook_event_name': 'PostToolUse', 'tool_input': {'command': 'git commit -m y'}, 'transcript_path': tr('l', [a(330_000)])}, T0))
    case('журналу нема — тиша', hook({'transcript_path': f'{d}/none.jsonl'}) == '')
    p = tr('m', [a(370_000), {'type': 'system', 'subtype': 'compact_boundary', 'compactMetadata': {'trigger': 'auto', 'preTokens': 371_723, 'postTokens': 14_494}}])
    o = hook({'hook_event_name': 'SessionStart', 'source': 'compact', 'transcript_path': p})
    case('SessionStart compact: «№ 1», «371 тис. → 14 тис.», пороги, вимога рядка «стиснення N»', all(x in o for x in ('№ 1', '371 тис. → 14 тис.', 'ревізія на 315 тис.', 'стиснення N')))
    q = tr('m2', [a(370_000), {'type': 'system', 'subtype': 'compact_boundary', 'compactMetadata': {'trigger': 'auto', 'preTokens': 371_723, 'postTokens': 14_494}}, a(200_000), a(396_000)])
    o = hook({'hook_event_name': 'SessionStart', 'source': 'compact', 'transcript_path': q})
    case('SessionStart compact до запису нової межі (S61): «№ 2», «≈ 396 тис.», не числа старої межі', '№ 2' in o and '396 тис.' in o and '371 тис. → 14' not in o)
    case('SessionStart startup — тиша', hook({'hook_event_name': 'SessionStart', 'source': 'startup', 'transcript_path': p}) == '')
    h = f'{d}/home'; os.makedirs(f'{h}/.claude/projects/p1'); os.makedirs(f'{h}/.claude/projects/p2')
    open(f'{h}/.claude/projects/p1/OWN.jsonl', 'w').write('x'); time.sleep(0.01); open(f'{h}/.claude/projects/p2/CHILD.jsonl', 'w').write('x')
    os.environ['CLAUDE_CODE_SESSION_ID'] = 'OWN'
    case('рядок руками: свій журнал за CLAUDE_CODE_SESSION_ID, не новіший чужий (аудит claude -p)', newest(h).endswith('OWN.jsonl'))
    # REV-1: поріг ревізії сам дає повний прохід (раз на HEAD); нижче порога — ні; після стиснення мітка ревізії знімається
    import subprocess; rt = f'{d}/root'; rp = f'{rt}/Prod'; os.makedirs(f'{rp}/docs/summary')
    open(f'{rp}/docs/summary/P_SUMMARY_X.md', 'w').write('## §0 ВІДКРИТЕ\n- x\n\n```text\nСТАРТ: x\n```\n')
    for c in (['init', '-q'], ['-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 's', '--allow-empty'], ['add', '-A'], ['-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 's2']):
        subprocess.run(['git', '-C', rp, *c], capture_output=True)
    os.environ.update(LENS_ROOT=rt, CLAUDE_CODE_SESSION_ID='REVTEST', LENS_REV_MARK=f'{d}/revmark', LENS_EXAM_AUTO_CMD='true', LENS_EXAM_MARK=f'{d}/exam.md')   # фікстура не пускає платний іспит і не пише в /tmp сесії
    for f in ('/tmp/lens-ctxrev-REVTEST', '/tmp/lens-ctxrev-REVTEST.txt'):
        if os.path.exists(f): os.remove(f)
    o1 = hook({'hook_event_name': 'UserPromptSubmit', 'transcript_path': tr('r1', [a(330_000)])}, T0); o2 = hook({'hook_event_name': 'PostToolUse', 'tool_input': {'command': 'git commit -m z'}, 'transcript_path': tr('r2', [a(330_000)])}, T0)
    case('330 тис. — ⚠ і сама ревізія: вивід handoff_check + чек-лист, мітка для сторожа стиснення', 'РЕВІЗІЯ — сама' in o1 and '— Prod' in o1 and 'Звіт Konst' in o1 and os.path.exists(f'{d}/revmark'))
    case('той самий HEAD після коміту (і вночі) — без повтору проходу, короткий рядок', 'уже дано' in o2 and 'РЕВІЗІЯ — сама' not in o2)
    case('260 тис. (ⓘ) — ревізію сама не запускає', 'РЕВІЗІЯ' not in (hook({'transcript_path': tr('r3', [a(260_000)])}, T0) or ''))
    hook({'hook_event_name': 'SessionStart', 'source': 'compact', 'transcript_path': p})
    case('після стиснення мітку ревізії знято (ручний /compact знову вимагатиме ревізію)', not os.path.exists(f'{d}/revmark'))
    [os.remove(x) for x in ('/tmp/lens-ctxrev-REVTEST', '/tmp/lens-ctxrev-REVTEST.txt') if os.path.exists(x)]
    # В-364 п. 2 (AE S144): ліміти з результатів list_events у журналі
    def le(*evs, sid=False):   # evs: (секунд до T0, 5 год, скид 5 год, тиждень)
        data = [{'created_at': iso(T0 - ago), 'rate_limit_event': {'internal_anthropic_catchall': {'rate_limit_info': {'unifiedWindows': {
                 'five_hour': {'utilization': f5, 'resetsAt': r5}, 'seven_day': {'utilization': w7, 'resetsAt': T0 + 9 * 86400}}}}}} for ago, f5, r5, w7 in evs]
        return {'type': 'user', 'isSidechain': sid, 'message': {'role': 'user', 'content': [{'type': 'tool_result', 'content': [{'type': 'text', 'text': json.dumps({'ccr': {'data': data}})}]}]}}
    R5 = T0 + 3 * 3600; os.environ['LENS_ROOT'] = f'{d}/empty'
    L = lambda rows, ago=0: hook({'transcript_path': tr('lim', rows)}, T0 + ago)
    o = L([le((7200, 0.01, R5, 0.18)), a(120_000), le((600, 0.12, R5, 0.25)), le((9000, 0.0, R5, 0.17))])
    case('ліміти: найновіший замір за часом події (не за порядком у журналі — курсор повертає старі пізніше); сесія — від першого заміру того ж вікна',
         '5 год 0,12 · тиждень 0,25' in o and 'тиждень +0,08' in o and 'це вікно 5 год +0,12' in o)
    pl = tr('lim85', [a(120_000), le((300, 0.86, R5, 0.3))])
    case('REV-8 Р5: свіжий замір 5 год 0,86 ≥ 0,85 при контексті 120 тис. → «⚠ ліміт … ревізія зараз» (зуб CW_INJECT=lim)', (v(pl, 'PostToolUse') or '').startswith('⚠ ліміт 0') or 'ревізія зараз' in (v(pl, 'PostToolUse') or ''))
    case('REV-8 Р5: замір 0,50 — тиша після коміту', v(tr('lim50', [a(120_000), le((300, 0.5, R5, 0.3))]), 'PostToolUse') is None)
    os.environ.pop('CLAUDE_CODE_AUTO_COMPACT_WINDOW'); nw = v(tr('now', [a(120_000)])); nb = v(tr('nowb', [a(120_000), le((300, 0.9, R5, 0.3))]), 'PostToolUse'); os.environ['CLAUDE_CODE_AUTO_COMPACT_WINDOW'] = '450000'
    case('REV-8 Р5: нема CLAUDE_CODE_AUTO_COMPACT_WINDOW → ⚠ про вікно 1 млн', (nw or '').startswith('⚠ ліміт: змінної'))
    case('аудит Terra №2: нема змінної вікна І ліміт 0,90 → обидва попередження, ревізія ганяється («⚠ ліміт 0…»)', (nb or '').startswith('⚠ ліміт ') and 'змінної CLAUDE_CODE_AUTO_COMPACT_WINDOW' in (nb or ''))
    case('аудит Terra №3: тиждень 0,92 удень — не поріг (LIM7 0,97)', v(tr('w92', [a(120_000), le((300, 0.3, R5, 0.92))]), 'PostToolUse') is None)
    case('замір старший за 60 хв — «зміряй», старих цифр нема', 'застарів (70 хв)' in (o := L([a(120_000), le((4200, 0.3, R5, 0.2))])) and '0,30' not in o)
    case('вікно 5 год уже скинулось — «зміряй»', 'вікно 5 год скинулось' in L([a(120_000), le((600, 0.3, T0 - 60, 0.2))]))
    case('заміру нема — підказка list_events', 'заміру нема' in L([a(120_000)]))
    case('замір субагента (isSidechain) не рахується', 'заміру нема' in L([a(120_000), le((60, 0.5, R5, 0.5), sid=True)]))
    case('після коміту ліміти не друкуються (шум уночі)', 'ліміти' not in (hook({'hook_event_name': 'PostToolUse', 'tool_input': {'command': 'git commit -m y'}, 'transcript_path': tr('lc', [a(330_000), le((60, 0.1, R5, 0.2))])}, T0) or ''))
    o = hook({'transcript_path': tr('pc', [a(300_000), {'type': 'system', 'subtype': 'compact_boundary', 'compactMetadata': {'trigger': 'manual', 'preTokens': 300_000, 'postTokens': 16_000}}])}, T0)
    case('перше повідомлення після стиснення (відповіді ще нема) — «≈ 96 тис.» замість тиші', 'контекст ≈ 96 тис.' in o and 'точне — після першої відповіді' in o)
    # В-377 Б: «кеш … теплий до ≈HH:MM» — від останньої відповіді + TTL її кешу
    c1 = v(tr('k1', [a(120_000, ago=60)])) or ''
    case('кеш 1 год: «теплий до» = остання відповідь + 60 хв, київський час', f'кеш 1 год: теплий до ≈{kyiv(T0 - 60 + 3600)}' in c1)
    case('кеш 5 хв (кредити): «теплий до» = остання відповідь + 5 хв', f'кеш 5 хв: теплий до ≈{kyiv(T0 - 60 + 300)}' in (v(tr('k2', [a(120_000, ago=60, h1=False)])) or ''))
    z = a(130_000, ago=30); z['message']['usage'].update(cache_creation_input_tokens=0, cache_creation={'ephemeral_1h_input_tokens': 0, 'ephemeral_5m_input_tokens': 0})
    case('відповідь без запису кешу (лише читання) — тип від попередньої (5 хв), час — від неї', f'кеш 5 хв: теплий до ≈{kyiv(T0 - 30 + 300)}' in (v(tr('k3', [a(120_000, ago=90, h1=False), z])) or ''))
    case('пауза > TTL при малому контексті — «холодний з», без ⚠', 'кеш 1 год: холодний з' in (o := v(tr('k4', [a(120_000, ago=4000)])) or '') and not o.startswith('⚠'))
    case('рядок руками (line) теж має «кеш … теплий до / холодний з»', 'кеш 1 год:' in line(tr('k5', [a(120_000)])))
    # S147 → 24.11 (вигляд Б): маркер — список, плашки однакової ширини
    mk = marker(tr('mk', [a(207_000, ago=60), le((300, 0.44, R5, 0.52))]), T0, 'три коміти')
    rows = mk.split('\n'); plates = [r.split('`')[1] for r in rows]
    case('маркер Б: 4 рядки списку — контекст · 5 год · тиждень · кеш; причина при контексті', len(rows) == 4 and all(r.startswith('- `') for r in rows)
         and rows[0] == '- `████▌       46%` контекст · три коміти' and '5 год · скид ' in rows[1] and 'тиждень · скид ' in rows[2] and f'до {kyiv(T0 - 60 + 3600)}' in rows[3])
    case('маркер Б: плашки однієї ширини (пояснення рівно)', len({len(p) for p in plates}) == 1)
    case('маркер Б: 5 год і тиждень — смугою з відсотком', rows[1].startswith('- `████▍       44%`') and rows[2].startswith('- `█████▏      52%`'))
    case('маркер: замір лімітів старший за 10 хв → час заміру поруч', '(замір ' in marker(tr('mk4', [a(207_000), le((900, 0.44, R5, 0.52))]), T0))
    case('маркер: замір лімітів старший за 60 хв → «ліміти — зміряй», старих цифр нема', 'ліміти — зміряй' in (o := marker(tr('mk2', [a(207_000), le((4000, 0.44, R5, 0.52))]), T0)) and '44%' not in o)
    case('маркер: ліміт ≥ 75 % (поріг API) → пояснення жирним', '**5 год · скид ' in marker(tr('mk3', [a(207_000), le((60, 0.85, R5, 0.52))]), T0))
    # HOOK-8 c7 · c8: тиждень уже скинувся — не чинне число; попередження про ліміт не ховає вимогу переїзду
    def lw7(ago, f5, w7, r7): r = le((ago, f5, R5, w7)); b = r['message']['content'][0]['content'][0]; b['text'] = b['text'].replace(f'"resetsAt": {T0 + 9 * 86400}', f'"resetsAt": {r7}'); return r
    p7 = tr('c7', [a(120_000), lw7(60, 0.3, 0.99, T0 - 30)])
    case('HOOK-8 c7: тижневе вікно вже скинулось — у маркері, рядку лімітів і порозі старого числа нема',
         '99%' not in marker(p7, T0) and 'тиждень — зміряй' in marker(p7, T0) and '0,99' not in lim(p7, T0) and limit_warn(numbers(p7), T0) == '')
    o = v(tr('c8', [B, B, B, a(120_000), le((60, 0.86, R5, 0.3))])) or ''
    case('HOOK-8 c8: ліміт 0,86 і 3 стиснення → обидва: «⚠ ліміт» і переїзд', o.startswith('⚠ ліміт') and '⚠ стиснень 3' in o)
    # S154: повторна ревізія на порозі — лише ✗ і нове + печатка; перша — повна
    class _F:
        CHECKLIST = 'ЧЕК'; n = 0
        def sid(self): return 'st-' + str(os.getpid())
        def revision(self, root, once):
            _F.n += 1; return (f'  ✓ старе\n  ✗ біда\n  ⚠ нове{_F.n}\n' + ('  ⓘ довге\n' * (900 if _F.n == 3 else 0)) + f'\nЧЕК\n\nревізія ✗ · HEAD x@{_F.n}', True)
    class _S(_F):   # EXAM-3 крок 8: аркуш рук після довгого тіла — не обрізається
        def revision(self, root, once): return ('  ⓘ довге\n' * 900 + '\nАркуш рук (EXAM-3 крок 8): проба\n1. пункт-аркуша\n\nЧЕК\n\nревізія ✗ · HEAD y', True)
    global _hc; keep = _hc; _hc = lambda: _S()
    try:
        rs1 = revise(); os.remove(f'/tmp/lens-ctxrev-st-{os.getpid()}.txt'); _hc = lambda: _F()
        r1, r2 = revise(), revise()
        os.remove(f'/tmp/lens-ctxrev-st-{os.getpid()}.txt'); r3 = revise()   # REV-8 Р3: довгий перший звіт (≈ 9 тис. знаків) — хвіст цілий
    finally:
        _hc = keep
        for x in ('', '.txt'):
            try: os.remove(f'/tmp/lens-ctxrev-st-{os.getpid()}' + x)
            except OSError: pass
    case('ревізія на порозі: аркуш рук цілий і після довгого тіла (зуб CW_INJECT=sheetcut)', '1. пункт-аркуша' in rs1 and 'обрізано' in rs1 and len(rs1) < 8000)
    case('ревізія на порозі: перша — повна з чек-листом', 'ЧЕК' in r1 and '✓ старе' in r1)
    case('ревізія на порозі: друга — лише ✗ і нове + печатка, без старого ✓ і чек-листа',
         '✗ біда' in r2 and '⚠ нове2' in r2 and '✓ старе' not in r2 and 'ЧЕК' not in r2 and r2.rstrip().endswith('HEAD x@2'))
    case('REV-8 Р3: перший звіт > 6000 знаків — тіло обрізано, CHECKLIST і печатка в кінці цілі (зуб CW_INJECT=cut)',
         'ЧЕК' in r3 and r3.rstrip().endswith('HEAD x@3') and 'обрізано' in r3)
    U = lambda t: {'type': 'user', 'message': {'role': 'user', 'content': t}}
    B = lambda c: {'type': 'assistant', 'message': {'role': 'assistant', 'content': [{'type': 'tool_use', 'name': 'Bash', 'input': {'command': c}}]}}
    TR = lambda c: {'type': 'user', 'message': {'role': 'user', 'content': [{'type': 'tool_result', 'content': 'ok'}]}}
    g1 = chatgpt_used(tr('g1', [U('зроби'), B('python3 x/xreview.py run --trigger T1 f.md'), TR(0), B('ls')]))
    g2 = chatgpt_used(tr('g2', [U('а'), B('codex exec -m gpt-6.1-terra -'), TR(0), U('б'), B('python3 xreview.py limits')]))
    g0 = chatgpt_used(tr('g0', [U('а'), B('python3 handoff_exam.py run /home/user')])) and not chatgpt_used(tr('gh', [U('а'), B('python3 handoff_exam.py run /home/user --model haiku')]))
    g3 = chatgpt_used(tr('g3', [U('а'), B('python3 handoff_exam.py run /home/user --model terra')]))
    case('S82: у ході кликали ChatGPT (xreview run · handoff_exam --model terra) → рядок над маркером сам; попередній хід чи лише limits — ні (зуб CW_INJECT=gpt)', g0 and g1 and g3 and not g2)
    print(f'─── ctx_watch selftest: {total - bad}/{total} ───'); return 1 if bad else 0

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'hook'
    if cmd == 'selftest': sys.exit(selftest())
    if cmd == 'hold':   # AE S145 (В-373): для precompact_guard — «контекст · стеля відкладення автостиснення» (стеля = W − 20 000, вікно Claude Code)
        n = numbers(sys.argv[2] if len(sys.argv) > 2 else ''); print(n['ctx'], n['w'] - RESERVE_OUT); sys.exit(0)
    if cmd == 'line': print(line(sys.argv[2] if len(sys.argv) > 2 else newest())); sys.exit(0)
    if cmd == 'marker':
        # REPORT-1: маркер збирають перед самим звітом — тут і нагадуємо; stderr, щоб рядок не потрапив у блок маркера
        print('→ звіт Konst: чернетку у файл і `bash ' + os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lens-hooks.sh') + ' report <файл>`, тоді надіслати один раз', file=sys.stderr)
        av = [x for x in sys.argv[2:] if x != '--chatgpt']; out = marker(newest(), time.time(), av[0] if av else '<причина>')
        if '--chatgpt' in sys.argv[2:] or chatgpt_used(newest()):   # S82 (Konst 15.12.2026): відповідь, де кликали модель ChatGPT (Sol · Luna · Terra), — ще рядок її ЗАЛИШКУ; нема — тиша
            try:
                import subprocess
                l = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'xreview.py'), 'limits'],
                                   capture_output=True, text=True, timeout=45).stdout.strip()
            except Exception: l = ''
            if l: out = f'{l}\n\n' + out   # над маркером: маркер — останній блок звіту (ворота «маркер», REV-7 Г1)
        print(out); sys.exit(0)
    try: inp = json.load(sys.stdin)
    except ValueError: inp = {}
    out = hook(inp)
    if out: print(out)
