<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · medium · 2026-12-29 · lens-hooks.sh, диспетчер гачків -->

**Code audit of `tools/claude-code/hooks/lens-hooks.sh`, by reading only.** Bash was refused partway (don't-ask mode), including `start-test`, so **none of the cases below were run**.

Case setup, used where a row says `SS`:
`t=$(mktemp -d); mkdir -p $t/repos/a/tools`
`SS`: `printf '{"session_id":"k","source":"startup"}' | LENS_REPOS_ROOT=$t/repos LENS_ENV_DIR=$t LENS_MARK_DIR=$t LENS_SKILLS_DIR=$t/sk LENS_NO_SELFTEST=1 LENS_NO_WEBKIT=1 LENS_NO_KPULL=1 LENS_NO_PRECOMMIT=1 bash tools/claude-code/hooks/lens-hooks.sh SessionStart`
The result file is `$t/lens-env-k.txt`. All `file:line` numbers below are in `tools/claude-code/hooks/lens-hooks.sh` unless another file is named.

## (а) Findings

| № | line | quote | defect and repro (expected → by code) | evidence | certainty | action |
|---|---|---|---|---|---|---|
| 1 | :210 | `startup\|"") env_all "${ss_sid:-nosession}" ;;` | No total time budget, and the profile is printed only after `env_all` (:220-223). Limits are 300 s per repo hook, 120 s start_facts, 175-180 s per repo, 20 s core_sync, 150 s xreview and 30 s per `reviews/`, against a 600 s hook limit. On timeout the output is discarded: no profile, no part-2 marker, partial env file with no notice. Case: three repos whose `env_check.sh` is `# ENV_START` + `sleep 179`, plus one slow `session-start.sh`; run `SS` under `timeout 600`. Expected profile JSON → nothing | :31, :54, :79, :101, :220-223; code.claude.com/docs/en/hooks, 2026-12-29 ("cancels it and discards its output") | high | rewrite: emit within one shared deadline below 600 s; skip the rest with a `⚠ не встигли: …` line |
| 2 | :54 (same at :102, :107) | `*Traceback*\|*rc=124) bad="✗ перший хід` | Only a traceback or rc=124 counts as failure. A SyntaxError (no `Traceback` header), a missing file (rc=2) or a kill (137) is filtered out by the `grep`, so the result is silence. Case: `printf 'def (\n' > $t/se.py`; `SS` with `LENS_START_PY=$t/se.py`. Expected `✗ перший хід` → no such line | :54, :102, :107 | high | rewrite: capture `rc`; any non-zero rc with no `⚠/✗` line gives `✗ … exit $rc` |
| 3 | :93 | `core_sync.py" start "$root" 2>/dev/null < /dev/null \| cut -c1-400)"` | A crash or 20 s timeout of the core check reads as "in sync": stderr is dropped and rc is lost. Case: copy the core to a temp dir, make `core_sync.py` `raise SystemExit(3)`, run `SS`. Expected `✗` → nothing | :93-94 | high | rewrite as in №2 |
| 4 | :81 | `[ -z "$bad" ] && [ "$jc" != 0 ] && bad="✗ env_check — exit $jc` | A truncated run is reported only when no alarm line was printed first. One early `⚠`, then a timeout or crash, looks like a complete result. Case: `printf '# ENV_START\necho "⚠ дрібне"\nexit 124\n' > $t/repos/a/tools/env_check.sh`; `SS`. Expected `⚠` plus "обірвався" → only `⚠ дрібне`. Line :73 has the same shape | :73, :79-81 | high | rewrite: for rc 124 or ≥126, always append the `✗ … прогін обірвався` line |
| 5 | :74 | `*) bad="ⓘ env_check іде фоном (черга; за 170 с не вклався)` | The catch-all also takes an empty `jr` (`gate_stamp.py` crashed, stderr dropped) and `busy`. A crash is reported as "running in background". Case: core copy with a broken `gate_stamp.py`; a git repo whose `env_check.sh` has no `ENV_START`; `SS`. Expected `✗` → `ⓘ … іде фоном` | :68, :74; `gate_stamp.py:184`, `:469` | high | rewrite: `running*\|started*)` gives the current text; `busy*)` says it was not queued; `*)` gives `✗ gate_stamp не відповів` |
| 6 | :112 | `awk '/^── /\|\|!s[$0]++' "$o" > "$o.t"` | Identical failures from two repos collapse into one, leaving the second repo's heading empty, so it looks clean. Case: `a` and `b` both `# ENV_START` + `exit 7`; `SS`. Expected `✗ … exit 7` under both → only under `a` | :76, :81, :90, :112 | high | rewrite: never dedupe `✗ env_check` lines, or include the repo name in them |
| 7 | :323 | `e=open(sys.argv[2],encoding="utf-8",errors="replace").read()[:4000]` | State past 4000 characters is cut without a marker, and the file is then deleted (:328). The tail (core sync, Codex, reviews, later repos) is lost. Case: write 60 lines of 100 characters plus `✗ TAIL` to `$t/lens-env-k.txt`; send `UserPromptSubmit` with `LENS_ENV_DIR=$t`. Expected `✗ TAIL` or a truncation notice → neither | :321-328 | high | rewrite: append `… обрізано, повний стан: <path>` and keep the file |
| 8 | :328 (same at :331) | `rm -f "$ef"` | One-time state is consumed before delivery. On the 30 s `UserPromptSubmit` timeout the output is discarded, and the env state and profile part 2 are gone for good. A failed merge (`\|\| printf`) also deletes the file. Case: make `ctx_watch.py` in a core copy, or the merge at :331, sleep 40; run under `timeout 30`; inspect `$t` | :319-332 (:331 removes `$pf` before printing); docs, 2026-12-29 | high for the order, medium for how often it happens | rewrite: delete only after the final output is printed successfully |
| 9 | :222-332 | `o="$(mrg "$o" "$(fire ctx-watch "$c")")"` | The 10,000 cap is checked per hook in `fire`, not on the merged string. Several hooks plus the 4000-character state can exceed it, and the model then gets a 2000-character preview with no `⚠ СТЕЛЯ` row. With part 2 present, `profile_parts.merge` instead cuts the tail silently. Case: stub two prompt hooks in a core copy to return 6000 characters each. Expected a warning → none | :247-257, :309-332; `profile_parts.py:60-62`; docs, 2026-12-29 | high | rewrite: check the final length before printing; log it and trim with a visible marker |
| 10 | :232-234 | `[ -z "$r$f" ] && { echo "✓ звіт готовий — надсилай один раз"; exit 0; }` | `report` fails open: a crashed `draft`, `form` or judge yields empty output, hence ✓. Case: `printf '\xc0\n' > $t/d.md; bash tools/claude-code/hooks/lens-hooks.sh report $t/d.md`. Expected an error and non-zero exit → tracebacks on stderr, then ✓ with exit 0 | :230-234, :268; `stop_join.py:79`, `:114` | high | rewrite: non-zero rc from `draft` or `form`, or a non-empty draft error log, gives `✗ суд не відбувся`, exit 2 |
| 11 | :268 | `run() { out="$(printf '%s' "$in" \| bash "$h/$1" $2 2>>"$E")"` | Exit status is ignored, and `handoff_check` counts only `Traceback`. A guard with a bash syntax error or a Python SyntaxError fails open with nothing reported, `secret-guard` included. Case: core copy, append `(` to `secret-guard.sh`, send a PreToolUse Write containing a test secret. Expected a visible `✗` → call allowed; the log has no `Traceback` | :244, :268; `handoff_check.py:743-745` | high | rewrite: on non-zero rc, write a fixed marker to `$E` that `handoff_check` counts, and surface it once in context |
| 12 | :195 (marker :223) | `t=subprocess.run([sys.executable,sys.argv[1],"1"],capture_output=True,text=True).stdout` | If `profile_parts.py` fails, the context is empty, yet :223 writes the "loaded" marker and `profile_check.sh` shows `профіль … ✓`. Case: core copy with `profile_parts.py` raising; `SS` with `LENS_PROFILE=1`. Expected `⚠ профіль не покладено` → empty `additionalContext` plus marker | :195, :223; `profile_check.sh` `line()` checks only settings and `PROFILE.md` | high | rewrite: on rc≠0 or empty text, emit a `⚠` as context and do not write the marker |
| 13 | :31 | `\|\| echo "$(date +%T) ✗ $f" >> "${LENS_REPO_HOOKS_LOG:-/tmp/lens-repo-hooks.log}"` | A failed repo start hook goes only to a `/tmp` log that no script reads, so gate tools stay silently missing, which is the failure :22-23 sets out to fix. Case: `session-start.sh` = `exit 1`; `SS`. Expected `✗` in the start state → none | :22-25, :31; grep of `tools/` finds no reader | high | add: put the `✗ <repo> session-start` line into `$o` |
| 14 | :213 | `commit_files.py" install "${r%/}" >/dev/null 2>&1; done` | :212 says a foreign pre-commit gets `⚠` from `install`, but that output is discarded, so the guard is silently absent. Case: put a foreign `.git/hooks/pre-commit` in `a`; `SS` without `LENS_NO_PRECOMMIT`. Expected `⚠` → nothing | :211-213; `commit_files.py:1043-1044` | high | rewrite: append the `⚠` lines to the start state |
| 15 | :34 | `if [ "$ev" = repo-hooks-test ]; then` | The `repo_hooks` test is never run automatically: the runner lists only two modes for the dispatcher. Case: break :30, then run `selftest_all.py`; it stays green | `selftest_all.py:24`; :25 | high | add `repo-hooks-test` to `SPECIAL` and its count to `selftest_counts.json` |

## (б) External claims (code.claude.com/docs/en/hooks, fetched 2026-12-29)

| claim | line | verdict |
|---|---|---|
| `UserPromptSubmit` limit is 30 s | :9, :42, :238 | correct |
| `SessionStart` limit is 600 s | :42 | correct as the general command default; the page part read gives no separate value |
| `additionalContext` cap 10,000, then a 2000-character preview | :193, :249 | correct |
| `SessionStart` sources `startup · resume · clear · compact · fork` | :207 | correct |
| `PreCompact` stdout is used as summary instructions | :225 | not verified (beyond the part read) |
| `reloadSkills` | :216-217 | not verified |

## (в) What the tests would miss

| № | check | defect | why it passes | case that catches it | certainty |
|---|---|---|---|---|---|
| 1 | `start-test` :121-185 | Delete `"secret-guard.sh pre"` (or `commit-gate`) from :274 | No `PreToolUse` call anywhere in the test | PreToolUse Write with a test secret must return `deny` | high |
| 2 | `start-test` :158-171 | Break the reminder merge at :286-289 | PostToolUse cases cover only `ctx_watch` and `held` | a commit that triggers both `review-remind` and `brief-guard` gives one JSON with both | high |
| 3 | `start-test` :146, :143 | Failure without a traceback (а №2) | Stubs raise only ImportError or time out | SyntaxError stub and `exit 2` stub | high |
| 4 | none for `report` :228-236 | `report` always prints ✓ | `stop_join selftest` calls its functions, not this branch | a draft that must yield `будова:` gives exit 1 | high |
| 5 | `start-test` :130 | Truncation or early delete of the env file | The fixture is a few lines long | a file over 4000 characters with a tail marker | high |

## (г) Better approaches

| what | why better | cost | source |
|---|---|---|---|
| One `check()` helper: run with a timeout, keep rc apart from output, turn any unexplained non-zero rc into `✗` | Replaces the `Traceback\|rc=124` string matching and covers а №2-5 in one place | about 15 lines plus two stubs | the rc handling already at :79-81 |
| Build and hold the profile JSON before `env_all`, and give `env_all` a deadline with `SECONDS` | A slow repo can no longer cost the profile | about 10 lines | docs page above, 2026-12-29 (output of a timed-out hook is discarded) |

## (ґ) Not checked, and rejected candidates

- **Not run:** `start-test`, `profile-test`, `repo-hooks-test` and every case above, because Bash was refused.
- **Not read in full:** the guard scripts the dispatcher calls (context only), and the hooks docs page past 100,000 characters.
- **Rejected:** a non-blocking `PreToolUse` reply skipping `commit-gate`. The guards before `review-remind stand` emit only `deny`, per grep, and `stand` is last in the list.
- **Rejected:** `review-remind stand` hiding `rules-guard` as a defect. It only delays the rule text on a sandbox push.
- **Rejected:** the precedence in `[ a ] || [ b ] && continue` at :30. Bash evaluates it left to right, as intended.
- **Not verified:** whether `/clear` needs the `rules-guard` marks reset (:208). Check whether `/clear` issues a new `session_id`.
- **Left alone:** `secret-guard` and NotebookEdit, deliberately kept per `kernel/Lens_AUDIT.md:34`.

Scope: /home/user/lens-governance/tools/claude-code/hooks/lens-hooks.sh
Target model: n/a (code audit)

## Вироки агента (29.12.2026)

| № | вирок | що зроблено |
|---|---|---|
| а10 · в4 | прийнято | `report`: нечитна чернетка чи впалий суддя → вихід 2, не ✓ |
| а1–а9, а11–а14 | прийнято 31.12.2026 (`HOOK-8`) | кожне відтворено прогоном на старому коді, виправлено спільними `check()` · `sub()` · `secret()` · `finish()`, на кожне — зуб «HOOK-8 N» у `start-test` (51/51; на старому коді 18 ✗) |
| а15 | уже виправлене до `HOOK-8` | `repo-hooks-test` є в `SPECIAL` |
| в1–в3, в5 | охоронні зуби | в1 і в2 — нові, в3 і в5 — зуби 2 і 7 |
| лишок | свідомо | синтаксична помилка в самому `lens-hooks.sh`: обгортка `~/.claude/lens-hooks.sh` виходить з 0; у `main` її не пустить `start-test` перед комітом |
