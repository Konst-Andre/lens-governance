/* живе доки: продукти Lens мають сезонні іконки (QRL-27). Дім — lens-governance:tools/claude-code/; вантажать: pwa_icon.py (кадр PNG
   через Chromium) і Lab-конструктор продукту (важелі наживо) — один рушій, прев'ю ≡ файлу за будовою (Konst 19.12.2026, 💡 «конструктор
   іконки — сам наряджаю, як оформлення», прийнято з підсиленням).
   Рушій сезонних прикрас іконки — БІБЛІОТЕКА АСЕТІВ (v3, Konst 19.12: «чим більше асетів, тим краще — як Lego»): кожна прикраса рахується
   від геометрії лупи deco (cx · cy · r · deg · w), не малюється на око. Координати кадру 0..100; mask — стиснуто до центру множником k.
   LensSeason.render({deco, glyphHalf, layers, seed, colors, k}) → {under, glass, top}: SVG-рядки під лупою · у склі під гліфом · над усім.
   Шари й важелі (усе — значення, не код; нема — типове):
     hat      {at, size, lean, h}
     snowcap  {style: icicles|crust|fern, from, to, icicles: 0..2 (густота)}            — іній
     garland  {mode: rim|wrap|weave|ring, kit: own|village|ice, kit2, mix 0..1 (частка kit2), n (усього ламп), lamp, turns, span, sag, wig, arc, at}
     drift    {style: waves|soft|hill, y, amp}                                          — замет
     snow     {n, flakes, big, size}                                                    — дрібний сніг · кристали · великі
     globe    {n, flakes, shine}                                                        — снігова куля в склі
     stars    {n, moon, halo}                                                           — зимова ніч
   Детермінізм: випадкове — лише з seed, СВІЙ ПОТІК НА ШАР (seed × kind × номер шару; Sol v2 №6 — новий шар не зсуває сніг);
   mulberry32 з Math.imul — однаково в усіх рушіях JS (github.com/bryc/code «PRNGs.md», 19.12.2026); числа — 2 знаки.
   Сніжинка-кристал — 6 променів через 60° з міткою в центрі, мало товстих штрихів (практика: Lucide «snowflake», Aspose «How to draw a
   snowflake in SVG», 19.12.2026). Лампи — набори «Оформлення» сайту QR Lens (`QR-Lens:tools/QR_Lens_template_v2.html` KIT_SYMBOLS):
   «Село» — лампа · дзвіночок · зірка (Fluent UI Emoji Flat, MIT), «Крижана грань» — куля · сніжинка · зірка (Twemoji, CC-BY 4.0);
   «Своє» — 4 форми, як на сайті. */
(function (root) {
  'use strict';
  var COL = {
    hat: ['#E27B8E', '#C2445E', '#952B47'], fur: ['#FFFFFF', '#EDF7F6', '#B2D2D7'], snow: ['#FFFFFF', '#E5F5F7', '#A7CCD5'],
    drift: [['#C9E3EC', '#9CC6D6'], ['#E3F2F7', '#B4D5E1'], ['#FBFEFF', '#A9C9D4']], ice: ['#FFFFFF', '#CFEFF6', '#8FC6D6'],
    wire: '#2F5D55', socket: '#8FA3A1', star: '#F6E3A6', moon: ['#FFF6D8', '#F6E3A6', '#D9B865'], flake: '#FFFFFF'
  };
  var KITS = {   // форми й кольори наборів ламп; форма — цикл довжини форм, колір — цикл 4 зі зсувом (пара не повторюється поруч)
    own: { forms: ['drop', 'ball', 'crystal', 'icicle'], col: ['#FF8A7A', '#FFCF80', '#8FF0DC', '#9FD4FF'] },
    village: { forms: ['ss-bulb', 'ss-bell', 'ss-star'], col: ['#E0566C', '#F0BE4E', '#93CDF0', '#F8EED6'] },
    ice: { forms: ['ball', 'ss-flake', 'ss-tstar'], col: ['#EEF0F6', '#C2B2EE', '#8CC1F0', '#EFDCAD'] }
  };
  var SYMBOLS = '<symbol id="ss-bulb" viewBox="0 0 32 32"><g transform="rotate(180 16 16)"><path d="M17.6512 22.27H13.7612C12.9712 22.27 12.3212 22.91 12.3312 23.7V27.59C12.3312 28.38 12.9712 29.02 13.7612 29.02H14.0093C14.3418 29.6109 14.9749 30.01 15.7012 30.01C16.4275 30.01 17.0605 29.6109 17.393 29.02H17.6512C18.4412 29.02 19.0812 28.38 19.0812 27.59V23.7C19.0812 22.91 18.4412 22.27 17.6512 22.27Z" fill="__SOCKET__"/> <path d="M18.1611 23.13C18.4011 23.13 18.5911 22.95 18.6111 22.72C18.6811 21.86 19.0511 19.77 21.0711 17.53C22.9611 16.04 24.2111 13.78 24.3611 11.22C24.3811 10.98 24.3911 10.82 24.3911 10.72V10.71V10.7C24.3911 10.65 24.3911 10.62 24.3911 10.62C24.3311 5.84 20.4611 2 15.6911 2C10.9211 2 7.05111 5.84 7.00111 10.6C7.00111 10.6 6.99111 10.84 7.03111 11.24C7.19111 13.78 8.43111 16.03 10.3211 17.52C12.3411 19.77 12.7411 21.86 12.8111 22.72C12.8311 22.95 13.0211 23.13 13.2611 23.13H18.1611Z" fill="currentColor"/> <path d="M15.7011 10.7C17.3211 10.7 18.6411 12.01 18.6611 13.63V13.71C18.6611 13.74 18.6611 13.78 18.6511 13.84C18.6011 14.68 18.1911 15.47 17.5311 15.99L17.4611 16.04L17.4011 16.1C16.3011 17.32 16.0711 20.42 16.0311 22.12H15.3811C15.3311 20.42 15.0911 17.32 13.9911 16.1L13.9311 16.04L13.8611 15.99C13.2011 15.47 12.7911 14.69 12.7411 13.82C12.7411 13.78 12.7311 13.75 12.7311 13.73V13.64C12.7611 12.02 14.0911 10.7 15.7011 10.7ZM15.7011 9.69995C13.5311 9.69995 11.7611 11.45 11.7411 13.62C11.7411 13.62 11.7411 13.73 11.7511 13.91C11.8211 15.07 12.3911 16.09 13.2511 16.77C14.4511 18.11 14.3911 23.13 14.3911 23.13H17.0311C17.0311 23.13 16.9511 18.11 18.1611 16.78C19.0211 16.1 19.5911 15.07 19.6611 13.9C19.6711 13.79 19.6711 13.72 19.6711 13.67C19.6711 13.65 19.6711 13.63 19.6711 13.63C19.6411 11.45 17.8811 9.69995 15.7011 9.69995Z" fill="currentColor"/> <path d="M19.1674 25.0525C19.4394 25.0049 19.6213 24.7458 19.5737 24.4738C19.526 24.2018 19.2669 24.0199 18.9949 24.0675L12.2549 25.2475C11.9829 25.2951 11.801 25.5542 11.8486 25.8262C11.8963 26.0983 12.1554 26.2801 12.4274 26.2325L19.1674 25.0525ZM19.1178 27.2025C19.3897 27.1546 19.5714 26.8954 19.5236 26.6234C19.4757 26.3514 19.2165 26.1698 18.9445 26.2176L12.2945 27.3876C12.0225 27.4355 11.8408 27.6947 11.8887 27.9667C11.9365 28.2386 12.1958 28.4203 12.4678 28.3725L19.1178 27.2025Z" fill="__SOCKET__"/> <path d="M13.7912 5.43997C12.6812 7.35997 13.2412 9.75997 15.0412 10.79C16.8412 11.82 19.1912 11.11 20.3012 9.18997C21.4112 7.26997 20.8512 4.86997 19.0512 3.83997C17.2512 2.80997 14.9012 3.51997 13.7912 5.43997Z" fill="#fff" fill-opacity=".6"/></g></symbol><symbol id="ss-bell" viewBox="0 0 32 32"><path d="M12.5 27.5C12.9484 28.9419 14.3375 30 16 30C17.6625 30 19.0516 28.9419 19.5 27.5H12.5Z" fill="__SOCKET__"/> <path d="M16 6.55C15.31 6.55 14.75 5.99 14.75 5.3V3.25C14.75 2.56 15.31 2 16 2C16.69 2 17.25 2.56 17.25 3.25V5.3C17.25 5.99 16.69 6.55 16 6.55Z" fill="__SOCKET__"/> <path d="M27.6 22.8428C26.64 22.0702 26.06 20.9164 25.82 19.6923L24.09 10.7926C23.32 6.8495 19.94 4.01003 16 4C12.06 4.01003 8.68 6.8495 7.91 10.7926L6.18 19.6923C5.94 20.9164 5.36 22.0702 4.4 22.8428C3.55 23.5351 3 24.5886 3 25.7926V27.0268C3 27.5686 3.43 28 3.95 28H16H28.05C28.58 28 29 27.5686 29 27.0268V25.7926C29 24.5886 28.45 23.5351 27.6 22.8428Z" fill="currentColor"/></symbol><symbol id="ss-star" viewBox="0 0 32 32"><path d="M18.6992 4.62713L20.9469 8.93616C21.288 9.57602 21.9102 10.0259 22.6326 10.1259L27.3788 10.7758C29.9175 11.1257 30.9008 14.255 29.0244 15.9946L25.7733 18.9939C25.2114 19.5138 24.9505 20.2836 25.091 21.0334L25.8837 25.4324C26.3252 27.8819 23.7765 29.7915 21.5389 28.6717L17.0034 26.4222C16.3713 26.1123 15.6287 26.1123 14.9966 26.4222L10.4611 28.6717C8.22347 29.7815 5.67477 27.8819 6.11628 25.4324L6.90898 21.0334C7.04946 20.2836 6.78857 19.5138 6.22665 18.9939L2.97556 15.9946C1.09916 14.265 2.08251 11.1257 4.62118 10.7758L9.36737 10.1259C10.0898 10.0259 10.722 9.58601 11.0531 8.93616L13.3008 4.62713C14.4447 2.45762 17.5653 2.45762 18.6992 4.62713Z" fill="currentColor"/></symbol><symbol id="ss-flake" viewBox="0 0 36 36"><path fill="currentColor" d="M19 27.586V8.415l4.828-4.829s.707-.707 0-1.415c-.707-.707-1.414 0-1.414 0L19 5.586V1s0-1-1-1-1 1-1 1v4.586l-3.414-3.415s-.707-.707-1.414 0c-.707.708 0 1.415 0 1.415L17 8.415v19.171l-4.828 4.828s-.707.707 0 1.414 1.414 0 1.414 0L17 30.414V35s0 1 1 1 1-1 1-1v-4.586l3.414 3.414s.707.707 1.414 0 0-1.414 0-1.414L19 27.586z"/><path fill="currentColor" d="M34.622 20.866c-.259-.966-1.225-.707-1.225-.707l-6.595 1.767-16.603-9.586-1.767-6.595s-.259-.966-1.225-.707C6.24 5.297 6.5 6.263 6.5 6.263l1.25 4.664-3.972-2.294s-.866-.5-1.366.366c-.5.866.366 1.366.366 1.366l3.971 2.293-4.664 1.249s-.967.259-.707 1.225c.259.967 1.225.708 1.225.708l6.596-1.767 16.603 9.586 1.767 6.596s.259.966 1.225.707c.966-.26.707-1.225.707-1.225l-1.25-4.664 3.972 2.293s.867.5 1.367-.365c.5-.867-.367-1.367-.367-1.367l-3.971-2.293 4.663-1.249c0-.001.966-.26.707-1.226z"/><path fill="currentColor" d="M33.915 13.907l-4.664-1.25 3.972-2.293s.867-.501.367-1.367c-.501-.867-1.367-.366-1.367-.366l-3.971 2.292 1.249-4.663s.259-.966-.707-1.225c-.966-.259-1.225.707-1.225.707l-1.767 6.595-16.604 9.589-6.594-1.768s-.966-.259-1.225.707c-.26.967.707 1.225.707 1.225l4.663 1.249-3.971 2.293s-.865.501-.365 1.367c.5.865 1.365.365 1.365.365l3.972-2.293-1.25 4.663s-.259.967.707 1.225c.967.26 1.226-.706 1.226-.706l1.768-6.597 16.604-9.585 6.595 1.768s.966.259 1.225-.707c.255-.967-.71-1.225-.71-1.225z"/></symbol><symbol id="ss-tstar" viewBox="0 0 36 36"><path fill="currentColor" d="M27.287 34.627c-.404 0-.806-.124-1.152-.371L18 28.422l-8.135 5.834c-.693.496-1.623.496-2.312-.008-.689-.499-.979-1.385-.721-2.194l3.034-9.792-8.062-5.681c-.685-.505-.97-1.393-.708-2.203.264-.808 1.016-1.357 1.866-1.363L12.947 13l3.179-9.549c.268-.809 1.023-1.353 1.874-1.353.851 0 1.606.545 1.875 1.353L23 13l10.036.015c.853.006 1.606.556 1.867 1.363.263.81-.022 1.698-.708 2.203l-8.062 5.681 3.034 9.792c.26.809-.033 1.695-.72 2.194-.347.254-.753.379-1.16.379z"/></symbol>';
  var KINDS = ['hat', 'snowcap', 'garland', 'drift', 'snow', 'globe', 'stars'];
  var LENS = { hat: 1, snowcap: 1, garland: 1, globe: 1 };   // шари, що рахуються від лупи — без deco не малюються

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
    var lampGrad = {}, gid = 0, under = [], glass = [], top = [], extra = '';
    function grad(c) { if (!lampGrad[c]) { lampGrad[c] = 'sl' + (gid++);
      extra += '<radialGradient id="' + lampGrad[c] + '" cx=".35" cy=".3" r=".75"><stop stop-color="#FFFFFF"/><stop offset=".35" stop-color="' + c +
        '"/><stop offset="1" stop-color="' + mix(c, '#000000', 0.35) + '"/></radialGradient>'; } return lampGrad[c]; }

    // ── лампа: патрон у точці (x, y), тіло висить донизу (гравітація); i — номер, spec — {kit, kit2, mix}
    function lamp(x, y, i, m, spec) {   // spec.second[i] — лампа з другого набору; spec.cnt — свій лічильник форм на набір (Sol v5 №6)
      var kn = spec.second[i] ? spec.kit2 : spec.kit, kt = KITS[kn] || KITS.own, ii = spec.cnt[kn] = (spec.cnt[kn] || 0) + 1, j0 = ii - 1;
      var f = kt.forms[j0 % kt.forms.length], c = kt.col[(j0 + Math.floor(j0 / kt.forms.length)) % 4], g = grad(c);
      var s = '<circle cx="' + n(x) + '" cy="' + n(y + 3 * m) + '" r="' + n(4 * m) + '" fill="' + c + '" opacity=".38" filter="url(#sglow)"/>';
      if (f.indexOf('ss-') === 0) { var w = 6.2 * m;   // символ набору: висить від верху рамки
        return s + '<use href="#' + f + '" xlink:href="#' + f + '" x="' + n(x - w / 2) + '" y="' + n(y - 0.2 * m) + '" width="' + n(w) + '" height="' + n(w) + '" style="color:' + c + '"/>'; }
      s += '<rect x="' + n(x - 0.9 * m) + '" y="' + n(y - 0.3) + '" width="' + n(1.8 * m) + '" height="' + n(1.5 * m) + '" rx=".4" fill="' + col.socket + '"/>';
      var t = y + 1.1 * m, X = function (v) { return n(x + v * m); }, Y = function (v) { return n(t + v * m); }, fl = ' fill="url(#' + g + ')"';
      if (f === 'ball') s += '<circle cx="' + n(x) + '" cy="' + Y(2.4) + '" r="' + n(2.4 * m) + '"' + fl + '/>';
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
    function wire(dp, op) { return '<path d="' + dp + '" fill="none" stroke="' + col.wire + '" stroke-width=".95" stroke-linecap="round" stroke-linejoin="round" opacity="' + (op || 1) + '"/>'; }
    function wireTop(ps) { var dp = path(ps); return '<path d="' + dp + '" fill="none" stroke="#000" stroke-opacity=".28" stroke-width="1.3" filter="url(#sblur)" transform="translate(0 1.1)"/>' + wire(dp) +
      '<path d="' + dp + '" fill="none" stroke="#fff" stroke-opacity=".33" stroke-width=".3" transform="translate(-.2 -.25)"/>'; }
    // ── провис з пружністю: кубічна дуга B→A з провисом sag + хвиля wig поперек (нуль на кінцях) — «лоза», не «борода» (Konst v2)
    function drape(B, A, sag, wig, waves) { var C1 = [B[0] - 5, B[1] + sag], C2 = [A[0] + 7, A[1] + sag * 0.9], ps = [], j, N = 60;
      for (j = 0; j <= N; j++) { var t = j / N, q = 1 - t, x = q * q * q * B[0] + 3 * q * q * t * C1[0] + 3 * q * t * t * C2[0] + t * t * t * A[0],
        y = q * q * q * B[1] + 3 * q * q * t * C1[1] + 3 * q * t * t * C2[1] + t * t * t * A[1];
        var dx = 3 * q * q * (C1[0] - B[0]) + 6 * q * t * (C2[0] - C1[0]) + 3 * t * t * (A[0] - C2[0]), dy = 3 * q * q * (C1[1] - B[1]) + 6 * q * t * (C2[1] - C1[1]) + 3 * t * t * (A[1] - C2[1]),
          L = Math.hypot(dx, dy) || 1, wv = wig * Math.sin(2 * Math.PI * waves * t) * Math.sin(Math.PI * t);
        ps.push([x - dy / L * wv, y + dx / L * wv]); }
      return ps; }
    function spaced(ps, cnt) { var out = [], j; for (j = 0; j < cnt; j++) out.push(ps[Math.round((j + 0.7) / (cnt + 0.4) * (ps.length - 1))]); return out; }   // лампи рівно по довжині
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
      if (kd === 'hat') {   // кант — сектор кільця по обідку з ЗАОКРУГЛЕНИМИ кінцями (Konst v1: «кути надто гострі»), купол, помпон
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
          var ic = '', dens = l.icicles == null ? 1 : l.icicles;
          if (st === 'icicles' && dens > 0) { var base = [[-140, 4.5], [-122, 6.5], [-104, 4], [-72, 5.5], [-54, 3.5], [-38, 5]];
            if (dens > 1) base = base.concat([[-131, 3], [-113, 5], [-88, 3.5], [-63, 4.5], [-46, 2.8]]);
            base.filter(function (q) { return q[0] > b0 + 6 && q[0] < b1 - 6; }).forEach(function (q) {
              var p0 = P(q[0], rin + 0.8), w = 1.1 + q[1] * 0.12, ln = q[1] * (0.85 + 0.3 * rand());
              ic += '<path d="M' + n(p0[0] - w) + ' ' + n(p0[1]) + 'Q' + n(p0[0] - w * 0.6) + ' ' + n(p0[1] + ln * 0.6) + ' ' + n(p0[0]) + ' ' + n(p0[1] + ln) + 'Q' + n(p0[0] + w * 0.5) + ' ' +
                n(p0[1] + ln * 0.6) + ' ' + n(p0[0] + w) + ' ' + n(p0[1]) + 'Z" fill="url(#sice)" stroke="' + col.ice[2] + '" stroke-opacity=".5" stroke-width=".3"/>'; }); }
          var gr = '';   // кірка: крупинки льоду по гребеню
          if (st === 'crust') for (i = 2; i < NN - 1; i += 2) { var gp = out[i], rr = 0.55 + 0.5 * rand();
            gr += '<circle cx="' + n(gp[0] + (rand() - 0.5)) + '" cy="' + n(gp[1] - 0.3) + '" r="' + n(rr) + '" fill="#fff" stroke="' + col.ice[2] + '" stroke-opacity=".6" stroke-width=".25"/>'; }
          top.push('<path d="' + dd + '" fill="#000" opacity=".3" filter="url(#sblur)" transform="translate(0 1.4)"/>' + ic + '<path d="' + dd + '" fill="url(#ssnow)" stroke="' + col.snow[2] +
            '" stroke-opacity=".55" stroke-width=".35"/>' + gr + '<path d="M' + pt(P(b0 + 10, r + hi * 0.9 + 0.4)) + 'A' + n(r + 3) + ' ' + n(r + 3) + ' 0 0 1 ' + pt(P(Math.max(b0 + 12, -95), r + hi * 0.9 + 1)) +
            '" fill="none" stroke="#fff" stroke-width=".9" stroke-linecap="round" opacity=".9"/>');
        } else {   // папороть: від внутрішнього краю скла до центру, лише там, де до гліфа є місце (room ≥ 6)
          var fs = '', ri2 = r - 2.6, fa;
          for (fa = b0; fa <= b1; fa += 9) { var cs = Math.max(Math.abs(Math.cos(fa * Math.PI / 180)), Math.abs(Math.sin(fa * Math.PI / 180))), room = ri2 - (gl + 1.5) / cs;
            if (room < 6) continue; var ln2 = Math.min(room - 0.5, 6 + 4 * rand()), p1 = P(fa, ri2), dir = (fa + 180) * Math.PI / 180 + (rand() - 0.5) * 0.5;
            var dx2 = Math.cos(dir), dy2 = Math.sin(dir), q2, sp = 'M' + pt(p1) + 'l' + n(dx2 * ln2) + ' ' + n(dy2 * ln2);
            for (q2 = 1.5; q2 < ln2 - 0.6; q2 += 1.5) { var bb = [p1[0] + dx2 * q2, p1[1] + dy2 * q2], lf = (ln2 - q2) * 0.38;
              [-1, 1].forEach(function (sg) { var a3 = dir + sg * 0.9; sp += 'M' + pt(bb) + 'l' + n(Math.cos(a3) * lf) + ' ' + n(Math.sin(a3) * lf); }); }
            fs += sp; }
          glass.push('<g clip-path="url(#sglass)"><path d="' + fs + '" stroke="#fff" stroke-width=".55" stroke-linecap="round" fill="none" opacity=".7"/></g>');
          top.push('<path d="M' + pt(P(b0, r + 1.2)) + 'A' + n(r + 1.2) + ' ' + n(r + 1.2) + ' 0 0 1 ' + pt(P(b1, r + 1.2)) + '" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" opacity=".75"/>');
        }
      } else if (kd === 'garland') {   // rim — лоза на муфті + провис до обідка · wrap — обкручена муфта, кінець звисає петлею · weave — з муфти обвиває обідок дугою · ring — вінок по всьому обідку
        var mode = l.mode || 'rim', s0 = r + 2.5, R = hw + 0.7, m = l.lamp || 1.35, j, g = '', N = 90, seg = [];
        var spec = { kit: l.kit || 'own', kit2: l.kit2 || l.kit || 'own', cnt: {}, second: [] }, ln0 = d.len == null ? 15 * Math.SQRT2 : d.len;
        var span = Math.min(l.span == null ? 15 : l.span, r + 0.5 + ln0 - 3 - s0), tw = l.turns == null ? (mode === 'wrap' ? 3.5 : 2.5) : l.turns;   // wrap ≤ 15: далі кінець петлі виходить за кадр (перевірка аркуша v3)
        if (mode !== 'ring') for (j = 0; j <= N; j++) { var u = j / N, th = Math.PI * 2 * (mode === 'weave' ? 2.5 : tw) * u - Math.PI / 2; seg.push({ p: H(s0 + span * u, R * Math.cos(th)), f: Math.sin(th) > 0 }); }
        if (mode === 'weave' || mode === 'ring') {   // виток навколо обідка: φ — кут на обідку, θ — фаза; перед — над обідком, зад — під лупою
          var Rr = 3.3, f0 = mode === 'ring' ? -90 : adeg + 10, f1 = mode === 'ring' ? 270 : adeg + 10 + (l.arc == null ? 130 : l.arc);
          var wt = l.turns == null ? (mode === 'ring' ? 14 : 6) : l.turns, M2 = mode === 'ring' ? 360 : 200, rs = [];
          for (j = 0; j <= M2; j++) { var uu = j / M2, ph = f0 + (f1 - f0) * uu, tt = Math.PI * 2 * wt * uu; rs.push({ p: P(ph, r + Rr * Math.cos(tt)), f: Math.sin(tt) > 0 }); }
          seg = mode === 'weave' ? seg.reverse().concat(rs) : rs;
        }
        var sp2 = split(seg), nl = l.n == null ? (mode === 'ring' ? 7 : 5) : l.n, sag = l.sag == null ? 14 : l.sag, wig = l.wig == null ? 1.6 : l.wig;
        under.push(sp2.back.map(function (gg) { return wire(path(gg.pts), 0.85); }).join(''));
        g += sp2.front.map(function (gg) { return wireTop(gg.pts); }).join('');
        var cand = [];   // кандидати місць ламп у порядку пріоритету; далі — відбір з мінімальною відстанню центрів і загальне n (Sol v5 №6: було «n + витки» і злипання)
        if (mode === 'rim') { var A = P(l.at == null ? 150 : l.at, r), dp = drape(H(s0, 0), A, sag, wig, 2.5);
          g += wireTop(dp) + clamp(A); cand = cand.concat(spaced(dp, nl + 2)); }
        if (mode === 'wrap') { var E = H(s0 + span, R * Math.cos(Math.PI * 2 * tw - Math.PI / 2)), lp = drape(E, H(s0 + span * 0.2, -R), sag * 0.75, wig * 0.7, 1.5);   // петля: кінець звисає й повертається до муфти
          g += wireTop(lp); cand = cand.concat(spaced(lp, nl + 2)); }
        sp2.front.forEach(function (gg) { var q = gg.pts[Math.floor(gg.pts.length / 2)], an2 = Math.atan2(q[1] - cy, q[0] - cx), out2 = Math.hypot(q[0] - cx, q[1] - cy) > r - 0.5;
          if (mode === 'rim' || mode === 'wrap') cand.push(q.concat([0.8]));
          else if (out2 && Math.sin(an2) > -0.2) cand.push(q); });   // обідок: лише нижня половина й боки — згори лампа висіла б у скло, на гліф
        var DM = 7 * m, pick = [];
        cand.forEach(function (q) { if (pick.length < nl && pick.every(function (p2) { return Math.hypot(q[0] - p2[0], q[1] - p2[1]) >= DM * Math.max(q[2] || 1, p2[2] || 1); })) pick.push(q); });
        var k2 = l.kit2 ? Math.round(pick.length * (l.mix == null ? 0.5 : l.mix)) : 0;   // частка другого набору — round(n·p) місць, рівно по дроту
        pick.forEach(function (q, ii) { spec.second.push(k2 > 0 && Math.floor((ii + 1) * k2 / pick.length) > Math.floor(ii * k2 / pick.length)); });
        pick.forEach(function (q, ii) { g += lamp(q[0], q[1], ii, m * (q[2] || 1), spec); });
        top.push(g);
      } else if (kd === 'drift') {   // замет: waves — три хвилі · soft — дві пологі · hill — горб під ручкою (лупа «встромлена» в сніг); низ холодний — видно на білих шпалерах
        var st2 = l.style || 'waves', y = l.y == null ? 88 : l.y, am = l.amp == null ? 1 : l.amp, w2 = '', wv;
        if (st2 === 'soft') wv = [[y - 1, -2, 4, 0], [y + 4, 2, -3, 2]];
        else if (st2 === 'hill') wv = [[y + 2, 3, -3, 0], [y + 5, -2, 3, 2]];
        else wv = [[y - 3, -5, 8, 0], [y + 1, 4, -6, 1], [y + 5, -3, 5, 2]];
        wv.forEach(function (q, ii) {
          var a = q[1] * am, b = q[2] * am, e = 'M-6 ' + n(q[0] + a * 0.3) + 'C14 ' + n(q[0] + a) + ' 30 ' + n(q[0] - b * 0.4) + ' 48 ' + n(q[0]) + 'S80 ' + n(q[0] + b) + ' 106 ' + n(q[0] - 1), last = ii === wv.length - 1;
          w2 += '<path d="' + e + 'L106 108L-6 108Z" fill="#0A2830" opacity=".28" filter="url(#sblur)" transform="translate(0 -1.2)"/><path d="' + e + 'L106 108L-6 108Z" fill="url(#sdr' + q[3] + ')"/>' +
            '<path d="' + e + '" fill="none" stroke="#fff" stroke-width="' + (last ? 1.1 : 0.7) + '" opacity="' + (last ? 0.95 : 0.7) + '"/>'; });
        if (st2 === 'hill') { var hx = H(r + 18, 0), hb = 'M' + n(hx[0] - 26) + ' 108C' + n(hx[0] - 18) + ' ' + n(hx[1] + 3) + ' ' + n(hx[0] - 6) + ' ' + n(hx[1] - 4) + ' ' + n(hx[0] + 4) + ' ' + n(hx[1] - 3) +
            'S' + n(hx[0] + 20) + ' ' + n(hx[1] + 4) + ' 108 ' + n(hx[1] + 2) + 'L108 108Z';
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
      } else if (kd === 'stars') {   // зимова ніч: зірки, іскри, місяць-серп у вільному куті (aurora — виключено з концепції)
        var gs = '', ii;
        for (ii = 0; ii < (l.n == null ? 16 : l.n); ii++) { var sx = 4 + 92 * rand(), sy = 3 + 35 * rand(), sr = [0.4, 0.55, 0.7][Math.floor(rand() * 3)];
          if (Math.hypot(sx - cx, sy - cy) < r + 5) continue; gs += '<circle cx="' + n(sx) + '" cy="' + n(sy) + '" r="' + sr + '" fill="' + col.star + '" opacity=".85"/>'; }
        (l.sparks || [[88, 32, 2.4], [14, 86, 1.8], [92, 60, 1.4]]).forEach(function (q) { var x = q[0], y2 = q[1], s = q[2];
          gs += '<path d="M' + n(x) + ' ' + n(y2 - s) + 'Q' + n(x + s * 0.18) + ' ' + n(y2 - s * 0.18) + ' ' + n(x + s) + ' ' + n(y2) + 'Q' + n(x + s * 0.18) + ' ' + n(y2 + s * 0.18) + ' ' + n(x) + ' ' +
            n(y2 + s) + 'Q' + n(x - s * 0.18) + ' ' + n(y2 + s * 0.18) + ' ' + n(x - s) + ' ' + n(y2) + 'Q' + n(x - s * 0.18) + ' ' + n(y2 - s * 0.18) + ' ' + n(x) + ' ' + n(y2 - s) + 'Z" fill="' + col.star + '"/>'; });
        if (l.moon !== false) {   // серп = диск мінус зміщене коло, точки перетину рахуються (v2: дуга r < половини хорди — SVG розтягує радіус, w3.org SVG2 implnote)
          var mx = 81, my = 20, mr = 6.5, dx = 2.6, dy = -1.6, r2 = 5.4, dm = Math.hypot(dx, dy), aa = (mr * mr - r2 * r2 + dm * dm) / (2 * dm), hh = Math.sqrt(mr * mr - aa * aa),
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
      '<clipPath id="sout"><path clip-rule="evenodd" d="M-60 -60H160V160H-60Z M' + n(cx - r - 4) + ' ' + n(cy) + 'a' + n(r + 4) + ' ' + n(r + 4) + ' 0 1 0 ' + n(2 * (r + 4)) + ' 0a' +
      n(r + 4) + ' ' + n(r + 4) + ' 0 1 0 ' + n(-2 * (r + 4)) + ' 0Z"/></clipPath></defs>';
    function svg(parts) { parts = parts.filter(Boolean); return parts.length ? '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="' + vb + '">' + defs + parts.join('') + '</svg>' : ''; }
    return { under: svg(under), glass: svg(glass), top: svg(top) };
  }
  root.LensSeason = { render: render, COL: COL, KINDS: KINDS, KITS: KITS };
})(typeof window !== 'undefined' ? window : globalThis);
