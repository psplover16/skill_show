#!/usr/bin/env python3
"""Build rock-armor dragon attack + skill (body/effect/composite) deliverables.

Own code. Generated pose sheets are parsed only via run-sandboxed by caller.
Method note: this session had no image-to-video tool, so poses come from
generated 2x2 / 4x3 / 4x2 magenta pose sheets; each dragon is extracted as a
connected component (equal grid slicing would clip tails), keyed/despilled,
normalized per sheet by the neutral-frame width, and placed bbox-centered
horizontally with feet on baseline y=374 in 384x384 cells (scale 0.50 from
the 720x720 normalized source frames). MP4s are assembled 720x720/24fps/96f
(each of 16 poses held 6 frames), not image-to-video originals.
"""
import csv, json, math, os, random, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

ROOT = os.path.dirname(os.path.abspath(__file__))  # actions/
BASELINE = 374
TARGET_SRC_W = 626          # neutral bbox width in 720 source (input A proportion)
SRC_GROUND = 660            # ground line in 720 source frames

def key_rgba(rgb):
    """Magenta key + despill (generalized from task2 process_death.py)."""
    a = rgb.astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    excess = (np.minimum(r, b) - g).astype(np.int32)
    alpha = np.clip((90 - excess) * 255 // 65, 0, 255).astype(np.uint8)
    out = rgb.astype(np.float32)
    spill = np.clip(excess - 15, 0, None).astype(np.float32)
    mask = alpha < 255
    out[..., 0] = np.where(mask, np.maximum(0, out[..., 0] - spill * 0.75), out[..., 0])
    out[..., 2] = np.where(mask, np.maximum(0, out[..., 2] - spill * 0.75), out[..., 2])
    rgba = np.dstack([out.astype(np.uint8), alpha])
    rgba[alpha == 0, 0:3] = 0
    return rgba

def extract_dragons(sheet_path, cols, rows):
    """Return list of keyed RGBA crops, reading order, one per dragon."""
    im = Image.open(sheet_path).convert('RGB')
    a = np.asarray(im).astype(np.int16)
    excess = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]
    mask = excess < 60
    lab, n = ndimage.label(mask)
    comps = []
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(xs) < 0.004 * im.width * im.height:
            continue
        comps.append(dict(area=len(xs), cx=float(xs.mean()), cy=float(ys.mean()),
                          bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]))
    assert len(comps) == cols * rows, (sheet_path, len(comps), cols * rows)
    # cluster into rows by centroid y
    comps.sort(key=lambda c: c['cy'])
    row_groups = [comps[i*cols:(i+1)*cols] for i in range(rows)]
    ordered = []
    for grp in row_groups:
        ordered.extend(sorted(grp, key=lambda c: c['cx']))
    crops = []
    rgba_full = key_rgba(np.asarray(im))
    for c in ordered:
        x0, y0, x1, y1 = c['bbox']
        pad = 6
        x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
        x1, y1 = min(im.width - 1, x1 + pad), min(im.height - 1, y1 + pad)
        crops.append(Image.fromarray(rgba_full[y0:y1+1, x0:x1+1].copy(), 'RGBA'))
    return crops

def alpha_bbox(im, thr=24):
    a = np.asarray(im)[..., 3]
    ys, xs = np.where(a > thr)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

def resize_rgba_premult(im, size):
    arr = np.asarray(im).astype(np.float32)
    alpha = arr[..., 3:4] / 255.0
    prem = np.dstack([arr[..., :3] * alpha, arr[..., 3]])
    small = Image.fromarray(np.clip(prem, 0, 255).astype(np.uint8), 'RGBA').resize(size, Image.LANCZOS)
    s = np.asarray(small).astype(np.float32)
    sa = np.maximum(s[..., 3:4], 1.0) / 255.0
    rgb = np.clip(s[..., :3] / sa, 0, 255)
    out = np.dstack([rgb, s[..., 3]]).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0
    return Image.fromarray(out, 'RGBA')

def sharpen_rgb(im):
    r, g, b, a = im.split()
    rgb = Image.merge('RGB', (r, g, b)).filter(
        ImageFilter.UnsharpMask(radius=2, percent=150, threshold=1))
    out = rgb.convert('RGBA'); out.putalpha(a)
    arr = np.asarray(out).copy(); arr[arr[..., 3] == 0, :3] = 0
    return Image.fromarray(arr, 'RGBA')

def place(crop, scale, canvas_size, center_x, bottom_y):
    """Scale crop, place its alpha bbox centered at center_x, bottom at bottom_y."""
    nw = max(1, round(crop.width * scale)); nh = max(1, round(crop.height * scale))
    resized = resize_rgba_premult(crop, (nw, nh))
    bb = alpha_bbox(resized)
    px = round(center_x - (bb[0] + bb[2]) / 2)
    py = round(bottom_y - bb[3])
    canvas = Image.new('RGBA', canvas_size, (0, 0, 0, 0))
    canvas.alpha_composite(resized, (px, py))
    return canvas

def margins_of(im):
    bb = alpha_bbox(im)
    return bb, [bb[0], bb[1], im.width - 1 - bb[2], im.height - 1 - bb[3]]

def save_atlas(cells, path):
    atlas = Image.new('RGBA', (384 * len(cells), 384), (0, 0, 0, 0))
    for i, c in enumerate(cells):
        atlas.alpha_composite(c, (i * 384, 0))
    atlas.save(path)
    qpath = path.replace('.png', '-quantized.png')
    try:
        q = atlas.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
    except Exception:
        q = atlas.convert('P', palette=Image.Palette.ADAPTIVE, colors=256)
    q.save(qpath)
    return path, qpath

def save_gif(cells, path, ms, bg=(255, 0, 255, 255)):
    frames = []
    for c in cells:
        f = Image.new('RGBA', (384, 384), bg); f.alpha_composite(c)
        frames.append(f.convert('P', palette=Image.Palette.ADAPTIVE, colors=256))
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=ms, loop=0)

def contact_sheet(cells, path, labels):
    try:
        font = ImageFont.load_default(size=26)
    except Exception:
        font = ImageFont.load_default()
    sheet = Image.new('RGB', (4 * 384, 4 * 384), (255, 0, 255))
    d = ImageDraw.Draw(sheet)
    for i, c in enumerate(cells):
        x, y = (i % 4) * 384, (i // 4) * 384
        cell = Image.new('RGBA', (384, 384), (255, 0, 255, 255)); cell.alpha_composite(c)
        sheet.paste(cell.convert('RGB'), (x, y))
        d.rectangle([x, y, x + (196 if 'CONTACT' in labels[i] else 118), y + 34], fill=(0, 0, 0))
        d.text((x + 6, y + 4), labels[i], fill=(255, 255, 255), font=font)
    sheet.save(path, quality=92)

# ---------------- effect (procedural) ----------------
def effect_cells(contact=10):
    """Shockwave ring + ground cracks + rock particles, transparent 384 cells.
    Programmatically drawn (no generated imagery). Empty before contact."""
    SS = 2
    cx, cy = 218 * SS, 342 * SS
    rng = random.Random(42)
    cracks = []
    for k in range(10):
        ang = math.radians(-168 + k * 37 + rng.uniform(-8, 8))
        cracks.append((ang, rng.uniform(0.75, 1.0),
                       [rng.uniform(-7, 7) * SS for _ in range(5)]))
    particles = []
    for _ in range(38):
        particles.append(dict(
            ang=math.radians(rng.uniform(-165, -15)),
            speed=rng.uniform(45, 125), up=rng.uniform(85, 175),
            size=rng.uniform(4.5, 11), rot=rng.uniform(0, 6.28),
            shade=rng.choice([(74, 58, 46), (96, 74, 54), (58, 46, 38), (120, 88, 58)])))
    # frame -> (ring_rx, ring_alpha, crack_frac, crack_alpha)
    plan = {10: (30, 255, 0.35, 255), 11: (54, 245, 0.58, 250),
            12: (78, 220, 0.80, 240), 13: (100, 185, 0.95, 225),
            14: (118, 145, 1.0, 205), 15: (128, 100, 1.0, 175),
            16: (132, 60, 1.0, 140)}
    cells = []
    for frame in range(1, 17):
        big = Image.new('RGBA', (384 * SS, 384 * SS), (0, 0, 0, 0))
        if frame in plan:
            rx, ra, cfrac, ca = plan[frame]
            rx *= SS; ry = rx * 0.20
            d = ImageDraw.Draw(big)
            # dust disc
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
                      fill=(196, 128, 66, int(ra * 0.34)))
            # cracks (dark groove + amber core)
            for ang, lf, jitters in cracks:
                length = 150 * SS * cfrac * lf
                pts = [(cx, cy)]
                for s in range(1, 6):
                    t = s / 5
                    px = cx + math.cos(ang) * length * t + jitters[s-1] * math.sin(ang) * t
                    py = cy + math.sin(ang) * length * 0.42 * t - jitters[s-1] * 0.25 * t
                    px = min(max(px, 38 * SS), 346 * SS)
                    py = min(max(py, 302 * SS), 366 * SS)
                    pts.append((px, py))
                d.line(pts, fill=(38, 24, 16, ca), width=8 * SS, joint='curve')
                d.line(pts, fill=(255, 122, 26, ca), width=3 * SS, joint='curve')
            # shockwave rings
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
                      outline=(255, 120, 30, int(ra * 0.45)), width=13 * SS)
            d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
                      outline=(255, 170, 60, ra), width=6 * SS)
            r2 = rx * 0.72
            d.ellipse([cx - r2, cy - r2 * 0.20, cx + r2, cy + r2 * 0.20],
                      outline=(255, 200, 100, int(ra * 0.85)), width=4 * SS)
            # particles: t seconds-ish steps since contact
            t = (frame - contact) * 0.55 + 0.35
            for p in particles:
                vx = math.cos(p['ang']) * p['speed']
                x = cx / SS + vx * t * 0.9
                y = cy / SS - p['up'] * t + 88 * t * t
                if y > 358 or x < 40 or x > 344 or y < 252:
                    continue
                s = p['size']; pa = int(ra * 0.95)
                pts = []
                for k in range(5):
                    a2 = p['rot'] + k * 1.257
                    pts.append(((x + math.cos(a2) * s) * SS, (y + math.sin(a2) * s * 0.8) * SS))
                d.polygon(pts, fill=p['shade'] + (pa,), outline=(255, 140, 40, pa))
        cells.append(big.resize((384, 384), Image.LANCZOS))
    return cells

# ---------------- per-action build ----------------
ACTIONS = {
    'attack': dict(
        sheets=[('attack-sheet1.webp', 2, 2, 1), ('attack-sheet2.webp', 4, 3, 16)],
        ms=70, contact=9, airborne={},
        defects={
            5: 'front leg raised reads slightly arm-like',
            6: 'front leg raised reads slightly arm-like; similar to frame 5',
            9: 'CONTACT: front foot forward-planted; sole-to-ground read is soft',
            10: 'impact hold very similar to frame 9',
            11: 'recoil very similar to frames 9-10',
            12: 'recovery start very similar to frame 11',
        }),
    'skill': dict(
        sheets=[('skill-sheet1.webp', 4, 2, 1), ('skill-sheet2.webp', 4, 2, 16)],
        ms=105, contact=10, airborne={9: 40},  # source-px above ground
        defects={
            3: 'tail club droops down, inconsistent with other frames',
            5: 'rearing upright; front legs read arm-like',
            6: 'rearing upright; front legs read arm-like',
            7: 'peak rear very similar to frame 6',
            9: 'descending with hind feet also off ground (leap-like); placed airborne',
            10: 'CONTACT/RELEASE: both front feet planted; effect starts here',
            11: 'impact hold similar to frame 10',
            12: 'recoil similar to frame 11',
        }),
}

def build(name, cfg):
    base = os.path.join(ROOT, name)
    for sub in ('source/frames720', 'source/frames96', 'atlas', 'frames', 'qc', 'prompt'):
        os.makedirs(os.path.join(base, sub), exist_ok=True)
    crops = []       # (crop_rgba, sheet_scale_to_source)
    for sheet, cols, rows, neutral_frame in cfg['sheets']:
        sheet_crops = extract_dragons(os.path.join(base, 'source', sheet), cols, rows)
        # neutral reference: first sheet -> frame1; second sheet -> last frame
        ref = sheet_crops[0] if neutral_frame == 1 else sheet_crops[-1]
        ref_w = alpha_bbox(ref)[2] - alpha_bbox(ref)[0] + 1
        factor = TARGET_SRC_W / ref_w
        print(name, sheet, 'ref_bbox_w', ref_w, 'factor', round(factor, 4))
        crops.extend((c, factor) for c in sheet_crops)
    assert len(crops) == 16

    cells, src_frames, rows = [], [], []
    prev_centroid = None
    for i, (crop, factor) in enumerate(crops, 1):
        lift_src = cfg['airborne'].get(i, 0)
        # 720 source frame on magenta
        src = place(crop, factor, (720, 720), 360, SRC_GROUND - lift_src)
        src_rgb = Image.new('RGBA', (720, 720), (255, 0, 255, 255))
        src_rgb.alpha_composite(src)
        src_path = os.path.join(base, 'source/frames720', f'frame_{i:02d}.png')
        src_rgb.convert('RGB').save(src_path)
        src_frames.append(src_rgb.convert('RGB'))
        sbb, sm = margins_of(src)
        # atlas cell: scale 0.50 from 720 source
        cell_raw = place(crop, factor * 0.50, (384, 384), 192, BASELINE - lift_src // 2)
        cell = sharpen_rgb(cell_raw)
        # re-zero RGB where alpha 0 after sharpen
        arr = np.asarray(cell).copy(); arr[arr[..., 3] == 0, :3] = 0
        cell = Image.fromarray(arr, 'RGBA')
        cell.save(os.path.join(base, 'frames', f'{name}-frame-{i:02d}.png'))
        cells.append(cell)
        abb, am = margins_of(cell)
        alpha = arr[..., 3]
        ys, xs = np.where(alpha > 24)
        wts = alpha[alpha > 24].astype(float)
        cx = float((xs * wts).sum() / wts.sum()); cy = float((ys * wts).sum() / wts.sum())
        step = None if prev_centroid is None else round(math.hypot(cx - prev_centroid[0], cy - prev_centroid[1]), 2)
        prev_centroid = (cx, cy)
        rows.append(dict(
            atlas_frame=i, source_frame=(i - 1) * 6,
            source_margins_LTRB=sm, source_touch_edge=bool(min(sm) <= 2),
            atlas_bbox=abb, atlas_margins_LTRB=am,
            content_width_px=abb[2] - abb[0] + 1, content_height_px=abb[3] - abb[1] + 1,
            centroid_xy=[round(cx, 2), round(cy, 2)], centroid_step_px=step,
            contact=bool(i == cfg['contact']),
            known_defects=cfg['defects'].get(i, '')))
        print(name, i, 'src_margins', sm, 'atlas_margins', am,
              'w/h', abb[2]-abb[0]+1, abb[3]-abb[1]+1, 'step', step)

    # 96 held frames for MP4 assembly
    for n in range(96):
        src_frames[n // 6].save(os.path.join(base, 'source/frames96', f'frame_{n:03d}.png'))

    atlas_path, q_path = save_atlas(cells, os.path.join(base, 'atlas', f'atlas-{name}-6144x384.png'))
    gif_path = os.path.join(base, 'atlas', f'{name}-preview-{cfg["ms"]}ms.gif')
    save_gif(cells, gif_path, cfg['ms'])
    sheet_path = os.path.join(base, 'qc', f'{name}-contact-sheet.jpg')
    contact_sheet(cells, sheet_path,
                  [f"{i}/16" + (' CONTACT' if i == cfg['contact'] else '') for i in range(1, 17)])

    extra = {}
    if name == 'skill':
        eff = effect_cells(contact=cfg['contact'])
        for i, c in enumerate(eff, 1):
            c.save(os.path.join(base, 'frames', f'skill-effect-frame-{i:02d}.png'))
            if np.asarray(c)[..., 3].max() > 24:
                ebb, em = margins_of(c)
            else:
                ebb, em = None, None
            rows[i-1]['effect_bbox'] = ebb
            rows[i-1]['effect_margins_LTRB'] = em
        eff_atlas, eff_q = save_atlas(eff, os.path.join(base, 'atlas', 'atlas-skill-effect-6144x384.png'))
        comp = []
        for body, e in zip(cells, eff):
            back = e.copy(); back.paste((0, 0, 0, 0), (0, 342, 384, 384))
            front = e.copy(); front.paste((0, 0, 0, 0), (0, 0, 384, 342))
            c = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
            c.alpha_composite(back); c.alpha_composite(body); c.alpha_composite(front)
            comp.append(c)
            comp[-1].save(os.path.join(base, 'frames', f'skill-composite-frame-{len(comp):02d}.png'))
        comp_gif = os.path.join(base, 'atlas', f'skill-composite-preview-{cfg["ms"]}ms.gif')
        save_gif(comp, comp_gif, cfg['ms'])
        comp_sheet = os.path.join(base, 'qc', 'skill-composite-contact-sheet.jpg')
        contact_sheet(comp, comp_sheet,
                      [f"{i}/16" + (' CONTACT' if i == cfg['contact'] else '') for i in range(1, 17)])
        eff_gif = os.path.join(base, 'atlas', f'skill-effect-preview-{cfg["ms"]}ms.gif')
        save_gif(eff, eff_gif, cfg['ms'], bg=(40, 40, 48, 255))
        extra = dict(effect_atlas=os.path.relpath(eff_atlas, base),
                     effect_atlas_quantized=os.path.relpath(eff_q, base),
                     effect_method='procedural drawing (ring+cracks+particles), empty frames 1-9, release frame 10',
                     composite_gif=os.path.relpath(comp_gif, base),
                     composite_contact_sheet=os.path.relpath(comp_sheet, base),
                     effect_gif=os.path.relpath(eff_gif, base))

    atlas_mins = [min(r['atlas_margins_LTRB'][k] for r in rows) for k in range(4)]
    src_mins = [min(r['source_margins_LTRB'][k] for r in rows) for k in range(4)]
    summary = dict(
        character='岩甲地龍', action=name, contact_frame=cfg['contact'],
        method=('pose-sheet extraction (no image-to-video tool in this session); '
                'MP4 assembled from 16 poses held 6 frames each, 720x720 24fps 96f'),
        frames=16, cell_size=[384, 384], atlas_size=[6144, 384],
        ms_per_frame=cfg['ms'], total_ms=cfg['ms'] * 16, loop=False,
        gif_preview_loops_for_inspection=True,
        baseline_y=BASELINE, scale_from_720=0.50,
        source_frames_96='each pose held 6 frames; selected source frames 0,6,...,90',
        source720_min_margins_LTRB=src_mins,
        atlas16_min_margins_LTRB=atlas_mins,
        atlas=os.path.relpath(atlas_path, base),
        atlas_quantized=os.path.relpath(q_path, base),
        gif=os.path.relpath(gif_path, base),
        contact_sheet=os.path.relpath(sheet_path, base),
        rows=rows, **extra)
    with open(os.path.join(base, 'qc', 'qc.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    with open(os.path.join(base, 'qc', 'qc.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['圖集格號', '來源格號(96格中,0起)', '來源左邊距', '來源上邊距', '來源右邊距',
                    '來源下邊距', '來源碰邊', '圖集左邊距', '圖集上邊距', '圖集右邊距',
                    '圖集下邊距', '內容寬px', '內容高px', '重心x', '重心y', '錨點步移px',
                    '接觸格', '已知瑕疵'] +
                   (['特效左邊距', '特效上邊距', '特效右邊距', '特效下邊距'] if name == 'skill' else []))
        for r in rows:
            row = [r['atlas_frame'], r['source_frame'], *r['source_margins_LTRB'],
                   r['source_touch_edge'], *r['atlas_margins_LTRB'],
                   r['content_width_px'], r['content_height_px'], *r['centroid_xy'],
                   r['centroid_step_px'], r['contact'], r['known_defects']]
            if name == 'skill':
                row += r['effect_margins_LTRB'] if r['effect_margins_LTRB'] else ['', '', '', '']
            w.writerow(row)
    print(name, 'atlas_mins', atlas_mins, 'src_mins', src_mins)
    return summary

if __name__ == '__main__':
    for name, cfg in ACTIONS.items():
        build(name, cfg)
    print('done')
