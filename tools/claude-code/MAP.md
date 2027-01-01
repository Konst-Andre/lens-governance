<!-- живе доки: Konst хоче бачити, які машини стережуть роботу агента і коли (MAP-1, QR CC-25, 20.12.2026, строк 23.12.2026). Реєстр гачків з подробицями — `tools/claude-code/CLAUDE_CODE.md` «Гачки»; тут — лише карта для людини. Змінився гачок чи прилад — рядок тут тим самим комітом (сторож — `doc_health` M23 бачить сам файл, не його повноту). -->
# Карта машин — що стереже агента і коли

> Для Konst. Одна картина: **момент сесії → машина → що ти бачиш**. Подробиці кожної машини — у шапці її файла; реєстр гачків — `tools/claude-code/CLAUDE_CODE.md` «Гачки».

> Звідки уточнення порядку: рецензія Sol `reviews/xreview/2026-12-20_перевір-map-md-диспетчер-lens-hooks-sh-порядок-г.md` — прийняте застосовано `881c65b6`.

## Схема

```mermaid
flowchart TD
  S([Старт сесії]) --> S1[start_facts: «перший хід»<br/>гілка · самері · іспит фоном]
  S1 --> S2[env_check кожного репо<br/>doc_health · frame_check · core_sync · deadlines<br/>+ core_sync start · xreview setup · review_store]
  S2 --> S3[профіль частинами · навички<br/>selftest усіх гачків фоном]
  S3 --> K([Твоє повідомлення])
  K --> K1[handoff-remind · env-remind: пам'ять / аркуш середовища<br/>konst-miss: «не побачив» — вада?<br/>promise-guard: відкриті «НЕ ЗРОБЛЕНО»<br/>route-remind: маршрут · ctx_watch: контекст і ліміти]
  K1 --> A([Крок агента: запис чи команда])
  A --> A1[по черзі, перший, що відповів, зупиняє решту:<br/>secret-guard → run-guard → brief-guard<br/>→ ui-guard: пошук в інтернеті перед кроком форми<br/>→ (гейти коміту, див. нижче) → rules-guard останнім]
  A1 --> C([Коміт])
  C --> C1[commit-gate: гейт Lens_validate ✗ 0<br/>selftest приладів · храповик розмірів<br/>ui-review-gate · git pre-commit по індексу]
  C1 --> P([Після коміту])
  P --> P1[review-remind + brief-guard одним повідомленням;<br/>інакше handoff-remind, інакше env-remind<br/>ctx_watch: контекст після коміту]
  P1 --> E([Кінець ходу])
  E --> E1[по черзі, перший, що відповів, зупиняє решту:<br/>memory-guard → handoff-remind → promise-guard<br/>→ konst-miss → rejected-guard → plan-web: план без пошуку / Sol]
  E1 --> K
  K1 -. поріг контексту .-> R([Ревізія])
  R --> R1[handoff_check revision: десятки перевірок<br/>(число — на печатці)<br/>doc_drift: Haiku звіряє описи<br/>konst_words: твої слова мають слід?]
  R1 --> X[handoff_exam: іспит нового агента<br/>Haiku і Sol удвох · doors — агент іншого продукту]
  X --> Z([Стиснення])
  Z --> Z1[precompact_guard: не пускає без ревізії<br/>postcompact_check: факти після стиснення]
  Z1 --> K
  A -. вилка форми, кадр, новий прилад .-> SOL[xreview: Sol — друга думка<br/>--image: бачить кадри]
```

## Що ти бачиш і коли

| момент | машина | що ти бачиш | файл |
|---|---|---|---|
| старт | `env_check` · `doc_health` · `frame_check` · `core_sync` · `deadlines` | рядки ⚠ / ✗ першими в звіті після «що ти побачиш»; строки (`MAP-1` 23.12) | `tools/env_check.sh` · `tools/claude-code/doc_health.py` · `tools/claude-code/frame_check.sh` · `tools/claude-code/core_sync.py` · `tools/claude-code/deadlines.py` |
| старт, **перед** `env_check` | `start_facts` | «перший хід» — команди агентові, не тобі | `tools/claude-code/start_facts.py` |
| кожне твоє повідомлення | `ctx_watch` | маркер наприкінці відповіді: контекст · ліміти · кеш | `tools/claude-code/hooks/ctx_watch.py` |
| кожне твоє повідомлення | `handoff-remind` · `env-remind` · `konst-miss` · `promise-guard` · `route-remind` | пам'ять перед переїздом чи аркуш середовища (на твоє прохання); на «не побачив» — виправлення з тестом, не обіцянка; відкриті «НЕ ЗРОБЛЕНО» щоходу; блок «Маршрут» | `tools/claude-code/hooks/` |
| перед записом чи командою (за порядком, перший, що відповів, зупиняє решту) | `secret-guard` · `run-guard` · `brief-guard` · `ui-guard` · … · `rules-guard` останнім | нічого — агента зупиняє, доки не знайде практику в інтернеті, не прибере секрет, не оновить бриф | `tools/claude-code/hooks/` |
| коміт | `commit-gate` (гейт `Lens_validate` ✗ 0, selftest, розміри) · `ui-review-gate` (UI без позначки огляду; позначки не дасть і технічному шуму в новому тексті — `text_noise.mjs`) · git pre-commit `commit_files.py` (по індексу) | нічого — коміт з ✗ чи UI без огляду не проходить | `tools/claude-code/hooks/commit-gate.sh` · `tools/claude-code/hooks/commit_files.py` · `tools/claude-code/hooks/ui-review-gate.sh` · `kernel/Lens_validate.py` |
| коміт щосесійного файла (`CLAUDE.md` будь-якого продукту) | `always_judge` (Haiku, ≈ $0,003) | ✗ «п. 20»: переказ профілю, історія чи лічба, що відстане, — цитатою | `tools/claude-code/always_judge.py` |
| коміт: нова картинка, шрифт чи вшитий файл | `asset_same` (п. 21 сторожа `commit_files.py`) | до 02.01.2027 — ⚠ «ресурс без джерела», далі коміт зупинено, доки не записано, звідки він | `tools/claude-code/asset_same.py` |
| коміт і заява «рецепт готовий» | `cookbook_build` (сторож `commit_files.py`; `promise-guard` у кінці ходу) | ✗ — рецепт із готовим кодом без печатки збірки: агент спершу збирає порожній застосунок за текстом рецепту; сліпа збірка моделлю (`blind`) коміту не спиняє — каже словом у `check` | `tools/claude-code/cookbook_build.py` |
| після коміту | `review-remind` — коміт змінив `.html` / `.css` без позначки огляду UI чи видачі цього вмісту | рядок «коміт UI обійшов огляд» — нагадування, не заборона | `tools/claude-code/hooks/review-remind.sh` |
| після коміту | `handoff-remind` · `env-remind` (лише коли `review-remind` і `brief-guard` мовчать) · `ctx_watch` (на перетині порога ревізії — після будь-якого інструмента) | агент дописує самері §0/§1; ⚠ «контекст ≥ порога ревізії» | `tools/claude-code/hooks/handoff-remind.sh` · `tools/claude-code/hooks/env-remind.sh` · `tools/claude-code/hooks/ctx_watch.py` |
| кінець ходу (за порядком, перший зупиняє решту) | `memory-guard` → `handoff-remind` → `promise-guard` → `konst-miss` → `rejected-guard` → `plan-web` | пам'ять не записано · «сказав — перевір» · прийняте 💡 без «Підсилення» · відхилена ідея вдруге · план без пошуку чи без Sol — агент доробляє | `tools/claude-code/hooks/` |
| поріг контексту | `handoff_check revision` | рядок печатки «ревізія ✓ · HEAD … · ✗ 0» — як є, не словами агента | `tools/claude-code/handoff_check.py` |
| ревізія, фоном | `doc_drift` · `konst_words` (Haiku, копійки) | ⓘ / ⚠: опис відстав від коду; твоє слово без сліду в комітах | `tools/claude-code/doc_drift.py` · `tools/claude-code/konst_words.py` |
| перед стисненням | `handoff_exam` (Haiku + друга модель — `DUO`); `handoff_exam.py doors` — окремою командою, не частиною звичайного іспиту | «незрозуміло K» — що новий агент не зрозуміє; «двері: K з N» — чи знайде агент іншого продукту нове в ядрі (фонова звірка нових файлів — `doc_drift doors` з ревізії); «запуск ✓ / ✗» (`handoff_exam.py use <прилад>`, завдання — `tools/claude-code/handoff_exam_use.md`) — чи він його справді запустить; для нового приладу ядра без цього іспиту ревізія друкує ⓘ | `tools/claude-code/handoff_exam.py` |
| стиснення | `precompact_guard` · `postcompact_check` | стиснення відкладено, доки ревізія не ✓; після — факти з репо, не з переказу | `tools/claude-code/hooks/` |
| вилка, кадр, новий прилад | `xreview` (Sol; ліміт чи нема входу — запасний Gemini, лише уривки) | звіт у `reviews/` з вироками агента; `--image` — рецензент бачить кадри | `tools/claude-code/xreview.py` |
| новий файл ядра | `doc_health` M23 · `handoff_check` (8в) | ⚠ «файл ядра без дверей»; «кандидат у бриф», коли рішення розсипане й по репо продукту | `tools/claude-code/doc_health.py` · `tools/claude-code/handoff_check.py` |

**Як це зареєстровано.** Один диспетчер `tools/claude-code/hooks/lens-hooks.sh` на дев'ять подій у `~/.claude/settings.json` сесії (SessionStart · UserPromptSubmit · PreToolUse · PostToolUse · PostToolUseFailure · Stop · SubagentStop · PreCompact · SessionEnd): порядок машин і «перший, що відповів, зупиняє решту» (крім Stop: там усі суди — одним block, `REPORT-1`) — у ньому, не в налаштуваннях. Звірено 20.12.2026 і 01.01.2027: PostToolUseFailure · SubagentStop · SessionEnd диспетчер приймає й нічого не робить; `postcompact_check` працює на SessionStart з `source=compact`. `.claude/settings.json` самого репо тримає лише хук старту репо.

**Нюанси порядку (звірка Sol 20.12.2026, перевірено в диспетчері).**
- Перед інструментом: `Read` · `Grep` · `Glob` — працює лише `rules-guard`; `Write` · `Edit` · `Bash` — ланцюг `secret-guard` → `run-guard` → `brief-guard` → `ui-guard` → `commit-gate` → `ui-review-gate gate` (на коміт і на `git push` у sandbox) → `review-remind stand` → `rules-guard`; перша відповідь зупиняє решту, тож `rules-guard` на коміті часто не доходить.
- Крім гачків Claude Code, на самому `git commit` стоять git-гачки `pre-commit` (файли за індексом) і `commit-msg` (трейлер `Claude-Session:`) — ставить `commit_files.py install` на старті.
- Після будь-якого інструмента (не лише коміту) диспетчер додає `held` — повідомлення, що автостиснення відкладено; `brief-guard post` може відповісти сам, без `review-remind`.
- На твоє повідомлення основний текст дає перший з `handoff-remind` → `env-remind` → `konst-miss`; `konst-miss yes` / `word`, `held`, відкриті «НЕ ЗРОБЛЕНО», маршрут і `ctx_watch` додаються поруч.
- `SessionStart` з `source=resume` / `fork`: `kpull`, хуки репо, фоновий selftest і WebKit встигають, а `start_facts`, `env_check` і профіль — ні.
- Ревізію запускає не лише поріг контексту: ще й твоє «ревізія» (`handoff-remind`) і `ctx_watch` після коміту; ручний `/compact` без ✓ зупиняє `precompact_guard`, автостиснення — лише відкладає (за порогом і числом спроб).

**Твої руки в цій карті** — лише рішення: «так» на крок, вирок на пристрої, Merge. Решту машини або роблять, або зупиняють агента.
