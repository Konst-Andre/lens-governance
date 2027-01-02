> живе доки: назавжди (вічне, wsd 1.8) · читається ТОЧКОВО за індексом
> KERNEL v2 · 31.07.2026 — спільне ядро сімейства Lens (переносне між Projects, `Lens_NEWPROJECT_bootstrap.md`)

# Lens — iOS / PWA Cookbook · Том 5 — Рух і жест

> **Тригер тому.** воно рухається не так · жест б'ється зі скролом · тап не відчувається · джанк на девайсі
>
> **Маршрутизатор — `Lens_cookbook_INDEX.md`**: задача → запис → том, і мапа номер → том.
> Загальний контекст (джерело коду, тестова база, маркування ✅ / 🔧 / 🆕🔒) живе там і **тут не дублюється**.
>
> **Записи тому** — мапа `Lens_cookbook_INDEX.md` §3 (ручний перелік тут прибрано 18.11.2026: відставав на 1–17 записів; мапу звіряє `tools/claude-code/cookbook_check.py`).
>
> **Зовнішні залежності.** A57 — звід над **A18** (том 2), **A27** (том 1), A54/A56 · A67.1 = база **A67** + **A54** (тут же) · A72 = база **A70** (тут же) + **A45** (том 3)
>
> **Нумерація наскрізна для всіх томів** — A-номери не змінювались при розпилі. Діапазони розривні; адресує індекс, не діапазон.

-----

## A44. Горизонт-свайп поверх скрол/тап-контенту — axis-lock + `passive:false` ✅

**Задача.** Додати горизонтальний свайп (зміна місяця / сторінки / вкладки) на елемент, що водночас **вертикально скролиться** і/або має **тап-цілі** (клітинки, кнопки). Три загрози: (1) нативний вертикальний скрол смикає вікно під час горизонт-жесту; (2) горизонт-свайп випадково спрацьовує як тап; (3) sheet/сторінка закривається вертикальним «хвостом» жесту.

**❗ Куди вішати — головне.** НЕ на поверхню, що володіє **тап-цілями** (сітка днів, список-вибір). Свайп там краде тап: «неохайний» тап із горизонт. зсувом >10px лочиться в `x`, `preventDefault` гасить `click`. Вішати на **виділену nav-смужку** (хедер `◂лейбл▸`, таб-бар), де тап-цілі — лише стрілки (а їх захищає `_swiped`-guard). *(Прецедент: Drive Lens Batch 25 повісив свайп на `.cal-grid` → зламав вибір днів; 25.1 переніс на `#calHdr`.)*

**Канон — axis-lock end-only (3 слухачі):**

```js
function bindSwipeX(el, step){              // step(dir): -1 назад / +1 вперед
  if(el._sw)return; el._sw=true;
  let sx=0,sy=0,ax=null;
  el.addEventListener('touchstart',e=>{sx=e.touches[0].clientX;sy=e.touches[0].clientY;ax=null;el._swiped=false;},{passive:true});
  el.addEventListener('touchmove',e=>{const cx=e.touches[0].clientX-sx,cy=e.touches[0].clientY-sy;
    if(ax===null&&(Math.abs(cx)>10||Math.abs(cy)>10))ax=Math.abs(cx)>Math.abs(cy)?'x':'y';
    if(ax==='x'){e.preventDefault();el._swiped=true;}},{passive:false});   // ❗ preventDefault ЛИШЕ на x
  el.addEventListener('touchend',e=>{const dx=e.changedTouches[0].clientX-sx,dy=e.changedTouches[0].clientY-sy;
    if(ax==='x'&&Math.abs(dx)>Math.abs(dy)&&Math.abs(dx)>50)step(dx<0?1:-1);},{passive:true});
}
```

**Чому саме так (кожен рядок — захист):**

- **`touchmove` під `{passive:false}` + `preventDefault()` ЛИШЕ коли `ax==='x'`** — ключ проти «дьоргання». Якщо лишити touchmove `passive:true` (або preventDefault на будь-якій осі) — браузер під час горизонт-свайпу **паралельно котить вертикальний скрол**, і вікно стрибає вгору-вниз. `preventDefault` тільки на зафіксованій осі x глушить нативний скрол **виключно** для горизонт-наміру; вертикальний скрол лишається рідним.
- **Поріг axis-lock 10px** — лочимо вісь раніше, ніж щось рухнеться помітно (порівняй A22 slop=10).
- **Спрацювання 50px на `touchend`** (end-only, як A18/A19/A22) — без live-follow; рішення одне, на відпусканні.
- **Прапор `_swiped`** — у `click`-хендлері контенту перша дія: `if(el._swiped){el._swiped=false;return;}`. Інакше довгий горизонт-свайп може довести `click` і вибрати клітинку «під пальцем».
- **`_sw` once-for-life** — слухачі вішати один раз на сам елемент (він переживає `innerHTML`-перемальовку дітей), не на щораз новий вузол (A21).

**Спорідненість.** A22 (swipe-row) — **той самий axis-lock end-only механізм** (не «passive без preventDefault», як писалось раніше). ⚠️ **Корекція (batch41):** swipe-row теж під `{passive:false}` + `preventDefault()` ЛИШЕ на осі `x`, бо `.sw-row` сидить у вертикально-скрольному списку → без цього горизонт-свайп смикає сторінку. Різниця A22↔A44 не в `passive`, а в тому, **КУДИ вішати** слухач: A22 — на сам рядок-`front` (тап-ціль = весь рядок, edit/close арбітрить `moved`-прапор); A44 — на виділену nav-смужку (бо під свайпом Є дрібні тап-цілі стрілок). **Правило вибору (спрощене):** під свайпом Є вертикальний скрол АБО sheet-close? → `passive:false`+preventDefault-на-`x` (майже завжди — обидва A22/A44). «Чистий passive без preventDefault» — лише якщо під елементом ГАРАНТОВАНО нема ні вертикального скролу, ні sheet-close (рідко).

**Співжиття зі sheet-swipe-close (A19).** Якщо елемент усередині bottom sheet — тримати його в прапорі `ig` слухача A19 (`.cal-grid`/`.mg-grid`/`.fg-grid`/`.pk-list`), щоб вертикаль не закривала sheet. Горизонталь свою бере A44, вертикаль — нейтральна (ні скрол, ні close).

**Доповнення — пігулка-рік: свайп + тап на ОДНОМУ елементі (Drive Lens B29/B29.1).** Рік-пігулка `◂2026▸` бере свайп року через `bindSwipeX` напряму. Ключовий нюанс: **той самий елемент може нести І свайп (`bindSwipeX`), І тап-дію (`click`)** — арбітр `_swiped`. У B29.1 тап рік-пігулки = «назад до днів»; `click`-хендлер першим рядком `if(el._swiped){el._swiped=false;return;}` (читає прапор, що його ставить власний `bindSwipeX` цього ж елемента). Тобто `_swiped`-guard захищає не лише стрілки-сусіди, а й **тап-дію самої свайп-смужки**. Пігулка — спільний клас `.mg-y` для range-календаря (`calMgY`) і Tab-4 (`mgYear`); тап-назад чіпляти **тільки до `calMgY` через id** (Tab-4 не має денної в’юшки — toggle-мови там нема; ізоляція 14.10). *Device-validated B29.1.*

*(Drive Lens: місяць-свайп Tab-4 Batch 22 — base; календар-діапазон Batch 25 — переніс із `preventDefault`. Узагальнено з A22 Batch 11. Свайп календаря — device-test pending; `[18.11.2026]` — і досі: до вироку пристрою свайп календаря не портувати як перевірений (FAB-1 В7, наступна звірка — 15.12.2026).)*

## A54. Анімований повзунок сегмент-перемикача (constant-width slide) ✅

**Що це:** активна «пілюля» в сегмент-перемикачі **їде** до обраного сегмента (slide + легка пружина), а не блимає. Один механізм покриває всі перемикачі продукту: еталон `#seg` (фільтр Огляд/Журнал, він же в Tab-4 «Місяць»), `#r-type` (тип запису в шіті, **кольоро-залежний**), `#flSeg` (період на табі Паливо).

**Принцип:** сегменти — рівні `flex:1`; окремий абсолютний `.seg-thumb` позиціюється під активним через **вимір `getBoundingClientRect`** (не CSS-формула — стійко до різної ширини тексту). Анімуються `transform` (зсув) + `width`. Per-instance (кожен перемикач має свій thumb). Текст сегментів — над thumb (`z-index`), фон/тінь активного несе сам thumb.

**CSS:**

```css
:root{--seg-dur:450ms; --seg-ease:cubic-bezier(.34,1.56,.64,1);}  /* пружина B; 450 = DRIVE seg device-валідовано (300 задовгий навіть для 3-seg, 14.13). QR A54-капсула розійшлась device-тюном → 500ms/cubic-bezier(.34,1.70,.64,1) (batch44_2 р.73) — per-product, не дрейф */
.seg{display:flex;background:var(--surface-3);border-radius:var(--rs);padding:3px;gap:2px;flex:1;position:relative;overflow:hidden;min-width:min-content}
.seg-i{flex:1;...;color:var(--text-secondary);transition:color .14s;position:relative;z-index:1}  /* лише текст+колір */
.seg-i.act{color:var(--accent)}
.seg-thumb{position:absolute;top:3px;bottom:3px;left:0;width:0;border-radius:8px;background:var(--thumb-bg);box-shadow:var(--thumb-sh);border:1px solid var(--thumb-bd);transition:transform var(--seg-dur) var(--seg-ease),width var(--seg-dur) var(--seg-ease);pointer-events:none;z-index:0;opacity:0}
.seg-thumb.seg-no-anim{transition:none}  /* снап на лейаут/тему/resize/init — без слайду */
@media(prefers-reduced-motion:reduce){.seg-thumb{transition:none}}
/* кольоро-залежний підтип (type-seg): thumb міняє колір під активний тип через [data-active] */
.type-seg[data-active="work"] .seg-thumb{background:var(--accent-soft);box-shadow:var(--sh1);border-color:transparent}
.type-seg[data-active="vibe"] .seg-thumb{background:var(--vibe-soft);box-shadow:var(--sh1);border-color:transparent}
[data-theme="dark"] .type-seg[data-active] .seg-thumb{background:var(--surface-4)}  /* темна: обидва типи surface-4 (об'єм тоном, A45) */
```

**JS:**

```js
function ensureThumb(seg){let t=seg.querySelector('.seg-thumb');if(!t){t=document.createElement('span');t.className='seg-thumb';t.setAttribute('aria-hidden','true');seg.insertBefore(t,seg.firstChild);}return t;}
function placeThumb(seg,snap){
  if(!seg)return;const t=ensureThumb(seg),act=seg.querySelector('.seg-i.act, .ty-i.act');
  if(!act){t.style.opacity='0';return;}
  if(seg.classList.contains('type-seg'))seg.dataset.active=act.dataset.ty;   // кольоро-залежність
  const sr=seg.getBoundingClientRect(),r=act.getBoundingClientRect();
  if(r.width===0){t.style.opacity='0';return;}   // ще не в лейауті (схований таб/рядок) — переміряємо наступним хуком
  const apply=()=>{t.style.width=r.width+'px';t.style.transform='translateX('+(r.left-sr.left)+'px)';t.style.opacity='1';};
  if(snap){t.classList.add('seg-no-anim');apply();requestAnimationFrame(()=>requestAnimationFrame(()=>t.classList.remove('seg-no-anim')));}
  else apply();
}
function placeAllThumbs(snap){document.querySelectorAll('.seg,.type-seg').forEach(s=>placeThumb(s,snap));}
```

**Коли снап (`snap=true`), коли слайд (`false`):** слайд — лише на **реальну зміну вибору** (тап). Снап — на init, зміну теми, resize, показ табу, відкриття шіта, зміну ширини сусіда. Прапор «змінилось?» тримати окремо (`_lastFilter`, `_lastFuelScope`), а не виводити з факту виклику render.

**Хуки перерахунку (де кликати `placeAllThumbs`/`placeThumb`):** `DOMContentLoaded`, `document.fonts.ready`, `resize` (через rAF), перемикання теми, перемикання табу, **відкриття шіта** (закритий шіт = width 0 → guard; снап у `requestAnimationFrame` коли видимий).

**ПК-варіант — повзунок псевдоелементом і «дім» доріжки (AE S137, 09.11.2026; `AE-Simulator:site/index.html` `swSync`, В-337):** повзунок — `::before` перемикача з `--sw-x/-w/-y/-h` (вимір `offsetLeft` / `offsetWidth` натиснутого), без зайвого елемента; ключ перемикача (`data-sw`) пам'ятає натиснуте — новий елемент після перемальовування їде від старого місця лише на справжній вибір, перший показ і `ResizeObserver` — снап. 260 мс `cubic-bezier(.34,1.25,.64,1)` (на ПК коротше за мобільні 450 мс). **Доріжка — втоплена** (Konst: «капсула живе у своєму домі»): тепле тло, тінь усередині згори (світло падає згори) + світла кромка знизу; повзунок над нею піднятий (градієнт + тінь); сегменти на доріжці прозорі, наведення — світліше, не темніше. Один компонент на всі такі перемикачі продукту (AE: «Як прийшов клієнт» ≡ «Система»).

**Урок 1 — `overflow:hidden` на флекс-ЕЛЕМЕНТі обнуляє його `min-width:auto`→0.** `.seg` має `overflow:hidden` (кліпає overshoot пружини) — це скидає `min-width:auto` в 0, і перемикач стискається нижче суми сегментів (обрізає «Всі»). Фікс: `min-width:min-content`. **Scope-guard:** потрібен **лише** коли елемент тисне флекс-сусід (`.seg` поряд з date-btn у `.filter-row`); `.type-seg` у блочному `.fld` сусіда не має → `min-width` не треба. Не переносити фікс наосліп — перевіряти причину (wsd 14.6-споріднено).

**Урок 2 — перераховувати позицію thumb на БУДЬ-ЯКУ зміну лейауту/видимості сусіда.** Ширина date-btn змінилась (інша дата) → релейаут seg → thumb зміщується: снап. Показ табу / відкриття шіта: width 0→N → переміряти. Тобто thumb прив’язаний не до «кроку анімації», а до геометрії, яку треба заміряти після кожної зовнішньої зміни.

**Урок 3 (b34) — animated thumb вимагає ПОСТІЙНОГО seg-DOM.** Якщо панель навколо перемикача ре-рендериться (`innerHTML` перебудова щотапу) — thumb знищується й народжується на місці → **снап замість слайду**, навіть з усією правильною CSS-інфрою. Корінь fuel-seg бага: `renderFuel` перебудовував увесь `fl-scroll`. Фікс: **відділити seg від тіла, що оновлюється** — seg рендериться раз (постійний), дані живуть в окремому контейнері (`#fl-body`), на тапі — лише тогл `.act` + `placeThumb(…,false)`. «Та сама CSS» ≠ «та сама поведінка», якщо життєвий цикл елемента різний (wsd 14.13).

**Узагальнення (QR Phase 3, B37) — persistent-DOM для БУДЬ-ЯКОГО анімованого стан-тоглу, не лише seg-thumb.** Той самий клас бага вбиває press-пружину (A67) на **чіпах фільтра**: якщо `render*` перебудовує `innerHTML` списку чіпів на кожен тап — чіп знищується посеред spring-повернення → смик замість пружини. Фікс ідентичний за духом: тогл стану **`data-v`-атрибутом** на ПОСТІЙНИХ вузлах (`el.classList.toggle('on', el.dataset.v===cur)` без rebuild) + **делегований `bindChipPress`** на постійний контейнер (переживає будь-який ре-рендер тіла). Сімейство: seg-thumb (цей A54), чіпи (тут), велика картка (A67.1 sig-guard) — **усі вимагають живого вузла на час анімації.**

**Анти:** перебудовувати seg на вибір (rebuild → снап); `placeThumb(true)` там, де очікується слайд; CSS-формула позиції замість виміру (ламається на різній ширині тексту); забути хук перерахунку при показі табу/шіта (thumb «застряг» на opacity 0). **Зв’язок:** A45 (об’єм тоном на темній — для thumb), A44/A50 (перерахунок лейауту календаря — спорідненість «міряй після зовнішньої зміни»), A53 (поряд у шіті Запис). *Drive Lens Batch 32 (база) → 33 (type-seg + 450) → 34 (fuel-seg постійний DOM).*

## A57. Motion-мова — драбина тривалостей + словник easing + снап/слайд ✅

**Що це.** Єдина система руху всіх Lens: одна **драбина тривалостей**, фіксований **словник easing**, і принцип **«снап на лейаут, анімуй на дію»**. Зводить розрізнені рішення A18/A27/A54/A56 в одну мову. Значення — з batch41, усі device-валідовані. Нова анімована поверхня **бере час із драбини**, не вигадує свій.

### Драбина тривалостей

|Час   |Для чого                                                |Приклади (batch41)                                                   |
|------|--------------------------------------------------------|---------------------------------------------------------------------|
|`.10s`|тактильний прес `:active{transform:scale(.96–.97)}`     |CTA, sum-cell, btn-pri, fl-cta, fg-cell, nav-i                       |
|`.12s`|фон-фідбек дрібних поверхонь                            |пігулки, icon-btn, menu-i, sh-x, chip-btn, date-btn, `tm-in` поп меню|
|`.14s`|колір/бордер/фон карток-рядків                          |rec, rf, inp, seg-i, ty-i, jd, cta-btn                               |
|`.15s`|app-bar elevation · nav-i колір · pk-chev оберт         |                                                                     |
|`.16s`|мульти-проп картка (border+bg+shadow+transform)         |sum-cell, sum-val                                                    |
|`.18s`|chevron-оберт · `.sw`-тогл (трек + палець)              |jd-chev, sw-tr(::after)                                              |
|`.20s`|swipe-row слайд `cubic-bezier(.4,0,.2,1)` · toast in/out|                                                                     |
|`.24s`|backdrop-fade (sh-bg opacity)                           |                                                                     |
|`.25s`|crossfade іконки теми (sun↔moon)                        |                                                                     |
|`.26s`|sheet-slide + sheet visibility-delay                    |                                                                     |

### Словник easing

- **короткий UI-фідбек (.10–.18s)** → `ease`/лінійний: миттєвий, без характеру.
- **структурний рух (sheets)** → `cubic-bezier(.32,.72,0,1)` — iOS-крива, м’який вихід (A18).
- **swipe-рядок** → `cubic-bezier(.4,0,.2,1)` — стандарт-decelerate (A22).
- **«живий» вибір (повзунок/капсула)** → **пружина з овершутом** (per-product, device-розійшлися — НЕ дрейф): seg-thumb — QR A54-капсула `--seg-dur:500ms` `--seg-ease:cubic-bezier(.34,1.70,.64,1)` (A54, `batch44_2` р.73); Drive `.type-seg` `450ms` `cubic-bezier(.34,1.56,.64,1)` (b33, 14.13); nav-капсула `--nav-dur:400ms` `--nav-ease:cubic-bezier(.34,1.3,.64,1)` (A56 — **м’якша** пружина, бо шлях довший). Пружина ТІЛЬКИ на selection-thumb, НЕ на структурному русі.
- **живий пульс** → `livePulse 1.4s ease-in-out infinite` (sync/live dot, A30).
- **«характер»-жест (expressive)** → WAAPI overshoot-pop **поза драбиною**: функц-фідбек тримається в драбині (стеля .26s), а expressive «характер» (велика картка card-select, **950ms** `cubic-bezier(.34,1.56,.64,1)`) — окремий **НЕ-блокуючий** шар ПОВЕРХ, її стелю не порушує (A67.1). easing працює ЛИШЕ в парі з тривалістю — та сама крива на 140ms і на 950ms = різний характер.
- **layout-driven reveal (банер / акордеон-розкриття)** → **candidate-A hybrid** (device✓ B46): банер лишає in-flow `height` 0→H на **main-thread** (unfold-характер збережено) + список (`.screen`) їде **composite** `translateY` синхронно (`.bnr-pin`: `position:absolute` @ `header_h`, `will-change` ЛИШЕ на видимому екрані) + **снап@onfinish** (1 repaint). **decel** `cubic-bezier(.4,0,.2,1)`, **~600ms, overshoot-FREE.** Пружина/овершут ЗАБОРОНЕНІ (layout-shift розміру → овершут = «гумовий» лейаут; пружина лише на selection-thumb/капсулі). Token-guard проти flush при швидкому open→close; reduced-motion = снап. **Чому hybrid, а не pure in-flow `height` (B36):** in-flow height = layout-prop → 14 карток repaint щокадру = 30–40ms спайки на XS (frame-gap довів, wsd 2.4); hybrid відчіпляє пейнт списку → dropped=0 / max-gap 17–27ms. **Чому НЕ composite-only (FLIP-overlay, candidate C):** C гладший, але дає «descend» (банер сповзає з-під хедера) — Konst device-відхилив характер; «unfold на місці» (низ банера зчеплений з верхом 1-ї картки) ФІЗИЧНО вимагає cross-thread sync = A (свідома «поступка»: ледь помітний мікродрейф на стику, device-прийнятний). *(QR Lens — `#ph-banner` reveal Tab-2; bannerJank RESOLVED, wsd 14.20.)*
- **mode-switch close на context-switch табі → VT-crossfade** (device✓ B47): коли × / close міняє НЕ лише позицію, а **весь вид** (текстура fused→норм + поява filter-row + content swap) — обгортка `render()` у `document.startViewTransition` кросфейдить увесь diff як ОДНУ зміну. Семантика: **VT-crossfade = context switch** (Tab-1/3/4) ПРОТИ **slide = same-context reclaim** (Tab-2 candidate-A банер). per-context motion ≠ непослідовність. per-tab `--vt-cross` device-pick (overview500/qr400/equip500). Гард-набір — A83 (feature-detect+фолбек · reduced-motion вручну · швидкий синхр. колбек · `[data-vt]`-scope проти колізії з тема-VT B28). *(QR Lens 14.20.)*
- **VT володіє морфом** (device✓ B47.1): під VT-перехід **гасити власну entry-анімацію** елемента — кросфейд САМ морфить значення. Прецедент: gauge переграв 2200ms width-fill ВСЕРЕДИНІ 500ms VT → (а) fps-просадка (width=layout-prop thrash A70 під VT-композитом на XS) + (б) «порожній бар→refill» (rAF-reset 0% ПІСЛЯ синхр. VT-колбека → пустий new-snapshot). Фікс: ранній вихід entry-аніми під VT-прапор → `.sg-seg` лишаються на фінальній inline-ширині → VT морфить 67%→80% сам. Особливо критично для **layout-prop** анімацій (width/height) — вони і так thrash-небезпечні (A70), а під VT-композитом ще й конфліктують зі знімком.
- **асиметрія open/close — ОКРЕМІ криві, не дзеркало** (A18.1): open = decel `(.32,.72,0,1)` «рішуче прибуття»; close = accel-in `(.4,0,1,1)` + micro-`scale(.98)` «рішучий відхід». Симетрична крива на close відчувається мляво. *(QR Lens Phase 3 — sheet-close B39.)*

### Принцип: «вимір → снап на лейаут, слайд на дію»

- Геометрію міряти (`getBoundingClientRect`), не CSS-формула (A54/A56).
- **Снап** (`.seg-no-anim`/`.cap-no-anim`, через double-`requestAnimationFrame`) на: init, зміну теми, resize, показ табу/шіта, `fonts.ready`.
- **Слайд** лише на **реальну зміну вибору** (тап). Прапор «змінилось?» тримати окремо (`_lastFilter`/`_lastFuelScope`/`_navReady`), НЕ виводити з факту виклику render.
- `.no-transition,.no-transition *{transition:none!important}` + double-rAF на launch (A27) — щоб зміна CSS-vars при `applyTheme()` не блимала.

**Наскрізь:** кожна анімація має `@media(prefers-reduced-motion:reduce){…transition:none}` (присутній у seg-thumb, tb-cap, sh-bg/box, theme-menu — додавати на КОЖНУ нову). НЕ `will-change` на постійних шарах (A18 — композитинг-шви).

**Тригер:** нова анімована поверхня. **Анти:** магічний час поза драбиною (.19s/.35s); пружина на структурному русі (sheet з овершутом = «гумовий»); забути reduced-motion; ручний slide там, де разом міняється контент/текстура (роз'їзд — бери VT); власна entry-аніма елемента під VT-перехід (competition — гаси, VT володіє морфом); layout-prop (width/height) аніма під VT-композитом на слабкому залізі (thrash A70); судити motion-фікс лише оком без frame-gap-readout (ms — штатна база, wsd 2.4). **Зв’язок:** A18 (sheet enter/exit), A27 (reduce-motion+init), A30 (livePulse), A54 (seg-thumb), A56 (nav-капсула), A70 (layout-prop thrash під рухом/VT), wsd 2.4 (frame-gap трійка + VT-best-practice), wsd 14.20 (banner-motion arc). *Зведено аудитом batch41 (Round 2); banner-reveal→candidate-A + VT-close додано B46/B47 (`batch47_2`, 14.20); seg-канон **per-product**: Drive 450ms/(.34,1.56) з wsd 14.13 (slow-mo показав 300 задовгим навіть для 3-seg), QR A54-капсула розійшлась device-тюном до 500ms/(.34,1.70,.64,1) — `batch44_2` р.73, 14.19.*

**Прецедент:** драбина тривалостей і easing — з продуктів Lens; остання правка — адреса скла `Lens_glass_FINDINGS` §4 (прополка лотка, 18.11.2026).

## A67. Press-механіка тапу: JS `pointerdown/up`, не чистий `:active`; down швидко / return пружно; scale∝1/розмір ✅

**Симптом.** Чистий `:active{transform:scale(.92)}` показує масштаб **лише поки палець тримає** → на швидкий тап (down+up за <100ms) око не встигає побачити стиск. Фідбек «є в CSS, але непомітний».

**Рішення — JS-керований клас `.pressing`** (стиск тримається через transition, навіть якщо палець уже відпустив):

```css
.qr-chip{transition:transform 280ms cubic-bezier(.34,1.5,.64,1)} /* return: довше + ПРУЖИНА; прибрати transition:all */
.qr-chip.pressing{transform:scale(.92);transition-duration:80ms}  /* down: ШВИДКО, лінійно */
```

```js
// Делегація на ПОСТІЙНИЙ контейнер (переживає innerHTML re-render списку чіпів — A54/14.13)
(function(){
  const row=document.getElementById('qr-chips-row'); if(!row||row._pressBound)return; row._pressBound=true;
  let cur=null; const rel=()=>{ if(cur){cur.classList.remove('pressing');cur=null;} };
  row.addEventListener('pointerdown',e=>{const c=e.target.closest('.qr-chip');if(!c)return;cur=c;c.classList.add('pressing');});
  row.addEventListener('pointerup',rel); row.addEventListener('pointercancel',rel); row.addEventListener('pointerleave',rel);
})();
```

**Канон-значення:** down **80ms** (лінійно) / return **280ms** + пружина `cubic-bezier(.34,1.5,.64,1)`.

**Магнітуда ∝ 1/розмір (обернено) + контекст-модифікатор.** Дрібний елемент стискається сильніше й пружинить різкіше; великий — м’якше (інакше великий «плескає»). **Контекст-модифікатор:** якщо елемент **перекривається** оверлеєм/тацею на час відгуку (sheet накриває чіп ~260ms), прес ще **глибший** — щоб жест зчитався крізь перекриття:

|елемент|scale|spring / жест|нота|
|---|---|---|---|
|**чіп ШІТА** (дрібний, у bottom-sheet)|`.84`|`280ms (.34,1.5,.64,1)`|**контекст-виняток:** менший + шіт накриває ~260ms → глибше за фільтр-чіп|
|**filter-button / reset** (кнопка на сторінці)|`.90`|`280ms (.34,1.5,.64,1)`|шіт може накривати reset → глибше за qr-chip|
|**чіп фільтр-ряду** (qr-chip, на сторінці)|`.92`|`280ms (.34,1.5,.64,1)`|базовий дрібний|
|**eq-card** (drill-картка, не select)|`.92`|WAAPI `1.07@70% / 800ms` spring|велика, але drill → магнітуда чіпа, не card-select|
|**велика капсула** (Drive Запис/Заправка)|`.95`|`1.3`|—|
|**ph-card** (велика картка SELECT)|`.96`|WAAPI `1.045@70% / 950ms` (A67.1)|найбільша → найм'якша + «один жест»|

down скрізь **80ms** лінійно. **`.84` — свідомий виняток** (не «помилка проти 1/розмір»): менші чіпи шіта + перекриття тацею вимагають гучнішого тактильного відгуку, ніж фільтр-чіпи на відкритій сторінці.

**Делегація, не per-element.** Якщо контейнер ре-рендериться (`innerHTML=…` щотапу, як `#qr-chips-row`) — per-chip listeners злітають при кожному рендері. Біндити ОДИН делегований listener на **постійний** контейнер (`_pressBound`-гард, wsd 10.2). `pointerleave` на контейнері знімає стиск при слайді пальця геть; `pointercancel` — при scroll-перехопленні (ряд чіпів горизонтально скролиться). Урок lifecycle-DOM — A54/14.13.
**Делегація на `document` (QR Admin, 10.10.2026):** коли перемальовується все (герой, списки, шіти) — один `pointerdown` на документ + `closest(PRESS)`; відпуск — `pointerup/cancel/leave` і `scroll` (у фазі захоплення: почав гортати — не тиснув). Стиск на підкладці чи вкладеному елементі (`::before` капсули, квадратик галочки `i`) — теж A67. **Перевірка машиною:** `lens-governance:tools/claude-code/ui_lint.mjs` («натискання»: і `:active`, і JS `pointerdown`) — кнопка без відгуку дає ⚠.
**Тригер:** будь-який тап-елемент, де треба тактильний стиск (чіпи, фільтр-кнопки, CTA-капсули).
**Анти:** чистий `:active{scale}` для швидкого тапу (непомітно); `transition:all` (тягне зайві проп); per-element listener на ре-рендер-контейнері (злітає); однаковий scale на чіп і велику капсулу (велика «плескає»); **прес на загальному імені класу без префікса екрана** (`.card:active`, `.card{cursor:pointer}`) — тече на чужі контейнери з тим самим класом: у AE (S93, 19.10.2026) секції форми редактора `panel card` стискались від натиску в полі, а випадний список «тремтів» (замір `scale(.985)` на полі й `select`). Прес — на класі тап-елемента чи під префіксом свого екрана; `Lens_validate --html` ⚠ «загальні імена без префікса» — це саме цей ризик, не косметика.
**Зв’язок:** A56 (`.nav-i:active{scale(.96)}` — там OK, бо nav-кнопки постійні в DOM, не ре-рендеряться), A54 (постійний DOM для анімованих елементів), A8 (`.pressing` не конфліктує — окрема проп). *Source-of-truth: `QR_Lens_preview_batch31_3.html` — `.qr-chip`/`.pressing р.470`, делегований IIFE `р.1775–1777` (`#qr-chips-row`). ✅ device-confirmed (B30). **Phase-3 — РЕАЛІЗОВАНО → A67.1** (card-select на `.ph-card`; реальна device-locked магнітуда `scale .96` + WAAPI-overshoot, а НЕ передбачені `.98`).*

## A67.2. Кнопка меню (pull-down): дотик + стан «меню відкрите», натиснута = западина сусіда ✅ (QR CC-15, 17.10.2026)

**Чому не A67.** A67 — стиск чіпа, що сам перемикає щось. Кнопка меню не перемикає — з неї **виростає меню** (Konst 17.10: «з чіпа не виходить список»). Тому в неї **два** стани, а не один: дотик і «меню відкрите», що тримається, доки меню не закрилось (W3C APG menu button: `aria-expanded` — окремий стан, 17.10).

**Рецепт ⟂ світ ⟂ замір → рішення.** A67 (час: 80 мс вниз лінійно, 280 мс назад пружиною; сила ∝ 1/розмір) ⟂ світ (iOS 26 Liquid Glass — натиск піднімає й підсвічує; «фізична» кнопка втискається; Apple HIG pull-down — сторінку не отримано, «не перевірено») ⟂ примірка QR П4 «втиснути» ⟂ П5 «засвітитись» на телефоні → **втиснути**: наш матеріал «світло згори», натиснуте опускається.

```css
.icon-btn{transition:transform 280ms cubic-bezier(.34,1.5,.64,1),box-shadow 280ms ease,background 280ms ease}
.icon-btn:active{transform:none}                       /* чистий :active на швидкий тап не видно (A67) */
.icon-btn.pressing{transition-duration:80ms;transition-timing-function:linear}
.icon-btn:is(.pressing,[aria-expanded="true"]){transform:scale(.92);background:var(--band);border-color:var(--border);box-shadow:var(--band-sh)}   /* = капсула поруч */
```
```js
// делегація на document (A67): дотик → .pressing; стан «меню відкрите» тримає aria-expanded, який ставить код меню
let c=null;const rel=()=>{if(c){c.classList.remove('pressing');c=null}};
document.addEventListener('pointerdown',e=>{const b=e.target.closest('#btnTheme');if(b){c=b;b.classList.add('pressing')}},{passive:true});
['pointerup','pointercancel'].forEach(t=>document.addEventListener(t,rel,{passive:true}));
```
**Натиснута = матеріал сусідньої западини** (A66.2): кнопка не вигадує новий вигляд. Меню виростає з кнопки (у QR — VT від прямокутника кнопки, B28).
**Що бачить `ui_lint`:** при відкритому меню — ⚠ «натискання не змінює вигляд» (кнопка вже вдавлена) і ⚠ «ціль 33 px» (стиск .92) — задумано, не вада.
**Анти:** рецепт чіпа без стану «відкрите»; ореол / світіння в мові «світло згори» (П5 — найгучніше в шапці, поки меню відкрите, 1,79); свій вигляд натиснутого, що не збігається з западиною поруч (QR v6: у світлій низ «зникав»).
*Провенанс:* QR Lens CC-15, примірка `QRL-15_kant` v6–v7 (17.10.2026), прод rev 19 (`QR-Lens:tools/QR_Lens_template_v2.html` «CC-15»).

## A67.1. Card-select (велика картка): persistent-DOM + pseudo-opacity ring + WAAPI «один жест» ✅ (B32, device-locked)

**Що це.** Анім-вибір картки аптеки на Tab-2. Розширення A67 на **великий** елемент: той самий press-фундамент, але інша моторика — велика картка має інерцію, тож «характер»-жест повільніший і пружніший за чіп.

**Два press-патерни однієї теми, різне використання:**

|елемент|press|моторика|
|---|---|---|
|**чіп / дрібна кнопка** (A67)|короткий/різкий|down 80ms / return 280ms spring `(.34,1.5,.64,1)`, scale .92|
|**велика картка** (A67.1)|повільний інерційний «один жест»|depth → overshoot → settle ОДНИМ арком|

**Механіка (B32):**
1. **Persistent-DOM.** `renderPharmacies` має sig-guard `sig=[S.sr,S.fNet,S.fCity,S.fSt,S.phSrch]` (р.1082): якщо не змінився і картки є → змінився ЛИШЕ вибір → тогл `.sel` на живих вузлах (`data-idx`), **БЕЗ innerHTML-rebuild**. Rebuild лише на фільтр/пошук/ТП. Корінь усунення «снапу» (A54/14.13).
2. **Кільце = pseudo `::after` opacity** — `opacity 0→1` (composite, не paint/reflow). Border картки **константний 1px** (НЕ міняється на `.sel` → нуль зсуву); кільце несе `::after`. Фон+rank на `.sel`. **PAINT кільця змінено (B41, governance-sync 12.6):** було `box-shadow:inset 0 0 0 1.5px var(--accent)` → **тепер `border:1.5px solid var(--accent)`** на псевдо (`inset:0; box-sizing:border-box` → позиція 1:1). Opacity-reveal-механізм незмінний (140ms), АЛЕ box-shadow-кільце шимерило під banner-reveal layout-рухом (`.scroll-a` resize щокадру) → border shimmer-immune. **Деталі + чому layer-promote/outset/contain не лікують → A70.** *(batch41_1 р.434.)*
3. **Функц-фідбек = `--sel-dur:140ms`** `(.4,0,.2,1)` (р.86) — кільце+фон+rank синхронно, ШВИДКО.
4. **Press = делегований `pointerdown/up/cancel/leave` на постійний `#ph-list`** (р.1815–1817; переживає rebuild — A54). `pointerdown`→`.pressing` (depth scale .96 за `--press-down:80ms`, р.422); `pointerup`→зняти + `selectOutlet` + `playCardGesture`; `cancel/leave`→зняти (список вертикально скролиться → scroll-перехоплення НЕ обирає картку).
5. **«Характер» = WAAPI `playCardGesture`** (р.1805): `[.96@0 → 1.045@.7 → 1@1]`, **950ms** `cubic-bezier(.34,1.56,.64,1)`, `fill:none`. Не-блокуючий шар ПОВЕРХ швидкого функц-фідбеку (метафора піаніно — життя там, де палець; A57).
6. **reduced-motion** → `.ph-card`/`::after`/`.ph-rank` `transition:none` (р.443) + `reduceOn()`-гард у `playCardGesture` (жест не грає).

**Канон-значення (device-locked: compare v2.1 + B32-патч + 12-card scroll-test):**

|параметр|значення|
|---|---|
|глибина втиску|4% (scale .96)|
|швидкість втиску|80ms (`--press-down`)|
|висота вистрибу|+4.5% (1.045)|
|пік вистрибу|70%|
|тривалість жесту (РЕАЛЬНА)|950ms (slow-mo множника в проді НЕМА)|
|плавність жесту|Пружна `cubic-bezier(.34,1.56,.64,1)`|
|sel-dur (кільце+фон+rank)|140ms `(.4,0,.2,1)`|

**ПОРТ:** KPI Lens Tab-2 = **ті самі картки** → значення переносяться **НАПРЯМУ**. Drive Lens — **НЕ напряму**: інша поведінка (повний список що розгортається, інший розмір картки) → **патерн** портується, **цифри перетюнити** (інерція ∝ розмір). Принцип Konst: мати цифри готовими в каноні, не витягувати з еталона щоразу — лише підправити під елемент.

**Тригер:** великий тап-елемент зі станом вибору. **Анти:** rebuild innerHTML на вибір (вбиває жест — A54); кільце через border-зсув (reflow) чи box-shadow на самій картці (лагає за фоном — тому `::after`); два беати (модель B — на великій картці читається як смик); чіпова магнітуда на картці (.92 «плескає»). **Зв'язок:** A67 (база press), A54 (persistent-DOM), A57 («характер» поза драбиною), A65/A66 (фон-elevation `.sel`). *Source-of-truth: `QR_Lens_preview_batch32_1.html` — токени р.86, CSS р.419–443, `renderPharmacies` sig-guard р.1067–1086, `selectOutlet` р.1504, `playCardGesture` р.1805, делегований IIFE р.1815. ✅ device-confirmed B32 (вибір + скрол). **Ring-paint sync B41:** `::after` box-shadow→border у `batch41_1` р.434 (A70); device✓ B41.*

## A70. Кільце/обведення під layout-driven рухом: `border` > `box-shadow` (i inset, i outset) ✅

**Проблема.** Кільце-обведення обраного елемента (вибір / активний фільтр), намальоване через `box-shadow:inset 0 0 0 Npx` (або outset `0 0 0 Npx`), **шимерить / дрижить**, коли елемент рухається сабпікселем під layout-driven анімацією ПРЕДКА (не власним transform). Прецедент QR: банер-reveal анімує `height` 600ms → `.screens(flex:1)` стискається → `.scroll-a` ре-лейаутиться щокадру → картки + filter-row (живуть ВСЕРЕДИНІ `.scroll-a`) сунуться дробовим пікселем → `box-shadow`-кільце **ре-растеризується щокадру** = мерехтіння (+ відомий WebKit inset-shadow re-raster, баг #209930).

**Фікс — кільце через CSS-`border` на псевдоелементі:**
```css
*,*::before,*::after{box-sizing:border-box}        /* ОБОВ'ЯЗКОВО — border не зсуває позицію (= inset 1:1) */

.card::after{content:"";position:absolute;inset:0;border-radius:inherit;
  border:1.5px solid var(--accent);opacity:0;pointer-events:none;
  transition:opacity var(--sel-dur) var(--sel-ease)}   /* --sel-dur:140ms; --sel-ease:cubic-bezier(.4,0,.2,1) */
.card.sel::after{opacity:1}
```
`border` малюється як **частина боксу** (не окремий shadow-pass) → не ре-растеризується на сабпіксельному зсуві → чітке. При `box-sizing:border-box` позиція 1:1 з `inset box-shadow` (нуль візуального зсуву); миттєвість reveal зберігає `opacity` (composite-only, не paint).

**Що НЕ лікує (закрито device-тестом — wsd 14.18):**
- **layer-promote (`will-change:transform` / WAAPI-шар):** елемент уже на власному GPU-шарі через жест — `box-shadow` усе одно перемальовується (box-paint re-raster ≠ composite). Не лікує.
- **`outset`/`spread` замість `inset`:** ОБИДВА box-shadow-шляхи шимерять. Paper/research-ставка «inset-WebKit-баг → виправить outset» ПРОГРАЛА на device.
- **`contain:layout` на дитині:** не лікує resize ПРЕДКА-в'юпорта + де-оптимізує WebKit-композитинг (B40 device-регрес, відкат).

**Універсальне правило:** під layout-driven рухом предка анімувати/тримати чітким можна ЛИШЕ `opacity`/`transform`; будь-який `box-shadow` (inset|outset) на елементі, що сунеться сабпікселем — кандидат на шимер → виноси обведення в `border` псевдоелемента.

**Порт:** ✅ **універсальний** — будь-який select/active-ring у списку, що ре-лейаутиться при анімації сусіда/контейнера (KPI Lens картки-рядки, Drive Lens swipe-row). **НЕ** плутати з кільцем на статичному елементі (там inset box-shadow ок). **Зв'язок:** A67.1 (card-select — кільце тепер цим патерном), A45/A66 (elevation-мови сусідять), A57 (banner-reveal = джерело руху). *Source: `QR_Lens_preview_batch41_1.html` р.434 (`.ph-card::after`) + р.413 (`.flt-btn::after`); токени р.86; `box-sizing` р.129. Device✓ B41 (Konst: border не дрижить; inset/outset/+wc — шимерять). Компер-джерело: `QR_Lens_ring_compare_v1.html`.*

## A71. Row-stagger reveal — каскадна поява рядків (generic) ✅

**Що це.** Рядки/картки в шіті чи списку зʼявляються **каскадом** (кожен наступний — із затримкою), а не всі разом. Дешевий «преміум» при відкритті drill-шіта / зміні фільтра. Generic-функція, керована об'єктом-конфігом.

```js
function staggerRows(nodes,o){
  if(reduceOn()||!nodes||!nodes.length)return;                    // reduced-motion → миттєво, без каскаду
  nodes=[...nodes];
  const STEP=o.step,OFF=o.off||0,DUR=o.dur,DIST=o.dist,EASE=o.ease||'cubic-bezier(.32,.72,0,1)'; // decel за замовч.
  nodes.forEach(k=>{k.style.transition='none';k.style.opacity='0';k.style.transform='translateY('+DIST+'px)';});
  requestAnimationFrame(()=>requestAnimationFrame(()=>{           // double-rAF: ставимо hidden-стан ПЕРШ ніж анімувати (без flash 1-го кадру)
    nodes.forEach((k,i)=>{
      const d=OFF+i*STEP;                                         // per-node затримка
      k.style.transition='opacity '+DUR+'ms '+EASE+' '+d+'ms,transform '+DUR+'ms '+EASE+' '+d+'ms';
      k.style.opacity='1';k.style.transform='translateY(0)';
    });
    const total=OFF+(nodes.length-1)*STEP+DUR+50;
    setTimeout(()=>nodes.forEach(k=>{k.style.transition='';k.style.opacity='';k.style.transform='';}),total); // ПРИБРАТИ inline-стилі після (інакше липнуть → ламають подальші стани)
  }));
}
```

**Канон-конфіги (QR Phase 3, device✓):**
- drill-шіт рядки: `{step:120, off:160, dur:800, dist:10}` (повільніше, м'якше — змістовний контент);
- фільтр-шіт секції: `{step:90, off:0, dur:780, dist:16}` на `.sh-sec,.chip-row,.sh-reset` (трохи різкіше, більший зсув).

**Обов'язково:** (1) `reduceOn()`-гард (reduced-motion → миттєвий показ); (2) **double-rAF** (інакше перший кадр блисне у фінальному стані до hidden); (3) **cleanup inline-стилів** через `setTimeout(total)` — бо інакше `opacity/transform` залишаються інлайн і ламають наступні стани/теми елемента; (4) `OFF` = глобальна стартова затримка (синхрон зі слайдом шіта), `STEP` = крок між сусідами.

**Тригер:** відкриття шіта / зміна списку, де хочеться «жвавого» прибуття. **Анти:** stagger на КОЖЕН ре-рендер (дратує при частих оновленнях — лише на відкриття/значиму зміну); забути cleanup (липкі inline-стилі); забути reduceOn. **ПОРТ:** ✅ повністю generic — `nodes` + конфіг; KPI Lens (drill-таблиці), Drive Lens (списки записів). **Зв'язок:** A18.1 (open-слайд шіта — stagger стартує синхронно), A57 (decel-ease з мови руху), A27 (reduced-motion). *Source: `QR_Lens_preview_batch41_1.html` `staggerRows` р.1632, виклики р.1650 (фільтр) / р.1730 (drill-eq). device✓ B34.*

-----

-----

## A72. Scroll-linked анімація: РІВНІСТЬ вартості важливіша за її величину; rAF-демпфер замість транзиції ✅ (StockCheck §5-B, b17_2…b18, device-locked)

**Що це.** Клас патерну: властивість (transform, opacity, blur) керується позицією скролу — «острівець їде вгору», «хедер тане», «бар стискається». На iOS такі анімації **виглядають рвано навіть коли за цифрами все добре**. Цей пункт пояснює чому і дає робочу форму.

### Корінь: iOS коалесує scroll-івенти

Скрол на iOS живе **не на головному потоці**. Під час інерції (momentum) `scroll`-івенти приходять **пачками**, не по кадру, і `scrollTop` стрибає великими шматками. Тому сире scroll-linked значення (`p = scrollTop / Δ`) — це **сходинки**, а не безперервна величина. У повільному пальцевому скролі це майже не видно; в інерції — коле.

### 🔑 Знахідка №1: CSS-транзиція на scroll-linked властивості — ОДНОЧАСНО вартість і компенсатор

Типовий «баг», який хочеться прибрати: на властивість, яку JS пише **щокадру**, повішена `transition` → кожен кадр стартує нову транзицію. Виглядає як чиста марна робота.

**Але транзиція `opacity` виконується на композиторному потоці**, окремо від JS. Тобто вона паралельно працює як **згладжувач (low-pass фільтр)**: JS подає рвані значення — композитор домальовує між ними безперервну інтерполяцію.

> **Прибираючи транзицію «для швидкості», ти прибираєш згладжування.**
> Це не оптимізація, а **обмін**: дешевші кадри ↔ рвана картинка. Обмін мусить бути зважений на девайсі, а не вирішений з коду.

⚠️ Прецедент: StockCheck b17_3 — прибрали `transition:opacity 140ms` як «мертву». Прилад не показав **жодного** виграшу (викиди лишились), а користувач одразу зчитав регрес: «грубіше, дьоргано, різко». Діагноз був правильний, вирок — ні.

### 🔑 Знахідка №2: рівність вартості > величина вартості

Заміри `max frame-gap` (StockCheck, обидві теми):

| режим | темна | що відчувається |
|---|---|---|
| CSS-транзиція (згладжує лише opacity) | 21 · 27 ms, викиди до 38 | смикає |
| сире значення (без згладжування) | ~ те саме, викиди лишились | смикає сильніше |
| **rAF-демпфер** | **31 · 33 · 35 ms** (розкид 4) | **«як нативний застосунок»** |

Демпфер **дорожчий приблизно на 9 ms** — і при цьому виглядає незрівнянно плавніше.

> **Оптимізувати треба дисперсію, а не середнє.** Кадр, що стабільно коштує 33 ms, читається плавнішим за кадр, що коштує 24 ms із випадковими стрибками до 38. Око бачить **нерівність**, а не вартість.

Демпфер саме це й робить: **розмазує роботу рівно по кадрах** замість того, щоб віддавати її пачками разом із коалесованими scroll-івентами.

### Робоча форма (порт 1:1)

```js
var K=0.28;                       // частка залишку до цілі за кадр
var tgtP=0, curP=0, rafD=0;

function write(p){ /* єдина точка запису стилів */ }

function dampStep(){
  rafD=0;
  var d=tgtP-curP;
  if(Math.abs(d)<0.0015){ curP=tgtP; }          // сів → петля зупиняється
  else{ curP+=d*K; rafD=requestAnimationFrame(dampStep); }
  write(curP);
}
function onScrollFrame(){
  tgtP = clamp01(Math.max(0,SC.scrollTop)/DELTA);
  if(!rafD) rafD=requestAnimationFrame(dampStep);   // не плодити петель
}
```

**Обов'язкові умови:**
1. **Жодної CSS-транзиції** на властивостях, які пише демпфер — інакше подвійне згладжування і конфлікт.
2. **Одна петля.** `if(!rafD)` — інакше кожен scroll-івент плодить свій rAF.
3. **Петля мусить зупинятись** (поріг `|d| < 0.0015`), інакше вічний rAF їсть батарею.
4. **`resetDamp()` ПЕРЕД будь-яким `clearInline()`** (guard, reset, зміна екрана). Інакше петля в польоті перезапише щойно очищене вже наступним кадром.
5. `K` — device-lever, не константа з голови. 0.28 = StockCheck-lock; менше = масляніше й ліниво тягнеться за пальцем, більше = чіткіше й ближче до рваності.

### 🔑 Знахідка №3: стенд frame-gap НЕ міряє плавність

Вимірювач крутить скрол **програмно** (`sc.scrollTop = y` кожні 16 ms). Програмний скрол віддає івенти рівно й синхронно — **інерційної коалесенції там немає взагалі**. Тобто прилад фізично не може відтворити те, на що скаржиться око.

> **Розподіл ролей:** плавність арбітрує **око на живому пальцевому скролі**; прилад відповідає лише на питання **«скільки це коштує»**. Плутати їх — значить оптимізувати не ту величину (і саме так народився регрес b17_3).

⚠️ **Шумовий поріг.** Два прогони **однакового** конфігу дали 25 і 35 ms. Розкид приладу — до 10 ms. Мінімум **3 прогони на конфіг**; різницю менше ~10 ms сигналом не вважати. Дев-панель, що висить у DOM під час заміру, теж входить у цифру — фінальний замір робити на **чистому** білді.

**Зв'язок:** A70 (вибір властивості під layout-рухом) · A45/A66 (вартість матеріалу) · A55 (модель висоти) · wsd 2.4 (стенд/бенч/харнес) · wsd 1.5 (device = фінальний арбітр). *Source-of-truth: `StockCheck_port_b18.html` — `ISLC` (`K`/`FMUL`/`dampStep`/`resetDamp`). Стенд арбітражу: `StockCheck_port_b17_4.html` (сегмент `none/css/damp` + слайдери `k`/`fade mult`) — знято з продукту в b18.*

-----

## A73. Хіт-експандер: тач-таргет ⟂ візуальна плашка ✅

> Родина жесту: **A67 / A67.1** (press-механіка, цей же том) — A73 відповідає за *межі* тач-таргета, A67 — за *реакцію* на тап.

**Статус:** StockCheck b22_2 — device-verified (іконо-дії хедера, шеврон+кебаб).
**Дім у Cookbook:** поруч із A67 (press-механіка тапу) — та сама тема «палець vs елемент».

### Проблема

Плитована іконо-дія виглядає добре на 34–38px, але Apple HIG вимагає **44pt** тач-таргету.
Звичний хід — збільшити плашку до 44 — ламає композицію: кнопка стає гладкою й важкою,
перетягує вагу з контенту. Компроміс «або гарно, або зручно».

### Патерн

Це **дві незалежні величини**, і їх треба задавати окремо: плашку малюєш такою,
як добре виглядає; зону ловлі невидимо добираєш псевдоелементом.

```css
:root{ --icoBtn:38px; --icoRad:11px; }

.icon-btn{
  position:relative;                       /* обов'язково — якір для ::after */
  width:var(--icoBtn); height:var(--icoBtn);
  border-radius:var(--icoRad);
}
/* невидимо добирає зону до 44pt; від'ємний inset = розширення назовні */
.icon-btn::after{
  content:"";
  position:absolute;
  inset:calc((var(--icoBtn) - 44px) / 2);
}
```

Ключове — **`calc` від власної змінної**, а не зашите друге число.
Крутиш `--icoBtn` — зона підлаштовується сама. Другого значення в голові тримати не треба,
і немає класичного багу «змінив розмір, забув оновити хітбокс».

### Обмеження й пастки

| # | Правило | Чому |
|---|---------|------|
| 1 | **`--icoBtn` ≤ 44px** | при >44 `inset` стає **додатним** і зону **звужує** — патерн працює навиворіт |
| 2 | `position:relative` на плашці | без нього `::after` якориться не туди |
| 3 | `gap` між сусідніми кнопками ≥ 2×\|inset\| | інакше розширені зони **перекриваються**, край однієї краде тапи в іншої. При 38px: inset = −3px → потрібен gap ≥ 6px |
| 4 | `::after` на цій кнопці має бути **вільний** | якщо він уже зайнятий під кільце/бордер (A70) — брати `::before` або окремий шар |
| 5 | Зона невидима, але **клікабельна** — не ставити всередину `pointer-events:none` | інакше сенсу нема |

### Де застосувати далі

Плитовані іконо-дії того ж класу є у **QR Lens** і **Drive Lens** — та сама проблема
прийде туди. Патерн переносний як є, змінюється лише ім'я токена.

### Джерело

`StockCheck_session_summary_b22_anchoredTile.md` §РІШЕННЯ ·
`StockCheck_port_b22_2.html` р.34–36, 141–147.

-----

## A82. Handoff-sweep — нагорода моменту «ПЕРЕДАНО», не «завершено» ✅

**Задача.** Дія, що **віддає вміст назовні** (копіювання в буфер, експорт, шер), не має
природного візуального відгуку: буфер обміну невидимий. Потрібен знак «пішло», який
не бреше і не коштує кадрів.

**Семантичне розрізнення, з якого все випливає.** «Завершено» і «передано» — **різні події**,
і плутати їх дорого. Завершення (заповнив усе) уже нагороджене раніше й по-своєму;
момент 📋 нагороджує **передачу**. Тому форма руху мусить кодувати **напрям**, а не стан.

**Механіка.** Дочірній шар усередині кнопки (`position:relative;overflow:hidden` на кнопці),
смуга проходить `translateX(-160%) → translateX(400%)` з нахилом і плавним входом/виходом
за непрозорістю. Тільки `transform` + `opacity` → composite-only, без repaint.

*Прецедент: StockCheck b27–b28 — значення нижче.*

**Device-locked значення** (StockCheck b27, обидві теми, iPhone XS + 15 Pro):
```
--swDur   1400ms      ← БАЛАНС, не «повільно»: коротші (≈650) око не встигає зареєструвати
--swW     40 (%)
--swOp    55          ← однаковий в обох темах → БЕЗ theme-split (рідкісний випадок, A39)
--swSkew  -14 (deg)
easing    cubic-bezier(.32,.72,0,1)
keyframes 0% op0 · 12% op1 · 88% op1 · 100% op0
```

**Чому смуга, а не border-beam** (три незалежні причини — жодна сама не вирішальна):
1. **напрям кодує сенс** — смуга виходить за край = вектор «звідси туди»; замкнена петля
   кодує «об'єкт активний», а не «вміст пішов»;
2. **вартість кадру** — смуга composite-only; периметральна петля = per-frame repaint по рамці (A70/A72);
3. **трендовий маркер** — border beam у 2025–26 читається як підпис «AI-інтерфейс»,
   той самий клас ризику, що й лівий accent-rail (A84).

**Три гарди — кожен закриває свій відмовний режим:**

| гард | що ловить | що буде без нього |
|---|---|---|
| `reduce-motion` перевірка **в JS**, не лише в `@media` | системне налаштування | клас навішується, анімація глушиться CSS — але стан лишається брудним |
| `dataset.sweeping` | подвійний тап | другий запуск накладається на недограний прохід |
| **запуск лише на УСПІХ** (`.then` + успішна гілка фолбеку) | відмову clipboard | смуга «значення пішли» зіграла, а буфер порожній — **інтерфейс збрехав саме там, де людина йде в Excel** |

Третій гард — головний. Нагорода, що грає незалежно від результату, гірша за відсутність нагороди:
вона перетворює зворотний зв'язок на декорацію.

**Іменування.** Усі класи префіксовані (`.cta-lbl`, `.cta-sweep`, `@keyframes swGo`) —
зворотний аудит проти попереднього білда дав 0 збігів на кожен. **`.cta-lbl` обов'язковий:**
голий текстовий вузол не має власного z-index і пішов би **під** смугу.

**Детектор (К2).** Сторож у jsdom-матриці валиться, якщо в продукті з'являються голі
`.lbl{` / `.sweep{`. ⚠ Регекс сторожа має ловити **тільки** голе оголошення: перша редакція
ловила й легітимне `.btn-copy.sweeping .cta-sweep{` і давала хибний ✗.

**Код:** `fireSweep()` у `StockCheck_port_b28.html`; матриця `StockCheck_b27_jsdom_matrix.js`
(34 твердження, сторожі S/T/Q/R).

**Пов'язане:** A70 (композит під рухом) · A67 (press) · A84 (анти-патерн декоративного акценту).

---

## A83. View Transitions API — перший кандидат для mode-switch, не ручний FLIP ✅

> *Перенесено з `Work_Standard.md` 2.4 (13.08.2026, прополка v2.29): це патерн реалізації,
> а не протокол роботи, тому дім — Cookbook.*

**Задача.** Перехід між двома DOM-станами **виду** (close/open, зміна режиму, перебудова
списку). Ручний slide/fade припускає **стабільний destination** — і ламається рівно тоді,
коли разом із рухом міняється контент, текстура або кількість рядків.

**Механіка.** `document.startViewTransition(cb)` — браузер знімає old-стан, виконує колбек,
знімає new-стан і кросфейдить **увесь diff як ОДНУ скоординовану зміну**. Same-document VT —
Baseline, Safari 18+.

**Чому першим кандидатом.** Ручний FLIP вимагає перелічити, що саме рухається; VT не вимагає —
він працює з різницею, а не зі списком елементів. Усе, що ти забув перелічити, у FLIP
з'являється стрибком, а у VT кросфейдиться разом з рештою.

**Гард-набір — обов'язковий при застосуванні:**
1. **feature-detect** `document.startViewTransition` + фолбек на снап/instant;
2. **reduced-motion — ВРУЧНУ** (`matchMedia('(prefers-reduced-motion:reduce)')`): браузер
   сам VT **не пропускає**;
3. **колбек швидкий і синхронний** — важкий sync DOM морозить знімок;
4. якщо на сторінці вже є інший VT (напр. перефарб теми) — **розпаралелити** через
   `[data-vt="…"]`-scope на `:root` (специфічність 0,1,0 перебиває голі
   `::view-transition-*(root)` 0,0,0) або через VT-types. Інакше другий VT підхопить
   чужу `@keyframes`.

**Морф «мініатюра → вікно» (`<dialog>` у top layer; AE S126, 03.11.2026):** ім'я (`view-transition-name`) знімається з мініатюри й ставиться
на фото вікна **в колбеку**, `showModal()` — теж у колбеку; тимчасові імена — геть у `finished.finally` (одне ім'я — один елемент до й після:
developer.chrome.com «Same-document view transitions»; практика — medienbaecker.com, pqina.nl). Краще за перелік джерел: **джерело — останній
`pointerdown` / Enter (≤ 1,5 с)**; відкривач, перемальований до відкриття (таблиця), — та сама мініатюра за кодом. Прилад чекає `finished`,
а не фіксовану паузу (замір AE: ≈ 0,4 с від натиску до кінця; під навантаженням прогону — понад 1,2 с) — інакше хибне «ім'я лишилось». Зразок — `AE-Simulator:site/index.html` `PHOTO.big`,
прилад `AE-Simulator:tools/stand/photo_live_v1.py`.
**Вікно-ціль — у контейнері своїх стилів (AE S126, rev 37, вада Konst «з мініатюри — інше вікно»):** загальний обробник, що
відкриває вікно з будь-якого екрана, кладе `<dialog>` туди ж, де його кладуть екранні обробники (найближчий контейнер родини),
а де контейнера нема — у хост з тим самим класом і атрибутами теми (`display:contents`). Інакше морф правильний, а ✕ і стрілки —
«чужі» (стилі родини прив'язані до предка). Прилад — обчислені стилі ✕ / стрілок / рамки вікна з кожного джерела ≡ еталону.
**Сусіди — наперед (та сама вада, «блимає, коли перемикається»):** у вікні велике фото `loading="eager"` + `decoding="sync"`,
сусіди ← / → вантажаться `new Image()` одразу після показу; без цього крок показує порожній кадр (замір AE: `img.complete`
після кроку — 0 з 4 → 4 з 4). Прилад — `img.complete && naturalWidth > 0` одразу після клавіші.

**Наведення й рух поруч із переходом (AE S144, 13.11.2026, примірка логотипа-перемикача рейки):** (1) поки йде перехід, `mouseover` бачить

**Перевірка кадрів переходу (AE S144, 14.11.2026, згортання рейки v6):** кліп і кадри за таймером брешуть — знімок екрана довший за 60–90 мс, мить пропускається; детерміновано: `document.getAnimations()` з `effect.pseudoElement` ∋ `view-transition` → `pause()` і `currentTime = f × тривалість`, тоді знімок 1:1 і піксель. Так знайдено двоїння: перехресне згасання двох знімків, де той самий елемент стоїть у різних місцях (знак зсунутий ≈ 10 px), на 12–25 % ходу дає два знаки — у кліпі на 1920 майже не видно. Ліки: згасання в один такт з `mix-blend-mode: plus-lighter` (інакше посередині тьмяніє) і коротко, а краще — прибрати зі знімка «було» те, що зникає (підписи гаснуть у живій сторінці до `startViewTransition`); тло групи переходу — колір контейнера, інакше між вужчим знімком і сусідом світиться тло сторінки. Прилад-зразок — AE-Simulator:docs/shots/AE-POL_rail/fit_fold_v6_check.py (історія git до `ae353a6`).
не елемент під курсором, а корінь (шар переходу), тож «наведення» на мить зникає — знак, що перетікав у значок на наведенні, смикався
назад посеред руху (замір AE: пружина наведення гойдалась після кліку; механізм — заміром, специфікацію не звірено). Ліки: поки перехід
триває, події наведення не перераховувати, після `finished` — взяти стан з `:hover`. (2) Супутній рух (відблиск, підсвітка), що має йти
**разом** із переходом, — Web Animations (`el.animate`) з тією самою тривалістю й кривою `linear()`, стартом на `transition.ready`
(браузер спершу знімає «було»): синхронно за побудовою, без JS-кадрів; покадровий JS дав тестувальнику «сторінка не затихає» ще ≈ 0,4 с
після руху. (3) Елемент поза іменованими групами, що мусить їхати разом із ними (кнопка на краю рейки), — своє `view-transition-name`
на час переходу: браузер веде його тією ж кривою. Прилад — AE-Simulator:docs/shots/AE-POL_rail/fit_logo_v5_check.py (історія git до `ae353a6`).

**Де НЕ перший кандидат — зміна ширини панелі з текстом (AE S144–S145, вироки В-363 · В-366 · В-369):** знімки з першого кадру показують кінцевий стан (підписи зникають миттєво), група прозора — світла смуга, старий знімок широкої панелі двоїться під новою. Там — жива ширина власним рушієм і «один макет, дві ширини»: лоток кукбука `A121` (cand.), розділ S145. VT лишається для заміни вмісту (морф фото, перебудова списку).

**Семантика per-context ≠ непослідовність:** slide = same-context reclaim,
VT-crossfade = context switch. Один продукт може мати обидва — вони кодують різні події.

*Прецедент 14.20: QR Lens B47, close Tab-1/3/4.*
**Пов'язане:** A57 (тривалість ⟂ крива) · A18.1 · A70 (композит під рухом).

---

## A105. HSO — Haptic Switch Overlay: системний тик iOS у PWA через «свіч під пальцем» ✅

> ⏳ **ПАСПОРТ СВІЖОСТІ — читати ПЕРШИМ.** Патерн тримається на поведінці WebKit, а не на стандарті.
> Apple вже раз закрила сусідній шлях (iOS 26.5). **Звірено: 17.09.2026 (веб) · device 16.09.2026.**
> ⚠ **`[18.11.2026]` Паспорт прострочено** (звірка 17.09.2026 + 60 днів = 16.11.2026; iOS 27 вийшов): веб-крок — у видимих уривках Safari 27 · 27.2 · 27.3 release notes згадки `switch` / тактильного відгуку нема; решта трьох кроків §Звірка — **до наступного порту**, протухлий запис не портується (FAB-1 В5).
>
> **Гейт перед портом:** якщо від дати звірки минуло >60 днів АБО вийшла нова мінорна iOS —
> спершу web-перевірка (§Звірка), дату оновити тут. Протухлий запис не портується.
>
> 🕒 **[09.2026] Спостереження (12.10).** Device ✓ iOS 18 · iOS 26.6+. iOS 27 і 26.7 вийшли 14.09.2026 (https://www.macrumors.com/2026/09/14/apple-releases-ios-26-7/) — на iOS 27 тик прямого дотику до `switch` **не перевірено**. Перевірити device на iOS 27 перед портом.

**Тригер.** Хочу, щоб дискретний вибір у PWA на iPhone відчувався «нативно» — короткий
тактильний тик при зміні таба, режиму, пункту меню. `navigator.vibrate()` на iOS не існує.

**Механіка.** WebKit (iOS 18+) грає системний haptic, коли **палець користувача** перемикає
справжній `<input type="checkbox" switch>`. HSO кладе такий switch невидимо на всю площу
кнопки-хоста: дотик потрапляє в switch → iOS тикає → `click` спливає до наявних обробників хоста.

**Що НЕ працює (анти).**
| Шлях | Статус | Чому |
|---|---|---|
| програмний `label.click()` / `input.click()` (ios-haptics, use-haptic до 26.5) | 🔴 мертвий з iOS 26.5 | Apple прив'язала тик до реального дотику |
| багатотактові патерни (confirm/error) | 🔴 з 26.5 грає лише перший тик | те саме |
| `navigator.vibrate()` | 🔴 на iOS не реалізовано ніколи | — |
| HSO над скролом, який палець тягне по горизонталі (стрічка чіпів) | 🔴 device-доведено QR B62 | switch перехоплює пан: чіп перевибирається замість скролу, «через раз»; `touch-action:pan-x` не лікує |
| HSO на рядках **вертикального списку** (шіт представників) — і на всю площу, і вузькою зоною | 🔴 device-вирок Konst, QR CC-10, 13.10.2026 | на всю площу — нема звідки почати скрол. Вузька зона (`.row>.hx{right:auto;width:var(--hx-w,55%)}`) технічно працює — **прийом лишається в арсеналі** (кнопка-хост, де частина площі мусить бути «тихою»), — але в списку ні: лівою рукою великий палець скролить саме по іменах. **Рішення:** рядки списку без HSO; прес рядка — через 120 мс і без руху пальця (як `UIScrollView.delaysContentTouches` — Apple Forums 756542). Машина: headless Chromium HSO не вмикає — тест підставляє `switch` (`QR-Lens:tools/qr_sr_sheet_test.mjs`) |
| `appearance:none` на overlay | ⚠ не робити | тик належить нативному контролу |

**Рішення (канон B62 rev2, ~25 рядків, без залежностей).**
```css
.hx{position:absolute;inset:0;width:100%;height:100%;margin:0;padding:0;opacity:0;z-index:2;
    border-radius:inherit;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:pan-x pan-y}
/* активний/обраний хост: зміни стану нема → тику нема, click проходить у кнопку */
.nav-i.act>.hx,.seg.act>.hx,.menu-item.active>.hx{pointer-events:none}
/* хостам без position — relative */
```
```js
(function(){
  var HX_HOSTS='…';                                   // ЄДИНИЙ перемикач обсягу
  if(!('switch' in HTMLInputElement.prototype))return; // WebKit із switch
  if(!matchMedia('(pointer:coarse)').matches)return;   // десктоп: DOM 0 змін
  function arm(){document.querySelectorAll(HX_HOSTS).forEach(function(h){
    if(h.lastElementChild&&h.lastElementChild.classList.contains('hx'))return;
    var x=document.createElement('input');x.type='checkbox';x.setAttribute('switch','');
    x.className='hx';x.tabIndex=-1;x.setAttribute('aria-hidden','true');h.appendChild(x);});}
  arm();var busy=false;
  new MutationObserver(function(){if(busy)return;busy=true;arm();busy=false;})
    .observe(document.body,{childList:true,subtree:true}); // доставка в innerHTML-перебудови
})();
```

**Де доречно (принцип).** Тик = підтвердження **дискретної свідомої зміни стану** або рідкої
дії з видимим пресом. **Не** на drill у скролі, не на серійні тапи (стрілки каруселі), не над
горизонтальним скролом. Гард активного обов'язковий — повтор без зміни мовчить.
Нагадка: нативний UITabBar сам тику не дає — HSO на табах є свідомим доповненням, не «як у системі».

**Інтеграція без конфліктів.** Хост лишається власником логіки (делегація через `closest`,
inline `onclick` — обидва працюють, бо input — дитина). Анімації іконок вішати на svg-дитину,
не на хост; overlay без transform → не б'ється з WAAPI/keyframes.
**Стилі дітей хоста — не на `>*`** (QR CC-14, 15.10.2026): `.host>*{position:relative}` чіпляє й `.hx` → він стає
звичайним flex-елементом і зсуває іконку з підкладки — **лише на iPhone** (у браузері контейнера `.hx` нема, знімки чисті).
Цілити `>svg`, `>.lb`; хост, чий вміст перебудовують (`innerHTML`), — зберегти `.hx` і повернути; знімальник примірки вкладає `.hx` руками.

**Edge cases.** Потрібен iPhone 7+ і Налаштування → Звуки → «System Haptics» увімкнено ·
iPad тику не має · iOS 17.4–17.x: switch є, тику нема (мовчки, нешкідливо) · input усередині
`<button>` формально невалідна вкладеність — на WebKit device-підтверджено робочим (XS iOS18);
фолбек, якщо колись зламається: overlay-сиблінги в контейнері хоста.

**Звірка (що перевіряти при гейті свіжості).**
1. Чи працює прямий дотик до `input switch` на поточній iOS (живе демо `webkit.org/demos/html-switch/`).
2. GitHub `m1ckc3s/project-fathom` і `tijnjh/ios-haptics` README — нові застереження про патчі.
3. WebKit release notes Safari — згадки `switch` / haptic.
4. Device: одна кнопка з HSO у встановленому PWA на найновішій iOS тестової бази.

**Статус device — LOCK 16.09.2026 (Konst).** ✅ iPhone XS iOS 18 · ✅ iPhone 15 Pro iOS 26.6+
(мінорна точно не зафіксована, **пізніша за патч 26.5**) — у Safari, у встановленому PWA і в
прев'ю-пісочниці Claude. Хости rev2: таби · пункти теми · сегмент · ~~рядки SR~~ (знято 13.10.2026 — скрол) · SR-pill ·
Фільтри · «Перейти до аптек» — усі ✅. Скрол і прес Area-чіпів після зняття HSO — як до B62 ✅.
❌ стрічка чіпів (rev1) — доказ анти-рядка вище.
Поріг `12.11` пройдено → мерджити в том 5 найближчим проходом.

**Провенанс.** QR Lens B62 rev1/rev2, 16.09.2026 (research WebKit/GitHub + device Konst).
Файли — у репо QR Lens (виїхали з ядра 05–06.10.2026): «QR_Lens_preview_batch62_haptic_v2.html», «b62_haptic_apply_v2.py».

---

## A106. Ease застосовується до КОЖНОГО відрізка keyframes, а не до анімації ✅

**Тригер.** Вибір `animation-timing-function` (або `easing` у WAAPI) для анімації з ≥2 відрізками між ключовими кадрами.
**Дія.** Багато кадрів (компас, шари, пульс) → Out / Decel. Один відрізок (pop появи) → Spring.
**Чому.** Крива працює на кожному проміжку між keyframes (у WAAPI — `easing` **у ключовому кадрі**; `easing` в опціях `animate()` гне весь ефект разом). Spring на багатокадровій дає переліт **на кожному** відрізку — рух смикається.
**Анти-приклад.** Компас тапбару з Grok spring на 5 кадрах — «рвано» (стенд B63).
**Детектор (К2).** Греп: `cubic-bezier` з координатою Y >1 або <0 на `@keyframes` з >2 відсотковими кадрами = ⚠.
**Провенанс.** QR Lens B63 / B63 rev2, device ОК 17.09.2026.

---

## A107. Тривалість руху ≤ примусове зняття класу

**Тригер.** Анімацію обриває таймер або зняття класу; змінюються тривалості чи затримки.
**Дія.** Гейт в apply-скрипті: `max(delay + duration) + 80мс ≤ тайм-аут`. Ризик обрізу називати **на етапі плану**.
**Чому.** Клас знімається раніше, ніж закінчився рух — останні кадри зникають ривком, на стенді з ×slow-mo це не видно.
**Анти-приклад.** Скан QR 220 + 760 = 980мс проти тайм-ауту `niPlay` 900мс (B63 rev2 → 1100).
**Детектор (К2).** Твердження в apply: обчислений максимум з keyframes-правил ≤ літерал тайм-ауту, інакше exit ≠ 0.
**Провенанс.** QR Lens B63 rev2, 17.09.2026.

-----

## A114. Свіжість даних у героблоці: підвал «Дані на … · шкала днів · N дн.» і рух на одному полотні з господарем ✅

> ✅ — QR Lens rev 21 у проді (PR #60, 18.10.2026), вирок Konst на телефоні: «зараз мені подобається більше». Примірка `QRL-11_fresh` прийнята й прибрана — її накладки й знімальник: `git show 1a17d24:lens/shots/QRL-11_fresh/` (QR-Lens); код — `QR-Lens:tools/QR_Lens_template_v2.html` (`sgAgeHTML` · `sgAgePlay`), тест `QR-Lens:tools/qr_age_test.mjs`.

**Задача.** Дані — знімок (тижневий звіт, експорт): людина має з першого погляду знати, від якого дня цифри, і помітити, коли звіт запізнюється, — не натискаючи нічого й без шуму на кожному екрані.

**Форма** (статус ≠ кнопка — `A93`, сходинка 1):
- **Дім — підвал головної картки екрана** (героблок зі статистикою), під волосяною лінією; **шапка — без свіжості** (Konst: людина відкриває застосунок на першій вкладці, бачить дату в героблоці й іде працювати; шапка чиста).
- Ліворуч «Дані на 10.10.2026» — `--ink-2`, кегль 11,5; ієрархію несе кегль і місце, не блідість (`--muted` на градієнті дав 2,55 / 2,97 — замір пікселем).
- Посередині **шкала днів**: риски 3 × 9 px, крок 2,5 px, пороги вищі (13 px). Кількість рисок = **цикл оновлення × 2** (тижневий звіт → 14, пороги 7 і 14).
- Праворуч **«N дн.» — справжній вік**: сьогодні − дата даних, щодня; **не завмирає на межі шкали** (18 дн. — риски повні, число рахує далі; Konst: «керівник у відпустці, звіт через 17–18 днів»). Ширина числа зарезервована (`min-width: <цифр>ch`) — шкала не стрибає, коли 9 → 10.
- Щільно: підвал 27 px; на 634 px (Safari, iPhone XS) під героблоком лишаються ті самі картки, що й без підвалу, бо шапка схудла на 17 px.

**Колір** — один колір = одне значення на картці (`A93`, Tableau «Color Pitfall #1»). Героблок уже має легенду статусів, тому свіжість бере **їхні** кольори за змістом: 8–14 дн. — бурштин («Перевірити»), ≥ 15 — помаранч `--late` («Давно»), **червоний — ніколи** (він «Критично»). Свіжі дні: світ радить сірий для норми, колір лише для винятків (visualisingdata.com «Make grey your best friend»; bullet graph Стівена Фью — пороги тихими смугами); Konst — «завжди сірі риски, коли звіт вчасно, — сумно». Варіанти на примірці: тихо · зони · зелений · м'який зелений · смуги · м'який + смуги (Konst 18.10: мікс — свіжі дні м'яким зеленим, майбутня зона тонована тихіше, 18 %) → **обрано Konst 18.10: м'який + смуги; ≥ 15 дн. — поріг (лише риска 14 помаранч), цифра тиха** — «поріг: ти вперся, далі все помаранчеве; уся зона замальовує без жовтого» (шкала повторює змійку: зелений → жовтий → помаранч). Код — QR rev 21 (`QR-Lens:tools/qr_age_test.mjs`).
**Колір живе в рисках, не в цифрі.** Помаранч, що проходить 4,5:1 як дрібний текст на світлому, стає «цеглою» (`--late` + 30 % чорного; ΔE OKLab до тексту «Критично» 10,5 < 12 — `A35.1`; Clemson прямо радить «brick» для тексту, clemson.edu accessibility color) → цифра «N дн.» — тон тексту, жирніше; колір стану — на рисках (графіка: 3:1, WCAG 1.4.11). Ескалація ≥ 15 дн. — **поріг**: помаранчевою стає лише риска 14 (уся зона — відкинуто: жовтий зникає).

**Рух на одному полотні** (Konst: «на одному тілі дві різні анімації — дисонанс»; Material choreography — одна точка уваги, m1.material.io/motion/choreography):
1. **Коли** — тоді ж, коли господар (головна анімація тіла, тут — смуга статусу «змійка»): обгортка його функції (`sgPlayLoadIn`), а не свій тригер. Господар вирішив «нові дані / ≥ 25 с / менше руху» — те саме й шкала; перемикання вкладок і «Топ ↔ Фокус» не грає.
2. **Темп — числа господаря.** Риска *k* із *a* засвічується в момент, коли крива господаря досягла *k/a* (обернений `cubic-bezier`, числово), × 0,97 — остання риска лягає разом з кінцем господаря. Свій темп (40 мс на риску, `A71`) — лише коли господаря нема.
3. **Весь ряд** — доріжка малюється вся (15 мс на риску, 0,22 с), потім засвічуються дні; не «росте лише заповнене» (Konst: майбутні дні стояли мертві).
4. **Одне світло.** Відблиск господаря (одноразовий прохід — gleam / shine; shimmer = «йде завантаження») проходить і шкалу: момент кожної риски — з геометрії господаря (старт −40 %, фініш 120 % ширини, ширина променя 36 %, `ease-out` обернений) **мінус час до піку спалаху риски** (пік на 40 % з 0,34 с = 136 мс; без цього шкала відставала — помітив Konst) → промінь іде однією вертикаллю крізь обидва (`A82`).
5. **Число — «рулон»**, як iOS `numericText`: міняється лише та цифра, що змінилась (0,26 с, вгору, розмиття 1,2 px), рахує разом із рисками й далі шкали по 70 мс. «Табло» (split-flap, 0,14 + 0,14 с) — для кегля від ~16 px; на 11,5 px читається мерехтінням.
6. Без пульсу (пульс = «йде зараз», `A59`); «менше руху» — одразу кінцевий стан.

**Машина** (перевірки, що вже ловили вади):
- кінцеве число = вік, і в розмітці лише нові цифри — після «рулону» старі лишались («78» замість «8»);
- відблиск господаря справді пройшов (непрозорість > 0,2 на 2,8–3,6 с) — запуск шкали чистив спільну чергу таймерів і скасовував промінь господаря;
- контраст тексту підвалу — пікселем знімка (`tools/claude-code/ui_lint.mjs` 4-б), ≥ 4,5 в обох темах; той самий прогін знайшов легенду героблока 4,07;
- перенос — за рядками тексту (`Range` по текстових вузлах), не за прямокутниками елемента.

**Анти-приклади:** мітка з рамкою й заливкою, ще одна кольорова крапка поруч із крапками легенди, віконце-утоплення з крапкою (`A93`); свіжість у шапці на кожній вкладці; «зелений пульс» над тижневим знімком; шкала зі своєю анімацією поруч із чужою на тій самій картці.

**Іншим продуктам** (що брати, крім форми): будь-яка «дата даних» (експорт, синхронізація, звіт) — та сама схема; шкала = цикл × 2 (щоденний експорт → 48 год рисками по 4 год або 14 днів, якщо важливий тренд); господар на картці є — рух від нього, нема — свій темп 40 мс; число завжди справжнє, шкала — лише межа.

**Світ** (18.10.2026): smart-interface-design-patterns.com/articles/badges-chips-tags-pills (31.01.2025) · Tableau «Color Pitfall #1» · NHS Turas status palette · WCAG 1.4.3 · docs.deque.com devtools-color-contrast-resolver · m1.material.io/motion/choreography · developer.apple.com ContentTransition `numericText` · framer.com split-flap (20–300 мс на клапан) · shadcnblocks button-glow-gleam · visualisingdata.com «Make grey your best friend» · Perceptual Edge «Bullet Graph Design Specification».

**Зв'язок:** `A93` (де показати статус) · `A57` (драбина тривалостей) · `A71` (каскад) · `A82` (прохід світла) · `A59` (пульс лише для «йде») · `A35.1` (статусні кольори).
**Провенанс.** QR Lens CC-17, 18.10.2026: примірка `QRL-11_fresh` v1–v3 (П1–П5 → 6а «підвал» + «понад тиждень» → рух: весь ряд · зі змійкою · один промінь · рулон).

---

## A116. «i»-пояснення як підказка поверх вмісту (tip-popover), а не розгортання ✅

**Проблема.** Кнопка «i» біля заголовка секції розгортає пояснення під собою. Анімація `height` (WAAPI чи `grid-template-rows 0fr→1fr`) на iPhone
дає ривки: сторінка перераховує розкладку на кожному кадрі, текст усередині обрізається, поки блок росте, — «дьоргається, наче фріз» (Konst, AirLens, 01.10.2026).

**Замір (Chromium, CPU ×6, 375 px, DPR 3, 6 прогонів, AirLens Р-66):**

| варіант | показ | найдовший кадр анімації | перерахунків сторінки |
|---|---|---|---|
| розгортання (`height` 0 → h) | 33 мс | 33 мс | 16 |
| підказка поверх вмісту (`opacity` + `transform`, свій шар) | 26 мс | **≤ 17 мс** (60 к/с) | 5 |

**Рішення — патерн «tip-popover»** (Apple TipKit, iOS 17 / WWDC 2023 «Make features discoverable with TipKit»):
- бульбашка `position:absolute` під заголовком, **поверх** вмісту — нічого не зсуває; стрілка (`::before`, повернутий квадрат) — на «i» через `--ax`;
- **іменований виняток з драбини A57** (вирок Konst AE S141: значення device-locked, у драбину не вписуємо): поява 220 мс `cubic-bezier(.2,.9,.25,1)`: `opacity 0→1`, `translateY(-6px) scale(.96) → none`, `transform-origin` — від стрілки; зникнення 140 мс `ease-in`;
- `will-change: transform, opacity; contain: layout paint`; тінь — помірна (велике розмиття на DPR 3 дороге);
- одна відкрита; дотик будь-де (`pointerdown`, capture) — **лише** закрити: клік того самого дотику не доходить до того, що під ним (нижче — «Дотик поза»); повторний дотик «i» — закрити;
- `prefers-reduced-motion: reduce` — без анімації (показ / сховати).

```js
function toggleInfo(btn) {               // el — бульбашка #info-<id>, sh — заголовок секції з кнопкою «i»
  const el = $(`#info-${btn.dataset.info}`), was = tip && tip.el === el; closeTip(!was); if (was) return;
  const sh = btn.closest(".shead"); el.hidden = false;
  el.style.top = `${sh.offsetTop + sh.offsetHeight + 4}px`; el.style.left = `${sh.offsetLeft - 4}px`; el.style.width = `${sh.offsetWidth + 8}px`;
  el.style.setProperty("--ax", `${btn.offsetLeft + btn.offsetWidth / 2 - sh.offsetLeft + 4}px`);
  tip = { el, btn }; btn.setAttribute("aria-expanded", "true");
  if (!CALM.matches) el.animate([{ opacity: 0, transform: "translateY(-6px) scale(.96)" }, { opacity: 1, transform: "none" }], { duration: 220, easing: "cubic-bezier(.2,.9,.25,1)" });
}
```

**Не беремо:** кнопку «✕» і лічильники показів TipKit — пояснення відкривають за бажанням; спливне вікно по центру екрана — відриває пояснення від того, що пояснює.

**Правило, що з цього випливає:** анімувати лише `opacity` і `transform`; скаргу «дьоргається» — міряти в браузері з уповільненим CPU, а не гадати.

**Світ** (19.10.2026): нативний `popover` (`popover="auto"`) закривається дотиком поза ним на iOS лише з Safari 18.3 — до того ігнорував дотик зовні (web.dev «The Popover API is now Baseline Newly available»); тому закриття — своїм `pointerdown` (capture), як тут, доки ціль — iOS < 18.3.

**Поріг входу (`12.11`).** Наше й device-locked: Konst перевірив на iPhone XS 01.10.2026 — «тепер це набагато краще».

*(Народилось: AirLens, сесія 9, 01.10.2026 — `AirLens:docs/DECISIONS.md` Р-66, код — `AirLens:miniapp/app/index.html` `toggleInfo`.)*

*Змерджено з буфера 19.10.2026 (`CB-1`, AE S92); покажчик для тому 4 (компоненти) — рядок індексу §2.*

**Дотик поза — лише закрити (QR Lens CC-21, 06.12.2026; `QR-Lens:tools/QR_Lens_zvit_template.html` `ntFlagOpen` · `ntFlagClose`).** Замір примірки: дотик поза прапорцем закривав його **і** перемикав вимикач під ним — дія, якої людина не хотіла. Світ: UIKit popover — поза ним екран не реагує, поки `passthroughViews` порожній ([Apple](https://developer.apple.com/tutorials/data/documentation/uikit/uipopoverpresentationcontroller/passthroughviews.md), 06.12.2026); нативний `popover` у браузері клік пропускає ([remysharp «popover backdrop anti-pattern»](https://remysharp.com/2026/05/08/popover-backdrop-anti-pattern), 08.05.2026) — тому своє:
- `pointerdown` (capture) поза «i» — закрити й запам'ятати мить; `click` (capture) у межах 800 мс — `preventDefault` + `stopPropagation` (вимикач не перемкнеться, рядок не відкриється, хрест шіта не закриє); наступний `pointerdown` без прапорця — скинути мітку (гортання без кліку не з'їсть чужий клік);
- `Escape` — закрити; шіт відкрили наново — закрити без руху.
- Варіант «прапорець із шапки шіта»: тіло тягнеться з «i» — шийка `scaleY` 120 мс + кліп `inset()` від шийки 240 мс (A126 п.4), закриття 140 мс.
- **Перевірка — справжні дотики:** дотик по вимикачу під прапорцем → прапорець закрито, вимикач **не** змінився; другий дотик → змінився (мітка не «залипла»). Прилад — `QR-Lens:archive/shots/QRL-14_model/fit_model.mjs --code` (зуб `--inject`: без з'їдання → ✗ «вимикач ПЕРЕМКНУВ»).

**ПК-варіант на нативному `popover` (AE S137, 09.11.2026; `AE-Simulator:site/index.html` `tipPlace` · `tipAt`, В-337):**
- **Один розміщувач на весь сайт** — слухач `toggle` на `document` (подія не спливає → `capture:true`), ставиться раз. Розміщувач на острові екрана — пастка: новий екран без свого виклику дає «i», що клацається, а підказки нема (пропуск Konst — «Розмова» AE).
- **Хвостик:** `::before`, повернутий квадрат 10 px з кантом на двох сторонах; бік — `data-side` (b — під кнопкою, t — над), перевертається разом із підказкою (Chrome «Position Aware Tooltips», 09.11.2026); `--ax` — центр кнопки. **Хвостик ≥ радіус + півхвостика (22 px при радіусі 10) від краю** — на заокругленому куті одна сторона рівна, друга лягає на дугу й «рветься»; координати — цілі пікселі. Popover за UA-стилем має `overflow:auto` — хвостик обріже: `overflow:visible`.
- **Поява:** 200 мс `opacity` + `translateY(∓4px) scale(.97)` за боком; «зменшений рух» — без анімації.
- **Перевірка — справжній клік**, не `showPopover()`: прилад, що відкриває підказку програмно й міряє стиль, зелений на невидимій підказці. Дрібну геометрію (хвостик, кут) — оглядати на збільшенні ×3: на 1× дефект не видно.

---

## A126. Крапля-морф: відрив краплі (pinch-off) → перетікання в контейнер (container transform) і назад

**Тригер.** Панель, меню, аркуш чи поле має з'явитися **з кнопки як рідина**: крапля набухає під пальцем, відривається бульбашкою, падає й розтікається в контейнер; закриття — назад.
**Назва у світі** (29.11.2026). Фізика — **відрив краплі, drop pinch-off**. Інтерфейси — **liquid / gooey morph** (злиття-відрив «metaball»: [Liquid Gooey](https://aiuxplayground.com/playground/liquid-gooey), [flutter_liquid_gooey](https://pub.dev/packages/flutter_liquid_gooey); найближче — Framer [Gooey Glass Nav](https://www.framer.com/community/marketplace/components/gooey-glass-nav/): «menu drop out like a liquid bead, expanding into a frosted glass panel»). Перетікання в панель — **container transform** (Material motion) / **glass morphing** (Apple `glassEffectID`, [Create with Swift](https://www.createwithswift.com/morphing-glass-effect-elements-into-one-another-with-glasseffectid/)). У Konst — «роса».
**Будова.** Бульбашка — копія краплі кнопки; чотири фази **однією** WAAPI-анімацією, `transform-origin: 50% 0`, крива — на кожному ключовому кадрі (`A106`):
1. набухає 90 мс — `scale(1.06,1.08)`, низ важчає (`border-radius` вісьмома числами: `46% 46% 54% 54% / 42% 42% 58% 58%`);
2. тягнеться 240 мс — `scale(.84,1.55)`, радіуси верху менші — шийка;
3. відрив 50 мс — низ лишається, де був: `translateY(H·(1,55 − k)) scale(k)`, k = 0,8; залишок шийки — окремий елемент, пружиною назад у кнопку;
4. падіння до точки посадки — `translate(dx, F) scale(k)`.

**Правила.**
1. **Шар.** Бульбашка — у тому ж шарі, що крапля кнопки (у капсулі, `z-index:-1`; координати — мінус `clientLeft/clientTop` рамки, інакше ±1 px). У `body` над підкладкою її ховає смуга шапки на всьому падінні — видно лише на плівці, не в цифрах.
2. **Падіння — крива вільного падіння y = x²:** `cubic-bezier(.33,0,.67,.33)` (кінцева швидкість — удвічі більша за середню). **Не** `.55,0,1,.45`: дотична в кінці вертикальна → у мить посадки швидкість ∞ (крок 114 px за кадр на 400 px падіння).
3. **Час падіння ∝ √відстані:** 150 мс на 40 px, стеля 300 (до аркуша внизу екрана — 300).
4. **Контейнер стартує з прямокутника посадки:** кадр 0 `clip-path: inset()` ≡ бульбашці; усі його анімації — з `delay` = мить посадки, `fill: 'both'` (кадр 0 тримається, поки бульбашка падає). Бульбашка тане 120 мс уже під контейнером.
5. **Тінь під кліпом.** `inset()` ховає й `box-shadow` контейнера; кліп, знятий одним кадром у кінці, — тінь «вискакує» (блим, Konst 29.11: «око це хапає»; той самий клас вад у Apple — [Forums 819941](https://developer.apple.com/forums/thread/819941), 29.11.2026). Ліки: кліп за останні 280 мс появи **розступається** назовні (`inset(-48px round R+48px)`, 48 ≥ зсув + розмиття тіні), на закритті — сходиться за перші 280.
6. **Закриття — оборотне.** Контейнер збирається в бульбашку там, де та сіла (кліп сходиться **за кадр до** появи бульбашки), бульбашка рушає м'яко (`cubic-bezier(.45,0,.25,1)`: нерухома крапля не набирає швидкість за кадр — інакше стрибок 67 px), втягується в кнопку, сплющується (`scale(.7,.35)`) і зникає; кнопка «ковтає» (стиск + відскок). Дослівна перемотка гравітації (крапля «падає» вгору) читається штучно. **Тягнуть пальцем** — виїзд за пальцем: фізика пальця старша за симетрію. **Темп згортання — за розміром** (Konst 29.11: «панель теми менша — таймінги інші»): √площі контейнера, 300–440 мс (мала панель ≈ 335, аркуш ≈ 400; нелінійна шкала — [Carbon motion](https://carbondesignsystem.com/elements/motion/overview/), 29.11.2026); пружина згортання м'якша за появу (17/20 — пружина 30/34 сідає за 0,2 с, і довший час нічого не сповільнює); підйом бульбашки ≡ її падінню, крива `(.3,0,.3,1)` (пік ×2,18 середньої, не ×2,63) — крок ≤ кроку падіння. Однакові 260 мс для малої й великої панелі — «занадто швидко» на око.
7. **Ціна.** `transform` + `opacity` — композитор; `border-radius` — **малювання** ([web.dev «non-composited animations»](https://web.dev/non-composited-animations), 29.11.2026): на краплі ≈ 30 px — 0,5 мс/кадр головного потоку (траса Chromium без GPU — порівняння, не вирок). Дорого на пристрої → кругла бульбашка лише з `scale`.
8. **«Менше руху»** (`prefers-reduced-motion`) — без роси: звичайна поява.
9. **Час до контейнера** — роса додає 0,5–0,7 с до першого кадру (дуга з кнопки — 0,23 с): для дій, які роблять часто, звіряти пристроєм.

**Варіант «рідка капсула» — крапля зі скла самої кнопки** (EquipLens S72, 10–11.12.2026; вироки Konst на iPhone XS v3.63–v3.65, розбір записів по кадрах — `EquipLens:lens/shots/DES-1_head/review_v3.md` «S72 · Розбір 8 записів v3.65»). Коли кнопка — частина скляної капсули (острівця), крапля — **не копія**, а скло капсули, що стікає з її нижнього краю.
1. **Два тіла, не три.** Капсула → нитка → кулька → панель — одна рідина; крапля дотику (відгук під пальцем) **розчиняється в капсулі** (сідає й меншає 300 мс), а не лишається третім тілом поруч з ниткою (Konst v3.64: «капсула, крапля і шийка — 3 тіла; має бути 2»). Кулька тане **тим самим кадром**, коли контейнер стартує з її рамки («панель з кульки»); двійник кульки — теж.
2. **Нитка — `clip-path: path()` кадрами по 16,7 мс** на елементі з матеріалом капсули (`background` · `backdrop-filter`, з `getComputedStyle` капсули). Форма: фази 30 · 50 · 20 % часу висіння — тонка нитка з краю → звисає, кінчик круглішає → шийка тоншає до відриву; плечі біля краю — радіусом (не кут); лише smoothstep, без відскоку (Konst: «спокійно, плавно… тендітно»).
3. **Один шар скла на відриві.** Кулька-елемент з'являється **рівно в кадрі розрізу** нитки; розріз — ключем на `+0,1 мс` (`path()` з різною кількістю команд не інтерполюється — перемикається на півдорозі між ключами). Кулька, увімкнена бодай на кадр раніше, лягає на кулю нитки — два `backdrop-filter` один над одним: **+34 % яскравості** на 1–3 кадри (записи v3.65, Konst: «одне насичення… потім світліше»).
4. **Залишок нитки — від кінчика розрізу вгору, монотонно.** Почати втягування з довжини «до центру кулі» (`R = 0`) — кінчик стрибає вниз і **знову торкається кулі** (Konst: «нитка відпустила, знову доторкається»).
5. **Видимість на світлому — кант, не тон.** Скло капсули на білому без краю — «примара» (контраст плями 2,4 рівня проти 14,5 на темному). Кант нитки — **кільце** 1 px (`path(evenodd, outer inner)`) тоном краю капсули **над склом**; суцільна заливка під склом розмивається `backdrop-filter`-ом у сіру пляму (знову два матеріали). `evenodd` у `path()` на iOS WebKit не підтверджено → запобіжник `CSS.supports('clip-path', "path(evenodd, '…')")`. Кулька — `box-shadow` капсули + кільце тим самим тоном.
6. **Капсула бере вагу.** Капсула просідає на 2–3 px, поки крапля висить, і вертається разом із втягуванням залишку — окремою властивістю `translate` (не чіпає `transform` інших рухів капсули; `composite: 'add'` у Safari не підтверджено — [WebKit 189299](https://bugs.webkit.org/show_bug.cgi?id=189299), 11.12.2026); шлях нитки щокадру йде за низом капсули. Вирок «вага ⟂ трусить» — телефон.
7. **Ритм:** падіння ≈ 80 мс після секунди висіння читається як ривок («надто швидко, не синхронно») — падіння 260–340 мс, темп — рядом варіантів на вибір оком.
8. **Звідки шийка:** під значком, якого торкнулись (Konst v3.65: «логічніше»); з центру капсули — ні (хіба для поля пошуку, що на всю ширину).
9. **Анти-приклад S72:** «сарделька» на всю ширину кнопки (Шк2: бульбашка-копія тягнеться товстою); крапля дотику й нитка видно разом; шов «кулька → квадрат» за 33 мс (контейнер має стартувати з кола, `border-radius` = ½ розміру).
10. **Один маляр** (EquipLens S77; вирок пристрою — чекає): усі тіла краплі (дотик · брунька · куля · повернення) малює одна функція одним стосом шарів; брунька поверх нитки — лише блік, без свого тіла. Мітка `data-mat` шва не ловить — ловить суддя пікселів середини кола до розрізу ⟂ на розрізі (тон Δ ≤ 6 · іскра ≤ 10; два маляри — до 46 · 122).
11. **Розмір — з розмітки** (`offsetWidth`), не з `getBoundingClientRect`: той бере пружину відгуку (`scale .6 → 1`) — швидкий тап давав «горошину» 17 px замість 29 (S77). Суддя: однаково за утримання 0 · 90 · 300 мс.
12. **Маса — видима:** на розрізі кругла, далі згасне коливання моди n = 2 (repository.ias.ac.in/134458, 14.12.2026), розтяг падіння, сплющення посадки; ≥ 8 % (5 % — оку не видно). Падіння — `translate`, маса — `scale`.
**Детектор варіанта** — суддя ШИЙКА `EquipLens:lens/shots/DES-1_head/dewlens_head.js` (покадрово при замороженому часі): ДВА ТІЛА (кулька поверх контейнера ≥ 1,25 її площі — 0) · ТРЕТЄ ТІЛО (крапля дотику поруч з ниткою — 0) · НИТКА (≥ 20 кадрів до відриву) · ПОДВІЙНЕ СКЛО (шлях нитки ще з дугою `A`, а кулька видна — 0) · ВІДПУСТИЛА (після розрізу кінчик вище верху кулі — 0 дотиків) · КАНТ НИТКИ; зуби `--inject`. Записи екрана телефона — розбирати **кожен кадр** відрізка приладом ядра `tools/claude-code/device_frames.py`: `sheet --every 1 --gain 2 --roi …` (номер кадру на кожній плитці) · `tone --roi` у колі кулі (спалах +34 % S72 — ✗ на справжньому записі); лічильник кадрів на екрані (Рентген) зв'язує слова людини з кадром відео.
**Детектор.** Прилад шва `EquipLens:lens/shots/DES-1_head/seam_head.js` — кадри по 1/60 с при замороженому часі сторінки: «крапля → бульбашка» · «бульбашка → кліп» **у мить посадки** (з `delay` анімації, не на сітці кадрів — там пружина вже росте: хибні ±2 px) · «контейнер → бульбашка» на закритті · бульбашка кінчає в кнопці · яскравість смуги над контейнером за кадр ≤ 1,2 (блим тіні — 2,0–2,3); `--inject` — зуби.
**Анти-приклад.** Бульбашка в `body` під смугою шапки · шов, міряний на найближчому кадрі · кліп, знятий стрибком · падіння з вертикальною дотичною · старт підйому з місця «ривком».
**Провенанс.** EquipLens S50, примірка v3.5–v3.6 `EquipLens:lens/shots/DES-1_head/` (`EquipLens:lens/shots/DES-1_head/fit_head.js` — `dewRun` · `dewBack` · `sheetDew` · `qFrames`), 29.11.2026. Вирок пристрою — чекає (iPhone XS Konst).
**Зв'язок.** `A125` (меню з капсули, рух «росте з капсули») · `A124` (підкладка під аркушем) · `A106` (крива на кожному відрізку) · `A67` (відгук на дотик).

## A127. Передача «двійник → справжній елемент» поруч з рухом розкладки: обмін одним кадром, осідання від центру ✅

**Тригер.** Рух показує копію елемента (брунька, двійник, «привид»), а наприкінці її заміняє справжній елемент, чиє місце рахує **розкладка** (`width` · `margin` · `flex` контейнера, що росте чи стискається). Типово: значок повертається в капсулу, що розширюється; картка «летить» у список; FAB-морф.
**Вада, яку лікує** (вирок Konst на iPhone XS, EquipLens S51–S52, 01.12.2026): «після кінця анімації лупа ще трохи зсувається на своє місце». Машина на паузі кадрів вади не бачила — кінцева точка двійника ≡ місцю до 0,1 px.
**Чому так.** (1) На iOS `transform` і `opacity` WebKit віддає Core Animation, а `width` / `margin` рахує програмний рушій — вони **розходяться в часі**; інженер WebKit: у нинішній архітектурі не виправити ([WebKit bug 211986](https://auto-bugs.webkit.org/show_bug.cgi?id=211986), 01.12.2026). Перехресне згасання двійник → справжній показує справжній елемент, поки розкладка ще «доїжджає». (2) Осідання (squash 1,04–1,05) з `transform-origin` на краю зсуває **центр** значка на 0,7–0,9 px — уже після того, як контейнер візуально дійшов ([MDN transform-origin](https://developer.mozilla.org/en-US/docs/Web/CSS/transform-Origin); [Josh Comeau, squash and stretch](https://joshwcomeau.com/animation/squash-and-stretch), 01.12.2026).
**Будова.**
1. Двійник стоїть **рівно в кінцевій точці** справжнього елемента від першого кадру (рахувати від краю, до якого прикріплено контейнер), рухається лише `transform` / `opacity`.
2. Осідання й поява двійника — `transform-origin` у **центрі значка**, не на краю коробки.
3. Справжній елемент — `opacity: 0` увесь рух; обмін — **одним кадром у кінці** (`finished` найдовшої анімації: прибрати двійника й показати справжній у тому самому завданні). Однакові пікселі в одній точці — шва не видно; перехресного згасання нема — нема чому розійтися.
4. Підкладка двійника (тло · рамка · тінь · розмиття) гасне **в такт останній чверті шляху контейнера** й закінчується разом з ним: момент — з кривої контейнера (розв'язати Безьє для прогресу 0,75), не числом.
5. Розмиття двійника гасне разом з підкладкою — прозора брунька з `backdrop-filter` робить значок «примарним».
6. **Скло передає місце склу** (приймач обміну має `backdrop-filter`: прогрів, сума тонів, одне розмиття, покрив тоном; коли НЕ лікувати) — **`A130`** (пункти 6–7 S57 перенесено туди в S58, 04.12.2026).
**Детектор.** Покадрово при замороженому часі (крок 16 мс): центр **видимого** значка (двійник α ≥ 0,3, справжній α ≥ 0,05) у КОЖНОМУ кадрі ≡ місцю в спокої ±0,5 px · справжній не видимий, поки ширина контейнера змінюється · підкладка: початок згасання ≥ 75 % шляху, кінець ≡ кінцю ширини ±2 кадри. Зуб — підкинути осідання з краю й перехресний обмін → ✗. Зразок — `EquipLens:lens/shots/DES-1_head/tabs_head.js` (`--inject-k9b`). Суддя, що дивиться лише кінцевий стан, цю ваду пропускає.
**Вирок пристрою.** Розходження Core Animation ⟂ розкладка в контейнері не відтворити: безголовий WebKit пропускає кадри rAF (проміжки до 100 мс), WebKit під Xvfb — ще гірше (7 кадрів, проміжок 255 мс: нема GPU), а Linux-WebKit не має Core Animation зовсім (замір EquipLens S52). Пристрій вирішує: **запис екрана iPhone** (вбудований; частота змінна, за звітами людей ≤ 60 к/с і на 120 Гц — офіційного документа Apple нема, discussions.apple.com 255521367, 01.12.2026) → `tools/claude-code/device_frames.py` (частота з міток кадрів · плитка · де значок у кожному кадрі, суддя `--still`). Перший замір пристроєм (EquipLens S53, XS, 01.12.2026, `track --still`): Тб6 — лупа з першого певного кадру стоїть ≤ 0,06 CSS px у 4 з 4 появ — осідання з місця й обмін одним кадром на iPhone тримаються.
**Анти-приклад.** Перехресне згасання двійника й справжнього елемента, поки контейнер ще росте · осідання з `transform-origin` на краю · спуск згори в місце посадки (Konst: «не ок») · суддя лише кінцевого стану.
**Провенанс.** EquipLens S52 (К9b), примірка `EquipLens:lens/shots/DES-1_head/fit_head.js` (`tbGo`, Тб5 · Тб6); вибір Konst 01.12 — Тб6 «посадка».
**Зв'язок.** `A126` (крапля-морф) · `A106` (крива на кожному відрізку) · `A107` (тривалість ≤ зняття класу) · `A125` (меню з капсули).

## A130. Скло передає місце склу на iOS: прогрів · сума тонів · одне розмиття · покрив тоном (EquipLens S57–S58, 03–04.12.2026) ✅

**Тригер.** Рух, у кінці (чи на початку) якого одне скляне тіло (`backdrop-filter`) віддає місце іншому: тіло, що летить, → панель; панель → острівець чи крапля; крапля → аркуш. Тобто приймач обміну — свіже скло. Перевір і тоді, коли скла не передають, але панель з'являється з `opacity` близько 0 до 1 за кадр.
**Чому так.** iOS WebKit малює розмиття свіжого шару із запізненням, а два розмиття одне над одним множать насиченість. Машина (безголовий Chromium) першого не бачить зовсім, друге відтворює; вирок дає запис екрана iPhone.

**Таблиця вад — симптом → причина → ліки** (записи XS Konst; числа — середній колір квадрата посеред скла, темна тема):

| # | симптом (слова Konst) | причина | ліки | замір |
|---|---|---|---|---|
| 1 | «примара»: крізь панель на мить різкий фон | приймач щойно став видимим (з `opacity: 0` чи новий вузол) — iOS малює його розмиття на 2–4 кадри пізніше, і не щоразу (70 / 30) | **прогрів**: свіже скло перші ≈ 100 мс (6 кадрів, запас ×1,5) лежить під непрозорим склом, чиє розмиття вже намальоване (донор тримається над приймачем і лише тоді тане ≈ 140 мс), або над ним; скло, яке «ховаємо», — до 2 %, не до 0 | S57, 03.12 16:56 · 17:20 |
| 2 | «око уловлює зміну контрасту скла» (лише темна) | поки донор лежить над приймачем, два **тоновані** скла додаються | на час прогріву приймач має лише `backdrop-filter`, тон · тінь · кант (`background-color` · `background-image` · `box-shadow` · `border-color`) прозорі й проявляються рівно так, як тане донор: донор · a + приймач · (1 − a) = стала; закриття — дзеркально | яскравість кутка 43 → **59** → 43; світла — 250 → 254 (не видно) |
| 3 | **«блік»**: на ≈ 0,1 с скло насиченіше, «трішки коле око» | донор зі **своїм** розмиттям лежить над розмитою панеллю — `saturate(170 %)` двічі | донор вимикає своє розмиття в мить обміну (WAAPI-анімація `backdropFilter: none`), над панеллю — лише його тон | B − G 17 → **34** (Chromium теж: 11 → 23) |
| 4 | «відкриття блимає… світло таке, бам!» | наслідок ліків 3 «обмін за кадр без накриття»: панель стрибає 2 % → 1 і кілька кадрів на iPhone стоїть без тону (тон — `warmTint`) і без вмісту — видно саме розмиття | **покрив тоном**: у мить обміну донор гасить розмиття, але ще WARM лежить над панеллю самим тоном (накриває домальовування), тоді тане, поки проступає тон панелі; вміст панелі — після вікна (`ms + WARM`); закриття — обмін за кадр (ліки 3) | L 46 → **64**, B − G 15 → **28**, 4 кадри; ліки: ✓ без спалаху |

Спалах (4) і на записі «Повільно ×4» тривав ті самі 4 кадри: це запізнення малювання в реальному часі, не крок анімації — сповільнення його не розтягує, лише відсуває (тому суддя пристрою не рахує спалах «спокоєм», доки той < 400 мс).

**Коли НЕ лікувати** (замір S58, Chromium, темна і світла): приймач **росте кліпом з малої точки** (`clip-path` від краплі ≈ 30 px) і непрозорість набирає за 4–5 кадрів («Тема» Т4 — `growOpen`), або з'являється за кадр, але відкрита лише в межах краплі, що над ним тане («···» роса — `dewRun`). Перекриття двох розмить — крапля ≈ 24 px на ≤ 120 мс, тон панелі ніде не виходить вище спокою (B − G: 9 ≤ 9, 10 ≤ 10). Ліки 3–4 там — зайва складність без хвороби: спершу замір, тоді ліки (Konst 04.12: «ми думаємо, що це ліки, а вони можуть погіршити»). Повернутись — коли запис iPhone дасть ✗ у `device_frames.py tone`.
**Будова (S58 v3.15, порядок кадрів відкриття):** донор летить зі своїм розмиттям → приймач чекає під ним на 2 % (тепле скло, без тону) → кадр обміну: приймач 1, донор вимикає розмиття (за кадр до кінця руху) і лишається тоном → WARM (100 мс) донор-тон над приймачем → донор тане WARM_F (140 мс), тон приймача проступає дзеркально → вміст приймача з'являється. Закриття: вміст гасне → донор стає над приймачем на 2 % → обмін сходинкою за кадр (не лінійне згасання — воно дає кадр двох скел) → донор летить.
**Детектор.** Три рівні, від дешевого: (а) машина, колір — суддя ОДИН ТОН `EquipLens:lens/shots/DES-1_head/tone_head.js` (квадрат посеред панелі, вміст прозорий, кожен кадр під склом: |Δ(B − G)| ≤ 5, |ΔL| ≤ 12 від спокою; зуб — тіло з розмиттям над панеллю → ✗) — ловить вади 2–3; (б) машина, модель — вирок ПРОГРІВ `EquipLens:lens/shots/DES-1_head/frames_head.js` і КОНТРАСТ `EquipLens:lens/shots/DES-1_head/pv_head.js` (`--inject-tint`) — вади 1–2; (в) **пристрій** — запис екрана iPhone (звичайний і «Повільно ×4») → `lens-governance:tools/claude-code/device_frames.py tone <відео> --roi x,y,w,h` (тло саме спалахує — iOS 26+ на 15 Pro — тоді `--anchor` із латками-свідками, кукбук A1): кожен кадр переходу між двома спокоями — у коридорі «до … після» ± (L 6, B − G 4); єдиний, що бачить ваду 4. Квадрат — посеред скла, без тексту й канта; для запису XS 886×1920 — `620,1470,180,70` (панель П1б).
**Вирок пристрою.** iPhone XS, iOS 18.7: v3.15 Сф5 — ✓ (×4: L 26 → 40, звичайний: 27 → 45, монотонно; пропусків кадрів у русі 0). 15 Pro і iOS 26 — не перевірено: новий пристрій чи тема → новий запис.

**Кожен запис руху — три заміри одним проходом** (EquipLens S58, 04.12.2026, 💡 «приймаю з підсиленням» Konst; третій — S59): запис людини з телефона (×4 і звичайно) агент міряє сам, не чекаючи «щось коле око» — (1) `tools/claude-code/device_frames.py tone` на склі предмета **і** на смузі шапки / тла, яке скло накриває (провал чужого скла — теж спалах); (2) пропуски кадрів у русі (`probe` · `tone` — рядок «сліпа пляма»); (3) **різкість** — `device_frames.py sharp` на тексті сторінки під підкладкою, поза панеллю: один кадр ≤ 30 % зміни різкості (дБ); суддя — ЗВИЧАЙНИЙ запис (S59: «бац» підкладки — «Тема» 100 %, меню 66 % за кадр, а на ×4 той самий рух — 12–24 %; `tone` його не бачив — колір квадрата майже той самий). Числа — у звіті поруч із тим, що побачило око. **Сліпа пляма:** звичайний запис губить кадри саме на дотику (S58 «Тема»: провал скла шапки випав між кадрами — проміжок 53 мс, `tone` ✓, а людина бачила; той самий провал ×4 — ✗ L 36 → 53) → ⚠ сліпої плями = вирок лише повільним записом ×4. Світ радить привести змінну частоту до сталої перед заміром ([PlaytestCloud](https://blog.playtestcloud.com/faster-screen-recording-on-ios/), [Apple QuickTime VFR](https://developer.apple.com/documentation/quicktime-file-format/video_variable_frame_rate_indication.md), 04.12.2026) — не беремо: дублікати кадрів не повертають кадр, що випав.
**Анти-приклад.** Тіло зі своїм розмиттям над розмитою панеллю · обмін за кадр, коли приймач стрибає з 2 % без накриття · лікувати передачу, яку не міряли · суддити яскравість там, де вада — насиченість (S57 міряла L, «блік» — B − G).
**Що лишається гіпотезою.** «2 %, не 0» — шар лишається намальованим; порада прогріти 0,1 замість 0,02 ([WebKit 239582](https://bugs.webkit.org/show_bug.cgi?id=239582), 04.12.2026) — запасний хід, не перевірено. Родина вад: [WebKit 145322](https://bugs.webkit.org/show_bug.cgi?id=145322) · [158807](https://bugs.webkit.org/show_bug.cgi?id=158807) · [226321](https://bugs.webkit.org/show_bug.cgi?id=226321) · [webcompat 142068](https://webcompat.com/issues/142068) (04.12.2026). `will-change` не лікує (вада — у створенні шару).
**Провенанс.** EquipLens S57 (прогрів, сума тонів) · S58 (одне розмиття v3.14 Сф4, покрив тоном v3.15 Сф5; вирок Konst 04.12: «нарешті знайшли ідеальний баланс»), примірка `EquipLens:lens/shots/DES-1_head/fit_head.js` (`pvBody` · `pvBodyIn` · `pvBodyOut` · `warmTint`), історія — `EquipLens:lens/shots/DES-1_head/review_v3.md` розділи «S57 · …», «S58 · …».
**Зв'язок.** `A127` (двійник → справжній) · `A126` (крапля-морф) · `A125` (меню з капсули) · том 3 (скло й тон) · `К-18` (лоток) — та сама родина на Chromium: запізнюється градієнт тіні, не скло.

## A131. Пресети матеріалу краплі — Кс0 · Кс1 · Кс8 · Кс9: у спокої CSS-пігулка, у польоті WebGL-лінза (EquipLens S59–S65, 04–07.12.2026) 🧪

**Тригер.** Крапля вибору (таби острівця, капсула, сегменти, список) має читатися склом, а не плямою; людині — кілька пресетів на вибір і крок повернення; той самий матеріал треба взяти на іншу поверхню чи в інший продукт.
**Чому так.** Лінза потрібна лише тоді, коли під краплею щось рухається: у спокої заломлювати нічого, а WebGL коштує кадрів і батареї. Тому всі пресети **у спокої — одна CSS-пігулка**, а різняться **політом**. Так пресети міняються без стрибка в спокої, а запас (нема WebGL, втрата контексту, слабкий телефон) виглядає так само, як спокій.

| пресет | спокій | політ | ціна | коли |
|---|---|---|---|---|
| **Кс0** «як є» | біла заливка 85 → 70 % (GlassKit 1.41) | та сама | CSS | контроль у примірці; на світлому острівці — «пляма» |
| **Кс1** «блиск» | світла: розмитий блиск згори + градієнт + м'які внутрішні тіні; темна: «димчасте» скло (біле 15 → 12 %), обідок 0,75 px · 14 %, відблиск згори 1,5 px розмитий, світло знизу плямою — числа `K1L` · `K1D` у `EquipLens:lens/shots/DES-1_head/fx_lightdrop.js` | та сама | CSS | запасний пресет усіх WebGL; на вибір людини «можливо» |
| **Кс8** «лінза + облямівка» | ≡ Кс1 | WebGL2-полотно над рядом: текстура пунктів (значки зі спрайта + підписи, дві — приглушена й акцентна) раз на вибір; SDF-стадіон; заломлення й R·G·B 1,12 / 1 / 0,88 **лише в смузі обідка** (24 % піввисоти), середина ×1,0 — вікно на пункти; лінза росте за верх і низ рядка до ×1,3 від швидкості; на світлій — кожен канал лягає своєю прозорістю (синій · помаранчевий), копія в смузі краю сіра | WebGL, лише в русі | на вибір людини |
| **Кс9** «+ кольоровий обідок» | ≡ Кс1 | Кс8 + тонка кольорова кайма обідка (видна над білим склом), на посадці гасне | WebGL, лише в русі | **типовий** (Konst 06.12) |

Підпункти тих самих рядів: «Відсвіт» Вд (темна — біла зовнішня тінь під нижнім краєм; Вд1 ×1, Вд2 · Вд3 — «ліхтар», відкинуто) · «Політ» Пк (Пк3 ×1,5 — облямівку видно) · «Передача» Пд1 (білий відблиск верху гасне на повноті 0,6 → 0,3, поки лінза ще вища за пігулку — лікує спалах на 15 Pro).

**Будова — правила.** (1) Усе, що лінза малює поверх свого вмісту (контур, відблиск, кайма), — **∝ повноті руху** (від швидкості): на посадці → 0, інакше лишається рамкою. (2) `requestAnimationFrame` — лише в русі; 8 тихих кадрів → стоп, полотно `display:none`. (3) **Один WebGL2-контекст на сторінку**, полотно переїжджає в елемент, якого торкаються (палець один — лінза одна): WebKit гасить найстаріший контекст понад стелю. (4) Лінза передає вигляд CSS-пігулці **до** росту панелі під `backdrop-filter` (роса `A126`, скло → скло `A130`) — WebGL і ріст розмиття ніколи в одному кадрі. (5) Запас: `webglcontextlost` чи нема WebGL2 → клас запасу = Кс1, `restored` → назад; у шейдері нема слова `flat` (WebKit 290620). (6) «Повільно ×4»: швидкість × множник — лінза росте до тієї ж висоти. (7) Повернення з фону — нова текстура (інакше двоїння пунктів, v3.40). (8) Пункт під лінзою збільшує лінза (`--ks-s`), не власний «поп» значка — інакше розсинхрон.
**Пониження (💡 S65, «приймаю з підсиленням»):** слабкий телефон сам переходить на Кс1 — міряти **роботу кадру проти базової частоти**, не голий інтервал: Safari в енергозбереженні свідомо дає rAF 30 Гц; перемикати лише в спокої (у спокої всі пресети ≡ Кс1 — перехід невидимий); вибір людини старший за автомат. Стан — `EquipLens:lens/shots/DES-1_head/review_v3.md` «S65».
**Детектор.** Машина: `EquipLens:lens/shots/DES-1_head/drop_light_head.js` (ПОКРИВ · КІЛЬЦЕ · КОЛІР · РІСТ · РАМКА · ВІДСВІТ · ПОЛІТ · ×4 · КОПІЯ; `--inject` ЗЛОВИВ; судить увесь ряд через `?ksall`). Телефон: запис ×1 і ×4 → `tools/claude-code/device_frames.py` tone · sharp · пропуски кадрів (`A130`); передача — `EquipLens:lens/shots/PRO15-1/hand_pro15.py`.
**Вирок пристрою.** iPhone XS, iOS 18.7: Кс9 типовий, Кс8 · Кс1 на вибір (Konst 06.12); двоїння нема з v3.40. 15 Pro, iOS 26: Пд1 — «нарешті ми отримали той результат, який я хотів» (07.12); Safari там дає сторінці rAF 60 Гц.
**Світ** (07.12.2026): один контекст на сторінку з віртуальними вікнами — [three.js «Multiple Canvases Multiple Scenes»](https://threejs.org/manual/en/multiple-scenes) (беремо один контекст; не беремо полотно на весь екран — лінза живе всередині скла, порядок шарів) · стеля контекстів WebKit — [132833](https://bugs.webkit.org/show_bug.cgi?id=132833) (історично 16; на сучасній iOS — не перевірено) · rAF 30 Гц в енергозбереженні — [WebKit 215745](https://bugs.webkit.org/show_bug.cgi?id=215745) · SVG-лінза на живому вмісті — `FX-10` (Aave; Кс2 у EquipLens — «≈ Кс1», відкинуто Konst 06.12) · драбина CSS → SVG → WebGL — `kernel/Lens_fx_candidates.md` `FX-9`.
**Анти.** Лінза в спокої · дисперсія по всій лінзі («іскажає іконку», Konst 05.12) · полотно WebGL на кожну поверхню · WebGL у кадрах росту панелі · поріг пониження за інтервалом кадру · `backdrop-filter: url()` у WebKit (мовчки нічого не малює).
**Де подивитися.** Примірка — `EquipLens:lens/shots/DES-1_head/fx_lightdrop.js` (ряд «Вид краплі», вкладка «Острівець»; `?ksall` — увесь ряд Кс0–Кс9 з історією); розбір і заміри — `EquipLens:lens/shots/DES-1_head/review_v3.md` (розділи S60–S65).
**Провенанс.** EquipLens S59 (FX-9, дозвіл Konst на WebGL 04.12) · S60–S61 (Кс3 → Кс8 · Кс9, повнота, обідок) · S62 (Відсвіт, Кс2) · S63 (вибір Konst: Кс9 типовий, Кс8 · Кс1 на вибір, Пк3, Вд1) · S64 (Пд1, `PRO15-1`) · S65 (4 пресети, «рецепт — обов'язково», Konst 07.12).
**Зв'язок.** `A126` (крапля-морф, роса) · `A130` (скло → скло) · `A124` (рух підкладки) · `A67` (відгук на дотик) · `FX-9` · `FX-10` · `kernel/Lens_glass_RECIPES.md`.

---

## A143. Підпис-розчерк, що пишеться пером: хвіст змінної ширини росте з літери ✅ iPhone (Світло УЗ) · каркас із тексту не зібрано 🧪

**Тригер.** Підпис чи розчерк має «написатись» сам: «Про застосунок», візитка, підвал.

**Звірено з рецептами:** `A106` — там крива на кожен відрізок keyframes, тут маска пера; `A66.2` — там об'єм кнопки, тут лише приклад «в темній тонше» — вирок оком, не правило.

### Брати

- **Контури, не `<text>`**: напис — залитий `path`; хвіст — **окрема залита форма** змінної ширини. SVG змінної ширини обведення не має ([пропозиція W3C](https://www.w3.org/Graphics/SVG/WG/wiki/Proposals/Variable_width_stroke) не прийнята; за результатом пошуку 31.12.2026), тож форма стоїть, а відкриває її **маска** товстим штрихом по середній лінії.
- Середня лінія в `<mask maskUnits="userSpaceOnUse">` з `x y width height` = рамка хвоста + половина `stroke-width` з кожного боку (інакше край обріжеться): `pathLength=1`, `stroke:#fff`, `stroke-width` ширший за найтовще місце, `stroke-dasharray:1 2`; анімація `strokeDashoffset` 1 → 0.
- Рух ставить JS (`element.animate`, WAAPI): у CSS підпис стоїть **цілий**, крайні `clip-path` і `strokeDashoffset` живуть лише в кадрах анімації — інакше `cancel()` його знову сховає. Крива — в ключовому кадрі, не в опціях (`A106`).
- Напис відкриває `clip-path:inset()` зліва направо (із запасом −30 % угорі й унизу), хвіст — **на тому ж годиннику**, з відступом.
- Дописано чи вікно закрили посеред письма — зняти маску й `cancel()` анімацій: підпис стоїть цілий. Без JS і при `prefers-reduced-motion` видно готовий. Пише раз на відкриття, **після** того, як вікно стало (кінець його анімації або затримка на її тривалість); закриття скасовує й **відкладений** старт, інакше він спрацює в наступному відкритті.
- **Пастки.** Хвіст, що майже торкається літери, читається як помилка: або продовжує штрих, або стоїть явно окремо (Konst 29.12.2026) · `id` маски один на сторінку · `inset()` — шторка, не перо: на великому кеглі видно (межа — оком на кадрі 40 %), тоді середня лінія й у напису · петля, що проходить поряд із ще ненаписаною гілкою: товстий штрих відкриє її завчасно — діли хвіст на ділянки з власними масками · `clip-path` з відсотками на елементах SVG перевіряти на пристрої · почерк зі шрифту — автора й ліцензію назвати.
- **Перевірка.** Кадри на 0 · 40 · 70 · 100 % в обох темах; закрити на 50 % і **до початку** письма, відкрити знову; ширина 320 px; Android — окремо (не перевірено).

### Приклад, не копіювати

Вигляд Світла УЗ — його власний: почерк La Belle Aurore (OFL), хвіст свій, із останнього штриха петлею під ім'я; нахил −3°; `viewBox` 160 × 37, висота `clamp(44px,14.4vw,56px)`; 1180 мс: напис до 66 % (`cubic-bezier(.45,.1,.35,1)`), хвіст із 60 % (`cubic-bezier(.4,0,.3,1)`); маска 4 одиниці; старт через 760 мс після відкриття; тонкий `stroke` кольором напису поверх заливки — `.45` одиниці `viewBox` у світлій, `.2` у темній. Код лише зразок: `svitlo-uz:site/public/releases/0.1.127/signature.mjs` і `style.css` там само (`.signed`); рішення — `svitlo-uz:docs/EMPTY-1_brief.md` §3-е.

**Іспит рецепту:** 31.12.2026 · Haiku 5.5 і Sol · прийнято 8 з 10 (`reviews/xreview/2026-12-31_іспит-рецепту-a143-без-заміру-іспит-рецепту-суди.md`).

**Провенанс.** Світло УЗ, 29.12.2026: iPhone XS, записи Konst, обидві теми (≈ 60 к/с).

---

## A144. Втоплення замість наведення: кнопка, слово й картка западають під пальцем, миша має своє 🧪 каркас · вигляд ✅ iPhone (Світло УЗ)

**Тригер.** «Прибери ховери, зроби втоплення» · кнопка лишилась підсвіченою після дотику · короткий дотик нічого не показує · слово-посилання ніяк не відповідає пальцю · кнопка меню має лишатись натиснутою, доки меню відкрите.

**Навіщо.** Пальця над екраном браузер не бачить: `:hover` на телефоні вмикається **після** дотику й липне, доки не торкнешся деінде. Тож під пальцем відповідає западина: елемент ніби вдавили (Konst 02.01.2027: «ми ховер прибрали і зробили втоплення замість нього… показувати виділення не просто заливкою, а саме ефектом»). Наведення лишається миші.

**Звірено з рецептами:** `A67` — чому клас, а не `:active`, і сила стиску за розміром (тут — той самий клас для всіх видів) · `A67.2` — кнопка меню: стан «відкрите» тримає ту саму западину · `A67.1` — велика картка, яку **вибирають**: там свій рецепт · `A141` — рядки в списку · `A65` — матеріал западини.

### A144.1 · Що чим відповідає

| елемент | `data-sink` | що робить | чому так |
|---|---|---|---|
| **Кнопка** з тілом | `button` | тіло темнішає в западину, тінь зникає, стиск до .97 | вона піднята, тож під пальцем сідає |
| **Слово**: посилання, «Скасувати», версія | `word` | під словом проступає ямка, ширша за нього на 8 px; **літери стоять** | тіла нема, стискати нічого; стиснуте слово читається як тремтіння |
| **Картка**, що кудись веде | `card` | западає вся, стиск лише .985 | велике від сильного стиску «плескає» (`A67`) |
| **Рядок** списку чи меню | — | `A141` | там ще розріз між рядками й вибір, що веде далі |
| **Картка вибору** «одна з кількох» | — | `A67.1` | там кільце обраного |
| **Перемикач, вкладка, поле** | — | нічого з цього | їхня відповідь — сам стан: повзунок поїхав, фокус став |

Не натискається — не западає: напис, картка-показник, вимкнена кнопка (`data-sink` на ній лишається, механізм її обходить; блідість — стиль продукту). Клавіатура ямки не вмикає: їй відповідає обвід фокуса.

### A144.2 · Каркас

```html
<style>
/* ── механізм: копіюється як є ── */
:where([data-sink]){position:relative;isolation:isolate}
[data-sink]{--native-press:1;-webkit-tap-highlight-color:transparent;touch-action:manipulation;transition:scale .22s ease,box-shadow .22s ease}
/* западина — окремий шар під текстом: градієнт сам не тане, тане його opacity */
[data-sink]::before{content:"";position:absolute;z-index:-1;inset:0;border-radius:inherit;background:var(--snk-pit);box-shadow:var(--snk-shade);opacity:0;pointer-events:none;transition:opacity .22s ease}
[data-sink=word]::before{inset:3px -8px;border-radius:12px}
/* миша: обидві умови, бо деякі Samsung звуть мишею й палець; :where — щоб наведення не переважило натиску нижче */
@media(hover:hover) and (pointer:fine){[data-sink]:where(:not(:disabled,[aria-disabled=true]):hover)::before{opacity:.4}}
/* палець; меню відкрите — тримається так само */
[data-sink]:is(.is-pressed,[aria-expanded=true])::before{opacity:1;transition-duration:.06s}
[data-sink=button]:is(.is-pressed,[aria-expanded=true]){scale:.97;box-shadow:none;transition-duration:.06s}
[data-sink=card]:is(.is-pressed,[aria-expanded=true]){scale:.985;box-shadow:none;transition-duration:.06s}
/* те, що гортають: палець, який лише почав вести, нічого не засвічує */
[data-sink-scroll] [data-sink].is-pressed,[data-sink-scroll] [data-sink].is-pressed::before{transition-delay:.05s}
[data-sink]:focus-visible{outline:2px solid var(--snk-accent);outline-offset:2px}
@media(prefers-reduced-motion:reduce){[data-sink],[data-sink]::before{transition:none!important}[data-sink][data-sink]{scale:none}}
@media(forced-colors:active){[data-sink]:is(.is-pressed,[aria-expanded=true]){outline:2px solid Highlight;outline-offset:2px}}

/* ── матеріал: числа продукту, кожна тема свої ── */
:root{color-scheme:light dark;--snk-accent:#41740c;
 --snk-pit:linear-gradient(180deg,#cfdcbd,#e0e9d1);--snk-shade:inset 0 2px 4px #2a443038,inset 0 -1px #ffffffb0}
@media(prefers-color-scheme:dark){:root{--snk-accent:#c9ea78;
 --snk-pit:linear-gradient(180deg,#1b2b27,#2a3f37);--snk-shade:inset 0 2px 5px #020809b8,inset 0 -1px #e6ffe31a}}

/* ── вигляд у спокої: лише приклад, у продукті — свій ── */
:root{--ex-ink:#1b231d;--ex-sub:#4d5c51;--ex-body:linear-gradient(180deg,#fdfef9,#eaf1e0);--ex-lift:inset 0 1px #fff,0 1px 2px #2a443033,0 3px 9px #2a443024}
@media(prefers-color-scheme:dark){:root{--ex-ink:#eef5ea;--ex-sub:#a9bcae;--ex-body:linear-gradient(180deg,#3d5548,#31483d);--ex-lift:inset 0 1px #e6ffe333,0 1px 2px #02080980,0 4px 10px #02080959}}
.ex-button,.ex-word,.ex-card{margin:0;border:0;color:var(--ex-ink);font:650 17px/1.25 system-ui,sans-serif;text-align:start;text-decoration:none;cursor:pointer}
.ex-button{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 20px;border-radius:16px;background:var(--ex-body);box-shadow:var(--ex-lift)}
.ex-word{display:inline-flex;align-items:center;min-height:44px;padding:0;background:none}
.ex-card{display:block;box-sizing:border-box;width:100%;padding:16px 18px;border-radius:22px;background:var(--ex-body);box-shadow:var(--ex-lift)}
.ex-card small{display:block;margin-top:4px;color:var(--ex-sub);font-size:14px;font-weight:500}
</style>

<button type="button" class="ex-button" data-sink="button">Зберегти</button>
<button type="button" class="ex-word" data-sink="word">Скасувати</button>
<button type="button" class="ex-card" data-sink="card">Мій будинок<small>Зоряна, 12</small></button>

<script>
// один на сторінку; слухає документ, тож перемальовані кнопки підключати не треба
{let el=null,id=0,x=0,y=0,from=0,timer=0;
const off=()=>{clearTimeout(timer);el?.classList.remove('is-pressed');el=null},mine=f=>e=>{if(el&&e.pointerId===id)f(e)};
document.addEventListener('pointerdown',e=>{if(e.button||!e.isPrimary)return;off();
 const n=e.target.closest?.('[data-sink]');if(!n||n.matches(':disabled,[aria-disabled=true]'))return;
 el=n;id=e.pointerId;x=e.clientX;y=e.clientY;from=performance.now();n.classList.add('is-pressed')},{capture:true,passive:true});
document.addEventListener('pointermove',mine(e=>{if(Math.hypot(e.clientX-x,e.clientY-y)>10)off()}),{capture:true,passive:true});
// миттєвий дотик теж видно: западина стоїть не менш як 78 мс, у списку, що гортається, — 130
addEventListener('pointerup',mine(()=>{const left=(el.closest('[data-sink-scroll]')?130:78)-(performance.now()-from);left>0?timer=setTimeout(off,left):off()}),true);
addEventListener('pointercancel',mine(off),true);addEventListener('blur',off);}
</script>
```

### A144.3 · Порт у продукт — покроково

1. **Випиши, що є:** усі `:hover` і `:active` у стилях. `node tools/claude-code/native_check.mjs <сторінка> --only hover,press` покаже наведення, що липне на телефоні, і кнопки без відгуку.
2. **Механізм — як є, матеріал — твій.** `--snk-pit` і `--snk-shade` бери з западини, яка в продукті вже є (`A65`); нема — наведені числа як початок. Темна тема — не копія світлої: там ямка тримається тоном і тінню згори. Стилі `.ex-…` не переноси. **Контраст тексту міряй на ямці, а не на тлі сторінки** (≥ 4,5:1): акцентне слово, що ледь проходить на світлому тлі, на темнішій ямці вже не проходить (сліпа збірка: 4,4). Слово без тіла має чимось показати, що воно натискне, — кольором акценту чи вагою. Тема перемикається в застосунку — темні числа під свій перемикач, не під `prefers-color-scheme`.
3. **Постав `data-sink`** за таблицею `A144.1`. Старе `:hover` і `:active` цих елементів прибери: два відгуки разом дають подвійний рух.
4. **`::before` уже зайнятий** (значок, розріз) — значок перенеси в `span` чи `::after`. Елемент із `position:fixed` або `absolute` лишається таким: механізм його не перебиває.
5. **У продукті вже є свій клас натиску** (`A67`) — скрипта не бери, а `.is-pressed` у стилі заміни своїм. Є рядки `A141` — їхній скрипт лишається, `data-sink` на рядок не став.
6. **Гортається** — `data-sink-scroll` на контейнер, що гортається (чи на `main`, коли гортається вся сторінка з картками, хоч би лише набік чи з великим шрифтом). Пауза 50 мс рятує від спалаху тих, хто одразу повів; затримав палець і тоді повів — ямка з'явиться й розтане, це правильно. Контейнер обрізає тіні: дай йому внутрішнє поле.
7. **Кнопка меню** — лише `aria-expanded="true"`, доки відкрито: западина тримається сама. Коли меню закривати (дотик поза ним, `Escape`), вирішує продукт.
8. **Пакет `NATIVE-1`** дає запасний відгук `opacity:.6`; на `[data-sink]` він вимкнений змінною `--native-press:1`.

### A144.4 · Складності, що коштували раундів

- **Наведення сильніше за натиск:** `:not(…):hover` додає ваги селектору, і під мишею натиснуте лишалось на 40 % (знайшла сліпа збірка 02.01.2027). Умову ховає `:where()`.
- **`@media(hover:hover)` самого замало:** деякі Samsung кажуть так і про палець ([ctrl.blog](https://www.ctrl.blog/entry/css-media-hover-samsung/), 02.01.2027). Потрібно ще `and (pointer:fine)`.
- **`:active` на iPhone** на миттєвому дотику може не показатись, а посеред гортання лишається ([WebKit 221366](https://bugs.webkit.org/show_bug.cgi?id=221366), 02.01.2027) — тому клас і поріг 10 px.
- **Ямка на самому `background`** спалахує й гасне ривком: градієнт не вміє переходу. Звідси шар із `opacity`.
- **Ямка ховається під тлом картки**, коли нема `isolation:isolate`: шар `z-index:-1` падає нижче за предка.
- **Слово біля краю екрана:** ямка ширша на 8 px з боків — лиши поле ≥ 8 px.
- **Кант навколо ямки** не потрібен: глибину дають тон і тінь згори.

**Брати:** механізм і скрипт цілком; таблицю «що чим відповідає»; часи — проступає 0,06 с, тане 0,22 с, миттєвий дотик стоїть не менш як 78 мс. Межі платформи: `scale` окремою властивістю — Safari 14.1+.

**Приклад, не копіювати:** зелені кольори ямки й `.ex-…` — вигляд Світла УЗ; у продукту своя западина, в кожній темі свої числа.

**Перевірка.** `python3 tools/claude-code/cookbook_build.py run A144` (тест — `kernel/cookbook/build/A144.mjs`). На телефоні: миттєвий дотик по кожному виду — видно; палець поклав і повів гортати — відпустило; після дотику нічого не лишилось підсвіченим; обидві теми.

**Анти:** `:hover` поза умовою миші · сама лише прозорість на кнопці з тілом · стиск слова · западина на тому, що не натискається · `transition:all`.

**Готовий код:** каркас вище (`A144.2`). Жива реалізація — `svitlo-uz:site/public/releases/0.1.133/style.css` (`--text-sunk`, `.author-link`, `.brand-door`), код лише зразок: там свій скрипт і класи.

**Провенанс.** Світло УЗ 0.1.103–0.1.133, iPhone XS: западина слова й рядка. Каркас із `data-sink` на телефоні ще не був.

**Іспит рецепту:** 02.01.2027 · Sonnet 5.6, дві сліпі збірки (порожня тека, лише цей текст) · прийнято 10 з 15: перша знайшла, що наведення перебиває натиск під мишею, і слабкий контраст на ямці; друга — усі 20 перевірок ✓. Не заміряно: каркас на самому iPhone.
