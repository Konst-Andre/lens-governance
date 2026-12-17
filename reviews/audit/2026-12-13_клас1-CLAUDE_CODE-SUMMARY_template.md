# Аудит класу 1 · claude-sonnet-5-5 · high · 13.12.2026 (EquipLens S76, слово Konst) — CLAUDE_CODE.md + templates/SUMMARY_template.md, AUDIT_SINCE=8829439

живе доки: доки чинні вироки рядка 2026-12-13 журналу; вироки синтезу — `kernel/Lens_AUDIT.md` 2026-12-13 (S76); сирі звіти — нижче дослівно.

## lens-governance__tools_claude-code_CLAUDE_CODE.md__20261213T224013Z.sonnet.txt

**Project root:** `/home/user/lens-governance`. Files outside it were neither read nor searched.
**Scope:** `tools/claude-code/CLAUDE_CODE.md`, lines 60–61, 68, 198, 290, 298 and their contradictions with the rest of the file. The diff `8829439..working tree` shows exactly these 6 hunks.
**Git:** `git blame` was not run because Bash was denied mid-audit. History order between the doc and `ctx_watch.py` was not established, so F1 and F2 are `flag`, not `rewrite`.
.env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked.

**Summary.** Lines 60, 61, 68, 198 and 290 hold up against the code. Line 298 has a contradiction with the code and one inside the line. One comment in `codex_login.sh` contradicts line 60. All three are about where the new "scope-of-subject" and "in chat, not notification" rules are stated. By group: Group 2 has 3 findings, Groups 1, 3 and 4 have 0 (Group 3 not applicable).

## (а) Findings

| № | `файл:рядок` | цитата | що не так | доказ | певність | дія |
|---|---|---|---|---|---|---|
| F1 | `tools/claude-code/CLAUDE_CODE.md:298` ⟂ `tools/claude-code/hooks/ctx_watch.py:151` | doc: «ще одне стиснення вдень — переїзд на межі найближчого кроку, хоч би що» | At the 3rd compaction the doc moves the daytime boundary to the next step. The hook message the agent actually receives still says the subject boundary: `вдень на найближчій межі предмета (доручення Konst закрите, не пачка комітів)`. The doc's new text is not in the hook. | `ctx_watch.py:151`: `if c >= CAP_NIGHT: return f" · ⚠ стиснень {c} ≥ {CAP_NIGHT} — переїзд: вдень на найближчій межі предмета (…)`; `ctx_watch.py:152` (2nd compaction) matches the doc | medium | **flag.** The passage is a limit, and history order is unknown. The user decides: if the doc is intended, change the daytime part of `ctx_watch.py:151` to «вдень — на межі найближчого кроку»; if the hook is intended, drop «хоч би що» from the doc. |
| F2 | `tools/claude-code/CLAUDE_CODE.md:298` | «предмет посеред — не рвати» ⟂ «переїзд на межі найближчого кроку, хоч би що» | Both are in one line, and the second does not say it overrides the first. The first sentence is the general daytime rule, and the later «хоч би що» applies only from the 3rd compaction. Read literally they contradict, and the model usually settles on the more cautious one. | same line, same text | medium | **flag**, because it is a limit. Proposed wording: «предмет посеред — не рвати, доки стиснень не більше двох; …» |
| F3 | `tools/claude-code/codex_login.sh:3` (outside the audited file, inside the project) ⟂ `CLAUDE_CODE.md:60` and `:290` | script: «агент шле їх Konst сповіщенням (PushNotification) і в чат» | The script's header still says the old rule: notification plus chat. Line 60 and line 290 say chat always, notification only as a duplicate. The script's runtime last line (`codex_login.sh:19`) already matches the doc: «сповіщення — лише дубль: «push requested» ≠ доставлено». An agent that reads the header may follow the stale rule. | `codex_login.sh:3-4` vs `:19`; `CLAUDE_CODE.md:290` | high | **rewrite** `codex_login.sh:3`: «і друкує ПОСИЛАННЯ й КОД окремими рядками — агент шле їх Konst у чат цим ходом (посилання — markdown, код — окремим code block); сповіщення (PushNotification) — лише дубль» |

## (б) Зовнішні твердження

| твердження | `файл:рядок` | джерело + дата | вердикт |
|---|---|---|---|
| The `PushNotification` reply «Mobile push requested» is a request, not a delivery | `CLAUDE_CODE.md:290` | claudeissues.com issue 50949 «Mobile push notifications not delivered despite "Mobile push requested" success response» (via search 2026-12-13; page date not shown). A GitHub issue calls it «a hand-off string, not a delivery receipt». | вірно |
| «опис інструмента: «not sent» — звичайний результат» | `CLAUDE_CODE.md:290` | Issues show the strings «Mobile push not sent (Remote Control inactive)» and «Push not sent — mobile push is disabled in /config». The tool description is not in this session. | не перевірено |
| code.claude.com best-practices: «your conversation is compacted automatically before the context window fills» | `CLAUDE_CODE.md:298` | https://code.claude.com/docs/en/best-practices, fetched 2026-12-13, verbatim | вірно |
| The same page recommends `/clear` between unrelated tasks | `CLAUDE_CODE.md:298` | same page, line 502 of the saved copy: «`/clear` between unrelated tasks» | вірно |
| Anthropic «Effective harnesses for long-running agents», 26.11.2025, «compaction isn't sufficient» | `CLAUDE_CODE.md:298` | https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents, fetched 2026-12-13: published 26 Nov 2025, «However, compaction isn't sufficient.» | вірно |
| dev.to YuhaoLin2005, 459 sessions, up to 121 compactions in one | `CLAUDE_CODE.md:298` | https://dev.to/yuhaolin2005/has-anyone-measured-how-llm-output-quality-degrades-across-multiple-compactions-1dad, fetched 2026-12-13: 459 sessions, 425 events, a 121 record, «an empirical observation, not a measurement» | вірно |
| «3–8 — норма, 9+ — спад» | `CLAUDE_CODE.md:298` | same page: 3–8 is the best range, 9–15 is decay. The doc's wording is a slight paraphrase, and the doc already labels it the author's observation. | вірно |
| `claude-haiku-5-5` as the model for the exam | `CLAUDE_CODE.md:68` | Current model table in this session, 2026-12-13 | вірно |

**Checked against code, no finding (rule 3):**
- **Line 60:** the Kyiv-time deadline and the «агенту» line are in `codex_login.sh:18-19`. «Практики → Що Konst робить руками» resolves to `CLAUDE_CODE.md:290`.
- **Line 61:** the commit command matches `xreview.py:315`, which has its own selftest case (№17). `xreview_versions.json` exists. The selftest count (42) matches `hooks/selftest_counts.json`. The `Гілка ядра` anchor is at `CLAUDE.md:11`. The ceiling of 5 and `--konst` are at `xreview.py:15` and `:416`.
- **Line 68:**
  - **Counts and files:** the selftest count (25) matches `selftest_counts.json`. `archive/summaries/Lens_gov/Lens_kernel_BRIEF_START-1_closed.md` exists.
  - **Switches:** the four kill switches are in `hooks/lens-hooks.sh:46, 51, 68`. The exam log `lens-exam-auto-<сесія>.txt` is at `start_facts.py:178`. `lint-history` is at `start_facts.py:335`.
  - **Template:** `SUMMARY_template.md` §6 exists.
- **Line 198:** points 14б, 15б and 16 exist at `commit_files.py:293, 327, 356`. The «25 КБ» is the wording of the message at `:310`; the actual 14б threshold is 22 КБ, which is not a contradiction.
- **Line 298:** the 2/3 limits match `CAP_DAY`/`CAP_NIGHT` in `ctx_watch.py:151-152`, `NIGHT_SHIFT.md:42` and line 211 of the file.
- **Layers (4-б):** no copy of the line 68 or line 290 rules in `PROFILE.md` or `CLAUDE.md`. `CLAUDE.md:9` only points at the `start_facts.py` row.
- **Journal (4):** `kernel/Lens_AUDIT.md:15` keeps session labels, dates and Konst quotes in these rows, so none was proposed. No journal entry covers F1–F3.

## (в) Що не перевірив і чому

- **Git history:** Bash was denied for git commands near the end, so `git blame` and `git log` ordering was not obtained. The diff itself (`git diff -U0 8829439`) was read.
- **Exam claim:** «при ⚠ гілки не стартує» (line 68) was not read in the code. «аудит №10» (line 68) was not tied to one audit report, because three reports have an item 10. Neither is in the diff.
- **Model ID example:** `gpt-6.2-sol · medium` (line 61) is an OpenAI model ID and was not checked.
- **Behavior:** nothing was run. No eval or probe was used for F1–F3.
- **Next step:** `harness-audit` was not run. `ctx_watch.py` is hook code, so F1 may fit a harness audit.

Scope: /home/user/lens-governance/tools/claude-code/CLAUDE_CODE.md
Target model: claude-sonnet-5-5 (the model running this audit; a coding agent's instruction file, so audited against it per Step 0)
## lens-governance__tools_claude-code_templates_SUMMARY_template.md__20261213T224314Z.sonnet.txt

**Project root:** `/home/user/lens-governance`. Files outside it were neither read nor searched. The symlink listing was not run. Git history came from plain `git log` and `git diff 8829439`, as the request asked, not from the hardened Step 2 forms, and I ran no `blame`.

Template lines 7, 37 and 39 changed after 8829439 (diff from commit `8829439`: line 7 gained the «Гілка харнеса» sentence, line 37 became ` ```text `, and line 39 got the `lens-governance:` prefix). Those edits came in commits 0a25b83, 48d7e84 and 7848ab0.

## (а) Findings

| № | `файл:рядок` | Quote | What is wrong | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `lens-governance/tools/claude-code/templates/SUMMARY_template.md:7` | «за ним наступна сесія машиною перемотує свою гілку» | The header is the fallback, not the primary source. The code takes `prev = nb or hb`. `nb` is the newest `origin/claude/*` branch that has a newer summary than HEAD. The header is used only when there is no such branch. | `tools/claude-code/start_facts.py:141` `prev = nb or (hb.group(1) if hb else '')`; the docstring at `:82-86` says a header from `main` leads to a stale branch; `tools/claude-code/CLAUDE_CODE.md:68` «шапка «Гілка харнеса — `…`» — запасна» | High (the repo contradicts the line) | rewrite. New sentence: `Гілка харнеса — `<гілка цієї сесії>` (рядок дослівно — запасне джерело: машину `lens-governance:tools/claude-code/start_facts.py` веде найновіше самері на `origin/claude/*`, шапка — коли новішого там нема; «чия сесія» машина бере з трейлера `Claude-Session` комітів самері).` |
| 2 | `lens-governance/tools/claude-code/templates/SUMMARY_template.md:39` | «перший хід (гілка · народження самері · іспит) — машина: рядки «СТАН РЕПО НА СТАРТІ»» | It reads as if the machine does the first move. The machine only emits commands: "народи… першим комітом", "push перемотаної гілки" and the exam verdicts are done by the agent. Pack 4 (commit 0a25b83) fixed this in `CLAUDE_template`, `REPO_FRAME` and the kernel `CLAUDE.md`, but not here. | `lens-governance/CLAUDE.md:9` «команди агентові, не Konst»; `tools/claude-code/CLAUDE_CODE.md:68` «**Агент:** … виконати першим комітом»; `reviews/audit/2026-12-12_каркас-сесії-start-1-xreview-review_store.md:22` (№9) lists `SUMMARY_template.md:39` as a site; the brief `archive/summaries/Lens_gov/Lens_kernel_BRIEF_START-1_closed.md:54` leaves it off the fixed list | Medium (the wording is ambiguous; the prior audit's finding №9 still has this site open) | rewrite. New line: `Старт — CLAUDE.md «Старт сесії»; перший хід (гілка · народження самері · іспит) — блоки «── <репо> · перший хід ──» у «СТАН РЕПО НА СТАРТІ»: команди тобі, виконуй першим комітом (`lens-governance:tools/claude-code/start_facts.py`).` |
| 3 | `lens-governance/tools/claude-code/templates/SUMMARY_template.md:7` | «машина бере з трейлера `Claude-Session` комітів» | The trailer is a Claude Code web feature that can be turned off, and the fallback (`session_<id>` in the header) has no field in the template. If the trailer is missing, `summary_sids` falls back to `SID`, which needs a literal `` `session_<id>` `` in the first 3000 characters. Without it, `new` is true on every startup, which means a duplicate "народи" and a paid exam. | `start_facts.py:31,75`; `grep session_` in the template finds nothing; web: GitHub issues report `attribution.sessionUrl` and `CLAUDE_CODE_SUPPRESS_SESSION_ATTRIBUTION` as ways to suppress it (see (б)) | Low | flag. Prior record: `reviews/audit/2026-12-12_…review_store.md:18` (№5) resolved this by taking the session from the trailer. The new argument is that the trailer can be suppressed. If you want it fixed, add to line 7: `Сесія — `session_<id>` (запас, якщо трейлера нема).` |
| 4 | `lens-governance/tools/claude-code/templates/SUMMARY_template.md:7` | «Гілка харнеса — `<гілка цієї сесії>`» | In a kernel summary this line is dead text. `repo_facts` reads the header only when `not kern`, and the kernel writes to `main`. The template is also the model for kernel summaries: the `start_facts.py` kernel branch says «шапка — templates/SUMMARY_template.md». | `start_facts.py:138` `if not kern:`; `start_facts.py` docstring of `repo_facts`: «гілки не звіряє — ядро пише в `main`» | Low | flag (optional addition: `(продукт; у самері ядра — не потрібен)`) |

No finding at line 37. ` ```text ` is required: `tools/claude-code/handoff_check.py:46` matches only `^```text`, and line 376 reports «блок ```text у самері». The prior audit's finding №18(б) is fixed.

## (б) External claims

| Claim | `файл:рядок` | Source + date | Verdict |
|---|---|---|---|
| Commits in a cloud session carry a `Claude-Session:` trailer with a session link | `SUMMARY_template.md:7` | The attribution reminder in this session names the trailer. Search 13.12.2026: GitHub issues (`anthropics/claude-code` #41873 and others) and claudeissues.com #72557 and #76899 describe the trailer, added by default. | Correct for cloud sessions. Not confirmed in the official docs, and it can be suppressed (`attribution.sessionUrl`, env `CLAUDE_CODE_SUPPRESS_SESSION_ATTRIBUTION`). |
| `get_session` returns the model and effort of the session | `SUMMARY_template.md:7` | Not checked. The audit journal `kernel/Lens_AUDIT.md:85` (2026-10-18, AE S91) rejected the finding «get_session нема» (the tool exists in interactive sessions, not in `claude -p`). | Not checked. Not proposed again. |
| The `lens-governance:` prefix marks a kernel file | `SUMMARY_template.md:7,39` | Repo convention: `PROFILE.md:19,57`, `CLAUDE_CODE.md:6`; `reviews/audit/2026-12-12_…review_store.md:31` (№18a) | Correct (internal convention, not an external claim). |

## (в) What I did not check

- Official Anthropic docs for the `Claude-Session` trailer and `attribution.sessionUrl` (no official page found in one search).
- Behavior of `start_facts.py` on live product repos. I did not run the code or the `selftest`, only read it.
- Finding №2 is a wording judgment. How a real agent reads «машина» was not tested.
- `.env` files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked.
- This audit did not run your code or prompts, so it has not measured what any change does on your project. Test each change before you rely on it.
- Nothing was skipped under the path rules. The file is inside the project and no symlink check applied.
- Nothing was deleted or edited. Groups 3 and 4 are not applicable (a template has no tool or request code).

Scope: /home/user/lens-governance/tools/claude-code/templates/SUMMARY_template.md (only lines 7, 37, 39 and their conflicts with the rest of the file)
Target model: Sonnet 5.5 (claude-sonnet-5-5, the audit-running model; the request named none)

Sources:
- [anthropics/claude-code#41873](https://github.com/anthropics/claude-code/issues/41873) (зі звіту Sonnet — не перевірено)
- [claudeissues.com #72557](https://claudeissues.com/issue/72557-bug-model-leaks-private-session-url-into-git-commits-and-pr-bodies-via-claude-se) (зі звіту Sonnet — не перевірено)
- [claudeissues.com #76899](https://claudeissues.com/issue/76899-bug-attribution-sessionurl-should-default-to-false-opt-in) (зі звіту Sonnet — не перевірено)