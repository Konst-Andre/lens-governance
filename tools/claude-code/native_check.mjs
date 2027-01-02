// native_check.mjs · суддя пакета «рідний на дотик» (NATIVE-1, версія пакета 0.1.1 · 31.12.2026): міряє поведінку сторінки, а не наявність файла.
// живе доки: є пакет kernel/modules/native/. Бриф — kernel/Lens_NATIVE-1_brief.md §3, §5.
//
// Запуск:  node native_check.mjs <адреса|index.html|тека> [--webkit] [--only id,id]   · exit 1 на ✗
//          node native_check.mjs --selftest   — зуби: сторінка з пакетом (усе ✓) і по свіжій ваді на кожен пункт (кожна → ✗)
// «Відкрито з іконки» — підставне: iPhone — navigator.standalone, Android — matchMedia і правила @media (display-mode: standalone).
// Вивід: ✓ · ✗ · ⚠ (подивись очима) · ⓘ (не виміряно чи нема чого міряти).
// Чого не бачить (судить телефон): довгий дотик і меню iOS (-webkit-touch-callout), справжній щипок Safari, зум від фокуса поля, клавіатуру, «гумку», стрибок висоти.
import { createRequire } from 'node:module';
import { createServer } from 'node:http';
import { readFileSync, existsSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join, resolve, basename, extname, sep } from 'node:path';

const require = createRequire(import.meta.url);
const pw = require('playwright');
const PKG = join(dirname(fileURLToPath(import.meta.url)), '../../kernel/modules/native');
const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1';
const ANDROID = 'Mozilla/5.0 (Linux; Android 15; Pixel 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Mobile Safari/537.36';
const TAPS = 'button,a[href],summary,label,select,[role=button],input[type=button],input[type=submit],input[type=reset],[data-press]';
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2' };
const ok = (msg = '') => ({ s: '✓', msg }), no = msg => ({ s: '✗', msg }), eye = msg => ({ s: '⚠', msg }), na = msg => ({ s: 'ⓘ', msg });
const verdict = (bad, good = '') => bad.length ? no(bad.slice(0, 4).join(' · ') + (bad.length > 4 ? ` · ще ${bad.length - 4}` : '')) : ok(good);

/* ── у сторінці: спільні помічники і сліди з першого кадру ── */
const INIT = ({ mode, theme }) => {
  if (mode === 'ios') Object.defineProperty(navigator, 'standalone', { get: () => true });
  if (mode === 'web') Object.defineProperty(navigator, 'standalone', { get: () => false });
  if (mode === 'droid') {
    const real = window.matchMedia.bind(window);
    window.matchMedia = q => /display-mode:\s*standalone/.test(q)
      ? { matches: true, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} } : real(q);
  }
  if (theme) try { localStorage.setItem(theme.key, theme.value); } catch {}
  const T = window.__nc = { touch: false, runs: [], first: null };
  const add = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function (type, ...rest) {
    if (type === 'touchstart' && (this === window || this === document || this === document.body || this === document.documentElement)) T.touch = true;
    return add.call(this, type, ...rest);
  };
  addEventListener('transitionrun', e => T.runs.push(`${e.target.id || e.target.className || e.target.tagName}:${e.propertyName}`), true);
  T.paint = () => { const s = getComputedStyle(document.documentElement), b = getComputedStyle(document.body); return [s.backgroundColor, b.backgroundColor, b.color].join(' '); };
  const seen = new MutationObserver(() => { if (document.body) { seen.disconnect(); requestAnimationFrame(() => { T.first = T.paint(); }); } });   // перший кадр: стилі вже на місці
  seen.observe(document, { childList: true, subtree: true });
  T.shown = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el); return el.getClientRects().length > 0 && r.width > 0 && r.height > 0 && s.visibility !== 'hidden'; };
  T.name = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/)[0] : '');
  T.texts = () => [...document.body.querySelectorAll('h1,h2,h3,p,li,span,div,td,strong,b,small,time,dt,dd')].filter(el =>
    T.shown(el) && [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 2) && !el.closest('a,button,label,summary,select,[role=button],[data-copy],[contenteditable]'));
};

async function open(env, { mode = 'ios', scheme = 'light', reduced = false, theme = null, keepDialogs = false } = {}) {
  const context = await env.browser.newContext({
    viewport: { width: 375, height: 812 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2,
    userAgent: mode === 'droid' ? ANDROID : IPHONE, colorScheme: scheme, reducedMotion: reduced ? 'reduce' : 'no-preference', serviceWorkers: 'block',
  });
  env.contexts.push(context);
  await context.addInitScript(INIT, { mode, theme });
  const page = await context.newPage();
  page.setDefaultTimeout(8000);
  await page.goto(env.url, { waitUntil: 'load' });
  if (mode !== 'web') await page.evaluate(() => {
    const walk = rules => { for (const r of rules) { if (r.media && /display-mode:\s*standalone/.test(r.media.mediaText)) r.media.mediaText = 'all'; if (r.cssRules) walk(r.cssRules); } };
    for (const sheet of document.styleSheets) try { walk(sheet.cssRules); } catch {}
  });
  await page.waitForTimeout(env.settle);
  /* завіса старту (A140) накриває й зменшує сторінку: судимо застосунок, не її. Ознака — data-hold чи data-veil на <html>; не зійшла за 9 с — судимо, що є */
  /* опитування, не waitForFunction: той вішає на window свій touchstart і засліплює пункт touchstart */
  await page.evaluate(async () => { for (let i = 0; i < 90 && document.documentElement.matches('[data-hold],[data-veil]'); i++) await new Promise(done => setTimeout(done, 100)); });
  if (!keepDialogs) await page.evaluate(async () => {
    const list = document.querySelectorAll('dialog[open]');
    list.forEach(el => el.close());
    if (list.length) await new Promise(done => setTimeout(done, 300));
  });
  page.pack = await page.evaluate(() => document.documentElement.hasAttribute('data-native'));
  page.cdp = env.engine === 'chromium' ? await context.newCDPSession(page) : null;
  return page;
}

/* синтетичний жест WebKit: чи скасував його застосунок */
const gesture = (page, type = 'gesturestart', scale = 1) => page.evaluate(([type, scale]) => {
  const e = new Event(type, { bubbles: true, cancelable: true });
  e.scale = scale;
  (document.querySelector('main') || document.body).dispatchEvent(e);
  return e.defaultPrevented;
}, [type, scale]);

/* справжній щипок двома пальцями (лише Chromium): масштаб після нього */
async function pinch(page) {
  const send = (type, d) => page.cdp.send('Input.dispatchTouchEvent', { type, touchPoints: d === null ? [] : [{ x: 160 - d, y: 420, id: 0 }, { x: 215 + d, y: 420, id: 1 }] });
  await send('touchStart', 0);
  for (let d = 15; d <= 120; d += 15) { await send('touchMove', d); await page.waitForTimeout(16); }
  await send('touchEnd', null);
  await page.waitForTimeout(250);
  return page.evaluate(() => visualViewport.scale);
}

const probeField = page => page.evaluate(() => {
  const i = document.body.appendChild(document.createElement('input'));
  i.id = '__nc_field'; i.value = 'перевірка поля'; i.setAttribute('style', 'position:fixed;left:20px;top:200px;width:200px;height:44px;z-index:2147483647');
});

/* чи виділяється текст подвійним клацанням */
async function picks(page, selector, max = 4) {
  const points = await page.evaluate(([selector, max]) => {
    const list = selector ? [...document.querySelectorAll(selector)].filter(__nc.shown) : __nc.texts();
    const out = [];
    for (const el of list) {
      el.scrollIntoView({ block: 'center' });
      const node = [...el.childNodes].find(n => n.nodeType === 3 && n.textContent.trim());
      if (!node) continue;
      const range = document.createRange();
      range.selectNodeContents(node);
      const r = range.getClientRects()[0];
      if (r && el.contains(document.elementFromPoint(r.left + 8, r.top + r.height / 2))) out.push({ name: __nc.name(el), y: scrollY, at: [r.left + 8, r.top + r.height / 2] });
      if (out.length >= max) break;
    }
    return out;
  }, [selector, max]);
  const out = [];
  for (const p of points) {
    await page.evaluate(y => { scrollTo(0, y); getSelection().removeAllRanges(); }, p.y);
    await page.mouse.dblclick(...p.at);
    out.push({ name: p.name, picked: !!(await page.evaluate(() => String(getSelection()).trim())) });
  }
  return out;
}

const CHECKS = [
  ['head-fit', 'вміст під чубчик і смугу: viewport-fit=cover (A1)', async env => {
    const page = await open(env);
    const v = await page.evaluate(() => document.querySelector('meta[name=viewport]')?.content || '');
    return /viewport-fit\s*=\s*cover/.test(v) ? ok() : no('у viewport нема viewport-fit=cover — env(safe-area-*) = 0');
  }],
  ['head-app', 'з іконки відкривається як застосунок (A1, A2)', async env => {
    const page = await open(env);
    const r = await page.evaluate(async () => {
      const link = document.querySelector('link[rel=manifest]');
      if (!link) return { meta: !!document.querySelector('meta[name=apple-mobile-web-app-capable][content=yes],meta[name=mobile-web-app-capable][content=yes]') };
      try { const res = await fetch(link.href); return res.ok ? { display: (await res.json()).display || '' } : {}; } catch { return {}; }
    });
    if ('meta' in r) return r.meta ? ok() : no('нема ні apple-mobile-web-app-capable, ні маніфесту');
    if (!('display' in r)) return na('маніфест не прочитано — display звір очима');
    return /^(standalone|fullscreen)$/.test(r.display) ? ok() : no(`маніфест: display "${r.display || 'нема'}" — відкриється в браузері`);
  }],
  ['head-tel', 'число не стає синім посиланням (A24)', async env => {
    const page = await open(env);
    const v = await page.evaluate(() => document.querySelector('meta[name=format-detection]')?.content || '');
    return /telephone\s*=\s*no/.test(v) ? ok() : no('нема format-detection telephone=no');
  }],
  ['version', 'після оновлення не змішується старе з новим: версія в адресі файлів (A4)', async env => {
    const page = await open(env);
    return verdict(await page.evaluate(() => [...document.querySelectorAll('script[src],link[rel=stylesheet][href]')]
      .map(el => new URL(el.src || el.href)).filter(u => u.origin === location.origin && !/[?&](v|ver|version|h)=|\d+\.\d+\.\d+|[.-][0-9a-f]{8,}\./.test(u.pathname + u.search)).map(u => u.pathname)));
  }],
  ['web-zoom', 'у вкладці браузера зум лишається', async env => {
    const page = await open(env, { mode: 'web' });
    const bad = [];
    const v = await page.evaluate(() => document.querySelector('meta[name=viewport]')?.content || '');
    if (/user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0+)?\b/.test(v)) bad.push('viewport забороняє зум');
    if (await gesture(page)) bad.push('gesturestart скасовано');
    if (page.cdp && !(await pinch(page) > 1.05)) bad.push('щипок не збільшує');
    return verdict(bad);
  }],
  ['web-copy', 'у вкладці браузера текст копіюється', async env => {
    const page = await open(env, { mode: 'web' });
    const got = await picks(page, null);
    if (!got.length) return na('нема видимого тексту');
    return got.some(g => g.picked) ? ok() : no('жоден напис не виділяється: ' + got.map(g => g.name).join(' · '));
  }],
  ['zoom-ios', 'іконка iPhone: два пальці не збільшують (A25)', async env => {
    const page = await open(env);
    return await gesture(page) ? ok() : no('gesturestart не скасовано');
  }],
  ['zoom-pinch', 'іконка: щипок не збільшує — touch-action (справжній жест, Android)', async env => {
    const page = await open(env, { mode: 'droid' });
    if (!page.cdp) return na('щипок є лише в Chromium');
    const s = await pinch(page);
    return s <= 1.02 ? ok() : no(`масштаб після щипка ${s.toFixed(1)}`);
  }],
  ['zoom-tap', 'іконка: подвійний дотик по кнопці не збільшує (A24)', async env => {
    const page = await open(env, { mode: env.engine === 'chromium' ? 'droid' : 'ios' });   // WebKit приладу не грає Android (maxTouchPoints 0)
    const r = await page.evaluate(taps => {
      const list = [...document.querySelectorAll(taps)].filter(__nc.shown);
      return { n: list.length, bad: list.filter(el => { for (let n = el; n; n = n.parentElement) if (getComputedStyle(n).touchAction !== 'auto') return false; return true; }).map(__nc.name) };
    }, TAPS);
    return r.n ? verdict(r.bad) : na('нема кнопок');
  }],
  ['zoom-out', 'замок зуму відпускає: фокус у полі · масштаб уже змінено', async env => {
    const page = await open(env);
    const bad = [];
    await probeField(page);
    await page.focus('#__nc_field');
    await page.waitForTimeout(80);
    if (await gesture(page)) bad.push('у полі щипок скасовано');
    await page.evaluate(() => document.getElementById('__nc_field').remove());
    if (page.cdp) {
      await page.evaluate(() => document.activeElement?.blur());
      await page.cdp.send('Emulation.setPageScaleFactor', { pageScaleFactor: 2 });
      await page.waitForTimeout(200);
      if (await gesture(page) && await gesture(page, 'gesturechange', 0.6)) bad.push('зі збільшеного не вийти: щипок назад скасовано');
    }
    return verdict(bad);
  }],
  ['zoom-shadow', 'замок зуму відпускає: фокус у полі всередині Shadow DOM', async env => {
    const page = await open(env);
    await page.evaluate(() => {
      const host = document.body.appendChild(document.createElement('div'));
      const field = host.attachShadow({ mode: 'open' }).appendChild(document.createElement('input'));
      field.style.fontSize = '16px';
      field.focus();
    });
    await page.waitForTimeout(80);
    return await gesture(page) ? no('поле в Shadow DOM: щипок скасовано') : ok();
  }],
  ['field', 'іконка: поле не наближає екран — літери ≥ 16 px (A24)', async env => {
    const page = await open(env);
    const r = await page.evaluate(() => {
      const list = [...document.querySelectorAll('input,select,textarea')].filter(el => !/^(checkbox|radio|range|button|submit|reset|color|image|file|hidden)$/.test(el.type));
      return { n: list.length, bad: list.filter(el => parseFloat(getComputedStyle(el).fontSize) < 16).map(el => `${__nc.name(el)} ${getComputedStyle(el).fontSize}`) };
    });
    return r.n ? verdict(r.bad, `полів ${r.n}`) : na('полів у розмітці нема');
  }],
  ['highlight', 'нема сірого прямокутника під пальцем (A24)', async env => {
    const page = await open(env);
    const r = await page.evaluate(taps => {
      if (getComputedStyle(document.body).webkitTapHighlightColor === undefined) return null;
      return [...document.querySelectorAll(taps + ',h1,h2,h3,[tabindex]')].filter(__nc.shown)
        .filter(el => !/(,\s*0\)|transparent)$/.test(getComputedStyle(el).webkitTapHighlightColor)).map(__nc.name);
    }, TAPS);
    return r ? verdict(r) : na('рушій не віддає tap-highlight');
  }],
  ['press', 'кнопка не німа: видно відгук на натиск (A24, A67)', async env => {
    const page = await open(env);
    const count = await page.evaluate(taps => (__nc.taps = [...document.querySelectorAll(taps)].filter(el => __nc.shown(el) && !el.disabled)).length, TAPS);
    const bad = []; let n = 0;
    const look = i => page.evaluate(i => {
      const el = __nc.taps[i];
      return [el, ...[...el.querySelectorAll('*')].slice(0, 6)].flatMap(node => [null, '::before', '::after'].map(p => {
        const s = getComputedStyle(node, p);
        return [s.opacity, s.backgroundColor, s.backgroundImage, s.color, s.filter, s.transform, s.scale, s.boxShadow, s.borderColor].join('|');
      })).join('§');
    }, i);
    let again = false;
    for (let i = 0; i < count && n < 24; i++) {
      const at = await page.evaluate(i => {
        const el = __nc.taps[i];
        if (!el.isConnected) return null;
        el.scrollIntoView({ block: 'center', inline: 'center' });
        const r = el.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
        return el.contains(document.elementFromPoint(x, y)) ? { x, y, name: __nc.name(el) } : null;
      }, i);
      if (!at) continue;
      n++;
      const before = await look(i);   // спокій: палець не «наводить» перед дотиком, тож і :hover під ним — відгук
      await page.mouse.move(at.x, at.y);
      await page.mouse.down();
      await page.waitForTimeout(140);
      const after = await look(i).catch(() => '');
      await page.mouse.move(1, 1);   // відпускаємо осторонь: кнопка не спрацьовує
      await page.mouse.up();
      await page.waitForTimeout(40);
      if (before === after) {
        if (!again) { again = true; i--; n--; continue; }   // другий замір: кнопка могла ще рухатись
        bad.push(at.name);
      }
      again = false;
    }
    return n ? verdict(bad, `натиснуто ${n}`) : na('нема видимих кнопок');
  }],
  ['hover', 'наведення не липне під пальцем: :hover — лише миші (NATIVE-1, крок 4)', async env => {
    const page = await open(env);
    const { stuck, loose, closed, n } = await page.evaluate(() => {
      const HOVER = /:hover(?![\w-])/, out = { stuck: [], loose: [], closed: 0, n: 0 };
      /* телефон очима CSS: справжнього пальця рушії підробляють по-різному, тож умови про палець і мишу підставляємо самі.
         samsung — телефони, що звуть палець мишею в hover:hover (ctrl.blog/entry/css-media-hover-samsung.html) */
      const ON = '(min-width:0px)', OFF = '(max-width:0px)';
      const live = (text, samsung) => !text || matchMedia(text
        .replace(/\(\s*any-hover\s*(:\s*hover\s*)?\)|\(\s*any-pointer\s*:\s*fine\s*\)|\(\s*hover\s*(:\s*hover\s*)?\)/g, samsung ? ON : OFF)
        .replace(/\(\s*pointer\s*:\s*fine\s*\)/g, OFF)
        .replace(/\(\s*hover\s*:\s*none\s*\)/g, samsung ? OFF : ON)
        .replace(/\(\s*pointer\s*(:\s*coarse\s*)?\)/g, ON)).matches;
      const parts = text => { const list = ['']; let deep = 0; for (const c of text) { if (c === '(') deep++; if (c === ')') deep--; if (c === ',' && !deep) list.push(''); else list[list.length - 1] += c; } return list.map(x => x.trim()); };
      const bare = text => text.replace(/:(is|where)\([^()]*:hover(?![\w-])[^()]*\)|:hover(?![\w-])/g, '');
      /* «кнопка, кнопка:hover { те саме }» нічого не міняє: так гасять чуже наведення */
      const guilty = text => { const all = parts(text); return all.filter(x => HOVER.test(x) && !all.includes(bare(x))); };
      const draws = style => [...style].some(name => name !== 'cursor');
      const walk = (rules, phone, samsung, above) => {
        for (const r of rules) {
          let p = phone, s = samsung, who = above;
          const media = r.media?.mediaText;
          if (media) { p &&= live(media, false); s &&= live(media, true); }
          if (r instanceof CSSSupportsRule && !CSS.supports(r.conditionText)) continue;
          if (r.selectorText) { const own = guilty(r.selectorText); who = own.length ? own : above; }
          if (r.style && who.length && draws(r.style)) { out.n++; if (p) out.stuck.push(who[0]); else if (s) out.loose.push(who[0]); }
          if (r.styleSheet) sheet(r.styleSheet, p, s);
          else if (r.cssRules) walk(r.cssRules, p, s, who);
        }
      };
      const sheet = (one, phone, samsung) => {
        let rules; try { rules = one.cssRules; } catch { out.closed++; return; }
        if (one.disabled) return;
        const media = one.ownerRule ? '' : one.media?.mediaText;
        walk(rules, phone && live(media, false), samsung && live(media, true), []);
      };
      const roots = [document, ...[...document.querySelectorAll('*')].map(el => el.shadowRoot).filter(Boolean)];
      for (const root of roots) for (const one of [...root.styleSheets, ...(root.adoptedStyleSheets ?? [])]) sheet(one, true, true);
      out.stuck = [...new Set(out.stuck)]; out.loose = [...new Set(out.loose)];
      return out;
    });
    const short = list => list.map(x => x.length > 60 ? x.slice(0, 59) + '…' : x);
    const rest = closed ? ` · чужих таблиць стилів, яких не прочитати: ${closed}` : '';
    if (stuck.length) return no(verdict(short(stuck)).msg + rest);
    if (loose.length) return eye('лише (hover:hover) — деякі Samsung звуть так і палець; додай and (pointer:fine): ' + verdict(short(loose)).msg + rest);
    return closed ? eye('прочитане чисте' + rest) : ok(n ? `правил наведення ${n}, усі — для миші` : 'правил наведення нема');
  }],
  ['touchstart', 'iPhone показує :active — є слухач touchstart', async env => {
    const page = await open(env);
    return await page.evaluate(() => __nc.touch || !!document.body.ontouchstart || document.body.hasAttribute('ontouchstart'))
      ? ok() : no('нема слухача touchstart — :active на iPhone може не спрацювати');
  }],
  ['select', 'іконка: напис не виділяється (A24)', async env => {
    const page = await open(env);
    const bad = await page.evaluate(taps => [...document.querySelectorAll(taps)].filter(el => __nc.shown(el) && el.tagName !== 'A' && el.innerText?.trim() && getComputedStyle(el).userSelect !== 'none').map(__nc.name), TAPS);
    for (const g of await picks(page, null)) if (g.picked) bad.push(g.name);
    return verdict(bad);
  }],
  ['menu', 'іконка: довгий дотик на Android не відкриває меню', async env => {
    const page = await open(env, { mode: 'droid' });
    const r = await page.evaluate(() => {
      const el = __nc.texts()[0];
      if (!el) return null;
      const e = new MouseEvent('contextmenu', { bubbles: true, cancelable: true });
      el.dispatchEvent(e);
      return e.defaultPrevented;
    });
    return r === null ? na('нема видимого тексту') : r ? ok() : no('contextmenu на написі не скасовано');
  }],
  ['copy', 'іконка: поле й те, що копіюють, виділяються (винятки)', async env => {
    const page = await open(env);
    const marked = await picks(page, '[data-copy]');
    const bad = marked.filter(g => !g.picked).map(g => g.name + ' не виділяється');
    await probeField(page);
    if (await page.evaluate(() => getComputedStyle(document.getElementById('__nc_field')).userSelect === 'none')) bad.push('поле не виділяється');
    return verdict(bad, marked.length ? `data-copy: ${marked.length}` : 'поле; [data-copy] на екрані нема — перелік винятків звір очима');
  }],
  ['width', 'сторінка не ширша за екран, і все досяжне (не їздить убік)', async env => {
    const page = await open(env);
    const r = await page.evaluate(taps => {
      const real = document.documentElement.scrollWidth;
      const scrolls = el => { for (let n = el.parentElement; n && n !== document.body; n = n.parentElement) if (/auto|scroll/.test(getComputedStyle(n).overflowX) && n.scrollWidth > n.clientWidth) return true; return false; };
      const lost = [...document.querySelectorAll(taps + ',input:not([type=hidden]),textarea')].filter(el => {
        const r = el.getBoundingClientRect();
        return __nc.shown(el) && r.left + r.width / 2 > 376 && !el.closest('[inert],[aria-hidden=true]') && !scrolls(el);
      }).map(__nc.name);
      const probe = document.body.appendChild(document.createElement('div'));
      probe.style.cssText = 'width:900px;height:1px';
      return { real, lost, probe: document.documentElement.scrollWidth };
    }, TAPS);
    if (r.lost.length) return no('за правим краєм, не догорнути: ' + r.lost.slice(0, 4).join(' · '));
    if (r.real > 376) return no(`вже ширша: ${r.real} px`);
    return r.probe > 376 ? no(`широкий елемент розтягує сторінку до ${r.probe} px`) : ok();
  }],
  ['overscroll', 'іконка: край не тягнеться «гумкою» (A24)', async env => {
    const page = await open(env);
    const v = await page.evaluate(() => getComputedStyle(document.documentElement).overscrollBehaviorY);
    return v === 'none' ? ok() : no(`overscroll-behavior-y на html: ${v}, треба none`);
  }],
  ['safe', 'під чубчиком і смугою жестів нема вмісту (A10) — відступи 47 і 34 px', async env => {
    const page = await open(env);
    if (!page.cdp) return na('відступи підставляє лише Chromium');
    await page.cdp.send('Emulation.setSafeAreaInsetsOverride', { insets: { top: 47, bottom: 34 } });
    await page.waitForTimeout(150);
    return verdict(await page.evaluate(taps => {
      scrollTo(0, 0);
      const fixed = el => { for (let n = el; n; n = n.parentElement) if (/fixed|sticky/.test(getComputedStyle(n).position)) return true; return false; };
      const list = new Set([...__nc.texts(), ...[...document.querySelectorAll(taps)].filter(__nc.shown)]);
      return [...list].filter(el => {
        const r = el.getBoundingClientRect();
        const hit = document.elementFromPoint(Math.min(374, Math.max(0, r.left + r.width / 2)), Math.min(811, Math.max(0, r.top + r.height / 2)));
        return el.contains(hit) && (r.top < 46 || (fixed(el) && r.bottom > 779));
      }).map(__nc.name);
    }, TAPS));
  }],
  ['blink', 'тема не блимає на старті (A5)', async env => {
    const bad = [];
    const key = await (await open(env)).evaluate(() => document.documentElement.dataset.nativeTheme || '');
    for (const scheme of ['light', 'dark']) {
      const theme = key ? { key, value: scheme === 'dark' ? 'light' : 'dark' } : null;
      const page = await open(env, { scheme, theme });
      const [first, last] = await page.evaluate(() => [__nc.first, __nc.paint()]);
      if (first !== last) bad.push(`система ${scheme}: перший кадр ${first} → ${last}`);
    }
    return verdict(bad, key ? 'з вибором, протилежним системі' : 'за системною темою; свій вибір теми продукту не перевірено');
  }],
  ['start', 'переходи не грають самі на старті (A27)', async env => {
    const page = await open(env, { keepDialogs: true });
    const runs = await page.evaluate(() => __nc.runs);
    return runs.length ? no([...new Set(runs)].slice(0, 4).join(' · ')) : ok();
  }],
  ['retheme', 'зміна теми не розмазується переходами (A27)', async env => {
    const page = await open(env);
    const runs = await page.evaluate(async () => {
      const root = document.documentElement;
      const wait = () => new Promise(done => setTimeout(done, 150));
      await wait();
      __nc.runs.length = 0;
      root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
      await wait();
      return [...new Set(__nc.runs)];
    });
    if (!runs.length) return ok();
    const msg = runs.slice(0, 4).join(' · ');
    return page.pack ? no(msg) : eye('переходи на зміні data-theme: ' + msg);
  }],
  ['keeps', 'запущений перехід доходить і після зміни теми (transitionend)', async env => {
    const page = await open(env);
    const done = await page.evaluate(async () => {
      const wait = ms => new Promise(r => setTimeout(r, ms));
      const el = document.body.appendChild(document.createElement('div'));
      el.style.cssText = 'position:fixed;left:0;top:200px;width:20px;height:20px;transition:transform .5s';
      let ended = false;
      el.addEventListener('transitionend', () => { ended = true; });
      getComputedStyle(el).transform;
      el.style.transform = 'translateX(100px)';
      await wait(150);
      const root = document.documentElement;
      root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
      await wait(900);
      return ended;
    });
    return done ? ok() : no('перехід скасовано: transitionend не прийшов — шторка, що чекає його, лишиться відкритою');
  }],
  ['scheme', 'системні поля й клавіатура міняють тему (A24, A41)', async env => {
    const page = await open(env);
    return await page.evaluate(() => getComputedStyle(document.documentElement).colorScheme !== 'normal' || !!document.querySelector('meta[name=color-scheme]'))
      ? ok() : no('color-scheme не заданий');
  }],
  ['button', 'нема сірої системної кнопки (A24)', async env => {
    const page = await open(env);
    return verdict(await page.evaluate(() => {
      const host = document.body.appendChild(document.createElement('div'));
      const plain = host.attachShadow({ mode: 'open' }).appendChild(document.createElement('button'));
      const sys = getComputedStyle(plain).backgroundColor;
      const out = [...document.querySelectorAll('button')].filter(__nc.shown).filter(el => getComputedStyle(el).backgroundColor === sys && getComputedStyle(el).borderStyle.includes('outset')).map(__nc.name);
      host.remove();
      return out;
    }));
  }],
  ['hidden', 'прихований елемент не видно (A36, A129)', async env => {
    const page = await open(env);
    return verdict(await page.evaluate(() => [...document.querySelectorAll('[hidden]:not([hidden=until-found])')].filter(el => el.getClientRects().length).map(__nc.name)));
  }],
  ['ghost', 'дотик не влучає в шар, що щойно відкрився (A129)', async env => {
    const page = await open(env);
    await page.evaluate(() => {
      const make = (css, text) => { const b = document.createElement('button'); b.textContent = text; b.style.cssText = css; return b; };
      const under = make('position:fixed;left:100px;top:300px;width:160px;height:60px;z-index:2147483646', 'відкрити');
      under.addEventListener('pointerdown', () => {
        const over = make('position:fixed;left:60px;top:260px;width:240px;height:140px;z-index:2147483647', 'шар');
        over.addEventListener('click', () => { window.__ghost = true; });
        document.body.appendChild(over);
      }, { once: true });
      document.body.appendChild(under);
    });
    await page.touchscreen.tap(180, 330);
    await page.waitForTimeout(200);
    if (!await page.evaluate(() => !!window.__ghost)) return ok();
    return page.pack ? no('клік того самого дотику влучив у новий шар') : eye('загального запобіжника нема — перевір шари, що відкриваються на pointerdown');
  }],
  ['redraw', 'кнопка, що перемалювалась під пальцем, діє (A129)', async env => {
    const page = await open(env);
    await page.evaluate(() => {
      const b = document.createElement('button');
      b.style.cssText = 'position:fixed;left:100px;top:300px;width:160px;height:60px;z-index:2147483647';
      b.innerHTML = '<span style="display:block;height:60px">раз</span>';
      b.addEventListener('pointerdown', () => { b.innerHTML = '<span style="display:block;height:60px">два</span>'; });
      b.addEventListener('click', () => { window.__redraw = (window.__redraw || 0) + 1; });
      document.body.appendChild(b);
    });
    await page.touchscreen.tap(180, 330);
    await page.waitForTimeout(200);
    const n = await page.evaluate(() => window.__redraw || 0);
    return n === 1 ? ok() : no(`справжній клік: ${n} замість 1`);
  }],
  ['keys', 'після дотику, що відкрив шар, клавіатура діє (A129)', async env => {
    const page = await open(env);
    await page.evaluate(() => {
      const make = (css, text) => { const b = document.createElement('button'); b.textContent = text; b.style.cssText = css; return document.body.appendChild(b); };
      const under = make('position:fixed;left:100px;top:300px;width:160px;height:60px;z-index:2147483646', 'відкрити');
      under.addEventListener('touchend', e => e.preventDefault());   // клік цього дотику не приходить
      under.addEventListener('pointerdown', () => make('position:fixed;left:60px;top:260px;width:240px;height:140px;z-index:2147483647', 'шар'), { once: true });
      make('position:fixed;left:100px;top:500px;width:160px;height:60px;z-index:2147483646', 'інша').id = '__nc_other';
      document.getElementById('__nc_other').addEventListener('click', () => { window.__keys = true; });
    });
    await page.touchscreen.tap(180, 330);
    await page.focus('#__nc_other');
    await page.keyboard.press('Enter');
    return await page.evaluate(() => !!window.__keys) ? ok() : no('Enter на іншій кнопці проковтнуто');
  }],
  ['motion', '«менше руху» діє (A27)', async env => {
    const page = await open(env, { reduced: true });
    return verdict(await page.evaluate(() => {
      const long = v => Math.max(0, ...v.split(',').map(t => parseFloat(t) * (t.trim().endsWith('ms') ? 0.001 : 1) || 0));
      return [...document.querySelectorAll('body *')].filter(__nc.shown).filter(el => [null, '::before', '::after'].some(p => {
        const s = getComputedStyle(el, p);
        if (p && s.content === 'none') return false;
        return (s.animationName !== 'none' && (long(s.animationDuration) > 0.05 || s.animationIterationCount.includes('infinite'))) ||
          (long(s.transitionDuration) > 0.2 && /all|transform|translate|scale|rotate|top|left|height|width/.test(s.transitionProperty));
      })).map(__nc.name);
    }));
  }],
  ['hit', 'зона дотику ≥ 44 pt і не накрита (A73)', async env => {
    const page = await open(env);
    return verdict(await page.evaluate(taps => [...document.querySelectorAll(taps + ',input:not([type=hidden])')].filter(el => __nc.shown(el) && !el.disabled).map(el => {
      if (el.tagName === 'A' && getComputedStyle(el).display === 'inline' && el.parentElement.textContent.trim() !== el.textContent.trim()) return null;
      if (el.closest('[inert]') || getComputedStyle(el).pointerEvents === 'none') return null;
      let zone = el.tagName === 'INPUT' && el.closest('label') || el;
      zone.scrollIntoView({ block: 'center', inline: 'center' });
      const mid = n => { const r = n.getBoundingClientRect(); return { r, x: r.left + r.width / 2, y: r.top + r.height / 2 }; };
      let { r, x, y } = mid(zone);
      if (x < 0 || x >= innerWidth || y < 0 || y >= innerHeight) return null;   // поза екраном судить width
      for (let n = zone.parentElement; n && n !== document.body; n = n.parentElement) {   // згорнуте чи обрізане предком — його не видно
        const c = n.getBoundingClientRect();
        if (getComputedStyle(n).overflow !== 'visible' && (x < c.left || x > c.right || y < c.top || y > c.bottom)) return null;
      }
      const name = `${__nc.name(el)} ${Math.round(r.width)}×${Math.round(r.height)}`;
      const hit = document.elementFromPoint(x, y);
      if (!zone.contains(hit)) {
        const label = [...el.labels || []].find(l => l.contains(hit));
        if (label) { zone = label; ({ r, x, y } = mid(zone)); }
        else {
          const over = hit?.closest('dialog[open],[role=dialog],[aria-modal=true]');
          return over && !over.contains(el) ? null : name + ' накрито';   // під відкритим вікном — не вада
        }
      }
      if (r.width >= 43.5 && r.height >= 43.5) return null;
      return [[-21.5, 0], [21.5, 0], [0, -21.5], [0, 21.5]].every(([dx, dy]) => zone.contains(document.elementFromPoint(x + dx, y + dy))) ? null : name;
    }).filter(Boolean), TAPS));
  }],
  ['exact', 'iPhone не перекручує точні літери (A24)', async env => {
    const page = await open(env);
    const r = await page.evaluate(() => { const l = [...document.querySelectorAll('[data-exact]')]; return { n: l.length, bad: l.filter(el => el.getAttribute('autocorrect') !== 'off' || !/^(off|none)$/.test(el.getAttribute('autocapitalize'))).map(__nc.name) }; });
    return r.n ? verdict(r.bad) : na('полів data-exact нема — пошук за довідником, коди, прізвища звір очима');
  }],
  ['turn-free', 'чуже вікно прибрали з дерева — порада про поворот виходить', async env => {
    const page = await open(env);
    if (await page.evaluate(() => document.documentElement.dataset.nativeTurn === 'off')) return na('вимкнено: data-native-turn="off"');
    await page.evaluate(() => { const d = document.body.appendChild(document.createElement('dialog')); d.id = '__nc_dialog'; d.textContent = 'чуже'; d.setAttribute('open', ''); });
    await page.setViewportSize({ width: 812, height: 375 });
    await page.waitForTimeout(450);
    await page.evaluate(() => document.getElementById('__nc_dialog').remove());
    const came = await page.waitForFunction(() => [...document.querySelectorAll('dialog[open]')].some(__nc.shown), null, { timeout: 2000 }).then(() => true, () => false);
    if (came) return ok();
    return page.pack ? no('чуже вікно прибрано remove() — порада не вийшла') : eye('після remove() чужого вікна порада не вийшла');
  }],
  ['vh', 'видима висота з клавіатурою: --native-vh (A12)', async env => {
    const page = await open(env);
    if (!page.pack) return na('застосунок зі своїм кодом: кнопку під полем перевір на телефоні');
    const r = await page.evaluate(async () => {
      Object.defineProperty(visualViewport, 'height', { configurable: true, get: () => 430 });
      visualViewport.dispatchEvent(new Event('resize'));
      await new Promise(done => setTimeout(done, 100));
      return getComputedStyle(document.documentElement).getPropertyValue('--native-vh').trim();
    });
    return r === '430px' ? ok() : no(`після клавіатури --native-vh = ${r || 'нема'}`);
  }],
  ['turn', 'іконка iPhone набік: вікно з виходом, не замок (A23)', async env => {
    const page = await open(env);
    if (await page.evaluate(() => document.documentElement.dataset.nativeTurn === 'off')) return na('вимкнено: data-native-turn="off"');
    const side = async () => { await page.setViewportSize({ width: 812, height: 375 }); await page.waitForTimeout(450); };
    const up = async (h = 812) => { await page.setViewportSize({ width: 375, height: h }); await page.waitForTimeout(450); };
    /* вікно повороту — те, що з'явилось від повороту; чуже (вітання, перший вхід) прибираємо перед ним і не рахуємо */
    const clear = () => page.evaluate(async () => { const list = [...document.querySelectorAll('dialog[open]')].filter(el => el !== window.__ncTurn); list.forEach(el => el.close()); if (list.length) await new Promise(done => setTimeout(done, 200)); });
    const panel = () => page.evaluate(() => { const el = window.__ncTurn; return !!el?.open && __nc.shown(el) && !el.classList.contains('is-closing'); });
    const comes = () => page.waitForFunction(() => { const el = [...document.querySelectorAll('dialog[open]')].find(el => __nc.shown(el) && !el.classList.contains('is-closing')); if (el) window.__ncTurn = el; return !!el; }, null, { timeout: 2500 }).then(() => true, () => false);
    await clear();
    await side();
    if (!await comes()) return no('набік — вікна з виходом нема');
    const button = page.locator('dialog[open] button:visible').first();
    if (!await button.count()) return no('у вікні нема кнопки виходу');
    await button.click();
    await page.waitForTimeout(700);
    if (await panel()) return no('кнопка не прибирає вікно');
    await up(330);
    if (await panel()) return no('виходить над клавіатурою вертикального телефона (375×330)');
    await up();
    await clear();
    await side();
    if (!await comes()) return no('сторч і знову набік — вікно не виходить');
    await up();
    await page.waitForTimeout(400);
    if (await panel()) return no('телефон сторч — вікно лишилось');
    await page.waitForFunction(() => !window.__ncTurn.open, null, { timeout: 2500 }).catch(() => {});   // поки вікно не пішло, поле під ним не бере фокус
    await clear();
    await probeField(page);
    await page.focus('#__nc_field');
    await side();
    return await panel() ? no('виходить, поки людина пише в полі') : ok();
  }],
];

async function run(env, only, jobs = 4) {
  const list = CHECKS.filter(([id]) => !only || only.includes(id));
  const out = new Array(list.length);
  let next = 0;
  await Promise.all(Array.from({ length: Math.min(jobs, list.length) }, async () => {
    while (next < list.length) {
      const i = next++, [id, title, check] = list[i], own = { ...env, contexts: [] };
      try { out[i] = { id, title, ...await check(own) }; }
      catch (e) { out[i] = { id, title, ...no('прилад упав: ' + e.message.split('\n')[0]) }; }
      await Promise.all(own.contexts.map(c => c.close().catch(() => {})));
    }
  }));
  return out;
}

async function serve(handler) {
  const server = createServer((req, res) => {
    const path = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    const body = handler(path);
    if (body == null) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'content-type': TYPES[extname(path)] || TYPES['.html'], 'cache-control': 'no-store' });
    res.end(body);
  });
  await new Promise(done => server.listen(0, '127.0.0.1', done));
  return { base: `http://127.0.0.1:${server.address().port}`, close: () => server.close() };
}

/* ── зуби ── */
const PAGE = `<!doctype html><html lang="uk" data-native-theme="t"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="format-detection" content="telephone=no">
<meta name="color-scheme" content="light dark">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="manifest" href="app.webmanifest">
<link rel="stylesheet" href="native.css?v=0.1.1">
<script src="native.js?v=0.1.1"></script>
<style>
html{background:#fff;color:#111} html[data-theme=dark]{background:#111;color:#eee}
body{margin:0;padding:var(--native-top) 16px var(--native-bottom);font:16px sans-serif}
h1{margin-top:0;transition:color .3s}
.btn,summary,.row a,.row label{display:flex;align-items:center;min-height:44px;min-width:44px;background-color:#8883;margin:8px 0;transition:background-color .3s}
.field{font-size:13px;height:44px;width:100%}
.flex{display:flex}
.card{width:80px;height:20px;background:#c84;transition:transform .5s}
.ready .card{transform:translateX(40px)}
.spin{width:20px;height:20px;background:#48c;animation:s 1s linear infinite}
@keyframes s{to{transform:rotate(1turn)}}
</style></head><body>
<main>
<h1>Заголовок сторінки</h1><p>Звичайний напис для людини</p><p data-copy>Адреса будинку сорок два</p>
<button class="btn">Кнопка</button>
<div class="row"><a href="#a">Посилання окремо</a><label><input type="checkbox"> Прапорець</label></div>
<details><summary>Ще</summary>текст</details>
<input class="field" aria-label="поле"><input class="field" data-exact autocorrect="off" aria-label="код">
<div class="flex" hidden>Прихований напис</div>
<div class="wide" style="overflow-x:auto"><div style="width:900px;display:flex;justify-content:flex-end"><button class="btn">У блоці</button></div></div>
<div class="card"></div><div class="spin"></div>
</main>
<script type="module">document.body.offsetWidth; document.body.classList.add('ready');</script>
</body></html>`;

/* зворотні зуби: правильна сторінка, на якій суддя колись помилявся (Світло УЗ, 02.01.2027), — мусить лишитись ✓ */
const FINE = {
  'hit:veil': [['page', '<main>', '<div id="v" style="position:fixed;inset:0;z-index:9;background:#000"></div><script>document.documentElement.dataset.veil="";setTimeout(()=>{document.getElementById("v").remove();delete document.documentElement.dataset.veil},1500)</script><main>']],
  'hover:mouse': [['page', '</style>', '@media (hover:hover) and (pointer:fine){.btn:hover{color:red}}@media (min-width:1024px){.btn:hover{color:red}}.btn,.btn:is(:hover,:active){color:#123}.btn:hover{cursor:pointer}</style>']],
  'turn:welcome': [['page', '<main>', '<dialog id="hi">Вітаємо</dialog><script>let wide=false;addEventListener("resize",()=>{const now=innerWidth>500;if(wide&&!now)setTimeout(()=>{if(!hi.open)hi.showModal()},100);wide=now})</script><main>']],
};

/* пункт → вада: [файл, що шукати, чим замінити]; 'page' — сама сторінка */
const BAITS = {
  'head-fit': [['page', ', viewport-fit=cover', '']],
  'head-app': [['page', '<meta name="apple-mobile-web-app-capable" content="yes">', ''], ['page', '<link rel="manifest" href="app.webmanifest">', '']],
  'head-tel': [['page', '<meta name="format-detection" content="telephone=no">', '']],
  'version': [['page', 'native.js?v=0.1.1', 'native.js']],
  'web-zoom': [['native.css', ':root[data-native-lock],', ':root,']],
  'web-copy': [['native.css', ':where(:root[data-native=app]) body,:where(:root[data-native=app]) body :where(*){', 'body,body :where(*){']],
  'zoom-ios': [['native.js', "if (event.cancelable && root.hasAttribute('data-native-lock')) event.preventDefault();", '']],
  'zoom-pinch': [['native.css', 'touch-action:pan-x pan-y;', '']],
  'zoom-tap': [['native.css', 'touch-action:pan-x pan-y;', ''], ['native.css', 'touch-action:manipulation;', '']],
  'zoom-out': [['native.js', 'app && !editing() && scale() <= 1.02', 'app']],
  'field': [['native.css', 'font-size:max(16px,var(--native-field-size,16px))!important;', '']],
  'highlight': [['native.css', '-webkit-tap-highlight-color:transparent;', '']],
  'press': [['native.css', 'opacity:var(--native-press,.6);', '']],
  'hover': [['page', '</style>', '.btn:hover{color:red}</style>']],
  'touchstart': [['native.js', "d.addEventListener('touchstart', () => {}, { passive: true });", '']],
  'select': [['native.css', '-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;', '']],
  'menu': [['native.js', 'if (installed() && at.closest', 'if (false && at.closest']],
  'copy': [['native.css', '-webkit-user-select:text;user-select:text;', '-webkit-user-select:none;user-select:none;']],
  'width': [['native.css', ':where(html,body){overflow-x:clip;}', '']],
  'overscroll': [['native.css', 'overscroll-behavior-y:none;', '']],
  'safe': [['page', 'padding:var(--native-top) 16px var(--native-bottom)', 'padding:0 16px']],
  'blink': [['native.js', '    paint();\n', '    setTimeout(paint, 150);\n']],
  'start': [['native.js', '  freeze();\n\n  /* тема', '\n  /* тема'], ['native.js', '    booted = true;\n    freeze();', '    booted = true;']],
  'retheme': [['native.js', "new MutationObserver(freeze).observe(root, { attributes: true, attributeFilter: ['data-theme'] });", '']],
  'scheme': [['page', '<meta name="color-scheme" content="light dark">', ''], ['native.css', 'color-scheme:only light;', ''], ['native.css', 'color-scheme:dark;', '']],
  'button': [['native.css', ':where(button){background:none;border:0;color:inherit;font:inherit;}', ''], ['page', 'background-color:#8883;', '']],
  'hidden': [['native.css', '[hidden]:not([hidden=until-found]){display:none!important;}', '']],
  'ghost': [['native.js', 'ghost = { at: down.at, till: event.timeStamp + 700 };', ';']],
  'redraw': [['native.js', 'at?.closest(TAP) ?? at', 'at']],
  'motion': [['native.css', '@media(prefers-reduced-motion:reduce){', '@media(max-width:1px){']],
  'hit': [['page', 'min-height:44px;min-width:44px;', 'height:24px;min-width:44px;']],
  'exact': [['page', 'data-exact autocorrect="off"', 'data-exact'], ['native.js', "field.setAttribute('autocorrect', 'off');", ';']],
  'vh': [['native.js', "root.style.setProperty('--native-vh', height = now);", ';']],
  'turn': [['native.js', 'turn.showModal();', ';']],
  'turn:stays': [['native.js', 'else if (turn?.open) turn.close();', '']],
  'turn-free': [['native.js', 'childList: true, ', '']],
  'keys': [['native.js', ' || event.detail === 0', '']],
  'zoom-shadow': [['native.js', 'while (at?.shadowRoot?.activeElement) at = at.shadowRoot.activeElement;', '']],
  'keeps': [['native.css', 'transition-duration:0s!important;transition-delay:0s!important;', 'transition:none!important;']],
  /* друга вада того ж пункту — «пункт:назва» */
  'hover:nested': [['page', '</style>', '.btn{@media (max-width:600px){&:hover{color:red}}}</style>']],
  'hover:not': [['page', '</style>', '@media not all and (hover:none) and (pointer:fine){.btn:hover{color:red}}</style>']],
  'head-app:browser': [['app.webmanifest', '"standalone"', '"browser"']],
  'width:cut': [['page', '<div class="wide" style="overflow-x:auto">', '<div class="wide">']],
  'hit:cover': [['page', '<div class="card"></div>', '<div style="position:fixed;inset:0;z-index:5"></div><div class="card"></div>']],
  'exact:caps': [['native.js', "field.setAttribute('autocapitalize', 'off');", '']],
  'overscroll:contain': [['native.css', 'overscroll-behavior-y:none;', 'overscroll-behavior-y:contain;']],
};

/* «подивись»: не вада на всякому телефоні, але суддя мусить сказати ⚠ */
const LOOK = {
  'hover:samsung': [['page', '</style>', '@media (hover:hover){.btn:hover{color:red}}</style>']],
};

async function selftest(browser) {
  const files = { page: PAGE, 'app.webmanifest': '{"display":"standalone"}', 'native.css': readFileSync(join(PKG, 'native.css'), 'utf8'), 'native.js': readFileSync(join(PKG, 'native.js'), 'utf8') };
  const missed = new Set();
  const server = await serve(path => {
    const [, id, name] = path.match(/^\/([\w:-]+)\/([\w.]+)$/) || [];
    const file = name === 'index.html' ? 'page' : name;
    if (!files[file]) return null;
    let text = files[file];
    for (const [f, from, to] of BAITS[id] || FINE[id] || LOOK[id] || []) if (f === file) {
      if (!text.includes(from)) missed.add(`${id}: вада не лягла в ${f} — «${from}»`);
      text = text.replaceAll(from, to);
    }
    return text;
  });
  const env = id => ({ browser, engine: 'chromium', url: `${server.base}/${id}/index.html`, settle: 200 });
  let good = 0, total = 0;
  const say = (pass, text) => { total++; good += pass; console.log(`${pass ? '✓' : '✗'} ${text}`); };
  const clean = await run(env('clean'), null, 6);
  const dirty = clean.filter(r => r.s !== '✓');
  say(!dirty.length, `сторінка з пакетом: ✓ ${clean.length - dirty.length}/${clean.length}${dirty.map(r => `\n    ${r.s} ${r.id}: ${r.msg}`).join('')}`);
  say(CHECKS.every(c => BAITS[c[0]]), 'у кожного пункту є своя вада');
  const ids = Object.keys(BAITS);
  const results = new Array(ids.length);
  let next = 0;
  await Promise.all(Array.from({ length: 6 }, async () => {
    while (next < ids.length) { const i = next++; results[i] = { ...(await run(env(ids[i]), [ids[i].split(':')[0]]))[0], id: ids[i] }; }
  }));
  for (const r of results) say(r.s === '✗' && !r.msg.startsWith('прилад упав'), `вада «${r.id}» → ${r.s} ${r.msg.slice(0, 110)}`);
  for (const r of await Promise.all(Object.keys(FINE).map(async id => ({ ...(await run(env(id), [id.split(':')[0]]))[0], id })))) say(r.s === '✓', `правильне «${r.id}» → ${r.s} ${(r.msg || '').slice(0, 110)}`);
  for (const id of Object.keys(LOOK)) { const r = (await run(env(id), [id.split(':')[0]]))[0]; say(r.s === '⚠', `«подивись» «${id}» → ${r.s} ${(r.msg || '').slice(0, 110)}`); }
  say(!missed.size, 'усі вади лягли в код' + [...missed].map(m => '\n    ' + m).join(''));
  server.close();
  console.log(`─── native_check selftest: ${good}/${total} ───`);
  return good === total ? 0 : 1;
}

async function main(args) {
  const only = args.includes('--only') ? args.splice(args.indexOf('--only'), 2)[1].split(',') : null;
  const target = args.find(a => !a.startsWith('--'));
  if (args.includes('--selftest') || target === 'selftest') {
    const browser = await pw.chromium.launch();
    const code = await selftest(browser);
    await browser.close();
    return code;
  }
  if (!target) { console.log('Запуск: node native_check.mjs <адреса|index.html|тека> [--webkit] [--only id,id] · --selftest'); return 2; }
  let url = target, server = null;
  if (!/^https?:/.test(target)) {
    let file = resolve(target);
    if (existsSync(file) && statSync(file).isDirectory()) file = join(file, 'index.html');
    if (!existsSync(file)) { console.log('✗ нема файла ' + file); return 2; }
    const root = dirname(file);
    server = await serve(path => {
      const p = join(root, path);
      return p.startsWith(root + sep) && existsSync(p) && statSync(p).isFile() ? readFileSync(p) : null;
    });
    url = `${server.base}/${basename(file)}`;
  }
  let fail = 0;
  for (const engine of args.includes('--webkit') ? ['chromium', 'webkit'] : ['chromium']) {
    const browser = await pw[engine].launch();
    const results = await run({ browser, engine, url, settle: 700 }, only, engine === 'webkit' ? 1 : 4);   // WebKit паралельно пригальмовує кадри — вироки плавали
    await browser.close();
    console.log(`── native_check · ${engine} · ${target}`);
    for (const r of results) console.log(`${r.s} ${r.id} — ${r.title}${r.msg ? ': ' + r.msg : ''}`);
    const n = s => results.filter(r => r.s === s).length;
    console.log(`─── ✓ ${n('✓')} · ✗ ${n('✗')} · ⚠ ${n('⚠')} · ⓘ ${n('ⓘ')} ───`);
    fail += n('✗');
  }
  server?.close();
  return fail ? 1 : 0;
}

process.exit(await main(process.argv.slice(2)));
