<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · gpt-6.2-sol · high · 2026-12-29 · аудит tools/claude-code/PROFILE.md -->

**Предмет:** `tools/claude-code/PROFILE.md` · ізоляція ОС, shell ✓, тека /home/user/lens-governance · токенів 1640889 · 318 с

## Прохід 1 — репо

### (a) Findings

| № | File:line | Verbatim quote | Defect and scenario | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/PROFILE.md:76` | «а одне уточнення — її останнім рядком» | A short reply asking for one missing detail has two competing endings. Putting the question last displaces the mandatory marker and triggers Stop. | `tools/claude-code/PROFILE.md:80`; `tools/claude-code/hooks/promise-guard.sh:329` | High | rewrite → «а одне уточнення — останнім змістовим рядком перед службовими рядками й маркером» |
| 2 | `tools/claude-code/PROFILE.md:81` | «чернетка у файл» | On a clean, no-change turn, saving the draft as an untracked file in a writable session repo makes preflight reject `пам'ять: нового нема`. The draft itself creates the dirty state. | `tools/claude-code/hooks/promise-guard.sh:54`, `:305`, `:310` | High | rewrite → «чернетка в тимчасовий файл поза робочими деревами репо» |
| 3 | `tools/claude-code/PROFILE.md:78` | «після нього в цій сесії не працюю» | If Stop finds an unfinished revision after the agent sends the handoff text, this rule says to stop work while the hook requires a revision, commit, push, and updated handoff text. | `tools/claude-code/PROFILE.md:81`; `tools/claude-code/hooks/handoff-remind.sh:295`, `:297` | High | rewrite → «стартове — лише при переїзді; сесію завершую після проходу Stop або після виправлень і доповнення з актуальним стартовим» |
| 4 | `tools/claude-code/PROFILE.md:76` | «Де ми (пункт і крок) · Далі (1–3 кроки)» | In a repo with a step map, the reminder says to paste `маршрут: ▶ A-2 · далі A-3` verbatim into `Маршрут`. On its own it lacks the required fields. Inside the prescribed block on its own line, it counts as a second heading. It also supplies bare IDs. | `tools/claude-code/hooks/route-remind.sh:99`; `tools/claude-code/route_check.py:240`, `:297`; `tools/claude-code/hooks/stop_join.py:18`, `:97`; `tools/claude-code/PROFILE.md:82` | High | rewrite → «Де ми (пункт і крок) · Далі (1–3 кроки). Якщо гачок дав рядок `route_check`, переношу з нього дані в ці поля й додаю назви до `id`» |
| 5 | `tools/claude-code/PROFILE.md:75` | «План чи рішення замість зробленого — теж тут.» | A plan written as bullets directly under `Зроблено` follows the profile’s placement but can leave the plan checks inactive. The consumer looks for a line beginning with `План` or `Мікроскоп`. | `tools/claude-code/hooks/plan-web.sh:48`, `:184`; `tools/claude-code/PROFILE.md:31`, `:48` | High | rewrite → «План чи рішення замість зробленого — тут, з нового рядка «План:» або «Рішення:»; мікроскоп — окремим блоком «Мікроскоп:».» |
| 6 | `tools/claude-code/PROFILE.md:72` | «Обсяг — до екрана ПК (≈ 2600 знаків)» | A 3,000-character paste block must appear in full under line 78. Preflight exempts it from the cap, while the profile leaves the exemption implicit. | `tools/claude-code/PROFILE.md:78`; `tools/claude-code/hooks/stop_join.py:12`, `:92`, `:103` | High | rewrite → «До 2600 знаків тексту без блоків коду, маркера й адрес посилань; подробиці — у репо, у чат посилання» |
| 7 | `tools/claude-code/PROFILE.md:82` | «`id` пункту черги — завжди з назвою» | The rule now sits wholly inside `ЗВІТ` and drops its explicit scope. An agent can reasonably apply it only to reports and leave a bare ID in a standalone handoff. The v26 audit already resolved this ambiguity by naming the surfaces. | Baseline `08bafb7a:tools/claude-code/PROFILE.md:75`; `kernel/Lens_AUDIT.md:128`; `tools/claude-code/hooks/signs.py:106` | High | rewrite → «`id` пункту черги в будь-якому тексті для мене (звіт · «Від тебе» · 💡 · стартове) — завжди з назвою» |

### (b) External claims

| Claim | File:line and verbatim quote | Source and date | Verdict |
|---|---|---|---|
| About 2,600 characters fit in one desktop chat viewport. | `tools/claude-code/PROFILE.md:72` «до екрана ПК (≈ 2600 знаків)» | — | не перевірено |
| A Markdown link can open a source file at a specific commit and line. | `tools/claude-code/PROFILE.md:75` «файл:рядок — markdown-посиланням на GitHub, прив'язаним до SHA» | — | не перевірено |
| The session event query exposes rate-limit measurement events. | `tools/claude-code/PROFILE.md:80` «свіжий list_events (rate_limit_event)» | — | не перевірено |
| A stop hook can request a continuation after the original response becomes visible. | `tools/claude-code/PROFILE.md:81` «Гачок зупинив уже надісланий звіт» | — | не перевірено |
| The mobile client collapses the earlier response text when the same turn continues. | `tools/claude-code/PROFILE.md:81` «iOS згортає попередній текст ходу» | — | не перевірено |
| Markdown link syntax renders clickable links in the chat client. | `tools/claude-code/PROFILE.md:82` «Посилання для мене — клікабельні: markdown [назва](адреса).» | — | не перевірено |
| The coding-agent client can compact conversation context automatically without a manual command. | `tools/claude-code/PROFILE.md:83` «стиснення — автоматичне, /compact не прошу» | — | не перевірено |

### (c) What the checks miss

| № | Check and verbatim quote | Defect | Why it passes | Case that catches it | Confidence |
|---|---|---|---|---|---|
| 1 | `tools/claude-code/hooks/profile_parts.py:75` `rest.startswith("Історія версій")` | `profile-test` allows old versions in the current-version line (`PROFILE.md:7`). | The accepted history pointer allows any suffix. The negative test at `:90` inserts history *before* the pointer. | Append ` Стара версія: v33.` after the existing sentence and require `version_ok` to reject it. | High |
| 2 | `tools/claude-code/hooks/stop_join.py:92` `bare = re.sub(r'```.*?```', '', body, flags=re.S)` | A paste block can follow the service lines (`PROFILE.md:73`, `:78`, `:79`). | Form checking drops the block before ordering, and the memory check accepts its line anywhere. `tools/claude-code/hooks/promise-guard.sh:302` | Move a valid paste block below `пам'ять` but above the final marker. Require a preflight error. | High |
| 3 | `tools/claude-code/hooks/stop_join.py:102` `len(q) > (0 if ROUTE.search(bare) else 1)` | Two clarifications pass as one (`PROFILE.md:76`). | The checker counts matching lines, and the short-answer fixture has one question mark. `tools/claude-code/hooks/stop_join.py:101`, `:134` | `form("Котрий екран? Який браузер?")` should flag the second clarification. | High |
| 4 | `tools/claude-code/hooks/promise-guard.sh:369` `if not re.search(rx, part, re.I)` | A route can pass with no actionable next step or pending-action status (`PROFILE.md:76`). | The Stop check searches for words anywhere in the route. Draft form checking only looks for `Де ми` anywhere after its heading. `tools/claude-code/hooks/stop_join.py:99` | In a 400+ character work report with two tool calls, use `**Маршрут:**` followed only by `Де ми: далі уточню заголовки «Не зроблено» та «Від тебе».` Require both checks to flag the missing fields. | High |
| 5 | `tools/claude-code/hooks/lens-hooks.sh:238` `Traceback\|[Ss]yntax ?[Ee]rror\|Error:\|command not found` | A silently failed Stop judge can still yield preflight ✓ (`PROFILE.md:81`). | The Stop runner at `:276` loses exit status. Preflight relies on recognizable stderr. The current fixture at `:187` covers invalid UTF-8, a different failure from REPORT-1’s accepted fix. | In an isolated copy, have a Stop judge exit 7 with empty output on an otherwise clean draft. Require `report` exit 2 and the judge’s name. | High |
| 6 | `tools/claude-code/hooks/ctx_watch.py:199` `fs = own or glob.glob` | Preflight can judge a different session (`PROFILE.md:81`). | The REPORT-1 fix prefers the named transcript, then falls back to the newest unrelated transcript when the named one is absent. The fixture at `tools/claude-code/hooks/lens-hooks.sh:185` always supplies the matching file. | Set a session ID with no matching transcript and supply a different session’s valid log. Require preflight to report missing session evidence. | High |
| 7 | `tools/claude-code/hooks/ctx_watch.py:122` `not (now >= rs[-1][2] > 0)` | The marker presents an expired weekly value as current (`PROFILE.md:80`). | The expiry condition checks only the five-hour reset. The weekly fixture always puts its reset in the future. `tools/claude-code/hooks/ctx_watch.py:360` | Use a one-minute-old sample, five-hour reset in the future, and weekly reset 30 seconds ago. Require the weekly value to be marked stale or omitted. | High |
| 8 | `tools/claude-code/hooks/ctx_watch.py:185` `if lw and ctx < n['r']: return lw` | A quota warning hides the compaction-count migration instruction (`PROFILE.md:83`). | The quota branch returns before `cap(n)`. The quota fixture covers the warning in isolation. `tools/claude-code/hooks/ctx_watch.py:151`, `:368` | Set `comp=3`, context below the revision threshold, a configured window, and fresh five-hour utilization of 86%. Require both the revision and migration instructions. | High |

### (d) Better solutions

| What | Improvement | Cost | Repo example |
|---|---|---|---|
| Parse the report structure once and share it between draft validation and Stop. | Both consumers can validate actual field boundaries and put an addition back into its intended block. | One parser, two call-site changes, and fixtures for complete reports and additions. | `tools/claude-code/route_check.py:53`, `tools/claude-code/hooks/signs.py:29` |
| Distinguish a clean judge, a judge with remarks, and a judge that failed. | Preflight can keep every available remark and accurately signal an incomplete check. | Preserve exit status per Stop judge and add a quiet-failure fixture. | `tools/claude-code/hooks/lens-hooks.sh:79`, `:185` |

### (e) Unverified and rejected candidates

- Static review at `c07cfae1`. Hook fixtures, live delivery, and mobile rendering were left for verification. The workspace stayed unchanged. External claims await the online pass.
- Startup-warning order. `kernel/Lens_AUDIT.md:26` keeps the existing placement. `CLAUDE.md:9` and `tools/claude-code/PROFILE.md:58` still specify it, with precedence supplied by `tools/claude-code/PROFILE.md:16`. The warnings can follow the summary before `Зроблено`.
- Private proof links and custom report layouts. The local rules and scope exceptions already resolve them. `CLAUDE.md:7`; `tools/claude-code/PROFILE.md:16`, `:18`.
- Repeated full reports after Stop. The prior verdict deliberately counts the repeat and avoids adding another block once the text is visible. `reviews/xreview/2026-12-29_report-1-прилад-звіту-без-заміру-прилад-новий-жи.md:40`; `tools/claude-code/hooks/stop_join.py:40`.
- Prior failures involving a missing route field in an addition, unreadable drafts, and a misplaced marker hidden by the old one. Current code and fixtures cover those specific cases. `tools/claude-code/hooks/promise-guard.sh:728`; `tools/claude-code/hooks/lens-hooks.sh:189`; `tools/claude-code/hooks/stop_join.py:128`.
- Weekend, device, or viewport variations in marker and report rendering require a live check. Compare the same report and continuation in the desktop and mobile clients, recording client versions and viewport dimensions.

Scope: /home/user/lens-governance/tools/claude-code/PROFILE.md  
Target model: Claude Code and Project session agents, version unspecified. Audit performed by GPT-6 (Codex).

## Прохід 2 — світ (✓ 171 с)

Checked on December 29, 2026. I treated the coding agent as Codex and the mobile client as ChatGPT for iOS. “Undated” means the source page shows no publication or update date.

| Claim | Source URL + page date | Verdict | What the text should say instead |
|---|---|---|---|
| About 2,600 characters fit in one desktop chat viewport. | [W3C WCAG 2.2, Reflow](https://www.w3.org/TR/WCAG22/#reflow), Dec 12, 2024 | не перевірено | Keep the summary short and put the key findings first. How much fits on screen depends on the window size, zoom, and formatting. |
| A Markdown link can open a source file at a specific commit and line. | [GitHub Docs, permanent links to code](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-a-permanent-link-to-a-code-snippet), undated | вірно | Use `path:line` as the link label and GitHub’s **Copy permalink** URL as the destination. The URL pins the file to a commit SHA and highlights the selected line. For a rendered Markdown file, use `?plain=1` before `#L<number>`. |
| The session event query exposes rate-limit measurement events. | [Codex App Server, auth and account API](https://learn.chatgpt.com/docs/app-server#auth-and-account-api), undated | не перевірено | For Codex App Server integrations, fetch a current rate-limit snapshot with `account/rateLimits/read` and listen for `account/rateLimits/updated`. The public docs do not establish that `list_events` exposes `rate_limit_event`. |
| A Stop hook can request continuation after the original response becomes visible. | [Codex Stop hook](https://learn.chatgpt.com/docs/hooks#stop), undated · [App Server streaming events](https://learn.chatgpt.com/docs/app-server#streaming-deltas), undated | не перевірено | A `Stop` hook can ask Codex to continue the turn. Whether the earlier reply was already visible is a separate client behavior that needs to be observed on the client in use. |
| The iOS client collapses the earlier reply when the same turn continues. | [Codex on mobile](https://learn.chatgpt.com/docs/mobile), undated · [ChatGPT and Codex changelog](https://learn.chatgpt.com/docs/changelog), iOS entry dated Dec 1, 2026 | не перевірено | If this occurs, report the affected iOS app version and the steps that reproduce it. The public mobile docs do not establish this as standard behavior. |
| Markdown link syntax renders clickable links in chat. | [CommonMark inline links](https://spec.commonmark.org/0.31.2/#links), Jan 28, 2024 · [Codex Markdown link rendering](https://github.com/openai/codex/pull/53725), Oct 13, 2026 · [ChatGPT and Codex changelog](https://learn.chatgpt.com/docs/changelog), iOS entry dated Dec 1, 2026 | вірно | Use `[label](https://…)` for links in Markdown-rendered messages. Link activation and where the link opens depend on the client. The iOS release note specifically confirms that Codex task links in replies open in the app. |
| Codex can compact conversation context automatically without `/compact`. | [Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference#model-auto-compact-token-limit), undated · [Codex CLI changelog](https://learn.chatgpt.com/docs/changelog), Dec 23, 2026 entry | вірно | Codex can compact conversation history automatically at its token threshold. The threshold uses model defaults unless configured, so routine compaction requires no `/compact` command. |

**Better solutions**

1. **Put the findings first and link to the full report.** Keep the chat summary short and give each code finding a commit-pinned `path:line` link in the full Markdown report. This keeps the summary easy to scan across viewport sizes and preserves the exact evidence. [W3C Reflow](https://www.w3.org/TR/WCAG22/#reflow) · [GitHub permalinks](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/creating-a-permanent-link-to-a-code-snippet)
2. **Use the documented rate-limit interface.** Take a fresh snapshot with `account/rateLimits/read`, then subscribe to `account/rateLimits/updated` if ongoing measurements are needed. Record the limit bucket and reset window alongside each reading. [Codex App Server](https://learn.chatgpt.com/docs/app-server#auth-and-account-api)
3. **Publish one consolidated final report after validation.** Run the checks before the final reply. In an App Server integration, publish the report after `turn/completed` reports status `completed`, so a hook continuation can finish before the report is delivered. [Codex Stop hook](https://learn.chatgpt.com/docs/hooks#stop) · [App Server turn events](https://learn.chatgpt.com/docs/app-server#turn-events)

## Вироки агента (29.12.2026, Світло УЗ S19)

| № | вирок | що зроблено |
|---|---|---|
| a1 · a2 · a4 · a6 · a7 | прийнято | профіль v35, «ЗВІТ» |
| a3 | прийнято частково | після стартового — тільки виправлення за гачком |
| a5 | прийнято | «План:», «Рішення:», «Мікроскоп:» — з нового рядка |
| c1–c8 | прийнято, зроблено 31.12.2026 (`HOOK-8`) | кожне відтворено й має зуб: `profile-test`, `stop_join`, `promise-guard`, `ctx_watch`, `start-test` (c5) |
| d1 · d2 | d2 — зроблено (`HOOK-8`: збій судді ≠ «чисто»); d1 — не робимо | один розбір звіту на чернетку й Stop — покращення, не вада: решту полів ловить `route_verdict` |
| Sonnet 5.6 medium: 1 · 3 · 4 · 6 · 9 | прийнято | збіг із a1, a5, a7 і рядки «номери — лише порядок», «те, що не чекає» |
| Sonnet: 2 | свідомо лишаємо | місце ⚠ старту вирішено раніше (`kernel/Lens_AUDIT.md`) |
| Sonnet: 5 · 7 · 8 | свідомо лишаємо | поріг знає гачок; Project не вживаємо; «ідей нема» — слова Konst |
