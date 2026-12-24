<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
**Findings** (lines 38–42 only; no files changed)

| № | file:line | quote | what's wrong (scenario) | evidence | conf. | action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/templates/AUDIT_template.md:39` | «дві моделі різних родин, незалежно, на тому самому вході» | Class 1 debt, Konst says "audit". The class table gives one opus pass, line 39 demands two families. Class 2 (opus + sonnet) is also a single family. The script can't launch Sol, line 35 has no synthesis rule for Sol findings, and there is no outcome if Sol is unavailable | Same file, lines 17–18, 25, 34–35. `tools/claude-code/audit_prompts.sh:61` (opus / opus sonnet), `:126` (`claude -p` only). `tools/env_check.sh:43` names only Claude models | high | rewrite (Konst decides whether Sol is mandatory per class): «1. **Охоплення** — проходи Claude за таблицею класу; друга родина — Sol (`xreview.py`, `MODELS.md` П10) на тому самому файлі й дифі, пункти `AUDIT_world_prompt.md` п. 6-б — у `--q`; кожну знахідку Sol звірити, як «+»; Sol недоступний — рядок «без другої родини: <чому>» в журналі.» Keep the arXiv link |
| 2 | `tools/claude-code/templates/AUDIT_template.md:41` | «і її кейс лягає в `selftest`» | The agent proves a defect and adds the case before Konst's "yes". Line 43 forbids applying that. A case expecting the defect to be caught also leaves `selftest` red until the fix, or for good if Konst says no. Nothing says where to plant the defect, so a mutant can stay in the working tree. Nothing requires the new case to fail on the mutant | Same file, line 43. `tools/claude-code/MODELS.md:15` (П4). Repo pattern for planted defects: `tools/claude-code/audit_prompts.sh:41` (`AP_INJECT`) | high | rewrite: «вада перевірки доведена, лише коли підкладена (у копії чи через `*_INJECT`, не в робочому файлі) вада справді проходить зеленою; кейс лягає в `selftest` разом із виправленням, після «так», — червоний на підкладеній ваді, зелений без неї» |
| 3 | `tools/claude-code/templates/AUDIT_template.md:41` | «вада перевірки доведена, лише коли підкладена вада справді проходить зеленою» | A flaw in a live hook or device-only check can't be run. It is not "confirmed", so line 43 blocks the fix. It is not "false" or "kept on purpose" either, so line 35 ("no finding without a verdict") has no verdict for it | Same file, lines 35 and 43 | medium | add after that sentence: «Відтворити запуском не можна (живий гачок, пристрій) — вирок «не доведено: <чому>» і доказ кодом `файл:рядок` у звіті Konst; рішення — Konst.» |
| 4 | `tools/claude-code/templates/AUDIT_template.md:42` | «вимога виправлень до кожного рядка збільшує хибні знахідки» | The auditor prompt this file declares as its rules requires a fix action, with verbatim new text, on every finding row. Splitting into three lists doesn't remove that requirement, so the rationale is defeated | `tools/claude-code/templates/AUDIT_world_prompt.md:22`, section (а): «дія (remove / rewrite + новий текст дослівно / move / add / flag)» | high | rewrite: «Вади, дірки перевірок та ідеї — трьома списками (`AUDIT_world_prompt.md` п. 7: (а), (в), (г)). «Дія» в рядку вади — пропозиція, не доказ: вирок про ваду виноситься окремо від неї (arxiv.org/abs/2603.00539).» Alternative: make «дія» optional in п. 7 |
| 5 | `tools/claude-code/templates/AUDIT_template.md:42` | «лічба на модель: кандидатів · підтверджено · збито» | Line 37 orders a different journal line («знахідок · підтверджено · хибних»). «кандидатів» is undefined: the auditor reports survivors in (а) and its own rejects in (ґ). Merged candidates have no attribution rule. The journal table has no column for these counts | Same file, lines 37 and 51. `AUDIT_world_prompt.md:16-17` | high | rewrite: «У колонку «знахідки» журналу — на модель: знахідок у (а) · підтверджено · хибних (рядок п. «Аудитор зі світом»); спільна знахідка лічиться кожній моделі; збиті самим аудитором (ґ) не лічаться.» |
| 6 | `tools/claude-code/templates/AUDIT_template.md:40` | «Відоме з журналу — списком «не повторювати».» | A flat ban drops the "unless there is a new argument" exception. Sol, given only this list, would stay silent on a settled item that new facts have reopened | Same file, line 45. `AUDIT_world_prompt.md:9` | medium | rewrite: «Відоме з журналу — списком «не повторювати без нового аргументу».» |
| 7 | `tools/claude-code/templates/AUDIT_template.md:38` | «**Глибина аудиту**» | The block sits in «Як», but product journals are told to point only to «Коли і скільки». A product agent following that pointer never reads it | Same file, line 6 | low | flag: name both sections in line 6's pointer, or move the block |

**External claims**

| claim | file:line | source + date | verdict |
|---|---|---|---|
| Different model families catch correlated blind spots | `tools/claude-code/templates/AUDIT_template.md:39` | https://arxiv.org/abs/2604.19049, fetched 2026-12-24 (page date not returned) | correct, though the abstract says "can", not "always" |
| Framing shifts the verdict on identical code | `tools/claude-code/templates/AUDIT_template.md:40` | https://arxiv.org/html/2603.18740, v5 dated 2026-10-27 | correct |
| Meta ACH is mutation-guided testing | `tools/claude-code/templates/AUDIT_template.md:41` | https://arxiv.org/abs/2501.12862, 2025-01-22 | correct |
| Ten reviewers endorsed a non-existent vulnerability; one test killed it | `tools/claude-code/templates/AUDIT_template.md:41` | https://arxiv.org/abs/2604.19049, fetched 2026-12-24 | correct |
| Demanding fixes raises misjudgments | `tools/claude-code/templates/AUDIT_template.md:42` | https://arxiv.org/abs/2603.00539, 2026-02-28 | correct for the source. It studied requirement-conformance judging, so applying it to instruction audits is an extrapolation |

**What the checks would miss**

| check | defect | why it passes | case that catches it |
|---|---|---|---|
| `tools/claude-code/templates/AUDIT_template.md:41` (`selftest` case as proof) | The added case passes with or without the defect | The rule only requires the mutant to pass the *old* check | Run the new case against the mutant and require ✗ |
| `tools/env_check.sh:43` (audit-debt reminder) | The second-family pass of line 39 is skipped | The reminder names Claude models only, and `audit_prompts.sh` never calls Sol | A journal entry for a full audit with neither a Sol report nor «без другої родини» → ⚠ |

**Better solutions**

| what | why better than now | cost | source / repo example |
|---|---|---|---|
| Have `audit_prompts.sh` run the Sol leg, with the question built from `AUDIT_world_prompt.md` п. 6-б and a logged fallback | Removes the hand-copied "same points", gives both families the same input, and makes a skipped leg visible | About 20–30 lines plus `selftest` cases; uses ChatGPT quota | `tools/claude-code/MODELS.md:35`: `handoff_exam.py` already runs two families with a fallback |

**(ґ) Not checked, and rejected candidates**

- Not run: `xreview.py`, `selftest`, `env_check` (read-only audit).
- `arXiv 2610.01471`, cited in `tools/claude-code/MODELS.md:21`, was not verified.
- For 2604.19049 and 2603.00539 only the abstract pages were queried.
- Rejected: «Згода моделей — не доказ» repeats П3. The repeat matches П3 and explains the rule where it is used; `MODELS.md` is not a more general layer in the audit's sense.
- Rejected: line 41's "agent refutes every candidate" against line 35's per-class checking. The two are compatible.
- Rejected: `xreview.py`'s built-in prompt breaking line 40's neutrality. Lines 91–106 carry no "already fixed" framing, and `--own` is not sent to Sol.

Scope: /home/user/lens-governance/tools/claude-code/templates/AUDIT_template.md
Target model: claude-opus-5-6 / claude-sonnet-5-6 (the orchestrating agent; assumed)