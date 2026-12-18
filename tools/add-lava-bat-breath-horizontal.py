#!/usr/bin/env python3
"""熔岩蝙蝠新增水平噴射動作版 (2026-12-19 Lin): 原熔火吐息保留,
另加 skill-breath-horizontal, 兩隻翅膀, 火焰水平往右, 標準同原吐息。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-bat')
SHEET = os.path.join(BASE, 'src-fix/media-generation-2d-12-6-2-ff00ff-1-2-3-4-5-8-0-8ecf92ca-055e-48f2-b95f-daaa3a65559d.webp')
mon = json.load(open(os.path.join(BASE, 'monster.json')))

def load_atlas(fn):
    return Image.open(io.BytesIO(base64.b64decode(open(os.path.join(BASE, fn + '.b64')).read()))).convert('RGBA')

def bbox(fr):
    al = np.array(fr)[:, :, 3]; ys, xs = np.where(al > 16)
    return int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())

def key_magenta(cell):
    arr = np.array(cell.convert('RGB')).astype(np.int32)
    dist = np.sqrt(((arr - np.array([255, 0, 255])) ** 2).sum(axis=2))
    alpha = np.clip((dist - 55) / 70, 0, 1)
    out = arr.astype(np.float32)
    spill = np.minimum(out[:, :, 0], out[:, :, 2]) - out[:, :, 1]
    m = spill > 25
    out[m, 0] -= spill[m] * 0.55; out[m, 2] -= spill[m] * 0.55
    rgba = np.dstack([np.clip(out, 0, 255), alpha * 255]).astype(np.uint8)
    lab, n = ndimage.label(alpha > 0.25)
    if n:
        sizes = ndimage.sum(alpha > 0.25, lab, range(1, n + 1))
        keep = np.zeros(n + 1, bool); keep[1:] = sizes >= max(250, sizes.max() * 0.012)
        rgba[~keep[lab], 3] = 0
    return Image.fromarray(rgba, 'RGBA')

def extract_frames(sheet, cols, rows):
    """連通元件歸最近格中心, 避免火焰跨格被切。"""
    full = key_magenta(sheet)
    al = np.array(full)[:, :, 3]
    lab, n = ndimage.label(al > 64)
    cw, ch = sheet.width // cols, sheet.height // rows
    frames = [Image.new('RGBA', (cw+600, ch+200), (0,0,0,0)) for _ in range(cols*rows)]
    objs = ndimage.find_objects(lab)
    for idx, sl in enumerate(objs, 1):
        if sl is None: continue
        size = int((lab[sl] == idx).sum())
        if size < 250: continue
        cy = (sl[0].start + sl[0].stop) / 2; cx = (sl[1].start + sl[1].stop) / 2
        cell_i = min(rows-1, int(cy // ch)) * cols + min(cols-1, int(cx // cw))
        comp = np.array(full.crop((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))).copy()
        comp[lab[sl] != idx, 3] = 0
        frames[cell_i].alpha_composite(Image.fromarray(comp, 'RGBA'),
            (sl[1].start - (cell_i % cols) * cw + 300, sl[0].start - (cell_i // cols) * ch + 100))
    return frames

ref = load_atlas(mon['actions']['skill-breath']['atlas'])
sheet = Image.open(SHEET).convert('RGB'); cols, rows, n = 6, 2, 12
cw, ch = sheet.width // cols, sheet.height // rows
out = Image.new('RGBA', (384 * n, 384), (0, 0, 0, 0))
_frames = extract_frames(sheet, cols, rows)
for i in range(n):
    fr = _frames[i]; x0, x1, y0, y1 = bbox(fr)
    content = fr.crop((x0, y0, x1 + 1, y1 + 1))
    ox0, ox1, oy0, oy1 = bbox(ref.crop((i * 384, 0, (i + 1) * 384, 384)))
    if i == 0:
        uniform = (oy1 - oy0 + 1) / content.height
    scale = min(uniform, 304 / content.width, 333 / content.height)
    nw = max(1, round(content.width * scale)); nh = max(1, round(content.height * scale))
    resized = content.resize((nw, nh), Image.LANCZOS)
    al = np.array(resized)[:, :, 3].astype(np.float64)
    col = al.sum(axis=0); cum = np.cumsum(col) / col.sum()
    cx = (np.searchsorted(cum, 0.05) + np.searchsorted(cum, 0.95)) / 2
    rx0, rx1, ry0, ry1 = bbox(resized)
    nx = round(192 - cx); nx = max(40 - rx0, min(nx, 384 - 40 - (rx1 + 1)))
    ny = 370 - ry1
    if ny + ry0 < 40: ny = 40 - ry0
    out.alpha_composite(resized, (i * 384 + nx, ny))
    print('水平噴射', i + 1, '尺寸', nw, nh, '邊距', nx + rx0, 383 - (nx + rx1), ny + ry0, '底', ny + ry1)
    assert min(nx + rx0, 383 - (nx + rx1), ny + ry0) >= 40

atlas_fn = 'atlas-skill-breath-horizontal-4608x384.png'
q = out.quantize(colors=256, method=Image.FASTOCTREE)
buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
open(os.path.join(BASE, atlas_fn + '.b64'), 'w').write(base64.b64encode(buf.getvalue()).decode())

# monster.json 新增動作 (插在原吐息後)
new_act = {
    'name': '技能 熔火吐息（水平噴射動作版）', 'atlas': atlas_fn, 'frames': 12,
    'durationSec': 1.68, 'loop': False,
    'phases': ['技能 熔火吐息（水平噴射動作版）'] * 12,
    'releaseFrame': 5, 'releaseTimeSec': 0.56,
}
acts = {}
for k, v in mon['actions'].items():
    acts[k] = v
    if k == 'skill-breath': acts['skill-breath-horizontal'] = new_act
mon['actions'] = acts
if '新增水平噴射動作版' not in mon.get('notes',''):
    mon['notes'] = mon.get('notes', '') + ' 2026-12-19 新增水平噴射動作版:原熔火吐息保留,水平版火焰水平往右,兩隻翅膀。'
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

# assets 新增鍵
half = out.resize((out.width // 2, 192), Image.LANCZOS)
buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
    s = open(path).read()
    if 'lava-lava-bat-skill-breath-horizontal' in s:
        s = re.sub(r'("lava-lava-bat-skill-breath-horizontal": ")[^"]+(")', lambda m: m.group(1) + uri + m.group(2), s)
        open(path, 'w').write(s); print('assets 更新', os.path.basename(path)); continue
    if '"lava-lava-bat-skill-breath-projectile":' in s:
        s = s.replace('"lava-lava-bat-skill-breath-projectile":',
                      '"lava-lava-bat-skill-breath-horizontal": "' + uri + '", "lava-lava-bat-skill-breath-projectile":', 1)
        open(path, 'w').write(s); print('assets 新增', os.path.basename(path))

# 逐格圖全中文 (五支動作含水平噴射)
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc', 28)
    small = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc', 22)
except Exception:
    font = small = ImageFont.load_default()
labels = ['第一格','第二格','第三格','第四格','第五格','第六格','第七格','第八格','第九格','第十格','第十一格','第十二格']
titles = {'idle':'靜態 懸停拍翼','move-a':'移動A 拍翼飛行','move-c':'移動C 波浪俯衝',
          'skill-breath':'技能 熔火吐息（動作版）','skill-breath-horizontal':'技能 熔火吐息（水平噴射動作版）'}
sheet_im = Image.new('RGB', (384 * 4, 384 * 13), (35, 38, 48)); d = ImageDraw.Draw(sheet_im)
ybase = 0
for key in titles:
    im = load_atlas(mon['actions'][key]['atlas']); nn = mon['actions'][key]['frames']; rr = (nn + 3) // 4
    d.text((16, ybase + 10), '熔岩蝙蝠 ' + titles[key] + '（兩隻翅膀）', fill=(255, 220, 60), font=font)
    for i in range(nn):
        fr = im.crop((i * 384, 0, (i + 1) * 384, 384))
        x, y = (i % 4) * 384, ybase + 50 + (i // 4) * 384
        sheet_im.paste(fr, (x, y), fr)
        d.text((x + 150, y + 348), labels[i], fill=(255, 220, 60), font=small)
    ybase += 50 + rr * 384
sheet_im = sheet_im.crop((0, 0, sheet_im.width, ybase))
out_jpg = os.path.expanduser('~/workspace/your_files/lava-bat-wings-frames.jpg')
sheet_im.save(out_jpg, quality=90); print(out_jpg, os.path.getsize(out_jpg) // 1024, 'KB')

# 單頁展示 v5
actions = []
for k, act in mon['actions'].items():
    img_atlas = load_atlas(act['atlas']); img = img_atlas.resize((img_atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, 'WEBP', quality=85)
    actions.append(dict(key=k, label=act['name'], frames=act['frames'],
                        fw=img.width // act['frames'], dur=act['durationSec'],
                        src='data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()))
for act in actions:
    im = Image.open(io.BytesIO(base64.b64decode(act['src'].split(',', 1)[1]))); im.load()
    assert im.width == act['fw'] * act['frames'] and im.height == 192, act['key']
print(f"展示驗證: {len(actions)} 招全部可解碼切格正確")
tmpl = open(os.path.expanduser('~/workspace/your_files/lava-check-04-v4.html')).read()
data_js = [dict(name=mon['name'], tier='弱小', points=mon['points'], actions=actions)]
html = re.sub(r'const DATA=.*?;const app', 'const DATA=' + json.dumps(data_js, ensure_ascii=False) + ';const app', tmpl, flags=re.S)
out_html = os.path.expanduser('~/workspace/your_files/lava-check-04-v5.html')
open(out_html, 'w').write(html); print(out_html, os.path.getsize(out_html) // 1024, 'KB')
