#!/usr/bin/env python3
"""衛士修正9: 岩盾格擋按規則重生。
胸口確認(idle第1格,頭頂y=204底y=376):上半身軀幹正面發光裂紋
x約180-225,y約240-285,胸口中心=(200,262)。舊盾中心約(169,334)在腰腹左下。
做法:無盾身體(左前臂彎起拳在胸口,錘每格在右手)為底,盾沿軌跡舉起時
逐格轉為側緣:寬度49>42>34>27>24,盾中心對齊胸口(200,262),盾面朝左
(左緣亮邊=盾面前緣),盾背貼身體(右側暗色厚度),只見側緣厚度不見正臉。
流程原位>舉起>胸口>閃光(左緣發光)>回原位。身體不移動。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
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
    return [im.crop((i * fw, 0, (i + 1) * fw, im.height)) for i in range(n)]

def join(fs):
    out = Image.new('RGBA', (384 * len(fs), 384), (0, 0, 0, 0))
    for i, f in enumerate(fs):
        out.alpha_composite(f, (i * 384, 0))
    return out

idle = frames(load('idle'), 8)[0]
ib = idle.getchannel('A').getbbox()
print('idle bbox', ib, '胸口中心', CHEST)

# 無盾身體(同v6):洋紅去背int32,最大連通元件,對齊idle高/右緣/底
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
sizes = ndimage.sum(mask, lab, range(1, n + 1))
keep = int(np.argmax(sizes)) + 1
rgba[lab != keep, 3] = 0
ys, xs = np.where(lab == keep)
crop = Image.fromarray(rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1], 'RGBA')
target_h = ib[3] - ib[1]
scale = target_h / crop.height
nf = crop.resize((round(crop.width * scale), target_h), Image.LANCZOS)
base_b = Image.new('RGBA', (384, 384), (0, 0, 0, 0))  # 前臂彎起拳在胸口
base_b.alpha_composite(nf, (ib[2] - nf.width, ib[3] - nf.height))
a = np.array(idle); b = np.array(base_b)
reg = np.zeros((384, 384), bool); reg[290:, :196] = True
a[reg] = b[reg]
base_a = Image.fromarray(a)  # 手臂垂下(盾低位)
print('無盾身體 bbox', base_b.getchannel('A').getbbox())

# 盾牌精靈:idle原盾;側緣版=水平壓縮+左緣亮邊(盾面朝左)+右側暗厚度(盾背貼身)
s = idle.crop((143, 292, 194, 378))
shield = s.crop(s.getchannel('A').getbbox())
print('原盾尺寸', shield.size)

def edge_shield(width, glow=0):
    """盾轉側緣:只見窄側緣厚度。glow 0=無,1=開始,2=最亮,3=消退"""
    h = shield.height
    spr = shield.resize((width, h), Image.LANCZOS)
    px = np.array(spr).astype(np.int32)
    px[:, :, :3] = np.clip(px[:, :, :3] * 1.45 + 18, 0, 255)  # 側緣提亮可辨識
    # 盾形收邊:上下兩端收窄,不是黑矩形
    taper = np.ones((h, width), np.float32)
    for yy in range(h):
        edge = min(yy, h - 1 - yy)
        if edge < 10:
            cut = int((10 - edge) * width / 22)
            taper[yy, :cut] = 0; taper[yy, width - cut:] = 0
    px[:, :, 3] = (px[:, :, 3] * taper).astype(np.int32)
    # 右側1/3壓暗=盾背厚度貼身體;左緣2px提亮=盾面前緣朝左
    w = width
    dark = np.linspace(1.0, 0.62, w)[None, :, None]
    px[:, :, :3] = (px[:, :, :3] * dark).astype(np.int32)
    px[:, :2, 0] = np.clip(px[:, :2, 0] * 1.6 + 40, 0, 255)
    px[:, :2, 1] = np.clip(px[:, :2, 1] * 1.3 + 15, 0, 255)
    spr = Image.fromarray(np.clip(px, 0, 255).astype(np.uint8), 'RGBA')
    if glow:
        strength = {1: 0.45, 2: 1.0, 3: 0.3}[glow]
        glow_im = Image.new('RGBA', (width + 36, h + 24), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_im)
        # 左緣發光線+光暈
        gd.line([(18, 12), (18, 12 + h)], fill=(255, 140, 20, int(255 * strength)), width=5)
        gd.line([(18, 12), (18, 12 + h)], fill=(255, 220, 120, int(255 * strength)), width=2)
        glow_im = glow_im.filter(ImageFilter.GaussianBlur(4))
        # 本體左緣再疊亮
        core = Image.new('RGBA', glow_im.size, (0, 0, 0, 0))
        cd = ImageDraw.Draw(core)
        cd.line([(18, 12), (18, 12 + h)], fill=(255, 190, 60, int(230 * strength)), width=2)
        out = Image.new('RGBA', glow_im.size, (0, 0, 0, 0))
        out.alpha_composite(glow_im)
        out.alpha_composite(spr, (18, 12))
        out.alpha_composite(core)
        return out, (18 + width // 2, 12 + h // 2)  # 盾中心在精靈內座標
    return spr, (width // 2, h // 2)

# 軌跡:(盾中心, 底圖, 盾寬, glow) None=原idle(盾原位)
plan = [
    None,
    ((176, 318), base_a, 42, 0),
    ((188, 296), base_a, 34, 0),
    ((196, 276), base_b, 27, 0),
    (CHEST, base_b, 24, 0),
    (CHEST, base_b, 24, 0),
    (CHEST, base_b, 24, 1),
    (CHEST, base_b, 24, 2),
    (CHEST, base_b, 24, 3),
    ((196, 276), base_b, 27, 0),
    ((186, 300), base_a, 36, 0),
    None,
]
block = []
for i, p in enumerate(plan):
    if p is None:
        f = idle.copy(); center = (169, 334); width = shield.width
    else:
        center, base, width, glow = p
        spr, sc = edge_shield(width, glow)
        f = base.copy()
        f.alpha_composite(spr, (center[0] - sc[0], center[1] - sc[1]))
    bb = f.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()
    margins = (bb[0], 384 - bb[2], bb[1], 384 - bb[3])
    print('格', i + 1, '盾中心', center, '盾寬', width, 'bbox', bb, '邊距', margins)
    assert min(margins[0], margins[1], margins[2]) >= 40, (i + 1, margins)
    if i + 1 in (5, 6, 7, 8, 9):
        assert center == CHEST and width == 24
    block.append(f)

atlas = join(block)
save(mon['actions']['skill-block']['atlas'], atlas)
mon['actions']['skill-block']['phases'] = [
    '盾原位', '逐漸舉起', '逐漸舉起', '舉向胸口', '盾中心對齊胸口', '盾中心對齊胸口',
    '盾閃光開始', '盾閃光最亮', '盾閃光消退', '逐漸回原位', '逐漸回原位', '回原位']
if 'Lin修正9' not in mon.get('notes', ''):
    mon['notes'] = mon.get('notes', '') + (
        ' 2026-12-19 Lin修正9:岩盾格擋按規則重生,先確認胸口=上半身軀幹發光裂紋'
        '中心x=200,y=262,盾中心對齊胸口,盾面朝左盾背貼身體只見側緣厚度不見正臉'
        '(舉起時盾寬49>42>34>27>24逐格轉側緣),流程原位>舉起>胸口>閃光>回原位,'
        '錘每格都在,身體不移動。')
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

# GIF + assets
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

# 逐格圖:每格畫圈標胸口
font_p = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
font = ImageFont.truetype(font_p, 22)
font_t = ImageFont.truetype(font_p, 26)
font_s = ImageFont.truetype(font_p, 20)
labels = mon['actions']['skill-block']['phases']
cols, rows = 4, 3
sh = Image.new('RGB', (cols * 384, 50 + rows * 424), (35, 38, 48))
d = ImageDraw.Draw(sh)
d.text((16, 10), '技能 岩盾格擋（青圈=胸口，盾中心對齊胸口・盾面朝左只見側緣）',
       font=font_t, fill=(255, 220, 0))
for i, f in enumerate(block):
    x, y = (i % cols) * 384, 50 + (i // cols) * 424
    sh.paste(f, (x, y), f)
    cx, cy = x + CHEST[0], y + CHEST[1]
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], outline=(0, 255, 255), width=2)
    d.line([cx - 34, cy, cx + 34, cy], fill=(0, 255, 255), width=2)
    d.line([cx, cy - 34, cx, cy + 34], fill=(0, 255, 255), width=2)
    d.text((cx + 30, cy - 36), '胸口', font=font_s, fill=(0, 255, 255))
    d.text((x + 150, y + 390), f'第{i + 1}格 {labels[i]}', font=font, fill=(255, 220, 0))
outp = os.path.expanduser('~/workspace/your_files/lava-guardian-block-frames-v10.jpg')
sh.save(outp, quality=90); print(outp)

# 單頁展示 v13:以 v12 為底換格擋
html = open(os.path.expanduser('~/workspace/your_files/lava-check-05-v12.html')).read()
entry = json.dumps({"key": "skill-block", "label": "技能 岩盾格擋", "frames": 12,
                    "fw": 192, "dur": 1.68, "src": uri}, ensure_ascii=False)
html2, n = re.subn(r'\{"key": "skill-block",.*?\}(?=, \{"key": "death")', entry, html, flags=re.S)
assert n == 1, n
outp = os.path.expanduser('~/workspace/your_files/lava-check-05-v13.html')
open(outp, 'w').write(html2)
print(outp, os.path.getsize(outp) // 1024, 'KB')
