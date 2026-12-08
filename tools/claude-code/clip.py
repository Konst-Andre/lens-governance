#!/usr/bin/env python3
# clip.py · кліп руху для Konst: сторінка → кроки (клік · наведення · текст · пауза) → MP4 (H.264, грає на iOS і ПК) + смуга кадрів, що змінюються (очі агента).
# живе доки: Konst приймає рух чи поведінку на відео, а не лише знімками (слово Konst AE S140, 12.11.2026: «щоб це була не одноразова акція»).
# Навіщо: статичний знімок не показує руху; Konst часто не біля ПК — кліп у чат (SendUserFile) він дивиться з телефона, а вирок дає на пристрої.
#   Агент дивиться смугу кадрів (Read) — так сам бачить ваду руху до показу (AE S140: значки стискались до 0 — видно лише на кадрах кліпу).
# Практика: Playwright пише .webm → ffmpeg у MP4 H.264 yuv420p + faststart (старий Safari / iOS .webm не грає; GIF більший і гірший) —
#   flaviocopes «Record a product demo with Playwright», addpipe «inline recorder on iOS»; смуга — фільтри mpdecimate + кадри → плитка
#   (FFmpeg wiki «multiple screenshots to an image (tile)», 12.11.2026).
# Запуск:  python3 clip.py <сценарій.json> <тека виходу>        (сценарій — нижче)
#          python3 clip.py selftest                              (зуби: рух → кліп і ≥ 3 кадри; голодний запис → повтор → ✓; без руху → ✗ «руху не видно»; стрибок на кроці з "motion" → ✗ «стрибок, не рух»)
# Сценарій JSON: {"url": "...", "name": "rail_C", "viewport": [1920, 1080] | "device": "iPhone 15",
#   "init": ["<js до завантаження>"], "ready": "<js-умова готовності>", "crop": [x, y, w, h] (менший за екран — лише з "crop_why": "<чому, ≥ 20 знаків>", AE S146),
#   "steps": [{"click": "<css>"}, {"hover": "<css>"}, {"move": [x, y]}, {"fill": ["<css>", "текст"]}, {"press": "Tab"}, {"eval": "<js>"}, {"wait": 900},
#              {"drag": ["<css або [x, y]>", "<css або [x, y]>", 400]} — тягнення (миша: down → рух кроками 16 мс → up; третє — мс, типово 320; EquipLens S66, острівець)],
#   "min_frames": 3}
#   Крок з рухом — мітка "motion": true: {"click": "<css>", "wait": 900, "motion": true}. Такий крок мусить дати ≥ 3 кадри, що змінюються,
#   у своєму вікні часу; менше — ✗ «крок N: стрибок, не рух» (FAB-2, 12.11.2026: без мітки сторінка, де анімація зникла й лишився стрибок,
#   проходила ✓ — кроки самі дають 3–4 різні кадри). Вікно кроку — годинник Python проти часу кадру відео: точність ≈ ±0,15 с, wait кроку ≥ 300 мс.
#   Кілька кліпів — список таких об'єктів. Смуга кадрів — <name>_frames.webp: до 12 кадрів рівномірно, ОСТАННІЙ кадр руху завжди в смузі; на плитці — час кадру в кліпі.
# Вихід: <name>.mp4 · <name>_frames.webp · рядок «✓ <name>: N кадрів змінюються, T с» або «✗ <name>: руху не видно (…)».
# Потребує: Python Playwright (ставить гачок старту продукту), Pillow і ffmpeg (у хмарному контейнері є; нема — ✗ з назвою).
import sys, os, json, shutil, subprocess, tempfile, pathlib, glob, time, re

def need_ffmpeg():
    if not shutil.which("ffmpeg"): print("✗ ffmpeg нема — кліп не зібрати (apt-get install -y ffmpeg)"); sys.exit(2)

def record(sc, out):
    """AE S148 (AE-GFLK, борг 2-в): під навантаженням браузер пропускає кадри — крок з "motion" давав 1–2 кадри й ✗ «стрибок», з повтору ✓.
    Світ: Chromium губить кадри запису, коли скрипт випереджає малювання (groups.google.com chromium-discuss «Screencast frame doesn't trigger
    every frame», 15.11.2026). Тому «стрибок» — повторний запис до 2 разів, рядок ⚠ з числом; справжній стрибок повторюється → ✗ і після."""
    name = sc.get("name", "clip"); k = 0
    ok, line, jump = record_once(sc, out, k)
    while jump and k < 2:
        k += 1; print(f"⚠ {name}: замало кадрів на кроці з motion — повтор запису {k}"); ok, line, jump = record_once(sc, out, k)
    LAST_K[0] = k; print(line + (" (і після 2 повторів запису)" if jump and k else "")); return ok
LAST_K = [0]

def record_once(sc, out, attempt=0):
    from playwright.sync_api import sync_playwright
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    name = sc.get("name", "clip"); vid = pathlib.Path(tempfile.mkdtemp())
    with sync_playwright() as p:
        b = p.chromium.launch(ignore_default_args=["--hide-scrollbars"])   # смуга прокрутки — як на ПК (SHOTS.md §3)
        if sc.get("device"):
            d = dict(p.devices[sc["device"]]); vw = d["viewport"]
            ctx = b.new_context(**d, record_video_dir=str(vid), record_video_size=vw)
        else:
            w, h = sc.get("viewport", [1920, 1080]); vw = {"width": w, "height": h}
            ctx = b.new_context(viewport=vw, record_video_dir=str(vid), record_video_size=vw)
        t0 = time.monotonic(); marks = []          # час кроків від початку запису — щоб судити рух КОЖНОГО кроку
        pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        for js in sc.get("init", []): pg.add_init_script(js)
        pg.goto(sc["url"])
        if sc.get("ready"):   # опитування evaluate, не wait_for_function: та виконує умову через eval, а CSP проду (без 'unsafe-eval') його ріже (AE S152, прев'ю воркера)
            end = time.monotonic() + 30
            while not pg.evaluate(f"() => {{ try {{ return !!({sc['ready']}); }} catch (_) {{ return false; }} }}"):
                if time.monotonic() > end: raise TimeoutError(f"ready за 30 с не настав: {sc['ready'][:80]}")
                pg.wait_for_timeout(100)
        pg.wait_for_timeout(sc.get("settle", 600))
        for s in sc.get("steps", []):
            marks.append([time.monotonic() - t0, None, s])
            if "click" in s: pg.click(s["click"])
            elif "hover" in s: pg.hover(s["hover"])
            elif "move" in s: pg.mouse.move(*s["move"], steps=8)
            elif "fill" in s: pg.fill(*s["fill"])
            elif "press" in s: pg.keyboard.press(s["press"])
            elif "eval" in s: pg.evaluate(s["eval"])
            elif "drag" in s:
                def at(v):
                    if isinstance(v, str): bb = pg.locator(v).first.bounding_box(); return bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
                    return float(v[0]), float(v[1])
                (ax, ay), (bx, by) = at(s["drag"][0]), at(s["drag"][1]); n = max(2, round((s["drag"][2] if len(s["drag"]) > 2 else 320) / 16))
                pg.mouse.move(ax, ay); pg.mouse.down()
                for i in range(1, n + 1): pg.mouse.move(ax + (bx - ax) * i / n, ay + (by - ay) * i / n); pg.wait_for_timeout(16)
                pg.mouse.up()
            if "wait" in s: pg.wait_for_timeout(s["wait"])
            marks[-1][1] = time.monotonic() - t0
        pg.wait_for_timeout(sc.get("tail", 500)); ctx.close(); b.close()
    src = next(vid.glob("*.webm"))
    cb = crop_bad(sc, vw["width"], vw["height"])
    if cb: return False, f"✗ {name}: {cb}", False
    vf = "fps=30"
    if sc.get("crop"):
        x, y, w, h = sc["crop"]; vf = f"crop={w}:{h}:{x}:{y},fps=30"
    mp4 = out / f"{name}.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(src), "-vf", vf + ",scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "24", "-movflags", "+faststart", str(mp4)], check=True)
    fr = pathlib.Path(tempfile.mkdtemp())
    pr = subprocess.run(["ffmpeg", "-loglevel", "info", "-y", "-i", str(mp4), "-vf", "mpdecimate=hi=64*12:lo=64*5:frac=0.33,showinfo",
                    "-fps_mode", "vfr", str(fr / "%04d.png")], check=True, capture_output=True, text=True)
    frames = sorted(glob.glob(str(fr / "*.png")))
    pts = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", pr.stderr)][:len(frames)]
    pts_all = pts   # лік кадрів (n) — за всіма кадрами; «голодний» selftest проріджує лише кроки
    if attempt < sc.get("_starve", 0): pts = pts[::40]   # лише selftest: «голодний» запис — кожен 40-й кадр (≈ 0–1 на крок)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout.strip() or 0)
    if frames:
        from PIL import Image
        k12 = min(12, len(frames)); idx = sorted({round(i * (len(frames) - 1) / max(1, k12 - 1)) for i in range(k12)})
        from PIL import ImageDraw
        ims = [Image.open(frames[i]) for i in idx]; w, h = ims[0].size; k_ = min(1.0, 480 / w); tw, th = int(w * k_), int(h * k_)
        cols = min(4, len(ims)); rows = (len(ims) + cols - 1) // cols
        BAND = 18   # підпис часу — смужкою ПІД плиткою, не поверх кадру (кут кадру — логотип рейки)
        sheet = Image.new("RGB", (cols * tw + (cols - 1) * 8, rows * (th + BAND) + (rows - 1) * 8), "white")
        for k, im in enumerate(ims):
            x0, y0 = (k % cols) * (tw + 8), (k // cols) * (th + BAND + 8); lab = f"{pts[idx[k]]:.2f} s" if idx[k] < len(pts) else ""
            sheet.paste(im.resize((tw, th)), (x0, y0)); d = ImageDraw.Draw(sheet)
            d.rectangle([x0, y0 + th, x0 + tw - 1, y0 + th + BAND - 1], fill="#222"); d.text((x0 + 6, y0 + th + 3), f"{k + 1}/{len(ims)} · {lab}", fill="white")
        sheet.save(out / f"{name}_frames.webp", "WEBP", quality=80)
    # AE S150 (FAB-2 Ж7): кадри ДО першого кроку — завантаження й перше малювання сторінки, не рух від дії; під навантаженням їх 2–5 →
    # статична сторінка давала хибний ✓ (2 з 20 прогонів selftest). Є кроки — лічимо від першого (смуга кадрів показує все, як і раніше).
    t_from = marks[0][0] - 0.05 if marks else -1
    n = sum(1 for t in pts_all if t >= t_from) if marks else len(frames); mn = sc.get("min_frames", 3); jumps = []
    for k, (a, b, s) in enumerate(marks):
        c = sum(1 for t in pts if a - 0.05 <= t <= (b or a) + 0.15)
        if s.get("motion") and c < 3: jumps.append(f"крок {k + 1}: {c} кадр(ів) — стрибок, не рух")
    print("   кроки (кадрів, що змінюються):", [sum(1 for t in pts if a - 0.05 <= t <= (b or a) + 0.15) for a, b, s in marks])
    ok = n >= mn and not errs and not jumps
    why = (f"руху не видно (кадрів, що змінюються, {n} < {mn})" if n < mn else "") + ("; ".join(jumps)) + (f"; помилки сторінки: {'; '.join(errs)}" if errs else "")
    line = f"✓ {name}: {n} кадрів змінюються, {dur:.1f} с → {mp4}" if ok else f"✗ {name}: {why}"
    return ok, line, bool(jumps) and n >= mn and not errs

def crop_bad(sc, W, H):
    """AE S146 (пропуск Konst «чи береш до уваги центральну й праву частину?»): кліп руху різав ліву половину — рух центру й правої частини
    ніхто не бачив. Кроп, менший за екран, — лише з причиною "crop_why" (≥ 20 знаків): рух предмета зсуває решту екрана."""
    c = sc.get("crop")
    if not c or (c[2] >= W and c[3] >= H): return None
    if len(str(sc.get("crop_why") or "").strip()) >= 20: return None
    return f"кроп {c[2]}×{c[3]} з екрана {W}×{H} без \"crop_why\" — рух решти екрана (центр, права частина) не видно; кадр — увесь екран або причина ≥ 20 знаків"

def selftest():
    need_ffmpeg(); bad = 0; tmp = pathlib.Path(tempfile.mkdtemp())
    (tmp / "move.html").write_text("<!doctype html><style>#b{width:80px;height:80px;background:#08c;transition:transform .8s ease}#b.on{transform:translateX(400px)}</style>"
                                   "<div id=b></div><button id=t onclick=\"b.classList.toggle('on')\">рух</button>", encoding="utf-8")
    (tmp / "still.html").write_text("<!doctype html><div style='width:80px;height:80px;background:#08c'></div><button id=t>нічого</button>", encoding="utf-8")
    base = {"viewport": [640, 360], "steps": [{"click": "#t", "wait": 1000}], "min_frames": 3}
    r1 = record({**base, "url": (tmp / "move.html").as_uri(), "name": "move"}, tmp / "out")
    r2 = record({**base, "url": (tmp / "still.html").as_uri(), "name": "still"}, tmp / "out")
    (tmp / "jump.html").write_text("<!doctype html><style>#b{width:80px;height:80px;background:#08c}#b.on{transform:translateX(400px)}</style>"
                                   "<div id=b></div><button id=t onclick=\"b.classList.toggle('on')\">стрибок</button>", encoding="utf-8")
    four = [{"click": "#t", "wait": 600, "motion": True}] * 4
    r3 = record({"viewport": [640, 360], "steps": four, "url": (tmp / "jump.html").as_uri(), "name": "jump"}, tmp / "out")
    r4 = record({"viewport": [640, 360], "steps": four, "url": (tmp / "move.html").as_uri(), "name": "move4"}, tmp / "out")
    r5 = record({"viewport": [640, 360], "steps": four, "url": (tmp / "move.html").as_uri(), "name": "move4s", "_starve": 1}, tmp / "out") and LAST_K[0] == 1
    (tmp / "csp.html").write_text("<!doctype html><meta http-equiv=\"Content-Security-Policy\" content=\"script-src 'self' 'unsafe-inline'\">"
                                  + (tmp / "move.html").read_text(encoding="utf-8") + "<script>setTimeout(() => { window.__ok = true; }, 300)</script>", encoding="utf-8")
    try: r6 = record({**base, "url": (tmp / "csp.html").as_uri(), "name": "csp", "ready": "window.__ok === true"}, tmp / "out")
    except Exception as e: r6 = False; print("  csp:", str(e)[:120])
    (tmp / "drag.html").write_text("<!doctype html><div id=k style='position:absolute;left:20px;top:100px;width:60px;height:60px;background:#08c;touch-action:none'></div>"
                                   "<script>let d=0;k.onpointerdown=e=>{d=1};onpointermove=e=>{if(d)k.style.left=(e.clientX-30)+'px'};onpointerup=()=>{d=0}</script>", encoding="utf-8")
    dg = [{"drag": ["#k", [560, 130], 400], "wait": 400, "motion": True}]
    r7 = record({"viewport": [640, 360], "steps": dg, "url": (tmp / "drag.html").as_uri(), "name": "drag"}, tmp / "out")
    for ok, m in [(r1 and (tmp / "out/move.mp4").stat().st_size > 1000 and (tmp / "out/move_frames.webp").exists(), "сторінка з рухом → MP4 + смуга кадрів"),
                  (not r2, "зуби: сторінка без руху → ✗ «руху не видно»"),
                  (not r3, "зуби: 4 миттєві перемикання на кроках з «motion» → ✗ «стрибок, не рух» (без мітки було ✓)"),
                  (r4, "ті самі 4 кроки з переходом 0,8 с → ✓"),
                  (r6, "сторінка з CSP без 'unsafe-eval' (як прод воркера) + ready → кліп пишеться (AE S152)"),
                  (r5, "голодний перший запис (кожен 40-й кадр) → ⚠ «замало кадрів» і повтор → ✓ (AE S148)"),
                  (crop_bad({"crop": [0, 0, 320, 360]}, 640, 360) is not None, "зуби: кроп половини екрана без crop_why → ✗ (AE S146)"),
                  (crop_bad({"crop": [0, 0, 320, 360], "crop_why": "рух лише в кнопці, решта екрана статична"}, 640, 360) is None, "кроп з причиною → дозволено"),
                  (crop_bad({"crop": [0, 0, 640, 360]}, 640, 360) is None, "кроп = увесь екран → дозволено"),
                  (r7, "крок \"drag\" (down → рух кроками → up) тягне предмет за пальцем → кадри руху (EquipLens S66)")]:
        print(("✓ " if ok else "✗ ") + m); bad += not ok
    print(f"─── clip selftest: {10 - bad}/10 ───"); sys.exit(1 if bad else 0)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest": selftest()
    if len(sys.argv) < 3: print("python3 clip.py <сценарій.json> <тека> | selftest"); sys.exit(2)
    need_ffmpeg()
    data = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    res = [record(sc, sys.argv[2]) for sc in (data if isinstance(data, list) else [data])]
    sys.exit(0 if all(res) else 1)
