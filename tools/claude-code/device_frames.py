#!/usr/bin/env python3
# device_frames.py · запис екрана пристрою (iPhone, Android) → кадри → числа: справжня частота й паузи, плитка кадрів, де елемент у КОЖНОМУ кадрі.
# живе доки: вирок руху дає пристрій, а контейнер рух iOS не відтворює (Konst EquipLens S52, 01.12.2026: «пропозицію приймаю з підсиленням повним»).
# Навіщо: на iPhone рух веде Core Animation; безголовий WebKit пропускає кадри, Linux-WebKit Core Animation не має (кукбук A127 «Вирок пристрою»).
#   Konst пише екран (Пункт керування → запис), кидає файл — агент міряє, а не вгадує з «щось коле око». Двійник машинного `clip.py`.
# Практика: кадри з часом показу (pts) — ffprobe; пошук шаблону нормованою кореляцією (NCC) + парабола на піку → частка пікселя
#   (OpenCV «Template Matching», docs.opencv.org; Lewis «Fast Normalized Cross-Correlation», 1995); плитка — як `clip.py`.
#   Запис iOS — змінна частота (кадр лише, коли екран змінився) і, за звітами людей, ≤ 60 к/с навіть на 120 Гц ProMotion — офіційного
#   документа Apple нема (discussions.apple.com 255521367 · 254475509, 01.12.2026) → частоту НЕ припускаємо: міряємо з pts кожного файла.
# Запуск:
#   python3 device_frames.py probe <відео>                                   частота з pts · паузи · роздільність · DPR
#   python3 device_frames.py sheet <відео> <вихід.webp> [--from S] [--to S] [--roi x,y,w,h] [--n 12]
#                                                                             плитка кадрів, що змінюються, з часом (очі агента: 1 картинка)
#   python3 device_frames.py track <відео> --ref T,x,y,w,h [--roi x,y,w,h] [--from S] [--to S] [--still S [--tol PX]] [--csv файл]
#        --ref  шаблон — вирізка кадру в момент T (с) у пікселях запису (напр., значок у спокої наприкінці)
#        --still S  суддя «нерухомо після S»: кожен кадр після S ≡ останньому ±tol CSS px (типово 0,5 — як суддя кадрів A127) → ✗ з кадрами
#   python3 device_frames.py selftest                                         зуби: синтетичний HEVC 60 к/с з відомим рухом
#        ✓ точність зміщення ≤ 0,1 CSS px (заміряно 0,02 на HEVC crf 23, 01.12.2026) · ✗ на підкинутому зсуві 1 px після зупинки · ⚠ на вирізаному кадрі (пауза)
# Вихід: рядки ✓ / ⚠ / ✗ і стислий підсумок — у контекст іде таблиця аномалій, повний ряд — у --csv. Координати — у CSS px (пікселі запису / DPR);
#   точне — ЗМІЩЕННЯ між кадрами (selftest), абсолютний нуль — ±0,5 px запису (правило «центр пікселя»).
# Межі: пауза в записі — або пристрій не намалював кадр, або рекордер його не записав: з файла не розділити (рядок ⚠ так і каже).
#   На 120 Гц запис бачить кожен другий кадр: вада довжиною в один кадр (8 мс) може не потрапити. Тоді — зйомка екрана іншим телефоном у сповільненні (240 к/с).
# Потребує: ffmpeg · ffprobe · numpy · Pillow (у хмарному контейнері є).
import sys, os, json, shutil, subprocess, tempfile, pathlib, math

# ширина запису (px) → DPR: екрани iPhone у пікселях (портрет). Невідома — DPR з --dpr або 3.
DPR_BY_W = {1125: 3, 1170: 3, 1179: 3, 1206: 3, 1242: 3, 1284: 3, 1290: 3, 1320: 3, 1080: 3, 828: 2, 750: 2, 640: 2}

def need():
    for t in ("ffmpeg", "ffprobe"):
        if not shutil.which(t): print(f"✗ {t} нема (apt-get install -y ffmpeg)"); sys.exit(2)

def probe(path):
    """Мітки часу кожного кадру + розмір. Повертає dict."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,codec_name,avg_frame_rate,r_frame_rate:stream_side_data=rotation:frame=best_effort_timestamp_time",
                        "-of", "json", path], capture_output=True, text=True)
    if r.returncode: print(f"✗ ffprobe: {r.stderr.strip()[:300]}"); sys.exit(2)
    j = json.loads(r.stdout); st = j["streams"][0]
    ts = sorted(float(f["best_effort_timestamp_time"]) for f in j.get("frames", []) if f.get("best_effort_timestamp_time") not in (None, "N/A"))
    w, h = st["width"], st["height"]
    rot = 0
    for sd in st.get("side_data_list", []) or []:
        if "rotation" in sd: rot = abs(int(sd["rotation"])) % 180
    if rot == 90: w, h = h, w
    return {"w": w, "h": h, "codec": st.get("codec_name"), "ts": ts}

def stats(ts):
    if len(ts) < 2: return None
    d = [b - a for a, b in zip(ts, ts[1:])]
    ds = sorted(d); med = ds[len(ds) // 2]
    return {"n": len(ts), "dur": ts[-1] - ts[0], "med": med, "fps": (1 / med if med > 0 else 0), "gaps": d}

def cmd_probe(path, dpr=None, quiet=False):
    p = probe(path); s = stats(p["ts"])
    if not s: print(f"✗ {path}: кадрів < 2"); return p, None
    dpr = dpr or DPR_BY_W.get(min(p["w"], p["h"]), 3)
    long_ = [(p["ts"][i], g) for i, g in enumerate(s["gaps"]) if g > 1.5 * s["med"]]
    if not quiet:
        print(f"ⓘ {pathlib.Path(path).name}: {p['w']}×{p['h']} px ({p['codec']}) · DPR {dpr} → {p['w']/dpr:.0f}×{p['h']/dpr:.0f} CSS px · "
              f"кадрів {s['n']} за {s['dur']:.2f} с · крок медіана {s['med']*1000:.1f} мс ≈ {s['fps']:.0f} к/с")
        if long_:
            print(f"ⓘ проміжків > 1,5 кроку: {len(long_)} (у спокої це норма — iOS пише кадр, лише коли екран змінився; судить track у вікні руху)")
    p["dpr"] = dpr; return p, s

def frames(path, p, t0=None, t1=None, roi=None, gray=True):
    """Кадри як numpy (float32) + їх pts. roi — у пікселях запису."""
    import numpy as np
    x, y, w, h = roi or (0, 0, p["w"], p["h"])
    x, y = max(0, min(x, p["w"] - 2)), max(0, min(y, p["h"] - 2))        # рамка поза кадром: ffmpeg мовчки обрізає → кадри «перекошені»
    w, h = min(w, p["w"] - x), min(h, p["h"] - y)
    vf = [f"crop={w}:{h}:{x}:{y}"]
    args = ["ffmpeg", "-v", "error"]
    if t0 is not None: args += ["-ss", f"{max(0, t0 - 0.05):.3f}"]
    args += ["-i", path]
    if t1 is not None: args += ["-to", f"{t1 + 0.05:.3f}"] if t0 is None else ["-t", f"{t1 - max(0, t0 - 0.05) + 0.1:.3f}"]
    pix = "gray" if gray else "rgb24"; ch = 1 if gray else 3
    args += ["-vf", ",".join(vf), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", pix, "-"]
    raw = subprocess.run(args, capture_output=True).stdout
    n = len(raw) // (w * h * ch)
    arr = np.frombuffer(raw[: n * w * h * ch], dtype=np.uint8).reshape((n, h, w) if gray else (n, h, w, 3)).astype(np.float32)
    ts = p["ts"]
    if t0 is not None: ts = [t for t in ts if t >= max(0, t0 - 0.05) - 1e-6]
    ts = ts[:n]
    keep = [i for i, t in enumerate(ts) if (t0 is None or t >= t0 - 1e-6) and (t1 is None or t <= t1 + 1e-6)]
    return arr[keep], [ts[i] for i in keep]

def ncc(img, tpl):
    """Нормована кореляція шаблону по всьому img (FFT). Повертає (y, x) піку з часткою пікселя і значення."""
    import numpy as np
    img = img.astype(np.float64); tpl = tpl.astype(np.float64)   # суми квадратів у float32 гублять точність
    H, W = img.shape; h, w = tpl.shape
    t = tpl - tpl.mean(); tn = math.sqrt((t * t).sum()) or 1.0
    F = np.fft.rfft2(img, s=(H + h, W + w)); T = np.fft.rfft2(t[::-1, ::-1], s=(H + h, W + w))
    num = np.fft.irfft2(F * T, s=(H + h, W + w))[h - 1:H, w - 1:W]
    ii = np.pad(img, ((1, 0), (1, 0))).cumsum(0).cumsum(1); ii2 = np.pad(img * img, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    S = lambda a: a[h:, w:] - a[:-h, w:] - a[h:, :-w] + a[:-h, :-w]
    s1, s2 = S(ii), S(ii2); var = s2 - s1 * s1 / (h * w)
    flat = var < h * w * 4.0                                  # рівне тло (σ < 2 рівнів сірого) — кореляція там шум, не збіг
    c = num / (np.sqrt(np.maximum(var, 1e-9)) * tn); c[flat] = -1.0
    py, px = np.unravel_index(np.argmax(c), c.shape); v = float(c[py, px])
    def sub(a, b, cc):  # частка пікселя: гаусова оцінка через три точки піку (≤ 0 — парабола)
        if min(a, b, cc) > 1e-6: a, b, cc = math.log(a), math.log(b), math.log(cc)
        den = a - 2 * cc + b
        return 0.0 if abs(den) < 1e-12 else 0.5 * (a - b) / den
    dy = sub(c[py - 1, px], c[py + 1, px], c[py, px]) if 0 < py < c.shape[0] - 1 else 0.0
    dx = sub(c[py, px - 1], c[py, px + 1], c[py, px]) if 0 < px < c.shape[1] - 1 else 0.0
    return py + dy, px + dx, v

def cmd_track(path, ref, roi=None, t0=None, t1=None, still=None, tol=0.5, csv=None, dpr=None, quiet=False):
    p, s = cmd_probe(path, dpr, quiet)
    if not s: return 2, []
    dpr = p["dpr"]
    T, rx, ry, rw, rh = ref
    T = min(p["ts"], key=lambda t: abs(t - T))   # ближчий справжній кадр до T
    tf, tt = frames(path, p, T, T, (int(rx), int(ry), int(rw), int(rh)))
    if not len(tf): print(f"✗ шаблон: кадру в {T} с нема"); return 2, []
    tpl = tf[0]
    if csv:   # шаблон очима агента: що саме шукаємо (S52: рамку шаблону взято з краю скла, а не зі значка — побачено лише так)
        from PIL import Image
        Image.fromarray(tpl.astype("uint8")).resize((int(rw) * 4, int(rh) * 4), Image.NEAREST).save(str(csv) + ".ref.png")
    roi = roi or (0, 0, p["w"], p["h"])
    F, ts = frames(path, p, t0, t1, roi)
    rows = []
    for f, t in zip(F, ts):
        y, x, v = ncc(f, tpl)
        cx = (roi[0] + x + rw / 2) / dpr; cy = (roi[1] + y + rh / 2) / dpr
        rows.append((t, cx, cy, v))
    if csv:
        with open(csv, "w") as fh:
            fh.write("t_ms,x_css,y_css,score\n")
            for t, x, y, v in rows: fh.write(f"{t*1000:.1f},{x:.3f},{y:.3f},{v:.4f}\n")
    rc = 0
    # рух: кадри, де центр зсунувся > 0,05 CSS px від попереднього
    mv = [i for i in range(1, len(rows)) if math.hypot(rows[i][1] - rows[i-1][1], rows[i][2] - rows[i-1][2]) > 0.05]
    if not quiet:
        print(f"ⓘ track: кадрів {len(rows)} · шаблон {rw}×{rh} px з {T} с · збіг мін {min(r[3] for r in rows):.3f}" if rows else "ⓘ track: кадрів 0")
        if mv:
            a, b = rows[mv[0] - 1], rows[mv[-1]]
            print(f"ⓘ рух {a[0]*1000:.0f}–{b[0]*1000:.0f} мс: ({a[1]:.2f}, {a[2]:.2f}) → ({b[1]:.2f}, {b[2]:.2f}) CSS px")
    weak = [r for r in rows if r[3] < 0.9]
    if weak: print(f"⚠ збіг < 0,9 у {len(weak)} кадрах (перший {weak[0][0]*1000:.0f} мс) — елемент змінив вигляд, закритий або знайдено схожий; числа там ненадійні")
    jumps = [(rows[i-1], rows[i]) for i in range(1, len(rows)) if math.hypot(rows[i][1] - rows[i-1][1], rows[i][2] - rows[i-1][2]) > max(rw, rh) / dpr / 2]
    for a, b in jumps[:4]:
        print(f"⚠ стрибок {a[0]*1000:.0f} → {b[0]*1000:.0f} мс: ({a[1]:.1f}, {a[2]:.1f}) → ({b[1]:.1f}, {b[2]:.1f}) CSS px за кадр — "
              f"швидкий рух або збіг перескочив на схожий елемент (звузь --roi)")
    if mv and s:
        lo, hi = rows[mv[0] - 1][0], rows[mv[-1]][0]
        for i in range(1, len(rows)):
            g = rows[i][0] - rows[i-1][0]
            if lo <= rows[i-1][0] < hi and g > 1.5 * s["med"]:
                print(f"⚠ пауза {g*1000:.0f} мс у русі ({rows[i-1][0]*1000:.0f} → {rows[i][0]*1000:.0f} мс; крок {s['med']*1000:.1f}) — "
                      f"пристрій не намалював кадр або рекордер не записав: з файла не розділити")
    if still is not None:
        after = [r for r in rows if r[0] >= still]
        if after:
            fx, fy = after[-1][1], after[-1][2]
            bad = [r for r in after if math.hypot(r[1] - fx, r[2] - fy) > tol]
            if bad:
                rc = 1
                print(f"✗ не нерухомо після {still*1000:.0f} мс: {len(bad)} кадр(ів) далі за ±{tol} CSS px від кінцевого місця")
                for r in bad[:8]: print(f"   {r[0]*1000:7.1f} мс  dx {r[1]-fx:+.2f}  dy {r[2]-fy:+.2f}  збіг {r[3]:.3f}")
            else:
                print(f"✓ нерухомо після {still*1000:.0f} мс: {len(after)} кадрів ≡ кінцевому ±{tol} CSS px")
    return rc, rows

def cmd_sheet(path, out, t0=None, t1=None, roi=None, n=12):
    from PIL import Image, ImageDraw
    import numpy as np
    p, s = cmd_probe(path, quiet=True)
    F, ts = frames(path, p, t0, t1, roi, gray=False)
    if not len(F): print("✗ кадрів у вікні нема"); return 2
    # кадри, що змінюються (як mpdecimate): середня різниця з попереднім вибраним > 0,5
    keep = [0]
    for i in range(1, len(F)):
        if float(np.abs(F[i] - F[keep[-1]]).mean()) > 0.5: keep.append(i)
    if keep[-1] != len(F) - 1: keep.append(len(F) - 1)
    if len(keep) > n: keep = sorted(set([keep[round(k * (len(keep) - 1) / (n - 1))] for k in range(n)]))
    global FONT
    try: from PIL import ImageFont; FONT = ImageFont.load_default(size=14)
    except Exception: FONT = None
    h, w = F[0].shape[:2]; sc = min(1.0, 360 / w, 360 / h)
    tw, th = max(1, int(w * sc)), max(1, int(h * sc)); cols = min(4, len(keep)); rws = math.ceil(len(keep) / cols)
    sheet = Image.new("RGB", (cols * (tw + 4) + 4, rws * (th + 22) + 4), (24, 24, 28)); d = ImageDraw.Draw(sheet)
    for k, i in enumerate(keep):
        im = Image.fromarray(F[i].astype("uint8")).resize((tw, th), Image.LANCZOS)
        x = 4 + (k % cols) * (tw + 4); y = 4 + (k // cols) * (th + 22)
        sheet.paste(im, (x, y + 18)); d.text((x + 2, y + 2), f"{ts[i]*1000:.0f} ms", fill=(235, 235, 235), font=FONT)
    sheet.save(out, quality=88)
    print(f"✓ плитка {out}: {len(keep)} кадрів із {len(F)} ({'усі змінюються' if len(keep) == len(F) else 'кадри, що змінюються'}), {sheet.size[0]}×{sheet.size[1]} px")
    return 0

# ---------- selftest ----------
def synth(out, drop=None, shift_after=None, hevc=True):
    """Синтетичний запис 1170×600 (DPR 3; ширина парна — yuv420), 60 к/с, 0,6 с: значок-коло їде 0 → 60 CSS px кривою ease-out за 300 мс, далі стоїть.
    drop — індекс кадру, який вирізати (пауза); shift_after — (індекс, CSS px): з цього кадру значок зсунутий по x (вада «доїжджає»)."""
    from PIL import Image, ImageDraw
    d = pathlib.Path(tempfile.mkdtemp()); W, H, S = 1170, 600, 4
    truth = []; lst = []
    for i in range(36):
        t = i / 60; u = min(1.0, t / 0.3); e = 1 - (1 - u) ** 3
        xc = 40 + 60 * e
        if shift_after and i >= shift_after[0]: xc += shift_after[1]
        yc = 60
        if drop is not None and i == drop: continue
        xc = round(xc * S) / S                             # PIL малює в цілих пікселях: правда — те, що справді намальовано (1/4 CSS px)
        big = Image.new("L", (W * S // 3, H * S // 3), 20)  # малюємо в 4× від CSS, потім до пікселів запису — частка пікселя
        dr = ImageDraw.Draw(big); r = 12 * S
        dr.ellipse(((xc * S) - r, (yc * S) - r, (xc * S) + r, (yc * S) + r), fill=230)
        dr.rectangle(((xc * S) - 4 * S, (yc * S) - 2 * S, (xc * S) + 4 * S, (yc * S) + 2 * S), fill=60)
        im = big.resize((W, H), Image.LANCZOS).convert("RGB")
        fn = d / f"f{i:03d}.png"; im.save(fn); lst.append((fn, t)); truth.append((t, xc, yc))
    # кадри підряд (f000, f001 …) з 60 к/с; вирізаний кадр — розрив у pts через setpts (як змінна частота запису iOS; шкала 600 — як у iOS)
    for k, (fn, t) in enumerate(lst): os.rename(fn, d / f"s{k:03d}.png")
    pts = "N/60/TB" if drop is None else f"(N+gte(N\\,{drop}))/60/TB"
    codec = ["-c:v", "libx265", "-tag:v", "hvc1", "-x265-params", "log-level=error"] if hevc else ["-c:v", "libx264"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "60", "-i", str(d / "s%03d.png"), "-vf", f"setpts={pts}",
                    "-fps_mode", "passthrough", "-video_track_timescale", "600", "-pix_fmt", "yuv420p", "-crf", "23", *codec, out], check=True)
    shutil.rmtree(d, ignore_errors=True)
    return truth

def selftest():
    need(); ok = True; d = tempfile.mkdtemp()
    import contextlib, io
    def quiet_track(*a, **k):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): rc, rows = cmd_track(*a, **k)
        return rc, rows, buf.getvalue()
    # 1 · чистий рух: точність
    v = os.path.join(d, "clean.mp4"); truth = synth(v)
    p, s = cmd_probe(v, quiet=True)
    fps_ok = s and abs(s["fps"] - 60) < 1.5 and p["codec"] == "hevc"
    print(f"{'✓' if fps_ok else '✗'} probe: HEVC, {s['fps']:.1f} к/с з pts (очікував 60)"); ok &= bool(fps_ok)
    ref = (0.59, 3 * 100 - 45, 3 * 60 - 45, 90, 90)   # кінцеве місце: x 100, y 60 CSS → пікселі запису
    rc, rows, out = quiet_track(v, ref, still=0.35)
    # точність — зміщення відносно кінцевого кадру (судді дивляться саме його; абсолютний нуль залежить від правила «центр пікселя»)
    err = max(abs((r[1] - rows[-1][1]) - (tx - truth[-1][1])) for r, (_, tx, _) in zip(rows, truth)) if len(rows) == len(truth) else 99
    good = len(rows) == len(truth) and err <= 0.1 and rc == 0
    print(f"{'✓' if good else '✗'} track чистого руху: кадрів {len(rows)}/{len(truth)} · похибка зміщення x ≤ {err:.2f} CSS px (межа 0,1) · суддя «нерухомо» ✓"); ok &= good
    # 2 · зуб: зсув 1 CSS px після зупинки (кадри 28+) — суддя мусить дати ✗
    v2 = os.path.join(d, "shift.mp4"); synth(v2, shift_after=(28, 1.0))
    rc2, _, out2 = quiet_track(v2, ref, still=0.35)
    caught = rc2 == 1 and "✗ не нерухомо" in out2
    print(f"{'✓' if caught else '✗'} зуб «доїжджає після зупинки» (+1 CSS px з 467 мс): {'ЗЛОВИВ' if caught else 'ПРОПУСТИВ'}"); ok &= caught
    # 3 · зуб: вирізаний кадр у русі — рядок ⚠ пауза
    v3 = os.path.join(d, "drop.mp4"); synth(v3, drop=8)
    _, _, out3 = quiet_track(v3, ref)
    caught3 = "⚠ пауза" in out3
    print(f"{'✓' if caught3 else '✗'} зуб «пропущений кадр у русі» (133 мс): {'ЗЛОВИВ' if caught3 else 'ПРОПУСТИВ'}"); ok &= caught3
    # 4 · плитка
    sh = os.path.join(d, "sheet.webp"); buf = io.StringIO()
    with contextlib.redirect_stdout(buf): rc4 = cmd_sheet(v, sh, roi=(0, 0, 1170, 360))
    good4 = rc4 == 0 and os.path.getsize(sh) > 1000
    print(f"{'✓' if good4 else '✗'} плитка кадрів: {buf.getvalue().strip()[:90]}"); ok &= good4
    shutil.rmtree(d, ignore_errors=True)
    print("selftest ✓" if ok else "selftest ✗"); return 0 if ok else 1

def parse_box(s): return tuple(float(v) if i == 0 and s.count(",") == 4 else int(float(v)) for i, v in enumerate(s.split(",")))

def main(a):
    if not a or a[0] in ("-h", "--help"): print(__doc__ or open(__file__).read().split("import sys")[0]); return 0
    need()
    if a[0] == "selftest": return selftest()
    opt = {}; pos = []; i = 1
    while i < len(a):
        if a[i].startswith("--"): opt[a[i][2:]] = a[i + 1]; i += 2
        else: pos.append(a[i]); i += 1
    f = lambda k: float(opt[k]) if k in opt else None
    roi = tuple(int(v) for v in opt["roi"].split(",")) if "roi" in opt else None
    dpr = f("dpr")
    if a[0] == "probe": p, s = cmd_probe(pos[0], dpr); return 0 if s else 2
    if a[0] == "sheet": return cmd_sheet(pos[0], pos[1], f("from"), f("to"), roi, int(opt.get("n", 12)))
    if a[0] == "track":
        r = opt["ref"].split(","); ref = (float(r[0]), *[int(float(v)) for v in r[1:]])
        rc, _ = cmd_track(pos[0], ref, roi, f("from"), f("to"), f("still"), f("tol") or 0.5, opt.get("csv"), dpr); return rc
    print(f"✗ невідома команда {a[0]}"); return 2

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
