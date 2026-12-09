#!/usr/bin/env python3
# refsite.py · «сайт очима користувача»: посилання Konst на чужий ефект чи компонент → джерело першим · техніки · шейдери · час кадру · кліп.
# живе доки: Konst приносить посилання на чужі напрацювання (ефекти, компоненти, демо) для розбору — слово Konst EquipLens S67, 09.12.2026:
#   «їх далі буде багато … помічник, який сам відкриє, дослідить, збере матеріали — і ми готові працювати».
# Навіщо: S67 розбір liquidglass.onemorethink.dev руками — ≈ 15 викликів, і код шийки лишився недочитаним, бо шукав у мініфікованих бандлах,
#   а сайт віддавав читабельні сирці через реєстр shadcn (/r/<slug>.json). Звідси порядок: ДЖЕРЕЛО ПЕРШИМ, бандл — лише коли сирців нема.
# Світ (09.12.2026): реєстр shadcn — кожен компонент на /r/[NAME].json, поле files[].content — текст файла (ui.shadcn.com/docs/registry);
#   час кадру — журнал rAF у самій сторінці як істина, відео окремо: запис Playwright (VP8 ~1 Мбіт/с) губить і мнe кадри
#   (dev.to/mutsuntsai «Replacing Playwright's hardcoded VP8 encoder»); не беремо puppeteer-capture (лише Chromium, нова залежність).
# Що робить (на кожен рушій × тему):
#   1. ДЖЕРЕЛО: /r/<slug>.json (реєстр shadcn) · посилання /r/*.json на сторінці · source map бандлів (sourcesContent) → <out>/src/;
#      GitHub-репо на сторінці (чи сама адреса) — чужий GitHub сесія не читає (обсяг доступу — лише репо сесії), а реєстр npm відкритий:
#      пакет того ж репо (команда «npm i …» на сторінці або repository пакета → той самий owner/repo) → тарбол → <out>/src/npm/; збіг лише
#      назви — рядок без завантаження (аудит CLAUDE.md ядра 09.12.2026 + 💡 Konst «так з підсиленням»). Сирців нема → «лише мініфіковане».
#   2. ТЕХНІКИ: гачки до завантаження — getContext (2d · webgl · webgl2), shaderSource (справжні шейдери → <out>/shaders/), Element.animate,
#      startViewTransition; після — backdrop-filter, примітиви SVG-фільтрів, CSS-анімації (getAnimations), canvas.
#   3. ЧАС КАДРУ: журнал rAF у сторінці; на кожен крок — медіана · p95 · > 25 мс · max. БЕЗ ВІДЕОКАРТИ (SwiftShader / програмний WebKit):
#      число каже «важко чи ні», не «скільки кадрів на телефоні» — вирок лише пристрою (запис XS → device_frames.py).
#   4. КЛІП: сценарій іде в clip.py (MP4 + смуга кадрів, Chromium) — очі агента (Read смуги) і файл для Konst (SendUserFile).
#   5. <out>/REPORT.md — усе зведене + чек-лист запису FX-N у kernel/Lens_fx_candidates.md (механіка двічі · вартість кадру · де · АНТИ).
# Запуск:  python3 refsite.py <сценарій.json> <тека>      ·  python3 refsite.py <url> <тека>  (без кроків: лише джерело, техніки, кадр спокою)
#          python3 refsite.py selftest [--inject]           (зуби: локальна сторінка-фікстура; --inject вимикає журнал rAF → мусить ЗЛОВИТИ)
# Сценарій: формат clip.py ({"url", "name", "device" | "viewport", "steps": [...]}; клік текстом — "text=Choose a speed") +
#   "engines": ["chromium", "webkit"] (типово обидва) · "themes": ["dark", "light"] (типово обидва) · "video": false — без кліпу.
# pause-ok: паузи тут — вікна заміру часу кадру (журнал rAF рахує справжній час кроку) і крок тягнення 16 мс; подією їх не замінити (PW-2).
# Потребує: Python Playwright з Chromium і WebKit (у хмарному контейнері — /opt/pw-browsers), ffmpeg для кліпу.
import sys, os, io, tarfile, json, re, pathlib, statistics, urllib.request, urllib.parse, threading, http.server, functools, tempfile, subprocess

HERE = pathlib.Path(__file__).resolve().parent
GL_ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
HOOKS = r"""(() => { const R = window.__rs = { ctx: {}, shaders: [], anim: 0, vt: 0, ft: [], marks: [] };
 const g = HTMLCanvasElement.prototype.getContext;
 HTMLCanvasElement.prototype.getContext = function (t, ...a) { const c = g.call(this, t, ...a); if (c && !this.__rsT) { this.__rsT = t; R.ctx[t] = (R.ctx[t] || 0) + 1; } return c; };
 for (const C of [window.WebGLRenderingContext, window.WebGL2RenderingContext]) if (C) { const s = C.prototype.shaderSource;
   C.prototype.shaderSource = function (sh, src) { if (R.shaders.length < 60 && !R.shaders.includes(src)) R.shaders.push(src); return s.call(this, sh, src); }; }
 const an = Element.prototype.animate; Element.prototype.animate = function (...a) { R.anim++; return an.apply(this, a); };
 if (document.startViewTransition) { const v = document.startViewTransition.bind(document); document.startViewTransition = (...a) => { R.vt++; return v(...a); }; }
 if (!window.__rsNoFrames) { const f = t => { R.ft.push(t); requestAnimationFrame(f); }; requestAnimationFrame(f); }
})();"""
CENSUS = r"""() => { const all = [...document.querySelectorAll('*')]; const R = window.__rs || {};
 return { title: document.title, ctx: R.ctx || {}, shaders: (R.shaders || []).length, waapi: R.anim || 0, viewTransitions: R.vt || 0,
  canvases: document.querySelectorAll('canvas').length, backdrop: all.filter(e => getComputedStyle(e).backdropFilter !== 'none' && getComputedStyle(e).backdropFilter).length,
  svgFilter: [...new Set([...document.querySelectorAll('filter *')].map(e => e.tagName))], cssAnimations: document.getAnimations().length,
  npm: [...new Set(((document.body && document.body.innerText) || '').match(/\b(?:npm\s+(?:i|install)|pnpm\s+(?:i|add|install)|yarn\s+add|bun\s+(?:add|i))\s+(?:-[-\w]+\s+)*@?[\w.-]+(?:\/[\w.-]+)?/g) || [])].map(s => s.split(/\s+/).pop()).slice(0, 4),
  github: [...new Set([...document.querySelectorAll('a[href*="github.com"]')].map(a => a.href.split('?')[0]))].slice(0, 6),
  registry: [...new Set([...document.querySelectorAll('a[href*="/r/"], code, pre')].map(e => (e.href || e.textContent || '').match(/https?:[^\s"']*\/r\/[\w.-]+\.json/)).filter(Boolean).map(m => m[0]))].slice(0, 6),
  text: ((document.querySelector('main') || document.body).innerText || '').replace(/\n{2,}/g, '\n').slice(0, 2500) }; }"""
SHADER_RE = re.compile(r"(#version 300 es[\s\S]{40,20000}?|precision (?:highp|mediump) float;[\s\S]{40,20000}?)(?:`|\"\s*[,;)])")

def fetch(url, limit=8_000_000):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'refsite/1'}), timeout=20) as r:
            return r.read(limit).decode('utf-8', 'replace') if r.status == 200 else None
    except Exception:
        return None

def fetch_bytes(url, limit=25_000_000):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'refsite/1'}), timeout=30) as r:
            return r.read(limit) if r.status == 200 else None
    except Exception:
        return None

CODE_EXT = ('.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx', '.css', '.glsl', '.frag', '.vert', '.wgsl', '.vue', '.svelte', '.map')
def gh_of(s):
    m = re.search(r'github\.com[/:]([\w.-]+)/([\w.-]+?)(?:\.git)?(?:[#/?]|$)', s or '')
    return (m.group(1).lower(), m.group(2).lower()) if m else None

def npm_sources(url, census, src):
    """Чужий GitHub — через пакет npm того ж репо. Качаємо лише доведений зв'язок (команда встановлення на сторінці або
    repository пакета → той самий owner/repo); збіг назви — рядок «звір руками». Реєстр — REFSITE_NPM (selftest — фікстура)."""
    reg = os.environ.get('REFSITE_NPM', 'https://registry.npmjs.org').rstrip('/')
    repos = [r for r in dict.fromkeys(gh_of(u) for u in [url] + census.get('github', [])) if r]
    cand = {n: 'команда встановлення на сторінці' for n in census.get('npm', [])}
    for o, r in repos:
        for n in (r, f'@{o}/{r}'): cand.setdefault(n, '')
    got, lines, done = 0, [], set()
    for name, why in list(cand.items())[:12]:
        body = fetch(f'{reg}/{urllib.parse.quote(name, safe="@")}/latest')
        try: meta = json.loads(body) if body else None
        except ValueError: meta = None
        if not isinstance(meta, dict) or not meta.get('dist'): continue
        rp = meta.get('repository'); rp = gh_of(rp.get('url') if isinstance(rp, dict) else rp)
        if not why and rp in repos: why = f'repository пакета → {rp[0]}/{rp[1]}'
        if not why:
            lines.append(f'- npm `{name}` {meta.get("version")}: лише збіг назви (repository → {"/".join(rp) if rp else "—"}) — не качав, звір руками'); continue
        tb = fetch_bytes(meta['dist'].get('tarball', ''))
        if not tb: lines.append(f'- npm `{name}` {meta.get("version")} ({why}): тарбол не завантажився'); continue
        dst = src / 'npm' / re.sub(r'[^\w.-]+', '_', name); n = 0
        try:
            with tarfile.open(fileobj=io.BytesIO(tb), mode='r:gz') as t:
                for m in t.getmembers():
                    parts = pathlib.PurePosixPath(m.name).parts
                    if not m.isfile() or m.name.startswith('/') or '..' in parts or m.size > 2_000_000: continue
                    p = dst.joinpath(*parts)
                    if not p.resolve().is_relative_to(dst.resolve()): continue
                    p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(t.extractfile(m).read()); n += m.name.endswith(CODE_EXT)
        except (tarfile.TarError, OSError, EOFError) as e:
            lines.append(f'- npm `{name}`: тарбол битий ({type(e).__name__})'); continue
        got += n; done.add(rp)
        lines.append(f'- npm `{name}` {meta.get("version")} ({why}): файлів коду {n} → `src/npm/{dst.name}/` (опублікований пакет — часто зібраний `dist`; шукай `src/` і `*.map`)')
    left = [f'{o}/{r}' for o, r in repos if (o, r) not in done]
    if left:
        lines.append('- GitHub без пакета npm з доведеним зв\'язком (сам GitHub — поза доступом сесії): ' + ' · '.join(left)
                     + ' → ручний «Метод розбору» (`kernel/Lens_fx_candidates.md`)')
    return got, lines

def sources(url, census, bundles, out):
    """Сирці першими: реєстр shadcn → source map. Повертає рядки звіту."""
    src = out / 'src'; got, lines = 0, []
    u = urllib.parse.urlparse(url); slug = [p for p in u.path.split('/') if p][-1:] or ['index']
    cand = [f'{u.scheme}://{u.netloc}/r/{slug[0]}.json'] + census.get('registry', [])
    for r in dict.fromkeys(cand):
        body = fetch(r)
        try: item = json.loads(body) if body else None
        except ValueError: item = None
        if not item or not item.get('files'): continue
        for f in item['files']:
            if f.get('content'):
                p = src / 'registry' / pathlib.Path(f.get('path', 'file')).name; p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(f['content'], encoding='utf-8'); got += 1
        lines.append(f'- реєстр shadcn {r}: файлів {len(item["files"])}, залежності {item.get("dependencies") or "—"}')
    for b_url, body in bundles.items():
        m = re.search(r'sourceMappingURL=([^\s*]+)', body[-400:])
        if not m: continue
        mp = fetch(urllib.parse.urljoin(b_url, m.group(1)))
        try: smap = json.loads(mp) if mp else None
        except ValueError: smap = None
        if not smap or not smap.get('sourcesContent'): continue
        for name, text in zip(smap.get('sources', []), smap['sourcesContent']):
            if text and 'node_modules' not in name:
                p = src / 'sourcemap' / re.sub(r'[^\w.-]+', '_', name)[-120:]; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding='utf-8'); got += 1
        lines.append(f'- source map {m.group(1)}: сирців {sum(1 for t in smap["sourcesContent"] if t)}')
    g, l = npm_sources(url, census, src); got += g; lines += l
    if not got: lines.append('- **сирців нема — лише мініфіковане**: висновки з бандла позначати «з мініфікованого», механізм міг лишитись недочитаним')
    return got, lines

def stats(ft, a, b):
    t = [x for x in ft if a <= x <= b]; d = [y - x for x, y in zip(t, t[1:])]
    if len(d) < 2: return None
    d.sort(); return {'n': len(d), 'med': round(statistics.median(d), 1), 'p95': round(d[int(len(d) * 0.95) - 1], 1), 'over25': sum(x > 25 for x in d), 'max': round(d[-1])}

def run_step(page, s):
    if 'click' in s: page.locator(s['click']).first.click(timeout=15000)
    if 'hover' in s: page.locator(s['hover']).first.hover(timeout=15000)
    if 'move' in s: page.mouse.move(*s['move'])
    if 'fill' in s: page.locator(s['fill'][0]).first.fill(s['fill'][1])
    if 'press' in s: page.keyboard.press(s['press'])
    if 'eval' in s: page.evaluate(s['eval'])
    if 'drag' in s:
        def pt(v):
            if isinstance(v, list): return v
            bb = page.locator(v).first.bounding_box(); return [bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2]
        a, b = pt(s['drag'][0]), pt(s['drag'][1]); ms = s['drag'][2] if len(s['drag']) > 2 else 320; n = max(int(ms / 16), 2)
        page.mouse.move(*a); page.mouse.down()
        for i in range(1, n + 1): page.mouse.move(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); page.wait_for_timeout(16)
        page.mouse.up()
    page.wait_for_timeout(s.get('wait', 900))

def analyse(sc, out, inject=False):
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True, exist_ok=True); rows, census0, bundles, shaders = [], None, {}, []
    with sync_playwright() as p:
        for eng in sc.get('engines', ['chromium', 'webkit']):
            bt = getattr(p, eng); br = bt.launch(args=GL_ARGS) if eng == 'chromium' else bt.launch()
            for theme in sc.get('themes', ['dark', 'light']):
                kw = dict(p.devices[sc['device']]) if sc.get('device') else {'viewport': dict(zip(('width', 'height'), sc.get('viewport', [393, 852]))), 'is_mobile': eng == 'chromium', 'has_touch': True}
                if eng != 'chromium': kw.pop('is_mobile', None)
                ctx = br.new_context(color_scheme=theme, **kw)
                if inject: ctx.add_init_script('window.__rsNoFrames = 1')
                ctx.add_init_script(HOOKS); page = ctx.new_page()
                def on_resp(r):
                    if len(bundles) < 80 and r.request.resource_type == 'script' and r.url not in bundles:
                        try: bundles[r.url] = r.text()
                        except Exception: pass
                page.on('response', on_resp)
                page.goto(sc['url'], wait_until='networkidle', timeout=60000); page.wait_for_timeout(sc.get('settle', 1200))
                t0 = page.evaluate('performance.now()'); page.wait_for_timeout(600); t1 = page.evaluate('performance.now()')
                marks = [('спокій', t0, t1)]
                for i, s in enumerate(sc.get('steps', [])):
                    a = page.evaluate('performance.now()')
                    try: run_step(page, s); err = ''
                    except Exception as e: err = f' ✗ крок не виконався: {str(e).splitlines()[0][:120]}'
                    marks.append((s.get('label', f'крок {i + 1}') + err, a, page.evaluate('performance.now()')))
                R = page.evaluate('window.__rs || {}'); c = page.evaluate(CENSUS)
                if census0 is None: census0 = c
                for sh in R.get('shaders', []):
                    if sh not in shaders: shaders.append(sh)
                for name, a, b in marks: rows.append((eng, theme, name, stats(R.get('ft', []), a, b)))
                ctx.close()
            br.close()
    for b in bundles.values():
        for m in SHADER_RE.finditer(b):
            if m.group(1) not in shaders and len(shaders) < 60: shaders.append(m.group(1))
    if shaders:
        (out / 'shaders').mkdir(exist_ok=True)
        for i, sh in enumerate(shaders): (out / 'shaders' / f'{i:02d}_{"frag" if "out vec4" in sh or "gl_FragColor" in sh else "vert"}.glsl').write_text(sh, encoding='utf-8')
    return census0 or {}, rows, bundles, shaders

def main(sc, out, inject=False):
    out = pathlib.Path(out); census, rows, bundles, shaders = analyse(sc, out, inject)
    got, src_lines = sources(sc['url'], census, bundles, out)
    clip_line = '— (вимкнено)'
    if sc.get('video', True) and sc.get('steps'):
        cs = {k: v for k, v in sc.items() if k not in ('engines', 'themes', 'video')}; cs.setdefault('name', 'refsite'); cs.setdefault('device', 'iPhone 15')
        (out / 'clip.json').write_text(json.dumps(cs, ensure_ascii=False), encoding='utf-8')
        r = subprocess.run([sys.executable, str(HERE / 'clip.py'), str(out / 'clip.json'), str(out)], capture_output=True, text=True, timeout=600)
        clip_line = (r.stdout.strip().splitlines() or [r.stderr.strip()[:200]])[-1].split(' → ')[0] + f' → `{cs["name"]}.mp4` · `{cs["name"]}_frames.webp`'
    fr = [f'| {e} | {t} | {n} | ' + (f"{s['med']} | {s['p95']} | {s['over25']} з {s['n']} | {s['max']}" if s else '— | — | — | —') + ' |' for e, t, n, s in rows]
    rep = [f'# refsite · {census.get("title", "")}', f'> {sc["url"]} · {len(rows)} вимірів · без відеокарти — час кадру «важко чи ні», вирок пристрою окремо', '',
           '## Джерело (першим)', *src_lines, f'- збережено сирців: {got} → `src/`', '',
           '## Техніки', f'- canvas: {census.get("canvases", 0)} · контексти {census.get("ctx", {})} · шейдерів {len(shaders)} → `shaders/`',
           f'- backdrop-filter: {census.get("backdrop", 0)} · SVG-фільтри: {", ".join(census.get("svgFilter", [])) or "—"} · WAAPI animate(): {census.get("waapi", 0)} · CSS/WAAPI зараз: {census.get("cssAnimations", 0)} · View Transitions: {census.get("viewTransitions", 0)}', '',
           '## Час кадру (журнал rAF у сторінці, мс; WebKit без екрана рідшає rAF і перший прогін компілює шейдери — його max не вада сайту)', '| рушій | тема | крок | медіана | p95 | > 25 мс | max |', '|---|---|---|---|---|---|---|', *fr, '',
           '## Кліп', f'- {clip_line}', '', '## Текст сторінки (опис автора)', '```', census.get('text', '')[:1500], '```', '',
           '## Чек-лист агента (до звіту Konst)', '- механізм — двічі: технічно (точні назви) і інженерно-просто; з `src/` (не з бандла), рядок `файл:рядок`',
           '- вартість кадру · де безпечно в продуктах · АНТИ · вердикт → запис FX-N у `kernel/Lens_fx_candidates.md`',
           '- смугу кадрів переглянути (Read) і кліп дати Konst (SendUserFile), якщо рух — предмет розмови']
    (out / 'REPORT.md').write_text('\n'.join(rep) + '\n', encoding='utf-8')
    print(f'refsite ✓ {sc["url"]} → {out}/REPORT.md · сирців {got} · шейдерів {len(shaders)} · вимірів {len(rows)}')
    return census, rows, got, shaders

FIX_HTML = """<!doctype html><title>fixture</title><body style="margin:0">
<svg width="0" height="0"><filter id="f"><feDisplacementMap in="SourceGraphic" scale="9"/></filter></svg>
<a href="https://github.com/acme/demo-pkg">repo</a> <a href="https://github.com/acme/other">other</a>
<canvas id="c" width="64" height="64"></canvas><button id="j" style="font-size:30px">Jank</button>
<script src="/assets/app.js"></script></body>"""
FIX_JS = """const gl = document.getElementById('c').getContext('webgl2');
if (gl) { const s = gl.createShader(gl.FRAGMENT_SHADER); gl.shaderSource(s, '#version 300 es\\nprecision highp float; // SELFTEST_FRAG\\nout vec4 o; void main(){ o = vec4(1.0); }'); gl.compileShader(s); }
document.getElementById('j').onclick = () => { const t = performance.now(); while (performance.now() - t < 140); };
//# sourceMappingURL=app.js.map"""

def selftest(inject=False):
    d = pathlib.Path(tempfile.mkdtemp(prefix='refsite_fx_'))
    (d / 'docs' / 'demo').mkdir(parents=True); (d / 'docs' / 'demo' / 'index.html').write_text(FIX_HTML)
    (d / 'assets').mkdir(); (d / 'assets' / 'app.js').write_text(FIX_JS)
    (d / 'assets' / 'app.js.map').write_text(json.dumps({'version': 3, 'sources': ['src/app.ts', 'node_modules/x/y.js'], 'sourcesContent': ['// SELFTEST_MAP', 'x'], 'mappings': ''}))
    (d / 'r').mkdir(); (d / 'r' / 'demo.json').write_text(json.dumps({'name': 'demo', 'files': [{'path': 'src/demo.tsx', 'content': '// SELFTEST_REGISTRY'}]}))
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Q, directory=str(d))
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_address[1]}'; url = f'{base}/docs/demo/'; out = d / 'out'
    def tgz(files):
        b = io.BytesIO()
        with tarfile.open(fileobj=b, mode='w:gz') as t:
            for nm, tx in files:
                ti = tarfile.TarInfo(nm); ti.size = len(tx); t.addfile(ti, io.BytesIO(tx))
        return b.getvalue()
    for nm, repo in (('demo-pkg', 'acme/demo-pkg'), ('other', 'someone/else')):   # другий — лише збіг назви: не качати
        (d / 'npm' / nm).mkdir(parents=True)
        (d / 'npm' / nm / 'latest').write_text(json.dumps({'name': nm, 'version': '1.0.0', 'repository': {'url': f'git+https://github.com/{repo}.git'},
                                                          'dist': {'tarball': f'{base}/npm/{nm}-1.0.0.tgz'}}))
        (d / 'npm' / f'{nm}-1.0.0.tgz').write_bytes(tgz([('package/src/glass.ts', b'// SELFTEST_NPM'), ('../evil.txt', b'x')]))
    os.environ['REFSITE_NPM'] = f'{base}/npm'
    os.environ['no_proxy'] = os.environ['NO_PROXY'] = '127.0.0.1,localhost'
    census, rows, got, shaders = main({'url': url, 'steps': [{'click': 'text=Jank', 'wait': 500, 'label': 'jank'}], 'engines': ['chromium'], 'themes': ['dark'], 'video': False}, out, inject)
    srv.shutdown(); jank = next((s for e, t, n, s in rows if n == 'jank'), None)
    checks = [('реєстр shadcn збережено', (out / 'src' / 'registry' / 'demo.tsx').exists()),
              ('source map: сирці без node_modules', (out / 'src' / 'sourcemap').exists() and len(list((out / 'src' / 'sourcemap').iterdir())) == 1),
              ('шейдер зловлено гачком shaderSource', any('SELFTEST_FRAG' in s for s in shaders)),
              ('контекст webgl2 пораховано', census.get('ctx', {}).get('webgl2', 0) >= 1),
              ('SVG feDisplacementMap знайдено', 'feDisplacementMap' in census.get('svgFilter', [])),
              ('довгий кадр кроку jank > 100 мс', bool(jank) and jank['max'] > 100),
              ('REPORT.md записано', (out / 'REPORT.md').exists()),
              ('npm: пакет репо з GitHub-посилання (repository ≡ owner/repo) → сирці', (out / 'src' / 'npm' / 'demo-pkg' / 'package' / 'src' / 'glass.ts').exists()),
              ('npm: лише збіг назви (repository інший) → не качав', not (out / 'src' / 'npm' / 'other').exists()),
              ('npm: «../» у тарболі не виходить за теку', not any(p.name == 'evil.txt' for p in d.rglob('evil.txt')))]
    bad = [n for n, ok in checks if not ok]
    if inject:
        print('ЗЛОВИВ: вимкнений журнал rAF → ✗ ' + ' · '.join(bad) if bad else 'НЕ ЗЛОВИВ: журнал rAF вимкнено, а selftest зелений — зуби зламані'); return 0 if bad else 1
    print(f'refsite selftest: ✓ {len(checks) - len(bad)} · ✗ {len(bad)}' + (' — ' + ' · '.join(bad) if bad else '')); return 1 if bad else 0

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__ or 'python3 refsite.py <сценарій.json | url> <тека> · selftest [--inject]'); sys.exit(2)
    if a[0] == 'selftest': sys.exit(selftest('--inject' in a))
    sc = json.loads(pathlib.Path(a[0]).read_text(encoding='utf-8')) if a[0].endswith('.json') else {'url': a[0]}
    main(sc, a[1] if len(a) > 1 else 'refsite_out'); sys.exit(0)
