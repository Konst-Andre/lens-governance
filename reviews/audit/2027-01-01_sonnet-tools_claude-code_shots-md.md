<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2027-01-01 · Sonnet tools_claude-code_SHOTS.md -->

**(a) Findings**

| № | `file:line` | Quote | What is wrong (scenario) | Proof | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/SHOTS.md:59` | «елемент бери з нього (розмітка, стилі, рух), кадр примірки — лише історія» | It conflicts with line 94. Screen is «у роботі» and Konst says «зроби як у нас там». Line 59 takes the element from the released product, which is the old look. Line 94 takes it from the fitting's end state and treats prod only as «було». | `SHOTS.md:94`: «беруться з кінцевого стану примірки (усі накладки), прод — лише як «було»». Line 87 also says the agent looks at the chosen variant before UI code. | high | rewrite «кадр примірки — лише історія» → «кадр давньої примірки — лише історія. Виняток — екран «обрано» / «у роботі» (§5): зразок — кінцевий стан його примірки (усі накладки), прод — лише «було»». Including «обрано» is my inference; line 94 speaks of porting. |
| 2 | `tools/claude-code/SHOTS.md:61` | «Панель важелів стенда всередині вікна дає хибне «вилазить» — ховай її наприкінці `--state`.» | Dead end if the window with the panel is open on load. `ui_lint` always judges the initial screen, which `--state` does not change. The false ✗ stays, no mark is written, and `done` refuses. | `ui_lint.mjs:664` (`[null, ...states]`), `:1041` (mark only when no ✗), `hooks/ui-review-gate.sh:298-301`. An existing way out is `.ui-lint-accept` (`ui_lint.mjs:1017-1019`). | medium (read, not run) | rewrite the sentence → «Панель важелів стенда всередині вікна дає хибне «вилазить» — ховай її наприкінці кожного `--state`; якщо вікно з нею відкрите вже на старті (початковий екран `ui_lint` судить завжди) — рядок `вилазить\|<елемент панелі>\|панель стенда, не продукт` у `.ui-lint-accept` репо й прогін з `--repo`.» |
| 3 | `tools/claude-code/SHOTS.md:60` | «**Малюнок і колір — очима двічі**» | This visual check sits outside «Огляд очима перед показом — чек-лист» (lines 30–51). Line 56 says to walk that checklist item by item, so a v1 review can skip it. | `SHOTS.md:56`: «огляд за цим чек-листом **пункт за пунктом, з записом знахідок**» | low | move line 60, text unchanged, into the sub-list under line 30 (after line 50). |

**(b) External claims**

| Claim | `file:line` | Source + date | Verdict |
|---|---|---|---|
| none in scope: lines 27 and 59–61 state only repo behaviour, Konst's words and product values | – | no searches run | – |

**(c) What the check would miss**

| № | Check `file:line` | Defect | Why it passes | Case that catches it | Confidence |
|---|---|---|---|---|---|
| 1 | `tools/claude-code/hooks/ui-review-gate.sh:291` | Only the initial screen was linted (breaks line 61, «у кожному стані»). | The gate only checks that the mark exists. `ui_lint.mjs:1043` writes `states=1` for both zero and one state. | A toast covers a button only after a click. Run without `--state`, then `done`: it is accepted. | high |
| 2 | `tools/claude-code/ui_lint.mjs:1041-1043` | A later ✗ run leaves the earlier ✓ mark in place. | A run with ✗ writes nothing and deletes nothing. | Same diff: run A without `--state` gives ✗ 0. Run B with the toast state gives ✗. `done` is still accepted. | high |
| 3 | `tools/claude-code/ui_lint.mjs:1043` | The 320 width was never run. | The mark records no width, and the gate never asks for one. | An overflow only at 320. The default 390 run gives ✗ 0 and `done` is accepted. | high |
| 4 | `tools/claude-code/hooks/ui-review-gate.sh:94-96` | A lint run from before the last edit is accepted (breaks line 61, «після останньої правки»). | The hash skips product JS outside `shots/` whose added lines have no human text (`:68-71`). | Change CSS and lint ✗ 0. Then move the toast in product JS with no Cyrillic text. The hash is unchanged and `done` is accepted. | medium |

**(d) Better solutions**

| What | Why better than now | Price | Example |
|---|---|---|---|
| A ✗ run removes the mark for the current diff hash. | Closes (c) 2: the latest failing result cannot be hidden by an older pass. | a few lines and one selftest case | `ui_lint.mjs:1041-1043` is the only place that writes the mark. |
| `--widths 390,320`, with the widths recorded in the mark. | One run covers the narrow width, and the gate can see it. | small parser and loop change, plus a fixture | `--themes both` already fans out one run (`ui_lint.mjs:1006`). |
| `ui_lint` skips a marked stand panel (for example `[data-stand]`). | No manual hiding in each state, and the initial screen is covered too. | one exclusion and one selftest pair | Similar exclusion for menus and dialogs (`ui_lint.mjs:81`). |

**(e) Not checked, rejected candidates, assumptions**

- Not run: no `ui_lint` or gate case was executed; (a) 2 and (c) rest on reading the code.
- `svitlo-uz:docs/COLORS.md` (line 60): checked that the file exists; its content was not read.
- Audit journal: a grep of the repo's `CLAUDE.md` found no journal path. I used `reviews/INDEX.md:67` and the 29.12 report; its rejected items do not touch these lines.
- The diff against `1915e862` shows only additions (lines 27, 59, 60, 61), so there are no removal sites.
- A grep for the new rule titles found no copy of lines 27 and 59–60 in other instruction files.
- Rejected: line 27 against the limit of 5 variants. Line 26 already sends more than 5 to the ★ gallery.
- Rejected: line 27 «на тому самому стенді» against the real-build rule (lines 14, 25). It means the same place as the helpers' sketches.
- Rejected: line 59 computed styles against line 43. They agree.
- Rejected: line 61 «тим самим ходом» against the single-value `--width`. It means a second run in the same turn.
- Not confirmed: line 60 «новий тон не вигадуй» might block a fitting whose subject is colour. An explicit request would override it; to check, look for such a case in product fittings.
- Not confirmed: whether «320 pt» (line 61) is every product's narrow width. To check, read each product's `CLAUDE.md`.
- ".env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked."
- "This audit did not run your code or prompts, so it has not measured what any change does on your project. Test each change before you rely on it."

Scope: /home/user/lens-governance/tools/claude-code/SHOTS.md (lines 27, 59–61 only)
Target model: claude-sonnet-5-6 (assumed; the request names none)

## Вироки агента (01.01.2027, Світло УЗ S32)

**✓ прийнято 3 · відхилено 0**

- 1 — прийнято: зразок для екрана «у роботі» — кінцевий стан примірки
- 2, 3 — прийнято; чекає «так»
