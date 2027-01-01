<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2027-01-01 · Sonnet tools_PREVIEW.md -->

**(а) Findings**

| № | `file:line` | Quote | Problem / scenario | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/PREVIEW.md:26` | «Дані чутливі — ще й Access (§3 п.8).» | §3 п.8 leads to Access with scope "Previews only". The §1-а copy is a separate worker with `preview_urls:false`, so its `workers.dev` address is that worker's production hostname. A copy of a login-gated site stays public while the agent believes it is protected. Enabling Access also needs «так», which clashes with «без питання» (:21). | `svitlo-uz:tools/preview.mjs:16`; `tools/cloudflare/CLOUDFLARE.md:110`; developers.cloudflare.com/workers/configuration/cloudflare-access (modified 2026-11-02). The page implies but does not state that production is excluded. | high | rewrite: «Дані чи сторінки, які прод віддає лише після входу: Access на самому воркері `<воркер>-preview` зі Scope **All traffic** («Previews only» його адресу не закриває); увімкнення — «так» Konst, до того копію не викладати.» |
| 2 | `tools/PREVIEW.md:21` (and :25) | «агент робить сам, без питання, до викладки» | A product on a worker with real data triggers two rules. §1-а: separate copy, reads prod via `GET /api/*`, no asking. §3 п.8 (:51): preview address of the same worker, enabling needs «так». | `tools/PREVIEW.md:51`; `tools/claude-code/PROFILE.md:69` (real data only behind Access and with «так»); `CLOUDFLARE.md:106-107` gives a third and fourth mechanism. | high | flag (touches an approval gate). Proposed addition to п.8: «Копія §1-а — не цей випадок, якщо `GET /api/*` проду й так відкритий будь-кому без входу; інакше діє цей пункт.» `PROFILE.md:69` would need the same wording. |
| 3 | `tools/PREVIEW.md:25` | «**стала** адреса (іконка й service worker живуть за адресою)» | Contradicts §3 п.1 (:43, new version means new `N`) and §4 (:59). Line 25 exempts only п.5, which implies п.1 still applies to the copy. | `tools/PREVIEW.md:43`, `:59` | high | rewrite the last sentence of :25: «§3 п.1 (нова адреса на кожну версію) і п.5 (service worker вимкнути) — лише для `sandbox`.» |
| 4 | `tools/PREVIEW.md:26` | «зв'язки воркера у штатних Worker Previews ведуть у прод» | Overgeneralized. Previews do not inherit production bindings. Prod is reached through service bindings, Workflows, queues, or any prod resource named in `previews`. An agent may reject Worker Previews for the wrong reason. | developers.cloudflare.com/workers/previews/resources (2026-12-16). The cited issue #153 returned 403. | high | rewrite: «штатні Worker Previews прив'язок із проду не успадковують, але service binding, Workflow чи черга, вказані в `previews` на прод-ресурс, ведуть у прод (developers.cloudflare.com/workers/previews/resources, 16.12.2026)» |
| 5 | `tools/PREVIEW.md:45` | «Важкий клон — частково (`git sparse-checkout set <Проєкт>`).» | Sparse-checkout only limits the working tree. After a normal clone everything is already downloaded, so the clone is no lighter. | git-scm.com/docs/git-sparse-checkout and /git-clone (read 2027-01-01) | high | rewrite: «Важкий клон — частковий із самого початку: `git clone --filter=blob:none --sparse <url>`, тоді `git sparse-checkout set <Проєкт>`.» Partial clone through the session's git proxy is not verified. |
| 6 | `tools/PREVIEW.md:21` | «**копія справжнього сайту на Cloudflare**, тими самими окремими файлами» | A consumer is stale. The Project instruction still sends every build, mockup or stand to `sandbox`. §1-а also does not say what a chat Project without a container should do. | `kernel/Lens_PROJECT_instruction.md:55` «є HTML (білд · мокап · стенд), який Konst має побачити»; `kernel/Lens_INDEX.md:111` | high (stale copy) | flag (outside this file). Add to the instruction: «Продукт на воркері Cloudflare — не сюди: копія сайту, PREVIEW.md §1-а.» |
| 7 | `tools/PREVIEW.md:26` | «після викладки мережа до хвилини віддає стару версію» | A fact with no action. The §1-а route has no "when to send the link" rule, and the §2 and §6 detectors cover only `sandbox`. An agent not using the sample sends the link at once, and Konst judges the old version. | `svitlo-uz:tools/preview.mjs:54` retries the check; the doc has no equivalent rule | medium | add after :26: «**Посилання Konst — лише після звірки:** байти з адреси ≡ локальним файлам; у повідомленні — адреса й версія чи SHA. Викладка в прод — окремий крок за профілем.» |
| 8 | `tools/PREVIEW.md:45` | «під'єднай інструментом `add_repo` з правом push, тоді клонуй» | Dead end when push is refused. In child sessions the classifier rejects `add_repo` with push, and the rule gives no exit. | `tools/claude-code/CLAUDE_CODE.md:308` | medium | add: «Відмовили в push (дитяча сесія) — не обходь: `tools/claude-code/CLAUDE_CODE.md` «Відомі збої».» Also add that file to the list on :6. |
| 9 | `tools/PREVIEW.md:21` | «**продукт на воркері Cloudflare**: старт, рух, вікна, оновлення» | §1 (:12) still says unconditionally «Тому прев'ю кладуться в окреме публічне репо `sandbox`». The §1-а heading mostly resolves this. | `tools/PREVIEW.md:12` | low | flag. Possible text for :12: «Тому ескізи й стенди кладуться в … (куди що — §1-а).» |

**(б) External claims**

| Claim | `file:line` | Source and date | Verdict |
|---|---|---|---|
| Fetching a neighbor worker fails without `global_fetch_strictly_public` | `tools/PREVIEW.md:26` | developers.cloudflare.com/workers/observability/errors, read 2027-01-01 (error 1042, worded as "same zone") | correct on cause and flag; the 404 status for this case is not verified |
| Network serves the old version for up to a minute after deploy | `tools/PREVIEW.md:26` | same page mentions up to about 2 min propagation, but for 404 on new URLs | not verified |
| Worker Previews bindings lead to prod | `tools/PREVIEW.md:26` | developers.cloudflare.com/workers/previews/resources, 2026-12-16 | inaccurate (finding 4) |
| developer-platform issue #153 | `tools/PREVIEW.md:26` | GitHub returned 403; one search did not surface it | not verified |
| Sparse-checkout makes a heavy clone partial | `tools/PREVIEW.md:45` | git-scm.com docs, read 2027-01-01 | wrong (finding 5) |
| Anonymous clone of a public repo works, push needs `add_repo` | `tools/PREVIEW.md:45` | one search, no documentation for `add_repo`; only `CLAUDE_CODE.md:340` | not verified |

**(в) What the check will miss**

| № | Check `file:line` | Defect | Why it passes | Case that catches it | Confidence |
|---|---|---|---|---|---|
| 1 | `svitlo-uz:tools/preview.mjs:30` (`tools/PREVIEW.md:25` says «звіряє байти кожного файла») | A broken manifest on the copy, although §1-а is meant to judge the icon | Every `*manifest.webmanifest` is filtered out, and `check()` never requests the renamed one | Put invalid JSON in `site/public/icons/c21/manifest.webmanifest` and deploy. `worker.mjs:10` should fail the request while the tool still prints ✓. | high by reading; not run |

**(г) Better solutions**

| What | Why better | Cost | Example or source |
|---|---|---|---|
| Show a visible version or hash mark on the stable-address copy | Konst's verdict is tied to a version and an old cached page is obvious | A few lines in the sample tool | `preview.mjs:24` already computes the hash; `tools/PREVIEW.md:59` «Адреса з версією — це і є версія» |
| Try a named Worker Preview instead of a separate `-preview` worker | Stable address per name, "Previews only" Access covers it, Durable Objects are isolated | Each product needs a `previews` block and its own read-only data path, since bindings are not inherited | `CLOUDFLARE.md:107`; developers.cloudflare.com/workers/previews/resources (2026-12-16) |

**(ґ) Not checked, dropped candidates, assumptions**

- Dropped: §5 (:70) Worker Preview vs §1-а. It concerns agent-made pages (`route_page.py:571`), not product code.
- Dropped: :5 still says «сесія LGH-3» for v1.5. It names the origin of the transfer, as in v1.4.
- Dropped: §7 (:79) does not record 2-а (added by `23f59472`). It has no effect on behavior.
- Dropped: the history entry «`sandbox` — для ескізів» omits non-Cloudflare products. It is history, not a rule.
- Dropped: a Pages product falls between rows :21 and :22. The registry (`CLOUDFLARE.md:145-152`) shows no live Pages-only product.
- Dropped: «без питання» vs «так» for Cloudflare settings. Konst's 01.01 decision is carried in `PROFILE.md:69`.
- Dropped: the `GET /api/*` proxy leaking private data. It sends no cookies or headers (`worker.mjs:15`), so it exposes only what prod serves anonymously.
- Audit journal: a targeted grep of `kernel/Lens_AUDIT.md` found no deliberately kept item about §1-а or `add_repo`. The long rows were not read in full.
- Not run: `preview.mjs` and its test (the test was only grepped).
- `git blame` was not run. Some Bash calls were denied, so history comes from `git log` and `git diff`.
- .env files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a prompt or model ID kept in one may not have been checked.

Scope: /home/user/lens-governance/tools/PREVIEW.md
Target model: claude-sonnet-5-6

Sources:
- [Cloudflare Access for Workers](https://developers.cloudflare.com/workers/configuration/cloudflare-access/)
- [Worker Previews resources](https://developers.cloudflare.com/workers/previews/resources/)
- [Worker Previews configuration](https://developers.cloudflare.com/workers/previews/configuration/)
- [Workers errors](https://developers.cloudflare.com/workers/observability/errors/)
- [git-sparse-checkout](https://git-scm.com/docs/git-sparse-checkout)
- [git-clone](https://git-scm.com/docs/git-clone)

## Вироки агента (01.01.2027, Світло УЗ S32)

**✓ прийнято 9 · відхилено 0**

- 1–9 — прийнято; чекає «так»
