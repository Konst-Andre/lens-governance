<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів · audit · claude-sonnet-5-6 · high · 2026-12-29 · tools/claude-code/exam_auto.py -->

## (а) Findings

All file refs are `tools/claude-code/exam_auto.py`. "Expected / got" comes from reading the code; I ran none of these cases.

**Fixture FX** (same as selftest lines 154–167):
- Temp repo `W/svitlo` with a committed summary and `docs/README.md`.
- Env: `LENS_ROOT=W LENS_MARK_DIR=D LENS_EXAM_MARK=D/exam.md LENS_EXAM_DUO=off CLAUDE_CODE_SESSION_ID=AUTOTEST LENS_EXAM_AUTO_CMD=true`.
- `tr` is a JSONL transcript with one user message «роби». `M(k,v)` writes the mark as line 167 does.
- `START` = `ea.tick(276000,315000)`, then wait until `ea.phase(ea.job())!='йде'`.
- `S(msg,act)` = `ea.stop(dict(transcript_path=tr,last_assistant_message=msg,stop_hook_active=act))`.
- Run as `python3 script.py`, with `tools/claude-code` on `sys.path`.

| № | line · quote | What is wrong · minimal case (expected / got) | Evidence | Conf. | Action |
|---|---|---|---|---|---|
| 1 | `:129` «h, st = hx.settled('delta' if j['kind'] == 'delta' else '')» | **The second model (Sol) is never judged.** Only the Haiku mark is read, so Stop passes while Sol has stops or no verdict. `need()` line 62 has the same blind spot. Case: FX, `LENS_EXAM_DUO=1`, `START`, `M(0)`, write `D/exam.sol.md` with the current HEAD and «іспит · незрозуміло 5», then `S('готово')`. Expected block / got `''`. | `handoff_exam.py` `settled('')` reads one mark; `state()` (959–985) adds the Sol K | high | rewrite: judge through `hx.state(rs)`, or check every model's mark |
| 2 | `:114` «if c and c.strip() and not c.lstrip().startswith(('<', '[SYSTEM')): last = c» | **A compaction summary counts as Konst's last message.** It has no `isMeta`. A summary that quotes «без іспиту» switches Stop off exactly around the threshold. «Another Claude session sent…» passes the filter too. Case: append `{"type":"user","isCompactSummary":true,"message":{"content":"This session is being continued… обхід — лише слово Konst «без іспиту»"}}` to `tr`, then `ea.konst_free(tr)`. Expected False / got True. | Real transcript `/root/.claude/projects/-home-user/49b7920c-….jsonl:806`: `isVisibleInTranscriptOnly`, no `isMeta` seen on the line; `handoff_check.py:351` and `konst_words.py:30` filter `isCompactSummary` | high | rewrite: skip `isCompactSummary` and the service prefixes in `hooks/konst-miss.sh:33` |
| 3 | `:116` «return bool(re.search(r'без\s+іспит', last, re.I))» | **A prohibition reads as permission.** Case: last user message «Не закінчуй без іспиту», then `konst_free(tr)`. Expected False / got True. | line 116 | high | rewrite: accept only a standalone phrase (its own line or message), with no negation |
| 4 | `:64` «if st is None: return ''   # вироку ще нема — спершу суд» | **One incomplete or unjudged mark kills auto-start for the rest of the session, silently.** This holds on every later HEAD. A model error writes «іспит неповний», and so does a failed background run; a session-start exam left without a verdict does the same. Case: FX, `D/exam.md` = current HEAD + «іспит неповний (модель не дала всі блоки)» + `{}`; commit a change; `ea.tick(290000,315000)`. Expected a start / got `''`, no job. | `handoff_exam.py` `_run` always writes the mark; `settled` returns `(head, None)` when there is no «незрозуміло N» | high | rewrite: wait for a verdict only when the mark is on the current HEAD and complete; otherwise `run` |
| 5 | `:126` «elif p.startswith('збій'): why = result(j)» | **Stop judges the old job record, not the current state.** After a failure the message says «запусти руками», but a successful manual run does not clear the block. The delta variant also sticks: after a full run following «зупиняє N», `exam.delta.md` is still read. Case: `LENS_EXAM_AUTO_CMD='exit 1'`, `START`, `M(0)` (the manual run), `S('готово')`. Expected `''` / got block «не вдався». | lines 124–132 never compare `j['heads']` or newer marks | high | rewrite: same fix as № 1 |
| 6 | `:95` «if lim_warn:» | **Any `ctx_watch` warning is treated as "limit at threshold".** `limit_warn` also returns text when `CLAUDE_CODE_AUTO_COMPACT_WINDOW` is unset. Then the exam never auto-starts and the reason given is wrong. Case: `w=cw.limit_warn({'path':'','wset':False},time.time()); ea.tick(276000,315000,w)`. Expected a start / got «ліміт на порозі», no job. | `hooks/ctx_watch.py:168`, `:260`; selftest line 197 sets the variable | high | rewrite: pass only the real rate-limit warning |
| 7 | `:97` «save(dict(kind='', t=time.time(), heads='', log='', pid=0, told=True, blocks=0, lim=True))» | **The limit record overwrites a finished job, and Stop goes mute.** Case: `START`, `M(2,2)`, `ea.tick(281000,315000)`, commit, `ea.tick(290000,315000,'⚠ ліміт')`, `S()`. Expected block «зупиняє 2» / got `''`; `wait` says there is no exam. | line 122 `j.get('lim')` | high | rewrite: keep the job and add a separate `lim` flag |
| 8 | `:137` «if j.get('blocks', 0) >= BLOCKS: return ''» | **The counter is per job, not «на одному стані» (line 18).** Three blocks while running use up the block for «вироку нема» and «зупиняє N». Case: `LENS_EXAM_AUTO_CMD='sleep 5'`, `tick`, `S()` ×3, wait for finish, `M(2)`, `S()`. Expected block / got `''`. | line 138; selftest line 180 resets `blocks` by hand | high | rewrite: store the state key (phase, stops, HEAD) and reset the counter when it changes |
| 9 | `:135` «if HONEST.search(txt) and (d.get('stop_hook_active') or p != 'йде'): return ''» | **The claimed line is not checked against the state.** «іспит не вдався» passes although the exam succeeded and stops 2. Another judge's block sets `stop_hook_active`, so «ще йде» passes without ever waiting. Case: `START`, `M(2,2)`, `S('іспит не вдався')`. Expected block / got `''`. | lines 118, 135 | high | rewrite: «не вдався» passes only when `p` is a failure; «ще йде» only after a `wait` attempt |
| 10 | `:78` «CMD = 'python3 <ядро>/tools/claude-code/exam_auto.py wait'» | **The command handed to the agent cannot be run as written:** bash reads `<ядро>` as a redirect. | `HERE` is available; `lens-hooks.sh:268` records the same defect (audit S156 №11) | high | rewrite: `CMD = f'python3 "{HERE}/exam_auto.py" wait'` |
| 11 | `:86` «if os.environ.get('LENS_EXAM_AUTO') == 'off': return ''» | **The documented switch `=0` does not work here.** Case: FX + `LENS_EXAM_AUTO=0`, `ea.tick(276000,315000)`. Expected `''` / got a started exam. In the other direction, `=off` does not stop `start_facts`. | `CLAUDE_CODE.md:80` «`LENS_EXAM_AUTO=0` — лише іспит», `:46` says `=off`; `start_facts.py:325` checks `'0'` | high | rewrite: accept `('0','off')` in both scripts |
| 12 | `:82` «відповіді — {j['log']} → звір кожен пункт із репо, вирок `handoff_exam.py verdict <файл>» | **A two-model run is reported as one.** `tail()` keeps only the last «іспит» line (Sol), the verdict command has no `--model sol`, and `wait` cuts to the last 12 000 characters (Haiku comes first). Case: log with lines «іспит A · незрозуміло 0» and then «іспит A · незрозуміло 7», then `ea.result(j)`. Expected both and two commands / got only the 7, one command. | lines 46, 147; `handoff_exam.py:136`, `:1665` | high | rewrite: list each mark with its own verdict command |
| 13 | `:17` «STALE = 1500       # с: довше фон не живе» | **The limit is shorter than the legal maximum.** Two sequential runs of 900 s each make 1800 s. A live exam is declared failed, the agent is told to start another (paid), and the old process is not killed. Case: live job with `j['t']=time.time()-1501`, then `ea.phase(j)`. Expected «йде» / got «збій: довше за 25 хв». | lines 38–39; `handoff_exam.py:516` «стеля прогону 880–900 с» | medium | rewrite: `STALE = 2000` |
| 14 | `:73` «log = path()[:-5] + f'-{int(time.time())}.log'» | **No lock around check-and-start.** Two hooks from parallel tool calls can both see no job and start two exams. That is double cost, a shared `.tmp`, and in the same second a shared log and `.code`. Case: FX, two processes call `ea.tick(276000,315000)` at once. Expected one start / can get two. | lines 29, 87–100; hooks.md (2026-12-29): PostToolUse fires per call; concurrency across parallel calls is not stated | medium | add: `fcntl.flock` around `tick` |
| 15 | `:90` «j['told'] = True; save(j); return result(j)» | **A subagent's tool call can consume the one-time message.** The start or result notice goes to the subagent, and the main agent never gets it. Case: call `cw.hook` with `agent_id` in a PostToolUse input after the job finishes. Expected `told` to stay False / got True. | [hooks.md](https://code.claude.com/docs/en/hooks.md) (2026-12-29): PostToolUse fires inside subagents with `agent_id`; `ctx_watch.py:254-264` does not check it | medium | add: in `hook`/`tick`, skip when `agent_id` is present |
| 16 | `:55` «if hc.git(r, 'rev-parse', '--abbrev-ref', '@{u}') and» | **A branch without upstream counts as pushed**, although the header says unpushed work never starts the exam. Case: repo with a remote, `git switch -c feat`, commit, `ea.clean([R])`. Expected «незапушене» / got `''`. | line 8; `hc.git` returns `''` on failure | medium | rewrite: with a remote present, use `rev-list --count HEAD --not --remotes` |
| 17 | `:10` «продовження за stop_hook_active пропускаємо, інакше вічне коло» | **The comment contradicts the code.** A continuation is still blocked, up to `BLOCKS`, unless the text matches `HONEST`. | lines 135–139 | high | rewrite: «продовження пускаємо лише з рядком для Konst або після BLOCKS зупинок» |

## (б) External claims

| Claim | line | Source + date | Verdict |
|---|---|---|---|
| `asyncRewake` blocked startup instead of running in background | `:9` | [issue 89960 mirror](https://claudeissues.com/issue/89960-asyncrewake-blocks-session-startup-instead-of-running-in-background-docs-say-imp), search result 2026-12-29 (v2.1.246, SessionStart); page fetch refused by the proxy | correct per search summary, for SessionStart only |
| Ignoring `stop_hook_active` loops forever | `:10` | [hook-hardening](https://s-hiraoku.github.io/claude-harnesses/hook-hardening), 2026-12-29, page undated | correct; the page advises always passing on `true`, which the code does not do (№ 17) |
| `wait` run via Bash with `timeout 600000` | `:11` | Bash tool schema in this session, 2026-12-29 (foreground max 600000) | correct |

## (в) What the selftest would miss

| № | check | Defect that survives | Why it passes | Catching case | Conf. |
|---|---|---|---|---|---|
| 1 | `:65` | `need()` returns `''` when stops > 0, so no full re-run after fixes | no `tick` follows `mark(2,2)` on a new HEAD | `mark(2,2)`, commit, `tick` → a `run` job | high |
| 2 | `:128-130` | delta job judged by the main mark, e.g. `settled('')` | `stop()` is never called with a delta job (line 185 resets first) | delta job + `exam.delta.md` with stops 1 → block | high |
| 3 | `:55` | the unpushed check is deleted | the fixture has no remote | clone with upstream, one local commit → no start | high |
| 4 | `:111` | the `isMeta` / `isSidechain` filter is deleted, so hook feedback quoting «без іспиту» bypasses | the transcript holds one plain user message | add an `isMeta` entry with the phrase → block | high |
| 5 | `:38` | `STALE` never fires (e.g. `10**9`), so a hung exam stays «йде» | line 190 tests only a dead pid | live pid, old `t` → «збій» | high |
| 6 | `:146` | `wait` returns code 0 while the exam still runs | only the failure path is tested (line 191) | running job, `wait(0.1)` → code 3 | high |

## (г) Better solutions

| What | Why better | Cost | Example |
|---|---|---|---|
| `stop()` and `need()` take their state from `hx.state(rs)`, extended to return stops and verdict presence | one judge for the seal and Stop: all models, the current HEAD, manual runs (№ 1, 5) | medium, about 20–30 lines in two files | `handoff_check.py:1006-1010` `exam_state` |
| One shared "is this Konst's message" filter | closes № 2 and stops the copies drifting apart | small | `hooks/konst-miss.sh:33` `SERVICE`, `konst_words.py:30` |
| `flock` around read, decide and write of the job | closes № 14 | about 5 lines | `handoff_exam.py:528-538` `_rounds_rw` |

## (ґ) Not verified, and rejected candidates

- **Nothing was executed.** One read command was denied by don't-ask mode, and I continued with Read and Grep. The 24/24 selftest result was not re-run.
- **Audit journal:** `kernel/Lens_AUDIT.md` shows no decision that deliberately keeps any of the above. EXAM-3 step 7 (audit of the finished tool) is still open.
- **Rejected:** "HEAD dedup is untested". Selftest line 179 would fail without it.
- **Rejected:** "silent non-start on a dirty repo". The header declares that gate, although line 94 does drop the reason.
- **Unproven:** an empty `.code` file, seen between shell redirect and write, gives phase «збій: ». The window is tiny; check with an empty `.code` and a live pid.
- **Unproven:** Stop hook feedback always carries `isMeta`. I found no such line in the local transcript; check a real one.
- **Unproven:** the exception path at line 209 lets Stop pass silently. I did not check where the dispatcher's `$E` log ends up.
- **Not checked:** whether the child `claude -p` examinee runs these hooks, and whether the platform caps consecutive Stop blocks.

Scope: /home/user/lens-governance/tools/claude-code/exam_auto.py
Target model: claude-sonnet-5-6

## ВИРОКИ (агент, 29.12.2026, Світло УЗ S19)

| № | вирок | чому · куди |
|---|---|---|
| 1, 5 | ✓ | суд — за `handoff_exam.state` усіх моделей на поточному HEAD |
| 2, 3 | ✓ | слово Konst: без переказу стиснення й службових, коротке речення без заперечення |
| 4 | ✓ | неповна чи стара мітка без вироку не глушить автозапуск |
| 6, 7 | ✓ | лише справжній ліміт; запис про ліміт не затирає іспит |
| 8, 9 | ✓ | лічба зупинок — на стан; рядок у звіті звіряється зі станом і з `wait` |
| 10, 11 | ✓ | команда з повним шляхом; `LENS_EXAM_AUTO=0` |
| 12 | ✓ | обидві моделі в підсумку, блок 6 кожної, окрема команда вироку |
| 13, 14 | ✓ | `STALE` 2000 с; замок навколо запуску |
| 15, 16, 17 | ✓ | субагента пропускаємо; гілка без GitHub — незапушене; коментар виправлено |
| (в) 1, 4–6 | ✓ | зуби в selftest (37/37) |
| (в) 2, 3 | ✓ частково | 3 — зуб на незапушене; 2 — дельту судить `state`, окремого зуба на Stop нема |
| (г) | ✓ | один суддя й замок — узято; спільний фільтр слів Konst з іншими гачками — ні, окремий крок |
