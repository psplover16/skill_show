#!/usr/bin/env python3
"""虛空守衛裂隙震地照 Lin 定版 prompt 重製:
怪物朝畫面右邊,左右以怪物自身立場:左手持槌在身體前側(畫面右)高舉砸正前方地面,
右手持盾在身體側面(畫面左)防禦,每格強調兩手位置不交換、盾槌不消失。
站立格高對齊 idle 中位高正規化,身體核心錨點 x=192,底 y=374,邊距>=40。
高清展示 v6:解析 v5 DATA 只換裂隙震地內嵌圖(禁止全檔文字替換損壞 base64)。"""
import base64, importlib.util, io, json, os, shutil, statistics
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
NEW = os.path.join(D, 'src/media-generation-2d-game-sprite-sheet-exactly-1-0-c98b9267-aaeb-4ca4-ad64-749270d6721a.webp')
shutil.copy(NEW, os.path.join(D, 'src/skill-quake.webp'))
import numpy as np
def extract12(path):
    img=bv.chroma(path); arr=np.asarray(img); a=arr[...,3]>30; frames=[]
    for (y0,y1),bounds in [((0,800),[0,271,504,745,1009,1277,1600]),((800,1600),[0,350,630,895,1115,1335,1600])]:
        for i in range(6):
            sub=a[y0:y1,bounds[i]:bounds[i+1]]; ys,xs=np.where(sub)
            from scipy import ndimage as _nd
            lab,cnt=_nd.label(sub); keep=np.zeros_like(sub)
            for j in range(1,cnt+1):
                if (lab==j).sum()>=2500: keep|=lab==j
            ys,xs=np.where(keep)
            crop=arr[y0+ys.min():y0+ys.max()+1,bounds[i]+xs.min():bounds[i]+xs.max()+1].copy()
            crop[~keep[ys.min():ys.max()+1,xs.min():xs.max()+1],3]=0
            frames.append(Image.fromarray(crop,'RGBA'))
    return frames
frames = extract12(NEW)
assert all(frames), 'missing frame'
idle = bv.extract_frames(os.path.join(D, 'src/idle.webp'), 8)
idle_h = statistics.median([f.height for f in idle])
stand_h = statistics.median([frames[i].height for i in (0, 10, 11)])
scale = 0.515 * idle_h / stand_h
out = [bv.place(f, scale, 'ground') for f in frames]
mg = bv.margins(out)
assert all(m >= 40 for m in mg), mg
bv.save_atlas(out, D, 'skill-quake')
bv.save_gif(out, D, 'skill-quake', 1.4)
print('scale', round(scale, 3), 'margins', mg)
print('heights', [f.split()[3].getbbox()[3] - f.split()[3].getbbox()[1] for f in out])
mj_path = os.path.join(D, 'monster.json'); mj = json.load(open(mj_path))
note = ('裂隙震地2026-12-19照Lin定版prompt重製:怪物朝畫面右邊,左右以怪物自身立場,'
        '左手持槌身體前側高舉砸正前方地面(接觸格7),右手持盾身體側面防禦,每格兩手不交換盾槌不消失。全身蓄力版:深蹲後仰蓄力第4格、全身前折深弓步砸地第7格。')
mj['notes'] = mj['notes'].split('裂隙震地2026-12-19')[0] + note
json.dump(mj, open(mj_path, 'w'), ensure_ascii=False, indent=2)
sheet = Image.new('RGB', (384*4, 384*3+40), (34, 36, 44)); dr = ImageDraw.Draw(sheet)
dr.text((8, 8), '虛空守衛 技能 裂隙震地（全身蓄力版） 共12格 原尺寸384', fill=(255, 255, 255), font=FONT)
for i, f in enumerate(out):
    x, y = (i % 4)*384, 40+(i//4)*384
    bg = Image.new('RGBA', (384, 384), (44, 47, 56, 255)); bg.alpha_composite(f)
    sheet.paste(bg.convert('RGB'), (x, y))
    dr.rectangle([x, y, x+383, y+383], outline=(120, 120, 140))
    dr.text((x+6, y+6), f'第{i+1}格', fill=(255, 230, 0), font=FONT2)
sheet.save(os.path.expanduser('~/workspace/your_files/void-guardian-quake-frames-v4.jpg'), quality=92)
# 高清展示 v6:只換裂隙震地 src
atlas = Image.new('RGBA', (384*12, 384))
for i, f in enumerate(out): atlas.alpha_composite(f, (i*384, 0))
buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=90)
src = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
yf = os.path.expanduser('~/workspace/your_files')
for p in (1, 2, 3):
    html = open(f'{yf}/void-check-07-v6-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    for a in monster['actions']:
        if a['label'] == '技能 裂隙震地': a['src'] = src
    title = f"虛空展示・虛空守衛（第{p}/3頁）"
    rendered = split.render(monster, title)
    path = f'{yf}/void-check-07-v7-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()))
print('done')
