<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
**(а) Findings**

All `MODELS.md` references mean `tools/claude-code/MODELS.md`; code files are in `tools/claude-code/`.

| № | file:line | quote | what is wrong (scenario) | evidence | conf. | action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/MODELS.md:43` | «**Konst скасував підписку GPT** (Konst 22.12.2026: «щоб нічого не посипалось») — агент: `python3 tools/claude-code/xreview.py off` | A conditional instruction is written as a fact. An agent reading it literally runs `off` and commits to `main`, which disables GPT in all products. The subscription is in use (Проба №5, 24.12). | `xreview_versions.json` has no `off` key; `xreview.py:346-350`; `kernel/Lens_XMODEL-1_brief.md:11` calls it «Що робити при скасуванні» | high | rewrite the opening: «**Якщо Konst скасував підписку GPT** (вимикач, Konst 22.12.2026: «щоб нічого не посипалось») — агент: …». The substring cited by `skills/external-review/SKILL.md:18` and the brief survives. |
| 2 | `tools/claude-code/MODELS.md:41` (vs `:40`) | «коли Sol недоступний: ліміт, нема входу чи підписки» … «`xreview.py run` бере його **сам**, тим самим ходом» | With ChatGPT remaining below 15 %, `run` prints «чекай скиду» and returns 6. Gemini is not called. Only a real Sol error, no login or GPT off reaches the fallback. | `xreview.py:587-590` (`return 6` before `backup` exists); `xreview.py:638-642,660` | high | rewrite line 41: «коли Sol не відповів (помилка ліміту), нема входу чи підписки — `run` бере його сам; на порозі < 15 % `run` зупиняється з кодом 6 і запасного не кличе». Same wording problem in `SKILL.md:18`. |
| 3 | `tools/claude-code/MODELS.md:155` | «Кличеш Sol — піднімай стелю на цей запуск» | The instruction cannot be carried out. The ceiling is a constant, with no flag or env variable. The only way is editing a kernel script. | `handoff_exam.py:121` `MAX_TURNS = 40`; `:1425-1434` `run` has no such argument; `:1437` usage lists none | high | rewrite: «Стеля — константа `MAX_TURNS` у `handoff_exam.py` (прапорця нема): обірваний прогін Sol — без відповіді, підняти її можна лише правкою скрипта». Better: (г)1. |
| 4 | `tools/claude-code/MODELS.md:143` (vs `:171`, `:167`) | «## Проба №5 — Sol на іспиті нового агента» | Two different probes are both «Проба №5». «Проба №5: medium на фактах ≈ high» (`:167`) and «Проби №1–№5» (`:58`) are now ambiguous. | `:171` «**Проба №5 — Haiku medium проти high»; `audit_prompts.sh:102` cites «Проба №5, MODELS.md» for Haiku medium | high | rewrite `:143` → «## Проба №6 — Sol на іспиті нового агента (…)» |
| 5 | `tools/claude-code/MODELS.md:168` | «аудит правил, синтез, рішення, текст для Konst \| клас 1 — адаптивно (sonnet типово, opus — складний предмет» | The edit removed «Opus», so synthesis, decisions and text for Konst have no model. «sonnet типово» reads as applying to them too. This contradicts `:29` and `:88` (Opus). | `git diff 7c67371a`, removed: «\| аудит правил, синтез, рішення, текст для Konst \| Opus (+ Sonnet для класу 2) \|» | high | rewrite the model cell: «синтез, рішення, текст — Opus; аудит: клас 1 — адаптивно (sonnet типово, opus — складний предмет; рядок «аудит класу 1» вище), клас 2 — Opus + Sonnet» |
| 6 | `tools/claude-code/MODELS.md:17` (vs `:35`, `:150`) | «(виняток — Sol через `xreview.py`: читає репо в ізоляції, П10» | The exam's Codex models (Terra by default, Sol third) also read the repo, so the list of exceptions is wrong. They run without `xreview.py` isolation: no hiding of `data/`, `sources/` or `/tmp`, and no 15 % limit guard. | `handoff_exam.py:129-130` `codex exec … --sandbox read-only … -C root`; `:287-292`; `xreview.py:68,223` | high (omission) · medium (П7 exposure) | rewrite: «(винятки — Codex: Sol через `xreview.py` (репо в ізоляції, П10) і Terra / Sol на іспиті `handoff_exam.py` (репо лише на читання, без ховання тек)». Flag the missing isolation to Konst. |
| 7 | `tools/claude-code/MODELS.md:12` (vs `:33-34`) | «Запуск іншої моделі — рядком у чаті **до** запуску» | The rule is absolute, but `doc_drift` starts in the background from revision and `always_judge` starts from a git hook. No chat line can precede either. Both outputs are allowed and forbidden at once. | `handoff_check.py:476-482`; `hooks/commit_files.py:854-856`; `:34` «машина (Konst 23.12)» | medium | add to П1: «Виняток — машинні запуски зі шпаргалки (`doc_drift.py` з ревізії, `always_judge.py` з git-гачка): дозволені наперед, рядка в чат не треба». `PROFILE.md:60` is equally absolute: flag. |
| 8 | `tools/claude-code/MODELS.md:12` (vs `:56`) | «у `claude -p` — `--model <той самий ідентифікатор>` і `--effort`» | `:56` records that the audit scripts pass aliases and that «код не міняється». An agent following П1 and running `audit_prompts.sh` cannot comply. | `audit_prompts.sh:58,103`; `always_judge.py:29`; `doc_drift.py:21,71` | medium | add after «і `--effort`»: «(скрипти ядра беруть псевдонім — тоді в рядку чату назвати ідентифікатор, до якого він веде, як для Agent)» |
| 9 | `tools/claude-code/MODELS.md:89` (vs `:30`, `:40`, `:21`) | «а друга думка й виконавець за чітким планом** (слово агента): другий прохід аудиту» | Sonnet is named the second opinion and second audit pass. Elsewhere Sol is the main second opinion, and Sonnet is the usual first and only pass for class 1. | `:30` «sonnet high типово»; `:40` «**основний Sol**»; `:21` «**Sol першим**» | medium | rewrite the role cell: «**виконавець за чітким планом і аудитор** (клас 1 — типовий прохід, клас 2 — другий); друга думка — П10 (основний Sol)». This is the agent's own wording («слово агента»). |
| 10 | `tools/claude-code/MODELS.md:21` (vs `:41`, `:43`) | «Sonnet — лише коли Sol не має доступу до потрібних файлів» | Sol unavailable (limit, GPT off) is not covered. `xreview.py` then asks Gemini, which sees only snippets, while this clause can be read as handing the code audit to Sonnet or not. | `xreview.py:605-609` «лише уривки, репо не бачить» | medium | flag for Konst. Proposed: «Sonnet — коли Sol недоступний чи не має доступу до потрібних файлів (Gemini з уривками аудиту коду не замінює)» |
| 11 | `tools/claude-code/MODELS.md:54` | «сторінку «model deprecations» не читано» | The open gap is now closable: both 5.5 models are Active. | model-deprecations page, fetched 24.12.2026 | high | rewrite: «Opus 5.5 і Sonnet 5.5 — Active, зняття не раніше 22.09.2027 і 28.09.2027 (platform.claude.com/docs/en/about-claude/model-deprecations, 24.12.2026)» |
| 12 | `tools/claude-code/MODELS.md:58` | «**Числа нижче — заміри на 5.5**» | The audit pass prices measured on 5.5 also sit above this note (`:30`), so they read as 5.6 figures. | `:30` «заміри 24.11–14.12»; 5.6 released 21.12 | medium | rewrite: «**Заміри Opus і Sonnet у цьому файлі до 21.12.2026 (шпаргалка, Проби) — на 5.5**» |
| 13 | `tools/claude-code/MODELS.md:34` | «(`CLAUDE.md` · профіль · rules/ без `paths:`)» | The judge also covers `CLAUDE_template.md`. | `always_judge.py:171`; `hooks/commit_files.py:74` «· шаблон ·» | high | add «· шаблон `CLAUDE_template.md`» |

**(б) External claims** (all pages fetched 24.12.2026)

| claim | line | source | verdict |
|---|---|---|---|
| Agent `model` takes aliases only; a full ID can be pinned in the agent file | 12 | [sub-agents](https://code.claude.com/docs/en/sub-agents) | correct |
| IDs, prices, cache read/write for Opus and Sonnet 5.6 equal 5.5 | 50–51 | [pricing](https://platform.claude.com/docs/en/about-claude/pricing) | correct |
| 1M context, 128K output, default `medium`, released 21.12 | 51–52 | [Opus 5.6 overview](https://platform.claude.com/docs/en/models/opus-5-6/overview) | correct (Sonnet seen in its comparison table) |
| Effort change keeps cache (subscription or API key); model switch drops it | 52 | [prompt caching](https://code.claude.com/docs/en/prompt-caching) | correct |
| Claude Code ≥ 2.1.354; aliases point to 5.6 | 53 | [model config](https://code.claude.com/docs/en/model-config) | correct |
| Opus 5.6 shares a rate limit with 5.5 | 54 | [rate limits](https://platform.claude.com/docs/en/api/rate-limits) | correct |
| Retirement of 5.5 not found | 54 | [deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations) | outdated gap (№11) |
| Sonnet 5.6 cache read $0.10 | 89 | pricing | correct |
| `gemini-4-hydrogen` exists with a free tier | 41 | [Gemini pricing](https://aistudio.google.com/docs/pricing) | correct; free-tier content is used to improve products (П7 covers this) |
| Gemini native path does not work; endpoint and secret | 41 | — | not verified |
| Jaccard 41.2 %, F1 difference not significant | 21 | [arXiv 2610.01471](https://arxiv.org/abs/2610.01471) | correct |
| Framing: −16 to −93 points in five of six, Opus 4.5 −7; v5 | 21 | [arXiv 2603.18740v5](https://arxiv.org/html/2603.18740v5) | numbers correct; «моделей 2025 р.» not verified (the list includes GPT-4o-mini) |
| augmentcode.com practice guide | 21 | — | not verified |
| `gpt-6.2-sol`, `gpt-6.3-astra`, `gpt-6.1-terra`, credit costs | 12, 149–151 | — | not verified externally |

**(в) What the checks let through**

| check | defect | why it passes | case that would catch it |
|---|---|---|---|
| `xreview.py:588-589` limit guard (`:40`) | Limits cannot be read, so Sol is called below 15 % | `chatgpt_limits()` returns '' on any failure, `left` is empty and the guard is skipped. The header documents this. | stub a failing limits call and expect a visible ⓘ «залишок невідомий» |
| `hooks/plan-web.sh:47` gate «П10» (`:21`) | An empty «П10:» line with no yes/no or reason | the regex needs only the label and colon | plan with a bare «П10:» should still remind |
| `hooks/commit_files.py:854` judge override (`:34`) | One «щосесійне: …» line written for one finding silences every file in the commit | the judge is skipped entirely when the line is present | two findings in two files, a reason naming one; expect ✗ for the other |
| `handoff_exam.py:690` quoted evidence for ✗ (`:16`) | A meaningless 6-character fragment of the evidence line counts as a quote | minimum is `min(6, line length)` | ✗ quoting «історі» with an unrelated reason |

**(г) Better solutions**

| what | why better | cost | source / example |
|---|---|---|---|
| Add `--max-turns` to `handoff_exam.py run` and use the model name in the cut message | makes `:155` executable and removes the «Terra зупинено» workaround | a few lines plus one selftest case | `handoff_exam.py:152-153` already has the name in `codex_run(name, …)` |
| Call `backup()` at the 15 % guard | makes `:41` and `SKILL.md:18` true, and an opinion still arrives near the limit | move the guard below `backup`; change the selftest at `xreview.py:870` | `xreview.py:599-610` |
| Run the exam's Codex models under the `xreview.py` directory hiding | closes the П6 / П7 gap (№6) instead of only documenting it | medium: share the isolation wrapper | `xreview.py:223` |

**(ґ) Not checked, and assumptions**

- Selftests and scripts were not run; code findings come from reading. One shell command was denied by the permission mode, and I continued with Read and Grep.
- Measurements and costs in lines 33–35 and 145–156 (times, finding counts, dollars, credits) were not reproduced.
- The long rows of `kernel/Lens_AUDIT.md` were only sampled by grep. I saw no «лишити» entry covering these findings.
- The model-config and sub-agents pages were read only to 100,000 characters; so was the Gemini pricing page.
- .env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked.

Scope: /home/user/lens-governance/tools/claude-code/MODELS.md

Lines: 12, 16–17, 21, 33–35, 40–43, 47–59, 84, 88–89, 143–157, 168, plus their contradictions with the rest of the file.

Target model: claude-sonnet-5-6