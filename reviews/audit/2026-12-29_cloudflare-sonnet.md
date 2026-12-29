<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · medium · 2026-12-29 · lens-governance:tools/cloudflare/CLOUDFLARE.md -->

**(a) Findings**

| № | `file:line` | Quote | What is wrong | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/cloudflare/CLOUDFLARE.md:69` | «`sw.js`, що кладе файли в кеш одним `addAll`, тоді просто візьме їх наступного разу» | **False in SPA mode, which п.9 (l.81) prescribes for new sites.** Scenario: a deploy is still propagating and `addAll` asks for a new file from a location that lacks it. The answer is 200 `text/html`, not 404. `addAll` accepts it and caches the app page under the file's name. It does not "take the file next time"; the bad entry stays until that cache is replaced. A status-only "several rounds" check also reads all-green. This contradicts п.22 (l.132) and l.63 («за ВМІСТОМ, не кодом»). | `CLOUDFLARE.md:81`, `:132`. [SPA routing](https://developers.cloudflare.com/workers/static-assets/routing/single-page-application/) (updated 2026-10-12; read 2026-12-29): a missing asset returns `/index.html` with 200. [Version skew](https://developers.cloudflare.com/workers/versions-and-deployments/version-skew/) (2026-11-12): the response to a missing file depends on fallback settings. [`addAll`](https://developer.mozilla.org/en-US/docs/Web/API/Cache/addAll) (2025-06-24): rejects only on non-2xx (or bad scheme), no `Content-Type` check. Not reproduced live. | High | Rewrite l.69, text below |

New text for l.69:

```
   Судити «усі файли на місці» — кількома колами запитів, не одним, і за `Content-Type`/вмістом, не лише кодом: у SPA-режимі (п.9) відсутній файл — 200 `text/html` (п.22).
   `sw.js` з одним `addAll` на 404 не встановиться і візьме файли наступною спробою; на 200 `text/html` — покладе в кеш сторінку замість файла: перевіряй тип перед записом (`fetch` → перевірка → `put`) або віддавай 404 за п.22.
```

**(b) External claims**

| Claim | `file:line` | Source + date | Verdict |
|---|---|---|---|
| New assets can 404 right after a deploy | `CLOUDFLARE.md:67` | Version skew page, 2026-11-12 | Correct as a mechanism |
| The window lasts ≈ 3 min; counts 7/112, 3/135, 0/135 | `CLOUDFLARE.md:67-68` | Same page says changes reach every location in "up to a few seconds" | Not verified. It is the repo's own dated measurement; the docs give a much shorter figure |
| Old files do not 404 | `CLOUDFLARE.md:67` | Same page | Not verified for renamed or removed files. Holds only for files present in both versions |
| `addAll` fails on a 404 | `CLOUDFLARE.md:69` | MDN `addAll`, 2025-06-24 | Correct |
| A failed install is retried next time | `CLOUDFLARE.md:69` | One search, no direct statement | Not verified |

**(c) What the check would miss**

| № | Check `file:line` | Defect | Why it passes | Case that catches it | Confidence |
|---|---|---|---|---|---|
| 1 | `CLOUDFLARE.md:69` «кількома колами запитів» | Files are still missing at another Cloudflare location | All rounds from one cloud session may hit one location; the version skew page says testing one location proves nothing about the others | Green rounds from the session while a phone on another network gets 404 for the same URL | Medium-low |

**(d) Better solutions**

| What | Why better | Cost | Source |
|---|---|---|---|
| Cite the version skew page at l.67 and keep the measurement as the observed upper bound | A reader can tell documented behaviour from a single measurement | One line | [Version skew](https://developers.cloudflare.com/workers/versions-and-deployments/version-skew/), 2026-11-12, read this pass |

**(e) Not checked, and rejected candidates**

- **Not run:** no live deploy or service worker reproduction. To check finding 1, `curl -I` a nonexistent `.js` on an SPA-mode worker that has no script, and expect 200 `text/html`.
- **Denied command:** one Bash command (reading п.9–22 and grepping) was refused by the permission mode. I used Read and Grep instead.
- **Rejected, no limit on "repeat the measurement":** l.67 gives ≈ 3 min, so failures after that point to looking for the cause.
- **Rejected, conflict with the l.65 live ≡ `main` detector:** the wave note is about new files returning 404. Stale content in changed files during the window is possible, but I have no evidence it happened.
- **Rejected, copy of a more general layer:** a grep for `addAll` in `kernel/` and `tools/` found only the cookbook's iOS precache advice (`Lens_iOS_cookbook_1_platform.md:1053`), which is a different rule.
- **Audit journal:** I found no entry in `kernel/Lens_AUDIT.md` for `a9333de9` or this 404 note. The commit message classes it «клас 0», although l.68–69 tell the agent what to do. Flagged for the orchestrator, not counted as a finding.
- Scope: /home/user/lens-governance/tools/cloudflare/CLOUDFLARE.md (lines 67–69 only, diff `fbd859fc`..working tree)
- Target model: Claude 5 family agent sessions (assumed)

## Вироки агента (29.12.2026, кожна звірена з кодом)

| № | вирок | що зроблено |
|---|---|---|
| a1 | прийнято — справжня помилка | у SPA-режимі відсутній файл — 200 `text/html`, і `addAll` кладе в кеш сторінку замість файла |
| c1 | відхилено | інший вузол мережі з однієї сесії не перевірити; хвиля ≈ 3 хв уже записана |
