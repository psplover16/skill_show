#!/usr/bin/env python3
"""吞噬者引力咆哮(施法)刪第2格+第11格變胖修正(2026-12-19 Lin)。
現行15格:第11格bbox寬218/y260軀幹寬169,鄰格214/163-166。
只對第11格水平收窄x0.975繞身體中心x=200,高度/腳底/其他格不動,
不重生圖。刪原第2格15->14格,每格秒數0.105不變總秒數
1.575->1.47,castFrame8->7,castTimeSec0.735->0.63。
一次性變換,重跑前需還原圖集與v24展示頁。"""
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
assert a['frames'] == 15 and a['durationSec'] == 1.575, a
im = Image.open(io.BytesIO(base64.b64decode(
    open(os.path.join(D, a['atlas'] + '.b64')).read()))).convert('RGBA')
assert im.size == (5760, 384), im.size
frames = [im.crop((i * 384, 0, (i + 1) * 384, 384)) for i in range(15)]

# 第11格(index10)水平收窄對齊鄰格,繞身體中心 x=200,高度不變
factor = 0.975
f = frames[10]
nw = round(384 * factor)
slim = f.resize((nw, 384), Image.LANCZOS)
canvas = Image.new('RGBA', (384, 384))
canvas.alpha_composite(slim, (round(200 * (1 - factor)), 0))
frames[10] = canvas
print('frame 11 x', factor)

out = [frames[0]] + frames[2:]  # 刪原第2格
assert len(out) == 14
new_duration = round(1.575 * 14 / 15, 4)  # 1.47,每格秒數不變
old = a['atlas']
png = bv.save_atlas(out, D, 'skill-roar')
bv.save_gif(out, D, 'skill-roar', new_duration)
if png != old and os.path.exists(os.path.join(D, old + '.b64')):
    os.remove(os.path.join(D, old + '.b64'))
a['atlas'] = png
a['frames'] = 14
a['durationSec'] = new_duration
a['phases'] = a['phases'][:14]
a['castFrame'] = 7
a['castTimeSec'] = 0.63
note = ('引力咆哮2026-12-19再修正:刪第2格15->14格,每格秒數不變'
        '總秒數1.575->1.47,castFrame8->7,castTimeSec0.735->0.63;'
        '第11格變胖只此格水平收窄x0.975繞身體中心x200對齊鄰格寬度,'
        '高度腳底不動。')
if '引力咆哮2026-12-19再修正' not in mj['notes']:
    mj['notes'] += note
json.dump(mj, open(os.path.join(D, 'monster.json'), 'w'),
          ensure_ascii=False, indent=1)
print('atlas', old, '->', png, 'frames 15->14 duration', new_duration)

sheet_path = f'{YF}/void-devourer-roar-frames-v4-grid.jpg'
frame_sheet.sheet(os.path.join(D, png + '.b64'),
                  '虛空吞噬者 技能 引力咆哮（施法動作，刪第2格第11格收窄後14格）',
                  5, sheet_path)

atlas = Image.new('RGBA', (384 * 14, 384))
for i, fr in enumerate(out):
    atlas.alpha_composite(fr, (i * 384, 0))
buf = io.BytesIO()
atlas.save(buf, 'WEBP', quality=78)
src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for p in (1, 2, 3):
    html = open(f'{YF}/void-check-09-v24-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    hit = 0
    for act in monster['actions']:
        if act['label'] == a['name']:
            act['src'] = src
            act['frames'] = 14
            act['dur'] = new_duration
            hit += 1
    rendered = split.render(monster, f'虛空吞噬者 高清展示 v25 第{p}頁')
    path = f'{YF}/void-check-09-v25-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()), 'actions', len(monster['actions']),
          'replaced', hit)
