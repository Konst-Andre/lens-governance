/* живе доки: продукти Lens мають сезонні іконки (QRL-27). Дім — lens-governance:tools/claude-code/; вантажать: pwa_icon.py (кадр PNG
   через Chromium) і Lab-конструктор продукту (важелі наживо) — один рушій, прев'ю ≡ файлу за будовою (Konst 19.12.2026, 💡 «конструктор
   іконки — сам наряджаю, як оформлення», прийнято з підсиленням).
   Рушій сезонних прикрас іконки — БІБЛІОТЕКА АСЕТІВ (v3, Konst 19.12: «чим більше асетів, тим краще — як Lego»): кожна прикраса рахується
   від геометрії лупи deco (cx · cy · r · deg · w), не малюється на око. Координати кадру 0..100; mask — стиснуто до центру множником k.
   LensSeason.render({deco, glyphHalf, layers, seed, colors, k}) → {under, glass, top}: SVG-рядки під лупою · у склі під гліфом · над усім.
   Шари й важелі (усе — значення, не код; нема — типове):
     hat      {at, size, lean, h, style: santa|beanie|elf|knit-stripe (v5.2; типово santa), col: [3 hex — свій колір тіла]}
     snowcap  {style: icicles|crust|fern, from, to, dens: 0..2 (густота свого виду: бурульки · крупинки кірки · гілки папороті; icicles — стара назва для бурульок)}   — іній
     garland  {mode: rim|wrap|weave|ring, kit: own|village|ice, kit2, mix 0..1 (частка kit2), n (усього ламп), lamp, turns, rturns, span, sag (% запасу дроту), arc, at, wire: smooth|twist}
     tree     {sheen: 0..1 (v5.2: світлий край угорі ярусів branch*; типово нема), form: branch|branch-fluffy|branch-frost (orn: hang + ornTiers: 3 — 6 кульок рефа Konst, balls: ref|kit|auto — v5.1; «Замах» v5 відкинуто Konst 20.12, ядро cb8eea3) (v4 — жива крона з кривих, QR — натяк)|qr|qr-slim|qr-wide (QR-фактура, візерунок від seed шару)|fir|fir4|spruce|pine, cell: square|soft|dot, eye: heart|top|none, star, deco: balls|swag|none, snow; branch*: orn: tips|hang (кульки на краях ярусів · на нитках з кінчиків лап), trunk: wood, sym (рівні яруси), qr: center|none} — замість гліфа (render → .tree)
     drift    {style: waves|soft|hill, y, amp}                                          — замет
     snow     {n, flakes, big, size}                                                    — дрібний сніг · кристали · великі
     globe    {n, flakes, shine}                                                        — снігова куля в склі
     stars    {n, moon, halo}  — зимова ніч; шапка на місці місяця → місяць сам стає під неї, праворуч від лупи (v18, Konst 21.12.2026: «місяць справа, і там шапка»)
     sheen    {a: 0..1, col, x: 0..1}  — відблиск скла: світла пляма згори поверх БУДЬ-ЯКОГО фону, найнижче (v17.1, Konst 20.12: «ніч без відблиску — повернути»);
              x — центр плями: .25 типово (≡ фон сайту), .5 — світло рівно згори, як Icon Composer Apple (WWDC25 220 «vertical light angle from above», 20.12.2026)
   Результат має info.lamps — [{layer, mode, n (стало ламп), want (просили), max (вміщається)}] на кожну гірлянду: щит показує лише досяжні числа (v17.1).
   Детермінізм: випадкове — лише з seed, СВІЙ ПОТІК НА ШАР (seed × kind × номер шару; Sol v2 №6 — новий шар не зсуває сніг);
   mulberry32 з Math.imul — однаково в усіх рушіях JS (github.com/bryc/code «PRNGs.md», 19.12.2026); числа — 2 знаки.
   Сніжинка-кристал — 6 променів через 60° з міткою в центрі, мало товстих штрихів (практика: Lucide «snowflake», Aspose «How to draw a
   snowflake in SVG», 19.12.2026). Лампи — набори «Оформлення» сайту QR Lens (`QR-Lens:tools/QR_Lens_template_v2.html` KIT_SYMBOLS):
   «Село» — лампа · дзвіночок · зірка (Fluent UI Emoji Flat, MIT), «Крижана грань» — куля · сніжинка · зірка (Twemoji, CC-BY 4.0);
   «Своє» — 4 форми, як на сайті. */
(function (root) {
  'use strict';
  var COL = {
    hatStyles: {   // v5.2: палітри стилів шапки — спокійніші за лампи (зірка > лампи > прикраси); santa бере col.hat
      beanie: { body: ['#A9B8EC', '#7C8DCB', '#54639B'], cuff: ['#F3F6FF', '#D3DCF4', '#A3B1D6'], pom: ['#FFFFFF', '#EDF7F6', '#B2D2D7'] },
      elf: { body: ['#B4E2BA', '#78BF8E', '#4C8E6A'], cuff: ['#FFFFFF', '#EDF7F6', '#B2D2D7'], pom: ['#FFFFFF', '#EDF7F6', '#B2D2D7'], bell: '#E9C86E' },
      'knit-stripe': { body: ['#FFF8EC', '#F1E3CB', '#D2BE98'], stripe: '#D9788A', cuff: ['#FFFFFF', '#EDF7F6', '#B2D2D7'], pom: ['#FFFFFF', '#EDF7F6', '#B2D2D7'] } },
    hat: ['#E27B8E', '#C2445E', '#952B47'], fur: ['#FFFFFF', '#EDF7F6', '#B2D2D7'], snow: ['#FFFFFF', '#E5F5F7', '#A7CCD5'],
    drift: [['#C9E3EC', '#9CC6D6'], ['#E3F2F7', '#B4D5E1'], ['#FBFEFF', '#A9C9D4']], ice: ['#FFFFFF', '#CFEFF6', '#8FC6D6'],
    wire: '#1E4A40', socket: '#8FA3A1', star: '#F6E3A6', ring: ['#D6F7EE', '#9BE6D2', '#4DBFA6'], dot: '#F7FFFD', moon: ['#FFF6D8', '#F6E3A6', '#D9B865'], flake: '#FFFFFF'
  };
  var KITS = {   // форми й кольори наборів ламп; форма — цикл довжини форм, колір — цикл 4 зі зсувом (пара не повторюється поруч)
    own: { forms: ['drop', 'ball', 'crystal', 'icicle'], col: ['#FF8A7A', '#FFCF80', '#8FF0DC', '#9FD4FF'] },
    village: { forms: ['ss-bulb', 'ss-bell', 'ss-star'], col: ['#E0566C', '#F0BE4E', '#93CDF0', '#F8EED6'] },
    ice: { forms: ['ball', 'ss-flake', 'ss-tstar'], col: ['#7FC4F0', '#B9E3FA', '#5FA8E0', '#EFDCAD'], fixed: { 'ss-flake': '#FFFFFF' } }   // сніжинка — біла завжди (Konst v3: «фіолетова — має бути біла»); кулі — насичені блакитні, не «сніжки»
  };
  var SYMBOLS = '<symbol id="ss-bulb" viewBox="0 0 32 32"><g transform="rotate(180 16 16)"><path d="M17.6512 22.27H13.7612C12.9712 22.27 12.3212 22.91 12.3312 23.7V27.59C12.3312 28.38 12.9712 29.02 13.7612 29.02H14.0093C14.3418 29.6109 14.9749 30.01 15.7012 30.01C16.4275 30.01 17.0605 29.6109 17.393 29.02H17.6512C18.4412 29.02 19.0812 28.38 19.0812 27.59V23.7C19.0812 22.91 18.4412 22.27 17.6512 22.27Z" fill="__SOCKET__"/> <path d="M18.1611 23.13C18.4011 23.13 18.5911 22.95 18.6111 22.72C18.6811 21.86 19.0511 19.77 21.0711 17.53C22.9611 16.04 24.2111 13.78 24.3611 11.22C24.3811 10.98 24.3911 10.82 24.3911 10.72V10.71V10.7C24.3911 10.65 24.3911 10.62 24.3911 10.62C24.3311 5.84 20.4611 2 15.6911 2C10.9211 2 7.05111 5.84 7.00111 10.6C7.00111 10.6 6.99111 10.84 7.03111 11.24C7.19111 13.78 8.43111 16.03 10.3211 17.52C12.3411 19.77 12.7411 21.86 12.8111 22.72C12.8311 22.95 13.0211 23.13 13.2611 23.13H18.1611Z" fill="currentColor"/> <path d="M15.7011 10.7C17.3211 10.7 18.6411 12.01 18.6611 13.63V13.71C18.6611 13.74 18.6611 13.78 18.6511 13.84C18.6011 14.68 18.1911 15.47 17.5311 15.99L17.4611 16.04L17.4011 16.1C16.3011 17.32 16.0711 20.42 16.0311 22.12H15.3811C15.3311 20.42 15.0911 17.32 13.9911 16.1L13.9311 16.04L13.8611 15.99C13.2011 15.47 12.7911 14.69 12.7411 13.82C12.7411 13.78 12.7311 13.75 12.7311 13.73V13.64C12.7611 12.02 14.0911 10.7 15.7011 10.7ZM15.7011 9.69995C13.5311 9.69995 11.7611 11.45 11.7411 13.62C11.7411 13.62 11.7411 13.73 11.7511 13.91C11.8211 15.07 12.3911 16.09 13.2511 16.77C14.4511 18.11 14.3911 23.13 14.3911 23.13H17.0311C17.0311 23.13 16.9511 18.11 18.1611 16.78C19.0211 16.1 19.5911 15.07 19.6611 13.9C19.6711 13.79 19.6711 13.72 19.6711 13.67C19.6711 13.65 19.6711 13.63 19.6711 13.63C19.6411 11.45 17.8811 9.69995 15.7011 9.69995Z" fill="currentColor"/> <path d="M19.1674 25.0525C19.4394 25.0049 19.6213 24.7458 19.5737 24.4738C19.526 24.2018 19.2669 24.0199 18.9949 24.0675L12.2549 25.2475C11.9829 25.2951 11.801 25.5542 11.8486 25.8262C11.8963 26.0983 12.1554 26.2801 12.4274 26.2325L19.1674 25.0525ZM19.1178 27.2025C19.3897 27.1546 19.5714 26.8954 19.5236 26.6234C19.4757 26.3514 19.2165 26.1698 18.9445 26.2176L12.2945 27.3876C12.0225 27.4355 11.8408 27.6947 11.8887 27.9667C11.9365 28.2386 12.1958 28.4203 12.4678 28.3725L19.1178 27.2025Z" fill="__SOCKET__"/> <path d="M13.7912 5.43997C12.6812 7.35997 13.2412 9.75997 15.0412 10.79C16.8412 11.82 19.1912 11.11 20.3012 9.18997C21.4112 7.26997 20.8512 4.86997 19.0512 3.83997C17.2512 2.80997 14.9012 3.51997 13.7912 5.43997Z" fill="#fff" fill-opacity=".6"/></g></symbol><symbol id="ss-bell" viewBox="0 0 32 32"><path d="M12.5 27.5C12.9484 28.9419 14.3375 30 16 30C17.6625 30 19.0516 28.9419 19.5 27.5H12.5Z" fill="__SOCKET__"/> <path d="M16 6.55C15.31 6.55 14.75 5.99 14.75 5.3V3.25C14.75 2.56 15.31 2 16 2C16.69 2 17.25 2.56 17.25 3.25V5.3C17.25 5.99 16.69 6.55 16 6.55Z" fill="__SOCKET__"/> <path d="M27.6 22.8428C26.64 22.0702 26.06 20.9164 25.82 19.6923L24.09 10.7926C23.32 6.8495 19.94 4.01003 16 4C12.06 4.01003 8.68 6.8495 7.91 10.7926L6.18 19.6923C5.94 20.9164 5.36 22.0702 4.4 22.8428C3.55 23.5351 3 24.5886 3 25.7926V27.0268C3 27.5686 3.43 28 3.95 28H16H28.05C28.58 28 29 27.5686 29 27.0268V25.7926C29 24.5886 28.45 23.5351 27.6 22.8428Z" fill="currentColor"/></symbol><symbol id="ss-star" viewBox="0 0 32 32"><path d="M18.6992 4.62713L20.9469 8.93616C21.288 9.57602 21.9102 10.0259 22.6326 10.1259L27.3788 10.7758C29.9175 11.1257 30.9008 14.255 29.0244 15.9946L25.7733 18.9939C25.2114 19.5138 24.9505 20.2836 25.091 21.0334L25.8837 25.4324C26.3252 27.8819 23.7765 29.7915 21.5389 28.6717L17.0034 26.4222C16.3713 26.1123 15.6287 26.1123 14.9966 26.4222L10.4611 28.6717C8.22347 29.7815 5.67477 27.8819 6.11628 25.4324L6.90898 21.0334C7.04946 20.2836 6.78857 19.5138 6.22665 18.9939L2.97556 15.9946C1.09916 14.265 2.08251 11.1257 4.62118 10.7758L9.36737 10.1259C10.0898 10.0259 10.722 9.58601 11.0531 8.93616L13.3008 4.62713C14.4447 2.45762 17.5653 2.45762 18.6992 4.62713Z" fill="currentColor"/></symbol><symbol id="ss-flake" viewBox="0 0 36 36"><path fill="currentColor" d="M19 27.586V8.415l4.828-4.829s.707-.707 0-1.415c-.707-.707-1.414 0-1.414 0L19 5.586V1s0-1-1-1-1 1-1 1v4.586l-3.414-3.415s-.707-.707-1.414 0c-.707.708 0 1.415 0 1.415L17 8.415v19.171l-4.828 4.828s-.707.707 0 1.414 1.414 0 1.414 0L17 30.414V35s0 1 1 1 1-1 1-1v-4.586l3.414 3.414s.707.707 1.414 0 0-1.414 0-1.414L19 27.586z"/><path fill="currentColor" d="M34.622 20.866c-.259-.966-1.225-.707-1.225-.707l-6.595 1.767-16.603-9.586-1.767-6.595s-.259-.966-1.225-.707C6.24 5.297 6.5 6.263 6.5 6.263l1.25 4.664-3.972-2.294s-.866-.5-1.366.366c-.5.866.366 1.366.366 1.366l3.971 2.293-4.664 1.249s-.967.259-.707 1.225c.259.967 1.225.708 1.225.708l6.596-1.767 16.603 9.586 1.767 6.596s.259.966 1.225.707c.966-.26.707-1.225.707-1.225l-1.25-4.664 3.972 2.293s.867.5 1.367-.365c.5-.867-.367-1.367-.367-1.367l-3.971-2.293 4.663-1.249c0-.001.966-.26.707-1.226z"/><path fill="currentColor" d="M33.915 13.907l-4.664-1.25 3.972-2.293s.867-.501.367-1.367c-.501-.867-1.367-.366-1.367-.366l-3.971 2.292 1.249-4.663s.259-.966-.707-1.225c-.966-.259-1.225.707-1.225.707l-1.767 6.595-16.604 9.589-6.594-1.768s-.966-.259-1.225.707c-.26.967.707 1.225.707 1.225l4.663 1.249-3.971 2.293s-.865.501-.365 1.367c.5.865 1.365.365 1.365.365l3.972-2.293-1.25 4.663s-.259.967.707 1.225c.967.26 1.226-.706 1.226-.706l1.768-6.597 16.604-9.585 6.595 1.768s.966.259 1.225-.707c.255-.967-.71-1.225-.71-1.225z"/></symbol><symbol id="ss-tstar" viewBox="0 0 36 36"><path fill="currentColor" d="M27.287 34.627c-.404 0-.806-.124-1.152-.371L18 28.422l-8.135 5.834c-.693.496-1.623.496-2.312-.008-.689-.499-.979-1.385-.721-2.194l3.034-9.792-8.062-5.681c-.685-.505-.97-1.393-.708-2.203.264-.808 1.016-1.357 1.866-1.363L12.947 13l3.179-9.549c.268-.809 1.023-1.353 1.874-1.353.851 0 1.606.545 1.875 1.353L23 13l10.036.015c.853.006 1.606.556 1.867 1.363.263.81-.022 1.698-.708 2.203l-8.062 5.681 3.034 9.792c.26.809-.033 1.695-.72 2.194-.347.254-.753.379-1.16.379z"/></symbol>';
  /* кут у [0, 360): верх лупи = 270 (SVG, −90°). Було (at + 450) % 360 — зсув на 90°: шапка нагорі не ховала зірку, зліва — ховала (Sol 20.12, CC-26) */
  var n360 = function (a) { return ((a % 360) + 360) % 360; };
  var KINDS = ['hat', 'snowcap', 'garland', 'drift', 'snow', 'globe', 'stars', 'tree', 'sheen'];
  var LENS = { hat: 1, snowcap: 1, garland: 1, globe: 1, tree: 1 };   // шари, що рахуються від лупи — без deco не малюються

  function n(x) { return Math.round(x * 100) / 100; }
  function pt(p) { return n(p[0]) + ' ' + n(p[1]); }
  function rng(seed) { var a = seed >>> 0; return function () { a = (a + 0x6D2B79F5) >>> 0; var t = a; t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function hash(seed, s, i) { var h = (seed ^ 0x9E3779B9) >>> 0, j; s = s + ':' + i;
    for (j = 0; j < s.length; j++) { h = Math.imul(h ^ s.charCodeAt(j), 0x5BD1E995); h ^= h >>> 13; } return h >>> 0; }
  function mix(h, w, t) { var a = [1, 3, 5].map(function (i) { return parseInt(h.substr(i, 2), 16); }), b = [1, 3, 5].map(function (i) { return parseInt(w.substr(i, 2), 16); });
    return '#' + a.map(function (v, i) { return ('0' + Math.round(v + (b[i] - v) * t).toString(16)).slice(-2); }).join(''); }
  function lin(id, c, x2, y2) { return '<linearGradient id="' + id + '" x1="0" y1="0" x2="' + (x2 || '.35') + '" y2="' + (y2 || '1') + '">' +
    c.map(function (s, i) { return '<stop offset="' + n(i / (c.length - 1)) + '" stop-color="' + s + '"/>'; }).join('') + '</linearGradient>'; }
  function path(ps) { return 'M' + ps.map(pt).join('L'); }

  function render(o) {
    var col = {}, k; for (k in COL) col[k] = COL[k]; for (k in (o.colors || {})) col[k] = o.colors[k];
    var d = o.deco || { cx: 50, cy: 50, r: 30, deg: 45, w: 10 }, cx = d.cx, cy = d.cy, r = d.r, kk = o.k || 1, seed = o.seed == null ? 7 : o.seed;
    var vb = n(50 - 50 / kk) + ' ' + n(50 - 50 / kk) + ' ' + n(100 / kk) + ' ' + n(100 / kk), gl = o.glyphHalf || 19.5;
    function P(a, rad) { return [cx + rad * Math.cos(a * Math.PI / 180), cy + rad * Math.sin(a * Math.PI / 180)]; }
    var adeg = d.deg == null ? 45 : d.deg, ah = adeg * Math.PI / 180, ux = Math.cos(ah), uy = Math.sin(ah), hw = (d.w || 10) / 2;
    function H(s, off) { return [cx + s * ux - uy * off, cy + s * uy + ux * off]; }   // точка на ручці: s — від центру лупи вздовж осі, off — поперек
    function onHandle(x, y, pad) { var s = (x - cx) * ux + (y - cy) * uy, off = -(x - cx) * uy + (y - cy) * ux; return s > r - 2 && Math.abs(off) < hw + pad; }
    var lampGrad = {}, gid = 0, under = [], glass = [], top = [], tree = [], extra = '', info = { lamps: [] }, back = [];
    function grad(c) { if (!lampGrad[c]) { lampGrad[c] = 'sl' + (gid++);
      extra += '<radialGradient id="' + lampGrad[c] + '" cx=".35" cy=".3" r=".75"><stop stop-color="#FFFFFF"/><stop offset=".35" stop-color="' + c +
        '"/><stop offset="1" stop-color="' + mix(c, '#000000', 0.35) + '"/></radialGradient>'; } return lampGrad[c]; }

    // ── лампа: патрон у точці (x, y), тіло висить донизу (гравітація); i — номер, spec — {kit, kit2, mix}
    function lamp(x, y, i, m, spec) {   // spec.second[i] — лампа з другого набору; spec.cnt — свій лічильник форм на набір (Sol v5 №6)
      var kn = spec.second[i] ? spec.kit2 : spec.kit, kt = KITS[kn] || KITS.own, ii = spec.cnt[kn] = (spec.cnt[kn] || 0) + 1, j0 = ii - 1;
      var f = kt.forms[j0 % kt.forms.length], c = (kt.fixed && kt.fixed[f]) || kt.col[(j0 + Math.floor(j0 / kt.forms.length)) % 4], g = grad(c);
      var s = '<circle cx="' + n(x) + '" cy="' + n(y + 3 * m) + '" r="' + n(4 * m) + '" fill="' + c + '" opacity=".26" filter="url(#sglow)"/>';
      if (f.indexOf('ss-') === 0) { var w = 6.2 * m;   // символ набору: висить від верху рамки
        return s + '<use href="#' + f + '" xlink:href="#' + f + '" x="' + n(x - w / 2) + '" y="' + n(y - 0.2 * m) + '" width="' + n(w) + '" height="' + n(w) + '" style="color:' + c + '"/>'; }
      s += '<rect x="' + n(x - 0.9 * m) + '" y="' + n(y - 0.3) + '" width="' + n(1.8 * m) + '" height="' + n(1.5 * m) + '" rx=".4" fill="' + col.socket + '"/>';
      var t = y + 1.1 * m, X = function (v) { return n(x + v * m); }, Y = function (v) { return n(t + v * m); }, fl = ' fill="url(#' + g + ')"';
      if (f === 'ball') s += '<circle cx="' + n(x) + '" cy="' + Y(2.4) + '" r="' + n(2.4 * m) + '"' + fl + ' stroke="' + mix(c, '#000000', 0.45) + '" stroke-width="' + n(0.35 * m) + '"/>' +   // скло: темний край + блік-дуга
        '<path d="M' + X(-1.5) + ' ' + Y(1.6) + 'A' + n(1.6 * m) + ' ' + n(1.6 * m) + ' 0 0 1 ' + X(-0.2) + ' ' + Y(0.6) + '" stroke="#fff" stroke-width="' + n(0.45 * m) + '" stroke-linecap="round" fill="none" opacity=".9"/>';
      else if (f === 'crystal') s += '<path d="M' + X(0) + ' ' + Y(0) + 'L' + X(2.3) + ' ' + Y(2) + 'L' + X(0) + ' ' + Y(6) + 'L' + X(-2.3) + ' ' + Y(2) + 'Z"' + fl + '/>' +
        '<path d="M' + X(-2.3) + ' ' + Y(2) + 'H' + X(2.3) + 'M' + X(0) + ' ' + Y(0) + 'L' + X(-0.8) + ' ' + Y(2) + 'L' + X(0) + ' ' + Y(6) + '" stroke="#fff" stroke-opacity=".55" stroke-width=".3" fill="none"/>';
      else if (f === 'icicle') s += '<path d="M' + X(-1.4) + ' ' + Y(0) + 'H' + X(1.4) + 'Q' + X(1.2) + ' ' + Y(3.4) + ' ' + X(0) + ' ' + Y(7.2) + 'Q' + X(-1.2) + ' ' + Y(3.4) + ' ' + X(-1.4) + ' ' + Y(0) + 'Z"' + fl + '/>';
      else s += '<path d="M' + X(-1.1) + ' ' + Y(0) + 'C' + X(-2.7) + ' ' + Y(1.6) + ' ' + X(-2.5) + ' ' + Y(4.3) + ' ' + X(0) + ' ' + Y(6) + 'C' + X(2.5) + ' ' + Y(4.3) + ' ' + X(2.7) + ' ' + Y(1.6) + ' ' + X(1.1) + ' ' + Y(0) + 'Z"' + fl + '/>';
      return s + '<ellipse cx="' + n(x - 0.6 * m) + '" cy="' + n(t + 1.6 * m) + '" rx="' + n(0.45 * m) + '" ry="' + n(0.75 * m) + '" fill="#fff" opacity=".8"/>';
    }
    // ── дріт: перед/зад — окремими шарами (зад — під лупою, перед — над); seg — [{p, f}]
    function split(seg) { var front = [], back = [], cur = null;
      seg.forEach(function (q, ii) { if (!cur || cur.f !== q.f) { if (cur) cur.pts.push(q.p); cur = { f: q.f, pts: ii ? [seg[ii - 1].p, q.p] : [q.p] }; (q.f ? front : back).push(cur); } else cur.pts.push(q.p); });
      return { front: front, back: back }; }
    var twist = false;   // вид дроту шару гірлянди: smooth — одна нитка · twist — кручений, як «Оформлення» (світла нитка рисками поверх; Konst v7)
    function wire(dp, op) { return '<path d="' + dp + '" fill="none" stroke="' + col.wire + '" stroke-width="' + (twist ? 1.5 : 1.35) + '" stroke-linecap="round" stroke-linejoin="round" opacity="' + (op || 1) + '"/>' +
      (twist ? '<path d="' + dp + '" fill="none" stroke="' + mix(col.wire, '#FFFFFF', 0.26) + '" stroke-width=".75" stroke-dasharray="1.5 1.3" stroke-linecap="round" opacity="' + (op || 1) + '"/>' : ''); }
    function wireTop(ps, free) { var dp = path(ps); return '<path d="' + dp + '" fill="none" stroke="#000" stroke-opacity=".28" stroke-width="1.6" filter="url(#sblur)" transform="translate(0 1.1)"/>' +
      wire(dp) +   // світлу підкладку вільного дроту (Sol v6 №6) знято: Konst v7 — «поряд ще товстий провод, нафіга»
      '<path d="' + dp + '" fill="none" stroke="#fff" stroke-opacity=".33" stroke-width=".3" transform="translate(-.2 -.25)"/>'; }
    function clamp(A) { var an = Math.atan2(A[1] - cy, A[0] - cx) * 180 / Math.PI;   // хомутик охоплює обідок поперек
      return '<g transform="rotate(' + n(an) + ' ' + n(A[0]) + ' ' + n(A[1]) + ')"><ellipse cx="' + n(A[0]) + '" cy="' + n(A[1] + 0.5) + '" rx="2.6" ry="1.3" fill="#000" opacity=".3" filter="url(#sblur)"/>' +
        '<ellipse cx="' + n(A[0]) + '" cy="' + n(A[1]) + '" rx="2.4" ry="1.1" fill="none" stroke="' + col.wire + '" stroke-width="1"/><ellipse cx="' + n(A[0] - 0.4) + '" cy="' + n(A[1] - 0.3) +
        '" rx="1.6" ry=".5" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width=".3"/></g>'; }
    function flake(x, y, R, rot, op) {   // кристал: 6 променів через 60°, на кожному — дві гілочки; товщина від розміру, мітка в центрі
      var sw = n(Math.max(0.6, R * (R >= 5 ? 0.24 : 0.19))), s = '', a;   // штрих ≈ 1 px на 60 px для великих (Sol v5 №7)
      for (a = 0; a < 6; a++) { var an = (rot + a * 60) * Math.PI / 180, ex = x + R * Math.cos(an), ey = y + R * Math.sin(an), bx = x + 0.55 * R * Math.cos(an), by = y + 0.55 * R * Math.sin(an);
        s += 'M' + n(x) + ' ' + n(y) + 'L' + n(ex) + ' ' + n(ey);
        [-1, 1].forEach(function (sg) { var b2 = an + sg * Math.PI / 3; s += 'M' + n(bx) + ' ' + n(by) + 'L' + n(bx + 0.32 * R * Math.cos(b2)) + ' ' + n(by + 0.32 * R * Math.sin(b2)); }); }
      return '<path d="' + s + '" stroke="#0A2830" stroke-opacity=".25" stroke-width="' + n(sw * 1.9) + '" stroke-linecap="round" fill="none" transform="translate(0 .5)"/>' +
        '<path d="' + s + '" stroke="' + col.flake + '" stroke-width="' + sw + '" stroke-linecap="round" fill="none" opacity="' + (op || 0.95) + '"/>' +
        '<circle cx="' + n(x) + '" cy="' + n(y) + '" r="' + n(R * 0.16) + '" fill="' + col.flake + '"/>'; }

    (o.layers || []).forEach(function (l, li) {
      var kd = l.kind, rand = rng(hash(seed, kd, li));
      if (KINDS.indexOf(kd) < 0) throw new Error('season: шар «' + kd + '» не з ' + KINDS.join(','));
      if (LENS[kd] && !o.deco) throw new Error('season: шар «' + kd + '» рахується від лупи — потрібен deco');
      if (kd === 'hat' && l.style && l.style !== 'santa') {   // v5.2: style — beanie · elf · knit-stripe; кант/посадка/кут — ті самі, що в santa (at · size · lean · h); тіло й кант рахуються в локальній рамці «ярус угору, x праворуч» (Q), поверх — поворот at
        var hz = l.size || 1, hro = r + 4.8 * hz, hri = r - 2.4, hh2 = (hro - hri) / 2, hhh = l.h || 12, hdl = 23 + 5 * (hz - 1), ha0 = -90 - hdl, ha1 = -90 + hdl, hst = l.style;
        var Q = function (x, y) { return [cx + x * hz, cy - hro - y * hz]; }, hlean = (l.lean == null ? 9 : l.lean) / 9;   // lean 9 — «як у santa»; сам нахил масштабує вигин
        var HC = col.hatStyles[hst]; if (!HC) throw new Error('season: hat.style «' + hst + '» не з ' + Object.keys(col.hatStyles).join(','));
        if (l.col) HC = { body: l.col, cuff: HC.cuff, pom: HC.pom, stripe: HC.stripe, bell: HC.bell };
        extra += lin('shb', HC.body) + lin('shc', HC.cuff, '0') + lin('shp', HC.pom, '0.2');
        var hband = 'M' + pt(P(ha0, hro)) + 'A' + n(hro) + ' ' + n(hro) + ' 0 0 1 ' + pt(P(ha1, hro)) + 'A' + n(hh2) + ' ' + n(hh2) + ' 0 0 1 ' + pt(P(ha1, hri)) +
          'A' + n(hri) + ' ' + n(hri) + ' 0 0 0 ' + pt(P(ha0, hri)) + 'A' + n(hh2) + ' ' + n(hh2) + ' 0 0 1 ' + pt(P(ha0, hro)) + 'Z';
        var hbody, hpom = null, hbell = null, hhi = '', hextra = '', B0 = Q(-10, -1.6), B1 = Q(10, -1.6), hc = function (a) { return 'C' + a.map(function (p) { return pt(p); }).join(' '); };
        if (hst === 'elf') {   // довга вузька шапка, кінець перегнуто вбік і донизу, дзвіночок на кінці
          var hm = hhh / 12, Q = function (x, y) { return [cx + x * hz, cy - hro - y * hm * hz]; }, e0 = Q(-8.6, -1.8), e1 = Q(8.6, -1.8), ex = 1 + 0.35 * (hlean - 1), tip = Q(15.2 * ex, 6.0);
          hbody = 'M' + pt(e0) + hc([Q(-8.4, 5), Q(-4.6, 12.2), Q(4.4, 13.6)]) + hc([Q(10.6, 14.6), Q(15, 12.4), tip]) + hc([Q(13.2 * ex, 9), Q(10.4, 8.8), Q(9.2, 7)]) + hc([Q(8.7, 5), Q(8.5, 2), e1]) + 'Z';
          hhi = '<path d="M' + pt(Q(-6.2, 3)) + hc([Q(-6, 7.2), Q(-2.6, 11), Q(3.4, 11.9)]) + '" fill="none" stroke="#fff" stroke-opacity=".36" stroke-width="' + n(1.1 * hz) + '" stroke-linecap="round"/>';
          hbell = [tip[0] + 0.2 * hz, tip[1] + 1.6 * hz, 2.5 * hz];
        } else {   // beanie / knit-stripe: купол — кругліший (beanie) чи трохи «сповзає» вбік (knit-stripe)
          var Hh = (hst === 'beanie' ? 10.6 : 12.4) * hhh / 12, sh = (hst === 'beanie' ? 1.6 : 3.4) * hlean, tp = Q(sh, Hh);   // Hh — висота купола (в z), sh — зсув верха вбік (lean)
          hbody = 'M' + pt(B0) + hc([Q(-10.8, Hh * 0.7), Q(sh - 8, Hh), tp]) + hc([Q(sh + 8, Hh), Q(10.8, Hh * 0.7), B1]) + 'Z';
          hhi = '<path d="M' + pt(Q(-8.2, 3.6)) + hc([Q(-8.2, Hh * 0.62), Q(sh - 5.4, Hh - 1.5), Q(sh - 1.8, Hh - 1.7)]) + '" fill="none" stroke="#fff" stroke-opacity=".34" stroke-width="' + n(1.1 * hz) + '" stroke-linecap="round"/>';
          hpom = [tp[0] + 0.8 * hz, tp[1] + 1.2 * hz, (hst === 'beanie' ? 3.6 : 3.9) * hz];
          if (hst === 'knit-stripe') {   // смуги — горизонтальні в локальній рамці, обрізані тілом
            var sp = '';[[3.8, 6.8], [9.2, 12.2]].forEach(function (q) { var a = Q(-18, q[0]), b = Q(18, q[1]); sp += '<rect x="' + n(a[0]) + '" y="' + n(b[1]) + '" width="' + n(b[0] - a[0]) + '" height="' + n(a[1] - b[1]) + '" fill="' + HC.stripe + '"/>'; });
            hextra = '<clipPath id="shclip"><path d="' + hbody + '"/></clipPath><g clip-path="url(#shclip)">' + sp + '</g>';
          }
        }
        var cuffRibs = '';
        if (hst !== 'elf') { for (var ri2 = ha0 + 7; ri2 < ha1 - 6; ri2 += (ha1 - ha0 - 13) / (hst === 'beanie' ? 7 : 6)) { var ra = P(ri2, hri + 1.1), rb = P(ri2, hro - 1.1); cuffRibs += 'M' + pt(ra) + 'L' + pt(rb); } }
        top.push('<g transform="rotate(' + n((l.at == null ? -48 : l.at) + 90) + ' ' + n(cx) + ' ' + n(cy) + ')">' +
          '<path d="' + hband + '" fill="#000" opacity=".35" filter="url(#sblur)" transform="translate(0 1.6)"/><path d="' + hbody + '" fill="url(#shb)"/>' + hextra + hhi +
          '<path d="' + hband + '" fill="url(#shc)" stroke="' + HC.cuff[2] + '" stroke-opacity=".6" stroke-width=".4"/>' +
          (cuffRibs ? '<path d="' + cuffRibs + '" stroke="' + HC.cuff[2] + '" stroke-opacity=".42" stroke-width="' + n(0.7 * hz) + '" stroke-linecap="round" fill="none"/>' : '') +
          '<path d="M' + pt(P(ha0 + 5, hro - 1.3)) + 'A' + n(hro - 1.3) + ' ' + n(hro - 1.3) + ' 0 0 1 ' + pt(P(ha1 - 9, hro - 1.3)) + '" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="' + n(0.9 * hz) + '" stroke-linecap="round"/>' +
          (hpom ? '<circle cx="' + n(hpom[0]) + '" cy="' + n(hpom[1] + 1.2) + '" r="' + n(hpom[2]) + '" fill="#000" opacity=".3" filter="url(#sblur)"/><circle cx="' + n(hpom[0]) + '" cy="' + n(hpom[1]) + '" r="' + n(hpom[2]) + '" fill="url(#shp)" stroke="' + HC.pom[2] + '" stroke-opacity=".6" stroke-width=".4"/>' +
            '<circle cx="' + n(hpom[0] - 1.2 * hz) + '" cy="' + n(hpom[1] - 1.3 * hz) + '" r="' + n(1.2 * hz) + '" fill="#fff" opacity=".9"/>' : '') +
          (hbell ? '<circle cx="' + n(hbell[0]) + '" cy="' + n(hbell[1] + 1) + '" r="' + n(hbell[2]) + '" fill="#000" opacity=".3" filter="url(#sblur)"/><circle cx="' + n(hbell[0]) + '" cy="' + n(hbell[1]) + '" r="' + n(hbell[2]) + '" fill="' + HC.bell + '" stroke="' + mix(HC.bell, '#000000', 0.35) + '" stroke-width=".4"/>' +
            '<circle cx="' + n(hbell[0] - 0.8 * hz) + '" cy="' + n(hbell[1] - 0.8 * hz) + '" r="' + n(0.7 * hz) + '" fill="#fff" opacity=".85"/>' : '') + '</g>');
      } else if (kd === 'hat') {   // кант — сектор кільця по обідку з ЗАОКРУГЛЕНИМИ кінцями (Konst v1: «кути надто гострі»), купол, помпон
        var z = l.size || 1, dl = 23 + 5 * (z - 1), ri = r - 2.4, ro = r + 4.8 * z, t = (ro - ri) / 2, h = l.h || 12;
        var a0 = -90 - dl, a1 = -90 + dl, L0 = P(a0 + 4, ro - 0.8), R0 = P(a1 - 4, ro - 0.8), T = [cx + (l.lean == null ? 9 : l.lean) * z, cy - ro - h * z];
        var body = 'M' + pt(L0) + 'C' + n(L0[0] + 1.5 * z) + ' ' + n(L0[1] - 13 * z) + ' ' + n(cx - 3 * z) + ' ' + n(cy - ro - (h + 4) * z) + ' ' + pt(T) +
          'C' + n(cx + 9 * z) + ' ' + n(cy - ro - h * 0.53 * z) + ' ' + n(R0[0] - 0.5) + ' ' + n(R0[1] - 7 * z) + ' ' + pt(R0) + 'Z';
        var band = 'M' + pt(P(a0, ro)) + 'A' + n(ro) + ' ' + n(ro) + ' 0 0 1 ' + pt(P(a1, ro)) + 'A' + n(t) + ' ' + n(t) + ' 0 0 1 ' + pt(P(a1, ri)) +
          'A' + n(ri) + ' ' + n(ri) + ' 0 0 0 ' + pt(P(a0, ri)) + 'A' + n(t) + ' ' + n(t) + ' 0 0 1 ' + pt(P(a0, ro)) + 'Z';
        var pom = [T[0] + 2.6 * z, T[1] + 3.2 * z];
        top.push('<g transform="rotate(' + n((l.at == null ? -48 : l.at) + 90) + ' ' + n(cx) + ' ' + n(cy) + ')">' +
          '<path d="' + band + '" fill="#000" opacity=".35" filter="url(#sblur)" transform="translate(0 1.6)"/><path d="' + body + '" fill="url(#shat)"/>' +
          '<path d="M' + n(L0[0] + 2.2 * z) + ' ' + n(L0[1] - 2 * z) + 'C' + n(L0[0] + 3 * z) + ' ' + n(L0[1] - 10 * z) + ' ' + n(cx - z) + ' ' + n(cy - ro - (h - 1) * z) + ' ' +
          n(T[0] - 3 * z) + ' ' + n(T[1] + 1.4 * z) + '" fill="none" stroke="#fff" stroke-opacity=".38" stroke-width="' + n(1.1 * z) + '" stroke-linecap="round"/>' +
          '<path d="' + band + '" fill="url(#sfur)" stroke="' + col.fur[2] + '" stroke-opacity=".6" stroke-width=".4"/>' +
          '<path d="M' + pt(P(a0 + 5, ro - 1.3)) + 'A' + n(ro - 1.3) + ' ' + n(ro - 1.3) + ' 0 0 1 ' + pt(P(a1 - 9, ro - 1.3)) + '" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="' +
          n(0.9 * z) + '" stroke-linecap="round"/><circle cx="' + n(pom[0]) + '" cy="' + n(pom[1] + 1.2) + '" r="' + n(4.2 * z) + '" fill="#000" opacity=".3" filter="url(#sblur)"/>' +
          '<circle cx="' + n(pom[0]) + '" cy="' + n(pom[1]) + '" r="' + n(4.2 * z) + '" fill="url(#sfur)" stroke="' + col.fur[2] + '" stroke-opacity=".6" stroke-width=".4"/>' +
          '<circle cx="' + n(pom[0] - 1.3 * z) + '" cy="' + n(pom[1] - 1.4 * z) + '" r="' + n(1.3 * z) + '" fill="#fff"/></g>');
      } else if (kd === 'snowcap') {   // іній: icicles — шапка снігу + бурульки · crust — тонка кірка з крупинками · fern — морозні папороті на склі
        var st = l.style || 'icicles', b0 = l.from == null ? -160 : l.from, b1 = l.to == null ? -22 : l.to, rin = r - 2, out = [], i, NN = 24;
        var hi = st === 'crust' ? 1.6 : 2.6, amp = st === 'crust' ? 1.1 : 2.2;
        if (st !== 'fern') {
          for (i = 0; i <= NN; i++) out.push(P(b0 + (b1 - b0) * i / NN, r + hi + amp * Math.abs(Math.sin(i * 1.7 + rand()))));
          out[0] = P(b0, r + 0.5); out[NN] = P(b1, r + 0.5);
          var dd = 'M' + pt(out[0]); for (i = 1; i < NN; i++) dd += 'Q' + pt(out[i]) + ' ' + n((out[i][0] + out[i + 1][0]) / 2) + ' ' + n((out[i][1] + out[i + 1][1]) / 2);
          dd += 'L' + pt(out[NN]) + 'L' + pt(P(b1, rin)) + 'A' + n(rin) + ' ' + n(rin) + ' 0 0 0 ' + pt(P(b0, rin)) + 'Z';
          var ic = '', dens = l.dens != null ? l.dens : l.icicles == null ? 1 : l.icicles;   // v17.1: dens — густота свого виду (Konst 20.12: «густота лише на бурульках»)
          if (st === 'icicles' && dens > 0) { var base = [[-140, 4.5], [-122, 6.5], [-104, 4], [-72, 5.5], [-54, 3.5], [-38, 5]];
            if (dens > 1) base = base.concat([[-131, 3], [-113, 5], [-88, 3.5], [-63, 4.5], [-46, 2.8]]);
            base.filter(function (q) { return q[0] > b0 + 6 && q[0] < b1 - 6; }).forEach(function (q) {
              var p0 = P(q[0], rin + 0.8), w = 1.1 + q[1] * 0.12, ln = q[1] * (0.85 + 0.3 * rand());
              ic += '<path d="M' + n(p0[0] - w) + ' ' + n(p0[1]) + 'Q' + n(p0[0] - w * 0.6) + ' ' + n(p0[1] + ln * 0.6) + ' ' + n(p0[0]) + ' ' + n(p0[1] + ln) + 'Q' + n(p0[0] + w * 0.5) + ' ' +
                n(p0[1] + ln * 0.6) + ' ' + n(p0[0] + w) + ' ' + n(p0[1]) + 'Z" fill="url(#sice)" stroke="' + col.ice[2] + '" stroke-opacity=".5" stroke-width=".3"/>'; }); }
          var gr = '';   // кірка: крупинки льоду по гребеню
          if (st === 'crust' && dens > 0) for (i = 2; i < NN - 1; i += dens >= 1.5 ? 1 : dens >= 0.75 ? 2 : 3) { var gp = out[i], rr = 0.55 + 0.5 * rand();
            gr += '<circle cx="' + n(gp[0] + (rand() - 0.5)) + '" cy="' + n(gp[1] - 0.3) + '" r="' + n(rr) + '" fill="#fff" stroke="' + col.ice[2] + '" stroke-opacity=".6" stroke-width=".25"/>'; }
          top.push('<path d="' + dd + '" fill="#000" opacity=".3" filter="url(#sblur)" transform="translate(0 1.4)"/>' + ic + '<path d="' + dd + '" fill="url(#ssnow)" stroke="' + col.snow[2] +
            '" stroke-opacity=".55" stroke-width=".35"/>' + gr + '<path d="M' + pt(P(b0 + 10, r + hi * 0.9 + 0.4)) + 'A' + n(r + 3) + ' ' + n(r + 3) + ' 0 0 1 ' + pt(P(Math.max(b0 + 12, -95), r + hi * 0.9 + 1)) +
            '" fill="none" stroke="#fff" stroke-width=".9" stroke-linecap="round" opacity=".9"/>');
        } else {   // папороть: від внутрішнього краю скла до центру, лише там, де до гліфа є місце (room ≥ 6)
          var fs = '', ri2 = r - 2.6, fa, fd = l.dens == null ? 1 : l.dens;   // dens 1 — крок 9° (як було) · 2 — 6° · 0,5 — 12°
          for (fa = b0; fd > 0 && fa <= b1; fa += 9 / (0.5 + 0.5 * fd)) { var cs = Math.max(Math.abs(Math.cos(fa * Math.PI / 180)), Math.abs(Math.sin(fa * Math.PI / 180))), room = ri2 - (gl + 1.5) / cs;
            if (room < 6) continue; var ln2 = Math.min(room - 0.5, 6 + 4 * rand()), p1 = P(fa, ri2), dir = (fa + 180) * Math.PI / 180 + (rand() - 0.5) * 0.5;
            var dx2 = Math.cos(dir), dy2 = Math.sin(dir), q2, sp = 'M' + pt(p1) + 'l' + n(dx2 * ln2) + ' ' + n(dy2 * ln2);
            for (q2 = 1.5; q2 < ln2 - 0.6; q2 += 1.5) { var bb = [p1[0] + dx2 * q2, p1[1] + dy2 * q2], lf = (ln2 - q2) * 0.38;
              [-1, 1].forEach(function (sg) { var a3 = dir + sg * 0.9; sp += 'M' + pt(bb) + 'l' + n(Math.cos(a3) * lf) + ' ' + n(Math.sin(a3) * lf); }); }
            fs += sp; }
          glass.push('<g clip-path="url(#sglass)"><path d="' + fs + '" stroke="#fff" stroke-width=".55" stroke-linecap="round" fill="none" opacity=".7"/></g>');
          top.push('<path d="M' + pt(P(b0, r + 1.2)) + 'A' + n(r + 1.2) + ' ' + n(r + 1.2) + ' 0 0 1 ' + pt(P(b1, r + 1.2)) + '" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" opacity=".75"/>');
        }
      } else if (kd === 'garland') {   // v4 — фізика (Konst v3: «косо-криво, нема фізики й узгодженості з тілами»): провис — ланцюгова крива за довжиною дроту між кріпленнями;
        // довжина росте, доки дріт не обійде лінзу й ручку із зазором; спіраль на ручці закінчується на нижньому краї (cos θ = 1) — перехід у провис гладкий;
        // кріплення видно: хомутик на обідку · бандаж на муфті. rim — муфта → обідок · wrap — уся ручка + петля, що висить під нею · weave — з муфти по обідку · ring — вінок
        twist = l.wire === 'twist';
        var mode = l.mode || 'rim', R = hw + 0.9, m = l.lamp || (mode === 'wrap' ? 1.1 : 1.35), j, g = '', seg = [], cand = [];
        var spec = { kit: l.kit || 'own', kit2: l.kit2 || l.kit || 'own', cnt: {}, second: [] }, ln0 = d.len == null ? 15 * Math.SQRT2 : d.len, sEnd = r + 0.5 + ln0;
        var s0 = r + 3.2, span = Math.min(l.span == null ? (mode === 'wrap' ? sEnd - 4 - s0 : 13) : l.span, sEnd - 4 - s0);
        var tw = l.turns == null ? (mode === 'wrap' ? 3.25 : mode === 'weave' ? 1.25 : 2.25) : Math.floor(l.turns) + 0.25;   // k + ¼ витка: кінець — на нижньому краї
        var slack = l.sag == null ? 0.1 : l.sag / 100, nl = l.n == null ? (mode === 'ring' ? 7 : 5) : l.n;
        function capD(q) { var sx = (q[0] - cx) * ux + (q[1] - cy) * uy, sc = Math.max(r - 4, Math.min(sEnd, sx)); return Math.hypot(q[0] - cx - sc * ux, q[1] - cy - sc * uy); }   // відстань до осі ручки
        function catenary(P1, P2, L) {   // y донизу; L² − Δy² = 4a²·sinh²(Δx/2a) → a бісекцією (arXiv 2609.18482: «Real-Time Bounded Catenary Solver», 2026)
          var A1 = P1[0] <= P2[0] ? P1 : P2, A2 = P1[0] <= P2[0] ? P2 : P1, dx = Math.max(0.01, A2[0] - A1[0]), dY = -(A2[1] - A1[1]), tgt = Math.sqrt(Math.max(1e-6, L * L - dY * dY)), lo = 0.05, hi = 1e4, it;
          for (it = 0; it < 80; it++) { var mid = Math.sqrt(lo * hi), v = 2 * mid * Math.sinh(dx / (2 * mid)); if (v > tgt) lo = mid; else hi = mid; }
          var aa = Math.sqrt(lo * hi), x0 = (A1[0] + A2[0]) / 2 - aa * Math.atanh(Math.max(-0.999, Math.min(0.999, dY / L))), C = -A1[1] - aa * Math.cosh((A1[0] - x0) / aa), out = [], k2;
          for (k2 = 0; k2 <= 48; k2++) { var x = A1[0] + dx * k2 / 48; out.push([x, -(aa * Math.cosh((x - x0) / aa) + C)]); }
          return P1[0] <= P2[0] ? out : out.reverse(); }
        function rope(P1, P2, L, loads, avoid) {   // v5 — дріт як ланцюжок вузлів (Verlet + обмеження довжини; jonathanwhiting.com «Verlet Rope», пошук 20.12.2026): лампа — вантаж у вузлі,
          // тож між лампами дріт майже прямий і ламається під ними (трос під зосередженими вантажами — LibreTexts «Cables»); тіла (лінза r+2 · ручка hw+1,2) виштовхують вузли, кадр — не нижче 94
          var N = 60, sl = L / N, x = [], q0 = catenary(P1, P2, L), im = [], i, it, k;
          for (i = 0; i <= N; i++) { var f = i / N * (q0.length - 1), i0 = Math.floor(f), i1 = Math.min(q0.length - 1, i0 + 1), t = f - i0;
            x.push([q0[i0][0] + (q0[i1][0] - q0[i0][0]) * t, q0[i0][1] + (q0[i1][1] - q0[i0][1]) * t]); im.push(1); }
          (loads || []).forEach(function (li) { im[li] = 1 / 12; }); im[0] = im[N] = 0;
          var px = x.map(function (q) { return q.slice(); });
          for (it = 0; it < 420; it++) {
            for (i = 1; i < N; i++) { var vx = (x[i][0] - px[i][0]) * 0.94, vy = (x[i][1] - px[i][1]) * 0.94; px[i] = x[i].slice(); x[i][0] += vx; x[i][1] += vy + 0.03; }
            for (k = 0; k < 24; k++) {
              for (i = 0; i < N; i++) { var a = x[i], b = x[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1e-6, w = im[i] + im[i + 1];
                if (!w) continue; var c = (d - sl) / d / w; a[0] += dx * c * im[i]; a[1] += dy * c * im[i]; b[0] -= dx * c * im[i + 1]; b[1] -= dy * c * im[i + 1]; }
              for (i = 2; i < N - 1; i++) { var p = x[i];
                if (avoid.lens) { var rr = Math.hypot(p[0] - cx, p[1] - cy); if (rr < r + 2) { p[0] = cx + (p[0] - cx) * (r + 2) / rr; p[1] = cy + (p[1] - cy) * (r + 2) / rr; } }
                if (avoid.handle) { var sx = (p[0] - cx) * ux + (p[1] - cy) * uy, sc = Math.max(r - 4, Math.min(sEnd, sx)), ax = cx + sc * ux, ay = cy + sc * uy, dd = Math.hypot(p[0] - ax, p[1] - ay);
                  if (dd < hw + 1.2) { p[0] = ax + (p[0] - ax) * (hw + 1.2) / (dd || 1e-6); p[1] = ay + (p[1] - ay) * (hw + 1.2) / (dd || 1e-6); } }
                if (p[1] > 94) p[1] = 94; } } }
          return x; }
        function band(sb) { var a1 = H(sb, -hw * 1.08 - 0.3), a2 = H(sb, hw * 1.08 + 0.3);   // бандаж: дріт, що охоплює муфту поперек (кріплення видно)
          return '<path d="M' + pt(a1) + 'L' + pt(a2) + '" stroke="#000" stroke-opacity=".3" stroke-width="1.6" filter="url(#sblur)"/><path d="M' + pt(a1) + 'L' + pt(a2) + '" stroke="' + col.wire + '" stroke-width="1.1" stroke-linecap="round"/>' +
            '<path d="M' + pt(a1) + 'L' + pt(a2) + '" stroke="#fff" stroke-opacity=".35" stroke-width=".3" transform="translate(-.2 -.3)"/>'; }
        var rev = mode === 'rim';   // rim: намотка йде від дальнього краю муфти до лінзи — дріт сходить з ближнього (вищого) краю, з того ж боку, де витки (Konst v7: «заходить знизу, а намотка зверху»)
        if (mode !== 'ring') for (j = 0; j <= 120; j++) { var u = j / 120, th = Math.PI * 2 * tw * u - Math.PI / 2; seg.push({ p: H(s0 + span * (rev ? 1 - u : u) + 0.3 * R * Math.sin(th), R * Math.cos(th)), f: Math.sin(th) > 0 }); }   // нахил витка q = 0,3 — петлі, а не синусоїда (Sol v6 №3)
        if (mode === 'weave' || mode === 'ring') {   // виток навколо обідка-тора: φ — кут на обідку, θ — фаза (продовжує фазу спіралі ручки); перед — над обідком, зад — під лупою
          var Rr = mode === 'ring' ? 2 + 0.9 : 4.5, f0 = mode === 'ring' ? adeg : adeg + 14, f1 = mode === 'ring' ? adeg + 360 : adeg + 14 + (l.arc == null ? 150 : l.arc);
          var wt = (l.rturns == null ? (mode === 'ring' ? 16 : 3.5) : l.rturns), M2 = mode === 'ring' ? 400 : 240, rs = [], ph0 = mode === 'ring' ? -Math.PI / 2 : 0;
          for (j = 0; j <= M2; j++) { var uu = j / M2, ph = f0 + (f1 - f0) * uu, tt = ph0 + Math.PI * 2 * wt * uu; rs.push({ p: P(ph, r + Rr * Math.cos(tt)), f: Math.sin(tt) > 0 }); }
          seg = mode === 'weave' ? seg.reverse().concat(rs) : rs;
        }
        var sp2 = split(seg);
        under.push((mode === 'ring' ? '<g clip-path="url(#sringo)">' : mode === 'weave' ? '<g clip-path="url(#sring)">' : '<g>') + sp2.back.map(function (gg) { return wire(path(gg.pts), 0.85); }).join('') + '</g>');   // зад витка на обідку — лише поза склом (крізь скло не просвічує, Sol v5 №5)
        g += sp2.front.map(function (gg) { return wireTop(gg.pts); }).join('');
        g += band(s0);   // ring v5.2: кінці обруча закріплено на муфті, як у rim · wrap (вінок — «secure the ends», hgtv · hometalk, 20.12.2026)
        var Bend = H(rev ? s0 : s0 + span, R);   // кінець спіралі — нижній край ручки (rim — біля лінзи, вище)
        var hung = null;
        if (mode === 'rim') { var A = P(l.at == null ? 118 : l.at, r), ch = Math.hypot(A[0] - Bend[0], A[1] - Bend[1]), Lr = ch * (1 + (l.sag == null ? 0.32 : l.sag / 100)), cnt = Math.max(1, Math.min(nl, Math.floor(Lr / (7 * m)) - 1)), ld = [], dp;
          for (j = 0; j < cnt; j++) ld.push(Math.round((j + 1) / (cnt + 1) * 60));   // лампи рівно по довжині дроту — вузли-вантажі
          for (j = 0; j < 12; j++) { dp = rope(Bend, A, Lr, ld, { lens: 1, handle: 1 }); if (Math.max.apply(null, dp.map(function (q) { return q[1]; })) < 93.5) break; Lr *= 0.95; }   // за кадр не висне — коротший дріт
          hung = { ps: dp, ld: ld, L0: ch * (1 + (l.sag == null ? 0.32 : l.sag / 100)) }; g += wireTop(dp, 1) + clamp(A); }
        if (mode === 'wrap') {   // v5: одна обмотка, лампи висять з нижнього (вільного) краю витків на коротких підвісах (Konst v7: «нафіга ще товстий провод — обмотка одна»)
          var lows = sp2.front.map(function (gg) { var o2 = function (q) { return -(q[0] - cx) * uy + (q[1] - cy) * ux; }; return gg.pts.reduce(function (b2, p3) { return o2(p3) > o2(b2) ? p3 : b2; }, gg.pts[0]); }).filter(function (q) { return capD(q) > hw - 0.5; });
          lows.forEach(function (q, ii) { var dr = 0.7 * m, e = [q[0], q[1] + dr];   // підвіс росте, доки лампа (центр ≈ e + 3m, радіус ≈ 2,6m) не зійде з тіла ручки (Konst 20.12, v9: «лампи wrap на тілі ручки»)
            while (dr < 7 * m && onHandle(q[0], q[1] + dr + 3 * m, 2.6 * m)) { dr += 0.5 * m; e = [q[0], q[1] + dr]; }
            if (e[1] + 6 * m > 95) return;
            g += wire('M' + pt(q) + 'L' + pt(e)); cand.push(e); });
          g += band(s0 + span); }
        if (mode === 'ring') sp2.front.forEach(function (gg) { var q = gg.pts.reduce(function (b2, p3) { return Math.hypot(p3[0] - cx, p3[1] - cy) > Math.hypot(b2[0] - cx, b2[1] - cy) ? p3 : b2; }, gg.pts[0]), an2 = Math.atan2(q[1] - cy, q[0] - cx);
          if (Math.sin(an2) <= -0.2) return;   // ring v5.2 ≡ wrap v5.1: лампа на підвісі з найдальшої точки витка; підвіс росте, доки лампа не зійде з обідка й ручки
          var dr = 0.7 * m, e = [q[0], q[1] + dr], onRim = function (y) { return Math.hypot(q[0] - cx, y - cy) < r + 2 + 2.6 * m; };
          while (dr < 7 * m && (onRim(q[1] + dr + 3 * m) || onHandle(q[0], q[1] + dr + 3 * m, 2.6 * m))) { dr += 0.5 * m; e = [q[0], q[1] + dr]; }
          if (e[1] + 6 * m > 95 || onRim(e[1] + 3 * m) || onHandle(q[0], e[1] + 3 * m, 2.6 * m)) return;
          cand.push({ q: q, e: e }); });
        if (mode === 'weave') sp2.front.forEach(function (gg) { var q = gg.pts.reduce(function (b2, p3) { return Math.hypot(p3[0] - cx, p3[1] - cy) > Math.hypot(b2[0] - cx, b2[1] - cy) ? p3 : b2; }, gg.pts[0]), an2 = Math.atan2(q[1] - cy, q[0] - cx);
          if (Math.hypot(q[0] - cx, q[1] - cy) > r + 1 && Math.sin(an2) > -0.2) cand.push(q); });   // точка витка, найдальша від центру   // обідок: лише назовні, нижня половина й боки — лампа висить не в скло
        var DM = (mode === 'wrap' ? 4.4 : 7) * m, pick = [];
        if (hung) cand = hung.ld.map(function (li) { return hung.ps[li]; });
        var stem = {};   // ring: підвіс — лише для обраної лампи
        if (mode === 'ring') cand = cand.map(function (c2) { stem[n(c2.e[0]) + ',' + n(c2.e[1])] = c2.q; return c2.e; });
        cand.forEach(function (q) { if (pick.length < nl && capD(q) > hw + 0.5 && pick.every(function (p2) { return Math.hypot(q[0] - p2[0], q[1] - p2[1]) >= DM; })) pick.push(q); });
        var mx = 0, pk2 = []; if (hung) mx = Math.max(1, Math.floor(hung.L0 / (7 * m)) - 1);   // v17.1: скільки ламп уміщає дріт і місце (rim — довжина дроту; решта — ті самі кандидати без межі n)
        else cand.forEach(function (q) { if (capD(q) > hw + 0.5 && pk2.every(function (p2) { return Math.hypot(q[0] - p2[0], q[1] - p2[1]) >= DM; })) pk2.push(q); });
        info.lamps.push({ layer: li, mode: mode, n: pick.length, want: nl, max: hung ? mx : pk2.length });
        var k2 = l.kit2 ? Math.round(pick.length * (l.mix == null ? 0.5 : l.mix)) : 0;   // частка другого набору — round(n·p) місць, рівно по дроту
        pick.forEach(function (q, ii) { spec.second.push(k2 > 0 && Math.floor((ii + 1) * k2 / pick.length) > Math.floor(ii * k2 / pick.length)); });
        pick.forEach(function (q, ii) { var sq = stem[n(q[0]) + ',' + n(q[1])]; if (sq) g += wire('M' + pt(sq) + 'L' + pt(q)); g += lamp(q[0], q[1], ii, m, spec); });
        top.push(g);
      } else if (kd === 'drift') {   // замет: waves — три хвилі · soft — дві пологі · hill — горб під ручкою (лупа «встромлена» в сніг); низ холодний — видно на білих шпалерах
        var st2 = l.style || 'waves', y = l.y == null ? 88 : l.y, am = l.amp == null ? 1 : l.amp, w2 = '', wv,
          ext = kk < 1, XL = ext ? n(44 - 50 / kk) : -6, XR = ext ? n(56 + 50 / kk) : 106, YB = ext ? n(58 + 50 / kk) : 108;   // maskable (k < 1): кадр ширший за 0..100 — замет тягнеться до його країв (Android; v18, 21.12.2026: обривався прямокутником)
        if (st2 === 'soft') wv = [[y - 1, -2, 4, 0], [y + 4, 2, -3, 2]];
        else if (st2 === 'hill') wv = [[y + 2, 3, -3, 0], [y + 5, -2, 3, 2]];
        else wv = [[y - 3, -5, 8, 0], [y + 1, 4, -6, 1], [y + 5, -3, 5, 2]];
        wv.forEach(function (q, ii) {
          var a = q[1] * am, b = q[2] * am, y0 = n(q[0] + a * 0.3), y1 = n(q[0] - 1), e = 'M' + XL + ' ' + y0 + (ext ? 'L-6 ' + y0 : '') + 'C14 ' + n(q[0] + a) + ' 30 ' + n(q[0] - b * 0.4) + ' 48 ' + n(q[0]) + 'S80 ' + n(q[0] + b) + ' 106 ' + y1 + (ext ? 'L' + XR + ' ' + y1 : ''), last = ii === wv.length - 1;
          w2 += '<path d="' + e + 'L' + XR + ' ' + YB + 'L' + XL + ' ' + YB + 'Z" fill="#0A2830" opacity=".28" filter="url(#sblur)" transform="translate(0 -1.2)"/><path d="' + e + 'L' + XR + ' ' + YB + 'L' + XL + ' ' + YB + 'Z" fill="url(#sdr' + q[3] + ')"/>' +
            '<path d="' + e + '" fill="none" stroke="#fff" stroke-width="' + (last ? 1.1 : 0.7) + '" opacity="' + (last ? 0.95 : 0.7) + '"/>'; });
        if (st2 === 'hill') { var hx = H(r + 18, 0), hb = 'M' + n(hx[0] - 26) + ' ' + YB + 'C' + n(hx[0] - 18) + ' ' + n(hx[1] + 3) + ' ' + n(hx[0] - 6) + ' ' + n(hx[1] - 4) + ' ' + n(hx[0] + 4) + ' ' + n(hx[1] - 3) +
            'S' + n(hx[0] + 20) + ' ' + n(hx[1] + 4) + ' 108 ' + n(hx[1] + 2) + (ext ? 'L' + XR + ' ' + n(hx[1] + 2) : '') + 'L' + (ext ? XR : 108) + ' ' + YB + 'Z';
          w2 += '<path d="' + hb + '" fill="#0A2830" opacity=".28" filter="url(#sblur)" transform="translate(0 -1.2)"/><path d="' + hb + '" fill="url(#sdr1)"/>';
          var lump = [], jj; for (jj = 0; jj <= 12; jj++) { var sl = r + 13 + 12 * jj / 12; lump.push(H(sl, -hw - 0.2 - 2.4 * Math.sin(Math.PI * jj / 12) * (0.8 + 0.2 * Math.sin(jj * 1.9)))); }
          for (jj = 12; jj >= 0; jj--) lump.push(H(r + 13 + 12 * jj / 12, -hw + 1.4));
          top.push('<path d="' + path(lump) + 'Z" fill="url(#ssnow)" stroke="' + col.snow[2] + '" stroke-opacity=".5" stroke-width=".3"/>'); }   // сніг, що ліг на ручку зверху — уздовж ручки, не плашкою
        under.push(w2);
      } else if (kd === 'snow' || kd === 'globe') {   // сніг: дрібні крупинки + кристали (flakes) + великі (big); globe — лише в склі лупи, осідає донизу
        var gb = kd === 'globe', cnt = l.n == null ? (gb ? 22 : 36) : l.n, pts = [], tries, sz = l.size || 1, fl2 = [], dots = [];
        var free = function (x, yy, gap) { var inl = Math.hypot(x - cx, yy - cy) < (gb ? r - 5 : r + 3.5);
          if (gb !== inl || (Math.abs(x - cx) < gl && Math.abs(yy - cy) < gl) || (!gb && o.deco && onHandle(x, yy, 2.5))) return false;
          return !pts.some(function (q) { return Math.hypot(x - q[0], yy - q[1]) < gap + (q[2] || 0); }); };
        [[l.big || 0, 7 * sz], [l.flakes || 0, 3.8 * sz]].forEach(function (cf) { var c2 = 0; tries = 0;
          while (c2 < cf[0] && tries++ < 3000) { var x = 6 + 88 * rand(), yy = 6 + 88 * rand();
            if (!gb && (x < cf[1] + 1 || x > 99 - cf[1] || yy < cf[1] + 1 || yy > 99 - cf[1])) continue;
            if (!free(x, yy, cf[1] + 1.5)) continue; pts.push([x, yy, cf[1]]); fl2.push([x, yy, cf[1], 60 * rand()]); c2++; } });
        tries = 0;
        while (dots.length < cnt && tries++ < 4000) { var x2 = 3 + 94 * rand(), y3 = gb ? cy - r + 2 * r * Math.sqrt(rand()) : 3 + 94 * rand();   // у кулі — густіше знизу (осідає)
          if (!free(x2, y3, gb ? 2.4 : 3.2)) continue; var rr2 = [0.75, 0.95, 1.2, 1.2, 1.55][Math.floor(rand() * 5)] * (gb ? 0.85 : 1); pts.push([x2, y3, 0]); dots.push([x2, y3, rr2]); }
        var sn = dots.map(function (q) { return '<circle cx="' + n(q[0]) + '" cy="' + n(q[1]) + '" r="' + n(q[2]) + '" fill="#fff" opacity="' + n(0.6 + q[2] * 0.22) + '"/>'; }).join('') +
          dots.filter(function (q, ii) { return ii % 7 === 0; }).map(function (q) { return '<circle cx="' + n(q[0]) + '" cy="' + n(q[1]) + '" r="' + n(q[2] * 1.9) + '" fill="#fff" opacity=".35" filter="url(#sblur)"/>'; }).join('') +
          fl2.map(function (q) { return flake(q[0], q[1], q[2], q[3], gb ? 0.85 : 0.95); }).join('');
        if (!gb) top.push(sn);
        else { var mb = cy + r * 0.66, sh = l.shine == null ? 1 : l.shine, hp = P(256, r - 5.5);
          glass.push('<g clip-path="url(#sglass)">' + sn + '<path d="M' + n(cx - r) + ' ' + n(cy + r) + 'L' + n(cx - r) + ' ' + n(mb + 2) + 'C' + n(cx - r * 0.5) + ' ' + n(mb - 2.5) + ' ' + n(cx - r * 0.1) + ' ' +
            n(mb + 1.5) + ' ' + n(cx + r * 0.3) + ' ' + n(mb) + 'C' + n(cx + r * 0.6) + ' ' + n(mb - 1.5) + ' ' + n(cx + r * 0.8) + ' ' + n(mb + 1) + ' ' + n(cx + r) + ' ' + n(mb - 1) + 'L' + n(cx + r) + ' ' +
            n(cy + r) + 'Z" fill="url(#ssnow)" opacity=".92"/>' +
            (sh ? '<path d="M' + pt(P(198, r - 5.5)) + 'A' + n(r - 5.5) + ' ' + n(r - 5.5) + ' 0 0 1 ' + pt(P(246, r - 5.5)) + '" fill="none" stroke="#fff" stroke-width="1.5" stroke-linecap="round" opacity="' +
              n(0.45 * sh) + '"/><circle cx="' + n(hp[0]) + '" cy="' + n(hp[1]) + '" r=".9" fill="#fff" opacity="' + n(0.5 * sh) + '"/>' : '') + '</g>'); }   // відблиск скла кулі
      } else if (kd === 'tree') {   // ялинка-гліф v2 (Konst 20.12 про v1: «космічний корабель, очка по кутах — двигуни, прикраси — рандомна каша»): яруси-гілки, без випадку
        // form — яруси (ширини рядів згори вниз); кінці нижнього ряду ярусу звисають на модуль униз-назовні (лапа ялини), наступний ярус — вужчий («спідниці», не корпус);
        // cell: square · soft · dot; eye: none · heart (одне око в серці середнього ярусу) · top (верхівка — QR-око замість зірки); star: star · none (з шапкою чи інеєм на
        // верхівці ховається — Sol №4); deco: balls (кульки рівно по нижньому ряду ярусу через модуль) · swag (нитка-провис через ярус, вогники на рівних кроках) · none;
        // snow 0|1 — сніг на верхніх гранях. Глибина — темніший тон усередині, край світлий (не дірки). Кульки беруть набір гірлянди, якщо вона є (Sol №5)
        if ((l.form || '').indexOf('branch') === 0) {   // v4 (Konst 20.12 про v3: «тетріс; хочу живу пухнасту ялинку в мініатюрі, QR — лише імітація»; референси QR-Lens:lens/shots/QRL-27_zima/konst/icon/ref_tree2_*):
          // суцільна крона з кривих (яруси перекриваються, край звисає лапами), від м'яти гліфа згори до бірюзи внизу; QR — один Г-штрих і крапка в третьому ярусі збоку від осі;
          // зірка 5-кінцева (ховається під шапкою чи інеєм — та сама умова, що в fir, Sol №3); кульки — 2–3 асиметрично на нижніх ярусах, набір гірлянди.
          // Мінімуми на 60 px (Sol з кадрами, 20.12; вага штриха ≈ Tabler christmas-tree 24×24 stroke 2): шийки й стовбур ≥ 2 px, виїмки ≥ 1,5 px, штрих QR ≥ 1,25 px → ×1,67 у 100-одиницях.
          // branch — «Лісова» (4 нерівні яруси) · branch-fluffy — «Пухнаста» (3 ширші округлі) · branch-frost — «Морозна» (4 стрункі, відблиск на нижній лапі, 2 золоті кульки)
          var vb7 = l.form === 'branch-fluffy' ? { T: 3, w0: 0.5, w1: 1.0, paws: [2, 3, 3], droop: 0.12, slim: 1 } : l.form === 'branch-frost' ? { T: 4, w0: 0.34, w1: 0.82, paws: [2, 2, 3, 3], droop: 0.08, slim: 0.86 }
            : { T: 4, w0: 0.38, w1: 0.95, paws: [2, 2, 3, 3], droop: 0.1, slim: 1 };
          var hh7 = hash(l.seed == null ? seed : l.seed, 'tree7', li), rn7 = function (i) { return ((Math.imul(hh7 ^ Math.imul(i + 1, 2654435761), 1597334677) >>> 0) % 1000) / 1000; };
          // v17.1 (Konst 20.12 на щит v16.1: «з інеєм ялинка більшає і зникає зірка»): місце під зірку — завжди (крона стала); ховається зірка лише при справжньому
          // перетині: кант шапки (від r − 2,4) чи іній над нею (кірка від r − 2, кінчики бурульок у секторі зірки). Було busy7 — «щось є вгорі»: на r 32 · gl 19,5 верх
          // зірки ≈ 24 од. від центру, кант — 29,6, кірка — 30: не перетинались, а зірка зникала й крона росла на її місце. Перевірка — відстань + діапазон кута (n360:
          // сектор через 0° і ширший за 180° — пастки, форум love2d.org «circle vs sector», 20.12.2026)
          var W7 = gl * 2.25 * vb7.slim * (l.sym ? 0.88 : 1), Htot = gl * 2.55, starH = (l.star || 'star') === 'star' ? 0.16 * Htot : 0, trH = 0.09 * Htot;
          var sd7 = Htot / 2 - 0.58 * starH, sR7 = 4.5 * 1.67 / 2 * 1.1, so7 = sd7 + sR7, sa7 = Math.asin(Math.min(1, sR7 / Math.max(sd7, 0.01))) * 180 / Math.PI;
          var hit7 = starH > 0 && (o.layers || []).some(function (q) {
            if (q.kind === 'hat') { var dh = Math.abs(n360(q.at == null ? -48 : q.at) - 270); dh = Math.min(dh, 360 - dh);
              return dh < 23 + 5 * ((q.size || 1) - 1) + sa7 && so7 > r - 2.7; }
            if (q.kind !== 'snowcap' || (q.style || 'icicles') === 'fern') return false;   // папороть — у склі під ялинкою: зірка лягає поверх
            var f0 = q.from == null ? -160 : q.from, f1 = q.to == null ? -22 : q.to;
            if (!(n360(270 - f0) <= f1 - f0 + sa7 || n360(f0 - 270) <= sa7)) return false;
            var inner = r - 2, dq = q.dens != null ? q.dens : q.icicles == null ? 1 : q.icicles;
            if ((q.style || 'icicles') === 'icicles' && dq > 0) [[-140, 4.5], [-122, 6.5], [-104, 4], [-72, 5.5], [-54, 3.5], [-38, 5]].concat(dq > 1 ? [[-131, 3], [-113, 5], [-88, 3.5], [-63, 4.5], [-46, 2.8]] : [])
              .forEach(function (c9) { var tip = r - 1.2 - c9[1] * 1.15, off = Math.abs(c9[0] + 90);
                if (c9[0] > f0 + 6 && c9[0] < f1 - 6 && Math.abs(Math.sin(off * Math.PI / 180) * tip) < sR7 + 1.4) inner = Math.min(inner, tip); });
            return so7 > inner - 0.3; });
          var st7 = starH > 0 && !hit7;
          var top7 = cy - Htot / 2 + starH, bot7 = cy + Htot / 2 - trH, span = bot7 - top7, T7 = vb7.T, th = span / (T7 * 0.78 + 0.22);   // ярус — th, перекриття 22 %
          var tiers = [], t7, sym7 = !!l.sym;   // v4.2 (Konst v12: «яруси косі криві, немає балансу; по краях соплі, наче пензлем промазав»): sym — без випадку, кінці лап круглі, не тягнуться
          for (t7 = 0; t7 < T7; t7++) { var f7 = T7 === 1 ? 1 : t7 / (T7 - 1);
            tiers.push({ ty: top7 + t7 * th * 0.78 - (t7 ? th * 0.1 : 0), by: top7 + t7 * th * 0.78 + th, w: W7 * (vb7.w0 + (vb7.w1 * (sym7 ? 0.86 : 1) - vb7.w0) * f7) * (l.form === 'branch' && !sym7 ? 1 + (rn7(t7) - 0.5) * 0.1 : 1),
              sk: sym7 ? 0 : (rn7(t7 + 9) - 0.5) * 0.06 * W7, k: vb7.paws[t7] || 3, i: t7 }); }
          var edgeY7 = function (tr, hx) {   // y бічного контуру sym-ярусу, де його півширина = hx (бісекція t кубічної Безьє — практика cubic-bezier таймінгу браузерів): верх нитки — на контурі, не над ним (Konst 20.12 CC-26: «сірник»)
            var w2 = tr.w / 2, hT = tr.by - tr.ty, Ly = tr.by + vb7.droop * hT * 0.5, b3 = function (a, b, c, d, t) { var u = 1 - t; return u * u * u * a + 3 * u * u * t * b + 3 * u * t * t * c + t * t * t * d; };
            var lo = 0, hi = 1, k, t, x;
            for (k = 0; k < 30; k++) { t = (lo + hi) / 2; x = b3(0, w2 * 0.3, w2 * 0.98, w2, t); if (x < hx) lo = t; else hi = t; }
            return Math.min(b3(tr.ty, tr.ty + hT * 0.45, tr.by - hT * 0.42, Ly, hi), tr.by - 0.5); };
          var tierD = function (tr) { var w2 = tr.w / 2, hT = tr.by - tr.ty, dr = vb7.droop * hT * (sym7 ? 0.5 : 1), dl = sym7 ? dr : dr * (0.85 + 0.3 * rn7(tr.i + 3)), drr = sym7 ? dr : dr * (0.85 + 0.3 * rn7(tr.i + 5));
            var Lx = cx - w2 + tr.sk, Rx = cx + w2 + tr.sk, Ly = tr.by + dl, Ry = tr.by + drr, tx = cx + tr.sk * 0.3;
            var d7 = 'M' + n(tx) + ' ' + n(tr.ty) + (sym7 ? 'C' + n(tx - w2 * 0.3) + ' ' + n(tr.ty + hT * 0.45) + ' ' + n(Lx + w2 * 0.02) + ' ' + n(tr.by - hT * 0.42) + ' ' + n(Lx) + ' ' + n(Ly)   // sym: опуклий бік, кінець лапи — без хвоста
              : 'C' + n(tx - w2 * 0.18) + ' ' + n(tr.ty + hT * 0.3) + ' ' + n(Lx + w2 * 0.28) + ' ' + n(tr.by - hT * 0.12) + ' ' + n(Lx) + ' ' + n(Ly));
            var K7 = tr.k, a7, xs = [], px7 = Lx;
            for (a7 = 1; a7 < K7; a7++) xs.push(Lx + (Rx - Lx) * a7 / K7 + (sym7 ? 0 : (rn7(tr.i * 7 + a7) - 0.5) * 0.08 * tr.w));
            xs.push(Rx);
            xs.forEach(function (x8, j8) { var y8 = j8 === xs.length - 1 ? Ry : tr.by + dr * 0.55, vy = tr.by - Math.max(1.5 * 1.67, 0.11 * hT), mx = (px7 + x8) / 2;   // виїмка між лапами ≥ 1,5 px
              d7 += 'Q' + n(px7 + (x8 - px7) * 0.2) + ' ' + n(vy) + ' ' + n(mx) + ' ' + n(vy + 0.4) + 'Q' + n(x8 - (x8 - px7) * 0.12) + ' ' + n(y8 + 0.6) + ' ' + n(x8) + ' ' + n(y8); px7 = x8; });
            return d7 + (sym7 ? 'C' + n(Rx - w2 * 0.02) + ' ' + n(tr.by - hT * 0.42) + ' ' + n(tx + w2 * 0.3) + ' ' + n(tr.ty + hT * 0.45) : 'C' + n(Rx - w2 * 0.28) + ' ' + n(tr.by - hT * 0.12) + ' ' + n(tx + w2 * 0.18) + ' ' + n(tr.ty + hT * 0.3)) + ' ' + n(tx) + ' ' + n(tr.ty) + 'Z'; };
          extra += '<linearGradient id="tv7" gradientUnits="userSpaceOnUse" x1="0" y1="' + n(top7) + '" x2="0" y2="' + n(bot7) + '"><stop offset="0" stop-color="' + col.ring[0] + '"/><stop offset=".55" stop-color="' + col.ring[1] + '"/><stop offset="1" stop-color="' + col.ring[2] + '"/></linearGradient>';
          var sheenD = function (tr) {   // sheen: 0..1 (1 — типова сила) — верхній край ярусу від верхівки донизу, світло зліва-згори (як відблиск лупи); зліва яскравіше, праворуч слабше; без дрібниці: два штрихи (м'який + тонкий)
            var w2 = tr.w / 2, hT = tr.by - tr.ty, tx = cx + tr.sk * 0.3, dr = vb7.droop * hT * (sym7 ? 0.5 : 1), sg, out = '', sh = 0.6 * Math.min(1, +l.sheen || 1);   // sheen: 1 = «м'яко» (за Sol: повна сила читалась окантовкою)
            [[-1, 0.8, 0.5], [1, 0.55, 0.22]].forEach(function (sd) {
              sg = sd[0]; var X = function (v) { return tx + sg * (w2 * v); },
                c = sym7 ? [[tx, tr.ty], [X(0.3), tr.ty + hT * 0.45], [X(0.98), tr.by - hT * 0.42], [X(1), tr.by + dr]] : [[tx, tr.ty], [X(0.18), tr.ty + hT * 0.3], [X(0.72), tr.by - hT * 0.12], [X(1), tr.by + dr]],
                lerp = function (a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; },
                cut = function (q, t) { var a = lerp(q[0], q[1], t), b = lerp(q[1], q[2], t), cc = lerp(q[2], q[3], t), ab = lerp(a, b, t), bc2 = lerp(b, cc, t), m = lerp(ab, bc2, t); return [[q[0], a, ab, m], [m, bc2, cc, q[3]]]; },
                part = cut(c, sd[1])[0], q0 = cut(part, 0.06)[1],
                dsh = 'M' + pt(q0[0]) + 'C' + pt(q0[1]) + ' ' + pt(q0[2]) + ' ' + pt(q0[3]);
              out += '<path d="' + dsh + '" fill="none" stroke="#fff" stroke-opacity="' + n(0.16 * sh * sd[2] / 0.5) + '" stroke-width="' + n(3.4) + '" stroke-linecap="round" filter="url(#sblur)"/>' +
                '<path d="' + dsh + '" fill="none" stroke="' + col.dot + '" stroke-opacity="' + n(0.62 * sh * sd[2] / 0.5) + '" stroke-width="' + n(0.9) + '" stroke-linecap="round"/>'; });
            return out; };
          var dk7 = l.trunk === 'wood' ? mix('#7A5236', col.ring[2], 0.22) : mix(col.ring[2], '#0B2A26', 0.55), trW = Math.max(2 * 1.67, W7 * 0.11), t7s = '';
          t7s += '<rect x="' + n(cx - trW / 2) + '" y="' + n(bot7 - th * 0.15) + '" width="' + n(trW) + '" height="' + n(trH + th * 0.15) + '" rx="' + n(trW * 0.3) + '" fill="' + dk7 + '"/>';
          for (t7 = T7 - 1; t7 >= 0; t7--) { var dd = tierD(tiers[t7]); t7s += '<!--thr' + t7 + '-->';   // нитки ярусу — під ним (виходять з-під гілки)
            if (t7 < T7 - 1) t7s += '<path d="' + dd + '" fill="#06201C" opacity=".22" transform="translate(0 ' + n(0.7 * 1.67) + ')" filter="url(#sblur)"/>';   // тінь ярусу на нижній — пухнастість без дірок
            t7s += '<path d="' + dd + '" fill="url(#tv7)"/>';
            if (l.sheen) t7s += '<clipPath id="tsh' + t7 + '"><path d="' + dd + '"/></clipPath><g clip-path="url(#tsh' + t7 + ')" transform="translate(0.5 1.3)">' + sheenD(tiers[t7]) + '</g>'; }   // sheen (v5.2, опція; типово нема): тонкий світлий край угорі ярусу — як відблиск на обідку лупи
          var t3 = tiers[Math.min(l.qr === 'center' ? T7 - 2 : 2, T7 - 1)], qx = l.qr === 'center' ? cx - 1.6 : cx + (rn7(41) < 0.5 ? -1 : 1) * t3.w * 0.16, qy = t3.ty + (t3.by - t3.ty) * 0.58, qs = 4 * 1.67 / 2, sw7 = 1.25 * 1.67;   // QR-натяк 4×4 px
          if (l.qr === 'center') { var ew9 = 3.4 * 1.67, ey9 = t3.ty + (t3.by - t3.ty) * 0.62;   // v4.2 (Konst v12: «QR розщеплений, несиметричний тілу»): одне око QR рівно по осі ярусу
            t7s += '<rect x="' + n(cx - ew9 / 2) + '" y="' + n(ey9 - ew9 / 2) + '" width="' + n(ew9) + '" height="' + n(ew9) + '" rx="' + n(ew9 * 0.24) + '" fill="none" stroke="' + col.dot + '" stroke-width="' + n(0.62 * 1.67) + '" opacity=".92"/>' +
              '<rect x="' + n(cx - ew9 * 0.2) + '" y="' + n(ey9 - ew9 * 0.2) + '" width="' + n(ew9 * 0.4) + '" height="' + n(ew9 * 0.4) + '" rx="' + n(ew9 * 0.08) + '" fill="' + col.dot + '" opacity=".92"/>'; }
          (l.qr === 'none' || l.qr === 'center' ? [] : [[0, 0], [0, 1], [1, 1], [2, -0.2]]).forEach(function (mq) { var u7 = sw7 * 1.15; t7s += '<rect x="' + n(qx - qs + mq[0] * u7 * 1.25) + '" y="' + n(qy - qs + mq[1] * u7 * 1.25) + '" width="' + n(u7) + '" height="' + n(u7) + '" rx="' + n(u7 * 0.28) + '" fill="' + col.dot + '" opacity=".9"/>'; });   // QR-натяк: три модулі кутом + один осторонь (не буква)
          if (l.form === 'branch-frost') { var lt = tiers[T7 - 1]; t7s += '<path d="M' + n(cx - lt.w * 0.42) + ' ' + n(lt.by - 0.6) + 'Q' + n(cx - lt.w * 0.3) + ' ' + n(lt.by - 2.6) + ' ' + n(cx - lt.w * 0.12) + ' ' + n(lt.by - 1.8) + '" fill="none" stroke="' + col.dot + '" stroke-width="' + n(1.25 * 1.67 * 0.7) + '" stroke-linecap="round" opacity=".55"/>'; }
          var kt7 = KITS[l.kit || ((o.layers || []).filter(function (q) { return q.kind === 'garland'; })[0] || {}).kit || 'own'] || KITS.own;
          var bc = l.form === 'branch-frost' ? ['#FFCF80', '#FFCF80'] : l.form === 'branch-fluffy' ? ['#FFCF80', kt7.col[0], '#FFCF80'] : ['#FFCF80', kt7.col[0]];
          var bp = l.form === 'branch-fluffy' ? [[T7 - 1, -0.3], [T7 - 2, 0.28], [T7 - 1, 0.36]] : [[T7 - 1, 0.3], [T7 - 2, -0.26]];
          if (l.orn === 'tips') {   // v4.1 (Konst v11: «зі смаком, не напхано… пропорційно, симетрично?»): кулька висить на кінчику лапи, як на справжній ялинці — трикутник:
            // кінці нижнього ярусу + кінець ярусу через один вище з протилежного боку від QR-натяку; кольори — золото · набір · золото (непарне число, рима зі зіркою)
            var tl = tiers[T7 - 1], tu = tiers[Math.max(0, T7 - 3)], sgq = rn7(41) < 0.5 ? 1 : -1, hTl = tl.by - tl.ty, hTu = tu.by - tu.ty;
            bc = ['#FFCF80', kt7.col[0], '#FFCF80'];
            bp = [[cx + tl.sk - 0.27 * tl.w, tl.by - 0.4], [cx + tl.sk + 0.27 * tl.w, tl.by - 0.4], [cx + tu.sk + sgq * 0.36 * tu.w, tu.by + vb7.droop * hTu * 0.55 + 1.5]]
              .map(function (b9) { var dx9 = b9[0] - cx, dy9 = b9[1] - cy, d9 = Math.hypot(dx9, dy9), lim = r - 4.5; return d9 > lim ? [cx + dx9 * lim / d9, cy + dy9 * lim / d9] : b9; }); }   // кулька — лише в лінзі
          var thr = [], brs = [];   // нитки підвісу (orn: hang) · радіус кульки, коли росте донизу (0 — типовий)
          if (l.orn === 'hang') {   // v4.2 (Konst v12: «прикраси звисають на краях ярусів, не торкаються нижнього, пропорційно — як ялинка тримає в руках»): кулька на нитці
            // з кінчика лапи; яруси — нижній і через один вище, по парі симетрично; кулька висить перед нижчим ярусом; поза лінзою — не малюється
            bc = []; bp = [];
            var gk7 = (o.layers || []).some(function (q) { return q.kind === 'garland'; }), refB = l.balls === 'ref' || ((l.balls || 'auto') === 'auto' && (l.ornTiers === 3 || l.ornTiers === 'up') && !gk7), REFB = ['#E65A5E', '#8EAAE3', '#F2BE4C'];
            // ornTiers: 3 — пара на кожен ярус (v5.1, Konst 20.12 CC-26: реф ref_tree3_gpt — 6 кульок; кольори по діагоналі зверху: червона|синя · синя|золота · золота|червона;
            // з гірляндою — тони її набору, приглушені: кулька — відбите світло, лампа — джерело, план v13); кулька росте донизу
            (l.ornTiers === 3 ? [T7 - 3, T7 - 2, T7 - 1] : l.ornTiers === 'up' ? [T7 - 3, T7 - 2] /* 'up' — без нижнього ряду (Konst 20.12 CC-26: «прикраси, що лежать у заметі»; низ лінзи) */ : l.ornTiers === 1 ? [T7 - 1] : [T7 - 1, T7 - 3]).forEach(function (ti, k9) { if (ti < 0) return; /* ornTiers: 1 — лише нижній ярус (Sol 20.12 №3) */ var tr = tiers[ti], hT = tr.by - tr.ty, dr = vb7.droop * hT * (sym7 ? 0.5 : 1);
              [-1, 1].forEach(function (sg) { var tx9 = cx + tr.sk + sg * (tr.w / 2 - 1.8), ty9 = tr.by - 0.9, by9 = tr.by + dr + 1.7 + 2.25 * 1.67 / 2, lo = tiers[ti + 1], free = true;
                if (lo) { var hl = (lo.w / 2) * Math.max(0, Math.min(1, (by9 - lo.ty) / (lo.by - lo.ty))); free = Math.abs(tx9 - cx - lo.sk) > hl + 2.25 * 1.67 / 2 + 0.4; }
                var lim9 = r - 4.5;   // перед нижчим ярусом — можна; поза лінзою — кулька сунеться вздовж краю ярусу всередину
                if (Math.hypot(tx9 - cx, by9 - cy) > lim9) { if (Math.abs(by9 - cy) >= lim9) return; tx9 = cx + sg * Math.sqrt(lim9 * lim9 - (by9 - cy) * (by9 - cy)); ty9 = tr.by - 0.9; }
                if (Math.abs(tx9 - cx) < tr.w * 0.18) return;
                thr.push([tx9, l.thrInject ? tr.ty + hT * 0.3 : sym7 ? (function () { var ey = edgeY7(tr, Math.min(Math.abs(tx9 - cx - tr.sk) + 2.5, tr.w / 2 * 0.9)), vy = tr.by - Math.max(1.5 * 1.67, 0.11 * hT); return Math.max(ey + 0.3, Math.min(ey + 1.2, vy - 0.8)); })() :   /* між контуром і виїмкою між лапами — у тілі ярусу */ tr.by - hT * 0.15, by9, ti]); bp.push([tx9, by9]);   /* нитка — з тіла ярусу, під ним (Konst 20.12 CC-26: «висять у просторі, не торкаються ярусу» — край між лапами вищий за tr.by) */
                // ornTiers 3, з гірляндою (auto) — ті самі тони рефа, насиченість −25 % (OKLab C .17→.13): kit-тони темніли в бурий (кадр v5.1, 20.12)
                if (l.ornTiers === 3 || l.ornTiers === 'up') { var ci = (ti - (T7 - 3) + (sg > 0 ? 1 : 0)) % 3; bc.push(refB ? REFB[ci] : l.balls === 'kit' ? mix(kt7.col[ci % kt7.col.length], '#0E2A2A', 0.3) : mix(REFB[ci], '#8E9CA2', 0.25)); brs.push((2.1 + 0.35 * (ti - (T7 - 3))) * 1.67 / 2); }
                else { bc.push(k9 ? kt7.col[0] : '#FFCF80'); brs.push(0); } }); }); }
          var thrS = {}; thr.forEach(function (t9) { thrS[t9[3]] = (thrS[t9[3]] || '') + '<path d="M' + n(t9[0]) + ' ' + n(t9[1]) + 'L' + n(t9[0]) + ' ' + n(t9[2] - 1.4) + '" stroke="' + (l.thrCol || col.star) + '" stroke-width=".45" opacity="' + (l.thrCol ? 1 : 0.85) + '"/>'; });   /* thrCol — колір-мітка для судді ниток (sheet.py); thrInject — зуб: старий верх нитки */
          t7s = t7s.replace(/<!--thr(\d+)-->/g, function (m0, i0) { return thrS[i0] || ''; });
          bc.forEach(function (c8, i8) { var q8 = bp[i8], tr = tiers[Math.max(0, q8[0])], bx = l.orn === 'tips' || l.orn === 'hang' ? q8[0] : cx + tr.sk + q8[1] * tr.w, byy = l.orn === 'tips' || l.orn === 'hang' ? q8[1] : tr.ty + (tr.by - tr.ty) * (0.66 + 0.1 * rn7(60 + i8)), br = brs[i8] || 2.25 * 1.67 / 2;
            t7s += '<circle cx="' + n(bx) + '" cy="' + n(byy) + '" r="' + n(br) + '" fill="' + c8 + '"/><circle cx="' + n(bx - br * 0.35) + '" cy="' + n(byy - br * 0.35) + '" r="' + n(br * 0.32) + '" fill="#fff" opacity=".7"/>'; });
          if (st7) { var sy7 = top7 - starH * 0.42, R17 = 4.5 * 1.67 / 2, R27 = R17 * 0.45, sp7 = '', a9;
            for (a9 = 0; a9 < 10; a9++) { var an9 = -Math.PI / 2 + a9 * Math.PI / 5, rq9 = a9 % 2 ? R27 : R17; sp7 += (a9 ? 'L' : 'M') + n(cx + rq9 * Math.cos(an9)) + ' ' + n(sy7 + rq9 * Math.sin(an9)); }
            t7s += '<circle cx="' + n(cx) + '" cy="' + n(sy7) + '" r="' + n(R17 * 1.3) + '" fill="' + col.star + '" opacity=".28" filter="url(#sglow)"/><path d="' + sp7 + 'Z" fill="' + col.star + '" stroke="' + col.star + '" stroke-width=".9" stroke-linejoin="round"/>'; }
          tree.push(t7s); return; }
        if ((l.form || '').indexOf('qr') === 0) {   // v3 (Konst 20.12 про v2: «не закохався; у референсах гарніше — по квадратах»): QR-фактура в силуеті — модулі різного розміру
          // (дрібні + злиті блоки 2×2, як дані живого QR — «шум», USPTO 9098784), чіткий схил, одне око вбудоване в крону (не по кутах — «двигуни»), блок-стовбур, кольорові модулі-кульки
          // на сталих місцях; qr — класичний схил · qr-slim — стрункий · qr-wide — широкий. Візерунок — від seed шару (інший seed — інший «код», та сама ялинка)
          var slope = l.form === 'qr-slim' ? 0.42 : l.form === 'qr-wide' ? 0.7 : 0.55, NR = l.rows || 13, hws = [], r5, c5, hh = hash(l.seed == null ? seed : l.seed, 'qrtree', li);
          for (r5 = 0; r5 < NR; r5++) hws.push(Math.floor(r5 * slope + 0.25));
          var MW = hws[NR - 1] * 2 + 1, sr5 = (l.star || 'star') === 'star' && !((o.layers || []).some(function (q) { return q.kind === 'hat' || (q.kind === 'snowcap' && (q.from == null ? 200 : q.from) < 270 && (q.to == null ? 340 : q.to) > 270); })) ? 1.6 : 0;
          var U = Math.min(gl * 2.5 / (NR + 1.6 + sr5), gl * 2.4 / MW), Y5 = cy - (NR + 1.6 + sr5) * U / 2 + sr5 * U, Xc = function (c3) { return cx + (c3 - 0.5) * U; }, Yr = function (r3) { return Y5 + r3 * U; };
          var on = {}, K = function (a, b) { return a + ':' + b; }, nz = function (a, b) { var h3 = (hh ^ Math.imul(a + 101, 73856093) ^ Math.imul(b + 307, 19349663)) >>> 0; h3 = Math.imul(h3 ^ (h3 >>> 13), 1274126177) >>> 0; return (h3 >>> 8) / 16777216; };
          var er = Math.max(2, Math.round(NR * 0.36)), ey5 = l.eye === 'none' ? null : [er, -1];   // око 3×3 у верхній третині крони, по центру
          var inE = function (r3, c3, p3) { return ey5 && r3 >= ey5[0] - p3 && r3 <= ey5[0] + 2 + p3 && c3 >= -1 - p3 && c3 <= 1 + p3; };
          for (r5 = 0; r5 < NR; r5++) for (c5 = -hws[r5]; c5 <= hws[r5]; c5++) { var ed5 = Math.abs(c5) === hws[r5];
            if (inE(r5, c5, 0) || (inE(r5, c5, 1) && !ed5)) continue; if (ed5 || r5 === NR - 1 || nz(r5, c5) < (l.fill == null ? 0.64 : l.fill)) on[K(r5, c5)] = 1; }
          var used = {}, blocks = [], singles = [];
          for (r5 = 0; r5 < NR - 1; r5++) for (c5 = -hws[r5]; c5 < hws[r5]; c5++) { var q4 = [K(r5, c5), K(r5, c5 + 1), K(r5 + 1, c5), K(r5 + 1, c5 + 1)];
            if (q4.every(function (k5) { return on[k5] && !used[k5]; }) && nz(r5 + 50, c5) < 0.6) { q4.forEach(function (k5) { used[k5] = 1; }); blocks.push([r5, c5]); } }
          Object.keys(on).forEach(function (k5) { if (!used[k5]) { var pr = k5.split(':').map(Number); singles.push(pr); } });
          var orn5 = [], kt5 = KITS[l.kit || ((o.layers || []).filter(function (q) { return q.kind === 'garland'; })[0] || {}).kit || 'village'] || KITS.village, nb5 = l.baubles == null ? 3 : l.baubles;
          [[0.52, -1], [0.7, 1], [0.86, -1], [0.62, 1], [0.94, 1]].slice(0, nb5).forEach(function (pp, i5) { var rr5 = Math.round(NR * pp[0]) - 1, cand5 = singles.filter(function (q) { return q[0] === rr5 && q[1] * pp[1] > 0 && Math.abs(q[1]) < hws[q[0]]; });
            if (cand5.length) { var pk5 = cand5[Math.floor(cand5.length / 2)]; orn5.push([pk5[0], pk5[1], kt5.col[i5 % kt5.col.length]]); } });
          var isO5 = {}; orn5.forEach(function (q) { isO5[K(q[0], q[1])] = 1; });
          var cs5 = l.cell || 'square', g5 = 0.13 * U, rr6 = cs5 === 'square' ? 0.14 * U : 0.32 * U;
          var sq = function (x3, y3, w3, fl3) { return cs5 === 'dot' && w3 < 1.2 * U ? '<circle cx="' + n(x3 + w3 / 2) + '" cy="' + n(y3 + w3 / 2) + '" r="' + n(w3 / 2) + '"' + fl3 + '/>' : '<rect x="' + n(x3) + '" y="' + n(y3) + '" width="' + n(w3) + '" height="' + n(w3) + '" rx="' + n(w3 < 1.2 * U ? rr6 : rr6 * 1.5) + '"' + fl3 + '/>'; };
          var shapes = singles.filter(function (q) { return !isO5[K(q[0], q[1])]; }).map(function (q) { return [Xc(q[1]) + g5 / 2, Yr(q[0]) + g5 / 2, U - g5]; })
            .concat(blocks.map(function (b5) { return [Xc(b5[1]) + g5 / 2, Yr(b5[0]) + g5 / 2, 2 * U - g5]; }));
          var trW = U * 1.7, trunk = [cx - trW / 2, Yr(NR) + g5, trW];
          extra += lin('tacc', col.ring, '1', '1');
          var t5 = '<g transform="translate(0 1.1)" filter="url(#sblur)" opacity=".32">' + shapes.concat([trunk]).map(function (q) { return sq(q[0], q[1], q[2], ' fill="#000"'); }).join('') + '</g>';
          t5 += shapes.map(function (q) { return sq(q[0], q[1], q[2], ' fill="url(#tacc)"'); }).join('') + sq(trunk[0], trunk[1], trunk[2] * 0.82, ' fill="url(#tacc)" transform="translate(' + n(trW * 0.09) + ' 0)"');
          if (ey5) { var ex = Xc(-1) + 0.28 * U, eyy = Yr(ey5[0]) + 0.28 * U, ew = 3 * U - 0.56 * U;
            t5 += '<g transform="translate(0 1.1)" filter="url(#sblur)" opacity=".32"><rect x="' + n(ex) + '" y="' + n(eyy) + '" width="' + n(ew) + '" height="' + n(ew) + '" rx="' + n(0.6 * U) + '" fill="none" stroke="#000" stroke-width="' + n(0.62 * U) + '"/></g>' +
              '<rect x="' + n(ex) + '" y="' + n(eyy) + '" width="' + n(ew) + '" height="' + n(ew) + '" rx="' + n(0.6 * U) + '" fill="none" stroke="url(#tacc)" stroke-width="' + n(0.62 * U) + '"/>' +
              '<rect x="' + n(Xc(0) + 0.12 * U) + '" y="' + n(Yr(ey5[0] + 1) + 0.12 * U) + '" width="' + n(0.76 * U) + '" height="' + n(0.76 * U) + '" rx="' + n(0.2 * U) + '" fill="' + col.dot + '"/>'; }
          if (cs5 !== 'dot') t5 += '<g fill="none" stroke="#fff" stroke-opacity=".4" stroke-width=".28">' + shapes.map(function (q) { return '<path d="M' + n(q[0] + 0.14 * U) + ' ' + n(q[1] + q[2] * 0.6) + 'L' + n(q[0] + 0.14 * U) + ' ' + n(q[1] + 0.14 * U) + 'L' + n(q[0] + q[2] * 0.6) + ' ' + n(q[1] + 0.14 * U) + '"/>'; }).join('') + '</g>';
          orn5.forEach(function (q) { var x3 = Xc(q[1]) + g5 / 2, y3 = Yr(q[0]) + g5 / 2, w3 = U - g5; t5 += '<rect x="' + n(x3 - 0.25 * U) + '" y="' + n(y3 - 0.25 * U) + '" width="' + n(w3 + 0.5 * U) + '" height="' + n(w3 + 0.5 * U) + '" rx="' + n(0.5 * U) + '" fill="' + q[2] + '" opacity=".3" filter="url(#sglow)"/>' + sq(x3, y3, w3, ' fill="url(#' + grad(q[2]) + ')"'); });
          if (l.snow) shapes.forEach(function (q) { var rI = Math.round((q[1] - Y5) / U), cI = Math.round((q[0] - cx) / U + 0.5); if (on[K(rI - 1, cI)]) return; t5 += '<rect x="' + n(q[0] - 0.04 * U) + '" y="' + n(q[1] - 0.08 * U) + '" width="' + n(q[2] + 0.08 * U) + '" height="' + n(0.3 * U) + '" rx="' + n(0.15 * U) + '" fill="#fff" opacity=".95"/>'; });
          if (sr5) { var sy6 = Y5 - 1.0 * U, R16 = 1.15 * U, R26 = 0.48 * U, sp6 = '', a6; for (a6 = 0; a6 < 10; a6++) { var an6 = -Math.PI / 2 + a6 * Math.PI / 5, rq = a6 % 2 ? R26 : R16; sp6 += (a6 ? 'L' : 'M') + n(cx + rq * Math.cos(an6)) + ' ' + n(sy6 + rq * Math.sin(an6)); }
            t5 += '<circle cx="' + n(cx) + '" cy="' + n(sy6) + '" r="' + n(1.7 * U) + '" fill="' + col.star + '" opacity=".3" filter="url(#sglow)"/><path d="' + sp6 + 'Z" fill="' + col.star + '" stroke="' + mix(col.star, '#000000', 0.25) + '" stroke-width=".25" stroke-linejoin="round"/>'; }
          tree.push(t5); return; }
        var FORMS = { fir: [[1, 3], [3, 5, 7], [5, 7, 9]], fir4: [[1, 3], [3, 5], [5, 7], [7, 9]], spruce: [[1], [1, 3], [3], [3, 5], [5], [5, 7]], pine: [[1, 3, 5], [5, 7, 9], [7, 9, 11]] };
        var TI = FORMS[l.form || 'fir'] || FORMS.fir, ce = l.cell || 'soft', rows = [], tierEnd = [], i2, c2;
        TI.forEach(function (tr) { tr.forEach(function (w) { rows.push((w - 1) / 2); }); tierEnd.push(rows.length - 1); });
        var nr = rows.length, maxw = Math.max.apply(null, rows) + 1, topBusy = (o.layers || []).some(function (q) { var at = q.at == null ? -90 : q.at;
          return (q.kind === 'hat' && Math.abs(n360(at) - 270) < 35) || (q.kind === 'snowcap' && n360(270 - (q.from == null ? -160 : q.from)) <= (q.to == null ? -22 : q.to) - (q.from == null ? -160 : q.from)); });
        var eyeM = l.eye || 'heart', stt = topBusy ? 'none' : eyeM === 'top' ? 'eye' : (l.star || 'star'), sr = stt === 'none' ? 0 : stt === 'eye' ? 3.3 : 1.7;
        var u = Math.min(gl * 2.5 / (nr + 2 + sr), gl * 2.5 / (2 * maxw + 1)), yT = cy - (nr + 2 + sr) * u / 2 + sr * u;
        var cells = {}, key = function (a, b) { return a + ':' + b; }, eyeAt = null;
        if (eyeM === 'heart') for (var mt = Math.floor(TI.length / 2); mt < TI.length && !eyeAt; mt++) { var r0 = tierEnd[mt] - 2; if (r0 >= 0 && rows[r0] >= 2) eyeAt = [r0, -1]; }   // середній ярус, що вміщає око; ні — нижчий
        var inEye = function (r3, c3, pad) { return eyeAt && r3 >= eyeAt[0] - pad && r3 <= eyeAt[0] + 2 + pad && c3 >= eyeAt[1] - pad && c3 <= eyeAt[1] + 2 + pad; };
        for (i2 = 0; i2 < nr; i2++) for (c2 = -rows[i2]; c2 <= rows[i2]; c2++) { if (inEye(i2, c2, 0) || (inEye(i2, c2, 1) && Math.abs(c2) < rows[i2])) continue; cells[key(i2, c2)] = Math.abs(c2) === rows[i2] ? 2 : 1; }
        tierEnd.forEach(function (te) { var hb = rows[te] + 1; if (!cells[key(te + 1, hb)]) { cells[key(te + 1, hb)] = 2; cells[key(te + 1, -hb)] = 2; } });   // лапи: кінці ярусу звисають
        cells[key(nr + 1, 0)] = 3;   // стовбур — вузький, під нижньою спідницею (рядок nr — лапи останнього ярусу)
        var X0 = function (c3) { return cx + (c3 - 0.5) * u; }, Y0 = function (r3) { return yT + r3 * u; }, sz = 0.88 * u, rx = ce === 'square' ? 0.12 * u : 0.34 * u, mods = [];
        Object.keys(cells).forEach(function (k3) { var pr = k3.split(':').map(Number); mods.push([pr[0], pr[1], cells[k3]]); });
        if (!cells[key(nr, 0)]) mods.push([nr, 0, 3]);
        var gar = (o.layers || []).filter(function (q) { return q.kind === 'garland'; })[0], kt2 = KITS[(gar && gar.kit) || l.kit || 'village'] || KITS.village, orn = [], dm = l.deco || 'balls';
        if (dm === 'balls') tierEnd.forEach(function (te, ti) { if (ti === 0) return; var hb = rows[te], k4 = 0;   // кульки: нижній ряд ярусу, через модуль від краю до серця, симетрично
          for (c2 = hb - 1; c2 >= 1; c2 -= 2) [c2, -c2].forEach(function (cc2) { if (!inEye(te, cc2, 1)) orn.push([te, cc2, kt2.col[(ti + k4++) % kt2.col.length]]); }); });
        var isO = {}; orn.forEach(function (q) { isO[key(q[0], q[1])] = 1; });
        function cell(q, fl3) { var x3 = X0(q[1]) + (u - sz) / 2, y3 = Y0(q[0]) + (u - sz) / 2;
          return ce === 'dot' ? '<circle cx="' + n(x3 + sz / 2) + '" cy="' + n(y3 + sz / 2) + '" r="' + n(sz * 0.5) + '"' + fl3 + '/>' : '<rect x="' + n(x3) + '" y="' + n(y3) + '" width="' + n(sz) + '" height="' + n(sz) + '" rx="' + n(rx) + '"' + fl3 + '/>'; }
        function eye(x3, y3, w3, fl3) { return '<rect x="' + n(x3) + '" y="' + n(y3) + '" width="' + n(w3) + '" height="' + n(w3) + '" rx="' + n(0.26 * w3) + '" fill="none" stroke-width="' + n(0.25 * w3) + '"' + fl3 + '/>'; }
        extra += lin('tacc', col.ring, '1', '1') + lin('tdeep', col.ring.map(function (h) { return mix(h, '#0B2A26', 0.34); }), '1', '1');
        var eyes = []; if (eyeAt) eyes.push([X0(eyeAt[1]) + 0.3 * u, Y0(eyeAt[0]) + 0.3 * u, 2.4 * u]);
        if (stt === 'eye') eyes.push([cx - 1.2 * u, yT - 2.9 * u, 2.4 * u]);
        var tg = '<g transform="translate(0 1.1)" filter="url(#sblur)" opacity=".32">' + mods.map(function (q) { return cell(q, ' fill="#000"'); }).join('') + eyes.map(function (e3) { return eye(e3[0], e3[1], e3[2], ' stroke="#000"'); }).join('') + '</g>';
        tg += mods.map(function (q) { return isO[key(q[0], q[1])] ? cell(q, ' fill="url(#tdeep)"') : cell(q, ' fill="url(#' + (q[2] === 1 ? 'tdeep' : 'tacc') + ')"'); }).join('');
        tg += eyes.map(function (e3) { return eye(e3[0], e3[1], e3[2], ' stroke="url(#tacc)"') + '<rect x="' + n(e3[0] + e3[2] * 0.33) + '" y="' + n(e3[1] + e3[2] * 0.33) + '" width="' + n(e3[2] * 0.34) + '" height="' + n(e3[2] * 0.34) + '" rx="' + n(e3[2] * 0.08) + '" fill="' + col.dot + '"/>'; }).join('');
        if (ce !== 'dot') tg += '<g fill="none" stroke="#fff" stroke-opacity=".42" stroke-width=".3">' + mods.filter(function (q) { return q[2] === 2; }).map(function (q) { var x3 = X0(q[1]) + (u - sz) / 2, y3 = Y0(q[0]) + (u - sz) / 2;   // блиск — лише світлий край силуету
          return '<path d="M' + n(x3 + 0.15 * u) + ' ' + n(y3 + sz * 0.6) + 'L' + n(x3 + 0.15 * u) + ' ' + n(y3 + 0.15 * u) + 'L' + n(x3 + sz * 0.6) + ' ' + n(y3 + 0.15 * u) + '"/>'; }).join('') + '</g>';
        orn.forEach(function (q) { var x3 = X0(q[1]) + u / 2, y3 = Y0(q[0]) + u / 2; tg += '<circle cx="' + n(x3) + '" cy="' + n(y3) + '" r="' + n(0.9 * u) + '" fill="' + q[2] + '" opacity=".28" filter="url(#sglow)"/>' +
          '<circle cx="' + n(x3) + '" cy="' + n(y3) + '" r="' + n(0.46 * u) + '" fill="url(#' + grad(q[2]) + ')"/>'; });
        if (dm === 'swag' && !gar) tierEnd.forEach(function (te, ti) { if (ti === 0) return; var ra = te - 1, Aa = [X0(-rows[ra]) + 0.4 * u, Y0(ra) + 0.45 * u], Bb = [X0(rows[te] + 1) - 0.4 * u, Y0(te) + 0.55 * u], j3, st5 = Math.max(3, Math.round(rows[te] * 1.2));
          var dpp = ''; for (j3 = 0; j3 <= 16; j3++) { var t3 = j3 / 16; dpp += (j3 ? 'L' : 'M') + n(Aa[0] + (Bb[0] - Aa[0]) * t3) + ' ' + n(Aa[1] + (Bb[1] - Aa[1]) * t3 + Math.sin(Math.PI * t3) * 0.9 * u); }
          tg += '<path d="' + dpp + '" fill="none" stroke="' + col.wire + '" stroke-width=".5" opacity=".9"/>';
          for (j3 = 1; j3 < st5; j3++) { var t4 = j3 / st5, lx = Aa[0] + (Bb[0] - Aa[0]) * t4, ly = Aa[1] + (Bb[1] - Aa[1]) * t4 + Math.sin(Math.PI * t4) * 0.9 * u, lc = ['#FFCF80', '#FF8A7A', '#FFF3C4'][(j3 + ti) % 3];
            tg += '<circle cx="' + n(lx) + '" cy="' + n(ly) + '" r="' + n(0.7 * u) + '" fill="' + lc + '" opacity=".35" filter="url(#sglow)"/><circle cx="' + n(lx) + '" cy="' + n(ly) + '" r="' + n(0.3 * u) + '" fill="' + lc + '"/>'; } });
        if (l.snow) mods.forEach(function (q) { if (q[2] === 3 || cells[key(q[0] - 1, q[1])] || isO[key(q[0], q[1])]) return; var x3 = X0(q[1]) + (u - sz) / 2, y3 = Y0(q[0]) + (u - sz) / 2;
          tg += '<rect x="' + n(x3 - 0.05 * u) + '" y="' + n(y3 - 0.1 * u) + '" width="' + n(sz + 0.1 * u) + '" height="' + n(0.36 * u) + '" rx="' + n(0.18 * u) + '" fill="#fff" opacity=".95"/>'; });
        if (stt === 'star') { var sx2 = cx, sy2 = yT - 1.0 * u, R1 = 1.05 * u, R2 = 0.45 * u, sp = '', a4;
          for (a4 = 0; a4 < 10; a4++) { var an4 = -Math.PI / 2 + a4 * Math.PI / 5, rr4 = a4 % 2 ? R2 : R1; sp += (a4 ? 'L' : 'M') + n(sx2 + rr4 * Math.cos(an4)) + ' ' + n(sy2 + rr4 * Math.sin(an4)); }
          tg += '<circle cx="' + n(sx2) + '" cy="' + n(sy2) + '" r="' + n(1.6 * u) + '" fill="' + col.star + '" opacity=".3" filter="url(#sglow)"/><path d="' + sp + 'Z" fill="' + col.star + '" stroke="' + mix(col.star, '#000000', 0.25) + '" stroke-width=".25" stroke-linejoin="round"/>'; }
        tree.push(tg);
      } else if (kd === 'sheen') {   // v17.1: відблиск скла — найнижче, під заметом і всім; малюнок ≡ плямі типового фону (25 % 0 %, еліпс 85 × 60 %)
        var shc = l.col || '#5FD6C2';
        extra += '<radialGradient id="ssheen" gradientUnits="userSpaceOnUse" cx="' + n(100 * (l.x == null ? 0.25 : l.x)) + '" cy="0" r="85" gradientTransform="translate(0 0) scale(1 .706)"><stop stop-color="' + shc +
          '" stop-opacity="' + n(l.a == null ? 0.42 : l.a) + '"/><stop offset=".62" stop-color="' + shc + '" stop-opacity="0"/></radialGradient>';
        back.push('<rect x="-10" y="-10" width="120" height="120" fill="url(#ssheen)"/>');
      } else if (kd === 'stars') {   // зимова ніч: зірки, іскри, місяць-серп у вільному куті (aurora — виключено з концепції)
        var gs = '', ii;
        for (ii = 0; ii < (l.n == null ? 16 : l.n); ii++) { var sx = 4 + 92 * rand(), sy = 3 + 35 * rand(), sr = [0.4, 0.55, 0.7][Math.floor(rand() * 3)];
          if (Math.hypot(sx - cx, sy - cy) < r + 5) continue; gs += '<circle cx="' + n(sx) + '" cy="' + n(sy) + '" r="' + sr + '" fill="' + col.star + '" opacity=".85"/>'; }
        (l.sparks || [[88, 32, 2.4], [14, 86, 1.8], [92, 60, 1.4]]).forEach(function (q) { var x = q[0], y2 = q[1], s = q[2];
          gs += '<path d="M' + n(x) + ' ' + n(y2 - s) + 'Q' + n(x + s * 0.18) + ' ' + n(y2 - s * 0.18) + ' ' + n(x + s) + ' ' + n(y2) + 'Q' + n(x + s * 0.18) + ' ' + n(y2 + s * 0.18) + ' ' + n(x) + ' ' +
            n(y2 + s) + 'Q' + n(x - s * 0.18) + ' ' + n(y2 + s * 0.18) + ' ' + n(x - s) + ' ' + n(y2) + 'Q' + n(x - s * 0.18) + ' ' + n(y2 - s * 0.18) + ' ' + n(x) + ' ' + n(y2 - s) + 'Z" fill="' + col.star + '"/>'; });
        var hatUp = (o.layers || []).some(function (q) { var da = n360((q.at == null ? -48 : q.at) - Math.atan2(20 - cy, 81 - cx) * 180 / Math.PI); return q.kind === 'hat' && Math.min(da, 360 - da) < 50; });
        var hid = hatUp && 87 - 5.5 < cx + r + 4;   // під шапкою нема місця (більша лупа) → місяця нема, ніж серп на обідку
        if (l.moon !== false && !hid) {   // серп = диск мінус зміщене коло, точки перетину рахуються (v2: дуга r < половини хорди — SVG розтягує радіус, w3.org SVG2 implnote)
          var mx = hatUp ? 87 : 81, my = hatUp ? 47 : 20, mr = hatUp ? 5.5 : 6.5, mk = mr / 6.5, dx = 2.6 * mk, dy = -1.6 * mk, r2 = 5.4 * mk, dm = Math.hypot(dx, dy), aa = (mr * mr - r2 * r2 + dm * dm) / (2 * dm), hh = Math.sqrt(mr * mr - aa * aa),
            px = mx + aa * dx / dm, py = my + aa * dy / dm, I1 = [px - hh * dy / dm, py + hh * dx / dm], I2 = [px + hh * dy / dm, py - hh * dx / dm], ha = l.halo == null ? 1 : l.halo;
          // гало менше й слабше (Konst v2: «надто сильне, засвічує обідок») і обрізане колом лупи + 4 — на обідок не лягає
          if (ha) gs += '<g clip-path="url(#sout)"><circle cx="' + mx + '" cy="' + my + '" r="' + n(mr * 1.45) + '" fill="' + col.moon[0] + '" opacity="' + n(0.13 * ha) + '" filter="url(#sglow)"/></g>';
          gs += '<path d="M' + pt(I1) + 'A' + mr + ' ' + mr + ' 0 1 1 ' + pt(I2) + 'A' + r2 + ' ' + r2 + ' 0 0 0 ' + pt(I1) + 'Z" fill="url(#smoon)"/>'; }
        top.push(gs);
      }
    });
    var defs = '<defs>' + SYMBOLS.replace(/__SOCKET__/g, col.socket) + '<filter id="sblur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.1"/></filter>' +
      '<filter id="sglow" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="1.6"/></filter>' +
      lin('shat', col.hat) + lin('sfur', col.fur, '0') + lin('ssnow', col.snow) + lin('sice', col.ice) +
      col.drift.map(function (c, i) { return lin('sdr' + i, c, '0'); }).join('') + lin('smoon', col.moon, '1', '1') + extra +
      '<clipPath id="sglass"><circle cx="' + n(cx) + '" cy="' + n(cy) + '" r="' + n(r - 2.4) + '"/></clipPath>' +
      '<clipPath id="sringo"><path clip-rule="evenodd" d="M-60 -60H160V160H-60Z M' + n(cx - r - 2) + ' ' + n(cy) + 'a' + n(r + 2) + ' ' + n(r + 2) + ' 0 1 0 ' + n(2 * (r + 2)) + ' 0a' + n(r + 2) + ' ' + n(r + 2) + ' 0 1 0 ' + n(-2 * (r + 2)) + ' 0Z"/></clipPath>' +   // ring: зад витка — лише за зовнішнім краєм обідка
      '<clipPath id="sring"><path clip-rule="evenodd" d="M-60 -60H160V160H-60Z M' + n(cx - r + 2) + ' ' + n(cy) + 'a' + n(r - 2) + ' ' + n(r - 2) + ' 0 1 0 ' + n(2 * (r - 2)) + ' 0a' + n(r - 2) + ' ' + n(r - 2) + ' 0 1 0 ' + n(-2 * (r - 2)) + ' 0Z"/></clipPath>' +
      '<clipPath id="sout"><path clip-rule="evenodd" d="M-60 -60H160V160H-60Z M' + n(cx - r - 4) + ' ' + n(cy) + 'a' + n(r + 4) + ' ' + n(r + 4) + ' 0 1 0 ' + n(2 * (r + 4)) + ' 0a' +
      n(r + 4) + ' ' + n(r + 4) + ' 0 1 0 ' + n(-2 * (r + 4)) + ' 0Z"/></clipPath></defs>';
    function svg(parts) { parts = parts.filter(Boolean); return parts.length ? '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="' + vb + '">' + defs + parts.join('') + '</svg>' : ''; }
    return { under: svg(back.concat(under)), glass: svg(glass), top: svg(top), tree: svg(tree), info: info };   // tree — замість гліфа (pwa_icon кладе його на місце SVG гліфа)
  }
  root.LensSeason = { render: render, COL: COL, KINDS: KINDS, KITS: KITS };
})(typeof window !== 'undefined' ? window : globalThis);
