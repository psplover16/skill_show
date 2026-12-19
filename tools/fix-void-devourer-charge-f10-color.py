#!/usr/bin/env python3
"""吞噬者裂隙衝撞新第10格配色對齊鄰格(2026-12-19 Lin:配色有明顯落差)。

第10格為9/10插入的生成中間動作，原配色偏亮、偏灰藍、飽和不足：
不透明像素 RGB 均值(39.3,45.7,83.4)、中位(33,38,82)、HSV中位(163,152,82)；
第9/11格合併參照均值約(30.2,29.8,73.9)、中位(23,20,71)、HSV中位約(170,182,71)。
修法:以第9+11格不透明像素為參照做逐通道色階(histogram)對齊,再以85%強度
混回原格,避免全量對齊過暗/過飽和;alpha、形狀、位置、其他10格完全不動,不重生圖。
一次性變換,重跑前需還原圖集與v34展示頁。
"""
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
assert a['frames'] == 11 and a['durationSec'] == 1.155, a
im = Image.open(io.BytesIO(base64.b64decode(
    open(os.path.join(D, a['atlas'] + '.b64')).read()))).convert('RGBA')
assert im.size == (4224, 384), im.size
fs = [im.crop((i * 384, 0, (i + 1) * 384, 384)) for i in range(11)]
hashes = [hashlib.md5(f.tobytes()).hexdigest() for f in fs]

def stats(frame):
    arr = np.asarray(frame).astype(float)
    mask = arr[..., 3] > 200
    rgb = arr[..., :3][mask]
    hsv = np.asarray(Image.fromarray(arr[..., :3].astype(np.uint8)).convert('HSV')).astype(float)[mask]
    return rgb.mean(0), np.median(rgb, 0), np.median(hsv, 0)

src = np.asarray(fs[9]).astype(float)
smask = src[..., 3] > 200
ref = np.vstack([
    np.asarray(fs[i]).astype(float)[..., :3][np.asarray(fs[i])[..., 3] > 200]
    for i in (8, 10)
])
matched = src.copy()
qs = np.linspace(0, 100, 513)
for c in range(3):
    svals = np.percentile(src[..., :3][smask, c], qs)
    rvals = np.percentile(ref[:, c], qs)
    uniq, idx = np.unique(svals, return_index=True)
    matched[..., c] = np.interp(src[..., c], uniq, rvals[idx])

out_arr = src.copy()
out_arr[..., :3] = src[..., :3] * 0.15 + matched[..., :3] * 0.85
out_arr[src[..., 3] == 0, :3] = 0
new10 = Image.fromarray(np.clip(out_arr, 0, 255).astype(np.uint8), 'RGBA')
# alpha 必須逐像素不變
assert np.array_equal(np.asarray(new10)[..., 3], np.asarray(fs[9])[..., 3])

out = fs[:9] + [new10, fs[10]]
for i in list(range(9)) + [10]:
    assert hashlib.md5(out[i].tobytes()).hexdigest() == hashes[i], i

for label, frame in [('frame9', fs[8]), ('frame10 before', fs[9]),
                     ('frame10 after', new10), ('frame11', fs[10])]:
    mean, median, hsv = stats(frame)
    print(label, 'rgb_mean', mean.round(1), 'rgb_median', median, 'hsv_median', hsv)

old = a['atlas']
png = bv.save_atlas(out, D, 'skill-charge')
bv.save_gif(out, D, 'skill-charge', a['durationSec'])
if png != old and os.path.exists(os.path.join(D, old + '.b64')):
    os.remove(os.path.join(D, old + '.b64'))
a['atlas'] = png
note = '裂隙衝撞新第10格2026-12-19配色以第9/11格為參照逐通道色階對齊85%修正偏亮灰藍,alpha與其他格不變。'
if '新第10格2026-12-19配色' not in mj['notes']:
    mj['notes'] += note
json.dump(mj, open(os.path.join(D, 'monster.json'), 'w'), ensure_ascii=False, indent=1)
print('atlas', old, '->', png)

sheet_path = f'{YF}/void-devourer-charge-frames-v9-grid.jpg'
frame_sheet.sheet(os.path.join(D, png + '.b64'),
                  '虛空吞噬者 技能 裂隙衝撞（第10格配色對齊鄰格，11格）', 6, sheet_path)
print('sheet', sheet_path)

atlas = Image.new('RGBA', (384 * 11, 384))
for i, f in enumerate(out):
    atlas.alpha_composite(f, (i * 384, 0))
buf = io.BytesIO()
atlas.save(buf, 'WEBP', quality=78)
src_uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for p in (1, 2, 3):
    html = open(f'{YF}/void-check-09-v34-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    hit = 0
    for act in monster['actions']:
        if act['label'] == a['name']:
            act['src'] = src_uri
            act['frames'] = 11
            act['dur'] = a['durationSec']
            hit += 1
    rendered = split.render(monster, f'虛空吞噬者 高清展示 v35 第{p}頁')
    path = f'{YF}/void-check-09-v35-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()), 'actions', len(monster['actions']), 'replaced', hit)
