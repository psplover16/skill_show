#!/usr/bin/env python3
"""虛空守衛裂隙震地质心調整:身體核心錨點改盾面亮線(右手盾貼軀幹側面,最大穩定身體質量)。
舊版中段alpha質心被高舉/下揮的槌與披風推走,盾面亮線逐格漂移144-167px(23px)造成播放跳動。
逐格水平平移(不縮放不變形)把盾面亮線對齊站立格基準164,底y=374不變,邊距>=40。
地面特效獨立置中不動。高清展示v8:解析v7 DATA只換裂隙震地內嵌圖(禁止全檔文字替換)。"""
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
TARGET = 164  # 站立格(1/10/11/12)盾面亮線中位

def shield_line(frame):
    a = np.asarray(frame).astype(float)
    bright = (a[..., 0] + a[..., 1] + a[..., 2]) / 3 * (a[..., 3] > 30)
    col = bright[210:340, :260].sum(0)
    return int(np.argmax(col))

atlas = Image.open(io.BytesIO(base64.b64decode(
    open(os.path.join(D, 'atlas-skill-quake-4608x384.png.b64')).read()))).convert('RGBA')
frames = [atlas.crop((i*384, 0, (i+1)*384, 384)) for i in range(12)]
before = [shield_line(f) for f in frames]
out = []
for f, line in zip(frames, before):
    dx = TARGET - line
    canvas = Image.new('RGBA', (384, 384))
    canvas.alpha_composite(f, (dx, 0))
    out.append(canvas)
after = [shield_line(f) for f in out]
mg = bv.margins(out)
bottoms = [f.split()[3].getbbox()[3] for f in out]
print('shield line before', before)
print('shield line after ', after)
print('dx', [TARGET-b for b in before], 'margins', mg, 'bottoms', bottoms)
assert max(after) - min(after) <= 1, after
assert all(m >= 40 for m in mg), mg
assert all(b == 374 for b in bottoms), bottoms
bv.save_atlas(out, D, 'skill-quake')
bv.save_gif(out, D, 'skill-quake', 1.4)

mj_path = os.path.join(D, 'monster.json'); mj = json.load(open(mj_path))
note = '裂隙震地质心2026-12-19調整:身體核心錨點改盾面亮線對齊164(舊中段alpha質心被槌/披風推走,盾面漂移144-167),逐格平移不縮放,底374邊距>=40,地面特效不動。'
mj['notes'] = mj['notes'].split('裂隙震地质心2026-12-19')[0] + note
json.dump(mj, open(mj_path, 'w'), ensure_ascii=False, indent=2)

sheet = Image.new('RGB', (384*4, 384*3+40), (34, 36, 44)); dr = ImageDraw.Draw(sheet)
dr.text((8, 8), '虛空守衛 技能 裂隙震地（質心調整版・青線=盾面錨點164） 共12格 原尺寸384',
        fill=(255, 255, 255), font=FONT)
for i, f in enumerate(out):
    x, y = (i % 4)*384, 40+(i//4)*384
    bg = Image.new('RGBA', (384, 384), (44, 47, 56, 255)); bg.alpha_composite(f)
    sheet.paste(bg.convert('RGB'), (x, y))
    dr.rectangle([x, y, x+383, y+383], outline=(120, 120, 140))
    dr.line([x+TARGET, y, x+TARGET, y+383], fill=(0, 230, 230), width=2)
    dr.text((x+6, y+6), f'第{i+1}格', fill=(255, 230, 0), font=FONT2)
sheet.save(os.path.expanduser('~/workspace/your_files/void-guardian-quake-frames-v5.jpg'), quality=92)

atlas2 = Image.new('RGBA', (384*12, 384))
for i, f in enumerate(out): atlas2.alpha_composite(f, (i*384, 0))
buf = io.BytesIO(); atlas2.save(buf, 'WEBP', quality=90)
src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
yf = os.path.expanduser('~/workspace/your_files')
for p in (1, 2, 3):
    html = open(f'{yf}/void-check-07-v7-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    hit = 0
    for a in monster['actions']:
        if a['label'] == '技能 裂隙震地':
            a['src'] = src; hit += 1
    if p == 2: assert hit == 1, hit
    rendered = split.render(monster, f"虛空展示・虛空守衛（第{p}/3頁）")
    path = f'{yf}/void-check-07-v8-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()))
print('done')
