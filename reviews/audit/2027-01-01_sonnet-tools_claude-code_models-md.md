<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2027-01-01 · Sonnet tools_claude-code_MODELS.md -->

**(а) Findings**

| № | `file:line` | quote | what's wrong (scenario) | evidence | confidence | action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/MODELS.md:36` | «є codex і вхід — друга обов'язкова, недоступна чи впала — лише Haiku» | The row omits the Terra substitution. With under 15 % ChatGPT quota left, `run` without `--model` calls Terra, not Sol. An agent following the row expects Sol or Haiku only, and files its verdict under `--model sol`. Line 155 does mention the substitution. | `tools/claude-code/handoff_exam.py:126-131`, `:142` | high | rewrite: after «не блокує ні печатку, ні код виходу `run`» add «; залишок ChatGPT < 15 % (5 год чи тиждень) — замість Sol складає Terra (`second()`), вирок — `verdict <файл> --model terra`» |
| 2 | `tools/claude-code/MODELS.md:19` | «тригери — `archive/summaries/Lens_gov/Lens_kernel_BRIEF_XMODEL-1_closed.md` §2–§3» | Triggers point to a closed brief with old ones. Its Т3 makes a class 1–2 rule audit an automatic third view, but line 33 says «лише словом Konst». Its Т4 predates Sol in the exam. An agent following the pointer can run a Sol audit unasked. The 12.12 audit fixed Т4 inside the brief while it was live; it has since closed. | brief `:64-69`; brief `:111` «Тригери — `tools/claude-code/MODELS.md` П10 і скіл»; `kernel/Lens_AUDIT.md:12` (29.12) | high | rewrite: «тригери — П10 «Коли» і skill `external-review` (коди `--trigger`: T1 — план, що вирішує форму · T2 — новий суддя чи гейт · T5 — розбіжність)» |
| 3 | `tools/claude-code/MODELS.md:19` | «рядок у самері «друга думка: модель · питання · прийнято N з M · ціна»; … формат задає цей рядок» | The tool prints a different line under the label «(П8)»: model · effort · trigger, «N зауважень → прийнято N · відхилено M», with no question or price. The agent gets two formats. | `tools/claude-code/xreview.py:193-196` | high that they differ; medium on which to keep | rewrite (code is senior): «рядок у самері «друга думка <модель · effort> · <тригер>: N зауважень → прийнято N · відхилено M» (друкує `xreview.py run`; ціну дописує агент)»; replace «формат задає цей рядок» with this |
| 4 | `tools/claude-code/MODELS.md:42` | «збій (`archive/summaries/Lens_gov/Lens_kernel_BRIEF_XMODEL-1_closed.md`)» | The only source cited for the fallback conditions says the opposite of the row: under 15 % means exit 6 and waiting, with no Gemini. The row matches the code. An agent that opens the source waits instead of getting a second opinion. | brief `:11`; `xreview.py:643-646`; `tools/claude-code/skills/external-review/SKILL.md:18` | high | rewrite the pointer: «(`tools/claude-code/skills/external-review/SKILL.md`)» |
| 5 | `tools/claude-code/MODELS.md:42` | «бачить лише уривки `--file`, не репо» | Gemini also receives the `--evidence` files and the `--image` frames. An agent may put a measurement or screenshot there, thinking only `--file` leaves. The free tier uses content to improve Google's products (П7). | `xreview.py:592`, `:609`, `:612`; [pricing](https://aistudio.google.com/docs/pricing), read 01.01.2027 | high | rewrite: «бачить уривки `--file` і `--evidence` та кадри `--image`, не репо» |
| 6 | `tools/claude-code/MODELS.md:155` | «вирок 31.12.2026 — лишаємо Sol: три іспити по 9–10,8 кредита» | The heading at line 144 still says «щоразу — ні». Line 155 and line 36 make Sol part of every `run`. An agent reading the heading may run `--model haiku` only. | `MODELS.md:144` ⟂ `:36`; `handoff_exam.py:98`; `kernel/Lens_governance_CHERGA.md:55` | high | rewrite: append to line 155 «Це замінює «щоразу — ні» з заголовка (24.12): Sol складає кожен `run`.» |

**(б) External claims**

| claim | `file:line` | source + date | verdict |
|---|---|---|---|
| `gemini-4-hydrogen` exists and has a free tier | `MODELS.md:42` | [Gemini pricing](https://aistudio.google.com/docs/pricing), no page date, read 01.01.2027 (first 100k characters) | correct |
| A free external model may train on requests | `MODELS.md:18` | same page | correct for Gemini free tier |
| OpenAI-compatible endpoint and `Authorization` header | `MODELS.md:42` | [OpenAI compatibility](https://aistudio.google.com/docs/openai), no page date, read 01.01.2027 | correct |
| The native Gemini path does not work here | `MODELS.md:42` | depends on this environment's network secret | not verified |
| Sol dollar cost, on a basis of $2 / $0.10 / $10 per 1M | `MODELS.md:36` | [OpenAI pricing](https://developers.openai.com/api/docs/pricing.md), no page date, read 01.01.2027 | price basis correct; $0,36–0,44 is a local measurement |
| «≈ 1 % тижня ChatGPT»; 9–10,8 credits | `MODELS.md:36`, `:155` | local measurements; credits match `handoff_exam.py:98` | not verified externally |
| ≈ 8,5 thousand tokens per plan | `MODELS.md:42` | measurement in another repo | not verified |

**(в) What the checks will miss**

| № | check `file:line` | flaw | why it passes | case that catches it | confidence |
|---|---|---|---|---|---|
| 1 | exam seal, `handoff_exam.py:1201-1216` (line 36: «друга обов'язкова») | `LENS_EXAM_DUO=0` or `LENS_EXAM_CODEX=0` drops Sol even with codex and login present | `duo_ok()` is false (`:82-84`, `:101-105`), so the seal only notes «нема codex чи входу» and passes on Haiku | codex and `auth.json` present, `LENS_EXAM_DUO=0`, clean Haiku mark on HEAD → `state()` should not report Sol as missing codex or login | medium (code reading, not run) |

**(г) Better solutions**

| what | why better | cost | example / source |
|---|---|---|---|
| In rows 36 and 42, keep only who decides and the price; point to `second()` and `SKILL.md` for the fallback conditions | Findings 1, 4 and 5 are all copies of code conditions that drifted or were incomplete | one extra file read when running | row 41 already does this: «ідентифікатор друкує `xreview.py state`» |
| Have the seal name the real reason (`LENS_EXAM_DUO=0` or `LENS_EXAM_CODEX=0`) when Sol is skipped | a deliberate opt-out no longer looks like a missing login | a few lines and one selftest case | `handoff_exam.py:1216` |

**(ґ) Not checked, refuted candidates, assumptions**

- `git diff 842a8363^`, `log` and `blame` were not run: Bash was denied. I took your line list as given, so I could not see what was deleted at those places. «Newer» is judged from dates written in the files.
- No code or selftests were run. No files were changed; the rewrites above are the proposed diff.
- This audit did not run your code or prompts, so it has not measured what any change does on your project. Test each change before you rely on it.
- .env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked.
- Audit journal: I saw no «leave it» decision for these points. Its long lines were only partly read.
- Refuted, `:14`: the «Т5 … §3» pointer holds (brief `:64-69`).
- Refuted, `:18`: the «§6» pointer holds (brief `:104`).
- Refuted, `:36` «≤ $1»: the hard cap is $1 per model (`handoff_exam.py:60`, `:302`), but the measured Haiku plus Sol total stays under $1.
- Refuted, `:42` «поріг < 15 % → запасний»: it matches `xreview.py:643-646`. The script's header at `:17` still says exit 6, which is outside this scope.
- Refuted, `:155`: the Terra substitution and «лише «після»» match `handoff_exam.py:126-137`.
- No verbatim copy of a broader instruction layer was identified on these lines; I did not run a separate grep for copies.

Scope: /home/user/lens-governance/tools/claude-code/MODELS.md
Target model: claude-sonnet-5-6

## Вироки агента (01.01.2027, Світло УЗ S32)

**✓ прийнято 6 · відхилено 0**

- 1 — звірено: `handoff_exam.py` `second()` бере Terra, коли залишок < 15 %
- 2–6 — прийнято за цитатами звіту, код №3 і №5 звірити перед правкою; чекає «так»
