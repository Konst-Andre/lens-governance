<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · gpt-6.2-sol · high · 2026-12-29 · аудит lens-governance:kernel/Lens_INDEX.md 29.12 -->

**Предмет:** `kernel/Lens_INDEX.md` · ізоляція ОС, shell ✓, тека /home/user/lens-governance · токенів 1678504 · 258 с

## Прохід 1 — репо

### (a) Findings

| # | File:line | Verbatim quote | Defect and scenario | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| A1 | `kernel/Lens_INDEX.md:133` | `бюджет 2 раунди, блок 6 — лише стан` | An agent can stop after round two with unresolved findings or discard a `[не певен]` item. Round three runs with a cost notice, and uncertain items count toward the verdict. | `tools/claude-code/handoff_exam.py:341–365,539–547,1151–1152,1275–1276` | High | Rewrite the quoted phrase as `орієнтир — 2 раунди, далі — лічба й ціна; підрахунок блоку 6 — у брифі` |
| A2 | `kernel/Lens_INDEX.md:132` | міст — Codex CLI у контейнері | The shared route implies both reviewers depend on the CLI. When CLI login fails, an agent following this row can stop before the HTTP fallback. The fallback also has a different input boundary. | `tools/claude-code/xreview.py:467–478,605–614,641–649`; `tools/claude-code/MODELS.md:41–42` | High | Rewrite the transport clause as «виклик і запасний шлях — `tools/claude-code/MODELS.md`, «Шпаргалка»» |
| A3 | `kernel/Lens_INDEX.md:117` | змінився гачок чи прилад — рядок у `MAP.md` тим самим комітом | The index repeats the map’s maintenance rule without showing which user-visible behavior belongs there. The December 25 commit added recipe-build checks at commit and end of turn. The map’s corresponding rows omit both, so someone diagnosing either stop can miss the new check. | `tools/claude-code/MAP.md:1,44–49`; `tools/claude-code/hooks/commit_files.py:961–976`; `tools/claude-code/hooks/promise-guard.sh:125–136`; commit `fdcd55c6` | High | Rewrite the maintenance clause as «Правило оновлення — у шапці `tools/claude-code/MAP.md`». Flag the two missing entries for the map owner. |
| A4 | `kernel/Lens_INDEX.md:137` | `системні правила дотику одним набором для нового застосунку` | A new PWA builder gets neither the point at which to open the brief nor its implementation status. The normal cookbook route still leads to individual recipes, and the package has no implementation files yet. The new row also uses a basename despite the index’s root-relative rule. | `kernel/Lens_NATIVE-1_brief.md:3–12`; `kernel/cookbook/Lens_cookbook_INDEX.md:50,58–59`; `kernel/Lens_INDEX.md:363–365`; `kernel/Lens_REPO_LAYOUT.md:23–32` | High | Rewrite the path as `kernel/Lens_NATIVE-1_brief.md` and the description as «**Бриф `NATIVE-1`.** Читати, коли починаєш нову PWA зі стенда або берешся за пакет «рідний на дотик». Стан файлів і судді — §0.» |
| A5 | `kernel/Lens_INDEX.md:124` | з рядком `слід:`, їх бере `handoff_exam.py use <прилад>` | The abbreviated format accepts two plausible readings. An unquoted `слід: технічний шум` looks compliant but exits 2. With multiple product repos, omitting `--prod` selects the first eligible repo, which can produce a verdict for the wrong product. | `tools/claude-code/handoff_exam_use.md:3–8`; `tools/claude-code/handoff_exam.py:1439–1445,1466–1472,1496–1498` | High | Rewrite the second-file clause as «Завдання «запустив» — формат і приклад у `tools/claude-code/handoff_exam_use.md`. Запуск для обраного продукту — `python3 tools/claude-code/handoff_exam.py use <шлях приладу> --prod <тека продукту>`.» |
| A6 | `kernel/Lens_INDEX.md:168` | у черзі — стан і вказівник; закриті — | The closure instruction gives an archive destination but omits the live index row. An agent can move the brief and remove its queue row while leaving a dead entry in §3. The closure reminder calls for all three changes together. | `kernel/Lens_governance_CHERGA.md:19`; `tools/claude-code/handoff_check.py:543–563`; `kernel/Lens_ARCHIVE_INDEX.md:286–287` | High | Add «Закрив бриф — тим самим комітом перенеси його в архів, прибери рядок із черги й живого індексу та додай запис до `kernel/Lens_ARCHIVE_INDEX.md`.» |
| A7 | `kernel/Lens_INDEX.md:161` | іконка інших продуктів — прилад ядра | The revised wording turns a route for generating PWA icons from a product glyph into a route for any icon in any other product. An agent given an existing PNG and asked to update a manifest can follow it into a generator that requires a rendered SVG glyph and page selectors. | `tools/claude-code/pwa_icon.py:3–7,20–31,66,85,116`; `kernel/cookbook/Lens_cookbook_INDEX.md:125` | High | Rewrite the clause as «для генерації іконки PWA з гліфа продукту — `tools/claude-code/pwa_icon.py` (кукбук A75)» |
| A8 | `kernel/Lens_INDEX.md:91` | номери — лише в таблиці маршруту на початку `wsd` | The row repeats its route and makes “only” ambiguous. The route table maps numbers to files, and the destination itself has numbered headings. Its file cell also gives a basename and a directory separately. | `kernel/wsd/Work_Standard.md:23`; `kernel/wsd/Lens_verdict_protocol.md:7–11`; `CLAUDE.md:24`; `kernel/Lens_REPO_LAYOUT.md:25–32` | High | Rewrite the file cell as `kernel/wsd/Lens_verdict_protocol.md` and the description as «**Як судити рендер.** Номер знайди в таблиці маршрутів `kernel/wsd/Work_Standard.md`, тоді відкрий відповідне правило.» |

### (b) External claims

| Standalone claim | File:line | Source + date | Verdict |
|---|---|---|---|
| Version 5.5 of the lightweight model tier was released on 2026-10-07. | `kernel/Lens_INDEX.md:118` | [Vendor release page](https://www.anthropic.com/claude-haiku-5-5) · page date unverified | не перевірено |
| Version 5.6 of the flagship model tier was released on 2026-12-21. | `kernel/Lens_INDEX.md:118` | [Vendor model overview](https://platform.claude.com/docs/en/models/opus-5-6/overview) · page date unverified | не перевірено |
| Version 5.6 of the mid-tier model was released on 2026-12-21. | `kernel/Lens_INDEX.md:118` | [Vendor model overview](https://platform.claude.com/docs/en/models/sonnet-5-6/overview) · page date unverified | не перевірено |
| The named model family supports interactive sessions, delegated subagents, and non-interactive instruction audits. | `kernel/Lens_INDEX.md:118` | [Subagent documentation](https://code.claude.com/docs/en/sub-agents) · [Non-interactive documentation](https://code.claude.com/docs/en/headless) · page dates unverified | не перевірено |
| An agent CLI can invoke a hosted reviewer from a container without an interactive session. | `kernel/Lens_INDEX.md:132` | [Official non-interactive CLI documentation](https://developers.openai.com/codex/noninteractive) · page date unverified | не перевірено |

### (c) What the checks miss

| # | Check and verbatim evidence | Defect | Why it passes | Case that catches it | Confidence |
|---|---|---|---|---|---|
| C1 | `tools/claude-code/text_noise.mjs:64` · `if (/[А-ЯІЇЄҐа-яіїєґ]{2}/.test(t))` | A raw English error in a hidden toast passes source review. | The source collector drops the string before `judge()` can see it. The December 24 regression case calls the judge directly at `text_noise.mjs:102`. | Pass `note.textContent = 'TypeError: x is undefined'` to `judgeSource`. Expect one error-code finding. | High |
| C2 | `tools/claude-code/hooks/ui-review-gate.sh:124` · `except (OSError, ValueError, subprocess.TimeoutExpired): return []` | A source-scanner failure can be recorded as a clean review. | A timeout or empty stdout becomes an empty finding list. `ui-review-gate.sh:303–310` takes the clean path when the visible states are also clean. | For a diff with a hidden noisy string, stub the source scanner to exit nonzero with empty stdout. Expect an explicit failed-check result and no review mark. | High |
| C3 | `tools/claude-code/hooks/route-remind.sh:155` · `^## \d+\n` | The exam and startup readback can silently use different questions. | The exam parser accepts an optional dot at `handoff_exam.py:54`. Its six-block test still passes if `## 3` becomes `## 3.`. The startup parser then absorbs question 3 into question 2, and the first `?` truncation discards it. | Feed the same six-question fixture with `## 3.` to both consumers. Assert equal question IDs and that startup still asks what awaits the user. | High |
| C4 | `tools/claude-code/handoff_exam.py:1449–1450` · `b = os.path.basename(tool)` | A different script with the same basename can satisfy the “launched” exam. | The command matcher checks the basename, then accepts any output containing the marker. The selftest at `handoff_exam.py:1298–1302` has no same-name negative case. | For target `tools/claude-code/x_tool.mjs`, supply a trace for `node other/x_tool.mjs` with the expected marker. Expect zero successful launches. | High |
| C5 | `kernel/Lens_validate.py:399` · `(?:md\|py\|js)`<br>`tools/claude-code/doc_health.py:577` · `not M5_PATH.match(p)` | A typo in the new cookbook directory route leaves both path checks green. | Both checks expect a file extension. Editing the index alone also sits outside the staged cookbook build check at `tools/claude-code/hooks/commit_files.py:961–967`. | Change the row’s `build/` to `kernel/cookbook/builds/` in a fixture. Expect the directory reference to be rejected. | High |

### (d) Better approaches

| Proposal | Why it improves the current design | Cost | Repository example |
|---|---|---|---|
| Use one parser for the shared handoff question file. | The exam and startup readback receive the same IDs, headings, and bodies. Keep the readback’s shortening step after parsing. | One shared parser and one cross-consumer fixture. | `tools/claude-code/handoff_exam.py:52–54`; `tools/claude-code/hooks/route-remind.sh:150–160` |
| Add a staged-diff warning for changes that affect the machine map. | A new check, trigger, or user-visible result prompts a map edit or an explicit reason. The warning can start with the dispatcher and the commit and end-of-turn gates. | One warning with a small watched set and a short rollout to measure false positives. | `tools/claude-code/hooks/commit_files.py:961–976` already scopes a check to staged paths. |

### Strengthenings

| Rule | Wording or mechanical check | World source to verify |
|---|---|---|
| Canonical routes and brief closure | On changed index rows, resolve root-relative file and directory references against tracked paths. On a live brief move to the archive, check the queue, live index, and archive index in the staged change. | [Git path listing](https://git-scm.com/docs/git-ls-files) · page date unverified |
| Review routing and model references | Keep the index route keyed to the task and point to the current provider and fallback matrix. Test missing primary login and verify that the fallback request receives only its documented inputs. | [Official non-interactive CLI documentation](https://developers.openai.com/codex/noninteractive) · [Compatible API documentation](https://ai.google.dev/gemini-api/docs/openai) · page dates unverified |
| Handoff and launch evidence | Add fixtures for a third round, `[не певен]`, a dotted heading, and a same-name script. Resolve the launched path against the command’s working directory before accepting the output marker. | [CommonMark ATX headings](https://spec.commonmark.org/0.31.2/#atx-headings) · [Official trace-grading documentation](https://platform.openai.com/docs/guides/trace-grading) · page dates unverified |
| Hidden UI text | Write «`--src` судить текстові літерали, навіть коли стан не відкрито; текст, складений під час роботи, перевір у відповідному стані». Test the English literal and distinguish clean output, findings, and scanner failure. | [Python subprocess documentation](https://docs.python.org/3/library/subprocess.html#subprocess.run) · page date unverified |
| New-PWA discovery and icon scope | Add a lookup fixture using «переношу нову PWA зі стенда в прод» with the planned brief as the expected destination. Keep the icon route keyed to generating PWA assets from a glyph. | [Web Application Manifest, icons](https://www.w3.org/TR/appmanifest/#icons-member) · [WCAG resize text](https://www.w3.org/WAI/WCAG22/Understanding/resize-text.html) · page dates unverified |

### (e) Unverified and ruled out

- Reviewed changes from `1f8debd9` through `fbd40729`. Other lines and files supplied context. No files were changed, no repository scripts were run, and no pages were fetched. The check outcomes in (c) are from code reading.
- `stock-check:tools/StockCheck_icon_gen.py` could not be inspected. The checkout was absent. A7 concerns the shared generator’s scope, which is documented and implemented in this repo.
- The December 24 journal entry already records the fix for an exam heading such as `## 7.`. The current exam parser accepts it. C3 is the remaining divergence in the startup consumer. The same journal records the English-error fix in the text judge. C1 identifies the earlier collector that still drops the error. `kernel/Lens_AUDIT.md:161`
- The prior ambiguity between numbered questions and `use` task headings was fixed in the current index. A5 concerns the marker’s actual syntax and product selection. `kernel/Lens_INDEX.md:124`
- The general trigger for creating a brief and the render-verdict route are already in the broader instruction layer. The example model IDs and dated version notes have a home in the model catalog. No duplicate rule is needed in this index. `CLAUDE.md:24,30`; `tools/claude-code/PROFILE.md:60–61`; `tools/claude-code/MODELS.md:48–74`
- The cookbook build route exists and has three tracked tests. Its build requirement already has a home in the cookbook index. C5 concerns a broken directory reference, independent of whether those tests work. `kernel/cookbook/Lens_cookbook_INDEX.md:19`; `kernel/cookbook/build/A140.mjs:1`; `kernel/cookbook/build/A141.mjs:1`; `kernel/cookbook/build/A142.mjs:1`

Scope: /home/user/lens-governance/kernel/Lens_INDEX.md  
Target model: GPT-6 (Codex)

## Прохід 2 — світ (✓ 81 с)

| Claim | Official source URL and page date | Verdict | What the text should say instead |
|---|---|---|---|
| Lightweight model version 5.5 was released on 2026-10-07. | [Anthropic launch announcement](https://www.anthropic.com/claude-haiku-5-5), published 2026-10-07 | вірно | Anthropic released Claude Haiku 5.5 on October 7, 2026. |
| Flagship model version 5.6 was released on 2026-12-21. | [Opus 5.6 overview](https://platform.claude.com/docs/en/models/opus-5-6/overview), undated page. [Anthropic release notes](https://platform.claude.com/docs/en/release-notes/overview#december-21-2026), entry dated 2026-12-21. | вірно | Anthropic released Claude Opus 5.6 on December 21, 2026. |
| Mid-tier model version 5.6 was released on 2026-12-21. | [Sonnet 5.6 overview](https://platform.claude.com/docs/en/models/sonnet-5-6/overview), undated page. [Anthropic release notes](https://platform.claude.com/docs/en/release-notes/overview#december-21-2026), entry dated 2026-12-21. | вірно | Anthropic released Claude Sonnet 5.6 on December 21, 2026. |
| The Claude model family supports interactive sessions, delegated subagents, and non-interactive instruction audits. | [Claude Code quickstart](https://code.claude.com/docs/en/quickstart), [subagents](https://code.claude.com/docs/en/sub-agents), and [non-interactive mode](https://code.claude.com/docs/en/headless), all undated. | вірно | Claude Code provides interactive sessions and subagent delegation. A script can prompt `claude -p` to audit project instructions. |
| An agent CLI can invoke a hosted reviewer from a container without an interactive session. | [Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode) and [hosted pull request review](https://learn.chatgpt.com/docs/third-party/github), both undated. | не перевірено | `codex exec` runs non-interactively in the CI runner. For a hosted Codex review, use a connected GitHub pull request and trigger review with an `@codex review` comment or enable automatic reviews. |

### Better-supported solutions

1. **Verify which instructions actually loaded.** Log Claude Code’s `InstructionsLoaded` events to capture each file’s path, when it loaded, and why. This also covers path-scoped rules that load on demand. [Claude Code instruction documentation](https://code.claude.com/docs/en/memory)
2. **Review a checkout directly in CI.** Use `codex review --base <branch>` for a branch diff. For a custom audit that needs machine-readable findings, use `codex exec --output-schema <schema>`. [Codex CLI reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli) · [Non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode)
3. **Trigger hosted review from a container.** On a connected GitHub repository, use an authenticated GitHub CLI to run `gh pr comment <PR> --body '@codex review'`. Codex posts the review back to the pull request. [GitHub CLI comment reference](https://cli.github.com/manual/gh_pr_comment) · [GitHub CLI authentication variables](https://cli.github.com/manual/gh_help_environment) · [Codex pull request review](https://learn.chatgpt.com/docs/third-party/github)

## Вироки агента (29.12.2026, кожна звірена з кодом)

| № | вирок | що зроблено |
|---|---|---|
| A1–A8 | прийнято | `kernel/Lens_INDEX.md`, стисліше за текст Sol |
| C1, C2 | прийнято — справжні дірки | `text_noise.mjs` бачить `TypeError…` латиницею; збій сканера в `ui-review-gate.sh` → ✗, а не «шуму нема» |
| C3 | прийнято | `route-remind.sh` читає `## 3.` так само, як іспит |
| C4 | прийнято | `handoff_exam.py use`: тезка приладу з іншої теки — не запуск |
| C5 | відхилено | тек у маршрутах одиниці; суд тек дав би хибні на шаблонах `<id>` |
| D: сторож мапи машин | відхилено | ще один ⚠ на кожну правку гачка; мапу звіряє ревізія |
