// живе доки: рецепт A141 кукбуку пропонує готовий каркас рядків із розрізом.
// продукт: svitlo-uz
// Збірка рецепту A141: сторінка — дослівно каркас із тексту рецепту. Запускає tools/claude-code/cookbook_build.py run A141 (не руками).
// --recipe=<файл з текстом рецепту> --src=<корінь svitlo-uz> · --teeth — перелік вад · --drop=<вада> — мусить почервоніти · --code — хеш каркаса
import { createRequire } from 'module'; import fs from 'fs'; import crypto from 'crypto';
const arg = k => (process.argv.find(a => a.startsWith('--' + k + '=')) || '').slice(k.length + 3), DROP = arg('drop');
const TEETH = { cut: 1, fade: 2, gap: 3, sunk: 4, scroll: 5, clear: 6, dark: 7, flat: 8, hide: 2, pause: 9, now: 10, fresh: 11, button: 12 };   // вада → перевірка, що мусить почервоніти
if (process.argv.includes('--teeth')) { console.log(Object.entries(TEETH).map(x => x.join(':')).join(' ')); process.exit(0); }
const md = fs.readFileSync(arg('recipe'), 'utf8'), at = md.indexOf('### A141.2'); let html = at < 0 ? null : (md.slice(at).match(/```html\n([\s\S]*?)```/) || [])[1]; if (!html) throw Error('у рецепті нема каркаса ```html```');
if (process.argv.includes('--code')) { console.log(crypto.createHash('sha256').update(html).digest('hex').slice(0, 12)); process.exit(0); }   // код — у самому рецепті, з продукту не беремо
const rep = (a, b) => { if (html.split(a).length !== 2) throw Error('вада не лягає: ' + a); html = html.replace(a, () => b); };
if (DROP === 'cut') rep('.lin>li+li::before{content:"";display:block;', '.lin>li+li::before{content:"";display:none;');
if (DROP === 'fade') rep('.lin>li+li::before{content', '.lin:has(.is-pressed)>li+li::before{opacity:0}.lin>li+li::before{content');
if (DROP === 'hide') rep('.lin>li+li::before{content', '.lin:has(.is-pressed)>li+li::before{visibility:hidden}.lin>li+li::before{content');
if (DROP === 'pause') rep('{transition-delay:.05s}', '{}');
if (DROP === 'now') rep(':is(.is-pressed,[data-now])::before', '.is-pressed::before');
if (DROP === 'fresh') rep('0%,36%{opacity:1}', '0%,36%{opacity:0}');
if (DROP === 'button') html = html.replaceAll('type="button" ', '');
if (DROP === 'gap') rep('--gap:4px', '--gap:0px');
if (DROP === 'sunk') rep('.lin-row:is(.is-pressed,[data-now])::before{opacity:1;', '.lin-row:is(.is-pressed,[data-now])::before{');
if (DROP === 'scroll') rep('>10)off()', '>1e4)off()');
if (DROP === 'clear') rep("for(const t of ['pointerup','pointercancel','blur'])addEventListener(t,off);", '');
if (DROP === 'dark') rep('--lin-dark:#020809a6;--lin-light:#e6ffe326', '--lin-dark:#16291f;--lin-light:#16291f');
if (DROP === 'flat') rep('.lin.flat>li+li::before{height:1px;', '.lin.flat>li+li::before{');
const { chromium } = createRequire('/opt/node-tools/')('playwright'), b = await chromium.launch(); let no = 0;
const ok = (n, c, x = '') => { if (!c) no++; console.log((c ? '✓ ' : '✗ ') + n + (c ? '' : ' — ' + x)); };
const until = (p, v) => p.waitForFunction(v => { const o = +getComputedStyle(document.querySelectorAll('.lin-row')[1], '::before').opacity; return v ? o > .99 : o < .01; }, v, { timeout: 1500 }).then(() => true, () => false);
const free = p => p.waitForFunction(() => !document.querySelector('.is-pressed'), null, { timeout: 800 }).then(() => true, () => false);
// Чи видно розріз: яскравість пікселів посеред картки на межі рядків проти самої картки, і чи тане він біля краю.
const cut = (p, img) => p.evaluate(async src => { const i = new Image(); i.src = src; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const x = c.getContext('2d'); x.drawImage(i, 0, 0);
  const r = document.querySelectorAll('.lin>li')[1].getBoundingClientRect(), L = (px, py) => { const d = x.getImageData(Math.round(px * 2), Math.round(py * 2), 1, 1).data; return .3 * d[0] + .6 * d[1] + .1 * d[2]; }, mid = r.left + r.width / 2;
  return { base: L(mid, r.top + 4), up: L(mid, r.top), low: L(mid, r.top + 1), edge: Math.abs(L(r.left + 16, r.top) - L(r.left + 16, r.top + 4)) }; }, 'data:image/png;base64,' + img.toString('base64'));
try {
  await Promise.all(['light', 'dark'].map(async theme => {
    const c = await b.newContext({ viewport: { width: 375, height: 500 }, deviceScaleFactor: 2, colorScheme: theme, hasTouch: true }), p = await c.newPage(), er = []; p.on('pageerror', e => er.push(String(e)));
    await p.setContent('<!DOCTYPE html><meta name="viewport" content="width=device-width"><body style="margin:20px;background:' + (theme === 'dark' ? '#0c1713' : '#dfe9d5') + '">' + html);
    const q = await cut(p, await p.screenshot());
    ok((theme === 'dark' ? '7 темна' : '1 світла') + ': розріз видно — темний верх, світлий низ; кінці тануть', q.base - q.up > 6 && q.low - q.up > 8 && q.edge < (q.base - q.up) / 4 && !er.length, JSON.stringify(q) + er);
    if (theme === 'dark') return c.close();
    const s = await c.newCDPSession(p), row = await p.locator('.lin-row').nth(1).boundingBox(), X = row.x + 60, Y = row.y + row.height / 2, t = (type, y = Y) => s.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x: X, y }] });
    await t('touchStart'); ok('4 рядок під пальцем западає й тримається', await until(p, true));
    const g = await p.evaluate(() => { const r = document.querySelectorAll('.lin-row')[1], w = getComputedStyle(r, '::before'); return { top: parseFloat(w.top), bottom: parseFloat(w.bottom), cut: [...document.querySelectorAll('.lin>li')].slice(1).map(n => getComputedStyle(n, '::before').opacity) }; });
    const h = await cut(p, await p.screenshot()); ok('2 розріз під пальцем стоїть — і в стилі, і на знімку', g.cut.every(x => x === '1') && h.base - h.up > 6 && h.low - h.up > 8, g.cut.join() + JSON.stringify(h)); ok('3 підсвітка не торкається розрізу (≥ 4 px)', g.top >= 4 && g.bottom >= 4, JSON.stringify(g));
    await t('touchEnd'); ok('6 відпустив — рядок звільнено', await free(p) && await until(p, false));
    await p.evaluate(() => document.querySelectorAll('.is-pressed').forEach(n => n.classList.remove('is-pressed')));
    await t('touchStart'); await t('touchMove', Y + 14); ok('5 повів гортати — рядок відпустив', await free(p)); await t('touchEnd');
    await until(p, false);   // дочекатись, доки розтане попередній дотик
    // список гортається: у першу мить дотику рядок мовчить, далі список справді їде, а рядок відпущено
    await p.evaluate(() => { const l = document.querySelector('.lin'), row = document.querySelectorAll('.lin-row')[1]; l.classList.add('scrolls'); l.style.cssText = 'height:120px;overflow:auto'; window.S = [];
      addEventListener('pointerdown', () => { const t0 = performance.now(), f = () => { const t = performance.now() - t0; S.push([t, +getComputedStyle(row, '::before').opacity]); if (t < 45) requestAnimationFrame(f); }; requestAnimationFrame(f); }, { once: true }); });
    await t('touchStart'); await p.waitForFunction(() => S.length && S.at(-1)[0] >= 45); for (const d of [14, 30, 50]) await t('touchMove', Y - d);
    const rolled = await p.waitForFunction(() => document.querySelector('.lin').scrollTop > 5, null, { timeout: 800 }).then(() => true, () => false), S = await p.evaluate(() => S.filter(x => x[0] < 45));
    ok('9 гортання: перші 45 мс тихо, список їде, рядок відпущено', S.length > 0 && S.every(x => x[1] < .05) && rolled && await free(p), JSON.stringify({ S, rolled })); await t('touchEnd');
    await p.evaluate(() => { const l = document.querySelector('.lin'); l.classList.remove('scrolls'); l.style.cssText = ''; });
    await p.evaluate(() => linNow(document.querySelectorAll('.lin-row')[1])); ok('10 вибір веде далі — рядок лишився втоплений', await until(p, true));
    ok('11 щойно змінений рядок показав себе й розтанув', await p.evaluate(() => new Promise(done => { const r = document.querySelectorAll('.lin-row')[1]; linFresh(r); setTimeout(() => { const on = +getComputedStyle(r, '::before').opacity; setTimeout(() => done(on > .99 && !r.matches('.is-fresh,[data-now]') && +getComputedStyle(r, '::before').opacity < .01), 1500); }, 200); })));
    ok('12 рядок у формі її не надсилає', await p.evaluate(() => { const l = document.querySelector('.lin'), f = document.createElement('form'); let sent = false; f.onsubmit = e => { e.preventDefault(); sent = true; }; l.replaceWith(f); f.append(l); l.querySelector('.lin-row').click(); return !sent; }));
    ok('8 пласка картка — волосина 1 px', await p.evaluate(() => { document.querySelector('.lin').classList.add('flat'); return getComputedStyle(document.querySelectorAll('.lin>li')[1], '::before').height === '1px'; })); await c.close();
  }));
} finally { await b.close(); }
console.log(no ? `✗ ${no}` : '✓ збірка A141'); process.exitCode = no ? 1 : 0;
