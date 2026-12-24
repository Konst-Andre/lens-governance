<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
**(а) Findings (line 19 only)**

| № | `file:line` | Quote | What is wrong | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/ADOPT.md:19` | «переказ профілю, історія, лічби в `CLAUDE.md` репо» | This understates the pass. `full` also judges `.claude/rules/` files without `paths:`, and «копія» also covers retellings of the core `CLAUDE.md`. An agent may treat candidates in those places as outside this step. | `tools/claude-code/always_judge.py:249` (`ls-files -- CLAUDE.md .claude/rules/*.md`), `:70-71` (profile and core `CLAUDE.md`), `:19` | high (low impact) | rewrite: «(з 23.12.2026: переказ профілю чи `CLAUDE.md` ядра, історія, лічби — у `CLAUDE.md` репо й `.claude/rules/` без `paths:`, ≈ $0,02 — кандидати; вирок агента, правки — після «так» Konst)» |
| 2 | `tools/claude-code/ADOPT.md:19` | «один прохід `python3 <ядро>/tools/claude-code/always_judge.py full .`» | No outcome is given for a failed pass. Scenario: the model times out or `claude -p` fails, so the script prints ⓘ and exits 3. The agent counts the «один прохід» as done and goes on to `seal`, leaving the old debt unjudged. | `always_judge.py:156` (ⓘ, rc 3), `:245` (`full` caches nothing) | low | add after the command's parenthesis: «; «суддя щосесійних не відповів» — прохід не зроблено, повторити або назвати Konst» |

**(б) External claims**

| Claim | `file:line` | Source and date | Verdict |
|---|---|---|---|
| A full pass costs «≈ $0,02» | `tools/claude-code/ADOPT.md:19` | Internal measurement only. `kernel/Lens_AUDIT.md:155` records $0.008 for the core `CLAUDE.md`. | not verified |
| Project instructions may also live at `./.claude/CLAUDE.md` (used in в-1) | `tools/claude-code/always_judge.py:41` | https://code.claude.com/docs/en/memory, fetched 2026-12-24 | true; the script omits this path |
| `.claude/rules/` is searched recursively, and rules without `paths` load at launch (used in в-2) | `tools/claude-code/always_judge.py:42` | same page and date | true; the script skips subfolders |
| `@path` imports load together with `CLAUDE.md` (used in в-3) | `tools/claude-code/always_judge.py:249` | same page and date | true; the script does not follow them |

**(в) What the check lets through** (the pass that line 19 relies on; traced from code, not run)

| Check `file:line` | Defect | Why it passes | Case that would catch it |
|---|---|---|---|
| `tools/claude-code/always_judge.py:41`, `:249` | History in `.claude/CLAUDE.md` | Neither list has the path. `full` prints «щосесійних файлів не змінено» and exits 0. | A repo with only `.claude/CLAUDE.md` containing a history line: expect exit 1 |
| `tools/claude-code/always_judge.py:42` | History in `.claude/rules/web/a.md` without `paths:` | `ls-files` lists it, but `[^/]+\.md$` rejects it. The commit hook uses the same `always()`. | `always('.claude/rules/web/a.md', 'x')` must be True |
| `tools/claude-code/always_judge.py:249` | A retelling in a file pulled in by `@docs/x.md` | Imports are not expanded. | `CLAUDE.md` containing only `@docs/x.md`, with history in `x.md` |
| `tools/claude-code/always_judge.py:92` | History after character 1500 of a long line | `l[:1500]` and `t[:1500]` cut it from the prompt. Only `N/N` is still caught, at `:119`. No `CLAUDE.md` or rules file I searched under `/home/user` has such a line today. | A 1600-character line with history at the end: the prompt must contain the tail |
| `tools/claude-code/always_judge.py:106`, `:119` | History or a count on a line marked `copy-ok` | The marker exempts all three kinds, not only «копія». | A `copy-ok` line with «45/45»: expect a «лічба» finding |

**(г) Better solutions**

| What | Why better than now | Cost | Source or example |
|---|---|---|---|
| Record the pass in the repo's audit journal: date, candidates, verdicts | `full` has no cache, so a repeat run can propose rejected candidates again. The row also shows the pass was done. | About 8 words on line 19, plus one journal row per repo | `kernel/Lens_AUDIT.md:155` |
| Run `runs()` before the model call | `N/N` counts would still be reported when the model fails. Today they are dropped with the rest. | About 3 lines and one selftest case | `tools/claude-code/always_judge.py:155-159` |

**(ґ) Not checked, refuted candidates, assumptions**

- Not run: `always_judge.py full` (paid model call) and its selftest. One read-only shell command was also denied, so I used the file tools instead.
- Not verified: whether Auto mode blocks `always_judge.py` run from `/tmp/lens-governance`. `ADOPT.md:64` reports such blocks for other core scripts.
- Audit journal: nothing about line 19 is recorded as deliberately left. `kernel/Lens_AUDIT.md:155` lists `ADOPT.md` as pending class-1 audit debt.
- Refuted: already adapted products never get the pass. `core_sync.py:6` picks up commits with a «Продукти:» line, and `51aa5f70` has one (not run).
- Refuted: «правки — після «так»» conflicts with `ADOPT.md:10`. The two agree.
- Refuted: the pass duplicates or conflicts with the class-2 audit at `ADOPT.md:84`. `CLAUDE_CODE.md:39` places `full` before that audit.
- Refuted: `full` misses new untracked files. The commit hook (п. 20) judges them when committed, apart from the gaps in (в).
- Refuted: path Б lacks the pass. This is outside line 19, and newly committed `CLAUDE.md` text is judged by the hook where it is installed.
- Refuted: the profile is not found, so «копія» is silently empty. `doc_health.py:173` checks both the sibling clone and `/tmp/lens-governance`.
- Refuted as outside this diff: no way to run the script when the core is only reachable through raw.githubusercontent. `core_sync.py` on the same line already had this limit.

Scope: /home/user/lens-governance/tools/claude-code/ADOPT.md
Target model: Claude Opus 5.6 (assumed from the co-author line of `51aa5f70`; the file names no model)