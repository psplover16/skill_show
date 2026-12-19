#!/usr/bin/env python3
"""吞噬者技能巨口吞噬刪第2格(2026-12-19 Lin):16->15格,
原[1,3,4,...,16],每格秒數不變,總秒數1.4->1.3125,
contactFrame 9->8、contactTimeSec 0.7->0.6125。不重生圖。
一次性變換,重跑前需還原圖集與 v21 展示頁。"""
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
a = mj['actions']['skill-devour']
assert a['frames'] == 16 and a['durationSec'] == 1.4, a
im = Image.open(io.BytesIO(base64.b64decode(
    open(os.path.join(D, a['atlas'] + '.b64')).read()))).convert('RGBA')
assert im.size == (6144, 384), im.size
frames = [im.crop((i * 384, 0, (i + 1) * 384, 384)) for i in range(16)]
keep = [0] + list(range(2, 16))  # 刪原第2格
out = [frames[i] for i in keep]
assert len(out) == 15

old = a['atlas']
new_duration = round(1.4 * 15 / 16, 4)  # 1.3125，每格秒數不變
png = bv.save_atlas(out, D, 'skill-devour')
bv.save_gif(out, D, 'skill-devour', new_duration)
if png != old and os.path.exists(os.path.join(D, old + '.b64')):
    os.remove(os.path.join(D, old + '.b64'))
a['atlas'] = png
a['frames'] = 15
a['durationSec'] = new_duration
a['phases'] = a['phases'][:15]
a['contactFrame'] = 8
a['contactTimeSec'] = round((8 - 1) * new_duration / 15, 4)  # 0.6125
note = '巨口吞噬2026-12-19刪第2格:16->15格原[1,3,4,...,16],每格秒數不變總秒數1.4->1.3125,contactFrame9->8。'
if '巨口吞噬2026-12-19刪第2格' not in mj['notes']:
    mj['notes'] += note
json.dump(mj, open(os.path.join(D, 'monster.json'), 'w'),
          ensure_ascii=False, indent=1)
print('atlas', old, '->', png, 'frames 16->15 duration', new_duration)

# 逐格圖 v4：只畫 384 裁切邊界，不畫安全框
sheet_path = f'{YF}/void-devourer-devour-frames-v4-grid.jpg'
frame_sheet.sheet(os.path.join(D, png + '.b64'),
                  '虛空吞噬者 技能 巨口吞噬（刪第2格後15格）', 5, sheet_path)

# 高清展示 v22：解析 v21 DATA，只換巨口吞噬內嵌圖/格數/秒數，
# 不對含 base64 的整檔做文字替換。範本含格數顯示與重新播放。
atlas = Image.new('RGBA', (384 * 15, 384))
for i, f in enumerate(out):
    atlas.alpha_composite(f, (i * 384, 0))
buf = io.BytesIO()
atlas.save(buf, 'WEBP', quality=78)
src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for p in (1, 2, 3):
    html = open(f'{YF}/void-check-09-v21-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    hit = 0
    for act in monster['actions']:
        if act['label'] == a['name']:
            act['src'] = src
            act['frames'] = 15
            act['dur'] = new_duration
            hit += 1
    rendered = split.render(monster, f'虛空吞噬者 高清展示 v22 第{p}頁')
    path = f'{YF}/void-check-09-v22-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()), 'actions', len(monster['actions']),
          'replaced', hit)
