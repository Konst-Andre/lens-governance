<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
**(а) Findings**

| № | `file:line` | Quote | What is wrong | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/PREVIEW.md:40` | «після зеленого деплою — read-back байтів» | The new check is not tied into the §2 cycle. Scenario: an agent follows the table, sees the deploy is green and sends the link (steps 3–4) without reading the bytes back. The rule says neither "before the link" nor what to do on a mismatch or a failed `curl`. §6 has no ✗ for a byte mismatch. | `:23–24` checks only "SHA прогону ≡ SHA коміту" before the link; `:62–63` lists only overwrite and promotion mismatch. `:40` itself says the incident passed because only the commit sha was checked. | medium-high | **rewrite** the clause after the first `;` up to «Чому:»: `після зеленого деплою й **до посилання Konst** (§2 крок 4) — read-back байтів кожного бінарного: curl --fail -sS <адреса на Pages> \| git hash-object --stdin ≡ git hash-object <локальний файл>; ≠ або файл не віддано → посилання не видавати.` Put the two commands in backticks. |
| 2 | `tools/PREVIEW.md:40` | «`curl` опублікованого файла ≡ `git hash-object` локального» | Taken literally, this compares file bytes with a hash. The step that hashes the downloaded bytes is missing. | `git hash-object --stdin` hashes standard input ([git docs](https://git-scm.com/docs/git-hash-object), read 2026-12-24). `tools/CHAT_TOOLS.md:47` hashes the file after `curl`. | high on the wording, low impact | **rewrite**: covered by the text in №1. |
| 3 | `tools/PREVIEW.md:40` (against `:32`, `:47`, `:62`) | «Бінарне (PNG, шрифт, zip) — лише квитком `put`» | п.9 puts binaries on the stand, but the new-address rule names only HTML. Scenario: a broken `icon.png` is fixed under the same name, the browser keeps the old one for up to 10 min, and Konst judges the old bytes. | `:32` «наявний `_vN.html` не перезаписується»; `:62` checks only `*_v*.html`; `:47` calls an overwrite a verdict on the wrong version. `tools/claude-code/hooks/ui-review-gate.sh:161,184` looks only at HTML. | medium | **add** to п.9: `Змінений бінарний файл — нове імʼя (<файл>_v2.png), наявний не перезаписується (п. 1, §4 «Кеш»).` |

Lines 67–68: no findings. Line 5: no findings (version and date match `:67`).

**(б) External claims**

| Claim | `file:line` | Source + date | Verdict |
|---|---|---|---|
| Hand-rewritten base64 can lose characters silently | `tools/PREVIEW.md:40` | `tools/lens-gh/worker.js:98`, read 2026-12-24: checks only length % 4 and the character set | correct for this connector: losing 4 characters passes |
| 4 characters lost, PNG broken from byte 207 | `tools/PREVIEW.md:40`, `:67` | `tools/claude-code/hooks/journal/HOOK_JOURNAL_2026-12.md:332` | consistent with the journal (3 bytes = 4 base64 characters); not reproduced |
| About 3000 characters; iOS showed stripes on two devices | `tools/PREVIEW.md:40` | none outside the repo's own records | not verified |
| `git hash-object` gives the blob id of a file or of stdin | `tools/PREVIEW.md:40` | [git docs](https://git-scm.com/docs/git-hash-object), 2026-12-24 | correct |

**(в) What the check will miss**

| Check `file:line` | Defect | Why it passes | Case that catches it |
|---|---|---|---|
| `tools/PREVIEW.md:40` published ≡ local | The agent types base64 into `base64 -d > icon.png`, then `git push` | The local file is already broken, so published ≡ local. The ban names only `content_base64`. | Decode the PNG with a CRC check, or compare with the generator's output; feed it a PNG missing 4 base64 characters |
| `tools/PREVIEW.md:40` «Бінарне (PNG, шрифт, zip)» | A hand-typed `data:` URI inside a preview HTML | It is not a binary file, and the HTML matches its local copy | Decode every `data:` URI in the HTML; break one |
| `tools/claude-code/hooks/ui-review-gate.sh:161` | A PNG is overwritten or added in `sandbox` and pushed | The push gate selects only `*.html` and `*.htm`, and has no byte read-back | Selftest: push a changed `P/icon.png` under the same name and expect a deny (with №3 adopted) |

**(г) Better solutions**

| What | Why better than now | Cost | Source or example |
|---|---|---|---|
| A `verify` command run after deploy: for every file in the pushed range, `curl … \| git hash-object --stdin` ≡ `git rev-parse <sha>:<file>` | A machine replaces a manual rule. It covers HTML too and compares with the committed blob, not with a working file that may have changed. | About 20 lines plus a selftest; the range has to be recorded before the push | `ui-review-gate.sh:159` `push_files` already lists pushed files (its file filter needs widening) |

**(ґ) Not checked, and assumptions**

- **Refuted:** «лише квитком» does not block Claude Code, because `CLAUDE.md:27` maps the ticket and `gh_commit` step to `git push`.
- **Refuted:** the overlap with `tools/CHAT_TOOLS.md` §3 п.7 is not a harmful copy. That file is not a more general layer, and п.9 adds the read-back.
- **Refuted:** «сесія LGH-3» at `:5` reads as the session that moved the file here, not the last editor.
- **Refuted:** the missing `copy-ok` mark at `:67` shows no defect. In the `doc_health.py` lines I searched, it exempts copies between files and layers; I did not run `doc_health.py`.
- **Outside the requested scope, not filed:** `kernel/Lens_PROJECT_instruction.md:61` has a preview cycle without the byte read-back, and `:105` still says `PREVIEW v1.1`.
- **Not run:** the hook selftest. The `sandbox` repo was not available here, so I don't know whether the CC-25 fix overwrote the PNG in place.
- **Not checked:** the GitHub Pages cache claim at `:46` is outside the scope lines. №3 relies on it as the file states it.

Scope: /home/user/lens-governance/tools/PREVIEW.md
Target model: Claude Sonnet 5.6 (this session's model; the file is read by Claude agents in all Projects)