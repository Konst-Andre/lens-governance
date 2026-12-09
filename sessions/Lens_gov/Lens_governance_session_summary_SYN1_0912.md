# Lens — самері сесії ядра «SYN-1: тест обох приладів» · 09.12.2026 (SYN-1 і REV-7 закрито 09.12)

живе доки: борг аудиту `AUD-6` (§0 п. 3) не закриють чи не передадуть наступній сесії ядра — тоді в archive/summaries/Lens_gov/.
дім: lens-governance/sessions/Lens_gov/ · відкрито: 09.12.2026 переїздом із `archive/summaries/Lens_gov/Lens_governance_session_summary_AUDIT_0712.md` (2 стиснення, межа предмета) · Claude Code (хмара), лише ядро; продукти — лише читання.

## §0 · ВІДКРИТЕ

**0.0 · Де ми (09.12, продовження SYN1_0912 після скиду контейнера):** Konst 09.12: «дату 15.12 виставив агент… виріши самостійно… довіряю, делегую» — даних досить, не чекаємо (тінь Г1 даних не накопичує; `konst-yes-stop` уже має 21 згадку; `rejected-guard` спрацьовує рідко). План К1 (Г1) → К2 (`SYN-1`) → К3 (`AUD-6`) — «так» Konst; гілка — на вибір агента (ядро → `main`).

**0.1 · Відкрите — по порядку (сесія ядра 15.12):**
1. ✅ 09.12 К1: Г1 — `CLAIM_BLOCK = True` (`tools/claude-code/hooks/promise-guard.sh`), `REV-7` закрито → `archive/summaries/Lens_gov/Lens_kernel_BRIEF_REV-7_closed.md` §7.
2. ✅ 09.12 К2: `SYN-1` — звірка суддів (`konst-yes-stop`: сито `NOIDEA` у `tools/claude-code/hooks/konst-miss.sh`; `rejected-guard` — як є), бриф закрито → `archive/summaries/Lens_gov/Lens_kernel_BRIEF_SYN-1_closed.md` §7.
3. ✅ 09.12 К3: `AUD-6` «Борг аудиту по файлах» — `tools/claude-code/audit_class.py debt` (запис журналу знімає борг лише з файлів свого заголовка; selftest 5/5, `AC_INJECT=all` → 2/5), кличуть `tools/env_check.sh` і шаблон `tools/claude-code/templates/env_check_template.sh` (без ядра поруч — старий лічильник); на ядрі ≡ старому (2 коміти, 1 файл). ✅ 09.12 аудит sonnet клас 1 `tools/claude-code/hooks/promise-guard.sh` · `tools/claude-code/hooks/konst-miss.sh` — 11 знахідок, застосовано 9, №4 → 💡 tally, №6 — «Вирішено» (`kernel/Lens_AUDIT.md` 09.12). **Борг аудиту клас 1 `AUD-6`:** `tools/env_check.sh` · `tools/claude-code/templates/env_check_template.sh` · `tools/claude-code/audit_class.py` — модель і запуск — слово Konst.
4. Текст «звірка з ядром» для сесій продуктів — у Konst (дано в чаті 07.12, хід 34 попередньої сесії; у репо тексту нема — процедура: `tools/claude-code/ADOPT.md` «А · звірка», прилад `tools/claude-code/core_sync.py`); продукти після звірки пишуть печатку `python3 <ядро>/tools/claude-code/core_sync.py seal .`.

5. ✅ 09.12 💡 tally тіні: `tools/claude-code/handoff_check.py` (`shadow_tally`) — tsv тіні є, а рядка «тінь promise-guard — …» у рядках сесії журналу гачків нема → ✗ з готовим рядком; selftest 130, `HC_INJECT=shadow` → ✗. Перший живий прогін знайшов хибне судді заяв (голе ім'я файла) — виправлено, `PG_INJECT=9`.

**Свідомо лишено (іспит не піднімає)**
- тіньові tsv у `/tmp` гинуть із контейнером · `tools/claude-code/hooks/promise-guard.sh` «рядком у журнал гачків щосамері» · тривке — рядок tally у журналі гачків, tsv лише проміжний; іспит haiku піднімав двічі (025cd87, 7f34d27) · 09.12.2026

**Зроблено цією сесією (довідка, не робота):**
1а. ✅ 09.12 `memory-guard` хибне — виправлено кроком 2 (`signs.is_starter`, т9).
1б. ✅ 09.12 `zxing-cpp` (Konst «так з підсиленням»): аркуш `tools/claude-code/ENVIRONMENT.md` v7, `tools/claude-code/env_drift.py` звіряє й модулі Python; середовище PWA_WEB — оновлено (`update_environment`, 09.12; діє з контейнера, зібраного з нуля — до такої сесії не доведено); резервний акаунт — ✅ 09.12 Konst вставив повний скрипт v7 (зручніше за один рядок → наступного разу — скрипт цілком).
1в. ✅ 09.12 версія setup script (Konst: «шапка досі v5 — втрачаю розуміння»): рядок `~/.claude/lens-setup-version` (vN · дата · хеш тіла), `tools/claude-code/env_drift.py` звіряє заголовок §3 ≡ рядку ≡ хешу ≡ живому, друкує «setup vN (дата)» щостарту; змінив скрипт без нової версії → ⚠ з `--stamp`. Аркуш v8; середовище PWA_WEB — оновлено; резервний акаунт — ✅ 09.12 v8 вставлено Konst.
4а. ✅ 09.12 `UI-LINT-CSP` і `UI-VOICE` (без клітинки-дати — стеля віку не бачила) → «Відкладено» черги, перегляд 15.01.2027 (ставка агента (А), «так» Konst).

**Від Konst (09.12):** 💡 «мертвий прохід аудиту» — «так з підсиленням»; «виконай те, що ще не зроблено». Ця сесія: план `SYN-1` крок 1 + 💡 «прилад пише — інший судить → пара в `tools/claude-code/syn_selftest.py`» — «так з підсиленнями» (правило — бриф `SYN-1` §3).
**Слова Konst цієї сесії (09.12, SYN1_0912):** старт — «Межі: продукти лише читання, Fable — ні, кожен крок — коміт + read-back» (діє); «так з підсиленнями» — крок 1; «додати pip install у скрипт середовища… чому б ні» — `zxing-cpp` (п. 1б); «що за аудит? спочатку розібратися» — розібрано (п. 3); «шапка досі v5… втрачаю розуміння, яка версія» — v8 з рядком версії (п. 1в); резервний акаунт — v8 вставлено Konst («документ цілком — теж зручно»); «ревізія, іспит і продовжуємо; аудит — sonnet, opus лише якщо справді важливо — подумай».

## §1 · ХОДИ

| хід | коміт | що |
|---|---|---|
| 0 | (переїзд) | самері відкрито; попереднє — `archive/summaries/Lens_gov/Lens_governance_session_summary_AUDIT_0712.md` (ходи 1–38) |
| стиснення 1 | — | переказ ✓ (07.12; запис — у попередньому самері) |
| стиснення 2 | — | переказ ✓ (07.12, звірено з §0 і `git log`) |
| 1 | `d8ae3a6` | `SYN-1` крок 1: `tools/claude-code/syn_selftest.py` (т1 · т6 · т8), §2 звужено, §3 правило пари, т7 ◐; черга, `CLAUDE_CODE.md`, `selftest_counts.json`; світ — CDC (Microsoft playbook) |
| 2 | `4e254ad` | повні шляхи `tools/claude-code/syn_selftest.py` (handoff_check), вердикти гачків ходу 1 у журналі, 1а `memory-guard` хибне, 1б `zxing-cpp` |
| 2б | `2ad0c84` | журнал гачків: рядок ходу 1 стиснуто до 455 знаків (> 700 — `handoff_check`) |
| 3 | `191dc0f` | `zxing-cpp`: аркуш v7, `env_drift` — модулі Python (selftest 8, зуб наживо); борг аудиту розібрано: лічильник обнулив журнал аудиту S67 (`9278355`), неаудитовані — лише 5 рядків-описів `CLAUDE_CODE.md` (опис приладу, не правило) |
| 4 | `2b3bf8f` · `2e758eb` | середовище PWA_WEB оновлено (setup v7, `update_environment`); корінь хибного `memory-guard` знайдено (1а) |
| 5 | `dbd646c` · `a684e1a` | `SYN-1` крок 2: `tools/claude-code/hooks/signs.py` (💡 · стартове), 4 гачки імпортують, `syn_selftest` т7 · т9 (11/11, зуби на старих гачках); бриф: т7 ✅, т9 новий ✅, §2 виконано; журнал: `memory-guard` виправлено |
| 6 | `257c299` | версія setup script: аркуш v8, рядок версії з хешем тіла, `env_drift` судить версію (selftest 13); світ — R `stamp`, forjar drift |
| 7 | `7c564fd` · `0831a3c` | середовище PWA_WEB — v8 (`update_environment`), скрипт v8 файлом для резервного акаунта; самері §0 — наступний крок 💡 «борг аудиту по файлах» |
| 8 | `c9d22d6` | ревізія ✗ 0: рядок `2ad0c84`, слова Konst сесії |
| 9 | `a0e569f` | іспит haiku medium (незрозуміло 5): стартове оновлено, `AUD-6` у черзі, §2 брифу — пара 9, резервний акаунт ✅; аудит — sonnet high `AUDIT_SINCE` по `tools/claude-code/CLAUDE_CODE.md` (вибір: рядки-описи й одне коротке правило, не повний прохід) |
| 10 | `c513bd5` | іспит haiku №2 (незрозуміло 7): 4 ✗ виправлено/в `AUD-6`, 2 ✓ не дірки, 1 знахідка для власника черги (п. 4а) |
| 11 | `825d4a3` | аудит sonnet high `CLAUDE_CODE.md` (AUDIT_SINCE=b41f6da, $1,25): 5 знахідок підтверджено й застосовано, рядок `signs.py` чистий |
| 12 | `79cac57` | іспит haiku №3 (незрозуміло 10, справжніх ✗ 4): час «має знімати», число рядків аудиту 7 + 2, `AUD-6` — дім `tools/claude-code/audit_class.py` і формат переліку |
| 13 | `99aa9dd` | `UI-LINT-CSP` · `UI-VOICE` → «Відкладено» до 15.01.2027 |
| 14 | `6e9cd54` | переїзд: звірка суддів `SYN-1` 16.12 → 15.12 (разом із Г1 — той самий журнал), §0 і стартове — «одна сесія ядра 15.12: Г1 · SYN-1 · AUD-6» |
| стиснення 3 | — | переказ ✓ (09.12, звірено з §0, `git status` чистий, HEAD `6e9cd54` на GitHub) |
| 15 | `7f34d27` | іспит haiku на `025cd87`: справжніх 5 з 10 — виправлено: `AUD-6` (шаблон кличе `audit_class.py`, `tools/env_check.sh` — ні), шапка `kernel/Lens_AUDIT.md` «найновіша дата», дата §0 `kernel/Lens_REV-7_brief.md`, залишок таблиці в `UI-VOICE`, 2 рядки `tools/claude-code/WARN_OWNERS.md` (setup v8 на обох акаунтах) |
| 16 | `5853a67` | повтор іспиту на `7f34d27`: справжніх 4 з 9 — виправлено: §6 `kernel/Lens_SYN-1_brief.md` (16.12 → 15.12 явно), §0 п. 3 і п. 4 самері (дім `AUD-6`; процедура звірки — `tools/claude-code/ADOPT.md`), хеш ходу 15 |
| 17 | `4c1d4f5` | Г1 → блок, `REV-7` закрито й в архіві; лічильник `kernel/Lens_ARCHIVE_INDEX.md` 134 → 147 (дрейф був до правки, звірено `git ls-files`); журнал гачків — 2 рядки |
| 18 | `6d7b242` | `SYN-1`: звірка суддів, сито `NOIDEA` (`konst-yes-stop`), бриф → архів, рядок-слід черги; журнал гачків — рядок |
| 19 | `7f5081e` | журнал гачків — вердикти `commit-gate` · `handoff-remind`; §0 п. 3 — стоп за лімітом |
| 20 | `f0f925e` | `AUD-6`: `audit_class.py debt`, обидва `env_check`, черга (рядок-слід); світ — Reviewable (позначка на файл) |
| 21 | `3b955bf` | таймер 17:55: вироки аудиту sonnet — 9 правок двох гачків, тести +5, рядок «Вирішено», запис журналу аудиту |
| 22 | (💡) | `shadow_tally` у `handoff_check`; хибне `claim` bad-ref на голе ім'я → пошук за іменем; лічильники selftest |
| ходи 25–38 | `5d71e8b` · `277680f` · `bc45359` · `cac6efe` · `dfbf069` · `f87c63a` · `08cfa18` · `2b44127` · `1d9b0f1` · `5573f92` · `c49c515` · `49a5134` | коміти тієї самої сесії: реєстр `doc_drift`, вироки аудитів sonnet, журнал гачків, 💡 мертвий прохід, `promise-guard`, переїзд — по ходах у попередньому самері (архів) |

## Стартове повідомлення (переїзд)

```text
Ядро lens-governance, гілка main. Самері — sessions/Lens_gov/Lens_governance_session_summary_SYN1_0912.md, §0 — що відкрите.
Старт: лише борг аудиту клас 1 AUD-6 (§0 п. 3: tools/env_check.sh · tools/claude-code/templates/env_check_template.sh · tools/claude-code/audit_class.py — модель і запуск — слово Konst). REV-7, SYN-1, AUD-6, аудит гачків, 💡 tally тіні — ✅ 09.12.
Попередня сесія SYN1_0912 виконала SYN-1 §2 (tools/claude-code/hooks/signs.py, tools/claude-code/syn_selftest.py) і дала середовищу версію (setup v8). Межі: продукти лише читання, Fable — ні, кожен крок — коміт + read-back.
```
