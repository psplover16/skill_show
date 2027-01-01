#!/usr/bin/env python3
"""岩甲地龍 v2: skill 震波特效重做 (程序多層) + attack 連貫姿勢表後製.
idle/move-a/death 不動. skill 本體不動, 只換特效.
"""
import math, os, json, csv, random, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

ROOT = os.path.expanduser('~/workspace/skill-show-20270102/task3-dragon-rock-armor')
ACT = os.path.join(ROOT, 'actions')
YF = os.path.expanduser('~/workspace/your_files')
CELL = 384
MAGENTA = (255, 0, 255, 255)
rng = random.Random(20270102)

# ---------- helpers ----------
def margins(im):
    a = np.array(im)[:, :, 3]
    ys, xs = np.where(a > 10)
    if len(xs) == 0:
        return None
    return [int(xs.min()), int(ys.min()), int(im.width - 1 - xs.max()), int(im.height - 1 - ys.max())]

def save_atlas(cells, path):
    atlas = Image.new('RGBA', (CELL * len(cells), CELL), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        atlas.alpha_composite(c, (i * CELL, 0))
    atlas.save(path)
    q = atlas.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
    qpath = path.replace('.png', '-quantized.png')
    q.save(qpath)
    return path, qpath

def save_gif(cells, path, ms, bg=MAGENTA):
    frames = []
    for c in cells:
        f = Image.new('RGBA', (CELL, CELL), bg)
        f.alpha_composite(c)
        frames.append(f.convert('RGB'))
    frames[0].save(path, save_all=True, append_images=frames[1:],
                   duration=ms, loop=0, optimize=True)

def contact_sheet(cells, path, labels, bg=MAGENTA):
    cols, rows = 4, 4
    sheet = Image.new('RGB', (cols * CELL, rows * (CELL + 28)), bg[:3])
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
    except Exception:
        font = ImageFont.load_default()
    for i, c in enumerate(cells):
        x, y = (i % cols) * CELL, (i // cols) * (CELL + 28)
        d.rectangle([x, y, x + 190, y + 28], fill=(0, 0, 0))
        d.text((x + 6, y + 4), labels[i], fill=(255, 255, 255), font=font)
        cell = Image.new('RGBA', (CELL, CELL), bg)
        cell.alpha_composite(c)
        sheet.paste(cell.convert('RGB'), (x, y + 28))
    sheet.save(path, quality=90)

def key_magenta(im):
    """洋紅去背 + despill -> RGBA"""
    arr = np.array(im.convert('RGB')).astype(np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    # magenta-ness: min(r,b)-g
    m = np.minimum(r, b) - g
    alpha = np.clip(1.0 - (m - 18) / 90.0, 0, 1)
    # despill: pull r,b toward g where magenta fringe
    spill = np.clip((m - 10) / 160.0, 0, 1) * (alpha < 1)
    arr[:, :, 0] = r - spill * np.maximum(r - g, 0) * 0.85
    arr[:, :, 2] = b - spill * np.maximum(b - g, 0) * 0.85
    out = np.dstack([np.clip(arr, 0, 255), alpha * 255]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')

def sharpen(im):
    rgb = im.convert('RGB').filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=1))
    out = rgb.convert('RGBA')
    out.putalpha(im.split()[3])
    return out

# ---------- skill effect v2 ----------
SS = 3  # supersample
CX, CY = 205, 367  # contact center (front feet), ground baseline 374

# seeded scene elements (fixed across frames)
CRACKS = []
for i in range(12):
    ang = rng.uniform(0, 2 * math.pi)
    # bias cracks left/right along ground, few toward viewer
    CRACKS.append(dict(ang=ang, length=rng.uniform(0.55, 1.0),
                       jag=[rng.uniform(-0.16, 0.16) for _ in range(7)],
                       width=rng.uniform(0.7, 1.25),
                       branch=rng.random() < 0.55,
                       b_ang=rng.uniform(-0.7, 0.7), b_at=rng.uniform(0.4, 0.7)))
DEBRIS = []
for i in range(64):
    side = rng.choice([-1, 1])
    DEBRIS.append(dict(
        x0=CX + rng.gauss(0, 26), vx=side * rng.uniform(18, 128) * rng.choice([1, 1, 0.45]),
        vy=-rng.uniform(85, 255), size=rng.uniform(3.0, 11.0),
        rot=rng.uniform(0, 6.28), vr=rng.uniform(-6, 6),
        shade=rng.uniform(0.75, 1.2), delay=rng.choice([0, 0, 0, 0.12])))
SLABS = []
for i in range(8):
    SLABS.append(dict(dx=rng.uniform(-118, 118), w=rng.uniform(20, 46),
                      h=rng.uniform(18, 40), tilt=rng.uniform(-0.5, 0.5),
                      shade=rng.uniform(0.8, 1.15), delay=rng.uniform(0, 0.25)))
DUST = []
for i in range(80):
    DUST.append(dict(ang=rng.uniform(0, 2 * math.pi), rad=rng.uniform(0.55, 1.05),
                     size=rng.uniform(9, 30), a=rng.uniform(0.5, 1.0),
                     rise=rng.uniform(0, 16)))
SMOKE = []
for i in range(30):
    SMOKE.append(dict(dx=rng.gauss(0, 55), dy=rng.uniform(-4, 8),
                      size=rng.uniform(16, 42), a=rng.uniform(0.4, 1.0),
                      vx=rng.uniform(-14, 14), rise=rng.uniform(14, 44)))

def ease_out(p):
    return 1 - (1 - p) ** 3

def effect_frame(frame):
    """frame 1..16, contact=10"""
    W = CELL * SS
    img = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    if frame < 8:
        return img.resize((CELL, CELL), Image.LANCZOS)
    cx, cy = CX * SS, CY * SS
    if frame in (8, 9):  # 蓄力微塵
        layer = Image.new('RGBA', (W, W), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        n = 7 if frame == 8 else 13
        for i in range(n):
            r = random.Random(frame * 100 + i)
            x = cx + r.gauss(0, 34 * SS); y = cy + r.uniform(-3, 5) * SS
            s = r.uniform(6, 15) * SS
            d.ellipse([x - s, y - s * 0.32, x + s, y + s * 0.32],
                      fill=(196, 164, 118, 34 if frame == 8 else 52))
        layer = layer.filter(ImageFilter.GaussianBlur(6 * SS))
        img.alpha_composite(layer)
        return img.resize((CELL, CELL), Image.LANCZOS)

    t = frame - 10            # 0..6
    p = t / 6.0               # progress
    grow = ease_out(min(1.0, 0.34 + p * 0.95))       # crack/ring radius growth
    fade = 1.0 - 0.55 * max(0.0, p - 0.35) / 0.65    # late fade, cracks remain
    rx = 136 * grow * SS
    ry = rx * 0.185

    # --- dust ring (soft, broken) ---
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for b in DUST:
        rr = b['rad'] * (0.35 + 0.75 * grow)
        x = cx + math.cos(b['ang']) * rx * rr
        y = cy + math.sin(b['ang']) * ry * rr - b['rise'] * p * SS
        s = b['size'] * (0.55 + 0.9 * p) * SS
        a = int(118 * b['a'] * fade * (1 - 0.35 * abs(math.sin(b['ang']))))
        col = (198, 166, 120) if rng.random() < 0.9 else (160, 140, 112)
        d.ellipse([x - s, y - s * 0.36, x + s, y + s * 0.36], fill=col + (a,))
    layer = layer.filter(ImageFilter.GaussianBlur(7 * SS))
    img.alpha_composite(layer)

    # --- smoke rising ---
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for b in SMOKE:
        x = cx + (b['dx'] + b['vx'] * p * 2.2) * SS
        y = cy + (b['dy'] - b['rise'] * (0.25 + p)) * SS
        s = b['size'] * (0.5 + 0.85 * p) * SS
        a = int(82 * b['a'] * fade)
        d.ellipse([x - s, y - s * 0.62, x + s, y + s * 0.62],
                  fill=(154, 136, 112, a))
    layer = layer.filter(ImageFilter.GaussianBlur(10 * SS))
    img.alpha_composite(layer)

    # --- shockwave broken arcs (dust front, elliptical) ---
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k, (scale_r, wdt, a0) in enumerate([(1.0, 7.5, 120), (0.78, 5.0, 85)]):
        rr_x, rr_y = rx * scale_r, ry * scale_r
        segs = 26
        for i in range(segs):
            r = random.Random(500 + k * 40 + i)
            if r.random() < 0.34:      # gaps -> broken front
                continue
            a1 = (i / segs) * 2 * math.pi + r.uniform(-0.03, 0.03)
            a2 = ((i + r.uniform(0.55, 0.95)) / segs) * 2 * math.pi
            pts = []
            for j in range(7):
                aa = a1 + (a2 - a1) * j / 6
                wob = 1 + 0.05 * math.sin(aa * 5 + k * 2)
                pts.append((cx + math.cos(aa) * rr_x * wob,
                            cy + math.sin(aa) * rr_y * wob))
            fade_a = int(a0 * fade * (0.45 + 0.55 * abs(math.cos(a1))))
            d.line(pts, fill=(216, 188, 142, fade_a), width=int(wdt * SS * (1 - 0.4 * p)))
    layer = layer.filter(ImageFilter.GaussianBlur(3.2 * SS))
    img.alpha_composite(layer)

    # --- uplifted rock slabs ---
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for s in SLABS:
        local = min(1.0, max(0.0, (p * 1.5 + 0.34 - s['delay'])))
        lift = math.sin(min(1.0, local) * math.pi * 0.62)  # rise then settle a bit
        x = cx + s['dx'] * (0.35 + 0.65 * grow) * SS
        y = cy + abs(s['dx']) * 0.045 * SS + 3 * SS
        w, h = s['w'] * SS * (0.6 + 0.4 * grow), s['h'] * SS * lift
        if h < 2:
            continue
        tilt = s['tilt'] * lift * w * 0.35
        top = [(x - w / 2, y), (x - w * 0.18, y - h), (x + w * 0.34, y - h * 0.82),
               (x + w / 2, y)]
        side = [(x - w / 2, y), (x + w / 2, y), (x + w * 0.36, y + 4.5 * SS),
                (x - w * 0.3, y + 4.5 * SS)]
        sh = s['shade']
        a = int(245 * min(1, fade + 0.3))
        d.polygon(side, fill=(int(74 * sh), int(58 * sh), int(42 * sh), a))
        d.polygon(top, fill=(int(112 * sh), int(92 * sh), int(68 * sh), a))
        d.polygon([top[0], top[1], (x, y)], fill=(int(92 * sh), int(74 * sh), int(54 * sh), a))
        d.polygon([top[1], top[2], (x, y)], fill=(int(142 * sh), int(116 * sh), int(86 * sh), a))
        d.line([top[1], top[2]], fill=(255, 150, 58, int(120 * fade)), width=max(1, SS))
        d.line([top[0], top[1], top[2], top[3]], fill=(46, 34, 24, a), width=max(1, SS))
    img.alpha_composite(layer)

    # --- ground cracks: glow underlay, dark core, amber edge ---
    glow = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    core = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    dg, dc = ImageDraw.Draw(glow), ImageDraw.Draw(core)
    def crack_pts(c, frac, ang_off=0.0, start=0.0):
        pts = []
        steps = 7
        for j in range(steps + 1):
            f = start + (frac - start) * j / steps
            ang = c['ang'] + ang_off + c['jag'][min(j, 6)] * f
            dist = rx * c['length'] * f
            pts.append((cx + math.cos(ang) * dist,
                        cy + math.sin(ang) * dist * 0.20))
        return pts
    for c in CRACKS:
        frac = min(1.0, grow * 1.12)
        branches = [(0.0, 0.0, frac)]
        if c['branch']:
            branches.append((c['b_ang'], c['b_at'] * frac,
                             c['b_at'] * frac + 0.34 * frac))
        for ang_off, start, end in branches:
            pts = crack_pts(c, end, ang_off, start)
            for j in range(len(pts) - 1):
                wdt = max(1.4, (7.5 * (1 - j / len(pts)) + 1.6) * c['width'])
                dg.line([pts[j], pts[j + 1]], fill=(255, 122, 26, int(205 * fade)),
                        width=int(wdt * 2.6 * SS))
                dc.line([pts[j], pts[j + 1]], fill=(38, 24, 15, int(238 * min(1, fade + 0.25))),
                        width=int(wdt * SS))
                # amber rim offset up
                off = [(x, y - 1.1 * SS) for x, y in pts[j:j + 2]]
                dc.line(off, fill=(255, 166, 64, int(170 * fade)),
                        width=max(1, int(wdt * 0.34 * SS)))
    glow = glow.filter(ImageFilter.GaussianBlur(4.5 * SS))
    img.alpha_composite(glow)
    img.alpha_composite(core)

    # --- side dust plumes (visible beside body) ---
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for side in (-1, 1):
        for i in range(16):
            r = random.Random(900 + (side > 0) * 40 + i)
            x = cx + side * (62 + 62 * grow + r.gauss(0, 13)) * SS
            y = cy - (4 + r.uniform(0, 42) * (0.3 + p)) * SS
            sz = r.uniform(13, 30) * (0.6 + 0.7 * p) * SS
            d.ellipse([x - sz, y - sz * 0.55, x + sz, y + sz * 0.55],
                      fill=(202, 172, 126, int(88 * fade * r.uniform(0.5, 1))))
    layer = layer.filter(ImageFilter.GaussianBlur(8 * SS))
    img.alpha_composite(layer)

    # --- debris (ballistic shaded rocks) ---
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tt = (t * 0.105) * 2.35 + 0.10   # exaggerated visual time
    for b in DEBRIS:
        lt = max(0.0, tt - b['delay'])
        x = b['x0'] + b['vx'] * lt
        y = CY - 4 + b['vy'] * lt + 0.5 * 340 * lt * lt
        if y > 378:
            y = 378; x = x  # landed
        x = max(30, min(354, x)); y = max(120, y)
        s = b['size'] * (1.0 if y < 376 else 0.85)
        rot = b['rot'] + b['vr'] * lt
        pts = []
        for k in range(5):
            aa = rot + k * 2 * math.pi / 5
            rr = s * (0.62 + 0.38 * ((k * 37) % 3) / 2)
            pts.append(((x + math.cos(aa) * rr) * SS, (y + math.sin(aa) * rr * 0.82) * SS))
        sh = b['shade']; a = int(250 * min(1, fade + 0.35))
        d.polygon(pts, fill=(int(112 * sh), int(90 * sh), int(66 * sh), a),
                  outline=(44, 32, 22, a))
        # top facet highlight
        hx, hy = x * SS, (y - s * 0.34) * SS
        d.ellipse([hx - s * 0.4 * SS, hy - s * 0.2 * SS, hx + s * 0.4 * SS, hy + s * 0.2 * SS],
                  fill=(176, 146, 108, int(a * 0.75)))
    img.alpha_composite(layer)

    # --- center flash, contact only ---
    if t == 0:
        yy, xx = np.mgrid[0:W, 0:W]
        dist = np.sqrt(((xx - cx) / (58 * SS)) ** 2 + ((yy - cy) / (17 * SS)) ** 2)
        alpha = np.clip(1 - dist, 0, 1) ** 2 * 190
        flash = np.zeros((W, W, 4), np.uint8)
        flash[:, :, 0] = 255; flash[:, :, 1] = 196; flash[:, :, 2] = 110
        flash[:, :, 3] = alpha.astype(np.uint8)
        img.alpha_composite(Image.fromarray(flash, 'RGBA'))
    elif t == 1:
        yy, xx = np.mgrid[0:W, 0:W]
        dist = np.sqrt(((xx - cx) / (80 * SS)) ** 2 + ((yy - cy) / (22 * SS)) ** 2)
        alpha = np.clip(1 - dist, 0, 1) ** 2 * 70
        flash = np.zeros((W, W, 4), np.uint8)
        flash[:, :, 0] = 255; flash[:, :, 1] = 170; flash[:, :, 2] = 80
        flash[:, :, 3] = alpha.astype(np.uint8)
        img.alpha_composite(Image.fromarray(flash, 'RGBA'))

    out = img.resize((CELL, CELL), Image.LANCZOS)
    arr = np.array(out).astype(np.float32)
    xs = np.arange(CELL); ys = np.arange(CELL)
    mx = np.clip((xs - 24) / 22, 0, 1) * np.clip((359 - xs) / 22, 0, 1)
    my = np.clip((380 - ys) / 10, 0, 1)
    arr[:, :, 3] *= np.minimum(mx[None, :], my[:, None])
    return Image.fromarray(arr.astype(np.uint8), 'RGBA')

def build_skill():
    skill = os.path.join(ACT, 'skill')
    body = [Image.open(os.path.join(skill, 'frames', f'skill-frame-{i:02d}.png')).convert('RGBA')
            for i in range(1, 17)]
    eff = [effect_frame(i) for i in range(1, 17)]
    for i, c in enumerate(eff, 1):
        c.save(os.path.join(skill, 'frames', f'skill-effect-frame-{i:02d}.png'))
    comp = []
    for b, e in zip(body, eff):
        c = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
        c.alpha_composite(e)
        c.alpha_composite(b)
        fg = e.crop((0, 296, CELL, CELL))
        fa = np.array(fg).astype(np.float32); fa[:, :, 3] *= 0.88
        c.alpha_composite(Image.fromarray(fa.astype(np.uint8), 'RGBA'), (0, 296))
        comp.append(c)
    for i, c in enumerate(comp, 1):
        c.save(os.path.join(skill, 'frames', f'skill-composite-frame-{i:02d}.png'))
    save_atlas(eff, os.path.join(skill, 'atlas', 'atlas-skill-effect-6144x384.png'))
    save_gif(comp, os.path.join(skill, 'atlas', 'skill-composite-preview-105ms.gif'), 100)
    save_gif(eff, os.path.join(skill, 'atlas', 'skill-effect-preview-105ms.gif'), 100,
             bg=(24, 22, 26, 255))
    labels = [f'{i}/16' + (' CONTACT' if i == 10 else '') for i in range(1, 17)]
    contact_sheet(comp, os.path.join(skill, 'qc', 'skill-composite-contact-sheet.jpg'), labels)
    contact_sheet(eff, os.path.join(skill, 'qc', 'skill-effect-contact-sheet.jpg'), labels,
                  bg=(24, 22, 26, 255))
    # your_files
    shutil.copy(os.path.join(skill, 'atlas', 'skill-composite-preview-105ms.gif'),
                os.path.join(YF, '岩甲地龍-skill-預覽.gif'))
    shutil.copy(os.path.join(skill, 'qc', 'skill-composite-contact-sheet.jpg'),
                os.path.join(YF, '岩甲地龍-skill-連續圖.jpg'))
    shutil.copy(os.path.join(skill, 'qc', 'skill-effect-contact-sheet.jpg'),
                os.path.join(YF, '岩甲地龍-skill-震波特效連續圖.jpg'))
    qc = dict(action='skill', version='v2-effect-only', contact_frame=10, ms=105,
              atlas='6144x384', effect_margins=[margins(c) for c in eff],
              note='本體保留未生新影片; 特效 v2 程序多層: 放射裂紋+琥珀光邊/隆起岩塊/碎石拋物線/塵土煙霧/破碎橢圓塵環/接觸閃光; 舊特效在 intermediate/unadopted-effect-v1')
    with open(os.path.join(skill, 'qc', 'qc-v2-effect.json'), 'w') as f:
        json.dump(qc, f, ensure_ascii=False, indent=1)
    print('skill eff margins', [margins(c) for c in eff[7:]])
    return comp, eff

# ---------- attack v2 ----------
def build_attack():
    atk = os.path.join(ACT, 'attack')
    sheet_path = os.path.join(atk, 'source-v2',
        'media-generation-use-the-first-image-as-the-exa-0-229d54c1-1c26-4ca8-9e2c-6f4001a75f68.webp')
    sheet = Image.open(sheet_path).convert('RGB')
    assert sheet.size == (2048, 2048), sheet.size
    cells_raw = []
    for i in range(16):
        col, row = i % 4, i // 4
        cell = sheet.crop((col * 512, row * 512, col * 512 + 512, row * 512 + 512))
        cells_raw.append(key_magenta(cell))
    # measure bboxes
    boxes = []
    for c in cells_raw:
        a = np.array(c)[:, :, 3]
        ys, xs = np.where(a > 10)
        boxes.append((xs.min(), ys.min(), xs.max(), ys.max()))
    print('attack cell boxes', boxes)
    # uniform scale: median width -> ~314px like skill body
    widths = sorted(b[2] - b[0] + 1 for b in boxes)
    med_w = widths[8]
    scale = 314 / med_w
    # panel ground: median bbox bottom of planted frames (1,9,10,16)
    row_ground = []
    for r in range(4):
        bots = sorted(boxes[r*4+i][3] for i in range(4))
        row_ground.append((bots[1] + bots[2]) / 2)
    ground_panel = row_ground
    cells = []
    for idx, c in enumerate(cells_raw):
        sc = scale * (0.94 if idx == 7 else 1.0)  # frame8 extended foot overshoots panel ground
        resized = c.resize((round(512 * sc), round(512 * sc)), Image.LANCZOS)
        canvas = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
        x = round((CELL - resized.width) / 2)
        y = round(374 - row_ground[idx // 4] * sc) - (22 if idx == 7 else 0)
        canvas.alpha_composite(resized, (x, y))
        cells.append(sharpen(canvas))
    # jitter smoothing: shift by smoothed centroid-x deviation (max 3px)
    cents = []
    for c in cells:
        a = np.array(c)[:, :, 3].astype(float)
        xs = np.arange(CELL)
        cents.append(float((a.sum(axis=0) * xs).sum() / a.sum()))
    smooth = []
    for i in range(16):
        lo, hi = max(0, i - 1), min(16, i + 2)
        smooth.append(sum(cents[lo:hi]) / (hi - lo))
    cells2 = []
    shifts = []
    for c, cen, sm in zip(cells, cents, smooth):
        dx = int(round(max(-3, min(3, sm - cen))))
        shifts.append(dx)
        if dx == 0:
            cells2.append(c)
        else:
            nc = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
            nc.alpha_composite(c, (dx, 0))
            cells2.append(nc)
    cells = cells2
    print('attack scale', scale, 'ground_panel', ground_panel, 'shifts', shifts)
    print('attack margins', [margins(c) for c in cells])
    for i, c in enumerate(cells, 1):
        c.save(os.path.join(atk, 'frames', f'attack-frame-{i:02d}.png'))
    save_atlas(cells, os.path.join(atk, 'atlas', 'atlas-attack-6144x384.png'))
    save_gif(cells, os.path.join(atk, 'atlas', 'attack-preview-70ms.gif'), 70)
    labels = [f'{i}/16' + (' CONTACT' if i == 9 else '') for i in range(1, 17)]
    contact_sheet(cells, os.path.join(atk, 'qc', 'attack-contact-sheet.jpg'), labels)
    shutil.copy(os.path.join(atk, 'atlas', 'attack-preview-70ms.gif'),
                os.path.join(YF, '岩甲地龍-attack-預覽.gif'))
    shutil.copy(os.path.join(atk, 'qc', 'attack-contact-sheet.jpg'),
                os.path.join(YF, '岩甲地龍-attack-連續圖.jpg'))
    # MP4 720x720 24fps 96f magenta, morph crossfade between poses
    tmp = os.path.join(atk, 'source-v2', 'mp4frames')
    os.makedirs(tmp, exist_ok=True)
    big = []
    for c in cells:
        b = Image.new('RGBA', (720, 720), MAGENTA)
        cc = c.resize((648, 648), Image.LANCZOS)
        b.alpha_composite(cc, (36, 720 - 648 - 18))
        big.append(b.convert('RGB'))
    idx = 0
    for i in range(16):
        cur, nxt = big[i], big[min(i + 1, 15)]
        for j in range(6):
            if i == 15 or j < 3:
                f = cur
            else:
                f = Image.blend(cur, nxt, (j - 2) / 4 * 0.55)
            f.save(os.path.join(tmp, f'f{idx:03d}.png'))
            idx += 1
    mp4 = os.path.join(atk, 'source', 'attack-720x720-24fps-96f.mp4')
    subprocess.run(['ffmpeg', '-y', '-framerate', '24', '-i', os.path.join(tmp, 'f%03d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '24', mp4],
                   check=True, capture_output=True)
    # prompt / method record
    with open(os.path.join(atk, 'prompt', 'prompt-attack-v2.txt'), 'w') as f:
        f.write('v2 方法: v20 圖生影片先試, 回傳 video_hourly_limit_exceeded (video_id caa7005d-c28f-56d3-8257-e56c879f64e5), 未重試繞過。\n'
                '改用單張 4x4 連貫姿勢表 (2048x2048, 每格512) 圖生圖, 16 姿勢增量: 待機->蓄力後縮->前足抬起->下踏->第9格接觸->衝擊保持->收招回待機。\n'
                '後製: 洋紅去背 despill, 統一 scale, 面板地面基準對齊 y=374, 重心抖動平滑 (<=3px), UnsharpMask r2/p150/t1。\n'
                'MP4 為 16 姿勢 morph crossfade 組裝 720x720/24fps/96格, 非圖生影片原檔。舊版在 intermediate/unadopted-v1。\n')
    qc = dict(action='attack', version='v2', contact_frame=9, ms=70, atlas='6144x384',
              scale=scale, shifts=shifts, margins=[margins(c) for c in cells],
              method='video hourly limit exceeded; 4x4 coherent pose sheet + uniform scale + ground align + centroid jitter smoothing')
    with open(os.path.join(atk, 'qc', 'qc-v2.json'), 'w') as f:
        json.dump(qc, f, ensure_ascii=False, indent=1)
    with open(os.path.join(atk, 'qc', 'qc.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['frame', 'contact', 'margin_l', 'margin_t', 'margin_r', 'margin_b', 'shift_x'])
        for i, c in enumerate(cells, 1):
            m = margins(c)
            w.writerow([i, i == 9, m[0], m[1], m[2], m[3], shifts[i - 1]])
    return cells

if __name__ == '__main__':
    build_skill()
    build_attack()
    print('done')
