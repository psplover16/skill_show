#!/usr/bin/env python3
"""熔岩蝙蝠身體忽大忽小修正。
根源: 三翅膀重生時 scale=min(統一倍率, 304/寬, 333/高) 逐格套用,
翅膀張開的寬格被單獨縮小, 身體跟著變小。
修正: 四支重生動作改全動作單一倍率 (取全部格上限的最小值),
每格同倍率 => 身體大小逐格一致; 錨點x=192、原底部、邊距>=40保留。
另: 移動B滑翔整體偏小放大至寬度上限; 移動(暫定A)同步新移動A;
組合預覽同步。產單頁展示 v6。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image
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
    out = arr.astype(np.float32)
    spill = np.minimum(out[:, :, 0], out[:, :, 2]) - out[:, :, 1]
    m = spill > 25
    out[m, 0] -= spill[m] * 0.55; out[m, 2] -= spill[m] * 0.55
    rgba = np.dstack([np.clip(out, 0, 255), alpha * 255]).astype(np.uint8)
    lab, n = ndimage.label(alpha > 0.25)
    if n:
        sizes = ndimage.sum(alpha > 0.25, lab, range(1, n + 1))
        keep = np.zeros(n + 1, bool)
        keep[1:] = sizes >= max(250, sizes.max() * 0.012)
        rgba[~keep[lab], 3] = 0
    return Image.fromarray(rgba, 'RGBA')

def extract_frames(sheet, cols, rows):
    full = key_magenta(sheet)
    al = np.array(full)[:, :, 3]
    lab, n = ndimage.label(al > 64)
    cw, ch = sheet.width // cols, sheet.height // rows
    frames = [Image.new('RGBA', (cw + 600, ch + 200), (0, 0, 0, 0))
              for _ in range(cols * rows)]
    for idx, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None: continue
        if int((lab[sl] == idx).sum()) < 250: continue
        cy = (sl[0].start + sl[0].stop) / 2; cx = (sl[1].start + sl[1].stop) / 2
        cell_i = min(rows - 1, int(cy // ch)) * cols + min(cols - 1, int(cx // cw))
        comp = np.array(full.crop((sl[1].start, sl[0].start,
                                   sl[1].stop, sl[0].stop))).copy()
        comp[lab[sl] != idx, 3] = 0
        frames[cell_i].alpha_composite(Image.fromarray(comp, 'RGBA'),
            (sl[1].start - (cell_i % cols) * cw + 300,
             sl[0].start - (cell_i // cols) * ch + 100))
    return frames

def place(out, i, content, scale, bottom):
    nw = max(1, round(content.width * scale))
    nh = max(1, round(content.height * scale))
    resized = content.resize((nw, nh), Image.LANCZOS)
    al = np.array(resized)[:, :, 3].astype(np.float64)
    col = al.sum(axis=0); cum = np.cumsum(col) / col.sum()
    cx = (np.searchsorted(cum, 0.05) + np.searchsorted(cum, 0.95)) / 2
    rx0, rx1, ry0, ry1 = bbox(resized)
    nx = round(192 - cx); nx = max(40 - rx0, min(nx, 384 - 40 - (rx1 + 1)))
    ny = bottom - ry1
    if ny + ry0 < 40: ny = 40 - ry0
    out.alpha_composite(resized, (i * 384 + nx, ny))
    return min(nx + rx0, 383 - (nx + rx1), ny + ry0)

changed = {}
for key, (fn, cols) in SHEETS.items():
    act = mon['actions'][key]; n = act['frames']; rows = n // cols
    sheet = Image.open(os.path.join(SRC, fn)).convert('RGB')
    old = load(key)
    frames = extract_frames(sheet, cols, rows)
    contents, bottoms, old_h, new_h = [], [], [], []
    for i in range(n):
        x0, x1, y0, y1 = bbox(frames[i])
        contents.append(frames[i].crop((x0, y0, x1 + 1, y1 + 1)))
        new_h.append(y1 - y0 + 1)
        ox0, ox1, oy0, oy1 = bbox(old.crop((i * 384, 0, (i + 1) * 384, 384)))
        bottoms.append(oy1); old_h.append(oy1 - oy0 + 1)
    uniform = float(np.median(old_h) / np.median(new_h))
    cap = min(min(304 / c.width, 333 / c.height) for c in contents)
    scale = min(uniform, cap)
    capped = [i + 1 for i, c in enumerate(contents)
              if min(304 / c.width, 333 / c.height) < uniform - 1e-9]
    out = Image.new('RGBA', (384 * n, 384), (0, 0, 0, 0))
    margins = [place(out, i, contents[i], scale, bottoms[i]) for i in range(n)]
    assert min(margins) >= 40, (key, margins)
    save(key, out); changed[key] = out
    print(key, '單一倍率', round(scale, 3), '(原統一', round(uniform, 3),
          '寬高上限', round(cap, 3), ') 原被單獨縮小的格', capped,
          '最小邊距', min(margins))

# 移動B滑翔整體偏小: 整支放大至寬度上限 (邊距40), 錨點/底部保留
key = 'move-b'; n = mon['actions'][key]['frames']; old = load(key)
contents, bottoms = [], []
for i in range(n):
    fr = old.crop((i * 384, 0, (i + 1) * 384, 384))
    x0, x1, y0, y1 = bbox(fr)
    contents.append(fr.crop((x0, y0, x1 + 1, y1 + 1))); bottoms.append(y1)
scale = min(min(304 / c.width, 333 / c.height) for c in contents)
out = Image.new('RGBA', (384 * n, 384), (0, 0, 0, 0))
margins = [place(out, i, contents[i], scale, bottoms[i]) for i in range(n)]
assert min(margins) >= 40, margins
save(key, out); changed[key] = out
print(key, '整支放大倍率', round(scale, 3), '最小邊距', min(margins))

# 移動(暫定A) 同步新移動A
save('move', changed['move-a']); changed['move'] = changed['move-a']
print('move 同步 move-a')

# 組合預覽同步新吐息動作版
old_comb = load('skill-breath-combined')
comb = Image.new('RGBA', old_comb.size, (0, 0, 0, 0))
for i in range(12):
    comb.alpha_composite(changed['skill-breath'].crop((i * 384, 0, (i + 1) * 384, 384)), (i * 768, 0))
    comb.alpha_composite(old_comb.crop((i * 768 + 384, 0, (i + 1) * 768, 384)), (i * 768 + 384, 0))
save('skill-breath-combined', comb); changed['skill-breath-combined'] = comb

# assets 同步
for key, im in changed.items():
    half = im.resize((im.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
    uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    pat = re.compile(r'("lava-lava-bat-' + key + r'": ")[^"]+(")')
    for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
        s = open(path).read(); s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), s)
        if s2 != s: open(path, 'w').write(s2); print('assets', key, os.path.basename(path))

mon['notes'] = mon.get('notes', '') + (' 2026-12-19 身體忽大忽小修正:靜態/移動A/移動C/熔火吐息'
    '改全動作單一倍率(原寬格被304上限單獨縮小),移動B整支放大,移動同步移動A,'
    '錨點x=192原底部邊距>=40保留。')
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'),
          ensure_ascii=False, indent=2)

# 單頁展示 v6
actions = []
for k, act in mon['actions'].items():
    atlas = load(k); img = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, 'WEBP', quality=85)
    actions.append(dict(key=k, label=act['name'], frames=act['frames'],
                        fw=img.width // act['frames'], dur=act['durationSec'],
                        src='data:image/webp;base64,' +
                            base64.b64encode(buf.getvalue()).decode()))
for act in actions:
    im = Image.open(io.BytesIO(base64.b64decode(act['src'].split(',', 1)[1]))); im.load()
    assert im.width == act['fw'] * act['frames'] and im.height == 192, act['key']
print(f"展示驗證: {len(actions)} 招全部可解碼切格正確")
tmpl = open(os.path.expanduser('~/workspace/your_files/lava-check-04-v5.html')).read()
data_js = [dict(name=mon['name'], tier='弱小', points=mon['points'], actions=actions)]
html = re.sub(r'const DATA=.*?;const app',
              'const DATA=' + json.dumps(data_js, ensure_ascii=False) + ';const app',
              tmpl, flags=re.S)
out_html = os.path.expanduser('~/workspace/your_files/lava-check-04-v6.html')
open(out_html, 'w').write(html)
print(out_html, os.path.getsize(out_html) // 1024, 'KB')
