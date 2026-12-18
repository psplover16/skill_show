#!/usr/bin/env python3
"""魔神熔岩眷屬召喚第4格右手位置修正。
問題:第4格怪物右手(畫面左上施法手)垂下左下、熔核脫手浮在左上,
與第3格(手舉起托大熔核)、第5格(手舉起托小熔核)不連續。
修法:參考第3/5格右手位置,以第5格左側施法臂+熔核+肩部區域
(多邊形羽化)接回第4格,保留第4格身體右半、錘與地面火焰。
一次性變換,重跑前需還原圖集。"""
import base64, glob, io, json, os, re
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-overlord')
mon = json.load(open(os.path.join(BASE, 'monster.json')))
act = mon['actions']['skill-summon']
atlas = Image.open(io.BytesIO(base64.b64decode(
    open(os.path.join(BASE, act['atlas'] + '.b64')).read()))).convert('RGBA')
assert atlas.size == (4608, 384)
fs = [atlas.crop((i * 384, 0, (i + 1) * 384, 384)) for i in range(12)]
f4, f5 = fs[3], fs[4]
mask = Image.new('L', (384, 384), 0)
ImageDraw.Draw(mask).polygon([(0, 120), (185, 120), (185, 300), (120, 340), (0, 340)], fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(2))
new4 = f4.copy()
new4.paste(f5, (0, 0), mask)
fs[3] = new4
out = Image.new('RGBA', (4608, 384), (0, 0, 0, 0))
for i, f in enumerate(fs):
    out.alpha_composite(f, (i * 384, 0))
q = out.quantize(colors=256, method=Image.FASTOCTREE)
buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
open(os.path.join(BASE, act['atlas'] + '.b64'), 'w').write(base64.b64encode(buf.getvalue()).decode())

# 驗證:邊距與底
bb = new4.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()
print('第4格 bbox', bb)
assert bb[0] >= 40 and 384 - bb[2] >= 40 and bb[1] >= 40, bb

if '召喚第4格右手' not in mon.get('notes', ''):
    mon['notes'] += ' 2026-12-19 召喚第4格右手(畫面左上施法手)參考第3/5格位置修正:以第5格施法臂+熔核接回,手舉起托熔核不脫手,保留第4格地面火焰。'
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

prev = os.path.join(BASE, 'preview'); os.makedirs(prev, exist_ok=True)
dur = int(act['durationSec'] * 1000 / 12)
fs[0].save(os.path.join(prev, 'skill-summon.gif'), save_all=True,
           append_images=fs[1:], duration=dur, loop=0, disposal=2)

# 逐格圖(原尺寸,全中文,新檔名)
font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 28)
title_f = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 34)
sheet = Image.new('RGB', (384 * 4, 60 + 440 * 3), (30, 35, 50))
d = ImageDraw.Draw(sheet)
d.text((16, 10), '熔岩魔神 技能 熔岩眷屬召喚（第4格右手修正）', font=title_f, fill=(255, 220, 60))
for i, f in enumerate(fs):
    x, y = (i % 4) * 384, 60 + (i // 4) * 440
    sheet.paste(f, (x, y), f)
    label = f'第{i + 1}格'
    d.text((x + 160, y + 392), label, font=font, fill=(255, 220, 60))
sheet_path = os.path.expanduser('~/workspace/your_files/lava-overlord-summon-frames-v2.jpg')
sheet.save(sheet_path, quality=90)
print(sheet_path, os.path.getsize(sheet_path) // 1024, 'KB')

# assets + 展示頁 v4
half = out.resize((2304, 192), Image.LANCZOS)
buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
pat = re.compile(r'("lava-lava-overlord-skill-summon": ")[^"]+(")')
for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
    s = open(path).read(); s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), s)
    if s2 != s:
        open(path, 'w').write(s2); print('assets', os.path.basename(path))
html = open(os.path.expanduser('~/workspace/your_files/lava-check-11-v3.html')).read()
entry = json.dumps({"key": "skill-summon", "label": act['name'], "frames": 12,
                    "fw": 192, "dur": act['durationSec'], "src": uri}, ensure_ascii=False)
html, n = re.subn(r'\{"key": "skill-summon",.*?\}(?=, \{|\])', entry, html, flags=re.S)
assert n == 1, n
outp = os.path.expanduser('~/workspace/your_files/lava-check-11-v4.html')
open(outp, 'w').write(html); print(outp, os.path.getsize(outp) // 1024, 'KB')
entries = re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"', html)
print('展示招數', len(entries))
for key, n2, fw, b64 in entries:
    im = Image.open(io.BytesIO(base64.b64decode(b64))); im.load()
    assert im.width == int(n2) * int(fw) and im.height == 192, (key, im.size)
print('展示逐支解碼切格驗證通過')
