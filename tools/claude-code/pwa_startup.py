#!/usr/bin/env python3
"""Екрани запуску iOS (apple-touch-startup-image): PNG під кожен iPhone, теги в HTML. Рецепт — кукбук A138.

живе доки: iOS не малює екран запуску з маніфесту.
  python3 pwa_startup.py build --html <index.html> --icon <icon-512.png> --out <тека> --url </startup> --light <тло> --dark <тло>
  python3 pwa_startup.py check --html <index.html> --root <корінь сайту>    # кожен тег ⟂ файл ⟂ розмір до пікселя
  python3 pwa_startup.py selftest
Тло — колір «#0a0e14», кілька через кому згори вниз «#0a0e14,#121a24» (градієнт) або PNG: зріз сторінки без вмісту.
Одна картинка на обидві теми — те саме значення в --light і --dark (навіщо — A138 п. 3).
Новий iPhone — рядок у SIZES. Іконка — квадрат без прозорості; заокруглення робить прилад."""
import argparse, contextlib, io, re, sys, tempfile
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

def picture(bg, icon, w, h, d, size=108):
    W, H, s = w * d, h * d, size * d
    at = np.linspace(0, len(bg) - 1, H)
    g = np.stack([np.interp(at, range(len(bg)), bg[:, c]) for c in range(3)], 1)
    im = Image.fromarray(np.repeat(np.rint(g).astype('uint8')[:, None], W, 1))
    m = Image.new('L', (s * 4, s * 4)); ImageDraw.Draw(m).rounded_rectangle((0, 0, s * 4 - 1, s * 4 - 1), s * 4 * .225, 255)
    im.paste(icon.resize((s, s), Image.LANCZOS), ((W - s) // 2, (H - s) // 2), m.resize((s, s), Image.LANCZOS))
    return im

def build(a):
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    icon, tags = Image.open(a.icon).convert('RGB'), []
    for theme, spec in (('light', a.light), ('dark', a.dark)):
        bg = rows(spec)
        for w, h, d in SIZES:
            name = f'{w * d}x{h * d}-{theme}.png'
            picture(bg, icon, w, h, d).save(out / name, optimize=True)
            tags.append(f'  <link rel="apple-touch-startup-image" href="{a.url.rstrip("/")}/{name}" media="(device-width: {w}px) and (device-height: {h}px) and (-webkit-device-pixel-ratio: {d}) and (orientation: portrait) and (prefers-color-scheme: {theme})">')
    page = Path(a.html); html = TAG.sub('', page.read_text())
    m = re.search(r'<link[^>]*rel="apple-touch-icon"[^>]*>[^\n]*\n', html)
    if not m: sys.exit('✗ у HTML нема <link rel="apple-touch-icon"> — спершу іконка (A75)')
    page.write_text(html[:m.end()] + '\n'.join(tags) + '\n' + html[m.end():])
    print(f'✓ {len(tags)} картинок, {sum((out / t.split("/")[-1].split(chr(34))[0]).stat().st_size for t in [x.split(" media")[0] for x in tags]) // 1024} КБ')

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
    print(f'selftest ✓ {ok} · ✗ {8 - ok}'); return ok != 8

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0]); s = p.add_subparsers(dest='cmd', required=True)
    b = s.add_parser('build'); [b.add_argument('--' + n, required=True) for n in ('html', 'icon', 'out', 'url', 'light', 'dark')]
    c = s.add_parser('check'); [c.add_argument('--' + n, required=True) for n in ('html', 'root')]; s.add_parser('selftest'); a = p.parse_args()
    if a.cmd == 'selftest': sys.exit(selftest())
    if a.cmd == 'build': build(a)
    else:
        bad = problems(Path(a.html).read_text(), a.root); print('\n'.join('✗ ' + x for x in bad) or '✓ екрани запуску: теги, файли й розміри збігаються'); sys.exit(bool(bad))
