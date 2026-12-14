# Аудит класу 1 · claude-sonnet-5-5 · high · 14.12.2026 (EquipLens S77, слово Konst) — CLAUDE_CODE.md :60 + hooks/promise-guard.sh (тінь code-chat), AUDIT_SINCE=278d75d

живе доки: доки чинні вироки рядка 2026-12-14 журналу; вироки синтезу — `kernel/Lens_AUDIT.md` 2026-12-14 (S77); сирі звіти — нижче дослівно.

## lens-governance__tools_claude-code_CLAUDE_CODE.md__20261214T011304Z.sonnet.txt

**Project root:** `/home/user/lens-governance`. Files outside it were not read.
**Git history:** `git diff` and `git log` worked. I did not run the guide's blame commands, and the restricted shell denied the `awk` check.
**Scope:** line 60 only, the sole change since `278d75d` (commit `99e4643` added the 4th cell). Line 60 of `tools/claude-code/CLAUDE_CODE.md` is a table row in the "Прилади — старт сесії" table, which has three columns (lines 58–59).
**Not applicable:** Groups 3 and 4. The file has no request code or tool definitions.

Quoted fragments are shortened to the 20-word limit.

### (а) Findings

| № | `файл:рядок` | цитата | що не так | доказ | певність | дія |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/CLAUDE_CODE.md:60` | `\| `bash tools/claude-code/codex_login.sh` \| Сторож — тінь `code-chat` у` | The row has four cells in a three-column table (`\| файл \| що \| коли читати \|`, separator `\|---\|---\|---\|` at :58–59). The GFM table spec ignores cells beyond the header width, so the guard text disappears in any rendered view. A raw-text reader such as the agent still sees it. | `CLAUDE_CODE.md:58-59` (three columns). The earlier row at :60 had three cells (`git diff 278d75d`). | high | **rewrite**: fold the 4th cell into the "що" cell, so the "коли читати" cell stays last. New tail for the "що" cell, replacing `…не Safari`: `…не Safari. Сторож — тінь `code-chat` у `tools/claude-code/hooks/promise-guard.sh` (S77, Konst 14.12: «у тіні; повториться — постійний»): сповіщення з посиланням чи кодом, а в останньому повідомленні ходу їх нема — рядок тіні; підсумок — у журнал гачків на ревізії; перше справжнє спрацювання → блок.` |
| 2 | `tools/claude-code/CLAUDE_CODE.md:60` | `Сторож — тінь `code-chat` у `tools/claude-code/hooks/promise-guard.sh`` | The row describes a hook inside a table of scripts. The file says hooks are listed in the "Гачки" section (:38: «розділ «Гачки» нижче»). The `promise-guard.sh` row at :217 lists its other shadows but not `code-chat`, so the hook's description is split across two places. | `CLAUDE_CODE.md:38`; `CLAUDE_CODE.md:217`: «заяви — знову тінь з 09.12 … хибних > 1 на 10 ходів → назад у тінь». | medium | **move**: put the guard sentence in the `promise-guard.sh` row at :217 as a new bold segment «**Тінь `code-chat`** …». Leave only «сторож — `promise-guard.sh` тінь `code-chat`» at :60. If finding 2 is taken, finding 1 reduces to deleting the 4th cell. |
| 3 | `tools/claude-code/CLAUDE_CODE.md:60` | `а в чаті їх нема — рядок тіні` | The code looks only at the last assistant message of the turn, not at the chat. If the link and code appeared in an earlier message of the same turn, the shadow still records a miss. The code is the truth, so the text over-promises. | `tools/claude-code/hooks/promise-guard.sh:331`: `msg = d.get('last_assistant_message') or ''; miss = [x for x in it if x not in msg]`. The rule at `CLAUDE_CODE.md:290` says «у тому ж ході». | medium | **rewrite**: «а в останньому повідомленні ходу їх нема». Whether the code should check the whole turn is Konst's call. |
| 4 | `tools/claude-code/CLAUDE_CODE.md:60` | `перше справжнє спрацювання → блок` | The shadow has no review date or owner for the switch to a block. The same file puts a ⏰ date on another shadow (:68: «вирок тіні — `lint-history <репо>` (…; ⏰ 12.01.2027 — ⚠ або прибрати)»). `deadlines.py` (:63) says an undated promise is not reminded. The tally row itself is enforced (see (б)). Only the decision is unowned. | `CLAUDE_CODE.md:68`, `CLAUDE_CODE.md:63`; `handoff_check.py:619-620`. | low | **flag**: Konst chooses the date. Suggested form: `⏰ ДД.ММ.РРРР — вирок тіні code-chat: блок чи прибрати · агент`. |

Not re-proposed, because the journal records them as left deliberately:
- Session marks, dates and Konst quotes in table rows (`kernel/Lens_AUDIT.md:15`: «мітки сесій, дати й цитати Konst у рядках таблиць … лишити — конвенція»).
- A command in the "коли читати" column (`kernel/Lens_AUDIT.md:21`, the `warn_owner` entry).

### (б) External claims

| твердження | `файл:рядок` | джерело + дата | вердикт |
|---|---|---|---|
| Codex CLI supports login by device code (a link plus a one-time code) | `CLAUDE_CODE.md:60`: «вхід Codex CLI кодом пристрою» | https://learn.chatgpt.com/docs/auth, reached by redirect from developers.openai.com/codex/auth, 14.12.2026. `codex login --device-auth` exists, the feature is marked beta, and it must be enabled in ChatGPT security settings or workspace permissions. | вірно |
| The link opens in the Claude app, not Safari | `CLAUDE_CODE.md:60`: «тап у застосунку Claude, не Safari» | Not on a public page. It is Konst's own observation of 12.12.2026, recorded in `tools/claude-code/codex_login.sh:5-6`. | не перевірено (the repo confirms the source) |
| The code lives 15 minutes | not on line 60 | The script prints it. The docs page gives no expiry. | поза обсягом |

Claims checked against the repo, not the web:

| твердження | вердикт | доказ |
|---|---|---|
| The `code-chat` shadow exists in `promise-guard.sh` | вірно | `promise-guard.sh:327-332`, `340`, `346`. Selftest cases at `:422-423`. |
| The summary goes to the hook journal at revision | вірно | `handoff_check.py:606-620`: `shadow_tally` takes every name in the tsv and gives ✗ if the "тінь promise-guard" row is missing. |
| "Рядок «агенту» нагадує в мить дії" | вірно | `codex_login.sh:19` |
| "Строк — київським часом" | вірно | `codex_login.sh:18` (`TZ=Europe/Kyiv`) |
| «Практики» → «Що Konst робить руками» | вірно | heading «Практики коротко» at `CLAUDE_CODE.md:259`; rule at `:290` |
| `hooks/promise-guard.sh` and `XMODEL-1` resolve | вірно | file present; `XMODEL-1` appears in 5 files under `kernel/` |
| "Перше справжнє спрацювання → блок" matches the code | вірно, as a plan | the shadow only logs and nothing blocks yet (`promise-guard.sh:336-341`). |

### (в) Not checked, and assumptions

- I did not check the session claim «S77» or the quote «Konst 14.12» against transcripts; only the commit message `99e4643` mentions them.
- I did not read the layers from rule 4-б (`PROFILE.md` and the core `CLAUDE.md`) in full. I grepped the core `CLAUDE.md` for the audit-journal path only. The rule at `CLAUDE_CODE.md:290` is the home of the "у чат" rule, and line 60 only points to it.
- I did not check the whole file for other rows with a surplus cell. My grep only caught separator rows.
- The restricted shell blocked `awk`, so the cell count of line 60 comes from reading the file, not from a script.
- I skipped the third-party mirror pages from the first search. The official page was read in full.
- ".env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked."
- This audit did not run your code or prompts, so it has not measured what any change does on your project. Test each change before you rely on it.
- The "scope ends at line 60" reading comes from the request's wording («рядки 60») plus the diff. Only line 60 changed since `278d75d`.

Scope: /home/user/lens-governance/tools/claude-code/CLAUDE_CODE.md (line 60 only; the rest is context)
Target model: claude-sonnet-5-5 (the model running this audit; the file is read by a coding agent, and the request names no other model)
## lens-governance__tools_claude-code_hooks_promise-guard.sh__20261214T011501Z.sonnet.txt

(а) Findings. Scope is lines 307–333, 340, 346 and 421–423 (new in 99e4643). No line was deleted.

| № | `file:line` | Quote | What is wrong | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/hooks/promise-guard.sh:310-312` (docstring in 328-329) | `Посилання й коди з PushNotification цього ходу` | `push_items` reads the transcript file for this turn's PushNotification. The docs say that file is written asynchronously and may lag. A push sent just before the final reply is the case most likely to be missing. A miss returns `[]`, so `code_chat` returns None and `shadow()` writes «тиша». The tally then counts it as a checked, clean turn. `mark_numbers` carries this caveat (line 296); `code_chat` does not. The selftest writes the file synchronously, so it cannot catch this. | code.claude.com/docs/en/hooks, fetched 14.12.2026: «The transcript file is written asynchronously and may lag the in-memory conversation». Lag size for PushNotification not measured. | medium | rewrite. Add after line 329: `Транскрипт пишеться асинхронно й може відставати (code.claude.com/docs/en/hooks, 14.12.2026): свіжий PushNotification ще не видно → «тиша» ≠ «чисто»; ходи без вердикту не доводять, що порушень нема.` |
| 2 | `tools/claude-code/hooks/promise-guard.sh:307` and `:324` | `URLRX = re.compile(r'https?://[^\s"\\)\]]+')` | The pattern excludes only whitespace, `"`, `\`, `)` and `]`. A URL at the end of a sentence in the notification keeps its trailing `.`, `,` or `:`. The rule requires a markdown link in chat (`CLAUDE_CODE.md:290`), so the chat copy is `(…/device)` with no trailing dot. Then `x not in msg` (line 331) reports a miss although the rule is met. That is a false verdict in the shadow tally. | Regex read, not run. `CLAUDE_CODE.md:290`: «посилання — markdown, код — окремим code block». | medium | rewrite line 324: `out += [u.rstrip(".,;:!?'»…") for u in URLRX.findall(t)] + CODERX.findall(t)`. Add a selftest case: notification `Відкрий https://a.b/c.`, chat `[вхід](https://a.b/c)` → None. |
| 3 | `tools/claude-code/hooks/promise-guard.sh:421-423` | `тінь code-chat: посилання й код лише в сповіщенні → вердикт (зуб)` | The "this turn only" boundary is untested. That is the `break` at lines 319-320, plus the `isSidechain` and `tool_result` filters. The test transcript has one user message followed by the push. Remove the `break`, so pushes from earlier turns count, and both cases stay green. The case is labelled «(зуб)», but `PG_INJECT` has only values 1–9 (line 51 and the `INJ` checks) and none switches `code_chat` off. Line 23 says every tooth makes the selftest red when the judge is broken. | `grep INJ` in the file: no `INJ` check inside `code_chat` or `push_items`. | medium | add cases after line 423: (a) transcript user→assistant push with URL and code→user→assistant with no push, and `code_chat` with message `Готово.` must be None; (b) a push inside an `isSidechain` record must be ignored. Add `if INJ == '10': return None` as the first line of `code_chat`, so the existing «→ вердикт» case turns red. The `PG_INJECT` lists in the header (line 23) and at line 51 would then need `10` (outside scope). |
| 4 | `tools/claude-code/hooks/promise-guard.sh:307` and `:331` | `CODERX = re.compile(r'\b[A-Z0-9]{4,}-[A-Z0-9]{4,}\b')` | The pattern matches any uppercase or digit groups of 4+ characters on both sides of a hyphen, for example `HOOK-JOURNAL` or `0800-1234`. It runs over the whole JSON dump, so URL paths and key text are included. A token inside a URL is listed twice, once by URLRX and once by CODERX (line 331 has no dedupe). Each false hit adds a "не тиша" verdict to the tally Konst uses to decide on promotion. | Regex read, not run. Real device-code format known only from the test string `ABCD-12345`. | low | flag. Suggested change: `CODERX.findall(URLRX.sub(' ', t))` at 324 and `[x for x in dict.fromkeys(it) if x not in msg]` at 331. Narrowing the code format needs the real format from Konst's cases. |
| 5 | `tools/claude-code/hooks/promise-guard.sh:332` | `'у сповіщенні, не в чаті: ' + ', '.join(miss)[:120]` | The verdict stores the raw login URL and one-time code in `/tmp/lens-shadow-<сесія>.tsv`. `LENS_SHADOW_DIR` defaults to `/tmp` (line 334). The file is plain text and not covered by `secret-guard`. The code is short-lived, so the risk is low. The raw text does help Konst judge whether a verdict is genuine. | Line 334: `env('LENS_SHADOW_DIR', '/tmp')`. | low | flag. Konst decides whether to keep the raw text or log only the count and the URL host. |

(б) External claims

| Claim | `file:line` | Source + date | Verdict |
|---|---|---|---|
| Stop input `last_assistant_message` is the text of Claude's final response | `promise-guard.sh:330-331` | https://code.claude.com/docs/en/hooks, fetched 14.12.2026. The page is undated. | correct |
| The transcript file is written asynchronously and may lag the in-memory conversation | `promise-guard.sh:310-312` | same page, 14.12.2026 | correct. Basis for finding 1. |
| Tool named `PushNotification` exists | `promise-guard.sh:323` | https://code.claude.com/docs/en/tools-reference, 14.12.2026: «Sends a desktop notification from a local session, and a phone push with Remote Control or in a cloud session» | correct |
| Transcript JSONL record shape (`type`, `isSidechain`, `isMeta`, `message.content`, `tool_use` and `tool_result` blocks) | `promise-guard.sh:317-323` | Not in the documentation I read. The same predicates are used by `konst_ts` at lines 212-215. | not verified (internal consistency only) |
| Rule heading «Що Konst робить руками — у чат» exists | `promise-guard.sh:329` | `tools/claude-code/CLAUDE_CODE.md:290` (bold item «Що Konst робить руками — у чат, сповіщення лише дубль») and `:60` | correct |
| The tally output is used as a journal line | `promise-guard.sh:329` | `tools/claude-code/handoff_check.py:608-620` requires a line containing «тінь promise-guard» | correct |

(в) What I did not check, and why

- .env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked.
- This audit did not run your code or prompts, so it has not measured what any change does on your project. Test each change before you rely on it.
- I did not run `selftest`, so the "84/84" in the commit message and `HOOK_JOURNAL.md:89` is unverified. The regex behaviour in findings 2 and 4 comes from reading the patterns.
- Git: I used `git diff 278d75d -- <file>` (as the request asked) and `git log --oneline -- <file>`. These are not in the guide's allowed list and were run without its hardening flags. The guide's symlink and `.git` ownership checks, `git blame` and the git ≥ 2.45 check were not done. Provenance comes only from the commit subject of 99e4643 and the diff, which includes the working tree.
- The Stop-hook page was fetched in pieces. The Stop definition sat in characters 200000–300000. The first fetch said the Stop section was missing; characters 100000–200000 did not contain it; characters 300000–305045 were not read.
- Groups 1, 3 and 4 are not applicable: the scope lines contain no model-facing text, tool descriptions or request code.
- Journal `kernel/Lens_AUDIT.md`, section «Вирішено», lines 7–36, was read. None of its entries mentions `code_chat`, `push_items` or `CODERX`.
  - Line 31 (shadow runs judges already in the block) is not re-proposed.
  - Line 15 (session labels and Konst quotes kept as convention) is why the docstring history at line 328 is not flagged.
- Layers: I searched the repo by grep for `code-chat` and `PushNotification` (core `CLAUDE.md` included). `tools/claude-code/PROFILE.md` was not read separately.
- Considered and not given:
  - `push_items` repeats the "real user message" check of `konst_ts`. They agree, so this is working redundancy.
  - The judge-name tuple appears at 340 and 346. Both lines were updated together; merging them is a refactoring preference.
  - The promotion rule "first genuine firing → block" (`CLAUDE_CODE.md:60`) is Konst's decision from 14.12, so I did not re-argue it.
  - The file header (lines 15-28) does not mention `code-chat`. That is outside the scope lines, and it is an omission, not a contradiction.
- No edits were made to any file.

Scope: /home/user/lens-governance/tools/claude-code/hooks/promise-guard.sh
Target model: claude-sonnet-5-5