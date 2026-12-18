#!/usr/bin/env python3
"""魔神v18:脫殼後普攻整支重新生成(8格,左手持錘畫面右/右手托熔核畫面左上),
整支單一倍率大小一致,怪物右腳(後腳畫面左側腳掌)質心對齊form-idle。"""
import os
import numpy as np
from scipy import ndimage
__file__ = os.path.abspath('tools/x.py')
src = open('tools/fix-lava-overlord-height-centroid.py').read()
exec(src.split("o = Mon('lava-overlord')")[0])
o = Mon('lava-overlord'); results = {}

SRC = '/tmp/ovl-form-attack-v18/media-generation-create-one-8-frame-2d-game-spr-0-4df9c312-815c-42c9-b8ac-bdc2d6b0e1a1.webp'

def key_sheet(path):
    im = Image.open(path).convert('RGB'); arr = np.asarray(im).astype(np.int32)
    dist = np.sqrt((arr[:, :, 0] - 255) ** 2 + arr[:, :, 1] ** 2 + (arr[:, :, 2] - 255) ** 2)
    a = np.clip((dist - 70) / 60, 0, 1)
    rgba = np.dstack([np.asarray(im), (a * 255).astype(np.uint8)]).astype(np.int32)
    pink = (rgba[:, :, 2] > 70) & (rgba[:, :, 2] > rgba[:, :, 1] + 25) & (rgba[:, :, 1] < 170)
    rgba[pink, 3] = 0
    m = (rgba[:, :, 2] > rgba[:, :, 1] + 10) & (rgba[:, :, 3] > 0)
    rgba[m, 2] = rgba[m, 1]
    rgba = np.clip(rgba, 0, 255).astype(np.uint8)
    img = Image.fromarray(rgba, 'RGBA')
    mask = np.asarray(img)[:, :, 3] > 16
    lab, n = ndimage.label(mask)
    frames = [Image.new('RGBA', (512, 512), (0, 0, 0, 0)) for _ in range(8)]
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(xs) < 80:
            continue
        cx, cy = xs.mean(), ys.mean()
        col = min(3, int(cx // 512)); row = min(1, int(cy // 512)); idx = row * 4 + col
        comp = np.zeros_like(mask); comp[lab == i] = True
        piece = np.asarray(img).copy(); piece[~comp, 3] = 0
        p = Image.fromarray(piece, 'RGBA').crop((col * 512, row * 512, (col + 1) * 512, (row + 1) * 512))
        frames[idx].alpha_composite(p)
    return frames

def right_foot(f):
    a = alpha(f); cols = np.where(a[368:376].sum(0) > 1)[0]; cl = []
    for c in cols:
        if cl and c - cl[-1][-1] <= 3:
            cl[-1].append(c)
        else:
            cl.append([c])
    cl = [c for c in cl if len(c) > 5 and c[0] < 200]
    if not cl:
        return None
    c = cl[0]; return (c[0] + c[-1]) / 2

TARGET = float(np.median([right_foot(f) for f in o.frames('form-idle')
                          if right_foot(f) is not None]))
idle_h = float(np.median([bbox(f)[3] - bbox(f)[1] for f in o.frames('form-idle')]))
print('form-idle right foot target', TARGET, 'idle bbox h median', idle_h)

fs = key_sheet(SRC)
print('src bbox', [bbox(f) for f in fs])
# single scale for whole action: frame1/8 idle-like height -> idle height;
# cap so widest frame (strike flame) fits margin>=28 around right-foot anchor
s = idle_h / float(np.median([bbox(fs[0])[3] - bbox(fs[0])[1],
                              bbox(fs[7])[3] - bbox(fs[7])[1]]))
print('single scale', round(s, 4))

out = []
for f in fs:
    sc = f.resize((round(512 * s), round(512 * s)), Image.LANCZOS)
    bb = bbox(sc)
    # provisional place bottom 374, then measure right foot and shift
    tmp = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
    tmp.alpha_composite(sc, (0, 374 - bb[3]))
    rf = right_foot(tmp)
    assert rf is not None, 'right foot not found'
    dx = int(round(TARGET - rf))
    nf = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
    nf.alpha_composite(sc, (dx, 374 - bb[3]))
    out.append(nf)

print('right feet', [right_foot(f) for f in out])
print('bbox', [bbox(f) for f in out])
print('margins', [(bbox(f)[0], 384 - bbox(f)[2], bbox(f)[1]) for f in out])
for i, f in enumerate(out, 1):
    bb = bbox(f)
    assert bb[0] >= 25 and 384 - bb[2] >= 25 and bb[1] >= 20 and bb[3] >= 372, (i, bb)
    assert abs(right_foot(f) - TARGET) <= 1.5, (i, right_foot(f))

sheet('脫殼後 普通攻擊 熔岩重錘（重新生成）', out,
      '~/workspace/your_files/lava-overlord-form-attack-frames-v8.jpg')
results['form-attack'] = o.save('form-attack', out)
o.finish(' 2026-12-19 魔神v18:脫殼後普攻整支重新生成(8格,左手持錘畫面右/右手托熔核畫面左上,'
         '接觸格6砸地火焰),整支單一倍率大小一致,怪物右腳(後腳畫面左側腳掌)質心對齊form-idle。',
         results, '~/workspace/your_files/lava-check-11-v17.html',
         '~/workspace/your_files/lava-check-11-v18.html')
print('DONE')
