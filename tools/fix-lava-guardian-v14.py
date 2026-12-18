#!/usr/bin/env python3
"""衛士修正14: 岩盾格擋質心調整,身體核心錨點固定。
量測:以idle身體模板(頭/軀幹/腿錘區)逐格比對,第4-10格身體本已與idle對齊
(alpha核心右移是盾舉到胸前質量分布改變,不是身體移動,不可用alpha質心硬拉);
只有第3格身體整體左偏10px(頭區最佳偏移+10),逐格平移+10回身體核心錨點,
底y=374不變。其餘11格不動(md5驗證)。
注意:對修正前圖集的一次性變換,重跑前需先還原圖集,否則第3格會再右移。"""
import base64, glob, hashlib, io, json, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-guardian')
mon = json.load(open(os.path.join(BASE, 'monster.json')))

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

def bbox(f):
    return f.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()

idle = frames(load('idle'), 8)[0]
ib = bbox(idle)
old = frames(load('skill-block'), 12)
old_md5 = [hashlib.md5(f.tobytes()).hexdigest() for f in old]
print('idle bbox', ib)
for i, f in enumerate(old, 1):
    print('修正前第', i, '格 bbox', bbox(f))

# 第3格身體核心錨點左偏10px,整格右移10px(不縮放、不變形)
DX = 10
nf = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
nf.alpha_composite(old[2], (DX, 0))
bb = bbox(nf)
margins = (bb[0], 384 - bb[2], bb[1], 384 - bb[3])
print('新第3格 bbox', bb, '邊距', margins)
assert min(margins[0], margins[1], margins[2]) >= 40, margins
assert bb[3] == 374, bb

block = old[:2] + [nf] + old[3:]
for i in range(12):
    if i != 2:
        assert hashlib.md5(block[i].tobytes()).hexdigest() == old_md5[i], i + 1
print('其餘11格md5不變驗證通過')

# 身體核心錨點驗證:頭區模板比對idle,逐格最佳水平偏移應為0(±1)
idle_a = np.asarray(idle).astype(float)
ys, xs = slice(204, 248), slice(165, 245)
ref = idle_a[ys, xs]; mask = ref[:, :, 3] > 16
for i, f in enumerate(block, 1):
    fa = np.asarray(f).astype(float)
    best = None
    for dx in range(-16, 17):
        cand = np.roll(fa, dx, axis=1)[ys, xs]
        inter = int(((cand[:, :, 3] > 16) & mask).sum())
        diff = float(np.abs(cand[:, :, :3] - ref[:, :, :3])[mask].mean())
        score = inter * 2 - diff * 20
        if best is None or score > best[0]:
            best = (score, dx)
    print('修正後第', i, '格頭區錨點偏移', best[1])
    assert abs(best[1]) <= 1, (i, best[1])

atlas = Image.new('RGBA', (384 * 12, 384), (0, 0, 0, 0))
for i, fr in enumerate(block):
    atlas.alpha_composite(fr, (i * 384, 0))
save(mon['actions']['skill-block']['atlas'], atlas)
labels = mon['actions']['skill-block']['phases']
if 'Lin修正14' not in mon.get('notes', ''):
    mon['notes'] = mon.get('notes', '') + (
        ' 2026-12-19 Lin修正14:岩盾格擋質心調整身體核心錨點固定'
        '(idle身體模板逐格比對:第4-10格身體本已對齊,alpha核心右移為盾舉胸前質量分布,'
        '不用alpha質心硬拉;僅第3格身體左偏10px整格右移10px回錨點,底y=374,'
        '修正後12格頭區錨點偏移皆<=1px),其餘11格不動。')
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
    old_s = open(path).read()
    s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), old_s)
    if s2 != old_s:
        open(path, 'w').write(s2); print('assets', os.path.basename(path))

font_p = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
font = ImageFont.truetype(font_p, 22); font_t = ImageFont.truetype(font_p, 26)
cols, rows = 4, 3
sh = Image.new('RGB', (cols * 384, 50 + rows * 424), (35, 38, 48))
d = ImageDraw.Draw(sh)
d.text((16, 10), '技能 岩盾格擋（質心調整・身體核心錨點固定・青線=胸口錨點）',
       font=font_t, fill=(255, 220, 0))
for i, fr in enumerate(block):
    x, y = (i % cols) * 384, 50 + (i // cols) * 424
    sh.paste(fr, (x, y), fr)
    cx, cy = x + 200, y + 262
    d.line((cx, y + 190, cx, y + 384), fill=(0, 230, 255), width=2)
    d.ellipse((cx - 28, cy - 28, cx + 28, cy + 28), outline=(0, 230, 255), width=3)
    d.line((x + 120, y + 374, x + 280, y + 374), fill=(0, 230, 255), width=2)
    d.text((cx + 32, cy - 14), '胸口', font=font, fill=(0, 230, 255))
    d.text((x + 100, y + 390), f'第{i + 1}格 {labels[i]}', font=font, fill=(255, 220, 0))
outp = os.path.expanduser('~/workspace/your_files/lava-guardian-block-frames-v15.jpg')
sh.save(outp, quality=90); print(outp)

html = open(os.path.expanduser('~/workspace/your_files/lava-check-05-v17.html')).read()
entry = json.dumps({"key": "skill-block", "label": "技能 岩盾格擋", "frames": 12,
                    "fw": 192, "dur": 1.68, "src": uri}, ensure_ascii=False)
html2, nsub = re.subn(r'\{"key": "skill-block",.*?\}(?=, \{"key": "death")', entry, html, flags=re.S)
assert nsub == 1, nsub
outp = os.path.expanduser('~/workspace/your_files/lava-check-05-v18.html')
open(outp, 'w').write(html2)
print(outp, os.path.getsize(outp) // 1024, 'KB')

# 展示頁驗證:15招可解碼、切格正確
entries = re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"', html2)
print('展示招數', len(entries))
for key, n, fw, b64 in entries:
    im = Image.open(io.BytesIO(base64.b64decode(b64)))
    im.load()
    assert im.width == int(n) * int(fw), (key, im.size, n, fw)
print('展示逐支解碼切格驗證通過')
