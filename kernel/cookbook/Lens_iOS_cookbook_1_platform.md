> живе доки: назавжди (вічне, wsd 1.8) · читається ТОЧКОВО за індексом
> KERNEL v2 · 31.07.2026 — спільне ядро сімейства Lens (переносне між Projects, `Lens_NEWPROJECT_bootstrap.md`)

# Lens — iOS / PWA Cookbook · Том 1 — Оболонка й платформа

> **Тригер тому.** заводжу або лагоджу оболонку продукту: head, manifest, теми-інфраструктура, висоти, safe-area, середовище виконання
>
> **Маршрутизатор — `Lens_cookbook_INDEX.md`**: задача → запис → том, і мапа номер → том.
> Загальний контекст (джерело коду, тестова база, маркування ✅ / 🔧 / 🆕🔒) живе там і **тут не дублюється**.
>
> **Записи тому** — мапа `Lens_cookbook_INDEX.md` §3 (ручний перелік тут прибрано 18.11.2026: відставав на 1–17 записів; мапу звіряє `tools/claude-code/cookbook_check.py`).
>
> **Зовнішні залежності.** A6 (сам дропдаун теми) → том 4 · A15/A56 (bottom-nav) → том 2
>
> **Нумерація наскрізна для всіх томів** — A-номери не змінювались при розпилі. Діапазони розривні; адресує індекс, не діапазон.

-----

## A1. HTML head — обов’язкові meta tags

```html
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="theme-color" content="#0d1117">
```

- `viewport-fit=cover` — БЕЗ нього `env(safe-area-*)` = 0.
- `apple-mobile-web-app-capable: yes` — БЕЗ нього не стартує у standalone.
- `black-translucent` — інакше біла смуга статус-бара в PWA. **⚠️ Має побічний ефект:** у standalone зсуває весь документ угору → з `html{height:100%}` оголює голу смугу знизу = висота верхнього inset. Фікс → **A55**.
- **⚠️ iOS 26.1+ / 27 — розмиття під годинником** (вирок пристрою 29.11.2026: iPhone 15 Pro, iOS 27.2.1 — `EquipLens:lens/shots/DES-1_head/review_v3.md` «вирок `edge3`»). **Що це:** «кишеня прокрутки» (scroll pocket) WebKit — край прокрутки Liquid Glass; смуга ≈ 105 pt від верху (рядок стану 59–62 pt + ще ≈ 40) розмиває **усе** в ній — і фіксовану шапку, і шапку **в потоці**, і нерухому сторінку (EquipLens: проба `edge3` з шапкою в потоці на 15 Pro розмита — гіпотезу H6 «чіпляє лише фіксовані» спростовано). XS на iOS 18 — різко за будь-якої будови. **Правила WebKit** ([rexdotsh/ios-pwa-top-blur](https://github.com/rexdotsh/ios-pwa-top-blur), знімок WebKit main 27.11.2026): розмиття знімає лише «заливка верху» — фіксований або `sticky` елемент під точкою «центр, 4 px від верху», ширина ≥ 0,9 × (в'юпорт − 8 px), видимий; колір смуги стану — його `background-color`, а з `backdrop-filter` на шляху — колір тла сторінки; `theme-color` WebKit не читає. **Чому саме так (сирці WebKit `main` 9a3b467, 01.12.2026, EquipLens S55):** розмиття і його стиль (iPhone — «м'який», iPad — «твердий») малює UIKit, закритий; WebKit лише ховає кишеню й кладе суцільну заливку кольору фіксованого елемента — і лише коли хост дав `obscuredInsets.top > 0` (`WKWebView.mm` ≈3636, `WKWebViewIOS.mm` `_shouldHideTopScrollPocket`); у standalone з `black-translucent` верх не «затулений» → заливки нема, кишеню не сховати; CSS · мета · API для сторінки, що міняв би стиль кишені, у WebKit нема; дочірні скролери (`WKChildScrollView`) коду кишені не мають — внутрішній скролер (документ стоїть, гортається `body`) на XS дав **чорну смугу знизу** в системній зоні (EquipLens `edge6`, 02.12) — не брати. **«Лише iOS 26+» не визначити ні рядком браузера** (версія ОС заморожена: 18_6, з 26.1 — 18_7; bugs.webkit.org 298473 · 298717), **ні ознакою `anchor-name`** (є й на iOS 18.7 — рушій новий, розмиття ж від UIKit iOS 26): лише ознака, яку звірено знімком на обох ОС (EquipLens: рядок заміру з 10 ознаками, `EquipLens:lens/shots/DES-1_head/review_v3.md` «edge6 · вирок XS»). З `black-translucent` верх «не накритий» → розмиття лишається завжди, хоч що малюй (тому суцільна смуга `top:0` не допомагає — [mdWebview #35](https://github.com/jmedzen/mdWebview/pull/35)). **Лікування (перевірено на iOS 27, свіжі встановлення):** прибрати `black-translucent` (`default` або без мета) **і** дати фіксовану шапку на всю ширину (суцільну або скляну); вміст — під нею з відступом. Ціна: застосунок під рядком стану, смуга стану — суцільна (колір шапки чи тла), аврора під годинник не заходить; Apple сама радить це (WebKit 317153 — `black-translucent` застарілий, там же). Мета iOS бере при додаванні на «Додому» → кожна проба — нове встановлення (стерти значок — можна втратити сховище). **QR Lens на iOS 27 теж розмитий**, лише менш помітно (суцільна шапка; Konst 29.11) — лікування те саме. Урок порту (EquipLens 29.11): фіксована шапка над вмістом, що гортається під нею, — окремий рядок плану порту, не «як у стенді»; `port_same` (кадри в спокої) прокрутки не бачить.
- **Межа розмиття — заміри й правило** (`[12.2026]`, EquipLens `PRO15-1`, Konst 06.12: «записати обов'язково… щоб не повертатися до цього заміру в іншому продукті»). **Правило:** на iOS 26+ з `black-translucent` верх тексту й значків шапки — **≥ 96 CSS px від верху екрана** (≈ safe-area + 37); вище система розмиває. Зсув шапки — лише на iOS 26+ (ознака — `Version/` ≥ 26 у UA), на iOS 18 — як було. Межа може залежати від моделі: інша модель — спершу лінійка (штрихи 1 px від 20 до 180 CSS; `EquipLens:lens/shots/PRO15-1/ruler_pro15.py`, `EquipLens:lens/shots/PRO15-1/fx_pro15_ruler.js`).

  | пристрій · iOS · Safari | режим | смуга розмиття, CSS px від верху | повна різкість від | тема | джерело |
  |---|---|---|---|---|---|
  | iPhone 15 Pro · iOS 27.2.1 · `Version/27.2` · 393×852 ×3 · safe-area ↑59 | з «Додому» · `black-translucent` | м'який градієнт ≈ 66 → 96 (контраст штрихів 16 → 255 з 255) | **96** (≥ 90 % — від 93) | світла ≡ темна | лінійка, знімки Konst 06.12 14:23 |
  | iPhone 15 Pro (той самий) | те саме · елементи шапки | на місці (літери ≈ 77–90) розмиті, крутизна країв 48,5; зсув +24 / +40 / +56 — різкі, 133 | — | темна | запис IMG_1583, 03.12 |
  | iPhone XS · iOS 18.7 · `Version/18.7.7` | з «Додому» | розмиття нема — різко за будь-якої будови | — | обидві | `EquipLens:lens/PRO15-1_brief.md` §6 |

- **Колір смуги стану з `default` — коли iOS його перечитує** (EquipLens S54, 01.12.2026). **Джерело WebKit `main`** (агент, 01.12.2026; на iOS 27.2.1 може відрізнятись): колір — `WKColorExtensionView` з краю, що знаходить `LocalFrameView::fixedContainerEdges()` (hit-test «центр, 4 px», перший `fixed` / `sticky` ≥ 90 % ширини → його `background-color`; зі `backdrop-filter` край — `Multiple` → тло сторінки); **перечитується лише** на коміті завантаження, на додаванні / прибиранні `fixed` / `sticky` шару, зміні затінених відступів — **не** на зміну стилю чи кольору; бік UI ще й пропускає, коли край не змінився (`Multiple` = `Multiple`). `theme-color` цей код не читає. **Запис пристрою (15 Pro, iOS 27):** смуга весь час `#EFEFF3` = тло сторінки світлої — і в темній, і після зміни `theme-color` з JS (EquipLens К13 См1–См3 міняли лише `theme-color` — **урок: пішли проти цього рецепта**). **Спроба (чекає вироку пристрою):** на зміну теми — тло кореня = потрібний колір (під зображенням аврори не видно) + окрема суцільна `fixed`-смужка `top:0`, ≥ 90 % ширини, > 10 px, без скла, верхня під «центр, 4 px» (без `pointer-events:none` — hit-test таких не бачить), на 150 мс → прибрати (`EquipLens:lens/shots/DES-1_head/fit_head.js` См4, суддя `EquipLens:lens/shots/DES-1_head/k13_head.js`, зуб `--inject-k14v`); запасний — одне м'яке перезавантаження на ручній зміні теми (A115, См5). Світ: findnotes-pwa PR 29 (смужка 150 мс), dongjak PR 284 (перезавантаження) — обидва без пристрою. **Звірка сирців (агент, 01.12.2026 ніч; WebKit `main`, `LocalFrameView.cpp` `findFixedContainer` · `primaryBackgroundColorForRenderer`):** пошук іде з `IgnoreCSSPointerEventsProperty` — `pointer-events:none` **не** ховає елемент (рядок вище про hit-test — хибний для WebKit, правдивий лише для `elementFromPoint` у судді); колір — обчислене `background-color`, пікселі не читаються, `background-clip` не перевіряється; відкидає лише висоту / ширину ≤ 10 px, `visibility:hidden`, прозорість < 0.1 і «без тла й без дітей»; альфа ≥ 0.75 — суцільний. **Отже другий кандидат — постійний невидимий «зразок»:** `fixed`, `top:0`, на всю ширину, 12 px, `pointer-events:none`, `background-clip:text` без тексту (не малюється), найвищий `z-index`, тло = потрібний колір; на зміну кольору — вийняти й вставити (`didAddOrRemoveViewportConstrainedObjects`). Скло шапки лишається склом, бо зразок — не її нащадок (`backdrop-filter` предка дав би `Multiple`). Світ: [rexdotsh/ios-pwa-top-blur](https://github.com/rexdotsh/ios-pwa-top-blur) (той самий розбір сирців; звіти пристрою iOS 26 / 27 — не відкривали), порада Grok Konst 01.12. Умови звідти: мета не `black-translucent`, `viewport-fit=cover`, **перевстановити** іконку після зміни мети. EquipLens См6 (`EquipLens:lens/shots/DES-1_head/fit_head.js`, суддя `EquipLens:lens/shots/DES-1_head/k13_head.js`, зуб `--inject-k14d`). **Вирок: ✅ 15 Pro, iOS 27 (Konst 01.12.2026 пізня ніч, запис 3,6 с: розмиття нема, чорної смуги нема, смуга = тон шапки й при прокрутці)** — перший робочий спосіб за К13 · К14. Відкрите: XS (iOS 18), живе перемикання теми, на якій меті записано (`black-translucent` чи `default`). **XS (iOS 18) — ✗ (Konst 02.12):** з `default` смуга суцільна, вміст не йде під годинник — гірше за `black-translucent`, де скло шапки заходить під годинник. **Урок:** з `default` смугу малює система — склом її не зробити (сторінка дає лише колір або системне розмиття); скло під годинником — лише `black-translucent`, а там на iOS 26+ система кладе своє розмиття. Вилка: А `black-translucent` для всіх · Б `default` + зразок · В мета за версією iOS — лише сервером на встановленні (скриптом iOS не бере: стиль запам'ятовується на встановленні, WebKit 239898). Не перевірено: зразок за `black-translucent` на iOS 26+. QR Lens — **поки не переносити** (`EquipLens:lens/shots/DES-1_head/review_v3.md` «К14 е2»).
- `maximum-scale=1, user-scalable=no` — блок pinch (доповнюється JS, A25 — iOS Safari ігнорує meta-частину).
- *Світ 26.11.2026:* iOS Safari ігнорує `user-scalable=no` з iOS 10 (webkit.org «New Interaction Behaviors in iOS 10»); meta лишаємо для Android, зуб на iOS — лише A25 + `touch-action:manipulation` (A24). Зум — доступність (adrianroselli.com «Don't Disable Zoom»): блок — лише у PWA з кеглем ≥ 13 px, рішенням власника продукту (EquipLens S47, Konst 26.11).

## A2. PWA manifest.json

Ключі: `id` / `start_url` / `scope` (під шлях продукту), `display:"standalone"`, `background_color` + `theme_color`, `icons[]` (192/512/512-maskable). `orientation:"portrait"` iOS **ігнорує** → lock через CSS overlay (A23).

*Світ 26.11.2026:* з iOS 26 кожен сайт, доданий «На Початковий екран», відкривається як застосунок (перемикач «Open as Web App» увімкнено за замовчуванням); `display:standalone` маніфесту замінює `apple-mobile-web-app-capable`, але meta лишаємо — без неї не працюють стартові зображення й старі iOS (firt.dev/notes/pwa-ios · heise.de/-10749652). Без `apple-touch-icon` iOS малює літеру назви на сірому — іконка обов'язкова й для службових сторінок (сторінка маршруту, EquipLens S47).

## A3. Icon pack (7 файлів) + squircle-правило

16/32 (favicon), 180 (apple-touch), 192/512 (PWA), 512-maskable (Android safe-zone 80%), favicon.ico. **Критично:** source full-bleed **без власних чорних полів** навколо squircle — iOS накладає squircle-маску поверх, інакше видно чорну рамку. Workflow: crop bbox → Lanczos resize у 7 розмірів; maskable з padding 10%.

## A4. Cache-busting versioning

`?v=batchN` у **HTML (5 місць: manifest+4 icon links)** + **manifest.json (3 місця в icons[])** — синк одночасно. Manifest кешується окремо від HTML. Файли НЕ перейменовуються — змінюється лише query-URL.

## A5. FOUC prevention — inline script (канонічний)

**Inline `<script>` у `<head>` ПЕРЕД будь-яким CSS link/style.** Встановлює `data-theme` на `<html>` до first paint.

```html
<script>
  (function(){
    try {
      var saved = localStorage.getItem('<prod>-theme');     // null|'auto'|'light'|'dark'
      var mode  = saved || 'auto';
      var dark  = mode==='dark' || (mode==='auto' && matchMedia('(prefers-color-scheme:dark)').matches);
      var html  = document.documentElement;
      html.setAttribute('data-theme', dark?'dark':'light');
      html.setAttribute('data-theme-mode', mode);
      var meta = document.querySelector('meta[name="theme-color"]');
      if (meta) meta.content = dark ? '#0d1117' : '#f7f4ec';
    } catch(e) {                                              // Safari Private → localStorage throws
      document.documentElement.setAttribute('data-theme','dark');
      document.documentElement.setAttribute('data-theme-mode','auto');
    }
  })();
</script>
```

**Обов’язково:** (1) IIFE — не бруднити global; (2) try/catch — Safari Private throws; (3) **synchronous only** — НЕ async/Promise/setTimeout/DOMContentLoaded (буде flash); (4) атрибути на `<html>`, не `<body>` (body ще не існує); (5) sync `theme-color` тут же.

**Антипатерни:** `<script async>`, `DOMContentLoaded`, атрибут на `body`, media-залежний `<meta theme-color media=...>` разом із JS-driven update (конфлікт — лиши один dynamic meta + JS sync).

🔧 ключ `<prod>-theme` (`qr-theme` / `dl-theme` / …).

## A7. CSS variables — 3-шарова тема

```css
:root{ /* default = light */ --bg:#f7f4ec; --card:#fff; --ink:#1a1b1e; --accent:#2A8C84; --sab:env(safe-area-inset-bottom,0px); }
[data-theme="dark"]{ --bg:#0d1117; --card:#1c2128; --ink:#e6edf3; }            /* manual dark */
@media(prefers-color-scheme:dark){ :root:not([data-theme="light"]){ /* auto dark */ --bg:#0d1117; … } }
```

`html{background:var(--bg)}` — overscroll-bounce у колір теми. Logic: `light`→завжди light; `dark`→завжди dark; без атрибута→media (auto).

## A8. Theme-override specificity guard

`[data-theme="dark"]` має вагу класу → (0,1,0). Отже `[data-theme] .X` = **(0,2,0) = РІВНА** `.X.modifier` → при рівності виграє пізніше правило; тематичні оверрайди йдуть ПІСЛЯ базових → **мовчки перебивають** стани (`.on/.act/.accent/.sel/.open`).

**При додаванні `[data-theme] .X`:** перевір чи є `.X.<modifier>` на ту саму властивість (`background/border-color/box-shadow`). Якщо так — або підняти специфічність `[data-theme] .X.<modifier>` (0,3,0), або скоупити базу `[data-theme] .X:not(.<modifier>)`. State-оверрайди — ПІСЛЯ базових тематичних.

Grep (post-patch): `\[data-theme=[^]]+\] \.[a-z-]+\{` + `\.X\.(on|act|accent|sel|open)\{`. *(Привід: Drive Lens Batch 9.2–9.4 — fuel-сегменти/hero-рамка.)*

## A9. `dvh` замість `vh`

ЗАВЖДИ `dvh` для `max-height`/`height`/`min-height` повноекранних контейнерів, sheet, empty-state. `vh` (static) = найбільший viewport → у Safari з toolbar layout вилазить. `dvh` = реальний видимий. iOS Safari 15.4+ (XS iOS 18 OK). ❌`80vh` ✅`85dvh`.

## A10. Safe-area-inset

```css
.app-bar{ padding: max(18px, calc(env(safe-area-inset-top,0px)+12px)) 16px 8px; }
.sh-box { padding-bottom: env(safe-area-inset-bottom,0px); }
:root   { --sab: env(safe-area-inset-bottom,0px); }
```

- **НЕ** додавати арбітрарні pixels поверх `env()` (Apple HIG: 21pt досить; env()≥34pt). ❌`calc(12px+var(--sab))` ✅`env(safe-area-inset-bottom,0px)`. Виняток: візуальний padding ВСЕРЕДИНІ елемента з власною зоною тапу (tabbar) — не на контейнер.
- `max(18px,…)` — fallback без viewport-fit.
- **Ніколи не зменшувати** `env(safe-area-*)` — кнопки під home indicator/notch + відмова App Store review. «Компактніший sheet» вирішувати layout-ом (flex margin-top:auto, density), не зменшенням sab.
- `--sab`: PWA=34pt, Safari=0 (toolbar бере на себе) → **detection PWA не базувати на –sab**, лише `@media(display-mode:standalone)`/`navigator.standalone`.
- **Зазор знизу = верхній inset (НЕ bottom-проблема).** Якщо в standalone унизу гола смуга кольору фону, що ЧИСЛОВО = верхньому inset — це зсув документа від `black-translucent`, не позиціювання бару. Фікс → **A55**.

## A11. PWA detection — display-mode + heuristic

```js
const isS = matchMedia('(display-mode:standalone)').matches || navigator.standalone;
// + heuristic: різниця innerHeight vs (screen.height - sab) > sab*.5 → html.classList.add('pwa-full')
```

`pwa-full` клас → умовні стилі (особливо bottom nav, A15).

## A12. VisualViewport — tight/roomy-vh

```js
const vv = window.visualViewport;
function checkVh(){ const vh = vv?vv.height:innerHeight;
  document.body.classList.toggle('tight-vh', vh<720);
  document.body.classList.toggle('roomy-vh', vh>790); }
vv ? (vv.addEventListener('resize',checkVh), vv.addEventListener('scroll',checkVh)) : addEventListener('resize',checkVh); checkVh();
```

`<720` tight / `720–790` default / `>790` roomy. **Пороги залежать від пристрою** (XS PWA≈812 roomy, Safari≈762 default, згорнутий≈715 tight; iPhone 17 PWA≈870–932). Перед діагнозом «X не працює у режимі Y» — точно з’ясуй режим пристрою user-а, не припускай roomy для всіх PWA.

## A13. `max-height` обмежує, не задає (діагностика)

Sheet `max-height:85dvh` + контент 600px на vh 900 → висота=600px. Перед «sheet задовгий» перевір що sheet>content (часто причина — padding-bottom, не max-height). **Перед патчем розмірів — порахуй математику:** груба висота контенту в px → порівняй з max-height на конкретному vh → перевір чи max активується (content>max). Якщо ні — патч max-height марний. Math не сходиться зі скрін-відчуттям → чесно «не гарантую без debug data».

## A14. 5-layer top stack

`#app` → `header.app-bar` → `#ph-banner` (глобальний контекст) → `#ctx-layer` (status line) → `.screens` (таби з `.scroll-a`) → `nav.bottom-nav`. `#app{max-width:430px;margin:0 auto}` (desktop limit). Переноситься 1:1, міняється лише вміст табів.

## A23. Orientation lock — CSS overlay

**Тригер.** Застосунок лише вертикальний і просить повернути телефон оверлеєм. **Спершу вибери:** глуха заслінка (CSS нижче) — лише там, де дія справді неможлива набік; набік незручно, але можна — «Вікно замість глухої заслінки» нижче, CSS-приклад тоді не береться.

```css
@media (orientation:landscape) and (min-width:520px) and (max-height:500px) and (hover:none){
  #app{ display:none !important; }
  body::after{ content:"Поверніть телефон вертикально"; position:fixed; inset:0; z-index:10000;
    display:flex; align-items:center; justify-content:center; … }
}
```

iOS НЕ підтримує `screen.orientation.lock()` (native-only; caniuse `mdn-api_screenorientation_lock` — Safari iOS «ні» по 26.5, 02.12.2026); `manifest orientation` ігнорує (джерела Apple нема — перевірка на пристрої, коли буде). **Поправка 02.12.2026 (EquipLens S56):** планшети відсікає `max-height:500px`, не `max-width:900px` — Pro Max у горизонталі ширший за 900 (15 Pro Max — 932 px), стара межа лишала його без оверлею; приклад тепер ≡ код-точці AirLens. `(hover:none)` — не накривати вікно браузера ПК, зведене в низьку смугу.

**`min-width:520px` — обов'язкова нижня межа (поправка 01.10.2026).** `orientation` міряє пропорцію **в'юпорта**, не поворот пристрою: клавіатура вертикального телефона стискає висоту, і в'юпорт стає «landscape». Без нижньої межі оверлей накриває поле вводу → фокус губиться → клавіатура закривається → оверлей зникає: **жодне поле не приймає введення**, на екрані мигає «Поверніть телефон». Межа ріже по ширині: вертикальний телефон із клавіатурою ≤ 440 px, повернутий iPhone ≥ 568 px.
- *Спостереження (12.10), 01.10.2026:* Telegram Mini App на iPhone XS — в'юпорт із клавіатурою ~375×330, пошук не працював з 30.09 (відкрито Konst на пристрої; device ✓ після фікса 01.10). Механізм — MDN `@media/orientation`, Note: «does not correspond to device orientation. Opening the soft keyboard … will cause the viewport to become wider than it is tall» (https://developer.mozilla.org/en-US/docs/Web/CSS/@media/orientation, прочитано 01.10.2026). Чи стискає клавіатура в'юпорт, залежить від оболонки (вебв'ю Telegram — так); рецепт не покладається на це — межа діє завжди.

❌ `@media (orientation:landscape) and (max-width:900px)` без нижньої межі — оверлей від клавіатури.
✅ Оверлей лише при ширині ≥ 520 px, висоті ≤ 500 px і без наведення (`hover:none`).
❌ `max-width:900px` як межа планшета — Pro Max (932 px) лишається без оверлею.

**Детектор (К2).** Смоук продукту: в'юпорт 375×330 і 320×260 → оверлей `display:none`; 844×390 і 932×430 → видно; 1280×450 з мишею (`hover:hover`) → `display:none` (`AirLens:tools/miniapp/smoke.js`, «A23: клавіатура на вертикальному …»; на коді без межі — ✗). Греп: медіа-запит оверлею з `orientation:landscape` без `min-width` → ✗.

**Вікно замість глухої заслінки (Світло УЗ, 31.12.2026).** Коли читати набік усе ж можна, оверлей — звичайне вікно продукту (`<dialog>`) з виходом «Лишити так»: WCAG 1.3.4 не дозволяє замикати вміст в одному положенні, крім суттєвих, а саме лише повідомлення «поверніть телефон» — провал F100 (w3.org/WAI/WCAG21/Techniques/failures/F100, 31.12.2026). CSS-приклад угорі тоді **не береться зовсім**: `#app{display:none}` лишив би порожній екран після «Лишити так», а `body::after` — напис поверх вікна. Вихід лишає вміст досяжним; чи цього досить за буквою F100, сторінка не каже. Коли показувати, вирішує JS: в'юпорт розкладки ≥ 520 px завширшки й низький, дотик, жодне поле вводу не має фокуса, інших вікон нема. Межі коду Світла УЗ **ширші за CSS угорі**: висота ≤ 540 px і ширина більша за висоту на 60+ px, а коли й орієнтація каже «набік» — висота ≤ 620 px і запас 90+ px; лише встановлений застосунок на iPhone — це вибір Світла УЗ, не вимога: чи питати й у Safari, вирішує твій продукт. П'ять пасток:
- **Клавіатура.** Без нижньої межі ширини вікно вийде над полем вводу — та сама вада, що в заслінки.
- **Відмова ⟂ поворот.** Закрила людина (кнопка, повз вікно, Escape) — мовчати до наступного повороту; закрив застосунок, бо телефон уже стоїть, — це не відмова, наступного разу питати знову. Познач **своє** закриття — у місці, де його викликаєш; будь-яке інше — відмова. Подія `close` приходить пізніше й однакова для обох, тож прапорець, скинутий одразу після `close()`, її вже не застане: відмову записуй до закриття. Escape закриває `<dialog>` повз твій код — перехопи `cancel` (`preventDefault()` і той самий `close()`); дотик повз вікно — власний обробник. Відмова живе в пам'яті сторінки, не в сховищі, і гасне, коли ширина знову < 500 px: телефон сторч завжди вужчий (≤ 440), тож це і є «повернули назад». Прямий перехід `90` → `-90` повз вертикаль відмови не скидає.
- **Бік малюнка.** `window.orientation` на iPhone: `90` — верх телефона ліворуч, `-90` — праворуч. Малюнок починає з того, як телефон лежить зараз, — `rotate(-90deg)` і `rotate(90deg)` відповідно — і встає в `none`; інше значення — як `90`. Кут може прийти пізніше за розмір екрана або змінитись, поки вікно вже відкрите: доки телефон на малюнку не почав вставати, звіряй кут щоразу, а не лише при відкритті (у Світлі УЗ до 0.1.121 — лише при відкритті). ⚠ Знаки звірено лише приладом у Chromium, на iPhone ще ні — перше, на що дивитись на пристрої.
- **Тінь того, що крутиться,** — `box-shadow`, не `filter:drop-shadow`: на iPhone XS фільтр лишав прямокутник на старому місці (запис Konst 30.12.2026).
- **Клас деталі SVG — свій.** CSS `width` діє й на `<rect>`: чуже `.hr{width:max-content}` стиснуло картку малюнка до нуля, і цього ніхто не бачив. Детектор: у кожного `rect` малюнка `getBBox()` ≥ 1 × 1.

**Детектор вікна.** Повороти `90` і `-90` окремо (знак кута малюнка); «Лишити так» і дотик повз — мовчить, доки лежить; назад у вертикаль і знову набік — виходить; назад-і-знову за 200 мс, посеред закриття, — виходить; Escape — мовчить, доки лежить; прямий перехід `-90` → `90` після відмови — мовчить; фокус у полі чи відкрите інше вікно — не виходить; 519 px завширшки — ні, 520 — так; малюнок у кінці стоїть рівно (`transform` — `none`, не «кут без знака»: перевернутий теж без знака). Зуб: прибрати запис відмови — червоніє.

*(Код-точки: глуха заслінка — `AirLens:miniapp/app/index.html` — `.turn`, `@media (orientation:landscape) and (max-height:500px) and (min-width:520px)`; рішення Р-71 (виходу нема — за F100 це вада; Konst вирішить у сесії AirLens) · вікно — `svitlo-uz:site/public/releases/0.1.120/native-presentation.mjs` `turnWindow`, суддя — `svitlo-uz:tools/shots/turn.mjs`.)*

**Іспит рецепту:** 31.12.2026 · Sol, тоді Haiku 5.5 · прийнято 3 з 9; раніше того дня — 8 з 9. Вироки — `reviews/xreview/2026-12-31_іспит-рецепту-a23-без-заміру-іспит-рецепту-судит.md` і `reviews/xreview/2026-12-31_іспит-рецепту-a23-без-заміру-іспит-рецепту-судит-2.md`.

## A24. iOS системні CSS правила (що кожне блокує)

```css
*,*::before,*::after{ box-sizing:border-box; margin:0; padding:0; }
html{ -webkit-text-size-adjust:100%; background:var(--bg); }     /* double-tap autofit / overscroll колір */
html{ overscroll-behavior-y:none; }                                /* «гумка» кореня і pull-to-refresh: на старих iOS бувало мимо (WebKit 275947, 28.06.2024) — судить телефон */
a,button,summary,label,[role=button]{ touch-action:manipulation; } /* double-tap zoom — лише на елементах дії, не на html */
body{ -webkit-user-select:none; user-select:none; -webkit-touch-callout:none; }  /* long-press menu */
:is(input,textarea,[contenteditable],.copyable),:is([contenteditable],.copyable) *{ -webkit-user-select:text; user-select:text; -webkit-touch-callout:default; }  /* .copyable — те, що люди копіюють: номер, адреса, код */
input,select,textarea{ font-size:max(16px,1em); }                /* anti auto-zoom при focus: не менше 16, більше поле не зменшуємо */
button{ font-family:inherit; border:none; cursor:pointer; background:none; color:inherit; }  /* ❗ background:none — коли всі кнопки твої; лишаєш десь системну — на свій клас, не на button */
button:disabled{ touch-action:none; }   /* без pointer-events:none — дотик пройшов би на елемент під кнопкою (MDN pointer-events) */
```

**Лише коли скрол живе у власному контейнері (`#app`):** `html,body{height:100%;overflow:hidden;overscroll-behavior:none}`. Документ, що скролиться сам (сторінка-список), цього не бере — інакше стоїть намертво.
**Лише коли кожна кнопка, посилання й `summary` мають свій видимий відгук в обох темах:** `:root{-webkit-tap-highlight-color:transparent}` (успадковується). Доти — на самому елементі чи заголовку, що спалахує.
**Не треба:** `-webkit-overflow-scrolling:touch` — з iOS 13 інерція є сама (webkit.org/blog/9674, 20.12.2019), а властивість ще й створює зайвий шар накладання.

**Кегль, рядок, трекінг** (31.12.2026). Орієнтир — Apple для рідних застосунків, pt ≈ CSS px ([HIG Typography](https://developer.apple.com/design/human-interface-guidelines/typography), остання зміна 16.12.2025, читано 31.12.2026): текст 17/22 · другорядний 15/20 · примітка 13/18 · підпис 12/16 · **мінімум 11**/13; Light і тонші — не брати. Трекінг із тієї сторінки (17 → −0,43 pt · 15 → −0,23 · 12 → 0 · 11 → +0,06) — **для SF**: системний шрифт ставить його сам, своєму чужі числа не переносити. Абзац 1,35–1,5, великий заголовок 1,0–1,2; текст мусить пережити рядок 1,5 · літери +0,12em · слова +0,16em без обрізань ([WCAG 1.4.12](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing)). Розмір із налаштувань iPhone веб сам не бере — є `font: -apple-system-body` ([webkit.org/blog/3709](https://webkit.org/blog/3709/using-the-system-font-in-web-content/), 2015; на iOS 26+ не перевірено). Мінімум тексту в sp для Android — не перевірено. Темна тема — `A66.2`.

display-only елементи з inline `<em>` → `pointer-events:none` (double-tap autofit).

**Поправка 26.11.2026 (світ ⟂ рецепт).** `touch-action:manipulation` / `pan-x pan-y` на `html`/`body` ламає поведінку полів вводу в iOS (github.com/coder/cmux/pull/372) — лише на елементах дії. **Прибрав підсвічування — дай своє натискання:** `:active` з фоном, видимим в обох темах (`var(--line)` або аналог), інакше тап «німий». *Прецедент:* сторінка маршруту EquipLens S47 — без правила на темній темі сіре підсвічування iOS лише гасило текст: «блимає, ніби рендериться» (Konst 26.11).

**Фон під сторінкою, що росте (26.11.2026).** iOS не знає `background-attachment:fixed` — рахує як `scroll` (WebKit bug 196327 · 275247): аврора на `html` тягнеться за висотою документа, і коли розкривається акордеон, фон у вікні «світлішає». Ліки — окремий шар `body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;background:var(--aurora)}`, базовий колір — на `html`, а `body` прозорий (непрозорий сховає шар); `backdrop-filter` — не на блоках, що змінюють висоту (iOS перемальовує розмиття, ще одне «блимання»). *Прецедент:* сторінка маршруту EquipLens S47 (Konst 26.11: «задній фон блимає при відкритті акордеону… стає світлішим»); вирок — iPhone.

**Слово в полі залите чужим кольором (27.12.2026) — спершу з'ясуй, що саме залито.** Обидві беруть колір курсора (`caret-color`), тож на око схожі — розрізняй за ознаками, не за кольором:

| ознака на знімку | що це | ліки |
|---|---|---|
| курсор стоїть у кінці слова, над клавіатурою підсвічено пропозицію | найімовірніше **мітка автозаміни**. Доводить пробіл: натисни його — набране **замінилось** (дописалось продовження — то інше, підказка, і ліки інші) | `autocorrect="off"` там, де важать точні літери: код, назва, прізвище, пошук за довідником (`spellcheck="false"` її **не** вимикає). Пошук звичайною мовою й довгий текст — лишити. Android: підказки клавіатури це може не прибрати — перевір окремо |
| маркери-краплі по краях, системне меню копіювання, курсора нема | **виділення** | колір на час виділення — нижче |

Замір двох знімків (iPhone, iOS 18, PWA): `#43700b` дав `rgb(193,208,173)` і `rgb(201,213,184)`, тобто ≈ 21–24 % поверх поля (оцінка: незалитого поля поруч не міряли) — обидва рази це була мітка автозаміни, хоч спершу її прийняли за виділення й лікували не те (`svitlo-uz` 0.1.109 → 0.1.110). Світ (27.12.2026): bugs.webkit.org/show_bug.cgi?id=236588 — підсвітка кандидата автозаміни; перемикач `autocorrect` — Apple «Designing Forms». Чи зникла мітка на iPhone — 🧪.

Виділення (🧪 — на iPhone ще не доведено; почни з одного контрастного `caret-color` на тему, перемикання нижче — лише коли його мало): iOS не слухає `::selection` (WebKit bug 273951, 27.12.2026 відкритий) і теж бере `caret-color`. Світлий курсор назавжди — погано видно, де пишеш, тому колір міняємо лише на час виділення; кожна тема — свої числа, решті браузерів — `::selection`:
```css
.find{caret-color:var(--accent)} .find[data-range]{caret-color:var(--range)} .find::selection{background:var(--range-fill);color:var(--ink)}
```
```js
// find — одне поле тексту, вже в документі; stop() — коли поле прибирають з екрана
function markRange(find){
  const stop=new AbortController(), on={signal:stop.signal}, mark=()=>find.toggleAttribute('data-range',document.activeElement===find&&find.selectionStart!==find.selectionEnd);
  document.addEventListener('selectionchange',mark,on);for(const t of ['focus','input','blur'])find.addEventListener(t,mark,on);
  return ()=>stop.abort();
}
```
`--accent`, `--range`, `--range-fill`, `--ink` — свої в кожній темі. Слухати саме `document`: у Safari 17 подія приходить лише туди, з 18-ї спливає з поля. Контраст: курсор до поля ≥ 3:1 (тому лайм — лише на час виділення), літери до виділеного ≥ 4,5:1 — рахуй кожну тему (у Світло УЗ темна мала `#f0f4eb` на `#5f7a35` = 4,36; `#5c7632` дає 4,60). Без JS лишається `--accent`: він теж мусить мати ≥ 3:1 до поля. **Перевірка на телефоні, обидві теми:** перший фокус · довге натискання · перетягнути маркери · «Вибрати все» · зняти виділення дотиком (курсор вертається до свого кольору цієї теми) · виділити відоме слово **знову** і вставити поверх: слово замінилось, а не дописалось.
⚠ Зміну кольору посеред виділення на iPhone ще не перевірено (`svitlo-uz` 0.1.109; discuss.prosemirror.net/t/3024: iOS бере новий колір саме тоді, коли з'являється виділення). **Те саме сімейство — система фарбує сама:** **сірий прямокутник спалахує на заголовку чи порожньому місці** → iPhone вважає натискним усе, що має обробник `click` (за нашим досвідом — і заголовок вікна з `tabindex`; у документації Apple цього нема, 27.12.2026); ліки — `-webkit-tap-highlight-color:transparent` на самому заголовку; на `:root` (успадковується) — лише коли прилад звірив, що кожна кнопка, посилання й `summary` мають свій відгук, інакше вони оніміють (`svitlo-uz` 0.1.110: знайшлось 17 місць; суддя — `svitlo-uz:tools/shots/ticks.mjs`, «сіріє під пальцем», код лише зразок; звичайних посилань і `[role=button]` без `tabindex` він не бачить — їх очима) · числа, схожі на телефон, стають синіми посиланнями → `<meta name="format-detection" content="telephone=no">` · темний Android затемнює світлу тему → `color-scheme:only light` · інтерфейс виділяється як текст → `user-select:none`, але не на тому, що люди копіюють (номер, адреса, код). Аудити Sol: `reviews/xreview/2026-12-26_аудит-рецепта-a24-виділений-текст-не-тим-кольоро.md` · весь рецепт — `reviews/audit/2026-12-27_a24-аудит-з-підсиленням.md`.

**❗ Своїй кнопці — явний `background`, хоч би `none`: критично, не косметика.** Без нього iOS малює системний `ButtonFace` (≈`#e7e7e9`) на будь-якій `<button>` БЕЗ явного `background`. Кнопки з власним фоном (пілюлі, CTA) виглядають ок → баг невидимий, поки не зʼявиться кнопка, що покладається на фон **батька** (напр. `.theme-item` у дропдауні: фон дає `.theme-menu{background:var(--card)}`, сама кнопка прозора). Тоді ButtonFace перекриває тематичний `--card` → панель «сіра/інвертована» лише в одному компоненті. Симптом-якір: семпл пікселя дає `#e7e7e9`, а сусідні картки — правильний `--card`. *(Прецедент: KPI Lens Batch 14.1 — theme dropdown; root-cause знайдено семплом пікселя, не на око.)*

## A25. Pinch-zoom — JS block

```js
['gesturestart','gesturechange','gestureend'].forEach(ev =>
  document.addEventListener(ev, e=>e.preventDefault(), {passive:false}));
```

`{passive:false}` обов’язково (iOS ігнорує `user-scalable=no` в meta).

## A27. Reduce-motion + no-transition при init

`@media(prefers-reduced-motion:reduce){ animation:none }`. Anti-fade на launch (CSS vars міняються при applyTheme): додати `.no-transition` (`transition:none!important`) → `applyTheme()` → зняти через **double `requestAnimationFrame`** (гарантія, що клас додано й знято в різних frames). Косметичний uplift. **Те саме — на кожне перемикання теми** (не лише на старті): без глушника кожна transition-властивість анімується — розмазка по екрану; у стенді це шум у кадрі, який судимо, — вада приладу, не продукту (лоток `К-6`, перегляд 18.11.2026).

## A28. Storage event — multi-window sync

```js
addEventListener('storage', e => { if (e.key==='<prod>-theme') applyTheme(); });
```

Тема змінена в Safari tab → PWA оновлюється (між Safari↔PWA standalone: iOS 17.4+).

## A31. Z-index стек

app-bar(scrolled) 20 · theme menu 200 · bottom sheets 250–300 · onboarding 9000 · orientation lock 9999/10000. Тримати єдиний стек на продукт.

## A55. PWA standalone: модель висоти документа + overlay-бар зі склом (Liquid Glass) ✅

Дві **пов’язані** речі, що довго плутали (Drive Lens Batch 36–41, device-валідовано XS iOS 18 + 15 Pro iOS 26). Лікувати їх треба окремо й у правильному порядку: **спершу висота, потім скло.**

### (1) Гола смуга знизу = ВЕРХНІЙ safe-area inset

**Симптом:** у standalone (PWA) унизу екрана гола смуга кольору фону (`--surface-1`); bottom-бар «не доїжджає» до фізичного низу. У Safari норм (тулбар фізично маскує низ; `env-bottom`=0 у Safari).

**Корінь — модель висоти документа, НЕ позиціювання бару.** Комбо `apple-mobile-web-app-status-bar-style: black-translucent` (A1) + `viewport-fit=cover` + `html{height:100%}` → translucent-статусбар зсуває **весь документ угору** (контент стартує під вирізом), а `height:100%` тримає документ рівно на висоту екрана → знизу лишається порожнеча, що **ЧИСЛОВО = висоті верхнього inset**.

**Симптом-якір:** зазор знизу = відомий top-inset (виріз 44pt / Dynamic Island 59pt; ×3 у px = 132 / 177). Збіг із top-inset = це воно. fixed/in-flow/manifest цього **не лікують** (лікують не той кінець).

**Фікс (один рядок):**

```css
html{ min-height:calc(100% + env(safe-area-inset-top)); }
```

**Нюанс при `html,body{height:100%;overflow:hidden}`:** РОЗДІЛИТИ правило — `html` бере `min-height:calc(100% + env(safe-area-inset-top))` **без** `height:100%`; `body` лишає `height:100%`. `overflow:hidden` лишається (скрол на внутрішньому контейнері `.scroll-a`, не на body).

### (2) Скляний bottom-бар (Liquid Glass) вимагає контенту ПОЗАДУ

`backdrop-filter:blur()` розмиває лише те, що намальовано **позаду** елемента. **In-flow (relative) бар не має контенту позаду** (контент над ним у флекс-потоці) → скло розмиває суцільний фон = ефект мертвий. Для живого скла бар має **оверлеїти** скрол-контент.

**Рішення, що тримає І desktop-width, І живе скло:**

```css
#app{ max-width:430px; height:100dvh; position:relative; overflow:hidden; }
.bottom-nav{ position:absolute; left:0; right:0; bottom:0; /* НЕ fixed */
  backdrop-filter:blur(var(--glass-blur)) saturate(var(--glass-sat));
  padding:6px 6px max(9px,var(--sab)); /* скло заливає зону home-indicator зсередини */ }
.scroll-a{ padding-bottom:calc(var(--nav-h,64px) + 14px); } /* інакше останній запис за склом */
```

- **`absolute`-в-`#app`, НЕ `fixed`.** `fixed` якориться до viewport — той самий слизький ґрунт, що оголює зсув висоти (саме тому overlay-спроби в Batch 36 «не діставали низу»). `absolute` якориться до низу `#app` (100dvh, уже полагоджений фіксом (1)) → бар на справжньому фізичному низу.
- **`--nav-h`** ставиться JS-виміром (`measureNav()` → `el.offsetHeight` → CSS-змінна), fallback `64px`. Той самий `--nav-h` живить `.toast` bottom-offset.
- Зона home-indicator стає **скляною**, бо `padding-bottom:max(Npx,var(--sab))` самого бару фарбує скло вниз через sab (не зменшувати sab — A10).

### (2-б) 🔴 Скло вмирає ТРЬОМА способами — контент позаду це лише перший (21.08.2026, EquipLens S5)

Частина (2) вище лікує **причину №1**: позаду нічого не намальовано. Є ще дві, і вони
підступніші, бо код виглядає правильним, а `backdrop-filter` у DevTools присутній.

**Спільний корінь усіх трьох — поняття `backdrop-root`.** Фільтр бере на вхід не «весь
екран позаду», а зображення **найближчого backdrop-root предка**. Зробив когось із предків
backdrop-root'ом — і фільтр чесно розмиває те, що між цим предком і елементом, тобто
здебільшого порожнечу. Ефект **не падає з помилкою**: він лишається на місці й тихо бреше.

**Тригери backdrop-root** (Filter Effects 2, §3.2 Backdrop Root Triggers):
корінь документа · `filter`≠none · **`opacity`<1** · **`mask` / `mask-image` / `mask-border` /
`clip-path`≠none** · `backdrop-filter`≠none · `mix-blend-mode`≠normal.
Специфікація пояснює причину прямо: маски фактично змінюють прозорість частин елемента,
тож поводяться подібно до `opacity`.

**Причина №2 · `opacity` замість alpha.**

```css
.glass{ opacity:.8; backdrop-filter:blur(20px); }   /* 🔴 скло мертве */
.glass{ background:rgba(255,255,255,.4); backdrop-filter:blur(20px); }  /* ✅ */
```

> **Закон: прозорість скла — це альфа-канал `background-color`, НІКОЛИ не `opacity`.**
> `opacity<1` робить елемент backdrop-root, і фільтру не лишається що розмивати.
> Альфа фону backdrop-root **не створює**.
>
> **Наслідок для стендів:** важіль «прозорість скла» мусить крутити **alpha фону**.
> Важіль `opacity` на скляному елементі — інстанс «мертвий за версткою»
> (`Lens_stagebench_manifest.md` §8.7-б): він фізично не має предмета дії, бо вбиває
> той самий ефект, який нібито налаштовує.

**Причина №3 · маска на батьку-обгортці.**

Класичний рефакторинг «винесу маску вирізу на обгортку, щоб не дублювати» вбиває скло
всередині — обгортка стає backdrop-root. **Маска мусить лежати на тому ж елементі,
що й `backdrop-filter`.** Це працює за специфікацією й дає найнадійніший крос-браузерний
результат — розгорнуто в `Lens_glass_FINDINGS.md` §9a/§9b, разом із чотирма кандидатами
реалізації вирізу.

**Плюс сумісність, не пов'язана з backdrop-root:** безпрефіксний `backdrop-filter`
з'явився лише в **Safari 18** (червень 2024). Safari 9–17 і старші iOS малюють блюр
**тільки** з `-webkit-`. **Обидва рядки лишаються завжди** — це не legacy-сміття.

**Детектор.** Скло на вигляд є, але картинка під ним не змінюється при скролі →
пройтись **вгору по предках** до першого з тригерів вище. Дефект майже ніколи не в самому
елементі — саме тому його не ловлять оглядом його ж стилів.

*Прецедент у родині: `Lens_glass_FINDINGS.md` §5-B ловив цей самий капкан
(«`opacity<1` на `.isl` обрізало б скло»), але записав його як окремий випадок колапсу
на скролі, а не як загальний закон. Один симптом, двічі знайдений із нуля — тепер закон.*

**Анти:** лікувати зазор позиціюванням бару (3 чати марно — fixed/in-flow/manifest нічого не дали, бо корінь = висота); `fixed;bottom:0` для overlay в standalone (зсув висоти оголює низ); `backdrop-filter` на in-flow барі (нема що розмивати). **Зв’язок:** A1 (black-translucent), A9 (dvh), A10 (safe-area — не зменшувати), A14 (5-layer stack: #app як positioned-предок), A15 (bottom-nav padding). *Drive Lens Batch 36–41; корінь знайдено колориметрією device-скрінів — зазор ЧИСЛОВО = top-inset (14.7-споріднено: міряй, не гадай).*

## A68. Прев’ю-пісочниця Claude: безпечні лише `console.log/warn/error` — `info/debug/table/group` undefined → TypeError валить скрипт ✅

**Симптом.** Inline-прев’ю артефакта (iOS-застосунок І desktop-web) — порожній контент + `Uncaught Error: Script error.` На GitHub Pages (Safari) і в jsdom — рендериться ідеально.

**Причина.** Пісочниця підміняє `console` власним стабом: є `.log/.warn/.error`, але **нема `.info`** (ймовірно й `.debug/.table/.group`). `console.info(...)` на top-level → `TypeError: console.info is not a function` → головний скрипт падає ДО `render()` → порожньо. На реальному Safari/деплої `console.info` існує → баг **невидимий поза прев’ю**.

**Канон.** У коді, що крутиться у прев’ю-пісочниці, — лише `console.log/warn/error`, або guard:
```js
try{ (console.info||console.log||function(){}).call(console,'msg',data); }catch(_){}
```
Console-маркер версії на старті взагалі зайвий на реальному PWA (консоль юзеру невидима) — версія йде в About-поверхню (A58), не в консоль.

**Друга причина-клас — ASI-склейка (parse-valid / runtime-fatal).** `const DATA=[…]` **без `;`**, а наступний токен — `(` (інжект-IIFE) або `[`: ASI НЕ вставляє крапку з комою (`[…]\n(…)` — валідне продовження виразу) → масив **викликається як функція** → `TypeError: […] is not a function` на top-level → скрипт падає ДО `render()` → той самий «жива на вигляд, мертва» симптом, і в sandbox, **і на GH Pages**. `node --check` **мовчить** (синтаксично валідно — це runtime, не парсинг). Фікс: `;` після масиву. Профілактика: при інжекті scroll-bloat-даних (wsd 3.10) завжди термінувати масив `;`. *Прецедент: QR Lens scrolltest 12-card (19.06) — IIFE-інжект 12 аптек одразу після `DATA` без `;`; jsdom розкрив за 1 прогін.*

**Метод — не гадати про опачний `Script error`.** Cross-origin маскує деталі (`window.onerror` бачить лише «Script error»). РОЗМАСКУВАТИ перш ніж гадати: (1) in-page error-overlay (`addEventListener('error',…)` → у видимий div); (2) per-stage трасування + top-level `try/catch`, що репортить РЕАЛЬНІ `e.name/message/stack` (try/catch бачить деталі навіть коли onerror маскує). Арбітри відтворення: **GitHub Pages + jsdom** (обидва ALL OK → код справний, проблема суто пісочниця).
**Анти:** гадати причину опачного Script error in-sandbox; `console.info/debug/table` без guard у прев’ю-коді; inline-прев’ю як єдиний рендер-арбітр (GH Pages/device — справжній).
**Зв’язок:** 12.1 (реальний код/рендер > припущення), 1.5 (device-арбітр). *Прецедент: QR Lens B30.1→B30.4 (`console.info('QR Lens build',APP_BUILD)` валив рендер; ~година на розмаскування — застосувати ОДРАЗУ).*

## A69. Cross-theme fused-шов — дизайнити по кожній темі; auto-mode override коректність ✅

**Дизайн-урок (інстанс A39).** Дві «зрощені» поверхні (банер↔статус-ряд, секція↔секція) — **сепарацію шва дизайнити окремо по кожній темі**: однаковий токен має різну перцептивну вагу. Кейси QR:
- **B31.1 ph-banner (темна):** ембоз помилково читався як lift → фікс на дебоз-well (тон-крок).
- **B31.2 статус-лінія:** нижня `--border` на світлій майже невидима (на темній `#333b46` = чиста світла основа) → спліт **лише світла** `--border→--border-2`; темну не чіпати.
- Урок: «fused-шов одним токеном на обидві теми» = на одній темі шов зникає/інвертується. Звіряти обидві теми на колажі (A39), спліт за потреби.

**Тех-патерн — auto-mode override коректність.** Тематичний оверрайд із ХАРДКОД-значеннями (не токенами) мусить розрізняти explicit-dark і auto-dark:
```css
[data-theme="dark"] .X{ /* хардкод-дебоз */ }                                       /* explicit-dark */
@media(prefers-color-scheme:dark){ :root:not([data-theme="light"]) .X{ /* той самий */ } }  /* auto-dark ONLY */
```
**Анти — топ-рівневий `:root:not([data-theme="light"])` із хардкод-тінню.** Матчить auto **незалежно від системи** → в auto-**light** накладе dark-тінь на світлу поверхню (витік). Безпечний лише з ТОКЕННИМИ значеннями (токен сам фліпне по `@media`); для хардкодів — обов’язково `@media`.
**Дзеркало для світла:** `[data-theme="light"] .X` + `@media(prefers-color-scheme:light){:root:not([data-theme="dark"]) .X}` (патерн B31.2).
**Тригер:** будь-який тема-оверрайд із хардкод-тінню/кольором, що має працювати і в auto.
**Анти:** хардкод-оверрайд лише через `[data-theme="dark"]` (auto-dark падає на базу → FINDING B31.3: хедер-контролі давали ембоз замість дебозу в auto-dark); топ-рівневий `:root:not()` із хардкодом (витік у протилежну auto-тему).
**Зв’язок:** A8 (специфічність тема-оверрайдів — це її auto-вимір), A39 (однаковий токен ≠ однаковий характер), A45/A51 (well/elevation мови, що «зрощуються»). *Прецедент QR: B31.1→B31.2→B31.3. Source `QR_Lens_preview_batch31_3.html`: хедер `р.165/167`, ph-banner `р.225/226`, статус-лінія `р.292/293`.*

## A75. Іконки PWA: генерація з локнутого гліфа + межі платформи ✅

> Пара до **A2** (manifest) і **A3** (icon pack) — цей же том. A74 — зарезервований номер, не перевикористовувати.

**Статус:** StockCheck b25 — device-verified (встановлено на 15 Pro, iOS 26).
**Дім у Cookbook:** поруч із A2/A3 (manifest + PWA-head) — та сама тема «оболонка застосунку».

### Принцип: іконка — не окрема картинка, а рендер гліфа продукту

Найпоширеніша помилка — намалювати іконку «за зразком» логотипа. Тоді вона живе власним
життям: гліф у продукті змінюють, іконку забувають, і розбіжність ніхто не помічає роками.

**Правило:** іконка генерується **з тієї самої `d`-стрічки**, що стоїть у продукті.
Генератор лишається в теці як частина канону, не як разовий скрипт.

Якщо контур гліфа складається лише з `M`/`L`-сегментів (без Безьє) — SVG-рушій не потрібен
взагалі: контур парситься як полігон і заливається тим самим лінійним градієнтом
із тими ж `userSpaceOnUse`-координатами. Одна залежність (`Pillow`), відтворювано.

**Гліф з кривими, штрихом (`fill:none`, `stroke-width`) чи параметрами (EquipLens S38, 20.11.2026):** полігон не годиться —
**рендер гліфа береться в самого продукту чи стенда**: Chromium (Playwright) відкриває сторінку без мережі, читає
`svg` знака **за ознакою місця** (селектор, де знак стоїть у шапці), а кольори — обчислені сторінкою для кожної теми
(`getComputedStyle`); у файл іконки вони йдуть **літералами** (у окремому SVG `var(--g1)` розв'язувати нема від чого).
Габарит рахується `getBBox()` + половина штриха. PNG — скриншот того самого Chromium, RGB без альфи (п.1), з печаткою
`tEXt` = sha SVG-джерела: застарілий PNG ловить `--check` без браузера. `?v=` — хеш файла, не ручна версія (A4: синк
у 5 місцях зникає). Прилад — `EquipLens:tools/brand.py` (`tools/claude-code/CLAUDE_CODE.md` «Прилади продуктів»).
**Liquid Glass і веб-кліп (iOS 26–27, EquipLens S38, 20.11.2026):** скло іконкам дає система шарам Icon Composer (HIG «App icons»,
WWDC25 «Say hello to the new look of app icons»); веб-кліп бере пласку PNG — системного скла, канту й темного / тонованого варіанта нема
(Apple Developer Forums 801448 · 787919). Тому вигляд «скла» **запікається**: фон — фон самого продукту (EquipLens — обчислена аврора теми),
гліф — один шар скла (заливка + **один** рівний обідок + тінь шару); **кант іконки — запікати** (пристрій, iOS 27, 20.11.2026: веб-кліп системного канту не отримує, іконки в Dock — з ним): тонкий світловий штрих точно по краю маски (суперeліпс n≈5 — зовнішню половину відріже маска), яскравий угорі-ліворуч; темна смуга поруч читається другою рамкою — ні; блиск по краю гліфа **не малювати** (HIG: specular з артворку
прибрати; Konst: обідок з градієнтом + лінія блиску = «купа ліній одна в одній»; глоу — ледь-ореол, не неон). Судити — макетом на справжніх
шпалерах людини в масштабі 1:1, потім на телефоні.
Пастка детектора: headless Chromium 157 `Page.getInstallabilityErrors` дає `[]` навіть **без маніфесту** — зубів нема;
перевіряй завантаження кожної іконки за адресою відносно маніфесту і її розмір.

### Набір файлів

| файл | розмір | призначення |
|---|---|---|
| `apple-touch-icon.png` | 180 | iOS home screen |
| `icon-192.png` / `icon-512.png` | 192 / 512 | manifest `purpose:"any"` |
| `icon-192-mask.png` / `icon-512-mask.png` | 192 / 512 | manifest `purpose:"maskable"` |
| `favicon-32.png` | 32 | вкладка |

### Тверді обмеження

| # | Правило | Чому |
|---|---------|------|
| 1 | `apple-touch-icon` — **непрозорий** PNG | iOS підкладає під альфу чорне → прозорий фон дає чорну пляму |
| 2 | **Не заокруглювати самому** | iOS накладає власну маску-скваркл; своє заокруглення = подвійний кант |
| 3 | **Maskable = окремий рендер**, не той самий файл меншим | Android може обрізати до кола; гарантована лише центральна зона **80%**. Габарит гліфа: `any` ≈ 0.66 сторони, `maskable` ≈ 0.50 |
| 4 | Маніфест — **окремий файл поруч з `index.html`** | у `data:`-URI немає базового URL → відносні `"./"` і `icons[]` резолвити нема від чого |
| 5 | `"id":"./"` у маніфесті | без нього зміна `start_url` робить застосунок **новим** для Android → друга іконка поруч зі старою |
| 6 | Усі посилання з `?v=<білд>` | wsd 6.5 — GitHub Pages віддає `max-age=600` |

### Механізм: чому іконка не перемикається за темою

**Іконка робочого столу — статичний ресурс оболонки ОС, узятий у момент встановлення. <!-- copy-ok: рецепт; правило — wsd governance protocol -->
Застосунок не має каналу впливу на неї після встановлення.** Тема застосунку живе в <!-- copy-ok: рецепт; правило — wsd governance protocol -->
`localStorage`, до якого оболонка доступу не має; щоб іконка «слухала» тему, оболонка мусила б
отримати від нас **декларацію двох файлів**. JS тут безсилий принципово: він виконується
всередині застосунку, а іконка живе зовні.

**Наслідок для процесу:** після заміни `apple-touch-icon` уже встановлений ярлик своєї картинки
**не перечитує ніколи** — його треба видалити й додати заново.

> `[07.2026]` Каналу декларації light/dark/tinted-варіантів для веб-клипів не існує
> (для нативних застосунків він з'явився в iOS 18). **Перевірити при виході наступного
> мажорного iOS.** *(формат запису — wsd 12.10)*
> `[18.11.2026]` iOS 27 вийшов 14.09.2026 — веб: каналу для веб-кліпів досі не знайдено (Apple Developer Forums thread 801448 «How to make web shortcut icons mode-adaptive»; у видимих уривках Safari 27 release notes згадки нема) · **пристроєм не перевірено**; наступна звірка — при порті іконок або 15.12.2026 (FAB-1 В6).

### Вибір фону — device-рішення, не смак

iOS не малює іконкам ані рамки, ані тіні під маскою. Тому **темна іконка на темних шпалерах
втрачає силует** — судити треба на світлих, темних і фото-шпалерах, у реальному масштабі 60pt
і **серед сусідів**, а не окремо на порожньому тлі.

Стенд для цього — `icon-compare`, іменований варіант у `Lens_stagebench_manifest.md` §4-варіанти.

### Порт у продукт покроково (новий чи старий продукт без іконки) — Konst 20.11.2026: «щоб був готовий рецепт»

Прилад — ядро, `tools/claude-code/pwa_icon.py` (`icons` · `--check` · `--inject` · `--sheet` · `selftest`; `ICON-1`, Konst 20.11.2026:
«100% інші продукти візьмуть»). У продукт іде лише **JSON-конфіг** (зразок — `EquipLens:tools/icon.json`): `stand` (сторінка, що малює гліф) ·
`glyph` / `frame` / `ink_from` (селектори) · `theme_js` (як перемкнути тему) · `vars` (акцент і полотно) · `layers` (ролі шляхів гліфа:
`body` — скло, `rim` — лише обідок, `accent` — градієнт з ореолом, решта — лінії) · `style` · `out` (кадри, PNG, маніфест, оболонка, CSS) ·
`seal` · `deco` (лупа) і `season` (сезонні прикраси від лупи — рушій `tools/claude-code/season.js`, рецепт — `A134`). Гліф інакшої будови (заливка, кілька тіл) — нова роль шару в приладі разом із його `selftest`, не копія приладу в продукт.
Знак-напис шрифтом — окремо, прилад продукту `EquipLens:tools/brand.py wordmark` (кукбук-буфер «знак-контур»).

1. **Гліф — з продукту, не перемальовка:** селектор місця, де знак стоїть у шапці; Chromium без мережі; кольори теми — `getComputedStyle`.
2. **Фон — світ продукту:** обчислений фон сторінки теми (EquipLens — аврора `#sbox`), кадр тієї ж ширини, що й екран (px-градієнти).
3. **Гліф — один шар скла:** заливка-градієнт · **один** рівний обідок · тінь шару · акцент — ледь-ореол; штрих трохи сміливіший, ніж у шапці.
4. **Кант іконки — запечений** по краю маски (суперeліпс n≈5), лише `any`; maskable — без канту, гліф 0.50.
5. **Макет на шпалерах людини 1:1** (її скрін робочого столу, поруч з Dock) — до коміту; потім встановлення на телефон (A75: стара іконка
   не оновлюється — видалити й додати).
6. **Гейти:** `python3 <ядро>/tools/claude-code/pwa_icon.py --check <конфіг>` в `env_check` продукту обома режимами (кадр ≡ продукту · PNG розмір /
   тип 2 / печатка · маніфест · meta) — він же ловить, коли правка приладу ядра змінила іконку продукту; смоук — іконки з локального сервера.

**Манера, прикраса, частка гліфа (ICON-2 · ICON-3, Konst 26.11.2026 — значок QR Lens).** Конфіг продукту обирає: `look` — `glass-1`
(типова, як було: значки EquipLens і Маршруту) чи `glass-2026` (блиск по краю кожного шару, тінь під кожним шаром); **вибір — Konst з аркуша
обох** (`icons <конфіг> --sheet <тека>` — рядок на манеру), агент пропонує аркуш сам, коли чує «іконка» (гачок `konst-miss` режим `word`).
`deco` — шар-прикраса `magnifier` (лінза зі склом, ручка-циліндр, муфта; QR Lens 12): гліф стає в центр лінзи, тон ручки — від теми, зазор
гліф ⟂ лінза стереже прилад (конфіг з'їхав — помилка). Кольори — від акценту сторінки; точні — `deco.colors` (QR Lens — літерали ручного
12). Генератор повторює ручний значок 12 на 99,98 % пікселів (різниця > 24 / 255 — 0,02 %, середня 0,3; лишок — згладжування країв,
26.11.2026; Konst: «чому зупинятися на 90 %?»). Кант по краю маски (`rim_svg`, світло зліва-згори й справа-знизу) — той самий, що в EquipLens. `frac` — частка гліфа до сторони: правило п.3 (`any` 0.66) — точка старту, не закон: QR без лінзи
дихав на 0.60, у лінзі — 0.34; рішення — око Konst на аркуші, число — у конфіг.
**Звірка зі світом (26.11.2026):** гліф із фігур (`rect` · `circle`) → контури, як usvg (docs.rs `usvg` shapes.rs: радіус ≤ половини сторони,
`ry = rx`, коло — двома півдугами) — бібліотеку не тягнемо, вистачає правила; блиск по краю шару і групи «скло · тінь · блиск» — Apple Icon
Composer (developer.apple.com/icon-composer; WWDC26 8012: до 4 груп, тінь на білому кольорова, на темному нейтральна; заломлення — не беремо,
у SVG дороге й ріже дрібний гліф); «старий пресет лишається, новий обирають явно» — @vite-pwa/assets-generator `minimal` → `minimal-2023`.
**Значок змінено — на iPhone видалити й додати «Додому» заново** (iOS бере `apple-touch-icon` у мить додавання — WebKit 216197).
**Пуш показує значок того ярлика, що підписаний** (QR Lens / QR Admin, пристрій 27.11.2026: новий ярлик поруч зі старим — пуш прийшов зі
старим значком): iOS поле `icon` у `showNotification` ігнорує (WebKit bug 280162; Apple Developer Forums 740688), а видалення ярлика забирає
його дані й підписку (webkit.org/blog/13878). Тому після нового значка: старий ярлик — видалити, у новому — **заново увімкнути сповіщення**. Пристрій ✓ 27.11.2026 (Konst: старі видалив, у нових увімкнув — пуш прийшов з новим значком).

Пастки, що вже коштували раунду (EquipLens S38): обідок з градієнтом + лінія блиску = «купа ліній» · неоновий глоу · темна смуга біля канту =
друга рамка · підкидання в детекторі лише в одну тему, коли іконка з іншої · макет у координатах показу, а не оригіналу скріну (×1.22).

### Джерело

`StockCheck_session_summary_b25_PWA.md` · `StockCheck_icon_gen.py` · `manifest.json` ·
`StockCheck_port_b25.html` р.10–16. Механіка штриха і кривих — EquipLens S38 (20.11.2026), `EquipLens:tools/brand.py`;
світ — MDN «Define your app icons» · Progressier «why a PWA icon shouldn't have purpose any maskable» (20.11.2026).

## A79. Блок «Обслуговування»: самоперевірка версії + встановлення на робочий стіл ✅

**Задача.** Односторінковий PWA, розданий колегам за посиланням, не має каналу сказати
користувачеві «ти на старому білді». Магазину застосунків немає, push немає, бекенду немає.

**Механізм.** Застосунок — **один HTML-файл**, тому він може перевірити себе сам:
`fetch(location.pathname,{cache:'no-store'})` тягне власне тіло, регекс дістає з відповіді
константу `APP_BUILD` (wsd 10.6) і порівнює з тією, що вже в пам'яті. Розбіжність = є оновлення.
Застосування — `location.replace(pathname+'?v='+ver)`: query-рядок обходить HTTP-кеш,
бо для браузера це інший URL.

**Чому не service worker.** SW купує лише вікно `max-age` хоста ціною власного кешу,
циклу оновлення SW і класу помилок «застряг на старій версії SW». Заміряно на GitHub Pages:
`max-age=600` — кеш протухає сам за 10 хв звичайного користування, після чого свіжа версія
підтягується без жодного коду. Постійна складність в обмін на десятихвилинну затримку — невигідно.
*(StockCheck b27 §6 → рішення 08.2026; повний розбір у `kernel/modules/Lens_module_1_maint_v1.md` §1.)*

**Встановлення — дві різні платформи, дві різні гілки:**

| платформа | канал | що робимо |
|---|---|---|
| Android / Chrome | `beforeinstallprompt` | перехопити подію, `preventDefault()`, зберегти її; `prompt()` викликати **лише за тапом користувача** |
| iOS / Safari | каналу немає | покрокова інструкція «Поділитись → На екран Додому» |

Без `preventDefault()` браузер показує власний банер у свій момент — користувач його змахує,
і подія більше не приходить **ніколи** за цей візит. Перехоплення переносить рішення в те місце
інтерфейсу, де людина його шукає. `appinstalled` прибирає кнопку після успіху.

**Детект режиму — `display-mode:standalone`**, не `--sab` і не сам `navigator.standalone`
*Уточнення iOS (QR CC-8, 11.10.2026, журнал воркера):* «застосунок з «Додому»» на iOS — `navigator.standalone === true`; `display-mode: standalone` істинний і у вікні посилання, відкритого із застосунку на «Додому» (WebKit bug 250651) → для вигляду (відступи, бари) `display-mode` годиться, для **підрахунку чи логіки «з Додому»** — `navigator.standalone` (A110).
(A11/A12). `env(safe-area-inset-bottom)` дорівнює 0 у Safari і ~34px у PWA, але це **наслідок**
режиму, а не його ознака: на пристрої без вирізу він 0 в обох.

**Датовані спостереження (wsd 12.10):**
- `[08.2026]` `beforeinstallprompt` у Safari **відсутній**. Перевірити при наступному мажорному iOS. `[18.11.2026]` Safari 27 — підтримки не знайдено; позицію WebKit щодо `beforeinstallprompt` на W3C у лютому 2026 запитано, відповіді в листуванні нема (public-webapps 2026JanMar/0016) · наступна звірка — 15.12.2026 (FAB-1 В6).
- `[08.2026]` GitHub Pages `Cache-Control: max-age=600`. **При зміні хостингу висновок про SW
  не переноситься** — на хості з довгим `max-age` вікно застарілості інше.

**Анти-приклад.** Класи блоку в першій редакції звалися `.sec`/`.pri`. Вони зіткнулися
з глобальними `.sec` (секційний заголовок списку) — і колізія доїхала до девайса. Скоуп
`.ins-cta .sec` не рятує: він перебиває лише **оголошені** властивості, а `text-transform` /
`display` / `margin` протікають далі. Перейменовано на `.ins-sec`/`.ins-pri`.

**Детектор (К2).** Перед вставкою модуля в новий продукт — `grep '\.ins-'` і `grep 'fx-duo'`
дають **0** збігів. Після вставки — device-тест **трьох** оточень (Safari · webview · standalone),
бо гілка встановлення в кожному поводиться інакше.

**Код:** `kernel/modules/Lens_module_1_maint_v1.md` — CSS 182 · HTML 36 · JS 298 рядків, знято з
`StockCheck_port_b28.html` (device✓ XS/iOS 18 · 15 Pro/iOS 26 · Android).
**Матриця:** `StockCheck_maint_jsdom_matrix.js`, 61 твердження.

**Кандидат п'ятої функції — діагностичний шар** (EquipLens S55, 02.12.2026): «Про застосунок» з номером версії → 7 дотиків по номеру → Рентген; видима «Копіювати стан для підтримки». Метод і знахідки — A128; продуктовий план — `EquipLens:lens/XRAY-1_brief.md`.

-----

## A80. Мінімальний xlsx-writer без бібліотек (ZIP+XML вручну) ✅

**Задача.** Віддати табличні дані назовні так, щоб файл однаково відкривався на ПК-Excel,
мобільному Excel і у в'юверах — з офлайн-PWA, без CDN і без збірки.

**Чому не CSV.** CSV **не несе інформації про власний роздільник** — його обирає програма
адресата за системним *List separator*. Той самий файл, що правильний у нас, розсипається
в іншій локалі. Будь-який «фікс роздільника» лише переносить помилку на іншу локаль,
а не усуває клас. Формат для міжлокального обміну має бути **самоописовим**.
*(Прецедент: StockCheck b28: назви SKU з комами рвались навпіл у керівника, у нас виглядали правильно.)*

**Чому не SpreadsheetML.** Дає діалог «формат не відповідає розширенню» при кожному відкритті.

**Що таке xlsx насправді:** ZIP із XML-частин. Мінімальний робочий набір — 5 файлів:
`[Content_Types].xml` · `_rels/.rels` · `xl/workbook.xml` · `xl/_rels/workbook.xml.rels` ·
`xl/worksheets/sheet1.xml`. Плюс `xl/tables/table1.xml` + зв'язок, якщо потрібна Excel-таблиця.

**Три вузли, на яких падають саморобні генератори:**

1. **CRC32 обов'язковий** на кожен запис ZIP — без нього архів не відкривається взагалі.
   Таблиця з 256 значень будується один раз при старті.
2. **`inlineStr` замість `sharedStrings`** — на порядок простіший генератор; після deflate
   виграш від таблиці рядків — одиниці відсотків, не варте ускладнення.
3. **Формули пишуться з кешованим `<v>`.** В'ювери формул **не рахують**: без кешу
   обчислювані колонки порожні саме там, де файл показують керівнику. Excel перерахує сам,
   в'ювер покаже кеш — обидва сценарії закриті.

**Стиль таблиці — один атрибут**, не інструментарій: `TableStyleMedium7` у `tableStyleInfo`.
⚠ **Межа формату:** xlsx **не зберігає** кольори вбудованих стилів — у файлі лише **ім'я** стилю,
палітру тримає Excel. LibreOffice і сторонні в'ювери покажуть інший відтінок. Це не дефект
генератора: оригінальний корпоративний файл поводиться так само.

**Детектор (К2).** Формат, що йде назовні, перевіряти **парсером адресата** (`openpyxl` ≈ Excel),
а не оком: око не бачить класу помилок «залежить від локалі отримувача». Замір = «N рядків, <!-- copy-ok: рецепт; правило — wsd patch_check -->
таблиця «X», кеш комірки N2=…» — конкретні числа, не «виглядає правильно» (wsd 6.6, 10.5).
**Гейт пакета (К2).** Прилад сам пише .xlsx → перед видачею `python3 <ядро>/tools/Lens_xlsx_strict.py <файл.xlsx>`; ✗ або код виходу ≠ 0 → не видавати.
`openpyxl` поблажливіший за Excel: висяче посилання між частинами пакета він мовчки минає, а Excel показує вікно відновлення.

**Код:** `StockCheck_port_b28.html` — `crc32`/`CRC_T` · `deflateRaw` · `zipBuild` ·
`xe`/`colName`/`u8` · `sheetXml` · `tableXml` · `STYLES` · `buildXlsx`.
Заміряно: 218 КБ сирих → 25 КБ у файлі; device✓ ПК-Excel · мобільний Excel · iOS.

-----

## A81. `CompressionStream('deflate-raw')` — нативна заміна ZIP-бібліотеки ✅

**Задача.** Стиснути дані всередині PWA без JSZip/pako: single-file архітектура, офлайн, без CDN.

**Механізм.** `new CompressionStream('deflate-raw')` — вбудований у платформу
потоковий deflate. `deflate-raw` дає **голий** deflate-потік без zlib-обгортки — рівно те,
що очікує ZIP-запис із `method 8`. Варіант `'deflate'` додав би 2-байтовий заголовок
і 4 байти Adler-32, і архів не відкрився б.

**Фолбек на `store` (method 0) обов'язковий.** ZIP дозволяє нестиснені записи, тож при
відсутності API файл усе одно валідний — просто важчий. Гілку фолбеку треба лишати
навіть коли підтримка виглядає повною: вона коштує кілька рядків і рятує від тихої відмови.

**Детектор (К2) — вага файлу.** Store дає **×8–9** проти deflate на тих самих даних.
Це дешевший і надійніший симптом, ніж лог: користувач бачить розмір у шері й одразу знає,
якою гілкою пішов код. StockCheck b28: deflate 10–16 КБ · store дав би 80–140 КБ.
Іменований симптом замість консолі — та сама вимога, що й wsd 6.6.

**Датоване спостереження (wsd 12.10):** `[08.2026]` `CompressionStream` — Safari 16.4+,
Chrome 80+. Перевірити при зміні мінімальної цільової версії iOS.

**Код:** `deflateRaw()` у `StockCheck_port_b28.html`. Пара до **A80**.

-----

## A85. `localStorage` у PWA: що розділяє сховища і чотири механізми втрати ✅

**Тригер.** Продукт тримає стан користувача в `localStorage`; або постало питання
«чому дані зникли», «де безпечно тестувати польові дані», «чи безпечний бамп білда».

### Механізм (12.10 — окремо від спостереження, бо переживе зміну платформи)

**1 · Сховище прив'язане до ORIGIN = `scheme + host + port`.**
ШЛЯХ НЕ РОЗДІЛЯЄ: `/a/index.html` і `/b/index.html` на одному хості ділять одне
сховище. Розділяють: `http` vs `https`, `www` vs без `www`, інший піддомен, інший порт.
**Query-рядок не розділяє нічого** — `location.replace(pathname+'?v='+build)` з A79
(cache-bust самооновлення) для даних безпечний за побудовою.

**2 · Окремо від origin стоїть КОНТЕЙНЕР.**
На iOS застосунок, доданий на робочий стіл, має власне сховище, ізольоване від
вкладки Safari **за тією ж адресою**. Видалив іконку й додав знову — контейнер
створено з нуля; дані попереднього не переносяться і не зливаються.

**3 · Наслідок для preview-збірок.** Вони мають своє сховище **не тому, що новий
шлях**, а тому що відкриваються з іншого origin (`blob:` / `file:` / окремий хост
показу). Практичний наслідок той самий, причина інша — і саме через невірно названу
причину діагноз ставиться не туди.

### Спостереження [08.2026] — чотири механізми втрати, жоден не є дефектом коду

За замовчуванням origin живе в режимі **best-effort**: персистентність не
гарантована. Звідси чотири канали втрати, і вони б'ють по РІЗНИХ оточеннях —
плутати їх означає ставити діагноз не туди.

|# | механізм | б'є по вкладці Safari | б'є по встановленій PWA |
|---|---|---|---|
|1|**ITP, 7 днів** без взаємодії|**так**|**ні** — home-screen застосунок не є частиною Safari і має власний лічильник днів|
|2|**Витіснення під тиском місця** (best-effort)|так|**так** ← найімовірніша причина, коли PWA втратила дані|
|3|**«Clear History and Website Data»**|так|**так** — очистка Safari знімає й дані home-screen застосунку|
|4|**Перевстановлення PWA**|—|так, контейнер створюється з нуля|

**Механізм 2 знімається одним викликом — і це ЄДИНИЙ канал, на який код взагалі
має вплив:**

```js
/* origin у persistent-режимі виключено з витіснення (webkit.org/blog/14403) */
if (navigator.storage && navigator.storage.persist) {
  navigator.storage.persisted().then(ok =>
    ok ? true : navigator.storage.persist());
}
```

Дозвіл видається **без промпту** — за фактом встановлення на робочий стіл і
регулярної взаємодії. Викликати треба **при кожному поверненні у видимість**, не
один раз на старті: режим документовано скидається між сесіями. Прапорець
результату тримати **в пам'яті, не в `localStorage`** — писати діагностику в те
саме сховище, надійність якого перевіряєш, безглуздо.

**`navigator.storage.estimate()` (iOS 17+)** віддає реальні `usage`/`quota` origin:
до iOS 17 стартовий ліміт був 1 ГБ, тепер квота рахується від обсягу диска. Для
`localStorage` власний ліміт ~5 МБ лишається чинним окремо.

*Перевірити при наступному мажорному iOS.* `[18.11.2026]` iOS 27 вийшов — **не звірено** (FAB-1 В6): перший продукт, що міряє квоту, звіряє `storage.estimate()` на iOS 27; до того число — для iOS 17–26.

### Правило, що з цього випливає

**Для продукту, який тримає дані лише в `localStorage`, резервна копія — частина
функціоналу, а не зручність.** Жоден із чотирьох механізмів не питає дозволу, не лишає
сліду і не має undo: стерте значення не відрізняється від того, якого не було.
Канал резерву на iOS — `navigator.share({files:[...]})` → «Зберегти у Файли» →
iCloud Drive, і зворотно `<input type="file">`. Прямого JS-API до iCloud немає;
автосинхронізація вимагає бекенда й акаунта, тобто іншого класу продукту.

**Польові дані збирати ТІЛЬКИ на сталій адресі** (встановлена PWA або `index.html` <!-- copy-ok: рецепт; правило — wsd patch_check -->
хоста), ніколи в preview-збірці.

### Анти-приклад (StockCheck, 15.08.2026)

Діагноз «дані зникли» ставився за формулюванням «сховище прив'язане до адреси
документа, новий шлях = власне сховище». Формулювання називає не той механізм:
шлях не розділяє нічого, розділяють origin і контейнер. Далі помилка повторилась
на другому колі: першим підозрюваним названо ITP, який по встановленій PWA не
б'є взагалі. Обидва рази діагноз ішов від механізму, який у цьому оточенні
неактивний, тоді як активний (витіснення best-effort) не перевірявся — і саме він
знімається п'ятьма рядками коду, яких у білді не було.

### Детектор (К2)

Рядок «Пам'ять додатка» мусить **розрізняти два стани**: `0.0 КБ` = origin порожній
(механізми 1–3) vs ненульова вага без візитів = origin живий, зник саме ключ даних.
Якщо обидва стани показуються однаково — детектора немає, і причина втрати
невстановлювана в полі. Машинна перевірка: `StockCheck_b32_6_s20_smoke.js`, блок N2,
твердження «два стани РІЗНІ на вигляд».

-----

-----

# Частина C — Чек-лист deploy (перед видачею колегам)

Чек-лист deploy живе у `kernel/wsd/Lens_patch_check_protocol.md` 10.9 (переїхав 12.11.2026 — це процес, не патерн); технічні деталі пунктів — A-записи вище. Орієнтація: правило — «landscape не ламає лейаут» (не lock: воно тримається, навіть коли lock не спрацював).

-----

**Кінець.** Будь-який пункт Частини A валідований на iPhone XS iOS 18 PWA через QR Lens production. Точний код — grep у `QR_Lens_preview_batch22.html` (стандарт) / `Drive_Lens_preview_batch10_2.html` (swipe-пігулка A22, sheet-анімація A18).

## A110. Лічильник відвідувань PWA на iOS — свій, на воркері, з режимом відкриття ✅

**Тригер.** Треба знати, чи відкривають застосунок (команда на iPhone), скільки разів і **як**: з «Додому», у Safari чи посиланням з іншого застосунку; або тривога «застосунок не відкривали N днів».

**Чому не готова аналітика.** Маячок Cloudflare Web Analytics з iPhone **не дійшов жодного разу** (тест Konst 10.10.2026: Safari, приватна вкладка, застосунок з «Додому» — 0 подій; з Chromium контейнера — є). Правило й вікна GraphQL — `tools/cloudflare/CLOUDFLARE.md` §2 п.16. Сторонні лічильники — ще один домен, cookie, блокувальники; нам треба лише «скільки разів і як». <!-- copy-ok: прецедент; дім правила — CLOUDFLARE.md -->

**Рішення — три частини.**
1. **Воркер відповідає лише на `POST /hit`**, файли сайту Cloudflare віддає сам, без коду (асети першими — developers.cloudflare.com/workers/static-assets, 10.10.2026). Лічильник = **кількість запусків скрипту** (Workers Analytics `workersInvocationsAdaptive`, `scriptName`): ні сховища, ні cookie, ні імен. Режим і привід — рядком у журнал (Workers Logs, 3 дні):
```js
export default { async fetch(req, env) {
  const u = new URL(req.url);
  if (u.pathname === '/hit' && req.method === 'POST') {
    console.log(JSON.stringify({ hit: (u.searchParams.get('m') || '?').slice(0, 4), r: (u.searchParams.get('r') || '?').slice(0, 5) }));
    return new Response(null, { status: 204, headers: { 'cache-control': 'no-store' } });
  }
  return env.ASSETS.fetch(req);
} };
```
2. **Сторінка шле `/hit` на відкриття й на повернення** (`visibilitychange` → visible), не частіше раз на 10 хв **з кожного режиму** (`localStorage` за ключем режиму), `sendBeacon` (переживає перезавантаження), запасний — `fetch(…, {keepalive:true})`:
```js
var M = navigator.standalone === true ? 'home' : matchMedia('(display-mode: standalone)').matches ? 'view' : 'web';
function hit(r){ try{ var k='hit-'+M, t=+localStorage.getItem(k)||0; if(Date.now()-t<6e5) return; localStorage.setItem(k,String(Date.now())); }catch(e){}
  var u='/hit?m='+M+'&r='+r, ok=false; try{ ok=!!(navigator.sendBeacon&&navigator.sendBeacon(u)); }catch(e){}
  if(!ok) try{ fetch(u,{method:'POST',keepalive:true,cache:'no-store'}).catch(function(){}); }catch(e){} }
hit('load'); document.addEventListener('visibilitychange', function(){ if(document.visibilityState==='visible') hit('back'); });
```
3. **Режим — за API, не за ознакою на око.** `home` — `navigator.standalone === true` (iOS, застосунок з «Додому»). `view` — `display-mode: standalone` істинний, а `navigator.standalone` ні: так поводиться **вікно посилання, відкритого із застосунку на «Додому»** (QR Admin → «Сайт»; WebKit bug 250651, 11.10.2026). `web` — решта (Safari, інші браузери).

**Чому не інакше / підводні камені** (кожен — заміряний, QR CC-8 · CC-9):
- **`display-mode: standalone` на iOS — не «з Додому»**: він істинний і у вікні посилання з застосунку → сам по собі дав би «з Додому» там, де людина в Safari-вікні. Тому A11 для **детекту «з Додому» на iOS** — `navigator.standalone` (див. уточнення в A79).
- **Рядок браузера (`Safari/604.1`) — не ознака режиму**: він є і в `home`, і в `view` (журнал воркера 11.10 спростував гіпотезу агента за годину).
- **10 відкриттів → 1 у лічильнику — так задумано** (не частіше раз на 10 хв з режиму); числа — «відкриття», не «люди». Плюс затримка Workers Analytics — кілька хвилин; майже наживо — лише журнал воркера.
- **iOS тримає застосунок з «Додому» в памʼяті**: повернення не перезавантажує сторінку → `hit('back')` на `visibilitychange`, і окремо — самоперевірка версії (A79: HEAD без кешу, інший ETag → перезавантаження; HTML воркера — `max-age=0, must-revalidate`).
- **Шум** — сканери на неіснуючі адреси теж запускають скрипт; прийнято (рахуємо відкриття; для точності — рахувати лише рядки `hit` з журналу).
- **Старий ярлик «Додому»** з версією сторінки без лічильника не рахує, доки iOS не перевантажить сторінку — вирок після оновлення: повністю закрити застосунок або перевстановити ярлик.

**Перевірка.** Скрипт сторінки — у браузері з підробленим сервером (зразок `QR-Lens:tools/qr_fresh_test.mjs`: відкриття · повернення · нова версія → перезавантаження · режим `home`; `--inject` → ✗). **Вирок — телефон:** з «Додому», у Safari, посиланням з іншого застосунку → у журналі воркера мають бути три різні `m=` (Workers Logs: фільтр `$metadata.service` = воркер сайту).

**Розбивка за режимом** («з Додому N · посиланням M · Safari K»): Workers Analytics режиму не знає — лише журнал (`hit` у повідомленні, 3 дні); тиждень і більше — загальне число з Analytics (`CLOUDFLARE.md` п.16 — вікна ≤ 5 днів).

**Анти:** Web Analytics для команди на iPhone · детект «з Додому» лише за `display-mode` · рахувати кожен `visibilitychange` без обмеження (злива від перемикань) · cookie чи імена людей заради лічильника · шукати режим у рядку браузера.

*Провенанс:* QR Lens CC-8 (10–11.10.2026: маячок → свій лічильник, журнал воркера, режими home/view/web), CC-9 (рецепт). Зразок — `QR-Lens:worker/site.js` + `QR-Lens:tools/QR_Lens_template_v2.html` (скрипт «Свіжість і відвідування»), адмінка — `QR-Lens:admin/worker.js` «Сервер».

## A111. Веб-пуш у PWA на iOS — SW лише для пушу, свої ключі, пуш про результат дії ✅

**Тригер.** Застосунок з «Додому» має сам сказати людині, що сталося (дія завершилась, щось зламалось), навіть коли він закритий.

**Межі платформи (джерела з датою — щоб не шукати вдруге):**
- **Лише застосунок з «Додому»**, iOS/iPadOS 16.4+; у вкладці Safari Push API нема. Дозвіл — **лише першою дією тапу** людини (webkit.org/blog/13878, 2023; підтверджено тапом Konst 11.10.2026).
- **⚠ Apple відкидає пуш із заголовком `Topic`** (400 `BadWebPushTopic`; з 25.11.2026, github.com/omri1701/miko/issues/119 та ще 9 проєктів; Світло УЗ 22.12.2026 — 6 відмов 400 із 6 на iPhone Konst; того самого дня QR Admin слав без `Topic` на той самий `web.push.apple.com` 7 разів, відмов 0; 23.12 без `Topic` на тому ж iPhone XS банер дійшов): на `web.push.apple.com` `Topic` не слати взагалі, іншим службам — можна, на 400 — повтор без нього. Банери склеює `tag` у тілі. З вигаданим каналом Apple каже `BadWebPushToken` і `Topic` не перевіряє — судить лише справжній телефон. Зразок — `svitlo-uz:site/src/push-hub.mjs`, `send`.
- **Вигляд на iOS жорсткий:** заголовок → рядок **«from <назва застосунку>»** → текст. Рядок «from» додає система, прибрати не можна (Progressier, 17.01.2026); в українському iOS він **англійською** (скрін Konst 11.10.2026 — Apple не переклала). Окремого підзаголовка у веб-пуші нема: Declarative Web Push (iOS 18.4+) — `title` · `body` · `navigate` (+ `app_badge` на верхньому рівні — WebKit bug 293457) (webkit.org, Safari 18.4/18.5).
- **Іконка в пуші — іконка «Додому»** (manifest `icons` + `apple-touch-icon`); без неї iOS малює літеру-заглушку. Іконку iOS запамʼятовує при додаванні → після зміни — **додати ярлик заново**.
- **Підписки на iOS губляться** (після бездіяльності — свідчення розробників, не перевірено) → 404/410 від сервісу пушу = «увімкни ще раз», не мовчки.

**Рішення (QR Admin, без бібліотек):**
1. **SW лише для `push` і `notificationclick`** — без `fetch` і `caches` (жодного старого кешу; смоук сторожить, що їх нема). Тап → `clients.openWindow(url)` або фокус наявного вікна.
2. **Ключі VAPID воркер створює сам** при першому зверненні й тримає в KV — секрет не йде через чат і руки людини (ризик прийнято: хто має токен акаунта з KV, міг би слати пуші, даних не розкриває).
3. **Шифрування й підпис — свій код на WebCrypto:** aes128gcm (RFC 8291), JWT ES256 (RFC 8292, `aud` — origin сервісу пушу, `exp` ≤ 24 год). Тест — **незалежна реалізація** розшифровує (`node:crypto`), не код воркера.
4. **Пуш про результат дії — cron воркера, не клієнт:** раз на хвилину (мінімум Cloudflare, точність ±1 хв) дивиться стан (збірки), нова завершена подія → **один пуш на подію**; перший запуск лише запамʼятовує стан; стан у KV — запис лише на зміну; список підписок — лише коли є що слати; прев'ю-гілки й технічні правки — тиша. Ліміти — `tools/cloudflare/CLOUDFLARE.md` §2 п.17 (5 cron на акаунт Free, CPU 10 мс; замір — 2 мс).
5. **Текст:** заголовок ≤ 30 знаків, тіло ≤ 100 (рахує тест — найдовший варіант, не зразок); суть і час — у перших словах: згорнутий банер Poco показує ≈ 9 знаків заголовка й ≈ 17 тіла, iPhone XS на екрані блокування — ≈ 27 заголовка й ≈ 30–37 у рядку тіла (знімки Konst 24.12.2026; офіційної межі нема, clevertap.com, 24.12.2026). Заголовок — **подія, не назва застосунку** (назву iOS пише сам у «from»; вибір Konst 11.10.2026 — «подія першою»: «назва першою» дає «QR Admin / from QR Admin» — дубль; для порівняння на телефоні — два пробні пуші поруч); тіло — що далі («Дій не потрібно» лише в інформаційних); ті самі слова, що на екрані; дата — з даних (мітка без року теж має розбиратись — живий пуш 11.10 дав «Попередню версію» замість дати).

6. **Відповідь служби — одна функція на всі місця відправки** (QR Lens CC-31, 23.12.2026; дві панелі поспіль звинуватили телефон, коли відмовила служба). Прийнято — 2xx: це «служба взяла», не «банер показано». 404 і 410 — підписка мертва, прибрати, звіривши, що адреса під ключем та сама (поки служба відповідала, телефон міг підписатись знову). Будь-яка інша відмова підписку не чіпає. Обрив, тайм-аут (10 с) і збій сховища ловити на кожному телефоні окремо, інакше один зупиняє решту.
   - **403** — помилка автентифікації нашого запиту (Apple): підписка лишається, причину читати в `reason`.
   - **Причина:** Apple — JSON, ключ `reason` ([перелік](https://developer.apple.com/documentation/usernotifications/sending-web-push-notifications-in-web-apps-and-browsers), читано 23.12.2026); Mozilla — `message`; Google — текст. До журналу — `status`, `reason`, `host`: спершу вирізати значення самої підписки (`auth` — лише 22 знаки, фільтр «довгих ключів» його не бачить), тоді безпечні знаки, ≤ 120.
   - **Людині:** «Не надіслано: Apple відхилила наш запит (`BadWebPushTopic`)». Нуль прийнятих ≠ «сповіщення не ввімкнено» і ≠ «Надіслано · 0».
   - **Поруч із причиною — кнопка копії для Claude** (внутрішня панель): дія · відповідь служби · час · версія сторінки; вікно копії лежить вище за пульт, інакше його не видно. Зразок — `QR-Lens:tools/QR_Lens_zvit_template.html` `copyClaude`.
   - **Про збій пуша не скажеш пушем:** позначка на головному екрані панелі, окремим записом стану (не з журналу, де її витіснить), гасне наступним прийнятим.
   Зразок — `QR-Lens:admin/worker.js` `pushOne` · `sendTo` · `pushMark`; випадки й зуби — `QR-Lens:admin/smoke.mjs`, блок `QRL-30`.

**Пуш команді — публічний застосунок без входу (QR Lens CC-10, 12.10.2026):**
- **Хто може:** iPhone — лише застосунок з «Додому»; у вкладці Safari `PushManager` нема, і «нема API» не відрізнити від «старий браузер» → спершу iOS + `navigator.standalone`, потім API (Apple Forums 732594; pushpad, 11.10.2026), у Safari — кроки «На екран „Додому“» замість кнопки. Android — і вкладка Chrome, і встановлений застосунок; з Chrome 155 запит дозволу не блокує й може скінчитись `'default'` без відповіді — стежити `navigator.permissions.query({name:'notifications'}).onchange` (developer.chrome.com, 22.07.2026). Дозвіл — лише з тапу, `requestPermission()` першим рядком обробника.
- **Підписки — на публічному воркері, ключ і cron — спільні з адмінкою:** той самий KV прив'язаний до двох воркерів (ключ VAPID один), префікс підписок команди окремий; публічна адреса приймає лише https-адреси відомих сервісів пушу (Apple · FCM · Mozilla · Windows), тіло ≤ 2 КБ, Origin, запис KV — лише нової підписки (Free — 1 000 записів/добу на акаунт). Ключ VAPID сторінка бере **після** тапу: кожен запит до воркера — ще й «відвідина» лічильника (A110).
- **SW команди:** без `fetch` (порожній обробник — лише витрата, W3C TAG #815), з `pushsubscriptionchange` (браузер замінив адресу → підписатися знову й сказати воркеру). Розсилка: 404/410 — підписку геть без повтору (RFC 8030; pushpad).
- **Що шлемо команді:** лише подію для неї («Базу QR-кодів оновлено») — після збірки ✓, не на відкат і не на збій; словник команди, не адміна.
- **Хто й що пише команді** — пульт сповіщень, `A136`.
- **Як люди дізнаються:** тимчасове табло «Новинка» — `A112`; постійний тумблер — у розділі «Про застосунок» (A52 `.sw`).

**Перевірка.** Смоук: підписка (хибний ключ → 400, чужа сторінка → 403), пробний пуш розшифровано незалежно, підпис дійсний, 410 → підписку прибрано; 400 із причиною → підписка ціла, причина в журналі, панель не каже «надіслано»; заголовка `Topic` нема в жодному запиті; cron: перший запуск — тиша, подія → один пуш, повтор — тиша, прев'ю — тиша, злива після паузи — ≤ 1; зуби — мутація вимикає **всю** властивість (одна лінія захисту з двох — не зуби). **Вирок — телефон:** «Пробне» з «Додому», вигляд банера й центру сповіщень; ієрархію тексту — два пробні пуші поруч.

**Анти:** SW з кешем «заодно» · ключі VAPID руками через чат · назва застосунку в заголовку · пуш на кожен запуск cron (без памʼяті) · бібліотека web-push заради двох RFC · «іди тестуй» без пробного пушу.

*Провенанс:* QR Lens CC-10 (пуш команді: `QR-Lens:worker/site.js` `/push/*`, `QR-Lens:docs/sw.js`, `QR-Lens:tools/qr_push_ui_test.mjs`) · QR Lens CC-8 (4-а: підписка, «Пробне», смоук 110/110) · CC-9 (4-б.1: cron, вирок ієрархії, іконка — примірка `QR-Lens:lens/shots/` `QRL-12_ikonka`). Зразок — `QR-Lens:admin/worker.js` (`webPush`, `push`, `cron`, `SW_JS`), тест — `QR-Lens:admin/smoke.mjs` (4-а, 4-б).

## A115. Оновлення без перезавантаження: дані — на місці, код — м'яко й на те саме місце (адмінка ✅ · застосунок ✅ iPhone, EquipLens 27.11)

**Тригер.** Застосунок відкритий (iOS тримає PWA з «Додому» в пам'яті годинами), а на сервері з'явились нові дані чи нова версія коду. Людина не повинна «закрити й відкрити», і не повинна втратити місце, де була.

**Механізм — дві дороги, вибір за тим, що змінилось.**
1. **Змінились лише дані → підміна на місці, без перезавантаження.** Дешевий запит стану (`/api/status` — номер версії даних) на поверненні (сховано ≥ 5 с) і раз на 60 с на екрані; нове → сторінку тягнемо фоном (`fetch(location.pathname, {cache:'no-store'})`), з неї беремо лише дані, перемальовуємо змінене, прокрутку тримаємо (`scrollTo(0, y)`); нова дія (кнопка) **виростає на своєму місці** — місце розкривається, сусіди їдуть плавно (`.zv-grow`: висота 0 → авто, подвійний `requestAnimationFrame`). Зразок — `QR-Lens:tools/QR_Lens_zvit_template.html` `liveSwap` · `zvGrow`.
2. **Змінився код (або підміна не вдалась) → одне м'яке перезавантаження, повернення на місце.** Перед `location.reload()` місце — у `sessionStorage` (переживає перезавантаження тієї ж вкладки); на старті читається **раз** і стирається; повернення — **до першого кадру й без руху** (кінцевий стан одразу, як «менше руху» — A27). Застосунок QR: вкладка · аптека (за адресою, не індексом) · QR у каруселі (за кодом) · прокрутка · режим — `QR-Lens:tools/QR_Lens_template_v2.html` `placeSave` · `placeBack`; адмінка — вкладка (`zvSoft`).
3. **Що є «новим» — вирішує продукт.** У QR новий **звіт** — свідомо чистий старт (людина щотижня заходить і обирає себе, рух «нові дані» грає), повертаємо місце лише проти **того ж** звіту й представника. Ключ ідентичності — дата звіту + ім'я, не порядковий номер.

**Підводні камені (заміряні: QR CC-15 … CC-18 · AE S129 · S132):**
- **Не під пальцем:** відкритий шіт, своя довга дія (завантаження, «Оновити») → чекати наступної перевірки, не міняти екран під людиною.
- **Дані на місці, а картинка й кеш — старі (AE S129, B115 rev 44, пропуск Konst: робот змінив фото й інструкцію — видно лише після F5):** підміна даних мало: (1) картинка з тією самою адресою береться з пам'яті сторінки — нове фото = нова адреса (`?v=` з джерела / дати, GitLab MR 244026, 05.11.2026); (2) свої кеші (файли на запис, вікна) скидати разом з даними, на зміну мітки прогону; (3) дію, що запускає оновлення в іншому місці (робот, сервер), закривати підсумком «було → стало» там, де людина натиснула, — інакше «нічого не змінилось» і людина скасовує зроблене.
- **Місце після F5 (AE S129):** екран і вибір — у `sessionStorage` вкладки (на `pagehide` і `visibilitychange: hidden` — див. «Зберігати на двох подіях»), повернення — лише коли `PerformanceNavigationTiming.type === 'reload'` (відкриття адреси заново — з початку; інакше прилади й закладки потрапляють у чуже місце — заміряно: гейт публікації AE червонів), закриті двері (квиток минув) — на старт.
- **Вибране — ще й у межах екрана (AE S132):** відновлений вибір, якого не видно, — пів місця (інспектор показує рядок, якого нема на екрані). Після відновлення — `scrollIntoView({block:'center'})`, **лише коли** вибране поза вікном (`center`, не `start`: під липкою шапкою не ховається, без «магічного» відступу — MDN `Element.scrollIntoView`, 06.11.2026); лише на подію людини (F5, зміна пошуку), не на кожне перемальовування — довантаження фото перемальовує список і смикало б того, хто прокрутив сам. Вибір **за замовчуванням** — перший у **видимому** порядку (групи, як показано), не `rows[0]` сортування: на AE «3-Дінір» за алфавітом стояв на 6 екранів нижче. Прилад — `AE-Simulator:tools/stand/a3/live_walk_v1.py` «вибране видно» (зуби `LIVE_INJECT=4` · `5`).
- **Без циклу:** одне м'яке перезавантаження на мітку (`zv-soft-tag`), бо зламаний новий код інакше перезавантажує себе без кінця.
- **Без згасання сторінки:** Safari сам тримає старий кадр, поки нова сторінка не намалюється; власне «згасання → проявлення» дало 2–3 с порожнього фону (телефон Konst, CC-16).
- **Зберігати на двох подіях** — `pagehide` і `visibilitychange: hidden`: жодна не гарантована на кожному шляху (iOS, перезавантаження); `beforeunload` на мобільних ненадійний.
- **iOS тримає `sessionStorage` і після закриття застосунку з «Додому»** (телефон Konst 18.10.2026, QR B65.1: змійка перестала грати на вході — кожен холодний старт ставав «тихим поверненням»; світ про `sessionStorage` мовчить; поруч — лише cookies і повторний вхід у PWA з «Додому»: WebKit 272325 — session cookies, iOS 17–18; Apple Forums 740590 — повторний вхід після вимкнення iPad). Тому місце повертати **лише на перезавантаженні**: за позначкою, яку ставить сам скрипт перед своїм `location.reload()` (`qr-place-go`, ≤ 60 с), **або** коли `PerformanceNavigationTiming.type === 'reload'` (F5 людини; MDN: `reload` — і F5, і `location.reload()`; холодний старт — `navigate`; на телефоні: `location.reload()` у PWA з «Додому» дає `reload` — iPhone Konst 27.11.2026, EquipLens `UPD-1`: місце повернулось; холодний старт на телефоні не заміряно — AE ПК, S129); без жодного — чистий старт. Chromium-тест цього не бачить — тест мусить мати випадок «холодний старт без позначки → чисто» (QR `qr_place_test` 12/12).
- **Тест руху — покадрово зсередини сторінки:** `load` і навіть `DOMContentLoaded` важкої сторінки приходять, коли рух уже дограв — перевірка «без руху» без цього не має зубів (QR CC-18).

**Світ (дата):** Turbo 8 page refresh — з `turbo-refresh-method="morph"` морф лише зміненого, з `turbo-refresh-scroll="preserve"` прокрутка лишається (за замовчуванням — заміна `<body>`, прокрутка скидається; turbo.hotwired.dev/handbook/page_refreshes, 07.11.2026); не перезавантажувати безумовно (dev.to/dimaip «Getting a PWA to self-update», 17.10.2026); React Router `ScrollRestoration` — `sessionStorage`, вбудований скрипт до першого кадру (reactrouter.com/api/components/ScrollRestoration, 07.11.2026); Mintlify — повтор, поки макет не готовий (18.10.2026); дані не міняти під очима, хто читає, — тиха позначка «нові дані» (Microsoft Power Platform blog, 17.10.2026).

**Перевірка.** `QR-Lens:tools/qr_admin_live_test.mjs` (новий PR → без перезавантаження, кнопка росте · той самий PR — тиша · код змінився → одне м'яке, та сама вкладка; `--inject` → ✗) · `QR-Lens:tools/qr_place_test.mjs` (місце після перезавантаження · новий звіт — чистий старт, рух грає · без руху — покадрово; `--inject` / `--inject=loud` → ✗) · `AE-Simulator:tools/stand/a3/live_walk_v1.py site` (фото — нова адреса · місце після F5 · скидання на новому проході · вибране видно; `LIVE_INJECT=1`…`5` → ✗).

**Анти:** перезавантажувати на кожну нову версію без збереження місця · «оновіть сторінку» текстом людині · підміна під відкритим шітом · згасання всієї сторінки · відновлювати місце за індексом (порядок у новому звіті інший).

- **Успіх оновлення — видимим, і довше, ніж здається (iPhone Konst 27.11.2026, EquipLens `UPD-1`):** той самий екран після перезавантаження людина не помічає — без знаку оновлення її поява виглядає збоєм (forums.meteor.com, 27.11.2026). Тиха позначка після, не прохання до: «Оновлено — ви там, де й були» (`role="status"`), лише на перезавантаженні від свого скрипта. 2,5 с — Konst «ледь помітив»; світ — не менше 5 с на коротке повідомлення (Gestalt Toast, Wix Toast, 27.11.2026) → **6 с і закрити самому** (тап по напису чи ×, поле дотику 44 px; Konst 27.11). Сторінка, що оновлює лише дані (гілка 1), — той самий напис після підміни; новий **код** такої сторінки підміна не принесе — мітка версії коду в `<meta>` → гілка 2 (`tools/claude-code/route_page.py`, EquipLens S48).

*Застосування:* застосунок EquipLens (S48, `UPD-1`) — код без воркерного API: статичний `EquipLens:docs/version.json`, який пише збірка з `APP_VER` (`build.py --check` стереже), опитування на поверненні · `pageshow` з кешу · раз на 60 с; запити до статики Workers безкоштовні й без CPU (developers.cloudflare.com/workers/static-assets/billing-and-limitations, 27.11.2026); прилад — `EquipLens:tools/upd_check.js` (5 сценаріїв × Chromium · WebKit, `--inject`; пастка Playwright `page.clock` — `tools/claude-code/CLAUDE_CODE.md` «Прилади продуктів»). Сторінка маршруту (`tools/claude-code/route_page.py`, EquipLens S47) — уся сторінка = дані: підміна `<main>` на місці, відкриті кроки за `data-id`, прокрутка — та сама.

*Провенанс:* QR Lens CC-15 (самооновлення адмінки), CC-16 (примірка `QRL-15_live`: А1 + Б2 + В1 + І1 + Д2 — вибір Konst 17.10; файли — QR-Lens `git show 23d4efa:lens/shots/QRL-15_live/`), CC-17 (термін Konst «м'яке оновлення застосунку», план v3), CC-18 (B65.1 у застосунку; вирок Konst 18.10 по адмінці: «окей»). Застосунок — ⏳ вирок телефона на B65.1. AE S129 (картинка й кеш після підміни, місце після F5) · AE S132 (вибране — у межах екрана; `AE-Simulator:site/index.html` `PLACE` · `SEL_SHOW`).

---

## A128. Що за телефон і рушій — спитай сам телефон, не гадай за ознаками; «iOS 26+» за номером Safari (EquipLens S55, 02.12.2026)

**Задача.** Вирок вигляду залежить від версії iOS (розмиття під годинником — лише iOS 26+, див. вище в цьому томі), а сторінка версії не знає: з iOS 26 рядок браузера заморожений на `iPhone OS 18_6` (nielsleenheer.com, 2025), а ознаки рушія брешуть.

**Що бачили (вирок пристрою, iPhone XS · iOS 18.7, текст «Копіювати» з Рентгена, 02.12.2026):**
- `CSS.supports('field-sizing: content')` — **є на iOS 18.7** → ознака «iOS 26+» за нею хибна (EquipLens ряд «Де» Дз2). До неї — так само хибна за `anchor-name`. Ознака рушія = «в цьому WebKit уже є», не «це iOS 26».
- Застосунок з «Додому» на XS має в рядку браузера `Version/18.7.7` — номер **Safari**, і він не заморожений, як номер iOS. **Гіпотеза:** «iOS 26+» ⇔ `Version/` ≥ 26. Чекає тексту з iPhone 15 Pro (iOS 27.2.1) — `EquipLens:lens/XRAY-1_brief.md` §5 крок 2. Доки нема — «не перевірено».
- Відбиток рушія (19 ознак → hex) розрізняє телефони, але не називає версію: таблиця `KNOWN` відбиток → телефон наповнюється вироками.

**Метод — діагностичний шар у сторінці («Рентген», `tools/claude-code/xray.js` (до 06.12 — копія в EquipLens)):** телефон сам пише про себе (екран, safe-area, режим «з Додому» / Safari, тема, ознаки рушія, рядок браузера, заміри на місцях) і віддає текстом («Копіювати» → у чат) та QR для кадру; Мітки — риски на висотах, які міряє агент. Світ: Eruda / vConsole (консоль у сторінці), Android «Параметри розробника» (межі, дотики). У застосунку — за прихованим входом (7 дотиків по номеру версії) і видимою «Копіювати стан для підтримки» — `EquipLens:lens/XRAY-1_brief.md`; дім входу — блок «Обслуговування» (A79).

**Годинник на записі екрана iOS:** лічильник кадрів (rAF) на записі працює («кадр 561 · Δ 17 мс»), але «пропусків» росте — iOS пише в запис кадр лише на зміні екрана. Не вада.

*Провенанс:* EquipLens S55 (`EquipLens:lens/shots/DES-1_head/review_v3.md` «Рентген · S55»; суддя `EquipLens:lens/shots/DES-1_head/xray_head.js`).

---

## A129. Шар, що відкривається на дотику, ловить клік того самого дотику (клік-привид); `hidden` програє `display` (EquipLens S55, 02.12.2026)

**Клік-привид.** Дія на `pointerdown` (вибір предмета) відкриває панель одразу — а клік того самого дотику приходить після `pointerup` і падає в те, що **тепер** під пальцем: кнопку панелі. `preventDefault()` на `pointerdown` клік не скасовує (Pointer Events; WebKit [195839](https://bugs.webkit.org/show_bug.cgi?id=195839)). Симптом (запис XS 02.12): «Інший предмет» — через раз, «Зняти рамку» не знімає (клік знову вмикав прихований режим вибору). **Ліки:** запобіжник — ковтати перший `click` (фаза capture на `window`), куди б не впав, у вікні ≤ 700 мс; **новий `pointerdown` знімає запобіжник** — у WebKit Playwright клік після `preventDefault` може не прийти зовсім, і без цього запобіжник з'їдав наступне справжнє натискання. Режим «чекаю дотику» — видимим (плашка «Торкнись предмета · Скасувати», `pointer-events:none` на тексті, щоб під нею теж вибиралось).

**`hidden` проти `display`.** Атрибут `hidden` — це лише UA-правило `display:none`; будь-який авторський `display:grid|flex` на елементі його перебиває — кнопка лишається видимою. Ліки: `#x[hidden]{display:none!important}` ([ishadeed, «Hiding elements on the web»](https://ishadeed.com/article/hiding-web/)). **Суддя** видимість міряє за намальованим (`getClientRects().length`, `visibility`), не за `el.hidden` — інакше він погоджується з вадою (так і було: Рн0 «без сліду» в судді, кнопка на телефоні).

*Провенанс:* EquipLens S55 — `tools/claude-code/xray.js` (до 06.12 — копія в EquipLens), суддя `EquipLens:lens/shots/DES-1_head/xray_head.js` (старий код ✗ 6 → новий ✓ 152).

## A133. PWA «деревом»: джерела окремо → збірка в один HTML (корінь · гілки · листки); QR — свідомий виняток (ARCH-1, 20.12.2026)

> **Статус — довідник, не прилад.** Заготовки скрипта збірки й теки шаблонів PWA в ядрі **нема** й наперед її не будуємо (рішення Konst 20.12, варіант В): зразок дасть польова збірка EquipLens (`BUILD-1` Ф2–Ф3, навичка `EquipLens:port`), перенос у ядро — коли другий продукт **візьме** (`PWA-TREE-1`). Тут — *що* і *чому*; код — у продукті, що вже будує. Рецепт — точка старту, не закон: рішення = цей рецепт ⟂ світ ⟂ замір екрана (кукбук, шапка).

**Звідки питання (Konst 08.10 і 18.10.2026).** Скрипт сайту QR — єдиний шматок на ≈ 150 КБ: як розкласти, щоб частини переїздили в інші продукти й адмінки, і де жити іконкам. Окреме побажання Konst: не лише зробити, а навчитися принципів і мати приклад, до якого повертатися.

**Корінь · гілки · листки (простою мовою; приклад — QR).**
- **Корінь — вихід один: `index.html`.** Телефон відкриває один файл: офлайн без кешу сервіс-воркера (його Konst не хоче — `A111`: SW лише для пушу), одна перевірка свіжості (`A115`), адмінка на іншому домені бере той самий файл. Це **не обговорюється**; дерево — лише про те, *з чого* файл збирається.
- **Гілки — типи джерел, кожен у своїй теці:** токени (`:root`, теми світла й темна — `A7`, `A8`) · стилі шарами · скрипти · іконки · шрифти · тексти · дані · чужі бібліотеки. Гілка = одна причина змінюватися: правиш колір — не відкриваєш скрипт.
- **Листки — окремі файли в гілці:** файл токенів, файл картки (у теці компонентів), модуль сховища (у теці сервісів), одна іконка (у теці іконок). Листок можна взяти в інший продукт чи в адмінку, не тягнучи решту.
- **Збірка — стовбур:** скрипт Python без npm складає джерела в один файл, вставляючи листки за мітками-коментарями і лишаючи слід «звідки рядок»; штампує версію (`VER-1`); режим `check` порівнює зібране з джерелами, `--inject` дає зуби; окремо — звіт розміру по частинах.
- **QR сьогодні:** корінь без гілок. Шаблон сайту `QR-Lens:tools/QR_Lens_template_v2.html` — 577 309 Б (замір 20.12.2026); сторінка з даними — 2,8 МБ; на 08.10 стилі займали 129 549 Б, скрипт ≈ 150 КБ, іконки — вбудовані SVG без спрайта. Перші пагони вже є: `QR-Lens:tools/qr_kit.py` (стиль і тема сайту → адмінка й звіт, перевірка класів) · шрифт у репо (`QRL-16`) · `.zv-lift` (`A65`).

**Що в якій гілці — і де вже лежить рецепт (не дублюємо, ведемо вказівником).**

| гілка дерева | що мусить бути | рецепт |
|---|---|---|
| токени | сирі → смислові · теми світла / темна · один файл · стенд (`valuesLOCK`) живить його | `A7` · `A8` · `A65` · `A117` · `kernel/Lens_stagebench_manifest.md` п.13 |
| шари CSS | `@layer reset, tokens, base, components, utilities` — порядок один раз; чужий CSS — у свій шар | цей рецепт (К1); iOS Safari 15.4+ (caniuse, 18.10.2026) |
| платформа PWA (базовий шар) | head і manifest · висота й safe-area · iOS-зум · «менше руху» · SW лише пуш | `A1`–`A4` · `A9`–`A13` · `A27` · `A55` · `A111` |
| іконки | спрайт `<symbol>` + `<use>`, `currentColor`; іконка застосунку — з локнутого гліфа | `A75` · `A3`; `tools/claude-code/pwa_icon.py`; сезонна — `A132` |
| шрифти | вшиті, з ліцензією, без Google-запиту | зразок `QR-Lens:tools/qr_font.py` (`QRL-16`) |
| сервіси застосунку (модулі JS) | тема · сховище із запобіжниками · свіжість і м'яке оновлення · відвідування · пуш · обслуговування й версія | `A5` · `A85` · `A115` · `A110` · `A111` · `A79` + `kernel/modules/Lens_module_1_maint_v1.md` |
| тексти інтерфейсу | окремим файлом — огляд «як кажуть люди» в одному місці | `tools/claude-code/VOICE.md` |
| дані | **окремо від коду**: схема-контракт · синтетичні для прев'ю · реальні — лише приватно; у зібраному — `<script type="application/json">` + `JSON.parse`, не JS-літерал (правило від ≈ 10 КБ) | `A115` (ідентичність звіту); V8 «The cost of parsing JSON» (goo.gle/json-parse-babel, 18.10.2026) |
| чужі бібліотеки | у репо з ліцензією й версією, без CDN | зразок — `qrcodejs` у QR |
| друга поверхня (адмінка) | бере токени й компоненти з **джерел**, а не «витягує з готового» | `UI-1` (`tools/claude-code/REPO_FRAME.md` §3-б) · `QR-Lens:tools/qr_kit.py` |
| керування (адмінка власника) | щит «чернетка → смуга → тост» · іконка · сезон · пульт сповіщень — продукт бере рецептом, а не з нуля | `A135` · `A134` · `A132` · `A136` |
| ПК | те саме дерево + шар адаптивності: `@container`, `pointer: fine` / `hover`; Safari 16+ (WWDC22 10048) | `A117` |

**Коли дерево, а коли один файл (правило вибору, а не вимога).**
- **Дерево** — новий продукт з інтерфейсом чи порт, де є ≥ 2 поверхні (застосунок + адмінка) або ≥ 2 продукти, що тягнуть спільне: цінність дерева — повторне використання. Орієнтир — HTML понад ≈ 200 КБ (ставка агента; сторож `doc_health` M24 підкаже ⓘ).
- **Один файл свідомо** — продукт, що працює й має живу команду, де цінність переносу менша за ризик: **QR** (Konst 18.10.2026: «не чіпай те, що працює»). Виняток — рядком у реєстрі `PWA_TREE_EXEMPT` (`tools/claude-code/doc_health.py`) чи «дерево: виняток — причина» у `CLAUDE.md` продукту. Нове в QR росте *пагонами* (`qr_kit`-способом), не переписом.
- **Відхилено на розвідці 18.10.2026:** Vite і Bun (тягнуть npm), багато файлів через import maps (офлайн тільки з кешем сервіс-воркера), токени у форматі JSON-DTCG (доки стенд не віддаватиме значення машинно — міст `valuesLOCK` → токени).

**Анти.** Каркас у вакуумі, до польового зразка (переускладнення) · «дерево» без збірки-в-один (десять файлів на телефон → офлайн лише через SW-кеш) · дані JS-літералом у зборці · адмінка, що копіює стиль з готового HTML замість джерел · документ, що повторює код рецептів (тут — лише вказівники).

**Перевірка.** Збірка складає той самий байт-у-байт `index.html`, що й `check`; `--inject` червоніє; бюджет «HTML без даних ≤ ціль продукту» у `env_check`; для QR — `python3 tools/qr_template.py check`; **окремо — пристрій:** відкрити зібраний файл на телефоні без мережі й виконати головну дію (збірка може бути відтворюваною і все одно тягнути скрипт мережею). **Урок Konst** (корінь · гілки · листки на його прикладах) — окремий крок: лишається в `PWA-TREE-1`, поки Konst не переказав чи не сказав «так».

*Провенанс:* `archive/summaries/Lens_gov/Lens_kernel_BRIEF_ARCH-1_closed.md` §1–§4 (К1 розвідка 18.10.2026: caniuse, Dialtone, Panda CSS, 216digital, V8) · §8 (вирок Konst 20.12.2026, варіант В «з підсиленням»); факти QR — `QR-Lens:lens/QR_Lens_ARCHITECTURE.md` і замір 20.12.2026.

## A134. Сезонна іконка з адмінки: конструктор → рецепт → бот малює PNG → правдивий стан → кінець сезону ✅ (якість і вигляд) · 🧪 (планування «з'явиться»)

**Тригер.** Власник PWA хоче сам міняти іконку застосунку (сезон, свято, кампанія) з телефона, без агента й редактора картинок. Статична іконка з гліфа — `A75`; оформлення всередині застосунку — `A132`; цей рецепт — ланцюг між ними.

**Звідки.** QR Lens `QRL-27` v16–v20 (CC-26…CC-28, 20–22.12.2026). Вироки Konst: 21.12 — «якість мене влаштувала», «навіть Android врахував»; 22.12 — збереження наборів прийнято, дати й випадкові дотики перероблено (`A135`). План `«З'явиться»` на телефоні ще не бачили.

### A134.0 · Навіщо і що вийде (прочитай першим)

**Навіщо:** іконка — єдине місце, де застосунок видно, коли його **не** відкрили; сезонна іконка нагадує про нього без пушу. Користь для власника — він сам, з телефона, за хвилину міняє її й бачить правду про стан, а не чекає агента.
**Що вийде:** щит в адмінці → рецепт → PNG від бота → рука власника «Оновити сайт» → на Android іконка міняється сама, на iPhone — у тих, хто поставить ярлик заново (`A137`).
**Чого вистачить меншого:** одна святкова іконка раз на рік — `A75` і прилад `pwa_icon.py` руками агента, без щита й воркера. Увесь ланцюг — коли власник міняє іконку сам і не раз.
**Що мусить бути до початку:** адмінка за входом, бот збірки з PR, іконка з гліфа (`A75`). Нема хоч одного — спершу воно.
**Порядок для нового продукту, якщо беруть усе:** `A75` іконка → `A111` + `A112` пуш і табло → `A136` пульт → `A132` оформлення в щиті за `A135` → `A134` іконка в тому самому щиті → `A137` доставка до людей. Кожен крок корисний сам, зупинитись можна після будь-якого.

### A134.1 · Що технічно можна, а що ні (спершу — це, інакше обіцянка збреше)

- **iPhone:** вже встановлена іконка **не змінюється ніколи** — `apple-touch-icon` береться в мить «На екран «Додому»» (WebKit 216197). Нову побачить лише той, хто поставив ярлик заново (порядок — `A137` «Порядок для тих, у кого вже стоїть»: спершу додати нову, стару видалити останньою); з ярликом зникають і підписка на пуш, і локальні дані (`A75`, `A111`). Казати про це людині **до** дії, а не після.
- **Android (Chrome):** оновлює сам, за день-два, коли застосунок закрито (web.dev «manifest-updates»). З Chrome 144 адреса іконки вважається незмінною: інший файл за **тією самою** адресою не помітить — нова іконка = нова адреса (developer.chrome.com «A better way to update your web apps»; обидва прочитано в пошуку 22.12.2026). Тому `?v=<хеш>` у маніфесті обов'язковий.
- **Звідки iOS бере картинку — сім проб на екрані «Додому»** (Konst, 19–20.12.2026: iPhone XS · iOS 18.7 і iPhone 15 Pro · iOS 27; знімок — `QR-Lens:lens/shots/QRL-27_zima/konst/icon/home_proba_AZh_cc26.webp`):

| проба | що робила сторінка | що стало на екрані | висновок |
|---|---|---|---|
| А · Б | скрипт підмінив іконку «1» на «2» **до** «Поділитися» | 2 | iOS читає DOM, а не початковий HTML |
| В | «Поділитися» відкрито **до** підміни | 1 | картинку взято в мить відкриття «Поділитися» |
| Г | «2» просто в HTML, без скрипту | 2, чиста | найнадійніше: гонки нема |
| Д | скрипт замінив увесь вузол `<link>` | 2, чиста | працює |
| Е | скрипт змінив лише `href` | 2, чиста | працює |
| Ж | `apple-touch-icon` нема | перша літера назви на кольорі сторінки | без іконки не лишати |

  **Вибір:** іконка — **статично в HTML**, змінює її збірка (Г). Скрипт (Д · Е) працює, та хто відкриє «Поділитися» раніше, ніж скрипт відповів, дістане стару (В).
  **Як ці проби помилились (не повторюй):** перші дві показали смуги на іконці, і винним двічі назвали скрипт. Насправді зіпсований був сам PNG: base64 переписано рукою, бракувало 4 символів. А «контроль» А теж міняв іконку скриптом, тож контролем не був. Тому: бінарне — лише файлом, після публікації звірити байти (`tools/PREVIEW.md` §3 п. 9); одна проба мусить бути **без** того, що перевіряєш; суди готовий ярлик на екрані, не прев'ю у вікні «Додати».
- **Не робити:** міняти іконку за темою телефона (`A75`) · малювати PNG у браузері телефона й вантажити (розмір, кольоровий профіль, чужий байт) · обіцяти «сьогодні в усіх».

### A134.2 · Будова — п'ять частин

| частина | що робить | де взяти |
|---|---|---|
| **рушій** | прикраси рахуються **від геометрії знака** (лупа: центр, радіус, кут), не малюються на око; детермінований: випадкове лише з `seed`, свій потік на шар | `tools/claude-code/season.js` (шари й важелі — шапка файла) |
| **прилад PNG** | кадр → Chromium → PNG усіх розмірів, `any` і `maskable` окремо, печатка | `tools/claude-code/pwa_icon.py`, ключ конфігу `season` |
| **щит-конструктор** | той самий рушій у сторінці адмінки: перемикачі шарів, прев'ю наживо в рамці домашнього екрана | `QR-Lens:tools/QR_Lens_zvit_template.html`, блок «Іконка» |
| **воркер адмінки** | приймає **рецепт**, а не картинку; перевіряє; кладе в `main` одним комітом | `QR-Lens:admin/worker.js` `iconPut` · `iconCommit` · `iconBad` |
| **бот (GitHub Action)** | рецепт змінився → малює PNG і ICO → PR → рука власника «Оновити сайт» | `QR-Lens:.github/workflows/qr-build.yml` · `QR-Lens:tools/qr_icon.py` |

**Рецепт** — `{layers:[{kind,…важелі}], seed, bg?}` або `null` (звичайна іконка), лежить у конфізі `pwa_icon.py` ключем `season`. Порожня збірка — це `null`, а не «сезон без шарів». Один рушій у щиті й у боті дає «бачу = отримаю»; звірка — `python3 tools/qr_icon.py check` (сторінка ≡ кадру приладу на 7 наборах, зуб — `seed+1`).

### A134.3 · Порт у продукт — покроково

1. `A75`: конфіг `pwa_icon.py` зі звичайною іконкою, вирок власника на телефоні. Без цього сезон нема на що вдягати.
2. Прилад продукту за зразком `QR-Lens:tools/qr_icon.py`: `frame` (копія рушія й незмінних частин кадру з ядра в репо — у бота ядра нема) · `check` · `need` · `build`.
3. Мітка `icon.stamp`: «хеш рецепту · версія · хеш рушія». `need` малює лише тоді, коли змінився рецепт або (для сезонної) рушій. Без мітки кожен PR несе «нову» іконку: Chromium бота й контейнера дають різні байти.
4. Action: шлях рецепту в `on.push.paths`, крок `qr_icon.py need && build` у тій самій збірці, що й дані, — власник зливає **один** PR.
5. Воркер: `GET /api/icon` (стан), `POST /api/icon` (рецепт), `/api/icon-until`, `/api/icon-sets`. Перевірка рецепту — білий список видів і ключів, числа в межах, рядки без `url(` і `<`: рецепт стає SVG у сторінці.
6. Щит за `A135`; прев'ю — фрагмент домашнього екрана (частки зі справжнього знімка: іконка 15,6 % ширини, крок 23,2 %), маска iOS — лише в прев'ю, PNG — квадрат.
7. Вирок власника: iPhone (перевстановити ярлик — `A137`) **і** Android — маска кругла, замет і тло мусять іти до країв.

### A134.4 · Правдивий стан — «на сайті» дізнаємось у сайту

Запечений у сторінку стан бреше після Merge (вада QR 21.12: щит казав «Звичайна», коли на сайті була святкова). Чотири стани з трьох джерел: мітка в `main` не відповідає рецепту → **малюється** (у гілці бота ще теж) / **чекає «Оновити сайт»** (у гілці бота вже відповідає) → мітка відповідає, але `?v=` живого маніфесту інший → **оновлюється** → збігся → **на сайті**. Нема відповіді — «невідомо», не «звичайна». Пастка Cloudflare: воркер не бачить сусідній воркер того самого акаунта без прапорця `global_fetch_strictly_public`.

### A134.5 · Набори, чернетка, дати

- **Набори** — окремий ключ KV на кожен (`icon:<id>`), не один масив: два записи поспіль не затирають один одного (KV узгоджується до 60 с). Щойно змінене на цьому телефоні свіже 90 с проти відповіді сервера. Стеля — свідоме число (QR — 48), не «безліч»: перелік читається цілком. Плитка — повний SVG, тож малювати її, коли під'їжджає до екрана (`IntersectionObserver`, запас 160 px); `id` градієнтів — свої на плитку, інакше всі беруть перший.
- **Незбережене не губиться:** дотик по іншому набору кладе поточну збірку плиткою «Чернетка».
- **«З'явиться» (дата «від»):** рецепт чекає в KV, у день воркер кладе його в `main` **тим самим шляхом**, що й кнопка, і шле один пуш; план стирається лише після успіху — збій GitHub чекає наступної години. Повтор безпечний: спершу коміт, тоді стерти план, **тоді** пуш; зупинився посередині — другий прохід бачить «рецепт уже той самий» (`same`), лише стирає план і мовчить. Загублений пуш дешевший за два. Останній крок лишається рукою власника.
- **«Нагадати зняти» (дата «до»):** одна на сезон — береться з оформлення (`A132.4`), своя — лише за бажанням. Минула → один пуш, тап відкриває щит із «Повернути звичайну» / «Ще 2 тижні». Сама іконка не міняється: дата — момент рішення, а не дозвіл на зміну.

### A134.6 · Складності, що вже коштували часу

- Новий шар зсував сніг у всій картині → свій потік випадковості на шар. Лишилось: потік залежить від **номера** шару, тож вимкнути шар перед снігом = інший малюнок сніжинок (рішення власника не прийнято).
- Рушій вміщає менше ламп, ніж просили → віддає фактичне (`info.lamps`), щит показує лише досяжні числа.
- Хеш мітки рахували з файла ядра, а малювали копією репо → мітка мусить брати **той самий файл**, яким малюють.
- `purpose: any` і `maskable` — різні кадри: у `maskable` гліф менший, а замет і тло — до самих країв.

**Перевірка.** `QR-Lens:tools/qr_icon.py check` (10/10) · `QR-Lens:tools/qr_icon_ui_test.mjs` (стани, набори, план, дати) · `QR-Lens:admin/smoke.mjs` (рецепт, стан, cron). Кожен має зуби (`--inject`, `SMOKE_INJECT`). **Анти:** картинка замість рецепту в API · стан, запечений у сторінку · автоматична зміна іконки без слова власника · обіцянка iPhone-користувачам, що іконка зміниться сама.

**Іспит рецепту:** 22.12.2026 · Haiku 5.5 і Sol (gpt-6.2-sol), задача «EquipLens» · чотири рецепти разом; Sol 5 → прийнято 4, частково 1 — `reviews/xreview/2026-12-22_ти-новий-агент-нічого-не-знаєш-про-попередню-роб.md`.

## A137. Провідник «Додаймо на екран»: інструкція встановлення PWA й заміна іконки в людей ✅ (QR Lens B67.8, 22.12.2026; Android та iOS 26+ — 🧪)

**Тригер.** Людина відкрила сайт у браузері й не знає, як поставити його на екран; або іконка чи назва PWA змінилась (`A134`), а в людей з iPhone стара. Продукту з одним користувачем-власником не треба.

**Навіщо.** iPhone іконку сам не оновить і вікна встановлення не має (`beforeinstallprompt` у Safari нема), а шлях «посилання в месенджері → Safari → Поділитися → …» більшість не пройде. Konst пройшов увесь шлях сам на iOS 18.7.7 (22.12.2026): «реальне відчуття нативного застосунку… зовсім інший рівень, ніж пояснювати кожного разу на пальцях».

**Що потрібно до початку.** HTTPS і справний маніфест (`id`, `start_url`, `scope`, іконки) · `apple-touch-icon` (без нього iPhone малює літеру — `A134`) · шіт продукту з прокруткою (`A58`) · місце для постійного рядка («Про застосунок» чи меню) · якщо є пуш — його функція підписки (`A111`). Готовий код — `QR-Lens:tools/QR_Lens_template_v2.html`, блок `window.QRINS` (вузол `#sh-ins`, класи `ins-*`); брати його, не писати заново: замінити назву, адресу, шлях до іконки, ключі `localStorage` й токени кольору.

**Лише перше встановлення** (люди не ставлять застосунок) — п. 1–7 без табла власника. **Заміна іконки** — ще табло з п. 2 і порядок «у кого вже стоїть».

**Рішення — сім частин.**
1. **Одне вікно на весь застосунок**, шіт у ньому самому, не окрема сторінка (зі сторінки без маніфесту iOS поставить ярлик на неї). Вміст — за тим, **звідки** відкрито; рядки перевіряти згори вниз, перший збіг виграє:

   | де людина | як упізнати | що показати |
   |---|---|---|
   | Safari або Chrome, телефон | не з іконки | кроки саме цього телефона |
   | браузер месенджера | рядок браузера: Instagram, Facebook, Viber, Telegram (`TelegramWebviewProxy`); на iPhone нема `Version/… Safari/` | спершу «Відкрити в Safari / Chrome» |
   | перше відкриття нової копії, iPhone | `navigator.standalone === true`, а позначок минулих відкриттів у `localStorage` нема | «Обрати ім'я» · «Увімкнути сповіщення» (нема пушу чи людина відмовила — крок пропустити, шлях не блокувати) → аж тоді «стару іконку можна прибрати». Закрили вікно — більше не показувати |
   | з іконки, iPhone, уже відкривали | `navigator.standalone === true` | «Відкрити в Safari» → там кроки |
   | з іконки, Android · комп'ютер | — | нічого: Android міняє іконку сам (`A134`), на ПК не треба |

2. **Двері — чотири, тихі:** само — раз на браузер і після того, як людина побачила дані (позначка в `localStorage`), та за міткою `?install=1` · постійний рядок у «Про застосунок» (**рядок зі стрілкою, не кнопка** — `A58`; у QR Lens перша спроба з кнопкою табла стала найголоснішою в щиті) · порада в браузері до ✕ · табло власника «Нова іконка» з кнопкою «Як оновити» — бачить лише стара копія на iPhone (`A136`).
3. **Вихід із ярлика чи месенджера в Safari:** у самому дотику `location.href = 'x-safari-https://<сайт>/?install=1'`; за 1 с — те саме посиланням `<a>` (дешева друга спроба, не надія: на iOS 18 саме воно мовчало); за 2 с сторінка досі видима → «Safari не відкрився» й адреса з кнопкою «Скопіювати». Порядок доведено телефоном: `<a>` першим не спрацював, `location.href` — так (iOS 18.7.7). Схема недокументована, тож запасний вигляд обов'язковий. Android у месенджері — `intent://…;package=com.android.chrome;end` з тим самим запасним. Не працює: посилання на свою адресу й перенаправлення 301 назад у `scope` — лишаються всередині ярлика.
4. **Кроки — дані, а не верстка.** Об'єкт `SETS`: ключ телефона → назва і список `[заголовок, підпис, схема]`; малює один спільний код. iOS 18 — 3 кроки, iOS 26+ — 6, Android — 3. Телефон: версія iOS — **лише** з `Version/NN` (від iOS 26 `iPhone OS` у рядку браузера бреше); iPhone може назватись `Macintosh` → додати `navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1`; версії нема → коротка схема. Набір — **найбільший поріг, не вищий за версію** (26, далі 28 …), не перший збіг. Під кроками завжди «Не схоже на твій екран? Обери телефон»: розпізнавання — підказка, не замок; новий набір з'являється тут окремою кнопкою («iOS 28 і новіша»). Набір iOS 26+ складено за описами, на телефоні не пройдено.
5. **Крок = слова + намальована схема з кільцем** на потрібній кнопці, не знімок екрана (старіє з версією, мовою, темою). Кільце — один колір в обох темах, відмінний від акценту продукту. Коротко: заголовок — напис кнопки в лапках, підпис — де вона (≤ 6 слів); тон — «Додаймо», не накази (`tools/claude-code/VOICE.md`, прилад `text_noise.mjs`). Перед кроками сказати: меню телефона закриє підказку, тож глянь усі.
6. **Висота не стрибає:** «Усі кроки» й «По одному» — однакова висота; решта змін — верх їде `transform` 260–400 мс. Прокрутка вікна — той самий клас, що читає жест закриття шіта (у QR Lens `.sh-list`), інакше рух пальця вниз закриває вікно.
7. **Лічильник двох сум:** «дивились» і «поставили» (перше відкриття нової копії) — числа за день, без сліду людини; дивляться, а не ставлять → спрощувати кроки, не дописувати текст.

**Коли Apple чи Android змінить шлях.** Правиться одне місце — `SETS` (п. 4); двері, вихід і вигляд не чіпати. Коли дивитись: щороку після нової iOS (вересень), і щойно хтось скаже «у мене не так». Порядок: ① пройти шлях руками на телефоні з новою версією й записати написи кнопок дослівно (телефона нема — support.apple.com «Додавання вебсайту на Початковий екран» для цієї версії, позначка «не перевірено»); ② новий шлях → **новий** ключ із порогом `Version/NN`, старий лишити людям на старій iOS; став коротшим — коротший список, код сам малює; ③ тест на рядки браузера: стара, попередня й нова версія (напр. 18, 26, 28); ④ з'явилось справжнє вікно встановлення (`beforeinstallprompt` у Safari) → воно перше, кроки — запасні, як на Android зараз; ⑤ перевірити вихід п. 3: схему можуть закрити.

**Порядок для тих, у кого вже стоїть:** додай нову → відкрий → ім'я і сповіщення → стару прибери. Нова іконка на iPhone — окрема копія зі своєю пам'яттю: ім'я, підписка **й усе, що застосунок тримає лише в телефоні**, не переходять. Є такі дані (чернетки, позначки) → спершу перенести чи синхронізувати, тоді «стару прибери»; у QR Lens їх нема. Дозвіл на сповіщення просити **першим рядком** обробника дотику (`A111`): після `await` iPhone промовчить. Перехід зі щита в щит — закрити, пауза, відкрити (`A58`).

**Де помилились ми.** Кнопка виходу як `<a>` — тиша на iPhone · табло провідника жило у вузлі звичайного табла й зникало за хвилину · 7–8 наказів у вікні («технічний шум») · висота стрибала між режимами · вікно саме відкривалось приладам і накривало те, що вони міряють → `navigator.webdriver` і прев'ю пропускати.

**Перевірка.** Прилад-зразок — `QR-Lens:tools/qr_install_test.mjs` (29 перевірок, 8 підкинутих вад): хто що бачить за рядком браузера, вихід і «не відкрився», ім'я й підписка справжні, лічильник. Тоді телефон, окремо кожен вхід: з іконки → Safari → кроки → нова іконка → ім'я → сповіщення · перший раз у Safari · з месенджера. Готово = людина, якій нічого не пояснювали, дійшла до нової іконки сама. **Не перевірено:** iOS 26 / 27 наживо, Android наживо, `intent://` у месенджерах.

**Анти:** посилання текстом у таблі · пуш «перевстанови» всім · кроки всіх систем одразу · «видали стару» першим кроком · показувати провідник тому, хто щойно його пройшов.

**Іспит рецепту:** 22.12.2026 · удвох, на прикладі StockCheck і вигаданої iOS 28 · Sol: прийнято 5 із 5; Haiku: 5 із 6, одне частково (`<a>` лишаємо другою спробою, причину дописано) — `reviews/xreview/2026-12-22_іспит-рецепту-a137-без-заміру-іспит-рецепту-суди-2.md`. Після правок іспит не повторювався. Іспит плану до будови — `reviews/xreview/2026-12-22_іспит-рецепту-a137-без-заміру-іспит-рецепту-суди.md`.

**Джерела (22.12.2026):** версія iOS у рядку браузера — bugs.webkit.org/show_bug.cgi?id=298717 · `x-safari-https` — gist.github.com/felquis/a08ee196747f71689dcb, проба Konst · окреме сховище копії — web.dev/learn/pwa/installation · `intent://` — developer.chrome.com/docs/android/intents · розпізнавання месенджерів — github.com/shalanah/inapp-spy. План до будови й проби А / Б / В — `git show 27a1a507:kernel/cookbook/Lens_iOS_cookbook_1_platform.md`.

## A138. Екран запуску iOS: іконка на тлі застосунку замість білого спалаху ✅ (Світло УЗ 0.1.87, iPhone Konst, iOS 18, 23.12.2026; iOS 26+ — 🧪)

**Тригер.** Від дотику до іконки до першого кадру сторінки видно білий або чорний екран; «як у справжнього застосунку, щоб вітала іконка».

**Навіщо.** iOS не малює екран запуску з маніфесту (`background_color` не бере): без картинки екран білий, у темній темі — спалах. З картинкою Konst побачив іконку на темному тлі: «перше спрацювання таке за весь час, як я створюю з тобою PWA». Android малює свій екран із маніфесту сам — там робити нічого.

**Що потрібно до початку.** Готова квадратна іконка 512 без прозорості й `<link rel="apple-touch-icon">` у HTML (`A75`) · маніфест із `display: standalone` · **статичний** `index.html`, куди можна вписати теги (вставлені скриптом iOS може не побачити) · Python з Pillow і numpy.

**Рішення — п'ять кроків.**
0. **Робиш завісу запуску (`A140`)?** Тоді екран iOS — суцільно темний, `--plain`; кроки 1–5 нижче — для застосунку без завіси (Konst 25.12.2026).
1. **Тло.** Те, що людина побачить першим кадром сторінки, щоб перехід був непомітний. Є шпалери — кадр порожньої сторінки (зразок — `svitlo-uz:tools/shots/wall.mjs`). Шпалер нема, лише світлий і темний фон — **досить кольору**: `--dark "#0a0e14"`, або двох кольорів згори вниз через кому для легкої глибини: `--dark "#0a0e14,#121a24"` (прилад приймає обидва записи). Колір — той, яким застосунок справді малює верх і низ сторінки, а не `background_color` маніфесту: вони часто різні.
2. **Одна команда** — картинки під 12 розмірів iPhone × 2 теми й теги в HTML:
   `python3 <ядро>/tools/claude-code/pwa_startup.py build --html <index.html> --icon <icon-512.png> --out <тека в корені сайту>/startup --url /startup --light "<тло>" --dark "<тло>"`
   Сайт у підтеці — `--url /<підтека>/startup`. `index.html` збирається з шаблону — `--html` вказує на **шаблон**, не на збірку: наступна збірка зітре теги. Повторний запуск замінює теги, не множить.
3. **Пара чи одна картинка — вирішити до викладки: тема застигає.** iOS бере картинку за темою **телефона в мить додавання** й більше не міняє: ні зміна теми, ні закриття застосунку не допоможуть (відео Konst 23.12: дві іконки, додані в різних темах, — два різні екрани; та сама помилка — bugs.webkit.org 259328). Обходу, крім повторного додавання, не знайдено.
   | коли | що робити |
   |---|---|
   | теми йдуть за телефоном і люди їх рідко міняють | пара: світла й темна (ставка за замовчуванням) |
   | у застосунку свій перемикач теми або телефон міняє тему вдень і ввечері, і чужий екран дратує | одна картинка: те саме значення в `--light` і `--dark`. Темне тло безпечніше: темний екран перед світлою сторінкою не сліпить, білий перед темною — спалах. Перехід «темна картинка → світла сторінка» видно, це ціна вибору |

   Вибір — слово Konst (переробити можна лише повторним додаванням); його нема — будуй пару й скажи про це.
4. **Service worker: картинки не в обов'язковий список.** Їх читає iOS під час додавання, сторінці вони не потрібні; в `addAll` вони лише здорожчать і зможуть зірвати встановлення. А **кожен стиль і модуль першого кадру — навпаки, в кеш**: картинку змінює чорний екран, доки сторінка чекає мережі (Світло УЗ: пропущений файл — перший кадр 1560 мс проти 104 мс за затримки 1,5 с). Звіряє машина: `svitlo-uz:site/test/updates.test.mjs`.
5. **Кеш сервера:** `/startup/*` — звичайний, не «назавжди»: ім'я файла стале, а вміст зміниться разом з іконкою.

**Як це дійде до людей.** Нові отримають одразу. У кого застосунок уже стоїть — **не побачать, доки не видалять і не додадуть знову**, а це стирає дані застосунку й підписку на сповіщення. Тож не просити про це окремо: випускати разом із новою іконкою (`A134`), а людей вести провідником `A137`.

**Перевірка.** ① `python3 <ядро>/tools/claude-code/pwa_startup.py check --html <index.html> --root <корінь сайту>` — у гейт продукту: файл є, розмір до пікселя (інакше iOS мовчки не візьме), обидві теми. Є збірка — `check` на **готовому** HTML і теці публікації, не на шаблоні. ② Наживо, без входу: взяти теги з відданого HTML і стягнути **кожен** файл — `curl -s <сайт> | grep -o '/startup/[^"]*png' | while read f; do curl -so /dev/null -w "%{http_code} %{content_type} $f\n" <сайт>$f; done` → 24 рази `200 image/png`; сторінка входу (Cloudflare Access) замість картинки — iOS її не візьме. ③ iPhone, **друга іконка поруч — чинну копію не видаляти** (у ній дані й підписка): тема телефона темна → Safari → «На Початковий екран» → відкрити з іконки; закрити застосунок зовсім → відкрити ще раз. Тоді те саме у світлій. **Готово** = іконка на тлі застосунку, далі сторінка без порожнього проміжку, і за першого, і за повторного відкриття. За однієї картинки різниця тону зі сторінкою — не вада. Емулятор цього не покаже: у Chromium і WebKit на ПК екрана запуску нема.

**Не спрацювало — згори вниз:** застосунок стояв раніше (додати другу іконку поруч і дивитись її; стару прибирати аж потім — порядок `A137`) · розмір екрана не з таблиці (новий iPhone → рядок у `SIZES` приладу) · тегів нема у відданому HTML (збірка їх зітерла: `curl <сайт> | grep -c startup-image` → 24) · картинка блимнула, а за нею чорне — не кеш картинки, а п. 4.

**Де помилились ми.** Чекали картинку на давно встановленому застосунку (0.1.86) · у кеш не потрапили файли першого кадру, і чорний екран тримався до 2,5 с · перший кадр показував чужий напис — порожній стан сторінки: доки дані не прочитано, показувати лише шапку й тло.

**Анти:** знімок справжнього екрана з даними (застаріє того ж дня) · напис чи крутилка на картинці · картинка через `data:` чи `blob:` (iOS їх не бере з 17.5.1) · теги скриптом · обіцяти людям зміну за темою.

**Не перевірено:** iOS 26 / 27, iPad (розмірів у таблиці нема), альбомна орієнтація.

**Джерела (23.12.2026):** застигла тема — bugs.webkit.org/show_bug.cgi?id=259328 · `data:` не працює — bugs.webkit.org/show_bug.cgi?id=280262 · точний розмір і білий екран без картинки — web.dev/learn/pwa/enhancements · iOS не бере маніфест — firt.dev/notes/pwa-ios.

**Іспит рецепту:** 23.12.2026 · Haiku і Sol, приклад QR-Lens (свій перемикач теми, без шпалер, HTML із шаблону) · обидва правильно назвали перші кроки й найдорожчу помилку · Sol: прийнято 4 з 4, Haiku: два кольори через кому й чиє рішення «пара чи одна» — дописано. Після правок не повторювався. Звіт — `reviews/xreview/2026-12-23_іспит-рецепту-a138-без-заміру-іспит-рецепту-суди.md`.

## A139. Масштаб Safari, CSS `zoom` і розмір екрана: чому застосунок дрібніший і що ламає рушій 🧪 (QR Lens `QRL-32`, 24.12.2026; причина й розмір на 85 і 100 % — доведено на iPhone; понад 100 % і дотики — ще ні)

**Тригер.** Застосунок з «Додому» на чиємусь iPhone дрібніший чи більший, ніж задумано · іконка завіси «стрибає» розміром · треба `zoom` у CSS · координати дотику чи `getBoundingClientRect` не сходяться з картинкою · «як воно на більших iPhone?».

**Факт 1 — масштаб сторінок Safari діє й у застосунку з «Додому»** (iPhone Konst, 23–24.12.2026). Параметри → Safari → «Масштаб сторінки», 50–300 %. На 85 % `innerWidth` = 441, а `screen.width` лишається 375; усе дрібніше на 15 %: кнопка 44 → 37 точок. Людина цього не помічає. **Масштаб = `screen.width / innerWidth`** (портрет, телефон). Ширина може прийти **не в першому кадрі**: читати на старті, щокадру перші 3 с і на `resize`; одноразове читання в `<head>` на iPhone не спрацювало.

**Факт 2 — рушії рахують `zoom` по-різному, і це міняється з версією.** Номер Safari в `userAgent` не питати — міряти сам рушій (нижче).
| що | Safari до 26.4 | Safari 26.4+ · Chromium 128+ |
|---|---|---|
| `getBoundingClientRect` під `zoom` | без zoom | **із zoom** (Safari 26.4, 162325730) |
| `width` · `top` · `margin` · `calc()` | zoom — під час розбору | zoom — під час застосування (26.4) |
| `aspect-ratio` на збільшеній сторінці | — | у 26.4 зламано, виправлено в 26.5 і 27 (311689) |
| `lh` · `rlh` | — | подвійний zoom, виправлено в 26.5 і 27 |
| `box-shadow` · `line-height` на збільшеній сторінці | — | вади, виправлені аж у 27.3 |
Одиниці вікна (`vh`, `dvh`, `vw`) `zoom` множить удруге — заміряно в Chromium. `env()`, `clientX` і `elementFromPoint` під `zoom` у WebKit: **джерела не знайдено, на iPhone не міряно** — перш ніж ділити їх у проді, зроби самоперевірку на телефоні (нижче).

**Факт 3 — висота екрана.** У застосунку з «Додому» `innerHeight` і `100dvh` бувають коротші за екран на смугу статусу: 812 замість 874 на iOS 26.5.2, те саме на beta 27 (bugs.webkit.org 301994, знову відкрита, 12.2026). Висоту завіси чи фону на весь екран брати із запасом до `screen.height`, а важливе — від видимого вікна.

**Факт 4 — масштаб один на всі іконки й діє наживо** (два записи iPhone Konst, 24.12.2026). Дві іконки, додані на 85 і на 100 %, обидві показали 441 замість 375: Safari бере чинне значення, а не те, що було під час додавання; повернули 100 % — та сама іконка одразу стала 375 / 375. Тож підпис іконки масштабу не доводить: дивитись `innerWidth`.

**Факт 5 — на старті висота вікна стрибає, і `100vh` стрибає разом із нею** (той самий запис, 3 кадри ≈ 50 мс). Завіса з `height:100vh` стояла 768 точок замість 812, і картинка запуску «підстрибнула» на 22. Елемент, що продовжує картинку iOS, бере висоту з `screen.height` одразу й без порівняння з `innerHeight`; коротшому вікну вірити, лише коли воно таке ≥ 250 мс. Стрибок чи стиснення — розрізнити за оригіналом запису: стиснута копія має масштаб ≠ 1 і відкриває низ сторінки.

**Рішення — замок масштабу (🧪: розмір на 85 % — ✅ iPhone, 108 ± 1 точка в кожному кадрі; дотики — ще ні).**
0. **Передумова:** у `meta viewport` — `width=device-width`, і на 100 % `innerWidth` = `screen.width`. Ні — спершу це, інакше `k` бреше.
1. **Рушій** — п. 4 нижче: без нього не ясно, що ділити.
   `k = innerWidth / screen.width`; лише застосунок з «Додому» (`navigator.standalone` або `display-mode: standalone`, `A11`; не за відступами), портрет, `screen.width < 600`; |k − 1| < 0,01, поворот чи інший режим → **явно повернути** `zoom` і `--z` до 1. На `html` — `zoom: k` і змінна `--z: k`.
2. Усі `vh`, `dvh`, `vw` у CSS — `calc(… / var(--z, 1))`. `env()` — так само **лише якщо замір показав, що zoom її множить**: тоді на екрані відступ той самий, і `A10` («не зменшувати `env()`») не порушено; не множить — ділення з'їсть 15 % відступу під смугою.
3. Числа для коду — поділити на `k` в одному місці, **кожне — лише після самоперевірки на телефоні** (нижче: рушій міг уже поділити) (шар над `innerWidth/Height`, `clientX/Y`, `pageX/Y`, `Touch`, `visualViewport`), а не в кожному екрані.
4. Рамку — **за заміром рушія, координату й розмір окремо**: елемент `position:fixed; left:100px; width:100px` → `getBoundingClientRect()`; повернув 100 — рушій віддає без zoom, повернув 100·k — ділити.

**Більші й менші iPhone — інша тема, zoom тут НЕ потрібен.** На 100 % `k` = 1 за будь-якої моделі. Більший екран показує **більше вмісту** того самого розміру, а не роздутий застосунок (Apple HIG, Layout: розкладка — за місцем, не за моделлю). Отже: гнучка ширина, сталі розміри тексту й кнопок, відступи з `env()`. Перевіряти на **320** (звичайний iPhone, коли в Параметри → Екран увімкнено «Більший текст»), **375** (13 mini і старші), **402 × 874** (17, 17 Pro, 18 Pro) і **440 × 956** (17 і 18 Pro Max; screens.guide, 17.11.2026). Типові вади: `max-width: 430px` на корені → смуги по 5 точок на 440; поле в ряду без `min-width: 0` → кнопка поруч виїжджає на 320.

**Перевірка.** Стенд: вікно 375 → 441 через 250 мс, `screen.width` **сталий 375** (Playwright `setViewportSize` міняє й `screen` — закріпити геттером, інакше перевірка бреше), щільність 3; порівняти рамки й дотики на 50 · 70 · 85 · 125 · 150 % зі 100 % і окремо підставити «старий» `getBoundingClientRect`. Зразок із зубами — `QR-Lens:tools/qr_zamok_test.mjs`. **Самоперевірка на телефоні** (примірка, не прод): на `touchstart` кнопки — чи лежить `Touch.clientX/Y` у її `getBoundingClientRect()` і чи `elementFromPoint` знаходить саме її; поруч — ширина на старті, `k`, відступ зверху (на 85 % має бути той самий, що на 100 %). Зразок — `QR-Lens:tools/QR_Lens_template_v2.html` (блоки `qr-zav*`), панель `#zf`. Вирок — запис екрана iPhone на 85, 100 і понад 100 %: розмір, свайп шіта, відступи.

**Де помилились ми.** (1) План замка вже мав рядок ризику «координати рахуються інакше», а пошуку про сам `zoom` до «так» не було — лише про білий спалах; різницю Safari 26.4 знайшли після коду. **Новий механізм рушія — спершу release notes Safari й Chrome за два роки, тоді план.** (2) Перша перевірка сама підставляла очікувану висоту й давала хибний ✓. (3) Стрибок спершу приписали обробнику `resize` за збігом чисел; оригінал запису показав інше — міряти кадр до правки. Перше тепер тримає машина: `plan-web.sh`, ворота «механізм не спитано».

**Те саме в інших:** бібліотека lector (github.com/anaralabs/lector, PR 178) натрапила на різні рамки до й після Safari 26 і теж питає рушій пробою, а не номер версії (пошук 24.12.2026).

**Анти:** міряти «масштаб» через `devicePixelRatio` (Safari 26.4 змінив і його) · `zoom` на весь застосунок «щоб на Pro Max було більше» · гілка за номером iOS.

**Джерела (24.12.2026):** developer.apple.com — Safari 26.4, 26.5, 27, 27.3 Release Notes · bugs.webkit.org 301994, 311689 · developer.apple.com/design/human-interface-guidelines/layout · межі 50–300 % — idownloadblog.com, macrumors.com.

**Іспит рецепту:** 24.12.2026 · Haiku і Sol, приклад «Світло УЗ» · обидва назвали причину, порядок і найдорожчу помилку · Sol: прийнято 4 з 4 (скидання після повороту, передумова viewport, замір до ділення, приймання на пристрої); Haiku: порядок кроків, як упізнати «з Додому», суперечність з `A10`, ширина Pro Max — дописано. Після правок не повторювався. Звіт — `reviews/xreview/2026-12-24_іспит-рецепту-a139-без-заміру-іспит-рецепту-суди.md`.

## A140. Завіса запуску: темний екран iOS → своя картинка → ефект → застосунок ✅ (QR Lens `QRL-31`, 23–26.12.2026; на старій іконці прийнято на iPhone: B69.1 — «саме краще, що ми зробили», B69.3 — «Все добре. Я двічі глянув на появу»; `--plain` на щойно доданій — 🧪)

**Тригер.** «Зробити вхід, як у справжнього застосунку» · сезонна сцена на вході · на старті сторінка «стрибає», блимає сірим чи білим, шапка падає, іконка меншає, рухів першого екрана ніхто не бачить.

**Що це.** iOS показує **суцільно темний екран** (нічого не малюємо); перший елемент у `<body>` — завіса на весь екран зі сценою й іконкою: проступає з темного за 0,25 с, стоїть, доки сторінку намальовано, і зникає ефектом. Під нею все стає на місце непомітно.
**Чому темний, а не та сама картинка в iOS**: дві однакові картинки поспіль, iOS і наша, завжди трохи різні світлом — око бачить «дві сходинки»; картинка iOS застигає на іконці назавжди, тож нова сцена починалася б зі старої. З темного — одна сходинка, сцену можна міняти щодня, **без перевстановлення** (Konst 25.12.2026, два записи; те саме радить Apple HIG «Launching»: застосунок починає з суцільного кольору → екран запуску показує лише його).
**Старі іконки** отримують завісу, сцену й ефект одразу, але сам екран iOS у них — той, з яким їх додали: без картинки — темний (світла тема телефона — білий), з картинкою `A138` — вона. Другий випадок (Світло УЗ) — завіса починає з цієї ж картинки, тоді сцена; старі від нових відрізняє мітка в `start_url`.

**Найкоротший шлях — узяти готове.** Код у приватному `QR-Lens` — підключи репо до сесії (лише читання).
| що взяти | звідки | що замінити своїм |
|---|---|---|
| стилі, голова, завіса, рушій ефектів | `QR-Lens:tools/QR_Lens_template_v2.html`: блоки `qr-zav-css`, `qr-zav-geo`, `<div id="zav">`, `qr-zav` — до мітки `qr-zav-end`, байт у байт (`asset_same.py add … --kind text`) | картинки; що ще — `A140-а` |
| виклики застосунку | каркас і таблиця — `A140-а` | свої місця |
| картинки | `QR-Lens:tools/start_art.py` (`build`): чіткі `start/*.webp`, легкі `lo-*.webp` і перша — текстом у сторінку | сцени, іконка; малювати сцени — `QR-Lens:tools/start_scena.mjs` |
| темний екран iOS | `python3 <ядро>/tools/claude-code/pwa_startup.py build --plain --light "#000000" --dark "#000000" --html … --out … --url … --ver <мітка>` (без `--icon`) — 12 файлів, 24 теги, 99 КБ (сцени важили 17 МБ) | нічого |
| судді | `QR-Lens:tools/qr_zavisa_test.mjs` · `QR-Lens:tools/qr_zamok_test.mjs`; проба на iPhone — `QR-Lens:tools/start_fit.sh` | селектори шапки, імені, даних |
**Скопіювати блоки замало — далі обов'язково «A140-а. З'єднання»**: без двох рядків звідти обрана сцена не з'явиться ніколи, і помилки в консолі не буде.
Порядок: картинки → завіса з одним ефектом «Згасання» → проба на iPhone зі **старої** іконки → решта ефектів → вибір з адмінки. Замок масштабу `A139` — разом із завісою; дотики при масштабі ≠ 100 % перевірити на телефоні.

**Щось не так — ознака, причина, чим міряти.** На око перші три не відрізнити.
| що видно | причина | як довести | що робити |
|---|---|---|---|
| спалах сірим або білим на 2–8 кадрів | iOS розчиняє свою картинку рівно, ≈ 11 % за кадр, за сигналом WebKit «сторінка не порожня», а він іде **до** нашого першого кадру; доки потік зайнятий стилями й скриптами, під нею тло WebKit — біле. Ширина спалаху = робота між сигналом і кадром | `QR-Lens:archive/shots/QRL-31_zapusk/rozbir/zamir.py <запис> <від с> <до с>`: кадри між чорним і сценою, де «верх» ≡ «низ» і світліші за чорний (2, 0, 2), — їх число і є наше запізнення. `QR-Lens:archive/shots/QRL-31_zapusk/rozbir/blym.py` міряє лише картинку сцени на екрані iOS: на темному екрані мовчить, і це **не** «блиму нема» | **темний екран iOS** (крок 0): він робить спалах тьмяним, але не прибирає (≤ 55 із 255; у Світлі УЗ з порожнім першим кадром — 80). Прибирає **мить сигналу** — крок 1-а; у QR Lens запис 01.01.2027 — білого ≤ 2 %, 0 порожніх кадрів |
| сцена на мить вище й нижча, під нею видно меню | висота завіси взята з вікна (`100vh`), а на старті вікно коротше на смугу статусу: 768 замість 812 | подвійний кадр оригіналу: копія **стиснута** (0,946), а не зсунута | висота — `screen.height`, без порівняння з `innerHeight`; коротшому вікну вірити після 250 мс |
| смуга внизу на 4–6 кадрів: видно меню чи голе тло | WebKit обрізає `position:fixed` по вікну, а воно на старті коротше (bugs.webkit.org 253399) | `QR-Lens:archive/shots/QRL-31_zapusk/rozbir/smuha.py` | завіса `position:absolute` ✅ (iPhone 24.12.2026: 0 кадрів у чотирьох запусках) |
| іконка меншає 108 → 91 | масштаб сторінок Safari 85 % | `innerWidth` 441 при `screen.width` 375 | замок — `A139` |
| шапка падає на 38 точок, меню — на 44 | `env(safe-area-inset-top)` у першому кадрі 0 | шлях шапки щокадру | числа минулого запуску з пам'яті (`localStorage`) до першого кадру |
| сірий кадр на старті ефекту, далі ривки | `mask-image` на весь екран | кадри запису | ефект — шейдером; два кадри малювати його під нерухомою картинкою, тоді показати |
| рух даних мертвий: «0 дн.», порожні риски | під завісою значення стерли разом із `data-…`, з якого рух бере число | прочитати DOM після завіси, а не лише кадр | під завісою ховати, не стирати |
| після даних порожньо, прикраса запізнюється на 3–5 с | вона чекає тиші **всіх** анімацій (блик ще 2 с) плюс випадкова затримка першої частинки | мить останньої цифри ⟂ мить першої видимої частинки | кінець даних сам кличе наступний рух; першим частинкам — затримка 0–0,7 с |

**Кроки.**
0. **Екран запуску iOS — суцільний темний колір** (`--plain`). Без картинок зовсім теж темно, але лише в темній темі телефона; у світлій екран білий (`A138`), тому колір даємо самі. Картинка зі сценою (`--scene`, `--front`) — лише коли завіси нема.
1. **Порядок у файлі:** коротка голова (стилі **самої завіси** — вбудовані, замок `A139`, пам'ять розмірів: `localStorage` {екран, відступ зверху, висота}, лише для того самого екрана) → `<body>` → завіса → аж тоді шрифт, стилі й застосунок. Усе, що читає завіса, — вбудоване або в кеші першого кадру (`A138` п. 4).
   **Перший запуск пам'яті не має:** завіса чекає, доки відступ зверху стане > 0 і розміри однакові два кадри (≤ 0,4 с), тоді відкривається й запам'ятовує.
1-а. **Мить сигналу:** iOS прибирає свій екран за сигналом WebKit, а не за нашим кадром. Застосунок з окремих файлів (модулі, css) мусить сигнал притримати, доки не намальовано, — інакше біле; розділ «Мить сигналу» нижче.
2. **Перший кадр — легкий і одразу обраний.** У розмітці — дрібна копія типової сцени (576×918), іконка й замет: 0,71 Мпкс, 51 КБ стиснутого до кінця завіси (три великі сцени — блим 8 кадрів замість 2–5). Обрано іншу сцену — її дрібна копія (27 КБ тексту) лежить у `localStorage`: кладе її застосунок, щойно дізнався про вибір; голова сторінки ще до `<body>` ховає типову (`data-zs`), завіса ставить копію **новим** `<img>`, не заміною `src`. Копії ще нема — темне тло, сцена проявляється за 0,3 с; не встигла — ефект без сцени, але **ніколи не з чужою** (у нас перед «Сяйвом» миготів «Ліс» — винна була не iOS, а наш перший кадр).
   Чіткі файли приходять після першого кадру й лягають поверх дрібних, щойно `decode()` скінчився; вихід чекає їх ≤ 0,9 с, а сцену, що вже проявляється, — до кінця: прапорець очікування знімає лише той шар, що його поставив.
3. **Спокій 0,2 с** після першого кадру — рівно розчинення iOS, і темного екрана теж (14 кадрів на записі 25.12.2026). Більше не треба: екран iOS і так стояв 1–2 с, поки вантажилось.
4. **Одна черга рухів.** Під завісою розкладка стає на місце, а анімації стоять; їх тримати, відкрити — коли їх **видно**: зміряй, яку частку кожної зони ще ховає ефект — середня непрозорість полотна в рамці зони, крок 5 % («Завірюха», 1,7 с: на 45 % — 73 %, на 62 % — 28 %, на 81 % — 1 %). Далі: ефект → табло й дані (сигнал — **видимість** зони, ефект ще триває) → прикраса (сигнал — **кінець** даних, блик по даних ще йде). Перекриття сусідів 30–50 % — плавно, пауза — «зависло».
5. **Запасні виходи:** скрипт упав — завісу знімає сам CSS на 7-й секунді; WebGL нема — згасання; «менше руху» — 0,15 с без черги; торкання — геть одразу, **і до початку ефекту**; м'яке перезавантаження й перехід із пуша у **вже відкритому** застосунку — без завіси (холодний пуш — крок 1-а) (раз на сеанс, 🧪).
6. **Ефект — на кожному холодному відкритті**, не раз на день: завіса насамперед ховає ваду, а хто поспішає — торкається (Konst 25.12.2026). Умова — дотик діє з першої миті.

### Завіса — жива сцена, не картинка (Світло УЗ `START-2`, 01.01.2027, 🧪 до запису iPhone)

Застосунок росте крізь сцену, тож під нею він справжній. Звідси чотири правила; код — `svitlo-uz:site/public/releases/0.1.129/veil-boot.js`, суддя — `svitlo-uz:tools/shots/veil.mjs`.
- **Свіжі дані під завісою не малюй:** мережа працює, а перемальовка чекає кінця — інакше рве рух. Чекати лише доти, доки завіса не пускає дотиків: далі людина вже тисне кнопки й має бачити відповідь.
- **Два аварійні таймери:** застосунок мовчить (4 с) і сцена зависла (її довжина + 2,5 с). Згорнули посеред сцени — прибрати одразу.
- **Дотик, що зняв завісу, кнопки під нею не натискає**, а наступний дотик — уже кнопці: глушник знімають `pointercancel` і новий `pointerdown`, не лише час.
- **Стара іконка з картинкою `A138`:** перший кадр — той самий файл, що показала iOS (за темою **телефона**), і service worker береже його окремо від випусків — інакше без мережі буде темна сходинка. Світла картинка й світлий застосунок — сцена одразу освітлена, не через темне.

### Що застигає назавжди

Іконку, картинку запуску й `start_url` iOS бере в мить додавання на «Додому», і жодне поле маніфесту їх не оновить (intercom.help/progressier 8463795). Уже роздав картинку зі сценою — мітка в `start_url` (`./?z=lis1`) каже завісі почати з неї; без мітки — з обраної. Вибір сцени з сервера — лише збережений з минулого разу, новий готувати на наступний (Firebase Remote Config, «loading strategies»): телефон дізнається про нього, коли відкриє застосунок, показує — наступного разу. Читати вибір **раз**, на старті: відповідь сервера встигає прийти ще під завісою, і сцена була б стара, а ефект новий. Дати й набори сезону — `A132`.

### Мить сигналу: клич iOS, коли кадр готовий (крок 1-а)

Світло УЗ, 01–02.01.2027; замір у рушії Safari ✅, запис iPhone XS ✅ (шість відкриттів, дві теми: було 3 кадри з піком 80 із 255; стало — один кадр 30–38 за тла 25, на око не видно; перше після оновлення — ще 2 кадри, пік 59). До сигналу «сторінка не порожня» WebKit не малює нічого й не кличе `requestAnimationFrame`; сигнал дають > 200 знаків тексту, розпакована картинка > 32 × 32, кінець завантажень або розбору без стилів у черзі. Кадр іде аж тоді, коли потік вільний: усе, що він робить між сигналом і кадром, людина бачить білим.
- **Сторінка одним файлом (QR Lens):** вбудована `<img>` сцени дає сигнал, коли важкого вже нема, — більше нічого не треба, код нижче не бери.
- **Застосунок окремими файлами (модулі, css):** сигнал притримай. **Готовий код** — три блоки, дослівно; без сцени досить цього розділу. Чуже лише `#zavisa`, її колір (той самий, що на екрані запуску iOS) і `play`.

У голові, вбудовано; вище — жодного css чи скрипта файлом:
```css
:root[data-hold]{background:#000!important}
#zavisa{position:absolute;left:0;top:0;width:100%;height:100%;z-index:2147483000;overflow:hidden;background:#000;color:transparent}
#zavisa[hidden]{display:none}
:root[data-hold=all] body,:root[data-hold=app] body>:not(#zavisa){visibility:hidden}
:root[data-hold] #zavisa{visibility:visible}
```
Перше в `<body>` — `<div id="zavisa" aria-hidden="true" hidden></div>` і одразу скрипт, вбудовано; після нього — css і модулі застосунку:
```js
(function(){
  var R=document.documentElement,z=document.getElementById('zavisa'),late;
  window.zavisaReady=function(){};                                   // не з іконки — завіси нема, виклик застосунку нічого не робить
  if(navigator.standalone!==true)return;
  function loose(){var s=navigator.serviceWorker;if(s&&s.controller)s.controller.postMessage({type:'DRAWN'})}
  function off(){clearTimeout(late);loose();delete R.dataset.hold;z.hidden=true;z.textContent=''}
  z.style.height=screen.height+'px';                                 // вікно на старті буває коротше за екран
  R.dataset.hold='all';z.hidden=false;                               // невидиме тіло сигналу не дає
  new Image().src='/hold.svg';                                       // скінчились завантаження — теж сигнал: один запит тримає service worker
  late=setTimeout(off,4000);                                         // застосунок упав — показуємо, що є
  window.zavisaReady=function(play){window.zavisaReady=function(){};setTimeout(function(){   // своя черга: робота застосунку вже скінчилась
    if(z.hidden)return;clearTimeout(late);late=setTimeout(off,8000);   // сцена зависла — завіса однаково сходить
    void R.offsetHeight;R.dataset.hold='app';z.textContent='·'.repeat(240);void z.offsetHeight;loose();   // сигнал; видно лише завісу — кадр легкий
    requestAnimationFrame(function(){requestAnimationFrame(function(){delete R.dataset.hold;new Promise(function(ok){ok(play&&play())}).then(off,off)})});   // кадр уже в iOS — аж тепер важке
  })};
})();
```
У service worker (файли застосунку — у його кеші). Твій обробник кешу `/hold.svg` пропускає: друга відповідь на той самий запит — помилка. Самого файла не треба: без service worker буде 404, це нешкідливо.
```js
const holds=new Set();
self.addEventListener('message',e=>{if(e.data&&e.data.type==='DRAWN')for(const go of [...holds])go()});
self.addEventListener('fetch',e=>{if(new URL(e.request.url).pathname!=='/hold.svg')return;
  e.respondWith(new Promise(done=>{const go=()=>{clearTimeout(t);holds.delete(go);done(new Response(null,{status:204}))},t=setTimeout(go,4000);holds.add(go)}))});
```
- **З'єднання:** застосунок намалював екран зі **збережених** даних (css лягли, вміст у DOM) → `zavisaReady(play)`; `play` повертає Promise сцени (без сцени — нічого не передавай). Мережі не чекати (каркас `A140-а` чекає `fetch` — він для сторінки одним файлом).
- **Перший запуск і відступ зверху:** до `zavisaReady` кадрів нема, тож чекання «однакові два кадри» з кроку 1 став **усередину** `play`, не перед ним, — інакше чекатимеш до запасного виходу. Без сцени `play` і потрібен лише для цього; далі, з відступом у пам'яті, — `zavisaReady()` без нього.
- **Ще потрібно:** `viewport` з `viewport-fit=cover`, `apple-mobile-web-app-capable`, `apple-mobile-web-app-status-bar-style` = `black-translucent`.
- **Без сцени не треба:** спокою 0,2 с, зняття дотиком, картинок, ефектів, CSS-запасу на 7 с (його роблять таймери 4 і 8 с у коді). Замок `A139` на блим не впливає — він про масштаб.
- **Часу не додає:** доти стоїть екран iOS того самого кольору, що перший кадр; раніше цю мить стояла завіса. Перше відкриття після встановлення чи оновлення ще без нового service worker — запит не тримається, суди з другого.
- **Холодне** відкриття з пуша й «Менше руху» — той самий шлях без сцени: темне тло, тоді застосунок; уже відкритий (позначка в `sessionStorage`) — без завіси.
- **Анти:** 200 знаків на початку сторінки «щоб з'явилась швидше» — кличемо iOS до порожнього вікна (50 мс білого, пік 80) · судити знімком (`screenshot` змушує малювати) чи з підміненим годинником (він підміняє й `requestAnimationFrame`).
- **Суддя-зразок:** `svitlo-uz:tools/shots/veil.mjs` «сигнал iOS» (код лише зразок).
- **Джерела (01.01.2027):** код WebKit — `qualifiesAsVisuallyNonEmpty` (LocalFrameView), `completePageTransitionIfNeeded` (WebLocalFrameLoaderClient), RemoteLayerTreeDrawingArea; bugs.webkit.org 215479, 311569 — ліків там нема.

### Перевірка завіси, наші помилки, джерела

**Перевірка.** Судді із зубами: `QR-Lens:tools/qr_zavisa_test.mjs` (81: перший кадр, обрана сцена, черга, дані, запасні виходи) і `QR-Lens:tools/qr_zamok_test.mjs` (13: масштаб, висота, спокій). Кожну перевірку спершу прогнати на **старому** коді — мусить почервоніти саме вона; очікуване число не брати звідти, де його міряєш. Вирок — лише запис екрана iPhone: `QR-Lens:archive/shots/QRL-31_zapusk/rozbir/zamir.py`; сірі кадри рахувати за «верх · низ».
**Проби на телефоні — по дві за раз:** варіант чергується на кожному запуску, назва — на панелі.

**Де помилились ми.** Тест сам підставляв очікувану висоту — зелений при зламаному телефоні · «виправлено» сказали без нового запису · два дні робили картинку iOS і завісу однаковими, а ліки — не показувати першу · вікно «Нова іконка» вилазило посеред ефекту: судді дивились на завісу, а не поверх неї, — побачив лише кліп входу.

**Анти:** `mask-image` на весь екран · спільний таймер на всі рухи · «чекати тиші» як сигнал початку · картинка зі сценою на екрані запуску iOS, коли є завіса · обіцяти, що нова сцена зміниться одразу (наступного відкриття) · судити вхід у браузері ПК.

**Не перевірено:** iOS 26+ (вікно коротше на смугу статусу, 301994) · суцільний екран iOS на щойно доданій іконці · світла тема телефона · інші iPhone · iPad, альбомна.

**Джерела (26.12.2026):** записи iPhone Konst, 23–26.12 · developer.apple.com/design/human-interface-guidelines/launching · висоти — bugs.webkit.org 254868, 301994, 313800 · firebase.google.com/docs/remote-config/loading.

**Іспит рецепту:** 24.12.2026 · Haiku і Sol · прийнято 12 з 12; 25.12.2026, після переписування · Haiku і Terra · прийнято 5 з 8 (старі іконки назвали обидві). 01.01.2027, крок 1-а · Haiku · назвав крок і порядок правильно, прийнято 3 з 6 (код service worker, час таймера, холодний пуш ⟂ теплий); решту лишено: старі іконки й `--plain` описано в розділі, дотики за масштабу — `A139`. 02.01.2027, «Мить сигналу» · Sonnet, сліпа збірка (порожня тека, лише цей текст) · застосунок працює за виміром, прийнято 8 з 10 (висота, тло, межа сцени, кеш, перший запуск, `meta`, приклад, зняття); лишено: `A139` — окремий рецепт, зайві для завдання частини потрібні сторінці одним файлом. Друга збірка на виправленому тексті · Sonnet · прийнято 6 з 10; ✗ дав тест, не збірка (тикав у заокруглений кут).

### A140-а. З'єднання: скопійований код ⟂ твій застосунок

**Збірка рецепту:** перед початком — `python3 <ядро>/tools/claude-code/cookbook_build.py check A140`: ✓ — за цим самим текстом і цим кодом каркас, правку й адресу картинок зібрано на порожній сторінці, а пропуски з таблиці ловляться (рядок про `QRZ.show` і пояснення прозою машина не судить — їх тримають судді QR); ✗ — спершу `run A140`; ⓘ — код QR не звірено: це не ✓, підключи `QR-Lens` поруч із ядром і повтори. 25.12.2026 його двічі, з нуля, зібрав і сторонній агент (Haiku, лише за текстом): після першого разу виправлено дві вади — дані в `QRZ.show` і відступ 0; удруге замір чистий.

```html
<head>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<!-- 24 теги від pwa_startup.py --plain -->
<!-- блоки qr-zav-css, qr-zav-geo -->
</head><body>
<!-- від <div id="zav"> до qr-zav-end -->
<script>QRZ.sharp("v1")</script>   <!-- ПІСЛЯ мітки, у блок не входить; версія картинок, нові картинки — нова -->
<style>/* аж тепер стилі застосунку */
.shapka{padding-top:calc(var(--sat,calc(env(safe-area-inset-top,0px)/var(--z,1))) + 12px)}
#app{height:var(--aph,calc(100dvh/var(--z,1)))}
</style>
<div id="app"><div class="shapka">Застосунок</div><div id="dani"></div></div>   <!-- саме id="app": його збільшує «Лупа» -->
<script>
function startPut(s){try{localStorage.setItem('qr-start',JSON.stringify(s))}catch(e){} QRZ.keep()}
fetch('dani.json').then(function(r){return r.json()}).then(function(d){
  document.getElementById('dani').textContent=d.text;   // дані малюємо одразу, під завісою
  QRZ.ready();                                          // і лише тоді кажемо «готово»
});
startPut({scene:'syaivo',exit:'lens',rev:1});      // вибір: з сервера, а нема його — сталий, тут
</script></body>
```
| з'єднання | забув — що буде |
|---|---|
| `QRZ.sharp("<версія>")` | обрана сцена не з'являється ніколи: темно → ефект без сцени; типова лишається дрібною, розмитою |
| `QRZ.keep()` після запису вибору | обрана щоразу проступає з темного пізніше, а не стоїть із першого кадру |
| `QRZ.ready()` — після того, як дані **намальовано** | завіса висить 4 с; викликав раніше чи сховав дані в `QRZ.show` — відкриється порожній екран |
| `--sat`, `--aph` у шапці й `#app` | шапка стоїть не там у перших кадрах щоразу; відступ запізнився — падає на очах |
| `/var(--z,1)` біля кожного `vh`, `vw`, `env()` | при масштабі Safari ≠ 100 % розкладка пливе (`A139`) |
| **анімація** першого екрана (не самі дані) — через `QRZ.show(fn, last)`; вікна й прикраси чекають `QRZ.busy()` / `QRZ.hold()` | рух пройшов під завісою, вікно вилізло поверх ефекту |
| `sessionStorage['qr-place-go'] = Date.now()` перед власним `location.reload()` | завіса грає вдруге посеред роботи |

**Імена не перейменовуй.** `lis` (типова сцена), `kucha` (замет над іконкою), `ikon` вшиті в код у багатьох місцях — міняй **картинки**, не ключі. Замету нема — прозорий `kucha.webp` 300×200 і такий самий у `.zm`. Нова сцена — ключ у `SC` + `start/<ключ>.webp` + `start/lo-<ключ>.webp`; ключа нема в `SC` → мовчки типова. Кольори темного тла (`#0b1620` …) — у трьох місцях: `.zb`, `html.zav-on` і градієнт у `glOn`.
**Замінити своїм:** картинки · `SC` (ключі сцен) · `DEF` (типові сцена й ефект) · `.qr-tile` → селектор своєї іконки в шапці (ефект «У шапку»; без нього летить угору екрана) · префікс `qr-` у ключах пам'яті — лише якщо на тому самому домені живе ще один застосунок, і тоді всюди разом.
**Сцена стала, без вибору з сервера** → поклади її картинку під ключ `lis` (і вшиту, і `start/lis.webp`) та став `scene:'lis'`: правильна з найпершого відкриття. З іншим ключем найперше відкриття, доки пам'ять порожня, почнеться з вшитої.
**Картинки** готові лежать у `QR-Lens:docs/start/` (не в `tools/assets/start/` — там сирі).
**Одна правка в узятому коді** (у блоці `qr-zav-geo`) — лише коли є старі іконки з картинкою сцени на екрані iOS (`A138`). Старі іконки без картинки — лиши як є: з правкою вони спершу покажуть `lis`, тоді обрану. Решта байт у байт:
| що | було | стало |
|---|---|---|
| старі іконки з картинкою `A138` і **без мітки** | `Z.mark!=='lis1'` | `Z.mark==='tma1'` |

У QR з «Лісу» починають лише іконки з міткою `lis1`, у тебе навпаки — без мітки старі; нові отримують `"start_url": "./?z=tma1"` (**постав одразу**, навіть коли старих іконок нема: потім не додаси), а картинка `lis` — та сама, що на старому екрані iOS.
**Уже в коді QR з B69.3 (25.12.2026, `171e485`), руками не додавай; узяв код раніше — не латай, а перевізьми всі блоки `qr-zav*` заново (`data-zw` живе в трьох: стилі, голова, завіса — частина без решти ховає іконку назавжди):** ранній відступ 0 не йде в пам'ять (`s>0&&`), перший запуск чекає його 400 мс — інакше в застосунку, готовому раніше, ніж iPhone назве відступ (≈ 0,35 с), шапка наступного разу стоїть під рядком стану; iPhone, де відступ нульовий завжди, чекає, доки застосунок хоч раз не попрацює 2,5 с: аж тоді нуль іде в пам'ять (замір на копії, не на iPhone: ≈ 0,47 с, далі ≈ 0,06 с). І `data-zw` у голові сторінки: іконка й замет чекають копію обраної сцени — без нього браузер міг намалювати кадр «іконка без сцени» між розміткою завіси й скриптом (перевірка судді під навантаженням: 9 червоних із 16; тримає перевірка 12 збірки).
**На ПК завіси не видно — це не вада:** вона лише для iPhone, з іконки. Подивитись — `QRZ.play(5)` у консолі (0–5 — ефекти за `ORD`); у Playwright — UA iPhone і `navigator.standalone = true` до завантаження, `screen` 375×812.

