#!/usr/bin/env python3
"""Registration v2 for rockwing roar 16 frames.

Fixes per Renxun: (1) monster height bobbing up/down, (2) body X centroid sway.
- Height: horn-tip (bbox top, verified head) to foot aligned to TARGET_H via
  per-frame uniform scale. Crouch frames F06-F09: head top is naturally at
  standing height in this set, so derived scale ~1.000 (no stretching).
- X anchor: body-core centroid = centroid of non-magenta pixels with
  150<=y<1000 and x>=580 (head/torso/arms/pelvis; excludes most of tail).
  Aligned to TARGET_X by translation. Tail moves with body.
- Foot baseline aligned to FOOT_TARGET.
Iterates twice: re-measure output, correct residual scale/dx.
"""
import os, hashlib, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.expanduser('~/workspace/goals/16/hidden_files/rockwing-roar')
SRC = os.path.join(ROOT, 'final', 'unsharpened')
OUT = os.path.join(ROOT, 'final-v2')
PURE = (255, 0, 255)
FOOT_TARGET = 1565
TARGET_H = 1512          # horn tip to foot
TARGET_X = 872           # body-core centroid x
ANCHOR_Y = (150, 1000)
ANCHOR_XMIN = 580

def mask(a):
    return ~((a[:, :, 0] > 180) & (a[:, :, 1] < 90) & (a[:, :, 2] > 180))

def near_magenta(a):
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    return (r > 140) & (b > 140) & (g < 130) & (r - g > 70) & (b - g > 70)

def measure(im):
    a = np.array(im).astype(int)
    m = mask(a)
    ys, xs = np.where(m)
    sub = m[ANCHOR_Y[0]:ANCHOR_Y[1], ANCHOR_XMIN:]
    _, sxs = np.where(sub)
    return dict(top=int(ys.min()), foot=int(ys.max()),
                height=int(ys.max() - ys.min() + 1),
                anchor_x=float(sxs.mean() + ANCHOR_XMIN),
                bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
                overall_cx=float(xs.mean()))

def transform(im, scale, dx, dy):
    """Uniform scale about image origin then translate, on pure magenta."""
    w, h = im.size
    nw, nh = round(w * scale), round(h * scale)
    resized = im.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new('RGB', (1600, 1600), PURE)
    canvas.paste(resized, (round(dx), round(dy)))
    arr = np.array(canvas).astype(int)
    arr[near_magenta(arr)] = PURE
    return Image.fromarray(arr.astype('uint8'))

def main():
    os.makedirs(os.path.join(OUT, 'unsharpened'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'sharpened'), exist_ok=True)
    rows = []
    for i in range(1, 17):
        src = Image.open(os.path.join(SRC, f'rockwing-roar-F{i:02d}.png')).convert('RGB')
        before = measure(src)
        # initial transform: scale about (anchor_x, foot) -> (TARGET_X, FOOT_TARGET)
        scale = TARGET_H / before['height']
        dx = TARGET_X - scale * before['anchor_x']
        dy = FOOT_TARGET - scale * before['foot']
        out = transform(src, scale, dx, dy)
        # iterate corrections on residual height / anchor / foot
        for _ in range(3):
            m = measure(out)
            if abs(m['height'] - TARGET_H) <= 1 and abs(m['anchor_x'] - TARGET_X) <= 1.5 \
               and abs(m['foot'] - FOOT_TARGET) <= 1:
                break
            s2 = TARGET_H / m['height']
            # compose: out2 = s2*(out) + t, anchor->TARGET_X, foot->FOOT_TARGET
            tdx = TARGET_X - s2 * m['anchor_x']
            tdy = FOOT_TARGET - s2 * m['foot']
            out = transform(out, s2, tdx, tdy)
            dx, dy, scale = s2 * dx + tdx, s2 * dy + tdy, s2 * scale
        after = measure(out)
        up = os.path.join(OUT, 'unsharpened', f'rockwing-roar-F{i:02d}.png')
        out.save(up)
        # sharpened from unsharpened, body only, magenta restored exactly
        arr = np.array(out).astype(int)
        flat = near_magenta(arr)
        sharp = out.filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=2))
        sarr = np.array(sharp).astype(int)
        sarr[flat] = PURE
        # verify magenta pixels unchanged
        magenta_px = (arr[:, :, 0] == 255) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 255)
        changed = int((np.any(sarr != arr, axis=2) & magenta_px).sum())
        sp = os.path.join(OUT, 'sharpened', f'rockwing-roar-F{i:02d}.png')
        Image.fromarray(sarr.astype('uint8')).save(sp)
        # corners pure magenta?
        corners = [tuple(arr[0, 0]), tuple(arr[0, -1]), tuple(arr[-1, 0]), tuple(arr[-1, -1])]
        row = dict(frame=f'F{i:02d}', scale=round(scale, 5), dx=round(dx, 1), dy=round(dy, 1),
                   before=before, after=after,
                   margin_l=after['bbox'][0], margin_r=1599 - after['bbox'][2],
                   margin_t=after['bbox'][1], margin_b=1599 - after['bbox'][3],
                   sharpen_magenta_changed_px=changed,
                   corners_pure=all(c == PURE for c in corners))
        rows.append(row)
        print(f"F{i:02d} scale={scale:.4f} dx={dx:.0f} dy={dy:.0f} "
              f"H {before['height']}->{after['height']} top {before['top']}->{after['top']} "
              f"anchorX {before['anchor_x']:.0f}->{after['anchor_x']:.1f} foot {before['foot']}->{after['foot']} "
              f"margins L{row['margin_l']} R{row['margin_r']} T{row['margin_t']} B{row['margin_b']}")
    # summary stats
    def stats(key, subset=None):
        vals = [r[key] for r in rows if subset is None or r['frame'] in subset]
        return dict(min=min(vals), max=max(vals), span=max(vals) - min(vals))
    standing = [f'F{i:02d}' for i in range(1, 17) if i not in (6, 7, 8, 9)]
    summary = dict(
        height_before=stats('height', None) if False else None,
        standing_height_before=dict(min=min(r['before']['height'] for r in rows if r['frame'] in standing),
                                    max=max(r['before']['height'] for r in rows if r['frame'] in standing)),
        standing_height_after=dict(min=min(r['after']['height'] for r in rows if r['frame'] in standing),
                                   max=max(r['after']['height'] for r in rows if r['frame'] in standing)),
        all_height_before=dict(min=min(r['before']['height'] for r in rows),
                               max=max(r['before']['height'] for r in rows)),
        all_height_after=dict(min=min(r['after']['height'] for r in rows),
                              max=max(r['after']['height'] for r in rows)),
        anchor_before=dict(min=round(min(r['before']['anchor_x'] for r in rows), 1),
                           max=round(max(r['before']['anchor_x'] for r in rows), 1)),
        anchor_after=dict(min=round(min(r['after']['anchor_x'] for r in rows), 1),
                          max=round(max(r['after']['anchor_x'] for r in rows), 1)),
        foot_before=dict(min=min(r['before']['foot'] for r in rows),
                         max=max(r['before']['foot'] for r in rows)),
        foot_after=dict(min=min(r['after']['foot'] for r in rows),
                        max=max(r['after']['foot'] for r in rows)),
        min_margin_l=min(r['margin_l'] for r in rows),
        min_margin_r=min(r['margin_r'] for r in rows),
    )
    print(json.dumps(summary, indent=1))
    with open(os.path.join(OUT, 'registration-v2.json'), 'w') as f:
        json.dump(dict(method='per-frame uniform scale: horn-tip-to-foot height -> %d; '
                              'body-core centroid (y150-1000,x>=580) -> X %d; foot -> %d; '
                              'iterated residual correction' % (TARGET_H, TARGET_X, FOOT_TARGET),
                       target_h=TARGET_H, target_x=TARGET_X, foot_target=FOOT_TARGET,
                       summary=summary, frames=rows), f, indent=2, ensure_ascii=False)
    # contact sheet + QC overlay sheet (anchor line, top line, foot line)
    cell, label = 480, 36
    sheet = Image.new('RGB', (cell * 4, (cell + label) * 4), (20, 20, 20))
    qc = Image.new('RGB', (cell * 4, (cell + label) * 4), (20, 20, 20))
    d, dq = ImageDraw.Draw(sheet), ImageDraw.Draw(qc)
    for k in range(16):
        im = Image.open(os.path.join(OUT, 'unsharpened', f'rockwing-roar-F{k+1:02d}.png'))
        thumb = im.resize((cell, cell), Image.LANCZOS)
        x, y = (k % 4) * cell, (k // 4) * (cell + label)
        sheet.paste(thumb, (x, y + label)); d.text((x + 10, y + 8), f'F{k+1:02d}', fill=(255, 255, 255))
        qc.paste(thumb, (x, y + label)); dq.text((x + 10, y + 8), f'F{k+1:02d}', fill=(255, 255, 255))
        ax = x + TARGET_X * cell / 1600
        dq.line([(ax, y + label), (ax, y + label + cell)], fill=(0, 255, 255), width=2)
        for yy, col in [(FOOT_TARGET - TARGET_H + 1, (255, 255, 0)), (FOOT_TARGET, (0, 255, 0))]:
            ly = y + label + yy * cell / 1600
            dq.line([(x, ly), (x + cell, ly)], fill=col, width=2)
    sheet.save(os.path.join(OUT, 'contact-sheet-16.png'))
    qc.save(os.path.join(OUT, 'qc-overlay-sheet.png'))
    # GIF previews keyed on dark bg
    for ver in ['unsharpened', 'sharpened']:
        frames = []
        for i in range(1, 17):
            a = np.array(Image.open(os.path.join(OUT, ver, f'rockwing-roar-F{i:02d}.png')).convert('RGB')).astype(int)
            m = ~mask(a)
            bg = np.zeros_like(a); bg[:] = (24, 24, 32)
            comp = np.where(m[:, :, None], bg, a).astype('uint8')
            frames.append(Image.fromarray(comp).resize((560, 560), Image.LANCZOS))
        frames[0].save(os.path.join(OUT, f'preview-{ver}.gif'), save_all=True,
                       append_images=frames[1:], duration=120, loop=0)
    print('done')

if __name__ == '__main__':
    main()
