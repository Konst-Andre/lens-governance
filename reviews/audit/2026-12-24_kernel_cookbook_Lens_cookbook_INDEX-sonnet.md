<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
**Audit of `kernel/cookbook/Lens_cookbook_INDEX.md`, scoped lines only.** Nothing was changed. `L` = a line of that file.

## (а) Findings

| № | `file:line` | Quote | What is wrong (scenario) | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `kernel/cookbook/Lens_cookbook_INDEX.md:125` (also :156, :157) | "\| `К-17` (база — `A111`) \| **лоток** \|" | `find` cannot return these rows. The model answers `К-17, A111`, the parser keeps only `A111`; a bare `К-15` becomes "рецепта не знайдено". L17's "add a phrase to `cookbook_find.tsv`" is also impossible: a `К` gold value makes `find --exam` exit. | `tools/claude-code/cookbook_check.py:70` (`ID` matches `[ABT]` only), `:98`. Agents are sent to `find` by `tools/claude-code/hooks/konst-miss.sh:91` and `ui-guard.sh:250`. | high | flag (code), see (г)1 |
| 2 | `kernel/cookbook/Lens_cookbook_INDEX.md:17` | "Новий рецепт складає іспит — у тій самій сесії" | Three indexed buffer recipes fall outside both the command and the guard. `exam К-16` exits ✗, and п. 18 and п. 7 read only volumes. All three were examined by Haiku alone, though L17 requires Haiku and Sol. | `cookbook_check.py:46-47`, `:125`; `tools/claude-code/hooks/commit_files.py:791-792`; `kernel/cookbook/Lens_cookbook_delta_running.md:140`, `:163`, `:308` | high | add to L17 (owner's choice, or extend the tools): "Запис лотка (`К-N`) ні `exam`, ні гачок не бачать — іспит Haiku і Sol складає при мерджі в том." |
| 3 | `kernel/cookbook/Lens_cookbook_INDEX.md:17` | "чи переписаний на ≥ 30 % зі старою датою → коміт стоїть" | The guard is weaker than stated. A rewrite with fewer than 60 new three-word phrases passes. Any edit to the exam line also passes, even with the old date. | `commit_files.py:817` (compares the whole line tail), `:819` (`max(60, .3 * len(b))`) | high | rewrite: "чи переписаний (≥ 60 нових трислівних фраз і ≥ 30 % тексту) з незміненим рядком іспиту → коміт стоїть" |
| 4 | `kernel/cookbook/Lens_cookbook_INDEX.md:173` | "випадайки, скло, оформлення, адмінка (нові записи — у кінець)" | An agent adding a record cannot tell which "end" is meant. Another §2 table follows at L191, and new rows 125, 156 and 157 went into the middle of earlier tables. | same file :173, :191, :125, :156-157 | medium | rewrite: "### Задача → запис → том: випадайки, скло, оформлення, адмінка (новий запис — у кінець таблиці своєї теми)" |
| 5 | `kernel/cookbook/Lens_cookbook_INDEX.md:196` (also :197, :198) | "\| `A138` (іконка `A75`, провідник `A137`) \| **1** \|" | `A138`–`A140` have no search phrase, although L17 requires one. `find --exam` therefore never measures whether these rows are found. `A139` and `A140` (24.12) postdate the rule; `A138` is from the same day. | grep of `tools/claude-code/cookbook_find.tsv` for `A138`, `A139`, `A140`: 0 rows | high | add one phrase per recipe to the `.tsv`, taken from the owner's actual words |
| 6 | `kernel/cookbook/Lens_cookbook_INDEX.md:400` | "причина й розмір ✅ iPhone, дотики 🧪 · висота на старті" | It overstates the proof: size above 100 % is not verified. An agent would trust the zoom lock at 125–150 %. | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:1042`: "понад 100 % і дотики — ще ні" | high | rewrite the fragment: "причина й розмір на 85 і 100 % ✅ iPhone, понад 100 % і дотики 🧪 · висота на старті" |
| 7 | `kernel/cookbook/Lens_cookbook_INDEX.md:186` | "\| `A135` п. 7 \| **4** \|" | The address covers only half the row. Item 7 is the row over the list; the «Повернути» toast with a ring is item 4. | `kernel/cookbook/Lens_iOS_cookbook_4_components.md:1185`, `:1188` | high | rewrite: "`A135` п. 4, п. 7" |
| 8 | `kernel/cookbook/Lens_cookbook_INDEX.md:156` (also :125, :157) | "\| `К-15` \| **лоток** \|" | L10 says §3 gives the volume, but `К` entries are not in §3. The buffer file is named only at L486. | same file :10, :486 | medium | rewrite the cell in all three rows: "**лоток** (`Lens_cookbook_delta_running.md`)" |
| 9 | `kernel/cookbook/Lens_cookbook_INDEX.md:196` (also :197, :198) | "**Завіса запуску:** сторінка блимає сірим чи білим" | These recipes have iPhone verdicts, but their rows carry no 📱, which L475 requires. No row in the file has the mark, so the rule may simply be dead. | same file :475; `Lens_iOS_cookbook_1_platform.md:1003`, `:1042`, `:1086` | low | flag: mark these rows, or drop the rule at L475 |

## (б) External claims

| Claim | `file:line` | Source and date | Verdict |
|---|---|---|---|
| iOS gives web clip icons no glass of its own | `kernel/cookbook/Lens_cookbook_INDEX.md:121` | [Apple forum 801448](https://developer.apple.com/forums/thread/801448), [787919](https://developer.apple.com/forums/thread/787919): seen in search 2026-12-24; 801448 returned HTTP 429, 787919 not opened | not verified; rests on the device check of 20.11.2026 (`Lens_iOS_cookbook_1_platform.md:385`) |
| iPhone widths of 402 and 440 (also 375, 320) | same :198 | [Use Your Loaf](https://useyourloaf.com/blog/iphone-17-screen-sizes/), dated 2025-10-13, read 2026-12-24 (not an Apple page) | 402 and 440 correct; 375 and 320 exist as device widths; 320 under "Larger Text" not verified |
| Safari page zoom also applies to Home Screen apps | same :198 | search 2026-12-24 found no source | not verified; rests on the owner's iPhone record (`Lens_iOS_cookbook_1_platform.md:1046`) |
| Height 812 instead of 874 | same :198 | search only, no page read | not verified; the recipe cites WebKit 301994 (`:1058`) |

## (в) What the checks will miss

| Check `file:line` | Defect | Why it passes | Case that would catch it |
|---|---|---|---|
| `tools/claude-code/cookbook_check.py:139` | §3 row L399, L400 or L401 is deleted | the number still appears in §2, so there is no ⚠ | every non-sub recipe heading must have a §3 row |
| `cookbook_check.py:132` | a §2 row (L196) points to volume **5** instead of **1** | only §3 row volumes are compared | change the volume in a §2 row, expect ✗ |
| `cookbook_check.py:132-139` | `К-16` is merged or removed and L157 dangles | `К` addresses are never read | a §2 `К-N` with no buffer heading gives ✗ |
| `commit_files.py:819` | a short recipe is rewritten completely with the old exam | under 60 new phrases | a 40-phrase full rewrite |
| `commit_files.py:817` | the exam line is edited cosmetically, date unchanged | any new line tail counts as a new exam | same date, different label, large rewrite |
| `commit_files.py:815` | `К-16` moves into a volume keeping its Haiku-only line | only a date is required | new recipe whose exam line names no Sol |

## (г) Better solutions

| What | Why better than now | Cost | Source or example |
|---|---|---|---|
| Read `### К-N (cand.)` headings from the buffer as recipes with volume "лоток", and let `ID` accept `К-N` | fixes finding 1; lets `exam` and `.tsv` work for buffer entries | a few lines plus one selftest case; п. 18 needs a separate change | existing heading parser, `cookbook_check.py:29-34` |
| Check §2 addresses (number against volume, `К-N` against the buffer) | catches wrong or dangling rows without a model run | parsing the §2 table plus two test cases | §3 check, `cookbook_check.py:132-137` |

## (ґ) Not verified, and why

- `cookbook_check.py` was not run: the shell call was denied. `find` and `exam` were not run either. All claims about the checks come from reading the code.
- An independent review by another model exists (`reviews/xreview/2026-12-24_пакет-24-12-…-індекс-к.md`) with its verdicts still empty. Its points 8, 9 and 10 overlap finding 1, the first two rows of (в) and finding 3. I checked these against the code myself.
- A grep of `reviews/audit/` found no mention of this index, so I found no earlier "deliberately left" entry.
- Refuted, row 55: `A22` covers it (`Lens_iOS_cookbook_2_navigation.md:155`).
- Refuted, row 59: `A29` covers it (`Lens_iOS_cookbook_4_components.md:182`).
- Refuted, row 96: `A58` covers it (`Lens_iOS_cookbook_2_navigation.md:372`).
- Refuted, rows 104, 121, 128 and 178: the cited recipes support them (`A66`, `A75`, `A113`, `A126`).
- Refuted, a dead end where `ui-guard` ignores the buffer: its pattern also matches `Lens_cookbook_delta_running.md` (`ui-guard.sh:159`).
- Refuted, L197 breaking "start with the symptom": the symptom follows in the same cell, and the "Topic:" prefix is used throughout the table.
- Rows 88, 92, 105, 110, 143, 157, 174–176, 179, 191–195, 199, 399 and 401 produced no separate finding. Not all of them were compared with their recipe text.

Scope: /home/user/lens-governance/kernel/cookbook/Lens_cookbook_INDEX.md
Target model: claude-opus-5-6 (assumed; the file does not name the reading agent's model)