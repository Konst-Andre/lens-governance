<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
**(а) Findings**

`V` = `kernel/wsd/Lens_verdict_protocol.md`

| № | file:line | Quote | What's wrong (scenario) | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `V:580`, `V:583` | «агент збирається написати «виправлено», «закрито», «вже не …»» / «Без нього правку не починати.» | The trigger fires after the fix, but steps 1–2 must happen before it. The agent gets a recording, edits the code, goes to write «виправлено», only then opens 2.19, and finds that step 1 can no longer be done. The rule gives no way out. | `V:3` «AUTO-READ: ні»; the `CLAUDE.md:24` route fires on the same late event («пишу «виправлено»») | High | rewrite `V:580`: «**Тригер.** Запис чи знімок з телефона показав ваду, а агент збирається її правити або писати «виправлено», «закрито», «вже не …». Правку вже зроблено без рядка заміру — «зараз» зняти з того самого запису, що показав ваду, до будь-якого з цих слів.» Change the consumer `CLAUDE.md:24` too: «правлю ваду з телефона або пишу «виправлено» про неї (2.19)». |
| 2 | `V:585` | «Кожен новий запис починається з переміру вад, які вже названо виправленими» | By step 4, only device-confirmed defects are called «виправлено». Defects at «правку зроблено» or «тест ✓» are the ones waiting for a new recording, and they are not re-measured. It also gives no outcome when the recording lacks the defect's scenario. | `V:586` ««Виправлено» — лише третє» | High | rewrite: «3. **Кожен новий запис починається з переміру вад у стані «правку зроблено» чи «тест ✓», тоді вже названих «виправлено»**, і лише потім — нове. Сценарію вади в записі нема — так і написати, стан не міняється. Окремого запису в Konst для цього не просити, коли свіжий уже є.» |
| 3 | `V:588` (and `V:586`) | «Рядок «виправлено / закрито» про ваду з пристрою в плані чи самері» | The detector omits «вже не …», the exact phrase of the incident. It checks only the plan and summary, not the report, journal or recipe. Step 4 also reserves only «Виправлено», so «вже не меншає» after «тест ✓» passes. | `V:580` lists three phrases; `V:590` «вже не меншає», «план, самері, журнал і рецепт-кандидат» | High | rewrite the last sentence of `V:586`: ««Виправлено», «закрито», «вже не …» — лише третє.» Rewrite the first sentence of `V:588`: «**Детектор (К2).** Рядок «виправлено / закрито / вже не …» про ваду з пристрою у звіті, плані, самері, журналі чи рецепті не має «було → стало» і часу запису → ✗.» Keep the no-hook decision. |
| 4 | `V:583` | «У план іде рядок: команда приладу · число зараз · число, яке має стати.» | Some defects have no instrument mode or number: a missing element, wrong text, broken choreography seen by eye. Combined with «Без нього правку не починати», the fix is blocked or the agent invents a number. | `V:566` (2.18) allows one-off measurements and the agent's own eyes where no mode exists | Medium | rewrite: «1. **Замір — до правки.** У план іде рядок: чим міряно (режим приладу, разовий замір чи ознака на кадрі — `2.18`) · зараз · має стати; дефект без числа — «є → нема» з кадром. Без нього правку не починати.» |
| 5 | `V:586` (and `V:585`) | ««на iPhone підтверджено: було → стало, запис ГГ:ХХ»» | Nothing requires the recording to come from the build with the fix, or from the same scenario and measurement. «свіжий» is undefined, and the time has no date. A pre-deploy or cached-build recording can be offered as confirmation, especially for a defect whose value varies between recordings. | `V:509` (2.15) requires «збірка на момент суду»; `V:566` ledger rows carry «версія · тема · сценарій»; heading `V:578` says «тим самим заміром», no step does | Medium | rewrite the third status: ««на iPhone підтверджено: було → стало, запис ДД.ММ ГГ:ХХ, збірка <версія>»», then add: «Запис знято після викладки цієї збірки, сценарій і замір — ті самі, що в п. 1.» |
| 6 | `V:584` | «Умов не відтворити — у звіті «тест цього не бачить».» | The status «тест ✓» in step 4 stays available. The report can say both «тест ✓» and «тест цього не бачить» about the same defect. | `V:586` lists «тест ✓» with no condition | Medium | rewrite: «Умов не відтворити — замість «тест ✓» у звіті «тест цього не бачить».» |
| 7 | `V:592` | «у Bugzilla ваду відкривають знову, коли симптом повторився в людей.» | This claim has no address. The source I found supports reopening when verification shows the problem remains, not «в людей» after release. | [webkit.org/bug-life-cycle](https://webkit.org/bug-life-cycle), fetched 24.12.2026 | Medium | rewrite: «у WebKit Bugzilla ваду переводять у REOPENED, коли перевірка показала, що проблема лишилась — webkit.org/bug-life-cycle.» |

**(б) External claims**

| Claim | file:line | Source + date | Verdict |
|---|---|---|---|
| A test must first fail on unfixed code, otherwise it proves nothing | `V:592` | [flaviocopes.com](https://flaviocopes.com/courses/practical-debugging/write-a-regression-test/), no page date, fetched 24.12.2026 | Correct. The page also requires failure on the bug's actual symptom. |
| In Bugzilla a bug is reopened when the symptom recurs for people | `V:592` | [WebKit life cycle](https://webkit.org/bug-life-cycle), fetched 24.12.2026 | Not verified as worded (finding 7) |

**(в) What the checks will miss**

| Check | Defect | Why it passes | Case that catches it |
|---|---|---|---|
| `V:588` detector | «виправлено: 108 → 91, запис 23:54» | It checks that «було → стало» exists, not that «стало» meets the target from step 1 | «стало» differs from the planned number → ✗ |
| `V:588` detector | A plausible «було → стало» from a recording of the old build | Only a time is required | Recording older than the deploy, or no build version → ✗ |
| `V:584` red-then-green test | On old code the test fails for an unrelated reason, such as a function that does not exist yet | «червоний на старому коді» is satisfied by any failure | The failure must be an assert on the symptom and number from step 1 |
| `V:586` third status | A flickering defect happens to score low in one recording | One «було → стало» is enough. Gray frames were 8 at 23:29 and 2 at 23:54 (`QR-Lens:lens/shots/QRL-31_zapusk/PLAN.md:84`) | Set a threshold in step 1 and require at least two recordings for flicker |

**(г) Better solutions**

| What | Why better than now | Cost | Source / example |
|---|---|---|---|
| One row per device defect in the product plan: now · target · status (fix / test / iPhone) | Step 3 re-measures every row without iPhone status instead of relying on memory | One row per defect | `QR-Lens:lens/shots/QRL-31_zapusk/PLAN.md:111` already has «Замір до → після» |
| Take «було → стало» from two rows of the 2.18 measurement ledger | Version and scenario are recorded with the number, so they can be compared | Each product needs a ledger path | `V:566`, EquipLens `device_ledger.tsv` |
| Show the build version on screen so every recording contains it | The frames prove which build was recorded | A small UI element in each build | `V:35-42` (1.12: the instrument prints itself in the UI) |

**(ґ) Not checked, rejected candidates, assumptions**

- Rejected, `V:7`: «`2.16`–`2.19` народились тут» is consistent with the file.
- Outside scope, for the orchestrator: `kernel/Lens_INDEX.md:91` still lists only `2.4`–`2.15` for this file.
- Rejected: the 24.12 date against the commit of 23.12 22:27 UTC is consistent with a local time after midnight.
- Rejected: «iPhone» in step 4 against «телефона» in the trigger reflects the device actually in use.
- Rejected: PC recordings of site products fall outside the trigger. The rule was written from a phone incident, so this is a scope choice.
- Rejected: «Гачка нема свідомо» is a reasoned decision, and `promise-guard.sh` does have the shadow mode it mentions.
- Rejected: a conflict or copy with the general layers. `PROFILE.md:51` (the device decides) agrees with 2.19, and my searches of the profile found no copy.
- Audit journal: I found no `kernel/Lens_AUDIT.md` entry about 2.19.
- Incident facts in `V:590` match `QR-Lens:lens/shots/QRL-31_zapusk/PLAN.md:125` and `:185`. I did not check that the error reached the journal and recipe candidate.
- `doc_health.py` was not run, and neither were any tests. A Python command to read the sibling tool was denied, so I searched the files instead.
- The Mozilla wiki page on bug statuses returned "Access Denied", and the Bugzilla docs page gave no reopening text.
- This audit did not run your code or prompts, so it has not measured what any change does on your project. Test each change before you rely on it.
- .env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked.
- No files were changed.

Scope: /home/user/lens-governance/kernel/wsd/Lens_verdict_protocol.md (only lines 7 and 578–597, and their conflicts with the rest of the file)

Target model: claude-sonnet-5-6 (the model running the audit; the request named none)