<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · gpt-6.2-sol · high · 2026-12-29 · аудит lens-governance:tools/claude-code/templates/AUDIT_world_prompt.md 29.12 -->

**Предмет:** `tools/claude-code/templates/AUDIT_world_prompt.md` · ізоляція ОС, shell ✓, тека /home/user/lens-governance · токенів 677249 · 209 с

## Прохід 1 — репо

**(а) Findings**

| № | File:line | Verbatim quote | What is wrong | Evidence | Certainty | Action |
|---|---|---|---|---|---|---|
| A1 | `tools/claude-code/templates/AUDIT_world_prompt.md:25` | «Коли запит просить аудит **коду**» | The code rule requires a request that identifies the audit as code. The two-pass launcher sends `TARGET: /repo/check.py` with the instruction-audit rubric. An auditor can follow that rubric and omit the code-specific reproducer. The shell launcher explicitly selects code mode. | `tools/claude-code/templates/AUDIT_template.md:44`, `tools/claude-code/xreview.py:979`, `tools/claude-code/xreview.py:1024`, `tools/claude-code/audit_prompts.sh:49` | High | Rewrite the opening of §8: «Запуск передає вид аудиту: `code` або `prompt`. У режимі `code` рецепт `/doctor prompt-audit` і його переказ не діють. Решта правил застосовується.» Update both launchers to pass the mode. |
| A2 | `tools/claude-code/templates/AUDIT_world_prompt.md:25` | «У (а) — справжні вади коду, у (в) — чого не зловить його тест» | When the target is a test, a missing assertion can be both a defect in the target and a gap in coverage. A test that promises to check an exit status but asserts only stdout can be assigned to either section, changing the finding count. | `tools/claude-code/templates/AUDIT_world_prompt.md:22`, `tools/claude-code/templates/AUDIT_template.md:42` | Medium | Rewrite: «У (а) — порушення обіцяної поведінки цільового файла, зокрема тесту. У (в) — прогалини покриття окремої поведінки. Один дефект має один рядок.» |
| A3 | `tools/claude-code/templates/AUDIT_world_prompt.md:25` | «з найменшим входом, на якому її видно, щоб агент відтворив її запуском» | Input alone can satisfy the wording while leaving the finding unreproducible. The same unfinished audit artifact yields silence or a warning depending on its age. A report that supplies only the artifact leaves the expected outcome indeterminate. | `tools/claude-code/audit_prompts.sh:40`, `tools/claude-code/audit_prompts.sh:55`, `tools/claude-code/audit_prompts.sh:56`, `tools/claude-code/audit_prompts.sh:57` | High | Rewrite the final sentence: «Для кожної вади дай мінімальний відтворюваний кейс: передумови, фікстуру, точний виклик, очікуваний і фактичний результат. Якщо запуск недоступний, вкажи чому.» |
| A4 | `tools/claude-code/templates/AUDIT_world_prompt.md:18` | «приклад у репо або джерело, прочитане цим проходом» | An offline auditor identifies an improvement that needs a world comparison. The online pass receives only the external-claims table, so it never sees the improvement, current behavior, or comparison criteria. Its generic request for ideas can yield unrelated alternatives, even with a successful online pass. | `tools/claude-code/templates/AUDIT_template.md:45`, `tools/claude-code/xreview.py:980`, `tools/claude-code/xreview.py:995`, `tools/claude-code/xreview.py:1000` | High | Add: «Для ідеї, що потребує онлайн-звірки, підготуй окремий запит із ID: загальна технічна задача, нинішній підхід і критерій порівняння. Онлайн-прохід повертає той самий ID, джерело й дату або “не перевірено”.» |
| A5 | `tools/claude-code/templates/AUDIT_world_prompt.md:17` | «Встояв — знахідка; збитий — рядок у (ґ) з причиною.» | The disposition is binary when the evidence can be incomplete. If a suspected stale consumer is inaccessible, the candidate survives the available checks without being established. Section (ґ) has room for unchecked items, but the decision rule never routes this case there. | `tools/claude-code/templates/AUDIT_world_prompt.md:16`, `tools/claude-code/templates/AUDIT_world_prompt.md:24`, `tools/claude-code/templates/AUDIT_template.md:41` | Medium | Rewrite: «Підтверджену текстом, кодом чи джерелом ваду внеси до (а) або (в). Збитий кандидат внеси до (ґ) з доказом. Якщо доказу бракує, запиши в (ґ), чого саме і як це звірити.» |

**(б) External claims**

| Claim | File:line | Source + date | Verdict |
|---|---|---|---|
| A command-line coding agent supports appending caller-supplied text to its system prompt. | `tools/claude-code/templates/AUDIT_world_prompt.md:1` | Page date unverified. [CLI reference](https://code.claude.com/docs/en/cli-reference) | не перевірено |
| A command-line coding agent provides a built-in recipe for auditing agent instruction files. | `tools/claude-code/templates/AUDIT_world_prompt.md:4`, `tools/claude-code/templates/AUDIT_world_prompt.md:25` | Page date unverified. [CLI reference](https://code.claude.com/docs/en/cli-reference) | не перевірено |
| A command-line coding agent exposes separate tools for web search and reading a retrieved page. | `tools/claude-code/templates/AUDIT_world_prompt.md:5` | Page date unverified. [Tool permissions reference](https://code.claude.com/docs/en/permissions) | не перевірено |
| Equivalent English audit reports consume fewer tokens than Ukrainian reports on both the writer’s and reader’s tokenizers. | `tools/claude-code/templates/AUDIT_world_prompt.md:19` | Page dates unverified. [Tokenizer](https://platform.openai.com/tokenizer), [Token counting reference](https://platform.claude.com/docs/en/build-with-claude/token-counting) | не перевірено |

**(в) What the checks will miss**

| № | Check file:line and verbatim quote | Defect | Why it passes | Case that would catch it | Certainty |
|---|---|---|---|---|---|
| V1 | `tools/claude-code/audit_prompts.sh:63` · `grep -c 'Аудит коду.*/r/x.py'` | A code-mode request also emits the instruction-audit command. | The test counts only lines matching the expected code wording. An extra command on a second line leaves the count at one. | Stub `ap_ask code` to return its normal line followed by `/doctor prompt-audit /r/x.py`. Require the test to fail. | High, static |
| V2 | `tools/claude-code/xreview.py:969` · `'Спростування' in audit_prompt('x')` | The generated prompt loses §8 entirely. | The test checks one earlier heading and the target marker. Both remain after deleting §8 from the assembled prompt. | Omit §8 in a fixture. Require a payload test that checks the complete template body after the documented comment removal. | High, static |
| V3 | `tools/claude-code/xreview.py:988` · `b = re.search` | The online pass skips a claims table under a bulleted section label. | The heading regex allows hashes, spaces and asterisks before `(б)`. A list marker is outside that set, and the prompt permits a list without prescribing heading syntax. | Feed `- **(б) External claims**` followed by one claims row. Require the row to be extracted or the report to be rejected with a format error. | High, static |
| V4 | `tools/claude-code/audit_prompts.sh:144` · `refs = set(re.findall` | An invalid line reference to an extensionless code file goes uncounted. | The pattern requires `\.\w+` in the filename, so `Makefile:999` never reaches the bounds check at `tools/claude-code/audit_prompts.sh:151`. | Use a one-line `Makefile` fixture and a report citing `Makefile:999`. Require one broken reference. | High, static |

**(г) Better solutions and strengthenings**

| What | Why better | Cost | Repo example and world source to verify |
|---|---|---|---|
| **Explicit mode and executable reproducer** (A1, A3, V1–V2). Pass `prompt` or `code` in both launchers. Require setup, invocation and expected result on code findings. Test payloads with the wrong rubric and with §8 omitted. | Removes subject inference and gives the orchestrator enough information to reproduce state-dependent failures. | Two launcher changes and small prompt fixtures. | `tools/claude-code/audit_prompts.sh:49`, `tools/claude-code/audit_prompts.sh:56`. Page date unverified. [Bug writing guidelines](https://bugzilla.mozilla.org/page.cgi?id=bug-writing.html) |
| **Explicit candidate disposition and evidence fields** (A2, A5, V4). Require one disposition per candidate. Validate finding references against the named file, including extensionless paths, and require a reason for a pending disposition. | Separates defects in the target from coverage gaps and keeps blocked candidates visible without inflating counts. | Report validator and fixtures for both launch paths. | `tools/claude-code/xreview.py:83`, `tools/claude-code/xreview.py:85`. Page date unverified. [JSON Schema conditional validation](https://json-schema.org/understanding-json-schema/reference/conditionals) |
| **ID-based online handoff** (A4, V3). Generate online lookup rows with explicit types for claims and ideas. Carry sanitized technical context and stable IDs, require the IDs in replies, and validate the handoff before the call. | Preserves the question the offline auditor actually raised and makes an omitted lookup distinguishable from an empty queue. | Producer and consumer change plus a round-trip fixture. | `tools/claude-code/xreview.py:997`, `tools/claude-code/xreview.py:999`. Page date unverified. [SARIF specification](https://docs.oasis-open.org/sarif/sarif/v2.1.0/os/sarif-v2.1.0-os.html) |

**(ґ) Unverified and refuted candidates**

- Web search, page retrieval, and page dates remain unverified because this pass had no internet. The fixture cases in (в) were assessed by reading code.
- Generic duplication of surviving check gaps was refuted by the explicit section (в) rule at `tools/claude-code/templates/AUDIT_world_prompt.md:22`. A2 concerns the narrower case where the target itself is a test.
- Omission of refuted candidates from the output specification was fixed at `tools/claude-code/templates/AUDIT_world_prompt.md:24`. A5 concerns candidates with insufficient evidence.
- The December 24 report already recorded basename-only scopes, unrelated but existing citation lines, and missing sections in long shell reports. Those cases were excluded from the new count. See `401f5a26:reviews/audit/2026-12-24_templates_AUDIT_world_prompt-sonnet.md:20`.
- A stale shell launcher in the readable neighboring repository was refuted by a byte-for-byte comparison. The audit journal’s December 27 entry identifies the new two-pass consumer at `kernel/Lens_AUDIT.md:175`.
- The profile-loading objection was excluded. The prompt asks the auditor to read the file directly, and `kernel/Lens_AUDIT.md:18` records the distinction between file access and automatic loading.
- Scope: /home/user/lens-governance/tools/claude-code/templates/AUDIT_world_prompt.md
- Target model: GPT-6 (Codex, exact variant unavailable)

## Прохід 2 — світ (✓ 57 с)

Three claims are verified for Claude Code. The token savings claim remains unverified because the report texts and the exact writer and reader models were unspecified.

| Claim | Source URL + page date | Verdict | What the text should say instead |
|---|---|---|---|
| The CLI can append caller-supplied text to its system prompt. | [Claude Code CLI reference](https://code.claude.com/docs/en/cli-reference#system-prompt-flags) · Undated | вірно | Claude Code appends inline text with `--append-system-prompt` or file contents with `--append-system-prompt-file`. Both flags work in interactive and non-interactive sessions. |
| The CLI provides a built-in recipe for auditing agent instruction files. | [Instruction-file audit documentation](https://code.claude.com/docs/en/memory#audit-your-instruction-files) · Undated. [Official changelog](https://code.claude.com/docs/en/changelog) · v2.1.283 entry dated 2026-09-25 | вірно | In Claude Code v2.1.283 or later, run `/doctor prompt-audit [path]` inside a session to find stale references, outdated guidance, and conflicting instructions. The audit requires the bundled `/claude-api` skill. |
| The CLI exposes separate tools for web search and reading a retrieved page. | [Permissions reference](https://code.claude.com/docs/en/permissions#permission-system), [Tools reference](https://code.claude.com/docs/en/tools-reference#websearch-tool-behavior) · Both undated | вірно | Claude Code uses `WebSearch` to find result titles and URLs, and `WebFetch` to retrieve content from a specific URL. Depending on the setup, the built-in `web-fetch` subagent can handle the fetch. |
| Equivalent English audit reports use fewer tokens than Ukrainian reports on both models. | [OpenAI Tokenizer](https://developers.openai.com/api/docs/tokenizer), [Anthropic token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting) · Both undated | не перевірено | Token counts depend on the report text and the model. Measure matched English and Ukrainian reports on the exact writer and reader models before claiming savings. |

Checked on 2026-12-29. “Undated” means the page displayed no publication or update date.

### Better solutions

1. **Check what the session actually loads.** Run `/context all` to verify which instruction files loaded at startup, then run `/doctor prompt-audit` for conflicts and stale references. [Claude Code memory documentation](https://code.claude.com/docs/en/memory#troubleshoot-memory-issues)
2. **Require evidence fields in automated reports.** Use `--output-format json` with `--json-schema` to require the claim, source URL, page date if available, verdict, and replacement text. [Claude Code structured output guide](https://code.claude.com/docs/en/headless#get-structured-output)
3. **Benchmark the language choice.** Compare representative English–Ukrainian report pairs with identical request formatting. Record writer output usage and reader input counts separately, with the model IDs. [OpenAI counting guide](https://developers.openai.com/api/docs/guides/token-counting), [Anthropic counting guide](https://platform.claude.com/docs/en/build-with-claude/token-counting)

## Вироки агента (29.12.2026, кожна звірена з кодом)

| № | вирок | що зроблено |
|---|---|---|
| A1 | прийнято — справжня дірка | аудит коду на Sol ішов із рецептом для інструкцій; `xreview.py audit_prompt` тепер вибирає за розширенням файла |
| A2, A3, A5 | прийнято | `tools/claude-code/templates/AUDIT_world_prompt.md` п. 6-б і 8 |
| A4 | прийнято частково | ідея, що потребує світу, йде рядком «ідея:» у таблицю (б) — її й так читає другий прохід; окремого запиту з ID не заводимо |
| V1–V3 | прийнято | зуби `audit_prompts.sh` і `xreview.py`; розділ (б) пунктом списку тепер видно |
| V4 | відхилено | файлів без розширення з `файл:рядок` у наших звітах нема |
| (г) схема JSON для звіту | відхилено | звіт читає агент, таблиці вистачає |
