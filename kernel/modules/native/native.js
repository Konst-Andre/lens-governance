/* native.js · пакет «рідний на дотик» · версія 0.1.1 · 31.12.2026
   живе доки: застосунки беруть цей пакет; дім — lens-governance:kernel/modules/native/, порядок і винятки — kernel/modules/native/NATIVE.md, суддя — tools/claude-code/native_check.mjs.
   Звичайний скрипт у head (не модуль, без defer): режим і тема — до першого кадру. Переноситься байт у байт.
   Налаштування — атрибути <html>: data-native-theme="<ключ localStorage>" · data-native-turn="off" · data-native-turn-title / -note / -stay · data-native-scroll="shell" (читає native.css). */
(() => {
  'use strict';
  const d = document, root = d.documentElement;
  const FIELD = 'input:not([type=checkbox],[type=radio],[type=range],[type=button],[type=submit],[type=reset]),select,textarea,[contenteditable]:not([contenteditable=false])';
  const standalone = matchMedia('(display-mode: standalone)');
  const vv = window.visualViewport;

  /* одне визначення «відкрито з іконки» для всіх заборон (A11) */
  const installed = () => standalone.matches || navigator.standalone === true;
  const scale = () => vv?.scale ?? 1;
  const editing = () => {
    let at = d.activeElement;
    while (at?.shadowRoot?.activeElement) at = at.shadowRoot.activeElement;   // поле всередині відкритого Shadow DOM
    return !!at?.matches?.(FIELD);
  };

  /* перемикання атрибута без переходів: увімкнути, два кадри, зняти (A27) */
  let booted = false, thaw = 0;
  const freeze = () => {
    root.setAttribute('data-native-boot', '');
    cancelAnimationFrame(thaw);
    if (booted) thaw = requestAnimationFrame(() => { thaw = requestAnimationFrame(() => root.removeAttribute('data-native-boot')); });
  };
  freeze();

  /* тема до першого кадру (A5), інше вікно (A28) — лише коли продукт назвав ключ */
  const key = root.dataset.nativeTheme;
  if (key) {
    const dark = matchMedia('(prefers-color-scheme: dark)');
    const paint = () => {
      let choice;
      try { choice = localStorage.getItem(key); } catch {}
      const theme = choice === 'light' || choice === 'dark' ? choice : dark.matches ? 'dark' : 'light';
      if (root.dataset.theme !== theme) root.dataset.theme = theme;
    };
    paint();
    dark.addEventListener('change', paint);
    addEventListener('storage', event => { if (event.key === key || event.key === null) paint(); });
  }
  new MutationObserver(freeze).observe(root, { attributes: true, attributeFilter: ['data-theme'] });

  /* «Поверніть телефон» (A23): порада з виходом, не замок. Лише iPhone — Android тримає маніфест */
  let turn = null, dismissed = false;
  const applePhone = () => /iPhone|iPod/i.test(navigator.userAgent) ||
    (navigator.standalone === true && Math.min(screen.width, screen.height) <= 520);
  const landscape = () => {
    if (!(navigator.maxTouchPoints > 0 || 'ontouchstart' in window)) return false;
    const w = innerWidth, h = innerHeight;
    const turned = screen.orientation?.type?.startsWith('landscape') || Math.abs(window.orientation) === 90;
    /* ≥ 520: вертикальний телефон із клавіатурою вужчий, хоч і «landscape» (A23) */
    return w >= 520 && h > 0 && ((h <= 540 && w > h + 60) || (turned && h <= 620 && w > h + 90));
  };
  const dismiss = () => { dismissed = true; turn.close(); };
  const build = () => {
    const el = d.createElement('dialog');
    el.id = 'native-turn';
    const add = (tag, text) => { const node = el.appendChild(d.createElement(tag)); node.textContent = text; return node; };
    const title = add('h2', root.dataset.nativeTurnTitle || 'Поверніть телефон');
    title.id = 'native-turn-title'; title.tabIndex = -1; title.autofocus = true;
    add('p', root.dataset.nativeTurnNote || 'Вертикально зручніше.');
    const stay = add('button', root.dataset.nativeTurnStay || 'Лишити так');
    stay.type = 'button';
    stay.addEventListener('click', dismiss);
    el.setAttribute('aria-labelledby', title.id);
    el.addEventListener('cancel', event => { event.preventDefault(); dismiss(); });
    el.addEventListener('click', event => {
      const box = el.getBoundingClientRect();
      if (event.target === el && (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom)) dismiss();
    });
    d.body.appendChild(el);
    return el;
  };
  const syncTurn = () => {
    if (innerWidth > 0 && innerWidth < 500) dismissed = false;   // телефон знову сторч
    if (!d.body || root.dataset.nativeTurn === 'off') return;
    const show = installed() && applePhone() && !dismissed && !d.hidden && landscape() && !editing() &&
      !d.querySelector('dialog[open]:not(#native-turn),[data-native-busy],[aria-haspopup][aria-expanded=true]');
    if (show) { turn ??= build(); if (!turn.open) try { turn.showModal(); } catch {} }
    else if (turn?.open) turn.close();   // своє закриття — не відмова
  };

  let height = '';
  const sync = () => {
    const app = installed();
    if (root.dataset.native !== (app ? 'app' : 'web')) root.dataset.native = app ? 'app' : 'web';
    /* замок зуму: знятий, поки фокус у полі (A24) чи масштаб уже змінено — щоб було як повернутись */
    root.toggleAttribute('data-native-lock', app && !editing() && scale() <= 1.02);
    /* видима висота з клавіатурою (A12); множимо на масштаб, щоб зум її не міняв */
    const now = Math.round(vv ? vv.height * vv.scale : innerHeight) + 'px';
    if (now !== height) root.style.setProperty('--native-vh', height = now);
    syncTurn();
  };
  /* поле, де важать точні літери: iPhone не перекручує й не починає з великої (A24) */
  const exact = field => {
    if (!field.matches?.('[data-exact]')) return;
    field.setAttribute('autocorrect', 'off');
    field.setAttribute('autocapitalize', 'off');
  };
  let queued = 0;
  const later = () => { queued ||= requestAnimationFrame(() => { queued = 0; sync(); }); };
  sync();

  addEventListener('resize', later, { passive: true });
  addEventListener('orientationchange', () => { later(); setTimeout(later, 180); });   // iOS на першій події ще віддає старий розмір
  addEventListener('pageshow', sync);
  vv?.addEventListener('resize', later, { passive: true });
  standalone.addEventListener?.('change', sync);
  d.addEventListener('visibilitychange', later);
  d.addEventListener('focusin', event => {
    exact(event.target);
    sync();
  });
  d.addEventListener('focusout', later);

  /* зум двома пальцями на iPhone (A25) — лише поки замок */
  for (const name of ['gesturestart', 'gesturechange', 'gestureend']) {
    d.addEventListener(name, event => {
      if (event.cancelable && root.hasAttribute('data-native-lock')) event.preventDefault();
    }, { capture: true, passive: false });
  }
  /* без слухача touchstart :active на iPhone не діє (bugs.webkit.org 281755; 27.12.2026 виправлення не знайдено) */
  d.addEventListener('touchstart', () => {}, { passive: true });
  /* меню довгого дотику на Android: CSS -webkit-touch-callout його не знімає */
  d.addEventListener('contextmenu', event => {
    const at = event.target;
    if (installed() && at.closest && !at.closest(FIELD + ',[data-copy],a[href]')) event.preventDefault();
  });

  /* клік-привид (A129): під пальцем за час дотику з'явився інший шар — його клік не рахуємо */
  const related = (a, b) => !!a && !!b && (a.contains(b) || b.contains(a));
  const TAP = 'button,a[href],summary,label,select,input,textarea,[role=button],[data-press]';
  let down = null, ghost = null;
  addEventListener('pointerdown', event => {
    ghost = null;   // новий дотик завжди справжній
    const at = d.elementFromPoint(event.clientX, event.clientY);
    /* кнопка, що на дотик перемалювала свій вміст, — та сама кнопка: тримаємо її, а не вузол під пальцем */
    down = { at: at?.closest(TAP) ?? at, x: event.clientX, y: event.clientY };
  }, true);
  addEventListener('pointerup', event => {   // не capture: спершу обробники продукту
    if (!down?.at || Math.hypot(event.clientX - down.x, event.clientY - down.y) > 10) return;
    if (!related(down.at, d.elementFromPoint(event.clientX, event.clientY))) ghost = { at: down.at, till: event.timeStamp + 700 };
  });
  addEventListener('click', event => {
    if (!ghost || !event.isTrusted || event.detail === 0) return;   // клавіатура (detail 0) — не цей дотик
    const { at, till } = ghost;
    ghost = null;   // перший клік після дотику — його клік; наступні не чіпаємо
    if (event.timeStamp > till || related(at, event.target)) return;
    event.preventDefault();
    event.stopImmediatePropagation();
  }, true);

  d.addEventListener('DOMContentLoaded', () => {
    d.querySelectorAll('[data-exact]').forEach(exact);
    /* childList — чужий діалог могли прибрати remove(), без зміни атрибутів */
    new MutationObserver(later).observe(d.body, { childList: true, attributes: true, subtree: true, attributeFilter: ['open', 'aria-expanded', 'data-native-busy'] });
    sync();
    booted = true;
    freeze();
  });
})();
