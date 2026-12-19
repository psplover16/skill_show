#!/usr/bin/env python3
"""吞噬者裂隙衝撞第12格複製取代第1格(2026-12-19 Lin)。
第1格原高197(參考第2格調後),Lin指示把第12格複製取代第1格試試。
其他11格像素不變,不重生圖。一次性變換,重跑前需還原圖集與v30展示頁。"""
import base64, hashlib, importlib.util, io, json, os
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), '..')

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

bv = load('bv', os.path.join(ROOT, 'tools/build-void.py'))
split = load('split', os.path.join(ROOT, 'tools/split-void-hd-showcase.py'))
frame_sheet = load('frame_sheet', os.path.join(ROOT, 'tools/frame-sheet-384-boundary.py'))
D = os.path.join(ROOT, 'families/void/void-devourer')
YF = os.path.expanduser('~/workspace/your_files')

mj = json.load(open(os.path.join(D, 'monster.json')))
a = mj['actions']['skill-charge']
assert a['frames'] == 12 and a['durationSec'] == 1.26, a
im = Image.open(io.BytesIO(base64.b64decode(
    open(os.path.join(D, a['atlas'] + '.b64')).read()))).convert('RGBA')
assert im.size == (4608, 384), im.size
frames = [im.crop((i * 384, 0, (i + 1) * 384, 384)) for i in range(12)]

def measure(f):
    alpha = np.array(f)[:, :, 3] > 20
    ys, xs = np.where(alpha)
    return (int(xs.min()), int(xs.max()), int(xs.max() - xs.min() + 1),
            int(ys.min()), int(ys.max()), int(ys.max() - ys.min() + 1))

def md5(f):
    return hashlib.md5(f.tobytes()).hexdigest()

before = [measure(f) for f in frames]
hashes = [md5(f) for f in frames]
print('heights before', [m[5] for m in before])
print('frame1 bbox', before[0], 'frame12 bbox', before[11])

out = list(frames)
out[0] = frames[11].copy()

after = [measure(f) for f in out]
print('heights after ', [m[5] for m in after])
assert md5(out[0]) == hashes[11]          # 第1格=第12格複製
for i in range(1, 12):
    assert md5(out[i]) == hashes[i], i + 1  # 其他格像素不變
assert after[0][0] >= 25 and 383 - after[0][1] >= 25  # 邊距無裁切

png = bv.save_atlas(out, D, 'skill-charge')
bv.save_gif(out, D, 'skill-charge', a['durationSec'])
assert png == a['atlas'], (png, a['atlas'])
note = '裂隙衝撞第12格複製取代第1格(Lin指示試版),其他11格不動。'
if note not in mj['notes']:
    mj['notes'] += note
json.dump(mj, open(os.path.join(D, 'monster.json'), 'w'),
          ensure_ascii=False, indent=1)
print('atlas', png, 'frames 12 duration', a['durationSec'])

sheet_path = f'{YF}/void-devourer-charge-frames-v5-grid.jpg'
frame_sheet.sheet(os.path.join(D, png + '.b64'),
                  '虛空吞噬者 技能 裂隙衝撞（第12格複製取代第1格，12格）',
                  4, sheet_path)

atlas = Image.new('RGBA', (384 * 12, 384))
for i, fr in enumerate(out):
    atlas.alpha_composite(fr, (i * 384, 0))
buf = io.BytesIO()
atlas.save(buf, 'WEBP', quality=78)
src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for p in (1, 2, 3):
    html = open(f'{YF}/void-check-09-v30-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    hit = 0
    for act in monster['actions']:
        if act['label'] == a['name']:
            act['src'] = src
            act['frames'] = 12
            act['dur'] = a['durationSec']
            hit += 1
    rendered = split.render(monster, f'虛空吞噬者 高清展示 v31 第{p}頁')
    path = f'{YF}/void-check-09-v31-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()), 'actions', len(monster['actions']),
          'replaced', hit)
