#!/usr/bin/env python3
"""吞噬者引力咆哮(施法)第1/14格瘦身一點點(2026-12-19 Lin)。
Lin說1/14/15格,現行共14格無第15格(第14格即最後一格)。
量測第1格bbox寬218、第14格219,為全支最寬,其餘212-216。
瘦身參考第2格寬度212:第1格x212/218、第14格x212/219水平收窄
繞身體中心x=200對齊第2格寬,高度/腳底/其他格不動,
不重生圖。一次性變換,重跑前需還原圖集與v26展示頁。"""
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
a = mj['actions']['skill-roar']
assert a['frames'] == 14 and a['durationSec'] == 1.47, a  # 無第15格
im = Image.open(io.BytesIO(base64.b64decode(
    open(os.path.join(D, a['atlas'] + '.b64')).read()))).convert('RGBA')
assert im.size == (5376, 384), im.size
frames = [im.crop((i * 384, 0, (i + 1) * 384, 384)) for i in range(14)]

def measure(f):
    alpha = np.array(f)[:, :, 3] > 20
    ys, xs = np.where(alpha)
    row = np.where(alpha[260])[0]
    return (int(xs.min()), int(xs.max()), int(xs.max() - xs.min() + 1),
            int(ys.min()), int(ys.max()), int(row.max() - row.min() + 1))

def md5(f):
    return hashlib.md5(f.tobytes()).hexdigest()

before = [measure(f) for f in frames]
hashes = [md5(f) for f in frames]
print('widths before', [m[2] for m in before])
assert before[0][2] == 218 and before[13][2] == 219, before

target = before[1][2]  # 第2格寬度212為基準
assert target == 212, target
out = list(frames)
for idx in (0, 13):
    f = frames[idx]
    for k in range(5):  # 微調倍率使bbox寬精確等於第2格212
        factor = (target - 0.5 * k) / before[idx][2]
        nw = round(384 * factor)
        slim = f.resize((nw, 384), Image.LANCZOS)
        canvas = Image.new('RGBA', (384, 384))
        canvas.alpha_composite(slim, (round(200 * (1 - factor)), 0))
        if measure(canvas)[2] == target:
            break
    out[idx] = canvas
    print(f'frame {idx+1} x{factor:.4f}')

after = [measure(f) for f in out]
print('widths after ', [m[2] for m in after])
for i in range(14):
    print(f'frame {i+1} bbox {before[i][:3]}->{after[i][:3]} '
          f'topbot {before[i][3:5]}->{after[i][3:5]} '
          f'y260torso {before[i][5]}->{after[i][5]}')
    assert after[i][3:5] == before[i][3:5], i + 1  # 高度/腳底不動
    if i not in (0, 13):
        assert md5(out[i]) == hashes[i], i + 1       # 其他格像素不變
assert after[0][2] < before[0][2] and after[13][2] < before[13][2]
assert after[0][2] == target and after[13][2] == target, after  # 對齊第2格寬
assert all(212 <= m[2] <= 216 for m in after), after
assert all(m[0] >= 40 and 383 - m[1] >= 40 for m in after)  # 邊距無裁切

png = bv.save_atlas(out, D, 'skill-roar')
bv.save_gif(out, D, 'skill-roar', a['durationSec'])
assert png == a['atlas'], (png, a['atlas'])
note = ('引力咆哮2026-12-19第1/14格瘦身:Lin說1/14/15格,現行14格'
        '無第15格,第14格即最後一格;第1格寬218第14格219為全支最寬,'
        '瘦身參考第2格寬度212,第1格x0.9725第14格x0.9658水平收窄'
        '繞身體中心x200對齊第2格寬,高度腳底不動。')
if '引力咆哮2026-12-19第1/14格瘦身' not in mj['notes']:
    mj['notes'] += note
json.dump(mj, open(os.path.join(D, 'monster.json'), 'w'),
          ensure_ascii=False, indent=1)
print('atlas', png, 'frames 14 duration', a['durationSec'])

sheet_path = f'{YF}/void-devourer-roar-frames-v7-grid.jpg'
frame_sheet.sheet(os.path.join(D, png + '.b64'),
                  '虛空吞噬者 技能 引力咆哮（施法動作，第1/14格瘦身後14格）',
                  5, sheet_path)

atlas = Image.new('RGBA', (384 * 14, 384))
for i, fr in enumerate(out):
    atlas.alpha_composite(fr, (i * 384, 0))
buf = io.BytesIO()
atlas.save(buf, 'WEBP', quality=78)
src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for p in (1, 2, 3):
    html = open(f'{YF}/void-check-09-v26-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    hit = 0
    for act in monster['actions']:
        if act['label'] == a['name']:
            act['src'] = src
            act['frames'] = 14
            act['dur'] = a['durationSec']
            hit += 1
    rendered = split.render(monster, f'虛空吞噬者 高清展示 v28 第{p}頁')
    path = f'{YF}/void-check-09-v28-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()), 'actions', len(monster['actions']),
          'replaced', hit)
