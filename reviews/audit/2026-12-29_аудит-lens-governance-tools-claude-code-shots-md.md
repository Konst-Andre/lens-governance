<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · gpt-6.2-sol · high · 2026-12-29 · аудит lens-governance:tools/claude-code/SHOTS.md 29.12 -->

**Предмет:** `tools/claude-code/SHOTS.md` · ізоляція ОС, shell ✓, тека /home/user/lens-governance · токенів 848989 · 222 с

## Прохід 1 — репо

## (а) Findings

| № | `file:line` | Quote | What is wrong | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| A1 | `tools/claude-code/SHOTS.md:64` | `йде в примірку байт у байт —` | The preview rule gives images, fonts, and effects one verification method. An agent applying the default `add` mode to a CSS effect gets a rejection. The canonical rule already gives the placement, arguments, and approved exception. | `CLAUDE.md:34`, `tools/claude-code/asset_same.py:10–13,106–118,350–352` | High | **rewrite** — «**Ресурс з іншого продукту в примірці** — за правилом «беру готове з іншого продукту чи репо» у `CLAUDE.md` ядра. Там — команда для файлів і фрагментів коду та умова дозволеної зміни.» |
| A2 | `tools/claude-code/SHOTS.md:64` | `asset_same.py add` | Register a borrowed asset inside a preview, then delete the preview or move its overlay to `archive/` under §5. The register still points to the old path. The next startup check fails even though the agent followed both rules. | `tools/claude-code/SHOTS.md:84–85`, `tools/claude-code/asset_same.py:132–139,173–179,205–209`, `tools/claude-code/templates/env_check_template.sh:77` | High | **add** after A1 — «Закриваючи примірку, в тому ж коміті прибери записи `tools/asset_sources.json` для видалених файлів. Для перенесених файлів зареєструй новий шлях із тим самим джерелом і комітом, прибери старий запис і повтори `asset_same.py check`.» |
| A3 | `tools/claude-code/SHOTS.md:64` | `картинка, шрифт чи ефект з іншого продукту` | A borrowed PNG kept beside its overlay must stay byte-identical. The folder check still warns `не WebP`. Re-encoding it clears the warning but violates the transfer rule. The checker has no way to distinguish this asset from a captured screenshot. | `tools/claude-code/SHOTS.md:108,112`, `tools/claude-code/shots_check.py:15,88–89` | High | **add** — «WebP — формат знімків примірки. Якщо нативний формат запозиченого ресурсу дає ⚠ «не WebP», звір його джерело й залиш нативні байти.» |
| A4 | `tools/claude-code/SHOTS.md:108` | ``зміна — тут і в `shots_check.py` (`MAX_AGE, MAX_MB, MAX_LIVE`).`` | The edit route is ambiguous. Changing the displayed variant limit and `MAX_LIVE` changes two different limits and leaves §3 stale. Changing `MAX_AGE` also leaves the separate 14-day port-review window in place. | `tools/claude-code/SHOTS.md:15,26,86`, `tools/claude-code/shots_check.py:16,92,99–111`, `tools/claude-code/hooks/ui-review-gate.sh:132–137` | High | **rewrite** the edit clause — «Ліміт варіантів змінюй у §3 і тут. Межі віку, ваги й числа живих примірок — тут і в `shots_check.py` (`MAX_AGE`, `MAX_MB`, `MAX_LIVE`); для віку звір також §5. Вікно воріт порту задано окремо в §1 п. 4.» |
| A5 | `tools/claude-code/SHOTS.md:125` | `зберігаємо рецепт, не пікселі` | Applied during an open preview, the slogan permits dropping the chosen screenshot before the handoff that needs it. The same paragraph calls 3 MB a cap on live files, though the checker counts leftover and orphan files too and excludes the root README. | `tools/claude-code/SHOTS.md:9,60,84–85`, `tools/claude-code/shots_check.py:71–75,107–109`, `../svitlo-uz/docs/shots/README.md:16` | High | **rewrite** those clauses — «Поки примірка відкрита, тримаємо знімки WebP і рецепт знімання. Після закриття діємо за §5. Типове попередження про 3 МБ стосується поточних файлів теки `shots/` без її `README.md`. Обсяг історії окремо не заміряно.» |

## (б) External claims

| Claim | `file:line` | Source + date | Verdict |
|---|---|---|---|
| Deleting a tracked binary in a new commit leaves that binary in earlier reachable snapshots. | `tools/claude-code/SHOTS.md:125` | [Official object-retention documentation](https://git-scm.com/docs/git-gc), page date unverified | не перевірено |
| Repository-maintenance guidance recommends keeping generated artifacts out of version control. | `tools/claude-code/SHOTS.md:125` | [Article cited by the target](https://gitprotect.io/blog/hidden-cost-of-git-repository-bloat), target records 2026-12-24, page date unverified | не перевірено |
| A large-file storage extension adds a separate client dependency to the version-control workflow. | `tools/claude-code/SHOTS.md:125` | [Official installation guide](https://docs.github.com/en/repositories/working-with-files/managing-large-files/installing-git-large-file-storage), page date unverified | не перевірено |
| The hosted policy repository is publicly readable without authentication. | `tools/claude-code/SHOTS.md:112` | [Hosting service repository metadata](https://api.github.com/repos/Konst-Andre/lens-governance), current metadata unverified | не перевірено |

## (в) What the checks will miss

| № | Check `file:line` and quote | Defect | Why it passes | Case that would catch it | Confidence |
|---|---|---|---|---|---|
| V1 | `tools/claude-code/shots_check.py:84` · `if not r and (IMG.search(rel) or '/' in rel):` | An orphan overlay at the root of `shots/` is missed. | The expanded branch requires a recognized image extension or a subdirectory. The root-CSS fixture omits the README, so the README error masks this gap. | Header-only README plus root `fit_b.css` → ✗ naming the orphan. See `tools/claude-code/shots_check.py:159–160`. | High, static |
| V2 | `tools/claude-code/shots_check.py:78` · `next((r for r in rs` | Overlapping IDs can assign files to the wrong row when valid README rows are reordered. | First prefix wins. The suite checks `QRL-1` against `QRL-10`, which lacks the separator that triggers this case. | Rows `UI-1` and `UI-1_install` with one valid preview each → same ownership in either order. Both IDs occur in `../svitlo-uz/docs/shots/README.md:11,14`. | High, static |
| V3 | `tools/claude-code/shots_check.py:58` · `if not d:` | `--inject` can exit 0 without injecting anything. | A repo without a shots directory returns before the injected orphan is added. The selftest calls `check()` without injection. | Run the CLI with `--inject` against an empty repo → explicit failure to inject. See `tools/claude-code/shots_check.py:59,76–77,136,171–179`. | High, static |
| V4 | `tools/claude-code/shots_check.py:176` · `MAX_MB = float(a[i + 1])` | `--max-mb nan` disables the size warning. | The parser accepts the value and the comparison at line 108 never fires. The weight fixture exercises only the default. | A valid folder with `--max-mb nan` → invalid-argument error. Also check the same 4 MB folder under the default and an 8 MB override. See `tools/claude-code/shots_check.py:108,164–165`. | High, static |
| V5 | `tools/claude-code/shots_check.py:101` · `datetime.date(int(m[3]), int(m[2]), int(m[1]))` | An impossible state date aborts the folder check before it reports the remaining results. | The regex accepts the date shape and the conversion is unguarded. The age test uses a valid date. | A live row dated `31.02.2026` plus an orphan → row-specific date error and orphan diagnostic. See `tools/claude-code/shots_check.py:99–109,149`. | High, static |
| V6 | `tools/claude-code/asset_same.py:66` · `return re.sub(r'\s+', ' ', s).strip()` | A borrowed CSS effect with a changed selector can pass registration and recheck. | Normalization also collapses spaces inside quoted strings. The effect fixtures vary indentation and a number. | Marked source `[data-x="a  b"]{opacity:.7}` and marked copy `[data-x="a b"]{opacity:.7}` → ✗. See `tools/claude-code/asset_same.py:106–113,309–311`. | High, static |

## (г) Better solutions and strengthenings

| What | Improvement | Cost | Repo precedent and world source to verify |
|---|---|---|---|
| **Verify borrowed assets through preview closeout** (A1–A3, V6). Keep the canonical route, classify captures and borrowed assets separately, remove or update registrations during closeout, and compare marked effect text while preserving whitespace inside strings. | Preserves native assets and catches semantic changes while keeping the register valid after deletion or archival. | One closeout fixture, one native-PNG fixture, and one CSS comparison fixture. | `tools/claude-code/asset_same.py:18–21,304–311`. Verify [SLSA provenance](https://slsa.dev/spec/v1.0/provenance) and [CSS attribute selectors](https://www.w3.org/TR/selectors-4/#attribute-selectors). Dates unverified. |
| **Exercise the folder checker through its CLI** (A4, V1–V5). Validate finite positive overrides and calendar dates, make ownership independent of row order, and assert the diagnostic for each injected or malformed input. | Proves the configured limit takes effect and identifies the specific error even when several checks fire together. | Small parser and ownership changes, plus five focused fixture groups. | `tools/claude-code/shots_check.py:153–165` already asserts specific diagnostics. Verify the [standard-library CLI validation guidance](https://docs.python.org/3/library/argparse.html) and [finite-number check](https://docs.python.org/3/library/math.html#math.isfinite). Dates unverified. |
| **Separate preview retention from history measurement** (A5). Keep review evidence through closeout, then record the commit needed to recover it. Measure historical image growth separately if it informs the large-file storage decision. | Keeps the handoff reproducible and makes the storage decision depend on the quantity at issue. | One wording change and a read-only measurement when needed. | `../svitlo-uz/docs/shots/README.md:16`. The removed strip is present at `616b102`. Verify [official object-walk documentation](https://git-scm.com/docs/git-rev-list). Date unverified. |

## (ґ) Not checked and rejected candidates

- Audited the changes from `401f5a26` and `57721c64`. Read the rest as context. No files were changed. External pages were unavailable, and the tests and mutations were reviewed statically.
- The referenced product’s 8 MB override and the original borrowed-image files were unavailable locally. The previous audit records the override, and the hook journal records the incident at `tools/claude-code/hooks/journal/HOOK_JOURNAL_2026-12.md:461`. Neither substitutes for reading the product files.
- Rejected the prior nested-orphan and masked missing-README findings. Commit `401f5a26` adds the nested-file branch and fixtures that assert both diagnostics. The reachable product and the template still use the older screenshot-only comment, but both call the shared checker. `../svitlo-uz/tools/env_check.sh:82–84`, `tools/claude-code/templates/env_check_template.sh:73–75`
- Rejected the prior one-theme and copied-command-path findings. The new §6 text restores the exception and tells the reader to amend the existing invocation. `tools/claude-code/SHOTS.md:25,108`
- Rejected adding the general asset rule again. The core instruction layer already owns it. Also excluded asset placement checks, which the tool explicitly delegates to product tests. `CLAUDE.md:34`, `tools/claude-code/asset_same.py:21–24`

Scope: /home/user/lens-governance/tools/claude-code/SHOTS.md  
Target model: Claude Code agent, model unspecified

## Прохід 2 — світ (✓ 72 с)

| Claim | Source URL + page date | Verdict | What the text should say instead |
|---|---|---|---|
| Deleting a tracked binary in a new commit leaves it in earlier reachable snapshots. | [Git `gc` manual](https://git-scm.com/docs/git-gc), manual revision dated 2026-12-21 | вірно | A deletion commit removes the binary from the new snapshot. Earlier commits that contained it still retain it while those commits remain reachable. |
| Repository-maintenance guidance recommends keeping generated artifacts out of version control. | [Microsoft Learn repository guidance](https://learn.microsoft.com/en-us/azure/devops/repos/git/optimize-repository-performance?view=azure-devops), updated 2026-08-26. [GitProtect article](https://gitprotect.io/blog/hidden-cost-of-git-repository-bloat/), dated 2026-06-21 on the page. | вірно | Keep reproducible build outputs out of source control and publish them separately when needed. If citing GitProtect, use the displayed date of 2026-06-21 in place of 2026-12-24. |
| A large-file storage extension adds a separate client dependency to the version-control workflow. | [GitHub Git LFS installation guide](https://docs.github.com/en/repositories/working-with-files/managing-large-files/installing-git-large-file-storage), no page date shown, checked 2026-12-29 | вірно | Clients that work with Git LFS files need the separate `git-lfs` program installed and configured. |
| The hosted policy repository is publicly readable without authentication. | [GitHub repository page](https://github.com/Konst-Andre/lens-governance) and [file view](https://github.com/Konst-Andre/lens-governance/blob/main/.gitignore), no page dates shown, checked 2026-12-29. The [REST metadata endpoint](https://api.github.com/repos/Konst-Andre/lens-governance) could not be verified. | вірно | As of 2026-12-29, GitHub labels the repository **Public** and displays its files without sign-in. |

**Better solutions**

1. For reproducible binaries, add the output paths to `.gitignore`, build them in CI, and retain the outputs as workflow artifacts when needed. [Git ignore manual](https://git-scm.com/docs/gitignore) · [GitHub workflow artifacts](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts)
2. For binaries users need to download, attach them to tagged GitHub Releases. [GitHub Releases documentation](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)
3. If existing binaries need to be removed from reachable history, coordinate a history rewrite with collaborators and use `git filter-repo`. [GitHub guidance on removing files from history](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github#removing-files-from-a-repositorys-history)

## Вироки агента (29.12.2026, кожна звірена з кодом)

| № | вирок | що зроблено |
|---|---|---|
| A1–A5 | прийнято | `tools/claude-code/SHOTS.md` §3, §5, §6, §8 — стисліше за текст Sol; A3 — ще й прилад: узяте за `tools/asset_sources.json` не дає ⚠ «не WebP» |
| V1–V5 | прийнято — справжні дірки | `shots_check.py`: накладка в корені теки, `UI-1` ⟂ `UI-1_install` за будь-якого порядку, `--inject` без теки → ✗, `--max-mb nan` → ✗, неможлива дата → ✗ з причиною; зуби 22 → 28 |
| V6 | відхилено | пробіли в лапках CSS-селектора — випадку нема; облік лапок дав би хибні на апострофах у коментарях |
| (г) обсяг історії git | відхилено | рішення про LFS від нього не залежить |
