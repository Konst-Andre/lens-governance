> живе доки: назавжди (вічне, wsd 1.8) · читається ТОЧКОВО за індексом
> KERNEL v2 · 31.07.2026 — спільне ядро сімейства Lens (переносне між Projects, `Lens_NEWPROJECT_bootstrap.md`)

# Lens — iOS / PWA Cookbook · Том 2 — Навігація, оверлеї, пікери

> **Тригер тому.** будую навігацію, bottom sheet, свайп рядка або календар/пікер у шіті
>
> **Маршрутизатор — `Lens_cookbook_INDEX.md`**: задача → запис → том, і мапа номер → том.
> Загальний контекст (джерело коду, тестова база, маркування ✅ / 🔧 / 🆕🔒) живе там і **тут не дублюється**.
>
> **Записи тому** — мапа `Lens_cookbook_INDEX.md` §3 (ручний перелік тут прибрано 18.11.2026: відставав на 1–17 записів; мапу звіряє `tools/claude-code/cookbook_check.py`).
>
> **Зовнішні залежності.** A56 = база **A54** (том 5) + **A55** (том 1) · A18 підпорядкований драбині тривалостей **A57** (том 5) · A44 (axis-lock жесту) → том 5
>
> **Нумерація наскрізна для всіх томів** — A-номери не змінювались при розпилі. Діапазони розривні; адресує індекс, не діапазон.

-----

## A15. Bottom nav — 3-state padding (критичний fix)

```css
.bottom-nav{ padding-bottom:8px; }                          /* Safari */
@media(display-mode:standalone){ .bottom-nav{ padding-bottom:0; } }  /* PWA: контейнер БЕЗ padding */
html.pwa-full .nav-i{ padding-top:8px; padding-bottom:calc(8px + var(--sab)); }  /* PWA: padding на ЕЛЕМЕНТ */
```

Інакше: порожнеча між іконками і home indicator АБО іконки під ним (нетапаються). Anti-pattern: padding на контейнер у PWA. **Межа:** це про бар **у потоці**; бар **поверх вмісту** (A55, A56 — `.bottom-nav` overlay) тримає відступ саме на контейнері — там це еталон, не анти (FAB-1 С1, 18.11.2026).

## A16. App-bar scroll elevation

`box-shadow` на app-bar коли `.scroll-a` скролили >8px. Кешований `_appBar` + RAF-throttle на scroll listener; reset `.scrolled` при tab switch. Premium-feel native.

## A17. Bottom sheet — структура

`.sh-bg` (fixed inset:0, backdrop, flex-end, z:300) → `.sh-box` (`border-radius:16px 16px 0 0`, `max-height:85dvh`, рама **не** гортається — `overflow:hidden` + flex-колонка, гортається лише середина `.sh-list` (будова — A108), `padding-bottom:env(safe-area-inset-bottom)`) → `.sh-grip-w/.sh-grip` + `.sh-head`(title+×).

**Пастка ширини `<dialog>`** (Світло УЗ, 30.12.2026): браузер сам ставить модальному `<dialog>` `max-width: calc(100% - 6px - 2em)`, тобто на 375 pt — 337 замість заданих 343, а поряд панель не-`<dialog>` лишається 343. Ліки — `max-inline-size: none` і одна змінна ширини на всі вікна; судити заміром відкритих вікон, не CSS. Джерело правила — [WebKit 226175](https://bugs.webkit.org/show_bug.cgi?id=226175) (видача пошуку 30.12.2026), замір — `svitlo-uz:tools/shots/glass.mjs`.

**Прецедент:** звірка кукбуку `FAB-1` С1 · С5 (AE S153, коміт `7ea9595`, 18.11.2026) — скролер шторки — середина `.sh-list` (A108), рама не гортається; база — Drive Lens Batch 11–25.

## A18. Bottom sheet — enter/exit анімація

**Проблема:** `display:none↔flex` не анімується («пстрик»). **Default = CSS visibility/opacity/transform:**

```css
.sh-bg{ position:fixed; inset:0; display:flex; align-items:flex-end; z-index:300; background:rgba(0,0,0,.5);
  visibility:hidden; opacity:0; pointer-events:none;
  transition:opacity .24s ease, visibility 0s linear .26s; }      /* visibility ховається ПІСЛЯ слайду */
.sh-bg.open{ visibility:visible; opacity:1; pointer-events:auto; transition:opacity .24s ease, visibility 0s; }
.sh-box{ transform:translateY(100%); transition:transform .26s cubic-bezier(.32,.72,0,1); }   /* iOS easing */
.sh-bg.open .sh-box{ transform:translateY(0); }
@media(prefers-reduced-motion:reduce){ .sh-bg,.sh-box{ transition:none } }
```

**Що під аркушем** (чорна 0,5 тут — найпростіше; тон теми, розмиття, відступ застосунку — варіанти й заміри iPhone) — `A124` (вказівник — EquipLens S48, 28.11.2026).

**Обов’язково:** `pointer-events:none` на закритому (бо тепер завжди flex); delayed `visibility` (лишається видимим весь слайд, ховається після); **без `will-change`** (постійний GPU-шар = композитинг-шви); ніде не покладатись на `display:none`.

**Передумова безпеки:** swipe-to-close — **end-only** (A19). Якщо колись live-follow → вимикати transition на час drag.

**Альтернативи (НЕ default):** `@starting-style`+`transition-behavior:allow-discrete` (iOS 17.4+, без UX-виграшу); **JS Web Animations API** `el.animate()` — лише для складного/переривчастого руху, springs, послідовностей; ціна: ловити `anim.finished` перед приховуванням, `anim.cancel()` на швидкий повтор, init/reduced-motion вручну = більше точок злому. *(Параметри: Drive Lens Batch 10.2.)*

### A18.1 Асиметрія open/close + close-«примара» root-fix (QR B39, device✓) ✅

**(1) Open ≠ close — це ОКРЕМІ дизайн-рішення.** Симетрична крива відчувається мляво на закритті. Канон:
- **OPEN = decel** `cubic-bezier(.32,.72,0,1)` ~260ms — «рішуче прибуття» (швидкий старт, м'яке гальмо в кінці).
- **CLOSE = accel-in** `cubic-bezier(.4,0,1,1)` + мікро-`scale(.98)` — «рішучий відхід» (повільний старт, прискорення геть). Accel-in читається рішучіше за decel-out на закритті.

**(2) Close-«примара / розчинення» — root-fix.** Якщо `.sh-box` — **ДИТИНА** opacity-бекдропу `.sh-bg`, гасіння `opacity` БАТЬКА тане і бокс → на трохи довшому close (≈360–405ms) читається не як «з'їхав униз», а як «розчинився на місці» (на коротких 240ms ще збігало за слайд). **Фікс (used):** тримати оверлей `opacity:1` (твердий → бокс непрозорий), дим гасити через **`background:rgba(0,0,0,.5)→rgba(0,0,0,0)`**, бокс з'їжджає off-screen НЕПРОЗОРИМ. **Альт-фікс:** зробити бокс **сиблінгом** бекдропу (не дитиною) — тоді opacity батька його не чіпає (як у scratch-комперах #bg/#sheet сиблінги).

```css
.sh-bg{ --sh-close:360ms; ... visibility:hidden;opacity:0;pointer-events:none;
  transition:opacity .24s ease,visibility 0s linear .26s; }
.sh-bg.open{ visibility:visible;opacity:1;pointer-events:auto;transition:opacity .24s ease,visibility 0s; }
.sh-box{ transform:translateY(100%); transition:transform .26s cubic-bezier(.32,.72,0,1); } /* OPEN decel */
.sh-bg.open .sh-box{ transform:translateY(0); }

/* CLOSE-фаза (клас .closing на час закриття) */
.sh-bg.closing{ opacity:1; background:rgba(0,0,0,0);                 /* оверлей твердий, дим гасне фоном */
  transition:background calc(var(--sh-close) - 40ms) ease, visibility 0s linear var(--sh-close); }
.sh-bg.closing .sh-box{ transform:translateY(100%) scale(.98);
  transition:transform var(--sh-close) cubic-bezier(.4,0,1,1); }     /* CLOSE accel-in + micro-scale */
@media(prefers-reduced-motion:reduce){ .sh-bg,.sh-box,.sh-bg.closing,.sh-bg.closing .sh-box{transition:none} }
```
```js
function closeSheet(bg){
  if(bg._ct) clearTimeout(bg._ct);                 // guard rapid open/close
  bg.classList.add('closing');
  bg._ct=setTimeout(()=>{ bg.classList.remove('open','closing'); bg._ct=null; }, parseFloat(getComputedStyle(bg).getPropertyValue('--sh-close'))||360);
}
```

**Один токен `--sh-close`** керує: transform боксу + тривалістю згасання фону (`-40ms`, щоб дим зник трохи раніше за слайд) + затримкою `visibility` (ховаємо ПІСЛЯ повного слайду). Одна ручка тюнить усе закриття.

**Контрол усередині шіта, що закриває:** якщо кнопка В шіті тригерить close (напр. «Скинути»), **відклади close** на ~250ms — щоб її власна press-пружина встигла прочитатись перед слайдом (інакше шіт зникає раніше за фідбек кнопки).

**device✓ значення (QR B39, Konst):** open 260ms decel · close `--sh-close:360ms` accel-in + `scale(.98)` · backdrop-fade `320ms` (`-40`) · reset-delay 255ms. **Slow-mo BAKE-провенанс (wsd 2.4):** тюнено на ×1.5 (270→405 / 170→255); у проді ретюнено вниз до 360 (×1 не потребував 405). **ПОРТ:** ✅ універсальний для будь-якого bottom-sheet (KPI/Drive). **Зв'язок:** A57 (close-асиметрія в motion-мові), A20 (3 способи закриття — усі через `closeSheet`). *Source: `QR_Lens_preview_batch41_1.html` р.523–528.*

## A19. Bottom sheet — swipe-to-close (end-only)

```js
function addSwipeClose(bgId, closeFn){
  const box = document.querySelector('#'+bgId+' .sh-box');
  if(!box || box._sw) return; box._sw = true;                 // guard (A21)
  let sy=0, ss=0, gt=false, ig=false;
  const sc = box.querySelector('.sh-list') || box;            // скролер — середина (A108), не рама: у рами scrollTop завжди 0
  box.addEventListener('touchstart', e=>{ sy=e.touches[0].clientY; ss=sc.scrollTop;
    gt=!!e.target.closest('.sh-grip-w');
    ig=!!e.target.closest('.fg-grid')||!!e.target.closest('.pk-list')||!!e.target.closest('.cal-grid')||!!e.target.closest('.mg-grid')||!!e.target.closest('.mg-y');
  },{passive:true});
  box.addEventListener('touchend', e=>{ const dy=e.changedTouches[0].clientY-sy;
    if(gt && dy>40) closeFn();                                // grip: dy>40 завжди
    else if(!ig && ss===0 && dy>64) closeFn(); },{passive:true});  // content: scrollTop===0 AND dy>64 AND не на ig-елементі
}
```

Grip `dy>40` завжди; контент закриває ТІЛЬКИ якщо `scrollTop===0` **скролера** на старті AND `dy>64` (скролер — `.sh-list` за A108; до 18.11.2026 тут стояв `box.scrollTop`, що в шіті A108 завжди 0 — свайп униз у прокрученому списку закривав би шіт; FAB-1 С2, **пристроєм не перевірено** — перший продукт, що візьме, звіряє на телефоні). **Не** просте `dy>N` без scrollTop — агресивне закриття при скролі вгору.

**❗ Прапор `ig` (ignore-list) — обов’язкова частина, не опція (batch41).** Якщо touchstart почався на внутрішньому скрольному/інтерактивному елементі (`.fg-grid` гейдж · `.pk-list` тап-селект · `.cal-grid`/`.mg-grid` сітки календаря · `.mg-y` рік-пігулка) — вертикальний свайп там НЕ закриває шіт (`!ig`-гард). Без нього скрол списку всередині шіта або горизонт-свайп по сітці тягне шіт донизу й закриває його. **При порту/новому шіті:** будь-який доданий усередину скрольний список або власний-свайп елемент (A44) ОБОВ’ЯЗКОВО додати в `ig`-набір. Крос-реф: A33 (cal/mg-grid), A44 (горизонт-свайп), A53 (pk-list), A50/A60 (рік-пігулка). *(Drive Lens, підтверджено аудитом batch41 Round 3.)*

## A20. Bottom sheet — 3 способи закриття

(1) `×` у head; (2) свайп вниз (A19); (3) тап на backdrop: `if(e.target===e.currentTarget) close()` (саме на `.sh-bg`, не на `.sh-box`).

## A21. Listener registration «once-for-life»

Guard через property на DOM-елементі: `if(box._sw) return; box._sw=true;`. Sheet-елементи persist у DOM (не destroyed при close) → без guard кожне відкриття додає listener → N callbacks per swipe. (Альтернатива — WeakSet, але property простіше.)

**Пастка (QR CC-23, 19.12.2026):** guard тримається лише, поки жива сама рама. Шіт, що перемальовує `.sh-box` через innerHTML на кожен дотик, після першого ж дотику має нову раму без слухача — свайп з ручки «зникає», а скролер для «нагорі» (A19) береться з чужого класу (`.zv-sl` замість `.pm-body`) → `scrollTop` завжди 0 → палець униз по тілу закриває шіт. Ліки: раму будувати раз і перемальовувати лише тіло й док (A108); жест — з ручки й шапки, слухачі — на рамі один раз. Прилад-доказ — `QR-Lens:lens/shots/QRL-27_zima/fit_admin.mjs` (жест з тіла / з ручки).

## A22. Swipe-row — рамка-пігулка (single-frame), tap=edit / swipe-left=дії

**Нюанс (головне):** заокруглення-силует — властивість **ОДНОГО зовнішнього фрейму** (`.sw-row`), НЕ продубльована на картці й панелі дій. Картка й дії — співмешканці фрейму, а не дві рівноправні закруглені картки. Картка віддає власну рамку (`border:none; margin-bottom:0`); панель дій не має радіуса (бере від `overflow:hidden` фрейму); при відкритті у картки сплющуються лише ЗАДНІ кути → шов «картка→дії» прямий. *Це «майже як картка, але навмисно не зовсім».*

```css
.sw-row{ position:relative; margin-bottom:8px; border-radius:var(--r); overflow:hidden; border:1px solid var(--border-subtle); }
.sw-row .rec,.sw-row .rf{ margin-bottom:0; position:relative; z-index:1; border:none;
  transition:transform .2s cubic-bezier(.4,0,.2,1), border-radius .2s; }
.sw-row.sw-open .rec,.sw-row.sw-open .rf{ transform:translateX(-148px);          /* == 2×74 */
  border-top-right-radius:0; border-bottom-right-radius:0; }
.sw-actions{ position:absolute; top:0; right:0; bottom:0; display:flex; z-index:0;
  visibility:hidden; transition:visibility 0s linear .2s; }
.sw-row.sw-open .sw-actions{ visibility:visible; transition-delay:0s; }
.sw-act{ width:74px; … } .sw-act.edit{ background:var(--accent) } .sw-act.del{ background:var(--crit) }
```

**Обов’язково:** (1) ширина зсуву == сума ширин дій (`148==2×74` — єдина точка зв’язку); (2) картка над діями `z-index:1` vs `0`; (3) delayed `visibility` на `.sw-actions` (клікабельні поки відкрито, ховаються після); (4) transition картки включає `border-radius` (інакше кути стрибають); (5) `overflow:hidden` на фреймі — обов’язково.

**Жест — end-only** (як A18): рішення лише на `touchend` (поріг `SW_TRIG=44`, slop `SW_SLOP=10`), без live-follow. Горизонт>вертикаль і |dx|>SW_TRIG → відкрити/закрити; тап (не свайп) закритого → edit, відкритого → закрити; тап поза рядком → `closeAllSwipe()` (документний listener з guard); лише один рядок відкритий. Кнопки дій — `stopPropagation` → close → дія. *(Drive Lens Batch 10/10.2, device-валідовано.)*

**❗ Scroll-захист — `passive:false` + `preventDefault()` ЛИШЕ на осі `x` (batch41-корекція).** Раніше тут писалось «end-only passive без preventDefault» — це **невірно** для реального коду. `.sw-row` сидить у вертикально-скрольному списку (`.scroll-a` журнал), тож `touchmove` мусить бути `{passive:false}` і гасити нативний скрол `preventDefault()` **виключно** коли вісь зафіксована в `x` (axis-lock 10px) — інакше неохайний горизонт-свайп або закриття смикає сторінку (page-jump). Вертикальний скрол лишається рідним (preventDefault не на `y`). Це **той самий механізм, що A44** — A22 і A44 не «passive vs passive:false», а один axis-lock; різниця лише, КУДИ вішати слухач (A22 — сам рядок-`front`; A44 — nav-смужка, бо там під свайпом тап-цілі). Рішення (відкрити/закрити) — усе одно на `touchend` (end-only). *(Drive Lens, підтверджено аудитом batch41 Round 3.)*

> ✅ **Direction-lock — device-валідовано (Batch 11, iPhone XS PWA).** Розрізнення горизонт-свайп (дії рядка) vs вертикальний скрол на `touchend` (slop=10, trig=44) на пристрої комфортне — скрол не плутається з відкриттям дій. Лишаємо end-only; live-follow (нижче) НЕ потрібен для цього UX.

> 💭 Можливий варіант на майбутнє: **live-follow** (Telegram-стиль, transform слідує за пальцем + spring). Тоді обов’язково: direction-lock у перші px + `{passive:false}` preventDefault на горизонталі + transition-off під час drag + spring-snap на release. Більше точок злому — прототипувати окремо, не чіпаючи валідований end-only.

> ❗ **Картка-скло (напівпрозора, `backdrop-filter`) — A22 як є не годиться (EquipLens S37, 20.11.2026; знімки Konst з iPhone + плівка кадрів машиною, обидві теми):** рецепт писано для **непрозорої** картки. Під склом дії видно: на закритті `visibility` дій гасне лише після `.2s`, тобто весь час, поки картка їде назад, червоне «Видалити» просвічує крізь неї — «блимає правий край», на світлій темі помітніше. Відкритий стан: картка лишає свої округлі праві кути поруч із прямокутною панеллю дій — шов «прямокутні дефекти краю». Під склом не має лежати нічого, що не повинно бути видно. Варіанти — на примірку, обидві теми окремо: (1) дії гаснуть на **старті** закриття (`opacity` ≈ .12 с) + правий радіус картки → 0, поки відкрито (умова A22 п.4); (2) дії **поруч**, не під карткою: рядок — горизонтальний скролер з прилипанням (`grid-template-columns:100% max-content` · `scroll-snap-type:x mandatory` · `overscroll-behavior-x:none`; developer.chrome.com «Swipe to reveal», 20.11.2026) — картка йде за пальцем рідним скролом з інерцією iOS; ризик — WebKit bug 235960 (кадр без обрізки округленого `overflow:hidden` під scroll-snap) — перевірити на iPhone; (3) дії — окремі округлі кнопки з зазором, у картки свої кути. Рішення — вирок пристрою.

## A33. Range-календар у bottom sheet (tap-based, sweep)

**Задача:** ізолювати день/діапазон у списку; нативний `<input type=date>` НЕ вміє range-sweep (лише один день).

**Рішення — власний грид у sheet:**

- **Пн-перший грид:** `lead=(dowISO(firstISO)+6)%7`; `dim=new Date(y,m,0).getDate()`.
- **State machine** (`calS`/`calE` — temp ISO): тап коли `!calS` або (`calS && calE`) → новий старт (`calS=iso, calE=null`); інакше `calE=iso`. `renderCal` нормалізує `lo/hi` (`s<e`).
- **Sweep CSS:** in-range `.r0`=`--accent-soft`; кінці `.r1/.r2`=solid `--accent` + border-radius cap (21px з одного боку); single `.r3`=pill 21px. today-dot `::after` (білий на solid).
- **Apply** → `S.scopeStart/scopeEnd` + `activeDay=lo`. Список фільтрує через `inScope(d)`: `(!start||!end)?true:(d>=start&&d<=end)`.
- **date-btn label** = `fmtRange(s,e)`: same-day→`fmtShort`; same-month→`15–30 тра`; інакше `1 тра – 3 чер`.

**Хедер `◂ лейбл ▸`** (Batch 24): стрілки по краях, лейбл по центру; спільний клас `.cal-nav-btn` (34px, radius 10, surface-3, `.off`=opacity .34 + `pointer-events:none`). Уніфікувати по ВСІХ календарях Lens (день-грид + місяць-пікер 3×4). **Лейбл = пігулка** (Batch 25.2): не плоский текст, а `surface-3 + border + radius` (height 34, як стрілки) — афорданс «це інтерактивно, чіпай/свайпай». ❗ У bottom-sheet НЕ копіювати Tab-4 `.mo-lbl` дослівно (там `surface-2` на сторінці-`surface-1`): sheet=`surface-2` → пігулка має бути `surface-3`, інакше зіллється з фоном шіта. Tap-feedback `:active{background:surface-4}`.

**Навігація-межі** (Batch 24): назад = `dataFloor()` (місяць найранішого запису; гасити prev на floor + cells до floor `disabled`); **вперед — БЕЗ межі**. ❗ НЕ прибивати на «кінець року» — це прихована стіна на переході Гру→Січ (клас помилки). Котити рік через `m++;if(m>12){m=1;y++}`.

**Свайп вліво/вправо = бонус** (Batch 25.1), стрілки — основний. ❗ **Вішати на ХЕДЕР-смужку (`◂лейбл▸`, `id=calHdr`), НЕ на сітку днів.** Сітка володіє тапом (вибір дня) — свайп на ній краде тап: навіть «неохайний» тап з горизонт. зсувом >10px лочиться в осі `x`, `preventDefault` гасить `click`, і день не вибирається (саме так зламалось у Batch 25 → виправлено 25.1). Порт місяць-свайпу: axis-lock end-only (lock 10px → спрацювання 50px), горизонт→`calStep`, вертикаль→віддати sheet-у. `touchmove` під `{passive:false}` з `preventDefault()` **лише** на осі `x` (див. **A44**). На хедері `_swiped` гасить хибний `click` по стрілці (щоб свайп+синтетик-клік не дали подвійний крок). Логіка кроку — спільна `calStep(dir)` для стрілок І свайпу (DRY, одна точка floor-guard).

**Фікс-висота = 6 рядків завжди** (Batch 25): добивати порожніми `.cal-c.blank` до **42 комірок** (`trail=42-(lead+dim)`). Місяці мають 4/5/6 тижнів → без фіксу висота стрибає до ~88px при гортанні (комірка 42px + row-gap 2px: 4р=174 / 5р=218 / 6р=262). Стрибок = палець був на одному рівні, після зміни місяця вікно поїхало. `visibility:hidden` блокам тримає бокс у потоці → стала висота. **Майже передумова свайпу** — без неї контейнер плигає посеред жесту.

**Вікенд-маркер Сб/Нд** (Batch 25.1): **лише шапка** — `.cal-wd span.we{color:var(--text-secondary)}` (Сб/Нд темніші за будні-`--text-muted`). ❗ НЕ семантичний акцент і НЕ заливка: вихідні — це **структура календаря**, не категорія даних. Усі акценти зайняті значенням (зелений=дія/вибране, охра `--vibe`=вайб-поїздки, синій `--info`=паливо) → будь-який з них дав би фальшивий зчит. *Device-урок (25→25.1): нейтральна заливка комірок (`--surface-4`) на пристрої виглядала важко/зайво — відкотили до шапки-маркера. Compare-файл «виглядав ок», device сказав ні (wsd 2.4 — фінальний арбітр пристрій).*

**iOS / пастка:** swipe-to-close sheet (A19) МУСИТЬ тримати `.cal-grid` (і `.mg-grid`) у прапорі `ig` (`touchstart`), інакше вертикальний свайп по гриду закриває sheet. Власний горизонт-свайп календаря (A44) із цим не конфліктує: горизонталь → `preventDefault`+`calStep`; вертикаль → ax=‘y’, без preventDefault, але `.cal-grid` в `ig` → sheet не закривається (нейтрально). Tap-target клітинки `height:42px`.

**Reuse:** KPI Lens періоди, QR Lens вікно візитів — будь-який Lens із date-range scope. Drop-in: грид+state-machine+хедер+свайп+фікс-висота+вікенд-тинт — цілісний компонент.
*(Прецедент: Tap/sweep/ignore — Drive Lens Batch 11, device-валідовано iPhone dark+light. Хедер/межі — Batch 24. Свайп/фікс-висота/вікенд-тинт — Batch 25, **device-test pending** (стан і дата звірки — том 5, A44).)*

-----

## A50. Range-календар: in-sheet drill день↔місяць (calMY-свап) + антистрибок + каретка-мова ✅

**Задача.** Дати швидкий «стрибок» по місяцях усередині range-календаря (A33) без окремого пікера — і назад, без закриття шіта.

**Свап у ТОМУ Ж шіті (B28).** Тап по пілюлі-лейблу `calMY` (`◂назва місяця▸`, хедер денної в’юшки) → ховаємо `calDayView`, показуємо `calMonView` (сітка місяців 3×4, реюз `.mg-*` CSS A33). Драйвить `calView` (стан range-календаря), **НЕ** `S.monthView` Tab-4. ❗ Окремі id `calMg*` (`calMgY`, `calMgGrid`…), щоб не зіткнутись із `mgGrid`/`mgYear` Tab-4 — **ізоляція стану (14.10)**. Вибір клітинки місяця → `calView={y,m}` + `showCalDays()` + `renderCal()` (перехід). Floor-guard: місяці до 1-го запису `disabled`; рік-стрілка `prev` гасне на `dataFloor().y`, вперед — без межі (як A33).

**Антистрибок висоти (B29).** При свапі `calMonView.minHeight = calDayView.offsetHeight` (місячна сітка нижча за денну з її підказкою+Сьогодні+футером). Інакше шіт «худне» при день→місяць і «товстіє» назад — стрибок. На `showCalDays()` пін скидати (`minHeight=''`). **Наслідок-урок:** пінена свап-в’юшка успадковує whitespace найвищої — порожнечу під сіткою вирішувати **свідомо** (лишити дихання / центрувати layout-ом / заробити контентом). Drive Lens обрав «зверху, дихає»; filler заради простору відкинуто (= капкан, як зайве поле/риска).

**Назад до днів + каретка-мова (B29.1).** Несиметрія до фіксу: з денної є афорданс ПІТИ на місяці (тап `calMY`), а назад — лише `×` або вибір місяця. Фікс: **рік-пігулка `calMgY` тапабельна** → `showCalDays()` (повертає на той самий місяць, `calView` без змін, нічого не обрано — чистий «передумав»). Гард `_swiped` (тап≠свайп року; див. доповнення A44). **Одна каретка-мова на обох пілюлях:** ▾ на `calMY` (дні → «розкрити в місяці»), ▴ на `calMgY` (місяці → «згорнути в дні») — ідіома Apple Calendar, каретка вказує напрям drill. Реалізація: число у дочірній `.pill-v` span + каретка-сусід (inline SVG-chevron), бо пілюлі оновлюються через `.textContent` (стер би дочірній вузол). Каретка `--text-muted` (читається, не кричить). ❗ Каретку/тап-назад — **лише до пілюль range-календаря (id-скоуп)**, НЕ до спільного `.mg-y` (Tab-4 `mgYear` без днів → без каретки).

**Крос-реф.** База — A33 (tap-based range grid). **Спільне місяць-ядро (3×4 grid + floor-guard + рік-пігулка) промоутнуто в → A60** — тут лишається ЛИШЕ range-специфіка (calMY-свап день↔місяць, антистрибок, каретка-мова). Свайп року/днів — A44. Sheet-close співжиття — A19/A44. Ізоляція станів — wsd 14.10. *Device-validated повністю (B28→B29.1).*

## A56. Bottom-nav — ПОВНИЙ еталон компонента (скло + анімована капсула + іконки) ✅

**Що це.** Повний поточний стан таб-бару Drive Lens (Batch 35→41) як **копі-пейст-еталон** для всіх Lens — минулих і майбутніх: «взяв, підставив, отримав преміальний бар одразу». Об’єднує: overlay+скло+висоту (A55), анімовану капсулу активного табу (та сама slide-механіка, що A54), іконки, дворежимну тему. Source-of-truth коду: `Drive_Lens_preview_batch41.html`.

### Токени (light = default, dark — оверрайд)

```css
:root{
  --nav-dur:400ms; --nav-ease:cubic-bezier(.34,1.3,.64,1); /* капсула: мʼякша пружина, ніж seg (450/1.56) */
  --glass-blur:12px; --glass-sat:180%;
  --glass-bg:rgba(231,238,233,.72); --glass-rim:rgba(0,0,0,.06);
  --glass-lift:0 -1px 1px rgba(20,30,25,.05),0 -8px 22px rgba(20,30,25,.09);
  --cap-bg:var(--accent-soft); /* світла: ніжно-зелена плашка */
}
[data-theme="dark"]{
  --glass-bg:rgba(20,28,24,.70); --glass-rim:rgba(255,255,255,.04);
  --glass-lift:0 -1px 2px rgba(0,0,0,.28),0 -10px 24px rgba(0,0,0,.20);
  --cap-bg:var(--surface-4); /* темна: обʼєм тоном (A45), не кольором */
}
```

### HTML (капсула — ПЕРШИЙ, постійний дочірній елемент)

```html
<nav class="bottom-nav" id="bnav">
  <span class="tb-cap" aria-hidden="true"></span>          <!-- постійна капсула, A54-механіка -->
  <button class="nav-i act" data-tab="overview"><svg …/>Огляд</button>
  <button class="nav-i"     data-tab="journal"><svg …/>Журнал</button>
  <button class="nav-i"     data-tab="fuel"><svg …/>Паливо</button>
  <button class="nav-i"     data-tab="month"><svg …/>Місяць</button>
</nav>
```

Іконки — inline lucide-style SVG: `viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap/linejoin="round"`. `stroke="currentColor"` → іконка успадковує колір `.nav-i` (muted→accent на active). Без emoji (правило Lens).

### CSS

```css
/* бар: overlay-в-#app + скло (див. A55(2)) */
.bottom-nav{position:absolute;left:0;right:0;bottom:0;z-index:50;display:flex;
  padding:6px 6px max(9px,var(--sab));        /* sab у padding → скло фарбує home-indicator зсередини */
  background:var(--glass-bg);
  backdrop-filter:blur(var(--glass-blur)) saturate(var(--glass-sat));
  -webkit-backdrop-filter:blur(var(--glass-blur)) saturate(var(--glass-sat));
  border-top:1px solid var(--glass-rim);box-shadow:var(--glass-lift)}

/* капсула активного табу — slide (A54-механіка для нав) */
.tb-cap{position:absolute;left:0;top:0;border-radius:14px;z-index:0;opacity:0;pointer-events:none;
  background:var(--cap-bg);
  box-shadow:0 1px 2px rgba(20,30,25,.14),0 2px 6px rgba(20,30,25,.09),0 6px 14px rgba(20,30,25,.07),inset 0 1px 0 rgba(255,255,255,.9),inset 0 -1.5px 1px rgba(20,30,25,.06);
  border:1px solid color-mix(in srgb,var(--accent) 16%,transparent);
  transition:transform var(--nav-dur) var(--nav-ease),width var(--nav-dur) var(--nav-ease),height var(--nav-dur) var(--nav-ease)}
.tb-cap.cap-no-anim{transition:none}                 /* снап на init/resize/reflow */
[data-theme="dark"] .tb-cap{border:none;            /* темна: inset-рим замість бордера */
  box-shadow:0 1px 2px rgba(0,0,0,.3),0 4px 12px rgba(0,0,0,.2),0 8px 20px rgba(0,0,0,.14),inset 0 1px 0 rgba(255,255,255,.14),inset 0 -1px 0 rgba(0,0,0,.18),inset 0 0 0 1px color-mix(in srgb,var(--accent) 16%,transparent)}

/* пункт навігації — над капсулою (z:1 > z:0) */
.nav-i{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;
  padding:8px 4px;font-size:10px;font-weight:600;line-height:1;color:var(--text-muted);
  position:relative;z-index:1;transition:color .15s,transform .12s;cursor:pointer}
.nav-i:active{transform:scale(.96)}                  /* тактильний відгук тапу */
.nav-i svg{width:22px;height:22px}
.nav-i[data-tab="fuel"] svg{transform:translateX(2.5px)} /* оптичне центрування асиметричної іконки */
.nav-i.act{color:var(--accent-text)}                 /* світла #2E7355 */
[data-theme="dark"] .nav-i.act{color:#48A074}         /* G1 залочено (мʼякший за --accent-text #4FAE7A) */

/* fallback: нема backdrop-filter → щільний непрозорий фон */
@supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))){
  .bottom-nav{background:rgba(255,255,255,.96)}
  [data-theme="dark"] .bottom-nav{background:rgba(20,28,24,.96)}
}
/* a11y: «Зменшити прозорість» → непрозорий бар (як native) */
@media(prefers-reduced-transparency:reduce){
  .bottom-nav{background:var(--surface-2);backdrop-filter:none;-webkit-backdrop-filter:none;border-top:1px solid var(--border-subtle)}
}
@media(prefers-reduced-motion:reduce){.tb-cap{transition:none}}
```

### JS (вимір + slide/snap + хуки)

```js
function measureNav(){const n=$('bnav');if(n)document.documentElement.style.setProperty('--nav-h',n.offsetHeight+'px');}
function placeCap(snap){
  const nav=$('bnav');if(!nav)return;
  const cap=nav.querySelector('.tb-cap'),btn=nav.querySelector('.nav-i.act');
  if(!cap||!btn){if(cap)cap.style.opacity='0';return;}
  const nr=nav.getBoundingClientRect(),r=btn.getBoundingClientRect();
  if(r.width===0){cap.style.opacity='0';return;}      // нав ще не в лейауті → переміряємо хуком
  const apply=()=>{cap.style.width=r.width+'px';cap.style.height=r.height+'px';
    cap.style.transform='translate('+(r.left-nr.left)+'px,'+(r.top-nr.top)+'px)';cap.style.opacity='1';};
  if(snap){cap.classList.add('cap-no-anim');apply();requestAnimationFrame(()=>requestAnimationFrame(()=>cap.classList.remove('cap-no-anim')));}
  else apply();
}
// перемикання табу: boot=snap, далі=слайд
function setTab(t){
  document.querySelectorAll('.nav-i').forEach(b=>b.classList.toggle('act',b.dataset.tab===t));
  placeCap(!_navReady);_navReady=true;
  document.querySelectorAll('.screen').forEach(s=>s.classList.toggle('active',s.id==='sc-'+t));
  /* … renderContent() … */
}
$('bnav').addEventListener('click',e=>{const b=e.target.closest('.nav-i');if(b)setTab(b.dataset.tab);});
// хуки перерахунку (вимір ширини капсули має відбутись ПІСЛЯ кожної зовнішньої зміни геометрії)
function _navSync(){measureNav();placeCap(true);}     // snap
window.addEventListener('resize',_navSync,{passive:true});
if(window.visualViewport)window.visualViewport.addEventListener('resize',_navSync,{passive:true});
window.addEventListener('load',_navSync);
// ⚠️ при порту ДОДАТИ: document.fonts.ready → placeCap(true) (ширина підписів зсувається на завантаженні шрифту;
//    у Drive Lens fonts.ready наразі сінкає лише seg-thumbs — капсулу варто додати в той самий хук)
```

### Принципи (чому так)

- **Капсула = постійний елемент, вимір getBoundingClientRect, не CSS-формула** (та сама A54-механіка) — стійко до різної ширини підписів. Анімуються `transform`+`width`+`height`. Boot/resize/reflow = снап (`cap-no-anim`), тап = слайд.
- **Капсула ПОЗАДУ підписів** (`z:0` vs `.nav-i z:1`). Скло на барі, капсула — на склі, підписи — над капсулою.
- **Дворежимна тема (A45):** світла — піднята плашка (border + зовнішня тінь); темна — обʼєм inset-рімом і темнішими тінями, `--cap-bg:--surface-4` (тоном, не кольором).
- **Active-колір — окреме залочене значення на тему** (світла `--accent-text #2E7355`; темна `#48A074` G1 — НЕ `--accent-text #4FAE7A`, мʼякший).
- **Іконки stroke=currentColor** → автоматично йдуть за станом `.nav-i` (muted→accent). Per-icon оптичні нюджі (`fuel +2.5px`).

**Анти:** перебудовувати капсулу/бар на тап (rebuild → снап замість слайду; tb-cap МАЄ бути постійним — A54 Урок 3); CSS-формула позиції замість виміру; забути `load`/`resize`/`fonts.ready` снап (капсула застрягне на `opacity:0`, бо міряли при width 0); покласти капсулу над підписами. **Зв’язок:** **A54** (slide-механіка thumb — спільна), **A55** (overlay+скло+висота бару), **A45** (обʼєм тоном на темній), **A15** (nav padding 3-state — тут overlay-варіант з sab у padding). *Drive Lens Batch 35 (скло) → 41 (overlay+height+повний еталон).*

## A58. Sheet-меню / профіль-система (genSheet + grouped-cards + About + кредит) ✅🔧

**Що це.** Avatar-пігулка → меню-шіт → grouped action-рядки → generic під-шіти (Налаштування/Архів/Допомога/Про). Крос-продуктова. 🔧 у QR/KPI замість профіль-дій там список SR → підміняти вміст `MENU[]`, каркас 1:1.

### Декларативний `MENU[]` → `renderMenu()`

- group = `{eb?, items:[…]}`; item = `{key, label, icon, act?, disabled?, note?}`.
- рендериться у `.gcard` (grouped-card) з `.eb`-eyebrow заголовком групи. Портативність: інший продукт підміняє вміст `MENU[]`, рендер незмінний.

### genSheet — один generic-шіт

`genSheet(title,bodyHtml)` пише в `#gen-title`/`#gen-body` і відкриває `sh-gen`. Один шіт обслуговує Налаштування/Архів/Допомога/Про/Синхронізацію — **не плодити окремі DOM-шіти** під кожну дію.

### Двоступеневий sheet→sheet handoff (реюзабельний жест)

```js
b.addEventListener('click',()=>{closeSheet('sh-menu');setTimeout(()=>menuAction(key),120);});
```

Закрити поточний шіт → `setTimeout(…,120)` (≈ fade меню, драбина A57 `.12s`) → відкрити наступний. Без затримки два шіти **накладаються/блимають**. 120 = синхрон із закриттям.

### Grouped-cards мова (`.gcard`/`.eb`)

```css
.gcard{background:var(--surface-3);border:1px solid var(--border-subtle);border-radius:var(--rs);padding:0 12px;overflow:hidden}
[data-theme="dark"] .gcard{border-color:var(--border-default)}
.eb{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:var(--text-muted);margin:18px 4px 7px}
.gcard .menu-i{border-radius:0;padding:13px 0;border-bottom:1px solid var(--border-subtle)}  /* плоскі рядки з дільником, НЕ пігулки-кнопки */
.gcard .mi-ico{background:var(--surface-4)}  /* іконка на surface-3-картці піднята на surface-4, щоб не злилась */
```

Темна: дільники subtle→default (A48 dark-bump). `.eb` — та сама eyebrow-мова, що A48, але для груп налаштувань.

### Disabled-рядок з нотаткою = візуальна форма wsd 3.9 «без заглушок»

`{disabled:true, note:'Доступно після…(Етап 2)'}` → `.menu-i:disabled` (приглушені лейбл+іконка) + `.mi-note` пояснення. Майбутня фіча показується як **disabled з видимою причиною**, не прихована й не фейк-клікабельна.

### `.doact` — дія замість шеврона

```css
.doact{font-size:11px;font-weight:700;color:var(--accent-text);flex-shrink:0}
```

Навігаційний рядок → `.mi-chev` шеврон; рядок-що-робить-дію (Export) → тиха зелена позначка формату (`JSON`) замість шеврона.

### About-шіт

- version-рядки читають `APP_BUILD` (wsd 10.6) — нуль хардкодів: Версія/Дата збірки з констант.
- `.about-row` (k/v); `a.ar-v{color:var(--accent-text)}` = link.
- кредит автора + **`.tgpill` Telegram-капсула** (токени `--tg:#229ED9; --tg-soft; --tg-bd`): badge-кружок + нік + стрілка-out. **Крос-продуктовий контакт** — той самий у всіх Lens.
- `.note-banner` — інфо-смуга (icon `--accent-text` + текст, `surface-3`).

Вхід: `.av-pill` (прізвище-пігулка в app-bar) → `renderMenu();openSheet('sh-menu')`.

**Анти:** окремий DOM-шіт під кожну дію (замість genSheet); відкривати наступний шіт без 120ms-затримки (накладання); фейк-рядок майбутньої фічі без disabled+причина (wsd 3.9); пігулки-кнопки в grouped-card замість плоских рядків (QR Lens B67.8, 22.12.2026: кнопка табла «Оновити» в рядку «Про застосунок» стала найголоснішою в щиті, Konst: «наче вона не з цього екрана» — перехід далі = рядок зі стрілкою). **Зв’язок:** A48 (eyebrow+dark-bump), A52 (`.sw` у Налаштуваннях), A53 (`.pk` у Налаштуваннях), A57 (handoff = `.12s`), A59 (toast «Збережено» в onChange), wsd 3.9 (no-stubs), wsd 10.6 (APP_BUILD). *Drive Lens Batch 31 (grouped-cards) → 41 (повна система, аудит Round 2).*

## A60. Місяць-пікер 3×4 + floor-guard + рік-пігулка (універсальний core) ✅

**Що це.** Спільне ядро навігації місяцями — промоутнуте з A50/Частина B, бо однакове для **Tab-Місяць** і **range-календаря**. Тут — універсальна частина; range-специфіка (drill день↔місяць) лишається в A50.

### 3×4 сітка місяців (`.mg-*`)

- `.mg-grid` = 12 кнопок `MON_AB` (Січ…Гру); `.mg-cell.cur` = поточний; `.mg-cell.off[disabled]` = до floor.
- живе в шіті: `sh-month` (Tab-4) / `calMonView` (range-drill A50).

### floor-guard (КЛАС помилки — не ставити стіну вперед)

- **назад** = `dataFloor()` (місяць/рік 1-го запису): рік-стрілка `prev` гасне на floor; клітинки до floor `disabled`.
- **вперед — БЕЗ межі.** Котити через Н.Р.: `if(m>12){m=1;y++}`. ❗ НЕ прибивати на «кінець року» — прихована стіна на переході Гру→Січ (та сама помилка, що ловилась у A33).

### Рік-пігулка `.mg-y` (свайп + тап на одному елементі)

- `◂2026▸`; свайп року через `bindSwipeX` (A44); `_swiped`-guard відділяє свайп від тапу.
- спільний клас `.mg-y`, **окремі id** на консумент (`mgYear` Tab-4 / `calMgY` range) — ізоляція стану (wsd 14.10). Каретка-мова (▾/▴) — ЛИШЕ range (A50); Tab-4 без денної в’юшки → без каретки.

### Два консументи

- **Tab-Місяць nav:** `openMonthPicker()`→`renderMonthGrid()`; `monthStep(dir)` (floor-guard, одна точка для стрілок І свайпу — DRY); `bindMonthSwipe` (свайп = бонус A44, стрілки `.mo-arrow` = основне; пігулка-місяць `.mo-lbl` на сторінці-`surface-2`). `renderMonth()` виставляє `document.documentElement.dataset.season=seasonOf(m)` → **драйвить A43-банер** (хто перемикає сезон — оце тут; сам банер в A42/A43).
- **range-календар drill (A50):** той самий grid у `calMonView`, ids `calMg*` + drill-специфіка (лишається в A50).

**Анти:** forward-стіна на кінці року (прихований баг Гру→Січ); спільні id між консументами (зіткнення стану); вішати свайп на сітку днів замість пігулки/смужки (A44 — краде тап). **Зв’язок:** A33 (range-grid база), A50 (drill-специфіка → посилається сюди), A44 (свайп+`_swiped`), A43 (season-банер драйвиться `renderMonth`), wsd 14.10 (ізоляція id). *Drive Lens Tab-4 Batch 22 (base) → range Batch 25–29.1. Промоутнуто аудитом Round 2.*

-----

## A61. Chrome (pinned-зона під app-bar) — форма та dark-elevation

**Стек chrome (Журнал, Drive Lens Batch 11d–f):** `app-bar → filter-row (seg+date) → status-line (jStats)` — усі pinned, статичні; search = перший елемент **скролу** (не chrome).

**Обрана форма = edge-to-edge слаб** (на всю ширину, без радіуса). Обʼєм:

- **Світла:** низхідна тінь на контент `box-shadow:0 4px 12px rgba(20,30,25,.06)`. Тінь верхнього chrome-бенду ховається за непрозорим нижнім (пізніший sibling малюється поверх) → одна тінь на межі chrome↔контент, без ліній між бендами.
- **Темна:** `box-shadow:none` — тіні на темному фоні невидимі. Обʼєм виключно через **тон** (s2 хром → s3 страйп → s1 контент).

**❗ Dark gotcha (root-cause, не вгадувати):** chrome-страйп НЕ повинен мати `background:var(--surface-1)` на темній — це колір фону сторінки (#0D1110) → страйп зливається у «чорну порожнечу», ледь видимий. Рішення: на темній підняти на `--surface-3` (світліший за фон) + лише faint `--border-subtle`. Хайлайт `inset 0 1px 0 rgba(255,255,255,.05)` та товстий `--border-default` — **зайві**, дають «лінії що вибиваються». На світлій `--surface-1` (мʼякий сірий) — норм, бо ≠ білого app-bar.

**Search у скролі:** заокруглений бокс — `border:1px solid var(--border-subtle)` + `border-radius:var(--rs)` + `padding:8px 14px` (НЕ `border-bottom`-only — дає гострі кути). Дихає завдяки `.scroll-a padding-top` (спільний).

**Компакт:** однорядковий status-line — `padding:7px 14px` (не 10px); нижче 6px текст тисне до бордера.

> 💭 **Бек-лог на майбутнє: «острів-картка».** Альтернатива edge-to-edge: filter+stats як один заокруглений острів (inset бокові поля + `border-radius:var(--r)` + тінь на світлій / світліший фон+хайлайт на темній). Візуально симпатичніше/камерніше, АЛЕ ламає поточну edge-to-edge Lens-логіку → відкладено. Якщо колись — застосовувати по всіх Lens-ах консистентно. (Порівняння: `Drive_Lens_chrome_compare.html`, Batch 11.)

-----

-----

## A108. Дія в шіті — кнопки поза прокруткою · підтвердження на місці · натискання дограє ✅

**Тригер.** Шіт, у якого є кнопки дій (закрити, скопіювати, зберегти) і вміст, що може рости (стан, список, рядки з діями).

**Симптом** (QR Lens CC-7, адмінка «Сервер», телефон Konst 10.10.2026, Safari 375×634): (1) «Закрити» ховалась під нижнім краєм — здавалось, її ріже панель Safari; (2) кошик → другий шіт «Прибрати?»: кришка кошика не встигала відкритись, і шіт стрибав з високого на низький; (3) «Ще раз» (рамка 34 px) поруч із голим кошиком 44 px — різні тіла в одному ряду.

**Корінь.** (1) Кнопки жили всередині прокрутки шіта (`overflow-y:auto` на тілі зі стелею 70 dvh): високий вміст штовхав їх нижче краю. (2) Підтвердження відкривалось **іншим** шітом іншої висоти одразу на тапі — анімація натискання й переїзд висоти конкурували. (3) Дві різні форми кнопок на одному рядку без спільного тіла.

**Рішення.**
1. **Кнопки — закріплений низ, поза прокруткою:** `sh-box` — flex-колонка зі стелею; тіло `flex:1;min-height:0;overflow-y:auto`; ряд кнопок `flex:none` + `padding-bottom:calc(14px + env(safe-area-inset-bottom))`. Вимір: низ кнопок ≤ висоти екрана в найнижчому вікні (375×634, Safari з панеллю).
2. **Підтвердження рядка — на місці:** кошик → дограє своя анімація (~200 мс, кришка) → **сам контрол** стає «↩ | Прибрати» (іконка повернення, не «Ні»: «Ні | Прибрати» читається як загадка); 4 с без вибору → назад. Другого шіта нема — нема стрибка висоти.
   **Відворотне «прибрати» на ПК — без підтвердження: одразу + «Повернути» на місці (AE S135, вирок Konst на примірку AE-Simulator:docs/shots/AE-CFM_remove/ (історія git до `ae353a6`) v3; замінює «Вагу в підтвердженні» S134 — червона суцільна «муляла око»: не видно предмет, кнопки як CTA, заливки «дешево»).** Предмет зникає одразу, на **його ж місці** — нейтральний рядок «Розділ «Х» прибрано · 8 с · [Повернути]»: «Повернути» — звичайна кнопка родини (`.btn`), **без підкреслення й значка** (підкреслення = посилання; `ui_lint` №45 «кнопка-посилання»); секунди видно, тонка смужка-час кольору прогресу родини; **відлік стоїть, поки миша в рядку або фокус на кнопці** (WCAG 2.2.1 «Timing Adjustable»; MUI #5218); фокус лишається на рядку (не красти фокус — Tab веде до кнопки); Ctrl/Cmd+Z — те саме; **запис — лише після відліку**, закрили вікно раніше — запис одразу; кілька за відлік — одним записом; у навігації предмет перекреслено. У меню «Прибрати» — червоним рядком **під роздільником**, тим самим класом, що інші «прибрати» (родина). 8 с — середина 4–10 с дизайн-систем (мокап GPT Konst S135 — 8–10). Не беремо: тост унизу над вмістом (людина дивиться на предмет, не на кут), зелену галочку (зелений = успіх), заливку кнопки. Світ: Carbon «Common actions» (прибрати зі списку — не виділяти) · Cloudscape «One-click delete» (+ «Повернути») · saasui.design / LogRocket (undo краще за «Ви впевнені?» для відворотного), 07.11.2026. **Підтвердження лишається** лише для невідворотного (видалити сценарій назавжди) — там вікно `confirmAction` (A59) з дією як головною кнопкою. «Сховати» ≠ «Прибрати»: сховати — предмет лишається власнику сірим «Приховано», повернути будь-коли; прибрати — зникає, повернути — 8 с або список «Прибрані …» внизу. Прилад-зразок — `AE-Simulator:tools/stand/a3/instr_walk_v1.py` (S135).
3. **Дві дії рядка — одне тіло:** перемикач «↻ Ще раз | 🗑» (одна висота, короткий розділювач посередині, не на всю висоту), як сегмент-контрол.
4. **Наступний шіт — після натискання:** якщо дія все ж відкриває інший шіт, відкривати його, коли дограла анімація натискання (~150–250 мс): швидше — анімацію не видно, повільніше — відчувається затримка.

**Рама стоїть, гортається середина — і «липкий» підвал не заміна** (QR Lens CC-12, телефон Konst 14.10.2026; шіт фільтрів, у колег більше мереж і міст). Симптом: гортався ВЕСЬ шіт — шапка з ✕ їхала геть, протягнутий угору шіт показував порожнє тло під кнопкою. Корінь: замість п.1 зробили `position:sticky` на підвалі всередині прокручуваного `sh-box` — кнопка трималась, але рама гортала все інше. Ліки — п.1 дослівно:
```css
.sh-box{max-height:85dvh;overflow:hidden;display:flex;flex-direction:column}   /* висота за вмістом: мало чіпів — шіт низький */
.sh-grip-w,.sh-head,.sh-foot{flex:none}
.sh-list{flex:1 1 auto;min-height:0;overflow-y:auto;overscroll-behavior:contain}   /* min-height:0 — інакше flex не дасть тілу стиснутись (moduscreate) */
```
HTML — секції обгорнути в `.sh-list` (шапка й підвал — поза ним); свайп «закрити» читає `scrollTop` саме цього скролера; кромка A109 — `fade-t/fade-b` на скролі. Перевірка: тест «вмісту в 7 разів більше» — `box.scrollTop` 0, шапка не зсунулась, кнопка в кадрі, щілини під шітом 0 (зразок — `QR-Lens:tools/qr_sr_sheet_test.mjs`). Вирок — телефон Konst 14.10: «щит виправився».

**На телефоні «Повернути» — тостом із кільцем часу над прев'ю, не рядком на всю ширину** (Konst 22.12.2026: «огроменна кнопка… краще у вигляді тосту з анімацією таймера навколо кружка») — коли й навіщо `A135`, сам тост `A142`.

**Анти.** Кнопки дій у прокрутці високого шіта; `position:sticky`-підвал у прокручуваній рамі замість flex-колонки (шапка їде, протяг показує тло); підтвердження окремим шітом іншої висоти просто з рядка шіта; «Ні» поруч із дією як другий сегмент; кнопка з рамкою поруч із голою іконкою-дією в одному рядку.

**Машина бачить** (`lens-governance:tools/claude-code/ui_lint.mjs` перевірки 10–11, 10.10.2026): «дія в прокрутці» (✗: широку кнопку дії не видно повністю без прокрутки; ганяти й на `--width 375 --height 634`) · «кнопки ряду» (⚠: різна висота сусідніх кнопок). **Очі:** стрибок висоти між шітами та обрізана анімація натискання — машиною не міряються. **+ №21 «шапка в прокрутці»** (✗, 14.10.2026): прокрутка в нерухомому шарі, серед перших трьох її дітей — шапка з кнопкою, не sticky; на старому шіті фільтрів QR ✗, на виправленому — тиша.

**Межа з A59.** `confirmAction` (окремий шіт) — коли підтвердження відкривається з екрана **без** шіта; з рядка всередині шіта — на місці (A108).

*Провенанс:* QR Lens CC-7 (`QR-Lens:tools/QR_Lens_zvit_template.html` — шіт «Сервер», перемикач `.zv-seg`), вирок телефона Konst 10.10.2026; журнал гачків `lens-governance:tools/claude-code/hooks/HOOK_JOURNAL.md` §1 рядок 10.10 «пропуск Konst ×4».

## A109. Кромка прокрутки (scroll edge fade) — вміст тоне біля краю, коли далі ще є ✅

**Тригер.** Шіт чи панель із прокруткою всередині (історія, список, довгий стан): людина не бачить, що нижче ще є рядки, і вважає видиме — усім (Konst 11.10.2026: «нативно підказати, що внизу є ще дані»).

**Рішення.** Маска на самому блоці прокрутки (не на шіті й не на сторінці) — вміст біля краю плавно тоне в тло шіта; яка кромка — за станом прокрутки, класи ставить JS:
```css
.list.fade-b{-webkit-mask-image:linear-gradient(#000 calc(100% - 40px),transparent);mask-image:linear-gradient(#000 calc(100% - 40px),transparent)}
.list.fade-t{-webkit-mask-image:linear-gradient(transparent,#000 28px);mask-image:linear-gradient(transparent,#000 28px)}
.list.fade-t.fade-b{-webkit-mask-image:linear-gradient(transparent,#000 28px,#000 calc(100% - 40px),transparent);mask-image:linear-gradient(transparent,#000 28px,#000 calc(100% - 40px),transparent)}
```
```js
function edgeFade(el){ if(el._edge)return; el._edge=true;
  const f=()=>{ el.classList.toggle('fade-t',el.scrollTop>2); el.classList.toggle('fade-b',el.scrollTop+el.clientHeight<el.scrollHeight-2); };
  el.addEventListener('scroll',f,{passive:true}); try{new ResizeObserver(f).observe(el)}catch{}; new MutationObserver(()=>requestAnimationFrame(f)).observe(el,{childList:true,subtree:true}); f(); }
```
Початок списку — лише нижня кромка; кінець — лише верхня (зникнення нижньої і є підказка «далі нічого»). Знизу ширше (40 px), зверху вужче (28 px): унизу — обіцянка, зверху — памʼять.

**Чому не інакше.** (1) **Один** градієнт із кількома точками, не кілька масок через кому — кілька градієнтів у `mask-image` зламались у Safari 15.4 (bugs.webkit.org/show_bug.cgi?id=240324, станом на 11.10.2026); один — вирок телефона Konst ✅. (2) JS-класи, не `animation-timeline: scroll()` — підтримка в Safari різних версій розходиться (огляди 2026, не перевірено на пристрої). (3) «Тіні прокрутки» фоном (scroll shadows) — на iOS роками ламались (css-tricks, 2022).

**Межа — НЕ на головному екрані зі скляними панелями.** Маска робить свій шар композиції: скло (`backdrop-filter`, A55) у ньому чи поверх нього може втратити розмиття (Framer, гайд Safari, 2026), а прокручується там уся сторінка; скляні app bar / tab bar і так кажуть «під ними є вміст». Кромка — для блоку прокрутки всередині шіта чи картки.

**ПК-панель зі списком групами (AE S136, примірка `AE-Simulator:archive/shots/AE-PORT_talk_review_v1.md` v5; Konst: «фейд контрольовано всередині картки — розповсюдити на весь прод»):** рецепт той самий — маска на самому блоці прокрутки, класи за станом; якщо в списку **прилиплі заголовки груп** (`position: sticky`) — лише **нижня** кромка: верхня розмила б заголовок, а «пам'ять» тут тримає сам заголовок. `overscroll-behavior: contain`, щоб колесо миші на краю не крутило сторінку.

**ПК: липкі шапки, смуга прокрутки, один компонент (AE S138, В-341; обхід усіх екранів — `AE-Simulator:archive/briefs/AE-FADE_brief.md`):** (1) верхня кромка — **лише без липкої шапки** в блоці (шапка колонки, шапка таблиці, заголовок групи): її тло й тінь уже межа, маска її б топила; нижня — без липкого підвалу; (2) **смуга прокрутки поза маскою** — класична смуга (Windows) живе в боксі блоку й тоне разом із вмістом; маска — два шари: `var(--edge-m) 0 0/calc(100% - var(--sbw)) 100% no-repeat, linear-gradient(#000,#000) 100% 0/var(--sbw) 100% no-repeat`, `--sbw` = `offsetWidth − clientWidth − рамки` міряє JS (pqina «Fade out overflow», tw-fade, 10.11.2026). Кілька шарів маски — ризик лише Safari 15.4 (вище): для ПК-продукту на Chrome / Edge — так, для iOS — один градієнт і overlay-смуга; (3) **один компонент + реєстр місць** (`EDGE` + `EDGES` і один `MutationObserver`), гейт обходить усі стани з найгіршим вмістом і червоніє на блоці з прихованим вмістом без кромки (`AE-Simulator:tools/stand/a3/edge_walk_v1.py`); прогін — з видимою смугою прокрутки (Playwright її ховає). Рецепт ⟂ світ ⟂ замір: рецепт — маска за станом; світ — clear zone під липкою шапкою (tw-fade, Mantle) — не беремо, тінь шапки вже межа.

**Анти:** маска на шіт цілком (тоне й шапка з «Закрити» — A108); кромка завжди, навіть коли все влазить (клас лише за станом); тінь-смужка замість кромки (читається бордером).

**Картка зі своєю прокруткою — список у шіті, що росте (QR Lens CC-11, 13.10.2026; примірка `QR-Lens:lens/shots/QRL-13_sr_card/`, обрано Б; Konst: «картка не має розтягуватись на 10 людей; видно і людей, і «Про застосунок»»).** <!-- copy-ok: прецедент спільний для двох рецептів -->
- **Коли:** однакових рядків у картці > 5 (поріг `SR_CAP`); ≤ 5 — звичайна картка без своєї прокрутки. Діє на **будь-яку** групу (область, розділ), не лише на ту, що виросла сьогодні.
- **Висота:** 4,6 рядка за **справжньою** висотою рядка (`offsetHeight`, не константа в px) — половинка наступного рядка каже «є ще».
- **Кромка тут — 32 px знизу / 24 зверху** (не 40): 40 з'їдає половинку рядка-підказки (замір на примірці). Клас за станом прокрутки, як вище.
- **Межа жесту:** `overscroll-behavior:contain` на внутрішньому скролері — доїхав до краю картки, шіт не підхоплює (developer.chrome.com).
- **Свайп-закриття шіта:** «на нулі» = прокрутка шіта **+** прокрутка картки під пальцем; інакше свайп униз у прокрученій картці закриває шіт.
- **Обране — у полі зору:** на відкритті картка прокручується до обраного рядка.
- **Заголовок над карткою** — підпис з іконкою (як шапки В шітів фільтрів), без числа, якщо число вже каже вибраний чіп.
```js
const SR_CAP=5,SR_SHOW=4.6;   // > SR_CAP рядків — своя прокрутка
function srCap(scr){ if(!scr.classList.contains('cap'))return; const row=scr.querySelector('.row'),h=row?row.offsetHeight:0;
  if(h){scr.style.maxHeight=Math.round(h*SR_SHOW)+'px';const sel=scr.querySelector('.row.sel');if(sel&&sel.offsetTop+h>scr.clientHeight)scr.scrollTop=sel.offsetTop-h;}
  if(!scr._f){scr._f=1;scr.addEventListener('scroll',()=>edge(scr),{passive:true});} edge(scr); }
// свайп-гард шіта: ss = sheetScroller.scrollTop + (e.target.closest('.scr.cap')?.scrollTop||0)
```
**Анти (вкладена):** картка росте з кількістю людей, а дія / «Про застосунок» під нею їде за край · вкладена прокрутка без `contain` · кромка 40 px над половинкою-підказкою · висота картки в px константою (рядок змінить шрифт — і половинка зникне).

**Машина:** `tools/claude-code/ui_lint.mjs` перевірка 18 «кромка» — блок прокрутки в шіті (предок `position: fixed`), вміст ховається ≥ 40 px, маски нема → ⚠ · **19 «картка-список»** — картка в шіті з ≥ 6 однаковими рядками вища за половину прокрутки і без своєї → ⚠ · **20 «вкладена прокрутка»** — прокрутка в прокрутці без `overscroll-behavior: contain` → ⚠ (CC-11; зуби — `ui_lint selftest`, на справжньому QR: старий шіт ⚠, новий — тиша).

*Провенанс:* QR Lens CC-8 (`QR-Lens:tools/QR_Lens_zvit_template.html` — `edgeFade`, шіти адмінки «Історія», «Сервер»), вирок телефона Konst 11.10.2026 («прям чудово»). Картка зі своєю прокруткою — QR Lens CC-11 (`QR-Lens:tools/QR_Lens_template_v2.html` `srCap`, тест `QR-Lens:tools/qr_sr_sheet_test.mjs`), вирок телефона Konst 13.10.2026 («дуже добре»).

## A124. Що під аркушем і випадайкою (підкладка): 5 варіантів, тон теми, прогресивне розмиття вкладеними шарами, «застосунок відступає» ✅ (iPhone XS, EquipLens 28.11.2026)

**Задача.** Аркуш (A17–A18) чи випадайка (A6 · A90) відкрились — що робити з екраном під ними. Звична чорна 0,5 (A18) — найдешевша, але «гасить» аврору. Бриф Konst «паперовий progressive blur» (EquipLens S48) → примірка 5 варіантів на справжньому білді, обидві теми з авророю, лічильник пауз між кадрами на пристрої.

**Подивитись знову** (Konst: «щоб я не згадував чи не шукав заново, які бувають варіанти»): `EquipLens:lens/shots/DES-1_scrim/` — `python3 lens/shots/DES-1_scrim/make.py <тека>` збирає сторінку на **поточному** білді, `npx wrangler@4 preview --name scrim --config <тека>/wrangler.toml` → прев'ю воркера (`tools/cloudflare/CLOUDFLARE.md` §2-б). Кнопки А–Д, «Прогнати всі», «Скопіювати заміри» (модель, DPR, паузи — у чат). Смуги обох тем — `light.webp` · `dark.webp` там же.

| | що під аркушем | iPhone XS, iOS 18.7 (60 Гц, крок 17 мс): типова найдовша пауза · ривків за відкриття | вирок Konst 28.11 |
|---|---|---|---|
| А | чорна 0,4 (класика: A18 — 0,5) | не заміряно (не потрапив у «Скопіювати заміри») | «теж варте уваги» — записати як варіант |
| Б | тон кольору полотна теми: 15 % угорі → 92 % біля аркуша; розмиття нема | 23–39 мс · 0–2 | — |
| В | тон Б + застосунок відступає (`scale(.93)`, радіус, чорне тло — як iOS · Vaul) | **крок 27–37 мс (≈ 30 кадрів/с)**, 43–73 мс · 5–10 | «реально як наче імітує нативний застосунок… круто» — сподобався, **не прийнято** (не вибір, а зразок, який не загубити) |
| Г | тон Б + 2 шари розмиття 3 і 8 px, **вкладені** (площа 130 % екрана) | 17–52 мс · 0–2 (раз 135 мс на випадайці) | «зафіксувався для себе на варіанті Г»; «гортаю — дискомфорту нема» в обох темах |
| Д | тон Б + 4 шари 2 · 4 · 8 · 16 px на весь екран (як у автора брифу, 400 %) | 17–47 мс · 0–2 | «гарніший, ніж Г… лагів немає» — **обрано** (нижче) |

**Рішення EquipLens (28.11.2026):** Konst доручив вибір агенту («ти вибереш самостійно… я тобі довірив») → **Д**: «паперовий» ефект і є метою брифу, Д гарніший на око Konst, а на найстаршому цільовому iPhone (XS, A12) коштує стільки ж, скільки Г. **Запасний — Г** (той самий код, інший набір шарів — одна константа), якщо Android покаже ривки: ціну розмиття несе GPU, а CPU-сповільнення DevTools GPU не сповільнює (developer.chrome.com/blog/devtools-grounded-real-world, 04.2025) — емуляція в Chromium Д не судить, суддя — справжній Android.

**Висновки замірів.** (1) На A12 (XS) розмиття Safari майже безплатне: Г ≈ Д ≈ Б за паузами — дорогим виявилось **не розмиття, а відступ застосунку** (В): трансформ `#app` зі скляними дітьми (острівець, капсула) щокадру → удвічі менше кадрів. (2) Одна пауза 25–50 мс на першому кадрі є навіть у Б без розмиття — це монтування шарів, не їхня ціна. (3) Вибір Г ⟂ Д — смак, не швидкодія (на XS; Android — не заміряно).

**Будова (обов'язкове для Г і Д):**
```css
.scrim{position:fixed;inset:0;z-index:40}              /* контейнер БЕЗ opacity/transform/filter — інакше backdrop root, розмиття бачить порожнечу */
.scrim>i{position:absolute;left:0;right:0;opacity:0;transition:opacity .3s cubic-bezier(.32,.72,0,1)}   /* стоп-кадр; рух — «Рух підкладки» нижче (S59: ця крива на 4 шарах — «бац») */
.scrim.on>i{opacity:1}                                   /* opacity руху — на кожному шарі */
.wash{top:0;bottom:0;background:linear-gradient(to bottom,
  color-mix(in srgb,var(--canvas) 15%,transparent),color-mix(in srgb,var(--canvas) 92%,transparent))}
.blur{-webkit-backdrop-filter:blur(var(--b));backdrop-filter:blur(var(--b))}   /* маска — НА ЦЬОМУ Ж елементі (glass_FINDINGS §9a) */
/* Г: слабкий шар під усією зоною, сильний — лише ближньою смугою поверх (glass_FINDINGS §9f: стик у стик дає «дірку») */
.b3{--b:3px;top:15%;bottom:0;-webkit-mask-image:linear-gradient(to top,#000 65%,transparent);mask-image:linear-gradient(to top,#000 65%,transparent)}
.b8{--b:8px;top:55%;bottom:0;-webkit-mask-image:linear-gradient(to top,#000 45%,transparent);mask-image:linear-gradient(to top,#000 45%,transparent)}
/* Д: 4 шари top:0;bottom:0, --b 2/4/8/16px, маски to top: #000 70%→100% · 50%→75% · 30%→55% · 10%→35% */
```
Порядок у DOM: шари розмиття → тон → аркуш. Шари **монтуються лише відкритими** і знімаються після руху закриття. Випадайка згори — ті самі шари дзеркально (`to bottom`, `top` ↔ `bottom`), а **капсула-джерело — над підкладкою** (`z-index` шапки вище за скрим, поки випадайка відкрита): інакше тон ховає кнопку, з якої меню вийшло.

**В (відступ) — якщо колись беремо:** `transform` на батькові ламає `position:fixed` нащадків → `#app` на час відкриття стає вікном (`position:fixed;inset:0;overflow:hidden`, фон полотна й аврори — на ньому), вміст зсувається на `-scrollY`, `html` — чорне тло; після закриття — назад і `scrollTo` на те саме місце. Ціна на XS — 30 кадрів/с; перед портом — замір на новішому iPhone і Android, а скло острівця на час руху — без `backdrop-filter` (кандидат, не перевірено).

**Перевірка:** лічильник пауз rAF у сторінці (поріг ривка — від 10-го процентиля кроку, не від медіани: інакше повільне все дає «ривків 0») — бачить головний потік, не всі ривки компоновки (web.dev/articles/smoothness, 27.11.2026), тож вирок — око на пристрої. **Знімки розмиття — лише Chromium:** Playwright WebKit на Linux `backdrop-filter` не малює (glass_FINDINGS §9f). Суддя поведінки — `EquipLens:lens/shots/DES-1_scrim/shoot_scrim.js` (обидва рушії, `--inject`). **Профілі пристроїв** (💡 Konst 28.11, «iPhone-профіль… дзеркально, з адаптацією під пристрій»): кожен рушій судить лише те, що вміє чесно — WebKit з профілем iPhone (`devices['iPhone X']` = XS, 375×812, DPR 3) — верстку, переноси, поле дотику; Chromium з тим самим профілем — розмиття; Chromium Pixel — Android; безпечні зони Playwright не емулює (`env()` = 0) — суддя підставляє (iPhone 47 / 34). Плавність — у жодному профілі. Зразок — `EquipLens:lens/shots/DES-1_head/shoot_head.js`.

**Рух підкладки — не «бац» (EquipLens S59, 04.12.2026, запис iPhone XS):** однакова прозорість `o` на k шарах розмиття разом покриває 1 − (1 − o)^k, а крива `(.32,.72,0,1)` за 0,3 с дає o ≈ 0,1 уже в перший кадр → на 60 к/с різкість сторінки 36 → 4,5 за **один** кадр (88 %), яскравість 78 % — око бачить «бац» і другий рух окремо від панелі. Ліки (примірка `EquipLens:lens/shots/DES-1_head/fit_head.js` `scrimRun`, ряд «Перетікання» Пт3 · Пт4): (1) **затемнення — разом із появою**, а не до неї (як iOS: `animateAlongsideTransition` у `presentationTransitionWillBegin` — developer.apple.com UIPresentationController, 04.12.2026); (2) шари вмикаються **по черзі від найслабшого** (2 → 4 → 8 → 16 px — розмиття росте, як фокус; developer.chrome.com/blog/animated-blur, 04.12.2026) або кожен шар бере o = 1 − (1 − c)^(1/k) — разом ідуть за потрібною кривою c; (3) повільний старт (`smoothstep`), не коротше ≈ 0,42 с; ключовими кадрами WAAPI. Суддя — покрив розмиття 1 − Π(1 − o) за кадр ≤ 0,12 (`EquipLens:lens/shots/DES-1_head/dew_head.js` БЕЗ БАЦУ; стара крива — ±0,38). Вирок — запис телефона.

**Анти:** шари стик у стик · маска на обгортці, а не на шарі з `backdrop-filter` · `opacity` анімувати на контейнері шарів · В на старих iPhone без заміру · підкладка накриває кнопку-джерело випадайки · «4 шари на весь екран» як дефолт без заміру на слабкому Android (Adreno — гальмування залежить від драйвера, розвідка S48) · `prefers-reduced-transparency` як єдиний запасний шлях (у Safari його нема, caniuse до 27.2) — лише `@supports`.

**Зв'язок:** A17–A18 (аркуш, його рух) · A90 🔒 (≤ 5 пунктів, прив'язаних до кнопки, — поповер, не аркуш) · A6 (випадайка теми) · `kernel/Lens_glass_FINDINGS.md` §9a · §9f · `kernel/Lens_fx_candidates.md` FX-7.

*Провенанс:* EquipLens S48 (27–28.11.2026), примірка `DES-1_scrim` v2, прев'ю `scrim-equiplens`; заміри iPhone XS iOS 18.7 — Konst 28.11.2026 («Прогнати всі» → «Скопіювати заміри»).
