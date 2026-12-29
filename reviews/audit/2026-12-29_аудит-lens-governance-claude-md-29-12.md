<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · gpt-6.2-sol · high · 2026-12-29 · аудит lens-governance:CLAUDE.md 29.12 -->

**Предмет:** `CLAUDE.md` · ізоляція ОС, shell ✓, тека /home/user/lens-governance · токенів 2296639 · 312 с

## Прохід 1 — репо

### (а) Findings

| # | File:line | Verbatim quote | Defect and scenario | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| A1 | `CLAUDE.md:9` | «виняток — «⚠ ВХІД CODEX»: роби за самим рядком.» | The injected line tells the agent to end the reply on the code. A reply that does so can be blocked by the mandatory memory and marker checks. The 24 Dec audit treated the formats as compatible. The Stop hook gives a concrete counterexample. | `tools/claude-code/start_facts.py:75–76`, `tools/claude-code/PROFILE.md:75–77`, `tools/claude-code/hooks/promise-guard.sh:200–214,313–326` | High | **Rewrite** the startup exception, keeping the full sequence in `start_facts.py` and aligning its output: «⚠ ВХІД CODEX: підготуй маркер до відповіді. Віддай посилання й код у фінальній відповіді перед рядком «пам'ять» і маркером. Дії «першого ходу» — наступним ходом.» |
| A2 | `CLAUDE.md:24` | «або пишу про неї «виправлено»» | An agent updating a summary can write «вже не меншає» or «закрито» without taking the route to §2.19. Both phrases require a repeat measurement. The 24 Dec edit fixed the pre-patch trigger and left these reporting cases uncovered. | `kernel/wsd/Lens_verdict_protocol.md:580,585–586,591`; prior review in `kernel/Lens_AUDIT.md:163` | High | **Rewrite** the reporting trigger: «або збираюся підтвердити усунення вади на телефоні («виправлено», «закрито», «вже не …») — §2.19». |
| A3 | `CLAUDE.md:34` | «рідним файлом, байт у байт» | The bare command covers «документ, дані» in the trigger but rejects two identical ordinary JSON or Markdown files with no embedded base64. JSON has a separate mode. The default treats Markdown as a container for embedded assets. | `tools/claude-code/asset_same.py:31–32,58–62,102–105,116–118,195` | High | **Rewrite** the mode guidance: «Бінарний файл і вшите base64 — `bytes`; JSON за змістом — `--kind data`; фрагмент коду — `--kind text --name <ім'я>` з мітками. Для цілого текстового документа звіряю байти з файлом на названому коміті й записую джерело окремо.» |
| A4 | `CLAUDE.md:34` | «звіряє й записує джерело» | The command defaults to the source clone’s `HEAD`. If the source changed after the copy, an intact copy of the earlier revision fails. With no source clone, registration stops before it can compare anything. | `tools/claude-code/asset_same.py:10,15,75–83,189–194,343–351` | High | **Rewrite** the command’s preconditions: «Для `add` потрібен локальний клон джерела. Укажи `--commit <хеш>`, якщо файл узято не з `HEAD` джерела. Клон чи коміт недоступні — познач перенесення як незвірене.» |
| A5 | `CLAUDE.md:42` | «`deco: magnifier`» | The notation reads like a config value. Copying it as `{"deco":"magnifier"}` causes an attribute error during load. The generator expects an object with geometry. | `tools/claude-code/pwa_icon.py:63–75,228–238,693` | High | **Rewrite** the config reference: «для шарів від лупи потрібен об'єкт `deco` з `cx`, `cy`, `r`; `kind` типово `magnifier`». |

### (б) External claims

| Claim | File:line | Source and date | Verdict |
|---|---|---|---|
| A hosted coding session can run a startup hook and inject its output into the first prompt. | `CLAUDE.md:9` | [Hook reference](https://code.claude.com/docs/en/hooks). Prior repo citation dated 2026-11-10. | не перевірено |
| A mobile client can summarize intermediate assistant text and omit links and code blocks. This is the premise of the delegated login rule. | `CLAUDE.md:9` | First-party page unidentified. Local device observation recorded in `tools/claude-code/hooks/promise-guard.sh:408–409` on 2026-12-15. | не перевірено |
| The coding client strips HTML comments from repository instruction files before supplying the instructions to the model. | `CLAUDE.md:3` | [Instruction loading documentation](https://code.claude.com/docs/en/memory). Page date unavailable. | не перевірено |
| The source repository is publicly accessible without authentication. | `CLAUDE.md:7` | [Repository page](https://github.com/Konst-Andre/lens-governance). Visibility date unavailable. | не перевірено |
| A bare `@path` imports the referenced file at session start, while enclosing it in backticks keeps it literal. | `CLAUDE.md:16` | [Instruction loading documentation](https://code.claude.com/docs/en/memory). Target cites a check on 2026-10-04. | не перевірено |
| A premium model requires paid usage credits on the standard individual subscription. | `CLAUDE.md:68` | [Subscription entitlement article](https://support.claude.com/en/articles/15424964). Prior repo check dated 2026-12-24. | не перевірено |

### (в) What the checks miss

| # | Check and verbatim code | Defect | Why it passes | Case that catches it | Confidence |
|---|---|---|---|---|---|
| C1 | `tools/claude-code/hooks/lens-hooks.sh:79` · `grep -E "$alarm"` | A failed startup check can appear clean. | The `ENV_START` branch filters text and drops the child’s status. Line 111 can then print a zero-warning summary. The test at :131–132 covers the queued branch with an explicit `✗`. | Use an `ENV_START` fixture that exits 7 without output, with background checking disabled. Require a repo-specific startup failure. | High |
| C2 | `tools/claude-code/hooks/promise-guard.sh:432` · `if c.get('type') == 'tool_use' and hit: after += 1` | The login check accepts startup work before code delivery, even when the startup line defers that work. | Only tool calls after the code count. The positive fixture at :588–590 already accepts work before delivery. | Mark a transcript as startup, record the first summary commit before the login reply, then deliver the code. Require a startup-order failure. | High |
| C3 | `tools/claude-code/hooks/ui-review-gate.sh:267` · `__xray` | A moving stand without a loaded X-ray passes the X-ray step. | The HTML check accepts a bare reference to the global. The positive fixture at :542 uses that exact reference without a script import. | Add `window.__xray` after a working `.animate()` call, with no loader. Require rejection until the stand’s switch loads the module and shows the clock. | High |
| C4 | `tools/claude-code/hooks/ui-review-gate.sh:267` · `@keyframes` | A stand animated by `requestAnimationFrame` skips the X-ray step. | `issue` only recognizes `.animate()` and `@keyframes`. The separate diff detector recognizes `requestAnimationFrame` at :131. | Animate an element’s position in a `requestAnimationFrame` loop. Require the X-ray step for this stand. | High |
| C5 | `tools/claude-code/asset_same.py:64` · `parse_int=lambda x: ['#n', x]` | A JSON number can become an array and still compare equal. | The numeric representation is also a valid user array. The test at :320 distinguishes a number from a string only. | Compare `{"x":1}` with `{"x":["#n","1"]}` in `data` mode. Require `✗`. | High |
| C6 | `tools/claude-code/asset_same.py:66` · `re.sub(r'\s+', ' ', s).strip()` | A copied CSS fragment can change a string literal and still compare equal. | The normalizer collapses all whitespace before computing the recorded digest. The test at :310 exercises indentation only. | Between identical markers, change `content:"a  b"` to `content:"a b"`. Require `✗`. | High |
| C7 | `tools/claude-code/asset_same.py:224` · `items = load(top)['items']` | A commit can contain a new asset without its provenance record even after enforcement begins. | Asset bytes come from the index at :247–249. The inventory comes from the working tree at :91–94,224. The test at :331 stages the asset only to check discovery. | Register a new binary asset, stage only the asset, and evaluate §21 after the enforcement date. Require a missing-record error against the staged tree. | High |
| C8 | `tools/claude-code/asset_same.py:200` · `it.update(derived=o['derived'], word=o['word']` | A registered derived asset can violate the approved transformation and still pass. | Registration records the recipe and the current output. Later checks confirm the stored bytes and source, with no comparison to the recipe’s output. | Approve a 2 px → 1 px resize and register a 3 px result with that recipe. Require the result check to fail. | High |
| C9 | `tools/claude-code/pwa_icon.py:327` · `if l['kind'] in ('hat', 'snowcap', 'garland', 'globe', 'tree')` | The `drift` layer’s `hill` variant paints snow on an absent handle. | Validation checks the layer name. With no `deco`, `season.js:61,292–297` uses default magnifier geometry and paints the handle snow. | Render `{"season":{"layers":[{"kind":"drift","style":"hill"}]}}` without `deco`. Require a plain drift or an explicit geometry error. | High |

### (г) Better solutions

| Proposal | Improvement | Cost | Repository example read in this pass |
|---|---|---|---|
| Use the staged inventory as the source of truth for commit checks. | The provenance verdict applies to the tree being committed, including partial staging. | Small parser change and one index fixture. | `tools/claude-code/asset_same.py:244–251` already reads staged asset bytes. |
| Exercise the X-ray switch on the stand being issued. | A successful load and visible clock establish that the phone user can take a measurement. | One browser smoke case for stands that require X-ray. | `tools/claude-code/xray_selftest.mjs:68–76,113–115` checks the runtime global, layers and clock output. |
| Give each equality mode a lossless comparison boundary. | Raw document bytes, parsed JSON types and marked source spans become explicit contracts. | Moderate comparator work and focused regression cases. | `tools/claude-code/asset_same.py:100–120,304–311` already dispatches by comparison mode. |

### Strengthenings

| Rule | Wording or mechanical check | World source for the online pass |
|---|---|---|
| Startup and login, `CLAUDE.md:9` | Add one startup transcript fixture requiring the actual link and code in the final reply, a valid footer, and the first repository action on the next turn. Include a failing startup subprocess in a separate fixture. | [Hook reference](https://code.claude.com/docs/en/hooks) for event and output contracts. Check mobile rendering on a device. |
| Phone measurements, `CLAUDE.md:21` | Add the direct route `kernel/Lens_stagebench_manifest.md` §8.3 for frame gaps and baseline comparison. Its recording fallback is already defined. | [Animation frame API](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame) for timestamp semantics. |
| Device verdicts, `CLAUDE.md:24` | Use one report fixture with an old failing recording, a green code test and a new recording missing the failing scenario. The verdict must remain «правку зроблено» or «тест ✓». | [Bug life cycle](https://webkit.org/bug-life-cycle/) for fix and verification states. |
| Asset adoption, `CLAUDE.md:34` | When `tools/asset_sources.json` exists, require the product’s `env_check` to invoke `asset_same.py check`. The shared template does this. The readable product’s script still lacks the invocation. | [Git revision and index syntax](https://git-scm.com/docs/gitrevisions) and [JSON types, RFC 8259](https://www.rfc-editor.org/rfc/rfc8259.html) (December 2017). Local evidence `tools/claude-code/templates/env_check_template.sh:76–77`, `../svitlo-uz/tools/env_check.sh:68–84`, `tools/claude-code/frame_check.sh:18,69`. |
| Seasonal config, `CLAUDE.md:42` | Validate `deco` as an object at config load and return a field-specific error for scalar values or missing geometry. Exercise one allowed layer and one geometry-dependent variant with `deco` absent. | [JSON Schema validation specification](https://json-schema.org/draft/2020-12/json-schema-validation) for object and required-field constraints. |

### (ґ) Unverified, refuted candidates and assumptions

- Read-only delta audit of lines 9, 21, 24, 34 and 42 across the five target commits since 2026-12-24. Repository and check findings came from code reading and Git history at `1091892a`. No files changed. WebSearch, WebFetch, selftests, mutation runs and device checks were outside this pass. The seasonal Lab consumer’s clone was unavailable, so its shared-engine claim remains unverified.
- **Refuted, startup warning order.** The general footer and warning-order decision remains as recorded in `kernel/Lens_AUDIT.md:25`. A1 concerns the distinct login reply and its Stop checks.
- **Refuted, missing X-ray route and HTML-comment acceptance.** `tools/claude-code/SHOTS.md:110,114` supplies the route. `tools/claude-code/hooks/ui-review-gate.sh:266,542` removes and tests HTML comments. C3 uses executable text. The blanket `transition` trigger remains rejected under `kernel/Lens_AUDIT.md:165`.
- **Refuted, pre-patch route and missing baseline fallback.** `CLAUDE.md:24` now routes the pre-patch case. `kernel/wsd/Lens_verdict_protocol.md:580` provides the fallback when the patch already exists.
- **Refuted, all seasonal layers require a magnifier.** The layer lists match `tools/claude-code/pwa_icon.py:307,327` and `tools/claude-code/season.js:44–45`. Expanding decorations without a magnifier was deferred in `reviews/audit/2026-12-24_пакет-sonnet-вироки.md:16`. C9 concerns an already allowed layer.
- **Refuted, X-ray copy drift in the readable product.** The product copy matched the core byte for byte. Its startup comparison is at `../svitlo-uz/tools/env_check.sh:54–57`.
- **Refuted, remove the HTML-comment note or the language and billing overlap.** The journal records those decisions at `kernel/Lens_AUDIT.md:12–13,154`. The profile’s `text` block supplied the broader rules. No new verbatim profile copy survived the comparison.

Scope: /home/user/lens-governance/CLAUDE.md  
Target model: Claude Code agent, exact model unspecified

## Прохід 2 — світ (✓ 92 с)

Checked online on **2026-12-29**. The dates below are the dates shown by the source pages. The earlier repository check dates are separate.

| Claim | Source URL + page date | Verdict | What the text should say instead |
|---|---|---|---|
| A hosted session can run a startup hook and inject its output into the first prompt (`CLAUDE.md:9`). | [Hooks reference](https://code.claude.com/docs/en/hooks#sessionstart-decision-control) and [cloud hook limits](https://code.claude.com/docs/en/cloud-environments#limitations-in-cloud-sessions) · no dates shown | вірно | In a supported Claude Code cloud session, a `SessionStart` hook can add plain stdout or `additionalContext` to the model’s context before the first prompt. `initialUserMessage` can supply a separate first user message. Anthropic-hosted multi-repository sessions and Project cloud threads skip repository-configured hooks. |
| The mobile client can summarize intermediate assistant text and omit links and code blocks (`CLAUDE.md:9`). | [Official mobile docs](https://code.claude.com/docs/en/mobile#limitations) · no date shown. [Repository login notes](https://raw.githubusercontent.com/Konst-Andre/lens-governance/refs/heads/main/tools/claude-code/CLAUDE_CODE.md#L69-L74) · local observation reported as 2026-12-15 | не перевірено | A local iOS observation reported that intermediate text was hidden during a Codex login handoff. The official mobile docs do not establish which links or code blocks can disappear. Put the sign-in instructions in a short final reply and end the turn. |
| The client strips HTML comments from repository instruction files before giving them to the model (`CLAUDE.md:3`). | [Instruction loading docs](https://code.claude.com/docs/en/memory#how-claudemd-files-load) · no date shown | вірно | Claude Code strips **block-level HTML comments in `CLAUDE.md`** before adding the file to model context. Put model-facing instructions in visible Markdown. |
| The source repository is publicly accessible without authentication (`CLAUDE.md:7`). | [GitHub repository](https://github.com/Konst-Andre/lens-governance) and [raw `CLAUDE.md`](https://raw.githubusercontent.com/Konst-Andre/lens-governance/refs/heads/main/CLAUDE.md) · no visibility date shown | вірно | As of 2026-12-29, GitHub lists the repository as public, and its raw `CLAUDE.md` is readable without signing in. |
| A bare `@path` imports the file at startup, while backticks keep it literal (`CLAUDE.md:16`). | [Import documentation](https://code.claude.com/docs/en/memory#import-additional-files) · no date shown | вірно | In `CLAUDE.md`, an unquoted `@path` outside a Markdown code span or fence imports the file when the containing instruction file loads. For a root `CLAUDE.md` loaded at startup, the import loads at startup too. Backticks keep the reference literal. |
| A premium model requires paid usage credits on the standard individual subscription (`CLAUDE.md:68`). | [Fable plan entitlements](https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan) · shows “Updated over a week ago”; exact date unavailable | вірно | On Claude Pro, Fable 5.2, 5.1, and 5 use pay-as-you-go credits from the start. Max and Ultra include Fable usage within their weekly limits. |

### Better solutions

1. **Check Codex login when a delegated review needs it.** Run `codex login status` first. If sign-in is required, use the documented `codex login --device-auth` flow once device-code login is enabled. End the turn with the sign-in URL and one-time code on separate lines. [OpenAI authentication docs](https://learn.chatgpt.com/docs/auth#login-on-headless-devices)
2. **Keep the startup fallback in visible `CLAUDE.md`.** If the startup status is missing, direct the agent to run the repository check explicitly. This covers hosted sessions that load `CLAUDE.md` and skip repository hooks. [Cloud configuration docs](https://code.claude.com/docs/en/cloud-environments#what-carries-over-from-your-setup)
3. **Reproduce the mobile behavior with dummy data.** Put the same harmless URL and fenced text in an intermediate update and a final reply. Compare the same session on iOS and the web, record the app build, and use the web transcript when the phone view omits the handoff. [Cloud session transcript docs](https://code.claude.com/docs/en/cloud-environments#link-output-back-to-the-session)

## Вироки агента (29.12.2026, кожна звірена з кодом)

| № | вирок | що зроблено |
|---|---|---|
| A1 | прийнято | `start_facts.py`: код — останнім змістом, після нього лише «памʼять» і маркер |
| A2–A5 | прийнято | `CLAUDE.md`: тригер §2.19 ширший; `asset_same` — `--kind data`, `--commit`, клон джерела; `deco` — об'єкт. `pwa_icon.py` каже про хибний `deco` словами |
| C1 | прийнято — справжня дірка | `lens-hooks.sh`: `env_check`, що впав мовчки на старті, виглядав як «чисто» → ✗ з кодом; тест |
| C2 | відхилено | вхід Codex судиться за тим, чи дійшов код; порядок старту стереже сам рядок |
| C3, C4 | прийнято | `ui-review-gate.sh`: гола згадка `__xray` — не підключення; рух через `requestAnimationFrame` теж вимагає «Рентгена»; тест |
| C5, C6 | відхилено | масив `["#n","1"]` чи подвійний пробіл у рядку CSS у перенесеному — виняток, а зміна згортки зламала б уже записані відбитки в продуктах |
| C7 | прийнято | `asset_same.py`: список джерел береться з індексу, не з теки |
| C8 | відхилено | рецепт зміни — слова Konst, машинно його не перерахувати |
| C9 | прийнято | `pwa_icon.py`: замет `hill` без лупи → помилка конфігу |
| світ | без змін | 5 вірно; «iOS ховає проміжний текст» — наш замір, так і підписано |
