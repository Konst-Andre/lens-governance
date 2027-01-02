// живе доки: рецепт A144 кукбуку пропонує готовий каркас втоплення.
// продукт: svitlo-uz
// Збірка рецепту A144: сторінка — дослівно каркас із тексту рецепту. Запускає tools/claude-code/cookbook_build.py run A144 (не руками).
// --recipe=<файл з текстом рецепту> · --teeth — перелік вад · --drop=<вада> — мусить почервоніти · --code — хеш каркаса · --task · --app=<тека> — сліпа збірка
import { createRequire } from 'module'; import fs from 'fs'; import os from 'os'; import path from 'path'; import crypto from 'crypto'; import { fileURLToPath, pathToFileURL } from 'url'; import { execFile } from 'child_process';
const arg = k => (process.argv.find(a => a.startsWith('--' + k + '=')) || '').slice(k.length + 3), DROP = arg('drop'), APP = arg('app');
const TEETH = { pit: 1, pitdark: 2, ink: 3, inkdark: 4, sticky: 5, samsung: 5, mouse: 6, slow: 7, snap: 7, quick: 8, scroll: 9, cancel: 10, two: 11, off: 12, menu: 13, word: 14, squash: 15, calm: 16, forced: 17, early: 18, under: 1, focus: 19, heavy: 20 };
if (process.argv.includes('--teeth')) { console.log(Object.entries(TEETH).map(x => x.join(':')).join(' ')); process.exit(0); }
if (process.argv.includes('--task')) { console.log(`Сторінка «Мій дім» чужого застосунку, статичні файли в app/: index.html, поруч за бажанням css і js; скрипти звичайні (не модулі): сторінку відкриють як file://. Тема — за системною (prefers-color-scheme), кольори застосунку сині, не з рецепта.
Склади на сторінці, кожне окремим рядком, і дай саме ці id:
- #b — кнопка «Зберегти»; #off — така сама, вимкнена (disabled);
- #m — кнопка «Сортування», що відкриває меню: дотик перемикає її aria-expanded, саме меню малювати не треба;
- #w — слово-кнопка «Скасувати» без тіла;
- #c — картка «Мій будинок» з дрібним другим рядком «Зоряна, 12», що кудись веде (button);
- #list — нижче, контейнер заввишки 160 px, що гортається сам; у ньому шість таких карток.
Усе натискне має відповідати пальцю й миші так, як велить рецепт.`); process.exit(0); }
const md = fs.readFileSync(arg('recipe'), 'utf8'), at = md.indexOf('### A144.2'); let html = at < 0 ? null : (md.slice(at).match(/```html\n([\s\S]*?)```/) || [])[1]; if (!html) throw Error('у рецепті нема каркаса ```html```');
if (process.argv.includes('--code')) { console.log(crypto.createHash('sha256').update(html).digest('hex').slice(0, 12)); process.exit(0); }   // код — у самому рецепті
const rep = (a, b) => { if (html.split(a).length !== 2) throw Error('вада не лягає: ' + a); html = html.replace(a, () => b); };
const HOVER = '@media(hover:hover) and (pointer:fine){';
if (DROP === 'pit') rep('#cfdcbd,#e0e9d1', '#f3f7ec,#f3f7ec');
if (DROP === 'pitdark') rep('#1b2b27,#2a3f37', '#37503f,#37503f');
if (DROP === 'ink') rep('--ex-sub:#4d5c51', '--ex-sub:#8b998f');
if (DROP === 'inkdark') rep('--ex-sub:#a9bcae', '--ex-sub:#5f7267');
if (DROP === 'sticky') rep(HOVER, '@media all{');
if (DROP === 'samsung') rep(HOVER, '@media(hover:hover){');
if (DROP === 'mouse') rep(':hover)::before{opacity:.4}', ':hover)::before{}');
if (DROP === 'slow') rep('::before{opacity:1;transition-duration:.06s}', '::before{opacity:1}');
if (DROP === 'snap') rep('pointer-events:none;transition:opacity .22s ease}', 'pointer-events:none}');
if (DROP === 'quick') rep('left>0?timer=setTimeout(off,left):off()', 'off()');
if (DROP === 'scroll') rep('>10)off()', '>1e4)off()');
if (DROP === 'cancel') rep("addEventListener('pointercancel',mine(off),true);", '');
if (DROP === 'two') rep('if(e.button||!e.isPrimary)return;', '');
if (DROP === 'off') rep("||n.matches(':disabled,[aria-disabled=true]')", '');
if (DROP === 'menu') rep('[data-sink]:is(.is-pressed,[aria-expanded=true])::before', '[data-sink].is-pressed::before');
if (DROP === 'word') rep('[data-sink=button]:is(', '[data-sink]:is(');
if (DROP === 'squash') rep('{scale:.97;', '{');
if (DROP === 'calm') rep('[data-sink][data-sink]{scale:none}', '');
if (DROP === 'forced') rep('outline:2px solid Highlight;', '');
if (DROP === 'early') rep('{transition-delay:.05s}', '{}');
if (DROP === 'under') rep('position:relative;isolation:isolate', 'position:relative');
if (DROP === 'heavy') rep(':where(:not(:disabled,[aria-disabled=true]):hover)::before', ':not(:disabled,[aria-disabled=true]):hover::before');
if (DROP === 'focus') rep('[data-sink]:focus-visible{outline:2px solid var(--snk-accent);', '[data-sink]:focus-visible{outline:0;');
const ROW = (i, id, text) => i.replace('<button ', `<button id="${id}" `).replace(/>(Зберегти)</, `>${text || '$1'}<`);
let dir = APP && path.resolve(APP), tmp = null;
if (!APP) {   // сторінка — каркас, а елементи з нього ж, лише з id для приладу; слово стоїть на картці: без isolation ямка впала б під її тло
  const [btn, word, card] = ['button', 'word', 'card'].map(k => html.match(new RegExp(`<button[^>]*data-sink="${k}">[\\s\\S]*?</button>`))[0]), base = html.replace(btn, '').replace(word, '').replace(card, '');
  const page = `<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><style>body{margin:0;padding:24px;background:#dfe9d5}body>div{margin:14px 0}.host{padding:4px 14px;border-radius:18px;background:#f7f9f1}@media(prefers-color-scheme:dark){body{background:#0c1713}.host{background:#16291f}}</style>${base}<div>${ROW(btn, 'b')}</div><div>${ROW(btn, 'off').replace('<button ', '<button disabled ')}</div><div>${ROW(btn, 'm', 'Сортування').replace('<button ', '<button aria-expanded="false" onclick="this.ariaExpanded=this.ariaExpanded!==\'true\'" ')}</div><div class="host">${ROW(word, 'w')}</div><div>${ROW(card, 'c')}</div><div id="list" data-sink-scroll style="height:160px;overflow:auto">${card.repeat(6)}</div>`;
  dir = tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'a144-')); fs.writeFileSync(path.join(dir, 'index.html'), page);
}
const url = pathToFileURL(path.join(dir, 'index.html')).href, { chromium } = createRequire('/opt/node-tools/')('playwright'), b = await chromium.launch(); let no = 0;
const ok = (n, c, x = '') => { if (!c) no++; console.log((c ? '✓ ' : '✗ ') + n + (c ? '' : ' — ' + x)); };
const phone = { viewport: { width: 375, height: 812 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true };
const open = async o => { const c = await b.newContext(o), p = await c.newPage(); c.setDefaultTimeout(8000); await p.goto(url); return p; };
const LOOK = { pit: (p, s) => p.evaluate(s => +getComputedStyle(document.querySelector(s), '::before').opacity, s) };
const wait = (p, n) => p.waitForTimeout(n), until = (p, s, v) => p.waitForFunction(([s, v]) => { const o = +getComputedStyle(document.querySelector(s), '::before').opacity; return v ? o > .99 : o < .01; }, [s, v], { timeout: 900, polling: 'raf' }).then(() => true, () => false);
const finger = async p => { const s = await p.context().newCDPSession(p); return (type, x, y) => s.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' || type === 'touchCancel' ? [] : [{ x, y }] }); };
const mid = async (p, s) => { const r = await p.locator(s).first().boundingBox(); return [r.x + r.width / 2, r.y + r.height / 2]; };
/* тло під текстом: літери ховаємо, знімок елемента, найтемніша, найсвітліша й середня точка в рамці тексту */
const ground = async (p, s) => { const r = await p.locator(s).boundingBox(); await p.evaluate(s => { const n = document.querySelector(s); n.dataset.ink = ''; if (!document.getElementById('noink')) document.head.insertAdjacentHTML('beforeend', '<style id="noink">[data-ink],[data-ink] *{-webkit-text-fill-color:#0000!important}</style>'); }, s);
  const img = await p.screenshot({ clip: r }); await p.evaluate(s => delete document.querySelector(s).dataset.ink, s);
  return p.evaluate(async src => { const i = new Image(); i.src = src; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const x = c.getContext('2d'); x.drawImage(i, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data, out = [];
    for (let k = .25; k <= .76; k += .05) { const q = (Math.round(c.height * k) * c.width + Math.round(c.width / 2)) * 4; out.push([d[q], d[q + 1], d[q + 2]]); } return out; }, 'data:image/png;base64,' + img.toString('base64')); };
const lum = c => { const [r, g, b] = c.map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b; }, ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + .05) / (y + .05); };
const inks = (p, s) => p.evaluate(s => { const n = document.querySelector(s); return [n, ...n.querySelectorAll('*')].filter(e => [...e.childNodes].some(t => t.nodeType === 3 && t.data.trim())).map(e => getComputedStyle(e).color.match(/[\d.]+/g).slice(0, 3).map(Number)); }, s);
const press = (p, s) => p.evaluate(s => { const n = document.querySelector(s), r = n.getBoundingClientRect(); n.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, isPrimary: true, pointerId: 1, clientX: r.x + 9, clientY: r.y + 9 })); }, s), free = p => p.evaluate(() => document.dispatchEvent(new PointerEvent('pointercancel', { bubbles: true, pointerId: 1 })));
try {
  const jobs = [
    ...['light', 'dark'].map(colorScheme => async () => { const p = await open({ ...phone, colorScheme }), seen = [], low = [];
      for (const s of ['#b', '#w', '#c']) { const a = await ground(p, s); await press(p, s); await until(p, s, true); await wait(p, 260); const z = await ground(p, s);
        const d = a.map((v, i) => Math.abs(v[0] - z[i][0]) * .3 + Math.abs(v[1] - z[i][1]) * .6 + Math.abs(v[2] - z[i][2]) * .1).reduce((m, n) => m + n) / a.length; seen.push([s, +d.toFixed(1)]);
        for (const ink of await inks(p, s)) low.push([s, +Math.min(...z.map(v => ratio(ink, v))).toFixed(2)]); await free(p); await until(p, s, false); }
      const dark = colorScheme === 'dark'; ok(`${dark ? '2 темна' : '1 світла'}: западину видно на кнопці, слові й картці`, seen.every(x => x[1] >= 5), JSON.stringify(seen));
      ok(`${dark ? '4 темна' : '3 світла'}: на западині текст ≥ 4,5:1`, low.length >= 3 && low.every(x => x[1] >= 4.5), JSON.stringify(low)); }),
    async () => { const judge = path.join(path.dirname(fileURLToPath(import.meta.url)), '../../../tools/claude-code/native_check.mjs');
      const out = await new Promise(done => execFile(process.execPath, [judge, path.join(dir, 'index.html'), '--only', 'hover'], { timeout: 60000 }, (e, so, se) => done(so + se))); ok('5 наведення під пальцем не липне (суддя пакета)', /^✓ hover/m.test(out), out.split('\n').find(l => /hover/.test(l)) || out.slice(-200)); },
    async () => { const p = await open({ viewport: { width: 900, height: 900 } }), got = [];
      for (const s of ['#b', '#w', '#c', '#off']) { await p.mouse.move(...await mid(p, s)); await wait(p, 320); got.push(await LOOK.pit(p, s)); } ok('6 миша: наведення видно, слабше за натиск; вимкнена мовчить', got.slice(0, 3).every(v => v > .1 && v < .9) && got[3] === 0, got.join()); },
    async () => { const p = await open({ viewport: { width: 900, height: 900 } }); await p.mouse.move(...await mid(p, '#b')); await p.mouse.down(); const a = await until(p, '#b', true); await p.mouse.up(); await p.mouse.click(...await mid(p, '#m')); await wait(p, 300); const z = await until(p, '#m', true); ok('20 миша: натиск і відкрите меню сильніші за наведення', a && z, a + ' ' + z); },
    async () => { const p = await open(phone); await p.evaluate(() => { window.E = []; addEventListener('transitionend', e => { if (e.pseudoElement === '::before') E.push(e.elapsedTime); }, true); }); await press(p, '#b'); await until(p, '#b', true); await wait(p, 60); await free(p); await until(p, '#b', false); await wait(p, 80); const E = await p.evaluate(() => E); ok('7 проступає одразу (≤ 0,1 с), тане м\'яко (0,15–0,35 с)', E.length === 2 && E[0] <= .1 && E[1] >= .15 && E[1] <= .35, E.join()); },
    async () => { const p = await open(phone), t = await finger(p), [x, y] = await mid(p, '#b'); await p.evaluate(() => { window.M = 0; const f = () => { M = Math.max(M, +getComputedStyle(document.querySelector('#b'), '::before').opacity); requestAnimationFrame(f); }; f(); }); await t('touchStart', x, y); await t('touchEnd'); await wait(p, 200); const M = await p.evaluate(() => M); ok('8 миттєвий дотик видно, потім відпускає', M > .85 && await until(p, '#b', false), M); },
    async () => { const p = await open(phone), t = await finger(p), [x, y] = await mid(p, '#b'); await t('touchStart', x, y); const on = await until(p, '#b', true); await t('touchMove', x, y + 14); ok('9 повів гортати — відпустило', on && await until(p, '#b', false)); await t('touchEnd'); },
    async () => { const p = await open(phone); await press(p, '#b'); await until(p, '#b', true); await free(p); const a = await until(p, '#b', false);
      ok('10 дотик скасовано — відпустило', a); },
    async () => { const p = await open(phone); const r = await p.evaluate(async () => { const P = (s, t, id, isPrimary) => document.querySelector(s).dispatchEvent(new PointerEvent(t, { bubbles: true, pointerId: id, isPrimary, clientX: 9, clientY: 9 })), w = n => new Promise(d => setTimeout(d, n)), o = s => +getComputedStyle(document.querySelector(s), '::before').opacity; P('#b', 'pointerdown', 1, true); await w(120); P('#w', 'pointerdown', 2, false); await w(20); P('#w', 'pointerup', 2, false); await w(300); return [o('#b'), o('#w')]; }); ok('11 другий палець першої кнопки не відпускає', r[0] > .99 && r[1] < .01, r.join()); },
    async () => { const p = await open(phone); await press(p, '#off'); await wait(p, 150); const v = await LOOK.pit(p, '#off'); ok('12 вимкнена кнопка не западає', v < .01, v); },
    async () => { const p = await open(phone); await p.tap('#m'); await wait(p, 400); const a = await LOOK.pit(p, '#m'); await p.tap('#m'); ok('13 меню відкрите — кнопка лишається втопленою', a > .99 && await until(p, '#m', false), a); },
    async () => { const p = await open(phone), W = i => p.evaluate(i => document.getElementById(i).getBoundingClientRect().width, i), got = {}; for (const i of ['b', 'w', 'c']) { const rest = await W(i); await press(p, '#' + i); await wait(p, 280); got[i] = await W(i) / rest; await free(p); await wait(p, 280); }
      ok('14 слово стоїть на місці', Math.abs(got.w - 1) < .001, JSON.stringify(got)); ok('15 кнопка й картка стискаються, велика — менше', got.b < .985 && got.b > .9 && got.c < .996 && got.c > got.b, JSON.stringify(got)); },
    async () => { const p = await open({ ...phone, reducedMotion: 'reduce' }); const rest = (await p.locator('#b').boundingBox()).width; await press(p, '#b'); await wait(p, 60); const r = await p.evaluate(rest => { const n = document.querySelector('#b'); return [n.getBoundingClientRect().width / rest, +getComputedStyle(n, '::before').opacity, document.getAnimations().length]; }, rest); ok('16 менше руху: западина є, стиску й переходу нема', r[0] === 1 && r[1] === 1 && r[2] === 0, r.join()); },
    async () => { const p = await open({ ...phone, forcedColors: 'active' }); await press(p, '#b'); await wait(p, 120); const o = await p.evaluate(() => { const s = getComputedStyle(document.querySelector('#b')); return s.outlineStyle + ' ' + s.outlineWidth; }); ok('17 примусові кольори: натиск видно обводом', /^solid [1-9]/.test(o), o); },
    async () => { const p = await open(phone), t = await finger(p); await p.locator('#list').scrollIntoViewIfNeeded(); const r = await p.locator('#list').boundingBox(), x = r.x + 60, y = r.y + 50;
      await p.evaluate(() => { const n = document.querySelector('#list [data-sink]'); window.S = []; addEventListener('pointerdown', () => { const z = performance.now(), f = () => { const q = performance.now() - z; S.push([q, +getComputedStyle(n, '::before').opacity]); if (q < 45) requestAnimationFrame(f); }; requestAnimationFrame(f); }, { once: true, capture: true }); });
      await t('touchStart', x, y); await p.waitForFunction(() => S.length && S.at(-1)[0] >= 45); for (const d of [14, 30, 50]) await t('touchMove', x, y - d); const rolled = await p.waitForFunction(() => document.querySelector('#list').scrollTop > 5, null, { timeout: 900 }).then(() => true, () => false), S = await p.evaluate(() => S.filter(q => q[0] < 45)); await t('touchEnd');
      ok('18 список: перші 45 мс тихо, і він їде', S.length > 0 && S.every(q => q[1] < .05) && rolled, JSON.stringify({ S, rolled })); },
    async () => { const p = await open(phone); await p.keyboard.press('Tab'); const r = await p.evaluate(() => { const n = document.activeElement, s = getComputedStyle(n); return [n.id, s.outlineStyle, parseFloat(s.outlineWidth)]; }); const size = await p.evaluate(() => ['b', 'w', 'c', 'm'].map(i => Math.round(document.getElementById(i).getBoundingClientRect().height))); ok('19 клавіатура: фокус видно; зона дотику ≥ 44', r[1] === 'solid' && r[2] >= 2 && size.every(h => h >= 44), r.join() + ' ' + size); },
  ];
  await Promise.all(jobs.map(async f => { try { await f(); } catch (e) { ok('збірка не склалась', 0, String(e).split('\n')[0]); } }));
} finally { await b.close(); if (tmp) fs.rmSync(tmp, { recursive: true, force: true }); }
console.log(no ? `✗ ${no}` : '✓ збірка A144'); process.exitCode = no ? 1 : 0;
