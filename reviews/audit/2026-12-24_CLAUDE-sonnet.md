<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
**Audit of `CLAUDE.md`, lines 9, 24, 30, 35, 41, 51, 63, 67.** There are 4 findings. Lines 30, 35, 51 and 63 have no text defect. No files were changed.

### (а) Findings

| № | file:line | quote | what is wrong (scenario) | proof | confidence | action |
|---|---|---|---|---|---|---|
| 1 | `CLAUDE.md:67` | «що дає Max — один дім `tools/claude-code/MODELS.md` «Fable 5.2 — кредити, не акція»» | The edit removed «на Max — до половини тижневого ліміту в плані» and points to a section that lacks it. An agent on Max reads only "1–3 resets" and concludes Fable is not in the plan. | `tools/claude-code/MODELS.md:189` lists only resets for Max. [Fable models on your plan](https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan), fetched 24.12.2026: up to 50% of weekly limits on Max. | high | add, in the pointed section (`MODELS.md:189`): «на Max — Fable у плані до 50 % тижневого ліміту, далі usage credits (support.claude.com/en/articles/15424964, 24.12.2026); плюс 1–3 скиди…» |
| 2 | `CLAUDE.md:41` | «(шапка, гірлянда, сніг, іній, замет, ялинка-гліф) — будь-який продукт з PWA» | A product whose icon has no magnifying glass asks for a hat, garland, frost or tree. `pwa_icon.py` exits with «потрібен deco», and the only `deco` kind is `magnifier`. Adding it changes the product's icon. | `tools/claude-code/pwa_icon.py:327-328` (`hat`, `snowcap`, `garland`, `globe`, `tree`), `:210` (`DECO = ('magnifier',)`) | high | rewrite, add after «ключ `season` → рушій `tools/claude-code/season.js`»: «; шапка · гірлянда · іній · куля · ялинка рахуються від лупи (`deco: magnifier`), без лупи — лише замет · сніг · зорі · відблиск» |
| 3 | `CLAUDE.md:24` | «пишу «виправлено» про ваду з телефона (2.19)» | The route fires only when the agent is about to claim a fix. Rule 2.19 step 1 requires a measurement **before** the edit («Без нього правку не починати»). An agent that opens the protocol at claim time has already missed it. | `kernel/wsd/Lens_verdict_protocol.md:583-584`. My greps of the patch-check protocol and the profile found no earlier route to 2.19. | medium | rewrite the trigger: «берусь правити ваду, яку показав запис чи знімок з телефона, або пишу про неї «виправлено» (2.19)» |
| 4 | `CLAUDE.md:9` | «виняток — «⚠ ВХІД CODEX»: посилання й код — останнім текстом відповіді» | The summary drops "the turn ends on the code; the first move comes in the next reply". An agent following line 9 alone can do the commits and push first and hand over the code late, while the code and Terra wait about 15 minutes. The hook header also still tells the agent to report Codex lines right after «що ти побачиш». | `tools/claude-code/start_facts.py:74-77`; `tools/claude-code/CLAUDE_CODE.md:68`; `tools/claude-code/hooks/lens-hooks.sh:300`. The injected ⚠ line carries the full order, which limits the harm. | medium | rewrite: «виняток — «⚠ ВХІД CODEX»: перша відповідь коротка, посилання й код — останнім текстом, і на них хід закінчується (перший хід — наступною відповіддю; iOS ховає проміжний текст, S83)». In `lens-hooks.sh:300`, add «(вхід Codex — за самим його рядком)». |

### (б) External claims

| claim | file:line | source and date | verdict |
|---|---|---|---|
| Fable on Pro is paid with credits | `CLAUDE.md:67` | [support 15424964](https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan), fetched 24.12.2026 («Updated this week») | correct |
| What Max gets, delegated to `MODELS.md` (resets expire 08.03.2027) | `CLAUDE.md:67` | [support 17506494](https://support.claude.com/en/articles/17506494-claude-fable-5-2-launch-offers), fetched 24.12.2026; the same support 15424964 | resets correct; section incomplete (№1) |
| iOS hides intermediate text | `CLAUDE.md:9` | Konst's device observation (S83) | not verified externally |

### (в) What the checks would miss

| check file:line | defect | why it passes | case that catches it |
|---|---|---|---|
| `tools/claude-code/handoff_check.py:519` (supports line 30) | A decision written as a section under `## SP-1`, in 3 files, raises no warning. | Only lines that contain the id are counted toward the 400 characters. | 3 files, each `## SP-1` plus a 500-character paragraph without the id → expect «рішення в 3 файлах». |
| `tools/claude-code/handoff_check.py:498,514` | A mention of `AE-X` in another brief's or plan's header silences both triggers for `AE-X`. | Any `brief` or `PLAN` file name or header containing the id counts as "brief exists". | `AE-Y_brief.md` header «джерела: AE-X», with `AE-X` spread over 3 files → expect a candidate. |
| `tools/claude-code/hooks/promise-guard.sh:395` (line 9) | The final text has the code but no link. | Only the code substring is searched; the guard is also shadow-only. | Transcript ending with the code and no URL → expect a verdict other than `ok`. |
| `tools/claude-code/hooks/commit_files.py:815` (line 63) | A new recipe with a hand-typed «Іспит рецепту: 24.12.2026» and no exam run passes. | The gate only matches the line's pattern. | New recipe, the line present, no exam record for its number → expect ✗. |

### (г) Better solutions

| what | better than now because | cost | source or example in repo |
|---|---|---|---|
| Line 9: instead of restating the delivery order, write «виняток — «⚠ ВХІД CODEX»: роби за самим рядком» (alternative to the №4 rewrite) | One home for the order, so it cannot drift; the line gets shorter. | one line | `tools/claude-code/start_facts.py:74-77` |
| Line 41: let `deco` supply geometry without drawing a magnifier | Removes the №2 limit instead of documenting it, so any icon gets a hat or garland. | small change in `pwa_icon.py` and `season.js`, plus a selftest case | `tools/claude-code/pwa_icon.py:210,327` |

### (ґ) Not checked, refuted candidates, assumptions

- **Not run:** no selftests and none of the cases in (в); those rows come from reading the code. Product repos were not opened.
- **Denied command:** one compound read of `MODELS.md` was denied by the permission mode. I read the same file with the search tool and by line ranges.
- **Refuted, line 9:** "code as last text" against the profile's "marker is the last block". Both fit in one final message.
- **Refuted, line 30:** the thresholds, live files, product repos for kernel items and the 2000-character limit match `handoff_check.py`.
- **Refuted, line 35:** Sol's proactive triggers (П10) are missing from this row, but the `external-review` skill description lists them (`SKILL.md:4`) and the start hook installs the skill.
- **Refuted, line 51:** «рядок-вказівник» partly repeats the profile but is not a literal copy, and the pointer was chosen on purpose (`kernel/Lens_AUDIT.md:154`).
- **Refuted, line 63:** the re-exam after a rewrite is missing from this line, but the cited item 5 and the commit gate cover it.
- **Refuted, line 67:** the Fable wording repeated from the profile is deliberately kept (`kernel/Lens_AUDIT.md:13,154`).
- **Seen outside scope, not a finding:** `kernel/Lens_INDEX.md:118`, `tools/claude-code/CLAUDE_CODE.md:32` and `kernel/Lens_XMODEL-1_brief.md:75` still say «П1–П9».

Scope: /home/user/lens-governance/CLAUDE.md
Target model: Claude 5.6 (Opus / Sonnet), assumed