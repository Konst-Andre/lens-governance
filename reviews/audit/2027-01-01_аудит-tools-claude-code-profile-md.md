<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · gpt-6.2-sol · high · 2027-01-01 · аудит tools/claude-code/PROFILE.md -->

**Предмет:** `tools/claude-code/PROFILE.md` · ізоляція ОС, shell ✓, тека /home/user/lens-governance · токенів 1932215 · 287 с

## Прохід 1 — репо

### (a) Findings

| № | File:line | Verbatim quote | What is wrong | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| 1 | `tools/claude-code/PROFILE.md:7` | `**v36** · 01.01.2027 · аудит класу 2 — 29.12.2026` | The current-version header gives a completed audit date while v36 carries class-2 debt. The December entry covers v34 and records the resulting v35 fixes. | `kernel/Lens_AUDIT.md:180`; `git log` shows `caa46e8d` introduced v36 after `00c140c7`. The guard already accepts `борг` at `tools/claude-code/hooks/profile_parts.py:65`. | High | Rewrite the first sentence as `> версія: **v36** · 01.01.2027 · аудит класу 2 — борг.` |
| 2 | `tools/claude-code/PROFILE.md:69` | «Продукт на Cloudflare — проба до викладки» | The new trigger is the hosting provider. A documentation-only change can now trigger a site copy, and a site hosted on the provider’s static service falls into the Worker workflow even though the cited procedure applies to Worker-hosted sites. | `tools/PREVIEW.md:10`, `tools/PREVIEW.md:19–22`, `../svitlo-uz/CLAUDE.md:10`; the removed device-verdict trigger is in `00c140c7:tools/claude-code/PROFILE.md:69`. | High | Rewrite the routing clause as «Коли я маю судити HTML на пристрої, для готового коду сайту на Cloudflare Workers роблю пробу за `lens-governance:tools/PREVIEW.md` §1-а. Ескіз без коду продукту або сайт без воркера — у `sandbox` за §2.» |
| 3 | `tools/claude-code/PROFILE.md:69` | «без запису в прод; роблю сам, без питання» | First use may require a hosting configuration change. An agent can read the new autonomy clause as permission to enable a preview trigger or change access because production content stays untouched. The recorded decision distinguishes using the preview from changing hosting settings. | `kernel/Lens_AUDIT.md:85`; `tools/cloudflare/CLOUDFLARE.md:104–110`; `tools/claude-code/PROFILE.md:51`. | High | Rewrite the autonomy clause as «Готовою ізольованою ціллю користуюся сам, без запису в прод. Зміни налаштувань хостингу й доступу — лише з моїм «так».» |
| 4 | `tools/claude-code/PROFILE.md:69` | «копія справжнього сайту окремими файлами» | Two sessions can verify different builds at the same preview address. If the second publishes before the user opens the first report, the first link now presents a different build. The Cloudflare route provides no rule for holding the address through the verdict. | `tools/PREVIEW.md:25` specifies a stable address. `../svitlo-uz/tools/preview.mjs:14–17` and `:40–47` at `36bcd95` deploy to one named target and check it immediately afterward. | High | Add «У звіті даю адресу й ідентифікатор звіреної збірки. Поки чекаю на вирок, цю пробу за тією самою адресою не замінюю без узгодження.» |
| 5 | `tools/claude-code/PROFILE.md:77` | «Прилад, проба чи перевірка, що страхує від моєї ж помилки» | A new shared gate or a full gate run can fit the exception because neither necessarily changes product behavior, spend, or data. The same profile requires approval before code, and the core limit rule reserves the decision to run full gates. | `tools/claude-code/PROFILE.md:28`, `:50`, `:66`; `tools/claude-code/CLAUDE_CODE.md:344`. | High | Rewrite the added sentence as «У межах дозволеної роботи потрібні прилади, проби й перевірки запускаю сам і показую в «Зроблено». Чинні межі згоди на новий код, важкі прогони й зміни інфраструктури діють.» |

### (b) External claims

| Standalone claim | File:line and verbatim quote | Source and page date | Verdict |
|---|---|---|---|
| A serverless host can serve a multi-file copy of a site at a separate preview address without deploying it to production. | `tools/claude-code/PROFILE.md:69` · «копія справжнього сайту окремими файлами на Cloudflare, без запису в прод» | — | не перевірено |
| The repository used to publish public previews is anonymously readable. | `tools/claude-code/PROFILE.md:69` · «Sandbox публічний» | — | не перевірено |
| An account-hosted static site can serve a project’s files under a repository-specific URL prefix. | `tools/claude-code/PROFILE.md:69` · `https://konst-andre.github.io/sandbox/<репо>/<файл>_vN.html` | — | не перевірено |
| The static-site host exposes a successful deployment status tied to the source commit. | `tools/claude-code/PROFILE.md:69` · «у чат лише після зеленого деплою Pages + SHA» | — | не перевірено |
| An identity-aware access policy can require sign-in on a worker’s preview URL. | `tools/claude-code/PROFILE.md:69` · «preview-адресою воркера за входом Cloudflare Access» | — | не перевірено |

### (c) What the checks miss

| № | Check and verbatim quote | Defect | Why it passes | Case that catches it | Confidence |
|---|---|---|---|---|---|
| 1 | `tools/claude-code/hooks/profile_parts.py:65` · `\d\d\.\d\d\.\d{4}` | The version guard accepts an impossible release date. | `version_ok` checks digit shape at `:76`. | Change only the release date to `31.02.2027` in an in-memory fixture. Expect rejection. | High |
| 2 | `../svitlo-uz/tools/preview.mjs:30` · `!f.endsWith('manifest.webmanifest')` | The preview can serve a manifest with the wrong launch URL and still pass the live read-back. | The working-tree verifier excludes manifests. The committed verifier at `36bcd95:tools/preview.mjs:22` also omits them. | Mock the served manifest with a changed `start_url` and matching ordinary assets. Compare the manifest with the source while allowing the documented name changes. | High |
| 3 | `tools/claude-code/hooks/ui-review-gate.sh:177` · `if not tops: return None` | The pre-publication UI check accepts an unreviewed Worker preview. | The publication check recognizes a push to the sandbox remote. The separate commit check exits early for the preview launcher at `:211`. | Feed the hook a synthetic Bash event for the preview launcher with a changed HTML fixture and no review mark. Assert a review requirement without running or deploying the launcher. | High |
| 4 | `tools/claude-code/hooks/stop_join.py:99` · `if n > 1: out.append` | Draft validation accepts a completed safeguard under `💡 Пропоную`. | `form()` checks heading count and order at `:95–100`. It does not inspect the work item’s classification. | Move a completed local verification from `Зроблено` to an otherwise valid `💡 Пропоную` block. Expect a placement warning. | High |

### (d) Better solutions

| What | Improvement | Cost | Repo example |
|---|---|---|---|
| Keep the preview trigger in the profile and route both session types to the canonical procedure. | Hosting choices, publication steps, and access conditions can evolve in one place. | One targeted read per preview task and a pointer update when Project resumes. | `CLAUDE.md:16`, `:27`; `tools/ADAPT.md:54`. |
| Store a preview receipt with the reviewed build identity and use it when recording the device verdict. | The verdict stays attributable after the stable PWA address is reused. | One receipt per publication and a build identity check when recording the verdict. | `tools/PREVIEW.md:34–37` already binds sandbox publication and promotion to the reviewed content. |

### (e) Unverified and rejected candidates

- Static, read-only audit of the three changed lines since `00c140c7`. No files changed. No hooks, deploys, or device tests ran. Online verification requires a separate pass.
- **Project consumer.** `kernel/Lens_PROJECT_instruction.md:54–59` still routes previews through the sandbox. An active-session defect was unverified. `tools/claude-code/PROFILE.md:19` pauses Project and calls for a passport check on return. At reactivation, check the installed Instructions against `tools/PREVIEW.md` §1-а.
- **Sensitive data authorization.** The candidate that all live data can be published without approval is defeated by the explicit Access and consent clause at `tools/claude-code/PROFILE.md:69` and by `tools/PREVIEW.md:51`. Live access settings were unavailable.
- **Duplicate and size limit.** No verbatim copy of the changed rules was found in `CLAUDE.md`. The source-derived lengths were 8,469 and 5,277 characters against the standalone checks at `tools/claude-code/hooks/profile_parts.py:83–84`; live merged delivery was outside this pass.
- **Prior history-suffix regression.** The exact lowercase `v33` mutation from the December audit is now covered by `tools/claude-code/hooks/profile_parts.py:76` and `:92`.

Scope: /home/user/lens-governance/tools/claude-code/PROFILE.md  
Target model: Claude Code and claude.ai Project agents, model versions unspecified.

## Прохід 2 — світ (✓ 73 с)

| Claim | Official source URL and page date | Verdict | What the text should say instead |
|---|---|---|---|
| A serverless host can serve a multi-file copy at a separate preview URL without deploying it to production. | [Cloudflare Workers Previews](https://developers.cloudflare.com/workers/previews/) and [Static Assets](https://developers.cloudflare.com/workers/static-assets/), both updated 2026-11-30 | вірно | Deploy the site’s HTML, CSS, JavaScript, and images to a Cloudflare Workers Preview. It serves those files at its own URL without deploying them to production. |
| The repository used to publish public previews is anonymously readable. | [GitHub repository](https://github.com/konst-andre/sandbox), undated, checked 2027-01-01 | вірно | The `sandbox` repository is public. Anyone can browse its committed files without signing in. |
| An account-hosted static site can serve files under a repository-specific URL prefix. | [GitHub Pages URL documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#types-of-github-pages-sites), undated. [Sandbox deployment run](https://github.com/Konst-Andre/sandbox/actions/runs/53161675724), 2027-01-01 | вірно | The GitHub Pages deployment lists `https://konst-andre.github.io/sandbox/` as its base URL. Append the file’s path in the published output. The nested preview file could not be verified directly. |
| The static-site host exposes deployment success tied to the source commit. | [Sandbox deployment run](https://github.com/Konst-Andre/sandbox/actions/runs/53161675724), 2027-01-01. [GitHub deployment history docs](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/view-deployment-history), undated | вірно | Share the preview link in chat only after the Pages deployment for the intended commit succeeds. Include the commit SHA and the run link. For example, run `#185` shows `Success` for `d05ab1a`. |
| An identity-aware access policy can require sign-in on a Worker’s preview URL. | [Cloudflare Access for Workers](https://developers.cloudflare.com/workers/configuration/cloudflare-access/#protect-one-worker), updated 2026-11-02 | вірно | Enable Cloudflare Access in **Previews only** mode for the Worker and allow the intended reviewers. Confirm that the preview URL prompts signed-out visitors to authenticate. |

### Better solutions

1. **Private previews with a backend.** Use Cloudflare Workers Previews with Access, bind the preview to separate staging resources, and share the deployment-specific URL so reviewers see the same build. [Worker Previews](https://developers.cloudflare.com/workers/previews/) · [Resource isolation](https://developers.cloudflare.com/workers/previews/resources/) · [Access](https://developers.cloudflare.com/workers/configuration/cloudflare-access/)
2. **Static previews with a dedicated URL per build.** For an existing Cloudflare Pages project, deploy from a non-production branch and share the hash-based deployment URL. It points to that build for as long as the deployment is retained. [Cloudflare Pages preview deployments](https://developers.cloudflare.com/pages/configuration/preview-deployments/#preview-aliases)
3. **Keep GitHub Pages and verify the published file before sharing.** After the deploy job succeeds for the expected SHA, have CI request the exact preview URL and check for the expected page content. Include the URL, full SHA, and run link in the handoff. [GitHub Pages custom workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)

## Вироки агента (01.01.2027, Світло УЗ S32)

**✓ прийнято 4 · відхилено 1**

- 1 — прийнято: шапка каже «аудит 29.12», а версія новіша
- 2, 3, 4 — прийнято разом із Sonnet 1–3
- 5 — відхилено в такому вигляді: текст вертає питання на кожен прилад, а Konst 01.01.2027 сказав робити; дірку з правилами й порогами закриває Sonnet 5
