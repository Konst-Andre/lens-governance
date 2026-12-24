<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
The checks are done (code and git traced, `showModal()` confirmed against MDN), so here is the report.

### (a) Findings (file: `tools/claude-code/VOICE.md`)

| № | file:line | quote | what is wrong (scenario) | evidence | conf. | action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/VOICE.md:29` | «стан, без якого екран не зрозуміти, — одним реченням» | Contradicts :11 «Два речення — для порад, станів і «i»». An on-screen failure state gets two different limits. Rows :40 and :45 use two sentences. Row :45 also does not say whether it is a toast or an on-place line. | :11, :40, :45 | high | rewrite the sentence: «На місці лишається тільки помилка поля форми (одне речення) й стан, без якого екран не зрозуміти (до двох речень, §1 п. 3).» If Konst meant one sentence for states, change :11 and :45 instead. |
| 2 | `tools/claude-code/VOICE.md:62` | «жаргон уже ловить `text_noise.mjs`, стрілки й «·» — ні» | Overclaim. A draft with «прев'ю», «статус», «чернетка», «сервер» or «канал» (named in :25 and :29) passes with 0, and the agent trusts it. | `tools/claude-code/text_noise.mjs:23-24`: none of these is in `MACH` (only some words, e.g. воркер, заглушка, рендер). Same overclaim in `kernel/Lens_governance_CHERGA.md:50` «лексичний сторож п. 3 зроблено». | high | rewrite: «лексичний сторож: `text_noise.mjs` ловить лише частину слів машини (воркер, заглушка, рендер…) і коди помилок; «прев'ю», «статус», «чернетка», «сервер», «канал», стрілки й «·» — ні;» |
| 3 | `tools/claude-code/VOICE.md:16` | «переписуй до «технічний шум: 0» і цей рядок покажи у відповіді» | Dead end. `--text` judges everything as one dialog window, so more than 30 words is «стіна слів». An «i» section, which :22 allows, or several separate labels passed together cannot reach 0. There is also no exit if the tool does not run. | `text_noise.mjs:107` (`win: 0, dlg: true`), `:46`. Traced, not run. | high | rewrite from «→»: «→ кожен окремий напис — окремим викликом; переписуй до «технічний шум: 0» і цей рядок покажи у відповіді. Текст розділу «i» прилад міряє як вікно: «стіну слів» на ньому можна лишити, сказавши чому. Прилад не запустився — так і напиши, рядка «0» не пиши.» |
| 4 | `tools/claude-code/VOICE.md:58` | «`node tools/claude-code/text_noise.mjs --src <файл.mjs\|html>…`» | The reader works in a product repo (:3), where this relative path does not point to the core script. :16 uses `<ядро>/`. | :3, :16; the script is in the core repo. Same relative path in the gate message, `tools/claude-code/hooks/ui-review-gate.sh:300`. | high | rewrite: `node <ядро>/tools/claude-code/text_noise.mjs --src <файл.mjs\|html>…`; fix the gate message too |
| 5 | `tools/claude-code/VOICE.md:57` | «Terra сама знайшла цей файл, прогнала чернетку до правки (5 знахідок) і після (0)» | Reads as the opposite of :16 «Terra прочитала, приладу не запустила», with the same date. :57 is the earlier run; a later run failed, and that failure produced the §1 step. | git: `6c33c19c` (12:32) added :57; `ace7f23d` (14:24) added :16. | high | remove :57 (the current lesson is in :16; history is in git) |
| 6 | `tools/claude-code/VOICE.md:45` | «Скопіюй адресу, відкрий Safari і встав її вгорі.» | The approved «стало» uses «ти»; :20 allows only «ви» or neutral. An agent copying the row in another product gets the wrong address form. Row :44 is the same product. | :20; `tools/claude-code/hooks/ui-review-gate.sh:43` also requires «ви» | medium | rewrite the row label: «стан збою (QR — продукт звертається на «ти»)» |
| 7 | `tools/claude-code/VOICE.md:46` | «тост: «Не вдалося ввімкнути», під ним «Закрийте застосунок повністю й відкрийте знову.»» | The row is «невдача у вікні» and prescribes a toast. If that window is opened with `showModal()`, :29 says the toast is hidden. The row does not say which kind of window it is. | :29. The Світло УЗ code is not in this session. | low | flag: check the window; if it is not modal, label it «вікно не модальне» |
| 8 | `tools/claude-code/VOICE.md:29` | «під ним одне речення — що зробити» | No rule on how long the toast stays. It can carry the only instruction, disappear, and leave the window with nothing. | `kernel/cookbook/Lens_iOS_cookbook_4_components.md:1190` (a message with an action must not simply vanish); [ICDS toast](https://design.sis.gov.uk/components/toast), search result, 2026-12-24 | medium | add (Konst's verdict area): «Тост невдачі сам не зникає — його закриває людина.» |
| 9 | `tools/claude-code/VOICE.md:29` | «Код помилки, назва збою, «сервер», «канал» — у консоль, не людині.» | The internal-tool exception (a «Скопіювати для Claude» button with a failure snapshot, including the server response) exists only in the gate checklist. VOICE is the home of the rule. On a phone, «у консоль» leaves the agent nothing to diagnose. | `tools/claude-code/hooks/ui-review-gate.sh:44` | medium | add: «Внутрішній інструмент, що каже «скажи агенту», — поруч кнопка «Скопіювати для Claude» зі знімком збою (дія · відповідь сервера · номери · час · версія).» |

### (б) External claims

| claim | file:line | source + date | verdict |
|---|---|---|---|
| A window opened with `showModal()` covers the toast | `VOICE.md:29` | [MDN showModal](https://developer.mozilla.org/en-US/docs/Web/API/HTMLDialogElement/showModal), modified 2026-01-26: top layer, the rest of the document is inert | correct for a toast outside the dialog; a toast rendered inside the dialog is another option |
| A toast with an action should not dismiss itself | not in the file (finding 8) | [ICDS](https://design.sis.gov.uk/components/toast), search result, 2026-12-24 | supports the addition; page not fetched |

### (в) What the checks miss

All cases are traced from code, not run.

| check file:line | defect | why it passes | case that would catch it |
|---|---|---|---|
| `text_noise.mjs:28` `FAIL` | A failure paragraph over 12 words | «не завантажилось», «не відкрився», «не записалось», «не працює» are not in the list | «Не завантажилось фото, бо зв'язок із телефоном перервався під час надсилання. Спробуйте ще раз.» → expect «помилка абзацом» |
| `text_noise.mjs:23` `MACH` | «Сервер не відповів. Канал недоступний.» | Neither word is listed; 5 words is under 12 | expect «слово машини» |
| `text_noise.mjs:68,73` | A failure paragraph split into `'…' + '…'` | Each literal is judged alone | 'Пробне сповіщення не надійшло на телефон. ' + 'Закрийте застосунок повністю, відкрийте знову й увімкніть ще раз.' |
| `text_noise.mjs:21-22` `CMD` | Four or more commands in one window | «клацніть», «зніміть», «заповніть», «натискайте» do not match | four blocks with these verbs → expect «наказовий тон» |
| `hooks/ui-review-gate.sh:222,246` | Noisy new text reaches the sandbox preview | `issue` never calls the noise check, and a commit of files with an issue mark skips `done` | `issue` on HTML containing «Помилка 503» → expect ✗ |
| `hooks/ui-review-gate.sh:119` | Hidden noisy text in `shots/**` | `--src` excludes `/shots/`, although :58 says `done` checks added lines | new `shots/x/fit_a.js` with «Код: AbortError» → expect ✗ |
| `text_noise.mjs:90` selftest | A threshold change rejects an approved «стало» | New rows :44 and :45 are not in the list | add both strings |

### (г) Better solutions

| what | better than now | cost | source / example |
|---|---|---|---|
| `--text` takes a surface type (window, toast, «i») | Closes finding 3 and applies the right limit before any code exists | a few lines plus selftest | `judge()` already takes `dlg` (`text_noise.mjs:32`) |
| Selftest reads the «стало» column from `VOICE.md` §3 | New approved pairs are checked automatically | a small table parser; notes in brackets must be stripped | the hand copy at `text_noise.mjs:90` |

### (ґ) Not checked, and why

- **Linter not run:** `node` commands were denied (don't-ask mode), so its behaviour, the selftest and «0,1 с» are unverified.
- **Product repos absent:** I could not check the Світло УЗ window type or the QR screen behind :45.
- **Dropped, :14–16 copying a general layer:** grep of `PROFILE.md` and the core `CLAUDE.md` found no copy, only the route line.
- **Dropped, :44 versus the old phrase in `text_noise.mjs:84`:** it is a test fixture of a historically approved text.
- **Dropped, :54 «Сім ознак» and :55 pointer:** both match the code and the file.
- **Dropped, :29 toast length versus the 12-word limit:** the limit is stated in :58.

Scope: /home/user/lens-governance/tools/claude-code/VOICE.md (lines 14–17, 29, 44–46, 54–59, 62)
Target model: current Claude models (the session is Sonnet 5.6); the file's exam notes also name Terra and Haiku

Sources: [MDN showModal](https://developer.mozilla.org/en-US/docs/Web/API/HTMLDialogElement/showModal) · [ICDS toast](https://design.sis.gov.uk/components/toast) · [Top layer troubles](https://htmhell.dev/adventcalendar/2025/1)