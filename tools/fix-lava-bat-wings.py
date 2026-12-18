#!/usr/bin/env python3
"""熔岩蝙蝠三翅膀修正: 靜態/移動A/移動C/熔火吐息整支重生兩隻翅膀。
保留既有標準: 每格高度對齊原格、身體核心錨點x=192、原底部、邊距>=40。
同步組合預覽、assets, 產逐格圖與單頁展示 v5。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-bat')
SRC = os.path.join(BASE, 'src-fix')
mon = json.load(open(os.path.join(BASE, 'monster.json')))
SHEETS = {
 'idle': ('media-generation-2d-8-4-2-ff00ff-0-0c532abb-28bb-4ae0-8558-06df2b924200.webp', 4),
 'move-a': ('media-generation-2d-8-4-2-ff00ff-a-0-921ba0ce-ea85-4208-8bd4-863a22d94efe.webp', 4),
 'move-c': ('media-generation-2d-8-4-2-ff00ff-c-0-5fde08f9-c8fe-48f6-b2ad-72276b43e325.webp', 4),
 'skill-breath': ('media-generation-2d-12-6-2-ff00ff-1-2-3-4-5-8-0-fac34827-9164-426a-b983-88f72ae328c2.webp', 6),
}

def load(key):
    a = mon['actions'][key]
    return Image.open(io.BytesIO(base64.b64decode(
        open(os.path.join(BASE, a['atlas'] + '.b64')).read()))).convert('RGBA')

def save(key, im):
    a = mon['actions'][key]
    q = im.quantize(colors=256, method=Image.FASTOCTREE)
    buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
    open(os.path.join(BASE, a['atlas'] + '.b64'), 'w').write(
        base64.b64encode(buf.getvalue()).decode())

def bbox(fr):
    al = np.array(fr)[:, :, 3]; ys, xs = np.where(al > 16)
    return int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())

def key_magenta(cell):
    arr = np.array(cell.convert('RGB')).astype(np.int32)
    dist = np.sqrt(((arr - np.array([255, 0, 255])) ** 2).sum(axis=2))
    alpha = np.clip((dist - 55) / 70, 0, 1)
    # 去洋紅溢色
    out = arr.astype(np.float32)
    spill = np.minimum(out[:, :, 0], out[:, :, 2]) - out[:, :, 1]
    m = spill > 25
    out[m, 0] -= spill[m] * 0.55; out[m, 2] -= spill[m] * 0.55
    rgba = np.dstack([np.clip(out, 0, 255), alpha * 255]).astype(np.uint8)
    # 只留大連通元件 (主體+火焰), 丟小噪點
    lab, n = ndimage.label(alpha > 0.25)
    if n:
        sizes = ndimage.sum(alpha > 0.25, lab, range(1, n + 1))
        keep = np.zeros(n + 1, bool)
        keep[1:] = sizes >= max(250, sizes.max() * 0.012)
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

new_atlases = {}
for key, (fn, cols) in SHEETS.items():
    act = mon['actions'][key]; n = act['frames']; rows = n // cols
    sheet = Image.open(os.path.join(SRC, fn)).convert('RGB')
    cw, ch = sheet.width // cols, sheet.height // rows
    old = load(key)
    out = Image.new('RGBA', (384 * n, 384), (0, 0, 0, 0))
    _oh=[]; _nh=[]; _frames = extract_frames(sheet, cols, rows)
    for _i in range(n):
        _f = _frames[_i]; _x0,_x1,_y0,_y1 = bbox(_f); _nh.append(_y1-_y0+1)
        _ox0,_ox1,_oy0,_oy1 = bbox(old.crop((_i*384,0,(_i+1)*384,384))); _oh.append(_oy1-_oy0+1)
    uniform = float(np.median(_oh) / np.median(_nh))
    print(key, '統一倍率', round(uniform,3))
    for i in range(n):
        fr = _frames[i]
        x0, x1, y0, y1 = bbox(fr)
        content = fr.crop((x0, y0, x1 + 1, y1 + 1))
        ox0, ox1, oy0, oy1 = bbox(old.crop((i * 384, 0, (i + 1) * 384, 384)))
        target_h = oy1 - oy0 + 1
        scale = min(uniform, 304 / content.width, 333 / content.height)
        nw = max(1, round(content.width * scale)); nh = max(1, round(content.height * scale))
        resized = content.resize((nw, nh), Image.LANCZOS)
        # 身體核心錨點: alpha質量5-95%區間中心對齊x=192
        al = np.array(resized)[:, :, 3].astype(np.float64)
        col = al.sum(axis=0); cum = np.cumsum(col) / col.sum()
        cx = (np.searchsorted(cum, 0.05) + np.searchsorted(cum, 0.95)) / 2
        rx0, rx1, ry0, ry1 = bbox(resized)
        nx = round(192 - cx); nx = max(40 - rx0, min(nx, 384 - 40 - (rx1 + 1)))
        ny = oy1 - ry1
        if ny + ry0 < 40: ny = 40 - ry0
        out.alpha_composite(resized, (i * 384 + nx, ny))
        print(key, i + 1, '尺寸', nw, nh, '邊距', nx + rx0, 383 - (nx + rx1), ny + ry0, '底', ny + ry1)
    save(key, out); new_atlases[key] = out

# 組合預覽: 新動作版 + 原投射物右側飛行區
old_comb = load('skill-breath-combined')
comb = Image.new('RGBA', old_comb.size, (0, 0, 0, 0))
for i in range(12):
    comb.alpha_composite(new_atlases['skill-breath'].crop((i * 384, 0, (i + 1) * 384, 384)), (i * 768, 0))
    right = old_comb.crop((i * 768 + 384, 0, (i + 1) * 768, 384))
    comb.alpha_composite(right, (i * 768 + 384, 0))
save('skill-breath-combined', comb); new_atlases['skill-breath-combined'] = comb

# 驗證邊距
for key, im in new_atlases.items():
    n = mon['actions'][key]['frames']; fw = im.width // n
    for i in range(n):
        x0, x1, y0, y1 = bbox(im.crop((i * fw, 0, (i + 1) * fw, 384)))
        assert min(x0, fw - 1 - x1, y0) >= 40, (key, i + 1, x0, x1, y0)
print('驗證通過: 四支動作邊距>=40')

# assets 同步
for key, im in new_atlases.items():
    half = im.resize((im.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
    uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    pat = re.compile(r'("lava-lava-bat-' + key + r'": ")[^"]+(")')
    for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
        s = open(path).read(); s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), s)
        if s2 != s: open(path, 'w').write(s2); print('assets', key, os.path.basename(path))

mon['notes'] = mon.get('notes', '') + ' 2026-12-19 三翅膀修正:靜態/移動A/移動C/熔火吐息整支重生每格兩隻翅膀,高度質心邊距標準保留。'
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

# 逐格圖全中文 (四支動作)
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc', 28)
    small = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc', 22)
except Exception:
    font = small = ImageFont.load_default()
labels = ['第一格','第二格','第三格','第四格','第五格','第六格','第七格','第八格','第九格','第十格','第十一格','第十二格']
titles = {'idle':'靜態 懸停拍翼','move-a':'移動A 拍翼飛行','move-c':'移動C 波浪俯衝','skill-breath':'技能 熔火吐息（動作版）'}
sheet = Image.new('RGB', (384 * 4, (384 + 90) * 4), (35, 38, 48)); d = ImageDraw.Draw(sheet)
ybase = 0
for key in ['idle', 'move-a', 'move-c', 'skill-breath']:
    im = load(key); n = mon['actions'][key]['frames']; rows = (n + 3) // 4
    d.text((16, ybase + 10), '熔岩蝙蝠 ' + titles[key] + '（兩隻翅膀）', fill=(255, 220, 60), font=font)
    for i in range(n):
        fr = im.crop((i * 384, 0, (i + 1) * 384, 384))
        x, y = (i % 4) * 384, ybase + 50 + (i // 4) * 384
        sheet.paste(fr, (x, y), fr)
        d.text((x + 150, y + 348), labels[i], fill=(255, 220, 60), font=small)
    ybase += 50 + rows * 384
sheet = sheet.crop((0, 0, sheet.width, ybase))
out_jpg = os.path.expanduser('~/workspace/your_files/lava-bat-wings-frames.jpg')
sheet.save(out_jpg, quality=90); print(out_jpg, os.path.getsize(out_jpg) // 1024, 'KB')

# 單頁展示 v5 (沿用 v4 模板邏輯)
actions = []
for k, act in mon['actions'].items():
    img_atlas = load(k); img = img_atlas.resize((img_atlas.width // 2, 192), Image.LANCZOS)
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
