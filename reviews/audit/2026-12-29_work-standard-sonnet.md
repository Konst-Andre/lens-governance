<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · medium · 2026-12-29 · lens-governance:kernel/wsd/Work_Standard.md -->

I checked lines 23 and 235 against the rest of the file, the profile and the verdict protocol; the report follows.

### (а) Findings

| № | file:line | quote | problem | evidence | confidence | action |
|---|---|---|---|---|---|---|
| — | — | — | No defects in lines 23 or 235. Proposed diff: empty. | — | — | — |

### (б) External claims

| claim | file:line | source + date | verdict |
|---|---|---|---|
| None in lines 23 or 235 | — | — | no web search needed |

### (в) What the check would miss

| № | check | flaw | why it passes | catching case | confidence |
|---|---|---|---|---|---|
| — | — | No surviving candidates | — | — | — |

### (г) Better solutions

| what | why better | cost | example |
|---|---|---|---|
| In `kernel/wsd/Work_Standard.md:235`, replace «там же три вимоги, яких тут нема як окремих осей» with «там же вимоги, яких тут нема як окремих осей» | The count has to be edited every time the profile gains a requirement. The list that follows already names them. | one word | The diff since `1af0aee8^` changes «дві» to «три» when «повнота» was added |

### (ґ) Not checked, and refuted candidates

- **Not run:** `Lens_validate.py --gov .` (G27). The Bash call containing it was denied, so I read the G27 code (`kernel/Lens_validate.py:813-861`) instead. To confirm, run `python3 kernel/Lens_validate.py --gov .` and look at `[G27]`.
- **Refuted, 2.19 has no home (line 23):** `kernel/wsd/Lens_verdict_protocol.md:578` has `## 2.19` with a body, and line 7 of that file says 2.16–2.19 originated there.
- **Refuted, 2.19 clashes with the rest of the file:** line 149 (the device test is the final arbiter) agrees with it. A grep of `Work_Standard.md` found no range that stops at 2.18.
- **Refuted, «три вимоги» is miscounted:** `tools/claude-code/PROFILE.md:33,35,40` has all three (teeth, completeness, one-line check), and none is a separate axis in the wsd table.
- **Refuted, seven axes (lines 239, 320) omit «повнота» although the profile calls wsd 1.9 the full version:** line 235 says so openly and points to the profile. The profile is loaded in every session and takes precedence.
- **Refuted, the gloss on line 235 is shortened:** it leaves out «що ще корисного можна взяти» and «де гейт його має». It is a pointer to the home rule (`PROFILE.md:33,35`), not a replacement for it.
- **Refuted, the one-line check clashes with the mandatory visible block (lines 270, 287):** one line is still visible output. `PROFILE.md:40` sets the exception.
- **Note outside this scope:** `kernel/Lens_AUDIT.md:165` records «wsd 1.9 — вісь «повнота»», but the table in 1.9 gained no axis; only line 235 mentions it. I read this as loose wording in the log.
- **Assumptions:**

Scope: /home/user/lens-governance/kernel/wsd/Work_Standard.md

Target model: claude-sonnet-5-6 (not stated in the request; assumed from this session)

## Вироки агента (29.12.2026, кожна звірена з кодом)

| № | вирок | що зроблено |
|---|---|---|
| г1 | прийнято | «там же вимоги» — без числа, яке старіє |
