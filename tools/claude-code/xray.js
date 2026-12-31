// живе доки: є сторінки, які судить телефон (примірки shots/, стенди, прев'ю) — спільний прилад ядра. Вклеюється <script> перед накладкою сторінки; без виклику __xray.level(1) невидимий.
// «Рентген» (S55, ідея Konst 02.12: «DevTool всередині примірки, який можна сховати … лінії на місцях, де ми робимо замір … підсиль і зроби більше»).
// Джерело — ядро (перенесено з EquipLens:lens/shots/ph_xray.js @88b7813, 06.12.2026, QR-Lens CC-21; код без змін). Продукт вклеює КОПІЮ зі свого походження (CSP), не CDN. Суддя ядра — tools/claude-code/xray_selftest.mjs. Світ і історія — EquipLens:lens/XRAY-1_brief.md. Не «паспорт»: слово зайняте паспортом стенда К0 EquipLens.
// Троє читачів: Konst (людина — коротко спершу, розділи, пояснення), агент (точні числа: текст «Копіювати» і QR на знімку), суддя (API нижче).
// Вигляд: кнопка-кружок 44 px (тягається, прилипає до краю, пам'ятає місце, червона крапка — є помилки) → панель знизу: «Коротко» · «Шари» · дії · розділи.
// Шари (кожен окремо, за замовчуванням вимкнені — предмет суду чистий): Мітки (нумеровані риски на лівому краю, Set-of-Mark — arxiv 2310.11441) ·
//   Лінійка (правий край, 10 / 50 px) · QR (усе важливе — машинним кодом у кутку; агент читає зі стиснутого знімка) · Дотики (iOS не показує пальця
//   на записі екрана) · Годинник (секунди, номер кадру, пропуски — час для кадрів запису) · Межі (контур кожної коробки, як «межі макета» Android).
// «Що це?» — торкнись предмета: розмір, місце, головні стилі. «Запам'ятати як до» → розділ «Що змінилось». Журнал подій — вікно, клавіатура, прокрутка, фокус.
// Лінії через увесь екран свідомо не малює: вони лягли б на краї знака й капсули — саме те, що судимо кадром 1:1.
// API: __xray.mark(назва, () => y) · __xray.info(() => [[назва, значення, підказка?]]) · __xray.chip(() => [назва, значення, 'ok'|'bad'|'']) ·
//   __xray.span(назва, мс) → { n, max, long } — кадри одного руху · __xray.level(0 вимкнено | 1 кнопка) · open() · close() · layer(id, on) · pick(el) · text() · qrData() · errors · log · print
//   зуб судді: injectShift = N — риски міток на N px нижче справжнього; injectNoTap = true — «дотик» не пишеться.
// QR: lean-qr 2.7.4 (MIT, © 2021-2025 David Evans, github.com/davidje13/lean-qr) — index.js вклеєно як є в рядок LQR (оновити — npm i lean-qr@<версія>, вставити заново).
(() => {
  const LQR = (() => { const exports = {}; const t=[.2,3/8,5/9,2/3],o=(o,e)=>r=>{const s=4*o+r-4,n="*-04-39?2$%%$%%'$%''%'''%')(%'))%(++'(++'(+.'+-.',/3',33)-/5)-43).36)058*18<+37<+4:<,4:E,5<A-7>C/8@F/:EH/<EK0=FM1?IP2@KS3BNV4DPY5FS\\6HV_6IXb7K[e8N^i9Pam;Rdp<Tgt".charCodeAt(s)-35,f=s>8?n:1,c=e/f|0,i=e%f,l=f-i,a=s>8?c*t[r]+(o>5)&-2:n,_=c-a;return{t:l*_+i*_+i,o:[[l,_],[i,_+1]],i:a}},e=t=>new Uint8Array(t),r=t=>{const o=new Error(`lean-qr error ${t}`);throw o.code=t,o},s=t=>"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:".indexOf(t),n=t=>t.charCodeAt(0),f=(...t)=>(o,e)=>t.forEach(t=>t(o,e)),c=t=>o=>{o.eci!==t&&(o.push(7,4),t<128?o.push(t,8):t<16384?o.push(32768|t,16):o.push(12582912|t,24),o.eci=t)},i=t=>(o,e)=>{o.push(4,4),o.push(t.length,8+8*(e>9)),t.forEach(t=>o.push(t,8))},l=(t,o,e,r,s=(t,o)=>e(t.length,o),n=(r?o=>f(c(r),t(o)):t))=>(n.test=o,n.l=e,n.est=s,n.eci=r&&[r],n),a=l(t=>(o,e)=>{o.push(1,4),o.push(t.length,10+2*(e>26)+2*(e>9));let r=0;for(;r<t.length-2;r+=3)o.push(+t.slice(r,r+3),10);r<t.length-1?o.push(+t.slice(r),7):r<t.length&&o.push(+t[r],4)},t=>/[0-9]/.test(t),(t,o)=>14+2*(o>26)+2*(o>9)+10*t/3),_=l(t=>(o,e)=>{o.push(2,4),o.push(t.length,9+2*(e>26)+2*(e>9));let r=0;for(;r<t.length-1;r+=2)o.push(45*s(t[r])+s(t[r+1]),11);r<t.length&&o.push(s(t[r]),6)},t=>s(t)>=0,(t,o)=>13+2*(o>26)+2*(o>9)+5.5*t),u=l(t=>i([...t].map(n)),t=>n(t)<128,(t,o)=>12+8*(o>9)+8*t);u._=!0,u.u=!0;const d=l(u,t=>n(t)<256,u.l,3);d._=!0;const p=new TextEncoder,m=l(t=>i(p.encode(t)),()=>1,0,26,(t,o)=>12+8*(o>9)+8*p.encode(t).length);m._=!0;let h=()=>{const t=new Map,o=new TextDecoder("sjis"),r=e(2);for(let e=0;e<7973;++e)r[0]=e/192+129+64*(e>5951),r[1]=e%192+64,t.set(o.decode(r),e);return t.delete("\ufffd"),h=()=>t,t};const w=l(t=>(o,e)=>{o.push(8,4),o.push(t.length,8+2*(e>26)+2*(e>9));for(const e of t)o.push(h().get(e),13)},t=>h().has(t),(t,o)=>12+2*(o>26)+2*(o>9)+13*t);w._=!0;const y=[a,_,u,d,w,m],g={auto:(t,{modes:o=y}={})=>(e,s)=>{const n=o.map((o,e)=>{const r=new Map,n=(t,o)=>(r.has(t)||r.set(t,o(t,s)),r.get(t));return{m:o,h:1<<e,C:o.est("",s),S:o.l?(t,e)=>n(e-t,o.l):(e,r)=>n(t.slice(e,r),o.est)}});let f=[{v:0}],c=0,i=0,l=-1;for(const o of[...t,""]){let t=0;if(o)for(const e of n)e.m.test(o)&&(t|=e.h);if(!o||t!==l){if(-1!==l){const t=new Set(f.map(t=>t.D)),o=[];for(const{m:e,C:r,S:s,h:a}of n)if(l&a){const n=s(c,i);for(const l of e.eci??t)if(!e.u||!l){let t;for(const o of f)if(o.D===l||e.eci){const f=o.m===e&&o.D===l,a=f?o.V:o,_=e._&&f?o.v+n-r:a.v+12*(a.D!==l)+(f?s(f?o.$:c,i):n);(!t||_<t.v)&&(t={$:f?o.$:c,V:a,m:e,D:l,A:i,v:_})}t&&o.push(t)}}f=o}l=t,c=i}i+=o.length}f.length||r(5);const a=[];for(let o=f.reduce((t,o)=>o.v<t.v?o:t);o.m;o=o.V)a.push(o.m(t.slice(o.$,o.A)));a.reverse().forEach(t=>t(e,s))},multi:f,eci:c,bytes:i,numeric:a,alphaNumeric:_,ascii:u,iso8859_1:d,shift_jis:w,utf8:m},x=()=>({F:e(2956),I:0,push(t,o){for(let e=o,r=8-(7&this.I);e>0;e-=r,r=8)this.F[this.I>>3]|=t<<r>>e,this.I+=e<r?e:r}}),b=(t,o=t*t,r=e(o))=>({size:t,K:r,get:(o,e)=>o>=0&&o<t&&!!(1&r[e*t+o]),toString({on:o="##",off:e="  ",lf:r="\n",pad:s=4,padX:n=s,padY:f=s}={}){let c="";for(let s=-f;s<t+f;++s){for(let r=-n;r<t+n;++r)c+=this.get(r,s)?o:e;c+=r}return c},toImageData(o,{on:e=[0,0,0],off:r=[0,0,0,0],pad:s=4,padX:n=s,padY:f=s}={}){const c=t+2*n,i=t+2*f,l=o.createImageData(c,i),a=new Uint32Array(l.data.buffer);l.data.set([...e,255]);const _=a[0];l.data.set([...r,255]);const u=a[0];for(let t=0;t<i;++t)for(let o=0;o<c;++o)a[t*c+o]=this.get(o-n,t-f)?_:u;return l},toCanvas(t,o){const e=t.getContext("2d"),r=this.toImageData(e,o);t.width=r.width,t.height=r.height,e.putImageData(r,0,0)},toDataURL({type:t="image/png",scale:o=1,...e}={}){const r=document.createElement("canvas"),s=r.getContext("2d"),n=this.toImageData(s,e);return r.width=n.width*o,r.height=n.height*o,s.putImageData(n,0,0),s.imageSmoothingEnabled=!1,s.globalCompositeOperation="copy",s.drawImage(r,0,0,n.width,n.height,0,0,r.width,r.height),r.toDataURL(t,1)}}),C=[(t,o)=>1&(t^o),(t,o)=>1&o,t=>t%3,(t,o)=>(t+o)%3,(t,o)=>1&(t/3^o>>1),(t,o)=>(t&o&1)+t*o%3,(t,o)=>(t&o)+t*o%3&1,(t,o)=>(t^o)+t*o%3&1],z=e(511);for(let t=0,o=1;t<255;o=2*o^285*(o>127))z[z[o+255]=t++]=o;const E=t=>z[t%255],M=t=>z[t+255],S=(t,o)=>{const r=e(t.length+o.length-1);for(let e=0;e<t.length;++e)for(let s=0;s<o.length;++s)r[e+s]^=E(t[e]+o[s]);return r.map(M)},v=(t,o)=>{const r=e(t.length+o.length-1);r.set(t,0);for(let e=0;e<t.length;++e)if(r[e]){const t=M(r[e]);for(let s=0;s<o.length;++s)r[e+s]^=E(o[s]+t)}return r.slice(t.length)},D=[[0],[0,0]];for(let t=1;t<30;++t)D.push(S(D[t],[0,t]));const L=(t,o)=>{const r=[[],[]];let s=0,n=0;for(const[e,f]of o.o)for(let c=0;c<e;++c,s+=f){const e=t.slice(s,s+f);r[0].push(e),r[1].push(v(e,D[o.i])),n+=f+o.i}const f=e(n);n=0;for(const t of r)for(let o=0,e=-1;e<n;++o){e=n;for(const e of t)o<e.length&&(f[n++]=e[o])}return f},V=(t,o,e)=>{let r=t<<=e;for(let t=134217728;t>>=1;)r&t&&(r^=o*(t>>e));return r|t},$=({size:t,K:o},e)=>{const r=(e,r,s,n)=>{for(;s-- >0;e+=t)o.fill(n,e,e+r)},s=(o,e,s)=>{for(let n=0;n++<3;s-=2)r(e*t+o-(s>>1)*(t+1),s,s,2|n)},n=2*((t-13)/(1+(e/7|0))/2+.75|0);if(e>1)for(let o=t-7;o>8;o-=n){for(let t=o;t>8;t-=n)s(o,t,5);o<t-7&&s(o,6,5)}if(e>6)for(let r=V(e,7973,12),s=1;s<7;++s)for(let e=12;e-- >9;r>>=1)o[s*t-e]=2|1&r;r(7,2,9,2),r(t-8,8,9,2);for(let e=0;e<t;++e)o[6*t+e]=3^1&e;s(3,3,7),s(t-4,3,7);for(let e=0;e<t;++e)for(let r=e;r<t;++r)o[r*t+e]=o[e*t+r];o[(t-8)*t+8]=3},A=({size:t,K:o})=>{const e=[];for(let r=t-2,s=t,n=-1;r>=0;r-=2){for(5===r&&(r=4);s+=n,-1!==s&&s!==t;){const n=s*t+r;o[n+1]||e.push(n+1),o[n]||e.push(n)}n*=-1}return e},F=({K:t},o,e)=>o.forEach((o,r)=>t[o]=e[r>>3]>>(7&~r)&1),H=({size:t,K:o},e,r,s)=>{for(let r=0;r<t;++r)for(let s=0;s<t;++s){const n=r*t+s;o[n]^=!(e(s,r)||2&o[n])}let n=21522^V((1^s)<<3|r,1335,10);for(let e=0;e++<8;n>>=1)o[(e-(e<7))*t+8]=1&n,o[9*t-e]=1&n;for(let e=8;--e,n;n>>=1)o[8*t+e-(e<7)]=1&n,o[(t-e)*t+8]=1&n},I=({size:t,K:o},e=0,r=0)=>{for(let s=0;s<t;++s){for(let n=0;n<2;++n)for(let f,c=0,i=0,l=2;c<t;++c){const a=1&o[n?s*t+c:c*t+s];r+=a,i=(i>>1|2098176)&(3047517^a-1),2049&i&&(e+=40),a^l&&(f=0),l=a,e+=5===++f?3:f>5}if(s)for(let r=t+s,n=5*o[s-1]^o[s];r<t*t;r+=t){const t=5*o[r-1]^o[r];e+=3*!(1&(n|t)|4&(n^t)),n=t}}return e+10*(10*Math.abs(r/(t*t)-1)|0)},K=[],N=(t=r(1),{minCorrectionLevel:e=0,maxCorrectionLevel:s=3,minVersion:n=1,maxVersion:f=40,mask:c,trailer:i=60433,...l}={})=>{s<e&&r(3),f<n&&r(2),"string"==typeof t&&(t=g.auto(t,l));for(let r=n,l=0;r<=f;++r){let n=K[r];n||(K[r]=n=b(4*r+17),$(n,r),n.p=A(n));const f=o(r,n.p.length>>3);if(8*f(e).t<l)continue;const a=x();t(a,r),l=a.I;for(let t=s;t>=e;--t){const o=f(t);if(8*o.t<l)continue;for(a.I=l+11&-8;a.I<8*o.t;)a.push(i,16);const e=b(n.size,n.K);return F(e,n.p,L(a.F,o)),(C[c]?[C[c]]:C).map((o,r)=>{const s=b(e.size,e.K);return H(s,o,c??r,t),s.s=C[c]?0:I(s),s}).reduce((t,o)=>o.s<t.s?o:t)}}r(4)};N.with=(...t)=>(o,e)=>N(o,{modes:[...y,...t],...e}),exports.correction={min:0,L:0,M:1,Q:2,H:3,max:3},exports.generate=N,exports.mode=g; return exports; })();
  const T0 = performance.now(), errs = [], log = [], marks = [], infos = [], chips = [], firsts = new Set();
  /* EquipLens S67 (QR XS 08.12: нові рядки «капсула · острівець» витіснили код вибору за межу 220 знаків — агент не бачив Кс): info(fn, { first: 1 }) — рядок першим у QR і в «Примірці»; межа fit 480 (кирилиця — 2 байти: ≈ 960 Б; QR рівня M — до 2331 Б, thonky.com character-capacities, 08.12.2026; прочитність судить xray_selftest — розкодовує знімок). Зуб — injectNoFirst */
  const infoOrd = () => window.__xray && window.__xray.injectNoFirst ? infos : infos.filter(f => firsts.has(f)).concat(infos.filter(f => !firsts.has(f)));
  const ts = () => ((performance.now() - T0) / 1000).toFixed(2);
  const note = (k, d) => { log.push(`${ts()} с · ${k}${d ? ' · ' + d : ''}`); if (log.length > 40) log.shift(); };
  /* RO з джерелом (EquipLens S66 крок 2, план — EquipLens:lens/shots/DES-1_head/review_v3.md «S66 · крок 2»): «ResizeObserver loop completed with undelivered notifications» —
     подія браузера, не виняток коду: зміна розміру не встигла в кадр; нешкідлива, якщо цикл стихає, і сама подія джерела не несе (MDN ResizeObserver · TrackJS, 08.12.2026).
     Тому — не в «помилки» (червона позначка), а ⚠ «RO» з джерелом: Рентген обгортає ResizeObserver (лише спостерігачі, створені ПІСЛЯ нього) і на події називає ціль тих,
     чий відгук біг в останні 40 мс; спостерігачі, створені раніше (білд), — «білд / поза Рентгеном». */
  const ros = [], rov = [];
  if (window.ResizeObserver && !window.__xrRO){ const RO0 = window.__xrRO = window.ResizeObserver;
    const lab = el => el && el.tagName ? el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.classList && el.classList[0] ? '.' + el.classList[0] : '') : '?';
    window.ResizeObserver = class extends RO0 { constructor(cb){ const me = { lab: '?', t: -1e9 }; super((en, o) => { me.t = performance.now(); return cb(en, o); }); this.__xr = me; ros.push(me); }
      observe(el, o){ const me = this.__xr; if (me.lab === '?') me.lab = lab(el); else if (!me.lab.endsWith(' +…')) me.lab += ' +…'; return super.observe(el, o); } }; }
  addEventListener('error', e => { if (/ResizeObserver loop/.test(String(e.message || ''))){ const now = performance.now(), src = ros.filter(r => now - r.t < 40).map(r => r.lab);
    rov.push(src.join(', ') || 'білд / поза Рентгеном'); if (rov.length > 40) rov.shift(); note('⚠ RO', rov[rov.length - 1]); return; }
    errs.push(String(e.message || e.error || 'error') + (e.lineno ? ` @${e.lineno}` : '')); note('помилка', errs[errs.length - 1]); });
  addEventListener('unhandledrejection', e => { errs.push('promise: ' + String(e.reason && e.reason.message || e.reason)); note('помилка', errs[errs.length - 1]); });
  const mem = (k, d) => { try { const v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } };
  const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
  const S = Object.assign({ layers: {}, side: 'l', y: 0.42, base: null }, mem('xr-state', {}));
  const keep = () => save('xr-state', S);
  const CS = (p, v) => { try { return !!(window.CSS && CSS.supports && (v === undefined ? CSS.supports(p) : CSS.supports(p, v))); } catch (e) { return false; } };
  // ознаки рушія від старших до новіших — без чисел версій «з голови»: що ознака означає для телефона, кажуть лише знімки пристроїв (урок XS 02.12)
  const FEAT = [[':has', () => CS('selector(:has(a))')], ['container', () => CS('container-type', 'inline-size')], ['color-mix', () => CS('color', 'color-mix(in srgb, red, blue)')],
    ['backdrop', () => CS('backdrop-filter', 'blur(1px)')], ['@starting-style', () => 'CSSStartingStyleRule' in window], ['text-wrap', () => CS('text-wrap', 'balance')],
    ['view-transition', () => CS('view-transition-name', 'a')], ['@scope', () => 'CSSScopeRule' in window], ['scroll-timeline', () => CS('animation-timeline', 'scroll()')],
    ['anchor', () => CS('anchor-name', '--a')], ['field-sizing', () => CS('field-sizing', 'content')], ['progress()', () => CS('width', 'calc(progress(1, 0, 2) * 1px)')],
    ['sibling-index', () => CS('order', 'sibling-index()')], ['corner-shape', () => CS('corner-shape', 'squircle')], ['scroll-state', () => CS('container-type', 'scroll-state')],
    [':open', () => CS('selector(:open)')], ['scrollend', () => 'onscrollend' in window], ['sumPrecise', () => typeof Math.sumPrecise === 'function'],
    ['Iterator.concat', () => !!(window.Iterator && Iterator.concat)]].map(([n, f]) => { try { return [n, !!f()]; } catch (e) { return [n, false]; } });
  // відбиток: ознаки бітами по 4 → шістнадцяткові знаки; два знімки порівнюються одним словом
  const print = (() => { let s = '', b = FEAT.map(([, v]) => v ? 1 : 0); while (b.length % 4) b.push(0);
    for (let i = 0; i < b.length; i += 4) s += (b[i] * 8 + b[i + 1] * 4 + b[i + 2] * 2 + b[i + 3]).toString(16); return s; })();
  // ключ — відбиток + головний номер Safari з UA: XS і 15 Pro мають той самий набір ознак (fff9e), різнить їх лише Version 18 ⟂ 27
  //   (Рентген 15 Pro 03.12, EquipLens PRO15-1). iOS у рядку браузера на 26+ заморожений (18_6 → 18_7, WebKit 298473), Version/(\d+) — ні
  //   (evilmartians.com «How to detect Safari and iOS versions», nielsleenheer.com «User-Agent string of Safari on iOS 26», 06.12.2026)
  const KNOWN = { 'fff9e@18': 'iPhone XS · iOS 18.7 (Version/18.7.7)', 'fff9e@27': 'iPhone 15 Pro · iOS 27.2 (Version/27.2)' };
  const kname = () => KNOWN[print + '@' + ((/Version\/(\d+)/.exec(navigator.userAgent) || [, ''])[1])];   // відомі телефони Konst: відбиток → назва; лише з тексту «Копіювати» пристрою (XS — 02.12), не з голови
  const probe = side => { const e = document.createElement('i'); e.style.cssText = `position:fixed;left:0;top:0;width:1px;height:env(safe-area-inset-${side},0px);visibility:hidden;pointer-events:none`;
    document.documentElement.appendChild(e); const h = e.offsetHeight; e.remove(); return h; };
  const mm = q => { try { return matchMedia(q).matches; } catch (e) { return false; } };
  const metaOf = n => [...document.querySelectorAll(`meta[name="${n}"]`)].map(m => m.content + (m.media ? ` (${/dark/.test(m.media) ? 'темна' : 'світла'})` : '')).join(' · ') || '—';
  const yOf = m => { try { const y = m.fn(); return typeof y === 'number' && isFinite(y) ? Math.round(y) : null; } catch (e) { return null; } };
  const call = (f, d) => { try { return f(); } catch (e) { return d; } };
  const NUM = '①②③④⑤⑥⑦⑧⑨⑩';
  let picked = null;

  // ── дані: розділи [назва, [[рядок, значення, підказка]]] — одне джерело для панелі, тексту «Копіювати» і «Що змінилось» ──
  function data(){
    const vv = window.visualViewport, ua = navigator.userAgent, os = (/(?:iPhone|CPU) OS (\d+_\d+(?:_\d+)?)/.exec(ua) || [, '—'])[1], ver = (/Version\/([\d.]+)/.exec(ua) || [, '—'])[1];
    const sa = ['top', 'right', 'bottom', 'left'].map(probe), home = navigator.standalone === true || mm('(display-mode: standalone)');
    const sec = [
      ['Екран і вікно', [['екран', `${screen.width}×${screen.height} · ×${devicePixelRatio}`, 'розмір телефона в точках CSS і щільність пікселів'],
        ['вікно сторінки', `${innerWidth}×${innerHeight}`, 'скільки місця має сторінка'],
        ['видима частина', vv ? `${Math.round(vv.width)}×${Math.round(vv.height)} · зсув ${Math.round(vv.offsetTop)}` : '—', 'менша за вікно — відкрита клавіатура або збільшення'],
        ['орієнтація', mm('(orientation: portrait)') ? 'портрет' : 'альбом']]],
      ['Режим і тема', [['з «Додому»', home ? 'так' : 'ні', '«ні» — відкрито в Safari, смуга стану там інша'],
        ['тема', mm('(prefers-color-scheme: dark)') ? 'темна' : 'світла'], ['менше руху', mm('(prefers-reduced-motion: reduce)') ? 'так' : 'ні'],
        ['менше прозорості', mm('(prefers-reduced-transparency: reduce)') ? 'так' : 'ні', '«так» — скло малюється суцільним'], ['контраст', mm('(prefers-contrast: more)') ? 'вищий' : 'звичайний']]],
      ['Смуга стану', [['safe-area', `↑${sa[0]} →${sa[1]} ↓${sa[2]} ←${sa[3]} px`, 'зона годинника зверху й смужки «Додому» знизу'],
        ['мета смуги', metaOf('apple-mobile-web-app-status-bar-style'), 'black-translucent — сторінка під годинником; default — система малює смугу сама'],
        ['колір смуги', metaOf('theme-color')]]],
      ['Рушій', [['виробник', navigator.vendor || '—'], ['iOS у рядку браузера', os, 'iOS 26+ тут бреше: показує 18_6 / 18_7 (WebKit 298473)'],
        ['Version/', ver, 'версія Safari; на XS «з Додому» вона є (18.7.7) — на iOS 26+ звіримо, чи справжня'], ['відбиток', print + (kname() ? ' = ' + kname() : ' · новий'), 'однаковий відбиток — однаковий рушій'],
        ['ознаки', FEAT.map(([n, v]) => (v ? '✓' : '✗') + n).join(' ')]]],
      ['Прокрутка й клавіатура', [['документ', `${Math.round(scrollY)} з ${document.documentElement.scrollHeight - innerHeight}`],
        ['body', String(document.body ? document.body.scrollTop : 0), 'не 0 — гортається внутрішній скролер'],
        ['клавіатура', vv && vv.height < innerHeight - 80 ? `відкрита · ${Math.round(innerHeight - vv.height)} px` : 'закрита']]],
      ['Помилки', errs.length ? errs.slice(-5).map((e, i) => [`${i + 1}`, e]) : [['помилок', '0']]],
      ['RO-цикл (⚠, не помилка)', rov.length ? rov.slice(-5).map((e, i) => [`${i + 1}`, e]) : [['подій', '0']]],
      ['Мітки', marks.map((m, i) => [`${NUM[i] || i + 1} ${m.name}`, (yOf(m) ?? '—') + ' px'])],
      ['Примірка', [].concat(...infoOrd().map(f => call(f, [['помилка', 'info']])))]];
    if (picked) sec.unshift(['Що це', picked]);   // вибране людиною — першим, одразу видно
    sec.push(['Журнал подій', log.slice(-14).reverse().map(l => { const i = l.indexOf(' · '); return [l.slice(0, i), l.slice(i + 3)]; })]);
    return sec.filter(([, r]) => r.length); }
  const flat = d => { const o = {}; d.forEach(([s, rows]) => { if (s === 'Журнал подій' || s === 'Що змінилось') return; rows.forEach(([k, v]) => { o[s + ' · ' + k] = v; }); }); return o; };
  function diff(d){ if (!S.base) return null; const now = flat(d), out = [];
    Object.keys(now).forEach(k => { if (S.base.v[k] !== now[k] && !/^Прокрутка/.test(k)) out.push([k, `${S.base.v[k] ?? '—'} → ${now[k]}`]); }); return out; }
  function summary(){ const sa = probe('top'), home = navigator.standalone === true || mm('(display-mode: standalone)');
    const head = `${/iPhone/.test(navigator.userAgent) ? 'iPhone' : /iPad|Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1 ? 'iPad' : 'браузер'} · ${screen.width}×${screen.height} ×${devicePixelRatio} · ${home ? 'з «Додому»' : 'у Safari'} · ${mm('(prefers-color-scheme: dark)') ? 'темна' : 'світла'}`;
    const c = [['safe-area', `↑${sa} ↓${probe('bottom')}`, ''], ['помилки', String(errs.length), errs.length ? 'bad' : 'ok'], ['RO', String(rov.length), rov.length ? '' : 'ok'], ['відбиток', print, kname() ? 'ok' : '']].concat(chips.map(f => call(f, null)).filter(Boolean));
    return { head, c }; }
  function text(){ const d = data(), s = summary(), df = diff(d);
    return [`Рентген · ${document.title || location.host} · ${new Date().toLocaleString('uk-UA')}`, s.head, s.c.map(([k, v]) => `${k} ${v}`).join(' · ')]
      .concat(...(df && df.length ? [['Що змінилось', df]] : []).concat(d).map(([n, rows]) => ['', `## ${n}`, ...rows.map(([k, v]) => `${k}: ${v}`)])).join('\n'); }
  function qrData(){ const vv = window.visualViewport, m = {}; marks.forEach(x => { m[x.name] = yOf(x); });
    const o = { v: 1, p: location.host.split('.')[0], scr: [screen.width, screen.height, devicePixelRatio], win: [innerWidth, innerHeight],
      vv: vv ? [Math.round(vv.width), Math.round(vv.height), Math.round(vv.offsetTop)] : null, sa: ['top', 'right', 'bottom', 'left'].map(probe),
      home: navigator.standalone === true || mm('(display-mode: standalone)') ? 1 : 0, dark: mm('(prefers-color-scheme: dark)') ? 1 : 0,
      meta: metaOf('apple-mobile-web-app-status-bar-style'), os: (/OS (\d+_\d+)/.exec(navigator.userAgent) || [, ''])[1], fp: print, ver: (/Version\/([\d.]+)/.exec(navigator.userAgent) || [, ''])[1], th: document.documentElement.dataset.theme || 'auto', err: errs.length, m,   // без часу й прокрутки: QR міняється, лише коли міняється суть (Konst 02.12: «постійно змінюється»)
     
      fit: [].concat(...infoOrd().map(f => call(f, []))).map(([k, v]) => `${k}=${v}`).join(';').slice(0, 480) };
    if (tapD && tapD.length === 8) o.tap = tapD;   // тема сторінки th (dark — тема системи) і Δ кадрів після дотику — EquipLens S63
    if (picked) o.pick = picked.slice(0, 2).map(([, v]) => v).join(' ').slice(0, 120);
    return JSON.stringify(o); }

  // ── вигляд ──
  const css = `#xr-btn{position:fixed;z-index:2147483002;width:44px;height:44px;border-radius:50%;border:0;padding:0;background:#111c;color:#fff;box-shadow:0 2px 10px #0006,inset 0 0 0 1px #fff3;
 -webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);touch-action:none;opacity:.7;display:grid;place-items:center;-webkit-tap-highlight-color:transparent}
#xr-btn{box-shadow:0 2px 10px #0006,inset 0 0 0 1.5px #64D2FF99}#xr-btn:active{opacity:1}#xr-btn svg{width:22px;height:22px}#xr-btn i{position:absolute;top:2px;right:2px;width:10px;height:10px;border-radius:50%;background:#FF3B30;box-shadow:0 0 0 2px #111}
#xr-btn[hidden],#xr-root[hidden],#xr-hint[hidden]{display:none!important}   /* display:grid кнопки перебивав hidden — на Рн0 кнопка лишалась (запис 02.12; ishadeed.com/article/hiding-web) */
#xr-hint{position:fixed;left:50%;bottom:calc(env(safe-area-inset-bottom,0px) + 96px);transform:translateX(-50%);z-index:2147483004;display:flex;align-items:center;gap:10px;padding:6px 6px 6px 14px;border-radius:999px;background:#1C1C1Ee6;color:#F2F2F7;font:600 13px system-ui;box-shadow:0 4px 16px #0008,inset 0 0 0 1px #fff2;pointer-events:none;white-space:nowrap}
#xr-hint button{pointer-events:auto;min-height:44px;padding:0 12px;border:0;border-radius:999px;background:#fff2;color:#fff;font:600 13px system-ui}
#xr-root{position:fixed;inset:0;pointer-events:none;z-index:2147483000;font:600 9px/1 ui-monospace,SFMono-Regular,Menlo,monospace}
#xr-root .xr-b{position:absolute;left:0;z-index:1;width:12px;height:12px;margin-top:-6px;border-radius:50%;background:#FF2D95;color:#fff;display:grid;place-items:center;line-height:1;font-size:8.5px;box-shadow:0 0 0 1px #000a}
#xr-root .xr-b.xr-o{background:#00B3FF}#xr-root .xr-k{position:absolute;left:0;width:13px;height:1px;margin-top:-.5px;background:#FF2D95;box-shadow:0 0 0 .5px #000a}
#xr-root .xr-l{position:absolute;left:0;width:1px;background:#FF2D95}
#xr-root .xr-r{position:absolute;right:0;top:0;bottom:0;width:8px;background:repeating-linear-gradient(to bottom,#FF2D95cc 0 1px,transparent 1px 50px) right/8px 100% no-repeat,repeating-linear-gradient(to bottom,#00B3FFcc 0 1px,transparent 1px 10px) right/4px 100% no-repeat}
#xr-root .xr-n{position:absolute;right:9px;margin-top:-4px;color:#FF2D95;text-shadow:0 0 2px #000,0 0 2px #000}
#xr-root .xr-q{position:absolute;left:8px;bottom:calc(env(safe-area-inset-bottom,0px) + 92px);background:#fff;padding:8px;border-radius:4px;box-shadow:0 0 0 1px #0004}
#xr-root .xr-q canvas{display:block;width:120px;height:120px;image-rendering:pixelated}
#xr-root .xr-c,#xr-root .xr-q{pointer-events:auto;touch-action:none;cursor:grab}   /* S59 (Konst: «рухати, як іконку рентгену… перекриває корисний контекст») — тягни пальцем */
#xr-root .xr-c{position:absolute;left:8px;bottom:calc(env(safe-area-inset-bottom,0px) + 232px);background:#000c;color:#fff;padding:4px 6px;border-radius:6px;font-size:11px;line-height:1.3;white-space:pre}
#xr-root .xr-t{position:absolute;width:30px;height:30px;margin:-15px 0 0 -15px;border-radius:50%;border:2px solid #FF2D95;background:#FF2D9533;animation:xr-t .7s ease-out forwards}
@keyframes xr-t{to{opacity:0;transform:scale(1.5)}}
#xr-root .xr-p{position:absolute;left:0;top:0;outline:2px dashed #00B3FF;outline-offset:-1px}#xr-root .xr-p b{position:absolute;left:0;top:-15px;background:#00B3FF;color:#fff;padding:1px 4px;border-radius:3px;font-size:10px;white-space:nowrap}
html.xr-bounds body *:not([id^="xr-"]):not([id^="xr-"] *){outline:1px solid #FF2D9566!important;outline-offset:-1px!important}
#xr-panel{position:fixed;left:0;right:0;bottom:0;z-index:2147483003;max-height:78vh;display:flex;flex-direction:column;background:linear-gradient(180deg,#25272C,#17181B 160px);color:#F2F2F7;border-radius:22px 22px 0 0;box-shadow:0 -14px 40px #000b,inset 0 1px 0 #ffffff26,inset 0 0 0 1px #ffffff0f;
 box-shadow:0 -6px 30px #0007;-webkit-backdrop-filter:blur(20px);backdrop-filter:blur(20px);font:14px/1.35 -apple-system,system-ui,sans-serif;padding-bottom:env(safe-area-inset-bottom,0px)}
#xr-panel[hidden]{display:none}
#xr-panel .xr-h{position:relative;display:flex;align-items:center;gap:8px;padding:16px 14px 6px}#xr-panel .xr-h::before{content:"";position:absolute;top:6px;left:50%;width:36px;height:5px;margin-left:-18px;border-radius:3px;background:#ffffff38}
#xr-panel .xr-h h2{margin:0;font-size:17px;flex:1;display:flex;align-items:center;gap:8px;letter-spacing:.01em}#xr-panel .xr-h h2::before{content:"";width:10px;height:10px;border-radius:50%;background:#64D2FF;box-shadow:0 0 0 3px #64D2FF33,0 0 12px #64D2FFaa}
#xr-panel .xr-x{width:44px;height:44px;margin:-6px -6px -6px 0;border-radius:50%;border:0;background:radial-gradient(circle,#fff2 15.5px,transparent 16.5px);color:#fff;font-size:15px}
#xr-panel .xr-s{overflow:auto;padding:0 14px 28px;-webkit-overflow-scrolling:touch;-webkit-mask-image:linear-gradient(#000 calc(100% - 28px),transparent);mask-image:linear-gradient(#000 calc(100% - 28px),transparent)}
#xr-panel .xr-sum{background:linear-gradient(180deg,#ffffff14,#ffffff08);border-radius:14px;padding:12px;margin:4px 0 10px;box-shadow:inset 0 1px 0 #ffffff1a,inset 0 0 0 1px #ffffff10}#xr-panel .xr-sum p{margin:0 0 8px;font-weight:600}
#xr-panel .xr-chips{display:flex;flex-wrap:wrap;gap:6px}#xr-panel .xr-chip{font-size:12px;padding:3px 8px;border-radius:999px;background:#fff1;white-space:nowrap}
#xr-panel .xr-chip b{font-weight:600;margin-left:4px;font-variant-numeric:tabular-nums}#xr-panel .xr-chip.ok{background:#30D15826;color:#7EE29A}#xr-panel .xr-chip.bad{background:#FF453A2e;color:#FF8A82}
#xr-panel .xr-cap{margin:14px 0 6px;font-size:12px;font-weight:600;color:#A1A1A6;text-transform:uppercase;letter-spacing:.04em}
#xr-panel .xr-lay{display:grid;grid-template-columns:1fr 1fr;gap:6px}
#xr-panel .xr-lay button{min-height:48px;text-align:left;border:0;border-radius:12px;background:#ffffff12;color:#F2F2F7;padding:6px 10px;font:600 14px system-ui;box-shadow:inset 0 1px 0 #ffffff14,inset 0 0 0 1px #ffffff0d}
#xr-panel .xr-lay button small{display:block;font-weight:400;font-size:11px;color:#A1A1A6;margin-top:1px}
#xr-panel .xr-lay button[aria-pressed="true"]{background:#64D2FF24;color:#E6F7FF;box-shadow:inset 0 0 0 1.5px #64D2FF,0 0 14px #64D2FF2e}#xr-panel .xr-lay button[aria-pressed="true"] small{color:#B5E6FA}
#xr-panel button:active{filter:brightness(1.35)}#xr-panel .xr-x:active{background:radial-gradient(circle,#fff5 15.5px,transparent 16.5px)}
#xr-panel .xr-act{display:flex;gap:6px;margin-top:8px}#xr-panel .xr-act button{flex:1;min-height:44px;border:0;border-radius:12px;background:#ffffff1f;color:#fff;font:600 13px system-ui;box-shadow:inset 0 1px 0 #ffffff1f}#xr-panel .xr-act button[data-xr="copy"]{background:#0060DF;box-shadow:inset 0 1px 0 #ffffff40,0 4px 14px #0060DF55}
#xr-panel details{border-top:1px solid #ffffff14}#xr-panel details[open] summary{color:#64D2FF}#xr-panel summary{min-height:44px;align-items:center;padding:0;font-weight:600;list-style:none;display:flex;justify-content:space-between}
#xr-panel summary::-webkit-details-marker{display:none}#xr-panel summary::after{content:"›";color:#A1A1A6;transition:transform .2s}#xr-panel details[open] summary::after{transform:rotate(90deg)}
#xr-panel .xr-kv{display:grid;grid-template-columns:minmax(96px,38%) 1fr;gap:2px 10px;padding:3px 0;font-size:13px}#xr-panel .xr-kv span{color:#A1A1A6}
#xr-panel .xr-kv b{font-weight:500;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;overflow-wrap:anywhere;-webkit-user-select:text;user-select:text}
#xr-panel .xr-kv small{grid-column:2;color:#A1A1A6;font-size:11px;margin-top:-2px}
#xr-panel .xr-chg summary{color:#FFD60A}
#xr-panel .xr-fc{display:flex;flex-wrap:wrap;gap:4px;grid-column:1/-1;margin-top:2px}#xr-panel .xr-fc i{font:500 11px ui-monospace,Menlo,monospace;padding:2px 6px;border-radius:6px;background:#30D15826;color:#7EE29A}#xr-panel .xr-fc i.no{background:#fff1;color:#A1A1A6}`;
  const ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><rect x="4" y="4" width="16" height="16" rx="4"/><path d="M4 9h3M4 14h2M4 19h3M9 12h6M12 9v6"/></svg>';
  const LAYERS = [['marks', 'Мітки', 'номери замірів зліва'], ['ruler', 'Лінійка', 'поділки праворуч'], ['qr', 'QR', 'усе для агента в кутку'],
    ['touch', 'Дотики', 'видно палець на записі'], ['clock', 'Годинник', 'час і кадри для запису'], ['bounds', 'Межі', 'контур кожної коробки']];
  let lvl = 0, btn = null, root = null, panel = null, hint = null, holding = false, timer = 0, raf = 0, shift = 0, frames = 0, drops = 0, last = 0, tapD = null, tapN = 0, noTap = false, qrKey = '', picking = false;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const on = id => !!S.layers[id];
  function build(){ if (btn) return;
    const st = document.createElement('style'); st.id = 'xr-style'; st.textContent = css; document.head.appendChild(st);
    root = document.createElement('div'); root.id = 'xr-root'; root.setAttribute('aria-hidden', 'true'); document.body.appendChild(root);
    btn = document.createElement('button'); btn.id = 'xr-btn'; btn.type = 'button'; btn.setAttribute('aria-label', 'Рентген — середовище й заміри'); btn.innerHTML = ICON; document.body.appendChild(btn);
    hint = document.createElement('div'); hint.id = 'xr-hint'; hint.hidden = true; hint.innerHTML = '<span>Торкнись предмета</span><button type="button">Скасувати</button>'; document.body.appendChild(hint);
    hint.querySelector('button').addEventListener('click', () => { setPicking(false); note('«Що це?»', 'скасовано'); open(); });
    panel = document.createElement('section'); panel.id = 'xr-panel'; panel.hidden = true; panel.setAttribute('aria-label', 'Рентген');
    panel.innerHTML = `<div class="xr-h"><h2>Рентген</h2><button class="xr-x" data-xr="close" aria-label="Закрити">✕</button></div><div class="xr-s"></div>`; document.body.appendChild(panel);
    place();
    // кнопка: тягнеш — їде за пальцем і прилипає до ближчого краю; торкнувся без руху — панель
    let sx = 0, sy = 0, moved = false, pid = null;
    btn.addEventListener('pointerdown', e => { pid = e.pointerId; sx = e.clientX; sy = e.clientY; moved = false; btn.setPointerCapture(pid); });
    btn.addEventListener('pointermove', e => { if (e.pointerId !== pid) return; if (!moved && Math.hypot(e.clientX - sx, e.clientY - sy) < 6) return; moved = true;
      btn.style.left = (e.clientX - 22) + 'px'; btn.style.right = 'auto'; btn.style.top = (e.clientY - 22) + 'px'; });
    btn.addEventListener('pointerup', e => { if (e.pointerId !== pid) return; pid = null;
      if (moved) { S.side = e.clientX < innerWidth / 2 ? 'l' : 'r'; S.y = Math.min(0.9, Math.max(0.08, e.clientY / innerHeight)); keep(); place(); } else { ghost = performance.now() + 700; toggle(); } });   // клік цього дотику впав би в «✕» щойно відкритої панелі (кружок праворуч угорі) — ковтає запобіжник
    btn.addEventListener('pointercancel', () => { pid = null; place(); });
    // XS 02.12 (Konst, двічі): «Зняти рамку» не знімає — у Chromium і WebKit Playwright не відтворено. Ліки за будь-якої причини: дія — на pointerup по тій самій
    // кнопці (iOS клік може не дати: зміна вмісту під пальцем, перебудова панелі), клік після неї ковтається; поки палець на панелі — sheet() не перебудовує її
    let pd = null;
    panel.addEventListener('pointerdown', e => { const b = e.target.closest('[data-xr],[data-ly]'); pd = b ? { b, x: e.clientX, y: e.clientY } : null; holding = true; });
    panel.addEventListener('pointercancel', () => { pd = null; holding = false; });
    panel.addEventListener('pointerup', e => { holding = false; const d = pd; pd = null; if (!d || Math.hypot(e.clientX - d.x, e.clientY - d.y) > 10) return;
      if (e.target.closest('[data-xr],[data-ly]') !== d.b) return; ghost = performance.now() + 700; act(d.b); });   // клік цього дотику ковтає запобіжник (і той, що впав би на сторінку під закритою панеллю)
    addEventListener('pointerup', () => { holding = false; }, true);   // палець з'їхав з панелі — не лишати її замороженою
    panel.addEventListener('click', e => { const b = e.target.closest('[data-xr],[data-ly]'); if (b) act(b); });   // без pointerup (клавіатура, читач екрана)
    function act(b){ note('дія', b.dataset.ly ? 'шар ' + b.dataset.ly : b.dataset.xr);
      if (b.dataset.ly) { layer(b.dataset.ly, !on(b.dataset.ly)); return; }
      ({ close, copy: () => copy(b), share: () => share(b), base: () => { S.base = { t: new Date().toLocaleTimeString('uk-UA'), v: flat(data()) }; keep(); draw(true); },
        pick: () => { setPicking(true); close(); note('«Що це?»', 'чекаю дотику'); }, unpick: () => { picked = null; root._k = ''; note('«Що це?»', 'рамку знято'); draw(true); } })[b.dataset.xr](); }
    panel.addEventListener('toggle', () => draw(true), true); }
  function place(){ if (!btn) return; btn.style.top = Math.round(S.y * innerHeight - 22) + 'px'; btn.style.left = S.side === 'l' ? '6px' : 'auto'; btn.style.right = S.side === 'r' ? '6px' : 'auto'; }
  function toggle(){ panel.hidden ? open() : close(); }
  function open(){ build(); panel.hidden = false; note('Рентген', 'відкрито'); draw(true); }
  function close(){ if (panel) panel.hidden = true; }
  function copy(b){ const t = text(), ok = () => flash(b, 'Скопійовано ✓');
    const old = () => { const a = document.createElement('textarea'); a.value = t; a.setAttribute('readonly', ''); a.style.cssText = 'position:fixed;top:0;opacity:0'; document.body.appendChild(a); a.select(); a.setSelectionRange(0, t.length);
      let r = false; try { r = document.execCommand('copy'); } catch (e) {} a.remove(); r ? ok() : flash(b, 'Не вийшло'); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(ok, old); else old(); }
  function share(b){ const t = text(); if (navigator.share) navigator.share({ title: 'Рентген', text: t }).catch(() => {}); else copy(b); }
  function flash(b, s){ const o = b.textContent; b.textContent = s; setTimeout(() => { b.textContent = o; }, 1500); }
  function layer(id, v){ S.layers[id] = !!v; keep(); document.documentElement.classList.toggle('xr-bounds', on('bounds') && lvl > 0); clock(); draw(true); }
  // «Що це?»: наступний дотик не натискає, а вибирає предмет під пальцем
  // клік-привид: preventDefault на pointerdown клік того самого дотику не скасовує (WebKit 195839), а панель уже відкрита під пальцем —
  // клік влучав у «Інший предмет» і знову вмикав вибір (запис 02.12: «через раз», «Зняти рамку не знімає»). Ковтаємо його, куди б не впав; нема кліку — запобіжник знімає наступний дотик або 700 мс
  let ghost = 0; const setPicking = v => { picking = v; if (hint) hint.hidden = !v; };
  addEventListener('pointerdown', e => { ghost = 0;   // новий дотик — привида вже не буде (WebKit з preventDefault кліку може й не дати; інакше запобіжник з'їв би наступне справжнє натискання)
    if (!picking || (e.target.closest && e.target.closest('[id^="xr-"]'))) return; e.preventDefault(); e.stopPropagation(); setPicking(false);
    ghost = performance.now() + 700; const el = document.elementFromPoint(e.clientX, e.clientY); if (el) pick(el); open(); }, true);
  addEventListener('click', e => { if (performance.now() < ghost) { e.preventDefault(); e.stopPropagation(); ghost = 0; } }, true);
  // предмет — те, що людина назве: кнопка, поле, посилання, картка (а не значок SVG усередині кнопки); найглибший шматок — рядком «усередині»
  const nameOf = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + [...(el.classList || [])].slice(0, 3).map(x => '.' + x).join('');
  function pick(deep){ while (deep && !(deep instanceof HTMLElement)) deep = deep.parentElement; if (!deep) return;
    let el = deep.closest('button,a,input,textarea,select,label,summary,[role],[data-role],[class*="card"],[class*="chip"]') || deep;
    while (/^(SMALL|SPAN|B|I|EM|STRONG|SUP|SUB)$/.test(el.tagName) && el.parentElement && el.parentElement !== document.body) el = el.parentElement;   // запис XS 02.12: брав «small» підпису замість рядка
    const r = el.getBoundingClientRect(), c = getComputedStyle(el), nm = nameOf(el);
    picked = [['предмет', nm], ['розмір', `${Math.round(r.width)}×${Math.round(r.height)} px`], ['місце', `зліва ${Math.round(r.left)} · зверху ${Math.round(r.top)} px`],
      ['позиція', `${c.position}${c.zIndex !== 'auto' ? ' · z ' + c.zIndex : ''}`], ['тло', c.backgroundColor], ['скло', c.backdropFilter || c.webkitBackdropFilter || 'none'],
      ['кути', c.borderRadius], ['шрифт', `${c.fontSize} · ${c.fontWeight}`], ['прозорість', c.opacity], ['перетворення', c.transform]].concat(deep !== el ? [['усередині', nameOf(deep), 'найглибший шматок під пальцем']] : []);
    picked._el = el; note('«Що це?»', nm); draw(true); }
  // S59: годинник (.xr-c) і QR (.xr-q) — тягнуться пальцем, місце пам'ятає (частки екрана, S.pos)
  function posApply(){ if (!root) return; const P = S.pos || {}; [['c', '.xr-c'], ['q', '.xr-q']].forEach(([k, sel]) => { const n = root.querySelector(sel), v = P[k]; if (!n || !v) return;
    Object.assign(n.style, { left: Math.round(v.x * innerWidth) + 'px', top: Math.round(v.y * innerHeight) + 'px', bottom: 'auto' }); }); }
  addEventListener('pointerdown', e => { const n = e.target.closest && e.target.closest('#xr-root .xr-c, #xr-root .xr-q'); if (!n) return; e.preventDefault(); e.stopPropagation();
    const r = n.getBoundingClientRect(), dx = e.clientX - r.left, dy = e.clientY - r.top, id = e.pointerId; n.setPointerCapture(id);
    const mv = ev => { if (ev.pointerId !== id) return; const x = Math.max(0, Math.min(innerWidth - r.width, ev.clientX - dx)), y = Math.max(0, Math.min(innerHeight - r.height, ev.clientY - dy));
      Object.assign(n.style, { left: x + 'px', top: y + 'px', bottom: 'auto' }); };
    const up = ev => { if (ev.pointerId !== id) return; n.removeEventListener('pointermove', mv); n.removeEventListener('pointerup', up); n.removeEventListener('pointercancel', up);
      const b = n.getBoundingClientRect(); S.pos = Object.assign({}, S.pos, { [n.classList.contains('xr-c') ? 'c' : 'q']: { x: b.left / innerWidth, y: b.top / innerHeight } }); keep(); };
    n.addEventListener('pointermove', mv); n.addEventListener('pointerup', up); n.addEventListener('pointercancel', up); }, { capture: true });
  function clock(){ cancelAnimationFrame(raf); if (!(lvl && on('clock'))) return; frames = 0; drops = 0; last = 0;
    const tick = t => { frames++; if (last && t - last > 25) drops++; const d = last ? t - last : 0; last = t; const c = root && root.querySelector('.xr-c');
      if (tapN > 0 && d) { tapD.push(Math.round(d)); tapN--; }
      if (c) c.textContent = `${((t - T0) / 1000).toFixed(3)} с\nкадр ${frames} · Δ ${d.toFixed(1)} мс\nпропусків ${drops}` + (tapD && tapD.length ? ` · дотик ≤${Math.max(...tapD)}` : '') + (miss ? ` · промах ${miss}` : ''); raf = requestAnimationFrame(tick); };
    raf = requestAnimationFrame(tick); }
  /* «відрізок» (Світло УЗ S28, стенд START-2 31.12.2026): кадри одного руху від старту до кінця — годинник лічить лише від свого ввімкнення. Повертає обіцянку
     { name, ms, n — кадрів, max — найдовша пауза, long — пауз довших за 1,6 звичайної }; останні 6 — розділом «Відрізки» і в тексті «Копіювати». Шар «Годинник» не потрібен. */
  const spans = [];
  function span(name, ms){ return new Promise(done => { const ds = []; let t0 = 0, prev = 0;
    const step = t => { if (!t0) t0 = t; else ds.push(t - prev); prev = t; if (t - t0 < ms) return requestAnimationFrame(step);
      const mid = [...ds].sort((a, b) => a - b)[ds.length >> 1] || 0, res = { name, ms: Math.round(t - t0), n: ds.length, max: Math.round(Math.max(0, ...ds)), long: ds.filter(d => d > mid * 1.6).length };
      if (!(window.__xray && window.__xray.injectSpan)) spans.push(res); if (spans.length > 6) spans.shift(); note('відрізок', `${name}: ${res.n} кадрів · пауза ≤${res.max} мс · довгих ${res.long}`); done(res); };
    requestAnimationFrame(step); }); }
  infos.push(() => spans.map(x => ['Відрізок ' + x.name, `${x.n} кадрів за ${x.ms} мс · найдовша пауза ${x.max} мс · довгих ${x.long}`]));
  /* «дотик» (EquipLens S63, 💡 «приймаю з підсиленням» Konst 06.12): Δ 8 кадрів після дотику по сторінці — вирок «гальмує на старті» одним знімком (у годиннику — найдовший, «дотик ≤N» у третьому рядку: четвертий рядок робив годинник вищим, і він накривав сторінку — xray_head «Що це?»; усі 8 — у QR)
     (записи «Теми» XS: 78·52·46·25 мс — заминка, яку око бачило, а запис екрана губив); у QR — поле tap. Дотик по Рентгену не рахується. */
  document.addEventListener('pointerdown', e => { if (noTap || picking || !(lvl && on('clock')) || (e.target && e.target.closest && e.target.closest('[id^="xr-"]'))) return; tapD = []; tapN = 8; }, { capture: true, passive: true });
  function touch(e){ if (!(lvl && on('touch')) || !root || (e.target.closest && e.target.closest('[id^="xr-"]'))) return;
    const d = document.createElement('i'); d.className = 'xr-t'; d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; root.appendChild(d); setTimeout(() => d.remove(), 720);
    if (e.type === 'pointerdown') note('дотик', `${Math.round(e.clientX)}, ${Math.round(e.clientY)}`); }
  addEventListener('pointerdown', touch, { capture: true, passive: true });
  /* «промах» (EquipLens S69, 💡 «приймаю з підсиленням» Konst 10.12): клік прийшов на кнопку, а дотик (pointerdown) — ні на неї. Safari дотягує клік до найближчої
     кнопки, а дотик — ні (blink-dev «touch adjustment»; WebKit 139221, 10.12.2026): код, що чекає pointerdown (крапля капсули — роса «Теми»), мовчить. Лічильник —
     у третьому рядку годинника, у журналі — «промах · <що>». Не рахує: клавіатуру (detail 0 або pointerType "" — клік-PointerEvent нового Chrome; WebKit 281430:
     ознаки клавіатури різняться між рушіями), програмний click() (isTrusted false), дотик по Рентгену, пару label → поле. testUntrusted — селфтест; injectMiss — зуб. */
  let lastPd = null, miss = 0;
  const hit = el => el && el.closest ? el.closest('button,a[href],[role="button"],[role="tab"],[role="menuitem"],label,input,select,textarea,summary') : null;
  document.addEventListener('pointerdown', e => { if (e.target.closest && e.target.closest('[id^="xr-"]')) return; lastPd = { el: hit(e.target), t: performance.now() }; }, { capture: true, passive: true });
  document.addEventListener('click', e => { const X = window.__xray || {}; if ((!e.isTrusted && !X.testUntrusted) || e.detail === 0 || e.pointerType === '' || X.injectMiss) return;
    if (e.target.closest && e.target.closest('[id^="xr-"]')) return; const ib = hit(e.target); if (!ib) return;
    const pd = lastPd && performance.now() - lastPd.t < 1500 ? lastPd.el : null; lastPd = null; const lb = pd && pd.closest('label');
    if (pd && (pd === ib || pd.contains(ib) || ib.contains(pd) || (lb && lb.control === ib))) return;
    miss++; note('промах', (ib.getAttribute('aria-label') || ib.textContent || ib.tagName).trim().slice(0, 30) + (pd ? ' (дотик — на ' + (pd.getAttribute('aria-label') || pd.tagName) + ')' : ' (дотик — повз кнопку)')); }, { capture: true });
  let mv = 0; addEventListener('pointermove', e => { const n = performance.now(); if (n - mv > 60) { mv = n; touch(e); } }, { capture: true, passive: true });
  function overlay(){ let h = '';
    if (on('ruler')) { h += '<i class="xr-r"></i>'; for (let y = 50; y < innerHeight; y += 50) h += `<span class="xr-n" style="top:${y}px">${y}</span>`; }
    if (on('marks')) { // риска — точна висота заміру; значок — у вільному місці нижче, якщо сусід ближче 13 px (safe-area, знак і капсула стоять щільно), з виносною лінією
      let free = -1e9; marks.map((m, i) => [i, yOf(m)]).filter(([, y]) => y != null).sort((a, b) => a[1] - b[1]).forEach(([i, y]) => { const t = y + shift, c = Math.max(t, free + 13); free = c;
        h += `<i class="xr-k" data-n="${i + 1}" style="top:${t}px"></i>` + (c > t ? `<i class="xr-l" style="top:${t}px;height:${c - t}px"></i>` : '') + `<b class="xr-b${i % 2 ? ' xr-o' : ''}" style="top:${c}px">${i + 1}</b>`; }); }
    if (picked && picked._el && picked._el.isConnected) { const r = picked._el.getBoundingClientRect();
      h += `<i class="xr-p" style="width:${r.width}px;height:${r.height}px"><b>${Math.round(r.width)}×${Math.round(r.height)}</b></i>`; }
    if (on('clock')) h += '<span class="xr-c"></span>';
    if (on('qr')) h += '<span class="xr-q"></span>';
    // не чіпати шар, поки на ньому живуть кола дотиків, — лише якщо змінилось
    const key = h; if (root._k !== key) { root.querySelectorAll(':scope > :not(.xr-t)').forEach(n => n.remove()); root.insertAdjacentHTML('afterbegin', h); root._k = key; qrKey = ''; }
    posApply();   // S59: годинник і QR — там, куди Konst їх перетягнув
    follow();
    if (on('qr')) { const q = qrData(), box = root.querySelector('.xr-q'); if (box && q !== qrKey) { qrKey = q;
      try { const code = LQR.generate(q, { minCorrectionLevel: LQR.correction.M }), cv = document.createElement('canvas'); code.toCanvas(cv, { padX: 0, padY: 0 }); box.replaceChildren(cv); } /* toCanvas малює в даний canvas і нічого не повертає */ catch (e) { box.textContent = 'QR: ' + e.message; } } } }
  function sheet(force){ if (!panel || panel.hidden || holding) return; const s = panel.querySelector('.xr-s'), d = data(), sm = summary(), df = diff(d);
    const openNow = new Set([...s.querySelectorAll('details[open]')].map(x => x.dataset.n));     const kv = rows => rows.map(([k, v, hint]) => k === 'ознаки'   // ознаки рушія — чіпами: зелене є, сіре нема (рядок з 19 слів людина не читає)
      ? `<div class="xr-kv"><span>ознаки · ${FEAT.filter(f => f[1]).length} з ${FEAT.length}</span><b></b><div class="xr-fc">${FEAT.map(([n, on]) => `<i${on ? '' : ' class="no"'}>${on ? '✓' : '✗'} ${esc(n)}</i>`).join('')}</div></div>`
      : `<div class="xr-kv"><span>${esc(k)}</span><b>${esc(v)}</b>${hint ? `<small>${esc(hint)}</small>` : ''}</div>`).join('');
    const html = `<div class="xr-sum"><p>${esc(sm.head)}</p><div class="xr-chips">${sm.c.map(([k, v, st]) => `<span class="xr-chip ${st}">${esc(k)}<b>${esc(v)}</b></span>`).join('')}</div></div>
<div class="xr-cap">Шари на екрані</div><div class="xr-lay">${LAYERS.map(([id, n, sub]) => `<button data-ly="${id}" aria-pressed="${on(id)}">${n}<small>${sub}</small></button>`).join('')}</div>
<div class="xr-act"><button data-xr="copy">Копіювати</button><button data-xr="share">Поділитися</button></div>
<div class="xr-act"><button data-xr="pick">${picked ? 'Інший предмет' : 'Що це? — торкнись'}</button>${picked ? '<button data-xr="unpick">Зняти рамку</button>' : ''}<button data-xr="base">${S.base ? 'Нове «до»' : 'Запам\'ятати «до»'}</button></div>
${df ? `<details class="xr-chg" data-n="chg"${df.length ? ' open' : ''}><summary>Що змінилось з ${esc(S.base.t)} · ${df.length}</summary>${kv(df.length ? df : [['', 'нічого']])}</details>` : ''}
${d.map(([n, rows]) => `<details data-n="${esc(n)}"${openNow.has(n) || (!openNow.size && n === 'Що це') ? ' open' : ''}><summary>${esc(n)}</summary>${kv(rows)}</details>`).join('')}`;
    if (s._h !== html) { const y = s.scrollTop; s.innerHTML = html; s.scrollTop = y; s._h = html; } }
  function draw(force){ if (!lvl) { cancelAnimationFrame(fr); if (btn) { setPicking(false); btn.hidden = true; root.hidden = true; panel.hidden = true; } return; } build(); btn.hidden = false; root.hidden = false;
    const ib = btn.querySelector('i'); if (errs.length && !ib) btn.insertAdjacentHTML('beforeend', '<i></i>'); else if (!errs.length && ib) ib.remove();
    overlay(); sheet(force); }
  // рамка «Що це?» — щокадру через transform (без перебудови шару), доки предмет вибрано
  let fr = 0; function follow(){ cancelAnimationFrame(fr); const box = root && root.querySelector('.xr-p'); if (!box || !picked || !picked._el) return;
    const go = () => { const r = picked && picked._el && picked._el.getBoundingClientRect(); if (!r || !box.isConnected) return; box.style.transform = `translate(${r.left}px,${r.top}px)`; fr = requestAnimationFrame(go); }; go(); }
  /* ТИША (EquipLens S69, слово Konst 10.12 «з увімкненим QR анімації фрізять»; замір «Меню» Chromium CPU ×6: Рентген вимк. 3,0 довгих кадри · лічильник 4,3 ·
     лічильник + QR 5,2): перемір (getBoundingClientRect міток, infoOrd) і перекодування QR кожні 400 мс падали посеред анімації — прилад сам додавав ривки,
     які міряє. Тепер такт пропускається, поки на сторінці йде скінченна анімація (document.getAnimations, нескінченні — декор, не чекаємо), але не довше
     2 с поспіль (стеля свіжості). Лічильник кадрів і дотики (rAF, pointerdown) — як були. injectBusy — зуб селфтесту: стара поведінка (такт посеред анімації). */
  let calm0 = 0; const busy = () => { if (window.__xray && window.__xray.injectBusy) return false;
    const on = document.getAnimations().some(a => a.playState === 'running' && a.effect && isFinite(a.effect.getComputedTiming().endTime) && !(a.effect.target && a.effect.target.closest && a.effect.target.closest('[id^="xr-"]')));
    if (!on) { calm0 = 0; return false; } if (!calm0) calm0 = performance.now(); return performance.now() - calm0 < 2000; };
  let ticks = 0, skips = 0;
  function level(n){ lvl = n ? 1 : 0; clearInterval(timer); if (lvl) timer = setInterval(() => { if (busy()) { skips++; return; } calm0 = 0; ticks++; draw(false); }, 400);
    document.documentElement.classList.toggle('xr-bounds', on('bounds') && lvl > 0); draw(true); clock(); }
  // журнал: що міняє вікно, клавіатуру й прокрутку (WebKit 254868: з «Додому» вікно лишається меншим після першої клавіатури; visualViewport шле scroll лише в кінці)
  addEventListener('resize', () => { note('вікно', `${innerWidth}×${innerHeight}`); place(); });
  if (window.visualViewport) { visualViewport.addEventListener('resize', () => note('видима частина', `${Math.round(visualViewport.height)} · зсув ${Math.round(visualViewport.offsetTop)}`));
    visualViewport.addEventListener('scroll', () => note('видима зсунулась', `${Math.round(visualViewport.offsetTop)}`)); }
  let sl = 0; addEventListener('scroll', () => { const n = performance.now(); if (n - sl > 300) { sl = n; note('прокрутка', `${Math.round(scrollY)} · body ${document.body.scrollTop}`); } }, { capture: true, passive: true });
  addEventListener('focusin', e => { if (!(e.target.closest && e.target.closest('[id^="xr-"]'))) note('фокус', e.target.tagName.toLowerCase() + (e.target.className && typeof e.target.className === 'string' ? '.' + e.target.className.split(' ')[0] : '')); });
  addEventListener('focusout', e => { if (!(e.target.closest && e.target.closest('[id^="xr-"]'))) note('фокус пішов', e.target.tagName.toLowerCase()); });
  document.addEventListener('visibilitychange', () => note('видимість', document.visibilityState));
  addEventListener('pageshow', e => note('сторінка показана', e.persisted ? 'з кешу' : 'нова'));
  note('старт', `${innerWidth}×${innerHeight}`);
  window.__xray = { get ticks(){ return ticks; }, get skips(){ return skips; }, get miss(){ return miss; }, mark(name, fn){ marks.push({ name, fn }); }, info(fn, o){ infos.push(fn); if (o && o.first) firsts.add(fn); }, chip(fn){ chips.push(fn); }, level, open, close, layer, pick, span, spans, text, qrData, data, draw,
    errors: errs, log, FEAT, print, KNOWN, get lvl(){ return lvl; }, get picking(){ return picking; }, get state(){ return S; }, set injectNoTap(v){ noTap = !!v; if (noTap) { tapD = null; tapN = 0; } }, get tap(){ return tapD; }, set injectShift(v){ shift = v; if (root) root._k = ''; draw(true); } };
})();
