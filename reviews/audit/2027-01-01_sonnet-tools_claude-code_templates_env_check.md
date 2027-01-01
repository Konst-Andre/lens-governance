<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2027-01-01 · Sonnet tools_claude-code_templates_env_check -->

**(a) Findings** (scope: lines 32–33 and their conflicts with the rest of the file; nothing was run)

| # | file:line | quote | what is wrong (scenario) | evidence | confidence | action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/templates/env_check_template.sh:32` | `else gout=$(bash -c "$GATE_CMD" 2>&1); fi` | The two branches give different verdicts. The kernel clone is missing or predates `gate_run.sh`, and the gate prints `✗ 0` but exits 3. The fallback drops the exit code, line 35 passes, and `env_check` does not fail on the gate. With `gate_run.sh`, the same gate is `✗`. Line 11 also still defines "clean" by `✗ 0` alone. | `tools/claude-code/gate_run.sh:5`: «Чистий гейт = останній рядок «✗ 0» І вихід 0»; `:11` enforces it; template `:35` reads only the last line | high (code reading) | rewrite line 32 (block below); on line 11 change «чистий містить «✗ 0»» to «чистий містить «✗ 0» і вихід 0» |
| 2 | same file`:33` | `grep '^✗ гейт:' \| cut -c1-900` | `gate_run` emits one long line with the log path last, and consumers truncate it. The start dispatcher cuts alarm lines at 400 bytes. A flaky failure with more than about 155 bytes of test names (about 80 Cyrillic characters) loses part or all of the path. Line 33's own 900-byte cut can also clip the path in the worst case (four 160-byte names, plus an exit-code prefix or a long repo name). This breaks line 32's promise of «файлом повного виводу». | `tools/claude-code/hooks/lens-hooks.sh:125` and `:138` (`cut -c1-400`); `gate_run.sh:12,29`; this machine has coreutils 9.4, where `-c` counts bytes (see (b)) | 400-byte cut: high; 900-byte cut: medium (computed) | rewrite line 33 (block below) |
| 3 | same file`:32` | `повтором і файлом повного виводу` | A failing gate now takes up to its own duration plus 150 s, and the `✗ гейт` line appears only after the retry. A manual first-step run of a failing gate longer than about 60 s can hit the 120 s Bash default. The whole report is then lost, including the path of the log already saved. Copies that use `ENV_START` can likewise hit the dispatcher's limit of 180 s or less. Unchanged template copies go to the background job path there instead. | `gate_run.sh:18,20,29`; `lens-hooks.sh:118,135,137`; Bash default in (b) | medium | rewrite line 32: cap the retry (block below). A cap of 40 s narrows the window but does not close it. |

New text for lines 32–33 (covers findings 1–3):
```bash
if [ -f "$WK/tools/claude-code/gate_run.sh" ]; then gout=$(GATE_RETRY_MAX="${GATE_RETRY_MAX:-40}" bash "$WK/tools/claude-code/gate_run.sh" "$GATE_CMD"); else gout=$(bash -c "$GATE_CMD" 2>&1); rc=$?; [ "$rc" = 0 ] || { fail=1; echo "✗ гейт: вихід $rc (без gate_run — повтору й файлу виводу нема)"; }; fi   # ✗ гейта — з назвою, повтором і файлом повного виводу
gate=$(printf '%s\n' "$gout" | tail -1); printf '%s\n' "$gout" | grep '^✗ гейт:' | sed -E 's/ · (ХИТКИЙ:|повтор )/\n✗ гейт: \1/; s/ · повний вивід: /\n✗ гейт, повний вивід: /'
```
The 40 s value is my suggestion, not a measured one. A gate whose retry needs longer will be reported as «невідомо».

Consumers with the same `cut`: `tools/env_check.sh:27` (kernel) and `/home/user/svitlo-uz/tools/env_check.sh:32`. The svitlo-uz copy also has the same fallback branch.

**(b) External claims**

| claim | file:line | source and date | verdict |
|---|---|---|---|
| `cut -c1-900` limits characters (implied by the code) | template`:33` | Installed package: coreutils `9.4-3ubuntu6.3` (`/var/lib/dpkg/status`). [Bug 79631](https://debbugs.gnu.org/db/79/79631.html), 2025, says `-c` is treated as `-b`. [NEWS 9.12](https://raw.githubusercontent.com/coreutils/coreutils/v9.12/NEWS) adds multibyte support in a later release. Both were seen only as search summaries, 2027-01-01; the bug page fetch failed. | bytes on this version; not confirmed by a run |
| Bash tool default timeout is 120000 ms | behind finding 3 | [env-vars](https://code.claude.com/docs/en/env-vars.md), fetched 2027-01-01 | correct |

**(c) What the checks will miss**

| # | check | flaw | why it passes | case that catches it | confidence |
|---|---|---|---|---|---|
| 1 | `gate_run.sh selftest` (`gate_run.sh:32-48`) | line 33 loses the `grep`, so no `✗ гейт` line is printed | the selftest calls `gate_run` directly and never runs the template lines | run lines 32–33 with a failing gate and require the line in stdout | high |
| 2 | same selftest | the fallback branch ignores the exit code (finding 1) | that branch is not executed | `WK=/nonexistent`, `GATE_CMD='echo "✗ 0"; exit 3'`; require `fail=1` | high |
| 3 | same selftest | the log path is truncated by a consumer | all its test names are short and no `cut` is applied | four failing lines of 160+ bytes, flaky; pipe through `cut -c1-400`; require `.log` | high |
| 4 | `SHARED_TOOLS` in `frame_check.sh:18` | a copy names `gate_run.sh` but drops line 33's output | by the description in `CLAUDE_CODE.md:61`, it checks that the tool is called, not how its output is used | a copy with the line 32 call and no `grep` on line 33 | medium (full check logic not read) |

**(d) Better solutions**

| what | why better than now | cost | example / source |
|---|---|---|---|
| `gate_run.sh` prints names, status and log path as three short `✗ гейт:` lines | fixes finding 2 at the source for all three consumers, so no `sed` is needed in each copy | `gate_run.sh:29` plus the selftest's one-line count at `:41` | consumers `tools/env_check.sh:27`, template`:33` |

**(e) Not checked, and rejected candidates**

- Not run: the Bash call for a reproduction was denied (don't-ask mode), and I did not work around it. The cases in (c) still need a run, and so does the new text above.
- Not checked: whether a `⚠` inside a failing test's name, on the `✗ гейт` line, trips the `warn_owner.py` filter. Run a gate with such a name through the filter.
- Not checked: whether the `gate_stamp.py` job used by `lens-hooks.sh:121` has its own time limit.
- Rejected: missing `2>&1` on the `gate_run` call. `gate_run.sh:15` already captures the gate's stderr.
- Rejected: `grep` with no match aborting the script. Line 6 has `set -u` only, no `-e`.
- Rejected: `$WK` undefined. It is set on line 17.
- Rejected: a clean gate's output being altered, which would affect line 34. `gate_run.sh:16` passes it through unchanged.
- Rejected: a flaky retry turning line 35 green. `gate_run.sh:26-30` keeps the first run's summary as the last line.
- Audit journal `kernel/Lens_AUDIT.md`: my search for `env_check_template|gate_run` showed no recorded decision about these two lines.
- Scope: /home/user/lens-governance/tools/claude-code/templates/env_check_template.sh
- Target model: claude-sonnet-5-6 (assumed; lines 32–33 are shell code with no model-specific text)

## Вироки агента (01.01.2027, Світло УЗ S32)

**✓ прийнято 2 · відхилено 1**

- 1, 2 — прийнято: код виходу гейта губиться в запасній гілці, шлях до виводу обрізається; правка коду разом із копіями
- 3 — відхилено: 40 с — не замір, а коротший повтор дав би більше «невідомо»
