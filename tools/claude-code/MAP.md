<!-- живе доки: Konst хоче бачити, які машини стережуть роботу агента і коли (MAP-1, QR CC-25, 20.12.2026, строк 23.12.2026). Реєстр гачків з подробицями — `tools/claude-code/CLAUDE_CODE.md` «Гачки»; тут — лише карта для людини. Змінився гачок чи прилад — рядок тут тим самим комітом (сторож — `doc_health` M23 бачить сам файл, не його повноту). -->
# Карта машин — що стереже агента і коли

> Для Konst. Одна картина: **момент сесії → машина → що ти бачиш**. Подробиці кожної машини — у шапці її файла; реєстр гачків — `tools/claude-code/CLAUDE_CODE.md` «Гачки».

## Схема

```mermaid
flowchart TD
  S([Старт сесії]) --> S1[env_check кожного репо<br/>doc_health · frame_check · core_sync · deadlines]
  S1 --> S2[start_facts: «перший хід»<br/>профіль частинами]
  S2 --> K([Твоє повідомлення])
  K --> K1[ctx_watch: контекст і ліміти<br/>route-remind: маршрут<br/>konst-miss: «не побачив» — вада?<br/>promise-guard: обіцянки]
  K1 --> A([Крок агента: запис чи команда])
  A --> A1[run-guard · secret-guard<br/>ui-guard: пошук в інтернеті перед кроком форми<br/>brief-guard · rules-guard]
  A1 --> C([Коміт])
  C --> C1[commit-gate: гейт Lens_validate ✗ 0<br/>selftest приладів · храповик розмірів<br/>ui-review-gate]
  C1 --> P([Після коміту])
  P --> P1[handoff-remind: пам'ять у репо?<br/>env-remind · brief-guard]
  P1 --> E([Кінець ходу])
  E --> E1[plan-web: план без пошуку / Sol<br/>memory-guard · rejected-guard<br/>promise-guard]
  E1 --> K
  K1 -. поріг контексту .-> R([Ревізія])
  R --> R1[handoff_check revision: 40+ перевірок<br/>doc_drift: Haiku звіряє описи<br/>konst_words: твої слова мають слід?]
  R1 --> X[handoff_exam: іспит нового агента<br/>Haiku і Terra удвох · doors — агент іншого продукту]
  X --> Z([Стиснення])
  Z --> Z1[precompact_guard: не пускає без ревізії<br/>postcompact_check: факти після стиснення]
  Z1 --> K
  A -. вилка форми, кадр, новий прилад .-> SOL[xreview: Sol — друга думка<br/>--image: бачить кадри]
```

## Що ти бачиш і коли

| момент | машина | що ти бачиш | файл |
|---|---|---|---|
| старт | `env_check` · `doc_health` · `frame_check` · `core_sync` · `deadlines` | рядки ⚠ / ✗ першими в звіті після «що ти побачиш»; строки (`MAP-1` 23.12) | `tools/env_check.sh` · `tools/claude-code/doc_health.py` · `tools/claude-code/frame_check.sh` · `tools/claude-code/core_sync.py` · `tools/claude-code/deadlines.py` |
| старт | `start_facts` | «перший хід» — команди агентові, не тобі | `tools/claude-code/start_facts.py` |
| кожне твоє повідомлення | `ctx_watch` | маркер наприкінці відповіді: контекст · ліміти · кеш | `tools/claude-code/hooks/ctx_watch.py` |
| кожне твоє повідомлення | `route-remind` · `konst-miss` · `promise-guard` | блок «Маршрут»; на «не побачив» — виправлення з тестом, не обіцянка | `tools/claude-code/hooks/` |
| перед записом чи командою | `ui-guard` · `secret-guard` · `run-guard` · `rules-guard` · `brief-guard` | нічого — агента зупиняє, доки не знайде практику в інтернеті, не прибере секрет, не оновить бриф | `tools/claude-code/hooks/` |
| коміт | `commit-gate` (гейт `Lens_validate` ✗ 0, selftest, розміри) | нічого — коміт з ✗ не проходить | `tools/claude-code/hooks/commit-gate.sh` · `tools/claude-code/hooks/commit_files.py` · `kernel/Lens_validate.py` |
| після коміту | `review-remind` — коміт змінив `.html` / `.css` без позначки огляду UI | рядок «коміт UI обійшов огляд» — нагадування, не заборона | `tools/claude-code/hooks/review-remind.sh` |
| після коміту | `handoff-remind` | агент дописує самері §0/§1 тим самим чи наступним комітом | `tools/claude-code/hooks/handoff-remind.sh` |
| кінець ходу | `plan-web` · `memory-guard` · `rejected-guard` | план без пошуку чи без Sol — агент доробляє | `tools/claude-code/hooks/` |
| поріг контексту | `handoff_check revision` | рядок печатки «ревізія ✓ · HEAD … · ✗ 0» — як є, не словами агента | `tools/claude-code/handoff_check.py` |
| ревізія, фоном | `doc_drift` · `konst_words` (Haiku, копійки) | ⓘ / ⚠: опис відстав від коду; твоє слово без сліду в комітах | `tools/claude-code/doc_drift.py` · `tools/claude-code/konst_words.py` |
| перед стисненням | `handoff_exam` (Haiku + Terra) · `doors` | «незрозуміло K» — що новий агент не зрозуміє; «двері: K з N» — чи знайде агент іншого продукту нове в ядрі | `tools/claude-code/handoff_exam.py` |
| стиснення | `precompact_guard` · `postcompact_check` | стиснення відкладено, доки ревізія не ✓; після — факти з репо, не з переказу | `tools/claude-code/hooks/` |
| вилка, кадр, новий прилад | `xreview` (Sol) | звіт у `reviews/` з вироками агента; `--image` — Sol бачить кадри | `tools/claude-code/xreview.py` |
| новий файл ядра | `doc_health` M23 · `handoff_check` (8в) | ⚠ «файл ядра без дверей»; «кандидат у бриф», коли рішення розсипане й по репо продукту | `tools/claude-code/doc_health.py` · `tools/claude-code/handoff_check.py` |

**Твої руки в цій карті** — лише рішення: «так» на крок, вирок на пристрої, Merge. Решту машини або роблять, або зупиняють агента.
