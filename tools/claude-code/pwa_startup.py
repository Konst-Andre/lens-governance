#!/usr/bin/env python3
"""Екрани запуску iOS (apple-touch-startup-image): PNG під кожен iPhone, теги в HTML. Рецепт — кукбук A138.

живе доки: iOS не малює екран запуску з маніфесту.
  python3 pwa_startup.py build --html <index.html> --icon <icon-512.png> --out <тека> --url </startup> --light <тло> --dark <тло>
  python3 pwa_startup.py check --html <index.html> --root <корінь сайту>    # кожен тег ⟂ файл ⟂ розмір до пікселя
  python3 pwa_startup.py selftest
Тло — колір «#0a0e14», кілька через кому згори вниз «#0a0e14,#121a24» (градієнт) або PNG: зріз сторінки без вмісту.
Одна картинка на обидві теми — те саме значення в --light і --dark (навіщо — A138 п. 3): файлів 12, не 24, обидва теги ведуть на той самий.
Сцена (A140): --scene <png> — по висоті екрана, зайве з боків зрізано, іконка поверх; --front <png>,<ширина>,<висота>,<x>,<y> — шар поверх іконки (замет), CSS px, лівий верхній кут від центра екрана.
--plain замість --icon — лише тло, без іконки й сцени: сторінка має свою завісу, а картинка iOS застигає на іконці назавжди; суцільний колір не застаріє (A140 крок 0; QR Lens QRL-31 К6-7, 25.12.2026).
--ver <мітка> — «?v=…» в адресах: нова картинка — нова адреса. Без Chromium: бот складає сам (QR Lens QRL-31 К6-1, 25.12.2026).
Новий iPhone — рядок у SIZES. Іконка — квадрат без прозорості; заокруглення робить прилад."""
import argparse, contextlib, io, os, re, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

# ширина, висота в CSS px, щільність — портрет
SIZES = [(375, 667, 2), (414, 736, 3), (375, 812, 3), (414, 896, 2), (414, 896, 3), (390, 844, 3), (428, 926, 3), (393, 852, 3), (430, 932, 3), (402, 874, 3), (420, 912, 3), (440, 956, 3)]
TAG = re.compile(r'[ \t]*<link rel="apple-touch-startup-image"[^>]*>\n?')

def rows(spec):
    """Тло → стовпчик кольорів згори вниз."""
    if spec.startswith('#'):
        c = [[int(h.strip()[i:i + 2], 16) for i in (1, 3, 5)] for h in spec.split(',')]
        return np.array(c * 2 if len(c) == 1 else c, float)
    r = np.asarray(Image.open(spec).convert('RGB')).astype(float).mean(1)
    k = np.hanning(121); k /= k.sum()
    return np.stack([np.convolve(np.pad(r[:, c], 60, 'edge'), k, 'valid') for c in range(3)], 1)

def picture(bg, icon, w, h, d, size=108, scene=None, front=None):
    W, H, s = w * d, h * d, size * d
    at = np.linspace(0, len(bg) - 1, H)
    g = np.stack([np.interp(at, range(len(bg)), bg[:, c]) for c in range(3)], 1)
    im = Image.fromarray(np.repeat(np.rint(g).astype('uint8')[:, None], W, 1))
    if scene:
        sc = scene.resize((round(scene.width * H / scene.height), H), Image.LANCZOS); im.paste(sc, ((W - sc.width) // 2, 0), sc)
    if not icon: return im   # --plain
    m = Image.new('L', (s * 4, s * 4)); ImageDraw.Draw(m).rounded_rectangle((0, 0, s * 4 - 1, s * 4 - 1), s * 4 * .225, 255)
    im.paste(icon.resize((s, s), Image.LANCZOS), ((W - s + 1) // 2, (H - s + 1) // 2), m.resize((s, s), Image.LANCZOS))
    if front:
        f, fw, fh, fx, fy = front; f = f.resize((round(fw * d), round(fh * d)), Image.LANCZOS); im.paste(f, (round(W / 2 + fx * d), round(H / 2 + fy * d)), f)
    return im

def draw(j): picture(*j[:5], scene=j[5], front=j[6]).save(j[7], optimize=True)

def build(a):
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    icon, tags, made, jobs = None if getattr(a, 'plain', False) else Image.open(a.icon).convert('RGB'), [], set(), []
    scene, front = getattr(a, 'scene', None), getattr(a, 'front', None); ver = f'?v={a.ver}' if getattr(a, 'ver', None) else ''; one = a.light == a.dark
    scene = Image.open(scene).convert('RGBA') if scene else None
    if front:
        f, *q = front.rsplit(',', 4); front = (Image.open(f).convert('RGBA'), *map(float, q))
    for theme, spec in (('light', a.light), ('dark', a.dark)):
        bg = rows(spec)
        for w, h, d in SIZES:
            name = f'{w * d}x{h * d}' + ('' if one else f'-{theme}') + '.png'
            if name not in made: jobs.append((bg, icon, w, h, d, scene, front, out / name)); made.add(name)
            tags.append(f'  <link rel="apple-touch-startup-image" href="{a.url.rstrip("/")}/{name}{ver}" media="(device-width: {w}px) and (device-height: {h}px) and (-webkit-device-pixel-ratio: {d}) and (orientation: portrait) and (prefers-color-scheme: {theme})">')
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as pool: list(pool.map(draw, jobs))
    page = Path(a.html); html = TAG.sub('', page.read_text())
    m = re.search(r'<link[^>]*rel="apple-touch-icon"[^>]*>[^\n]*\n', html)
    if not m: sys.exit('✗ у HTML нема <link rel="apple-touch-icon"> — спершу іконка (A75)')
    page.write_text(html[:m.end()] + '\n'.join(tags) + '\n' + html[m.end():])
    old = sorted(f.name for f in out.glob('*.png') if f.name not in made)
    print(f'✓ картинок {len(made)}, тегів {len(tags)}, {sum((out / n).stat().st_size for n in made) // 1024} КБ' + (f' · зайві файли попередньої збірки: {len(old)} ({old[0]} …) — прибери' if old else ''))

def problems(html, root):
    bad, seen = [], set()
    for t in TAG.findall(html):
        href = re.search(r'href="([^"?]+)', t)[1]; q = [int(re.search(p + r': (\d+)', t)[1]) for p in ('device-width', 'device-height', 'pixel-ratio')]
        if 'orientation: portrait' not in t: bad.append(f'{href}: тег не для портрета — портретний запуск лишиться без картинки'); continue
        theme = re.search(r'prefers-color-scheme: (\w+)', t); seen.add((*q, theme and theme[1])); f = Path(root) / href.lstrip('/')
        if not f.is_file(): bad.append(f'нема файла {href}'); continue
        size = Image.open(f).size
        if size != (q[0] * q[2], q[1] * q[2]): bad.append(f'{href}: {size[0]}×{size[1]} замість {q[0] * q[2]}×{q[1] * q[2]} — iOS не візьме')
    bad += [f'нема тега {w}×{h}@{d} {t}' for w, h, d in SIZES for t in ('light', 'dark') if (w, h, d, t) not in seen]
    if not re.search(r'name="(apple-)?mobile-web-app-capable"', html) and 'rel="manifest"' not in html: bad.append('нема ні маніфесту, ні apple-mobile-web-app-capable — застосунок відкриється вкладкою')
    return bad

def selftest():
    ok = 0
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); Image.new('RGB', (512, 512), '#9c3').save(t / 'i.png')
        (t / 'x.html').write_text('<link rel="manifest" href="m">\n<link rel="apple-touch-icon" href="i.png">\n<title>x</title>\n')
        a = argparse.Namespace(html=t / 'x.html', icon=t / 'i.png', out=t / 's', url='/s', light='#ffffff', dark='#0a0e14,#223040')
        with contextlib.redirect_stdout(io.StringIO()): build(a); build(a)
        h = (t / 'x.html').read_text()
        def want(name, cond):
            nonlocal ok; print('✓' if cond else '✗', name); ok += cond
        want('повторний запуск не множить теги', len(TAG.findall(h)) == 24)
        want('справне — без зауважень', problems(h, t) == [])
        im = Image.open(t / 's/1125x2436-dark.png'); want('розмір і градієнт', im.size == (1125, 2436) and im.getpixel((0, 0)) == (10, 14, 20) and im.getpixel((0, 2435)) == (34, 48, 64))
        want('іконка посередині', im.getpixel((562, 1218)) == (153, 204, 51))
        Image.new('RGB', (10, 10)).save(t / 's/1125x2436-dark.png'); want('чужий розмір ловить', any('замість' in x for x in problems(h, t)))
        (t / 's/750x1334-light.png').unlink(); want('зниклий файл ловить', any('нема файла' in x for x in problems(h, t)))
        want('бракує теми — ловить', any('dark' in x for x in problems(re.sub(r'.*scheme: dark.*\n', '', h), t)))
        want('альбомна орієнтація замість портретної — ловить (аудит 24.12)', any('не для портрета' in x for x in problems(h.replace('orientation: portrait', 'orientation: landscape', 1), t)))
        # сцена й замет (A140): сцена під іконкою, замет — над нею; одне тло — 12 файлів на 24 теги, адреси з ?v=
        Image.new('RGBA', (100, 100), '#204060').save(t / 'sc.png'); Image.new('RGBA', (30, 20), '#ffffff').save(t / 'fr.png')
        a.light = a.dark; a.out = t / 's2'; a.url = '/s2'; a.scene = str(t / 'sc.png'); a.front = f"{t / 'fr.png'},300,200,-150,20"; a.ver = 'z1'
        with contextlib.redirect_stdout(io.StringIO()): build(a)
        h = (t / 'x.html').read_text(); im = Image.open(t / 's2/1125x2436.png')
        want('одна картинка на теми: 12 файлів, 24 теги, ?v=', len(list((t / 's2').glob('*.png'))) == 12 and len(TAG.findall(h)) == 24 and h.count('?v=z1') == 24 and problems(h, t) == [])
        want('сцена під іконкою, замет — над нею', im.getpixel((562, 900)) == (32, 64, 96) and im.getpixel((562, 1218)) == (153, 204, 51) and im.getpixel((562, 1300)) == (255, 255, 255))
        a.light = a.dark = '#000000'; a.out = t / 's3'; a.url = '/s3'; a.scene = a.front = a.icon = None; a.plain = True
        with contextlib.redirect_stdout(io.StringIO()): build(a)
        im = Image.open(t / 's3/1125x2436.png'); want('--plain: суцільний колір, іконки нема, ≤ 40 КБ', im.getextrema() == ((0, 0),) * 3 and (t / 's3/1125x2436.png').stat().st_size <= 40960 and problems((t / 'x.html').read_text(), t) == [])
    print(f'selftest ✓ {ok} · ✗ {11 - ok}'); return ok != 11

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0]); s = p.add_subparsers(dest='cmd', required=True)
    b = s.add_parser('build'); [b.add_argument('--' + n, required=True) for n in ('html', 'out', 'url', 'light', 'dark')]; q = b.add_mutually_exclusive_group(required=True); q.add_argument('--icon'); q.add_argument('--plain', action='store_true')
    [b.add_argument('--' + n) for n in ('scene', 'front', 'ver')]
    c = s.add_parser('check'); [c.add_argument('--' + n, required=True) for n in ('html', 'root')]; s.add_parser('selftest'); a = p.parse_args()
    if a.cmd == 'selftest': sys.exit(selftest())
    if a.cmd == 'build': build(a)
    else:
        bad = problems(Path(a.html).read_text(), a.root); print('\n'.join('✗ ' + x for x in bad) or '✓ екрани запуску: теги, файли й розміри збігаються'); sys.exit(bool(bad))
