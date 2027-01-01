// живе доки: рецепт A141 кукбуку пропонує готовий каркас рядків із розрізом.
// продукт: svitlo-uz
// Збірка рецепту A141: сторінка — дослівно каркас із тексту рецепту. Запускає tools/claude-code/cookbook_build.py run A141 (не руками).
// --recipe=<файл з текстом рецепту> --src=<корінь svitlo-uz> · --teeth — перелік вад · --drop=<вада> — мусить почервоніти · --code — хеш каркаса
import { createRequire } from 'module'; import fs from 'fs'; import crypto from 'crypto';
const arg = k => (process.argv.find(a => a.startsWith('--' + k + '=')) || '').slice(k.length + 3), DROP = arg('drop'), APP = arg('app');
const TEETH = { cut: 1, fade: 2, gap: 3, sunk: 4, scroll: 5, clear: 6, dark: 7, flat: 8, hide: 2, pause: 9, now: 10, fresh: 11, button: 12, cancel: 13, two: 14, twice: 15, one: 16, chuzhe: 17, chuzhebtn: 17 };   // вада → перевірка, що мусить почервоніти
if (process.argv.includes('--teeth')) { console.log(Object.entries(TEETH).map(x => x.join(':')).join(' ')); process.exit(0); }
// Сліпа збірка (cookbook_build.py blind): --task — завдання моделі, --app=<тека> — міряти складене нею, не каркас.
if (process.argv.includes('--task')) { console.log(`Сторінка «Налаштування» чужого застосунку, статичні файли в app/: index.html і style.css, скрипти звичайні (не модулі): сторінку відкриють як file://. У застосунку вже є свій загальний стиль, його лиши й не послаблюй: button{background:#3a6ea5;color:#fff;border-radius:6px;padding:12px;transition:all .3s} li{margin:6px 0} li::before{content:"•"} body{margin:20px}; світла тема — тло #dfe9d5, темна — #0c1713.
Постав на сторінку картку зі списком із трьох рядків: «Місто · Дніпро», «Вулиця · Садова», «Будинок · 7». Між рядками — розріз; рядок під пальцем западає; є спосіб показати «вибір веде далі» і «рядок щойно змінено». Картка має товщину (не пласка), список не гортається. Імена класів і функцій із каркаса рецепту лишай, функції — глобальні: за ними результат міряє прилад.`); process.exit(0); }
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
if (DROP === 'clear') rep("for(const t of ['pointerup','pointercancel'])addEventListener(t,mine(off));addEventListener('blur',off);", '');
if (DROP === 'cancel') rep("['pointerup','pointercancel']", "['pointerup']");
if (DROP === 'two') rep('e.pointerId===id', 'true');
if (DROP === 'twice') rep('clearTimeout(r.linT);', '');
if (DROP === 'one') rep("for(const n of list.querySelectorAll('[data-now]'))delete n.dataset.now;", '');
if (DROP === 'dark') rep('--lin-dark:#020809a6;--lin-light:#e6ffe326', '--lin-dark:#16291f;--lin-light:#16291f');
if (DROP === 'chuzhe') rep('.lin>li{margin:0;padding:0}.lin>li::before{content:none}', '');
if (DROP === 'chuzhebtn') rep('transition:none;border-radius:0;', '');
if (DROP === 'flat') rep('.lin.flat>li+li::before{height:1px;', '.lin.flat>li+li::before{');
const { chromium } = createRequire('/opt/node-tools/')('playwright'), b = await chromium.launch(); let no = 0;
const ok = (n, c, x = '') => { if (!c) no++; console.log((c ? '✓ ' : '✗ ') + n + (c ? '' : ' — ' + x)); };
const until = (p, v) => p.waitForFunction(v => { const o = +getComputedStyle(document.querySelectorAll('.lin-row')[1], '::before').opacity; return v ? o > .99 : o < .01; }, v, { timeout: 1500 }).then(() => true, () => false);
const free = p => p.waitForFunction(() => !document.querySelector('.is-pressed'), null, { timeout: 800 }).then(() => true, () => false);
// Чи видно розріз: яскравість пікселів посеред картки на межі рядків проти самої картки, і чи тане він біля краю.
const cut = (p, img) => p.evaluate(async src => { const i = new Image(); i.src = src; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const x = c.getContext('2d'); x.drawImage(i, 0, 0);
  const r = document.querySelectorAll('.lin>li')[1].getBoundingClientRect(), L = (px, py) => { const d = x.getImageData(Math.round(px * 2), Math.round(py * 2), 1, 1).data; return .3 * d[0] + .6 * d[1] + .1 * d[2]; }, mid = r.left + r.width / 2;
  // картка може стати на пів пікселя: шукаємо розріз у смузі −1…+2,5 px, не в одній точці (сліпа збірка 02.01.2027)
  const ys = Array.from({ length: 8 }, (_, i) => r.top - 1 + i / 2), v = ys.map(y => L(mid, y)), k = v.indexOf(Math.min(...v)), base = L(mid, r.top + 5);
  return { base, up: v[k], low: Math.max(...v.slice(k + 1, k + 4)), edge: Math.abs(L(r.left + 16, ys[k]) - L(r.left + 16, r.top + 5)) }; }, 'data:image/png;base64,' + img.toString('base64'));
try {
  await Promise.all(['light', 'dark'].map(async theme => {
    const c = await b.newContext({ viewport: { width: 375, height: 500 }, deviceScaleFactor: 2, colorScheme: theme, hasTouch: true }), p = await c.newPage(), er = []; p.on('pageerror', e => er.push(String(e)));
    if (APP) await p.goto('file://' + APP + '/index.html'); else await p.setContent('<!DOCTYPE html><meta name="viewport" content="width=device-width"><body style="margin:20px;background:' + (theme === 'dark' ? '#0c1713' : '#dfe9d5') + '"><style>button{background:#3a6ea5;color:#fff;border-radius:6px;padding:12px;transition:all .3s}li{margin:6px 0}li::before{content:"•"}</style>' + html);   // загальний стиль чужого застосунку (сліпа збірка Sonnet 02.01.2027)
    const q = await cut(p, await p.screenshot());
    ok((theme === 'dark' ? '7 темна' : '1 світла') + ': розріз видно — темний верх, світлий низ; кінці тануть', q.base - q.up > 6 && q.low - q.up > 8 && q.edge < (q.base - q.up) / 4 && !er.length, JSON.stringify(q) + er);
    if (theme === 'dark') return c.close();
    const s = await c.newCDPSession(p), row = await p.locator('.lin-row').nth(1).boundingBox(), X = row.x + 60, Y = row.y + row.height / 2, t = (type, y = Y) => s.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x: X, y }] });
    ok('17 чужий загальний стиль у картку не протікає', await p.evaluate(() => { const l = [...document.querySelectorAll('.lin>li')], r = getComputedStyle(document.querySelector('.lin-row')); return getComputedStyle(l[0], '::before').content === 'none' && l.every(n => getComputedStyle(n).marginTop === '0px') && r.borderRadius === '0px' && r.transitionDuration === '0s'; }));
    // складений застосунок сам кличе linNow на дотик — за рецептом так і треба; тут судимо натиск, тож вибір знімаємо
    const calm = () => APP ? p.waitForTimeout(60).then(() => p.evaluate(() => linNow(null, document.querySelector('.lin')))) : null;
    await t('touchStart'); ok('4 рядок під пальцем западає й тримається', await until(p, true));
    const g = await p.evaluate(() => { const r = document.querySelectorAll('.lin-row')[1], w = getComputedStyle(r, '::before'); return { top: parseFloat(w.top), bottom: parseFloat(w.bottom), cut: [...document.querySelectorAll('.lin>li')].slice(1).map(n => getComputedStyle(n, '::before').opacity) }; });
    const h = await cut(p, await p.screenshot()); ok('2 розріз під пальцем стоїть — і в стилі, і на знімку', g.cut.every(x => x === '1') && h.base - h.up > 6 && h.low - h.up > 8, g.cut.join() + JSON.stringify(h)); ok('3 підсвітка не торкається розрізу (≥ 4 px)', g.top >= 4 && g.bottom >= 4, JSON.stringify(g));
    await t('touchEnd'); await calm(); ok('6 відпустив — рядок звільнено', await free(p) && await until(p, false));
    await p.evaluate(() => document.querySelectorAll('.is-pressed').forEach(n => n.classList.remove('is-pressed')));
    await t('touchStart'); await t('touchMove', Y + 14); ok('5 повів гортати — рядок відпустив', await free(p)); await t('touchEnd');
    await calm(); await until(p, false);   // дочекатись, доки розтане попередній дотик
    // список гортається: у першу мить дотику рядок мовчить, далі список справді їде, а рядок відпущено
    await p.evaluate(() => { const l = document.querySelector('.lin'), row = document.querySelectorAll('.lin-row')[1]; l.classList.add('scrolls'); l.style.cssText = 'height:120px;overflow:auto'; window.S = [];
      addEventListener('pointerdown', () => { const t0 = performance.now(), f = () => { const t = performance.now() - t0; S.push([t, +getComputedStyle(row, '::before').opacity]); if (t < 45) requestAnimationFrame(f); }; requestAnimationFrame(f); }, { once: true }); });
    await t('touchStart'); await p.waitForFunction(() => S.length && S.at(-1)[0] >= 45); for (const d of [14, 30, 50]) await t('touchMove', Y - d);
    const rolled = await p.waitForFunction(() => document.querySelector('.lin').scrollTop > 5, null, { timeout: 800 }).then(() => true, () => false), S = await p.evaluate(() => S.filter(x => x[0] < 45));
    ok('9 гортання: перші 45 мс тихо, список їде, рядок відпущено', S.length > 0 && S.every(x => x[1] < .05) && rolled && await free(p), JSON.stringify({ S, rolled })); await t('touchEnd');
    await p.evaluate(() => { const l = document.querySelector('.lin'); l.classList.remove('scrolls'); l.style.cssText = ''; });
    await p.evaluate(() => linNow(document.querySelectorAll('.lin-row')[1])); ok('10 вибір веде далі — рядок лишився втоплений', await until(p, true));
    ok('11 щойно змінений рядок показав себе й розтанув', await p.evaluate(() => new Promise(done => { const r = document.querySelectorAll('.lin-row')[1]; linFresh(r); setTimeout(() => { const on = +getComputedStyle(r, '::before').opacity; setTimeout(() => done(on > .99 && !r.matches('.is-fresh,[data-now]') && +getComputedStyle(r, '::before').opacity < .01), 1500); }, 200); })));
    ok('12 рядок у формі її не надсилає', await p.evaluate(() => { const l = document.querySelector('.lin'), f = document.createElement('form'); let sent = false; f.onsubmit = e => { e.preventDefault(); sent = true; }; l.replaceWith(f); f.append(l); l.querySelectorAll('.lin-row').forEach(n => n.click()); return !sent; }));
    // аудит Sol 27.12.2026: скасований дотик, другий палець, повторна зміна, другий вибір
    const syn = await p.evaluate(async () => { const R = [...document.querySelectorAll('.lin-row')], P = (n, t, id) => n.dispatchEvent(new PointerEvent(t, { bubbles: true, pointerId: id, clientX: 9, clientY: 9 })), on = () => R.map(n => +n.matches('.is-pressed')).join(''), out = {};
      P(R[0], 'pointerdown', 1); P(R[0], 'pointercancel', 1); out.cancel = on(); P(R[0], 'pointerup', 1);
      P(R[0], 'pointerdown', 1); P(R[1], 'pointerdown', 2); P(R[1], 'pointerup', 2); out.two = on(); P(R[0], 'pointerup', 1); out.end = on();
      linFresh(R[2]); await new Promise(d => setTimeout(d, 700)); linFresh(R[2]); await new Promise(d => setTimeout(d, 600)); out.twice = R[2].matches('.is-fresh');
      linNow(R[0]); linNow(R[1]); out.one = R.filter(n => 'now' in n.dataset).length; linNow(null, R[0].closest('.lin')); out.none = R.filter(n => 'now' in n.dataset).length; return out; });
    ok('13 дотик скасовано — рядок звільнено', syn.cancel === '000', syn.cancel); ok('14 другий палець першого рядка не чіпає', syn.two === '100' && syn.end === '000', syn.two + ' ' + syn.end);
    ok('15 змінили двічі поспіль — друга підсвітка не обірвалась', syn.twice); ok('16 втоплений лише один рядок; список звільняється', syn.one === 1 && syn.none === 0, syn.one + ' ' + syn.none);
    ok('8 пласка картка — волосина 1 px', await p.evaluate(() => { document.querySelector('.lin').classList.add('flat'); return getComputedStyle(document.querySelectorAll('.lin>li')[1], '::before').height === '1px'; })); await c.close();
  }));
} finally { await b.close(); }
console.log(no ? `✗ ${no}` : '✓ збірка A141'); process.exitCode = no ? 1 : 0;
