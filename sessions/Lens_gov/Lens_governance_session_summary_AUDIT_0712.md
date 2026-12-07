# Lens — самері сесії ядра «Аудит пакетом + FAB-1» · 07.12.2026

живе доки: аудит пакетом (§0.1) і хвіст §0 закрито або передано наступній сесії ядра — тоді в archive/summaries/Lens_gov/.
дім: lens-governance/sessions/Lens_gov/ · сесія: 07.12.2026 · Claude Code (хмара), лише ядро; продукти — лише читання · слово Konst (стартове з `archive/summaries/Lens_gov/Lens_governance_session_summary_REV7_0612.md`): аудит пакетом агентом («вирішуй сам»), FAB-1 — закрити першим, Fable — ні, кожен крок — коміт + read-back.

## §0 · ВІДКРИТЕ

**0.0 · Де ми:** `FAB-1` закрито (бриф → `archive/summaries/Lens_gov/Lens_kernel_BRIEF_FAB-1_closed.md`, F6 «не робимо»). **Далі — аудит пакетом:** клас 2 `CLAUDE.md` ядра (opus high → sonnet high) + клас 1 (opus high, 1 прохід): `tools/claude-code/templates/AUDIT_template.md` · `tools/claude-code/templates/BRIEF_template.md` · витяг `tools/claude-code/MODELS.md` «Шпаргалка» · витяг `tools/claude-code/CLAUDE_CODE.md` «Прилади — старт сесії» + рядок `promise-guard` ⑦. `EXAM-3R` — аудит після заміру до/після (`kernel/Lens_EXAM-3R_brief.md` §2 п.1), окремим кроком.

**0.1 · Відкрите — по порядку:**
1. Аудит пакетом (вище) — синтез · звірка грепом · застосувати підтверджене · рядок `kernel/Lens_AUDIT.md`.
2. `EXAM-3R` — замір до/після на одному HEAD із підкинутою вадою → правило «як є» → аудит класу 1.
3. ⏰ 15.12 суддя Г1 (`kernel/Lens_REV-7_brief.md`) · ⏰ 16.12 `SYN-1` (`kernel/Lens_SYN-1_brief.md`, тертя 3–6) · `CF-CPU` — сесія AirLens (до 16.12).

**Від Konst:** тека `sessions/FAB-1/` (звіти Fable, звірка, латки; 316 КБ) — її рядок «живе доки» велить прибрати при закритті пункту; система дозволів Claude Code 07.12 відхилила видалення — прибрати (історія лишається в git) чи лишити як довідник?

**Від Konst (07.12, ~10:00, з самері REV7_0612 — тепер в `archive/summaries/Lens_gov/`):** `EXAM-3R` — аудит класу 1 разом із пакетом, «так»; `FAB-1` — закрити за ставкою.

## §1 · ХОДИ

| хід | коміт | що |
|---|---|---|
| 1 | `7c318d3` | самері народжено; `FAB-1` закрито: §0 і §7 брифу, бриф → `archive/summaries/Lens_gov/`, рядки черги й `kernel/Lens_INDEX.md`, `kernel/Lens_ARCHIVE_INDEX.md` +2 (і самері REV7_0612 → архів: передало справи, стеля живих самері 2), вказівники (`tools/claude-code/MODELS.md`, файли теки FAB-1). Питання зі стартового Konst про `EXAM-3R` і `FAB-1` — уже вирішені в `d8627d5`, не перепитував |
| 2 | (цей) | після коміту (`handoff_check`): шлях продукту в архівному брифі → `AE-Simulator:…`; `CF-CPU` — «бриф не треба» (лікування — сесія AirLens); вердикти гачків сесії — `tools/claude-code/hooks/HOOK_JOURNAL.md` §1 |

## Стартове повідомлення (переїзд)

```text
Ядро lens-governance, гілка main. Самері — sessions/Lens_gov/Lens_governance_session_summary_AUDIT_0712.md, §0 — що відкрите.
Перший крок — аудит пакетом (слово Konst 07.12 «вирішуй сам» = запуск агентом; перед запуском — ліміти list_events, модель і ціна рядком), якщо §0 не каже, що зроблено.
Далі: EXAM-3R (замір до/після) · ⏰ 15.12 суддя Г1 · 16.12 SYN-1 · черга ядра. Межі: продукти лише читання, Fable — ні, кожен крок — коміт + read-back.
```
