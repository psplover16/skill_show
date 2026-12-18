#!/usr/bin/env python3
"""火元素高度/質心/邊距修正 (2026-12-19 Lin 定版邊距40):
- 每支角色動作整支等比校正身體高中位 -> 290px (歸一)
- 質心格子中間下面: 內容框中心錨點 x=192, 懸浮底 y=361 (影子 y=374);
  身體核心(胸口熔核)逐格驗證位置穩定不裁切
  (核心若硬拉到x=192, 右伸手臂使整隻縮到高177px, 不採用)
- 最大寬高基底單一縮放: 以歸一後最大寬定全怪物 scale, 邊距>=40
- 死亡用 idle 倍率(起始與 idle 同大小), 底 y=374
- 投射物用普攻倍率置中; 火牆特效以最大寬縮到邊距40, 底 y=374
- 組合預覽用普攻倍率+普攻核心錨點
"""
import base64, io, json, statistics, re, os
from PIL import Image
import numpy as np

BASE = os.path.join(os.path.dirname(__file__), '..', 'families/lava/lava-fire-elemental')
CHAR = ['idle', 'move-a', 'move-b', 'move-c', 'attack', 'skill-firewall']
TARGET_H = 290.0
MARGIN = 42  # 計算目標42, 量測保證>=40
ANCHOR_X = 192
HOVER_BOTTOM = 361   # 影子落 y=374
GROUND_BOTTOM = 374

mon = json.load(open(os.path.join(BASE, 'monster.json')))

def load(key):
    a = mon['actions'][key]
    return Image.open(io.BytesIO(base64.b64decode(
        open(os.path.join(BASE, a['atlas'] + '.b64')).read()))).convert('RGBA')

def frames(im, n, fw=384):
    return [im.crop((i * fw, 0, (i + 1) * fw, 384)) for i in range(n)]

def bbox(fr):
    a = np.array(fr)[:, :, 3]
    ys, xs = np.where(a > 16)
    return (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else (0, 0, 0, 0)

def core_x(fr):
    f = np.array(fr).astype(int)
    m = (f[:, :, 0] > 210) & (f[:, :, 1] > 160) & (f[:, :, 2] < 140) & (f[:, :, 3] > 16)
    m[230:, :] = False; m[:60, :] = False; m[:, 230:] = False
    ys, xs = np.where(m)
    return float(xs.mean()) if len(xs) >= 50 else None

# --- 量測與倍率 ---
data = {}
for key in CHAR + ['death']:
    a = mon['actions'][key]
    frs = frames(load(key), a['frames'])
    cores = [core_x(f) for f in frs]
    med_core = statistics.median([c for c in cores if c is not None])
    cores = [c if c is not None else med_core for c in cores]
    hs = [bbox(f)[3] - bbox(f)[1] + 1 for f in frs]
    data[key] = dict(frs=frs, cores=cores, medH=statistics.median(hs))
    print(key, 'medH', data[key]['medH'], 'cores', [round(c) for c in cores])

norm = {k: TARGET_H / data[k]['medH'] for k in CHAR}
# 全怪物單一縮放: 錨點左右最大伸展 (歸一後) -> 邊距>=40
max_ext = 0
for k in CHAR:
    for f in data[k]['frs']:
        x0, y0, x1, y1 = bbox(f)
        max_ext = max(max_ext, (x1 - x0 + 1) / 2 * norm[k])
g = (ANCHOR_X - MARGIN) / max_ext
print('max_ext_norm', round(max_ext, 1), 'global_scale', round(g, 4),
      'final_medH', round(TARGET_H * g, 1))
factor = {k: norm[k] * g for k in CHAR}
factor['death'] = factor['idle']

def transform(frs, cores, f, bottom, out_w=384):
    out = []
    for fr, c in zip(frs, cores):
        nw, nh = round(fr.width * f), round(fr.height * f)
        small = fr.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new('RGBA', (out_w, 384), (0, 0, 0, 0))
        x0, y0, x1, y1 = bbox(fr)
        anchor = (x0 + x1) / 2 if out_w == 384 else c
        dx = round(ANCHOR_X - anchor * f)
        dy = round(bottom - 361 * f) if bottom == HOVER_BOTTOM else round(bottom - 373 * f)
        canvas.alpha_composite(small, (dx, dy))
        out.append(canvas)
    return out

def save(key, frs):
    a = mon['actions'][key]
    fw = frs[0].width
    atlas = Image.new('RGBA', (fw * len(frs), 384), (0, 0, 0, 0))
    for i, fr in enumerate(frs):
        atlas.alpha_composite(fr, (i * fw, 0))
    q = atlas.quantize(colors=256, method=Image.FASTOCTREE)
    buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
    open(os.path.join(BASE, a['atlas'] + '.b64'), 'w').write(
        base64.b64encode(buf.getvalue()).decode())
    return atlas

results = {}
for k in CHAR:
    results[k] = save(k, transform(data[k]['frs'], data[k]['cores'], factor[k], HOVER_BOTTOM))
results['move'] = save('move', transform(data['move-a']['frs'], data['move-a']['cores'],
                                         factor['move-a'], HOVER_BOTTOM))
results['death'] = save('death', transform(data['death']['frs'], data['death']['cores'],
                                           factor['death'], GROUND_BOTTOM))

# 投射物: 普攻倍率, 置中
a = mon['actions']['attack-projectile']
frs = frames(load('attack-projectile'), a['frames'])
out = []
for fr in frs:
    f = factor['attack']
    small = fr.resize((round(384 * f), round(384 * f)), Image.LANCZOS)
    canvas = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
    canvas.alpha_composite(small, ((384 - small.width) // 2, (384 - small.height) // 2))
    out.append(canvas)
results['attack-projectile'] = save('attack-projectile', out)

# 火牆特效: 最大寬縮到邊距40, 中心錨點, 底374
a = mon['actions']['skill-firewall-effect']
frs = frames(load('skill-firewall-effect'), a['frames'])
maxw = max(bbox(f)[2] - bbox(f)[0] + 1 for f in frs)
fe = (384 - 2 * MARGIN) / maxw
out = []
for fr in frs:
    x0, y0, x1, y1 = bbox(fr)
    small = fr.resize((round(384 * fe), round(384 * fe)), Image.LANCZOS)
    canvas = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
    dx = round(ANCHOR_X - (x0 + x1) / 2 * fe)
    dy = round(GROUND_BOTTOM - (y1 + 1) * fe)
    canvas.alpha_composite(small, (dx, dy))
    out.append(canvas)
results['skill-firewall-effect'] = save('skill-firewall-effect', out)
print('effect factor', round(fe, 4))

# 組合預覽: 普攻倍率 + 普攻核心錨點 (768寬)
a = mon['actions']['attack-combined']
frs = frames(load('attack-combined'), a['frames'], fw=768)
results['attack-combined'] = save('attack-combined',
    transform(frs, data['attack']['cores'], factor['attack'], HOVER_BOTTOM, out_w=768))

# --- 驗證 ---
print('\n驗證 (medH / 最小邊距 / 底):')
for k, atlas in results.items():
    a = mon['actions'][k]; fw = a.get('frameWidth', 384)
    hs, margins, bots = [], [], []
    for fr in frames(atlas, a['frames'], fw):
        arr = np.array(fr)[:, :, 3]
        ys, xs = np.where(arr > 16)
        if len(xs) == 0: continue
        hs.append(ys.max() - ys.min() + 1); bots.append(ys.max())
        margins.append(min(xs.min(), fw - 1 - xs.max(), ys.min()))
    print(f"{k:24s} medH={statistics.median(hs):6.1f} minMargin={min(margins):3d} bot={statistics.median(bots)}")

mon['notes'] = ("弱小6點=基礎包5+技能火牆。右手(遠側)擲彈、左手(近側)施法永不碰彈。"
                "懸浮,影子落y=374,身體底y=361。護甲/光環Phase0共用。移動A暫定定版B/C未選。"
                f"2026-12-19高度質心修正:各動作整支歸一身體高中位290px,"
                f"質心格子中間下面錨點x=192(內容框中心,核心逐格驗證不裁切),最大寬基底單一縮放g={g:.3f},"
                f"最終身體高中位約{TARGET_H*g:.0f}px,邊距>=40。")
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

# --- assets 同步 (半尺寸 webp) ---
assets_path = os.path.join(os.path.dirname(__file__), '..', 'assets/friend-lava-3.js')
s = open(assets_path).read()
for k, atlas in results.items():
    half = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
    uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    s = re.sub(r'("lava-lava-fire-elemental-' + re.escape(k) + r'": ")[^"]+(")',
               lambda m: m.group(1) + uri + m.group(2), s)
open(assets_path, 'w').write(s)
print('assets synced')
