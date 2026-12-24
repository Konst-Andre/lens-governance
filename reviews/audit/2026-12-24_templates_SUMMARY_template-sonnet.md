<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
**Audit: `tools/claude-code/templates/SUMMARY_template.md`, lines 14, 16, 37–38, 40–41.** Behaviour was traced by reading code; nothing was executed. No files were changed.

### (a) Findings

| № | file:line | quote | what's wrong (scenario) | evidence | confidence | action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/templates/SUMMARY_template.md:37` | «**Стартове — лише вказівник (≤ 3 рядки); усе «далі» — у §0**» | A correct pointer never changes, but check (13б) still requires the start message to keep up with §0. Summary is born with the pointer, then 3 commits change §0 (line 5 says every commit does): ✗ «стартове старше за §0 на 3». It is silenced only by writing «стартове: без змін» in commit messages. | `tools/claude-code/handoff_check.py:161-170`; fixtures at `:1298-1299` use a pointer (default `st` at `:1285`) and expect ⚠/✗ | high (behaviour); removal is a decision | flag: skip (13б) when the start message passes (13г); give fixtures 1298–1302 a non-pointer start message |
| 2 | `…/SUMMARY_template.md:37` | «(13г) ⚠ на зріз §0: id черги» | (13а) demands what (13г) forbids. §0 has «**0.1 · AE-W — ЗАРАЗ:**»: a pointer without the id gets ✗ (13), and with the id gets ⚠ (13г). Line 12's literal shape has no `:**` after the marker, so it escapes; the form in the check's own fixtures does not. (13в) is also left over, since (13г) already flags «Перший крок». | `handoff_check.py:138-142` vs `:152-157`; fixture `:1297` «Старт: AE-W крок 2» | high | flag: remove (13а) and (13в), or apply them only to non-pointer start messages; update fixtures 1294–1297 |
| 3 | `…/SUMMARY_template.md:40` | «<Продукт>, Claude Code. Мова — українська. Старт — CLAUDE.md «Старт сесії»» | No line of the block matches `^старт…:`. The agent posts this start message without the word «переїжджаємо»: the Stop hook does not see a handoff, so the REV-2 gate is skipped. Selftests stay green because their fixtures use «Старт: …». The old template also had «Старт —», so this is not a regression. | `tools/claude-code/hooks/handoff-remind.sh:280`, `:24`; `tools/claude-code/hooks/signs.py:25`; fixture `handoff-remind.sh:111` | high | rewrite lines 40–41 (below) |
| 4 | `…/SUMMARY_template.md:41` | «живе самері §0 (`sessions/<це самері>.md`)» | Product repos keep summaries in `docs/summary/`, and this template is their structure too. Kernel summaries sit in `sessions/Lens_gov/`. Filling only the placeholder gives a dead path. | `tools/claude-code/templates/CLAUDE_template.md:38`; `handoff_check.py:55` | high | rewrite (below) |
| 5 | `…/SUMMARY_template.md:37` | «Стартове — лише вказівник (≤ 3 рядки)» | A consumer kept the old numbers. `lint` allows up to 8 lines and calls the template 4 lines; it is now 2, with a limit of 3. A 9-line start message is told «шаблон 4». | `tools/claude-code/start_facts.py:79`, `:334-335` | high | flag: drop the length check from `lint`, since (13г) owns it, or set the limit to 3 and fix the text |
| 6 | `…/SUMMARY_template.md:14` | «Нове відкрите — спершу рядок у черзі, потім посилання тут. **Пункт без `id`** (підпункт, слово з чату)» | Two rules fire on a new item from chat. One says create a queue row first; the other allows an item with no `id`. The result is two different outputs. | `tools/claude-code/PROFILE.md:77` «(нове — спершу рядком у черзі)» | medium | rewrite: «**Пункт без `id`** (лише підпункт або разова дія зі слова з чату, якій рядок черги не потрібен) — дія, яку агент без чату зробить сам: …» (rest unchanged) |

Replacement for lines 40–41 (fixes 3 and 4; 3 lines, so within the limit):

```text
<Продукт>, Claude Code. Мова — українська.
Старт: CLAUDE.md «Старт сесії» (перший хід дає машина — рядки «СТАН РЕПО НА СТАРТІ»).
Що далі й у якому порядку — живе самері §0 (`<шлях цього самері>`).
```

### (b) External claims

| claim | file:line | source + date | verdict |
|---|---|---|---|
| None: the lines in scope make no claims about outside platforms, APIs or models | — | — | no search run |

### (c) What the checks will miss

| check | defect | why it passes | case that would catch it |
|---|---|---|---|
| `handoff_check.py:150-160` (13г) | A §0 slice paraphrased into 3 long lines | No queue id, no «далі:», and an ISO date does not match the `DD.MM` pattern | «Наступне: полагодити панель, тоді деплой. Рішення 2026-12-20.» → ⚠ |
| `handoff_check.py:50-52` `starter()` | The wrong block is judged | It takes the first ```` ```text ```` block in the file; §0–§5 come before §6 | A text block in §5 plus a bloated one in §6 → ⚠ |
| `handoff_check.py:441` path check, `PATH_RE` at `:26` | Unfilled `sessions/<це самері>.md` | The pattern rejects a path followed by `<` | A start message containing `<` → ✗ |
| `handoff_exam.py:256` (line 16: «наступний раунд сесії бачить його») | The 13th and later repeats push older ones out of the next round's input | `ks[-12:]`; the selftest at `:936` has one record | 13 records → the first is still present, or a note says it was cut |
| `handoff_check.py:200-202` (17) | Items after a blank or wrapped line are not checked | Collection stops at the first line not starting with `- ` | Two items separated by a blank line, the second anchor dead → ⚠ |
| Line 14: item without `id` | «панель 100 мс» with no what, where or how to check | I found no machine check for this rule | `**0.3 · панель 100 мс**` → ⚠ |

### (d) Better solutions

| what | why better than now | cost | source / example |
|---|---|---|---|
| At handoff, print the `kept.jsonl` entries as ready «Свідомо лишено» rows for the new summary | The journal dies with `/tmp`, while a new summary has room under the 25 KB cap | One small function and a selftest case | `handoff_exam.py:364-366`, `:370-372` |
| Replace the (13г) blacklist with a positive shape check: at most 3 lines, a «Старт:» line, an existing summary path | Closes the paraphrase, placeholder and Stop-hook gaps in one place | Small change to (13г) and its fixtures | `handoff_check.py:150-160` |

### (e) Not checked, refuted candidates, assumptions

- **Not executed:** the permission mode denied my test script, so findings 1–3 rest on reading the code and its fixtures.
- **Commit text:** reading the full messages of `be1815c3` and `0c741fcb` was denied; I saw the diff, and the subject lines.
- **Product repos:** I did not check how their real summaries format §0, so I don't know how often finding 2 occurs.
- **Audit journal:** a search of `kernel/Lens_AUDIT.md` for START-2, (13г), (13б) and «уточнити» found no decision to keep any of this.
- **Refuted:** dropping «Правила — CLAUDE.md» and «виконує агент першим комітом» loses nothing (`CLAUDE_template.md:11`, `hooks/lens-hooks.sh:300`).
- **Refuted:** dropping «База:» loses nothing, since line 12 and §4 carry it.
- **Refuted:** line 16's journal and next-round claims match `handoff_exam.py:735-737`, `:244`, `:251-256`; the 25 KB figure matches `doc_health.py:10`.
- **Not raised:** «пункт не блокується» (line 14) can be read two ways, but the «розплутати до роботи» clause before it settles the action.
- **Not raised:** line 37's summary of (13г) omits «перший крок / перше», which is incomplete but not wrong.

Scope: /home/user/lens-governance/tools/claude-code/templates/SUMMARY_template.md
Target model: Claude Code session agents on current Claude 5 models (assumed; the file names none)