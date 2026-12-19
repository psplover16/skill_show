#!/usr/bin/env python3
"""吞噬者裂隙衝撞第1格複製貼上第10格(2026-12-19 Lin指示試試)。
維持10格與秒數,不重生圖。一次性變換,重跑前需還原圖集與v32展示頁。"""
import base64, hashlib, importlib.util, io, json, os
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
assert a['frames'] == 10 and a['durationSec'] == 1.05, a
im = Image.open(io.BytesIO(base64.b64decode(
    open(os.path.join(D, a['atlas'] + '.b64')).read()))).convert('RGBA')
assert im.size == (3840, 384), im.size
frames = [im.crop((i * 384, 0, (i + 1) * 384, 384)) for i in range(10)]
hashes = [hashlib.md5(f.tobytes()).hexdigest() for f in frames]

out = frames[:9] + [frames[0].copy()]
assert hashlib.md5(out[9].tobytes()).hexdigest() == hashes[0]
for i in range(9):
    assert hashlib.md5(out[i].tobytes()).hexdigest() == hashes[i], i + 1

png = bv.save_atlas(out, D, 'skill-charge')
bv.save_gif(out, D, 'skill-charge', a['durationSec'])
assert png == a['atlas'], (png, a['atlas'])
note = '裂隙衝撞2026-12-19第1格複製貼上第10格試試:維持10格與總秒數1.05。'
if note not in mj['notes']:
    mj['notes'] += note
json.dump(mj, open(os.path.join(D, 'monster.json'), 'w'),
          ensure_ascii=False, indent=1)
print('atlas', png, 'frames 10 duration', a['durationSec'],
      'f1=f10 md5', hashes[0])

sheet_path = f'{YF}/void-devourer-charge-frames-v7-grid.jpg'
frame_sheet.sheet(os.path.join(D, png + '.b64'),
                  '虛空吞噬者 技能 裂隙衝撞（第1格複製貼上第10格，10格）',
                  5, sheet_path)

atlas = Image.new('RGBA', (384 * 10, 384))
for i, fr in enumerate(out):
    atlas.alpha_composite(fr, (i * 384, 0))
buf = io.BytesIO()
atlas.save(buf, 'WEBP', quality=78)
src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for p in (1, 2, 3):
    html = open(f'{YF}/void-check-09-v32-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    hit = 0
    for act in monster['actions']:
        if act['label'] == a['name']:
            act['src'] = src
            act['frames'] = 10
            act['dur'] = a['durationSec']
            hit += 1
    rendered = split.render(monster, f'虛空吞噬者 高清展示 v33 第{p}頁')
    path = f'{YF}/void-check-09-v33-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()), 'actions', len(monster['actions']),
          'replaced', hit)
