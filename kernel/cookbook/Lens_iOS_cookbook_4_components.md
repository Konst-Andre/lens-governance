> живе доки: назавжди (вічне, wsd 1.8) · читається ТОЧКОВО за індексом
> KERNEL v2 · 31.07.2026 — спільне ядро сімейства Lens (переносне між Projects, `Lens_NEWPROJECT_bootstrap.md`)

# Lens — iOS / PWA Cookbook · Том 4 — Компоненти й контроли

> **Тригер тому.** треба конкретний контрол: селект, тогл, чіп, плитка, тост, нативне поле
>
> **Маршрутизатор — `Lens_cookbook_INDEX.md`**: задача → запис → том, і мапа номер → том.
> Загальний контекст (джерело коду, тестова база, маркування ✅ / 🔧 / 🆕🔒) живе там і **тут не дублюється**.
>
> **Записи тому** — мапа `Lens_cookbook_INDEX.md` §3 (ручний перелік тут прибрано 18.11.2026: відставав на 1–17 записів; мапу звіряє `tools/claude-code/cookbook_check.py`).
>
> **Зовнішні залежності.** A6 доповнює тема-інфраструктуру **A5/A7/A8** (том 1) · press-механіка контролів — **A67** (том 5)
>
> **Нумерація наскрізна для всіх томів** — A-номери не змінювались при розпилі. Діапазони розривні; адресує індекс, не діапазон.

-----

## A6. Theme dropdown 3-mode (auto/light/dark) + глянцева капсула обраного ✅

3-режимний перемикач теми в app-bar: trigger-кнопка (іконка sun/moon crossfade) відкриває `role="menu"` з 3× `role="menuitemradio"`. Обраний режим = **глянцева капсула «D2»** (об’єм від блік+градієнт, не від насиченості → на темній не «світиться»). Auto-режим: капсула на тій строці, що зараз active — прив’язка до **СТАНУ**, не до фіксованої теми.

### §1 — HTML (структура)

```html
<div class="theme-wrap">
  <button class="icon-btn" id="btnTheme" aria-label="Тема" aria-haspopup="true" aria-expanded="false">
    <!-- sun/moon crossfade svg (опц., product-specific) -->
  </button>
  <div class="theme-menu" id="themeMenu" role="menu" hidden>
    <button class="theme-item" data-mode="light" role="menuitemradio">
      <svg class="ti-icon" …></svg><span class="ti-label">Світла</span><svg class="ti-check" …></svg>
    </button>
    <button class="theme-item" data-mode="dark"  role="menuitemradio"> … Темна … </button>
    <button class="theme-item" data-mode="auto"  role="menuitemradio"> … Системна … </button>
  </div>
</div>
```

### §2 — CSS (контейнер + пункт)

```css
.theme-wrap{position:relative;flex-shrink:0}
.theme-menu{position:absolute;top:calc(100% + 6px);right:0;min-width:168px;
  background:var(--surface-2);border:1px solid var(--border-default);
  border-radius:var(--rs);box-shadow:var(--sh2);padding:4px;
  display:flex;flex-direction:column;gap:3px;          /* gap:3px — повітря під glossy-капсулу */
  z-index:200;animation:tm-in .12s ease-out}
.theme-menu[hidden]{display:none}
@keyframes tm-in{from{opacity:0;transform:translateY(-4px)}to{opacity:1;transform:translateY(0)}}
@media (prefers-reduced-motion:reduce){.theme-menu{animation:none}}

.theme-item{display:flex;align-items:center;gap:9px;width:100%;padding:9px 10px;
  border-radius:var(--rxs);font-size:13px;color:var(--text-primary);text-align:left;
  border:1px solid transparent;                          /* резервує 1px → active не зсуває layout */
  transition:background .1s,box-shadow .12s ease,border-color .12s ease;cursor:pointer}
.theme-item:active{background:var(--surface-3)}
.theme-item .ti-icon{flex-shrink:0;color:var(--text-secondary)}
.theme-item .ti-label{flex:1}
.theme-item .ti-check{flex-shrink:0;color:var(--accent);opacity:0;transition:opacity .1s}
```

**Концентричні кути (не на око):** меню `--rs`=10, пункт `--rxs`=6, gutter=`padding` 4 → 10−4=6 → дуги паралельні. Зміниш padding — перерахуй `--rxs`, інакше кути «гуляють». **Рахуй, не став другу константу:** вкладений радіус = `max(0px, calc(var(--r) - var(--pad)))` — від'ємний `calc()` робить `border-radius` недійсним на обчисленні → `initial` = 0, кут стає гострим (лоток `К-1`, пастка `Д-1` EquipLens v10; перегляд 18.11.2026).

**gap:3px — стеля, не довільно.** Світла капсула має drop-тінь `0 3px 7px` (зсув 3px): gap 3 кладе зсув на фон меню, а не на сусідній рядок. <3 — тінь бруднить сусіда; >3 — меню «розсипається» на окремі картки + темна тема (без drop-тіні) лише розсувається без виграшу. Одна геометрія на обидві теми.

### §3 — CSS: глянцева капсула обраного «D2» (канон)

```css
/* обрана тема = глянцева капсула. Світла = баланс «m» (світліший верх + стримана тінь).
   Текст/іконка/галка = --accent-text. */
.theme-item.active{
  color:var(--accent-text);font-weight:600;
  background:linear-gradient(180deg,
    color-mix(in srgb,var(--accent-soft) 66%,#fff),
    color-mix(in srgb,var(--accent-soft) 96%,var(--accent)));
  border-color:color-mix(in srgb,var(--accent) 24%,transparent);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.95),   /* специлярний блік зверху */
             inset 0 -1px 0 rgba(20,30,25,.07),       /* нижня внутр. грань */
             0 1px 2px rgba(20,30,25,.11),            /* контактна тінь */
             0 3px 7px rgba(20,30,25,.07);            /* м'яка drop-тінь (тільки СВІТЛА) */
}
.theme-item.active .ti-icon{color:var(--accent-text)}
.theme-item.active .ti-check{opacity:1;color:var(--accent-text)}

[data-theme="dark"] .theme-item.active{                /* tone+inset, БЕЗ drop (A45/A39) */
  background:linear-gradient(180deg,
    color-mix(in srgb,var(--surface-4) 88%,var(--accent)),var(--surface-3));
  border-color:color-mix(in srgb,var(--accent) 14%,transparent);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.06),inset 0 -1px 0 rgba(0,0,0,.2);
}
```

**Чому світла й темна РІЗНІ:** на темній drop-тіні невидимі (A45) → об’єм несе тон (`surface-4` зверху → `surface-3` знизу) + легкий inset-блік. Drop-шарів на темній **нема навмисно**.

### §4 — JS (логіка, persist, listeners)

**FOUC inline — у `<head>`, ДО CSS і first paint (A5):**

```html
<meta name="theme-color" content="#0E1311">   <!-- default dark для PWA splash -->
<script>(function(){try{
  var saved=localStorage.getItem('dl-theme'), mode=saved||'auto';
  var dark=mode==='dark'||(mode==='auto'&&matchMedia('(prefers-color-scheme:dark)').matches);
  var html=document.documentElement;
  html.setAttribute('data-theme',dark?'dark':'light');
  html.setAttribute('data-theme-mode',mode);
  var meta=document.querySelector('meta[name="theme-color"]'); if(meta)meta.content=dark?'#0E1311':'#F4F7F5';
}catch(e){document.documentElement.setAttribute('data-theme','dark');
  document.documentElement.setAttribute('data-theme-mode','auto');}})();</script>
```

**Body JS:**

```js
const THEME_KEY='dl-theme';
function getThemeMode(){try{return localStorage.getItem(THEME_KEY)||'auto';}catch(e){return 'auto';}}
function applyTheme(){
  const mode=getThemeMode();
  const dark=mode==='dark'||(mode==='auto'&&matchMedia('(prefers-color-scheme:dark)').matches);
  const html=document.documentElement;
  html.setAttribute('data-theme',dark?'dark':'light');
  html.setAttribute('data-theme-mode',mode);
  const meta=document.querySelector('meta[name="theme-color"]'); if(meta)meta.content=dark?'#0E1311':'#F4F7F5';
  document.querySelectorAll('.theme-item').forEach(it=>it.classList.toggle('active',it.dataset.mode===mode));
  const lbl=mode==='auto'?'Системна':mode==='dark'?'Темна':'Світла';
  $('btnTheme').setAttribute('aria-label','Тема: '+lbl);   // VoiceOver читає стан
  placeAllThumbs(true);   // ⚠ PRODUCT-HOOK: re-snap анімованих thumb після зміни теми. НЕМА thumb → ВИДАЛИТИ.
}
function setThemeMode(mode){try{if(mode==='auto')localStorage.removeItem(THEME_KEY);else localStorage.setItem(THEME_KEY,mode);}catch(e){}applyTheme();}

document.documentElement.classList.add('no-transition');        // A27 — без миготіння на init
applyTheme();
requestAnimationFrame(()=>requestAnimationFrame(()=>document.documentElement.classList.remove('no-transition')));

matchMedia('(prefers-color-scheme:dark)').addEventListener('change',()=>{if(getThemeMode()==='auto')applyTheme();}); // live в auto, iOS 18+
window.addEventListener('storage',e=>{if(e.key===THEME_KEY)applyTheme();});   // A28 multi-window

const btnTheme=$('btnTheme'),themeMenu=$('themeMenu');
btnTheme.addEventListener('click',e=>{e.stopPropagation();const opening=themeMenu.hidden;themeMenu.hidden=!opening;btnTheme.setAttribute('aria-expanded',String(opening));});
document.querySelectorAll('.theme-item').forEach(item=>{item.addEventListener('click',e=>{e.stopPropagation();setThemeMode(item.dataset.mode);themeMenu.hidden=true;btnTheme.setAttribute('aria-expanded','false');});});
document.addEventListener('click',e=>{if(!themeMenu.hidden&&!themeMenu.contains(e.target)&&!btnTheme.contains(e.target)){themeMenu.hidden=true;btnTheme.setAttribute('aria-expanded','false');}});
```

**`stopPropagation` на btn І item — обов’язковий**, інакше outside-click listener закриє меню одразу.

### §5 — Залежності (перенесеш компонент — перенеси і їх)

- **A24** — `button{background:none}` у global reset **ОБОВ’ЯЗКОВО**. `.theme-item` прозора, фон дає `.theme-menu`. Без — iOS малює ButtonFace (#e7e7e9) → панель «сіра» лише в цьому компоненті. Симптом: семпл пікселя #e7e7e9.
- **A8** — специфічність: `.theme-item.active`(0,2,0) ПІСЛЯ `.theme-item:active`(0,2,0); `[data-theme=dark] .theme-item.active`(0,3,0) виграє на темній. Конфлікту нема (звірено B42).
- **A5** — FOUC inline ДО CSS. **A26** — a11y: `aria-haspopup/expanded` на btn; `role=menu/menuitemradio`; динамічний `aria-label='Тема: '+lbl`. **A7** — 3-шарові токени. **A27** — `no-transition` на init (double-rAF). **A28** — `storage` listener (синк вкладок).
- **product-hook** — хвіст `applyTheme` (`placeAllThumbs`) re-снапить анімовані повзунки. Нема таких → **прибрати рядок**.

### §6 — Портативність (копіпаст у інший Lens)

Структура HTML + усі **формули** (gradient/border/shadow/gap/радіуси) переносяться **1:1**. Міняються **лише токени** під палітру: `--surface-2` (фон меню), `--surface-3/4` (низ/верх dark-капсули + `:active`), `--border-default` (бордер), `--accent / --accent-soft / --accent-text` (градієнт/бордер/текст), `--rs/--rxs` (радіуси — тримай rs−padding=rxs), `--sh2` (тінь меню).

**Хардкоди, не токени** (свідомо): `#fff` (специлярний блік — універсальний); `rgba(20,30,25,…)` (near-ink тінт тіні — лиши нейтральним або підстав найтемніший ink продукту); meta `theme-color` (свої splash-кольори).

**Compare ОБОВ’ЯЗКОВИЙ під чужу палітру (A39):** ті самі формули читаються по-різному на іншому hue/контрасті. Обидві теми на device перш ніж лочити (балансні ступені light: a/b/**m**). gap теж перевірити — стеля 3px, оптимум залежить від сили тіні палітри.

### §7 — Анти

- ❌ Звужувати капсулу в «острівець» з полями — ламає концентричний нест + менш нативно (iOS меню підсвічує рядок майже на всю ширину).
- ❌ gap >3px — меню розпадається на картки; темна без drop-тіні лише розсувається.
- ❌ Забути `button{background:none}` (A24) → ButtonFace.
- ❌ `.active` перед `:active` (A8 — мовчазний clobber).
- ❌ drop-тінь на ТЕМНІЙ капсулі — невидима + неправильно; темна = tone+inset.
- ❌ Забути динамічний `theme-color` meta → не той колір splash/статус-бару PWA.
- ❌ Прибрати `stopPropagation` → меню закриється одразу при відкритті.

**Зв’язок:** A5 (FOUC), A7 (токени), A8 (специфічність), A24 (button reset), A26 (a11y), A27 (init), A28 (multi-window), A45/A39 (об’єм тоном на темній / світла≠темна). 🔧 ключ `<prod>-theme`. *Source: B42 — CSS р.166–189, HTML р.897–920, JS р.20–35 (FOUC)+2702–2728. Drive Lens B42 (капсула D2) + gap:3px.*

## A26. A11y attributes

Theme dropdown: `aria-label/aria-haspopup/aria-expanded`, `role="menu"`+`role="menuitemradio"`, dynamic `aria-label='Тема: '+lbl` (VoiceOver читає стан). Іконкові nav-кнопки: `aria-label` («Попередній день» тощо).

## A29. SVG icons — inline + стандартні розміри

Усі inline (не icon-font): `stroke="currentColor"`, `fill="none"`, `stroke-width` 2/1.8/2.5, `linecap/linejoin="round"`. Розміри: chevron 12; menu/search/filter 14; theme/close 16; nav tabs 20; nav arrows 18; empty state 34.

> **Поправка 08.10.2026 (QR-Lens CC-3, заміряно):** іконка в flex-рядку з довгим підписом **стискається** — у плитці «ОБЛАДНАННЯ» SVG 14 px став 10,9 px, і Konst на телефоні бачив «іконка менша за сусідні». Іконці в рядку з текстом — `flex-shrink:0` завжди. Перевірка: `getBoundingClientRect().width` кожної іконки ряду однаковий.

## A30. Premium polish

1. **Scroll-fade краї chips:** `mask-image:linear-gradient(to right,transparent,#000 20px,#000 calc(100% - 20px),transparent)` + `scrollbar-width:none`.
1. **Status-tint фон:** `background:linear-gradient(180deg,var(--card),color-mix(in srgb,var(--warn) 6%,var(--card)))` (Safari ≥16.2).
1. **Micro tap:** `:active{ transform:scale(.97) }` — лише на ключових CTA.
1. **Live pulse:** `@keyframes livePulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(.75)}}` (sync/live dot).

## A32. Empty state

`.empty-state{ min-height:55dvh; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:14px }` (vertical centering на будь-якому vh) + `.empty-ico` коло 76px + текст/підказка + `.goto-btn` (accent CTA).

## A36. `[hidden]` vs явний `display` — атрибут програє класу ✅

**Симптом.** `el.hidden=true` не ховає елемент, хоча в JS усе виглядає правильно.

**Корінь (не вгадувати).** UA-стиль `[hidden]{display:none}` має специфічність (0,1,0). Якщо у автора є `.X{display:flex}` (чи grid/block) — теж (0,1,0), РІВНА → перемагає **пізніший у коді** = авторський `.X{display:flex}`. Атрибут `hidden` мовчки ігнорується.

**Рішення:** підняти специфічність приховування під клас:

```css
.X[hidden]{display:none}   /* (0,2,0) > (0,1,0) */
```

**Grep-перевірка:** для кожного `.hidden=` / `hidden=` у JS — чи цільовий клас має явний `display`? Якщо так → потрібен `.X[hidden]{display:none}`.

**Прецедент:** Drive Lens Batch 15 — `filter-row{display:flex}` не давав `setTab` сховати панель на Паливі/Місяці (намір був, баг тихий). Споріднено з **A8** (theme-override specificity guard) — той самий клас «рівна специфічність б’є намір».

## A37. Поділки-риски під дискретним баром (без дробових гліфів) ✅

> ℹ️ *Нумерація A37/A38 історична — фізично стоять після A47 (A48 — у томі 3 після розпилу) (внесені тим самим Batch 26, контентно належать до сімейства карток A46/A47). Лишено на місці свідомо: через позицію ніхто не посилається, тож перенос дав би нуль користі при ненульовому ризику.*

*(Борг з Drive Lens 16c — внесено Batch 26.)*

Під дискретним баром (напр. гейдж на 12 поділів) риски-орієнтири ставити **дзеркаленням структури грида окремим рядком**: той самий грид/флекс, що й комірки, але вміст — риска в центрі щілини між групами через `transform:translateX(calc(50% + Npx))` (N = піврозміру gap). **Центральна риска вища** (`½`-позначка), бічні нижчі.

**Анти:** ставити гліфи дробів (¼ ½ ¾) як текст — вони не вирівнюються до реальних меж комірок і «пливуть» при зміні ширини. Риска прибита до геометрії грида — пливти нема куди.

**Прецедент:** Drive Lens «Зараз у баку» — `.fs-scale`/`.fs-tick` (риски E—½—F).

## A38. Вирівнювання колонок у багаторядковій легенді: grid + `display:contents` ✅

*(Борг з Drive Lens 16c — внесено Batch 26.)*

Для легенди, де кожен рядок = [іконка/дот] [підпис] [значення], і треба, щоб **значення стартували з однієї вертикалі** попри різну ширину підписів — контейнер `display:grid` із фіксованими треками (`auto 1fr auto`), а кожен логічний рядок — обгортка з `display:contents` (її діти стають прямими учасниками грида й вирівнюються по треках).

**Анти:** магічні `min-width` на підписах, підібрані на око під найдовший рядок — ламаються при зміні даних/локалі.

**Прецедент:** Drive Lens Tab-3 «Розподіл пробігу» — `.pb-grid`/`.pb-li` (`display:contents`), Tab-1 split-легенда (Batch 26).

## A40. Native-контроли у флекс-рядку — інтринзік-ширина б’ється з flex ✅

**Принцип.** Коли кілька native form-контролів з нестандартною інтринзік-шириною (`input[type=date]`, `input[type=time]`, `select`, number-спінери) стоять поруч в одному flex-рядку — наївний розподіл flex дає одну з двох поломок. Не розтягувати жоден контрол ширший за його контент.

**Дві поломки (обидві device-спостережені, Drive Lens B19):**

1. **Тіснота** — рівний `flex:1` (50/50) морить контентно-довге поле (локалізована дата «6 черв. 2026 р.») → текст впирається в бордер.
1. **Float + overflow** — зробив одне поле `flex:1` (росте) → бокс ширший за контент, а native date **не ліво-вирівнює** значення у завеликому боксі → значення «плаває» (порожнеча збоку). Сусід `flex:0 0 auto` (shrink:0) при цьому жорсткий і **виштовхує рядок за контейнер** → горизонтальний overflow (виміряно +20px проти еталонного правого бордера).

**Корінь (два факти):**

- **CSSWG #6347 асиметрія:** `input[type=date]` **може** стискатись нижче контенту у flex; `input[type=time]`/text — **ні** (не нижче content min-width). Тому flex поводиться нерівно по рядку.
- **Native date не ліво-вирівнює** значення, коли бокс ширший за контент → «float».

**Рішення (device-валідовано, 3 раунди): обидва поля по контенту, ліво-пак, довге — зі `shrink:1` як анти-overflow guard.** Скоуп через `:has()`, щоб інші рядки (text+text) лишались 50/50.

```css
/* рядок з native date+time: обидва по контенту, ліво-пак */
.fld-row .fld:has(input[type=time]){flex:0 0 auto}                          /* короткий (час): фікс по контенту */
.fld-row:has(input[type=time]) .fld:has(input[type=date]){flex:0 1 auto}    /* довгий (дата): по контенту, shrink:1 = анти-overflow */
.fld-row:has(input[type=time]) .fld:has(input[type=date]) .inp{width:auto;max-width:100%}  /* native date: контентна ширина, НЕ 100% */
```

**Ключові важелі:**

- `width:auto` на native-інпуті → контентна ширина (НЕ `100%`, бо `100%` у широкому боксі = float).
- Довге поле `flex:0 1 auto` (shrink дозволено) → якщо сума контенту колись перевищить контейнер, воно **стискається**, а не вилазить.
- Коротке поле `flex:0 0 auto` → притиснуте по контенту.
- `:has()`-скоуп: специфічність `.fld-row:has(input[type=time]) .fld:has(input[type=date])` = (0,4,2) > бази `.fld-row .fld` (0,2,0) — виграє без `!important` (A8-aware). iOS Safari 15.4+ (XS iOS18 / 15Pro iOS26 — ОК).

**Анти-патерни (що провалилось):**

- ❌ 50/50 (`flex:1` обом) → довге поле тісне.
- ❌ довге `flex:1` + коротке `flex:0 0 auto` → довге плаває + коротке жорстке → +20px overflow.
- ❌ «one число на обидва поля» — ігнорує асиметрію date↔time.

**Узагальнення (на майбутнє, інші проєкти):** діє для **будь-якої** суміші інтринзік-контролів у flex-рядку. Правило: **не розтягувати native-контрол за контент; найдовший — зі `shrink:1`; пакувати вліво.** Сумнів → **два рядки** (нуль горизонтального натягу) — куленепробивний резерв.

**Діагностика — міряти, не гадати (споріднено wsd 14.7):** «випирає/плаває» = піксельний факт. Інструмент: PIL-семпл країв проти **еталонного full-width поля** (де закінчується правий бордер), або пунктирна напрямна в compare-прев’ю. Для самого **вибору layout** → comparison preview з **реальними native-інпутами** + обидві теми (wsd 2.4); мок-поля не відтворять native float/overflow.

**Прецедент:** Drive Lens B19 — рядок Дата+Час у шітах «Заправка»/«Новий запис». batch18 50/50 = тісно; batch19 (date flex:1) = float +20px overflow; **batch19_1 Variant A** = зійшлось чисто, обидві теми, обидва шіти.

**Поправка 15.10.2026:** коли поле дати чи часу має виглядати нашою кнопкою (а не системним полем), ширину й вертикаль знімає разом **A113** «своя кнопка + невидиме поле».

-----

## A41. Native picker (date/time) у standalone-PWA — color-scheme заморожений ✅

**Симптом.** `input[type=date]`/`[type=time]` picker (інлайн-календар, спінер) рендериться **сірим/темним** і **не міняє тему**, навіть коли:

- перемикаєш тему всередині застосунку (`data-theme`/`color-scheme`), **і**
- перемикаєш **системну** тему iOS (Налаштування → Екран).

**При цьому власна UI застосунку темиться коректно.** Тобто проблема **тільки** в native-пікері.

**Корінь.** У **standalone-PWA** (display-mode:standalone) native picker читає `color-scheme` **на момент запуску PWA** і **заморожує** його. Живі зміни (ні CSS, ні системні) на picker не діють до **повного перезапуску** застосунку (kill + open). Задокументований баг iOS PWA (Apple Forums; «fixed in iOS 18» стосувалось `prefers-color-scheme` сторінки, але picker-оверлей лишається залежним від launch-time схеми).

**Що це НЕ.** Це **не** баг нашого CSS. Правильна прив’язка `color-scheme` до `data-theme` (`:root`→light, `[data-theme="dark"]`→dark, media-fallback) **коректна** і працює у звичайному **Safari** та після рестарту PWA. Лишати її — не шкодить.

**Що робити:**

- **Прийняти** як стелю платформи (picker видно лише на мить вибору) — дефолт.
- Якщо тема пікера критична → **власний date-picker компонент** (наш themed-календар темиться нормально), не native. Окремий build.
- Не патчити `color-scheme` наосліп удруге — CSS цього не лікує.

**Діагностика (ізолює причину, ~10 сек):** (1) системна тема iOS? (2) той самий файл у Safari (не PWA) → picker світлий? Якщо світлий у Safari + темний у PWA = саме цей PWA-баг.

> **Прецедент:** Drive Lens B19 — #2 (color-scheme для native календаря) закрито як обмеження iOS, не наш дефект.

## A47. Стат-плитки (3 у ряд): іконка + значення + підпис ✅

Грид `repeat(3,1fr)`, кожна плитка — вертикальний стек: **іконка** (24px, по центру) / **значення** (`tabular-nums`) / **підпис** (`--text-muted`).

**Колір тинту = за змістом (A35), НЕ світлофор:** усі плитки одного семантичного блоку — один тон (паливо → синій `--info`), не «зелена/жовта/червона» розкладка. Об’єм — через A45 (градієнт + inset-грані, спліт по темах).

**Значення** підкручене до тинту: `color-mix(in srgb, var(--info) 60%, var(--text-primary))` на світлій, `80%` на темній (темна потребує більше тинту, щоб синій читався).

**Прецедент:** Drive Lens Tab-3 «Гроші» (Batch 26).

## A49. Чіп-плашка частки + підсилення числа (число сильніше, одиниця тихіше) ✅

*(Нугет Drive Lens Batch 27 — Tab-3 «Розподіл» чіп B, device-валідовано обидві теми.)*

**Чіп-плашка %/частки** — відсоток/частку класти у мінімальну плашку (не голий текст у рядку): плашка дає поверхню, що тримає число окремо від сусідів навіть при однаковому кольорі/вазі.

```css
.pb-chip{display:inline-flex;align-items:center;justify-content:center;
  min-width:46px;padding:3px 9px;border-radius:9px;
  font-variant-numeric:tabular-nums;font-weight:700;color:var(--text-secondary);
  background:var(--surface-2);border:1px solid var(--border-subtle);
  box-shadow:0 1px 2px rgba(20,30,25,.08)}
[data-theme="dark"] .pb-chip{background:var(--surface-3);border-color:var(--border-default);box-shadow:none}
```

- `min-width` — однакова ширина плашок → числа вирівнюються в колонку (з `tabular-nums`).
- Темна: плашка на `--surface-3` (світліша за фон), тінь геть (A45 — об’єм тоном, не тінню).

**Підсилення числа в рядку-описі** — у щільному рядку «318 км · ≈ 20.5 л · 1 112 ₴» носій даних = число, одиниця = тихий підпис. Обгорнути число в `.n`, підняти, одиницю лишити muted:

```css
.pb-sub{font-size:12px;color:var(--text-muted)}      /* одиниці км/л/₴ — тихо */
.pb-sub .n{color:var(--text-secondary);font-weight:700}  /* число — носій даних */
```

**⚠ Ієрархія-застереження (3 яруси, не 2).** Якщо в тому ж компоненті є **підпис-слово** (категорія: Робота/Вайб), він НЕ може бути на тому ж ярусі, що й підсилене число — обидва `secondary/700` зіллються (саме цей дефект ловиться оком). Тримати три яруси: **підпис-слово → primary**, **число-дані → secondary**, **одиниця → muted**. Підпис тоді ще й римується з геро-значенням блока спільним primary. Плашка-чіп окремо: її поверхня (bg/border) відділяє навіть при рівному кольорі з числами. Споріднено з A46 («не три білих»: сірі заголовки колонок, щоб не конкурували з даними).

**Reuse:** будь-який блок-розклад «категорія — частка — деталь» (split-легенди, бюджет-рядки, частки палива/витрат).

## A52. Toggle-switch (`.sw`) — нативний checkbox під стильованим треком ✅

**Що це:** iOS-style перемикач увімк/вимк у шітах налаштувань (Drive Lens: Нагадування, Автозбереження). Назва компонента — `.sw`. Коли треба тогл — кажемо «`.sw`-тогл», без двозначності.

**Чому саме так:** `<label>` обгортає **прихований нативний** `<input type="checkbox">` (зберігає a11y/focus/VoiceOver + рідну поведінку стану) поверх стильованого треку `.sw-tr`. Стан несе `:checked`, без JS для самого тогла.

**Розмітка:**

```html
<label class="sw"><input type="checkbox" id="set-rem"><span class="sw-tr"></span></label>
```

**CSS:**

```css
.sw{position:relative;width:46px;height:28px;flex-shrink:0;cursor:pointer}
.sw input{position:absolute;opacity:0;width:100%;height:100%;margin:0;cursor:pointer}
.sw-tr{position:absolute;inset:0;background:var(--surface-4);border-radius:14px;transition:background .18s}
.sw-tr::after{content:"";position:absolute;top:3px;left:3px;width:22px;height:22px;background:#fff;border-radius:50%;transition:transform .18s;box-shadow:0 1px 3px rgba(0,0,0,.25)}
.sw input:checked + .sw-tr{background:var(--accent)}
.sw input:checked + .sw-tr::after{transform:translateX(18px)}
```

**Геометрія (щоб не вгадувати):** трек 46×28, радіус 14 (повна капсула); палець 22×22, відступ 3px; хід = 46−22−2×3 = **18px** → `translateX(18px)`. Змінюєш ширину/палець — перерахуй хід, інакше не дотисне до краю.

**Кольори/теми:** OFF-трек `--surface-4` (нейтраль, червоного в Drive Lens нема); ON-трек `--accent`; палець `#fff` в обох темах (білий читається і на світлій, і на темній — перцептивно).

**Стан:** boolean пишеться через `input.checked` у JS (`SETTINGS.x=e.target.checked; saveSettings()`), не через клас — тогл є джерелом правди.

**Анти:** стилізувати div без нативного checkbox (втрата a11y); забути перерахувати хід пальця при зміні розмірів.
**Зв’язок:** мова контролів шіту (select/input на `--surface`), але окремий тип — не уніфікувати з select-пілюлями (вибір зі списку ≠ бінарний перемикач). *Drive Lens Batch 31, шіт Налаштування.*

## A53. Кастом тап-селект `.pk` — заміна нативного `<select>` ✅

**Що це:** керований дропдаун замість `<select>` (на iOS native select дає jank-«барабан» + замерзлий `color-scheme` у standalone-PWA, див. A41). Один фабричний `makePicker(cfg)` живить усі екземпляри. Реюз у Drive Lens: **АЗС** (з «Інша…»), **Тип палива**, **Одиниці**, **Валюта** (Налаштування).

**Розмітка:**

```html
<div class="pk" id="f-type-pk">
  <button class="pk-btn" id="f-type-btn" type="button">
    <span id="f-type-cur">Бензин A-95</span>
    <svg class="pk-chev" ...><path d="M6 9l6 6 6-6"/></svg>
  </button>
  <div class="pk-list" id="f-type-list" hidden></div>   <!-- .pk-opt будуються JS -->
</div>
```

**CSS (ядро + дві варіації):**

```css
.pk{position:relative}
.pk-btn{display:flex;align-items:center;justify-content:space-between;width:100%;text-align:left;gap:8px;cursor:pointer;font-size:16px}
.pk-btn .pk-chev{width:14px;height:14px;color:var(--text-muted);transition:transform .15s}
.pk.open .pk-chev{transform:rotate(180deg)}
.pk-list{margin-top:6px;background:var(--surface-2);border:1px solid var(--border-default);border-radius:var(--rs);max-height:232px;overflow-y:auto;-webkit-overflow-scrolling:touch}
.pk-opt{display:block;width:100%;text-align:left;padding:12px 13px;background:transparent;border:none;border-bottom:1px solid var(--border-subtle);color:var(--text-primary);font-size:15px;font-weight:600;cursor:pointer}
.pk-opt:last-child{border-bottom:none}
.pk-opt:active{background:var(--surface-3)}
.pk-opt.sel{color:var(--accent-text)}
.pk-opt.other{color:var(--text-secondary);font-style:italic}
/* компактна пілюля в рядку Налаштувань + float-right дропдаун */
.set-pk .pk-btn{width:auto;gap:6px;padding:8px 12px;background:var(--surface-3);border:1px solid var(--border-subtle);border-radius:var(--rs);font-size:14px;font-weight:700;color:var(--text-primary)}
.set-pk .pk-list{position:absolute;right:0;top:calc(100% + 6px);min-width:168px;z-index:5;box-shadow:var(--sh1)}
.set-pk.pk-up .pk-list{top:auto;bottom:calc(100% + 6px)}  /* flip-up коли знизу мало місця (останній рядок шіта) */
```

**Фабрика:**

```js
function makePicker(cfg){ // {root,btn,cur,list,options,allowOther,otherInput,flip,onChange}
  const root=$(cfg.root),btn=$(cfg.btn),cur=$(cfg.cur),list=$(cfg.list);
  const norm=o=>typeof o==='string'?{v:o,l:o}:o;
  function build(){list.innerHTML=cfg.options.map(o=>{const x=norm(o);return `<button type="button" class="pk-opt" data-val="${esc(x.v)}">${esc(x.l)}</button>`;}).join('')
    +(cfg.allowOther?`<button type="button" class="pk-opt other" data-val="__other">Інша…</button>`:'');}
  function mark(val){list.querySelectorAll('.pk-opt').forEach(o=>o.classList.toggle('sel',o.dataset.val===val));}
  function set(val,label){btn.dataset.val=val;cur.textContent=label;mark(val);}
  function open(o){root.classList.toggle('open',o);list.hidden=!o;if(cfg.flip)root.classList.toggle('pk-up',o);}
  build();
  btn.addEventListener('click',()=>open(list.hidden));
  list.addEventListener('click',e=>{const opt=e.target.closest('.pk-opt');if(!opt)return;const val=opt.dataset.val;
    if(cfg.allowOther&&val==='__other'){set('__other','Інша…');open(false);const ot=$(cfg.otherInput);ot.style.display='block';ot.focus();} // focus синхронно в gesture → клавіатура без блимання
    else{set(val,opt.textContent);open(false);if(cfg.otherInput)$(cfg.otherInput).style.display='none';}
    if(cfg.onChange)cfg.onChange(btn.dataset.val);});
  // A21: один document-listener на root-id (шіт перебудовується genSheet'ом → інакше стек listeners); re-resolve по id
  if(!makePicker._docBound)makePicker._docBound={};
  if(!makePicker._docBound[cfg.root]){makePicker._docBound[cfg.root]=true;
    document.addEventListener('click',e=>{const L=$(cfg.list),R=document.getElementById(cfg.root);if(L&&!L.hidden&&!(e.target.closest&&e.target.closest('#'+cfg.root))){L.hidden=true;if(R)R.classList.remove('open');}});}
  return {set,open,build,get:()=>btn.dataset.val};
}
```

**Ключові деталі:**

- **«Інша…» + сінхронний focus.** Вибір `__other` → показати текст-інпут і `.focus()` **синхронно в gesture** — інакше iOS не підніме клавіатуру (правило B3; «F12» — старий номер, у каноні його нема).
- **Document-listener один на root-id (A21).** Шіт Налаштувань `genSheet`’иться щоразу → прямий listener стекувався б; тому прапор `_docBound[root]` + re-resolve вузла по id.
- **Float-right + flip-up.** У рядку Налаштувань дропдаун якориться `right:0`; для останніх рядків (Валюта) — `pk-up` відкриває вгору, щоб не вилазив за шіт.
- **Співжиття зі swipe-close шіта.** `.pk-list` має бути в `ig`-наборі touchstart-guard (поряд з `.fg-grid`/`.cal-grid`) — інакше скрол списку конфліктує зі свайпом-закриттям (A19).

**Анти:** нативний `<select>` у PWA (jank + замерзлий color-scheme A41); прямий document-listener на екземпляр, що перебудовується (стек). **Зв’язок:** A41 (native picker замерзлий), A21 (listener once-for-life), B3 (форми/focus), A19 (`ig`-guard свайпу). *Drive Lens Batch 9.1 / 32 (settings-варіант).*

**Прецедент:** звірка кукбуку `FAB-1` Н3 · Н4 · С12 (AE S153, коміт `ace7383`, 18.11.2026) — правки посилань класу 0 (VisualViewport → том 4 B2); механіка — Drive Lens.

## A59. Мікро-компоненти: toast / sync-pill / sparkline / confirmAction ✅

### toast → `A142`

Тост — у **`A142`**: каркас, знак, відлік, рух, «Повернути» (зібрано 27.12.2026 зі слів Konst: «об'єднати в один рецепт тостів»). Найпростіший варіант звідси (плашка з текстом, 1,9 с; живе в Drive Lens) — там-таки, A142.1.

### sync-pill — ідіома «тихо на успіху, гучно на проблемі»

```css
.sync-pill{…;max-width:0;overflow:hidden;transition:background .12s,border-color .12s,color .12s}
.sync-pill[data-state="synced"]{max-width:34px;padding:5px;color:var(--text-muted)}  /* лише дот */
.sync-pill[data-state="syncing"]{max-width:200px;color:var(--accent);border-color:var(--border-subtle)}
.sync-pill[data-state="pending"]{max-width:200px;color:var(--warn);border-color:var(--warn)}
.sync-pill[data-state="offline"]{max-width:200px;color:var(--crit);border-color:var(--crit);background:color-mix(in srgb,var(--crit) 8%,transparent)}
.sync-pill:not([data-state="synced"]) .sp-text{display:inline}
```

Ширина анімується `0→34`(дот)`→200`(дот+текст). Успіх — мінімальний слід; проблема — розкривається з кольором стану (A35: warn/crit). `setSync(state,extra)` пише `data-state` + `aria-label`. livePulse (A57/A30) на syncing-доті.

### sparkline (inline-SVG примітив)

```js
function sparkline(vals){ /* 88×30, нормалізація min/max */
  …return `<svg class="spark" viewBox="0 0 88 30" fill="none"><path d="…" stroke="var(--info)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle … r="2.6" fill="var(--info)"/></svg>`;}
```

Колір токеном (`--info`); остання точка = крапка-маркер. У Drive Lens **RESERVED** (відкладений Tab-1 hero) — дозволений «примітив під рішення» (wsd 3.9), не видаляти без рішення.

### confirmAction (деструктив-підтвердження, реюз)

```js
function confirmAction(title,desc,onOk){
  $('cf-title').textContent=title;$('cf-desc').textContent=desc||'';
  const ok=$('cf-ok'),fresh=ok.cloneNode(true);ok.parentNode.replaceChild(fresh,ok); // скинути попередній handler
  fresh.addEventListener('click',()=>{closeSheet('sh-confirm');onOk();});
  openSheet('sh-confirm');
}
```

**Межа (A108, 10.10.2026):** підтвердження з рядка **всередині шіта** — на місці (контрол стає «↩ | Прибрати»), не другим шітом іншої висоти; `confirmAction` — для дії з екрана без шіта. Один шіт `sh-confirm` під будь-яке видалення (запис/заправка). **cloneNode-reset:** кнопка постійна в DOM, `onOk` щоразу інший → клонувати вузол, щоб скинути попередній listener. Це не guard (A21), а свідомий **reset one-shot handler** на постійній кнопці.

**Анти:** sync гучний на synced (шум); прямий `addEventListener` на постійну confirm-кнопку без reset (стек old-handlers). **Зв’язок:** A142 (тост), A57 (тривалості), A30 (livePulse), A35 (кольори станів), A21 (listener-стек — confirmAction вирішує reset’ом), wsd 3.9 (sparkline як дозволений RESERVED). *Drive Lens: toast/sync Batch 13–16; confirmAction Batch 10; sparkline RESERVED 16a. Зведено аудитом Round 2.*

## A64. Баланс контрол-ряду між хедером і списком — подвійний зазор ✅

**Симптом.** Контрол-ряд (пошук+фільтр) між хедером/банером і списком відчувається зміщеним угору — під ним більше повітря, ніж над.

**Корінь.** `padding-bottom` ряду **складається** з `padding-top` списку (`.ph-list`/`.eq-cards`) → зазор знизу ≈ 2× зазору згори (10+10=20 проти ~10–14).

**Рішення — симетричні ЗОВНІШНІ зазори.** Врахувати `padding-top` списку в `padding-bottom` ряду: ряд `padding: N 16px small`, де `small + список-padding-top ≈ N`. «Повітря над рядом» класти у `padding-top` ряду, а не в ad-hoc `margin-top`-милиці.

```css
/* список має padding-top:10 → ряд: 14 згори / 4 знизу = 14/14 зовні */
.filter-row{padding:14px 16px 4px}
```

**Тригер:** контрол-ряд, за яким одразу йде список зі своїм `padding-top`.
**Анти:** симетричний `padding` ряду БЕЗ урахування padding списку (= знов подвійний зазор знизу); `margin-top`-хак для «повітря згори» (дає 18/14 дисбаланс).

**Зв’язок:** A15 (nav padding 3-state), A61 (chrome-стек). *Прецедент: QR Lens Фаза 1 (Batch 25.2) — filter-row Tab2/Tab4: 10/10+10 → 14/4(+10)=14/14, прибрано no-banner `margin-top:4`.*

# Частина B — Продукт-специфічне 🆕🔒

> **НЕ універсальне.** Прив’язане до контексту конкретного продукту; частина — forward-специфікації (валідація на пристрої pending). Не переносити в інші Lens без окремого перегляду.

## B1. Drive Lens — read-write контекст (offline / sync)

> Привід: QR Lens read-only → offline = «дивимось локальне». Drive Lens read-write → offline = «записати зараз, синкнути пізніше». Статус: специфікація concept v1.2, **імплементація/валідація pending**.

- **Service Worker + offline queue** — install: cache static; fetch: cache-first static / network-first Supabase; sync event: flush черги (Background Sync де є). Register на `load`, `?v=batchN`. Listeners `online→syncPendingQueue()`, `offline→updateSyncIndicator`.
- **IndexedDB черга** (не localStorage: 5MB+синхронний блок) — stores `snapshots_queue` / `refuels_queue` / `days_cache`; запис `{...data, id:crypto.randomUUID(), created_at, sync_status:'pending'}`.
- **Sync indicator у app-bar** (4 стани): `synced`🟢(зникає 2с) / `syncing`🟡+live-dot(A30.4) / `pending`🟠 N у черзі / `offline`🔴(+pending). Тап → деталі черги (опц.).
- **Supabase realtime** (один user, кілька пристроїв) — `channel.on('postgres_changes',{event:'*',table,filter:user_id})`. Optimistic UI: queue→UI одразу→async POST→success: sync_status synced+видалити з черги; conflict→last-write-wins + toast.

## B2. VisualViewport — клавіатура в bottom sheet 🆕

Клавіатура перекриває CTA «Зберегти». Listener `visualViewport.resize`: якщо `initialHeight-vv.height>100` → `sheetBox.style.maxHeight=calc(vv.height px - 20px)` + `paddingBottom=20px` (override env — клавіатура замість home indicator). **Реєструвати лише при відкритті sheet з формою** (resize спрацьовує і на Safari toolbar).

## B2.1. Шіт, відкритий з поля пошуку, — клавіатура ховається ДО шіта ✅

**Коли буває.** На екрані поле пошуку й поруч кнопка, що відкриває шіт («Фільтри», вибір людини, меню). Людина почала друкувати, передумала, тапнула кнопку — шіт виїхав, а **клавіатура лишилась над ним**. Закрити її можна лише тапом у шіт (QR Lens, iPhone, Konst 13.10.2026). Те саме з будь-яким шітом, відкритим, поки поле у фокусі.

**Корінь.** Шіт — це не новий екран, а шар на тій самій сторінці: фокус лишається в полі під ним, і iOS тримає клавіатуру. Нативний модальний екран сам знімає фокус; веб — ні.

**Ліки (одне місце — функція відкриття шіта, для ВСІХ шітів):**
```js
const SHEET_KB_WAIT=300;
function openSheet(id,closeFn){
  const ae=document.activeElement;
  if(ae&&/^(INPUT|TEXTAREA)$/.test(ae.tagName)){
    const vv=window.visualViewport,kb=vv&&vv.height<window.innerHeight-120;ae.blur();          // 1) фокус геть ДО шіта
    if(kb){let done=false;const go=()=>{if(done)return;done=true;vv.removeEventListener('resize',go);openSheetNow(id,closeFn);};
      vv.addEventListener('resize',go);setTimeout(go,SHEET_KB_WAIT);return;}                   // 2) клавіатура ховається не миттєво — шіт після неї
  }
  openSheetNow(id,closeFn);
}
```
Чому чекати: ховання клавіатури — своя анімація; шіт, що виїжджає одночасно, б'ється з нею (стрибок висоти). `visualViewport.resize` — момент, коли клавіатура пішла; 300 мс — запасний вихід, якщо подія не прийшла.

**Анти:** знімати фокус лише в обробнику однієї кнопки (наступний шіт повторить ваду) · відкривати шіт тим самим кадром, що `blur()` · автофокус поля всередині шіта до кінця його анімації.

**Перевірка:** тест у браузері — фокус у полі → тап кнопки → `document.activeElement` ≠ поле, шіт відкрито; мутація без `blur()` → ✗ (`QR-Lens:tools/qr_sr_sheet_test.mjs`). Клавіатури в headless нема — гілку «чекати» перевіряє лише телефон.

*Вирок пристрою:* Konst 13.10.2026, iPhone — «клавіатура тепер працює коректно». *Джерела:* Ionic forum (фокус геть до модалки), Titanium TIMOB-6060 (iOS-модалка тримає клавіатуру), DEV — standalone PWA і клавіатура (13.10.2026). *Провенанс:* QR Lens CC-11 — `QR-Lens:tools/QR_Lens_template_v2.html` `openSheet`. Межа з B2: B2 — клавіатура для поля **всередині** шіта; B2.1 — поле **під** шітом.

## B2.2. Fixed-панель з полем пошуку — НЕ тримати за `visualViewport.offsetTop` ✅ машина · ⏸ пристрій

**Коли буває.** Панель пошуку (`position: fixed` під шапкою) з полем; людина друкує й гортає список під панеллю — панель «в конвульсіях»: їде з прокруткою вгору під шапку, з'являється внизу, повзе й ривком повертається (EquipLens S52, XS, 01.12.2026).

**Корінь.** Зсув `translate` за `visualViewport.offsetTop` у `requestAnimationFrame` («тримати панель видимого вікна»). Під час прокрутки iOS сам тримає `fixed`-шари на місці, а `offsetTop` міняється разом із прокруткою — зсув додає її вдруге, із запізненням на кадр, і скидається, коли прокрутка стихає. Доказ — сусід: шапка (`fixed`, без зсуву) на тому ж записі стоїть.

**Ліки:** панель — `fixed`, як шапка, без зсуву; від клавіатури — лише висота: `max-height` за `visualViewport.height` у події `resize` (не `scroll`).

**Анти:** обхід iOS 26 «`transform` за `visualViewport`» ([форум Apple 800125](https://developer.apple.com/forums/thread/800125), 01.12.2026) — для елементів, що з'їхали ПІСЛЯ клавіатури, не для прокрутки; брати лише заміром на пристрої, і тоді — не в `scroll`.

**Перевірка:** машина — підмінити `visualViewport.offsetTop` (120) і кинути подію `scroll` → панель стоїть під шапкою ±0,5 px (`EquipLens:lens/shots/DES-1_head/k10_head.js`, зуб `--inject-k10vv`); пристрій — запис екрана → `tools/claude-code/device_frames.py jitter --anchor <шапка>` (розвороти < 2).

*Вирок пристрою:* запис XS 01.12.2026 до ліків — поле 130 → 25 → 440 → 310 → 130 CSS px, 33 розвороти за 11 с; після — 0 розворотів, розмах 1,7 CSS px (запис 4,9 с, XS) ✅ (Konst 01.12).

**Панель ЗНИЗУ (над острівцем / клавіатурою) — навпаки, зсув рахувати** ✅ машина · ⏸ пристрій (EquipLens S56, записи iPhone 02.12.2026): поле внизу лежить під майбутньою клавіатурою → iOS на фокусі зсуває ВСЕ видиме вікно (`offsetTop` = висота клавіатури, `fixed`-шапка зникає, острівець сідає на клавіатуру); низ панелі `innerHeight − visualViewport.height` без зсуву ставить її на висоту клавіатури вище за екран («космос»). Ліки — «спершу місце, тоді фокус»: `touchstart` у неактивному полі — `preventDefault` (DOM не чіпати — форум Apple 802900), на `touchend` панель стає над **передбаченою** клавіатурою (висота з минулого разу) і тим самим жестом `focus()` (клавіатура — лише з жесту, WebKit 195884); страховка — низ = `offsetTop + height` лише в `resize`. Переїзд панелі на `pointerdown` (FLIP) — анти: палець відпускається над іншим елементом, `click` «повз» закриває панель. Суддя мусить моделювати зсув (`offsetTop` = клавіатура) і палець ≥ 150 мс (миттєвий `tap` FLIP ховає ваду) — `EquipLens:lens/shots/DES-1_head/pn_head.js`, зуб `--inject-pn`. Світ: пошук знизу «піднімається над клавіатурою» — WWDC25 284 (02.12.2026).

## B2.3. Клавіатура поля у fixed-панелі — ховати за ЖЕСТОМ пальця, не за подією `scroll` ✅ машина · ⏸ пристрій

**Коли буває.** Панель пошуку `fixed` з полем, правило «прокрутка ховає клавіатуру» на `window` `scroll`; дотик у поле — клавіатура «пробивається й тремтить»: ряди клавіш то з'являються, то зникають, аксесуар «Готово» стоїть, список під панеллю зсувається сам. **Інколи** — бо iOS гортає сторінку не щоразу.

**Корінь.** Ставлячи фокус, WebKit сам гортає сторінку, щоб показати поле (чекає програмну клавіатуру — WebKit PR 78083, 02.11.2026) → подія `scroll` → `blur` → клавіатура падає → знову. Що подія летить і для поля у `fixed`-панелі — запис пристрою (EquipLens S54), не джерело.

**Ліки:** ховати клавіатуру за жестом пальця поза панеллю (`pointerdown` / `touchmove`, що почався поза полем) — як UIKit `keyboardDismissMode` `onDrag`; подію `scroll` для цього не слухати. Прапорець «з'їсти наступний click» скидати на кожному `pointerdown` (жест прокрутки `click` не дає — інакше прапорець з'їдає наступний дотик).

**Світ (01.12.2026):** та сама петля фокус / `blur` — у react-native-web `on-drag` (blur на кожну прокрутку) і в репо, що лікували її жестом (mavis-ui PR 67, nfnn 395) — без пристрою. Беремо: жест. Не беремо: «ігнорувати `scroll` N мс після фокусу» — вгадане вікно, ламається на повільному телефоні.

**Перевірка:** машина — фокус у полі, прокрутка скриптом (`scrollBy`, як iOS) → фокус лишається; `pointerdown` поза панеллю → фокус знято (`EquipLens:lens/shots/DES-1_head/k10_head.js`, зуб `--inject-k14a`); пристрій — запис екрана → `tools/claude-code/device_frames.py sheet`: ряди клавіш не блимають.

*Вирок пристрою:* запис XS 01.12.2026 до ліків — ряди клавіш є на 3302, 4168, 4652 мс, нема на 3385, 4185, 4702 мс за 5 с; після — чекає запису.

## B3. Input attributes — форми 🔧+🆕

Базово (QR Lens, search): `type="search" autocomplete="off"`. Drive Lens числові форми:

|Поле    |Attributes (ключове)                                                               |
|--------|-----------------------------------------------------------------------------------|
|Одометр |`inputmode="decimal" pattern="[0-9]*\.?[0-9]*" enterkeyhint="next"`                |
|Запас км|`inputmode="numeric" pattern="[0-9]*"`                                             |
|Літри   |`inputmode="decimal" enterkeyhint="done"`                                          |
|Email   |`type="email" inputmode="email" autocomplete="email"`                              |
|OTP     |`inputmode="numeric" pattern="[0-9]{6}" autocomplete="one-time-code" maxlength="6"`|

`inputmode="decimal"` = numeric з крапкою; `pattern` = fallback старих iOS; `autocomplete="one-time-code"` = OTP з SMS.

**Focus-стан (Drive Lens, родоначальник).** Поле при фокусі піднімається — рамка-акцент + трохи світліший фон; пошук НАВМИСНО без рінга (втоплене well A51 уже несе афорданс «чіпай»):

```css
.inp:focus{outline:none;border-color:var(--border-accent);background:var(--surface-2)}
.sr-inp{outline:none}   /* пошук без focus-рінга — навмисно (well A51) */
```

**B3.1. `type="search"` малює власний нативний `::-webkit-search-cancel-button`** — видимий хрест у Chrome на ПК (на iOS Safari майже невидимий, тому легко прогледіти). При власній clear-кнопці виходить **два хрести**. Завжди глушити нативний, інакше дубль:

```css
.sr-inp::-webkit-search-cancel-button{display:none;-webkit-appearance:none}
```

Джерело: Drive Lens `.sr-inp` (родоначальник). Двічі вкусило при перенесенні clear-× у QR (batch23.1) і KPI (batch14.2) — обидва мали `type="search"` без глушіння. Глушити в тій же сесії, що й додаєш свій clear-×.

**B3.2. Поле пошуку з фільтрами — фундамент** ✅ (QR Lens CC-14, прод rev 17–18, телефон Konst 16.10.2026: «набагато краще»; перша версія — QR Admin, шіт «Кандидати», 10.10.2026). Нове поле пошуку в продукті береться звідси цілком, не вигадується.

1. **Будова — одне поле:** іконка · поле · слот справа (44 px тап, A73). Поле — заглиблене (well), кнопка в ньому — піднята (lift, A65). «Фільтри» — **пігулка з підписом** (іконка 11 px + «Фільтри» 12/600); гола іконка в полі губиться (Konst 10.10).
2. **Морф на одному місці** (Konst 12.10): спокій — «Фільтри» · тап у поле — слот порожній · є текст — ✕ (і коли поле без фокусу: ✕ і фільтр разом не показуються — «вони заміняють одне одного», Konst 16.10; iOS `UISearchBar` так само ховає праву кнопку, щойно є текст). Стан рахує одна функція з поля (значення + фокус) — кличуть події поля **і** загальний `render()`, бо застосунок чистить поле з коду без події `input`. Сховане — `inert` + `opacity:0`, не `hidden` (інакше руху не видно).
3. **✕ не забирає фокус:** `pointerdown → preventDefault` на ✕ — клавіатура не блимає; тику (`.hx`, A105) на ✕ поля **нема** (свіч забрав би фокус — ризик Konst 16.10).
4. **Обраний фільтр — без заливки акцентом** (Konst 15.10: «не люблю заливку»), по темах окремо (дизайн-системи задають обраний стан на тему): світла — тон + кільце, як обраний чіп шіта (`#dcefed` · кільце `#33ccbd` 1,25 px · текст `#0e2f2c`); темна — тіло спокою + кільце `#8ae5dc` 1,5 px, іконка акцентом, текст звичайний. Спокій у світлій — тихо (тіло між карткою й полем, кант 0,5 px), щоб не перекрикував картки.
5. **Прес — уся кнопка** (`.93`, A67), не лише підкладка: інакше іконка «торкається краю» (телефон Konst 15.10).
6. **Тап по всій висоті поля:** `input{padding-block:9px;align-self:stretch}`, у поля `padding-block:0`; шрифт поля ≥ 16 px (iOS не збільшує сторінку). Нативний хрест `type=search` — заглушити (B3.1).
7. **Лічильник — живий, без окремої смуги:** під фільтром число каже, скільки знайдено «з» скількох — у рядку статусу над полем (числа акцентом, крапки статусів — по знайденому) або в підказці поля («Адреса · 12 з 149 аптек»; повну фразу міряти на 375 px — вона мусить влазити). Рядок, що змінюється, — `aria-live="polite"` (+ `aria-atomic`); у поля — `aria-label` (підказка — не підпис).
8. **Пошук кирилицею по латиниці** (назви брендів латиницею): запит кирилицею → регулярний вираз за постановою КМУ №55 (г→h, х→kh, и→y, ц→ts, ь — без знака) + прочитання брендів (г→g, к→c, кс→x, ф→ph) + подвоєні приголосні (Dettol). «нурофен» → Nurofen, «гавіскон» → Gaviscon, «солом'я» → Solomia. **Апостроф** — чотири різні знаки (`' ’ ʼ` і `` ` ``): з обох боків порівняння `s.normalize('NFC').toLocaleLowerCase('uk').replace(/[’ʼ`']/g,'')`; чим показувати й чи є знак у шрифті — лоток «Доставка вебшрифта».
9. **Хрест шіта** поруч у тій самій мові: піднятий 32 px (тап 44 через `::after{inset:-6px}`), кант 0,5 px + тінь, прес `.86`, тик (`.hx`, A105) — Konst 16.10: «відчув тик — нехай лишається». Оберт хреста разом із закриттям шіта — **ні**: шіт забирає хрест раніше, ніж око побачить.

```css
.mf{position:relative;flex:none;width:44px;height:44px;margin:-2px -10px -2px -4px;transition:width 300ms cubic-bezier(.34,1.3,.64,1)}
.mf[data-st=idle]{width:var(--mf-w,88px)}                 /* ширина пігулки — справжня, з offsetWidth */
.mf>button{position:absolute;top:0;right:0;height:44px;display:flex;align-items:center;justify-content:center;border:none;background:none;padding:0;transition:opacity 160ms,transform 300ms cubic-bezier(.34,1.5,.64,1)}
.mf>button::before{content:"";position:absolute}
.mf>button>svg,.mf>button>.lb{position:relative}          /* НЕ >*: тик .hx лишається absolute (A105) */
.mf>.mf-f{width:max-content;padding:0 16px 0 11px;gap:4px;font-size:12px;font-weight:600}   /* .mf> — інакше padding:0 вище перебиває */
.mf-f::before{inset:7px 6px 7px 4px;border-radius:999px;background:var(--mf-bg);box-shadow:var(--mf-sh)}
.mf-f.on::before{background:var(--mf-on-bg);box-shadow:var(--mf-on-ring),var(--mf-on-sh)}
.mf-f.pressing{transform:scale(.93)}
.mf>button.off{opacity:0;pointer-events:none}.mf-f.off{transform:scale(.5)}.mf-x.off{transform:scale(.5) rotate(-90deg)}
```
```js
function srchSt(){ /* для кожного поля */ const st=inp.value?'typing':document.activeElement===inp?'focus':'idle';
  slot.dataset.st=st; f.classList.toggle('off',st!=='idle'); x.classList.toggle('off',st!=='typing'); f.inert=st!=='idle'; x.inert=st!=='typing';
  if(st==='idle'&&f.offsetWidth) slot.style.setProperty('--mf-w',f.offsetWidth+'px'); }
// + inp: focus/blur → srchSt; render(){…; srchSt()}; x: pointerdown → preventDefault
```
**Межа — пристрій** (Konst 16.10: «що підходить для телефона, може не підходити для комп'ютера»): рецепт виріс на телефоні (PWA, палець). Для продукту під ПК (AE-Simulator — ПК 1920 px) брати **зміст** (одне поле, стан фільтра на кнопці, живий лічильник, кирилиця, без заливки), а **механіку перевірити**: курсор (hover-стан кнопки), Escape чистить поле / закриває шіт (так у Firefox, Chromium, LibreOffice — KDE usability, Shotwell #2562), ✕ — зайва зупинка Tab, але потрібна мишці (Directory Opus), фільтри на широкому екрані можуть стояти поруч з полем, а не в шіті; тик `.hx` і тап 44 — не потрібні. Порівняльного джерела «телефон ⟂ ПК» не знайдено (16.10.2026) — вирішує пристрій користувача.
**Пастки (усі — з телефона Konst або своїх ✗):** стиль на `>*` у кнопці ставить тик `.hx` у ряд — іконка з'їжджає, лише на iPhone · прибираючи старі класи кнопки, перевір, чи їх не бере інша сторінка зі стилю сайту (у QR — звіт адмінки: `selftest` «класи звіту є в стилі сайту») · тест, що клікає фільтр із фокусом у полі, після морфу бреше — шіт відкривати з іншої кнопки.
*Зуби (QR):* `QR-Lens:tools/qr_sr_sheet_test.mjs` — морф 6 станів, тик у пігулці, рядок статусу = карткам, підказка влазить, кирилиця 9 випадків; `--inject` → ✗. *Джерела:* iOS `UISearchBar` (developer.aliyun.com), Ionic searchbar, M3 FilterChip, LogRocket / eBay Playbook / Kodeco (фільтри на мобільному), Front-End Checklist (підказка ≠ підпис), постанова КМУ №55 (kodeksy.com.ua) — 15–16.10.2026. *Провенанс:* `QR-Lens:tools/QR_Lens_template_v2.html` (`srchSt`, `.mf`, `cyrLat`, `renderCtxLayer`), бриф `QR-Lens:lens/QR_Lens_QRL11_brief.md` п.8-б, 10–13.

## B4. Numeric fuel gauge — 12 поділів 🆕 (Drive Lens)

Не `<input type="number">`, а візуальний `role="slider"` (12 ticks, кожен 3-й major), `.fg-fill` width%, tap/drag/arrow-keys, `aria-valuemin/max/now`. + опц. «Запас ходу» numeric input.

## B5. QR Lens — QR-код розмір + Tab-3 layout (Phase 3) 🆕 (QR Lens)

> Продукт-специфіка QR Lens; решта Phase 3 (active-family A66.1 · ring A70 · press A67 · banner/close-motion A57/A18.1 · row-stagger A71) — **універсальна, у Частині A**.

**QR-код width-responsive (`--qr-sz`).** Канвас QR генерується на МАКСИМУМ (290px) і масштабується **лише ВНИЗ** (down-scale чіткий, up-scale мильний):
```css
.qr-wrap canvas,.qr-wrap img{width:var(--qr-sz,260px);height:var(--qr-sz,260px)}
/* --qr-sz:clamp(200px, min(100vw*.7125, 100vh*.34), 290px) — лідер ШИРИНА */
```
**Урок (generalizable):** коли елемент масштабується per-device — (1) рендер на максимумі + scale DOWN (чіткість); (2) **обрати важіль, що реально керує перцепцією.** Тут важіль = **ШИРИНА**, не висота: 15 Pro (393pt) ширший за XS (375pt) → ті самі 260px читались дрібно на ширшому екрані. Device-pick: XS→267 / 15 Pro→280 (1:1 між собою). `#app≤430` обмежує верх.

**Tab-3 layout-fix — `space-between` на ОДНОМУ flex-дитині = no-op.** qr-area мала один child (`#qr-content`); `justify-content:space-between` з єдиним дитям нічого не розподіляє → елемент якориться ВГОРІ → на вищому 15 Pro (vh852) надлишок збирався порожнечею ВНИЗУ (між well↔чіпами). Фікс: **`center`** — ділить надлишок верх/низ симетрично. **Generalizable gotcha:** `space-between`/`space-around` з одним flex-дитям — no-op (топ-якір); для балансу надлишку при одному child → `center`. *Source: `batch41_1` qr-area / `--qr-sz` р.460. device-pick Konst (B38).*

-----

## A86. Індикатор запасу не має права показувати нуль, коли ресурс є ✅

**Тригер.** У UI з'явився бар/шкала/відсоток, що показує заповнення ресурсу
(сховище, квота, ліміт), і знаменник великий відносно типового кроку.

**Дія — два обов'язкові гарди.**

```js
/* 1 · мінімальна видима комірка */
if (used > 0 && pct < 1) pct = 1;

/* 2 · підпис називає ФАКТ, а не лише відсоток */
if (!count) { sub.textContent = 'Даних нема · сховище ' + (used/1024).toFixed(1) + ' КБ'; return; }
sub.textContent = count + ' ' + plural(count) + ' · ще ~' + left;
```

**Чому.** `Math.round(used/CAP*100)` при `CAP = 5 МБ` віддає `0%` на всьому діапазоні
до **~25 КБ**. Якщо одиниця обліку важить ~2 КБ, то дюжина реальних записів малює
**порожній бар**. Порожній бар читається не як «мало», а як «нема» або «зламано» —
і саме так читається у полі, де консолі немає й перевірити нічим.

**Одиниця підпису — та, якою оператор мислить**, не та, в якій міряє машина.
«340 КБ» не відповідає на жодне його питання; «12 візитів · ще ~2600» відповідає
на обидва — скільки зібрано і скільки ще влізе.

**Анти-приклад.** StockCheck b32.5: підпис `0% · ще ~2700 візитів` показувався
однаково і при порожньому сховищі, і при живому з десятком візитів. Формально
правдивий рядок, практично — дезінформація в обох напрямках.

**Детектор (К2).** Регекс на наявність рядка тут недостатній: дефект живе в
ПОВЕДІНЦІ, не в тексті. Функція витягується з файлу і виконується в пісочниці з
підставленими джерелами (`storeBytes`/`visitCount`), судиться те, що побачить око —
ширина заливки і текст підпису. Зразок: `StockCheck_b32_6_s20_smoke.js` §N2, де
`run(24*1024, 12).w === '1%'` падає на старій базі й проходить на новій.

-----

-----

## A89. Граматика знаків рядка керування — однакові чіпи з різними дієсловами ламають передбачуваність ✅

**Симптом.** У рядку під шапкою стоять 3–4 візуально однакові чіпи. Один відкриває
поповер, другий перемикає стан на місці, третій щось фільтрує. Оператор тапає навмання
і щоразу дізнається, що буде, **тільки після тапу**.

**Хибний лік — «їх забагато, приберемо один».** Зменшення кількості семантику не лікує,
воно її **ховає**: два контроли з різними дієсловами так само непередбачувані, як чотири.
Лікується не кількість, а **відсутність граматики**.

### Граматика знаків 🔒

| знак | обіцянка контрола |
|---|---|
| **`⌄`** | відкриє **поверхню** поверх екрана (поповер або шіт — поріг у A90) |
| **`↓ ↑`** | перемкне стан **тут же**, без поверхні |
| **`✕`** | несе **активний вибір**, який можна зняти |
| **зміна матеріалу** *(і тільки вона)* | «фільтр **активний**» |

**Другий обов'язковий елемент: вибране мусить бути видно на самому контролі.**
`Локація ⌄` → після вибору стає `Полтава ✕`. Інакше фільтр невидимий, а список **бреше**:
показує підмножину, виглядаючи як повний.

**Стрілка сорту — ОДИН елемент, що повертається** (`transform:rotate(180deg)`),
а не підміна гліфа `↓`→`↑`. Напрям читається **рухом**; підміна дає стрибок, з якого
неможливо дізнатись, що саме змінилось.

### A89-б · Активний фільтр — МАТЕРІАЛОМ, не акцентом 🔒

Заливка активного контрола акцентним кольором конкурує з уже наявними заливками екрана
(активний таб нижнього острівця, пігулка шапки). **Три однакові кольорові плями сперечаються
за увагу** — і жодна не виграє.

> ⚠ **Межа (FAB-1 K3, 18.11.2026): чинна — новіша редакція** `B3` п. 4 (Konst 15.10.2026: «не люблю заливку») — обраний фільтр **без заливки акцентом**: світла — тон + кільце, темна — тіло спокою + кільце; ті самі кольори, що `A66.1`. «Западина» нижче — редакція 21.08.2026, лишається як історія й «чому не акцент»; западина як стан «відкрите» живе в кнопці меню (`A67.2`) — інший предмет.
>
> **Пасив = обведення. Актив = западина (`well`)** — той самий матеріал, що в полі пошуку.
> Обведений контрол **лежить на аркуші**; вибраний — **втиснутий у нього**.

Це словник, яким тема вже говорить (A51 tactile well, A65 дві мови глибини), а не новий
сигнал, який доводиться вчити.

- **Акцент — ні.** Акцент має рівно одну роботу на екрані. Якщо він рахує потреби,
  він **не може заразом** означати «фільтр увімкнено»: два значення одного кольору =
  жодного значення.
- **Градієнт — ні** (device-вирок Konst).

**Ставка, не лок:** `fill ‖ well ‖ tint` судяться на девайсі. Але **акцент із трійки виключений
до порівняння**, за аргументом вище — це рішення, а не варіант.

**Зв'язок:** A90 (поріг поверхні) · A51 (втоплене поле) · A65 (well vs elevation) ·
A64 (баланс контрол-ряду). *EquipLens v6/v7, 21.08.2026.*

-----

## A90. Поріг поверхні: поповер ↔ нижній шіт — один примітив на дві роботи ✅

**Правило вибору 🔒**

| умова | поверхня |
|---|---|
| **≤5 варіантів** І прив'язка до конкретного контрола | **поповер** під контролом |
| **>5 варіантів** АБО потрібен пошук усередині | **нижній шіт** |

**Поповер і шіт — НЕ два компоненти.** Це один примітив на дві роботи: та сама розмітка,
той самий скрим, той самий обробник закриття, різна геометрія прив'язки. У EquipLens v6
один `.el-pop` обслуговує і фільтр локації, і дропдаун теми. Заводити два — це
подвоїти площу дефектів заради різниці в `position`.

### Позиція шіта 🔒

**Шіт іде від НИЖНЬОГО РЕБРА ЕКРАНА і накриває нижній острівець**, як нативний.

Шіт, що зупиняється на верхній кромці плаваючого острівця, читається як **«застряг»** —
око бачить не «поважає хром», а «не доїхав». Спокуса зупинити його там велика саме тому,
що острівець виглядає як фізична перешкода; насправді він шар **під** шітом, а не стіна.

*Device-вирок Konst, 21.08.2026, EquipLens v7.*

**Зв'язок:** A89 (знак `⌄` обіцяє саме цю поверхню) · A6 (theme dropdown) ·
A53 (кастом тап-селект) · Cookbook том 2 (механіка bottom sheet, свайп) · том 4 B2 (VisualViewport).

-----

## A91. Одна альфа на об'єкт — `alpha × opacity` робить паспорт брехливим ✅

Прозорість живе **в одному місці** — в alpha кольору. Коли на тому самому елементі
стоять **і** alpha, **і** `opacity`, побачене розходиться із записаним рівно в другий
множник — а гейт мовчить, бо обидва важелі законні й кожен окремо правильний.
Це найтихіший клас брехні паспорта: ламається не код, а **довіра до числа**.

**Прецедент.** Роздільник шапки EquipLens: `.18 × .5 = .09`. У паспорті стенда
стояло `.18`, око судило `.09`. Device-раунд виносив вирок числу, якого в кадрі не було.

**Дія 🔒**

| носій | за що відповідає |
|---|---|
| **alpha кольору** | прозорість **об'єкта** — єдиний важіль, який крутить оператор |
| **`opacity`** | прозорість **групи/шару** — поява, зникнення, весь блок разом |

Разом на одному елементі — лише з явним рядком у паспорті: *«ефективна альфа = X»*.

**Детектор (К2).** Греп стенда: елемент, що має і `rgba(...)`/`--*-a`, і власний
`opacity`, — кандидат на подвійний множник. Знайшов → або злити в один важіль,
або оголосити добуток у паспорті.

**Зв'язок:** `Lens_glass_FINDINGS` §4 (скло: прозорість = alpha фону, **ніколи** не
`opacity` — інакше вмирає `backdrop-filter`) · `A45` · `A88`.
*Джерело: EquipLens S8-Г.*

-----

## A92. Підпорядкована мітка ведеться від кегля назви, висота задається явно ✅

**Формула 🔒:** `висота мітки = кегль назви + 6px`, вилка **±2**. При `nSize 14` → **20px**.

Мітка (бейдж, лічильник, статус-пігулка), що стоїть при назві, — не самостійний
об'єкт: вона **підпорядкована**, і її розмір мусить бути функцією господаря.
Прибита константа розсинхронізується з першою ж зміною кегля.

**Висота задається явно, з центруванням вмісту** — не витікає з `padding`.
Причина механічна: `padding` рахується від **лінійної висоти тексту всередині мітки**,
а вона своя й міняється від шрифта, кегля мітки та `line-height`. Тому мітка, зібрана
на `padding`, повзе не тоді, коли рухається назва, а тоді, коли рухається щось третє —
і зв'язок «назва → мітка» перестає триматись.

**Зв'язок:** `A93` (радіус тієї ж мітки) · `A64` (баланс контрол-ряду) · `A89` (граматика знаків).
*Джерело: EquipLens S8-Г.*

-----

## A93. Статус ≠ кнопка: драбина рішень (радіус — лише одна сходинка) ✅

> Переписано 18.10.2026 (QR Lens CC-17, слово Konst «так»; було — «Радіус — вибір мови, не смаку», EquipLens S8-Г). Стара редакція: `git show 119803e:kernel/cookbook/Lens_iOS_cookbook_4_components.md`.

**Принцип.** Те, що лише показує стан (свіжість даних, «на сайті», «застаріло»), не має виглядати як те, що натискають. Око вчить словник екрана з перших секунд: **капсула, підняте тіло (lift, `A66`) і втоплене поле (well, `A65`)** у нас уже означають «натисни / впиши». Статус, одягнений у будь-що з них, обіцяє дію, якої нема (світ: «don't design non-interactive components to appear like buttons» — smart-interface-design-patterns.com/articles/badges-chips-tags-pills, 31.01.2025; категорію вирішує взаємодія, не форма — eleken.co badge-ui-design; pluma.customer.io badge).

**Драбина — бери найнижчу сходинку, що несе зміст:**

| # | рішення | коли |
|---|---|---|
| 1 | **Текст у своїй зоні** (підвал картки, підпис під числом) + за потреби тиха візуалізація, яку не натиснеш (риски, шкала) — без поверхні | майже завжди; найчистіше «лише прочитати» (read-only — текст замість поля: phabricator.wikimedia.org T19707) |
| 2 | Мітка: радіус **0–6** + волосяний кант, **без заливки** | коли стан мусить виділитись серед тексту (одне слово-стан у рядку списку) |
| — | капсула · lift · well · кольорова заливка | **ніколи** для статусу в контенті |

**Колір.** Один колір — одне значення **на одній поверхні** (Tableau «Color Pitfall #1»; NHS Turas status palette — колір завжди з текстом). Якщо картка вже має легенду статусів — статус іншої природи **мовчить кольором**, доки нема що сказати, і бере колір найближчого за змістом стану легенди («давно» ↔ `--late`), а не новий. <!-- copy-ok: зв'язок між рецептами (джерело NHS) -->

**Контраст.** Текст статусу — ≥ 4.5:1 (WCAG 1.4.3), **заміряний пікселем фону**, особливо на градієнті: «приглушений» підвал легко падає до 2,5 (QR CC-17: `--muted` на героблоці — 2,55 світла / 2,97 темна; `--ink-2` — 5,81 / 4,95). Ієрархію несе кегль і місце, не блідість.

**Рух статусу** — не пульс-петля (пульс = «йде зараз», `A59`; Vercel Geist Status Dot), а **один раз, коли стан справді новий** (нові дані, зміна представника), синхронно з тілом, на якому живе; «менше руху» — одразу кінцевий стан. Як саме — том 5 (`A57` драбина тривалостей, `A71` каскад, `A82` прохід світла; повний зразок статусу «свіжість даних» на одному полотні з головною анімацією — `A114`).

**Перевірка перед вибором.** (1) У цьому екрані капсула / lift / well уже зайняті значенням «дія»? — тоді статус точно не в них. (2) Статус можна прочитати без кольору (текст несе зміст)? (3) Контраст пікселем ≥ 4.5 в обох темах?

**Анти-приклади** (QR Lens CC-17, примірка `QRL-11_fresh`, вирок Konst на телефоні 18.10.2026): мітка стану з рамкою й заливкою праворуч від числа — «по дизайну дуже слабко»; ще одна кольорова крапка поруч із крапками легенди — «знову кружок»; віконце-утоплення — «мінімалістично, свій дім», але й воно з крапкою. **Прийнято** — сходинка 1: підвал героблока «Дані на 10.10.2026 · 14 рисок · 8 дн.», колір лише понад тиждень. EquipLens S8-Г: мітка в рядку списку капсулою — оператори пробували натиснути. <!-- copy-ok: зв'язок між рецептами -->

**Зв'язок:** `A92` (висота мітки) · `A89-б` (актив = матеріалом) · `A84` (декор, що обіцяє семантику) · `A65` / `A66` (дві мови глибини) · `A35.1` (статусні кольори).

-----

## A94. Кнопка, що виглядає як стан і поводиться як дія 🔴

**Ряд контролів = один регістр.** Усі елементи одного ряду мусять відповідати на одне
питання: або «**що я зараз бачу**» (стан), або «**що зі мною зробити**» (дія).
Змішаний ряд дає найдорожчий сорт скарги — *«наче не працює»*: контрол працює
бездоганно, але не так, як пообіцяв власний вигляд.

**Прецедент.** `Усі 12` поруч із `Локація ⌄` і `Потреби ↓`. Сусіди — стани (показують,
що обрано). Око читає `Усі 12` як третій стан («я дивлюсь усі»), а реалізовано скидання
фільтрів. Натиск на «стан, який і так активний» → візуально нічого → «зламано».

**Дія 🔒.** Обрати один бік і довести до кінця:

| трактування | поведінка |
|---|---|
| **стан** | підсвічується, коли фільтра немає; натиск нічого не змінює |
| **дія** | **гасне/зникає**, коли скидати нічого; активна лише за живого фільтра |

Третього не дано. «Хай буде і те, і те» = повернення до дефекту.

**Детектор (К2).** Назвати **дієслово** кожного елемента ряду вголос. Якщо в одному
ряду звучать і «показую», і «зроби» — регістр змішаний, і це видно до device-раунду.

**Зв'язок:** `A89` (граматика знаків рядка керування — той самий ряд, інша вісь) ·
`A89-б` · `A64`.
*Джерело: EquipLens S10 2-Ж.*

-----

## A76. Метрична легенда, що не рве рядок ✅

**Тригер.** Горизонтальний ряд «підпис + число» ×3–5 в одну лінію: легенда гейджа,
статус-ряд, ряд KPI-лічильників. Будь-де, де ширина рядка залежить від **даних**.

**Симптом.** У частини користувачів/пристроїв ряд влазить в один рядок, у частини —
рветься на два і з'їдає висоту блока. Виглядає як «випадковість»: ті самі підписи,
різні цифри.

**Корінь — подвійний.**
1. `flex-wrap:wrap` + **фіксований** `gap` не мають чим поступитись: у flex немає
   проміжного стану «стисни проміжки». Або влізло, або перенос.
2. Пропорційні цифри. У Manrope (як у більшості гротесків) `1` помітно вужча за решту.
   `258` ширше за `160` на кілька px — і рядок, що стояв за 2px від межі, перелітає.
   Тобто **ширина ряду є функцією значень**, а поріг однаковий. QR Lens B59: 314px
   контенту проти ~315px доступних на XS.

**Рішення** — три джерела запасу + зняття самої залежності:
```css
.legend{display:flex;flex-wrap:nowrap;justify-content:space-between;
  column-gap:clamp(5px,2.1vw,12px);
  font-size:clamp(10px,2.85vw,11px);
  font-variant-numeric:tabular-nums}
.legend > *{display:flex;align-items:center;gap:4px;
  white-space:nowrap;flex:0 0 auto}
```
- `nowrap` — перенос стає структурно неможливим (не «малоймовірним»).
- `space-between` + `column-gap` як **мінімум** — проміжки віддають місце першими, до тексту.
- `clamp` на кеглі — −1px лише на найвужчих (XS/SE); на 15 Pro базовий розмір цілий.
- **`tabular-nums`** — головне: цифри рівної ширини, ряд перестає гуляти від даних.

**Анти.** Не лікувати підгонкою `gap`/`font-size` під конкретний скріншот — це зсуває
поріг, а не знімає залежність, і наступний набір цифр ламає знову. Не вводити `ellipsis`:
обрізане число гірше за дрібніше число. `nowrap` **без** трьох джерел запасу дає
переповнення замість переносу — брати комплектом.

**Детектор (К2).** Прогнати ряд на 2+ наборах даних з різною кількістю одиниць
(`1` проти `2–9` у кожній позиції) × 2 ширини (375pt / 393pt). Один рядок у всіх
чотирьох комбінаціях — зелене. Тест на одному наборі цифр нічого не доводить:
саме так баг і прожив до B59.

**Свій урізаний шрифт цифр** (31.12.2026).
- **Вага поза діапазоном.** `font-weight` у `@font-face` мусить покривати **всі** ваги, які просить CSS: запит поза ним мовчки притискається до краю. Замір: накреслення `560 760`, запити 500 · 540 · 560 дали кадри піксель у піксель однакові в Chromium і WebKit (Playwright), 600 — інший. «Зроблю тонше» нічого не робить і помилки не дає. Суддя — скрипт: кожна вага з CSS ⟂ діапазон.
- Є `size-adjust` у текстового накреслення — той самий у цифрового тієї ж гарнітури, інакше цифри менші за сусідні.
- При урізанні лишити `tnum` у `layout_features`, інакше `tabular-nums` мовчить (Sofia Sans: `1` — 454, `0` — 580 одиниць із 1000).

**Провенанс.** QR Lens B59, 31.07.2026 — `.sg-legend` (ОК/Перевірити/Давно/Критично),
обидві інстанції гейджа. Device✓ XS iOS 18 + 15 Pro iOS 26.
**Споживачі-кандидати:** StockCheck статус-ряд, Drive Lens Tab-4 агрегати.

-----

## A112. Табло «Новинка» — тимчасова картка, що гасне сама ✅

**Тригер.** З'явилась функція, про яку людина має дізнатись один раз (сповіщення, новий екран), а постійне місце в інтерфейсі в неї вже є.

**Матеріал — мова героїв продукту, не «біла картка» (Konst 12.10 про v1: «звичайнісінька картка без матеріалу й дизайн-логіки, кнопка дешева й непропорційна, 4 абзаци»):** табло — матеріал героя екрана (QR: `.sg` — тон з акцентом донизу, кант, гребінь світла в темній, широка тінь у світлій, A45/A66); кнопка — матеріал **наявного** активного контролу (QR: активний «Топ» `--seg-thumb-*`), не плаский акцентний прямокутник; іконка — well продукту (QR: `--band`, як пілюля представника). Ієрархія — мітка → заголовок → підпис; **умова і дія — один нижній рядок** (умова зліва, кнопка справа): картка нижча, кнопка пропорційна. Поява — «засвітилось і погасло»: акцентне сяйво 2,5 с → спокій (reduce-motion — без нього).

**Будова v1 (QR Lens CC-10, 12.10.2026; макет Konst):** картка на тому ж поверсі, що й решта карток екрана (не всередині іншої — «третій поверх»); кружок з іконкою · мітка «Новинка» (у контенті — радіус ≤ 6 + кант, A93) · заголовок-подія · один рядок «що це дає» · **одна** дія з результатом («Увімкнути», не «Детальніше») · ✕ 44 px. Підвал — лише умова, без якої дія не спрацює («Працює, коли застосунок з екрана «Додому»»), і лише там, де вона не виконана.

**Життя:** `NEWS = {id, until}` — гасне **саме** після дати (1–2 тижні — produktly; launchnotes: втома від оголошень), після ✕ (localStorage за `id`) або після виконання дії («увімкнено» → 2,5 с → гасне). Перевірка — щохвилини й на `visibilitychange`: зникає без перезапуску. Наступна новина — новий `id` і дата, той самий код. Дзвіночок дзенькає один раз при появі; `prefers-reduced-motion` — без руху.

**Перевірка:** тест у браузері з підробленими API — видно; дія → результат → гасне; ✕ не вертається після перезапуску; минула дата — нема; дата минула при відкритому застосунку — гасне саме; зуби — табло без дати → ✗. `ui_lint` ✗ 0 обидві теми.

**Агент нагадує (Konst 12.10: «нагадуй мені, що можна показати на табло»):** з'явилась видима людям можливість — у звіті ходу рядок «💡 табло: …» з текстом новини й датою згасання.

**Анти:** `var(--card)` замість матеріалу героя · кнопка без матеріалу продукту · модальне вікно для новини · «Новинка» без дати згасання (вічна) · дві кнопки «Детальніше / Закрити» · табло як єдине місце функції (після згасання її не знайти).

**Вид 2 — «Вітаємо» нових людей (QR Lens CC-11, 13.10.2026; примірка `QR-Lens:lens/shots/QRL-12_vitannya/`, обрано В′ Konst: «не роздуває табло; зліва бейдж області, до якої належить людина, і короткий список — не шумить зайвий раз, красивіше»).**
- **Будова:** мітка «Вітаємо» · заголовок **«Нові колеги в команді»** (Konst: «Нові представники в базі» — надто технічно; колективне «вітаємо в команді» — AIHR, Terryberry 13.10.2026) · ряди «бейдж області › | Прізвище І., …» (сітка `auto 1fr`, бейджі однакової ширини, ім'я не рветься — кожне в `nowrap`). **Без підвалу** — дія живе в бейджах.
- **Бейдж — кнопка:** тихий well (той самий матеріал, що мітка, радіус 6), шеврон акцентом, **≥ 24 px заввишки** (WCAG 2.2; 17 px — ✗ `ui_lint`), ціль ~44 через `::after`. Тап → прес дограє (≥ 140 мс) → пружина → **потім** шіт людей на цій області (A108 п.4).
- **Іконка «людина з плюсом» оживає раз:** плюс вистрибує (scale 0 → 1,35 → 1, пружина), людина кивне; `prefers-reduced-motion` — без руху. Аналог дзвоника «Новинки».
- **Дані — з того, що вже робиться:** збірка бере з історії git **останній** коміт списку людей, що додав нових (заявка), і його дату → `{d, n}` у сторінку; згасання (7 днів від `d`) рахує застосунок. Так результат той самий у будь-який день — звірка «збірка ≡ сайт» не хибить. Обрізана історія (батька коміту нема) → нікого не вітати, а не «усі нові». Запасна збірка без мітки — табла нема (мітка з безпечним значенням `/*__X__*/null`).
- **Новий ≠ повернувся** (Konst 24.12.2026): новий — кого в жодній ранішій версії списку не було; порівняння лише з попередньою версією вітає того, хто вибув і повернувся. Пуш вітає рівно тих, кого й табло, інакше людина без даних у звіті, а потім з даними, — «нова». Зразок — `QR-Lens:tools/qr_build.py` `first_time` · `greet`.
- **Вимикач з сервера: «ще не знаю» — третій стан, не «увімкнено».** На щойно доданій іконці пам'ять порожня, і типове «показувати» блимає вимкненим табло до відповіді сервера (запис iPhone, 24.12.2026; ≈ 0,5 с). До першої відповіді — тиша; відповідь без запису — типово «увімкнено»; збій сховища на сервері — поля **не слати**, щоб телефон тримав останнє відоме. Так радять і для прапорців функцій: до завантаження значення — «невідомо» (posthog.com/docs/feature-flags/production-ready), типове — безпечне (developers.cloudflare.com/flagship/best-practices; пошук 24.12.2026). Тест: відповідь затримати й подивитись екран **до** неї; макет сервера — з усіма полями справжнього, інакше ваду не видно.
- **Черга видів:** «Вітаємо» має пріоритет над «Новинкою»; ✕ гасить його назавжди для цієї дати, і на місце вертається «Новинка», якщо вона ще жива. `?news=ppl` — показати на вимогу.
- **Пуш тим самим текстом:** «Нові колеги в команді · Вітаємо: А, Б, В та ще N» (≤ ~100 знаків; три прізвища). Прибрали людей — тиша.

*Провенанс:* QR Lens CC-10 — `QR-Lens:tools/QR_Lens_template_v2.html` (табло `NEWS`, тумблер `#push-sw`), тест `QR-Lens:tools/qr_push_ui_test.mjs`, примірка `QRL-12_team_push` (прийнято 13.10, файли видалено — `git log`). Вид 2 — QR Lens CC-11: `NEWS_PPL` у шаблоні, `QR-Lens:tools/qr_build.py` `news_people()`, `QR-Lens:admin/worker.js` (пуш «Нові колеги в команді»).

-----

## A113. Дата й час на iOS — своя кнопка + невидиме системне поле ✅

**Симптом (Konst, iPhone, 15.10.2026 — пульт QR Admin):** кнопки «день» і «час» більші за свій текст, значення прилипло вгору (бокс 44 px, а на телефоні — ~54 і текст під стелею); після вибору в барабані сторінка **стрибає** вгору.

**Корінь — три окремі речі:**
1. **WebKit 139848:** часові поля (`date`, `time`, `datetime-local`, `month`) на iOS при `display:block` (і в багатьох обгортках) ставлять значення **вгору**, а не по центру; `::-webkit-datetime-edit{padding:0}`, `line-height` — допомагають не завжди (WebKit 260899: `line-height` не рухає віджет). Safari дає полю `inline-flex` і свою внутрішню розкладку (gomakethings: в iOS 17 ігнорувало `width:100%`). Тобто **стилізувати системне поле — гра в лотерею між версіями iOS**.
2. **Ширина** — інтринзік-ширина бореться з flex (**A40**).
3. **Стрибок** — наш власний: фокус поля дати рахувався «редагуванням тексту» (стискання прев'ю / sticky на `focusin`) → розкладка зсувалась, коли відкривався барабан, і поверталась після.

**Рішення: не стилізувати поле, а накрити ним свою кнопку.** Видно нашу кнопку (тіло, іконка, текст по центру), а системне поле лежить зверху **прозорим** на всю площу — тап іде прямо в нього → iOS відкриває свій барабан (рідний, звичний, з доступністю).

```html
<label class="pick zv-lift">
  <svg>…календар…</svg><span>чт 16.10</span>
  <input type="date" id="w-d" value="2026-10-16" min="2026-10-15" aria-label="День відправки">
</label>
```
```css
.pick{position:relative;height:44px;display:flex;align-items:center;justify-content:center;gap:7px;border-radius:12px;overflow:hidden}
.pick input{position:absolute;inset:0;width:100%;height:100%;box-sizing:border-box;margin:0;padding:0;border:0;
  opacity:0;font-size:16px;-webkit-appearance:none;appearance:none;cursor:pointer}
```
```js
// ПК (Chrome): тап по прозорому полю не відкриває календар сам — showPicker()
inp.addEventListener('click',()=>{try{inp.showPicker()}catch(e){}});
// change → оновити ЛИШЕ текст кнопки й залежні підписи; НЕ перемальовувати блок (інакше прокрутка стрибне)
inp.onchange=()=>{const v=new Date(d.value+'T'+t.value);span.textContent=label(v);/* … */};
// фокус дати/часу — не «редагування»: не запускати стискання/sticky, що чекають клавіатуру
const editing=a=>/INPUT|TEXTAREA/.test(a.tagName)&&!/date|time/.test(a.type);
```

**Важелі й пастки:**
- **`opacity:0`, не `display:none` / `visibility:hidden` / `pointer-events:none`** — інакше тап не дійде до поля і барабан не відкриється.
- **`font-size:16px` на прихованому полі** — інакше iOS збільшує сторінку при фокусі (поле менше 16 px).
- Поле — **всередині** `<label>`, на всю площу кнопки: ціль тапу = вся кнопка (≥ 44 px, HIG).
- Текст кнопки — свій формат («чт 16.10», «завтра», «9:00»), а не локалізований рядок системи («16 жовт. 2026 р.»): коротко й однаково на всіх телефонах. День і час — **окремими** кнопками (ui_lint №15: дата й час не злипаються в один рядок).
- Колір барабана в standalone-PWA — **A41** (color-scheme заморожений) — у силі.
- `step="300"` у часі — лише валідація; чи показує барабан iOS кроки по 5 хв — **не перевірено**.
- Минулий час — кнопка з помаранчевим кантом, головна дія спить (не модальне вікно).
- **Поле живе, поки живе екран (QR Lens 22.12.2026).** Правило «не перемальовувати блок» тут було, а два щити з `innerHTML` на кожну зміну його порушили — і не прокруткою, а гірше: календар iOS ще відкритий і тримає **старе, від'єднане** поле, тож другий вибір і системне «Скинути» йдуть у нікуди («можу виставити, але не можу скинути» — Konst). Блок дат — окремий вузол поза перемальовуванням; міняти слово, `value`, `min` / `max` на місці. Поки поле у фокусі, `value` не переписувати — досинхронізувати на `blur`. Причина виведена з коду й відтворена тестом у Chromium; на iPhone після ліків — чекає вироку.
- **Скинути — видимою «✕» на кнопці** (28 px, ціль 44, поза полем, `z-index` вище за нього), лише коли дата своя. `required` не ставити: воно глушить системне «Скинути». Порожнє значення = **нейтральне словом** («Одразу», «19 січня» приглушено — типова), а не порожня кнопка.
- **Зуб тесту:** узяти вузол поля **до** першого вибору й двічі послати `change` на нього ж; перебудова блоку → другий не доходить → ✗ (`QR-Lens:tools/qr_icon_ui_test.mjs --inject=rebuild`).

**Перевірка:** машина — тап (клік) у кнопку дає фокус саме полю; висота прев'ю/розкладки до й після фокуса поля дати однакова (замір: 277 → 277 px); `ui_lint` ✗ 0 обидві теми. Пристрій — кнопки рівні, текст по центру, тап відкриває барабан, після вибору сторінка не стрибає: ✅ Konst, iPhone, 15.10.2026.

*Провенанс:* QR Lens CC-13 — `QR-Lens:archive/shots/QRL-14_pult/fit_pult.mjs` (`pick()` · `wirePick()` · `setPick()`), пульт сповіщень QR Admin (`QRL-14`). Джерела (15.10.2026): WebKit bug 139848 · gomakethings «Fixing temporal input styling in Safari» · Ionic forum «iOS date input is top aligned» · WebKit bug 260899.

## A118. Переглядач (велике фото, «наступний запис»): гортає за видимим порядком, фокус у вікні, жест = один крок ✅

**Симптом (Konst, ПК, AE S114 — бібліотека E6 і каталог куратора):** «гортання перескакує на позицію внизу списку й зависає». Агент двічі пропустив ваду, бо дивився, **що** вікно гортається, а не **куди**. <!-- copy-ok: прецедент спільний з TESTER.md -->

**Корінь — чотири окремі речі:**
1. **Внутрішній порядок ≠ видимий.** Переглядач брав перелік зі стану (`shown()`) чи з DOM, а людина бачить інше: плитки згруповані («Власна марка · ВТМ», далі ЗФ), під плитками лежить прихована таблиця з іншим порядком, CSS (`order`, grid) переставляє. <!-- copy-ok: прецедент спільний з TESTER.md -->
2. **Фокус падає на сторінку.** Крок перемальовує вміст вікна (`innerHTML`), кнопка з фокусом зникає, фокус іде на `body`, і стрілки вже не доходять до вікна (або дістаються обробникам сторінки).
3. **Жест тачпада** — це десятки подій `wheel` на один рух (замір AE: 40 подій дали 4 кроки).
4. **Крок перемальовує весь перелік** (181 картка) — «зависання».

**Рішення:**
- **Перелік — з того, що на екрані:** `[...root.querySelectorAll('.card, tr.row')].filter(e => e.getClientRects().length)` у порядку DOM, якщо DOM збігається з розкладкою. Якщо ні (CSS `order`, кілька колонок груп) — сортувати геометрією: рядок за рядком, потім лівий край. Одна позиція в двох виглядах (плитки й таблиця) — брати лише видиму. Вікно дає власник екрана (`list()`), а не бере сам.
- **← / → — на рівні документа, поки вікно відкрите** (`document.addEventListener('keydown', …, true)` + `preventDefault` / `stopPropagation`). Після кроку фокус повертати на ту кнопку, якою гортали (`focus({preventScroll:true})`). W3C WAI Carousels: «Попереднє / Наступне» фокус **не переносять**.
- **Колесо — один крок на жест:** накопичувати `deltaY` до порогу (~40), після кроку ставити замок (~350 мс). Кожна подія під час замка подовжує його (~220 мс): доки йде потік інерції, кроку нема. `Ctrl+колесо` віддати браузеру (масштаб).
- **Колесо — теж на рівні документа, поки вікно відкрите** (`document.addEventListener('wheel', …, {passive:false, capture:true})` з перевіркою `d.open`), а не на самому вікні: вікно, що відкривається морфом (View Transitions, A83), поки йде анімація, події колеса не отримує — перше прокручування губилось (AE S127, дослід 03.11.2026: колесо одразу після відкриття — 0 з 8, через 0,5 с — 8 з 8; з обробником на документі — 8 з 8 одразу). Прилад крутить колесо без паузи після відкриття (`viewer.py` `_open(settle=False)`).
- **Крок не перемальовує перелік:** зняти й поставити клас `.sel` на двох елементах, перемалювати лише інспектор.
- **Лічильник «N з M»** рахувати з того самого видимого переліку (W3C: «Item x of y»).
- **Закриття** (Esc · «✕» · клік поза): фокус — тому, хто відкрив. Якщо його вже нема (крок перемалював інспектор) — показаній позиції (APG Dialog Modal: «logical work flow»). ⚠ Після Esc на момент події `close` фокус ще стоїть на кнопці **закритого** вікна, тому перевірка має бути `a === body || dialog.contains(a)`, а не лише `a !== body`. Знайдено на зразку зубів тестувальника, AE S115. Та сама пастка жила в самому продукті: AE `PHOTO.big` до B115 rev 2 перевіряв лише `a !== body` — після кроку й Esc фокус губився на body (AE S116). **Прилад:** між кроком і закриттям — пауза людини (≈ 300 мс справжнього часу), інакше вада видна лише під навантаженням; після закриття — чекати ознаку («вікно закрите й фокус не на body і не в закритому вікні», межа 2 с), а не фіксовану паузу (`tools/tester/viewer.py`).

**Перевірка:** машина — сценарій «переглядач» тестувальника ядра (`tools/tester/viewer.py`, опис `"viewers"` у конфігу продукту; `TESTER.md` §8). Порядок перевіряє геометрія, окремо для кожного каналу: клавіші, кнопки, колесо. Ще він дивиться фокус після кожного кроку, лічильник, жест (40 подій по 16 мс — 1 крок; 3 клацання колеса за 0,4 с — 1 крок), час кроку ≤ 150 мс, фокус після трьох способів закриття і стан іншого екрана. Зуби — `tools/tester/selftest/viewer.html?bad=…`. Око — Konst на ПК: «гортається туди, куди дивлюсь». ⚠ **Жест у приладі — подіями всередині сторінки** (таймер 16 мс, `dispatchEvent(new WheelEvent(…))`), а не циклом викликів з Python: під паралельним навантаженням виклик CDP стоїть > 220 мс, замок жесту спадає, і «один жест» стає двома — хибний ✗ (замір AE S115, 30.10.2026: поодинці ✓, у `gates_v1` ✗; після зміни — ✓ і під навантаженням, ін'єкція «колесо без замка» — ✗). **Під навантаженням** (AE S120): серія колеса/тачпада сама повертає фактичні проміжки; розтяглась понад max(1,5 × ціль, ціль + 60 мс) — це вже не «один жест»: повтор до 2, далі ⓘ «жест не судимо», а не хибний ✗ (зуби — `VIEWER_STRETCH_MS` у `selftest`). <!-- copy-ok: прецедент спільний з TESTER.md -->

*Провенанс:* AE S114 (rev 49 → 50, `AE-Simulator:site/index.html` — `PHOTO.big`, `phList` · `lbList`), сценарій — AE S115. Джерела (29.10.2026): [W3C WAI Carousels — Functionality](https://www.w3.org/WAI/tutorials/carousels/functionality/) · [APG Dialog (Modal)](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/).

## A119. Комбобокс з пошуком (довгий список позицій): кнопка-поле → панель з пошуком, групами й мініатюрами ✅

**Коли:** список вибору довший за ~15 пунктів (практика — від 15 пунктів пошук, pope.tech «create an accessible combobox using aria», 2024), пункти — «річ» з картинкою й ціною (позиції каталогу), а нативний `<select>` / base-select не шукає. Короткий список (вид, категорія, 3–8 пунктів) — лишається `<select>` / A53.

**Будова (APG Combobox + GitHub Primer SelectPanel, 01.11.2026):**
- **Кнопка-поле** `button.pick-b` — той самий `id` / `data-*` / `value`, що мав `<select>`: обробники `change` не міняються (вибір = `b.value = v; b.dispatchEvent(new Event('change', {bubbles:true}))`). `aria-haspopup="dialog"`, `aria-expanded`, `aria-label` з поточним значенням (Primer: видимий зовнішній підпис інакше глушить значення). Закрита кнопка — мініатюра + назва (без ціни — злипається).
- **Панель** — одна на сторінку, `popover="manual"` (верхній шар, не ріжеться `overflow`), **кріпиться всередину відкритого модального `<dialog>`**, якщо кнопка в ньому (інакше поза модальним вікном панель інертна). Поле пошуку `role=combobox` + `aria-activedescendant` (фокус лишається в полі, пункт — «віртуальний» фокус), список `role=listbox`, групи `role=group` з підписом. Пошук — усі слова в «назва · виробник · речовина · вид», збіг підсвічено `<mark>`; порожньо — «Нічого не знайдено за «…»».
- **Клавіатура:** кнопка ↓ ↑ Enter — відкрити; друкований символ на кнопці — відкрити з ним у пошуку; у пошуку ↓ ↑ PageDown/Up, Enter — вибрати й закрити, **Esc — закрити без змін, `stopPropagation`** (інакше Esc закриє й вікно / режим редактора), фокус — на кнопку; Tab — закрити, фокус на кнопку, браузер сам іде далі.
- **Дотик ≠ миша** (AE S120, вирок Konst з телефона й планшета): спосіб — з самої дії (`pointerdown.pointerType` перед кліком), не з пристрою. Мишею / клавіатурою — фокус у пошук (друк одразу фільтрує, колесо гортає список і так). **Дотиком — фокус у пошук НЕ ставити:** екранна клавіатура з'їдає список, гортати нема як (iOS). Пошук — тапом по полю.
- **Зміна розміру вікна — переставити, не закрити:** клавіатура Android змінює висоту → панель, що закривається на `resize`, гасне від власної клавіатури (AE S120, «на Android натискаєш — закривається»).
- **Групи за змістом, не лише за категорією:** найімовірніше — першою (ЄДК: «Та сама речовина» → категорія → решта). «Порожньо» («— не вказано —» / «— прибрати —») — окремий пункт без мініатюри, ховається під час пошуку.
- **Відступи — шкала 4 · 8 · 12 · 16:** панель 8, між пошуком і списком 8, поле пошуку тієї ж висоти й радіуса, що поля форми (40 / 10), рядки й підписи груп на лінії з краєм пошуку; рядок пункту 40 px (мініатюра 32).

**Пастки (кожна — спіймана приладом, AE S120):**
1. `display:flex` на `[popover]` перебиває браузерне `[popover]:not(:popover-open){display:none}` → закрита панель лишається невидимою «плівкою» й з'їдає кліки. Ліки: `.pick-pop:not(:popover-open){display:none}`.
2. Варіант кнопки «+ Додати» (пунктирна пігулка) перебиває правило фокусу тієї ж ваги → невидимий фокус. Ліки — окреме `:is(:focus-visible,[aria-expanded=true])` для варіанта.
3. Синій текст «+ Додати» (`#008ECC`) на світлому — 3,66:1; у `<select>` `ui_lint` текст не бачив, у кнопці побачив → темний синій родини (≈ 8:1).
4. Прилад, що перелічує `select`, **мовчки сліпне** (AE: 101 → 61 ✓ без жодного ✗) — навчити прилад ДО порту (перелік — `select` І `.pick-b`).
5. **Натиск на пункт забирає фокус із пошуку** (пункт — `div` без фокусу → фокус на `body`) → `focusout` закриває панель ДО `click`: мишею пункт **не вибирається** (AE rev 19 у проді). Миттєвий клік Playwright (`locator.click`) ваду ховає — вилазила лише під навантаженням. Ліки: `pop.addEventListener('mousedown', e => { if(e.target !== search) e.preventDefault(); })` (звичай комбобоксів); прилад клікає **по-людськи** — `mouse.down` · 120 мс · `mouse.up` (на старому коді — ✗ на кожному комбобоксі).
6. **`display:grid` на `[popover]` без числа у висоті — на весь екран** (iPhone XS, iOS 18.7, `Світло УЗ` 26.12.2026): браузерне `[popover]{height:fit-content}` Safari для сітки поза потоком рахує як висоту екрана ([WebKit 260461](https://bugs.webkit.org/show_bug.cgi?id=260461), звірено 26.12.2026; споріднене — 270334). Chromium і WebKit 26.6 ваду не показують. Ліки: `height` числом (одна смуга) або `display:flex` / блок. Суддя — за стилем, не за екраном: сховати (`display:none`) і прочитати computed `height` — мусить бути px (`svitlo-uz:tools/shots/seams.mjs`). Вирок пристрою на ліки — ✅ Konst 26.12.2026 («В10 приймаю», iPhone XS).

**Перевірка (машина):** прилад списків продукту — на кожну кнопку: М мишею · В відступ панелі 4…12 px · П пошук звужує (менше пунктів, кожен містить слово) · К ↓ ↓ Enter, фокус не на `body` · Е Esc без змін, вікно ціле · Z закрита панель не займає місця · Д дотиком (`has_touch`): фокус не в пошуку, зміна висоти не закриває · Г колесо гортає список при фокусі в пошуку · М — кліком людини (натиск · пауза · відпускання), не миттєвим. Зуби: «пошук глухий», «закрита панель лишається», «стара дотикова поведінка» → кожна ✗. Зразок — `AE-Simulator:tools/stand/sel_walk_v1.py`.

**Наступне:** режим «кілька» (чипи вибраного, «зробити основною», панель лишається відкритою, застосування на закритті — Primer SelectPanel multi) — AE `AE-EDK` Е2.

*Провенанс:* AE S120 (B115 rev 19 → 20, `AE-Simulator:site/index.html` — `PICK`; В-280). Практика: W3C APG «Combobox» (select-only / list autocomplete), GitHub Primer «SelectPanel» (primer.style, accessibility — 01.11.2026).

## A120. Довгий текст у вікні (інструкція препарату, довідка): навігація розділами, «де я», фокус, джерело ✅

**Коли:** текст на 10+ розділів і 5–90 КБ, який читають вибірково (фармацевт шукає «Протипоказання», а не читає все). Вижимка — у панелі (огляд + деталь на вимогу), повне — у вікні.

**Будова вікна (ПК, 1920):**
- зліва навігація (≈ 270 px), справа текст **15 px / 1,6, рядок ≤ 72 знаки**; заголовки одного рівня — один стиль (настанова ЄК з читабельності листків-вкладишів, 2009; звіт ЄК 2017: дрібний шрифт і тісні рядки — головні вади);
- **група важча за свій пункт** — той самий стиль, що підписи розділів панелі (великими, 800), пункти легші й під тонкою лінією (Konst AE S127: «головні розділи однієї ваги з підрозділами»);
- порядок груп — за потребою читача (Головне · Безпека · Про препарат · Зберігання й відпуск), не за порядком документа-джерела;
- **таблиця — таблицею** (сплющена в рядки «a — b» не читається), заголовок клітинки — `vertical-align: bottom` над своєю колонкою (Wikimedia T366831, 04.11.2026), дані — `top`;
- **джерело — бейдж у шапці** (той самий компонент, що бейдж джерела фото: «АНЦ · 04.11 ↗»), а не рядок-підвал «Текст — зі сторінки… · Відкрити на…» (Konst AE S127: «навіщо слово «текст», кнопка вже є — перевикористай»).

**«Де я» (scroll-spy) — дві пастки:**
1. Короткі останні розділи не доходять до верху — прокрутці нема куди, позначка лишається на попередньому (Bootstrap #29473, Gumshoe #37, 04.11.2026). **Клік у навігації закріплює вибраний пункт** (`pin`), розрахунок за прокруткою його не перезаписує.
2. Закріплення знімає **лише дія людини** — `wheel` · `touchstart` · `keydown` · `pointerdown` на тексті, — не подія `scroll` (її шле й програмний `scrollIntoView`).
```js
let pin = null;
const spy = () => { if(pin) return mark(pin); /* інакше — останній заголовок, що пройшов верх + 24 px */ };
nav.onclick = e => { pin = id; mark(pin); target.scrollIntoView({block:'start'}); };
['wheel','touchstart','keydown','pointerdown'].forEach(ev => text.addEventListener(ev, () => { pin = null; }, {passive:true}));
```

**Фокус:** при відкритті — на сам текст (`tabindex="-1"`, без кільця), не на перший елемент шапки: стрілки й PageDown гортають одразу (APG «Dialog (Modal)»: великий вміст — статичний елемент на початку; w3.org/WAI/ARIA/apg, 04.11.2026); після закриття — на кнопку, що відкрила.

**Перевірка:** прилад продукту на копії сайту — вага групи ≥ 700 проти пункту < 700, клік по останньому пункту → він позначений, прокрутка вгору до кінця → перший, таблиця `th` bottom / `td` top, бейдж джерела в шапці, фокус на тексті, Esc → фокус назад (`AE-Simulator:tools/stand/a3/instr_walk_v1.py`).


**Правка розділу куратором поверх тексту робота (AE S128, B115 rev 42; примірка 3 варіантів → Konst: «⋯ — добре видно, не бліде й не примарне»):**
- дія біля заголовка розділу — **«⋯» меню родини екрана** (той самий компонент, що інші меню: стан «відкрите» — `aria-expanded`, A67.2), а не олівець: дій 2–3 («Виправити текст…» · «Сховати розділ» · «Повернути текст джерела»), олівець обіцяє одну (NN/g «contextual menus», 04.11.2026); видно в спокої — графіт ≥ 7:1, значок 22 px у цілі 36, над розділом — рамка кнопки (видно, чий він); дві кнопки біля кожного з 18 розділів — 36 кнопок, шум;
- **одна дія — кнопкою, не меню** (заглушка розділу, якого бракує, — «Додати текст»; PatternFly overflow: ≤ 2 дії — без меню, 04.11.2026);
- правка — **окремим шаром** ключем «запис + розділ», файл джерела не чіпається, злиття при читанні (Optrix overrides, Juniper `generated:false`, 04.11.2026; протилежне — Merchkit: регенерація стерла правки); стан — текстом у зоні (A93 сх. 1): «Ваш текст · дата · замість тексту джерела» · «Приховано · читачі цей розділ не бачать»; читач — прихованого нема, виправлене з тихим «Уточнив куратор»;
- **ключ розділу — унікальний у файлі, правка пам'ятає основу** (AE S129, B115 rev 43, замір 05.11.2026: у 10 з 171 файлів кілька розділів під одним ключем словника — «Сховати» одного ховало всі; словник змінився після проходу робота — 3 файли зі старими ключами): ключ — ключ словника, при дублі — «ключ:назва»; правка несе `base` — хеш тексту джерела на момент правки; не збігся — куратору «Джерело змінилось» + явний вибір «Лишити мій текст» / «Повернути текст джерела» (без тихого «переглянуто» — Wikimedia T123324, 05.11.2026); розділу вже нема — «Розділу в джерелі вже нема» + «Прибрати мою правку» (Heron API «edit that no longer applies», 05.11.2026); читач цього не бачить. Своя (вставлена цілком) інструкція — без правок розділів;
- поле правки: пункти — «– », **таблиця лишається таблицею** — у полі рядок-позначка «[таблиця N]», при збереженні — назад блоком таблиці; Esc у полі — скасувати правку, не закрити вікно;
- «неповна» інструкція — **лише там, де розділ обов'язковий** (ліки: «Відпуск» про рецепт); правило «є форма чи відпуск» брало дієтичні добавки — 14 хибних з 16; позначка в панелі — мітка в рядку заголовка блока (A93 сх. 2: кант без заливки), не новий рядок: рядок у вижимці зсуває головну кнопку за край екрана (`ui_lint` «дія в прокрутці»).

## A123. Лічильник поля (порада ≠ межа): один компонент за ознакою, слова для людини, число у фокусі з першого слова ✅

**Коли:** у формі кілька полів з обмеженням довжини — жорсткі межі правил (назва 60 знаків) і м'які поради (опис «до 30 слів»). Інакше кожне поле отримує свій лічильник, і вони розходяться з судом публікації.

**Будова:**
- **один компонент за ознакою** `data-rec="w:30"` / `"c:60"` на полі (`w` — слова, порада; `c` — знаки, межа), а не список полів: нове поле отримує лічильник саме (правило «за ознакою», `AE-Simulator:.claude/rules/ui.md`);
- **одне джерело чисел** — довідник поле → одиниця · число · причина в спільному модулі правил, який читають і лічильник, і «i», і суд публікації на сервері (`AE-Simulator:site/tools/ae_rules.js` `FIELD_REC` · `WORDS` · `UNIT` · `REC_WHY`); число в розмітці — з довідника, не руками;
- **порада ≠ межа:** понад пораду — лише число кольором попередження («36/30»), без труски й червоного; червоне з трускою — тільки жорстка межа. Кільце понад пораду прибрати: друге коло читається як завантаження, повне — як «36 O» (AE S152, огляд v3 → v4);
- **число — у фокусі з першого слова** (AE S153, В-402, пропуск Konst «кільце мертве»; було — від 75 %): кільце-частка на **слова** крокує раз на слово, і на довгій пораді крок менший за піксель-два (коло 16 px ≈ 44 px; порада 30 → 1,5 px, 60 → 0,7 px) — без числа рух не видно; кільце на **знаки** рухається щознаку. Поріг 75 % (GOV.UK `data-threshold`) — лише для поля без кільця, де число одне; поза фокусом — лише «понад». **На пораді рівно й понад кола нема** — «N/порада»: повне коло поруч з числом читалось як «60/60 O». Оголошення для зчитувача — `aria-live="polite"` після паузи, межа — з входу в поле.
- **причина поради — рядком у «i» поля** (родина `.info` + `.tip[popover]`, A116), не системною `title`: `title` недоступна з клавіатури й дотиком;
- **слово = є літера чи цифра:** `/[\p{L}\p{N}]+(?:['’ʼ\-][\p{L}\p{N}]+)*/gu`; тире «—» і «·» між пробілами — не слово, «м’ятний», «2-3» — одне. Лік за пробілами (`\S+`) у AE розходився в 28 з 43 описів, 2 ставали «понад» лише через тире (AE S152, замір 17.11.2026; Google Docs рахує тире словом, щодо Word джерела суперечать — беремо правило, яке людина порахує очима);
- **відмінок одиниці** — функцією (1 знак · 2–4 знаки · 5+ знаків), одне слово скрізь («знаків», не «символів»).

**Однорядкове поле шапки — той самий компонент у полі (AE S153), а відступ — під найширше число:** відступ рядкового поля, розрахований під «3», у назви з «48/60» дав накладання числа на текст — відступ = від рамки + найширше число (`N/межа`) + проміжок + кільце + проміжок до тексту (76 px проти 58); тоді довга назва — до 3 рядків меншим кеглем без прокрутки (шапка вища лише для довгих назв). Попередня ставка «число за полем без кільця» (S152) — відкинута: інший вигляд того самого компонента.

**Рух і життя:**
- підскок — раз, на переході «біля → понад»; рушій руху будиться **лише коли число змінилось**, на відкритті запису — одразу на місці (`settle`), без руху;
- **без `MutationObserver` на весь документ:** він будив рушій у спокої (1–3 кадри за 0,5 с, знайдено бісекцією) — лічильник чіпляється в тій самій перемальовці екрана (`LC.sync()` у `render()`), реєстр чистить мертві поля (практика: спостерігач на корінь — дорогий шаблон, addyosmani.com «Mutation Observers», 17.11.2026).

**Пастка заміру:** шапку з лічильником міряти **з видимою смугою прокрутки** (Windows-ПК) і з усім, що може стати поруч (чернетка, кнопки): без смуги прилад не бачив третього рядка назви, а він був і до порту (AE S152, Д5: зайвий `column-gap` порожньої колонки).

**Анти:** окремий лічильник на кожне поле · число поради в розмітці руками · червоне й труска на пораді · лічильник у `title` · лік слів за пробілами · спостерігач DOM на корінь заради лічильника · замір шапки без смуги прокрутки.

**Перевірка:** обхід продукту на справжньому білді з зубами на кожен пункт (`AE-Simulator:tools/stand/a3/cnt_walk_v1.py`, `CNT_INJECT`); порт ≡ примірці — `port_same` (`AE-Simulator:docs/shots/AE-ED_count/port_v4.json`).

*Джерела (17.11.2026):* GOV.UK Design System «Character count» (design-system.service.gov.uk/components/character-count: `maxwords`, поріг у відсотках, `aria-live="polite"`) · thewritelife «Word count in Google Docs» · wordcount.com «Do hyphenated words count as one word» · addyosmani.com «Mutation Observers» · mixmax.com «Precisely observing structural page changes». *Провенанс:* AE S151–S152, В-398 … В-401.

-----

## A125. Випадайки й меню з капсули шапки: форма вибору теми, меню «···», назва, висота капсули, скло, розмір і желе-рух — конструктор варіантів ✅

**Коли:** у шапці є капсула з кнопками («Тема», «···» тощо) і треба вирішити, що з'являється після дотику. Рецепт — карта варіантів, а не готова відповідь: кожну частину обирають окремо й комбінують (Konst 28.11.2026, EquipLens S48: «щоб ці напрацювання… ми не загубили… підгледіти, потім звіритися зі світом»).

| ряд | варіанти | що обрано й чому (iPhone XS) |
|---|---|---|
| **форма вибору теми** | Т1 сегмент з краплею · Т2 меню iOS з ✓ (вибір закриває) · Т3 три мініатюри екрана · Т4 капсула росте в панель · Т5 лише значки ☀ ☾ ◐ + підпис · Т6 тумблер «Як у системі» + Світла/Темна · Т7 без меню: дотик по колу + підпис 1,6 с · Т8 аркуш знизу | **Konst 29.11: Т4**, якщо рух вийде рідким і без ривків на телефоні; інакше **Т5** (не схоже на зроблене раніше); **Т2** — стабільний запас «з попередніх застосунків». Ставка агента була Т1 |
| **меню «···»** | а щільний аркуш · б плаваюча панель (відрив від низу, радіус 38, кант) · в картки + окрема «Закрити» (аркуш дій iOS) · г поповер під кнопкою · д поповер + часті дії плитками | **Konst 29.11: б (М2)**. Ставка агента була г (A90 🔒) |
| **назва меню** | без заголовка (як меню iOS з ⋯; кнопка однаково має ім'я для VoiceOver) · «Меню» · «Ще» · «Дії» · назва застосунку · «Інше» | Apple: кнопка «More», значок `ellipsis.circle`, сам значок не каже, що в меню. **Назва і пункти меню не погоджені** (Konst 29.11) — у примірці заглушка |
| **висота кнопок капсули** | 30 · 36 · 40 · 44 px (значок і радіус — у пропорції 30 → 17 → 11) | **Konst 29.11: 36** («40 і 44 — масивно, 30 — мілко»). Правило: видима висота ≠ ціль дотику — кнопка 36 з невидимим полем 44 |
| **скло панелей** | С1 щільне (полотно 86 %) · С2 GlassKit `.glass-menu` (білий 70 % / 14 %, розмиття 24) · С3 Liquid Glass «clear» (білий 36 % / 7 %, розмиття 14, насиченість 200 %, яскравий кант) | **Konst обрав С3** (28 і 29.11): «на темному класно… а на світлій… наче нічого не змінилося» → С4 = С3 + товщина на світлій (v3.2) |
| **розмір панелі, що росте** | Ш1 280 (75 % ширини, 18 % екрана XS) · Ш2 за змістом 200 · Ш3 шириною капсули (капсула — «голова», панель звисає з неї) | Konst 29.11: «чи не завелика… там 3 пункти». Ставка агента Ш3 — ≈ 7 % екрана, знак видно |
| **рух Т4** | Р1 чистий кліп 300 мс · Р2 желе м'яке · Р3 желе (капсула «ковтає» на закритті) | Konst 29.11: «плавно, наче вона рідка… як желе… як крапля по острівцю» |
| **«Закрити» в плаваючому аркуші** | Х1 суцільна · Х2 скляна на всю ширину · Х3 скляна компактна · Х4 ✕ у куті | Konst 29.11: «чомусь не скляна… до країв чи ні». Ставка агента Х2, альт. Х4 |

**Будова (головне, що не очевидно):**
- **Скло — це тіло і те, що під ним, разом.** Тон підкладки біля панелі (A124 Д) іде в парі зі склом: С1 — 92 %, С2 — 60 %, С3 — 25 %. Тіло 86 % над тоном 92 % — «біле на білому», не скло (вада v3, помітив Konst).
- **Скло на світлій над білою карткою лишається білим** — фізично правильно: колір проступає лише там, де під панеллю колір. Відчуття «рідкого» на світлій дає не прозорість, а кант, відблиск і заломлення краю. Заломлення `backdrop-filter: url(#svg)` з `feDisplacementMap` малює лише Chromium; Safari розбирає властивість і не малює нічого, тому `@supports` не рятує (dev.to «Liquid Glass on the web: 6 ways», 2026; WebKit bug 245510 — реалізація йде, у Safari не перевірено, 29.11.2026). Для iPhone-продукту — не опора.
- **Т4 «росте з капсули»:** панель стоїть у прямокутнику капсули, `clip-path: inset(…)` від форми капсули до панелі. На закритті панель іде **під** капсулу (z нижче) і тане за останні 120 мс — інакше ~150 мс порожньої капсули (знайдено на кліпі).
- **Один рух — одним механізмом.** Якщо в панелі є класовий перехід (`transform: scale(.25)`, `opacity: 0` поповера), а стиль панелі вперше рахується **до** того, як ти його вимкнув (будь-який `getBoundingClientRect()` у `place()`), перехід спрацює разом із кліпом — два рухи один проти одного (v3.1, видно лише покадрово). Рух, що веде скрипт, — лише WAAPI, класові переходи вимкнено.
- **Желе (v3.2):** форма — кліп пружиною з **критичним згасанням** (кліп не виходить за край елемента: переліт упирався б у стіну), ширина ω 30 випереджає висоту ω 21, 380 мс; **гойдання — окремо `transform`** (композитор): коли висота майже стала, scaleY 1,035 → 0,984 → 1 за 600 мс від центру капсули; вміст — драбинкою 22 мс, бо кліп сам відкриває рядки *(вада, EquipLens S59 04.12.2026, запис XS: край кліпу ріже слова — «тла», «мна» — і ріже рамку `.ph-g`, тож вона з'являється лише на повній формі; кандидати до вироку пристрою — рядки з ≥ 60 % площі й «форма чекає рядки» на закритті, рамка окремим шаром по кадрах кліпу: `EquipLens:lens/shots/DES-1_head/fit_head.js` ряди «Вміст» і «Рамка»)*. Закриття — вміст гасне 90 мс, форма назад (висота випереджає ширину), у Р3 капсула «ковтає» краплю (1,05 × 0,93 → 1). **Переривання:** дотик посеред відкриття закриває з поточної форми (читати обчислений `clip-path`).
- **`inset()` рушій пише скорочено**, як `margin` (Chromium: `inset(0px 0px 158px)`, коли лівий ≡ правому; `inset(0px round 22px)` у кінці) — розбирати 1–4 числа до `round` за правилом `margin`; розбір «завжди 4 числа» давав стрибок переривання на 15–52 px.
- **Пружина `linear()` у Safari — не для композитора:** анімації з нею йдуть головним потоком і скидають кадри, з `cubic-bezier` — ні (WebKit bug 312407, 04.2026; виправлення — прапорець у Safari TP, дати нема). Тому гойдання — ключові кадри `transform` з `cubic-bezier`, пружина — лише там, де головний потік і так малює (кліп).
- **Розмір панелі — за змістом, не за екраном:** три рядки не мають займати п'яту частину екрана (Apple: меню — за вмістом, не вище за вікно). Панель шириною капсули росте лише вниз — одна вісь руху, менше скла під кліпом на кадр.
- **Кнопка в скляній панелі:** власний непрозорий фон (`--surface`) робить її «не склом» (вада М2 v3.1). Скляна намистина в склі — тон 34 % / 9 %, кант і відблиск, **без другого `backdrop-filter`**; на світлій — тонкий холодний край, інакше біла на білому зникає. Аркуш iOS 26, що виріс з кнопки, «Скасувати» не має (закриває дотик повз), посеред екрана — має.
- **Поповер росте з кнопки:** `transform-origin` — центр кнопки відносно панелі, правий край — до капсули.
- **Тумблер — увесь рядок** (`role="switch"`, 48 px), не кульку 52×32 — та менша за поле дотику.
- **Ряд конструктора:** `grid-template-columns: … minmax(0,1fr) …` — з `1fr` і `nowrap` колонка розпирає сторінку вшир.

**Анти:** тіло скла кольору полотна 86 % над тоном 92 % · один «правильний» варіант замість рядів · заголовок меню «Ще», вигаданий агентом без вибору людини · пункти меню агента як погоджений зміст · стиснута до капсули панель над її значками · заломлення SVG як основа для Safari · кліп + класовий масштаб одночасно · пружина `linear()` на `transform` для Safari · панель на 75 % ширини для трьох рядків · непрозора кнопка в скляній панелі.

**Перевірка:** суддя на профілях пристроїв (A124 «Перевірка»): панель в екрані з полем 8 px, кнопки ≥ 44, шарів розмиття 4, вибір працює, тап по підкладці закриває, для кожного скла — тіло, фільтр, тон біля панелі; `--inject` — поповер за край. Зразок — `EquipLens:lens/shots/DES-1_head/shoot_head.js`. Рух — кліп `clip.py` (живий час, для Konst) і **покадрова плівка** `EquipLens:lens/shots/DES-1_head/film_head.js` (для агента: усі анімації на паузі, `currentTime` = t — кадр рівно в момент t; закриття — з замороженими таймерами сторінки); суддя покадрово: кадр 0 ≡ капсулі ±1,5 px, масштаб ≤ 5 %, закриття під капсулою, переривання без стрибка, зуб `--inject-grow` — вада v3.1. Перенесення в код — суддя `port_same` «примірка ≡ порт», рух «росте з капсули» — окремим предметом.

**Подивитись знову** (Konst: «щоб можна було у себе підгледіти»): примірка — тека `EquipLens:lens/shots/DES-1_head/` (опис, вибір і ставки — `EquipLens:lens/shots/DES-1_head/review_v3.md`, v3.2 — однойменний розділ; знімки — `light.webp` · `dark.webp` · `glass_light.webp` · `glass_dark.webp` · плівка руху `motion_v32.webp`). Зібрати на поточному білді: `python3 lens/shots/DES-1_scrim/make.py <тека> lens/shots/DES-1_head` → `npx wrangler@4 preview --name head --config <тека>/wrangler.toml`. На прийнятті накладка не видаляється — `git mv` в `archive/` продукту (`tools/claude-code/SHOTS.md` §5 «прийнято»), і тоді шлях тут оновлюється.

**Далі (відкрите):** вирок XS на желе Т4 (Ш3 · Р3) і С4 на світлій · назва й пункти меню — розмова з Konst · **крапля по капсулі** (Konst 28.11: як на табах острівця — желе-крапля GlassKit іде під кнопку, яку торкаєшся, і зникає в спокої) — `A124`-примірка не мала її, вона — вхід кроку порту EquipLens `Ф3-1д`.

**Зв'язок:** `A90` поповер ↔ аркуш · `A6` випадайка теми · `A124` підкладка · `A17`–`A21` аркуш · `A67` відгук на дотик · `Lens_glass_RECIPES.md` §6.4 `.glass-menu` · `Lens_glass_FINDINGS.md` §9a.

*Джерела (28–29.11.2026):* Apple HIG «Pull-down buttons» (кнопка More, `ellipsis.circle`) і «Context menus» (за вмістом, не вище за вікно) · WebKit bug 312407 (`linear()` пружина — головний потік) · developer.apple.com/forums/thread/803824 і Hacking with Swift «confirmationDialog and cancel» (аркуш з кнопки без «Скасувати» — спільнота) · WWDC25 Group Lab (Liquid Glass regular / clear) · dev.to «Liquid Glass on the web: 6 ways» і logrocket «Liquid glass effects in CSS and SVG» (SVG-заломлення — лише Chromium) · WebKit bug 245510.

## A135. Щит керування: чернетка → смуга «Застосувати» → тост «Повернути» ✅ (QR Lens v20, 22.12.2026; телефон: дати — ✅ 22.12, Konst «наче все працює»; щити «Іконка» v21 і «Про застосунок» — ✅ 23.12, «все працює, як ти описав»)

**Тригер.** Нижній шіт адмінки, де власник міняє те, що **одразу бачить команда**: перемикачі, повзунки, дати, набори.

**Симптом (Konst, iPhone, 22.12.2026, щити «Оформлення» й «Іконка»):** «я можу випадково натиснути» — перемикач «Вимк / Увімк» писав у прод з першого дотику, а маленька ✓ стояла впритул між темою і ✕; дату можна було поставити, але не скинути; після «прибрати» з'являлась велика кнопка «Повернути» на весь ряд.

**Навіщо:** власник керує з телефона, на ходу; щит мусить пробачати дотик, а не вимагати обережності. **Коли не треба:** налаштування, яке бачить лише сам власник, — звичайний перемикач без смуги.

**Рішення — одна модель запису на весь щит.**
1. **Усе в щиті — чернетка.** Жоден перемикач нічого не надсилає. Прев'ю показує чернетку, рядок стану в шапці — те, що в команди **зараз**. Дві правди видно поруч і не плутаються.
2. **Записує лише смуга внизу** — «Скасувати · <дія словами>». З'являється, коли чернетка відрізняється від записаного, і зникає, коли повернув як було. Напис називає наслідок: «Вимкнути у команди», «Запланувати з 24.12», «Зберегти дату» — не «ОК» і не ✓. Світ: contextual save bar (shopify.dev, 22.12.2026).
3. **Перші 350 мс смуга не бере дотик:** вона виростає там, де щойно був палець.
4. **Після запису — тост «Вимкнено · Повернути · ✕»** з кільцем, що тане 8 с. «Повернути» — новий запис попереднього стану, не «скасування запиту». Діє, лише поки на сервері ще той стан, що записала ця дія: хтось зберіг новіше з іншого телефона — тост каже «Уже змінено» й не пише; звірка й запис — однією дією сервера (`A142`, «Повернути»), інакше між ними встигне чужа зміна (у QR Lens цього захисту нема — керує одна людина; зауваження Sol, 22.12.2026). Питання «ви впевнені?» нема: дія відворотна (`A108`). Сам тост — каркас `A142` (`act`, `data-x="ring"`).
5. **Шапка:** назва й короткий стан · тема однією круглою кнопкою · ✕. Між круглими — 12 px, ціль 44 px. Дії запису в шапці нема, тож промах повз ✕ — лише зміна теми.
6. **Збій:** стан у шапці не бреше, смуга лишається — можна натиснути ще раз; текст каже, що не змінилось.
7. **Другорядне керування не займає висоту щита.** Назва набору, кошик, «оновити» потрібні зрідка — рядок відкривається **поверх** списку повторним дотиком по вже обраній плитці й не зсуває нічого під пальцем (Konst 22.12: рядок назви «обмежує мені висоту щита» → +52 px списку, зсув 0 px; прийнято 23.12). Не для дії, яку шукають щоразу: повторний дотик не видно, про нього кажуть один раз.

**Чому тост, а не рядок:** прибирання не зсуває розкладку під пальцем. Де ставити — над прев'ю, не над керуваннями. **Застереження світу (пошук 22.12.2026):** частина дизайн-систем не дозволяє повідомленню з дією зникати самому (ICDS toast; Flutter — `persist` за замовчуванням), бо не всі встигають. Тому обов'язково: відлік стоїть, поки палець, фокус чи VoiceOver на тості або вікно сховане; `role="status"`; за «менше руху» кільце стоїть, а число секунд іде. Втрата справді болюча — не тост, а кошик із відновленням.

**Код (порт — чотири функції `window.zvSh`, `QR-Lens:tools/QR_Lens_zvit_template.html`):** `dp` / `dwire` / `dset` — кнопка дати (`A113`) · `bar(щит, {on, go, busy, done, undo})` · `toast(вузол, текст, повернути)` · `themeBtn` / `flip`. Смуга — `position:absolute` унизу рами, `inert` у спокої, тіло отримує нижній відступ на її висоту. Відлік — один таймер, що рахує залишок (`hold` ставить на паузу і число, і `animation-play-state` кільця): `setTimeout` на 8 с паузи не має.

**Складності.**
- **«Чи є зміни»** — порівняння нормалізованих значень (порядок ключів, типові замість порожніх, прострочена дата → нова типова), інакше смуга висить без причини або не з'являється.
- **Записане `on:true` з минулою датою — для команди вимкнено:** перемикач показує те, що бачить команда, а не поле запису.
- **Правки під час запису** не затирати відповіддю сервера: брати її лише, коли чернетка та сама, що пішла.
- **Дві головні кнопки одночасно** (нагадування вгорі + смуга внизу): верхня стає другорядною.
- **Прев'ю справжнім застосунком у рамці — чиста сцена** (Konst 22.12.2026): рамка має своє сховище й не питає сервер, тож не знає, що команда зараз бачить, а чого ні. У «Оформленні» QR вискочило табло «Вітаємо», вимкнене в проді, і зсунуло все, що оцінюють. Режим прев'ю показує лише предмет щита; решту тимчасового (табла, підказки, запити) гасить сам застосунок за міткою режиму (`?fx=preview`), тест — `QR-Lens:tools/qr_push_ui_test.mjs`.
- **Щит з'являється раніше, ніж продукт навчився** (QR Lens `QRL-28`, 22.12.2026): адмінка вже має плитки, а сайт команди ще старий. Рамка прев'ю мусить відповісти рукостисканням (`{qr:'about-pv', n: 8, …}`: скільки виглядів уміє); мовчить 8 с — вікно каже, що зробити («Натисни «Оновити сайт»»), плитки сплять, запису нема. Запізніла відповідь щит оживляє. Без цього Konst записав би вибір, якого ніхто не покаже.
- **Вікно прев'ю сталої висоти:** варіанти різні на зріст, тож продукт один раз міряє всі й каже найбільшу — інакше плитки їдуть з-під пальця. Низький екран — вікно ≤ 44 % його висоти.
- **Телефони беруть вибір не миттєво** (у QR Lens — раз на 10 хв, при відкритті): шапка каже «Обрано: …», не «бачить команда зараз» (Sol, 22.12.2026).
- **320 px:** назва, перемикач, тема і ✕ в одну шапку не вміщаються → перемикач — перший рядок тіла.

**Перевірка.** `QR-Lens:tools/qr_icon_ui_test.mjs`, випадки 9–12; зуби: `direct` (перемикач пише одразу), `guard` (смуга бере дотик одразу), `rebuild` (поле дати перебудовано). **Анти:** змішана модель — перемикач пише сам, а решта через ✓ · ✓ без слів у прод · модальне «впевнені?» на відворотне.

**Іспит рецепту:** 22.12.2026 — разом з `A134`, підсумок там.

## A136. Пульт сповіщень: власник сам пише команді й керує тим, що шле робот ✅ (QR Lens `QRL-14`)

**Тригер.** У продукту є команда з пушем (`A111`) і табло (`A112`), і власник хоче говорити з нею сам: одразу, за планом, своїми словами — і вирішувати, що система шле без нього.

**Навіщо:** без пульта кожне слово команді йде через агента, а автоматика шле те, чого власник не бачить. **Коли не треба:** команди з пушем нема — досить `A112`.

**Звідки.** `QRL-14`, CC-11…CC-21 (13.10–06.12.2026), десятки вироків телефона; план і вади дослівно — `QR-Lens:lens/QR_Lens_PULT_PLAN.md`. Тут — каркас для нового продукту.

### A136.1 · Модель у голові власника (помилились двічі — почати звідси)

- **Два джерела, не чотири перемикачі:** «від мене» і «від робота». Спершу робота сховали за дзвоником поруч із «Тест / Команді» і «Табло / Пуш» — власник не розумів, що де.
- **Два канали:** **табло** — картка в застосунку, живе до дати, можна змінити й зняти; **пуш** — прийшов і все: доставлений **не редагується** (Android замінить за тегом, iPhone покаже новий рядок). Сказати це словами біля кнопки.
- **Режим «Тест / Команді»** — за адресатом, старт — «Тест». Перехід до «Команді» — з підтвердженням, назад — без. **Режим записується в план у мить планування:** тест-план ніколи не піде команді, навіть якщо режим потім перемкнули. Робота режим не стосується — це мусить бути видно.

### A136.2 · Петля одного повідомлення

чернетка → **прев'ю справжнім застосунком у рамці** (текст міняється, поки друкуєш; копія стилів розійшлася б за тиждень) → «Спершу мені» (пуш лише на телефон власника) → «Надіслати N» або «Запланувати» → живе (змінити · зняти · показати знову) → згасло → історія. Кожен крок має зворотний.

### A136.3 · Дані й сервер

| ключ KV | що | чому так |
|---|---|---|
| `cfg:notify` | режим, останній підпис і мітка | старт — `test` |
| `board` | одне живе табло `{id, e, t, s, sig, exp, until}` | той самий `id` — правка помилки не повертає табло тим, хто закрив; «показати знову всім» — новий `id` |
| `plan` | до 10 записів `{id, kind, at, mode, …, exp}` | cron раз на хвилину; **спершу прибрати з черги, потім слати** — без дублів; ціна свідома: воркер упав між цими двома діями — повідомлення загублено, тож запис «пропало / надіслано» — в історію, і власник бачить, що не пішло (нагадування команді двічі гірше, ніж раз не дійти; потрібна гарантія — стан `sending` з часом і повтор); запізнення понад 6 год — «пропущено», не слати |
| `cfg:auto` | лише відмінне від типових слів `{ключ: {on, t, s}}` | каталог слів — у коді; «як було» = стерти запис |
| `log:notify` | останні дії; у рядку пуша — `n` прийнято, `bad` відмовлено, `why` причина | одна історія: своє й робота; рядок — за відповіддю служби (`A111` п. 6), не за наявністю підписки |
| `push:bad:sub` · `push:bad:team` | остання розсилка, якої не прийняв ніхто | позначка «пуш не прийнято» на головному екрані; окремі ключі — cron і рука власника не стирають одне одного |
| `sub:*` · `team:*` | підписки власника й команди | різні префікси — тест фізично не дістане команду |

**Запобіжники сервера (клієнту не вірити):** Origin і JSON · межі довжини (заголовок ≤ 30, текст ≤ 100 разом з підписом) · незаповнена `{змінна}` → відмова · тихі години 9–20 за поясом команди → «заплануй на 9:00» · другий пуш за день → питання, не заборона · тривоги (збій даних, збій збірки) — `lock`: вимкнути не можна.
**Версію «хто останній» на KV не звіряти:** узгодження до ~60 с дає хибне «змінено в іншому вікні» (вирок телефона 15.10).

### A136.4 · Те, що шле робот

Каталог: ключ → коли, кому, типові слова, дозволені змінні з прикладом, `lock`. Власник бачить усі групами (пуші команді · табло команді · пуші мені · тривоги), вмикає вимикачем і править слова; прев'ю підставляє приклад замість змінної. Вимкнув → тиша без доганяння минулого. Нова автоматика продукту = рядок каталогу, інакше власник отримує те, чим не керує. Команді — лише подія для неї, не відкат і не збій.

### A136.5 · Складності iPhone, що коштували раундів

Дата й час — `A113` (зразок кнопки — саме пульт) · iOS шле `resize`, коли ховає адресний рядок → прев'ю перераховувати лише на відкритті й зміні ширини · курсор ставиться **після** `click`: зсув розкладки на фокусі кидає його не туди → стискати прев'ю через 120 мс після `click` · iOS рве `fetch` одразу після `visibilitychange` → пауза 800 мс · `sendBeacon` відповіді не дає — табло доставляти через `fetch` · зняте табло зникає не миттєво: казати «за хвилину».

### A136.6 · Порт у продукт

`A111` (підписка, ключі, cron, пробний пуш) → `A112` (табло в застосунку, черга видів) → маршрути `/api/notify*` і ключі з таблиці → щит «від мене» з режимом «Тест» → план → робот. Смоук писати **першим**, і перший випадок — «тест-план ніколи не чіпає команду». Нові налаштування команді — за `A135`.

**Перевірка.** `QR-Lens:admin/smoke.mjs` (режими, план, години, день, каталог; зуби `planmode`, `plandup`, `testshow`, `autooff`) · `QR-Lens:tools/qr_push_ui_test.mjs` (табло, чужа рамка — тиша). **Світ (пошук 22.12.2026):** пробна відправка на один пристрій з редактора — стандарт (docs.customer.io «Send test»); лічильник довжини рахувати **після** підстановки змінних (braze.com «Push best practices»). **Анти:** прев'ю-копія замість справжнього застосунку · один список підписок на тест і команду · автоматика поза каталогом · «Надіслати» без числа отримувачів.

**Іспит рецепту:** 22.12.2026 — разом з `A134`, підсумок там.

## A141. Рядки в картці й списку: між ними розріз, рядок під пальцем западає · вигляд ✅ iPhone, каркас ✅ збірка · 🧪 iPhone (Світло УЗ 0.1.108–0.1.110; Konst 27.12.2026: «розрізи виглядають класно, як на світлій, так і на темній. Втоплення працює класно»)

**Тригер.** У картці кілька рядків один під одним (налаштування, адреса, меню, список записів), між ними лінії, і рядок можна натиснути. Або: «підсвітка ламається об лінію», «лінія впирається в край», «забагато рисок».

**Навіщо.** Розріз каже «це різні рядки», підсвітка — «ось цей, під пальцем». Вони не сперечаються, бо мають кожен своє місце: підсвітка відступає від межі рядка на 4 px і розрізу не торкається. Тому розріз **стоїть завжди**. Гасити лінії під дотиком пробували (0.1.107) — не брати: лінія гасне 180 мс, а короткий дотик триває ≈ 80, тож вона не зникає, а блимає (Konst 27.12: «при короткому тапі вони не зникають взагалі, а просто блимають»).

**Коли не треба.** Рядок лише показує й нічого не робить → натиску нема, западати нічому; «поточний / вибраний» там — вага тексту чи знак, **не плашка** (`A93`: стан ≠ кнопка; Konst того ж дня відкинув теплу плашку на рядку «зараз»: «наче ти створив картку… ніби можна натиснути»). Рядків понад 7 — спершу питання, чи це не таблиця (окремо `ui_lint` №29 попереджає від 6 рядків, коли в ≥ 80 % рамка знизу на всю ширину).

**Звірено з рецептами:** `A65` / `A51` — звідки мова «втоплене» (тут вона в розрізі й на мить дотику) · `A66.1` — у темній обране тримає тон, не тінь · `A67` — сам відгук на натиск і JS-клас, бо `:active` на iOS гасне пізно · `A93` — стан ≠ кнопка · `A108` — розділювач між двома діями в ряд (вертикальний), тут — між рядками. Про лінії між рядками рецепта не було (шукав: розділювач, дивайдер, divider, separator, hairline, шеврон).

### A141.1 · Чим розділити рядки — вибір

| вигляд | клас у каркасі | бери, коли | не бери, коли |
|---|---|---|---|
| **Розріз** — 2 px: темний верх, світлий низ, кінці тануть на 9 % | типово | картка має товщину (скло, тінь, западина): поверхня ніби надрізана | пласка картка без тіні — розріз читається як брудна лінія |
| **Лінія** — волосина 1 px з полями з обох боків | `flat` | пласка картка без глибини | поруч є втоплене чи підняте: лінія випадає з мови матеріалу |
| **Проміжок** — рядки окремими плитками, лінії нема й у спокої | не тут | рядки незалежні: різні дії, їх можна міняти місцями | рядки — частини одного цілого (місто → вулиця → будинок): розпадеться зв'язок |
| **Нічого** — лише відступ | прибери `li+li::before` | рядки однорядкові й короткі, відступ ≥ 12 px | у рядка два поверхи тексту: межі зливаються |

Світ (пошук 26.12.2026): Material — розділювачі ощадно, для груп, не для кожного рядка; альтернатива — повітря (m1.material.io/components/dividers); сусідні лінії гасять через `:has()` (Smashing Magazine, 2023); «сегментований» список Material 3 — без ліній, з проміжками.

### A141.2 · Каркас вигляду й натиску — змінні свої, дії рядків підключаєш сам; `scrolls` дає лише паузу, прокрутку задає твій контейнер

```html
<style>
:root{color-scheme:light dark;--lin-ink:#1b231d;--lin-sub:#56645a;--lin-accent:#41740c;
 --lin-card:#f7f9f1;--lin-edge:#4a624a38;
 --lin-line:#4a624a2e;--lin-dark:#2a443042;--lin-light:#fffffff2;
 --lin-sunk:linear-gradient(180deg,#d3dfc0,#e3ecd4);--lin-sunk-shade:inset 0 2px 4px #2a443038}
@media(prefers-color-scheme:dark){:root{--lin-ink:#eef5ea;--lin-sub:#a9bcae;--lin-accent:#c9ea78;
 --lin-card:#16291f;--lin-edge:#cfe9d02b;
 --lin-line:#dff3da24;--lin-dark:#020809a6;--lin-light:#e6ffe326;
 --lin-sunk:linear-gradient(180deg,#26382c,#3a5038);--lin-sunk-shade:inset 0 2px 5px #020809b8}}
.lin{--gap:4px;--r:18px;--side:14px;list-style:none;margin:0;padding:0;border:1px solid var(--lin-edge);border-radius:var(--r);background:var(--lin-card);overflow:hidden}
/* розріз — власність нижнього рядка; поля з обох боків однакові; стоїть завжди, переходів не має */
.lin>li+li::before{content:"";display:block;height:2px;margin-inline:var(--side);background:linear-gradient(var(--lin-dark) 50%,var(--lin-light) 50%);-webkit-mask:linear-gradient(90deg,#0000,#000 9% 91%,#0000);mask:linear-gradient(90deg,#0000,#000 9% 91%,#0000)}
.lin.flat>li+li::before{height:1px;background:var(--lin-line);-webkit-mask:none;mask:none}
/* чужий загальний стиль (li, li::before, button) у картку не протікає */
.lin>li{margin:0;padding:0}.lin>li::before{content:none}
.lin-row{transition:none;border-radius:0;position:relative;isolation:isolate;display:flex;align-items:center;justify-content:space-between;gap:10px;box-sizing:border-box;width:100%;min-height:56px;margin:0;padding:8px var(--side);border:0;background:none;color:var(--lin-ink);font:650 17px/1.25 system-ui,sans-serif;text-align:start;-webkit-tap-highlight-color:transparent;touch-action:manipulation}
.lin-row small{display:block;color:var(--lin-sub);font-size:13px;font-weight:600}
/* западає підкладка, не кнопка: текст стоїть, кут підкладки = кут картки − поле − рамка */
.lin-row::before{content:"";position:absolute;z-index:-1;inset:var(--gap);border-radius:calc(var(--r) - var(--gap) - 1px);background:var(--lin-sunk);box-shadow:var(--lin-sunk-shade);opacity:0;pointer-events:none;transition:opacity .22s ease}
.lin-row:is(.is-pressed,[data-now])::before{opacity:1;transition:opacity .06s ease}
/* список, який гортають: чекаємо 50 мс — палець, що лише почав гортати, рядка не засвічує */
.lin.scrolls .lin-row.is-pressed::before,.lin.scrolls .lin-row.is-pressed::after{transition-delay:.05s}
/* щойно змінений рядок: 0,4 с стоїть, 0,7 с тане */
.lin-row.is-fresh::before{animation:lin-fresh 1.1s ease-out}@keyframes lin-fresh{0%,36%{opacity:1}}
.lin-row::after{content:"";flex:none;width:20px;height:20px;background:var(--lin-accent);-webkit-mask:var(--chev) 50%/contain no-repeat;mask:var(--chev) 50%/contain no-repeat;transition:transform .22s cubic-bezier(.3,.75,.25,1);
 --chev:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23000' stroke-width='2.3' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M9.5 6.6c1.9 1.6 3.4 3.1 4.6 4.7.4.5.4 1 0 1.5-1.2 1.6-2.7 3.1-4.6 4.7'/%3E%3C/svg%3E")}
.lin-row:is(.is-pressed,[data-now])::after{transform:translateX(3px)}
.lin-row:focus-visible{outline:2px solid var(--lin-accent);outline-offset:-5px;border-radius:var(--r)}
@media(prefers-reduced-motion:reduce){.lin-row::before,.lin-row::after{transition-duration:0s!important;animation-timing-function:step-end!important}}
@media(forced-colors:active){.lin>li+li::before{background:CanvasText}.lin-row::after{background:ButtonText}}
</style>
<ul class="lin">
 <li><button type="button" class="lin-row"><span><small>Місто</small>Вигадане</span></button></li>
 <li><button type="button" class="lin-row"><span><small>Вулиця</small>Зоряна</span></button></li>
 <li><button type="button" class="lin-row"><span><small>Будинок</small>12</span></button></li>
</ul>
<script>
// натиском керує лише клас: :active на iPhone тримається й тоді, коли палець уже гортає (WebKit 221366)
// один раз на сторінку, для всіх списків; другий палець і права кнопка миші чужого рядка не чіпають
{let row=null,id=0,x=0,y=0;const off=()=>{row?.classList.remove('is-pressed');row=null},mine=f=>e=>{if(row&&e.pointerId===id)f(e)};
document.addEventListener('pointerdown',e=>{if(row||e.button)return;row=e.target.closest?.('.lin-row');id=e.pointerId;x=e.clientX;y=e.clientY;row?.classList.add('is-pressed')});
for(const t of ['pointerup','pointercancel'])addEventListener(t,mine(off));addEventListener('blur',off);
document.addEventListener('pointermove',mine(e=>{if(Math.hypot(e.clientX-x,e.clientY-y)>10)off()}));}
// вибір веде далі: рядок лишається втопленим, доки екран не піде; перехід скасовано чи список ховаємо для повторного показу — linNow(null, список)
function linNow(r,list=r.closest('.lin')){for(const n of list.querySelectorAll('[data-now]'))delete n.dataset.now;if(r)r.dataset.now=''}
// повернулись зі зміною: рядок показує себе й тане
function linFresh(r){delete r.dataset.now;clearTimeout(r.linT);r.classList.remove('is-fresh');void r.offsetWidth;r.classList.add('is-fresh');r.linT=setTimeout(()=>r.classList.remove('is-fresh'),1100)}
</script>
```

### A141.3 · Порт у продукт — покроково

1. **Матеріал — з продукту, не звідси.** `--lin-card`, `--lin-edge` — твоя картка; `--lin-sunk` — твій «well» (`A65`) з відтінком акценту; `--lin-accent` — твій. Темна тема — свої числа: там рядок **світлішає тоном**, тінь лише допомагає (`A66.1`). `:root` і `prefers-color-scheme` у каркасі — демо: у продукті змінні живуть на списку, темні — під перемикачем теми продукту, `color-scheme` не чіпай.
2. **Відгук продукту вже є** (`A67`, свій клас натиску) — не додавай другого: заміни `.is-pressed` своїм класом усюди, а з `<script>` лиши тільки `linNow` і `linFresh`. `:active` у стилі не дописуй: він живе сам по собі й не гасне, коли палець поїхав гортати. Рядок має свій `scale` чи `translate` на натиск — прибери: западає підкладка, а кнопка стоїть.
3. **Між рядками є ще вузли** (`<label>`, схований `<select>`, повідомлення) — `+li` до наступного рядка не дістане. Перевір очима саме **нижню** лінію: верхня стоїть і так. Ліки — загорнути рядок з його вузлами в один елемент. Рядки ховаються — став `hidden` на сам `li`, а розріз малюй `.lin>li:not([hidden])~li:not([hidden])::before`: інакше перший видимий дістане зайву лінію зверху.
   **`::before` рядка вже зайнятий** позначкою — підкладку віддай внутрішній обгортці. Зайнятий підсвіткою або рядок — `<label>` з перемикачем — розріз малюй тлом рядка, без псевдоелемента (так у «Сповіщеннях» 0.1.110):
   `background:linear-gradient(90deg,#0000,var(--lin-dark) 9% 91%,#0000) 50% 0/calc(100% - 22px) 1px no-repeat,linear-gradient(90deg,#0000,var(--lin-light) 9% 91%,#0000) 50% 1px/calc(100% - 22px) 1px no-repeat`. Тоді стан рядка міняй лише `background-color`: коротке `background` зітре розріз, і він блимне. Підкладці такого рядка — `inset:6px 4px 4px`: розріз займає в ньому перші 2 px.
4. **Лінія зараз — `border-bottom` чи `border-top` рядка** — перенеси в `li+li::before`: рамка ходить від краю до краю, а розрізу треба поля й танучі кінці.
5. **Рядок міняється, коли з нього повернулись** (вибрали нову вулицю): `linFresh(рядок)` — та сама підкладка ще 0,4 с і згасання 0,7 с; людина бачить, що саме змінилось.
6. **Список, що гортається** (вулиці, міста) — клас `scrolls`: пауза 50 мс. Вибір, що веде далі, лишає рядок втопленим — `linNow(рядок)` першим у твоєму `click`, доки екран не піде (наступного екрана нема — не клич): між відпусканням і вибором нема проблиску, і навіть дотик на 70 мс устигає проявитись. Не перейшли (нема мережі, скасували, збій) або список ховаєш, щоб показати знову, — `linNow(null, список)`.
   ⚠ Перемикач `<input type="checkbox" switch>` у списку, що гортається: палець, який почав рух на ньому, на iPhone не гортає, а перемикає (bugs.webkit.org 321591, 12.08.2026) — бери звичайний `checkbox` зі своїм виглядом.
7. **Обране в довгому списку** — першим рядком, один раз, під ним той самий розріз; решта — у звичному порядку. У пошуку порядку не міняй (Konst 27.12: «відкриваєш вікно, то не видно, що вибрано, треба гортати»). Обране в спокої — вага тексту й галочка, не плашка.

**Відгук за часом** (замір `svitlo-uz:tools/shots/address-steps.mjs`, рушій Chromium):

| жест | що бачить око | числа |
|---|---|---|
| короткий дотик ≈ 70 мс | рядок устиг западти й так і лишився до переходу | поява 60 мс (у списку + 50 мс паузи), пік 0,91 |
| довгий дотик | западає й тримається, відвів палець — тане | 1,00 весь час, згасання 220 мс |
| повів гортати одразу (рух з 24-ї мс) | рядок не засвітився | 0,00: рух понад 10 px скасовує раніше, ніж мине пауза; потримав і тоді повів — підкладка вже видна й тане |

### A141.4 · Складності, що коштували раундів

- **Лінія, що гасне під пальцем, блимає** — дотик коротший за згасання. Рух, довший за жест, не дограє: або він коротший за 80 мс, або його нема.
- **Підсвітка миттєвим `background`** — у списку спалахує на кожному гортанні й гасне ривком; градієнт не вміє переходу. Ліки — підкладка `::before` з `opacity`.
- **`::before` потрібен і розрізу, і підкладці** (розріз під обраним рядком) — розріз віддай `span` усередині, лише поза пошуком і коли нижче є ще рядок: `.has-lead [aria-current]:not(:last-child)>span::before`.
- **Поле лише ліворуч** (як у системних списках iOS): коли праворуч лінія впирається в край картки, а підсвітка заокруглена, — «переламано». Поля однакові.
- **Світла нитка по краю втопленого**: `border` лишається поза `inset`-тінню → у втопленого `border:0`, поле дає `inset` підкладки.
- **Обвід `0 0 0 1px` «щоб було видно»** — кант; глибину дають тон і тінь (Konst, раунд 33: «без кантів»).
- **Сірий прямокутник поверх твого западання** — системна підсвітка дотику; вимкни її на самому рядку (каркас уже має); на `:root` — лише за умовою `A24`.
- **`:active` на iOS тримається після дотику й вмикається посеред гортання** — тому в каркасі його нема: клас, `pointercancel` і поріг 10 px.
- **Рядок без `type="button"`** усередині форми надсилає її на дотик.

**Перевірка.** `node tools/claude-code/ui_lint.mjs <сторінка> --state "…"` — №50: «лінія в підсвітці» — видима лінія за ≤ 1,5 px від підсвітки: ✗ за радіуса від 6 px чи різних полів, інакше ⚠ (розрізу, намальованого тлом рядка, і рядків після 12-го не бачить — очима) і «лінія до краю» ⚠ (поле лише з одного боку); натискає кожен рядок сам, в обох темах; на розрізі з відступом 4 px чисто. Збірка рецепта — `python3 tools/claude-code/cookbook_build.py run A141` (тест — `kernel/cookbook/build/A141.mjs`). Очима: середній рядок (дві лінії), перший (кут картки), останній. Пристрій: палець поклав і повів гортати — рядок мусить відпустити.

**Анти:** підсвітка від краю до краю з прямими лініями поруч · плашка на рядку, що нічого не робить · лінії й проміжки в одній картці разом · шеврон у колі на кожному рядку («надто гучні», Konst 26.12): тиха дужка, а на дотик вона подається вперед на 3 px.

**Готовий код:** каркас вище — він і є кодом (`A141.2`); жива реалізація — `svitlo-uz:site/public/releases/0.1.110/style.css` (`.address-card`), `svitlo-uz:site/public/releases/0.1.110/address-steps.css` (`.step-rows`) і `svitlo-uz:site/public/releases/0.1.110/push-window.css` (`.nw-set`, розріз тлом), код лише зразок.

**Іспит рецепту:** 02.01.2027 · Sonnet, сліпа збірка (порожня тека, лише цей текст) · складене працює, прийнято 4 з 26 за чотири збірки: чужий загальний стиль протікав у рядки (поля, «•», перехід) — каркас тепер боронить сам. 27.12.2026 — збірка дослівно з тексту: 16 перевірок, 17 вад із 17 спіймано; аудит Sol (gpt-6.2-sol · medium) — `reviews/xreview/2026-12-27_аудит-рецепта-a141-і-нової-редакції-a24.md`, 11 зауважень, прийнято 10 · частково 1, усі внесено; другий, цілий — `reviews/audit/2026-12-27_a141-аудит-з-підсиленням.md`: 14 із 14 (один рядок на два пальці, повторна підсвітка, друга копія скрипта). Не заміряно: пауза й утримання на самому iPhone — у продукті вони зі своїм класом, каркас з `linNow` на телефоні ще не був.

## A142. Тост: повідомлення, що з'являється вогником, показує стан знаком і саме йде ✅ машина · 🧪 iPhone (Світло УЗ 0.1.111; вигляд обрав Konst 27.12.2026, раунд 49; темп і тінь на телефоні ще не прийнято)

**Тригер.** Треба коротко відповісти людині: «скопійовано», «збережено», «немає інтернету», «вимкнено · повернути». Або: «тост вискакує різко», «знак вилітає за край», «незрозуміло, скільки йому лишилось», «огроменна кнопка „Повернути“».

**Навіщо.** Один компонент на всі короткі відповіді застосунку: людина з першого погляду бачить **що сталося** (знак і колір), **скільки є часу** (світло в хрестику спадає) і **що можна зробити** (одна дія). Тут зібрано все про тости: `A59` (найпростіший тост) і `A135` п. 4 (коли потрібне «Повернути») ведуть сюди.

**Коли не треба.** Стан, який триває (нема мережі, стара версія) і має лишатись на очах, — рядок у самому екрані (`A93`) · помилка поля — під полем · рішення «так чи ні» — кнопки на місці (`A108`) · відповідь видно й так (перемикач уже перемкнувся) — мовчи. Світ обережний: Primer радить тостів уникати, бо частина людей їх не встигає прочитати ([primer.style/accessibility/toasts](https://primer.style/accessibility/toasts/), 27.12.2026). Тому правило: **що сказав тост, те має бути видно й без нього**.

**Звірено з рецептами:** `A59` — попередній тост, текст без знака; лишився в A142.1 рядком «Найпростіший тост» (1,9 с) · `A135` — модель «чернетка → запис → Повернути», звідти 8 с і правило «на сервері ще мій запис» · `A108` — підтвердження на місці · `A93` — стан, що триває · `A109` — край прокрутки, тост над ним · `A67` — відгук на натиск: свій клас замість `:active` · `A124` — вікна й підкладка.

### A142.1 · Що обрати

| питання | варіант | бери, коли | не бери, коли |
|---|---|---|---|
| матеріал | **«Відтінок»** `data-mat="tint"` — успіх зелений, помилка тепла, новина нейтральна | типово: стан видно боковим зором | у продукті кольори станів уже зайняті іншим змістом |
| | **«Скло»** `data-mat="glass"` — тіло однакове, стан каже лише знак | тостів багато, екран строкатий | знак дрібний чи без бейджа |
| хрестик | **«Ямка»** (типово, обрано Konst) — світло у втопленому кружку спадає | хрестик мусить читатись як кнопка | — |
| | **«Кільце»** `data-x="ring"` — дуга тане довкола | є «Повернути»: межу часу видно найкраще — **з дією каркас вмикає його сам** | поруч уже є кругові індикатори |
| | **«Тане сам»** `data-x="melt"` — гаснуть риски хрестика | найтихіший екран | час важливий: відлік майже непомітний |
| | **«Шибки»** `data-x="panes"` — чотири світні плитки гаснуть по черзі | у продукті є мотив плиток, вікон, сітки | строгий робочий інструмент |
| обсяг | заголовок · заголовок + уточнення · з однією дією · короткий (`brief`, 3,2 с) | «що сталося» — заголовок, «що далі» — уточнення | двох дій у тості нема: це вже вікно |

**Найпростіший тост** (службове «збережено» в маленькому інструменті, без знака, хрестика й відліку) — той самий каркас не потрібен: текст у плашці, `opacity` і зсув 20 px за 0,2 с, `clearTimeout` перед новим таймером, `pointer-events:none`, 1,9 с — і лише для двох-трьох слів: довше не встигнуть прочитати. Так живе Drive Lens (`A59`).

### A142.2 · Каркас — готовий, у продукті міняються змінні й знак

```html
<style>
:root{color-scheme:light dark;
 --tst-ink:#1b2a20;--tst-sub:#43534a;--tst-mark:#3c5a3c;--tst-paper:#f4f8ea;--tst-glint:#fff;--tst-foot:#6b87552b;
 --tst-body:linear-gradient(158deg,#fffffbe6 0,#f3f8eae0 46%,#dfeccfe4 100%);--tst-good:linear-gradient(158deg,#fbffe4ec,#e6f4b8e6 55%,#d2e996ea);--tst-bad:linear-gradient(158deg,#fff8f2ee,#fbdccfe8 55%,#f4c3b4ea);
 --tst-near:0 1px 2px #20332133,0 3px 7px -1px #2033212e;
 --tst-pit:#5b7a3f24;--tst-pit-in:inset 0 1.5px 3px #2f4a2038;--tst-time:#a6cf48;--tst-time-on:.7;
 --tst-off:#46606f;--tst-lit:#ffc65c;--tst-frame:#fdfefa;--tst-drop:0 0 2px #2a443059,0 1px 3px #21332333;--tst-ok:#4f7d17;--tst-ok-ink:#fff;--tst-no:#b8412f;--tst-no-ink:#fff;--tst-no-mark:#8c3528;--tst-no-pit:#a4483a24;--tst-pane:#ffc65c}
@media(prefers-color-scheme:dark){:root{
 --tst-ink:#eef5ea;--tst-sub:#d6e2d9;--tst-mark:#cfe6cf;--tst-paper:#22342c;--tst-glint:#e9ffe04d;--tst-foot:#02080a66;
 --tst-body:linear-gradient(152deg,#4a635af0 0,#2b413bea 48%,#1f312eee 100%);--tst-good:linear-gradient(152deg,#4e6739f6,#365032f0 50%,#273f2cf4);--tst-bad:linear-gradient(152deg,#764b45f2,#51342fee 50%,#3b2725f2);
 --tst-near:0 1px 2px #02080a99,0 3px 7px -2px #02080a80;
 --tst-pit:#02080a4d;--tst-pit-in:inset 0 1.5px 3px #02080a99;--tst-time:#c6e86f;--tst-time-on:.46;
 --tst-off:#17262c;--tst-lit:#ffc65c;--tst-frame:#a9c6ac;--tst-drop:none;--tst-ok:#c6e86f;--tst-ok-ink:#22300f;--tst-no:#ff9d86;--tst-no-ink:#3a130b;--tst-no-mark:#ffc4b6;--tst-no-pit:#02080a4d;--tst-pane:#9e7b39}}
.tst{--r:27px;position:fixed;z-index:60;inset:auto env(safe-area-inset-right,0px) calc(12px + var(--bottom,env(safe-area-inset-bottom,0px))) env(safe-area-inset-left,0px);margin-inline:auto;isolation:isolate;box-sizing:border-box;
 width:max-content;max-width:min(390px,calc(100% - 24px - env(safe-area-inset-left,0px) - env(safe-area-inset-right,0px)));
 display:grid;grid-template-columns:34px minmax(0,1fr);grid-auto-flow:column;grid-auto-columns:auto;align-items:center;column-gap:11px;min-height:54px;padding:5px 5px 5px 12px;border-radius:var(--r);color:var(--tst-ink);font:540 13px/1.3 system-ui,sans-serif}
/* у вікні тост — popover (lift): стиль браузера геть; height — бо fit-content Safari на iPhone тягне сітку на весь екран */
.tst:where([popover]){margin-block:0;height:auto;border:0;background:none;overflow:visible}
.tst>:not(.tst-shade,.tst-skin){grid-row:1}.tst[hidden],.tst [hidden]{display:none}
.tst[data-place=top]{inset:calc(8px + env(safe-area-inset-top,0px)) 0 auto}
/* тінь окремо від тіла: тіло відкриває обріз, а він зрізав би й тінь */
.tst-shade,.tst-skin{position:absolute;inset:0;border-radius:inherit;pointer-events:none}
.tst-shade{z-index:-2;box-shadow:var(--tst-near)}
/* край без лінії: зверху ловить світло, знизу темнішає */
.tst-skin{z-index:-1;background:var(--tst-body);box-shadow:inset 0 1.5px 1px -.5px var(--tst-glint),inset 0 -7px 10px -8px var(--tst-foot);-webkit-backdrop-filter:blur(18px) saturate(1.5);backdrop-filter:blur(18px) saturate(1.5)}
.tst[data-mat=tint][data-tone=success] .tst-skin{background:var(--tst-good)}
.tst[data-mat=tint][data-tone=error] .tst-skin{background:var(--tst-bad)}
.tst[data-tone=error]{--tst-mark:var(--tst-no-mark);--tst-pit:var(--tst-no-pit)}
.tst-copy{min-width:0;padding-block:3px;overflow-wrap:anywhere;text-wrap:balance}
.tst-copy b{display:block;font-size:15px;font-weight:700;line-height:1.25}.tst-copy span{display:block;margin-top:2px;color:var(--tst-sub)}
/* знак: .l — «світло» знака, скільки б частин не було: горить — вдалося, темне — ні, половина — новина */
.tst-sign{position:relative;width:34px;height:34px}.tst-sign>svg{display:block;width:34px;height:34px}
.tst-sign .p{fill:var(--tst-off)}.tst-sign .l{fill:var(--tst-lit)}.tst-sign .f{fill:none;stroke:var(--tst-frame);stroke-width:2}
.tst-sign::after{content:"";position:absolute;z-index:-1;inset:3px;border-radius:8px;box-shadow:var(--tst-drop)}
.tst[data-tone=success] .tst-sign::after{box-shadow:0 0 2.6px .5px #f08a14a6,0 0 4.5px .5px #ff9a2e73}
.tst[data-tone=error] .tst-sign .l,.tst[data-tone=info] .tst-sign :nth-child(2n of .l){opacity:0}
.tst-badge{position:absolute;right:-3px;bottom:-2px;width:17px;height:17px;border-radius:50%;display:none;place-items:center;background:var(--tst-ok);color:var(--tst-ok-ink)}
.tst-badge svg{width:10px;height:10px;fill:none;stroke:currentColor;stroke-width:3.2;stroke-linecap:round;stroke-linejoin:round}
.tst-badge.no{background:var(--tst-no);color:var(--tst-no-ink)}.tst[data-tone=success] .tst-badge.ok,.tst[data-tone=error] .tst-badge.no{display:grid}
.tst button{border:0;font:inherit;color:inherit;-webkit-tap-highlight-color:transparent;touch-action:manipulation}
.tst-do{min-height:44px;padding:0 14px;border-radius:22px;background:var(--tst-pit);font-size:15px!important;font-weight:700!important;max-width:46vw;overflow-wrap:anywhere}.tst-do:active{filter:brightness(.92)}
.tst-do[data-left]::after{content:" · " attr(data-left);content:" · " attr(data-left)/"";font-variant-numeric:tabular-nums}
/* дія разом з уточненням — рядком нижче, інакше тексту лишається 110 px */
.tst:has(.tst-copy span:not([hidden])) .tst-do{grid-area:2/2/auto/span 2;justify-self:start;max-width:100%;margin-bottom:5px}
.tst-x{position:relative;display:grid;place-items:center;width:44px;height:44px;padding:0;border-radius:50%;background:none;color:var(--tst-mark)!important}
.tst button:focus-visible{outline:2px solid var(--tst-mark);outline-offset:-3px}
.tst-cross{position:relative;z-index:1;width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;transition:transform .26s cubic-bezier(.34,1.4,.64,1)}
.tst-x:active .tst-cross{transform:rotate(90deg) scale(.86);transition-duration:.09s} /* 90, не 45: на 45° хрестик під пальцем читається як «плюс» (Світло УЗ, 27.12.2026) */
/* відлік: типово «Ямка»; data-x = ring · melt · panes. Помилка чекає людину — відліку нема */
.tst-clock{position:absolute;inset:0;pointer-events:none}.tst-clock>*{display:none}
.tst:not([data-x]) .tst-pit{display:block;position:absolute;inset:5px;border-radius:50%;overflow:hidden;clip-path:circle(50%);background:var(--tst-pit)}
.tst-pit::after{content:"";position:absolute;inset:0;border-radius:50%;box-shadow:var(--tst-pit-in)}
.tst-pit i{position:absolute;inset:0;background:linear-gradient(#fff0,var(--tst-time) 7px);opacity:var(--tst-time-on);transform:translateY(100%)}
.tst[data-x=ring]:not([data-tone=error]) .tst-ring{display:block;width:44px;height:44px;fill:none;stroke:var(--tst-mark);stroke-width:1.9;stroke-linecap:round;stroke-dasharray:1 1}
.tst-cross .c2{opacity:0}.tst[data-x=melt]:not([data-tone=error]) .tst-cross path{opacity:.34}.tst[data-x=melt]:not([data-tone=error]) .tst-cross .c2{opacity:1;stroke-dasharray:1 1}
.tst[data-x=panes] .tst-panes{display:grid;grid-template:16px 16px/16px 16px;gap:2px;position:absolute;inset:5px;border-radius:11px;overflow:hidden}.tst-panes i{border-radius:4px;background:var(--tst-pit)}.tst-panes b{display:block;height:100%;border-radius:4px;background:var(--tst-pane);opacity:0}
.tst-say{position:absolute;width:1px;height:1px;margin:-1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
@media(prefers-reduced-motion:reduce){.tst-cross{transition:none}}
@media(prefers-reduced-transparency:reduce){.tst-skin{background-color:var(--tst-paper)!important;-webkit-backdrop-filter:none;backdrop-filter:none}}
@media(forced-colors:active){.tst{border:1px solid CanvasText;color:CanvasText}.tst-skin{background:Canvas!important;-webkit-backdrop-filter:none;backdrop-filter:none}.tst-copy span,.tst-x{color:CanvasText!important}}
</style>
<div class="tst-say" role="status" aria-atomic="true"></div>
<div class="tst" role="group" aria-label="Повідомлення" data-tone="info" data-mat="tint" hidden>
 <span class="tst-shade"></span><span class="tst-skin"></span>
 <span class="tst-sign" aria-hidden="true"><svg viewBox="0 0 36 36"><rect class="p" x="4" y="4" width="28" height="28" rx="7.5"/><path class="l" d="M11.5 4H18v28h-6.5A7.5 7.5 0 0 1 4 24.5v-13A7.5 7.5 0 0 1 11.5 4z"/><path class="l" d="M18 4h6.5a7.5 7.5 0 0 1 7.5 7.5v13a7.5 7.5 0 0 1-7.5 7.5H18z"/><rect class="f" x="4" y="4" width="28" height="28" rx="7.5"/></svg><i class="tst-badge ok"><svg viewBox="0 0 16 16"><path d="m3 8.5 3.3 3.3L13 4.8"/></svg></i><i class="tst-badge no"><svg viewBox="0 0 16 16"><path d="M8 2.5v6.200M8 13v.1"/></svg></i></span>
 <div class="tst-copy"><b></b><span hidden></span></div>
 <button type="button" class="tst-do" hidden></button>
 <button type="button" class="tst-x" aria-label="Закрити повідомлення"><span class="tst-clock" aria-hidden="true"><span class="tst-pit"><i></i></span><svg class="tst-ring" viewBox="0 0 44 44"><circle cx="22" cy="22" r="18" pathLength="1" transform="rotate(-90 22 22)"/></svg><span class="tst-panes"><i><b></b></i><i><b></b></i><i><b></b></i><i><b></b></i></span></span><svg class="tst-cross" aria-hidden="true" viewBox="0 0 24 24"><path d="m7 7 10 10M17 7 7 17"/><path class="c2" pathLength="1" d="m7 7 10 10"/><path class="c2" pathLength="1" d="M17 7 7 17"/></svg></button>
</div>
<script>
const tst=(()=>{
 const box=document.querySelector('.tst'),say=document.querySelector('.tst-say'),q=s=>box.querySelector(s),calm=matchMedia('(prefers-reduced-motion:reduce)');
 const skin=q('.tst-skin'),shade=q('.tst-shade'),sign=q('.tst-sign'),copy=q('.tst-copy'),act=q('.tst-do'),x=q('.tst-x'),cross=q('.tst-cross');
 const EASE='cubic-bezier(.32,.72,0,1)',FOLD='cubic-bezier(.5,.05,.15,1)',SOFT='cubic-bezier(.4,0,.6,1)';
 let runs=[],main=null,entering=false,clock=[],left=0,due=null,timer=0,hover=false,back=null,turn=0,next=null;const fingers=new Set();const usual=box.dataset.x??'';
 const play=(n,frames,time)=>{const r=n.animate(frames,time);runs.push(r);return r};
 const still=()=>{runs.forEach(r=>r.cancel());runs=[];main=null;entering=false};
 const rest=()=>[copy,act,x].filter(n=>n.offsetWidth);
 // вогник — ліва частина плашки, посунута в середину; обріз відкриває лише правий край, а їде весь тост одним зсувом
 const shape=()=>{const w=box.offsetWidth,h=box.offsetHeight,r=h/2,dx=(w-h)/2;box.style.transformOrigin=`${r}px 50%`;
  return {dx,up:box.dataset.place==='top'?-1:1,shut:`inset(0 ${2*dx}px 0 0 round ${r}px)`,open:`inset(0 0px 0 0 round ${getComputedStyle(box).borderTopLeftRadius})`,mid:r-sign.offsetLeft-sign.offsetWidth/2}};
 function enter(){
  still();const g=shape(),all={duration:640,fill:'backwards'},at=y=>`translate(${g.dx}px,${y*g.up}px)`,dark=box.dataset.tone==='error';
  const run=main=play(box,[{transform:at(12)+' scale(.6)',opacity:0,easing:EASE},{transform:at(0)+' scale(1)',opacity:1,offset:.26,easing:EASE},{transform:'translate(0px,0px) scale(1)',opacity:1}],all);entering=true;
  play(skin,[{clipPath:g.shut},{clipPath:g.shut,offset:.26,easing:EASE},{clipPath:g.open}],all);
  play(sign,[{transform:`translateX(${g.mid}px)`},{transform:`translateX(${g.mid}px)`,offset:.26,easing:EASE},{transform:'translateX(0px)'}],all);
  play(shade,[{opacity:0},{opacity:0,offset:.6},{opacity:1}],{duration:740,fill:'backwards'});
  box.querySelectorAll('.tst-sign .l').forEach((n,i)=>{const o=getComputedStyle(n).opacity;play(n,dark?[{opacity:1},{opacity:1,offset:.5},{opacity:0}]:[{opacity:0},{opacity:0,offset:.4},{opacity:o}],{duration:460,delay:110*i,fill:'backwards'})});
  rest().forEach((n,i)=>play(n,[{opacity:0,transform:n===x?'rotate(-70deg) scale(.5)':'translateX(-7px)'},{opacity:1,transform:'none'}],{duration:300,delay:340+60*i,fill:'backwards',easing:EASE}));
  run.finished.then(()=>{if(main===run)entering=false},()=>{});
 }
 function leave(){
  // закрили, поки розкривався: той самий рух назад, без стрибка
  if(entering){entering=false;runs.forEach(r=>{if(r.playState==='running')r.updatePlaybackRate(-1.3)});return main}
  still();const g=shape(),f={fill:'forwards'},home='translate(0px,0px) scale(1)',spark=`translate(${g.dx}px,0px) scale(1)`;
  rest().forEach(n=>play(n,[{opacity:1},{opacity:0}],{duration:180,easing:SOFT,...f}));
  play(cross,[{transform:'rotate(0deg) scale(1)'},{transform:'rotate(135deg) scale(.5)'}],{duration:230,easing:SOFT,...f});
  play(shade,[{opacity:1},{opacity:0}],{duration:200,easing:SOFT,...f});
  play(skin,[{clipPath:g.open},{clipPath:g.shut}],{duration:320,delay:100,easing:FOLD,...f});
  play(sign,[{transform:'translateX(0px)'},{transform:`translateX(${g.mid}px)`}],{duration:320,delay:100,easing:FOLD,...f});
  return main=play(box,[{transform:home,opacity:1},{transform:home,opacity:1,offset:100/580,easing:FOLD},{transform:spark,opacity:1,offset:420/580,easing:SOFT},{transform:`translate(${g.dx}px,${8*g.up}px) scale(.72)`,opacity:0}],{duration:580,...f});
 }
 function tick(ms){   // малюнок відліку; час рахує таймер, не анімація
  const time={duration:ms,fill:'both'},melt=[{strokeDashoffset:0},{strokeDashoffset:1}],kind=box.dataset.x;
  if(kind==='ring')return [q('.tst-ring circle').animate(melt,time)];
  if(kind==='melt')return [...box.querySelectorAll('.c2')].map(n=>n.animate(melt,time));
  if(kind==='panes')return [...box.querySelectorAll('.tst-panes b')].map((n,i)=>{const fade=Math.min(260,ms/5);return n.animate([{opacity:1},{opacity:0}],{duration:fade,delay:ms*(i+1)/4-fade,fill:'both',easing:'ease-out'})});
  return [q('.tst-pit i').animate([{transform:'translateY(6%)'},{transform:'translateY(100%)'}],time)];
 }
 // «Менше руху» з дією: малюнка нема, зате видно секунди — з того самого таймера, з тими самими паузами
 const count=ms=>{let id=0;const draw=n=>act.dataset.left=Math.max(1,Math.ceil(n/1000));draw(ms);
  return {play(){id=setInterval(()=>due!==null&&draw(due-performance.now()),200)},pause(){clearInterval(id)},cancel(){clearInterval(id);delete act.dataset.left}}};
 const wipe=()=>{clearTimeout(timer);timer=0;due=null;left=0;clock.forEach(r=>r.cancel());clock=[]};
 function sync(){   // один таймер рахує залишок: і число, і малюнок стають на паузу разом
  if(box.hidden||left<=0)return;const wait=document.hidden||hover||fingers.size||box.contains(document.activeElement);
  if(wait&&due!==null){left=Math.max(1,due-performance.now());clearTimeout(timer);due=null;clock.forEach(r=>r.pause())}
  else if(!wait&&due===null){due=performance.now()+left;timer=setTimeout(hide,left);clock.forEach(r=>r.play())}
 }
 function hide(){
  if(box.hidden||box.inert)return;const kept=clock,mine=turn,inside=box.contains(document.activeElement);clock=[];kept.forEach(r=>r.pause());wipe();
  box.inert=true;hover=false;fingers.clear();if(inside&&back?.isConnected)back.focus({preventScroll:true});
  if(mine!==turn){kept.forEach(r=>r.cancel());return}   // фокус повернувся на кнопку, а вона вже показала нове
  const end=()=>{box.hidden=true;box.inert=false;kept.forEach(r=>r.cancel());still();say.textContent='';setTimeout(()=>{if(next&&box.hidden){const n=next;next=null;show(...n)}})};
  if(calm.matches)end();else leave().finished.then(end,()=>kept.forEach(r=>r.cancel()));
 }
 // showModal() робить усе поза собою недосяжним: тост переїздить у верхнє вікно, щойно воно відкрилось, і назад, щойно закрилось
 let opened=[];const top=()=>{const now=[...document.querySelectorAll('dialog:modal')];opened=[...opened.filter(d=>now.includes(d)),...now.filter(d=>!opened.includes(d))];return opened.at(-1)??document.body};
 const lift=home=>{if(!box.showPopover)return;box.popover=null;if(home!==document.body){box.popover='manual';box.showPopover()}};   // верхній шар: рух і скло вікна тоста не тягнуть
 function rehome(seen){for(const {target:d} of seen??[])if(d.matches('dialog:modal'))opened=[...opened.filter(n=>n!==d),d];   // двоє в одну мить: порядок — з записів, не з розмітки
  const home=top(),on=document.activeElement;if(box.parentNode===home)return;home.append(say,box);lift(home);if(box.contains(on))on.focus({preventScroll:true})}
 new MutationObserver(rehome).observe(document,{subtree:true,attributeFilter:['open']});
 new MutationObserver(()=>box.isConnected||rehome()).observe(document,{subtree:true,childList:true});   // вікно прибрали разом із тостом — тост вертається
 // tone: info · success · error (чекає людину) · brief — коротка відповідь на перемикач · act {text,run} — одна дія, з нею відлік — «Кільце» · look — свій хрестик · ms — свій час · place: 'top', коли знизу відкрите вікно
 function show(title,{tone='info',detail='',brief=false,act:todo=null,ms=0,place='bottom',look=null,from=null}={}){
  // «Повернути» не витісняють: інше повідомлення чекає, доки дія мине; нова дія стає замість старої
  if(!todo&&!box.hidden&&!box.inert&&!act.hidden&&box.dataset.tone!=='error'){next=[title,arguments[1]];return}
  if(!todo||tone==='error')next=null;   // новіше звичайне чи помилка: старе з черги вже не до речі
  const fresh=box.hidden||box.inert,on=document.activeElement;turn++;
  rehome();
  if(from||!box.contains(on))back=from??(on===document.body?null:on);
  wipe();still();if(fresh){hover=false;fingers.clear();box.dataset.place=top()===document.body?place:'top'}   // місце — на все життя тоста; заміна посеред появи — без старого руху
  const kind=look??(todo?'ring':usual);if(kind)box.dataset.x=kind;else delete box.dataset.x;
  box.dataset.tone=tone;copy.firstElementChild.textContent=title;copy.lastElementChild.textContent=detail;copy.lastElementChild.hidden=!detail;
  if(on===act)x.focus({preventScroll:true});act.hidden=!todo;act.textContent=todo?.text??'';act.onclick=todo?()=>{hide();todo.run()}:null;box.inert=false;box.hidden=false;
  const mine=turn;say.textContent='';setTimeout(()=>{if(mine===turn&&!box.inert&&!box.hidden)say.textContent=[title,detail,todo?.text].filter(Boolean).join('. ')},60);
  if(fresh&&!calm.matches)enter();
  if(tone!=='error'){left=ms>0?ms:(todo?8000:brief?3200:detail?7600:6400);clock=calm.matches?todo?[count(left)]:[]:tick(left);clock.forEach(r=>r.pause());sync()}
 }
 x.onclick=hide;
 // «Менше руху» увімкнули, поки тост стоїть: рух зупиняємо, для дії лишок — секундами
 calm.addEventListener('change',()=>{if(!calm.matches||box.hidden||box.inert)return;still();if(left<=0)return;if(due!==null)left=Math.max(1,due-performance.now());clearTimeout(timer);due=null;clock.forEach(r=>r.cancel());clock=act.hidden?[]:[count(left)];clock.forEach(r=>r.pause());sync()});
 box.addEventListener('pointerenter',e=>{if(e.pointerType!=='touch'){hover=true;sync()}});box.addEventListener('pointerleave',()=>{hover=false;sync()});
 box.addEventListener('pointerdown',e=>{fingers.add(e.pointerId);sync()});for(const t of ['pointerup','pointercancel'])addEventListener(t,e=>{if(fingers.delete(e.pointerId))sync()});
 box.addEventListener('focusin',sync);box.addEventListener('focusout',()=>queueMicrotask(sync));
 box.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();hide()}});document.addEventListener('visibilitychange',sync);
 return {show,hide};
})();
</script>
```

Виклик: `tst.show('Посилання скопійовано',{tone:'success'})` · `tst.show('Графік змінився',{detail:'Світло буде до 18:30'})` · `tst.show('Вимкнено',{act:{text:'Повернути',run:повернути}})` · `tst.show('Немає інтернету',{tone:'error'})` · `tst.hide()`. Найстаріша iOS — 15.6 (`:modal`); на старішій виклик упаде.

### A142.3 · Порт у продукт — покроково

1. **Матеріал — з продукту.** `--tst-body` — тон твоїх вікон, непрозорість 0,88–0,95; `--tst-good` і `--tst-bad` — той самий кут і точки, лише відтінок. Темна тема — свої числа, не копія. Тема в продукті перемикається атрибутом (`data-theme`) — перенеси другий блок змінних під нього, і атрибут, і змінні тримай на `<html>`: тост переїздить між `body` і вікнами, з `#app` він кольорів не візьме.
2. **Знак — свій силует, правило спільне.** Слот 34×34 px. Візьми річ, яку людина вже знає з екрана: табло — віконце, облік обладнання — бирка, склад — пакунок, аптека — упаковка. Частини, що «світяться», — клас `l` — щонайменше дві, поруч в одному вузлі SVG (каркас гасить кожну другу; одна горіла б і для новини): **горить — вдалося, темне — ні, половина — новина**. Бейдж 17 px (галочка, оклик) — щоб стан читався й без кольору. Рух знайде `.l` сам. Тінь і сяйво знака (`.tst-sign::after`) повторюють контур віконця, не твій: інший силует — піджени `inset` і `border-radius` під нього й глянь на край в обох темах.
3. **Місце.** Є нижня панель — `--bottom` на `.tst` = її повна виміряна висота (`--nav-h`, `A55`; вона вже містить нижній безпечний відступ, вдруге не додавай). Панелі нема — нічого не став. Знизу відкрите вікно чи людина щойно міняла щось унизу — `place:'top'`: тост не затуляє того, на що вона дивиться. Місце — на все життя тоста: вікно закрили — він не перескакує.
4. **Справжнє `showModal()`** робить усе поза собою недосяжним, навіть якщо тост видно зверху. Каркас стежить за атрибутом `open`: тост переїздить у верхнє вікно, щойно воно відкрилось, і назад, щойно закрилось. У вікні він ще й `popover`, тож `transform` чи скло на самому `<dialog>` його не тягнуть (з iOS 17). Потрібна старіша iOS — рухай і скли внутрішню обгортку, не `<dialog>`. Кнопка, з якої все почалось, лишилась у закритому вікні — передай іншу: `from`.
5. **Тексти.** Заголовок — що сталося, минулим часом («Посилання скопійовано»); уточнення — що далі. Кнопка — дієслово-наслідок. Тон — `lens-governance:tools/claude-code/VOICE.md`.
6. **Відгук пальцю.** Хрестик і дія — звичайні кнопки: підключи їх до свого тика й класу натиску (`A67`), а `:active` у двох рядках каркаса заміни своїм класом (у Світло УЗ — `[data-a105-held]`).
7. **«Повернути»** — новий запис попереднього стану, лише поки на сервері ще твій запис (`A135` п. 4). Звірка й запис — **однією дією сервера** (умова у самому `UPDATE` чи номер версії): двома запитами між ними встигне чужа зміна. Дані лише на телефоні — звіряти ні з чим, але прибране живе в кошику чи історії за їхніми правилами: відлік — лише час показу швидкої дії. Сервер відмовив — ловить сам `run`: `tst.show('Не повернулось',{tone:'error',act:{text:'Спробувати ще',run}})`; каркас чужої відмови не бачить. Та сама дія має бути доступна й без тоста (кошик, історія): VoiceOver може дійти до кнопки пізніше, ніж мине час.
8. **Один тост за раз.** Нове повідомлення замінює старе й починає свій час. Виняток — «Повернути»: інше повідомлення чекає, доки воно мине (останнє з черги), а друга дія поспіль стає замість першої — прибираєш кілька речей, то й кажи разом: «Прибрано 3 · Повернути». Помилка з дією чекає людину, але новому повідомленню поступається — тому помилка, яку можна пропустити, живе ще й на екрані. `brief` разом із дією — час дії (8 с).

### A142.4 · Рух і час — числа

| що | скільки | чому так |
|---|---|---|
| поява | 640 мс, `cubic-bezier(.32,.72,0,1)`: до 26 % — вогник зі знаком посередині, далі розкривається | 480–580 мс на iPhone читались різко |
| тінь | проступає з 60 %, разом 740 мс | раніше за тіло — видно порожню пляму |
| частини знака | по 460 мс, крок 110 мс | «загоряється», а не «вискакує»; за помилки — навпаки, світло на мить є й гасне |
| вихід | 580 мс: текст гасне 180 → плашка згортається 100–420 → вогник сідає | 333 мс із текстом 120 мс — «зник, не встиг глянути» |
| закрили посеред появи | той самий рух назад, ×1,3 | інакше стрибок |
| життя | 3,2 с коротка відповідь · 6,4 с заголовок · 7,6 с з уточненням · 8 с з дією · помилка — без часу | світ радить не менше 6 с і більше для довших текстів (пошук 27.12.2026) |

**Поведінка.** Час стоїть, поки палець, курсор чи фокус на тості або застосунок сховано, — разом із малюнком. Фокуса тост не забирає; `Escape` закриває, коли фокус у ньому; фокус повертається туди, де був. Читач екрана чує окрему область `role="status"`, однакове повідомлення вдруге — теж. «Менше руху» — без анімацій, час той самий, а з дією видно секунди: «Повернути · 5»; «менше прозорості» — суцільне тіло з кольором стану; примусові кольори — рамка.

### A142.5 · Складності, що коштували раундів

- **Знак вилітає за край плашки** (запис iPhone, 27.12): обріз (`clip-path`) на iPhone відстає від зсуву на кілька кадрів, ≈ 70 мс. Ліки — **їде весь тост одним зсувом**, а обріз відкриває лише правий край; знак рухається тільки на свою маленьку поправку.
- **Тінь зникає під час появи** — обріз зрізає і її. Тінь — окремим шаром під тілом.
- **Кант довкола скла** — «рамка, а не річ». Край робить світло: зверху внутрішній відблиск, знизу затемнення.
- **Довга тінь (34 px)** на iPhone читалась брудом — лишилась лише ближня.
- **Новий тост посеред появи старого** їхав за розмірами старого, і знак ставав не туди. Каркас спершу знімає старий рух. (У Світло УЗ 0.1.111 ця вада ще є.)
- **Дрібний текст на кольоровому тілі:** у темній темі на зеленому тілі продукту над світлим тлом вийшло 3,6:1. У каркасі тіло темніше, текст світліший — 4,8:1. Міряй на чорному й на білому, не на своєму тлі.
- **Дія поруч із довгим текстом** лишає тексту ≈ 110 px, і він стоїть стовпчиком. Є уточнення — кнопка рядком нижче.
- **«Збережено» витіснило «Повернути»** за секунду після видалення (іспит, 27.12) — дія пропала. Тепер чекає черги.
- **Вікно відкрили вже після тоста** — кнопку видно, а натиснути не можна, і час іде. Тому переїзд — за подією вікна, не за показом.
- **Рама знака зливалась із темною шибкою** у світлій темі (1,13 : 1; у темній — 8,4) — помилка читалась як сірий квадратик (Konst, Світло УЗ 31.12). Межа, за якою впізнають стан, — щонайменше 3 : 1 у **кожній** темі (WCAG 1.4.11 просить це від потрібних для розуміння частин, не від кожної пари): у каркасі це рама ⟂ **темна** шибка — 6,55 : 1 у світлій, 8,4 у темній. Рама ⟂ **засвічена** — лише 1,5 і 1,2 : 1: «горить» несуть колір шибки, сяйво й бейдж, не рама. Рама ⟂ тіло тоста у світлій — 1,0–1,6 : 1, тож **зовнішній край тримає не колір**, а тінь (`--tst-drop`; у `success` — сяйво замість неї): без неї біла рама на світлому тості зникає — глянь на збільшений кадр (×6), не лише на число. Є у твого знака відблиск на шибках (у каркасі його нема) — міряй його на кожному кольорі шибки в обох темах, з ним і без нього: у Світлі УЗ 14 % білого на темній було видно (ΔE 11), а на блідій — ні (ΔE 2).
- **Дві тіні під засвіченим знаком** (тінь рами й тепле сяйво разом) дали на лаймовому тості зелений ореол. Одне на стан: `success` — лише сяйво, новина й помилка — лише тінь (у темній темі вона вимкнена). Вирішує тон тоста, не шибки: короткий спалах шибок помилки тіні не перемикає. У каркасі це два рядки `.tst-sign::after`, другий — для `data-tone=success`.
- **Рух і скло вікна тягли тост за собою.** `position:fixed` усередині `<dialog>` із `transform`, `filter` чи `backdrop-filter` рахується від нього. Тому `rehome()` після кожного переїзду робить тост ще й `popover` — верхнім шаром самого браузера (`lift`). Саме `manual`: голий `popover` (`auto`) закриє тост дотиком поза ним і закриє чужі меню. Перенесений вузол браузер ховає сам — показувати треба щоразу (перевірено у Chromium і WebKit, 31.12.2026). iOS до 17 `showPopover` не має: тост у вікні видно й так, але поїде разом із його рухом — глянь, чи хрестик досяжний.
- **`popover` носить стиль браузера:** рамку, непрозоре тло `Canvas`, `overflow:auto` і `height:fit-content`; останнє на iPhone (iOS 18.7) розтягує сітку на весь екран (пастка 6 у `A119`). Каркас скидає все це **тільки в тоста** (`.tst:where([popover])`, не голим `[popover]` — зачепить меню). Висоту короткого й довгого тоста у вікні однаково зміряй на пристрої.
- **Тост без `clearTimeout`** — старий таймер гасить нове повідомлення.

**Перевірка.** `python3 tools/claude-code/cookbook_build.py run A142` (тест — `kernel/cookbook/build/A142.mjs`) — контраст на чорному й білому, знак усередині плями, пауза під пальцем, заміна посеред появи, вихід без стрибка, фокус, вікна, черга, 320 px, чотири хрестики, менше руху й прозорості: 31 перевірка, 40 вад (стенду продукту не треба; потрібен Playwright). У продукті — стан із видимим тостом: `node tools/claude-code/ui_lint.mjs <сторінка> --state "<показати тост>" --width 320`, тоді `--width 375` (теми — обидві самі). **Судить лише iPhone:** темп, скло (у контейнері розмиття WebKit не працює), чи не відстає обріз, тінь, VoiceOver.

**Анти:** дві дії в тості · помилка, що зникає сама · тост замість стану на екрані · тост на кожен дотик · відлік без паузи · стос тостів.

**Готовий код:** каркас вище — він і є кодом (`A142.2`); жива реалізація — `svitlo-uz:site/public/releases/0.1.114/toast.css`, `svitlo-uz:site/public/releases/0.1.114/toast.mjs` (рух і «Ямка») і `svitlo-uz:site/public/releases/0.1.114/client.mjs` (показ, фокус, відлік, озвучення), код лише зразок.

**Іспит рецепту:** 31.12.2026 · Haiku 5.5 і Sol · прийнято 7 з 11 (`reviews/xreview/2026-12-31_іспит-рецепту-a142-без-заміру-іспит-рецепту-суди.md`): гілка `popover` — тепер у каркасі; перед ним — удвох, 11 зауважень, взято 7 (`reviews/xreview/2026-12-30_іспит-рецепту-a142-без-заміру-іспит-рецепту-суди.md`); раніше: 27.12.2026 — збірка дослівно з тексту: 34 вади з 34 спіймано; аудит з підсиленням (Sol high, 16 зауважень) — `reviews/audit/2026-12-27_a142-аудит-з-підсиленням.md`; до нього — іспит Haiku (medium) і Sol (gpt-6.2-sol · medium) — `reviews/xreview/2026-12-27_іспит-рецепту-a142-без-заміру-іспит-рецепту-суди.md`; аудит каркаса Sol — `reviews/xreview/2026-12-27_аудит-рецепта-a142-тост-каркас-і-текст.md`. Не заміряно: усе, що судить iPhone; каркас цієї редакції на телефоні ще не був.
