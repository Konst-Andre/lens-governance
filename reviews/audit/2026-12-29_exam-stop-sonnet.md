<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів · audit · claude-sonnet-5-6 · high · 2026-12-29 · tools/claude-code/exam_stop.py -->

**(а) Findings.** File: `tools/claude-code/exam_stop.py` (`F` below). Nothing was executed; every "got" is predicted from the code. To reproduce, import `es` from `tools/claude-code` and print the expression. "Brief fixture" means a temporary repo file. Rows are in order of severity.

| № | file:line | quote | what is wrong · repro (expected → got) | evidence | conf. | action |
|---|---|---|---|---|---|---|
| 1 | `F:99` | `nx \|= next_ids(` | Next ids are merged across repos, so the "none found, every brief stops" fallback is lost for a product when the kernel yields any id. Case: product §0 is `**0.1 · \`EMPTY-1\`**`, kernel §0 is `1. ✅ \`REV-7\``. `es.judge` on `docs/EMPTY-1_brief.md` §0 → stop expected, got minor. | `F:99`, `F:64`; the live kernel summary `sessions/Lens_gov/Lens_governance_session_summary_SYN1_0912.md:11` yields `REV-7` | high | rewrite: keep next ids per repo and pass the finding's repo set; an empty set means all of that repo's briefs stop |
| 2 | `F:41` | `if head or re.match(r'\s*1[.)]\s', l):` | A closed `1. ✅` item is taken as "next", and the loop stops at `2.`, so the real next item is lost. `es.next_ids('## §0 x\n1. ✅ \`REV-7\` закрито\n2. \`EMPTY-1\` далі\n')` → `{'EMPTY-1'}` expected, got `{'REV-7'}`. Then `EMPTY-1` §0 and open steps are minor. | `F:41-44`; real line `…SYN1_0912.md:11` "1. ✅ 09.12 К1" | high | rewrite: skip lines containing `✅`/`☑`; take the first open item |
| 3 | `F:121` | `\+(\d+)', l).group(1)), ''))` | A hunk is judged only by its first new line (section and row). Brief fixture: `## §5 Кроки`, row 1 `☑`, row 2 `☐`. Edit both rows in one commit, then `es.small([r],{r:h0},{r:h1},{},{'EMPTY-1'})` → "незакритий крок" expected, got `''`. The delta exam is then allowed. A hunk crossing a `##` heading fails the same way. | `F:121`, `F:133`, `F:66` | high | rewrite: judge every changed line, stop if any stops |
| 4 | `F:121` | `out.append((new or old, int(` | For a pure deletion the `+N` is the line *before* the removed text. Same fixture: delete open row 2 → stop expected, got `''`, because row 1 has `☑`. Deleting the first lines of a stop section is likewise judged by the previous section. | `F:121`, `F:133` | high | rewrite: judge deleted lines against the old revision `h0` |
| 5 | `F:84` | `if s or OLD.search(path): return s, where` | Only the one address the agent puts in the verdict is classified; addresses inside the block-6 item are ignored. So the agent chooses the class, against `F:2` "не агент". `es.judge("reviews/x.md",1,["old"],"порядок · \`docs/CHERGA.md:1\` ⟂ \`reviews/x.md:1\`")` → stop expected, got `(False,'архів чи рецензія')`. Item words are skipped too. | `tools/claude-code/handoff_exam.py:775` passes `items[n]['ref']` only; block-6 format at `:910` has two addresses | high | rewrite: classify the ref and every address in `item`; stop if any stops; return early for OLD only when all are OLD |
| 6 | `F:18` | `OLD = re.compile(r'(^\|/)(archive\|reviews)/')` | Any directory named `reviews` or `archive` counts as history, including product code and UI. `es.judge("site/src/reviews/page.mjs",1,["<h1>Відгуки</h1>"])` → stop expected (code, visible to people), got minor. Words are not checked either. | `F:56`, `F:84`; contract `F:7` "код" stops | high | rewrite: limit to root `archive/`, `reviews/`, `docs/archive/`, and `.md` only |
| 7 | `F:57` | `if live and path == live:` | A journal-brief (`--journal`) is treated only as a summary, so its open steps are minor. `es.place("docs/EMPTY-1_brief.md",3,["# b","## §5 Кроки","\| 2 \| b \| ☐ \|"],"docs/EMPTY-1_brief.md",{"EMPTY-1"})` → stop expected, got `(False,'самері, …')`. | `F:57-59` precede `F:62`; `handoff_exam.py:198-206` returns the brief as the summary | high | rewrite: when `live` matches `BRIEF`, fall through to the brief rules for non-§0 sections |
| 8 | `F:66` | `not re.search(r'☑\|✅', row)` | A `✅` anywhere in a row closes the step. `es.place("kernel/Lens_MOTION-1_brief.md",2,["## §5 Кроки","\| 5 \| x \| y \| ☐ (інвентар ✅) \|"],"",{"MOTION-1"})` → stop expected, got minor. | real row `kernel/Lens_MOTION-1_brief.md:77` "☐ (інвентар каталогу ✅ S104)" | high | rewrite: read the last cell; open if it starts with `☐` |
| 9 | `F:65` | `re.match(r'## §0\b', h)` | A brief headed `## 0. Коротко` or `## Коротко` has no recognised §0. `es.place("docs/EMPTY-1_brief.md",2,["## 0. Коротко","- стан"],"",{"EMPTY-1"})` → stop expected, got minor. The live summary check at `F:58` has the same limit. | `tools/claude-code/handoff_check.py:36` accepts these forms (`KOROTKO`) | high | rewrite: use `hc.KOROTKO` or an equivalent pattern |
| 10 | `F:26` | `('порядок робіт', r'\bпоряд(?:ок\|ку\|ком)\b\|` | Order and decision words are missing. `es.sensitive("Konst: замороження скасовано")` → non-empty expected, got `''`, so in `docs/DECISIONS.md` it is minor. | `handoff_exam.py:801-805` already treats `скасов\|відклад\|заморож\|«так\|Konst` as decisions | high | add the `DECISION` terms to `WORDS` |
| 11 | `F:29` | `('прод', r'\bпрод(?:і\|у\|а\|ом)?\b\|\bвиклад(?:к\|ат\|ен)\|` | Common synonyms are missing. `es.sensitive("деплой у production лише після «так»")` → `прод` or `дозвіл` expected, got `''`. `API-ключ`, `credentials` and `продакшн` are also missed. | `F:26-31` | high | add: `деплой\|продакш\|production\|\bключ\|credential\|«так»` |
| 12 | `F:32` | `\bлюдин\w+ (?:бач\|чита\|діста)` | Only one word order matches. `es.sensitive("те, що бачить людина")`, `("людина не бачить помилки")` and `("людина побачить")` all give `''`; expected `бачить людина`. | `F:32`; contract `F:7` | high | rewrite: allow both orders, `по?бач`, and an optional `не` |
| 13 | `F:32` | `\bнапис\|` | False alarm on ordinary history. `es.sensitive("тест написано")` → `''` expected, got `бачить людина`, so a full exam is forced. | `F:32`, `F:86` | high | rewrite: `\bнапис(?:\|у\|ом\|и\|ів)\b` |
| 14 | `F:17` | `ID = r'[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d+(?:\.\d+)?'` | Ids without digits (`AE-NAVANT`) are not ids here. Their brief's §6 is "unknown" and stops (`es.place("docs/AE-NAVANT_brief.md",2,["## §6 Ризики","x"],"",{"EMPTY-1"})` → minor expected). `next_ids` also drops them. | `tools/claude-code/templates/BRIEF_template.md:16` recommends such names; `handoff_check.py:139` `ID_RE` accepts them | high | rewrite: reuse `hc.ID_RE` |
| 15 | `F:41` | `re.match(r'\s*1[.)]\s', l)` | The template's §0 format `**0.1 · \`<id>\`**` is not parsed. `es.next_ids('## §0 ВІДКРИТЕ\n**0.1 · \`EMPTY-1\` — x**\n')` → `{'EMPTY-1'}` expected, got empty. Every old brief's §0 and open step then stops. | `tools/claude-code/templates/SUMMARY_template.md:11-13` | high | add the `**0.N ·` form, skipping the `0.0` memory test |
| 16 | `F:116` | `for l in d.stdout.split('\n'):` | Mode-only changes and added or removed empty files have no `@@`, so they are invisible. Run `chmod -x` on a hook or `CLAUDE.md`, commit, call `es.small` → a stop expected, got `''`. | `F:117-122` only append on `@@` or `Binary files` | high | add: compare `git diff --name-status` or `--raw` with the parsed paths; an unparsed path stops |
| 17 | `F:98` | `f = summ(r)` | The live summary is picked from the working tree, not the mark commit (docstring `F:95`). Exam at `h0` with summary s1, then commit s2, then `verdict` on s1 §0 → stop expected, got "старе самері". | `F:98-99`; `handoff_exam.py:748` allows verdict after new commits | medium | rewrite: pick the live summary from `heads[r]` |
| 18 | `F:91` | `return p.stdout.split('\n') if p.returncode == 0 else []` | A mistyped path or line in manual `place` is silently classified. `python3 tools/claude-code/exam_stop.py place lens-governance:docs/DECISIONS.md:999` → error or stop expected, got "дрібне — довідка чи історія". | `F:85`, `F:105-108` | high | rewrite: a missing file or line out of range stops with its reason |

**(б) External claims.** All pages fetched 2026-12-29.

| claim | file:line | source + date | verdict |
|---|---|---|---|
| Blocking count not decreasing between rounds goes to a human | `F:9` | [contrastsecurity](https://www.contrastsecurity.com/security-influencers/when-ai-reviewers-cannot-agree), 2026-07-20 | correct |
| Minor findings are recorded and do not reopen review | `F:9-10` | [freedom251](https://freedom251.com/how-to-stop-ai-code-review-from-inventing-a-new-error-every-pass/), 2026-10-20 | correct for Low severity; Medium depends on project policy |
| Re-review after a clean report found blocking findings 6 times | `F:10-11` | [arXiv 2611.05094 §5.3](https://arxiv.org/html/2611.05094) | correct; it was 6 of 30, and the artefact had changed between reviews |

**(в) What the check would miss.** "Stays green" is judged by reading; the agent still has to run it.

| № | check | flaw that survives | why it passes | case that catches it | conf. |
|---|---|---|---|---|---|
| 1 | `F:145`, `F:152` | Delete the `QUEUE` and `ENTRY` rules (`F:60`) | Unknown places also return "stop", and only the boolean is asserted | Assert `where == 'черга'` or `'вхід і дозволи'`; also `.claude/x/README.md` must stop | high |
| 2 | `F:146-155` | Delete the `дозвіл`, `прод` or `видалення` entries from `WORDS` | No positive test uses them; the `проді` test is on an archive path | One positive case per category in `docs/DECISIONS.md` | high |
| 3 | `F:149` | Remove `✅` from `F:66` | The fixture closes rows only with `☑` | A row closed with `✅` | high |
| 4 | `F:138-158` | Any break in `hunks` or `small` | Not called by this selftest; the delta queue case (`handoff_exam.py:1442`) is judged by path, so dropping `text` at `F:133` stays green | Temporary repo: multi-line hunk, deletion, mode change, sensitive word in a calm file | high |
| 5 | `F:143` | `ctx` uses only one repo's ids, or mixes them as now | `ctx` and `by_ref` are never called | Two repos, as in (а) №1 | high |
| 6 | `F:139`, `F:143` | Both `next_ids` flaws, (а) №2 and №15 | The fixture has an open `1.` item and a "НАСТУПНИЙ КРОК" line | A `1. ✅` fixture and a `0.1 ·` fixture | high |

**(г) Better solutions**

| what | why better | cost | example |
|---|---|---|---|
| Judge every changed line, old and new side | Closes (а) №3 and №4 | about 15 lines | `journal_only` already walks each line of a hunk, `handoff_exam.py:844-857` |
| Classify every address in the item; strictest wins | Class no longer depends on which proof the agent picked | about 10 lines, reusing `_ref_git` | two-address item format, `handoff_exam.py:910` |
| Selftest asserts `(stop, where)`, not only `stop` | The "unknown stops" default can no longer hide a deleted rule | edits to existing cases | `place` already returns `where`, `F:54` |

**(ґ) Not verified, and rejected candidates**

- Nothing was run, including `selftest`: a compound Bash command containing it was denied, and I did not retry. The agent should run the (а) repros.
- `F:24`: `sessions/` and `shots/` are minor although `F:8` does not list them. Not reported: I found no file there that should stop. Check the contents of the products' `shots/` folders.
- `F:24`: case-insensitive `README` and `INDEX` could cover a user-visible `index.md`. Not reported: no such product file was available to me.
- `F:50`: a `## ` line inside a code fence would be read as a heading. Not reported: I found no real case in a stop section.
- `F:66`: an open step written as a list or prose under "Кроки" is minor. Rejected: the briefs and template seen use tables.
- `F:66`: a table header row under "Кроки" counts as an open step. Rejected: it only errs towards stopping and is unlikely to be cited.
- `F:75`, `F:81`: a leftover `STOP_INJECT` variable would silence checks. Rejected: these are deliberate test hooks, and I found no production setter in `tools/`.
- `F:120`: binary paths keep the `b/` prefix. Rejected: they still stop, except under `archive/` or `reviews/`, which (а) №6 covers.
- `F:12`: the header omits `exam_auto.py` as an importer. Not a code defect.
- `kernel/Lens_AUDIT.md`: a search for `exam_stop`, `WORDS` and `EXAM-3` hit three long lines that were not shown, so I have not checked whether any finding was deliberately left. The agent should read `:55`, `:146` and `:172`.

Scope: /home/user/lens-governance/tools/claude-code/exam_stop.py
Target model: claude-sonnet-5-6 (code audit; the file is executed code, not model instructions)

## ВИРОКИ

Агент, 29.12.2026, Світло УЗ S19. Перевірено запуском: selftest 13 → 30, зуби `STOP_INJECT=minor · words · unknown · oneline` червоніють.

| № | вирок | чому |
|---|---|---|
| 1–9, 11–18 | ✓ | виправлено, кожна — зі своїм тестом |
| 10 | ✓ частково | «скасовано», «відклав», «заморожено» — взято (форми «відклав», «відкласти» — лише після Haiku, `reviews/audit/2026-12-29_exam-3-haiku.md`); саме «Konst» — ні: воно в кожному записі рішень, і дрібного не лишилося б |
| 6 | ✓ з уточненням | архів — лише від кореня; розширення не обмежено: у кореневому `archive/` і картинки — історія |
| тести 1–6 | ✓ | правила перевіряються і за назвою місця, не лише «зупиняє»; порівняння комітів — на тимчасовому репо |

Свідомо строгіше, ніж було: порядок репо прочитати не вдалося → кожен його бриф зупиняє (№1); закрив відкритий крок → судиться і старий рядок (№4). Помилка тут коштує ще одного іспиту, а не збитого агента.
