#!/usr/bin/env python3
"""吞噬者引力咆哮(施法)8/9/10格變胖修正+刪第16格(2026-12-19 Lin)。
量測:第8/9/10格bbox寬218/223/220、y260軀幹寬190/195/193,
鄰格約214/185。只對此3格水平收窄(x0.97/0.95/0.96,繞身體中心
x=200),高度/腳底/其他格不動,不重生圖。16->15格刪原第16格,
每格秒數不變總秒數1.68->1.575,castFrame8不變。
一次性變換,重跑前需還原圖集與v23展示頁。"""
import base64, importlib.util, io, json, os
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
assert a['frames'] == 16 and a['durationSec'] == 1.68, a
im = Image.open(io.BytesIO(base64.b64decode(
    open(os.path.join(D, a['atlas'] + '.b64')).read()))).convert('RGBA')
assert im.size == (6144, 384), im.size
frames = [im.crop((i * 384, 0, (i + 1) * 384, 384)) for i in range(16)]

# 8/9/10 格水平收窄對齊鄰格寬度,繞身體中心 x=200,高度不變
for idx, factor in ((7, 0.97), (8, 0.95), (9, 0.96)):
    f = frames[idx]
    nw = round(384 * factor)
    slim = f.resize((nw, 384), Image.LANCZOS)
    canvas = Image.new('RGBA', (384, 384))
    canvas.alpha_composite(slim, (round(200 * (1 - factor)), 0))
    frames[idx] = canvas
    print(f'frame {idx+1} x{factor}')

out = frames[:15]  # 刪原第16格
new_duration = round(1.68 * 15 / 16, 4)  # 1.575,每格秒數不變
old = a['atlas']
png = bv.save_atlas(out, D, 'skill-roar')
bv.save_gif(out, D, 'skill-roar', new_duration)
if png != old and os.path.exists(os.path.join(D, old + '.b64')):
    os.remove(os.path.join(D, old + '.b64'))
a['atlas'] = png
a['frames'] = 15
a['durationSec'] = new_duration
a['phases'] = a['phases'][:15]
# castFrame 8 在刪除格之前,不變;castTimeSec 每格秒數不變
note = ('引力咆哮2026-12-19修正8/9/10格變胖:只此3格水平收窄'
        'x0.97/0.95/0.96繞身體中心x200對齊鄰格寬度,高度腳底不動;'
        '刪第16格16->15格,每格秒數不變總秒數1.68->1.575,castFrame8不變。')
if '引力咆哮2026-12-19修正8/9/10格變胖' not in mj['notes']:
    mj['notes'] += note
json.dump(mj, open(os.path.join(D, 'monster.json'), 'w'),
          ensure_ascii=False, indent=1)
print('atlas', old, '->', png, 'frames 16->15 duration', new_duration)

sheet_path = f'{YF}/void-devourer-roar-frames-v3-grid.jpg'
frame_sheet.sheet(os.path.join(D, png + '.b64'),
                  '虛空吞噬者 技能 引力咆哮（施法動作，8/9/10收窄刪第16格後15格）',
                  5, sheet_path)

# 高清展示 v24:解析 v23 DATA,只換引力咆哮施法內嵌圖/格數/秒數
atlas = Image.new('RGBA', (384 * 15, 384))
for i, f in enumerate(out):
    atlas.alpha_composite(f, (i * 384, 0))
buf = io.BytesIO()
atlas.save(buf, 'WEBP', quality=78)
src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for p in (1, 2, 3):
    html = open(f'{YF}/void-check-09-v23-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    hit = 0
    for act in monster['actions']:
        if act['label'] == a['name']:
            act['src'] = src
            act['frames'] = 15
            act['dur'] = new_duration
            hit += 1
    rendered = split.render(monster, f'虛空吞噬者 高清展示 v24 第{p}頁')
    path = f'{YF}/void-check-09-v24-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()), 'actions', len(monster['actions']),
          'replaced', hit)
