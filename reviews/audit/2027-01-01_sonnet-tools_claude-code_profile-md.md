<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · claude-sonnet-5-6 · high · 2027-01-01 · Sonnet tools_claude-code_PROFILE.md -->

**(a) Findings**

| № | `file:line` | Quote | What is wrong (scenario) | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/PROFILE.md:69` | «копія справжнього сайту окремими файлами на Cloudflare, без запису в прод; роблю сам, без питання» | The data rule (Access plus Konst's «так», otherwise synthetic data) is written only for the sandbox branch. The Cloudflare copy reads production data at a public, permanent address. For a product whose `GET /api/*` returns names or addresses, the agent publishes them without asking. It also conflicts with «прев'ю з ними лише preview-адресою воркера за входом Cloudflare Access і з моїм «так»» on the same line. | `svitlo-uz:tools/preview/worker.mjs:13-16` proxies GET to prod. `svitlo-uz:tools/preview.mjs:16` sets `workers_dev:true` with no Access. `tools/PREVIEW.md:26` «Дані чутливі — ще й Access» did not reach the profile. Cloudflare docs, 2026-12-16: these URLs are public when enabled. | High | rewrite, text A |
| 2 | `tools/claude-code/PROFILE.md:69` | «Продукт на Cloudflare — проба до викладки» | The trigger was lost. The old line applied to HTML that Konst must see before a verdict. Now any release of a Cloudflare product, even a backend or typo fix, reads as needing a preview copy. The «продукт не на Cloudflare» branch has no trigger either. | `git diff 00c140c7` removes «HTML, який я маю побачити до вироку (білд, стенд, мокап)». `tools/PREVIEW.md:19` still scopes the table by «що судить Konst». | High | rewrite, text A |
| 3 | `tools/claude-code/PROFILE.md:69` | «→ посилання … у чат лише після зеленого деплою Pages + SHA» | The Cloudflare branch has no exit. It does not say to send a link, or to check first that the address serves these files. The delivery condition covers only sandbox, so an agent can deploy and send nothing, or send a link to a stale version. | `tools/PREVIEW.md:26`: the network serves the old version for up to a minute after deploy. The §2 cycle is headed `sandbox` only. | Medium | rewrite, text A |
| 4 | `tools/claude-code/PROFILE.md:69` | «Продукт на Cloudflare — проба до викладки» | The branch needs a container with wrangler, so it works only in Claude Code, but it has no (CC) mark. Line 8 says single-door mechanics are marked. The impact is small while Project is unused (line 19). | `svitlo-uz:tools/preview.mjs:43` runs a local `wrangler deploy`. A grep of `tools/CHAT_TOOLS.md` shows no deploy tool. | Medium | rewrite, text A |
| 5 | `tools/claude-code/PROFILE.md:77` | «не міняє продукт, гроші, дані, — не 💡: роблю й показую зробленим» | The exemption omits rules, thresholds and what Konst sees. A new blocking or nagging check changes none of «продукт, гроші, дані», so the agent builds it without «так». Line 66 requires «так» first for exactly those changes. | Line 66: «міняється правило, поріг, який обрав Konst, чи те, що він бачить, або не певен — спершу «так»». | Medium | rewrite, text B |
| 6 | `tools/claude-code/PROFILE.md:77` | «страхує від моєї ж помилки» | It is ambiguous whose mistake this is. Earlier on the same line, «мій час» means Konst. Here «моєї» means the agent. | The same line, «гроші, ліміти, мій час», against commit `caa46e8d` «прилад-страховка». | Medium | rewrite, text B |

**Text A** replaces the start of line 69, up to «Ескіз без коду продукту…». The rest of the line stays.

> · Я маю побачити щось до вироку. Продукт на Cloudflare (CC) — проба до викладки: копія справжнього сайту окремими файлами на Cloudflare, без запису в прод; роблю сам, без питання (lens-governance:tools/PREVIEW.md §1-а); посилання в чат — лише після звірки, що адреса віддає саме ці файли. Адреса копії публічна: якщо вона віддає реальні дані (імена, адреси) — лише за входом Cloudflare Access і з моїм «так», інакше дані синтетичні.

**Text B** replaces the last sentence of line 77.

> Прилад, проба чи перевірка, що страхує від помилки агента й не міняє продукт, гроші, дані, правило, поріг чи те, що я бачу, — не 💡: роблю й показую зробленим (Konst 01.01.2027); не певен — 💡 і чекаю «так».

**(b) External claims**

| Claim | `file:line` | Source and date | Verdict |
|---|---|---|---|
| A worker preview address can sit behind Cloudflare Access | `tools/claude-code/PROFILE.md:69` | [Cloudflare Previews docs](https://developers.cloudflare.com/workers/configuration/previews/), modified 2026-12-16 | Correct |
| The copy's address is public unless protected (basis for finding 1) | `tools/claude-code/PROFILE.md:69` | Same page, plus the code cited in finding 1 | Correct |
| Sandbox is public, and Pages deploys before the link works (unchanged text) | `tools/claude-code/PROFILE.md:69` | — | Not verified |

**(c) What the checks will miss**

| № | Check `file:line` | Defect | Why it passes | Case that catches it | Confidence (by reading) |
|---|---|---|---|---|---|
| 1 | `tools/claude-code/hooks/ui-review-gate.sh:150` | An unreviewed UI reaches Konst through the Cloudflare copy | The gate matches only an origin ending in `/sandbox`. A grep of the hooks finds no handling of `wrangler` or `preview.mjs`. | Change the UI, run `node tools/preview.mjs`, send the link. No review mark is asked for. | High |
| 2 | `svitlo-uz:tools/preview.mjs:22` | A stale or wrong icon, image, font or manifest on the copy | Only `index.html`, `sw.js`, `version.json` and release js/mjs/css are compared. `tools/PREVIEW.md:25` claims every file is checked. | Serve an old icon PNG and run `--check`: it should fail but stays ✓. | High |
| 3 | `tools/claude-code/hooks/profile_parts.py:65-76` | The profile text changes but line 7 keeps the old version | The test checks only the line's format and the absence of history. | Edit line 77, leave v36, run `profile-test`: it stays green. | High |

**(d) Better solutions**

| What | Better than now | Price | Example |
|---|---|---|---|
| `preview.mjs` requires the same review mark as sandbox before it deploys | Closes (c)1 mechanically instead of relying on memory | One condition plus a selftest per product | `tools/PREVIEW.md:32`, `ui-review-gate.sh issue <файл>` |

**(e) Not checked, and rejected candidates**

- **`profile-test` not run:** the command was denied. The size limit after the longer lines 69 and 77, and after texts A and B, is unverified. Run `bash tools/claude-code/hooks/lens-hooks.sh profile-test`.
- **Line 7, audit date 29.12 under v36, rejected:** the date is visibly older than the version, and commit `caa46e8d` records the audit debt. When applying this audit, update the date and add a v36 row to `kernel/Lens_AUDIT.md`, which has none now.
- **«роблю сам» against line 51 (consent for prod), rejected:** a separate preview worker is not prod, and line 69 forbids writes to prod.
- **«роблю сам» and «роблю й показую» against lines 41 and 50, rejected:** both are explicit permissions, and line 50 still requires the microscope step when consent is delegated.
- **Outside scope, for the owner of `tools/PREVIEW.md`:** §3 п.8 names a Worker preview URL, while §1-а uses a separate `-preview` worker.
- **Cloudflare Pages products:** I did not check whether any active product is still on Pages, where the Worker sample would not fit.
- Scope: /home/user/lens-governance/tools/claude-code/PROFILE.md (lines 7, 69, 77 and their conflicts with the rest of the file)
- Target model: Claude 5 family (assumed; the profile does not pin one)

Sources: [Cloudflare Previews docs](https://developers.cloudflare.com/workers/configuration/previews/)

## Вироки агента (01.01.2027, Світло УЗ S32)

**✓ прийнято 6 · відхилено 0**

- 1–6 — прийнято: рядки «ПРЕВ'Ю» і «💡» звузили зайве; чекає «так»
