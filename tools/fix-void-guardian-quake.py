#!/usr/bin/env python3
"""虛空守衛裂隙震地整支重製: 怪物右手(畫面左)持錘全程不跨盾,左手(畫面右)持盾。
新生成圖角色較小,以站立格高對齊idle中位高正規化(大小一致),身體核心錨點x=192,底y=374,邊距>=40。"""
import importlib.util, json, os, shutil, statistics
from PIL import Image, ImageDraw, ImageFont
FONT=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",22)
FONT2=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",20)

ROOT = os.path.join(os.path.dirname(__file__), '..')
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
bv = load('bv', os.path.join(ROOT, 'tools/build-void.py'))
split = load('split', os.path.join(ROOT, 'tools/split-void-hd-showcase.py'))

D = os.path.join(ROOT, 'families/void/void-guardian')
NEW = os.path.join(D, 'src/media-generation-2d-game-sprite-sheet-exactly-1-0-07b94b45-96b4-42f1-9e9c-3df51882a903.webp')
shutil.copy(NEW, os.path.join(D, 'src/skill-quake.webp'))

frames = bv.extract_frames(NEW, 12)
assert all(frames), 'missing frame'
idle = bv.extract_frames(os.path.join(D, 'src/idle.webp'), 8)
idle_h = statistics.median([f.height for f in idle])
stand_h = statistics.median([frames[i].height for i in (0, 10, 11)])
scale = 0.515 * idle_h / stand_h  # 整隻原scale 0.515,新圖角色較小故正規化到idle體型
out = [bv.place(f, scale, 'ground') for f in frames]
mg = bv.margins(out)
assert all(m >= 40 for m in mg), mg
png = bv.save_atlas(out, D, 'skill-quake')
bv.save_gif(out, D, 'skill-quake', 1.4)
print('scale', round(scale, 3), 'margins', mg)
print('heights', [f.split()[3].getbbox()[3]-f.split()[3].getbbox()[1] for f in out])

# monster.json notes
mj_path = os.path.join(D, 'monster.json')
mj = json.load(open(mj_path))
note = '裂隙震地2026-12-19整支重製:怪物右手(畫面左)持錘全程不跨盾不換手,左手(畫面右)持盾,接觸格7錘砸畫面左側地面。'
if '裂隙震地2026-12-19' not in mj['notes']:
    mj['notes'] += note
json.dump(mj, open(mj_path, 'w'), ensure_ascii=False, indent=2)

# 逐格圖 v2 全中文原尺寸
sheet = Image.new('RGB', (384*4, 384*3+40), (34, 36, 44))
dr = ImageDraw.Draw(sheet)
dr.text((8, 8), '虛空守衛 技能 裂隙震地（重製版） 共12格 原尺寸384', fill=(255, 255, 255), font=FONT)
for i, f in enumerate(out):
    x, y = (i % 4)*384, 40+(i//4)*384
    bg = Image.new('RGBA', (384, 384), (44, 47, 56, 255)); bg.alpha_composite(f)
    sheet.paste(bg.convert('RGB'), (x, y))
    dr.rectangle([x, y, x+383, y+383], outline=(120, 120, 140))
    dr.text((x+6, y+6), f'第{i+1}格', fill=(255, 230, 0), font=FONT2)
sheet.save(os.path.expanduser('~/workspace/your_files/void-guardian-quake-frames-v2.jpg'), quality=92)
print('framesheet done')
