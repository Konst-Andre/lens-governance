/* живе доки: продукти Lens мають сезонні іконки (QRL-27). Дім — lens-governance:tools/claude-code/; вантажать: pwa_icon.py (кадр PNG
   через Chromium) і Lab-конструктор продукту (важелі наживо) — один рушій, прев'ю ≡ файлу за будовою (Konst 19.12.2026, 💡 «конструктор
   іконки — сам наряджаю, як оформлення», прийнято з підсиленням).
   Рушій сезонних прикрас іконки: кожна прикраса рахується від геометрії лупи deco (cx · cy · r · deg · w), не малюється на око
   (Konst 19.12: «шапка скошена, гірлянда відчепилась від лупи»). Координати кадру 0..100; mask — стиснуто до центру множником k.
   LensSeason.render({deco, glyphHalf, layers, seed, colors, k}) → {under, glass, top}: SVG-рядки під лупою · у склі під гліфом · над усім.
   Шари: hat {at, size, lean, h} · snowcap {from, to} · garland {at, sag, n, lamp, turns, span} · drift {y} · snow {n} · globe {n} ·
   stars {n, moon}. Детермінізм: випадкове — лише з seed (mulberry32 з Math.imul — однаково в усіх рушіях JS: github.com/bryc/code
   «PRNGs.md», 19.12.2026), числа — 2 знаки. Гірлянда-лоза: спіраль навколо ручки, задні витки — під ручкою, передні — над (своя
   техніка 2.5D; практики не знайшов — запити «SVG helix · front/back occlusion», 19.12.2026). */
(function (root) {
  'use strict';
  var COL = {
    hat: ['#E27B8E', '#C2445E', '#952B47'], fur: ['#FFFFFF', '#EDF7F6', '#B2D2D7'], snow: ['#FFFFFF', '#E5F5F7', '#A7CCD5'],
    drift: [['#C9E3EC', '#9CC6D6'], ['#E3F2F7', '#B4D5E1'], ['#FBFEFF', '#A9C9D4']], ice: ['#FFFFFF', '#CFEFF6', '#8FC6D6'],
    wire: '#2F5D55', lamps: ['#FF8A7A', '#FFCF80', '#8FF0DC', '#9FD4FF'], star: '#F6E3A6', moon: ['#FFF6D8', '#F6E3A6', '#D9B865']
  };
  var KINDS = ['hat', 'snowcap', 'garland', 'drift', 'snow', 'globe', 'stars'];
  var LENS = { hat: 1, snowcap: 1, garland: 1, globe: 1 };   // шари, що рахуються від лупи — без deco не малюються

  function n(x) { return Math.round(x * 100) / 100; }
  function pt(p) { return n(p[0]) + ' ' + n(p[1]); }
  function rng(seed) { var a = seed >>> 0; return function () { a = (a + 0x6D2B79F5) >>> 0; var t = a; t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function mix(h, w, t) { var a = [1, 3, 5].map(function (i) { return parseInt(h.substr(i, 2), 16); }), b = [1, 3, 5].map(function (i) { return parseInt(w.substr(i, 2), 16); });
    return '#' + a.map(function (v, i) { return ('0' + Math.round(v + (b[i] - v) * t).toString(16)).slice(-2); }).join(''); }
  function lin(id, c, x2, y2) { return '<linearGradient id="' + id + '" x1="0" y1="0" x2="' + (x2 || '.35') + '" y2="' + (y2 || '1') + '">' +
    c.map(function (s, i) { return '<stop offset="' + n(i / (c.length - 1)) + '" stop-color="' + s + '"/>'; }).join('') + '</linearGradient>'; }

  function render(o) {
    var col = {}, k; for (k in COL) col[k] = COL[k]; for (k in (o.colors || {})) col[k] = o.colors[k];
    var d = o.deco || { cx: 50, cy: 50, r: 30, deg: 45, w: 10 }, cx = d.cx, cy = d.cy, r = d.r, kk = o.k || 1;
    var vb = n(50 - 50 / kk) + ' ' + n(50 - 50 / kk) + ' ' + n(100 / kk) + ' ' + n(100 / kk);
    var rand = rng(o.seed == null ? 7 : o.seed), gl = o.glyphHalf || 19.5;
    function P(a, rad) { return [cx + rad * Math.cos(a * Math.PI / 180), cy + rad * Math.sin(a * Math.PI / 180)]; }
    var ah = (d.deg == null ? 45 : d.deg) * Math.PI / 180, ux = Math.cos(ah), uy = Math.sin(ah), hw = (d.w || 10) / 2;
    function H(s, off) { return [cx + s * ux - uy * off, cy + s * uy + ux * off]; }   // точка на ручці: s — від центру лупи вздовж осі, off — поперек
    var defs = '<defs><filter id="sblur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.1"/></filter>' +
      '<filter id="sglow" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="1.6"/></filter>' +
      lin('shat', col.hat) + lin('sfur', col.fur, '0') + lin('ssnow', col.snow) + lin('sice', col.ice) +
      col.drift.map(function (c, i) { return lin('sdr' + i, c, '0'); }).join('') + lin('smoon', col.moon, '1', '1') +
      col.lamps.map(function (lc, i) { return '<radialGradient id="sl' + i + '" cx=".35" cy=".3" r=".75"><stop stop-color="#FFFFFF"/><stop offset=".35" stop-color="' + lc +
        '"/><stop offset="1" stop-color="' + mix(lc, '#000000', 0.35) + '"/></radialGradient>'; }).join('') +
      '<clipPath id="sglass"><circle cx="' + n(cx) + '" cy="' + n(cy) + '" r="' + n(r - 2.4) + '"/></clipPath></defs>';
    var under = [], glass = [], top = [];

    function lamp(x, y, i, m) {   // лампа висить донизу (гравітація)
      var lc = i % col.lamps.length;
      return '<circle cx="' + n(x) + '" cy="' + n(y + 3 * m) + '" r="' + n(4.2 * m) + '" fill="' + col.lamps[lc] + '" opacity=".42" filter="url(#sglow)"/>' +
        '<rect x="' + n(x - 0.9 * m) + '" y="' + n(y - 0.3) + '" width="' + n(1.8 * m) + '" height="' + n(1.6 * m) + '" rx=".4" fill="#3c5552"/>' +
        '<ellipse cx="' + n(x) + '" cy="' + n(y + 3.3 * m) + '" rx="' + n(1.85 * m) + '" ry="' + n(2.5 * m) + '" fill="url(#sl' + lc + ')"/><ellipse cx="' + n(x - 0.6 * m) + '" cy="' +
        n(y + 2.5 * m) + '" rx="' + n(0.5 * m) + '" ry="' + n(0.8 * m) + '" fill="#fff" opacity=".85"/>';
    }

    (o.layers || []).forEach(function (l) {
      var kd = l.kind;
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
      } else if (kd === 'snowcap') {   // іній по верхній дузі обідка + бурульки донизу (гравітація)
        var b0 = l.from == null ? -160 : l.from, b1 = l.to == null ? -22 : l.to, rin = r - 2, out = [], i;
        for (i = 0; i <= 24; i++) out.push(P(b0 + (b1 - b0) * i / 24, r + 2.6 + 2.2 * Math.abs(Math.sin(i * 1.7 + rand()))));
        out[0] = P(b0, r + 0.5); out[24] = P(b1, r + 0.5);
        var dd = 'M' + pt(out[0]); for (i = 1; i < 24; i++) dd += 'Q' + pt(out[i]) + ' ' + n((out[i][0] + out[i + 1][0]) / 2) + ' ' + n((out[i][1] + out[i + 1][1]) / 2);
        dd += 'L' + pt(out[24]) + 'L' + pt(P(b1, rin)) + 'A' + n(rin) + ' ' + n(rin) + ' 0 0 0 ' + pt(P(b0, rin)) + 'Z';
        var ic = ''; (l.icicles || [[-140, 4.5], [-122, 6.5], [-104, 4], [-72, 5.5], [-54, 3.5], [-38, 5]]).forEach(function (q) {
          var p0 = P(q[0], rin + 0.8), w = 1.1 + q[1] * 0.12, ln = q[1];
          ic += '<path d="M' + n(p0[0] - w) + ' ' + n(p0[1]) + 'Q' + n(p0[0] - w * 0.6) + ' ' + n(p0[1] + ln * 0.6) + ' ' + n(p0[0]) + ' ' + n(p0[1] + ln) + 'Q' + n(p0[0] + w * 0.5) + ' ' +
            n(p0[1] + ln * 0.6) + ' ' + n(p0[0] + w) + ' ' + n(p0[1]) + 'Z" fill="url(#sice)" stroke="' + col.ice[2] + '" stroke-opacity=".5" stroke-width=".3"/>'; });
        top.push('<path d="' + dd + '" fill="#000" opacity=".3" filter="url(#sblur)" transform="translate(0 1.4)"/>' + ic + '<path d="' + dd + '" fill="url(#ssnow)" stroke="' + col.snow[2] +
          '" stroke-opacity=".55" stroke-width=".35"/><path d="M' + pt(P(b0 + 10, r + 3)) + 'A' + n(r + 3) + ' ' + n(r + 3) + ' 0 0 1 ' + pt(P(-95, r + 3.6)) + '" fill="none" stroke="#fff" stroke-width=".9" stroke-linecap="round" opacity=".9"/>');
      } else if (kd === 'garland') {   // лоза: спіраль навколо ручки (зад — під ручкою, перед — над), провис під лінзою, хомутик на обідку
        var turns = l.turns == null ? 2.5 : l.turns, s0 = r + 2.5, s1 = s0 + (l.span || 15), R = hw + 0.7, m = l.lamp || 1.35, N = 90, j;
        var seg = [], front = [], back = [];
        for (j = 0; j <= N; j++) { var u = j / N, th = Math.PI * 2 * turns * u - Math.PI / 2;
          seg.push({ p: H(s0 + (s1 - s0) * u, R * Math.cos(th)), f: Math.sin(th) > 0 }); }
        var cur = null; seg.forEach(function (q, ii) { if (!cur || cur.f !== q.f) { if (cur) cur.pts.push(q.p); cur = { f: q.f, pts: ii ? [seg[ii - 1].p, q.p] : [q.p] }; (q.f ? front : back).push(cur); } else cur.pts.push(q.p); });
        var line = function (g) { return 'M' + g.pts.map(pt).join('L'); };
        var A = P(l.at == null ? 150 : l.at, r), B = seg[0].p, sag = l.sag == null ? 18 : l.sag;
        var C1 = [B[0] - 6, B[1] + sag], C2 = [A[0] + 8, A[1] + sag * 0.9];
        var drape = 'M' + pt(B) + 'C' + pt(C1) + ' ' + pt(C2) + ' ' + pt(A);
        var wire = function (dp, op) { return '<path d="' + dp + '" fill="none" stroke="' + col.wire + '" stroke-width=".95" stroke-linecap="round" stroke-linejoin="round" opacity="' + (op || 1) + '"/>'; };
        under.push(back.map(function (g) { return wire(line(g), 0.85); }).join(''));
        var g = '<path d="' + drape + '" fill="none" stroke="#000" stroke-opacity=".3" stroke-width="1.3" filter="url(#sblur)" transform="translate(0 1.2)"/>' + wire(drape) +
          front.map(function (gg) { return wire(line(gg)) + '<path d="' + line(gg) + '" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width=".3" transform="translate(-.2 -.25)"/>'; }).join('');
        var an = Math.atan2(A[1] - cy, A[0] - cx) * 180 / Math.PI;   // хомутик охоплює обідок поперек — кінець закріплено
        g += '<g transform="rotate(' + n(an) + ' ' + n(A[0]) + ' ' + n(A[1]) + ')"><ellipse cx="' + n(A[0]) + '" cy="' + n(A[1] + 0.5) + '" rx="2.6" ry="1.3" fill="#000" opacity=".3" filter="url(#sblur)"/>' +
          '<ellipse cx="' + n(A[0]) + '" cy="' + n(A[1]) + '" rx="2.4" ry="1.1" fill="none" stroke="' + col.wire + '" stroke-width="1"/><ellipse cx="' + n(A[0] - 0.4) + '" cy="' + n(A[1] - 0.3) +
          '" rx="1.6" ry=".5" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width=".3"/></g>';
        var nl = l.n == null ? 4 : l.n, bz = function (t2) { var q = 1 - t2; return [0, 1].map(function (c) { return q * q * q * B[c] + 3 * q * q * t2 * C1[c] + 3 * q * t2 * t2 * C2[c] + t2 * t2 * t2 * A[c]; }); };
        for (j = 0; j < nl; j++) { var p2 = bz((j + 0.75) / (nl + 0.5)); g += lamp(p2[0], p2[1], j, m); }
        front.forEach(function (gg, ii) { if (ii % 2 === 0 && gg.pts.length > 4) { var pm = gg.pts[Math.floor(gg.pts.length / 2)]; g += lamp(pm[0], pm[1], nl + ii, m * 0.8); } });
        top.push(g);
      } else if (kd === 'drift') {   // замет: три хвилі (зад темніший холодний → перед світлий), гребені й тінь; низ — сіро-блакитний (видно на білих шпалерах)
        var y = l.y == null ? 88 : l.y, w2 = '';
        [[y - 3, -5, 8, 0], [y + 1, 4, -6, 1], [y + 5, -3, 5, 2]].forEach(function (q, ii) {
          var e = 'M-6 ' + n(q[0] + q[1] * 0.3) + 'C14 ' + n(q[0] + q[1]) + ' 30 ' + n(q[0] - q[2] * 0.4) + ' 48 ' + n(q[0]) + 'S80 ' + n(q[0] + q[2]) + ' 106 ' + n(q[0] - 1);
          w2 += '<path d="' + e + 'L106 108L-6 108Z" fill="#0A2830" opacity=".28" filter="url(#sblur)" transform="translate(0 -1.2)"/><path d="' + e + 'L106 108L-6 108Z" fill="url(#sdr' + q[3] + ')"/>' +
            '<path d="' + e + '" fill="none" stroke="#fff" stroke-width="' + (ii === 2 ? 1.1 : 0.7) + '" opacity="' + (ii === 2 ? 0.95 : 0.7) + '"/>'; });
        under.push(w2);
      } else if (kd === 'snow' || kd === 'globe') {   // дрібний сніг: поза гліфом; globe — лише в склі лупи, з горбиком на дні
        var cnt = l.n == null ? (kd === 'snow' ? 36 : 22) : l.n, pts = [], tries = 0;
        while (pts.length < cnt && tries++ < 4000) {
          var x = 3 + 94 * rand(), yy = 3 + 94 * rand(), inl = Math.hypot(x - cx, yy - cy) < (kd === 'globe' ? r - 5 : r + 3.5);
          if ((kd === 'snow') === inl || (Math.abs(x - cx) < gl && Math.abs(yy - cy) < gl)) continue;
          if (pts.some(function (q) { return Math.hypot(x - q[0], yy - q[1]) < (kd === 'snow' ? 3.2 : 2.4); })) continue;
          pts.push([x, yy, [0.75, 0.95, 1.2, 1.2, 1.55][Math.floor(rand() * 5)]]);
        }
        var sn = pts.map(function (q) { return '<circle cx="' + n(q[0]) + '" cy="' + n(q[1]) + '" r="' + q[2] + '" fill="#fff" opacity="' + n(0.6 + q[2] * 0.22) + '"/>'; }).join('') +
          pts.filter(function (q, ii) { return ii % 7 === 0; }).map(function (q) { return '<circle cx="' + n(q[0]) + '" cy="' + n(q[1]) + '" r="' + n(q[2] * 1.9) + '" fill="#fff" opacity=".35" filter="url(#sblur)"/>'; }).join('');
        if (kd === 'snow') top.push(sn);
        else { var mb = cy + r * 0.66;
          glass.push('<g clip-path="url(#sglass)">' + sn + '<path d="M' + n(cx - r) + ' ' + n(cy + r) + 'L' + n(cx - r) + ' ' + n(mb + 2) + 'C' + n(cx - r * 0.5) + ' ' + n(mb - 2.5) + ' ' + n(cx - r * 0.1) + ' ' +
            n(mb + 1.5) + ' ' + n(cx + r * 0.3) + ' ' + n(mb) + 'C' + n(cx + r * 0.6) + ' ' + n(mb - 1.5) + ' ' + n(cx + r * 0.8) + ' ' + n(mb + 1) + ' ' + n(cx + r) + ' ' + n(mb - 1) + 'L' + n(cx + r) + ' ' +
            n(cy + r) + 'Z" fill="url(#ssnow)" opacity=".92"/></g>'); }
      } else if (kd === 'stars') {   // зимова ніч: зірки, іскри, місяць-серп у вільному куті (aurora — виключено з концепції)
        var gs = '', ii;
        for (ii = 0; ii < (l.n == null ? 16 : l.n); ii++) { var sx = 4 + 92 * rand(), sy = 3 + 35 * rand(), sr = [0.4, 0.55, 0.7][Math.floor(rand() * 3)];
          if (Math.hypot(sx - cx, sy - cy) < r + 5) continue; gs += '<circle cx="' + n(sx) + '" cy="' + n(sy) + '" r="' + sr + '" fill="' + col.star + '" opacity=".85"/>'; }
        (l.sparks || [[88, 32, 2.4], [14, 86, 1.8], [92, 60, 1.4]]).forEach(function (q) { var x = q[0], y2 = q[1], s = q[2];
          gs += '<path d="M' + n(x) + ' ' + n(y2 - s) + 'Q' + n(x + s * 0.18) + ' ' + n(y2 - s * 0.18) + ' ' + n(x + s) + ' ' + n(y2) + 'Q' + n(x + s * 0.18) + ' ' + n(y2 + s * 0.18) + ' ' + n(x) + ' ' +
            n(y2 + s) + 'Q' + n(x - s * 0.18) + ' ' + n(y2 + s * 0.18) + ' ' + n(x - s) + ' ' + n(y2) + 'Q' + n(x - s * 0.18) + ' ' + n(y2 - s * 0.18) + ' ' + n(x) + ' ' + n(y2 - s) + 'Z" fill="' + col.star + '"/>'; });
        if (l.moon !== false) {   // серп = диск мінус зміщене коло, точки перетину рахуються (v2: дуга r < половини хорди — SVG розтягує радіус, w3.org SVG2 implnote; серпа майже не було)
          var mx = 81, my = 20, mr = 6.5, dx = 2.6, dy = -1.6, r2 = 5.4, d = Math.hypot(dx, dy), aa = (mr * mr - r2 * r2 + d * d) / (2 * d), hh = Math.sqrt(mr * mr - aa * aa),
            px = mx + aa * dx / d, py = my + aa * dy / d, I1 = [px - hh * dy / d, py + hh * dx / d], I2 = [px + hh * dy / d, py - hh * dx / d];
          gs += '<circle cx="' + mx + '" cy="' + my + '" r="' + n(mr * 2.2) + '" fill="' + col.moon[0] + '" opacity=".16" filter="url(#sglow)"/><path d="M' + pt(I1) + 'A' + mr + ' ' + mr + ' 0 1 1 ' + pt(I2) +
            'A' + r2 + ' ' + r2 + ' 0 0 0 ' + pt(I1) + 'Z" fill="url(#smoon)"/>'; }
        top.push(gs);
      }
    });
    function svg(parts) { parts = parts.filter(Boolean); return parts.length ? '<svg xmlns="http://www.w3.org/2000/svg" viewBox="' + vb + '">' + defs + parts.join('') + '</svg>' : ''; }
    return { under: svg(under), glass: svg(glass), top: svg(top) };
  }
  root.LensSeason = { render: render, COL: COL, KINDS: KINDS };
})(typeof window !== 'undefined' ? window : globalThis);
