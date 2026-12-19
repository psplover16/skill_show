#!/usr/bin/env python3
"""裂隙射手左側游離箭矢清除(2026-12-19 Lin驗收):
移動C第2/3格、普攻第3格、穿星狙擊第5格、星光箭雨第6格左側有與身體分離的箭矢殘片,
只清除該連通元件像素,其餘格逐像素不動。普攻/狙擊組合預覽同步清除。
高清展示v5:解析v4 DATA只換相關內嵌圖(禁止全檔文字替換)。"""
import base64, hashlib, importlib.util, io, json, os
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 22)
FONT2 = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 20)
ROOT = os.path.join(os.path.dirname(__file__), '..')
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
bv = load('bv', os.path.join(ROOT, 'tools/build-void.py'))
split = load('split', os.path.join(ROOT, 'tools/split-void-hd-showcase.py'))
D = os.path.join(ROOT, 'families/void/void-archer')
YF = os.path.expanduser('~/workspace/your_files')

# key, label, frames, dur, {frame_index0: target component bbox (x0,y0,x1,y1) inclusive}
JOBS = [
    ('move-c', '移動C（未選）', 8, 1.12, {1: (86, 256, 102, 261), 2: (81, 260, 100, 265)}),
    ('attack', '普通攻擊 裂隙箭（動作版）', 10, 1.26, {2: (70, 241, 107, 248)}),
    ('skill-snipe', '技能 穿星狙擊（動作版）', 16, 1.68, {4: (93, 274, 106, 276)}),
    ('skill-rain', '技能 星光箭雨（動作版）', 16, 1.68, {5: (69, 183, 107, 203)}),
]
COMBINED = [('attack-combined', '普通攻擊 裂隙箭（組合預覽）', 10, 2.66, {2: (70, 241, 107, 248)}),
            ('skill-snipe-combined', '技能 穿星狙擊（組合預覽）', 16, 3.08, {4: (93, 274, 106, 276)})]

def clear_component(frame, bbox):
    """清除 bbox 對應連通元件(alpha>16,8鄰接)的全部像素,回傳清除數。"""
    arr = np.array(frame)
    a = arr[..., 3] > 16
    x0, y0, x1, y1 = bbox
    seeds = [(y, x) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if a[y, x]]
    assert seeds, bbox
    seen = set(seeds); q = deque(seeds)
    while q:
        cy, cx = q.popleft()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < arr.shape[0] and 0 <= nx < arr.shape[1] and a[ny, nx] and (ny, nx) not in seen:
                    seen.add((ny, nx)); q.append((ny, nx))
    xs = [p[1] for p in seen]; ys = [p[0] for p in seen]
    assert (min(xs), min(ys), max(xs), max(ys)) == bbox, (bbox, (min(xs), min(ys), max(xs), max(ys)))
    for y, x in seen:
        arr[y, x] = 0
    # 清除元件周邊淡色殘影(alpha<=16),避免 bbox 仍被殘像素撐住
    y0b, y1b = max(0, y0 - 3), min(arr.shape[0], y1 + 4)
    x0b, x1b = max(0, x0 - 3), min(arr.shape[1], x1 + 4)
    region = arr[y0b:y1b, x0b:x1b]
    region[region[..., 3] <= 16] = 0
    return Image.fromarray(arr, 'RGBA'), len(seen)

def load_atlas(key, n, fw=384):
    fn = f'atlas-{key}-{fw*n}x384.png.b64'
    return Image.open(io.BytesIO(base64.b64decode(open(os.path.join(D, fn)).read()))).convert('RGBA')

def process(key, label, n, dur, targets, fw=384):
    atlas = load_atlas(key, n, fw)
    frames = [atlas.crop((i * fw, 0, (i + 1) * fw, 384)) for i in range(n)]
    before = [hashlib.md5(f.tobytes()).hexdigest() for f in frames]
    out = list(frames)
    for idx, bbox in targets.items():
        out[idx], cleared = clear_component(frames[idx], bbox)
        print(label, '第', idx + 1, '格清除', cleared, 'px', bbox,
              'bbox', frames[idx].getchannel('A').getbbox(), '->', out[idx].getchannel('A').getbbox())
    for i in range(n):
        if i not in targets:
            assert hashlib.md5(out[i].tobytes()).hexdigest() == before[i], (key, i)
    bv.save_atlas(out, D, key, frame_w=fw)
    bv.save_gif(out, D, key, dur)
    return out

results = {}
for key, label, n, dur, targets in JOBS:
    results[label] = (process(key, label, n, dur, targets), 384)
for key, label, n, dur, targets in COMBINED:
    results[label] = (process(key, label, n, dur, targets, fw=768), 768)

mj_path = os.path.join(D, 'monster.json'); mj = json.load(open(mj_path))
note = '左側游離箭矢2026-12-19清除:移動C第2/3格、普攻第3格、穿星狙擊第5格、星光箭雨第6格,只清連通殘片其餘格不動,組合預覽同步。'
mj['notes'] = mj['notes'].split('左側游離箭矢2026-12-19')[0] + note
json.dump(mj, open(mj_path, 'w'), ensure_ascii=False, indent=2)

# 逐格圖(四支動作,原尺寸384,全中文)
SHEETS = [('move-c', '移動C（未選）', 'void-archer-move-c-frames-v1.jpg'),
          ('attack', '普通攻擊 裂隙箭（動作版）', 'void-archer-attack-frames-v1.jpg'),
          ('skill-snipe', '技能 穿星狙擊（動作版）', 'void-archer-snipe-frames-v1.jpg'),
          ('skill-rain', '技能 星光箭雨（動作版）', 'void-archer-rain-frames-v1.jpg')]
labels = {label: frames for label, (frames, fw) in results.items()}
for key, label, fname in SHEETS:
    frames = labels[label]; n = len(frames); cols = 4; rows = (n + cols - 1) // cols
    sheet = Image.new('RGB', (384 * cols, 40 + 384 * rows), (34, 36, 44)); dr = ImageDraw.Draw(sheet)
    dr.text((8, 8), f'裂隙射手 {label} 共{n}格 原尺寸384（左側游離箭矢已清除）',
            fill=(255, 255, 255), font=FONT)
    for i, f in enumerate(frames):
        x, y = (i % cols) * 384, 40 + (i // cols) * 384
        bg = Image.new('RGBA', (384, 384), (44, 47, 56, 255)); bg.alpha_composite(f)
        sheet.paste(bg.convert('RGB'), (x, y))
        dr.rectangle([x, y, x + 383, y + 383], outline=(120, 120, 140))
        dr.text((x + 6, y + 6), f'第{i+1}格', fill=(255, 230, 0), font=FONT2)
    sheet.save(os.path.join(YF, fname), quality=92)
    print(fname, sheet.size)

# 高清展示 v5:只換六招內嵌圖
srcs = {}
for label, (frames, fw) in results.items():
    atlas = Image.new('RGBA', (fw * len(frames), 384))
    for i, f in enumerate(frames):
        atlas.alpha_composite(f, (i * fw, 0))
    buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=78)
    srcs[label] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()

html = open(f'{YF}/void-check-08-v4-hd.html').read()
monster = split.parse_data(html)[0]
hit = []
for a in monster['actions']:
    if a['label'] in srcs:
        a['src'] = srcs[a['label']]; hit.append(a['label'])
print('showcase replaced', hit)
assert set(hit) == set(srcs), hit
rendered = split.render(monster, '虛空展示・裂隙射手')
path = f'{YF}/void-check-08-v5-hd.html'
open(path, 'w').write(rendered)
print(path, len(rendered.encode()))
print('done')
