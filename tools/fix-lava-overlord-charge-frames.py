#!/usr/bin/env python3
"""魔神熔岩衝鋒移除第5/6/7/9格,剩8格(原1,2,3,4,8,10,11,12)。
衝鋒無獨立特效/組合圖集,同步圖集改名、monster.json、assets、GIF、展示頁。
接觸格原第8格變新第5格。一次性變換,重跑前需還原圖集。"""
import base64, glob, io, json, os, re
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-overlord')
mon = json.load(open(os.path.join(BASE, 'monster.json')))
act = mon['actions']['skill-charge']
assert act['frames'] == 12, act
atlas = Image.open(io.BytesIO(base64.b64decode(
    open(os.path.join(BASE, act['atlas'] + '.b64')).read()))).convert('RGBA')
assert atlas.size == (4608, 384)
keep = [0, 1, 2, 3, 7, 9, 10, 11]  # 原第1,2,3,4,8,10,11,12格
fs = [atlas.crop((i * 384, 0, (i + 1) * 384, 384)) for i in keep]
out = Image.new('RGBA', (3072, 384), (0, 0, 0, 0))
for i, f in enumerate(fs):
    out.alpha_composite(f, (i * 384, 0))
q = out.quantize(colors=256, method=Image.FASTOCTREE)
buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
new_atlas = 'atlas-skill-charge-3072x384.png'
open(os.path.join(BASE, new_atlas + '.b64'), 'w').write(base64.b64encode(buf.getvalue()).decode())
os.remove(os.path.join(BASE, act['atlas'] + '.b64'))
act.update(atlas=new_atlas, frames=8, durationSec=1.12,
           phases=[act['name']] * 8, contactFrame=5, contactTimeSec=0.56)
if '衝鋒移除第5/6/7/9格' not in mon.get('notes', ''):
    mon['notes'] += ' 2026-12-19 熔岩衝鋒移除第5/6/7/9格剩8格(原1,2,3,4,8,10,11,12),接觸格原8變新5,秒數1.12。'
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

prev = os.path.join(BASE, 'preview'); os.makedirs(prev, exist_ok=True)
fs[0].save(os.path.join(prev, 'skill-charge.gif'), save_all=True,
           append_images=fs[1:], duration=140, loop=0, disposal=2)

font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 28)
title_f = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 34)
sheet = Image.new('RGB', (384 * 4, 60 + 440 * 2), (30, 35, 50))
d = ImageDraw.Draw(sheet)
d.text((16, 10), '熔岩魔神 技能 熔岩衝鋒（移除第5/6/7/9格，剩8格）', font=title_f, fill=(255, 220, 60))
for i, f in enumerate(fs):
    x, y = (i % 4) * 384, 60 + (i // 4) * 440
    sheet.paste(f, (x, y), f)
    d.text((x + 110, y + 392), f'第{i + 1}格（原第{keep[i] + 1}格）', font=font, fill=(255, 220, 60))
sheet_path = os.path.expanduser('~/workspace/your_files/lava-overlord-charge-frames-v2.jpg')
sheet.save(sheet_path, quality=90)
print(sheet_path, os.path.getsize(sheet_path) // 1024, 'KB')

half = out.resize((1536, 192), Image.LANCZOS)
buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
pat = re.compile(r'("lava-lava-overlord-skill-charge": ")[^"]+(")')
for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
    s = open(path).read(); s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), s)
    if s2 != s:
        open(path, 'w').write(s2); print('assets', os.path.basename(path))
html = open(os.path.expanduser('~/workspace/your_files/lava-check-11-v4.html')).read()
entry = json.dumps({"key": "skill-charge", "label": act['name'], "frames": 8,
                    "fw": 192, "dur": 1.12, "src": uri}, ensure_ascii=False)
html, n = re.subn(r'\{"key": "skill-charge",.*?\}(?=, \{|\])', entry, html, flags=re.S)
assert n == 1, n
outp = os.path.expanduser('~/workspace/your_files/lava-check-11-v5.html')
open(outp, 'w').write(html); print(outp, os.path.getsize(outp) // 1024, 'KB')
entries = re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"', html)
print('展示招數', len(entries))
for key, n2, fw, b64 in entries:
    im = Image.open(io.BytesIO(base64.b64decode(b64))); im.load()
    assert im.width == int(n2) * int(fw) and im.height == 192, (key, im.size)
print('展示逐支解碼切格驗證通過')
