# Звіти моделей — карта

> живе доки: репо кличе інші моделі. Прилад — `lens-governance:tools/claude-code/review_store.py`.
> Рядок на звіт. «де» — файл у `reviews/` або `шлях@SHA` (прибрано `prune`, дістати: `git show SHA:шлях`).
> Читати: спершу цей індекс (греп за предметом чи датою), файл — лише коли треба дослівно.

| дата | вид | модель | предмет | вирок | де |
|---|---|---|---|---|---|
| 2026-12-12 | audit | Sonnet high (claude -p, $0,75) | каркас друга думка xreview review_store | прийнято 12 · частково 3 · відхилено 1 | `reviews/audit/2026-12-12_каркас-друга-думка-xreview-review_store.md` |
| 2026-12-12 | audit | claude-sonnet-5-5 · high ($0,84) | MODELS.md П1 назви моделей | прийнято 3 (правка — після «так» Konst) · поза предметом відхилено 1 | `reviews/audit/2026-12-12_models-md-п1-назви-моделей.md` |
| 2026-12-12 | audit | claude-sonnet-5-5 · high ($0,75) | дельта каркаса df11c08 setup відкат диспетчер | прийнято 10 · частково 5 — правки після «так» Konst | `reviews/audit/2026-12-12_дельта-каркаса-df11c08-setup-відкат-диспетчер.md` |
| 2026-12-12 | audit | claude-sonnet-5-5 · high ($1,47) | каркас сесії START-1 xreview review_store | прийнято 18 · частково 2 — правки S74 р.26 і далі | `reviews/audit/2026-12-12_каркас-сесії-start-1-xreview-review_store.md` |
| 2026-12-13 | audit | claude-sonnet-5-5 · high ($2,05) | клас 1: CLAUDE_CODE.md (START-1, «Скільки стиснень», «Що Konst робить руками») + SUMMARY_template.md | вироки — `kernel/Lens_AUDIT.md` (2026-12-13, S76): 5 ✓ застосовано, 2 ✗ | `reviews/audit/2026-12-13_клас1-CLAUDE_CODE-SUMMARY_template.md` |
| 2026-12-14 | audit | claude-sonnet-5-5 · high ($1,60) | клас 1: CLAUDE_CODE.md :60 + promise-guard.sh (тінь code-chat) | вироки — `kernel/Lens_AUDIT.md` (2026-12-14, S77): 9 ✓, 8 застосовано, P5 лишено | `reviews/audit/2026-12-14_клас1-CLAUDE_CODE-promise-guard-code-chat.md` |
| 2026-12-17 | audit | sonnet (субагент) | латки коду S85: `handoff_exam.py` JOURNAL_FREE · `handoff_check.py` (8г) · `start_facts.py` ⚠ · EquipLens Мл2 `5c36efb` — `2026-12-17_S85-латки-sonnet.md` | вироки — `kernel/Lens_AUDIT.md` (17.12, S85): №1 · №5 застосовано; №10 · №13б — продукт; №9 уточнення; решта — S85 §0 п.4 |
| 2026-12-15 | xreview | gpt-6.2-sol · high | Механізм «ревізія» сесії агента Claude Code (продукти Lens). · без заміру: рецензія механізму до змін; заміру ще нема — є лише код і документи · без своєї картини: незалежний прохід поруч з аудитом Sonnet; свою картину не даю, щоб не рамкувати | прийнято 7 (збіг із Sonnet) · звірити 3 → `archive/summaries/Lens_gov/Lens_kernel_BRIEF_REV-8_closed.md` | `reviews/xreview/2026-12-15_механізм-ревізія-сесії-агента-claude-code-продук.md` |
| 2026-12-15 | xreview | gpt-6.1-terra · medium | аудит класу 1 правил S82 (Terra) · без заміру: аудит тексту правил: заміру приладу нема, selftest — у комітах 6a33b8e…89f876e | 3 прийнято · 0 відхилено (вироки у файлі) | `reviews/xreview/2026-12-15_аудит-класу-1-правил-s82-terra-без-заміру-аудит-.md` |
| 2026-12-15 | xreview | gpt-6.2-sol · high | архітектура іспиту нового агента S82 | 8 прийнято (2 частково) · 1 ? → бриф `kernel/Lens_EXAM-2_brief.md` | `reviews/xreview/2026-12-15_архітектура-іспиту-нового-агента-s82.md` |
| 2026-12-15 | xreview | gpt-6.2-sol · high | каркас брифів — повнота проти джерел (EXAM-2 крок 17) · без заміру: план і правила до коду: заміру приладу повноти брифу ще нема — сторожа не збудовано | 5 прийнято (2 частково) → бриф `kernel/Lens_EXAM-2_brief.md` кроки 14–16, 18 | `reviews/xreview/2026-12-15_каркас-брифів-повнота-проти-джерел-exam-2-крок-1.md` |
| 2026-12-16 | xreview | gpt-6.2-sol · high | архітектура ревізії: env_check у фоні, печатки, очікування Konst | прийнято 9 (2 частково, 1 як ризик) · відхилено 0 | `reviews/xreview/2026-12-16_архітектура-ревізії-env_check-у-фоні-печатки-очі.md` |
