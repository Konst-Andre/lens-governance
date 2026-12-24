<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
**Audit report: `tools/claude-code/skills/external-review/SKILL.md`, lines 6, 10, 13, 18–19 only.** No files were changed. No new findings on line 6.

## (a) Findings

| № | `file:line` | Quote | What is wrong (scenario) | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/skills/external-review/SKILL.md:19` | «6 — стеля» | Contradicts line 6 («межа за залишком ліміту»). There is no call ceiling. The agent gets exit 6, reads it as a call quota, and does not learn about the reset or `--konst`. | `tools/claude-code/xreview.py:39` «6 ліміт ChatGPT на межі»; `:590`; `MODELS.md:21` «лічби викликів нема» | high | rewrite (text R19) |
| 2 | `tools/claude-code/skills/external-review/SKILL.md:18` | «Sol недоступний (ліміт, нема входу чи підписки) — прилад сам питає запасного Gemini» | False for the threshold limit. With 10 % left, `run` returns 6 before the fallback exists. The agent expects a Gemini answer and gets none. Only an actual ChatGPT refusal reaches Gemini. | `xreview.py:587-590` returns 6; `backup` is defined at `:602`. `MODELS.md:41` lists «ліміт» for the fallback, `:40` says «за межею — слово Konst» | high | rewrite (R18) |
| 3 | `tools/claude-code/skills/external-review/SKILL.md:19` | «3 — нема входу й запасний не відповів: `bash tools/claude-code/codex_login.sh`» | Code 3 also means GPT is switched off and Gemini failed. The agent then asks Konst for a login code for a cancelled subscription, while the output says «пропущено». | `xreview.py:639` `backup(3, 'GPT вимкнено …')`, `:610`; selftest `:892-907` leaves the switch off and expects 3; `MODELS.md:43` «коду входу не просить» | high | rewrite (R19) |
| 4 | `tools/claude-code/skills/external-review/SKILL.md:18` | «Підписку скасовано — `MODELS.md` «Konst скасував підписку GPT».» | Reads as a current fact, but it is meant as a condition. The agent may treat Sol as off, or run `xreview.py off` and commit it for all products. | `tools/claude-code/xreview_versions.json` has no `off` key; `xreview.py:32` quotes Konst conditionally («якщо я відміню підписку») | medium | rewrite (R18) |
| 5 | `tools/claude-code/skills/external-review/SKILL.md:10` | «Модель — з `python3 tools/claude-code/xreview.py state`; ціна — ліміт ChatGPT» | With no login, `state` prints the Sol model although Gemini will answer, so the П1 line names the wrong model and price. With GPT off, `limits` prints nothing. A failed limit query also prints nothing. | `xreview.py:667-668`, `:642`, `:731`, `:699-700`; `MODELS.md:41` gives the fallback price as 0 | high | rewrite (R10) |
| 6 | `tools/claude-code/skills/external-review/SKILL.md:18` | «прилад сам питає запасного Gemini» | Line 18 adds a second reviewer, but lines 20–21 still say «лише в Sol», «Згода Sol» and «Sol №N». Gemini findings would be recorded in the brief as Sol's. | `SKILL.md:20-21`; `xreview.py:611`, `:633` (the report carries the fallback model's name) | medium | add (included in R18) |
| 7 | `tools/claude-code/skills/external-review/SKILL.md:13` | «він спершу називає, що на кадрі — так видно, що кадр дійшов» | The proof is weak. The prompt carries the file names, so a model that never received the frame can describe it from a name such as `red_button.png`. | `xreview.py:564` puts `Path(f).name` in the note; `:291` can drop the images while the note stays. Not run live | low | rewrite: replace «так видно, що кадр дійшов» with «файлам кадрів давай нейтральні назви (`1.png`): назва йде в запит, і опис можна вгадати з неї» |

**Proposed replacement text**

R10 (line 10):
```
2. **Рядок у чат до запуску (П1):** `<модель з версією> · <effort> · навіщо · ціна` — одним рядком, без питання до Konst. Спершу `python3 tools/claude-code/xreview.py state`: «вхід: ✓» — модель звідти, ціна — ліміт ChatGPT (залишок — `xreview.py limits`; порожньо — «залишок невідомий»); «GPT вимкнено» чи «вхід: ✗» — відповість запасний `gemini-4-hydrogen`, ціна 0.
```

R18 (line 18):
```
   Sol недоступний (відмова за лімітом, нема входу чи підписки) — прилад сам питає запасного Gemini: він бачить лише уривки, тож `--file` давай з потрібними рядками; у звіті, брифі й самері тоді пиши «Gemini», не «Sol». Залишок ліміту < 15 % — інше: код 6, запасного прилад не кличе. Konst скасовує підписку — дії в `MODELS.md` «Konst скасував підписку GPT».
```

R19 (line 19):
```
   Коди виходу — шапка `xreview.py` (3 — нема входу й запасний не відповів: якщо у виводі «GPT вимкнено», входу не проси — «друга думка: пропущено» в самері; інакше `bash tools/claude-code/codex_login.sh`, посилання й код — Konst у чат; 6 — залишок ліміту ChatGPT < 15 %: чекай скиду, `--konst` — лише за словом Konst «клич Sol»).
```

## (b) External claims

| Claim | `file:line` | Source and date | Verdict |
|---|---|---|---|
| Codex CLI attaches images to the initial prompt with `--image` | `tools/claude-code/skills/external-review/SKILL.md:13` (via `xreview.py:208`) | [Codex CLI reference](https://developers.openai.com/codex/cli/reference), seen as a search excerpt; it now redirects to [developer commands](https://learn.chatgpt.com/docs/developer-commands.md?surface=cli). Undated, read 24.12.2026 | correct |
| Sol actually receives and sees the frame | `tools/claude-code/skills/external-review/SKILL.md:13` | no live run | not verified |

## (c) What the checks miss

| Check `file:line` | Defect | Why it passes | Case that catches it |
|---|---|---|---|
| `tools/claude-code/xreview.py:870-872` | No Gemini call at the threshold (№2) | Only the exit code is compared | Fallback enabled, `spare` stubbed, 10 % left: assert whether it was called |
| `tools/claude-code/xreview.py:907` | GPT off and Gemini failed gives the "no login" code (№3) | It asserts `c == 3` and «пропущено», which locks the ambiguity in | Separate the two states: with GPT off, expect a distinct code or an explicit «входу не проси» |
| `tools/claude-code/xreview.py:831` | The frame is not delivered but the model "describes" it (№7) | Only the command arguments and the prompt note are checked | Assert the note contains no source file names |

## (d) Better solutions

| What | Better than now because | Cost | Source or example |
|---|---|---|---|
| Send the threshold case to the fallback: move `backup` above line 587 and `return backup(6, …)` unless `--konst` | A second opinion still arrives near the limit, and line 18 becomes true | about 5 lines and one selftest case | `MODELS.md:41` «ліміт»; `xreview.py:602-611` |
| `state` prints who will actually answer and at what price | Line 10 becomes "copy this from `state`", with no branching for the agent | about 3 lines | `xreview.py:666` already does this for GPT off |

## (e) Not checked, rejected candidates, assumptions

- I did not run `xreview.py selftest` or any live call. The behaviour above comes from reading the code.
- One compound shell command (audit journal, `ctx_watch.py`, git log) was denied. I used Grep and Read for the journal and `ctx_watch.py`, and skipped the git log.
- Audit journal: I read `kernel/Lens_AUDIT.md:147-151`; none of the findings repeats a deliberately kept item there.
- Rejected, line 6: «межа за залишком ліміту» matches `xreview.py:589` and `MODELS.md:21`.
- Rejected, line 13: «до 6, не з `data/` · `sources/`» matches `xreview.py:544`, `:553`, `:560`.
- Rejected, line 13: the unmentioned formats and 10 MB cap cause exit 2 with the reason printed.
- Rejected, line 18: «лише уривки» does not mention frames, but Gemini does get them (`xreview.py:609`), and no wrong action follows.
- Rejected, line 18: the list of unavailability causes is narrower than the code's (missing model, CLI crash); no wrong action follows.
- Rejected, line 19: an off-schema Gemini answer returns 7 instead of 3, but the login hint is already printed (`xreview.py:604`).

Scope: /home/user/lens-governance/tools/claude-code/skills/external-review/SKILL.md

Target model: the Claude agent that runs this skill (assumed Opus 5.6 or Sonnet 5.6)