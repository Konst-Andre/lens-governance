<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
**(а) Findings**

| № | file:line | Quote | What is wrong (scenario) | Evidence | Certainty | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/templates/AUDIT_world_prompt.md:22` | «(в) таблиця «що перевірка пропустить»: перевірка `файл:рядок` · вада · чому проходить · кейс, що її зловить;» | A hole in a check survives refutation. Line 17 calls every survivor a «знахідка», so it goes to (а), and line 22 also puts it in (в). One auditor duplicates it and another lists it only in (в), so the per-model finding counts are not comparable. A (в) row also has no №, certainty or "not run" mark, although the auditor only reads code. | `AUDIT_world_prompt.md:17`; `tools/claude-code/templates/AUDIT_template.md:41` (a hole is proven only by a run) and `:42` (three separate lists) | medium | rewrite line 22: `(в) таблиця «що перевірка пропустить» (вцілілі кандидати-дірки — лише тут, у (а) не дублюй): № · перевірка `файл:рядок` · вада · чому проходить · кейс, що її зловить · певність (за читанням коду; прогін — за агентом);` |
| 2 | `tools/claude-code/templates/AUDIT_world_prompt.md:18` | «що · чим краще за нинішнє · ціна · джерело або приклад у репо» | An idea rests on outside practice. Line 11 allows search only for external claims, and line 5 requires URL and date only for findings, which ideas are not. The auditor can cite a source from memory, unread and undated, or drop the idea. | `AUDIT_world_prompt.md:5`, `:11`, `:18` | medium | rewrite line 18: `**Кращі рішення** — після знахідок і окремо, до трьох: що · чим краще за нинішнє · ціна · приклад у репо або джерело, прочитане цим проходом (адреса + дата; виняток із п. 6 — один пошук на ідею). Ідея без вади — не знахідка. Нуль у будь-якому розділі — чесна відповідь.` |
| 3 | `tools/claude-code/templates/AUDIT_world_prompt.md:24` | «(ґ) «що не перевірив і чому» + рядки припущень» | Line 17 sends refuted candidates to (ґ), but the section's definition does not list them. An auditor following the output spec can omit them, and then the candidate and refuted counts for the journal are lost. | `AUDIT_world_prompt.md:17`; `AUDIT_template.md:42` («кандидатів · підтверджено · збито») | low | rewrite line 24: `(ґ) «що не перевірив і чому» · збиті кандидати з причиною (п. 6-б) + рядки припущень, кожен з нового рядка: «Scope: <повний шлях файлу>» і «Target model: <модель>» (скрипт шукає мітку «Scope:»).` |

**(б) External claims**

| Claim | file:line | Source + date | Verdict |
|---|---|---|---|
| None in lines 12–18, 20, 22–24 | — | — | — |

**(в) What the check will miss** (traced by reading the code, not run)

| Check | Defect | Why it passes | Case that would catch it |
|---|---|---|---|
| `tools/claude-code/audit_prompts.sh:147` | The report says `Scope: CLAUDE.md` while auditing a product's `CLAUDE.md`, but the auditor read the core one. Line 24 requires the full path. | The warning is skipped when the basename is in the line and no `dir/CLAUDE.md` names another directory. | Audited file `AE-Simulator/CLAUDE.md`, report line `Scope: CLAUDE.md` → expect ✗ or ⓘ. |
| `tools/claude-code/audit_prompts.sh:132` | A row cites an existing but unrelated line. | Only file existence and line count are checked, not the content. | A report citing line 1 for a defect at line 147, with a quote → expect the quote mismatch to be flagged. |
| `tools/claude-code/audit_prompts.sh:157` | The report drops (в), (г) or (ґ) entirely. | Any report over 200 bytes gets ✓, and no section label is checked. | A report with only table (а) → expect ⚠ naming the missing sections. |

**(г) Better solutions**

| What | Why better | Cost | Source or repo example |
|---|---|---|---|
| Move the report checks (refs, scope, section labels) into a function and give it `selftest` cases from (в) | A planted defect becomes a repeatable case. The current `selftest` covers only `dead`. | A small script change; product copies of `audit_prompts.sh` need syncing | `tools/claude-code/audit_prompts.sh:43-55` (`ap_selftest`) |

**(ґ) Not verified, refuted candidates, assumptions**

| Item | Outcome and reason |
|---|---|
| «Два кроки» followed by three bullets (lines 12–18) | Refuted: the third is explicitly «після знахідок і окремо», so behaviour does not change. |
| «після зміни» (line 16) has no referent in a full pass | Refuted: the auditor has `git log` and can find the latest changes. |
| Consumers in repos the auditor cannot read (line 16) | Refuted: (ґ) already takes anything unchecked. |
| Line 17 «твердження автора» against rule 4 (audit journal) | Refuted: rule 4 covers decisions to leave something, line 17 covers claims of verification. |
| Three separate passes (line 13) as a removable verification ritual | Not flagged: it is a deliberate design with its reason in `AUDIT_template.md:38-42`. Its cost on `haiku` and `sonnet` is not measured. |
| A deeper pass hits the `--max-budget-usd` cap (`audit_prompts.sh:79`) and loses the report | Not verified, so not a finding. The [CLI reference](https://code.claude.com/docs/en/cli-reference) (read 24.12.2026) says the run stops at the cap. A [search](https://code.claude.com/docs/en/agent-sdk/cost-tracking) did not confirm officially whether the partial result is lost. |
| Running the scope check on sample lines | Not run: the permission mode denied it. |
| Audit journal | `kernel/Lens_AUDIT.md`: searches showed no «Вирішено — не пропонувати» entry for this file. The long journal rows were not read in full. |

- Scope: /home/user/lens-governance/tools/claude-code/templates/AUDIT_world_prompt.md
- Target model: the auditor models set in `audit_prompts.sh` (Opus and Sonnet by class, Haiku on the «+» pass)