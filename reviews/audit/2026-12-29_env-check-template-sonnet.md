<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · medium · 2026-12-29 · lens-governance:tools/claude-code/templates/env_check_template.sh -->

## (a) Findings

| № | `file:line` | Quote | What is wrong (scenario) | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/templates/env_check_template.sh:77` | `grep '^✗' \| head -4; printf '%s\n' "$as" \| tail -1` | The `✗` summary also matches `^✗`. With one bad item it prints twice. With broken JSON the single error line prints twice. | `asset_same.py:175` and `:179`: the error line and the summary both start with `✗` | high (by code reading) | rewrite: `printf '%s\n' "$as" \| sed '$d' \| grep '^✗' \| head -4; printf '%s\n' "$as" \| tail -1` |
| 2 | `…/env_check_template.sh:77` | `grep '^✗' \| head -4` | A source asset changes and the copy still matches its pinned commit. `check` puts «ⓘ у джерелі ресурс уже інший — оновити?» on a `✓` item line. The filter drops it, and the summary shows plain `✓`, so session start never shows it. | `asset_same.py:160`, `:166` (appended only to the item line), `:179` (summary does not count it) | high (by code reading) | rewrite, on top of №1: `printf '%s\n' "$as" \| sed '$d' \| grep -E '^✗\|уже інший\|файла вже нема' \| head -4; printf '%s\n' "$as" \| tail -1` |
| 3 | `…/env_check_template.sh:77` (contradicts `:95`) | `fail=1 ставлять гейт, примірка, версія, маршрут` | Line 77 added a fifth source of `fail=1`, and the exit comment does not list it. A reader of exit 1 will not look at assets. | `:77` `\|\| fail=1` against the comment on `:95` | high | rewrite `:95` comment: `# fail=1 ставлять гейт, примірка, перенесені ресурси, версія, маршрут — exit 1: розібратись до роботи` |
| 4 | `…/env_check_template.sh:25` | `\|\| echo "⚠ база: git fetch не вдався` | Consumer left on the old form: the core's own `env_check.sh` still swallows a failed fetch. It then prints «origin/main попереду на N» from a stale ref with no warning. | `tools/env_check.sh:20` `git fetch -q origin main 2>/dev/null \|\| true`. `svitlo-uz/tools/env_check.sh:25` already has the new line. | high | flag: copy line 25 into `tools/env_check.sh:20` |

## (b) External claims

| Claim | `file:line` | Source and date | Verdict |
|---|---|---|---|
| `git fetch --unshallow origin` gives full history | `…/env_check_template.sh:26` | https://git-scm.com/docs/git-fetch, read 2026-12-29 | Correct when the source repo is complete. The page does not cover single-branch clones (not verified). |

## (c) What the check would miss

| № | Check `file:line` | Flaw | Why it passes | Case that catches it | Confidence |
|---|---|---|---|---|---|
| 1 | `…/env_check_template.sh:25` | The stale-copy warning can be false. | Shallow clone: the fetch on `:25` fails once, then the `--unshallow` fetch on `:26` succeeds and refreshes `origin/main`. The `⚠` stays, and with no owner it becomes `✗`. | A `git` wrapper that fails only the first `fetch`, on a `--depth 1` clone | low–medium |
| 2 | `…/env_check_template.sh:77` | A crash of `asset_same.py` shows only the last traceback line, with no `✗` or `⚠` prefix. Exit is still 1. | `load` catches only `ValueError` (`asset_same.py:174-175`). `{}` as the list raises `KeyError: 'items'`. | `tools/asset_sources.json` = `{}`, then run `env_check` | medium |

## (d) Better solutions

| What | Why better than now | Cost | Example in repo |
|---|---|---|---|
| Give `asset_same.py check` a short start mode that prints at most 4 `✗`, the source-changed `ⓘ` lines and one summary. Line 77 then only calls it and sets `fail`. | Closes findings №1 and №2 in one place. Products stop carrying `grep`/`tail` logic that depends on the output format. | A flag and a selftest case in `asset_same.py`, plus one template line | `audit_class.py:353-355`: `line` is the single home for the `env_check` tail, because three bash copies had diverged |

## (e) Not checked, refuted candidates, assumptions

- Nothing was run. All behaviour above comes from reading the code. One Bash call reading repo files was denied, and I used Read and Grep instead.
- Refuted, `:25`: the new `⚠` can cause exit 1 through `warn_owner` (`warn_owner.py:69`, `:86`). That is the stated WARN-1 rule (`:15-16`).
- Refuted, `:26`: a silent `--unshallow` failure hides truncated history. `audit_class.py:365` reports the debt as incomplete.
- Refuted, `:37-38`: dropping the non-ISO-date warning makes the 30-day reminder silent. `audit_class.py:348` still prints «ПОРА» when it finds no full audit.
- Refuted, `:35`: the removed `INSTR` list loses product instruction files. `rules()` (`audit_class.py:295-309`) collects them itself.
- Refuted, `:77`: the missing `else` hides an absent core clone. Lines `:75` and `:92` already report it. An old clone without `asset_same.py` stays silent, and I did not check whether `core_sync` covers that case.
- Product copies: I searched only `tools/env_check.sh` in the repos under `/home/user`. Other products are not checked.
- Audit journal: a grep of `kernel/Lens_AUDIT.md` showed no entry deliberately keeping any of these. Long rows were truncated in the output.

Scope: /home/user/lens-governance/tools/claude-code/templates/env_check_template.sh (lines 25–26, 35, 37–38, 76–77 and their conflicts with the rest of the file)

Target model: claude-sonnet-5-6 (assumed; the file is a bash template that agents run and copy)

## Вироки агента (29.12.2026, кожна звірена з кодом)

| № | вирок | що зроблено |
|---|---|---|
| a1–a4 | прийнято | підсумок друкується один раз, «у джерелі вже інший» видно; `tools/env_check.sh` ядра теж каже, коли `git fetch` не вдався |
| c2 | прийнято | `asset_same.py`: список без `items` → ✗ зі словами |
| c1 | відхилено | перший fetch упав, другий пройшов — ⚠ зайвий, але безпечний |
