#!/usr/bin/env python3
"""虛空守衛裂隙震地质心改怪物右腳:左右以怪物自身立場,怪物朝畫面右邊,
右腳=後腳(畫面左、盾側),以右腳腳尖(底部帶第一連通段右緣)為錨點,
逐格水平平移對齊站立格(1/10/11/12)中位183,不縮放不變形,底y=374,邊距>=40。
地面特效獨立置中不動。高清展示v9:解析v8 DATA只換裂隙震地內嵌圖(禁止全檔文字替換)。"""
import base64, importlib.util, io, json, os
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
D = os.path.join(ROOT, 'families/void/void-guardian')
TARGET = 183  # 站立格(1/10/11/12)右腳腳尖中位

def right_foot_toe(frame):
    """怪物右腳(後腳)腳尖:底部帶y350-374第一連通段(盾+右腳)右緣=右腳腳尖。"""
    a = np.asarray(frame)[..., 3] > 30
    band = a[350:375].any(0)
    runs, s = [], None
    for x, v in enumerate(band):
        if v and s is None: s = x
        if not v and s is not None: runs.append((s, x - 1)); s = None
    if s is not None: runs.append((s, 383))
    runs = [r for r in runs if r[1] - r[0] >= 3]
    return runs[0][1]

atlas = Image.open(io.BytesIO(base64.b64decode(
    open(os.path.join(D, 'atlas-skill-quake-4608x384.png.b64')).read()))).convert('RGBA')
frames = [atlas.crop((i*384, 0, (i+1)*384, 384)) for i in range(12)]
before = [right_foot_toe(f) for f in frames]
out = []
for f, toe in zip(frames, before):
    canvas = Image.new('RGBA', (384, 384))
    canvas.alpha_composite(f, (TARGET - toe, 0))
    out.append(canvas)
after = [right_foot_toe(f) for f in out]
mg = bv.margins(out)
bottoms = [f.split()[3].getbbox()[3] for f in out]
print('right foot toe before', before)
print('right foot toe after ', after)
print('dx', [TARGET-b for b in before], 'margins', mg, 'bottoms', bottoms)
assert max(after) - min(after) <= 1, after
assert all(m >= 40 for m in mg), mg
assert all(b == 374 for b in bottoms), bottoms
bv.save_atlas(out, D, 'skill-quake')
bv.save_gif(out, D, 'skill-quake', 1.4)

mj_path = os.path.join(D, 'monster.json'); mj = json.load(open(mj_path))
note = '裂隙震地质心2026-12-19改怪物右腳(後腳、盾側)腳尖錨點對齊183,逐格平移不縮放,底374邊距>=40,地面特效不動。'
mj['notes'] = mj['notes'].split('裂隙震地质心2026-12-19')[0] + note
json.dump(mj, open(mj_path, 'w'), ensure_ascii=False, indent=2)

sheet = Image.new('RGB', (384*4, 384*3+40), (34, 36, 44)); dr = ImageDraw.Draw(sheet)
dr.text((8, 8), '虛空守衛 技能 裂隙震地（右腳質心版・青線=怪物右腳腳尖183） 共12格 原尺寸384',
        fill=(255, 255, 255), font=FONT)
for i, f in enumerate(out):
    x, y = (i % 4)*384, 40+(i//4)*384
    bg = Image.new('RGBA', (384, 384), (44, 47, 56, 255)); bg.alpha_composite(f)
    sheet.paste(bg.convert('RGB'), (x, y))
    dr.rectangle([x, y, x+383, y+383], outline=(120, 120, 140))
    dr.line([x+TARGET, y, x+TARGET, y+383], fill=(0, 230, 230), width=2)
    dr.text((x+6, y+6), f'第{i+1}格', fill=(255, 230, 0), font=FONT2)
sheet.save(os.path.expanduser('~/workspace/your_files/void-guardian-quake-frames-v6.jpg'), quality=92)

atlas2 = Image.new('RGBA', (384*12, 384))
for i, f in enumerate(out): atlas2.alpha_composite(f, (i*384, 0))
buf = io.BytesIO(); atlas2.save(buf, 'WEBP', quality=90)
src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
yf = os.path.expanduser('~/workspace/your_files')
for p in (1, 2, 3):
    html = open(f'{yf}/void-check-07-v8-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    hit = 0
    for a in monster['actions']:
        if a['label'] == '技能 裂隙震地':
            a['src'] = src; hit += 1
    if p == 2: assert hit == 1, hit
    rendered = split.render(monster, f"虛空展示・虛空守衛（第{p}/3頁）")
    path = f'{yf}/void-check-07-v9-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()))
print('done')
