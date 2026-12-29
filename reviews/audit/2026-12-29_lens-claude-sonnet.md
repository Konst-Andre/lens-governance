<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · medium · 2026-12-29 · lens-governance:CLAUDE.md -->

**(a) Findings**

| # | file:line | quote | problem (scenario) | proof | confidence | action |
|---|---|---|---|---|---|---|
| 1 | `CLAUDE.md:34` | «код — `--kind text --name <ім'я>` і мітки» | A whole text file with no embedded base64 has no stated path. This covers a copied `xray.js` (line 21 → `SHOTS.md` §7) and an `.md` «документ». The row's default `add` returns ✗ «нема що порівнювати вшитого». `--kind text` needs marker lines added to the copy, and the row does not say this applies to whole files too, against «рідним файлом, байт у байт». | `tools/claude-code/asset_same.py:61-62`, `:106-108`, `:116-118` | high (code reading, not run) | rewrite that clause: `код і текстовий файл без вшитого (.js · .css · .md), і цілий файл теж, — --kind text --name <ім'я> і пара міток у копії (між ними — без змін)` |
| 2 | `CLAUDE.md:34` | «Змінити розмір, формат чи тло — лише зі слова Konst» | Dead end for code. Konst allows adapting a CSS or shader snippet the row lists. `add --kind text` gives ✗ «код інший», and `--derived --word` gives «✗ --derived — лише для bytes». Only `--made` remains, which records "no source", and that is false. | `asset_same.py:197-199`, `:184-186` | high (code reading) | flag (tool change, see (г) 2). Until then, append to the row: `Змінений код прилад поки не записує — скажи це Konst, не пиши --made.` |
| 3 | `CLAUDE.md:34` | «у файлі є й своє вшите — `--name`» | `--name` without markers in the file finds no fragment, so `add` returns ✗ «нема що порівнювати». The clause mentions no markers. | `asset_same.py:60`, `:73`, `:118` | medium | rewrite: `у файлі є й своє вшите — --name <ім'я> і мітки` |
| 4 | `CLAUDE.md:42` | «без лупи — лише замет · сніг · зорі · відблиск» | «замет» with `style: hill` also needs `deco`. An agent sets it without a lens and `pwa_icon.py` exits with «шар «drift» рахується від лупи». | `tools/claude-code/pwa_icon.py:329-330`; `season.js:282` («hill — горб під ручкою») | high | rewrite: `без лупи — лише замет (крім style: hill) · сніг · зорі · відблиск` |

Lines 21 and 24: no findings.

**(b) External claims**

| claim | file:line | source | verdict |
|---|---|---|---|
| none in lines 21, 24, 34, 42 (all refer to repo files or tools) | — | — | no search needed |

**(c) What the check will miss**

| # | check | flaw | why it passes | catching case | confidence |
|---|---|---|---|---|---|
| 1 | `asset_same.py:61`, `:116-120` (default `add`, `check`) | A JS, CSS or HTML file with any embedded base64 has only the base64 compared. The code around it can be changed and the result still reads ✓ «байт у байт». | `parts()` returns `atoms(b)` for text files. The text outside is never compared. | Source `a.css` holds a base64 font and `opacity:.7`. The copy has `opacity:.2`. `add a.css --from Src:a.css` should give ✗; by the code it gives ✓ 1 з 1. | high |
| 2 | `asset_same.py:215` (commit guard), against row 34 «і в примірку `shots/`» | A resized or recompressed image file in `shots/` with no `add` is silent. | Media under `shots/` returns `None`. `check` judges only listed rows. The selftest at `:324` expects this silence for screenshots. | A 90×90 copy of a 112×112 brand mark saved as `docs/shots/x/m.webp`: `staged()` returns nothing. | high |
| 3 | `asset_same.py:217-220` | A CSS, motion or shader snippet or a whole `.js` file copied without `add` is never flagged. | For text files the guard looks only for new base64. | Paste 40 lines of another product's CSS and commit: no п. 21 line. | high |

**(d) Better solutions**

| what | why better | cost | example |
|---|---|---|---|
| A whole-file mode in `asset_same.py` (e.g. `--kind file`, comparing all bytes), named in row 34 and made the default for text files without `--name` when there is no embedded base64 | Closes (a) 1 without editing the copy, and gives a strict route for (c) 1 | A few lines plus selftest cases | `parts()` already compares `.svg` whole (`asset_same.py:61-62`) |
| Allow `--derived --word` for `--kind text`, storing the fragment hash | Closes (a) 2 and keeps the real source on record | Small branch in `add` and `judge`, plus a selftest | `asset_same.py:197-200` does this for `bytes` |

**(e) Not checked, refuted candidates, assumptions**

- Nothing was executed. One shell read was denied by the permission mode, so I used Read and Grep. To confirm (a) 1–3 and (c) 1–3, run the listed cases in a temporary repo pair, as `selftest` does.
- Refuted, line 21 against `ui-review-gate.sh:267` «без рентгена, бо …»: that exception is about not connecting Рентген, not about writing your own counter.
- Refuted, line 21 capabilities: pauses, touches and QR are all in `xray.js:7-8`. The stagebench manifest (`:281`) and `SHOTS.md` §7 agree.
- Refuted, line 24: the wording matches `Lens_verdict_protocol.md:578-589`. Grep found no copy in `PROFILE.md`.
- Refuted, line 34 omits «стиснення», which the tool header lists: «байт у байт» already covers it.
- Refuted, line 34 omits `--made`: the commit guard's own message names it (`asset_same.py:228`).
- Refuted, `add` accepts a subset of the source's embedded files (`:119`): taking one mark out of many is legitimate.
- Refuted, line 42 «`deco` — об'єкт `cx · cy · r`»: matches `pwa_icon.py:233-239`.
- Audit log: the 24.12 entries show nothing deliberately left that covers these findings. Long lines elsewhere in the log were not read in full.

Scope: /home/user/lens-governance/CLAUDE.md
Target model: claude-sonnet-5-6 (assumed: the current Claude Code agent)

## Вироки агента (29.12.2026, кожна звірена з кодом)

| № | вирок | що зроблено |
|---|---|---|
| a1, c1 | прийнято — справжня дірка | `asset_same.py`: текстовий файл без вшитого звіряється цілком; з вшитим — рядок каже «решту тексту не звірено» |
| a3, a4 | прийнято | рядки «беру готове» і «сезонна іконка» |
| a2 | відхилено | змінений код — уже наш код; випадку, де це завадило, нема |
| c2, c3 | відхилено | власні знімки `shots/` теж без запису, а чужий CSS від свого машина не відрізнить — судить агент за рядком 34 |
