<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2027-01-01 · Sonnet tools_claude-code_CLAUDE_CODE.md -->

| Scope / model |
|---|
| Scope: /home/user/lens-governance/tools/claude-code/CLAUDE_CODE.md |
| Target model: claude-sonnet-5-6 |
| Only the requested lines and their conflicts with the rest of the file. Evidence comes from reading code; no project script was run. Path prefix `CC` = `tools/claude-code/CLAUDE_CODE.md`, `T` = `tools/claude-code`. |

## (а) Findings

| № | file:line | quote | what is wrong (scenario) | evidence | confidence | action |
|---|---|---|---|---|---|---|
| 1 | CC:45 | «третій і далі не зупиняються: прилад пише ⓘ з лічбою й ціною, `--why` — за бажанням» | False. `run` exits 2 once the cap is hit: 3 rounds since the last clean one, or from round 2 when the stopping count does not fall. Conflicts with CC:47 and CC:376. | `T/handoff_exam.py:1992-1993`, `:908-920`; `T/exam_stop.py:19` `CAP = 3` | high | rewrite the fragment: «понад орієнтир — рядок ⓘ з лічбою й ціною; **стеля**: 3 кола від останнього чистого або зупиняльних не меншає → `run` відмовляє (вихід 2), нове коло — лише на слово Konst: `run --konst "<слово>"`» |
| 2 | CC:48 | «Обхід — лише слово Konst «без іспиту»; вимкнути — `LENS_EXAM_AUTO=0`» | False. Stop also lets the turn end after 3 blocks on the same state, or on an "honest line" in the reply («не вдався», «ще йде» after `wait`, «не завершено» on continuation, «стеля іспиту»). An agent blocked 3 times finishes with no verdict. | `T/exam_auto.py:25` `BLOCKS = 3`, `:216-221`, `:272`; selftest `:331`, `:382` | high | rewrite from «Гачок Stop не дає…» to the end: «Гачок Stop зупиняє хід, доки іспит іде, не має вироку чи не вдався, — але не вічно: пускає чесний рядок («іспит не вдався» при збої · «ще йде» після `wait` · «не завершено» на повторі · «стеля іспиту») або 3 зупинки на тому самому стані (печатка лишається ⚠); збій — «✗ … не вдався», не «✓». Без рядка — лише слово Konst «без іспиту»; вимкнути — `LENS_EXAM_AUTO=0`» |
| 3 | CC:376 | «тому на фінальному HEAD ще `python3 <ядро>/tools/claude-code/handoff_exam.py run`» | CC:48 says the exam starts by itself, but CC:376 orders a manual run with no condition. The auto exam already ran Haiku on this HEAD → a manual `run` opens a new round (the `claude` slot is taken) → paid twice and counted toward the cap of 3. | `T/handoff_exam.py:569-570` (joins only if `s not in last.get('calls')`); `T/exam_auto.py:8` | high (mechanism by reading) | rewrite: «тому на фінальному HEAD — іспит: машина вже запустила (`exam_auto.py wait`); `handoff_exam.py run` руками — лише коли на цьому HEAD фону не було чи він не вдався» |
| 4 | CC:378 | «ревізія → коміт → push → іспит `handoff_exam.py run` і свої руки» | Same conflict as №3, on the deferred-autocompact path. | as №3 | high | rewrite the fragment: «ревізія → коміт → push → іспит (фоновий — `exam_auto.py wait`; `handoff_exam.py run` — лише коли фону на цьому HEAD не було чи він не вдався) і свої руки» |
| 5 | CC:335 | «у самері продукту — лише вказівник на нього, `lens-governance@sha` чи `ID`» | A bare `ID` is rejected. Summary row «`commit-gate` хибне → `HOOK-12`» → ✗ (22), although the agent did what the rule says. Also, «рядком у `HOOK_JOURNAL.md`» is impossible without push (CC:333), and no such condition is stated. | `T/handoff_check.py:897` (accepts journal pointer or core sha only), `:702` | high | rewrite the first sentence: «**Слід** (є push; без push — пункт вище). Ваду приладу — рядком у `HOOK_JOURNAL.md`; у самері продукту — лише вказівник «журнал гачків» чи `lens-governance@sha` (сам `ID` поруч із «хибне» сторож (22) не приймає).» |
| 6 | CC:58 | «лишаються відкриті («відкрите», «кандидат», «рішення Konst», «НЕ ЗРОБЛЕНО») і рядки живої сесії» | «відкрите» keeps a row only when it is **bold** inside the verdict cell. A verdict «відкрите: чекає заміру» in plain text gets archived as closed. | `T/journal_rotate.py:12-13`, `:32-34` | high | rewrite: «лишаються відкриті (**відкрите** — лише жирним у вердикті; «кандидат», «рішення Konst», «НЕ ЗРОБЛЕНО» — будь-де у вердикті) і рядки живої сесії» |
| 7 | CC:169, 170, 172, 173 | «зуб — стенд `fit_v32`, 5 ✗ \|» | The header (CC:161) has 5 columns. Rows 169–170 have 3 and lack «коли брати» and «стан». Rows 172–173 have 4 and lack «стан». A product agent choosing a tool gets empty cells. | anchored grep on cell count matched exactly these 4 rows | high | add cells. 169: «\| примірка чи продукт зі скляними вікнами \| живий; зуб `--inject` \|». 170: «\| тіла з `overflow:hidden` і заокругленням \| живий; зуб `--inject` \|». 172: «\| живий \|». 173: «\| живий; зуб `--inject` \|» |
| 8 | CC:170 | «WebKit такий шар не обрізає (bugs.webkit.org 68196)» | The cited bug is RESOLVED FIXED (09.2022), so it does not support a present-tense claim. The iPhone observation itself may still hold. `svitlo-uz:tools/shots/corners.mjs:2` carries the same citation. | https://bugs.webkit.org/show_bug.cgi?id=68196, read 2027-01-01 | high (bug status) | rewrite: «WebKit такий шар часом не обрізає: на iPhone з-під картки стирчали кути (запис Konst 31.12; bugs.webkit.org 68196 закрито FIXED у 2022 — спирайся на спостереження)» |
| 9 | CC:47 | «Три кола — стеля: агент вирішує решту сам і пише в звіті» | Half the rule is missing. The cap also fires at round 2 when the stopping count does not fall. CC:376 states both conditions. | `T/handoff_exam.py:919` | high | rewrite: «Стеля — три кола або зупиняльних не меншає: агент вирішує решту сам і пише в звіті …» |
| 10 | CC:46 | «Публічний: без адрес, імен і приватних цитат» | The tool does not remove personal names or postal addresses. A «вада: x — …» text with a person's name goes into a committed public file. | `T/handoff_exam.py:1038-1043` (`_scrub`: quotes, code, emails, URLs, long tokens, digit runs only) | high | rewrite: «Публічний: прилад викидає лише цитати, код, пошту, посилання, довгі ключі й числа — імен і поштових адрес у «вада: …» не пиши сам» |
| 11 | CC:334 | «`⏸ чекає» — лише на назване: людину, рішення, прилад, подію» (verbatim in file: «⏸ чекає» — лише на назване: людину, рішення, прилад, подію) | The machine cannot recognise a decision or event written in plain Cyrillic. «⏸ чекає: вирок власника · до …» follows this line and gets ✗. CC:77 gives the real format. | `T/deadlines.py:79` `NAMED` | high | rewrite: «⏸ чекає» — лише на назване так, щоб машина впізнала: бектики, посилання, ім'я латиницею чи абревіатура.» |
| 12 | CC:376 | «свої перевірки (1)–(15), (17)–(18)» | Outdated list: the machine also runs (19)–(22), and CC:43 names (20) and (22). | `T/handoff_check.py:307`, `:350`, `:698-702` | medium | rewrite: «свої перевірки (перелік і номери — шапка приладу)» |
| 13 | CC:82 | «*ⓘ гілки входять у поточну* — видалити сам конектором Lens_GitHub» | CC:341 requires `compare/main...` → `ahead_by: 0` before any deletion. A branch contained in the current branch but not in `main` fails that check, so one line says delete and the other says don't. | CC:82 ⟂ CC:341 | medium | flag: decide whether CC:341 gets an exception («або гілка цілком у запушеній гілці сесії») or CC:82 gets the `main` condition |

## (б) External claims

| claim | file:line | source + date | verdict |
|---|---|---|---|
| WebKit does not clip such a layer (bug 68196) | CC:170 | bugs.webkit.org/show_bug.cgi?id=68196, 2027-01-01 | outdated (RESOLVED FIXED) |
| PreCompact hook with exit 2 blocks compaction | CC:378 | code.claude.com/docs/en/hooks, 2027-01-01 | correct |
| …since changelog v2.1.105 | CC:378 | — | not verified |
| Model ID `claude-haiku-5-5` | CC:82 | bundled claude-api model table (cached 2026-12-10), not a web page | correct |
| Ruff TD002 as analogue | CC:77 | — | not verified |
| iOS app hides intermediate text | CC:73 | Konst's observation | not verified |

## (в) What the checks miss

| № | check | flaw | why it passes | case that catches it | confidence |
|---|---|---|---|---|---|
| 1 | `T/handoff_check.py:894` (22) | Tool name and «хибне» in different table cells | `[^\|\n]{0,60}` cannot cross `\|` | `summary_fault('\| 3 \| `commit-gate` \| хибне спрацювання \|', tool_names())` → expect the row, get None | high |
| 2 | `T/handoff_check.py:808` (20) | «ядро» and «кандидат» in different cells | same `[^\|\n]` | `kernel_debt('\| правило для ядра \| кандидат \|')` → None | high |
| 3 | `T/handoff_check.py:865-872` | A «виправив» mark accepts any core code commit | Only checks that some `.py`/`.sh`/`.js` under `tools/` or `kernel/` changed, not the named tool or its selftest | `хибне: `promise-guard` → `lens-governance@<sha that edits only gate_run.sh>`` → green | high |
| 4 | `T/handoff_check.py:912-915` | A journal row without a session id is never judged | Rows are filtered by `key in l` | «хибне» row with no mark and no `session_…` → no ✗ | high |
| 5 | `T/deadlines.py:79` | «⏸» on nothing | Any capitalised Latin word counts as a name | «⏸ чекає: Later · до <date>» → no ✗ | high |
| 6 | `T/gate_run.sh:11` | A failing gate read as clean | Substring `✗ 0` anywhere in the last line | `gate_run.sh 'echo "py ✗ 1 · js ✗ 0"'` → no «✗ гейт:», no retry, no log | medium (needs a multi-counter gate) |

## (г) Better solutions

| what | why better | cost | example |
|---|---|---|---|
| `handoff_exam.py run` answers «вже є — `exam_auto.py wait`» when a background exam exists for this HEAD | Closes №3–4 in code instead of prose | a few lines + selftest | `T/exam_auto.py:8` already refuses the same HEAD twice |
| Tool rows stop restating caps and thresholds and point to the constant | №1, №9 and №12 are drifted copies | text edit | CC:335 «Формат міток і вік кандидатів — `tools/claude-code/handoff_check.py`» |
| `doc_health` warns when a table row has fewer cells than its header | Catches №7 automatically | about 10 lines + selftest | CC:79, `route_check` already parses tables per GFM |

## (ґ) Not checked and rejected candidates

| item | reason |
|---|---|
| CC:40 gate_run claims | Rejected: match `T/gate_run.sh`, and both `env_check` files print «✗ гейт:». |
| CC:269 `PG_INJECT` range and «Маршрут» fields | Rejected: match `T/hooks/promise-guard.sh` code; «Де ми» is judged by `stop_join`. |
| CC:73 / CC:269 removed shadow checks | Rejected: grep found leftover names only in `CC`, journals and `kernel/Lens_AUDIT.md`. |
| CC:249 | Rejected: the К-N exemption and the 60-trigram floor are omitted detail, not a wrong outcome. |
| CC:77 selftest list omits `idle` | Rejected: trivial. |
| CC:82 fresh merged branch ⟂ CC:377 (under 2 days not shown) | Rejected: two different tools (start ⓘ vs revision). |
| CC:376 table «питання · відповідь · правда з репо» ⟂ verdict format at CC:45 | Not proven: check whether `verdict` replaced the table. |
| CC:171, 169, 173 counts (26 ✓, 5 ✗, 12 вад) | Not run. |
| CC:170 current iPhone behaviour | Needs a device. |
| CC:43, 45, 93, 267–268, 329, 331–333, 336 | No separate finding beyond those above; not every sub-claim in the long rows was traced to code. |
| Outside scope | Grep found no `gate_run`, `exam_auto`, `exam_stop` or `native_check` in `T/MAP.md`, though CC:18 says new tools get a row there. Not audited. |
| Exclusions | .env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked. |
| Testing | This audit did not run your code or prompts, so it has not measured what any change does on your project. Test each change before you rely on it. |

Sources:
- [WebKit bug 68196](https://bugs.webkit.org/show_bug.cgi?id=68196)
- [WebKit bug 254151](https://bugs.webkit.org/show_bug.cgi?id=254151)
- [Claude Code hooks](https://code.claude.com/docs/en/hooks)

## Вироки агента (01.01.2027, Світло УЗ S32)

**✓ прийнято 13 · відхилено 0**

- 1 — звірено: стеля іспиту справді зупиняє `run`
- 2–13 — прийнято за цитатами коду у звіті; №13 — умова `main` лишається, виняток не додаємо; чекає «так»
