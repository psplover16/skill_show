#!/usr/bin/env python3
"""Skill v4: stabilize head jitter frames 11-16, keep v3 body/effect otherwise.
Method: per-frame upper-body weighted warp. Displacement weight =1 above y=260,
smoothstep to 0 at y=340, so feet/baseline y=374 stay planted, head/torso move
onto a smooth recovery curve anchored at frame10 (contact) and frame16 (idle).
No morph of face/armor, no new video, effect v3 unchanged (only dx sync <=3px
is NOT applied to effect: feet stay, so effect stays aligned)."""
import os, json, math, base64, shutil
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.expanduser('~/workspace/skill-show-20270102/task3-dragon-rock-armor/actions')
SKILL = os.path.join(ROOT, 'skill')
V4 = os.path.join(ROOT, 'skill-v4')
YOUR = os.path.expanduser('~/workspace/your_files')
CELL = 384

def head_centroid(im):
    a = np.array(im)[:, :, 3]
    ys, xs = np.where(a > 16)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    m = (xs >= x0 + 0.72 * (x1 - x0)) & (ys <= y0 + 0.50 * (y1 - y0))
    return float(xs[m].mean()), float(ys[m].mean()), (int(x0), int(y0), int(x1), int(y1)), (float(xs.mean()), float(ys.mean()))

def warp(im, dx, dy):
    """Shift upper body by (dx,dy), weight fading to 0 at feet. Premultiplied bilinear."""
    arr = np.array(im).astype(np.float32)
    alpha = arr[:, :, 3:4] / 255.0
    prem = np.concatenate([arr[:, :, :3] * alpha, arr[:, :, 3:4]], axis=2)
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.clip((340.0 - yy) / 80.0, 0, 1)
    weight = t * t * (3 - 2 * t)  # smoothstep
    sx = xx - dx * weight
    sy = yy - dy * weight
    x0 = np.floor(sx).astype(int); y0 = np.floor(sy).astype(int)
    fx = (sx - x0)[:, :, None]; fy = (sy - y0)[:, :, None]
    def sample(xs_, ys_):
        xs_c = np.clip(xs_, 0, w - 1); ys_c = np.clip(ys_, 0, h - 1)
        v = prem[ys_c, xs_c]
        inside = ((xs_ >= 0) & (xs_ < w) & (ys_ >= 0) & (ys_ < h))[:, :, None]
        return np.where(inside, v, 0)
    out = (sample(x0, y0) * (1 - fx) * (1 - fy) + sample(x0 + 1, y0) * fx * (1 - fy)
           + sample(x0, y0 + 1) * (1 - fx) * fy + sample(x0 + 1, y0 + 1) * fx * fy)
    a = out[:, :, 3:4]
    rgb = np.where(a > 0.5, out[:, :, :3] * 255.0 / np.maximum(a, 1), 0)
    res = np.concatenate([np.clip(rgb, 0, 255), np.clip(a, 0, 255)], axis=2).astype(np.uint8)
    return Image.fromarray(res, 'RGBA')

body = [Image.open(os.path.join(SKILL, 'frames', f'skill-frame-{i:02d}.png')).convert('RGBA') for i in range(1, 17)]
eff = [Image.open(os.path.join(SKILL, 'frames', f'skill-effect-frame-{i:02d}.png')).convert('RGBA') for i in range(1, 17)]
before = [head_centroid(b) for b in body]

# Smooth target head curve frames 11-15: monotonic recovery 10 -> 16
# frame10 head y=269.1 (contact), frame11 dips to 276.2, then oscillates 254-262, frame16=257.2
target = {11: (292.0, 270.0), 12: (293.5, 264.0), 13: (294.5, 261.0), 14: (295.5, 259.0), 15: (296.0, 258.0)}
v4body, corrections = [], {}
for i, b in enumerate(body, 1):
    if i in target:
        hx, hy = before[i - 1][0], before[i - 1][1]
        dx, dy = target[i][0] - hx, target[i][1] - hy
        nb = warp(b, dx, dy)
        # one refinement pass based on measured centroid
        mx, my = head_centroid(nb)[0], head_centroid(nb)[1]
        rdx, rdy = target[i][0] - mx, target[i][1] - my
        if abs(rdx) > 0.4 or abs(rdy) > 0.4:
            nb = warp(nb, rdx, rdy); dx += rdx; dy += rdy
        corrections[i] = dict(dx=round(dx, 2), dy=round(dy, 2))
        v4body.append(nb)
    else:
        v4body.append(b.copy())
after = [head_centroid(b) for b in v4body]

def steps(metrics, lo=10, hi=16):
    s = []
    for i in range(lo, hi):
        (x1, y1), (x2, y2) = (metrics[i - 1][0], metrics[i - 1][1]), (metrics[i][0], metrics[i][1])
        s.append(dict(frame=f'{i}->{i+1}', dx=round(x2 - x1, 2), dy=round(y2 - y1, 2),
                      dist=round(math.hypot(x2 - x1, y2 - y1), 2)))
    return s

def summarize(metrics):
    s = steps(metrics)
    dys = [abs(x['dy']) for x in s]; ds = [x['dist'] for x in s]
    ys11 = [metrics[i - 1][1] for i in range(11, 17)]
    return dict(steps=s, max_step_px=max(ds), max_abs_dy_px=max(dys),
                mean_step_px=round(float(np.mean(ds)), 2),
                head_y_11_16=[round(y, 1) for y in ys11],
                head_y_std_11_16=round(float(np.std(ys11)), 2),
                head_y_range_11_16=round(max(ys11) - min(ys11), 1))

qc = dict(action='skill', version='v4-head-stabilized', contact_frame=10, ms=105,
          atlas='6144x384', effect='v3 unchanged (smoke+stones, no yellow ground)',
          method='upper-body weighted warp frames11-15, feet planted baseline y=374, anchored frame10/16',
          corrections=corrections, before=summarize(before), after=summarize(after),
          margins_after=[[int(m[2][0]), int(m[2][1]), int(383 - m[2][2]), int(383 - m[2][3])] for m in after])
print(json.dumps(qc, ensure_ascii=False, indent=1))

# composite: effect, body, foreground effect strip (same as v3 build)
comp = []
for b, e in zip(v4body, eff):
    c = Image.new('RGBA', (CELL, CELL), (0, 0, 0, 0))
    c.alpha_composite(e); c.alpha_composite(b)
    fa = np.array(e); fa[:296, :, 3] = 0
    c.alpha_composite(Image.fromarray(fa.astype(np.uint8), 'RGBA'))
    comp.append(c)

def save_atlas(frames, path):
    atlas = Image.new('RGBA', (CELL * 16, CELL), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        atlas.alpha_composite(f, (i * CELL, 0))
    atlas.save(path)
    atlas.quantize(colors=256, method=Image.Quantize.FASTOCTREE).save(path.replace('.png', '-quantized.png'))
    return atlas

def save_gif(frames, path, ms=100):
    bg_frames = []
    for f in frames:
        bg = Image.new('RGBA', (CELL, CELL), (24, 22, 30, 255)); bg.alpha_composite(f)
        bg_frames.append(bg.convert('RGB'))
    bg_frames[0].save(path, save_all=True, append_images=bg_frames[1:], duration=ms, loop=0)

def contact_sheet(frames, path, labels):
    sheet = Image.new('RGB', (CELL * 4, CELL * 4), (255, 0, 255))
    d = ImageDraw.Draw(sheet)
    for idx, f in enumerate(frames):
        bg = Image.new('RGBA', (CELL, CELL), (255, 0, 255, 255)); bg.alpha_composite(f)
        x, y = (idx % 4) * CELL, (idx // 4) * CELL
        sheet.paste(bg.convert('RGB'), (x, y))
        d.rectangle([x, y, x + 150, y + 20], fill=(0, 0, 0))
        d.text((x + 4, y + 4), labels[idx], fill=(255, 255, 255))
    sheet.save(path, quality=90)

labels = [f'{i}/16' + (' CONTACT' if i == 10 else '') for i in range(1, 17)]
for i, (b, e, c) in enumerate(zip(v4body, eff, comp), 1):
    b.save(os.path.join(V4, 'frames', f'skill-v4-frame-{i:02d}.png'))
    e.save(os.path.join(V4, 'frames', f'skill-v4-effect-frame-{i:02d}.png'))
    c.save(os.path.join(V4, 'frames', f'skill-v4-composite-frame-{i:02d}.png'))
save_atlas(v4body, os.path.join(V4, 'atlas', 'atlas-skill-v4-6144x384.png'))
save_atlas(eff, os.path.join(V4, 'atlas', 'atlas-skill-v4-effect-6144x384.png'))
save_gif(comp, os.path.join(V4, 'atlas', 'skill-v4-composite-preview-105ms.gif'))
contact_sheet(comp, os.path.join(V4, 'qc', 'skill-v4-composite-contact-sheet.jpg'), labels)
contact_sheet(v4body, os.path.join(V4, 'qc', 'skill-v4-body-contact-sheet.jpg'), labels)
with open(os.path.join(V4, 'qc', 'qc-v4.json'), 'w') as f:
    json.dump(qc, f, ensure_ascii=False, indent=1)
with open(os.path.join(V4, 'prompt', 'method-v4.txt'), 'w') as f:
    f.write('skill v4: no new video. v3 body/effect retained; frames11-15 upper-body weighted warp '
            '(weight 1 above y260, smoothstep to 0 at y340, feet planted) onto smooth head recovery curve '
            'anchored frame10 contact and frame16 idle. Corrections: ' + json.dumps(corrections) + '\n')

shutil.copy(os.path.join(V4, 'atlas', 'skill-v4-composite-preview-105ms.gif'),
            os.path.join(YOUR, '岩甲地龍-skill-v4-預覽.gif'))
shutil.copy(os.path.join(V4, 'qc', 'skill-v4-composite-contact-sheet.jpg'),
            os.path.join(YOUR, '岩甲地龍-skill-v4-連續圖.jpg'))

# comparison HTML v3 vs v4 (self-contained)
def b64(path):
    with open(path, 'rb') as fh:
        return base64.b64encode(fh.read()).decode()
v3gif = b64(os.path.join(YOUR, '岩甲地龍-skill-預覽.gif'))
v4gif = b64(os.path.join(YOUR, '岩甲地龍-skill-v4-預覽.gif'))
v3sheet = b64(os.path.join(YOUR, '岩甲地龍-skill-連續圖.jpg'))
v4sheet = b64(os.path.join(YOUR, '岩甲地龍-skill-v4-連續圖.jpg'))
rows = ''
for sb, sa in zip(qc['before']['steps'], qc['after']['steps']):
    rows += f"<tr><td>{sb['frame']}</td><td>{sb['dy']:+.1f}</td><td>{sb['dist']:.1f}</td><td>{sa['dy']:+.1f}</td><td>{sa['dist']:.1f}</td></tr>"
html = f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<title>岩甲地龍 skill 地裂踐踏 v3 vs v4</title>
<style>body{{background:#18161e;color:#eee;font-family:sans-serif;margin:24px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:20px}}img{{max-width:100%}}
table{{border-collapse:collapse}}td,th{{border:1px solid #555;padding:6px 12px;text-align:center}}
.card{{background:#23202c;padding:16px;border-radius:12px}}</style></head><body>
<h1>岩甲地龍 skill 地裂踐踏 v3 vs v4</h1>
<p>v4 不生影片，保留 v3 本體與特效（煙塵＋石子、無黃色地面），只把第 11–15 格上半身做加權位移校正，腳底不動，頭部回到平滑收招曲線。16 格、105ms/格、接觸格第 10 格。</p>
<div class="grid">
<div class="card"><h2>v3 現版</h2><img src="data:image/gif;base64,{v3gif}"><img src="data:image/jpeg;base64,{v3sheet}"></div>
<div class="card"><h2>v4 優化版</h2><img src="data:image/gif;base64,{v4gif}"><img src="data:image/jpeg;base64,{v4sheet}"></div>
</div>
<h2>頭部錨點抖動量化（第 10→16 格）</h2>
<p>v3：最大步移 {qc['before']['max_step_px']}px、頭部 y 範圍 {qc['before']['head_y_range_11_16']}px、標準差 {qc['before']['head_y_std_11_16']}px<br>
v4：最大步移 {qc['after']['max_step_px']}px、頭部 y 範圍 {qc['after']['head_y_range_11_16']}px、標準差 {qc['after']['head_y_std_11_16']}px</p>
<table><tr><th>格</th><th>v3 dy</th><th>v3 步移</th><th>v4 dy</th><th>v4 步移</th></tr>{rows}</table>
</body></html>"""
with open(os.path.join(YOUR, '岩甲地龍-skill-v4-展示.html'), 'w') as f:
    f.write(html)
print('done')
