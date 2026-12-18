#!/usr/bin/env python3
"""魔神v16:召喚眷屬頭部位置相反(頭朝左改朝右,頸軸翻轉);
熔核炮/脫殼後普攻改怪物右腳(後腳,畫面左側腳掌)質心對齊form-idle。"""
import os
import numpy as np
__file__ = os.path.abspath('tools/x.py')
src = open('tools/fix-lava-overlord-height-centroid.py').read()
exec(src.split("o = Mon('lava-overlord')")[0])
o = Mon('lava-overlord'); results = {}

# --- 召喚:眷屬頭部翻轉(第5-12格有眷屬) ---
fs = o.frames('skill-summon'); new = []
for i, f in enumerate(fs):
    if i < 4:
        new.append(f); continue
    arr = np.asarray(f).copy()
    # 眷屬頭+上頸區: x>=262, y<332, 繞頸軸 x=296 水平翻轉
    # 頭+全頸翻轉: y<352, 框262:330中心296=頸軸; 下段x<280是錘不翻
    region = arr[:352, 262:330].copy()
    region[332:, :18] = 0  # x262-279 錘區不參與
    flipped = region[:, ::-1]
    keep = arr[:352, 262:330].copy()
    arr[:352, 262:330, 3] = 0
    arr[332:352, 262:280] = keep[332:352, :18]  # 錘原樣保留
    mask = flipped[:, :, 3] > 0
    sub = arr[:352, 262:330]
    sub[mask] = flipped[mask]
    arr[:352, 262:330] = sub
    # 下頸聯集原圖加粗頸基,避免翻轉後斷頸
    orig = region.copy(); orig[332:, :18] = 0
    m2 = orig[330:, :, 3] > 0
    sub2 = arr[330:352, 262:330]
    sub2[m2] = orig[330:][m2]
    arr[330:352, 262:330] = sub2
    new.append(Image.fromarray(arr, 'RGBA'))
sheet('技能 熔岩眷屬召喚（眷屬頭朝右）', new,
      '~/workspace/your_files/lava-overlord-skill-summon-frames-v6.jpg')
results['skill-summon'] = o.save('skill-summon', new)
print('summon bbox', [bbox(f) for f in new])

# --- 右腳質心 ---
def right_foot(f):
    """怪物右腳=後腳,畫面左側腳掌:y368-376最左寬簇中心。"""
    a = alpha(f); cols = np.where(a[368:376].sum(0) > 1)[0]; cl = []
    for c in cols:
        if cl and c - cl[-1][-1] <= 3: cl[-1].append(c)
        else: cl.append([c])
    cl = [c for c in cl if len(c) > 5 and c[0] < 200]
    if not cl: return None
    c = cl[0]; return (c[0] + c[-1]) / 2

TARGET = float(np.median([right_foot(f) for f in o.frames('form-idle')
                          if right_foot(f) is not None]))
print('form-idle right foot target', TARGET)

for key in ['skill-core', 'form-attack']:
    fs = o.frames(key)
    feet = [right_foot(f) for f in fs]
    print(key, 'feet before', feet)
    dxs = []
    for v in feet:
        dxs.append(None if v is None else int(round(TARGET - v)))
    # 缺測格(火焰遮腳)以鄰格內插
    for i, d in enumerate(dxs):
        if d is None:
            prev = next((dxs[j] for j in range(i - 1, -1, -1) if dxs[j] is not None), 0)
            nxt = next((dxs[j] for j in range(i + 1, len(dxs)) if dxs[j] is not None), prev)
            dxs[i] = int(round((prev + nxt) / 2))
    print(key, 'dx', dxs)
    new = []
    for f, dx in zip(fs, dxs):
        nf = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
        nf.alpha_composite(f, (dx, 0)); new.append(nf)
    print(key, 'feet after', [right_foot(f) for f in new],
          'margins', [(bbox(f)[0], 384 - bbox(f)[2]) for f in new])
    sheet(o.mon['actions'][key]['name'] + '（右腳質心）', new,
          f'~/workspace/your_files/lava-overlord-{key}-frames-v6.jpg')
    results[key] = o.save(key, new)
    if key == 'skill-core':
        cfs = o.frames('skill-core-combined'); cnew = []
        for f, dx in zip(cfs, dxs):
            nf = Image.new('RGBA', (768, 384), (0, 0, 0, 0))
            nf.alpha_composite(f, (dx, 0)); cnew.append(nf)
        results['skill-core-combined'] = o.save('skill-core-combined', cnew)

for key in results:
    for i, f in enumerate(o.frames(key), 1):
        bb = bbox(f)
        assert bb[0] >= 20 and f.width - bb[2] >= 20, (key, i, bb)
o.finish(' 2026-12-19 魔神v16:召喚眷屬頭部位置相反(頭朝左改朝右,頸軸翻轉第5-12格);'
         '熔核炮/脫殼後普攻改怪物右腳(後腳畫面左側腳掌)質心對齊form-idle逐格平移,'
         '熔核炮組合同步dx。',
         results, '~/workspace/your_files/lava-check-11-v15.html',
         '~/workspace/your_files/lava-check-11-v16.html')
print('DONE')
