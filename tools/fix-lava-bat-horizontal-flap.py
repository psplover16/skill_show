#!/usr/bin/env python3
"""熔岩蝙蝠水平噴射: 翅膀拍動版重生整合。
全動作單一倍率(身體大小一致), 身體質心(排除火焰像素)對齊x=192,
底y=370, 邊距>=40。同步assets, 重建單頁展示v6。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-bat')
SRC = os.path.join(BASE, 'src-fix',
    'media-generation-2d-12-6-2-ff00ff-1-2-3-4-5-6-7-0-8e4ca971-8152-4021-9d26-2d8b717a68ce.webp')
mon = json.load(open(os.path.join(BASE, 'monster.json')))

def load(key):
    a = mon['actions'][key]
    return Image.open(io.BytesIO(base64.b64decode(
        open(os.path.join(BASE, a['atlas'] + '.b64')).read()))).convert('RGBA')

def save(key, im):
    a = mon['actions'][key]
    q = im.quantize(colors=256, method=Image.FASTOCTREE)
    buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
    open(os.path.join(BASE, a['atlas'] + '.b64'), 'w').write(
        base64.b64encode(buf.getvalue()).decode())

def bbox(fr):
    al = np.array(fr)[:, :, 3]; ys, xs = np.where(al > 16)
    return int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())

def key_magenta(cell):
    arr = np.array(cell.convert('RGB')).astype(np.int32)
    dist = np.sqrt(((arr - np.array([255, 0, 255])) ** 2).sum(axis=2))
    alpha = np.clip((dist - 55) / 70, 0, 1)
    out = arr.astype(np.float32)
    spill = np.minimum(out[:, :, 0], out[:, :, 2]) - out[:, :, 1]
    m = spill > 25
    out[m, 0] -= spill[m] * 0.55; out[m, 2] -= spill[m] * 0.55
    rgba = np.dstack([np.clip(out, 0, 255), alpha * 255]).astype(np.uint8)
    lab, n = ndimage.label(alpha > 0.25)
    if n:
        sizes = ndimage.sum(alpha > 0.25, lab, range(1, n + 1))
        keep = np.zeros(n + 1, bool)
        keep[1:] = sizes >= max(250, sizes.max() * 0.012)
        rgba[~keep[lab], 3] = 0
    return Image.fromarray(rgba, 'RGBA')

sheet = Image.open(SRC).convert('RGB')
cols, rows, n = 6, 2, 12
full = key_magenta(sheet)
al = np.array(full)[:, :, 3]
lab, nl = ndimage.label(al > 64)
cw, ch = sheet.width // cols, sheet.height // rows
frames = [Image.new('RGBA', (cw + 600, ch + 200), (0, 0, 0, 0)) for _ in range(n)]
for idx, sl in enumerate(ndimage.find_objects(lab), 1):
    if sl is None or int((lab[sl] == idx).sum()) < 250: continue
    cy = (sl[0].start + sl[0].stop) / 2; cx = (sl[1].start + sl[1].stop) / 2
    cell_i = min(rows - 1, int(cy // ch)) * cols + min(cols - 1, int(cx // cw))
    comp = np.array(full.crop((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))).copy()
    comp[lab[sl] != idx, 3] = 0
    frames[cell_i].alpha_composite(Image.fromarray(comp, 'RGBA'),
        (sl[1].start - (cell_i % cols) * cw + 300,
         sl[0].start - (cell_i // cols) * ch + 100))

contents = []
for i in range(n):
    x0, x1, y0, y1 = bbox(frames[i])
    contents.append(frames[i].crop((x0, y0, x1 + 1, y1 + 1)))
    print(i + 1, 'src尺寸', contents[-1].size)
def body_cx(content):
    arr = np.array(content).astype(np.int32)
    flame = (arr[:, :, 0] > 180) & (arr[:, :, 1] > 100) & (arr[:, :, 2] < 130)
    body = np.where(flame, 0, arr[:, :, 3]).astype(np.float64)
    col = body.sum(axis=0); cum = np.cumsum(col) / col.sum()
    return (np.searchsorted(cum, 0.05) + np.searchsorted(cum, 0.95)) / 2

# 倍率同時受質心對齊x=192+邊距40限制, 火焰伸長不擠偏身體
scale = min(min(304 / c.width, 333 / c.height,
                152 / body_cx(c), 152 / (c.width - body_cx(c)))
            for c in contents)
print('單一倍率', round(scale, 3))

out = Image.new('RGBA', (384 * n, 384), (0, 0, 0, 0))
for i, content in enumerate(contents):
    nw = max(1, round(content.width * scale)); nh = max(1, round(content.height * scale))
    resized = content.resize((nw, nh), Image.LANCZOS)
    arr = np.array(resized).astype(np.int32)
    # 身體質心: 排除火焰(高紅高綠低藍)像素
    flame = (arr[:, :, 0] > 180) & (arr[:, :, 1] > 100) & (arr[:, :, 2] < 130)
    body = np.where(flame, 0, arr[:, :, 3]).astype(np.float64)
    col = body.sum(axis=0); cum = np.cumsum(col) / col.sum()
    cx = (np.searchsorted(cum, 0.05) + np.searchsorted(cum, 0.95)) / 2
    rx0, rx1, ry0, ry1 = bbox(resized)
    nx = round(192 - cx); nx = max(40 - rx0, min(nx, 384 - 40 - (rx1 + 1)))
    ny = 370 - ry1
    if ny + ry0 < 40: ny = 40 - ry0
    out.alpha_composite(resized, (i * 384 + nx, ny))
    print(i + 1, '尺寸', nw, nh, '身體質心x', round(nx + cx, 1),
          '邊距', nx + rx0, 383 - (nx + rx1), ny + ry0, '底', ny + ry1)
    assert min(nx + rx0, 383 - (nx + rx1), ny + ry0) >= 40
save('skill-breath-horizontal', out)

# assets 同步
half = out.resize((out.width // 2, 192), Image.LANCZOS)
buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
pat = re.compile(r'("lava-lava-bat-skill-breath-horizontal": ")[^"]+(")')
for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
    s = open(path).read(); s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), s)
    if s2 != s: open(path, 'w').write(s2); print('assets', os.path.basename(path))

if '水平噴射拍翼' not in mon['notes']:
    mon['notes'] += ' 2026-12-19 水平噴射拍翼版:翅膀逐格拍動,身體質心(排除火焰)對齊x=192底y=370邊距>=40。'
    json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'),
              ensure_ascii=False, indent=2)

# 單頁展示 v6 重建 (含全部修正)
actions = []
for k, act in mon['actions'].items():
    atlas = load(k); img = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, 'WEBP', quality=85)
    actions.append(dict(key=k, label=act['name'], frames=act['frames'],
                        fw=img.width // act['frames'], dur=act['durationSec'],
                        src='data:image/webp;base64,' +
                            base64.b64encode(buf.getvalue()).decode()))
for act in actions:
    im = Image.open(io.BytesIO(base64.b64decode(act['src'].split(',', 1)[1]))); im.load()
    assert im.width == act['fw'] * act['frames'] and im.height == 192, act['key']
print(f"展示驗證: {len(actions)} 招全部可解碼切格正確")
tmpl = open(os.path.expanduser('~/workspace/your_files/lava-check-04-v5.html')).read()
data_js = [dict(name=mon['name'], tier='弱小', points=mon['points'], actions=actions)]
html = re.sub(r'const DATA=.*?;const app',
              'const DATA=' + json.dumps(data_js, ensure_ascii=False) + ';const app',
              tmpl, flags=re.S)
out_html = os.path.expanduser('~/workspace/your_files/lava-check-04-v6.html')
open(out_html, 'w').write(html)
print(out_html, os.path.getsize(out_html) // 1024, 'KB')
