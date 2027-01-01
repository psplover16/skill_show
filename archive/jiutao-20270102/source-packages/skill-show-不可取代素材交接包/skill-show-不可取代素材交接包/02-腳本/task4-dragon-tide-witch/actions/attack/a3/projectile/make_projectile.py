#!/usr/bin/env python3
"""潮汐龍巫 attack A3 投射物版：程序繪製水彈 16 格透明圖集（6144x384）。
時序與本體同步：第1-2格空、第3-7格杖尖凝聚小水珠漸大、第8格發射（完整水彈）、
第9-16格向右飛行、拖尾衰減、球體略縮略淡。右邊距>=25（終點留邊）。
START_X/START_Y 為預備值（假設本體左置、杖尖約 x=250,y=145）；
本體影片完成後依實際杖尖位置改這兩個常數重跑即可，其餘不變。
本腳本只繪製自己的圖形，不解析生成檔。
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
START_X, START_Y = 250, 145      # 發射點（待本體杖尖對齊）
END_X = 322                      # 飛行終點中心（右邊距留 >=25）
CELL = 384
SS = 4                           # 超採樣倍率

def orb(size, radius, alpha_scale=1.0, tail_len=0, tail_alpha=0.0):
    """在 size x size 畫布中心偏右繪水彈：拖尾向左。回傳 RGBA。"""
    w = h = size * SS
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    cx, cy = w // 2, h // 2
    r = radius * SS
    # 拖尾：多層漸細漸淡的錐形水流 + 水滴
    if tail_len > 0:
        tail = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        td = ImageDraw.Draw(tail)
        tl = tail_len * SS
        for i in range(28):
            t = i / 27
            x = cx - t * tl
            half = r * 0.85 * (1 - t) ** 0.8 + 1
            a = int(215 * tail_alpha * (1 - t) ** 0.9)
            col = (70, 190, 225, a) if i % 3 else (150, 225, 245, a)
            td.ellipse([x - half * 0.55, cy - half, x + half * 0.55, cy + half], fill=col)
        # 拖尾水滴
        rng = np.random.default_rng(7)
        for i in range(14):
            t = rng.random()
            x = cx - (0.25 + 0.75 * t) * tl
            y = cy + rng.normal(0, r * 0.42 * (1 - t * 0.5))
            dr = max(1.5, r * 0.10 * (1 - t * 0.6))
            a = int(220 * tail_alpha * (1 - t))
            td.ellipse([x - dr, y - dr, x + dr, y + dr], fill=(170, 232, 250, a))
        tail = tail.filter(ImageFilter.GaussianBlur(SS * 0.55))
        img.alpha_composite(tail)
    # 球體：徑向漸層（深藍邊 -> 青 -> 亮白核，核偏左上）
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(r, 1)
    hl = np.sqrt((xx - (cx - r * 0.38)) ** 2 + (yy - (cy - r * 0.42)) ** 2) / max(r, 1)
    core = np.clip(1 - hl * 1.15, 0, 1) ** 1.6
    edge = np.clip(1 - d, 0, 1)
    alpha = np.clip(edge * 6, 0, 1) * (0.82 + 0.18 * core) * alpha_scale
    # 顏色：邊深海藍 (18,95,165) -> 中青 (45,175,220) -> 核近白 (225,248,255)
    mid = np.clip(1 - d * 1.15, 0, 1)
    R = 18 + (45 - 18) * mid + (225 - 45) * core
    G = 95 + (175 - 95) * mid + (248 - 175) * core
    B = 165 + (220 - 165) * mid + (255 - 220) * core
    # 下緣深色反光帶
    shade = np.clip((yy - cy) / max(r, 1), 0, 1) * edge
    R -= 26 * shade; G -= 30 * shade; B -= 18 * shade
    ball = np.dstack([np.clip(R, 0, 255), np.clip(G, 0, 255), np.clip(B, 0, 255),
                      alpha * 255]).astype(np.uint8)
    img.alpha_composite(Image.fromarray(ball, 'RGBA'))
    # 高光點 + 外圈水膜亮邊
    ov = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    hr = r * 0.20
    od.ellipse([cx - r * 0.52 - hr, cy - r * 0.55 - hr * 0.7,
                cx - r * 0.52 + hr, cy - r * 0.55 + hr * 0.7],
               fill=(255, 255, 255, int(235 * alpha_scale)))
    od.arc([cx - r * 0.97, cy - r * 0.97, cx + r * 0.97, cy + r * 0.97],
           start=115, end=300, fill=(190, 240, 255, int(200 * alpha_scale)),
           width=max(2, int(SS * 1.6)))
    ov = ov.filter(ImageFilter.GaussianBlur(SS * 0.8))
    img.alpha_composite(ov)
    return img.resize((size, size), Image.LANCZOS)

# 每格規格: (中心x, 中心y, 半徑, alpha, 拖尾長, 拖尾alpha)
specs = []
for i in range(1, 17):
    if i <= 2:
        specs.append(None)                                   # 空
    elif i <= 7:                                             # 凝聚小水珠漸大
        t = (i - 2) / 5
        specs.append((START_X, START_Y, 4 + 13 * t, 0.55 + 0.45 * t, 0, 0))
    elif i == 8:                                             # 發射
        specs.append((START_X + 6, START_Y, 25, 1.0, 26, 0.9))
    else:                                                    # 飛行衰減
        t = (i - 8) / 8
        x = START_X + 6 + (END_X - START_X - 6) * (t ** 0.92)
        specs.append((x, START_Y - 4 * t, 25 - 5.5 * t, 1.0 - 0.28 * t,
                      84 * (1 - 0.4 * t), 1.0 - 0.55 * t))

cells, rows = [], []
for i, sp in enumerate(specs, 1):
    cell = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    if sp:
        x, y, r, a, tl, ta = sp
        pad = int(r + tl + 14)
        spr = orb(pad * 2, r, a, tl, ta)
        cell.alpha_composite(spr, (int(x - pad), int(y - pad)))
    cells.append(cell)
    cell.save(ROOT / f'projectile_frame_{i:02d}.png')
    alpha = np.array(cell)[:, :, 3]
    ys, xs = np.where(alpha > 10)
    if len(xs):
        bb = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        margins = [bb[0], bb[1], 383 - bb[2], 383 - bb[3]]
    else:
        bb, margins = None, None
    rows.append(dict(frame=i, spec=None if not sp else [round(v, 2) for v in sp],
                     bbox=bb, margins_LTRB=margins))
    print(i, 'bbox', bb, 'margins', margins)

atlas = Image.new('RGBA', (6144, 384), (0, 0, 0, 0))
for i, c in enumerate(cells):
    atlas.alpha_composite(c, (i * 384, 0))
atlas.save(ROOT / 'atlas-projectile-6144x384.png')
try:
    q = atlas.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
except Exception:
    q = atlas.convert('P', palette=Image.Palette.ADAPTIVE, colors=256)
q.save(ROOT / 'atlas-projectile-6144x384-quantized.png')

# 連續圖（洋紅底 4x4，標格號）+ GIF 預覽（深底，70ms/格）
sheet = Image.new('RGB', (1536, 1600), (255, 0, 255))
d = ImageDraw.Draw(sheet)
for i, c in enumerate(cells):
    x, y = (i % 4) * 384, (i // 4) * 400
    bg = Image.new('RGBA', (384, 384), (255, 0, 255, 255)); bg.alpha_composite(c)
    sheet.paste(bg.convert('RGB'), (x, y + 16))
    d.rectangle([x, y, x + 130, y + 16], fill=(0, 0, 0))
    d.text((x + 4, y + 3), f'{i+1}/16 projectile', fill=(255, 255, 255))
sheet.save(ROOT / 'projectile-contact-sheet.jpg', quality=92)
gif = []
for c in cells:
    bg = Image.new('RGBA', (384, 384), (30, 40, 55, 255)); bg.alpha_composite(c)
    gif.append(bg.convert('P', palette=Image.Palette.ADAPTIVE, colors=256))
gif[0].save(ROOT / 'preview-projectile-16f-70ms.gif', save_all=True,
            append_images=gif[1:], duration=70, loop=0)

meta = dict(start=[START_X, START_Y], end_x=END_X, release_frame=8,
            note='預備版: 發射點待本體影片完成後依杖尖對齊重跑',
            atlas_size=[6144, 384], frames=16, ms_per_frame=70, rows=rows)
(ROOT / 'projectile-meta.json').write_text(
    json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
print('done')
