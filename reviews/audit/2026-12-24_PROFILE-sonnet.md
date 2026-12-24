<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
**(a) Findings**

| № | file:line | quote | what is wrong (scenario) | evidence | confidence | action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/hooks/plan-web.sh:191` (consumer of `tools/claude-code/PROFILE.md:47`) | «пошукай і допиши три рядки: » | The "план без світу" block still asks for the old format and one search. A plan with zero searches gets only this message, because the two-pass gate is in the `elif`. The hook blocks once per turn, so the agent can comply without pass (б) or the «світ ⟂ план» row. | `plan-web.sh:189-199`, `:143`; header `:5` has the same old format | high | rewrite lines 191-193 after the gate's opening sentence: «Крок не дрібний — два проходи: (а) до плану — як це роблять інші; (б) готовий план — ще раз, головні рішення за назвою; тоді рядок «світ ⟂ план: `<назва, як у запиті>` — взяв … · відкинув … і чому» + джерело з датою; для елемента інтерфейсу — 2–3 варіанти на вибір Konst. Нічого не знайшов — «практики не знайшов (запити: …)». Крок не вирішує форму — одним рядком скажи це й заверши.» Align header `:5`. |
| 2 | `tools/claude-code/hooks/konst-miss.sh:113`; copy at `tools/claude-code/CLAUDE_CODE.md:317` | «③ світ — коли вирішує форму, три рядки з джерелом і датою» | An accepted 💡 leads to a plan. The checklist asks for three lines, only when the step decides form. `PROFILE.md:47` asks for two passes on any plan, plus the «світ ⟂ план» row. That gives two different outputs. | grep of both files; `PROFILE.md:47` | medium | rewrite in both: «③ світ — за профілем ЦИКЛ п.4 (два проходи, рядок «світ ⟂ план»)» |
| 3 | `tools/claude-code/PROFILE.md:47` | «Нічого не знайшов — «практики не знайшов (запити: …)»» | It does not say which pass this closes. If pass (а) finds nothing, the agent can write the phrase and skip (б). The hook accepts that. | `plan-web.sh:45`, `:194` (the phrase skips both the cross-check and the mechanism gate) | medium | rewrite: «Прохід порожній — «практики не знайшов (запити: …)»; порожнє (а) не скасовує (б).» Fix the hook to match (table (в), row 1). |
| 4 | `tools/claude-code/PROFILE.md:47` | «Дрібний крок (текст, одна константа) — «крок не вирішує форму».» | `:39` limits the same shortcut to a «Дрібний оборотний крок». Here a one-constant production change (limit, timeout) skips both passes. In the hook the phrase also mutes the П10 gate. | `PROFILE.md:39`, `:48`; `plan-web.sh:186` | low | rewrite: «Дрібний оборотний крок (текст, опечатка, одна константа) — «крок не вирішує форму».» |
| 5 | `tools/claude-code/PROFILE.md:47` | «(б) готовий план — ще раз у світ» | Pass (б) has no place relative to мікроскоп, другий погляд and «так». If run after them, it can replace a decision that was already checked, then go to «так?». Nothing says whether a replaced decision needs another search. | `PROFILE.md:28`, `:31`, `:49` (the cycle does not mention (б)) | low | rewrite: «(б) готовий план — до мікроскопа — ще раз у світ»; add: «Рішення замінене пізніше — шукаю лише нове, без нового кола.» |

**(б) External claims**

| claim | file:line | source + date | verdict |
|---|---|---|---|
| none: line 47 makes no claim about a platform, API, price or model behaviour | `tools/claude-code/PROFILE.md:47` | no search run | n/a |

**(в) What the check would miss** (from reading the code, not run)

| check | defect | why it passes | case that catches it |
|---|---|---|---|
| `plan-web.sh:194` | Pass (б) is never done | One search plus «практики не знайшов (запити: a)» turns off the cross-check | plan + one search + the phrase, with no «світ ⟂ план» row → block |
| `plan-web.sh:46`, `:186` (also `:45`, `:183`) | A real plan escapes the search and П10 gates | Unquoted «крок не вирішує форму» about one sub-step matches anywhere in the message | two-step plan, «2. опечатка — крок не вирішує форму», no search → block |
| `plan-web.sh:85-88` | The cross-check is empty | A generic name such as `ios` that appears in any query satisfies it | row with `ios`, two unrelated iOS queries → block (needs a stricter name rule) |
| `plan-web.sh:87` | No source or date, which line 47 requires | Only the «взяв / відкинув» words are checked | correct row without a URL or date → block |

**(г) Better solutions**

| what | better than now | price | source / example |
|---|---|---|---|
| A selftest case that requires «світ ⟂ план» in the "план без світу" message | Catches the drift in finding 1, which the current cases do not assert | one entry in `texts` | `plan-web.sh:267-270` already asserts message substrings |

**(ґ) Not checked, refuted candidates, assumptions**

- Not run: the hook selftest and my mutation probe. The probe command was denied by the permission mode, and I did not retry it another way. Table (в) and finding 1 rest on code reading.
- Not checked: whether the longer line 47 still fits the `profile_parts.py` size limits.
- Refuted: removing «сам, без запиту» loses the unprompted trigger. «розвідка двічі, до будь-якого плану» still covers it.
- Refuted: «Шукаю сам або Haiku» conflicts with `PROFILE.md:60`. Both apply: announce Haiku before launching it.
- Refuted: Haiku is unavailable in the Project door. «сам або» leaves a working option.
- Not re-proposed: the hook cannot check search order or recognise every plan format. This is already ruled in `reviews/xreview/2026-12-24_ворота-план-не-звірено-зі-світом-у-plan-web-без-.md` (verdicts 1 and 6).
- Refuted: `ui-guard.sh` requiring one search contradicts two passes. It is a per-edit gate, not the plan rule.
- Refuted: line 47 is copied in core `CLAUDE.md`. Grep found no match.
- `kernel/Lens_AUDIT.md`: no entry dated 24.12.2026 was found for this line.

Scope: /home/user/lens-governance/tools/claude-code/PROFILE.md
Target model: Claude Code main model chosen in the composer (assumed Opus 5.6 or Sonnet 5.6)