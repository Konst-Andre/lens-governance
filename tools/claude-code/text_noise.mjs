// живе доки: агент Claude Code пише тексти інтерфейсу для людей (продукти Konst). Дім — lens-governance:tools/claude-code/ (черга UI-VOICE п. 3; правило й пари — VOICE.md).
// «Технічний шум» — текст, який читається як інструкція до приладу: багато наказів поспіль, довге речення, стіна слів у вікні, слово машини чи канцелярія.
// Народився з пропуску Konst 22.12.2026 (QR, вікно «Додаймо QR Lens на екран»): VOICE.md агент читав, але ніхто не міряв — v1 і v2 пішли на телефон.
//
// Нічого запускати окремо не треба: ui_lint.mjs кличе цей суддя на кожному стані й друкує блок «ТЕКСТ ЛЮДИНІ», а ворота ui-review-gate.sh done
//   не дають позначки, коли шум стоїть у тексті ЦЬОГО диффу (старий текст продукту не чіпають). Обхід — done … --text-ok "<чому, ≥ 30 знаків>".
// Руками:  node text_noise.mjs --text "<чернетка>"  — до коду, 0,1 с · node text_noise.mjs <url|файл.html> [--scope <css>] [--state "<js>"]… · node text_noise.mjs selftest
//   схований текст (помилки, тости, порожні стани), якого на екрані зараз нема — просто з коду:  node text_noise.mjs --src <файл.mjs|html>…  (0,1 с). Ворота done роблять це самі на доданих рядках.
//   Народилось із пропуску Konst Світло УЗ, 24.12.2026: «…Код: phone AbortError.» у вікні сповіщень — стану збою ui_lint ніхто не показав, а правила про код помилки не було.
// Вивід: рядок на знахідку; exit 1, коли є шум. Чого не бачить: чи текст правдивий, теплий і потрібний — це чотири питання VOICE.md §1 і очі.
import { resolve } from 'node:path';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

// Пороги — замір, не смак: вироки Konst на трьох версіях одного вікна (v1, v2 — «забагато, наказовий тон»; v3 — «кайфовий текст», 22.12.2026) і стовпець «стало» VOICE.md.
//   речення: v1 — 16 слів, v3 — найдовше 11, схвалене «стало» — 13 · слів пояснення у вікні: v1 — 39, v3 — 23 · наказів у вікні: v1 — 7, v2 — 8, v3 — 3.
//   Сусідня практика: 8 слів у реченні — розуміють усі, 14 — 90 % (mintlify.com/content-designer/ux-writing-skill, 22.12.2026; першоджерела не бачив).
//   помилка: невдача — ≤ 12 слів разом (вирок Konst 24.12.2026: 14–15 слів у вікні сповіщень — «стіна тексту»; схвалений зразок — тост на 2 рядки, 7–9 слів).
export const LIM = { sent: 15, win: 30, cmd: 3, err: 12 };
const B = '(?<![\\p{L}’\'])', E = '(?![\\p{L}’\'])';
const CMD = new RegExp(B + '(?:натисн|вибер|обер|прогорн|перейд|введ|видал|прибер|запуст|увімкн|ввімкн|вимкн|напиш|знайд|онов|збереж|торкн|поверн|закрий|підтверд|зроб)(?:и|іть)(?:ся|сь)?' + E +
  '|' + B + '(?:постав|відкрий|додай|скопіюй|встав|перевір|зачекай|глянь|завантаж|спробуй|гортай|торкай|тисни|читай|вказуй|заповни|стеж)(?:те)?(?:ся|сь)?' + E, 'giu');
const MACH = [[/кеш\p{L}*|депло\p{L}*|білд\p{L}*|воркер\p{L}*|коміт\p{L}*|мерж\p{L}*|конфіг\p{L}*|рендер\p{L}*|дебаг\p{L}*|ініціаліз\p{L}*|синхроніз\p{L}*|валідаці\p{L}*|заглушк\p{L}*|скрипт\p{L}*|endpoint|localhost|standalone|iframe|undefined|NaN|JSON|API|PWA|HTML|KV/, 'слово машини'],
  [/здійсн\p{L}*|необхідно|даний|дана|дане|даного|успішно|наразі|функціонал\p{L}*|відповідно до|у разі|шляхом|з метою/, 'канцелярія']].map(([r, k]) => [new RegExp(B + '(?:' + r.source + ')' + E, 'iu'), k]);
// Код помилки людині: «Код: …», «Error», «HTTP 503», «помилка 400». Мовчить про код товару чи ваучера («Код 48201», «QR-код:»).
const CODE = [/(?<![\p{L}-])[Кк]од(?:\s+(?:помилки|збою|відповіді))?\s*:\s*(?:$|«…»|[45]\d\d\b|[A-Za-z]*(?:Error|Exception)\b|[a-z]{3,}\b)/u, /(?<![\p{L}«])[Кк]од(?:ом)?\s+(?:помилки|збою|відповіді)/u,
  /\b(?:[A-Z][a-z]+)*(?:Error|Exception)\b|\bHTTP\b|\berror\b/, /(?:[Пп]омилк\p{L}*|статус|[Вв]ідповідь)\s*:?\s*[45]\d\d(?!\d)/u];
const FAIL = new RegExp(B + "(?:не (?:завантажи\\p{L}+|відкрив?(?:ся|лось|лося|лася)|записал\\p{L}+|вдалося|вдалось|вийшло|надійшл\\p{L}+|надіслано|відповів|відповідає|збережено|готов\\p{L}+)|помилк\\p{L}*|збій|недоступн\\p{L}*)" + E, 'iu');
const words = t => (t.match(/\p{L}[\p{L}’'-]*/gu) || []).length, noq = t => t.replace(/«[^»]*»/g, '«…»');   // «Поділитися» — напис телефона, не наш наказ
const cut = t => t.length > 90 ? t.slice(0, 88) + '…' : t;

// blocks: [{ t, win, dlg, act, item }] — текст блоку · номер вікна · вікно це чи сторінка · дія (кнопка) · пункт списку / заголовок
export function judge(blocks) {
  const out = [], W = {};
  for (const b of blocks) { const t = b.t.replace(/\s+/g, ' ').trim(); if (!/[А-ЯІЇЄҐа-яіїєґ]{2}/.test(t)) { const m = t.match(/\b(?:[A-Z]\w*Error|Exception|HTTP \d{3}|undefined|NaN)\b/); if (m) out.push({ kind: 'код помилки', t, msg: `«${cut(m[0])}» — сира помилка англійською: людині — що сталося й що зробити` }); continue; }
    for (const [r, k] of MACH) { const m = noq(t).match(r); if (m) out.push({ kind: k, t, msg: `«${m[0]}» — скажи словом людини або прибери` }); }
    const code = CODE.map(r => noq(t).match(r) || t.replace(/\$\{[^}]*\}/g, '«…»').match(r)).find(Boolean);
    if (code) out.push({ kind: 'код помилки', t, msg: `«${cut(code[0].trim())}» — людині код нічого не каже: що сталося й що зробити; причину — у консоль` });
    if (b.act) continue;   // кнопка й має бути дією
    if (FAIL.test(noq(t)) && words(t) > LIM.err) out.push({ kind: 'помилка абзацом', t, msg: `${words(t)} слів (межа ${LIM.err}) — тостом: що сталося (2–4 слова) + що зробити (одне речення), не абзацом на екрані` });
    for (const s of t.split(/(?<=[.!?…])\s+(?=[\p{Lu}«])/u)) if (words(s) > LIM.sent) out.push({ kind: 'довге речення', t: s, msg: `${words(s)} слів (межа ${LIM.sent}) — розбий надвоє або прибери зайве` });
    const w = W[b.win] ||= { n: 0, cmd: [], ts: [], dlg: b.dlg }; if (!b.item) { w.n += words(t); w.ts.push(t); }
    for (const m of noq(t).matchAll(CMD)) w.cmd.push([m[0], t]); }
  for (const w of Object.values(W)) {
    if (w.cmd.length > LIM.cmd) out.push({ kind: 'наказовий тон', t: w.cmd.map(c => c[1]).filter((x, i, a) => a.indexOf(x) === i).join(' | '), msg: `${w.cmd.length} наказів в одному вікні (межа ${LIM.cmd}): ${w.cmd.map(c => c[0].toLowerCase()).join(' · ')} — скажи раз угорі, у кроці лиши напис із телефона` });
    if (w.dlg && w.n > LIM.win) out.push({ kind: 'стіна слів', t: w.ts.join(' | '), msg: `${w.n} слів пояснення у вікні (межа ${LIM.win}) — лиши одну думку, решту прибери або за «i»` }); }
  return out;
}

// у сторінці: видимий текст блоками (рядкові <b>, <span> — разом із реченням, у якому стоять)
export function collect(scope) {
  const out = [], wins = [], root = scope && document.querySelector(scope) || document.body, WIN = '[role=dialog],[role=alertdialog],dialog';
  const vis = e => { if (e.closest('[hidden],[aria-hidden=true],script,style,noscript,svg,[role=tooltip],[popover]:not(:popover-open)')) return false; for (let x = e; x; x = x.parentElement) { const s = getComputedStyle(x); if (s.display === 'none' || +s.opacity < .05) return false; } const r = e.getBoundingClientRect(); return getComputedStyle(e).visibility !== 'hidden' && r.width > 1 && r.height > 1; };
  const by = new Map(), tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  while (tw.nextNode()) { const n = tw.currentNode; let e = n.parentElement; if (!n.data.trim() || !vis(e)) continue;
    const act = e.closest('button,a,[role=button],label,summary,option'); if (act) e = act; else while (/^inline/.test(getComputedStyle(e).display) && e.parentElement && e !== root) e = e.parentElement;
    if (!by.has(e)) by.set(e, { t: '', act: !!act, e }); by.get(e).t += (by.get(e).t ? ' ' : '') + n.data.trim(); }
  for (const { t, act, e } of by.values()) { const d = e.closest(WIN), w = d || root; let i = wins.indexOf(w); if (i < 0) i = wins.push(w) - 1;
    out.push({ t: t.replace(/\s+([.,!?;:])/g, '$1'), act, win: i, dlg: !!d, item: !!e.closest('li,h1,h2,h3,th,td,[class*=title]') }); }
  return out;
}
// Тексти просто з коду: рядки в лапках (JS) і текст між тегами (HTML). Кожен судимо окремо — вікна тут не знаємо, тож «стіна слів» і «наказовий тон» лишаються екрану.
export function strings(src, html = false) {
  const out = [], push = (t, i, act) => { t = t.replace(/\\n/g, ' ').replace(/\\(['"`])/g, '$1').trim(); if (/[А-ЯІЇЄҐа-яіїєґ]{2}|\b[A-Z]\w*Error\b/.test(t)) out.push({ t, ln: src.slice(0, i).split('\n').length, act }); };
  const blank = m => m.replace(/[^\n]/g, ' '), tags = (t, i) => { let act = 0; for (const m of t.matchAll(/<(\/?)([\w-]*)[^>]*>|[^<>]+/g)) if (m[0][0] === '<') { if (/^(button|label|option|a|summary)$/.test(m[2])) act = Math.max(0, act + (m[1] ? -1 : 1)); } else push(m[0], i + m.index, act > 0); };
  if (html) { tags(src.replace(/<!--[\s\S]*?-->|<(script|style)\b[\s\S]*?<\/\1>/g, blank), 0); return out; }
  const code = src.replace(/\/\*[\s\S]*?\*\//g, blank).replace(/(^|[\s;{}(),])\/\/[^\n]*/g, blank);
  for (const m of code.matchAll(/'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)"|`((?:[^`\\]|\\.)*)`/g)) { const t = m[1] ?? m[2] ?? m[3], before = code.slice(Math.max(0, m.index - 60), m.index);
    if (/console\.\w+\([^)]*$|\bError\($|\bnew \w*(?:Error|Exception)\([^)]*$|[!=]==?\s*$/.test(before)) continue;   // консоль, throw і порівняння (e.name!=='AbortError') — не екран (Світло УЗ S20, 6 хибних)
    if (/<\w+[^>]*>/.test(t)) tags(t.replace(/\$\{[^}]*\}/g, '«…»'), m.index); else push(t, m.index, false); }
  return out;
}
export const judgeSource = (src, html) => strings(src, html).flatMap((b, i) => judge([{ t: b.t, act: b.act, win: i, dlg: false }]).map(f => ({ ...f, ln: b.ln })));
export const line = f => `  ⚠ ${f.at ? f.at + ' · ' : ''}${f.kind} · «${cut(f.t)}» — ${f.msg}`;

const a = process.argv.slice(2);
if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  if (a[0] === 'selftest') { let ok = 0, n = 0; const say = (c, m) => { n++; ok += !!c; console.log((c ? '✓ ' : '✗ ') + m); }, k = bl => judge(bl).map(f => f.kind);
    const w = (...t) => t.map(x => ({ t: x.replace(/^[#*] /, ''), win: 0, dlg: true, act: x[0] === '#', item: x[0] === '*' }));
    // справжні тексти: v1 — вирок Konst «забагато, наказовий тон», v3 — «кайфовий текст» (QR-Lens lens/shots/QRL-27_zima/install, коміти 6c9f32f і 2341960)
    const V1 = { kroky: w('* Постав QR Lens на екран', '* Натисни «Поділитися»', '* Кнопка зі стрілкою вгору, внизу екрана посередині.', '* Вибери «На Початковий екран»', '* Прогорни список дій трохи вниз.', '* Натисни «Додати»', '* Кнопка вгорі праворуч. Тоді відкрий QR Lens з нової іконки.', 'Кроки не схожі на твій екран? Вибери свій телефон.', '# Android'),
      ikonka: w('* Нова іконка для QR Lens', 'iPhone сам іконку не змінить, тому застосунок треба додати на екран ще раз. Це робиться в Safari, а кроки ми покажемо.', 'У новій іконці треба буде знову вибрати ім’я та ввімкнути сповіщення. Стару видали останньою, коли нова вже працює.', '# Відкрити в Safari'),
      chat: w('* Спершу відкрий у Safari', 'Зараз QR Lens відкрито всередині іншої програми, а додати його на екран можна лише із Safari.') };
    const V3 = { kroky: w('* Додаймо QR Lens на екран', 'Торкайся того, що в кільці. Меню закриє підказку, тож спершу глянь усі кроки.', '* «Поділитися»', '* Квадратик зі стрілкою внизу екрана', '* «На Початковий екран»', '* Трохи нижче в списку', '* «Додати»', '* І QR Lens уже на екрані', 'Не схоже на твій екран? Обери телефон', '# Android'),
      ikonka: w('* Нова іконка для QR Lens', 'iPhone не змінює іконку сам, тож додаймо нову поруч зі старою.', 'Далі знову обереш ім’я та ввімкнеш сповіщення. Стару іконку прибереш після цього.', '# Відкрити в Safari'),
      chat: w('* Продовжимо в Safari', 'Додати QR Lens на екран можна в Safari. Там і покажемо кроки.') };
    say(k(V1.kroky).includes('наказовий тон'), 'зуби: v1 «кроки» — наказовий тон'); say(k(V1.ikonka).includes('стіна слів'), 'зуби: v1 «нова іконка» — стіна слів'); say(k(V1.chat).includes('довге речення'), 'зуби: v1 «месенджер» — довге речення');
    for (const x of Object.keys(V3)) say(!judge(V3[x]).length, `v3 «${x}» — тиша (${judge(V3[x]).map(f => f.msg).join(' | ') || '0'})`);
    // схвалені «стало» з VOICE.md — тиша
    const st = ['Коли бонус приховано, фармацевт цих речень не побачить. Краще лишити тільки саму дію.', 'Ця фраза звернена до вас, але її прочитає фармацевт. Можна переписати як завдання або прибрати.', 'Робот почав о 23:07 і зараз шукає фото на сайті АНЦ для 9 нових позицій. Зазвичай це 5–10 хвилин — сторінка оновиться сама.', 'Робот ще не перевіряв 9 позицій. Щоб запустити звірку, відкрийте «Дані» й натисніть «Звірити все з АНЦ».', 'На сторінці АНЦ фото нема — можна додати своє', 'Ціна оновлюється щопонеділка.'];
    const loud = st.filter(t => judge([{ t, win: 0 }]).length); say(!loud.length, `схвалене «стало» VOICE.md (${st.length}) — тиша (${loud.join(' | ') || '0'})`);
    say(k(w('на сайті АНЦ фото нема (заглушка)')).includes('слово машини'), 'зуби: «заглушка» — слово машини'); say(k(w('Дані успішно збережено')).includes('канцелярія'), 'зуби: «успішно» — канцелярія');
    // пропуск Konst 24.12.2026 (Світло УЗ, вікно сповіщень): справжні рядки 0.1.93 і їхні наступники 0.1.94
    say(k(w('Не вдалося ввімкнути. Спробуйте ще раз. Код: phone AbortError.')).includes('код помилки'), 'зуби: «Код: phone AbortError» — код помилки'); say(k(w('Помилка 503. Спробуйте пізніше.')).includes('код помилки'), 'зуби: «Помилка 503» — код помилки');
    say(k(w('Перше сповіщення не надійшло. Це збій на нашому боці, телефон справний. Спробуйте трохи згодом.')).includes('помилка абзацом'), 'зуби: збій на 14 слів — помилка абзацом'); say(k(w('Не завантажилось фото, бо зв’язок із телефоном перервався під час надсилання. Спробуйте ще раз згодом.')).includes('помилка абзацом'), 'зуби: «не завантажилось» — теж невдача (аудит 24.12)');
    for (const t of ['Не вдалося ввімкнути', 'Закрийте застосунок повністю й відкрийте знову.', 'Пробне не надіслано. Спробуйте ще раз.', 'Код 48201 — у списку закупівлі', 'QR-код: наведіть камеру', 'Код з повідомлення', 'Код: 48201']) say(!judge(w(t)).length, `«${t}» — тиша`);
    const src = "const WHY={net:'Немає зв’язку. Перевірте інтернет.'}; // 'Код: x' у коментарі\nnote.textContent=fail+' Код: '+error.name;\nconsole.warn('Помилка 503');throw Error('Код: 400');\nthrow new DOMException('Cancelled','AbortError');if(e.name!=='InvalidStateError')go();", hid = judgeSource(src);
    say(hid.length === 1 && hid[0].kind === 'код помилки' && hid[0].ln === 2, `зуби --src: склеєне « Код: »+name з рядка 2; коментар, консоль, throw і порівняння — тиша (${hid.map(f => f.ln + ' ' + f.kind).join(' | ')})`);
    say(judgeSource('<p id="n">Помилка 404</p><!-- <p>Помилка 500</p> --><script>"Помилка 500"</script>', true).length === 1, 'зуби --src: HTML — лише видима розмітка');
    say(!judgeSource('<button class="a" type="button" aria-label="Світла тема для дня і для вулиці і ще чогось довгого, що тут написано дуже-дуже довго поспіль"><svg></svg><span>Світла</span></button>', true).length, '--src: атрибути тега — не текст');
    say(!judge(w('# Натисни', '# Обери', '# Додай', '# Відкрий', '# Скопіюй')).length, 'кнопки-дії — не наказовий тон'); say(!judge(w('Далі «Відкрий», «Натисни», «Додай», «Скопіюй»')).length, 'написи в лапках — не наказ'); say(!judge(w('Він встиг додати данину, апігарно')).length, 'частина іншого слова — тиша');
    say(k([{ t: 'TypeError: x is undefined' }]).includes('код помилки') && k([{ t: 'QR Lens' }, { t: 'Strepsils 24' }]).length === 0, 'сира помилка англійською без кирилиці → код помилки; назва латиницею — тиша (аудит 24.12)');
    console.log(`─── text_noise selftest: ${ok}/${n} ───`); process.exit(ok === n ? 0 : 1); }
  if (a[0] === '--src') { const js = a.includes('--json'), F = a.slice(1).filter(x => x !== '--json').flatMap(p => judgeSource(readFileSync(p, 'utf8'), /\.html?$/.test(p)).map(f => ({ ...f, at: p.split('/').pop() + ':' + f.ln, file: p })));
    if (js) { process.stdout.write(JSON.stringify(F)); process.exit(0); }
    for (const f of F) console.log(line(f)); console.log(`─── технічний шум у коді: ${F.length ? F.length + ' — пари «було → стало»: VOICE.md' : '0'} ───`); process.exit(F.length ? 1 : 0); }
  let bl = [], st = [], scope = '', tg = '';
  for (let i = 0; i < a.length; i++) if (a[i] === '--text') bl.push({ t: a[++i] || '', win: 0, dlg: true }); else if (a[i] === '--state') st.push(a[++i]); else if (a[i] === '--scope') scope = a[++i]; else tg = a[i];
  if (!bl.length && !tg) { console.log('node text_noise.mjs --text "<чернетка>" | <url|файл> [--scope <css>] [--state "<js>"]… | selftest'); process.exit(2); }
  let F = judge(bl);
  if (tg) { let P; for (const m of ['/opt/node-tools/node_modules/playwright/index.mjs', 'playwright']) { try { P = await import(m); break; } catch {} } if (!P) { console.log('✗ Playwright не знайдено'); process.exit(2); }
    const b = await P.chromium.launch(), url = /^\w+:\/\//.test(tg) ? tg : 'file://' + resolve(tg);
    F = (await Promise.all([null, ...st].map(async s => { const p = await b.newPage({ viewport: { width: 390, height: 844 } }); await p.goto(url); await p.waitForTimeout(500); if (s) await p.evaluate(s);
      let was = '', now = ''; for (let i = 0; i < 12; i++) { await p.waitForTimeout(350); now = JSON.stringify(await p.evaluate(collect, scope)); if (now === was) break; was = now; }   // вікно виїжджає — читаємо, коли текст двічі поспіль той самий
      if (now === '[]') console.log(`  ⓘ тексту не видно${s ? ' у стані ' + s.slice(0, 40) : ' на старті'} — не міряно`); return judge(JSON.parse(now)); }))).flat(); await b.close(); }
  F = F.filter((f, i) => F.findIndex(x => x.kind === f.kind && x.t === f.t) === i); for (const f of F) console.log(line(f));
  console.log(`─── технічний шум: ${F.length ? F.length + ' — пари «було → стало»: VOICE.md' : '0'} ───`); process.exit(F.length ? 1 : 0);
}
