<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
Checks are done; writing up the report now.

## (а) Findings

| № | `file:line` | Quote | What is wrong (scenario) | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/SHOTS.md:108` | «файли після «прийнято / відкинуто»» | The check fires only while the README row is still there. §5 (line 80) says to remove the row. If the agent removes the row but leaves `fit_*.js/css` in `shots/<id>_…/`, the check stays green. Leftover images are still caught, as «знімок без рядка». | `tools/claude-code/shots_check.py:83-87`: orphan only if `IMG`; DONE only if `r` exists | high (static read) | rewrite: «файли після «прийнято / відкинуто», поки рядок ще в README (без рядка ловляться лише знімки)»; flag the code gap, see (г) 2 |
| 2 | `tools/claude-code/SHOTS.md:108` | «зуби — `selftest` і `--inject`» | Reads as if every listed check has a test. No selftest case covers: `shots/` in the core, weight or `--max-mb`, more than 5 live, «відкинуто». The missing-README case is masked. `--inject` adds only an orphan image. | `shots_check.py:62-63, 69-70, 76-77, 108-111, 141-158`; `hooks/selftest_counts.json:57` (16) | high (static, not run) | rewrite: «зуби — `selftest` (без випадку: тека в ядрі, вага, > 5 живих, «відкинуто», окремо «README нема») і `--inject` (лише знімок без рядка)»; or add the cases, see (г) 1 |
| 3 | `tools/claude-code/SHOTS.md:104` | «Пороги — рішення агента 11.10.2026 (не замір); зміна — тут.» | The thresholds are also hard-coded in the script. An agent who changes a number only «тут» leaves the machine on the old one. | `shots_check.py:16` `MAX_AGE, MAX_MB, MAX_LIVE = 14, 3, 5`; also comment `:10` | high | rewrite: «зміна — тут і в `shots_check.py` (`MAX_AGE, MAX_MB, MAX_LIVE`).» |
| 4 | `tools/claude-code/SHOTS.md:104` | «`python3 tools/claude-code/shots_check.py <репо> --max-mb N` у його `env_check`» | The path is relative to the core and is not where a product reaches the script. Pasted verbatim, it adds a broken call, while the template line without `--max-mb` stays. `frame_check` only greps the script name, so it would not notice the bad path. | `templates/env_check_template.sh:98` (`"$CC/shots_check.py" .`); `QR-Lens/tools/env_check.sh:158` (`$K/…`); `frame_check.sh:70` | medium | rewrite: «**своя стеля продукту** — додати `--max-mb N` у наявний виклик у його `env_check` (`python3 "$CC/shots_check.py" . --max-mb N`), …» |
| 5 | `tools/claude-code/SHOTS.md:104` | «обидві теми» | The limits summary drops the exception in line 25: «продукт з однією схемою — його тема». A one-theme product gets two different requirements. | `SHOTS.md:25` ⟂ `:104`. The audit log (`kernel/Lens_AUDIT.md:74`) raised the same gap elsewhere in SHOTS; line 25 now has the exception | medium | rewrite: «обидві теми (одна схема — §3)» |
| 6 | `tools/claude-code/SHOTS.md:121` | «обсяг малий (≤ 3 МБ живих; своя стеля продукту — `--max-mb`, §6)» | The reason for skipping LFS does not follow. The same bullet says deleting does not shrink history. The cap limits only files currently in the folder, not the total ever committed, and `N` has no upper bound. | `shots_check.py:72-75,107` sums the working tree; `SHOTS.md:28`; gitprotect page in (б) | medium | rewrite: «**не** беремо LFS — зайва залежність; обсяг в історії не заміряний (3 МБ — стеля живих файлів, не репо).» |
| 7 | `tools/claude-code/SHOTS.md:121` | ««зберігай рецепт, не пікселі»» | It is shown as a quote from two sources. The gitprotect page does not say it, and no matching joshka.net post was found. | See (б). Not finding the post does not prove it does not exist | medium | flag: add the exact URL of the source, or drop the quote marks and present it as the project's own wording |

## (б) External claims (lines 104, 108, 121)

| Claim | `file:line` | Source + date | Verdict |
|---|---|---|---|
| Deleting a file does not shrink git history | `SHOTS.md:121` | https://gitprotect.io/blog/hidden-cost-of-git-repository-bloat, page dated 21.06.2026, read 24.12.2026 | correct |
| gitprotect.io supports «зберігай рецепт, не пікселі» | `SHOTS.md:121` | same page | not on the page; it only advises keeping generated files and build output out of git |
| joshka.net «keep binaries out of source control» | `SHOTS.md:121` | https://www.joshka.net/writing, read 24.12.2026, plus two searches | not verified: no such post in the index |

Lines 104 and 108 make no external claims. The internal claim «QR — 8 МБ» matches `QR-Lens/tools/env_check.sh:157-158`.

## (в) What the check will miss

| Check `file:line` | Defect | Why it passes | Case that would catch it |
|---|---|---|---|
| `shots_check.py:83-87` | Accepted shot: row removed, `fit_b.js` left behind | Not an image, and no row | Empty table + `QRL-1_t/fit_b.js` → ✗ |
| `shots_check.py:97` | Live shot with no overlay, only a capture script `fit_x_shots.py` (the sample name style at `SHOTS.md:111`) | Any file starting `fit_` counts | `light.webp` + `fit_cam_shots.py` → ⚠ |
| `shots_check.py:99-101` | State date written `11.10` or `2026-09-01` | No regex match, so age is silently skipped | Live row dated `2026-09-01` → ⚠ |
| `shots_check.py:168-169` | `--max-mb 10000` with no word from Konst and no comment | The number is accepted as is; the comment is never checked | Print the override in the output line so it is visible |
| `shots_check.py:69-70` | Missing-README check removed | Selftest case «README нема» includes a `.webp`, so the orphan check still gives ✗ | No README, only `fit_b.css` → ✗ «README.md нема» |
| `shots_check.py:62-63, 108-111` | Core-folder, weight or live-count check removed | No selftest case | One case per check |
| `frame_check.sh:70` | Product calls a non-existent path to `shots_check.py` | It greps the file name only | A call with a bad path → ⚠ |

## (г) Better solutions

| What | Why better than now | Cost | Source / example in repo |
|---|---|---|---|
| 1. Add selftest cases for the core folder, weight with override, more than 5 live, «відкинуто», and README missing with no images | Line 108's «зуби» becomes true for every listed check | About 5 cases; update `selftest_counts.json:57` | `shots_check.py:141-158` |
| 2. Treat any file in a `shots/` subfolder without a row as ✗, not only images | Enforces «видалити» from §5 even after the row is gone | One condition and one case | `shots_check.py:84`; `SHOTS.md:80` |

## (ґ) Not checked, and why

- `git diff 7cbb0f9b^` and `git log` were not run: Bash was denied. The scope is lines 104, 108 and 121 as you gave them; I did not verify which were changed or are deletion sites.
- `shots_check.py selftest` and `--inject` were not run, so findings 1–2 and table (в) come from reading the code.
- The size of shot history in product repos was not measured (finding 6).

Scope: /home/user/lens-governance/tools/claude-code/SHOTS.md

Target model: current Claude models in Claude Code (assumed; no model-specific wording found on the three lines)