#!/usr/bin/env python3
"""吞噬者引力咆哮(施法)高度調整(2026-12-19 Lin):
不影響寬度,只做垂直縮放;高度比對以胸口巨口為基準,不看頭頂
(咆哮時頭背抬高,第4-7格頂高220-222為姿勢)。
巨口模板(第1格x200-275/y215-300)逐格比對中心dy:
[0,-1,-3,-3,-3,-4,-3,-2,-2,-2,-2,-2,-2,-2],中位-2。
以腳底y=374為錨,垂直倍率=(374-255.5)/(374-(257.5+dy)),
使巨口中心全對齊中位;寬度384完全不變,dy=-2的8格不動。
一次性變換,重跑前需還原圖集與v25展示頁。"""
import base64, importlib.util, io, json, os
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
a = mj['actions']['skill-roar']
assert a['frames'] == 14 and a['durationSec'] == 1.47, a
im = Image.open(io.BytesIO(base64.b64decode(
    open(os.path.join(D, a['atlas'] + '.b64')).read()))).convert('RGBA')
assert im.size == (5376, 384), im.size
frames = [im.crop((i * 384, 0, (i + 1) * 384, 384)) for i in range(14)]

def mouth_dy(frame_list, tpl):
    dys = []
    for f in frame_list:
        arr = np.array(f).astype(float)
        best = min((np.mean((arr[215+dy:300+dy, 200+dx:275+dx, :3] - tpl) ** 2), dy)
                   for dy in range(-12, 13) for dx in range(-8, 9))
        dys.append(best[1])
    return dys

tpl = np.array(frames[0]).astype(float)[215:300, 200:275, :3]
dys = mouth_dy(frames, tpl)
assert dys == [0, -1, -3, -3, -3, -4, -3, -2, -2, -2, -2, -2, -2, -2], dys
print('mouth dy before', dys)

def bbox_w(f):
    alpha = np.array(f)[:, :, 3] > 20
    ys, xs = np.where(alpha)
    return xs.max() - xs.min() + 1, ys.min(), ys.max()

out = []
for i, (f, dy) in enumerate(zip(frames, dys)):
    factor = 118.5 / (116.5 - dy)  # 巨口中心對齊中位dy=-2,腳底374錨定
    if abs(factor - 1) < 1e-9:
        out.append(f)
        print(f'frame {i+1} dy={dy} factor=1.0000 unchanged')
        continue
    nh = round(384 * factor)
    scaled = f.resize((384, nh), Image.LANCZOS)  # 寬度不變,只垂直縮放
    canvas = Image.new('RGBA', (384, 384))
    canvas.alpha_composite(scaled, (0, round(374 - 374 * factor)))
    out.append(canvas)
    print(f'frame {i+1} dy={dy} factor={factor:.4f}')

for i, (before, after) in enumerate(zip(frames, out)):
    wb, tb, bb = bbox_w(before)
    wa, ta, ba = bbox_w(after)
    print(f'frame {i+1} width {wb}->{wa} top {tb}->{ta} bottom {bb}->{ba}')
    assert wa == wb, (i + 1, wb, wa)          # 寬度不影響
    assert ba in (373, 374), (i + 1, ba)      # 腳底錨定不漂移
dys_after = mouth_dy(out, tpl)
print('mouth dy after', dys_after)
assert all(abs(d + 2) <= 1 for d in dys_after), dys_after

png = bv.save_atlas(out, D, 'skill-roar')
bv.save_gif(out, D, 'skill-roar', a['durationSec'])
assert png == a['atlas'], (png, a['atlas'])
note = ('引力咆哮2026-12-19高度調整:不影響寬度只垂直縮放,'
        '以胸口巨口中心比對(模板dy[0,-1,-3,-3,-3,-4,-3,-2x7]中位-2),'
        '腳底y374錨定倍率1.0172/1.0085/0.9916/0.9916/0.9916/0.9835/0.9916,'
        '其餘8格不動,巨口全對齊中位,寬度逐格不變;'
        '第4-7格頭頂較高為咆哮抬頭姿勢保留。')
if '引力咆哮2026-12-19高度調整' not in mj['notes']:
    mj['notes'] += note
json.dump(mj, open(os.path.join(D, 'monster.json'), 'w'),
          ensure_ascii=False, indent=1)
print('atlas', png, 'frames 14 duration', a['durationSec'])

sheet_path = f'{YF}/void-devourer-roar-frames-v5-grid.jpg'
frame_sheet.sheet(os.path.join(D, png + '.b64'),
                  '虛空吞噬者 技能 引力咆哮（施法動作，巨口比對調高度後14格）',
                  5, sheet_path)

atlas = Image.new('RGBA', (384 * 14, 384))
for i, fr in enumerate(out):
    atlas.alpha_composite(fr, (i * 384, 0))
buf = io.BytesIO()
atlas.save(buf, 'WEBP', quality=78)
src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for p in (1, 2, 3):
    html = open(f'{YF}/void-check-09-v25-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    hit = 0
    for act in monster['actions']:
        if act['label'] == a['name']:
            act['src'] = src
            act['frames'] = 14
            act['dur'] = a['durationSec']
            hit += 1
    rendered = split.render(monster, f'虛空吞噬者 高清展示 v26 第{p}頁')
    path = f'{YF}/void-check-09-v26-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()), 'actions', len(monster['actions']),
          'replaced', hit)
