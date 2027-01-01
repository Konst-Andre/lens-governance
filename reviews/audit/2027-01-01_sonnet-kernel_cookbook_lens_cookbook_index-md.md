<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2027-01-01 · Sonnet kernel_cookbook_Lens_cookbook_INDEX.md -->

## (а) Findings

| № | file:line | quote | what is wrong (scenario) | evidence | conf. | action |
|---|---|---|---|---|---|---|
| 1 | `kernel/cookbook/Lens_cookbook_INDEX.md:167` | «кандидат «Доставка вебшрифта» (пошук з апострофом — `B3.2`)» | The target has no address. `cookbook_check.py find` returns only IDs, so for "which font should I take" it cannot return this candidate. The only ID it can return is `B3.2`, the search field, which is wrong for a font symptom. No gold answer for this route can go into `cookbook_find.tsv`, although line 17 asks for one with new recipes. Line 10 («взяти номер») also has no number to take. | `tools/claude-code/cookbook_check.py:76,87,105` (ID = `A/B/T<n>` or `К-n`); `kernel/cookbook/Lens_cookbook_delta_running.md:243` (`` `A**nn**` ``) | high (by reading, not run) | rewrite the row: `` \| **Апостроф, «ґ» чи «ї» іншим шрифтом** · «Свimло» замість «Світло» · який свій шрифт узяти, вага файла, ліцензія, стрибок тексту після завантаження \| `К-22` (пошук з апострофом — `B3.2`) \| **лоток** (`Lens_cookbook_delta_running.md`) \| `` and rename the tray heading to `### К-22 (cand.) · Доставка вебшрифта в PWA — три канали і ціна кожного`. `К-22` is unused under `kernel/`. As a new key it needs a «Звірено з рецептами» line, plus an exam or an `іспит:` line. |
| 2 | `kernel/cookbook/Lens_cookbook_INDEX.md:17` | «Запис лотка (`К-N`) складає іспит так само, у тій самій сесії» | The unnumbered candidate that row 167 points to is glued onto the entry before it, `К-8`. Amend the font text past the threshold (≥ 60 new phrases and ≥ 30 % of the combined text): the guard demands `exam К-8`. That exam reads only `К-8`, without the font text, and its result line then lets the commit pass. | `tools/claude-code/hooks/commit_files.py:878-879,889-894` (only a level 1–2 heading resets the current entry); tray `:218` `К-8`, next heading `:243`; `cookbook_check.py` `section()` stops at the next `###` | high (by reading) | the rename in № 1 fixes this case. The code fix is in (г) 2. |
| 3 | `kernel/cookbook/Lens_cookbook_INDEX.md:17` | «двох частин від лотка не вимагаємо — їх додає мердж у том» | Not true for tray entries `A103`, `A121` and `A122` (cand.). Rewrite `A121` past the threshold: the guard treats it as a volume recipe and demands both parts and an exam. The command it prints, `exam A121`, exits with «нема в кукбуці». These entries also get no start ⚠. | `commit_files.py:878,892,909-917`; `cookbook_check.py:32-40,52`; tray `:80,110,166` | high (by reading) | flag (code): treat every entry in the delta file as a tray entry, or renumber the three to `К-N`. |
| 4 | `kernel/cookbook/Lens_cookbook_INDEX.md:17` | «рецепти до `A133` · `B5` · `T16` — складуть, коли їх правитимуть» | The exemption list is incomplete. Tray entries up to `К-17` also get no start ⚠. After the new tray sentence, an agent will expect a warning for `К-13` and none comes. | `cookbook_check.py:137` (`int(k[2:]) > 17`) | high | rewrite: `` рецепти до `A133` · `B5` · `T16` і записи лотка до `К-17` включно — складуть, коли їх правитимуть `` |
| 5 | `kernel/cookbook/Lens_cookbook_INDEX.md:17` | «Не вимагають нового іспиту: правки за вироками цього ж іспиту, опечатка, шлях, номер.» | An agent merges an examined `К-20` into a volume and adds the two parts, as the same line says. One reading: the recipe was amended, so run a new exam. The other: it is only a number change plus formatting, so no exam. | same line: «Змінений чи доповнений рецепт — теж» against «їх додає мердж у том» | medium-low | flag: the owner decides. Possible text: `Мердж із лотка (новий номер і дві частини без зміни умов, дій чи коду) нового іспиту не вимагає.` |

Rows 259, 303, 314, 413 and 419 match their target recipes: no findings.

## (б) External claims

| claim | file:line | source + date | verdict |
|---|---|---|---|
| A weight outside the `@font-face` range is silently clamped, so a "thinner" request can change nothing | `INDEX.md:166,314` | [MDN @font-face font-weight](https://developer.mozilla.org/en-US/docs/Web/CSS/@font-face/font-weight), modified 2026-07-24 | correct |
| Digits that jump are fixed with equal-width figures (the target recipe uses `tabular-nums`) | `INDEX.md:166` | [MDN font-variant-numeric](https://developer.mozilla.org/en-US/docs/Web/CSS/font-variant-numeric), modified 2026-09-10 | correct, if the font has `tnum` |
| A font can render «Світло» as «Свimло» (Sofia Sans, Bulgarian forms by default) | `INDEX.md:167` | one search on 2027-01-01; no page read, no page date | not verified (the search summary only confirms Bulgarian-by-default) |

## (в) What the checks will miss

| № | check file:line | defect | why it passes | case that catches it | conf. |
|---|---|---|---|---|---|
| 1 | `commit_files.py:914-915` (`if was is None: if not ex`) | A fully rewritten text gets a new number at merge but keeps the old `К-20` exam line | for a new key, any exam line is enough | merge into `A144` with ≥ 60 new phrases and the copied line; expect ✗ | high |
| 2 | `cookbook_check.py:46,137` (`EXAMINED.search` on the raw section) | A tray entry or recipe whose only exam line is a sample inside a code fence gets no start ⚠ | the commit guard strips fences (`commit_files.py:902`), the start check does not | `К-22` with the exam line only inside a fence; expect ⚠ | high |
| 3 | `cookbook_check.py`, the «індекс §2 → К-…: запису нема в лотку» check | A «лоток» row without `К-N` can outlive its entry after a merge or deletion | only `К-\d+` mentions are verified | delete the font entry and keep row 167; expect ✗ | high |

## (г) Better solutions

| what | better than now because | cost | precedent |
|---|---|---|---|
| In `cookbook_check.py`, make a §2 row with «лоток» in Том but no `К-N` an ✗ | stops tray routes that `find` cannot reach and nothing verifies | a few lines and one fixture | the existing ✗ for a missing `К-N` in the same script |
| In `cb_recipes`, end an entry at any heading of its level or higher that is not its sub-recipe | unnumbered candidates stop being glued onto their neighbours | small change and one selftest case | `cb_twins.heads()` already does this, `commit_files.py:929-942` |

## (ґ) Not verified, refuted candidates

- **Not run:** no `selftest`, `find` or `exam`, so all code findings come from reading. A `git log` call was denied in don't-ask mode; the scoped diff itself was read.
- **Refuted, row 166 Том shows only **4**:** `A24` is in parentheses, and other rows also leave parenthetical volumes out of the column.
- **Refuted, no `find.tsv` phrase for rows 166 and 169:** line 17 ties the phrase to a new recipe. `A143` has its phrase (`cookbook_find.tsv:116`).
- **Refuted, `B3.2` lacks the apostrophe:** it is there, in point 8 (`Lens_iOS_cookbook_4_components.md:617`).
- **Refuted, row 413 status:** it matches the `A143` heading (`Lens_iOS_cookbook_5_motion.md:886`).
- **Refuted, short `exam К-20` form and the unstated 20-character minimum for `--task`:** the full command is earlier on line 17, and the tool's error states the minimum.
- **Not raised again:** the verdicts of 31.12 (one-character edits, sub-numbers, partial `git add`, same-day exam, exam digest) and the 29.12 ruling on time and cost figures.
- **Higher layers:** `CLAUDE.md:64` only points to point 5, so there is no verbatim copy.

Scope: /home/user/lens-governance/kernel/cookbook/Lens_cookbook_INDEX.md
Target model: Claude 5.x in Claude Code (assumed; the file names no model for its reader)

## Вироки агента (01.01.2027, Світло УЗ S32)

**✓ прийнято 4 · відхилено 1**

- 1, 2 — прийнято: кандидат про шрифт дістає номер у лотку
- 3, 4 — прийнято
- 5 — відхилено: «номер» у рядку вже знімає іспит, дві частини без зміни змісту — не доповнення рецепта
