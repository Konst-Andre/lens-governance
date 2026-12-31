# Пакет «рідний на дотик» · версія 0.1.0 · 31.12.2026

> живе доки: застосунки беруть цей пакет; замінив би його рецепт чи платформа — `archive/`.
> читається коли: починаєш новий PWA чи підключаєш пакет до наявного · не читається: правиш дизайн.
> дім: `kernel/modules/native/` · що і чому — `kernel/Lens_NATIVE-1_brief.md` §3 · суддя — `tools/claude-code/native_check.mjs`.

Пакет — не дизайн: вигляд кнопок, рух, тик, екран запуску, встановлення — у своїх рецептах. ⚠ **На телефоні цю версію ще не перевірено**, аудит — попереду.

## 1. Взяти

`native.css` і `native.js` — байт у байт, з теки продукту:

```bash
python3 ../lens-governance/tools/claude-code/asset_same.py add <тека>/native.css --from lens-governance:kernel/modules/native/native.css
python3 ../lens-governance/tools/claude-code/asset_same.py add <тека>/native.js --from lens-governance:kernel/modules/native/native.js
```

У файлах нічого не міняти: свої правила — у стилях продукту, вони перебивають пакет.

## 2. Head — у цьому порядку

```html
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="format-detection" content="telephone=no, date=no, address=no, email=no">
<meta name="color-scheme" content="light dark"> <!-- лише світла тема: only light -->
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#111111" media="(prefers-color-scheme: dark)">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"> <!-- межі — рецепт A1 -->
<link rel="manifest" href="/manifest.webmanifest">
<link rel="stylesheet" href="/native/native.css?v=0.1.0">
<script src="/native/native.js?v=0.1.0"></script>
<!-- далі — стилі й скрипти продукту -->
```

- **Без** `maximum-scale` і `user-scalable=no`: у вкладці браузера зум лишається, в іконці його тримає пакет.
- `?v=` у кожному файлі застосунку (`A4`); нова версія пакета — нове число.
- Маніфест (`display`, `orientation: portrait`, іконки) — рецепт `A2`; поворот на Android тримає лише він.

## 3. Порядок підключення

1. Head і маніфест.
2. «Відкрито з іконки» (`<html data-native="app|web">` ставить скрипт) і тема.
3. Відступи й один власник прокрутки.
4. Поля, винятки для копіювання, відгук, поворот.
5. Заборони зуму й повороту — вони в пакеті вмикаються самі; перевір п. 1–4 **до** викладки.

## 4. Що робить продукт

| що | як |
|---|---|
| тема | `<html data-native-theme="<ключ localStorage>">`, значення `light` · `dark` · інше = системна; перемикач продукту пише ключ і `data-theme` на `<html>`. Своя логіка теми — атрибута не став (тоді й переходи на зміні гасяться лише через `data-theme`) |
| відступи під чубчик і смугу жестів | змінні `--native-top` · `--native-right` · `--native-bottom` · `--native-left` у своєму `padding` (`A10`); без `env()` поверх них зайвих пікселів |
| хто гортається | типово документ. Оболонка з нерухомими смугами: `<html data-native-scroll="shell">`, гортається блок з `data-native-pane` (висоту дає розкладка продукту, напр. `body` — flex-колонка) |
| видима висота з клавіатурою | `max-height: var(--native-vh, 100dvh)` на всьому, де є поле й кнопка під ним (`A12`) |
| відгук під пальцем | є сам (`opacity`); свій — `.клас:active` або `--native-press`. Натискний не кнопка й не посилання (`div` з `onclick`) — `data-press`, але краще `button` |
| меню чи шторка не на `<dialog>` | поки відкрита — `data-native-busy` на ній (або `aria-haspopup` + `aria-expanded="true"` на кнопці): поворотне вікно не виїде поверх; прибрана з екрана — атрибут зняти |

## 5. Винятки

| виняток | як |
|---|---|
| те, що люди копіюють (номер, адреса, код) | `data-copy` на елементі |
| поля й `contenteditable` | виділяються самі |
| поле, де важать точні літери (код, прізвище, пошук за довідником) | `data-exact autocorrect="off" autocapitalize="off"` у розмітці (`A24`) |
| поле з літерами більшими за 16 px | `--native-field-size: 20px` на полі |
| поле у вкладці Safari | пакет тримає 16 px лише з іконки; у вкладці дрібніше поле збільшить сторінку — став `font-size` ≥ 16 px сам |
| елемент зі своїми жестами (полотно, карта) | своє `touch-action: none` на ньому |
| застосунок і набік потрібен | `<html data-native-turn="off">` |
| тексти вікна повороту | `data-native-turn-title` · `data-native-turn-note` · `data-native-turn-stay` на `<html>` |

## 6. Суддя

```bash
node ../lens-governance/tools/claude-code/native_check.mjs <адреса або index.html>   # --webkit — ще й другим рушієм
```

Міряє поведінку, тому годиться й для застосунку зі своїм кодом. Зона дотику ≥ 44 pt (`A73`) і `?v=` — справа продукту: пакет їх не робить, суддя лише міряє.

## 7. Перевірити на iPhone (машина цього не бачить) — з іконки, обидві теми

1. Холодний старт: тема не блимає, нічого не «виїжджає», під годинником і внизу нема вмісту й голої смуги.
2. Короткий дотик: відгук видно, сірого прямокутника нема — і на заголовках.
3. Довгий дотик на написі: нема виділення й меню; на `data-copy` — «Копіювати» є.
4. Два пальці й подвійний дотик: не збільшується. У Safari — збільшується.
5. Дотик у поле: екран не наближається; кнопку під полем видно з клавіатурою.
6. Набік: вікно виходить, «Лишити так» прибирає; сторч і знову набік — виходить; з клавіатурою не виходить.
7. Край прокрутки: сторінка не тягнеться «гумкою», висота не стрибає.
8. «Менше руху» в налаштуваннях: рух гасне.
9. Android: довгий дотик і щипок в іконці — те саме, що п. 3–4.

## 8. Чого в пакеті нема

Модулі з приводом (клавіатура у вікні, шторки, тик, край, що тане, екран запуску, пропозиція встановити, нова версія, тости, сповіщення) — таблиця Б брифу. Стиск чіпа на швидкий тап (`A67`) — вигляд продукту. «Розмір тексту» — не робимо (Konst 27.12.2026).
