#!/usr/bin/env python3
"""虛空吞噬者忽大忽小修正(2026-12-19 Lin驗收):
生成圖各動作身體大小不一致(idle高231/普攻186/衝鋒176),整支動作單一倍率
校正到共同站立高度中位212,繞身體核心錨點x與底y縮放不漂移;
吞噬/咆哮/噴吐第2格明顯偏小,逐格補倍率到該動作中位。
特效/投射物不動,組合預覽左半同步。高清展示v5只換內嵌圖。一次性變換。"""
import base64, importlib.util, io, json, os, statistics
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(__file__), '..')
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
bv = load('bv', os.path.join(ROOT, 'tools/build-void.py'))
split = load('split', os.path.join(ROOT, 'tools/split-void-hd-showcase.py'))
D = os.path.join(ROOT, 'families/void/void-devourer')
YF = os.path.expanduser('~/workspace/your_files')
mj = json.load(open(os.path.join(D, 'monster.json')))
TARGET = 212.0
# key: (參考站立格index or None=全部, 異常偏小格index)
JOBS = {
 'idle': (None, []), 'move-a': (None, []), 'move-b': (None, []), 'move-c': (None, []),
 'attack': (None, []), 'skill-devour': (None, [1]), 'skill-roar': (None, [1]),
 'skill-quake': ([0, 10, 11], []), 'skill-charge': (None, []),
 'skill-spit': (None, [1]), 'death': ([0, 1, 2, 3], []),
}

def load_frames(key):
    a = mj['actions'][key]; n = a['frames']
    im = Image.open(io.BytesIO(base64.b64decode(
        open(os.path.join(D, a['atlas'] + '.b64')).read()))).convert('RGBA')
    fw = im.width // n
    return a, [im.crop((i*fw, 0, (i+1)*fw, 384)) for i in range(n)], fw

def bbox_h(f):
    bb = f.split()[3].getbbox()
    return (bb[3]-bb[1]) if bb else 0

def scale_frame(f, s):
    if abs(s-1) < 0.003: return f
    bb = f.split()[3].getbbox()
    if not bb: return f
    cx = bv.anchor_cx(f); bottom = bb[3]
    crop = f.crop(bb)
    nw, nh = max(1, round(crop.width*s)), max(1, round(crop.height*s))
    crop = crop.resize((nw, nh), Image.LANCZOS)
    out = Image.new('RGBA', f.size)
    x = round(cx - (cx-bb[0])*s); y = round(bottom - crop.height)
    out.alpha_composite(crop, (x, y))
    return out

def min_margin(frames):
    ms = []
    for f in frames:
        bb = f.split()[3].getbbox()
        if bb: ms.append(min(bb[0], bb[1], 384-bb[2]))
    return min(ms) if ms else 999

results = {}
for key, (ref, outliers) in JOBS.items():
    a, frames, fw = load_frames(key)
    hs = [bbox_h(f) for f in frames]
    ref_h = statistics.median([hs[i] for i in ref] if ref else [h for h in hs if h])
    s = TARGET / ref_h
    # 邊距保護:縮放後最小邊距>=30,不足則降倍率
    for _ in range(40):
        out = [scale_frame(f, s) for f in frames]
        if min_margin(out) >= 30 or s <= 0.85: break
        s *= 0.98
    # 異常偏小格補到動作中位高
    med = statistics.median([bbox_h(f) for f in out if bbox_h(f)])
    for i in outliers:
        h = bbox_h(out[i])
        if h and h < med*0.93:
            extra = min(med/h, 1.18)
            cand = scale_frame(out[i], extra)
            if min_margin([cand]) >= 25: out[i] = cand
    bv.save_atlas(out, D, key)
    bv.save_gif(out, D, key, a['durationSec'])
    new_hs = [bbox_h(f) for f in out]
    print(f"{key:14s} refH={ref_h:.0f} scale={s:.3f} hMed {statistics.median([h for h in hs if h]):.0f}"
          f"->{statistics.median([h for h in new_hs if h]):.0f} h={new_hs} minMargin={min_margin(out)}")
    results[a['name']] = (out, 384)
    if key == 'move-a':  # move alias 同步
        bv.save_atlas(out, D, 'move'); bv.save_gif(out, D, 'move', a['durationSec'])
        results[mj['actions']['move']['name']] = (out, 384)

# 組合預覽:左半角色同步噴吐倍率(重算同邏輯:用新噴吐格替換左半)
a, spit_new, _ = load_frames('skill-spit')
ca, comb, cfw = load_frames('skill-spit-combined')
out = []
for i, f in enumerate(comb):
    c = f.copy()
    c.paste(Image.new('RGBA', (384, 384)), (0, 0))
    c.alpha_composite(spit_new[i], (0, 0))
    out.append(c)
bv.save_atlas(out, D, 'skill-spit-combined', frame_w=768)
bv.save_gif(out, D, 'skill-spit-combined', ca['durationSec'])
results[ca['name']] = (out, 768)
print('combined synced')

note = ('忽大忽小2026-12-19修正:各動作整支單一倍率校正站立高度中位至212'
        '(idle231/普攻186/衝鋒176等生成不一致),繞身體錨點與底縮放;'
        '吞噬/咆哮/噴吐第2格偏小逐格補齊;震地後仰深蹲為姿勢高度保留。')
mj['notes'] = mj['notes'].split('忽大忽小2026-12-19')[0] + note
json.dump(mj, open(os.path.join(D, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

# 高清展示 v5 三頁:解析 v4 只換內嵌圖
srcs = {}
for label, (frames, fw) in results.items():
    atlas = Image.new('RGBA', (fw*len(frames), 384))
    for i, f in enumerate(frames): atlas.alpha_composite(f, (i*fw, 0))
    buf = io.BytesIO(); atlas.save(buf, 'WEBP', quality=78)
    srcs[label] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for p in (1, 2, 3):
    html = open(f'{YF}/void-check-09-v4-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    hit = []
    for act in monster['actions']:
        if act['label'] in srcs:
            act['src'] = srcs[act['label']]; hit.append(act['label'])
    rendered = split.render(monster, f'虛空展示・虛空吞噬者 第{p}頁')
    path = f'{YF}/void-check-09-v5-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()), 'replaced', len(hit))
print('done')
