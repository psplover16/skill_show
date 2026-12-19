#!/usr/bin/env python3
"""吞噬者裂隙衝撞第1格太高修正(2026-12-19 Lin)。
量測第1格高215/頭頂159,鄰格第2/3格蓄力下蹲高197/200,
站立收招第9-12格高207-211;第1格為全支最高、與第2格落差18px。
依Lin定法:不影響寬度只垂直縮放,以胸口巨口中心比對
(第1格巨口cy約250,收招站立格約253-255),腳底y374錨定,
第1格高215->207(全支中位),寬度200不變,其他11格不動,不重生圖。
一次性變換,重跑前需還原圖集與v28展示頁。"""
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

def mouth_cy(f):
    arr = np.array(f).astype(int)
    lum = arr[:, :, :3].mean(2)
    ys, xs = np.where((lum > 170) & (arr[:, :, 3] > 50))
    sel = [y for x, y in zip(xs, ys) if 150 < x < 320 and 200 < y < 340]
    return sum(sel) / len(sel)

def md5(f):
    return hashlib.md5(f.tobytes()).hexdigest()

before = [measure(f) for f in frames]
hashes = [md5(f) for f in frames]
print('heights before', [m[5] for m in before])
print('tops before', [m[3] for m in before])
print('mouth cy before', [round(mouth_cy(f), 1) for f in frames])
assert before[0][5] == 215 and before[0][3] == 159, before[0]

target_h = 207  # 全支中位高度,對齊站立收招格
out = list(frames)
for k in range(20):  # 微調倍率使第1格高度精確207
    factor = (target_h - 0.25 * k) / before[0][5]
    nh = round(384 * factor)
    squashed = frames[0].resize((384, nh), Image.LANCZOS)
    canvas = Image.new('RGBA', (384, 384))
    canvas.alpha_composite(squashed, (0, 384 - nh))  # 腳底錨定
    if measure(canvas)[5] == target_h:
        break
out[0] = canvas
print(f'frame1 vertical x{factor:.4f}')

after = [measure(f) for f in out]
print('heights after ', [m[5] for m in after])
print('frame1 bbox', before[0], '->', after[0])
print('mouth cy frame1', round(mouth_cy(frames[0]), 1),
      '->', round(mouth_cy(out[0]), 1))
assert after[0][5] == target_h and after[0][3] > before[0][3]
assert after[0][2] == before[0][2], after[0]       # 寬度不影響
assert after[0][4] == before[0][4], after[0]       # 腳底不漂移
assert after[0][0] >= 40 and 383 - after[0][1] >= 40  # 邊距無裁切
for i in range(1, 12):
    assert md5(out[i]) == hashes[i], i + 1          # 其他格像素不變

png = bv.save_atlas(out, D, 'skill-charge')
bv.save_gif(out, D, 'skill-charge', a['durationSec'])
assert png == a['atlas'], (png, a['atlas'])
note = ('裂隙衝撞2026-12-19第1格太高修正:第1格高215頭頂159為全支最高,'
        '與第2格蓄力197落差18;不影響寬度只垂直縮放x0.963,'
        '以胸口巨口中心比對(cy250->255對齊站立收招格),'
        '腳底y374錨定,高215->207全支中位,寬200不變,其他11格不動。')
if '裂隙衝撞2026-12-19第1格太高修正' not in mj['notes']:
    mj['notes'] += note
json.dump(mj, open(os.path.join(D, 'monster.json'), 'w'),
          ensure_ascii=False, indent=1)
print('atlas', png, 'frames 12 duration', a['durationSec'])

sheet_path = f'{YF}/void-devourer-charge-frames-v3-grid.jpg'
frame_sheet.sheet(os.path.join(D, png + '.b64'),
                  '虛空吞噬者 技能 裂隙衝撞（第1格高度修正後12格）',
                  4, sheet_path)

atlas = Image.new('RGBA', (384 * 12, 384))
for i, fr in enumerate(out):
    atlas.alpha_composite(fr, (i * 384, 0))
buf = io.BytesIO()
atlas.save(buf, 'WEBP', quality=78)
src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for p in (1, 2, 3):
    html = open(f'{YF}/void-check-09-v28-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    hit = 0
    for act in monster['actions']:
        if act['label'] == a['name']:
            act['src'] = src
            act['frames'] = 12
            act['dur'] = a['durationSec']
            hit += 1
    rendered = split.render(monster, f'虛空吞噬者 高清展示 v29 第{p}頁')
    path = f'{YF}/void-check-09-v29-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()), 'actions', len(monster['actions']),
          'replaced', hit)
