<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · medium · 2026-12-29 · REPORT-1: stop_join.py -->

**Code audit: `/home/user/lens-governance/tools/claude-code/hooks/stop_join.py`**

Nothing was executed: my Python repro run was denied by the permission mode, and I did not work around it. Every "expected / gets" below comes from reading the code. The repro commands are for the orchestrator to run from `tools/claude-code/hooks` with `LENS_MARK_DIR=$(mktemp -d)` and `LENS_DRAFT` unset.

## (a) Findings

| № | file:line | Quote | What is wrong, with smallest repro | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/hooks/stop_join.py:27` | `return '\n\n'.join(x for x in (a, b, mb or ma) if x)` | **An addition cannot fix an incomplete «Маршрут».** State: a work report (≥400 chars, ≥2 tool calls) whose route lacks «Від тебе» is blocked with `route-part`. Input: `**Доповнення до звіту:**\n- **Від тебе:** нічого` with `stop_hook_active=true`. Expected: silence. Gets `route-part` again, even if the addition carries a whole new «Маршрут», because the first head wins. The agent has to rewrite, or it loops until the cap of 3 lets it through. | `promise-guard.sh` `route_verdict` (≈364–367): `ROUTE_HEAD.search` takes the first match, and `part` ends at `💡` or at a bold line such as `**Доповнення`. | High (code), not run | rewrite: either `route_verdict` accepts the missing parts from any later route or addition, or `glue` merges them into the first route. Add this case to the selftest. |
| 2 | `tools/claude-code/hooks/stop_join.py:13` | `лише з тим, чого бракувало (решту суд бачить у попередньому тексті)` | **The promise holds only for judges that read `turn_text`** (route, memory, marker). Gate ③ reads only the new message. State: a journal row «НЕ ЗРОБЛЕНО» from this session; report starts «не зроблено: …» and is blocked for something else. Input: an addition without those words. Expected: silence. Gets a block «у звіті нема „не зроблено: …“». | `promise-guard.sh:163` `SAID.search(msg[:1500])`, where `msg = last_assistant_message` (:143); only `proof_gap` (:208) uses `turn_text`. | High (code) | rewrite: gate ③ searches `turn_text`. Otherwise HEAD must say what an addition has to repeat. |
| 3 | `tools/claude-code/hooks/stop_join.py:64` | `(HEAD.format(n=len(rs)) + body)[:9800]` | **Remarks are cut silently although HEAD says «усі разом ({n})».** Input: `merge` of reasons `'a'*6000`, `'b'*6000`, `'THIRD'`. Expected: all three, or a notice. Gets `b` cut mid-way and no `THIRD`, with `n=3`. On the continuation `memory-guard`, `plan-web` and `handoff-remind` stay silent (`stop_hook_active`), so their cut remarks never arrive. | :64; `memory-guard.sh:82`, `plan-web.sh:158`, `handoff-remind.sh:278`. No ceiling warning covers the merged text (`fire` checks each hook separately). | High (code); how often real reasons exceed 9800 is unknown | rewrite: give each reason its own share of the budget and name what was cut, or save the full text to a file and put its path in `reason`. |
| 4 | `tools/claude-code/hooks/stop_join.py:67` | `кожен блок — раз, питання — лише у «Від тебе», один екран` | **The question rule is not implemented.** Input: `form('Чи мержити зараз?\n\n**Маршрут:**\n- **Від тебе:** нічого')`. Expected: a remark. Gets `[]`, then «✓ звіт готовий». `CLAUDE_CODE.md:258` promises the same check («питання поза „Від тебе“»). | :68–76 contains no check for `?`. | High | rewrite: flag lines ending in `?` outside code, quotes and the «Від тебе» block. Or drop the claim here and in `CLAUDE_CODE.md:258`. |
| 5 | `tools/claude-code/hooks/stop_join.py:75` | `if re.search(r'```text', body) and not re.search(r'(?i)переїжджаємо\|переїзд', bare)` | **False alarm on a legitimate paste block.** Input: `form('**Від тебе:** 1. Встав у налаштування:\n```text\nLENS=1\n```')`. Expected: `[]`. Gets «стартове повідомлення без переїзду — прибрати», so the draft fails and the agent is told to remove text Konst needs. | `PROFILE.md:78` allows «Текст для вставки … чи код входу — code block цілком». | High | rewrite: fire only when the ```` ```text ```` block looks like a start message (by a marker phrase the start template always has), not on any such block. |
| 6 | `tools/claude-code/hooks/stop_join.py:59` | `log(sid, 'sent-block' if rs else 'sent-ok')` | **The count meant to show whether drafts remove stops is inflated.** Input: `merge('{"reason":"r"}','y'); merge('','y'); tally('y')`, i.e. one reply blocked and then supplemented. Expected: «без зупинки 0 · зупинено 1». Gets «без зупинки 1 · зупинено після надсилання 1». | `merge` never sees `stop_hook_active`, so a passing continuation counts as a clean reply. | High | rewrite: pass the flag to `merge` and log a passing continuation under a separate kind, or not at all. |
| 7 | `tools/claude-code/hooks/stop_join.py:81` | `'stop_hook_active': False, 'last_assistant_message': t, 'turn_text': t` | **A draft of an addition is judged as a whole report.** State: a block has already happened and the report is on screen. Input: `lens-hooks.sh report add.txt` with only the missing route line. Expected: ✓, as Stop would pass it. Gets marker and memory-line remarks. | :81; `lens-hooks.sh:232` uses an empty temporary `LENS_MARK_DIR`, so the previous text is not available. | Medium (code) | rewrite: when the draft starts with «Доповнення», copy the session state file into the temporary dir and set `stop_hook_active=True` for `join` only, without silencing the other judges. Otherwise document that additions are not drafted. |
| 8 | `tools/claude-code/hooks/stop_join.py:27` | `(a, b, mb or ma)` | **A misplaced marker in an addition passes.** Input: `glue('A\n\n'+M, 'B\n\n'+M+'\nхвіст')`. The new message has a marker followed by text, so `mb=''` and the old `ma` is appended at the end. `mark-not-last` then passes although the screen ends with «хвіст». | :21 and :27; `marker_verdict` runs on `turn_text`. | High (code) | rewrite: append `ma` only if `b` contains no `MARK` line. |

## (б) External claims

| Claim | file:line | Source (read 2026-12-29) | Verdict |
|---|---|---|---|
| `stop_hook_active` is true on a continuation caused by a Stop hook | `stop_join.py:31` | https://code.claude.com/docs/en/hooks, Stop input | Correct |
| Output is `{"decision":"block","reason":…}` | `stop_join.py:64` | same page, Stop decision control | Correct |
| `reason` needs a cut at 9800 | `stop_join.py:64` | same page: the 10,000 cap is listed for `additionalContext`, `systemMessage`, `initialUserMessage` and plain stdout | Not verified for `reason` |

## (в) What the tests would miss

| № | Check | Defect | Why it passes | Case that catches it | Confidence |
|---|---|---|---|---|---|
| 1 | `stop_join.py:93` | `merge` deletes the state file on a block too | Only deletion after an empty merge is asserted; the continuation in `lens-hooks.sh:184` carries its own memory line and marker | `join`, blocking `merge`, `join(active)`: `turn_text` must contain the first text | High |
| 2 | `stop_join.py:87–90` | State is not saved on a continuation (a second addition loses the first) | No three-step chain is tested | Three `join` calls; the third sees both earlier texts | High |
| 3 | `stop_join.py:94–95` | The duplicate regexes for «Маршрут», «💡» or «Що ти побачиш» are broken | Only the «Від тебе» duplicate is tested | One duplicate case per block | High |
| 4 | `stop_join.py:95–96` | `LIMIT` lowered to a few hundred, or the marker counted in the length | The only "silent" report is very short; no long report with a marker | 2500 chars plus a marker gives `[]` | High |
| 5 | `stop_join.py:91–92` | Long reasons are dropped (finding 3) | The test reasons are a few characters | Two 6000-char reasons; both must be represented | High |
| 6 | `stop_join.py:78–81` | `draft()` or the `report` path is broken | Neither this selftest nor the REPORT-1 cases (`lens-hooks.sh:180–184`) call them | `report` on a good draft gives ✓, on a bad one exit 1 | Medium (grep found no such test) |

## (г) Better solutions

| What | Why better | Cost | Example in repo |
|---|---|---|---|
| Split the size budget instead of slicing the tail | Every judge's remark survives, at least in part | About 5 lines and one test | `profile_parts.py` already splits text to stay under 10,000 (`lens-hooks.sh:193`) |

## (ґ) Not checked, and rejected candidates

- **Not run:** all repros and the selftest, including the `SJ_INJECT=1` mutation.
- **Not verified, outside the judged file:** `lens-hooks.sh:230–234` ignores the exit status of `draft` and `form`. A crash there, for example on a non-UTF-8 draft, might end in «✓ звіт готовий». The judges may still block on empty input. Check by running `report` on a file containing byte `0xff`.
- **Not verified:** `draft()` takes the newest transcript by mtime, so with parallel sessions it may pick another session's ID. Check with two transcripts in `~/.claude/projects/*/`.
- **Rejected:** another Stop hook blocks after our clean pass deleted the state. `~/.claude/settings.json` registers only `lens-hooks.sh` for Stop; other settings layers were not checked.
- **Rejected:** `join` failing and losing the input. It prints the raw JSON, and the judges fall back to `last_assistant_message`.
- **Rejected:** an addition with no marker inheriting the old one. This is intended.
- **Rejected:** non-block hook output dropped by `merge`. The Stop judges I grepped emit `decision`/`reason` on their Stop paths.
- **Audit journal:** grep for `REPORT-1|stop_join` in `*JOURNAL*.md` found no deliberate exemptions.

Scope: /home/user/lens-governance/tools/claude-code/hooks/stop_join.py
Target model: claude-sonnet-5-6

## Вироки агента (29.12.2026)

| № | вирок | що зроблено |
|---|---|---|
| а1 · а2 · а4 · а5 · а7 · а8 | прийнято | те саме, що Sol №4, №6, №7, і: «не зроблено» шукаємо в усьому тексті ходу; чернетка доповнення бачить попередній звіт; маркер посеред доповнення старим не прикривається |
| а3 | прийнято | `fit`: кожне зауваження лишається хоч частиною, повний текст — файлом |
| а6 | прийнято | чисте доповнення — окремий рахунок (`add-ok`) |
| в1–в5 | прийнято | нові випадки selftest: 10 → 21 |
| в6 | прийнято | `report` — у `lens-hooks.sh start-test`: чиста, хибна, нечитна чернетка |
