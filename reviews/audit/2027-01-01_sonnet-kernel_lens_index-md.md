<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2027-01-01 · Sonnet kernel_Lens_INDEX.md -->

**(a) Findings**

| № | `file:line` | quote | defect | evidence | conf. | action |
|---|---|---|---|---|---|---|
| 1 | `kernel/Lens_INDEX.md:178` | `пакет «рідний на дотик»` | The package sits in the «Донор-модулі» table but breaks that table's rules. Entry needs «споживачів ≥2», and the package has no consumer yet. §8 says `kernel/modules/` has no subfolders, holds `Lens_module_*.md` with a topic number in the name, and splits only at >6 modules. An agent following §8 would treat `native/` as misfiled, or count it toward that trigger. | Index `:172-173`, `:352`, `:380`, `:386`, `:397-401`. `kernel/Lens_NATIVE-1_brief.md:12` and `:86`: first product Світло УЗ is still a future step (as of 31.12; product repo not checked). | high | **move** the row to its own «Пакети» block and add the §8 exception (text A). The exception is a new canon rule, so the human confirms it. |
| 2 | `kernel/Lens_INDEX.md:178` | `` `native.js` — тема, поворот, виділення `` | The split between the two files is wrong. The selection ban is in CSS; JS only blocks the context menu. The zoom lock and the installed-mode detector, which turns on all the bans, are in JS but omitted. Someone taking only `native.css` for zoom or selection gets no ban. The row also says only «нову PWA», and has no read trigger for `NATIVE.md`. The brief row `:147` that carries a trigger is removed when the item closes (`:170`). | `native.css:3` «Без native.js заборони не вмикаються», `:50`, `:56-63`; `native.js:13`, `:89-91`, `:119-131`; `NATIVE.md:4` covers new and existing apps. | high | **rewrite** (text B) |
| 3 | `kernel/Lens_INDEX.md:178` | `(`NATIVE-1`, версія 0.1.1)` | A version number is copied into the index, against the index's own rule. It goes stale at the next package bump. | Index `:89` «Версія — лише в шапці файла, сюди не копіюється (gov `12.20`)», also `:200`; `kernel/wsd/Lens_governance_protocol.md:540-545`. | medium | **remove** «, версія 0.1.1» (already done in text B) |

Text A, placed after the donor-module table, with the `native` row (text B) moved into it:
```
**Пакети** — набір файлів, що береться в застосунок цілком (не донор-модуль: поріг «споживачів ≥2» і назва `Lens_module_*` на нього не поширюються):

| файл | що дає |
|---|---|
```
Text A, appended to §8 `:380` (in the paragraph under that heading):
```
Виняток — пакет із кількох файлів (`kernel/modules/native/`): своя тека, імена без номера теми, у тригер розпилу не лічиться.
```
Text A, `:352`, middle cell:
```
донор-модулі коду: `Lens_module_*.md` · пакети — у своїх підтеках (`native/`)
```
Text B:
```
| `kernel/modules/native/NATIVE.md` · `kernel/modules/native/native.css` · `kernel/modules/native/native.js` | пакет «рідний на дотик» (`NATIVE-1`). **Читати `NATIVE.md`**, коли починаєш нову PWA чи підключаєш пакет до наявної. Обидва файли коду беруться разом, байт у байт: `native.css` — стилі (відгук під пальцем, виділення, відступи, правила зуму), перед стилями продукту; `native.js` — режим «з іконки» (без нього заборони не вмикаються), замок зуму, тема, видима висота, вікно повороту, запобіжник кліку-привида. Налаштування — `NATIVE.md` §4–5; суддя — `tools/claude-code/native_check.mjs`. На телефоні ще не перевірено |
```

**(b) External claims**

| claim | `file:line` | source | verdict |
|---|---|---|---|
| none in the scoped lines (all are repo facts) | — | no web search run | — |

**(c) What the checks will miss**

| № | check | defect | why it passes | case to catch it | conf. (by reading) |
|---|---|---|---|---|---|
| 1 | G8, `kernel/Lens_validate.py:388,399` | `:178` can point to a renamed or deleted `native.css` or `native_check.mjs`. | Both regexes match only `md`, `py` and `js`. | Rename `kernel/modules/native/native.css`, run `python3 kernel/Lens_validate.py --gov .`, and expect G8 to name it. | high |
| 2 | no check reads the version literal in `:178` | The package header moves to 0.1.2 and the index still says 0.1.1. | I found no comparison between the index and the header. | Bump the header in `native.css` and run `--gov`. | medium |

**(d) Better solutions**

| what | why better | cost | example |
|---|---|---|---|
| Let the kernel G3 accept masks, and write `tools/claude-code/hooks/journal/HOOK_JOURNAL_*.md` once at `:116`. | The line stops growing every month, and `journal_rotate.index_name` (`:53-59`), which edits the index by machine, can go. | About 10 lines in `Lens_validate.py` plus selftest changes in both tools. | The product G3 already does this: `kernel/Lens_validate.py:1347`. |
| Add `css` and `mjs` to both G8 regexes. | Closes (c)1 for every canon path, not only this row. | Two regex edits; a run may surface old broken links. | `kernel/Lens_validate.py:388,399` |

**(e) Not checked, rejected candidates, assumptions**

- Not checked: no gate, selftest or judge was run. The (c) cases are from reading the code.
- Not checked: whether Світло УЗ already uses the package. That repo was not read.
- Not checked: one Bash read of the native files was denied by the permission mode. I read them with Read instead.
- Rejected, `:116`: listing the 2027-01 journal is correct. The file exists, and `journal_rotate.py:53-59` adds it to this line.
- Rejected, `:129`: removing the `XMODEL-1` and `EXAM-2` rows follows `:170`. Both briefs are archived and listed in `Lens_ARCHIVE_INDEX.md:288,290`. The `doc_drift_verdicts.md` file exists.
- Rejected, `:139-147`: six brief files match six rows, and `:130-137` stay under «Методи роботи».
- Rejected, `:142-143` and `:145-146`: bare names instead of root paths. The rows only moved, and `:368` allows unique bare names.
- Rejected, `:139`: live briefs under «§3 Вічне». The rows were already under §3 before the move.
- Rejected, `:178`: no routing row for the package in the core `CLAUDE.md`. It is already a planned step (brief `:86`, step 4).
- Audit journal: a search of `kernel/Lens_AUDIT.md` for `NATIVE`, «Живі брифи» and «Донор-модул» found nothing deliberately kept.
- This audit did not run your code or prompts, so it has not measured what any change does on your project. Test each change before you rely on it.
- .env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked.

Scope: /home/user/lens-governance/kernel/Lens_INDEX.md
(lines 116, 129, 139-148, 178 and their conflicts with the rest of the file; project root `/home/user/lens-governance`)
Target model: claude-sonnet-5-6

## Вироки агента (01.01.2027, Світло УЗ S32)

**✓ прийнято 3 · відхилено 0**

- 1, 2, 3 — прийнято: окремий блок «Пакети», рядок `native/` без номера версії; чекає «так»
