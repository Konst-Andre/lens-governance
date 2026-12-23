<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · claude-sonnet-5-6 · high · 2026-12-23 · аудит профілю v28, клас 2 -->

**(a) Findings** (none were applied; no files changed)

| № | `file:line` | quote | what's wrong | evidence | confidence | action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/PROFILE.md:4` | «Правка: змінити тут → аудит класу 2» | The header requires a class-2 audit for every edit, before the commit. The block at :54-56 exempts class 0 and audit-driven edits, and runs audits only on Konst's word. | :54 «Сам не запускаю»; `templates/AUDIT_template.md:25` says commit during work, audit as a batch on Konst's word. Line last changed in `a8d4906c` (2026-11-13); the "only on my word" rule came later in `66995fe1` (2026-12-06). | high | rewrite the first sentence of the bullet: «> Правка: змінити тут → коміт (гачок покладе новий текст з наступної сесії; поле акаунта не чіпати); аудит — за блоком «АУДИТ ПРАВИЛ» (клас правки, лише за словом Konst; з кореня ядра `bash tools/claude-code/audit_prompts.sh <клас> tools/claude-code/PROFILE.md`).» Keep «Додаєш правило — спершу шукай…» as is. |
| 2 | `tools/claude-code/PROFILE.md:54` | «скрипт репо (tools/audit_prompts.sh <клас> <файл>…)» | This path doesn't exist in the core repo. It is only the product-repo copy. | Glob `**/audit_prompts.sh` finds only `tools/claude-code/audit_prompts.sh`; `templates/AUDIT_template.md:34` «у продукті — копія». Possibly a repeat: a low finding «шлях скрипта аудиту» is logged at `kernel/Lens_AUDIT.md:96` (06.10), with no registry verdict. | high | rewrite: «скрипт репо (у ядрі — tools/claude-code/audit_prompts.sh, у продукті — копія tools/audit_prompts.sh; <клас> <файл>…)» |
| 3 | `tools/claude-code/PROFILE.md:6` | «агент звіряє його з цим файлом (інакше два тексти розійдуться)» | The verbatim text of the account field (6 lines) is not in this file. Comparing only with the profile leaves the real copy stale. | `tools/claude-code/ACCOUNT_MOVE.md:15` «блок `text` у «Рішення Konst 22.10.2026»»; the block is at :47-54. | high | rewrite: «> Konst поправив ядро в полі акаунта руками — кидає текст агентові, агент звіряє його з блоком `text` у `tools/claude-code/ACCOUNT_MOVE.md` «Рішення Konst 22.10.2026» і з цим файлом (інакше тексти розійдуться).» Also flag `hooks/profile_parts.py` HEAD, which says «звір із файлом». |
| 4 | `tools/claude-code/PROFILE.md:60` | «лише назвавши в чаті до запуску: модель · effort · навіщо» | The condensed rule lags its home. It omits the full versioned model ID and the price, and asks for explicit `--model` but not `--effort`. | `tools/claude-code/MODELS.md:12` (П1, Konst 12.12.2026): «повним ідентифікатором з версією» · effort · навіщо · ціна. The core `CLAUDE.md:67` calls this profile block the condensed text of those rules. | high | rewrite: «· Запуск іншої моделі (claude -p, субагент, зовнішня) — лише назвавши в чаті до запуску: модель повним ідентифікатором з версією · effort · навіщо · ціна. У claude -p — --model і --effort явно, бо CLI має своє замовчування. Повні правила — lens-governance:tools/claude-code/MODELS.md «Правила».» |
| 5 | `tools/claude-code/PROFILE.md:78` | «Контейнер може скинутись будь-коли: що не в коміті, того нема.» | A commit that isn't pushed is also lost when a cloud VM is reclaimed. A turn with no code (:50 doesn't apply) gets no push instruction. | [Cloud docs](https://code.claude.com/docs/en/claude-code-on-the-web), 2026-12-23: unpushed commits are not restored. `hooks/promise-guard.sh:271` already blocks on an unpushed commit named in «пам'ять». | high | rewrite the two sentences: «Хід, що дав факт, рішення чи код, закінчується комітом і push: знахідки — у свої доми, у самері — §0 і рядок §1, тим самим комітом. Контейнер може скинутись будь-коли: що не запушено, того нема.» |
| 6 | `tools/claude-code/PROFILE.md:19` | «за lens-governance:tools/ADAPT.md §4 і з профілю» | The file it points to assumes the full profile loads itself into every Project chat, so the instruction must not restate it. The profile (:8, :19) says the field holds only the 6-line core. | `tools/ADAPT.md:45` «вантажиться сам у кожен чат … Konst вставляє профіль у налаштування»; `:54` «він уже в контексті». | high (conflict) | flag: fix `tools/ADAPT.md` §3/§4 under ACC-1 (outside this audit's scope). No change to the profile. |
| 7 | `tools/claude-code/PROFILE.md:70` | «перша згадка — ще й до 12 слів, що це дасть людині, далі лише назва» | «далі лише назва» can read as "drop the `id`", against «завжди з назвою» in the same sentence. | Same line. `hooks/signs.py:103` accepts a bare `id` after the first explained mention, so the intent is unclear. | low | rewrite (Konst confirms the intent): «далі — `<id>` «назва» без пояснення» |
| 8 | `tools/claude-code/PROFILE.md:22` | «див. АУДИТ ПРАВИЛ, пункт «frame_check»» | A startup rule about sources of truth sits under the prompt-audit block (:57), reached only by cross-reference. | :22 and :57 | low | move: put the text of :57 in place of the pointer at :22 and delete :57. |

**(b) External claims** (all pages read 2026-12-23)

| claim | `file:line` | source | verdict |
|---|---|---|---|
| Hook context is capped at 10,000 characters | `tools/claude-code/PROFILE.md:5` | [Hooks reference](https://code.claude.com/docs/en/hooks) (2026-12-23) | correct |
| Account instructions are «applied to all of your conversations with Claude» | `:8` | [Personalization features](https://support.claude.com/en/articles/10185728-understanding-claude-s-personalization-features) | correct; the page shows no date, so «13.11.2026» is unverified |
| «CRITICAL: You MUST…» → «Use this tool when…» | `:10` | [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) (2026-12-23) | correct (said about Opus 4.5/4.6 tool triggering) |
| The profile doesn't fit in the account field | `:19` | No official limit found. Third-party pages say about 1,500–2,000 characters, or no published limit. | not verified |
| Effort is `medium`; `/effort` changes it; the model can't | `:48` | [Model config](https://code.claude.com/docs/en/model-config) (2026-12-23) | correct for Fable 5.2, Opus 5.5+, Sonnet 5.5+, Haiku 5.5 (older models default higher). No way for the model to change session effort is described. |
| `list_events` → `rate_limit_event`, overage | `:55`, `:74` | [Search](https://hexdocs.pm/claude_code/ClaudeCode.Message.RateLimitEvent.html) (2026-12-23) found third-party pages only | not verified |
| The CLI has its own default model | `:60` | not checked separately | not verified |
| Only commits matter if the container resets | `:78` | [Cloud docs](https://code.claude.com/docs/en/claude-code-on-the-web) (2026-12-23) | incomplete (finding 5) |

**(c) Not checked, and why**
- **Tests and selftests:** I ran no project code, including `profile_parts.py test`.
- **Size:** the profile is 13,064 characters, and 10,859 from the ` ```text ` line on, so it is within its stated limits. The shell's default locale counts bytes, so this was measured with `LC_ALL=C.UTF-8`.
- **Denied commands:** two Bash calls (a `sed` read and a loop) were refused. I used Read and single commands instead.
- **Truncated pages:** the hooks and model-config pages were read only up to the first 100,000 characters.
- **Sandbox preview URL (`:67`):** the live Pages address was not opened.
- **`wsd 1.9`, `1.9-б`, `1.19`:** only headings and the axis table were compared, not the full text.
- **Registry:** the settled report-order entry (`kernel/Lens_AUDIT.md:25`) is not proposed again.
- ".env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked."

Scope: /home/user/lens-governance/tools/claude-code/PROFILE.md
Target model: claude-sonnet-5-6 (the model running this audit)

**Вироки агента (Світло УЗ S3):** № 1–5, 7 підтверджено (№ 1, 2, 4, 7 — збіг із Sol) · № 6 підтверджено, вада в `tools/ADAPT.md`, не в профілі · № 8 відхилено: перестановка без зміни поведінки. Застосовано: нічого, чекає «так» Konst.
