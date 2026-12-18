#!/usr/bin/env python3
"""衛士修正11: 岩盾格擋用Lin確認prompt重生。
怪物朝右,盾面朝右盾背貼胸口放胸前,盾完整離地舉起中心對齊胸口,
閃光>回原位,錘每格都在。切格:洋紅去背int32+連通元件歸格,
全動作單一倍率對齊idle高,底對齊idle底,右緣對齊idle右緣(身體不移動)。"""
import base64, glob, io, json, os, re, statistics
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-guardian')
mon = json.load(open(os.path.join(BASE, 'monster.json')))
SRC = os.path.join(BASE, 'candidates/media-generation-12-6-2-1-2-3-4-5-6-7-8-9-10-1-0-252c67c0-3418-43f2-be9a-be2a2205326e.webp')

def load(k):
    a = mon['actions'][k]
    return Image.open(io.BytesIO(base64.b64decode(
        open(os.path.join(BASE, a['atlas'] + '.b64')).read()))).convert('RGBA')

def save(name, im):
    q = im.quantize(colors=256, method=Image.FASTOCTREE)
    buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
    open(os.path.join(BASE, name + '.b64'), 'w').write(base64.b64encode(buf.getvalue()).decode())

def frames(im, n):
    fw = im.width // n
    return [im.crop((i * fw, 0, (i + 1) * fw, im.height)) for i in range(n)]

idle = frames(load('idle'), 8)[0]
ib = idle.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()
print('idle bbox', ib, '高', ib[3] - ib[1])

im = Image.open(SRC).convert('RGB')
arr = np.asarray(im).astype(np.int32)
dist = np.sqrt(((arr - np.array([255, 0, 255])) ** 2).sum(axis=2))
alpha = np.clip((dist - 90) / 70 * 255, 0, 255).astype(np.uint8)
rgb = arr.copy()
excess = np.minimum(rgb[:, :, 0], rgb[:, :, 2]) - rgb[:, :, 1]
spill = np.clip(excess - 20, 0, None)
rgb[:, :, 0] -= spill; rgb[:, :, 2] -= spill
rgba = np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8)
mask = alpha > 16
lab, n = ndimage.label(mask)
objs = ndimage.find_objects(lab)
cells = {}
for i, sl in enumerate(objs, 1):
    area = int((lab[sl] == i).sum())
    if area < 2000:
        continue
    cy = (sl[0].start + sl[0].stop) / 2; cx = (sl[1].start + sl[1].stop) / 2
    col = min(5, int(cx // (im.width / 6))); row = min(1, int(cy // (im.height / 2)))
    idx = row * 6 + col
    if idx not in cells or area > cells[idx][0]:
        cells[idx] = (area, sl)
assert len(cells) == 12, sorted(cells)
crops = []
for idx in range(12):
    _, sl = cells[idx]
    sub = rgba[sl].copy()
    sub[lab[sl] != (list(objs).index(sl) + 1), 3] = 0
    # 上行找label:直接用該sl內最大元件
    labsl = lab[sl]
    vals, counts = np.unique(labsl[labsl > 0], return_counts=True)
    keep = vals[np.argmax(counts)]
    sub[labsl != keep, 3] = 0
    ys, xs = np.where(sub[:, :, 3] > 16)
    crops.append(Image.fromarray(sub[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 'RGBA'))
    print('格', idx + 1, '原尺寸', crops[-1].size)
med_h = statistics.median(c.height for c in crops)
scale = (ib[3] - ib[1]) / med_h
print('中位高', med_h, '單一倍率', round(scale, 4))
block = []
for i, c in enumerate(crops):
    nf = c.resize((round(c.width * scale), round(c.height * scale)), Image.LANCZOS)
    f = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
    f.alpha_composite(nf, (ib[2] - nf.width, ib[3] - nf.height))
    bb = f.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()
    margins = (bb[0], 384 - bb[2], bb[1], 384 - bb[3])
    print('格', i + 1, 'bbox', bb, '邊距', margins)
    assert min(margins[0], margins[1], margins[2]) >= 40, (i + 1, margins)
    block.append(f)

atlas = Image.new('RGBA', (384 * 12, 384), (0, 0, 0, 0))
for i, f in enumerate(block):
    atlas.alpha_composite(f, (i * 384, 0))
save(mon['actions']['skill-block']['atlas'], atlas)
labels = ['盾原位', '逐漸舉起', '逐漸舉起', '舉向胸口', '盾在胸口前', '盾在胸口前',
          '盾閃光開始', '盾閃光最亮', '盾閃光消退', '逐漸下降', '逐漸回原位', '回原位']
mon['actions']['skill-block']['phases'] = labels
if 'Lin修正11' not in mon.get('notes', ''):
    mon['notes'] = mon.get('notes', '') + (
        ' 2026-12-19 Lin修正11:岩盾格擋用Lin確認prompt重生,怪物朝右盾面朝右'
        '盾背貼胸口放胸前,盾完整離地舉起中心對齊胸口,流程原位>舉起>胸口>閃光>回原位,'
        '錘每格都在,身體不移動。')
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

prev = os.path.join(BASE, 'preview'); os.makedirs(prev, exist_ok=True)
for k, act in mon['actions'].items():
    fs = frames(load(k), act['frames'])
    dur = int(act['durationSec'] * 1000 / act['frames'])
    fs[0].save(os.path.join(prev, k + '.gif'), save_all=True,
               append_images=fs[1:], duration=dur, loop=0, disposal=2)
half = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
pat = re.compile(r'("lava-lava-guardian-skill-block": ")[^"]+(")')
for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
    old = open(path).read()
    s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), old)
    if s2 != old:
        open(path, 'w').write(s2); print('assets', os.path.basename(path))

font_p = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
font = ImageFont.truetype(font_p, 22); font_t = ImageFont.truetype(font_p, 26)
cols, rows = 4, 3
sh = Image.new('RGB', (cols * 384, 50 + rows * 424), (35, 38, 48))
d = ImageDraw.Draw(sh)
d.text((16, 10), '技能 岩盾格擋（怪物朝右・盾面朝右放胸前・青圈=胸口）', font=font_t, fill=(255, 220, 0))
for i, f in enumerate(block):
    x, y = (i % cols) * 384, 50 + (i // cols) * 424
    sh.paste(f, (x, y), f)
    cx, cy = x + 200, y + 262
    d.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), outline=(0, 230, 255), width=3)
    d.line((cx - 36, cy, cx + 36, cy), fill=(0, 230, 255), width=2)
    d.line((cx, cy - 36, cx, cy + 36), fill=(0, 230, 255), width=2)
    d.text((cx + 32, cy - 14), '胸口', font=font, fill=(0, 230, 255))
    d.text((x + 130, y + 390), f'第{i + 1}格 {labels[i]}', font=font, fill=(255, 220, 0))
outp = os.path.expanduser('~/workspace/your_files/lava-guardian-block-frames-v12.jpg')
sh.save(outp, quality=90); print(outp)

html = open(os.path.expanduser('~/workspace/your_files/lava-check-05-v14.html')).read()
entry = json.dumps({"key": "skill-block", "label": "技能 岩盾格擋", "frames": 12,
                    "fw": 192, "dur": 1.68, "src": uri}, ensure_ascii=False)
html2, nsub = re.subn(r'\{"key": "skill-block",.*?\}(?=, \{"key": "death")', entry, html, flags=re.S)
assert nsub == 1, nsub
outp = os.path.expanduser('~/workspace/your_files/lava-check-05-v15.html')
open(outp, 'w').write(html2)
print(outp, os.path.getsize(outp) // 1024, 'KB')
