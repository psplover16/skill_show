#!/usr/bin/env python3
"""吞噬者星核震地质心改怪物右腳(2026-12-19 Lin):左右以怪物自身立場,
怪物朝畫面右邊,右腳=後腳(畫面左)。y>=355腳掌區間最左大區間中心
對齊idle中位,逐格水平平移不縮放。一次性變換,重跑前需還原圖集。"""
import base64, importlib.util, io, json, os, statistics
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(__file__), '..')
def load(n, p):
    s = importlib.util.spec_from_file_location(n, p)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
bv = load('bv', os.path.join(ROOT, 'tools/build-void.py'))
split = load('split', os.path.join(ROOT, 'tools/split-void-hd-showcase.py'))
D = os.path.join(ROOT, 'families/void/void-devourer')
YF = os.path.expanduser('~/workspace/your_files')
mj = json.load(open(os.path.join(D, 'monster.json')))

def frames(key):
    a = mj['actions'][key]
    im = Image.open(io.BytesIO(base64.b64decode(
        open(os.path.join(D, a['atlas'] + '.b64')).read()))).convert('RGBA')
    fw = im.width // a['frames']
    return a, [im.crop((i*fw, 0, (i+1)*fw, 384)) for i in range(a['frames'])]

def rightfoot(f):
    """怪物右腳(後腳,畫面左):y>=355最左大區間=右腳腳掌中心。"""
    al = np.array(f)[:, :, 3] > 16
    cols = np.where(al[355:, :].any(0))[0]
    iv = []; s = p = cols[0]
    for c in cols[1:]:
        if c > p + 3: iv.append((int(s), int(p))); s = c
        p = c
    iv.append((int(s), int(p)))
    iv = [x for x in iv if x[1] - x[0] > 20]
    return sum(iv[0]) / 2

_, idle = frames('idle')
base = statistics.median([rightfoot(f) for f in idle])
a, fs = frames('skill-quake')
print('idle rightfoot base', base)
out, dxs = [], []
for i, f in enumerate(fs):
    dx = round(base - rightfoot(f)); dxs.append(dx)
    o = Image.new('RGBA', (384, 384)); o.alpha_composite(f, (dx, 0)); out.append(o)
    bb = o.split()[3].getbbox()
    print(i+1, 'foot', rightfoot(f), 'dx', dx, '->', rightfoot(o), 'bbox', bb,
          'margins L/R', bb[0], 384-bb[2])
    assert bb[0] > 0 and bb[2] < 384, ('裁切', i+1, bb)
bv.save_atlas(out, D, 'skill-quake')
bv.save_gif(out, D, 'skill-quake', a['durationSec'])
note = ('星核震地质心2026-12-19改怪物右腳(後腳,y>=355腳掌中心對齊idle中位%.0f,'
        '逐格平移dx%s,不縮放,地面特效不動)。' % (base, dxs))
if '星核震地质心2026-12-19' not in mj['notes']:
    mj['notes'] += note
json.dump(mj, open(os.path.join(D, 'monster.json'), 'w'),
          ensure_ascii=False, indent=1)
# 高清 v23:解析 v22 只換星核震地內嵌圖(不做全檔文字替換)
atlas = Image.new('RGBA', (384*len(out), 384))
for i, f in enumerate(out): atlas.alpha_composite(f, (i*384, 0))
buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=78)
src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for p in (1, 2, 3):
    html = open(f'{YF}/void-check-09-v22-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]; hit = 0
    for act in monster['actions']:
        if act['label'] == a['name']:
            act['src'] = src; hit += 1
    rendered = split.render(monster, f'虛空展示・虛空吞噬者（第{p}/3頁）')
    path = f'{YF}/void-check-09-v23-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()), 'replaced', hit)
