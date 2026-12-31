// живе доки: є tools/claude-code/xray.js («Рентген») — суддя ядра на синтетичній сторінці (без даних людей, без продукту).
// Перенесено з EquipLens:lens/shots/DES-1_head/xray_head.js (06.12.2026, QR-Lens CC-21): ті самі перевірки, але сторінка — своя, нейтральна;
//   суддя продукту (його мітки на його предметах) лишається в продукті.
// Запуск: node tools/claude-code/xray_selftest.mjs [--inject] [--quick]
//   Chromium і WebKit (Playwright), iPhone 15 Pro, обидві теми. --quick — лише Chromium світла.
//   --inject: риски міток на 20 px нижче справжнього → мусить дати ✗ (друкує ЗЛОВИВ, exit 0; не зловив — exit 1).
// QR розкодовує python zxingcpp (pip install zxing-cpp); нема — ⚠, не ✓.
// Вирок усе одно — телефон: суддя міряє рушії Playwright, не iOS (EquipLens XRAY-1 §6 «прилад бреше»).
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import os from 'os';
import path from 'path';
import { spawnSync } from 'child_process';
import { fileURLToPath } from 'url';
const require = createRequire(import.meta.url);
const { webkit, chromium, devices } = require('playwright');
const here = path.dirname(fileURLToPath(import.meta.url));
const XRAY = fs.readFileSync(path.join(here, 'xray.js'), 'utf8');
const args = process.argv.slice(2), inj = args.includes('--inject'), quick = args.includes('--quick');

// синтетична сторінка: шапка зі «знаком» і кнопкою, довгий список карток (для прокрутки); мітки — три предмети
const PAGE = `<!doctype html><html lang="uk"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<style>body{margin:0;font:16px system-ui;padding-top:20px}
.t-bar{display:flex;align-items:center;gap:12px;height:56px;padding:0 16px 0 60px;background:#ddd}
.t-brand{display:block;width:40px;height:40px;background:#357}
.t-btn{width:44px;height:32px}
.t-card{margin:12px 16px 12px 60px;height:90px;background:#eee;display:flex;align-items:center;padding:0 12px}
.t-card button{width:120px;height:36px}</style></head><body>
<header class="t-bar"><i class="t-brand"></i><button class="t-btn">A</button></header>
<main>${Array.from({ length: 14 }, (_, i) => `<div class="t-card"><button class="t-go">дія ${i + 1}</button></div>`).join('')}</main>
<script src="/xray.js"></script>
<script>
const yTop = q => { const e = document.querySelector(q); return e ? e.getBoundingClientRect().top : null; };
__xray.mark('верх знака', () => yTop('.t-brand'));
__xray.mark('низ шапки', () => document.querySelector('.t-bar').getBoundingClientRect().bottom);
__xray.mark('верх картки', () => yTop('.t-card'));
__xray.info(() => [['сторінка', 'синтетична'], ['довгий рядок', 'ж'.repeat(260)]]);
__xray.info(() => [['код', 'v0 · light · ' + Array.from({ length: 45 }, (_, i) => 'Р' + i).join('.')]], { first: 1 });
</script></body></html>`;

const server = http.createServer((q, r) => {
  if (q.url === '/xray.js') { r.writeHead(200, { 'content-type': 'text/javascript; charset=utf-8' }); r.end(XRAY); }
  else { r.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); r.end(PAGE); }
});
await new Promise(res => server.listen(0, '127.0.0.1', res));
const url = `http://127.0.0.1:${server.address().port}/`;

const zx = spawnSync('python3', ['-c', 'import zxingcpp']).status === 0;
const decode = png => { const f = path.join(os.tmpdir(), `xr_${process.pid}.png`); fs.writeFileSync(f, png);
  const r = spawnSync('python3', ['-c', 'import sys,zxingcpp;from PIL import Image;r=zxingcpp.read_barcodes(Image.open(sys.argv[1]));print(r[0].text if r else "")', f], { encoding: 'utf8' });
  fs.unlinkSync(f); return r.stdout.trim(); };

let bad = 0, ok = 0, warn = 0;
const say = (g, m) => { if (!g) { bad++; console.log('✗ ' + m); } else ok++; };
const wait = (p, ms) => p.waitForTimeout(ms);
for (const eng of quick ? ['chromium'] : ['chromium', 'webkit']) {
  const br = await (eng === 'webkit' ? webkit : chromium).launch();
  for (const theme of quick ? ['light'] : ['light', 'dark']) {
    const d = { ...devices['iPhone 15 Pro'] }; delete d.defaultBrowserType;
    const ctx = await br.newContext({ ...d, colorScheme: theme, deviceScaleFactor: 2 }), p = await ctx.newPage(), tag = `${eng} ${theme}`, errs = [];
    p.on('pageerror', e => errs.push(String(e)));
    await p.goto(url); await p.evaluate(() => localStorage.removeItem('xr-state')); await p.reload(); await wait(p, 300);
    // за намальованим, не за атрибутом hidden (EquipLens 02.12: display у CSS перебивав hidden)
    const vis = q => p.evaluate(q => { const e = document.querySelector(q); return !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden'; }, q);
    const openPanel = async () => { if (!(await vis('#xr-panel'))) { await p.tap('#xr-btn'); await wait(p, 300); } };
    say(await p.evaluate(() => !!window.__xray), `${tag}: модуля Рентгена нема`);
    say(!(await vis('#xr-btn')), `${tag} рівень 0: кнопку видно`);
    await p.evaluate(() => window.__xray.level(1)); await wait(p, 300);
    if (inj) await p.evaluate(() => { window.__xray.injectShift = 20; });
    say(await vis('#xr-btn') && !(await vis('#xr-panel')) && !(await p.evaluate(() => document.querySelectorAll('#xr-root > *').length)), `${tag} рівень 1: чекав лише кнопку`);
    await p.tap('#xr-btn'); await wait(p, 400);
    const sh = await p.evaluate(() => ({ head: (document.querySelector('#xr-panel .xr-sum p') || {}).textContent || '', chips: [...document.querySelectorAll('#xr-panel .xr-chip')].map(c => c.textContent), n: document.querySelectorAll('#xr-panel details').length }));
    say(await vis('#xr-panel') && /iPhone/.test(sh.head) && sh.chips.some(c => /^помилки/.test(c)) && sh.n >= 7, `${tag}: панель — «${sh.head}», чіпи ${sh.chips.length}, розділів ${sh.n}`);
    for (const l of ['marks', 'ruler', 'qr', 'clock', 'bounds', 'touch']) await p.tap(`#xr-panel [data-ly="${l}"]`);
    await p.tap('#xr-panel [data-xr="close"]'); await wait(p, 600);
    // Мітки: риска n — на висоті свого предмета ±1 px
    const m = await p.evaluate(() => { const r = q => document.querySelector(q).getBoundingClientRect();
      const k = [...document.querySelectorAll('#xr-root .xr-k')].map(e => { const q = e.getBoundingClientRect(); return { n: +e.dataset.n, c: q.top + q.height / 2 }; });
      const bd = [...document.querySelectorAll('#xr-root .xr-b')].map(e => { const q = e.getBoundingClientRect(); return { t: q.top, b: q.bottom }; }).sort((x, y) => x.t - y.t);
      return { want: [r('.t-brand').top, r('.t-bar').bottom, r('.t-card').top], k, bd, bar: Math.round(r('.t-bar').bottom), ruler: !!document.querySelector('#xr-root .xr-r'),
        bounds: document.documentElement.classList.contains('xr-bounds') && getComputedStyle(document.querySelector('.t-bar')).outlineStyle === 'solid' }; });
    for (let i = 0; i < 3; i++) { const w = m.want[i], k = m.k.find(x => x.n === i + 1); say(k && Math.abs(k.c - w) <= 1, `${tag} Мітки: риска ${i + 1} на ${k ? Math.round(k.c) : '—'}, предмет на ${Math.round(w)}`); }
    say(m.bd.length === 3 && m.bd.every((x, i) => !i || x.t >= m.bd[i - 1].b - 0.5), `${tag} Мітки: значків ${m.bd.length} з 3 або налягають`);
    say(m.ruler, `${tag}: лінійки нема`); say(m.bounds, `${tag}: «Межі» не дали контуру шапці`);
    if (zx) { const t = decode(await p.locator('#xr-root .xr-q').screenshot()); let j = null; try { j = JSON.parse(t); } catch (e) {}
      say(j && j.m && j.m['низ шапки'] === m.bar && j.fp, `${tag} QR: не розкодувався чи «низ шапки» ${j && j.m ? j.m['низ шапки'] : '—'} ≠ ${m.bar}`); }
    else { warn++; console.log(`⚠ ${tag} QR: python zxingcpp нема — розкодування не перевірено (pip install zxing-cpp)`); }
    // EquipLens S67: рядок «код» (info first) — першим у QR і цілим, хоч інші рядки довші за межу (QR XS 08.12 — код обрізано на 220)
    if (inj) await p.evaluate(() => { window.__xray.injectNoFirst = true; });
    const fit = await p.evaluate(() => JSON.parse(window.__xray.qrData()).fit || '');
    say(/^код=v0 · light · Р0\.(Р\d+\.)+Р44(;|$)/.test(fit), `${tag} QR: код вибору не першим чи обрізаний — «${fit.slice(0, 60)}…»`);
    if (inj) await p.evaluate(() => { window.__xray.injectNoFirst = false; });
    const q1 = await p.evaluate(() => window.__xray.qrData()); await wait(p, 1600);
    say(q1 === await p.evaluate(() => window.__xray.qrData()), `${tag} QR: міняється сам собою без зміни даних`);
    // ТИША (EquipLens S69): поки йде скінченна анімація, такт Рентгена (перемір і QR) спить; після неї — оживає; --inject — injectBusy (стара поведінка)
    if (inj) await p.evaluate(() => { window.__xray.injectBusy = true; });
    const qt = await p.evaluate(async () => { const e = document.body.appendChild(document.createElement('div')); e.style.cssText = 'width:40px;height:40px';
      const an = e.animate([{ transform: 'none' }, { transform: 'translateX(100px)' }], { duration: 1500 }); const t0 = window.__xray.ticks; await new Promise(r => setTimeout(r, 1300));
      const during = window.__xray.ticks - t0; an.cancel(); e.remove(); const t1 = window.__xray.ticks; await new Promise(r => setTimeout(r, 900)); return { during, after: window.__xray.ticks - t1 }; });
    if (inj) await p.evaluate(() => { window.__xray.injectBusy = false; });
    say(qt.during === 0 && qt.after >= 1, `${tag} ТИША: тактів Рентгена посеред анімації ${qt.during} (мусить 0), після — ${qt.after} (≥ 1)`);
    const fr = () => p.evaluate(() => +(/кадр (\d+)/.exec(document.querySelector('#xr-root .xr-c').textContent) || [0, 0])[1]);
    const c1 = await fr(); await wait(p, 400); const c2 = await fr();
    say(c2 > c1, `${tag} Годинник: кадри не рахуються (${c1} → ${c2})`);
    // Дотики: коло є, а під пальцем — сторінка, не шар Рентгена
    const pt = { x: 200, y: 420 };
    const hit = await p.evaluate(({ x, y }) => { const e = document.elementFromPoint(x, y); return !!(e && !e.closest('[id^="xr-"]')); }, pt);
    await p.touchscreen.tap(pt.x, pt.y); await wait(p, 80);
    say(hit && await p.evaluate(() => document.querySelectorAll('#xr-root .xr-t').length > 0), `${tag} Дотики: кола нема або шар перехопив дотик (під пальцем сторінка: ${hit})`);
    // «відрізок» (Світло УЗ S28): 200 мс спокою → ≈ 12 кадрів; навмисна заминка 120 мс посередині → найдовша пауза ≥ 100 і рядок у «Копіювати»
    if (inj) await p.evaluate(() => { window.__xray.injectSpan = true; });
    const sp = await p.evaluate(async () => { const a = await __xray.span('спокій', 200); setTimeout(() => { const e = performance.now() + 120; while (performance.now() < e); }, 60); const b = await __xray.span('заминка', 300);
      return { a, b, line: /Відрізок заминка/.test(__xray.text()) }; });
    say(sp.a.n >= 5 && sp.b.max >= 100 && sp.b.long >= 1 && sp.line, `${tag} відрізок: ${JSON.stringify(sp)}`);
    // «дотик» (EquipLens S63): дотик по сторінці → Δ 8 кадрів у годиннику й у QR (tap); th — тема сторінки
    if (inj) await p.evaluate(() => { window.__xray.injectNoTap = true; });
    await p.mouse.click(200, 420); await wait(p, 500);   // та сама точка, що «Дотики»: сторінка під пальцем
    const tp = await p.evaluate(() => { const q = JSON.parse(window.__xray.qrData()); return { tap: q.tap, th: q.th, line: /дотик ≤\d+/.test(document.querySelector('#xr-root .xr-c').textContent) }; });
    say(Array.isArray(tp.tap) && tp.tap.length === 8 && tp.tap.every(x => x > 0) && tp.line, `${tag} Дотик: Δ 8 кадрів після дотику ${tp.tap ? tp.tap.join('·') : 'нема'} · рядок у годиннику ${tp.line ? 'є' : 'нема'}`);
    say(typeof tp.th === 'string' && tp.th.length > 0, `${tag} QR: теми сторінки th нема`);
    // «Що це?» — предмет у прокручуваній частині. Шар QR вимкнено: його полотно ловить дотик (pointer-events), а на цій сторінці
    //   стоїть саме там, де клік-привид (06.12 CC-21: дотик у QR у режимі вибору ігнорується — за задумом модуля, «xr-» не вибирається)
    await p.evaluate(() => window.__xray.layer('qr', false));
    const tgt = '.t-card:nth-child(2) .t-go';
    await openPanel(); await p.tap('#xr-panel [data-xr="pick"]'); await wait(p, 200);
    const tb = await p.evaluate(q => { const r = document.querySelector(q).getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, w: Math.round(r.width), h: Math.round(r.height) }; }, tgt);
    await p.touchscreen.tap(tb.x, tb.y); await wait(p, 500);
    const pk = await p.evaluate(() => { const s = window.__xray.data().find(x => x[0] === 'Що це'); return s ? Object.fromEntries(s[1]) : null; });
    say(pk && pk['розмір'] === `${tb.w}×${tb.h} px` && await vis('#xr-panel'), `${tag} «Що це?»: ${pk ? pk['предмет'] + ' ' + pk['розмір'] : 'нічого'}, чекав ${tb.w}×${tb.h}`);
    // рамка йде за предметом через 120 мс прокрутки; «Зняти рамку» прибирає намальоване
    await p.tap('#xr-panel [data-xr="close"]'); await p.evaluate(() => scrollBy(0, 120)); await wait(p, 120);
    const fl = await p.evaluate(q => { const b = document.querySelector('#xr-root .xr-p'), e = document.querySelector(q).getBoundingClientRect(); if (!b) return null; const r = b.getBoundingClientRect(); return [Math.round(r.top - e.top), Math.round(r.left - e.left)]; }, tgt);
    say(fl && Math.abs(fl[0]) <= 1 && Math.abs(fl[1]) <= 1, `${tag} «Що це?»: рамка відстала від предмета на ${fl} px через 120 мс`);
    await p.evaluate(() => scrollTo(0, 0)); await openPanel(); await p.tap('#xr-panel [data-xr="unpick"]'); await wait(p, 300);
    const framed = () => p.evaluate(() => { const b = document.querySelector('#xr-root .xr-p'); return !!b && b.getClientRects().length > 0 && getComputedStyle(b).visibility !== 'hidden'; });
    say(!(await framed()), `${tag} «Зняти рамку»: рамка лишилась на екрані`);
    // клік-привид (WebKit 195839): дотик вибору не сміє влучити в кнопку панелі, що стала під пальцем
    for (const round of [1, 2]) {
      await openPanel();
      const gb = await p.evaluate(() => { const r = document.querySelector('#xr-panel [data-xr="pick"]').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
      await p.tap('#xr-panel [data-xr="pick"]'); await wait(p, 200);
      say(await vis('#xr-hint'), `${tag} «Що це?»: режим вибору не видно (плашки нема)`);
      await p.touchscreen.tap(gb.x, gb.y); await wait(p, 500);
      const st = await p.evaluate(() => ({ pk: !!window.__xray.data().find(x => x[0] === 'Що це'), wait: window.__xray.picking }));
      say(st.pk && !st.wait && await vis('#xr-panel') && !(await vis('#xr-hint')), `${tag} «Що це?» коло ${round}: клік-привид — вибрано ${st.pk}, режим вибору лишився ${st.wait}`);
    }
    // «Зняти рамку» на pointerup без кліку (iOS кліку може не дати) — і дія в журналі
    await openPanel();
    const nc = await p.evaluate(() => { const b = document.querySelector('#xr-panel [data-xr="unpick"]'); if (!b) return 'кнопки нема'; const r = b.getBoundingClientRect(), o = { bubbles: true, clientX: r.x + 5, clientY: r.y + 5, pointerId: 9, isPrimary: true };
      b.dispatchEvent(new PointerEvent('pointerdown', o)); b.dispatchEvent(new PointerEvent('pointerup', o));
      const f = document.querySelector('#xr-root .xr-p'); return !(f && f.getClientRects().length) && /дія[^\n]*unpick/.test(window.__xray.text()); });
    say(nc === true, `${tag} «Зняти рамку» без кліку: рамка лишилась чи дії нема в журналі — ${nc}`);
    // кружок праворуч угорі: дотик відкриває панель і не закриває її тим самим кліком
    await p.tap('#xr-panel [data-xr="close"]'); await p.evaluate(() => { const s = window.__xray.state; s.side = 'r'; s.y = 0.3; localStorage.setItem('xr-state', JSON.stringify(s)); dispatchEvent(new Event('resize')); }); await wait(p, 200);
    await p.tap('#xr-btn'); await wait(p, 400);
    say(await vis('#xr-panel'), `${tag}: кружок праворуч угорі — дотик відкрив і тут же закрив панель`);
    // рівень 1 → 0 наживо ховає все; 0 → 1 повертає кнопку
    await p.evaluate(() => window.__xray.level(0)); await wait(p, 300);
    say(!(await vis('#xr-btn')) && !(await vis('#xr-root')) && !(await vis('#xr-panel')), `${tag} рівень 1→0: кнопку чи шари ще видно`);
    await p.evaluate(() => window.__xray.level(1)); await wait(p, 300);
    say(await vis('#xr-btn'), `${tag} рівень 0→1: кнопка не повернулась`);
    // «до» → зміна → «Що змінилось»
    await openPanel(); await p.tap('#xr-panel [data-xr="base"]'); await wait(p, 200);
    await p.evaluate(() => { document.querySelector('.t-brand').style.marginTop = '10px'; }); await wait(p, 600);
    const tx = await p.evaluate(() => window.__xray.text());
    say(/## Що змінилось[\s\S]*верх знака/.test(tx), `${tag}: «Що змінилось» не показав зсув знака`);
    for (const k of ['## Екран і вікно', '## Смуга стану', '## Рушій', '## Мітки', '## Примірка', '## Журнал подій']) say(tx.includes(k), `${tag}: у тексті «Копіювати» нема «${k}»`);
    await p.tap('#xr-panel [data-xr="close"]');
    // помилка → червона крапка
    await p.evaluate(() => setTimeout(() => { throw new Error('рентген-перевірка'); }, 0)); await wait(p, 600);
    say(await p.evaluate(() => !!document.querySelector('#xr-btn i')), `${tag}: помилка є, а червоної крапки на кнопці нема`);
    // перетягування вправо → прилипла й лишилась після перезавантаження
    await p.evaluate(() => { const s = window.__xray.state; s.side = 'l'; s.y = 0.42; dispatchEvent(new Event('resize')); }); await wait(p, 200);
    const bb = await p.locator('#xr-btn').boundingBox(); await p.mouse.move(bb.x + 22, bb.y + 22); await p.mouse.down(); await p.mouse.move(250, 300, { steps: 6 }); await p.mouse.move(360, 320, { steps: 4 }); await p.mouse.up(); await wait(p, 200);
    const iw = await p.evaluate(() => innerWidth), b1 = await p.locator('#xr-btn').boundingBox();
    say(Math.abs(b1.x + b1.width - (iw - 6)) <= 1 && !(await vis('#xr-panel')), `${tag}: кнопка не прилипла вправо (${Math.round(b1.x + b1.width)} з ${iw}) чи відкрила панель`);
    await p.reload(); await wait(p, 300); await p.evaluate(() => window.__xray.level(1)); await wait(p, 300);
    const b2 = await p.locator('#xr-btn').boundingBox();
    say(b2 && Math.abs(b2.x - b1.x) <= 1 && Math.abs(b2.y - b1.y) <= 2, `${tag}: місце кнопки не збереглось (${b1.x},${b1.y} → ${b2 && b2.x},${b2 && b2.y})`);
    const real = errs.filter(e => !e.includes('рентген-перевірка'));
    say(real.length === 0, `${tag}: помилки сторінки — ${real.join(' | ')}`);
    console.log(`· ${tag}: відбиток ${await p.evaluate(() => window.__xray.print)}`);
    // ПРОМАХ (EquipLens S69; останнім — рядок журналу робить панель вищою, а «Дотики» б'ють у фіксовану точку): клік на кнопку без дотику по ній — +1; дотик + клік на тій самій — 0; клавіатура (detail 0) — 0; --inject — injectMiss (сліпий)
    const pm = await p.evaluate(inj => { const X = window.__xray; X.testUntrusted = true; if (inj) X.injectMiss = true; const b = document.body.appendChild(document.createElement('button')); b.textContent = 'Тест';
      const ck = d => b.dispatchEvent(new MouseEvent('click', { bubbles: true, detail: d })), m0 = X.miss;
      ck(1); const a = X.miss - m0; b.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); ck(1); const s = X.miss - m0 - a; ck(0); const k = X.miss - m0 - a - s;
      X.testUntrusted = false; X.injectMiss = false; b.remove(); return { a, s, k }; }, inj);
    say(pm.a === 1 && pm.s === 0 && pm.k === 0, `${tag} ПРОМАХ: клік без дотику ${pm.a} (мусить 1) · дотик + клік ${pm.s} (0) · клавіатура ${pm.k} (0)`);
    await ctx.close();
  }
  await br.close();
}
server.close();
// відомий відбиток (REV-7 §5-б п.8, 06.12): XS і 15 Pro — той самий fff9e; назву дає пара «відбиток + Version» — без браузера, з тексту xray.js
{
  const known = eval('(' + /const KNOWN = (\{[^\n]*\});/.exec(XRAY)[1] + ')');
  const name = (fp, ua) => known[fp + '@' + ((/Version\/(\d+)/.exec(ua) || [, ''])[1])];
  const UA = v => `Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/${v} Mobile/15E148 Safari/604.1`;
  const pro = inj ? known['fff9e@18'] : name('fff9e', UA('27.2'));   // --inject: стара поведінка — лише відбиток → «XS»
  say(/15 Pro/.test(pro || ''), `відбиток fff9e + Version/27.2 → «${pro}» (мусить бути 15 Pro, не XS)`);
  say(/XS/.test(name('fff9e', UA('18.7.7')) || ''), 'відбиток fff9e + Version/18.7.7 → XS');
  say(!name('fff9e', UA('26.1')), 'відбиток fff9e + Version/26.1 → невідомий (не вгадувати)');
}
console.log(`─── xray_selftest${inj ? ' --inject' : ''}: ✓ ${ok} · ✗ ${bad}${warn ? ` · ⚠ ${warn}` : ''} ───${inj ? (bad ? ' ЗЛОВИВ' : ' НЕ ЗЛОВИВ') : ''}`);
process.exit(inj ? (bad ? 0 : 1) : (bad ? 1 : 0));
