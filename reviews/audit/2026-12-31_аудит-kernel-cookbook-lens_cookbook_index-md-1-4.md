<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · gpt-6.2-sol · high · 2026-12-31 · аудит kernel/cookbook/Lens_cookbook_INDEX.md:1-40 -->

**Предмет:** `kernel/cookbook/Lens_cookbook_INDEX.md:1-40` · ізоляція ОС, shell ✓, тека /home/user/lens-governance · токенів 587809 · 173 с

## Прохід 1 — репо

### (а) Findings

| # | File:line | Exact quote | What is wrong | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| A1 | `kernel/cookbook/Lens_cookbook_INDEX.md:17` | `**Змінений чи доповнений рецепт — теж**` · `Суттєво переписав рецепт — іспит знову.` | An agent adds one prerequisite. The new clause requires an exam, while the older instruction can be read as reserving repeat exams for substantial rewrites. The commit check stays quiet, so the two readings lead to different outcomes. | `git diff 9938c300..HEAD` adds the broader trigger. `tools/claude-code/hooks/commit_files.py:889–890` applies a separate threshold. | High | **rewrite** the opening rule as `**Новий, змінений чи доповнений рецепт складає іспит у тій самій сесії.**` Keep the dated quotes. Replace `Суттєво переписав рецепт — іспит знову.` with `Пороги нижче визначають лише, коли гачок зупиняє коміт.` |
| A2 | `kernel/cookbook/Lens_cookbook_INDEX.md:17` | `**Змінений чи доповнений рецепт — теж**` | Applying exam feedback changes the recipe again. After a reviewer finds a missing prerequisite, an agent can record the exam against the corrected text or start another round for every edit, including the result line itself. The rule gives no stopping condition. | `tools/claude-code/cookbook_check.py:63–67` ends after printing the reviewers’ output and asking for a verdict. `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:1039` explicitly records a run that was not repeated after fixes. The A142 report records changes to the scaffold and instructions after the reviewers responded at `reviews/xreview/2026-12-30_іспит-рецепту-a142-без-заміру-іспит-рецепту-суди.md:35–42`. | High | **add** `Іспит проводь після запланованих правок. Після виправлень за його зауваженнями повторно перевір змінені місця, якщо змінилися умови, дії чи готовий код. Якщо дописав лише підсумок іспиту, нового кола не потрібно.` |

### (б) External claims

| Claim | File:line | Source and date | Verdict |
|---|---|---|---|
| Zero external claims in the audited addition. | `kernel/cookbook/Lens_cookbook_INDEX.md:17` | — | — |

### (в) What the checks miss

| # | Check `file:line` and exact quote | Defect | Why it passes or blocks | Case that catches it | Confidence |
|---|---|---|---|---|---|
| C1 | `tools/claude-code/hooks/commit_files.py:786` · `w = re.findall(r'\w+', t.lower())` | A one-character change can reverse a recipe’s behavior and leave the guard’s input identical. | The tokenizer discards the minus sign, so the changed line contributes zero new phrases at `:889–890`. | In an existing recipe with an exam marker, change `translateY(8px)` to `translateY(-8px)`. Keep the marker. Assert that the change requires a fresh exam under the new rule. | High |
| C2 | `tools/claude-code/hooks/commit_files.py:863` · `CB_HEAD = re.compile(r'^#{2,3}\s+([ABT]\d+)[. ·]')` | One separately indexed recipe can inherit another’s fresh exam. | The parser appends `A67.1` and `A67.2` under the same `A67` key at `:873–876`. Any new marker for that key clears the check at `:888`. The index gives each its own entry at `kernel/cookbook/Lens_cookbook_INDEX.md:301–302`. | High |
| C3 | `tools/claude-code/hooks/commit_files.py:959` · `allr(':', vols)` | A genuine exam can cover different text from the text being committed. | `cookbook_check.py:37–40` reads the working tree. The guard reads the staged version and accepts a changed marker at `commit_files.py:888`. | Stage a rewrite above both thresholds. Make a further unstaged change, examine that version, then stage only the result line. Assert that the guard detects the mismatch. | High |
| C4 | `tools/claude-code/hooks/commit_files.py:888` · `if was == t or set(ex) - set(CB_EXAM.findall(nf(was))): continue` | A valid same-day repeat exam can still block a commit. | Two runs with the same date, reviewers and accepted count produce identical result lines. The guard treats the second line as stale when the rewrite crosses both thresholds at `:890`. | Rewrite an already examined recipe above both thresholds. Run the exam again that day with the same reviewers and tally. Assert that the second run satisfies the guard. | High |
| C5 | `tools/claude-code/hooks/commit_files.py:999` · `not re.match(r'\s*(Merge\|Revert) ', body)` | An ordinary commit title can skip the exam check. | Point 18 checks the title. Point 22 checks for merge state at `:1006–1008`. The existing regression case at `:712` exercises point 22 only. | Stage an existing recipe rewrite above both thresholds, retain the old marker, and commit with the title `Merge recipe guidance` outside a merge. Assert that point 18 rejects it. | High |
| C6 | `tools/claude-code/hooks/commit_files.py:1001` · `except Exception: cb = []` | A failed check can look like a clean result. | An exception produces the same empty list as a successful check with no violations. The diagnostic at `:1002–1005` requires a nonempty list. | Make `cb_examined()` raise `OSError` for a staged recipe rewrite. Assert that `commitmsg()` reports that point 18 could not verify the exam. | High |

### (г) Better solutions

| What | Why it improves the current rule | Cost | Repository precedent |
|---|---|---|---|
| Save the examined recipe’s content digest with the exam result. Compare it with the staged recipe, excluding the result line itself. | A fresh exam remains distinguishable when the date and tally repeat. An exam of unstaged text cannot certify a different staged version. | Update the exam output and commit check. Add same-day and partial-staging fixtures. Apply the new format on the next exam for each recipe. | `tools/claude-code/cookbook_build.py:28–33,112–113` already records the recipe text digest and excludes its exam line. |

### (ґ) Unverified and refuted candidates

- **Scope.** The Git diff after `9938c300` adds one clause to point 5 at line 17. Surrounding text was checked where it affects the new rule. The inspection was read-only. Live exam calls and mutation cases were left for the orchestrator.
- **Refuted.** The new trigger has no verbatim copy in the higher layers. `CLAUDE.md:64` routes new recipes to point 5 and is silent on edits. The profile’s rules at `tools/claude-code/PROFILE.md:54–57` govern prompt audits.
- **Refuted.** Tray entries already have an explicit exam point at promotion, and point 5 already accounts for an absent or substituted second reviewer. `kernel/cookbook/Lens_cookbook_INDEX.md:17`
- **Prior decisions retained.** The 24 December verdict on item 10 kept the 60-phrase floor to avoid blocking minor edits. C1 identifies a behavior-changing character the tokenizer discards entirely. The 29 December verdict kept the cost and timing figures as local measurements. `reviews/xreview/2026-12-24_пакет-24-12-claude_code-протокол-вироку-індекс-к.md:46` · `reviews/audit/2026-12-29_аудит-lens-governance-kernel-cookbook-lens_cookb.md:112`

Scope: /home/user/lens-governance/kernel/cookbook/Lens_cookbook_INDEX.md  
Target model: GPT-6 (Codex audit). Point 5 specifies no model for the agent applying the rule.

## Прохід 2 — світ (✓ 8 с)

| Claim | Source URL + page date | Verdict | What the text should say instead |
|---|---|---|---|
| Zero external claims in the audited addition. | — | не перевірено | No external claims were listed for verification. |

The table contains only an audit summary. No external claims or technical approaches were provided to verify online or compare with better solutions.

## ВИРОКИ агента (Світло УЗ S26, 31.12.2026)

| № | прийнято / відхилено | чому (чим перевірив) |
|---|---|---|
| A1 | прийнято | збіг із Sonnet; «Суттєво переписав — знову» прибрано |
| A2 | прийнято | збіг із Sonnet; назване, що нового іспиту не вимагає |
| C1 | відхилено | один знак машина не судить свідомо: поріг 60 фраз — вирок 24.12, правило каже агентові |
| C2 | відхилено | підномери рідкі, один іспит читає весь рецепт |
| C3 | відхилено | часткове `git add` іспиту — лише навмисно |
| C4 | відхилено | два іспити за день пишуть різне «N з M» або «після аудиту»; є рядок «іспит: …» |
| C5 | прийнято | п. 17 і 18 судять за станом злиття, не за словом «Merge» у заголовку |
| C6 | прийнято | п. 17 і 18 кажуть, що не судили, а не мовчать |
| г | відхилено | хеш іспиту — формат на 150 рецептів заради рідкого випадку |

Sonnet 5.6 medium: 4 знахідки (№ 4 — опечатка іспиту не вимагає — теж у тексті), 4 сліпі зони: № 4 «одна причина на всі рецепти» відхилено — причину пише агент і Konst бачить її в коміті.
