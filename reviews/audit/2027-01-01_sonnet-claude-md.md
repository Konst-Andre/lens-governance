<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2027-01-01 · Sonnet CLAUDE.md -->

**(a) Findings**

| № | `file:line` | Quote | What is wrong (scenario) | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `CLAUDE.md:27` | «продукт на Cloudflare — копія сайту, ескіз — `sandbox`» | The paraphrase drops two conditions of the routing table. A sketch for a Cloudflare product, with no product code yet, matches both branches. A built change in a product that is not on Cloudflare matches neither. «спершу §1-а» recovers the right answer, so the impact is small. | `tools/PREVIEW.md:21-22`: «усе, що вже є кодом продукту»; «коду в продукті ще нема; продукт не на Cloudflare». The full rule is also in the always-loaded `tools/claude-code/PROFILE.md:69`. | medium (text), low (impact) | rewrite the right cell: «`tools/PREVIEW.md` — спершу §1-а «куди» (копія сайту чи `sandbox`); у §2 «квиток → `gh_commit`» тут = `git push`: крок 2 — у `Konst-Andre/sandbox`, крок 6 — у репо продукту» |
| 2 | `CLAUDE.md:27` | «крок «квиток / `gh_commit`» тут = `git push` у `Konst-Andre/sandbox`» | Wording predates this diff. It maps every `gh_commit` to `sandbox`, but step 6 (promotion) uses `gh_commit` to write to the product repo. Read literally, a promoted file goes to `sandbox`. | `tools/PREVIEW.md:38`: «**промоція**: той самий вміст → живий файл у репо проєкту … `gh_commit {blob}`» | low | rewrite; the text in №1 fixes both |

**(b) External claims**

| Claim | `file:line` | Source + date | Verdict |
|---|---|---|---|
| none: line 27 makes no claim about a platform, API, limit, price or model | — | — | no search run |

**(c) What the checks will miss**

| № | Check `file:line` | Defect | Why it passes | Case that catches it | Confidence |
|---|---|---|---|---|---|
| 1 | `tools/claude-code/doc_health.py:26-27`, `:587-601` (M5, M7) | §1-а in `PREVIEW.md` is renamed or removed, and line 27 points nowhere | M5 checks paths. M7 checks `§N` only within one file and skips references to other documents. | Rename the `## §1-а` heading and run `doc_health`: expect no ⚠ for `CLAUDE.md:27`. | medium |
| 2 | `tools/claude-code/hooks/ui-review-gate.sh:150`, `tools/claude-code/hooks/review-remind.sh:106` | On the Cloudflare-copy branch, a link can reach Konst without the «Перед видачею» checklist | The delivery check fires only on `git push` to an origin ending in `/sandbox`. A grep of these two hooks and `lens-hooks.sh` found no `wrangler deploy` or `preview.mjs` trigger. The commit-time UI gate does not cover a deploy made before the commit. | In a product repo with an uncommitted UI change, feed the hooks `npx wrangler@4 deploy`: expect no deny and no reminder. | medium |

**(d) Better solutions**

| What | Why better | Cost | Example / source |
|---|---|---|---|
| none beyond the rewrite in (a) №1 | — | — | — |

**(e) Not checked, rejected candidates, assumptions**

- Rejected: conflict with `CLAUDE.md:22` (synthetic-data sandbox). Line 22 is about preparing data and line 27 about where the preview goes.
- Rejected: conflict with `CLAUDE.md:48` (chat mechanics map to `git`). The two agree.
- Rejected: «копія, дім — профіль» as a separate finding. Line 27 is a paraphrase, not a verbatim copy, and its defect is already №1.
- Rejected: removing «повний текст (у профілі — стиснення)» lost a rule. The profile loads in every session anyway.
- Rejected: «§1-а» is a dead pointer. The heading exists at `tools/PREVIEW.md:17`.
- Outside scope, worth a look: `kernel/Lens_INDEX.md:111` and `tools/ADAPT.md:43` still describe `PREVIEW.md` as a `sandbox`-only cycle.
- Audit journal: my grep of `kernel/Lens_AUDIT.md` showed no decision to keep this line's wording. The matching lines are long and I did not read them in full.
- Not run: `doc_health` and the hooks. Section (c) comes from reading the code.
- Not checked: the `sandbox` repo and the `svitlo-uz` preview scripts. Line 27 makes no claim about their contents.
- Scope: /home/user/lens-governance/CLAUDE.md
- Target model: Claude 5.x family in Claude Code (assumed; the file names no model for its reader)

## Вироки агента (01.01.2027, Світло УЗ S32)

**✓ прийнято 2 · відхилено 0**

- 1, 2 — прийнято, один рядок; чекає «так»
