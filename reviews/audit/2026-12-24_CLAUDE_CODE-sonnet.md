<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2026-12-24 -->
**(а) Findings**

| № | `file:line` | Quote | What is wrong (scenario) | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/CLAUDE_CODE.md:250` | «≥ 2 звернення назовні в ході і рядок «світ ⟂ план: `<назва>` — взяв … · відкинув …»» | The hook counts passes (distinct assistant messages), not calls. An agent that sends two searches in one parallel block has followed the row and is still blocked. | `tools/claude-code/hooks/plan-web.sh:79-82` («паралельний пучок — один»), selftest `:279` | high | rewrite the fragment: «≥ 2 проходи назовні в ході окремими повідомленнями (до плану і про готовий план; паралельний пучок — один прохід) і рядок «світ ⟂ план: `<назва>` — взяв … · відкинув …»» |
| 2 | `tools/claude-code/CLAUDE_CODE.md:69` | «`run --q "питання" --file шлях[:від-до]` · `--image <кадр>`» | The documented call exits 2. `run` also requires `--evidence` or `--no-evidence`, and `--own` or `--no-own`. Line 317 ⑧(в) sends the agent to this `run`. | `tools/claude-code/xreview.py:21-28, 495-517`; `tools/claude-code/MODELS.md:40` has the right form | high | rewrite: «`run --q "питання" (--evidence <замір> \| --no-evidence "чому") (--own <файл> \| --no-own "чому") [--file шлях[:від-до]] [--image <кадр>]`; порядок — skill `external-review`» |
| 3 | `tools/claude-code/CLAUDE_CODE.md:44` | «**≤ 2 повних прогони на сесію** (старт · ревізія; третій — лише на помилку стану, `--why`; Haiku + Terra — один)» | The cap was removed on 23.12 (Konst, QR CC-30). The third and later rounds run, and `--why` is optional. An agent following the row skips an allowed re-exam. Line 345 repeats the cap. `kernel/Lens_AUDIT.md:125` kept «≤ 2 прогони»; the new argument is the later code change. | `tools/claude-code/handoff_exam.py:511-513, 527-529`; commit `6efbdaad` «іспит без стелі раундів» | high | rewrite: «орієнтир — 2 раунди на передачу (старт · ревізія); третій і далі не зупиняються — прилад пише ⓘ з лічбою й ціною, `--why` за бажанням; Haiku + Terra — один раунд». At :345 replace «у межах «≤ 2 прогони на сесію», рядок» with «орієнтир раундів — рядок». |
| 4 | `tools/claude-code/CLAUDE_CODE.md:325` | «(не на Bedrock / Google Cloud / Claude apps gateway, не з `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` чи HIPAA» | Stale. Bedrock, Google Cloud and the apps gateway now keep the cache from Claude Code v2.1.347. `tools/claude-code/REPO_FRAME.md:180` has the same old exclusion. | https://code.claude.com/docs/en/prompt-caching (read 2026-12-24) | high | rewrite: «(на Bedrock / Google Cloud / Claude apps gateway — з Claude Code v2.1.347; не з `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS` чи HIPAA; code.claude.com/docs/en/prompt-caching, 24.12.2026)» |
| 5 | `tools/claude-code/CLAUDE_CODE.md:39` | «`full [<репо>]` — увесь файл (старий борг, ≈ $0,02)» | `full` reads only `CLAUDE.md` and `.claude/rules/*.md`. Before a class 2 audit in the kernel, `PROFILE.md` and the template are silently not judged, although the row lists them as judged. | `tools/claude-code/always_judge.py:249` | high | rewrite: «`full [<репо>]` — увесь `CLAUDE.md` і `.claude/rules/` репо (без `PROFILE.md` і шаблону)» |
| 6 | `tools/claude-code/CLAUDE_CODE.md:113` (also `:39`) | «Routes — автономний, має свій `lost`» | The code has no autonomy exclusion. The git hooks are installed into every repo except those marked `lens-readonly`; only a foreign hook file blocks it. Unless Routes has its own hook files, it does get п.17 and п.20. | `tools/claude-code/hooks/lens-hooks.sh:203`; `tools/claude-code/hooks/commit_files.py:870-878` | medium (Routes is not available here) | flag: check `Routes/.git/hooks`; then either exclude autonomous repos in `install`, or say why Routes is skipped |
| 7 | `tools/claude-code/CLAUDE_CODE.md:169` | «`qr_about_test.mjs` (адмінка ⟂ застосунок у рамці, обидві сторони разом)» | A QR-Lens tool sits in the EquipLens group. An agent looking through the registry by product misses it. | Line 113: «Новий прилад — рядок у групу свого продукту; нового продукту — нова `###`»; line 159 is the EquipLens heading | high | move: a new `### QR-Lens — адмінка й застосунок` group with the same table header |
| 8 | `tools/claude-code/CLAUDE_CODE.md:69`, also `:40`, `:77`, `:221` | «`selftest` (42)» · «`selftest` 25/25» · «`selftest` (42)» · «selftest 40» | The counts are stale. The recorded values are xreview 78, doc_drift 33, start_facts 44 and gate_stamp 49. | `tools/claude-code/hooks/selftest_counts.json:15, 23, 60, 70` | medium (selftests not run) | remove the numbers in these four places and keep `selftest`; the counts live in the JSON |
| 9 | `tools/claude-code/CLAUDE_CODE.md:250` | «план без світу (`HOOK-2.5`): план чи мікроскоп без `WebSearch` / `WebFetch`» | The row omits the «П10» gate. A plan with two proper passes is still blocked if there is no Sol call and no «П10:» line. | `tools/claude-code/hooks/plan-web.sh:186-188, 205-207` | high | add: « · **«П10»**: у ході нема ні `xreview.py run` / skill `external-review`, ні рядка «П10: …» → block (`MODELS.md` П10)» |
| 10 | `tools/claude-code/CLAUDE_CODE.md:239` | «Тінь **`retell`** (💡 EquipLens S82)» | The row lists the other named shadow checks but not `recipe-plan`, so the agent cannot identify its log rows from this registry. | `tools/claude-code/hooks/promise-guard.sh:402-405, 421` | high (low impact) | add: «Тінь **`recipe-plan`** (`RECIPE-1`): план з інтерфейсом без рецепта → рядок тіні.» |
| 11 | `tools/claude-code/CLAUDE_CODE.md:77` | «*⚠ гілка поза поточною* — злити чи показати Konst» | Two different outcomes and no criterion. One agent merges a stray branch; line 346 says a branch with its own commits is Konst's to decide. | `tools/claude-code/start_facts.py:214` prints the same text; `CLAUDE_CODE.md:346` | medium | rewrite: «*⚠ гілка поза поточною* — не зливати самому: показати Konst (гілка, число комітів)», and the same in `start_facts.py:214`. Konst decides if merging should stay allowed. |
| 12 | `tools/claude-code/CLAUDE_CODE.md:68` | «`CODEX_AUTH_JSON_B64` — вхід без коду; строк — рядок старту (оновлення ≈ 8 дн.)» | One `auth.json` in an environment variable reaches every container, including parallel sessions. OpenAI says not to share it across concurrent jobs or machines. The code records this as Konst's accepted risk (`codex_login.sh:42`); the new argument is that explicit warning. | https://learn.chatgpt.com/docs/auth/ci-cd-auth.md (read 2026-12-24) | medium | flag to Konst |
| 13 | `tools/claude-code/CLAUDE_CODE.md:113` | «має свій `lost`). Новий прилад» | A closing parenthesis has no opening one. | the line itself | high (cosmetic) | rewrite: «має свій `lost`. Новий прилад» |

**(б) External claims**

| Claim | `file:line` | Source (read 2026-12-24) | Verdict |
|---|---|---|---|
| Cache read costs 1/40 of input on Fable 5.2 and 1/20 on Opus 5.6 and Sonnet 5.6 | `tools/claude-code/CLAUDE_CODE.md:342` | https://platform.claude.com/docs/en/about-claude/pricing | true |
| Cache write costs 2× (1 h) and 1.25× (5 min) | same | same | true |
| Effort change keeps the cache on Fable 5.1+, Opus 5.5+, Sonnet 5.5+ and Haiku 5.5 | `:325` | https://code.claude.com/docs/en/prompt-caching | true; the platform exclusion is outdated (№4); the «21.12.2026» date is not verified |
| Scheduled workflows stop after 60 quiet days in public repos, not in private ones | `:151` | https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows | public: true; private: the page is silent, so not verified |
| Codex refreshes tokens after about 8 days | `:68` | https://learn.chatgpt.com/docs/auth/ci-cd-auth.md | true |
| LLM detection drops 21–43 points when only the code changed | `:40` | https://arxiv.org/abs/2604.03447 (v1 3 April 2026, revised 21 July 2026) | true |

**(в) What the checks will miss**

| Check `file:line` | Defect | Why it passes | Case that catches it |
|---|---|---|---|
| `tools/claude-code/hooks/plan-web.sh:44, 169` | A plan headed «## Кроки» is never checked, although line 250 says «будь-який план» | only «План» or «Мікроскоп» at a line start triggers the gates | plan under «## Кроки», no search → should block |
| `tools/claude-code/hooks/plan-web.sh:45, 186, 194` | «крок не вирішує форму», said about one sub-step, switches off the world check, the mechanism check and П10 | the phrase is searched in the whole message | full plan plus that phrase on a side step → should block |
| `tools/claude-code/hooks/plan-web.sh:87-89` | A «світ ⟂ план» line written without reading any result | the name only has to appear in a query, and «взяв» alone is enough | two empty-result searches plus «взяв» |
| `tools/claude-code/text_noise.mjs:69` | `Error('Помилка 500')` later shown through `toast(e.message)` | every string inside `Error(` is skipped | `--src` case with that pair |
| `tools/claude-code/hooks/ui-review-gate.sh:119-122` | New noisy text in `.ts`/`.tsx`/`.jsx`, or a scan that times out | those extensions are filtered out; failure returns `[]` silently | noisy `.tsx` line; `node` that hangs |
| `tools/claude-code/hooks/commit_files.py:747, 757` | Each long row cut by 19%, or a brief row gutted | threshold is 20% and 120 characters; `_brief`/CHERGA files are exempt | five rows cut by 19% in one commit |
| `tools/claude-code/hooks/commit_files.py:70` | A short recipe fully rewritten without a new exam | it needs at least 60 new phrases as well as 30% | 100% rewrite with 50 phrases |
| `tools/claude-code/core_sync.py:264-268` | A report without a real «діє:» gets through | a reply under 400 characters passes, a second stop passes, and any non-space after «діє:» counts | «ядро: x · діє: -» |
| `tools/claude-code/hooks/commit_files.py:854` | Text added to `CLAUDE.md` while resolving a merge | `Merge`/`Revert` messages skip the judge | merge commit that adds a history paragraph |

**(г) Better solutions**

| What | Why better | Cost | Source or repo example |
|---|---|---|---|
| Make the `xreview.py` row point to the skill for the command syntax instead of repeating it | the copy has already drifted (№2) | one row | `tools/claude-code/skills/external-review/SKILL.md:12` |
| Keep no selftest counts in registry rows | they stay correct without edits | four small edits now; other rows as they are touched | `tools/claude-code/hooks/selftest_counts.json` |
| Give each serial session stream its own Codex `auth.json` instead of one shared variable | avoids parallel refreshes of one token bundle | Konst logs in more often; setup not tested | OpenAI CI/CD auth page (№12) |

**(ґ) Not checked, and why**

- **Other repos:** Routes, svitlo-uz, QR-Lens, EquipLens and AE paths (lines 147–152, 169, №6) were not checked against their code.
- **Selftests:** none were run. The audit is read-only, and the session denied some shell commands.
- **Guide coverage:** I read only the first 90 lines of the skill's audit guide; the report follows the format given for this audit.
- **Excluded files:** .env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked.
- **No findings:** lines 18, 28, 35–38, 41–43, 45–46, 52, 54–55, 58–59, 70, 73, 87, 92, 95–101, 147–150, 152, 212, 220, 222, 248 and 317, apart from the related cases above.
- **Rejected:** «лише ⚠» at :58 was deliberately kept (`kernel/Lens_AUDIT.md:26`).
- **Rejected:** «`PG_INJECT=1…12`» at :239 is correct, since the code implements 11 and 12.
- **Rejected:** the п.17 wording at :113 matches `commit_files.py:757`.
- **Rejected:** the ⑧ step at :317 has reached its consumer (`hooks/konst-miss.sh:115`).

Scope: /home/user/lens-governance/tools/claude-code/CLAUDE_CODE.md
Target model: Claude Opus 5.6 (assumed; the request names none)