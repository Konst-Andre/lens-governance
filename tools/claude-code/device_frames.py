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
#   python3 device_frames.py sheet <відео> <вихід.webp> [--from S] [--to S] [--roi x,y,w,h] [--n 12] [--every K [--gain G] [--cols C] [--tw PX]]
#        --every K — КОЖЕН K-й кадр вікна з номером кадру у файлі (#i · мс), до 240 плиток; --gain — контраст для тонкого скла (EquipLens S72); один діапазон на весь аркуш, світла — від білого (S73)
#                                                                             плитка кадрів, що змінюються, з часом (очі агента: 1 картинка)
#   python3 device_frames.py gloss <відео> --ref T,x,y,w,h [--roi x,y,w,h] [--from S] [--to S] [--matte 0.5] [--csv файл]
#        блік кулі (краплі) у КОЖНОМУ кадрі (EquipLens S81 💡 «приймаю з підсиленням», S82): шаблон веде кулю, блік = p99 − медіана в колі; кадр
#        «матовий», коли блік < matte × медіани вікна (відносно, як sharp) → ✗ з часом кадрів; збіг < 0,8 → ⚠ «кулю втрачено»
#   python3 device_frames.py track <відео> --ref T,x,y,w,h [--roi x,y,w,h] [--from S] [--to S] [--still S [--tol PX]] [--csv файл]
#        --ref  шаблон — вирізка кадру в момент T (с) у пікселях запису (напр., значок у спокої наприкінці)
#        --still S  суддя «нерухомо після S»: кожен кадр після S ≡ останньому ±tol CSS px (типово 0,5 — як суддя кадрів A127) → ✗ з кадрами
#   python3 device_frames.py jitter <відео> --ref T,x,y,w,h [--anchor T,x,y,w,h] [--from S] [--to S] [--tol 1] [--max-rev 2] [--csv файл] [--strip фото.webp]
#        режим «смуга-тремтіння» (Konst S52): елемент, що мусить стояти, — чи смикається. --anchor (шапка) → рахує ВІДНОСНО неї: прокрутка під пальцем
#        не тремтіння. Число — розвороти значущого руху (> tol CSS px за кадр); ≥ max-rev → ✗ з моментами й стрибками. --strip — фотофініш: стовпчик крізь елемент
#        з кожного кадру, час — вправо. Перший запис (XS, вада К10): поле 130 → 25 → 440 → 310 → 130 CSS px за 0,7 с, 33 розвороти — ✗
#   python3 device_frames.py tone <відео> --roi x,y,w,h [--from S] [--to S] [--rest MS] [--tol-l 6] [--tol-bg 4] [--csv файл]
#   python3 device_frames.py tone <відео> --anchor T,x,y,w,h --patch назва=x,y,w,h [--patch …] --ref назва [--from S] [--to S] [--tol 4] [--csv файл]
#        запис КАМЕРОЮ з рук (екран сам не пише спалах, EquipLens PRO15-1): якір у кожному кадрі веде латки; свідок --ref гасить світло кімнати
#        «вирок кольору пристроєм» (EquipLens S58, «блік» скла, кукбук A130): середній колір квадрата в КОЖНОМУ кадрі → яскравість і синява B − G
#        (насиченість скла на темному тлі). Спокої — відтинки ≥ --rest мс (типово 400), де колір стоїть (±1,5); між двома спокоями — перехід. Вирок «без
#        спалаху»: кожен кадр переходу — між кольором спокою «до» і «після» ± допуск; викид (зміна туди й назад) → ✗ з моментами. Квадрат — посеред скла,
#        без тексту й канта. Практика: середня яскравість кадру (Apple «Universal Flicker Metric», developer.apple.com Video-Flashing-Reduction, 04.12.2026)
#        і «пара протилежних змін» (WCAG general flash, w3.org, 04.12.2026); пороги WCAG (10 % максимуму — безпека здоров'я) не беремо: «бам» скла дрібніший.
#        Перший запис: v3.14 Сф4 — спалах відкриття ✗; v3.15 Сф5 ×4 і звичайне — ✓
#        Сліпа пляма (S58): проміжок > 1,5 кроку в переході ± 3 кадри → ⚠ «спалах міг випасти з запису» (iOS губить кадри саме на дотику) — вирок тоді дає повільний запис ×4
#   python3 device_frames.py sharp <відео> --roi x,y,w,h [--from S] [--to S] [--rest MS (типово 150: запис часто стартує за мить до дотику)] [--max-share 0.3] [--csv файл]
#        «вирок різкості» (EquipLens S59, розмиття підкладки «бац»: tone ✓, а око бачило стрибок): різкість квадрата в КОЖНОМУ кадрі — дисперсія лапласіана
#        (pyimagesearch.com blur detection · blog.roboflow.com camera focus, 04.12.2026; абсолютні пороги там 100–600 і залежать від сцени → не беремо).
#        Суд — відносний: у переході між двома спокоями один кадр забирає ≤ max-share усієї зміни різкості (типово 0,3). Перший запис: XS 16:54:48 Пт1 —
#        «Тема» звичайно — 100 % за кадр, меню світле — 92 %, «Тема» ×4 — 75 % ✗; закриття ×4 — 4–7 % ✓. Суд — у дБ (10·lg дисперсії). Квадрат — на тексті сторінки ПІД підкладкою (без тексту різкості нема — ⚠ «мало текстури»).
#        Навпаки до tone: «бац» живе на швидкості ока — вирок дає ЗВИЧАЙНИЙ запис (на ×4 той самий стрибок — 12–24 %), ×4 — форма кривої. Квадрат — поза панеллю. Третій замір кожного запису руху поруч з tone і пропусками (кукбук A130).
#   python3 device_frames.py sharp <відео> --bands N --area x,y,w,h [--area …] [--from S] [--to S] [--rest MS] [--max-share 0.3] [--csv файл]
#        sharp ПО СМУГАХ (EquipLens S71, 💡 S70 «приймаю з підсиленням»): кожна зона — N горизонтальних смуг, суд sharp — на кожну, вирок — найгірша;
#        місце — «% висоти зони» (одиниця суддів браузера «ряд p % уздовж маски» — модель ⟂ запис смуга до смуги). Навіщо: стрибок у вузькій смузі
#        квадрат цілком розчиняє в середньому (selftest 8б: квадрат rc 0, смуги — ✗). Зони — лише НАД і ПІД панеллю: смуга, яку перетинає панель, міняє
#        різкість разом з нею → хибний ✗. Смуга без текстури чи без переходу — ⓘ «без суду» (практика: латки з низькою дисперсією пропускають —
#        патенти оцінки розмиття по латках US 11776235 · US 9497468, пошук 10.12.2026); 2D-латки не беремо: підкладка рухається по вертикалі.
#   --css-w N  ширина екрана в CSS px: iOS до 26 зменшує запис до 1920 по довгій стороні (XS 1125×2436 → 886×1920), DPR з таблиці тоді хибний;
#        без ключа — 375 і рядок ⚠ (iOS 26 пише повну роздільність — 9to5mac.com 05.09.2025, звіти бети)
#   python3 device_frames.py flash <відео> [--from S] [--to S]               спалахи: екран став, шматок мигнув і повернувся (тінь на «Готово», Світло УЗ 25.12.2026); ✗ → вихід 1
#   python3 device_frames.py selftest                                         зуби: синтетичний HEVC 60 к/с з відомим рухом
#        ✓ точність зміщення ≤ 0,1 CSS px (заміряно 0,02 на HEVC crf 23, 01.12.2026) · ✗ на підкинутому зсуві 1 px після зупинки · ⚠ на вирізаному кадрі (пауза) ·
#        jitter: прокрутка тла й плавний виїзд — ✓, смикання ±30 px — ✗ · tone: плавний перехід (і ×4) — ✓, спалах 4 кадри і він же ×4 — ✗
# Пам'ять: кадри йдуть потоком з труби ffmpeg (≈ один кадр у пам'яті); рамки — парні (yuv420: непарну ffmpeg округлює, потік з'їжджає) — обидва — S52, перший справжній запис.
# Вихід: рядки ✓ / ⚠ / ✗ і стислий підсумок — у контекст іде таблиця аномалій, повний ряд — у --csv. Координати ВИВОДУ track · jitter — у CSS px (пікселі запису / DPR);
#   а --roi / --ref ВХОДУ tone · sharp — у ПІКСЕЛЯХ ЗАПИСУ, не CSS (EquipLens S64: квадрат з CSS-координатами ліг не туди — L 220 у темній, «спокій» на весь запис;
#   перевір: скопіюй кадр ffmpeg -ss T і обведи квадрат, перш ніж вірити числу);
#   точне — ЗМІЩЕННЯ між кадрами (selftest), абсолютний нуль — ±0,5 px запису (правило «центр пікселя»).
# Межі: пауза в записі — або пристрій не намалював кадр, або рекордер його не записав: з файла не розділити (рядок ⚠ так і каже).
#   На 120 Гц запис бачить кожен другий кадр: вада довжиною в один кадр (8 мс) може не потрапити. Тоді — зйомка екрана іншим телефоном у сповільненні (240 к/с).
# Потребує: ffmpeg · ffprobe · numpy · Pillow (у хмарному контейнері є).
import sys, os, json, shutil, subprocess, tempfile, pathlib, math

# ширина запису (px) → DPR: екрани iPhone у пікселях (портрет). Невідома — DPR з --dpr або 3.
CSS_W_DEFAULT = 375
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
    note = ""
    if not dpr:
        sw = min(p["w"], p["h"])
        if sw in DPR_BY_W: dpr = DPR_BY_W[sw]
        elif max(p["w"], p["h"]) == 1920:   # iOS < 26 зменшує запис до 1920 по довгій стороні (XS: 1125×2436 → 886×1920; S52) — ширину з файла не вгадати
            dpr = sw / CSS_W_DEFAULT; note = f"⚠ запис зменшено до 1920 по довгій стороні (iOS до 26): беру CSS-ширину {CSS_W_DEFAULT} (X / XS / 11 Pro) — інший телефон: --css-w (15 Pro 393 · 16 Pro 402)"
        else: dpr = 3; note = f"⚠ ширина {sw} px не в таблиці — беру DPR 3; точніше: --css-w або --dpr"
    long_ = [(p["ts"][i], g) for i, g in enumerate(s["gaps"]) if g > 1.5 * s["med"]]
    if not quiet:
        print(f"ⓘ {pathlib.Path(path).name}: {p['w']}×{p['h']} px ({p['codec']}) · DPR {dpr:.3g} → {p['w']/dpr:.0f}×{p['h']/dpr:.0f} CSS px · "
              f"кадрів {s['n']} за {s['dur']:.2f} с · крок медіана {s['med']*1000:.1f} мс ≈ {s['fps']:.0f} к/с")
        if note: print(note)
        if long_:
            print(f"ⓘ проміжків > 1,5 кроку: {len(long_)} (у спокої це норма — iOS пише кадр, лише коли екран змінився; судить track у вікні руху)")
    p["dpr"] = dpr; return p, s

def ev(b):
    """Рамку — до парних (як ffmpeg на yuv420), щоб центр рахувався від справжньої вирізки."""
    return None if b is None else (b[0], *[int(v) // 2 * 2 for v in b[1:]]) if len(b) == 5 else tuple(int(v) // 2 * 2 for v in b)

def iter_frames(path, p, t0=None, t1=None, roi=None, gray=True, scale_w=None):
    """Кадри по одному (uint8) + pts — потоком з труби ffmpeg: пам'ять ≈ один кадр (S52: запис 886×1920 × 471 кадр у float32 ≈ 9 ГБ — OOM).
    roi — у пікселях запису; scale_w — зменшити до цієї ширини (плитка)."""
    import numpy as np
    x, y, w, h = roi or (0, 0, p["w"], p["h"])
    x, y = max(0, min(x, p["w"] - 2)), max(0, min(y, p["h"] - 2))        # рамка поза кадром: ffmpeg мовчки обрізає → кадри «перекошені»
    w, h = min(w, p["w"] - x), min(h, p["h"] - y)
    x, y, w, h = x // 2 * 2, y // 2 * 2, max(2, w // 2 * 2), max(2, h // 2 * 2)   # yuv420: ffmpeg округлює непарну рамку — сирий потік «з'їжджає» (S52: шаблон 75×75 — сміття)
    vf = [f"crop={w}:{h}:{x}:{y}"]
    if scale_w and scale_w < w: h = max(2, round(h * scale_w / w / 2) * 2); w = scale_w; vf.append(f"scale={w}:{h}:flags=area")
    args = ["ffmpeg", "-v", "error"]
    if t0 is not None: args += ["-ss", f"{max(0, t0 - 0.05):.3f}"]
    args += ["-i", path]
    if t1 is not None: args += ["-to", f"{t1 + 0.05:.3f}"] if t0 is None else ["-t", f"{t1 - max(0, t0 - 0.05) + 0.1:.3f}"]
    pix = "gray" if gray else "rgb24"; ch = 1 if gray else 3
    args += ["-vf", ",".join(vf), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", pix, "-"]
    ts = p["ts"]
    if t0 is not None: ts = [t for t in ts if t >= max(0, t0 - 0.05) - 1e-6]
    n = w * h * ch; pr = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)   # kill після вікна — ffmpeg пише «Broken pipe»: шум
    try:
        for t in ts:
            raw = pr.stdout.read(n)
            if len(raw) < n: break
            if (t0 is None or t >= t0 - 1e-6) and (t1 is None or t <= t1 + 1e-6):
                yield t, np.frombuffer(raw, dtype=np.uint8).reshape((h, w) if gray else (h, w, 3))
            elif t1 is not None and t > t1 + 1e-6: break
    finally:
        pr.stdout.close(); pr.kill(); pr.wait()

def frames(path, p, t0=None, t1=None, roi=None, gray=True, scale_w=None):
    """Усі кадри вікна одним масивом (uint8) — лише для малих вікон (шаблон)."""
    import numpy as np
    got = list(iter_frames(path, p, t0, t1, roi, gray, scale_w))
    return (np.stack([f for _, f in got]) if got else np.zeros((0, 1, 1), np.uint8)), [t for t, _ in got]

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
    ref, roi = ev(ref), ev(roi)
    T, rx, ry, rw, rh = ref
    T = min(p["ts"], key=lambda t: abs(t - T))   # ближчий справжній кадр до T
    tf, tt = frames(path, p, T, T, (int(rx), int(ry), int(rw), int(rh)))
    if not len(tf): print(f"✗ шаблон: кадру в {T} с нема"); return 2, []
    tpl = tf[0]
    if csv:   # шаблон очима агента: що саме шукаємо (S52: рамку шаблону взято з краю скла, а не зі значка — побачено лише так)
        from PIL import Image
        Image.fromarray(tpl.astype("uint8")).resize((int(rw) * 4, int(rh) * 4), Image.NEAREST).save(str(csv) + ".ref.png")
    roi = roi or (0, 0, p["w"], p["h"])
    rows = []
    for t, f in iter_frames(path, p, t0, t1, roi):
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

def cmd_jitter(path, ref, anchor=None, t0=None, t1=None, tol=1.0, max_rev=2, csv=None, strip=None, dpr=None, quiet=False):
    """Режим «смуга-тремтіння» (Konst S52 01.12.2026): елемент, що мусить стояти (панель, шапка), — чи не смикається.
    Слідкує за елементом (і якорем — шапкою; тоді рахує ВІДНОСНО якоря: тремтіння сторінки під пальцем не рахується).
    Число — розвороти: скільки разів значущий рух (> tol CSS px за кадр) змінив напрям. Плавний виїзд в один бік — 0 розворотів;
    «конвульсії» — багато. --strip — фотофініш: стовпчик пікселів крізь елемент з кожного кадру поруч (час — вправо), очі бачать хвилю."""
    import numpy as np
    ref, anchor = ev(ref), ev(anchor)
    p, s = cmd_probe(path, dpr, quiet)
    if not s: return 2, []
    dpr = p["dpr"]
    def tpl_of(r):
        T = min(p["ts"], key=lambda t: abs(t - r[0])); f, _ = frames(path, p, T, T, tuple(int(v) for v in r[1:]))
        return f[0] if len(f) else None
    tpl = tpl_of(ref); atpl = tpl_of(anchor) if anchor else None
    if tpl is None or (anchor and atpl is None): print("✗ шаблон: кадру нема"); return 2, []
    # смуга пошуку: колона шаблону ± 1 ширина (елемент «стрибає» вертикально; повний кадр — у 4 рази повільніше)
    def band(r): x0 = max(0, int(r[1] - r[3])); return (x0, 0, min(p["w"] - x0, int(r[3] * 3)), p["h"])
    eb, ab = band(ref), (band(anchor) if anchor else None)
    cx = int(ref[1] + ref[3] / 2); cols = []
    rows = []
    for t, f in iter_frames(path, p, t0, t1):
        y, x, v = ncc(f[:, eb[0]:eb[0] + eb[2]], tpl); ey = (y + ref[4] / 2) / dpr
        ay, av = 0.0, 1.0
        if anchor: y2, _, av = ncc(f[:, ab[0]:ab[0] + ab[2]], atpl); ay = (y2 + anchor[4] / 2) / dpr
        rows.append((t, ey, ay, min(v, av)))
        if strip: cols.append(f[:, max(0, cx - 1):cx + 2].mean(1).astype(np.uint8))
    if len(rows) < 3: print("✗ кадрів < 3"); return 2, rows
    good = [r for r in rows if r[3] >= 0.9]
    weak = len(rows) - len(good)
    rel = [(t, e - a) for t, e, a, _ in good]
    moves = [(rel[i][0], rel[i][1] - rel[i-1][1]) for i in range(1, len(rel)) if abs(rel[i][1] - rel[i-1][1]) > tol]
    rev = [moves[i][0] for i in range(1, len(moves)) if (moves[i][1] > 0) != (moves[i-1][1] > 0)]
    span = rel[-1][0] - rel[0][0] if len(rel) > 1 else 0
    ys = [y for _, y in rel]
    if csv:
        with open(csv, "w") as fh:
            fh.write("t_ms,el_y_css,anchor_y_css,rel_y_css,score\n")
            for t, e, a, v in rows: fh.write(f"{t*1000:.1f},{e:.2f},{a:.2f},{e-a:.2f},{v:.4f}\n")
    if strip and cols:
        from PIL import Image
        im = np.stack(cols, 1); h = im.shape[0]; sc = 600 / h
        img = Image.fromarray(im).resize((max(1, int(im.shape[1] * 2)), 600), Image.BILINEAR).convert("RGB")
        from PIL import ImageDraw; d = ImageDraw.Draw(img); ts = [r[0] for r in rows]
        for k in range(1, int(ts[-1]) + 1):   # риска щосекунди
            i = min(range(len(ts)), key=lambda j: abs(ts[j] - k)); d.line(((i * 2, 0), (i * 2, 10)), fill=(255, 80, 80)); d.text((i * 2 + 2, 0), f"{k}s", fill=(255, 80, 80))
        img.save(strip, quality=88)
    rc = 1 if len(rev) >= max_rev else 0
    rel_txt = "відносно якоря" if anchor else "у кадрі"
    if not quiet:
        print(f"ⓘ jitter: кадрів {len(rows)} ({weak} зі збігом < 0,9 відкинуто) · {rel_txt}: y {min(ys):.1f}…{max(ys):.1f} CSS px (розмах {max(ys)-min(ys):.1f})"
              f" · значущих рухів > {tol} px: {len(moves)} · розворотів {len(rev)}" + (f" ({len(rev)/span:.1f}/с)" if span > 0 else ""))
        if rc:
            print(f"✗ тремтіння: {len(rev)} розворотів ≥ {max_rev} — елемент смикається туди-сюди (перші: " + ", ".join(f"{t*1000:.0f}" for t in rev[:8]) + " мс)")
            big = sorted(moves, key=lambda m: -abs(m[1]))[:6]
            for t, dy in sorted(big): print(f"   {t*1000:7.0f} мс  стрибок {dy:+.1f} CSS px за кадр")
        else: print(f"✓ без тремтіння: розворотів {len(rev)} < {max_rev}")
        if strip: print(f"ⓘ фотофініш {strip}: стовпчик x = {cx/dpr:.0f} CSS px з кожного кадру, час — вправо")
    return rc, rows

def gain_map(frames, gain):
    """Одне підсилення на ВЕСЬ аркуш (EquipLens S73): чорна (біла) точка — перцентиль 1 (99) усіх плиток разом, не мінімум кожної плитки —
    інакше темна пляма в одній плитці (тінь кулі) зсуває її тло й дає хибне «блимання» між плитками (`tone` тла — рівно ± 1,5).
    Світла тема (медіана > 128) — підсилення від білої точки вниз: (біле − x)·G, інакше все пересвічується в біле.
    Практика: розтяг контрасту окремо по кадрах блимає (FFmpeg normalize — «may flicker», 11.12.2026) → один діапазон на серію; згладження в часі не беремо — аркуш не відео."""
    import numpy as np
    allv = np.concatenate([f.reshape(-1) for f in frames]); lo, hi, med = (float(np.percentile(allv, q)) for q in (1, 99, 50))
    if med > 128: return lambda a: np.clip(255 - (hi - a.astype(np.float32)) * gain, 0, 255)
    return lambda a: np.clip((a.astype(np.float32) - lo) * gain, 0, 255)

def cmd_sheet(path, out, t0=None, t1=None, roi=None, n=12, every=None, gain=None, cols=None, tw0=360):
    """every=None — кадри, що змінюються (≤ n); every=K — КОЖЕН K-й кадр вікна з номером кадру у файлі (#i) — «кожен кадр відрізка оком»
    (EquipLens S72: розбір відриву краплі по кадрах, номер ↔ лічильник Рентгена на екрані); gain=G — підсилення контрасту (x − чорне)·G:
    тонке скло на темному тлі інакше не видно; стеля 240 плиток на аркуш — довше вікно ріж --from/--to (практика: підпис кадру — до плитки,
    довге — кількома аркушами, sequence-pro.pages.dev «ffmpeg contact sheet», 11.12.2026; drawtext не беремо — шрифт-файл, PIL уже є)."""
    from PIL import Image, ImageDraw
    import numpy as np
    p, s = cmd_probe(path, quiet=True); idx = {t: i for i, t in enumerate(p["ts"])}
    F, ts, last, total, tail = [], [], None, 0, None
    for t, f in iter_frames(path, p, t0, t1, roi, gray=False, scale_w=tw0):
        total += 1
        if every:
            if (total - 1) % every == 0: F.append(f); ts.append(t)
            continue
        f16 = f.astype(np.int16)   # кадри, що змінюються (як mpdecimate): середня різниця з попереднім вибраним > 0,5
        if last is None or float(np.abs(f16 - last).mean()) > 0.5: F.append(f); ts.append(t); last = f16
        else: tail = (t, f)
    if not F: print("✗ кадрів у вікні нема"); return 2
    if tail and tail[0] > ts[-1]: F.append(tail[1]); ts.append(tail[0])
    keep = list(range(len(F)))
    if every:
        if len(keep) > 240: print(f"⚠ кадрів {len(keep)} > 240 — плитка лише з перших 240; ріж вікно --from/--to"); keep = keep[:240]
    elif len(keep) > n: keep = sorted(set([keep[round(k * (len(keep) - 1) / (n - 1))] for k in range(n)]))
    global FONT
    try: from PIL import ImageFont; FONT = ImageFont.load_default(size=14)
    except Exception: FONT = None
    h, w = F[0].shape[:2]; sc = min(1.0, tw0 / w, tw0 / h) if not every else min(1.0, tw0 / w)
    tw, th = max(1, int(w * sc)), max(1, int(h * sc)); cols = cols or min(10 if every else 4, len(keep)); rws = math.ceil(len(keep) / cols)
    gmap = gain_map([F[i] for i in keep], gain) if gain else None
    sheet = Image.new("RGB", (cols * (tw + 4) + 4, rws * (th + 22) + 4), (24, 24, 28)); d = ImageDraw.Draw(sheet)
    for k, i in enumerate(keep):
        a = F[i]
        if gain: a = gmap(a)
        im = Image.fromarray(a.astype("uint8")).resize((tw, th), Image.LANCZOS)
        x = 4 + (k % cols) * (tw + 4); y = 4 + (k // cols) * (th + 22)
        sheet.paste(im, (x, y + 18)); d.text((x + 2, y + 2), (f"#{idx.get(ts[i], '?')} · " if every else "") + f"{ts[i]*1000:.0f} ms", fill=(235, 235, 235), font=FONT)
    sheet.save(out, quality=88)
    what = f"кожен {every}-й кадр" if every else ('усі змінюються' if len(keep) == total else 'кадри, що змінюються')
    print(f"✓ плитка {out}: {len(keep)} кадрів із {total} ({what}), {sheet.size[0]}×{sheet.size[1]} px")
    return 0

def cmd_tone(path, roi, t0=None, t1=None, rest=400, tol_l=6.0, tol_bg=4.0, csv=None, quiet=False):
    """Колір квадрата в кожному кадрі → спокої й переходи → вирок «без спалаху» (кукбук A130)."""
    p, s = cmd_probe(path, quiet=True)
    if roi is None: print("✗ потрібен --roi x,y,w,h — квадрат посеред скла"); return 2, []
    rows = []
    for t, f in iter_frames(path, p, t0, t1, ev(roi), gray=False):
        r, g, b = (float(v) for v in f.reshape(-1, 3).mean(0))
        rows.append((t, r, g, b, .2126 * r + .7152 * g + .0722 * b, b - g))
    if len(rows) < 3: print("✗ кадрів у вікні нема"); return 2, rows
    if csv:
        with open(csv, "w") as fh:
            fh.write("t,R,G,B,L,BG\n")
            for r in rows: fh.write(",".join(f"{v:.3f}" if i == 0 else f"{v:.2f}" for i, v in enumerate(r)) + "\n")
    # спокої: відтинки, де L і B − G стоять у смузі 3 (±1,5; шум HEVC ±1), тривалістю ≥ rest мс — жадібно
    pl, i = [], 0
    while i < len(rows):
        j, lo_l, hi_l, lo_b, hi_b = i, rows[i][4], rows[i][4], rows[i][5], rows[i][5]
        while j + 1 < len(rows):
            L, B = rows[j + 1][4], rows[j + 1][5]
            if max(hi_l, L) - min(lo_l, L) > 3 or max(hi_b, B) - min(lo_b, B) > 3: break
            j += 1; lo_l, hi_l, lo_b, hi_b = min(lo_l, L), max(hi_l, L), min(lo_b, B), max(hi_b, B)
        if (rows[j][0] - rows[i][0]) * 1000 >= rest:
            seg = rows[i:j + 1]; pl.append((i, j, sum(r[4] for r in seg) / len(seg), sum(r[5] for r in seg) / len(seg))); i = j + 1
        else: i += 1
    if not quiet:
        print(f"кадрів {len(rows)} · спокоїв {len(pl)}: " + " · ".join(f"{rows[a][0]:.2f}–{rows[b][0]:.2f} с L {L:.0f} B−G {B:.0f}" for a, b, L, B in pl))
    if len(pl) < 2: print(f"⚠ спокоїв {len(pl)} — переходу між двома спокоями нема (вікно --from/--to, --rest)"); return 2, rows
    bad = blind = 0
    dts = sorted(b[0] - a[0] for a, b in zip(rows, rows[1:])); med = dts[len(dts) // 2] if dts else 1 / 60
    for (a0, a1, La, Ba), (b0, b1, Lb, Bb) in zip(pl, pl[1:]):
        tr = rows[a1 + 1:b0]
        # сліпа пляма (S58, «Тема» XS: провал скла шапки випав між кадрами звичайного запису — проміжок 53 мс, tone ✓, а око бачило):
        # iOS пише кадр, лише коли екран змінився, і під навантаженням губить кадри — спалах може не потрапити в запис зовсім.
        # Вікно — перехід ± 3 кадри: смуга спокою (±1,5) ковтає перший і останній малі кроки переходу, а з ними й проміжок.
        # Світ радить привести VFR до сталої частоти (PlaytestCloud, Apple QuickTime VFR flag, 04.12.2026) — не беремо: дублікати не повернуть кадр, що випав
        gaps = [(rows[k][0], rows[k + 1][0] - rows[k][0]) for k in range(max(a0, a1 - 3), min(b0 + 3, b1, len(rows) - 1)) if rows[k + 1][0] - rows[k][0] > 1.5 * med]
        if gaps:
            blind += 1
            print(f"⚠ сліпа пляма в переході {rows[a1][0]:.3f}–{rows[b0][0]:.3f} с: проміжків {len(gaps)}, найдовший {max(g for _, g in gaps) * 1000:.0f} мс о "
                  f"{max(gaps, key=lambda x: x[1])[0]:.3f} с — спалах міг випасти з запису; вирок — повільним записом ×4")
        if not tr: continue
        lo_l, hi_l, lo_b, hi_b = min(La, Lb), max(La, Lb), min(Ba, Bb), max(Ba, Bb)
        over = lambda r: max(r[4] - hi_l, lo_l - r[4], (r[5] - hi_b) * tol_l / tol_bg, (lo_b - r[5]) * tol_l / tol_bg)
        out = [r for r in tr if r[4] < lo_l - tol_l or r[4] > hi_l + tol_l or r[5] < lo_b - tol_bg or r[5] > hi_b + tol_bg]
        span, pk = f"{tr[0][0]:.3f}–{tr[-1][0]:.3f} с ({len(tr)} кадрів)", max(tr, key=over)
        if out:
            bad += 1
            print(f"✗ спалах у переході {span}: L {La:.0f} → {Lb:.0f}, B−G {Ba:.0f} → {Bb:.0f}; поза коридором {len(out)} кадрів "
                  f"{out[0][0]:.3f}–{out[-1][0]:.3f} с, пік L {pk[4]:.0f} B−G {pk[5]:.0f} (допуск ±{tol_l:g} / ±{tol_bg:g})")
        elif not quiet:
            print(f"✓ перехід {span}: L {La:.0f} → {Lb:.0f}, B−G {Ba:.0f} → {Bb:.0f} — у коридорі (найближче до межі: L {pk[4]:.0f} B−G {pk[5]:.0f})")
    print(f"─── tone: {'✗ спалахів ' + str(bad) if bad else '✓ без спалаху'} · переходів {len(pl) - 1}{f' · сліпих плям {blind} (⚠)' if blind else ''} ───")
    return (1 if bad else 0), rows

def lap_var(g):
    """Різкість: дисперсія лапласіана (4-сусідній) сірого кадру."""
    import numpy as np
    g = g.astype(np.float32); L = 4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return float(L.var())

def sharp_judge(rows, rest=150, max_share=0.3, quiet=False):
    """Ряд (t, дБ) → спокої й переходи → (rc, найбільша частка кроку за кадр, переходів). rc 2 — нема з чим судити (мало кадрів, текстури чи спокоїв)."""
    if len(rows) < 3: print("✗ кадрів у вікні нема"); return 2, 0.0, 0
    # спокій — відтинок ≥ rest мс, де різкість у смузі ±max(1, 8 %) (шум HEVC)
    pl, i = [], 0
    while i < len(rows):
        j, lo, hi = i, rows[i][1], rows[i][1]
        while j + 1 < len(rows):
            v = rows[j + 1][1]; nlo, nhi = min(lo, v), max(hi, v)
            if nhi - nlo > 1.2: break   # ±0,6 дБ — шум HEVC
            j += 1; lo, hi = nlo, nhi
        if (rows[j][0] - rows[i][0]) * 1000 >= rest: seg = rows[i:j + 1]; pl.append((i, j, sum(v for _, v in seg) / len(seg))); i = j + 1
        else: i += 1
    if not quiet: print(f"кадрів {len(rows)} · спокоїв {len(pl)}: " + " · ".join(f"{rows[a][0]:.2f}–{rows[b][0]:.2f} с різкість {v:.0f}" for a, b, v in pl))
    if pl and max(v for *_, v in pl) < 13: print(f"⚠ мало текстури в квадраті (різкість спокою ≤ {max(v for *_, v in pl):.0f} дБ) — постав квадрат на текст сторінки під підкладкою"); return 2, 0.0, 0
    if len(pl) < 2: print(f"⚠ спокоїв {len(pl)} — переходу між двома спокоями нема (вікно --from/--to, --rest)"); return 2, 0.0, 0
    bad = blind = n = 0; worst = 0.0
    dts = sorted(b[0] - a[0] for a, b in zip(rows, rows[1:])); med = dts[len(dts) // 2] if dts else 1 / 60
    for (a0, a1, va), (b0, b1, vb) in zip(pl, pl[1:]):
        tot = abs(vb - va)
        if tot < 6: continue   # < 6 дБ (різкість змінилась менш ніж учетверо) — не перехід розмиття   # різкість майже не змінилась — не перехід розмиття
        n += 1; seg = rows[a1:b0 + 1]
        steps = [(seg[k + 1][0], abs(seg[k + 1][1] - seg[k][1]), seg[k + 1][0] - seg[k][0]) for k in range(len(seg) - 1)]
        t, d, gap = max(steps, key=lambda x: x[1]); share = d / tot; worst = max(worst, share)
        gaps = [g for _, _, g in steps if g > 1.5 * med]
        if gaps: blind += 1; print(f"⚠ кадри випали в переході {seg[0][0]:.3f}–{seg[-1][0]:.3f} с (найдовший проміжок {max(gaps) * 1000:.0f} мс) — стрибок око бачить ще більшим; вирок — звичайний запис, ×4 — лише форма кривої")
        line = f"перехід {seg[0][0]:.3f}–{seg[-1][0]:.3f} с: різкість {va:.0f} → {vb:.0f} дБ, найбільший крок за кадр {share * 100:.0f} % о {t:.3f} с (межа {max_share * 100:.0f} %)"
        if share > max_share: bad += 1; print(f"✗ стрибок розмиття — {line}")
        elif not quiet: print(f"✓ {line}")
    print(f"─── sharp: {'✗ стрибків ' + str(bad) if bad else '✓ без стрибка'} · переходів розмиття {n}{f' · сліпих плям {blind} (⚠)' if blind else ''} ───")
    return (1 if bad else 0), worst, n


def cmd_sharp(path, roi, t0=None, t1=None, rest=150, max_share=0.3, csv=None, quiet=False):
    """Різкість квадрата в кожному кадрі → спокої й переходи → вирок «без стрибка розмиття» (EquipLens S59)."""
    p, s = cmd_probe(path, quiet=True)
    if roi is None: print("✗ потрібен --roi x,y,w,h — квадрат на тексті сторінки під підкладкою"); return 2, []
    import math
    raw = [(t, lap_var(f)) for t, f in iter_frames(path, p, t0, t1, ev(roi))]
    rows = [(t, 10 * math.log10(v + 1)) for t, v in raw]   # дБ: дисперсія падає в рази вже від 2 px розмиття — око бачить «у рази», не в одиницях
    if csv:
        with open(csv, "w") as fh:
            fh.write("t,var,dB\n"); [fh.write(f"{t:.3f},{r:.2f},{v:.2f}\n") for (t, v), (_, r) in zip(rows, raw)]
    rc, _, _ = sharp_judge(rows, rest, max_share, quiet)
    return rc, rows

def _crop_origin(p, roi):
    """Лівий верхній кут вирізки так само, як його округлює iter_frames (затиск у кадр, парні)."""
    x, y = max(0, min(roi[0], p["w"] - 2)), max(0, min(roi[1], p["h"] - 2))
    return x // 2 * 2, y // 2 * 2

def cmd_sharp_bands(path, areas, nb, t0=None, t1=None, rest=150, max_share=0.3, csv=None, quiet=False):
    """sharp по смугах (EquipLens S71, 💡 S70: стрибок у вузькій смузі розчиняється в середньому квадрата): кожна зона ріжеться на nb
    горизонтальних смуг, різкість кожної — свій ряд дБ, суд — той самий sharp_judge; вирок — найгірша смуга; місце смуги — % висоти зони
    (та сама одиниця, що «ряд p % уздовж маски» суддів браузера, напр. EquipLens scrim_head.js). Зони — лише над / під панеллю."""
    import io, contextlib
    p, s = cmd_probe(path, quiet=True)
    if not areas: print("✗ потрібна --area x,y,w,h (або --roi) — зона на тексті сторінки поза панеллю"); return 2, {}
    if nb < 1: print("✗ --bands ≥ 1"); return 2, {}
    for a in areas:
        if a[3] // nb < 8: print(f"✗ зона {a}: смуга {a[3] // nb} px < 8 — менше смуг або вища зона"); return 2, {}
    ux0, uy0 = min(a[0] for a in areas), min(a[1] for a in areas)
    U = (ux0, uy0, max(a[0] + a[2] for a in areas) - ux0, max(a[1] + a[3] for a in areas) - uy0)
    ox, oy = _crop_origin(p, U)
    spans = []   # (мітка, x0, x1, y0, y1 — у вирізці; y0, y1 — пікселі запису; % зони від, до)
    for ai, (x, y, w, h) in enumerate(areas, 1):
        bh = h // nb
        for k in range(nb):
            y0 = y + k * bh; y1 = y + (k + 1) * bh if k < nb - 1 else y + h
            spans.append((f"{ai}.{k + 1}", x - ox, x - ox + w, y0 - oy, y1 - oy, y0, y1, round(100 * (y0 - y) / h), round(100 * (y1 - y) / h)))
    ser = {sp[0]: [] for sp in spans}
    for t, f in iter_frames(path, p, t0, t1, U):
        for lab, x0, x1, y0, y1, *_ in spans: ser[lab].append((t, 10 * math.log10(lap_var(f[max(0, y0):y1, max(0, x0):x1]) + 1)))
    if csv:
        labs = [sp[0] for sp in spans]
        with open(csv, "w") as fh:
            fh.write("t," + ",".join(f"dB_{l}" for l in labs) + "\n")
            for i, (t, _) in enumerate(ser[labs[0]]): fh.write(f"{t:.3f}," + ",".join(f"{ser[l][i][1]:.2f}" for l in labs) + "\n")
    res = []
    for sp in spans:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): rc, worst, n = sharp_judge(ser[sp[0]], rest, max_share, quiet=True)
        res.append((sp, rc, worst, n, buf.getvalue()))
    judged = [r for r in res if r[1] in (0, 1) and r[3] > 0]
    skip = len(res) - len(judged)
    for sp, rc, worst, n, out in res:
        where = f"смуга {sp[0]} · y {sp[5]}–{sp[6]} px ({sp[7]}–{sp[8]} % зони)"
        if rc == 1: print(f"✗ {where}: найбільший крок за кадр {worst * 100:.0f} % (межа {max_share * 100:.0f} %), переходів {n}")
        elif not quiet:
            why = "мало текстури" if "мало текстури" in out else "переходу нема" if (rc == 2 or n == 0) else ""
            print(f"{'ⓘ' if why else '✓'} {where}: " + (why or f"найбільший крок {worst * 100:.0f} %, переходів {n}"))
        gap = [l for l in out.splitlines() if "кадри випали" in l]
        if gap and not quiet: print("   " + gap[0])
    if not judged: print(f"⚠ жодна з {len(res)} смуг не має переходу розмиття з текстурою — зона на тексті під підкладкою? вікно --from/--to?"); return 2, ser
    bad = sum(1 for r in judged if r[1] == 1); top = max(judged, key=lambda r: r[2])
    print(f"─── sharp смугами: {'✗ стрибків у смугах ' + str(bad) if bad else '✓ без стрибка'} з {len(judged)} · найгірша {top[0][0]} ({top[0][7]}–{top[0][8]} % зони) {top[2] * 100:.0f} %"
          f"{f' · без суду {skip} (мало текстури / переходу нема)' if skip else ''} ───")
    return (1 if bad else 0), ser

def synth_sharp(out, jump=False, band=None):
    """Запис 200×200, 60 к/с: текстура (смуги) різка → розмивається за 24 кадри до blur 2 (дно ≈ 20 дБ — як справжня підкладка 8–23 дБ) → спокій → назад. jump — перший кадр бере 85 % розмиття (як Пт1 на XS)."""
    from PIL import Image, ImageFilter
    import random
    d = pathlib.Path(tempfile.mkdtemp()); random.seed(7); base = Image.new("L", (200, 200), 40)
    px = base.load()
    for y in range(200):
        for x in range(200):
            if (y // 6) % 2 and random.random() < .6: px[x, y] = 200
    ramp = [((k + 1) / 24) for k in range(24)]
    if jump: ramp = [.85] + [.85 + .15 * (k + 1) / 23 for k in range(23)]
    seq = [0] * 40 + ramp + [1] * 40 + [1 - (k + 1) / 24 for k in range(24)] + [0] * 40
    if band:   # band=(y0, y1): у цій смузі перший кадр бере 85 % розмиття, решта кадру розмивається рівно (S71: стрибок вузької смуги)
        bseq = [0] * 40 + [.85] + [.85 + .15 * (k + 1) / 23 for k in range(23)] + [1] * 40 + [1 - (k + 1) / 24 for k in range(24)] + [0] * 40
    blur = base.filter(ImageFilter.GaussianBlur(2))
    for i, a in enumerate(seq):
        im = Image.blend(base, blur, a)
        if band: im.paste(Image.blend(base, blur, bseq[i]).crop((0, band[0], 200, band[1])), (0, band[0]))
        im.convert("RGB").save(d / f"s{i:03d}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "60", "-i", str(d / "s%03d.png"), "-pix_fmt", "yuv420p", "-crf", "18", "-c:v", "libx264", out], check=True)
    shutil.rmtree(d, ignore_errors=True)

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

def synth_jitter(out, osc=False, slide=False):
    """Запис 600×900 (DPR 3 → 200×300 CSS), 60 к/с, 0,8 с: смугасте тло прокручується (як список під пальцем), шапка-якір стоїть угорі,
    панель стоїть під нею. osc — панель смикається туди-сюди (вада «конвульсії»); slide — панель плавно з'їжджає в один бік на 40 CSS px (не вада)."""
    from PIL import Image, ImageDraw
    d = pathlib.Path(tempfile.mkdtemp()); W, H = 600, 900
    wob = [0, 0, 0, 0, 0, -12, -24, -30, 10, 25, 30, 5, -15, -20, 0, 0, 0, 0, 0, 0] * 3
    for i in range(48):
        im = Image.new("L", (W, H), 30); dr = ImageDraw.Draw(im)
        for k in range(-2, 40): yy = (k * 60 - i * 9) % (H + 120) - 60; dr.rectangle((40, yy, 560, yy + 22), fill=110 + (k * 37) % 90)   # тло їде 3 CSS px за кадр
        dr.rectangle((0, 0, W, 150), fill=50); dr.ellipse((30, 40, 120, 130), fill=220); dr.rectangle((60, 75, 90, 95), fill=40)          # шапка + знак
        py = 240 + (3 * wob[i] if osc else 0) + (min(i, 24) * 5 if slide else 0)
        dr.rounded_rectangle((30, py, 570, py + 150), 30, fill=70); dr.ellipse((60, py + 40, 110, py + 90), outline=230, width=6)
        dr.rectangle((140, py + 55, 420, py + 75), fill=200)
        im.convert("RGB").save(d / f"s{i:03d}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "60", "-i", str(d / "s%03d.png"), "-video_track_timescale", "600",
                    "-pix_fmt", "yuv420p", "-crf", "20", "-c:v", "libx264", out], check=True)
    shutil.rmtree(d, ignore_errors=True)

def synth_tone(out, flash=0, slow=1, drop=False):
    """Запис 200×200, 60 к/с: спокій темний (L ≈ 30) → перехід 10 кадрів до скла (L 42, синява) → спокій → назад за 8. slow — сповільнення
    (переходи × slow кадрів, як «Повільно ×4»); flash — кадрів спалаху наприкінці відкриття (+18 L, +13 B − G), як v3.14 Сф4 на iPhone;
    drop — спалах на дотику (на початку відкриття), і його кадри вирізано з запису зі збереженням міток часу (проміжок, як «Тема» XS S58: спалах між кадрами)."""
    from PIL import Image
    d = pathlib.Path(tempfile.mkdtemp()); A, B, F = (30, 29, 33), (42, 43, 56), (60, 60, 82)
    ramp = lambda P, Q, n: [tuple(round(a + (b - a) * (k + 1) / n) for a, b in zip(P, Q)) for k in range(n)]
    seq = [A] * 40 + ramp(A, B, 10 * slow) + [F] * (flash * slow) + [B] * 40 + ramp(B, A, 8 * slow) + [A] * 40
    if drop: seq = [A] * 40 + [F] * (flash * slow) + ramp(A, B, 10 * slow) + [B] * 40 + ramp(B, A, 8 * slow) + [A] * 40   # спалах на дотику — як провал скла шапки S58
    for i, c in enumerate(seq): Image.new("RGB", (200, 200), c).save(d / f"s{i:03d}.png")
    full = str(d / "full.mp4") if drop else out
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "60", "-i", str(d / "s%03d.png"), "-video_track_timescale", "600",
                    "-pix_fmt", "yuv420p", "-crf", "20", "-c:v", "libx264", full], check=True)
    if drop:
        a = 40; b = a + flash * slow - 1
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", full, "-vf", f"select='not(between(n,{a},{b}))'", "-fps_mode", "passthrough",
                        "-video_track_timescale", "600", "-pix_fmt", "yuv420p", "-crf", "20", "-c:v", "libx264", out], check=True)
    shutil.rmtree(d, ignore_errors=True)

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
    # 4б · плитка «кожен кадр» (S72): кількість плиток ≡ кадрам вікна, номер кадру в підписі; зуб — крок 2 дає вдвічі менше
    p4, _ = cmd_probe(v, quiet=True); nall = sum(1 for _ in iter_frames(v, p4, 0.1, 0.4, (0, 0, 64, 64)))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): cmd_sheet(v, sh, 0.1, 0.4, (0, 0, 1170, 360), every=1, gain=2)
    o1 = buf.getvalue(); buf = io.StringIO()
    with contextlib.redirect_stdout(buf): cmd_sheet(v, sh, 0.1, 0.4, (0, 0, 1170, 360), every=2)
    o2 = buf.getvalue(); good4b = f"{nall} кадрів із {nall} (кожен 1-й" in o1 and f"{(nall + 1) // 2} кадрів із {nall} (кожен 2-й" in o2
    print(f"{'✓' if good4b else '✗'} плитка «кожен кадр»: вікна {nall} кадрів → {o1.strip()[2:40]} · крок 2 → {o2.strip()[2:24]}"); ok &= good4b
    # 4в · підсилення — одне на аркуш (S73): тло двох однакових плиток, одна з темною плямою, після підсилення однакове; зуб — старе «мінімум плитки» дає різне;
    #      світла плитка (230 з деталлю 215) не пересвічується в біле
    import numpy as np
    A = np.full((20, 20, 3), 40, np.uint8); B = A.copy(); B[0, 0] = 0; g = gain_map([A, B], 2)
    old = lambda a: np.clip((a.astype(np.int16) - int(a.min())) * 2, 0, 255)
    same = abs(float(g(A)[5:, 5:].mean()) - float(g(B)[5:, 5:].mean())) < 0.5; tooth = abs(float(old(A)[5:, 5:].mean()) - float(old(B)[5:, 5:].mean())) > 10
    Lt = np.full((20, 20, 3), 230, np.uint8); Lt[8:12, 8:12] = 215; gl = gain_map([Lt], 2)(Lt); light = float(gl[10, 10, 0]) < 240 and float(gl[0, 0, 0]) > 200
    good4c = same and tooth and light
    print(f"{'✓' if good4c else '✗'} підсилення одне на аркуш: тло плиток рівне ({'так' if same else 'ні'}) · зуб «мінімум плитки» — {'ЗЛОВИВ' if tooth else 'ПРОПУСТИВ'} · світла не біла ({'так' if light else 'ні'})"); ok &= good4c
    # 5 · «смуга-тремтіння»: панель стоїть, тло їде — ✓ (прокрутка не тремтіння); плавний виїзд в один бік — ✓; смикання — ✗
    ref, anc = (0.0, 50, 230, 400, 120), (0.0, 20, 30, 110, 110)
    res = {}
    for k, kw in (("still", {}), ("slide", {"slide": True}), ("osc", {"osc": True})):
        v5 = os.path.join(d, f"j_{k}.mp4"); synth_jitter(v5, **kw); buf = io.StringIO()
        with contextlib.redirect_stdout(buf): rc5, _ = cmd_jitter(v5, ref, anc, dpr=3)
        res[k] = (rc5, buf.getvalue())
    good5 = res["still"][0] == 0 and res["slide"][0] == 0
    print(f"{'✓' if good5 else '✗'} jitter без хибного ✗: тло прокручується — rc {res['still'][0]}, плавний виїзд 40 px — rc {res['slide'][0]}"); ok &= good5
    caught5 = res["osc"][0] == 1 and "✗ тремтіння" in res["osc"][1]
    print(f"{'✓' if caught5 else '✗'} зуб «панель смикається» (±30 CSS px): {'ЗЛОВИВ' if caught5 else 'ПРОПУСТИВ'}"); ok &= caught5
    if not (good5 and caught5): print("".join(v[1] for v in res.values())[:900])
    # 6 · «вирок кольору» (A130): плавний перехід і він же ×4 — ✓; спалах 4 кадри — ✗; він же ×4 (16 кадрів — ще не «спокій» 400 мс) — ✗
    res = {}
    for k, kw in (("clean", {}), ("slowclean", {"slow": 4}), ("flash", {"flash": 4}), ("slow", {"flash": 4, "slow": 4})):
        v6 = os.path.join(d, f"t_{k}.mp4"); synth_tone(v6, **kw); buf = io.StringIO()
        with contextlib.redirect_stdout(buf): rc6, _ = cmd_tone(v6, (40, 40, 120, 120))
        res[k] = (rc6, buf.getvalue())
    good6 = res["clean"][0] == 0 and res["slowclean"][0] == 0
    print(f"{'✓' if good6 else '✗'} tone без хибного ✗: плавний перехід — rc {res['clean'][0]}, він же ×4 — rc {res['slowclean'][0]}"); ok &= good6
    caught6 = res["flash"][0] == 1 and res["slow"][0] == 1
    print(f"{'✓' if caught6 else '✗'} зуб «спалах скла 4 кадри» і він же ×4: {'ЗЛОВИВ' if caught6 else 'ПРОПУСТИВ'} (rc {res['flash'][0]} · {res['slow'][0]})"); ok &= caught6
    if not (good6 and caught6): print("".join(v[1] for v in res.values())[:1500])
    # 7 · сліпа пляма: спалах 3 кадри вирізано з запису (проміжок 67 мс) — колір ✓, але ⚠ «сліпа пляма»; чистий перехід — без неї
    v7 = os.path.join(d, "t_blind.mp4"); synth_tone(v7, flash=3, drop=True); buf = io.StringIO()
    with contextlib.redirect_stdout(buf): rc7, _ = cmd_tone(v7, (40, 40, 120, 120))
    b7, c7 = "сліпа пляма" in buf.getvalue(), "сліпа пляма" in res["clean"][1] or "сліпа пляма" in res["slowclean"][1]
    print(f"{'✓' if b7 and not c7 else '✗'} сліпа пляма: спалах між кадрами — {'ПОЗНАЧИВ' if b7 else 'ПРОПУСТИВ'} (rc {rc7}) · на чистих — {'хибна' if c7 else 'нема'}"); ok &= b7 and not c7
    if not b7 or c7: print(buf.getvalue()[:900])
    # 8 · різкість (S59): рівне розмиття за 24 кадри — ✓; перший кадр бере 85 % — ✗
    res = {}
    for k, kw in (("even", {}), ("jump", {"jump": True})):
        v8 = os.path.join(d, f"s_{k}.mp4"); synth_sharp(v8, **kw); buf = io.StringIO()
        with contextlib.redirect_stdout(buf): rc8, _ = cmd_sharp(v8, (20, 20, 160, 160))
        res[k] = (rc8, buf.getvalue())
    g8, c8 = res["even"][0] == 0 and "переходів розмиття 2" in res["even"][1], res["jump"][0] == 1
    print(f"{'✓' if g8 else '✗'} sharp без хибного ✗: рівне розмиття і назад — rc {res['even'][0]}"); ok &= g8
    print(f"{'✓' if c8 else '✗'} зуб «розмиття бац» (85 % за кадр): {'ЗЛОВИВ' if c8 else 'ПРОПУСТИВ'} (rc {res['jump'][0]})"); ok &= c8
    if not (g8 and c8): print("".join(v[1] for v in res.values())[:1200])
    # 8б · sharp смугами (S71): стрибок лише в смузі 20–60 px (≈ чверть зони 20–180) — квадрат цілком розчиняє його, смуги ловлять; рівне — без хибного ✗
    vb = os.path.join(d, "s_band.mp4"); synth_sharp(vb, band=(20, 60)); buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rcw, _ = cmd_sharp(vb, (20, 20, 160, 160)); rcb, _ = cmd_sharp_bands(vb, [(20, 20, 160, 160)], 4)
        rce, _ = cmd_sharp_bands(os.path.join(d, "s_even.mp4"), [(20, 20, 160, 160)], 4)
    ob = buf.getvalue(); cb = rcb == 1 and "✗ смуга 1.1" in ob and "✗ смуга 1.3" not in ob; gb = rce == 0
    print(f"{'✓' if gb else '✗'} sharp смугами без хибного ✗: рівне розмиття, 4 смуги — rc {rce}"); ok &= gb
    print(f"{'✓' if cb else '✗'} зуб «стрибок вузької смуги»: смуги {'ЗЛОВИЛИ (смуга 1.1)' if cb else 'ПРОПУСТИЛИ'} (rc {rcb}) · квадрат цілком — rc {rcw} ({'пропустив — тому й смуги' if rcw == 0 else 'теж зловив'})"); ok &= cb
    if not (gb and cb): print(ob[:1500])
    # tone --anchor (EquipLens PRO15-1 → ядро, 06.12): дрейф руки ±6 px, якір веде латки; без спалаху — ✓, спалах +12 — ✗
    ra = []
    for fl in (0, 12):
        v9 = os.path.join(d, f"a_{fl}.mp4"); synth_anchor(v9, fl); buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ra.append(tone_anchor_judge(tone_anchor_measure(v9, (0, 144, 30, 40, 30), {"pill": (30, 46, 30, 18), "body": (88, 46, 30, 18)}), "body", 4.0))
    g9, c9 = ra[0] == 0, ra[1] > 0
    print(f"{'✓' if g9 else '✗'} tone --anchor без хибного ✗: рука дрейфує ±6 px, спалаху нема — вад {ra[0]}"); ok &= g9
    print(f"{'✓' if c9 else '✗'} зуб tone --anchor «спалах +12 під рукою»: {'ЗЛОВИВ' if c9 else 'ПРОПУСТИВ'} (DF_INJECT=anchor — суддя сліпий)"); ok &= c9
    # gloss (S81 💡 → S82): куля падає, блік у кожному кадрі — ✓; блік зник у кадрах 12–14 — ✗ з цими кадрами (DF_INJECT=gloss — суддя сліпий)
    rg = {}
    for k, mt in (("ok", ()), ("matte", (12, 13, 14))):
        vg = os.path.join(d, f"g_{k}.mp4"); synth_gloss(vg, mt); buf = io.StringIO()
        with contextlib.redirect_stdout(buf): rcg, rowsg = cmd_gloss(vg, (0.0, 255, 105, 90, 90), quiet=True)
        rg[k] = (rcg, buf.getvalue())
    gg, cg = rg["ok"][0] == 0, rg["matte"][0] == 1 and "матова куля в 3 кадрах" in rg["matte"][1]
    print(f"{'✓' if gg else '✗'} gloss без хибного ✗: куля падає, блік у кожному кадрі — rc {rg['ok'][0]}"); ok &= gg
    print(f"{'✓' if cg else '✗'} зуб «куля матова 3 кадри»: {'ЗЛОВИВ' if cg else 'ПРОПУСТИВ'} (rc {rg['matte'][0]})"); ok &= cg
    if not (gg and cg): print("".join(v[1] for v in rg.values())[:1200])
    shutil.rmtree(d, ignore_errors=True)
    ts, *seqs = synth_flash(); g, b, z = (flash_find(ts, x) for x in seqs); fine = not g and not z and len(b) == 1 and abs(b[0]["t"] - .8) < .02 and b[0]["box"] == (1, 6, 11, 7); ok = ok and fine
    print(("✓" if fine else "✗") + f" flash: рух і зміна стану — тиша ({len(g)} · {len(z)}), тінь після зупинки — спіймано {[(round(x['t'], 2), x['ms'], x['box']) for x in b]}")
    print("selftest ✓" if ok else "selftest ✗"); return 0 if ok else 1

def gloss_score(img):
    """Блік у вирізці кулі: p99 яскравості мінус медіана — у вписаному колі (кути вирізки — тло, не куля).
    Перцентиль, не максимум: один гарячий піксель шуму кодека не робить кулю глянцевою (той самий прийом — k-й перцентиль maxRGB
    у метаданих HDR-відео, image-ppubs.uspto.gov 10659745; міра «скільки бліку в кадрі» — researchrepository.wvu.edu etd/5722, 15.12.2026)."""
    import numpy as np
    h, w = img.shape; yy, xx = np.ogrid[:h, :w]
    m = ((yy - (h - 1) / 2) / (h / 2)) ** 2 + ((xx - (w - 1) / 2) / (w / 2)) ** 2 <= 1.0
    v = img[m].astype(np.float64)
    return float(np.percentile(v, 99) - np.median(v)) if v.size else 0.0

def cmd_gloss(path, ref, roi=None, t0=None, t1=None, matte=0.5, csv=None, dpr=None, quiet=False):
    """Режим «gloss» (EquipLens S81 💡, Konst «приймаю з підсиленням»; S82): куля (крапля) у КОЖНОМУ кадрі запису — де вона (шаблон --ref,
    нормована кореляція, як track) і чи має блік: gloss_score у колі вирізки на знайденому місці. Суд — відносний, як sharp: кадр «матовий»,
    коли блік < matte × медіани бліку всього вікна (типово 0,5). Абсолютних порогів нема — сцена й тема різні. ✗ — є матові кадри (час і числа);
    ⚠ — збіг < 0,8 (кулю втрачено: кадр не судиться)."""
    import numpy as np
    p, s = cmd_probe(path, dpr, quiet)
    if not s: return 2, []
    dpr = p["dpr"]; ref, roi = ev(ref), ev(roi)
    T, rx, ry, rw, rh = ref
    T = min(p["ts"], key=lambda t: abs(t - T))
    tf, _ = frames(path, p, T, T, (int(rx), int(ry), int(rw), int(rh)))
    if not len(tf): print(f"✗ шаблон: кадру в {T} с нема"); return 2, []
    tpl = tf[0]; roi = roi or (0, 0, p["w"], p["h"]); rows = []
    for t, f in iter_frames(path, p, t0, t1, roi):
        y, x, v = ncc(f, tpl); yi, xi = int(round(y)), int(round(x))
        crop = f[max(0, yi):yi + int(rh), max(0, xi):xi + int(rw)]
        rows.append((t, (roi[0] + x + rw / 2) / dpr, (roi[1] + y + rh / 2) / dpr, v, gloss_score(crop) if crop.size else 0.0))
    if csv:
        with open(csv, "w") as fh:
            fh.write("t_ms,x_css,y_css,score,gloss\n")
            for r in rows: fh.write(f"{r[0]*1000:.1f},{r[1]:.2f},{r[2]:.2f},{r[3]:.4f},{r[4]:.2f}\n")
    good = [r for r in rows if r[3] >= 0.8]; lost = len(rows) - len(good)
    if not good: print("✗ gloss: кулю не знайдено в жодному кадрі (збіг < 0,8) — інший --ref"); return 2, rows
    med = float(np.median([r[4] for r in good])); cut = matte * med
    bad = [r for r in good if r[4] < cut]
    print(f"ⓘ gloss: кадрів {len(rows)} · судиться {len(good)} · блік (p99 − медіана) медіана {med:.1f} · межа матового {cut:.1f} (× {matte})")
    if lost: print(f"⚠ кулю втрачено в {lost} кадрах (збіг < 0,8) — там блік не судився")
    if bad:
        print(f"✗ матова куля в {len(bad)} кадрах:")
        for r in bad[:12]: print(f"   {r[0]*1000:7.1f} мс  блік {r[4]:5.1f}  місце ({r[1]:.1f}, {r[2]:.1f}) CSS px  збіг {r[3]:.3f}")
        return 1, rows
    print(f"✓ блік є в кожному з {len(good)} кадрів (мін {min(r[4] for r in good):.1f} ≥ {cut:.1f})")
    return 0, rows

def synth_gloss(out, matte=()):
    """Запис 600×900, 60 к/с, 0,6 с: сіра куля (Ø 90 px) падає згори вниз; на кулі — блік (біла пляма). matte — кадри без бліку (вада)."""
    from PIL import Image, ImageDraw
    d = pathlib.Path(tempfile.mkdtemp()); W, H = 600, 900
    for i in range(36):
        im = Image.new("L", (W, H), 40); dr = ImageDraw.Draw(im); cy = 150 + i * 15
        dr.ellipse((255, cy - 45, 345, cy + 45), fill=120)
        if i not in matte: dr.ellipse((278, cy - 30, 300, cy - 12), fill=245)
        im.convert("RGB").save(d / f"g{i:03d}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "60", "-i", str(d / "g%03d.png"), "-video_track_timescale", "600",
                    "-pix_fmt", "yuv420p", "-crf", "18", "-c:v", "libx264", out], check=True)
    shutil.rmtree(d, ignore_errors=True)

def tone_anchor_measure(video, anchor, patches, t0=None, t1=None):
    """tone --anchor (перенесено з EquipLens:lens/shots/PRO15-1/flash_pro15.py, REV-7 §5-б п.6, 06.12.2026 — правило «прилад двох
    продуктів → ядро», варіант А): запис камерою з рук — якір (шаблон) шукається в КОЖНОМУ кадрі (ncc) у вікні ± розмір якоря, латки
    їдуть за ним; у латці — середній G (яскравість) і B − G (відтінок фону крізь скло). Практика: шаблон області в кожному кадрі
    (патент Ford US 12 114 080 «Display screen flicker detection», patents.justia.com/patent/12114080, 06.12.2026); Фур'є — ні:
    шукаємо один викид, не частоту."""
    p, _ = cmd_probe(video, None, True)
    T, ax, ay, aw, ah = anchor; T = min(p['ts'], key=lambda t: abs(t - T))
    tpl = frames(video, p, T, T, (int(ax), int(ay), int(aw), int(ah)))[0][0]
    m = int(max(aw, ah)); R = (max(0, int(ax) - m), max(0, int(ay) - m), int(aw) + 2 * m, int(ah) + 2 * m)
    rows = []
    for t, f in iter_frames(video, p, t0, t1, None, gray=False):
        g = f[R[1]:R[1] + R[3], R[0]:R[0] + R[2], 1].astype(float)
        y, x, v = ncc(g, tpl); dx, dy = R[0] + x - ax, R[1] + y - ay
        row = {'t': t, 'dx': dx, 'dy': dy, 'ncc': v}
        for k, (px, py, pw, ph) in patches.items():
            X, Y = int(round(px + dx)), int(round(py + dy))
            c = f[Y:Y + int(ph), X:X + int(pw)].reshape(-1, 3).astype(float).mean(0)
            row[k] = (c[1], c[2] - c[1])
        rows.append(row)
    return rows

def tone_anchor_judge(rows, ref, tol=4.0):
    """Вирок «спалах»: різниця «латка − свідок» злітає над рівнем і «до», і «після» (медіани перших / останніх 0,5 с) більш ніж на tol
    і повертається → ✗ з моментом і піввисотою. Свідок у тому ж кадрі гасить світло кімнати й експозицію камери. Якір губиться
    (збіг < 0,8) → ⚠ і лічиться: латки могли з'їхати. → кількість вад."""
    import statistics
    t = [r['t'] for r in rows]; bad = 0; lo = min(r['ncc'] for r in rows)
    print(f'ⓘ кадрів {len(rows)} · якір: найменший збіг {lo:.3f} · рука: dx {min(r["dx"] for r in rows):+.1f}…{max(r["dx"] for r in rows):+.1f}, '
          f'dy {min(r["dy"] for r in rows):+.1f}…{max(r["dy"] for r in rows):+.1f} px')
    if lo < 0.8: print("⚠ якір губиться (збіг < 0,8) — латки могли з'їхати"); bad += 1
    for k in rows[0]:
        if k in ('t', 'dx', 'dy', 'ncc', ref): continue
        d = [r[k][0] - r[ref][0] for r in rows]; bg = [r[k][1] for r in rows]
        w = lambda a, b: [d[i] for i in range(len(d)) if a <= t[i] <= b]
        pre = statistics.median(w(t[0], t[0] + 0.5)); post = statistics.median(w(t[-1] - 0.5, t[-1]))
        i = max(range(len(d)), key=lambda j: d[j]); ex = d[i] - max(pre, post)
        bg0 = statistics.median([bg[j] for j in range(len(bg)) if t[j] <= t[0] + 0.5])
        line = (f'{k} − {ref}: до {pre:+.1f} · пік {d[i]:+.1f} у {t[i]:.3f} с · після {post:+.1f} → викид {ex:+.1f} (допуск {tol}) · '
                f'відтінок B − G до {bg0:.1f}, у піку {bg[i]:.1f}')
        if os.environ.get('DF_INJECT') != 'anchor' and ex > tol and d[i] - post > tol:
            half = [t[j] for j in range(len(d)) if d[j] - max(pre, post) > ex / 2]
            print(f'✗ {line} · спалах: на піввисоті {half[0]:.3f}–{half[-1]:.3f} с ({(half[-1] - half[0]) * 1000:.0f} мс відео)'); bad += 1
        else: print(f'✓ {line}')
    return bad

def synth_anchor(out, flash):
    """240×160, 30 к/с, 3 с: текстурний якір, «пігулка» і «тіло»; кадр дрейфує по колу ±6 px (рука); спалах — пігулка +flash у 1,0–1,4 с."""
    import numpy as np
    rng = np.random.default_rng(7); W, H = 240, 160
    base = np.full((H + 20, W + 20, 3), (150, 140, 200), np.uint8)
    base[40:70, 160:200] = rng.integers(0, 255, (30, 40, 1), dtype=np.uint8)
    base[50:80, 40:90] = (180, 178, 230); base[50:80, 100:140] = (170, 168, 225)
    pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                           '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(90):
        t = n / 30; f = base.copy()
        if flash and 1.0 <= t <= 1.4: f[50:80, 40:90] = np.clip(f[50:80, 40:90].astype(int) + flash, 0, 255)
        ox, oy = int(10 + 6 * np.cos(t * 2)), int(10 + 6 * np.sin(t * 2))
        pr.stdin.write(np.ascontiguousarray(f[oy:oy + H, ox:ox + W]).tobytes())
    pr.stdin.close(); pr.wait()

# ---------- flash: спокій → мигнуло → те саме (Konst, Світло УЗ 25.12.2026: «навчи машину ловити такі вади») ----------
# Світ (25.12.2026): SSIM сусідніх кадрів міряє затримки, не спалахи (arxiv.org/abs/2502.04202, 2508.01337); Android Flicker читає трасу системи, не запис — свого правила «змінилось і повернулось» не знайдено.
def flash_find(ts, cells, calm=0.04, back=0.5, jump=14.0, same=4.0, need=6):
    """cells — [кадр, ряд, стовпець], середня яскравість клітинки. Весь екран стояв ≥ calm с (тож рух повз — не спалах), шматок різко змінився й за ≤ back с повернувся до того самого."""
    import numpy as np
    c = np.asarray(cells, float); out = []; n = len(ts); busy = -1
    moved = np.r_[1.0, (np.abs(np.diff(c, axis=0)) > 2).mean(axis=(1, 2))]
    for i in range(1, n):
        if i <= busy or moved[i] == 0: continue
        k = i - 1
        while k > 0 and moved[k] < .01: k -= 1
        if ts[i] - ts[k] < calm: continue
        end = i
        while end + 1 < n and ts[end + 1] - ts[i] <= back: end += 1
        away = np.abs(c[i:end + 1] - c[i - 1]); hit = (away.max(axis=0) > jump) & (away[-1] < same)
        if hit.sum() < need or (away[-1] > jump).mean() > .02: continue   # чимало не повернулось — зміна стану, не спалах
        r, q = np.where(hit); last = max(j for j in range(len(away)) if (away[j][hit] > same).any())
        out.append(dict(t=ts[i], ms=round((ts[min(i + last + 1, n - 1)] - ts[i]) * 1000), cells=int(hit.sum()), box=(int(q.min()), int(r.min()), int(q.max()) + 1, int(r.max()) + 1), peak=round(float(away.max(axis=0)[hit].max())))); busy = i + last
    return out

def cmd_flash(path, t0=None, t1=None):
    import numpy as np
    need(); q = lambda *x: subprocess.check_output(x); W, G = 222, 6
    w, h = map(int, q("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path).decode().strip().strip(",").split(",")[:2]); H = round(W * h / w)
    pts = sorted(float(x) for x in q("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", path).decode().replace(",", "").split())
    raw = np.frombuffer(q("ffmpeg", "-v", "error", "-i", path, "-vsync", "0", "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"), np.uint8).reshape(-1, H, W)
    m = min(len(raw), len(pts)); c = raw[:m, :H // G * G, :W // G * G].reshape(m, H // G, G, W // G, G).mean(axis=(2, 4))
    keep = [i for i in range(m) if (t0 is None or pts[i] >= t0) and (t1 is None or pts[i] <= t1)]; found = flash_find([pts[i] for i in keep], c[keep]); k = 375 / W * G
    for x in found: a, b, r, z = x["box"]; print(f"✗ спалах {x['t']:.2f} с · {x['ms']} мс · x {a*k:.0f}–{r*k:.0f}, y {b*k:.0f}–{z*k:.0f} (екран 375 pt завширшки) · перепад {x['peak']} з 255")
    print(f"─── flash: ✗ {len(found)} · кадрів {len(keep)} · підсвітка натиснутої кнопки потрапляє сюди теж — суди очима ───"); return found

def synth_flash():   # числа, без відео: шторка їде й стає · те саме й тінь після зупинки · зміна стану, що не повернулась
    import numpy as np
    ts = [i / 60 for i in range(90)]; good = np.full((90, 20, 12), 40.0)
    for i in range(90): y = max(4, 16 - i // 3); good[i, y:y + 3, 1:11] = 200
    bad, state = good.copy(), good.copy(); state[48:, 6, 1:11] = 90
    for j, d in enumerate([110, 95, 70, 45, 25, 10]): bad[48 + j, 6, 1:11] -= d
    return ts, good, bad, state

def parse_box(s): return tuple(float(v) if i == 0 and s.count(",") == 4 else int(float(v)) for i, v in enumerate(s.split(",")))

def main(a):
    if not a or a[0] in ("-h", "--help"): print(__doc__ or open(__file__).read().split("import sys")[0]); return 0
    need()
    if a[0] == "selftest": return selftest()
    if a[0] == "flash": o = lambda k: float(a[a.index(k) + 1]) if k in a else None; return 1 if cmd_flash(a[1], o("--from"), o("--to")) else 0
    opt = {}; pos = []; i = 1
    while i < len(a):
        if a[i].startswith("--"): opt[a[i][2:]] = a[i + 1]; i += 2
        else: pos.append(a[i]); i += 1
    f = lambda k: float(opt[k]) if k in opt else None
    roi = tuple(int(v) for v in opt["roi"].split(",")) if "roi" in opt else None
    dpr = f("dpr")
    if "css-w" in opt and not dpr:   # ширина екрана в CSS px — DPR з файла (запис зменшено)
        pr0 = probe(pos[0]); dpr = min(pr0["w"], pr0["h"]) / float(opt["css-w"])
    if a[0] == "probe": p, s = cmd_probe(pos[0], dpr); return 0 if s else 2
    if a[0] == "jitter":
        r = opt["ref"].split(","); ref = (float(r[0]), *[int(float(v)) for v in r[1:]]); an = None
        if "anchor" in opt: r = opt["anchor"].split(","); an = (float(r[0]), *[int(float(v)) for v in r[1:]])
        rc, _ = cmd_jitter(pos[0], ref, an, f("from"), f("to"), f("tol") or 1.0, int(opt.get("max-rev", 2)), opt.get("csv"), opt.get("strip"), dpr); return rc
    if a[0] == "tone" and "anchor" in opt:   # tone --anchor: запис камерою з рук (EquipLens PRO15-1 → ядро 06.12)
        pt = {}
        for j in range(len(a) - 1):
            if a[j] == "--patch": n, b = a[j + 1].split("=", 1); pt[n] = tuple(float(v) for v in b.split(","))
        an = tuple(float(v) for v in opt["anchor"].split(","))
        if opt.get("ref") not in pt or len(pt) < 2: print("tone --anchor: треба --ref і ще хоч одна --patch назва=x,y,w,h"); return 2
        rows = tone_anchor_measure(pos[0], an, pt, f("from"), f("to"))
        if "csv" in opt:
            with open(opt["csv"], "w") as fh:
                fh.write("t_ms,dx,dy,ncc," + ",".join(f"{k}_G,{k}_BG" for k in pt) + "\n")
                for r in rows: fh.write(f'{r["t"]*1000:.1f},{r["dx"]:.2f},{r["dy"]:.2f},{r["ncc"]:.4f},' + ",".join(f"{r[k][0]:.2f},{r[k][1]:.2f}" for k in pt) + "\n")
        return 1 if tone_anchor_judge(rows, opt["ref"], f("tol") or 4.0) else 0
    if a[0] == "tone":
        rc, _ = cmd_tone(pos[0], roi, f("from"), f("to"), f("rest") or 400, f("tol-l") or 6.0, f("tol-bg") or 4.0, opt.get("csv")); return rc
    if a[0] == "sharp" and ("bands" in opt or "area" in opt):   # sharp по смугах (EquipLens S71): --area можна кілька — над і під панеллю
        areas = [tuple(int(float(v)) for v in a[j + 1].split(",")) for j in range(len(a) - 1) if a[j] == "--area"] or ([roi] if roi else [])
        rc, _ = cmd_sharp_bands(pos[0], areas, int(opt.get("bands", 1)), f("from"), f("to"), f("rest") or 150, f("max-share") or 0.3, opt.get("csv")); return rc
    if a[0] == "sharp":
        rc, _ = cmd_sharp(pos[0], roi, f("from"), f("to"), f("rest") or 150, f("max-share") or 0.3, opt.get("csv")); return rc
    if a[0] == "sheet": return cmd_sheet(pos[0], pos[1], f("from"), f("to"), roi, int(opt.get("n", 12)), int(opt["every"]) if "every" in opt else None, float(opt["gain"]) if "gain" in opt else None, int(opt["cols"]) if "cols" in opt else None, int(opt.get("tw", 360)))
    if a[0] == "gloss":   # S82: блік кулі в кожному кадрі (EquipLens S81 💡)
        r = opt["ref"].split(","); ref = (float(r[0]), *[int(float(v)) for v in r[1:]])
        rc, _ = cmd_gloss(pos[0], ref, roi, f("from"), f("to"), f("matte") or 0.5, opt.get("csv"), dpr); return rc
    if a[0] == "track":
        r = opt["ref"].split(","); ref = (float(r[0]), *[int(float(v)) for v in r[1:]])
        rc, _ = cmd_track(pos[0], ref, roi, f("from"), f("to"), f("still"), f("tol") or 0.5, opt.get("csv"), dpr); return rc
    print(f"✗ невідома команда {a[0]}"); return 2

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
