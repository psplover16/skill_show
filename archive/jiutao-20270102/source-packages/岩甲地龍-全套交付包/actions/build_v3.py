#!/usr/bin/env python3
"""岩甲地龍 v3:
- skill 特效: 保留煙塵+石子, 移除黃色地面 (裂紋光盤/黃色裂光/中心黃閃全拿掉)
- attack: sprite tween 衝撞 (idle 高品質格整體位移/旋轉/擠壓, 無 morph)
idle/move-a/death 不動, skill 本體不動, racial 不做.
"""
import math, os, json, csv, random, shutil, subprocess, base64, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import build_v2 as v2

ROOT = v2.ROOT; ACT = v2.ACT; YF = v2.YF; CELL = 384; MAGENTA = v2.MAGENTA
rng = random.Random(20270103)

# ---------------- skill effect v3 (no yellow ground) ----------------
SS = 3; CX, CY = 205, 367
DEBRIS = v2.DEBRIS; SLABS = v2.SLABS; DUST = v2.DUST; SMOKE = v2.SMOKE
# grey-brown palette only (no yellow/amber)
DUST_COLS = [(168, 156, 140), (146, 134, 118), (182, 170, 152)]
SMOKE_COL = (138, 130, 120)
ARC_COL = (190, 178, 160)

def effect_frame_v3(frame):
    W = CELL * SS
    img = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    if frame < 8:
        return img.resize((CELL, CELL), Image.LANCZOS)
    cx, cy = CX * SS, CY * SS
    if frame in (8, 9):  # 蓄力微塵 (灰褐)
        layer = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        n = 9 if frame == 8 else 16
        for i in range(n):
            r = random.Random(frame * 100 + i)
            x = cx + r.gauss(0, 36 * SS); y = cy + r.uniform(-3, 5) * SS
            s = r.uniform(7, 17) * SS
            d.ellipse([x - s, y - s * 0.32, x + s, y + s * 0.32],
                      fill=(160, 148, 132, 40 if frame == 8 else 62))
        img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(6 * SS)))
        return img.resize((CELL, CELL), Image.LANCZOS)
    t = frame - 10; p = t / 6.0
    grow = v2.ease_out(min(1.0, 0.34 + p * 0.95))
    fade = 1.0 - 0.5 * max(0.0, p - 0.35) / 0.65
    rx = 138 * grow * SS; ry = rx * 0.185
    # dust ring
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for i, b in enumerate(DUST):
        rr = b['rad'] * (0.35 + 0.78 * grow)
        x = cx + math.cos(b['ang']) * rx * rr
        y = cy + math.sin(b['ang']) * ry * rr - b['rise'] * p * SS
        s = b['size'] * (0.6 + 1.0 * p) * SS
        a = int(140 * b['a'] * fade * (1 - 0.3 * abs(math.sin(b['ang']))))
        d.ellipse([x - s, y - s * 0.36, x + s, y + s * 0.36],
                  fill=DUST_COLS[i % 3] + (a,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(7 * SS)))
    # smoke rising (bigger, main visual now)
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for b in SMOKE:
        x = cx + (b['dx'] * 1.25 + b['vx'] * p * 2.4) * SS
        y = cy + (b['dy'] - b['rise'] * (0.3 + p * 1.15)) * SS
        s = b['size'] * (0.6 + 1.0 * p) * SS
        a = int(105 * b['a'] * fade)
        d.ellipse([x - s, y - s * 0.6, x + s, y + s * 0.6], fill=SMOKE_COL + (a,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(10 * SS)))
    # broken dust arcs (grey)
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for k, (scale_r, wdt, a0) in enumerate([(1.0, 8.0, 130), (0.76, 5.5, 90)]):
        rr_x, rr_y = rx * scale_r, ry * scale_r; segs = 26
        for i in range(segs):
            r = random.Random(500 + k * 40 + i)
            if r.random() < 0.34: continue
            a1 = (i / segs) * 2 * math.pi + r.uniform(-0.03, 0.03)
            a2 = ((i + r.uniform(0.55, 0.95)) / segs) * 2 * math.pi
            pts = []
            for j in range(7):
                aa = a1 + (a2 - a1) * j / 6
                wob = 1 + 0.05 * math.sin(aa * 5 + k * 2)
                pts.append((cx + math.cos(aa) * rr_x * wob, cy + math.sin(aa) * rr_y * wob))
            d.line(pts, fill=ARC_COL + (int(a0 * fade * (0.45 + 0.55 * abs(math.cos(a1)))),),
                   width=int(wdt * SS * (1 - 0.4 * p)))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(3.2 * SS)))
    # uplifted rock slabs (grey-brown, NO orange edge, no ground disc)
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for s in SLABS:
        local = min(1.0, max(0.0, (p * 1.5 + 0.34 - s['delay'])))
        lift = math.sin(min(1.0, local) * math.pi * 0.62)
        x = cx + s['dx'] * (0.35 + 0.65 * grow) * SS
        y = cy + abs(s['dx']) * 0.045 * SS + 3 * SS
        w, h = s['w'] * SS * (0.6 + 0.4 * grow), s['h'] * SS * lift
        if h < 2: continue
        top = [(x - w/2, y), (x - w*0.18, y - h), (x + w*0.34, y - h*0.82), (x + w/2, y)]
        side = [(x - w/2, y), (x + w/2, y), (x + w*0.36, y + 4.5*SS), (x - w*0.3, y + 4.5*SS)]
        sh = s['shade']; a = int(245 * min(1, fade + 0.3))
        d.polygon(side, fill=(int(66*sh), int(60*sh), int(52*sh), a))
        d.polygon(top, fill=(int(104*sh), int(96*sh), int(84*sh), a))
        d.polygon([top[0], top[1], (x, y)], fill=(int(86*sh), int(78*sh), int(68*sh), a))
        d.polygon([top[1], top[2], (x, y)], fill=(int(132*sh), int(122*sh), int(106*sh), a))
        d.line([top[0], top[1], top[2], top[3]], fill=(42, 38, 32, a), width=max(1, SS))
    img.alpha_composite(layer)
    # NO ground cracks / NO yellow disc / NO center flash
    # side dust plumes (grey-brown)
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for side in (-1, 1):
        for i in range(18):
            r = random.Random(900 + (side > 0) * 40 + i)
            x = cx + side * (62 + 64 * grow + r.gauss(0, 13)) * SS
            y = cy - (4 + r.uniform(0, 46) * (0.3 + p)) * SS
            sz = r.uniform(14, 32) * (0.6 + 0.75 * p) * SS
            d.ellipse([x - sz, y - sz*0.55, x + sz, y + sz*0.55],
                      fill=(172, 160, 144, int(100 * fade * r.uniform(0.5, 1))))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(8 * SS)))
    # debris stones (grey shaded)
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    tt = (t * 0.105) * 2.35 + 0.10
    for b in DEBRIS:
        lt = max(0.0, tt - b['delay'])
        x = b['x0'] + b['vx'] * lt
        y = CY - 4 + b['vy'] * lt + 0.5 * 340 * lt * lt
        if y > 378: y = 378
        x = max(30, min(354, x)); y = max(110, y)
        s = b['size'] * (1.0 if y < 376 else 0.85)
        rot = b['rot'] + b['vr'] * lt; pts = []
        for k in range(5):
            aa = rot + k * 2 * math.pi / 5
            rr = s * (0.62 + 0.38 * ((k * 37) % 3) / 2)
            pts.append(((x + math.cos(aa)*rr) * SS, (y + math.sin(aa)*rr*0.82) * SS))
        sh = b['shade']; a = int(250 * min(1, fade + 0.35))
        d.polygon(pts, fill=(int(108*sh), int(100*sh), int(88*sh), a), outline=(40, 36, 30, a))
        hx, hy = x * SS, (y - s*0.34) * SS
        d.ellipse([hx - s*0.4*SS, hy - s*0.2*SS, hx + s*0.4*SS, hy + s*0.2*SS],
                  fill=(168, 158, 142, int(a * 0.75)))
    img.alpha_composite(layer)
    out = img.resize((CELL, CELL), Image.LANCZOS)
    arr = np.array(out).astype(np.float32)
    xs = np.arange(CELL); ys = np.arange(CELL)
    mx = np.clip((xs - 24) / 22, 0, 1) * np.clip((359 - xs) / 22, 0, 1)
    my = np.clip((380 - ys) / 10, 0, 1)
    arr[:, :, 3] *= np.minimum(mx[None, :], my[:, None])
    return Image.fromarray(arr.astype(np.uint8), 'RGBA')

def preserve(paths, dest):
    os.makedirs(dest, exist_ok=True)
    for p in paths:
        dst = os.path.join(dest, os.path.basename(p))
        if os.path.exists(p) and not os.path.exists(dst):
            shutil.copy(p, dst)

def build_skill_v3():
    skill = os.path.join(ACT, 'skill')
    preserve([os.path.join(skill, 'atlas', n) for n in
              ['atlas-skill-effect-6144x384.png', 'atlas-skill-effect-6144x384-quantized.png',
               'skill-composite-preview-105ms.gif', 'skill-effect-preview-105ms.gif']] +
             [os.path.join(skill, 'qc', n) for n in
              ['skill-composite-contact-sheet.jpg', 'skill-effect-contact-sheet.jpg', 'qc-v2-effect.json']],
             os.path.join(skill, 'intermediate', 'unadopted-effect-v2-yellow-ground'))
    body = [Image.open(os.path.join(skill, 'frames', f'skill-frame-{i:02d}.png')).convert('RGBA')
            for i in range(1, 17)]
    eff = [effect_frame_v3(i) for i in range(1, 17)]
    for i, c in enumerate(eff, 1):
        c.save(os.path.join(skill, 'frames', f'skill-effect-frame-{i:02d}.png'))
    comp = []
    for b, e in zip(body, eff):
        c = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
        c.alpha_composite(e); c.alpha_composite(b)
        fg = e.crop((0, 296, CELL, CELL))
        fa = np.array(fg).astype(np.float32); fa[:, :, 3] *= 0.88
        c.alpha_composite(Image.fromarray(fa.astype(np.uint8), 'RGBA'), (0, 296))
        comp.append(c)
    for i, c in enumerate(comp, 1):
        c.save(os.path.join(skill, 'frames', f'skill-composite-frame-{i:02d}.png'))
    v2.save_atlas(eff, os.path.join(skill, 'atlas', 'atlas-skill-effect-6144x384.png'))
    v2.save_gif(comp, os.path.join(skill, 'atlas', 'skill-composite-preview-105ms.gif'), 100)
    v2.save_gif(eff, os.path.join(skill, 'atlas', 'skill-effect-preview-105ms.gif'), 100,
                bg=(24, 22, 26, 255))
    labels = [f'{i}/16' + (' CONTACT' if i == 10 else '') for i in range(1, 17)]
    v2.contact_sheet(comp, os.path.join(skill, 'qc', 'skill-composite-contact-sheet.jpg'), labels)
    v2.contact_sheet(eff, os.path.join(skill, 'qc', 'skill-effect-contact-sheet.jpg'), labels,
                     bg=(24, 22, 26, 255))
    shutil.copy(os.path.join(skill, 'atlas', 'skill-composite-preview-105ms.gif'),
                os.path.join(YF, '岩甲地龍-skill-預覽.gif'))
    shutil.copy(os.path.join(skill, 'qc', 'skill-composite-contact-sheet.jpg'),
                os.path.join(YF, '岩甲地龍-skill-連續圖.jpg'))
    shutil.copy(os.path.join(skill, 'qc', 'skill-effect-contact-sheet.jpg'),
                os.path.join(YF, '岩甲地龍-skill-震波特效連續圖.jpg'))
    # yellow check: saturated yellow/amber pixels in effect frames 10-16
    yellow = 0
    for c in eff[9:]:
        a = np.array(c).astype(int)
        yellow += int(((a[:, :, 3] > 40) & (a[:, :, 0] > 170) & (a[:, :, 1] > 110) &
                       (a[:, :, 2] < 90)).sum())
    qc = dict(action='skill', version='v3-effect-no-yellow-ground', contact_frame=10, ms=105,
              atlas='6144x384', effect_margins=[v2.margins(c) for c in eff],
              saturated_yellow_px_frames10_16=yellow,
              note='九濤回饋: 保留煙塵石子, 移除黃色地面. v3 灰褐煙塵環/煙柱/碎石/隆起岩塊, 無裂紋地面盤/無黃色裂光/無中心黃閃; 本體保留未生新影片; v2 在 intermediate/unadopted-effect-v2-yellow-ground')
    with open(os.path.join(skill, 'qc', 'qc-v3-effect.json'), 'w') as f:
        json.dump(qc, f, ensure_ascii=False, indent=1)
    print('skill v3 margins', [v2.margins(c) for c in eff[7:]], 'yellow_px', yellow)
    return comp, eff

# ---------------- attack v3 sprite tween ----------------
# keyframes: dx, dy(+down), rot_deg(+clockwise/head-down), sx, sy
KEYS = [
    (0,   0,  0.0, 1.000, 1.000),   # 1 待機
    (-2,  0,  0.2, 0.998, 1.002),   # 2
    (-5,  1,  0.5, 0.993, 1.004),   # 3 後縮
    (-8,  2,  0.9, 0.987, 1.003),   # 4
    (-11, 3,  1.3, 0.980, 0.998),   # 5 蓄力下沉
    (-13, 4,  1.7, 0.973, 0.990),   # 6
    (-14, 4,  2.0, 0.968, 0.984),   # 7 蓄力頂點
    (-4, -3,  0.6, 1.012, 1.006),   # 8 衝出 (伸展)
    (13,  1, -1.6, 1.030, 0.972),   # 9 CONTACT 前探下壓
    (14,  2, -1.9, 1.034, 0.966),   # 10 衝擊保持/震動
    (13,  1, -1.4, 1.022, 0.978),   # 11
    (9,   0, -0.9, 1.012, 0.988),   # 12 收招
    (5,   0, -0.5, 1.006, 0.994),   # 13
    (2,   0, -0.2, 1.002, 0.998),   # 14
    (0,   0,  0.0, 1.000, 1.000),   # 15 回待機
    (0,   0,  0.0, 1.000, 1.000),   # 16
]
BASE_SCALE = 0.945
DX_OFFSET = -10  # whole action shifted left so lunge fits R margin; frame1 L~idle
ANCHOR = (202.0, 374.0)

def tween_cell(base_big, key, dust_frame=None):
    """base_big: idle frame at 3x. key in 1x units. returns 384 cell"""
    dx, dy, rot, sx, sy = key
    dx = dx + DX_OFFSET
    W = CELL * SS
    ax, ay = ANCHOR[0] * SS, ANCHOR[1] * SS
    th = math.radians(rot)  # clockwise positive in image coords (y down)
    # forward A = R(th) * S, R clockwise: [[cos,-sin? ]] with y-down, clockwise matrix
    # point (1,0) -> (cos, sin); (0,1) -> (-sin, cos)
    A = np.array([[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]]) @ \
        np.diag([sx * BASE_SCALE, sy * BASE_SCALE])
    Ainv = np.linalg.inv(A)
    d = np.array([dx * SS, dy * SS])
    anchor = np.array([ax, ay])
    # x_in = Ainv (x_out - anchor - d) + anchor
    offset = anchor - Ainv @ (anchor + d)
    data = (Ainv[0, 0], Ainv[0, 1], offset[0], Ainv[1, 0], Ainv[1, 1], offset[1])
    out = base_big.transform((W, W), Image.AFFINE, data, resample=Image.BICUBIC)
    cell = out.resize((CELL, CELL), Image.LANCZOS)
    if dust_frame:
        cell.alpha_composite(dust_frame)
    return cell

def attack_dust(frame):
    """small grey dust + stones at feet, frames 7-13"""
    if frame < 7 or frame > 13:
        return None
    W = CELL * SS
    img = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    # intensity:蓄力蹬地小塵 -> 接觸爆發 -> 衰減
    inten = {7: 0.35, 8: 0.55, 9: 1.0, 10: 0.9, 11: 0.65, 12: 0.4, 13: 0.22}[frame]
    cx = (205 + KEYS[frame - 1][0] + DX_OFFSET) * SS; cy = 370 * SS
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for i in range(26):
        r = random.Random(700 + i)
        side = r.choice([-1, 1])
        spread = (18 + 78 * inten) * r.uniform(0.25, 1.0)
        x = cx + side * spread * SS + r.gauss(0, 6 * SS)
        y = cy - r.uniform(0, 20) * inten * SS
        s = r.uniform(7, 20) * (0.6 + 0.6 * inten) * SS
        d.ellipse([x - s, y - s*0.38, x + s, y + s*0.38],
                  fill=DUST_COLS[i % 3] + (int(105 * inten * r.uniform(0.5, 1)),))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(6 * SS)))
    # small stones from contact
    if frame >= 9:
        layer = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        t = (frame - 9) * 0.07 * 2.2
        for i in range(22):
            r = random.Random(800 + i)
            vx = r.choice([-1, 1]) * r.uniform(25, 95); vy = -r.uniform(45, 130)
            x = 218 + KEYS[8][0] + DX_OFFSET + vx * t
            y = 368 + vy * t + 0.5 * 330 * t * t
            if y > 376: y = 376
            x = max(32, min(352, x)); s = r.uniform(2.2, 5.5)
            pts = [((x + math.cos(r.uniform(0, 6.28) + k * 1.256) * s) * SS,
                    (y + math.sin(k * 1.256) * s * 0.8) * SS) for k in range(5)]
            sh = r.uniform(0.8, 1.15)
            d.polygon(pts, fill=(int(108*sh), int(100*sh), int(88*sh), int(240 * inten)),
                      outline=(40, 36, 30, int(240 * inten)))
        img.alpha_composite(layer)
    out = img.resize((CELL, CELL), Image.LANCZOS)
    arr = np.array(out).astype(np.float32)
    xs = np.arange(CELL)
    mx = np.clip((xs - 24) / 18, 0, 1) * np.clip((359 - xs) / 18, 0, 1)
    arr[:, :, 3] *= mx[None, :]
    return Image.fromarray(arr.astype(np.uint8), 'RGBA')

def build_attack_v3():
    atk = os.path.join(ACT, 'attack')
    preserve([os.path.join(atk, 'atlas', n) for n in
              ['atlas-attack-6144x384.png', 'atlas-attack-6144x384-quantized.png',
               'attack-preview-70ms.gif']] +
             [os.path.join(atk, 'qc', n) for n in ['attack-contact-sheet.jpg', 'qc-v2.json']],
             os.path.join(atk, 'intermediate', 'unadopted-v2-pose-sheet'))
    base = Image.open(os.path.join(ACT, 'idle', 'frames', 'frame_01_source000.png')).convert('RGBA')
    base_big = base.resize((CELL * SS, CELL * SS), Image.LANCZOS)
    cells = []
    for i, key in enumerate(KEYS, 1):
        dust = attack_dust(i)
        # dust behind body for蓄力, front-ish at contact: composite dust first then body, then faint front
        body = tween_cell(base_big, key)
        if dust:
            c = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
            c.alpha_composite(dust); c.alpha_composite(body)
            fg = dust.crop((0, 310, CELL, CELL))
            fa = np.array(fg).astype(np.float32); fa[:, :, 3] *= 0.75
            c.alpha_composite(Image.fromarray(fa.astype(np.uint8), 'RGBA'), (0, 310))
            cells.append(c)
        else:
            cells.append(body)
    print('attack v3 margins', [v2.margins(c) for c in cells])
    for i, c in enumerate(cells, 1):
        c.save(os.path.join(atk, 'frames', f'attack-frame-{i:02d}.png'))
    v2.save_atlas(cells, os.path.join(atk, 'atlas', 'atlas-attack-6144x384.png'))
    v2.save_gif(cells, os.path.join(atk, 'atlas', 'attack-preview-70ms.gif'), 70)
    # re-save without optimize so identical last frames are not merged (keep 16)
    _fr = []
    for _c in cells:
        _f = Image.new('RGBA', (CELL, CELL), MAGENTA); _f.alpha_composite(_c)
        _fr.append(_f.convert('RGB'))
    _fr[0].save(os.path.join(atk, 'atlas', 'attack-preview-70ms.gif'), save_all=True,
                append_images=_fr[1:], duration=70, loop=0, optimize=False)
    labels = [f'{i}/16' + (' CONTACT' if i == 9 else '') for i in range(1, 17)]
    v2.contact_sheet(cells, os.path.join(atk, 'qc', 'attack-contact-sheet.jpg'), labels)
    shutil.copy(os.path.join(atk, 'atlas', 'attack-preview-70ms.gif'),
                os.path.join(YF, '岩甲地龍-attack-預覽.gif'))
    shutil.copy(os.path.join(atk, 'qc', 'attack-contact-sheet.jpg'),
                os.path.join(YF, '岩甲地龍-attack-連續圖.jpg'))
    # MP4: interpolate tween params, 96 frames, smoothstep between keys
    tmp = os.path.join(atk, 'source-v3', 'mp4frames'); os.makedirs(tmp, exist_ok=True)
    def lerp_key(a, b, f):
        s = f * f * (3 - 2 * f)
        return tuple(a[j] + (b[j] - a[j]) * s for j in range(5))
    idx = 0
    for i in range(16):
        cur = KEYS[i]; nxt = KEYS[min(i + 1, 15)]
        for j in range(6):
            key = cur if i == 15 else lerp_key(cur, nxt, j / 6)
            cell = tween_cell(base_big, key, attack_dust(i + 1) if j >= 3 else attack_dust(i + 1))
            big = Image.new('RGBA', (720, 720), MAGENTA)
            big.alpha_composite(cell.resize((648, 648), Image.LANCZOS), (36, 720 - 648 - 18))
            big.convert('RGB').save(os.path.join(tmp, f'f{idx:03d}.png')); idx += 1
    mp4 = os.path.join(atk, 'source', 'attack-720x720-24fps-96f.mp4')
    subprocess.run(['ffmpeg', '-y', '-framerate', '24', '-i', os.path.join(tmp, 'f%03d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '24', mp4],
                   check=True, capture_output=True)
    with open(os.path.join(atk, 'prompt', 'tween-attack-v3.txt'), 'w') as f:
        f.write('v3 方法: sprite tween 衝撞普攻 (九濤評 v1/v2 姿勢表 morph 醜, 換方法; 未再請求影片生成繞過小時上限)。\n'
                '底圖: idle frame_01_source000 高品質格, base_scale=0.96, anchor=(202,374) 腳底中心。\n'
                '逐格參數 (dx,dy,rot_deg順時針,sx,sy):\n')
        for i, k in enumerate(KEYS, 1):
            f.write(f'{i:2d}{" CONTACT" if i==9 else "":8s} dx={k[0]:+5.1f} dy={k[1]:+4.1f} rot={k[2]:+4.1f} sx={k[3]:.3f} sy={k[4]:.3f}\n')
        f.write('曲線: ease-in 後縮蓄力(1-7) -> 伸展衝出(8) -> 第9格接觸前探下壓 -> 衝擊保持(10) -> 平滑收招(11-15)。\n'
                '腳下灰褐煙塵+小石子 (7-13格, 無黃色地面)。MP4 為 tween 參數 smoothstep 插值 720x720/24fps/96格。舊版 intermediate/unadopted-v2-pose-sheet。\n')
    qc = dict(action='attack', version='v3-sprite-tween', contact_frame=9, ms=70,
              atlas='6144x384', base='idle frame_01_source000', base_scale=BASE_SCALE,
              keys=KEYS, margins=[v2.margins(c) for c in cells],
              method='sprite tween whole-body translate/rotate/squash anchored at feet, no morph, no video request')
    with open(os.path.join(atk, 'qc', 'qc-v3.json'), 'w') as f:
        json.dump(qc, f, ensure_ascii=False, indent=1)
    with open(os.path.join(atk, 'qc', 'qc.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['frame', 'contact', 'dx', 'dy', 'rot', 'sx', 'sy',
                    'margin_l', 'margin_t', 'margin_r', 'margin_b'])
        for i, (c, k) in enumerate(zip(cells, KEYS), 1):
            m = v2.margins(c)
            w.writerow([i, i == 9, k[0], k[1], k[2], k[3], k[4], m[0], m[1], m[2], m[3]])
    return cells

# ---------------- showcase + zip ----------------
def b64(path, mime):
    with open(path, 'rb') as f:
        return f'data:{mime};base64,' + base64.b64encode(f.read()).decode()

def build_showcase_zip():
    acts = [
        ('idle 靜態', '已通過', '岩甲地龍-idle-預覽.gif', '岩甲地龍-idle-連續圖.jpg', '8格 3072×384 175ms/格 循環'),
        ('move-a 移動', '已通過', '岩甲地龍-move-a-預覽.gif', '岩甲地龍-move-a-連續圖.jpg', '8格 3072×384 140ms/格 循環'),
        ('attack 普攻 v3', '待驗收 (sprite tween 衝撞, 接觸格9)', '岩甲地龍-attack-預覽.gif', '岩甲地龍-attack-連續圖.jpg', '16格 6144×384 70ms/格'),
        ('skill 地裂踐踏 v3', '待驗收 (特效去黃色地面, 留煙塵石子, 接觸格10)', '岩甲地龍-skill-預覽.gif', '岩甲地龍-skill-連續圖.jpg', '16格 6144×384 105ms/格 本體+特效分開'),
        ('death 死亡', '已通過', '岩甲地龍-death-預覽.gif', '岩甲地龍-death-連續圖.jpg', '16格 6144×384 140ms/格 不循環'),
    ]
    cards = ''
    for name, status, gif, jpg, spec in acts:
        cards += f'''<section><h2>{name} <span class="st">{status}</span></h2><p>{spec}</p>
        <img class="gif" src="{b64(os.path.join(YF, gif), 'image/gif')}">
        <img class="sheet" src="{b64(os.path.join(YF, jpg), 'image/jpeg')}"></section>'''
    html = f'''<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<title>岩甲地龍 全套動作展示 v3</title>
<style>body{{background:#17151a;color:#eee;font-family:sans-serif;margin:24px}}
section{{margin:0 0 40px}} .st{{color:#9fd69f;font-size:15px}} img{{display:block;margin:10px 0;max-width:100%}}
.gif{{width:384px;background:#f0f}} .sheet{{width:1100px}}</style></head><body>
<h1>岩甲地龍 全套動作展示 v3</h1>
<p>A版定妝 (厚重岩甲+尾錘), B版靜態保留。idle/move-a/death 已通過; attack v3 sprite tween、skill 特效 v3 去黃色地面待驗收; racial 種族施放待影片上限解除補生成。</p>
{cards}
<section><h2>skill 震波特效單獨 (v3, 無黃色地面)</h2>
<img class="sheet" src="{b64(os.path.join(YF, '岩甲地龍-skill-震波特效連續圖.jpg'), 'image/jpeg')}"></section>
</body></html>'''
    out = os.path.join(YF, '岩甲地龍-全套動作展示.html')
    with open(out, 'w') as f: f.write(html)
    shutil.copy(out, os.path.join(ROOT, 'showcase-岩甲地龍-全套動作.html'))
    # zip
    zpath = os.path.join(YF, '岩甲地龍-全套交付包.zip')
    skip_dirs = {'frames-source96', 'source96', 'mp4frames', '__pycache__', 'intermediate', 'source-v2', 'source-v3', 'frames720', 'frames96'}
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for base in [os.path.join(ACT, a) for a in ['idle', 'move-a', 'attack', 'skill', 'death', 'racial']]:
            for dirpath, dirs, files in os.walk(base):
                dirs[:] = [d for d in dirs if d not in skip_dirs]
                for fn in files:
                    if fn.endswith(('.webp', '.json')) and 'source' in dirpath:
                        continue
                    p = os.path.join(dirpath, fn)
                    z.write(p, os.path.relpath(p, ROOT))
        for p in [os.path.join(ROOT, 'selected', 'input-A-selected-1024.png'),
                  os.path.join(ROOT, 'selected', 'concept-B-preserved-1024.png'),
                  os.path.join(ROOT, 'showcase-岩甲地龍-全套動作.html'),
                  os.path.join(ACT, 'build_v3.py')]:
            if os.path.exists(p):
                z.write(p, os.path.relpath(p, ROOT))
    shutil.copy(zpath, os.path.join(ROOT, '岩甲地龍-全套交付包.zip'))
    print('showcase', os.path.getsize(out), 'zip', os.path.getsize(zpath))

if __name__ == '__main__':
    build_skill_v3()
    build_attack_v3()
    build_showcase_zip()
    print('done v3')
