#!/usr/bin/env python3
"""衛士修正7: 岩盾格擋盾面朝左(與身體方向一致)+舉到胸口。
胸口量測: idle第1格頭頂y=204底y=376,胸口=軀幹正面(朝右)發光裂紋交會處
中心約(x=200,y=262)。舊版盾中心約(163,270),偏左37px只在身體左側。
做法: 無盾身體(左前臂彎起拳在胸口,錘每格在右手)為底,盾牌精靈
(取自idle原盾,49x84)沿軌跡合成:原位(169,334)>逐漸舉起>盾中心
對齊胸口(200,262)>閃光(舊閃光盾)>回原位。身體不移動。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-guardian')
mon = json.load(open(os.path.join(BASE, 'monster.json')))
SRC = '/tmp/lava-guardian-base/media-generation-edit-the-reference-image-into-0-8f725501-ac18-4265-ad02-71c25fd11078.webp'
CHEST = (200, 262)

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
    return [im.crop((i * fw, 0, (i + 1) * fw, im.height)) for i in range(n)], fw

def join(fs):
    out = Image.new('RGBA', (fs[0].width * len(fs), fs[0].height), (0, 0, 0, 0))
    for i, f in enumerate(fs):
        out.alpha_composite(f, (i * f.width, 0))
    return out

def face_left(spr, t):
    """盾面朝左: 水平翻轉+透視壓縮(左緣全高=盾面前緣,右緣縮短貼身體),t=轉向程度0..1"""
    if t <= 0: return spr
    src = spr.transpose(Image.FLIP_LEFT_RIGHT)
    w = max(8, round(src.width * (1 - 0.38 * t)))
    out = Image.new('RGBA', (w, src.height), (0, 0, 0, 0))
    for x in range(w):
        u = x / max(1, w - 1)  # 0左緣 1右緣
        sx = min(src.width - 1, int(u * src.width))
        col = src.crop((sx, 0, sx + 1, src.height))
        hs = 1 - 0.14 * t * u
        nh = max(1, round(src.height * hs))
        col = col.resize((1, nh), Image.LANCZOS)
        out.alpha_composite(col, (x, (src.height - nh) // 2))
    # 左緣前緣高光(盾面朝左的邊)
    a = np.array(out).astype(np.int32)
    edge = a[:, :3]
    m = edge[:, :, 3] > 16
    edge[m, 0] = np.clip(edge[m, 0] * 1.35 + 30, 0, 255)
    edge[m, 1] = np.clip(edge[m, 1] * 1.2 + 12, 0, 255)
    a[:, :3] = edge
    face = Image.fromarray(a.astype(np.uint8))
    thick = max(2, round(6 * t))
    canvas = Image.new('RGBA', (w + thick, src.height), (0, 0, 0, 0))
    dark = np.array(face).astype(np.int32)
    dark[:, :, :3] = (dark[:, :, :3] * 0.45).astype(np.int32)
    canvas.alpha_composite(Image.fromarray(dark.astype(np.uint8)), (thick, 0))
    canvas.alpha_composite(face, (0, 0))
    return canvas

idle = frames(load('idle'), 8)[0][0]
ib = idle.getchannel('A').getbbox()
old_block = frames(load('skill-block'), 12)[0]
print('idle bbox', ib, '胸口中心', CHEST)

# 無盾身體: 洋紅去背 + 最大連通元件,縮放對齊idle高/右緣/底
im = Image.open(SRC).convert('RGB')
arr = np.asarray(im).astype(np.int32)
dist = np.sqrt(((arr - np.array([255, 0, 255])) ** 2).sum(axis=2))
alpha = np.clip((dist - 90) / 70 * 255, 0, 255).astype(np.uint8)  # int32避免溢位
rgb = arr.copy()
excess = np.minimum(rgb[:, :, 0], rgb[:, :, 2]) - rgb[:, :, 1]
spill = np.clip(excess - 20, 0, None)
rgb[:, :, 0] -= spill; rgb[:, :, 2] -= spill
rgba = np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8)
mask = alpha > 16
lab, n = ndimage.label(mask)
sizes = ndimage.sum(mask, lab, range(1, n + 1))
keep = int(np.argmax(sizes)) + 1
rgba[lab != keep, 3] = 0
ys, xs = np.where(lab == keep)
crop = Image.fromarray(rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 'RGBA')
target_h = ib[3] - ib[1]
scale = target_h / crop.height
nf = crop.resize((round(crop.width * scale), target_h), Image.LANCZOS)
base_b = Image.new('RGBA', (384, 384), (0, 0, 0, 0))  # 前臂彎起(舉盾)
base_b.alpha_composite(nf, (ib[2] - nf.width, ib[3] - nf.height))
# 混合底A: idle手臂垂下 + 無盾下半身(盾低位時用)
a = np.array(idle); b = np.array(base_b)
reg = np.zeros((384, 384), bool); reg[290:, :196] = True
a[reg] = b[reg]
base_a = Image.fromarray(a)
print('無盾身體 bbox', base_b.getchannel('A').getbbox())

# 盾牌精靈: idle原盾
s = idle.crop((143, 292, 194, 378))
shield = s.crop(s.getchannel('A').getbbox())
print('盾尺寸', shield.size)
# 閃光盾: 舊格擋第7/8/9格盾裁切縮至盾高
flash = []
for i in (6, 7, 8):
    c = old_block[i].crop((130, 220, 196, 320))
    flash.append(c.resize((55, shield.height), Image.LANCZOS))

# 軌跡: (盾中心, 底, 盾圖, 朝左轉向t) None=原idle原位
plan = [
    None,
    ((174, 316), base_a, shield, 0.35),
    ((184, 294), base_a, shield, 0.7),
    ((193, 276), base_b, shield, 1.0),
    (CHEST, base_b, shield, 1.0),
    (CHEST, base_b, shield, 1.0),
    (CHEST, base_b, flash[0], 1.0),
    (CHEST, base_b, flash[1], 1.0),
    (CHEST, base_b, flash[2], 1.0),
    ((193, 276), base_b, shield, 1.0),
    ((182, 300), base_a, shield, 0.6),
    None,
]
block = []
for i, p in enumerate(plan):
    if p is None:
        f = idle.copy(); center = (169, 334)
    else:
        center, base, spr, t = p
        spr = face_left(spr, t)
        f = base.copy()
        f.alpha_composite(spr, (center[0] - spr.width // 2, center[1] - spr.height // 2))
    bb = f.getchannel('A').getbbox()
    margins = (bb[0], 384 - bb[2], bb[1], 384 - bb[3])
    print('格', i + 1, '盾中心', center, 'bbox', bb, '邊距', margins)
    assert min(margins[0], margins[1], margins[2]) >= 40
    if i + 1 in (5, 6, 7, 8, 9):
        assert center == CHEST
    block.append(f)

save(mon['actions']['skill-block']['atlas'], join(block))
mon['actions']['skill-block']['phases'] = [
    '盾原位', '逐漸舉起', '逐漸舉起', '舉向胸口', '盾中心對齊胸口', '盾中心對齊胸口',
    '盾閃光開始', '盾閃光最亮', '盾閃光消退', '逐漸回原位', '逐漸回原位', '回原位']
if 'Lin修正7' not in mon.get('notes', ''):
    mon['notes'] = mon.get('notes', '') + (
        ' 2026-12-19 Lin修正7:岩盾格擋盾面朝左方向與怪物身體一致(盾水平翻轉+透視壓縮,左緣全高為盾面前緣右緣貼身體,舉起時逐格轉向朝左,回原位轉回;盾中心對齊胸口x=200,y=262,流程原位>舉起>胸口>閃光>回原位,錘每格都在,身體不移動)。')
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

# GIF + assets
prev = os.path.join(BASE, 'preview'); os.makedirs(prev, exist_ok=True)
for k, act in mon['actions'].items():
    fs, fw = frames(load(k), act['frames'])
    dur = int(act['durationSec'] * 1000 / act['frames'])
    fs[0].save(os.path.join(prev, k + '.gif'), save_all=True,
               append_images=fs[1:], duration=dur, loop=0, disposal=2)
im2 = load('skill-block')
half = im2.resize((im2.width // 2, 192), Image.LANCZOS)
buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
pat = re.compile(r'("lava-lava-guardian-skill-block": ")[^"]+(")')
for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
    s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), open(path).read())
    if s2 != open(path).read():
        open(path, 'w').write(s2); print('assets', os.path.basename(path))

# 逐格圖: 畫圈標胸口
font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 22)
font_t = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 26)
font_s = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 20)
cols, rows = 4, 3
sh = Image.new('RGB', (cols * 384, 50 + rows * 424), (35, 38, 48))
d = ImageDraw.Draw(sh)
d.text((16, 10), '技能 岩盾格擋（盾面朝左，青圈=胸口）', font=font_t, fill=(255, 220, 0))
for i, f in enumerate(block):
    x, y = (i % cols) * 384, 50 + (i // cols) * 424
    sh.paste(f, (x, y), f)
    cx, cy = x + CHEST[0], y + CHEST[1]
    d.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], outline=(0, 255, 255), width=3)
    d.line([cx - 32, cy, cx + 32, cy], fill=(0, 255, 255), width=2)
    d.line([cx, cy - 32, cx, cy + 32], fill=(0, 255, 255), width=2)
    d.text((cx + 28, cy - 34), '胸口', font=font_s, fill=(0, 255, 255))
    d.text((x + 160, y + 392), f'第{i + 1}格', font=font, fill=(255, 220, 0))
outp = os.path.expanduser('~/workspace/your_files/lava-guardian-block-frames-v8.jpg')
sh.save(outp, quality=90); print(outp)

# 單頁展示 v9
actions = []
for k, act in mon['actions'].items():
    atlas = load(k)
    img = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, 'WEBP', quality=85)
    actions.append(dict(key=k, label=act['name'], frames=act['frames'],
                        fw=img.width // act['frames'], dur=act['durationSec'],
                        src='data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()))
for act in actions:
    im3 = Image.open(io.BytesIO(base64.b64decode(act['src'].split(',', 1)[1]))); im3.load()
    assert im3.width == act['fw'] * act['frames'] and im3.height == 192, act['key']
print('展示驗證', len(actions), '招')
tmpl = open(os.path.expanduser('~/workspace/your_files/lava-check-05-v9.html')).read()
data = [dict(name=mon['name'], tier='中等', points=mon['points'], actions=actions)]
html = re.sub(r'const DATA=.*?;const app',
              'const DATA=' + json.dumps(data, ensure_ascii=False) + ';const app',
              tmpl, flags=re.S)
outp = os.path.expanduser('~/workspace/your_files/lava-check-05-v10.html')
open(outp, 'w').write(html)
print(outp, os.path.getsize(outp) // 1024, 'KB')
