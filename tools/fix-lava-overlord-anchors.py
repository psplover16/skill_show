#!/usr/bin/env python3
"""魔神 SDD+TDD:噴發右側槌子質心;咆哮/領域先大小一致(身體面積
y200-375,x70-290 sqrt歸一中位,僅縮>3%偏大格)再右側槌子;
召喚先大小再左下裙襬邊緣;脫殼後普攻右手球體;熔核炮先大小再
左手鎚子(畫面右側鎚頭中心)。一次性變換,重跑前需還原圖集。"""
import base64, glob, io, json, math, os, re
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-overlord')
mon = json.load(open(os.path.join(BASE, 'monster.json')))

def load(k):
    a = mon['actions'][k]
    return Image.open(io.BytesIO(base64.b64decode(
        open(os.path.join(BASE, a['atlas'] + '.b64')).read()))).convert('RGBA')

def save(name, im):
    q = im.quantize(colors=256, method=Image.FASTOCTREE)
    buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
    open(os.path.join(BASE, name + '.b64'), 'w').write(base64.b64encode(buf.getvalue()).decode())

def frames(im, n):
    fw = im.width // n
    return [im.crop((i * fw, 0, (i + 1) * fw, im.height)) for i in range(n)]

def alpha(f): return np.asarray(f)[:, :, 3] > 16

def hammer_right(f):  # 畫面最右側槌子右緣(底部帶最右)
    al = alpha(f)
    return np.where(al[335:375].sum(0) > 2)[0].max()

def skirt_left(f):  # 左下角裙襬邊緣
    al = alpha(f)
    return np.where(al[320:375].sum(0) > 2)[0].min()

def ball_x(f):  # 右手球體(畫面左上亮球連通元件,最接近(140,182))
    a = np.asarray(f); al = a[:, :, 3] > 16
    bright = (a[:, :, 0].astype(int) > 200) & (a[:, :, 1].astype(int) > 120) & al
    bright[210:, :] = False; bright[:, 175:] = False
    seen = np.zeros_like(bright); best = None
    for y0, x0 in zip(*np.where(bright)):
        if seen[y0, x0]: continue
        stack = [(y0, x0)]; seen[y0, x0] = True; pts = []
        while stack:
            y, x = stack.pop(); pts.append((y, x))
            for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                ny, nx = y+dy, x+dx
                if 0 <= ny < 384 and 0 <= nx < 384 and bright[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True; stack.append((ny, nx))
        if len(pts) < 15: continue
        cy = np.mean([p[0] for p in pts]); cx = np.mean([p[1] for p in pts])
        d = (cx-140)**2 + (cy-182)**2
        if best is None or d < best[0]: best = (d, cx)
    return best[1]

def hammer_center(f):  # 左手鎚子(畫面右側)鎚頭底部簇中心
    al = alpha(f)
    cols = np.where(al[335:375].sum(0) > 2)[0]
    cl = []
    for c in cols:
        if cl and c - cl[-1][-1] <= 3: cl[-1].append(c)
        else: cl.append([c])
    last = [x for x in cl if len(x) > 4][-1]
    return (last[0] + last[-1]) / 2

def area(f): return int(alpha(f)[200:375, 70:290].sum())

idle = frames(load('idle'), 8); form = frames(load('form-idle'), 8)
T_HAMMER = float(np.median([hammer_right(f) for f in idle]))
T_SKIRT = float(np.median([skirt_left(f) for f in idle]))
T_BALL = float(np.median([ball_x(f) for f in form]))
T_COREHAM = float(np.median([hammer_center(f) for f in form]))
print('基準 槌右緣', T_HAMMER, '裙襬左緣', T_SKIRT, '球體x', round(T_BALL,1), '鎚頭中心', T_COREHAM)

# key: (anchor_fn, target, size_first, area_target or None=action median)
SPEC = {
    'skill-eruption': (hammer_right, T_HAMMER, False, None),
    'skill-roar':     (hammer_right, T_HAMMER, True, None),
    'skill-domain':   (hammer_right, T_HAMMER, True, None),
    'skill-summon':   (skirt_left,   T_SKIRT,  True, 16500),  # 眷屬蟲污染中位,用idle面積
    'form-attack':    (ball_x,       T_BALL,   False, None),
    'skill-core':     (hammer_center, T_COREHAM, True, None),
}
# 同步dx的特效/組合版 -> 來源動作
SYNC = {'skill-eruption-combined': 'skill-eruption',
        'skill-domain-effect': 'skill-domain',
        'skill-domain-combined': 'skill-domain',
        'skill-core-combined': 'skill-core'}

TRANS = {}
for key, (fn, target, size_first, atarget) in SPEC.items():
    ofs = frames(load(key), mon['actions'][key]['frames'])
    areas = [area(f) for f in ofs]
    med = atarget or float(np.median(areas))
    scales = []
    for idx, a in enumerate(areas):
        s = math.sqrt(med / a) if size_first else 1.0
        if key == 'skill-summon' and idx != 6:
            s = 1.0  # 眷屬蟲面積污染,只縮第7格突然放大
        scales.append(s if s < 0.97 else 1.0)  # 只縮突然放大格,不放大
    anchors = [fn(f) for f in ofs]
    TRANS[key] = (scales, anchors, target)
    print(key, '紅燈錨點', [round(x,1) for x in anchors], '面積', areas,
          '倍率', [round(s,3) for s in scales])

results = {}
for key in list(SPEC) + list(SYNC):
    act = mon['actions'][key]
    ofs = frames(load(key), act['frames'])
    fw = ofs[0].width
    src = SYNC.get(key, key)
    scales, anchors, target = TRANS[src]
    new = []
    for f, s, anch in zip(ofs, scales, anchors):
        if key in SYNC:
            s = 1.0  # 特效/組合只同步位移,不縮特效
            dx = round(target - anch * TRANS[src][0][len(new)])
        else:
            dx = round(target - anch * s)
        nw, nh = round(fw * s), round(384 * s)
        sc = f.resize((nw, nh), Image.LANCZOS) if s != 1.0 else f
        nf = Image.new('RGBA', (fw, 384), (0, 0, 0, 0))
        nf.alpha_composite(sc, (dx, round(374 - 374 * s)))
        new.append(nf)
    if key in SPEC:
        fn = SPEC[key][0]
        got = [fn(f) for f in new]
        print(key, '綠燈錨點', [round(x,1) for x in got], '目標', target)
        assert all(abs(x - target) <= 2.5 for x in got), (key, got)
        for i, f in enumerate(new, 1):
            bb = f.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()
            print(key, i, '邊距左/右/上', bb[0], fw - bb[2], bb[1], '底', bb[3])
            assert bb[0] >= 25 and fw - bb[2] >= 25 and bb[1] >= 25, (key, i, bb)
    atlas = Image.new('RGBA', (fw * len(new), 384), (0, 0, 0, 0))
    for i, fr in enumerate(new):
        atlas.alpha_composite(fr, (i * fw, 0))
    save(act['atlas'], atlas); results[key] = atlas

if '右側槌子質心' not in mon.get('notes', ''):
    mon['notes'] += (' 2026-12-19 指定錨點質心(SDD+TDD):噴發以畫面最右側槌子右緣對齊idle278;'
        '咆哮/領域先身體面積歸一縮偏大格(咆哮5/6/7領域6)再槌子對齊;召喚先大小(第7格)再左下裙襬邊緣對齊idle104;'
        '脫殼後普攻以右手球體x對齊form-idle144;熔核炮先大小(3/5/6/7格)再左手鎚子鎚頭中心對齊form-idle250;'
        '噴發/領域/熔核炮特效與組合預覽同步位移。')
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)
prev = os.path.join(BASE, 'preview'); os.makedirs(prev, exist_ok=True)
for k, act in mon['actions'].items():
    fs = frames(load(k), act['frames'])
    dur = int(act['durationSec'] * 1000 / act['frames'])
    fs[0].save(os.path.join(prev, k + '.gif'), save_all=True, append_images=fs[1:],
               duration=dur, loop=0, disposal=2)

def half_uri(atlas):
    half = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()

html = open(os.path.expanduser('~/workspace/your_files/lava-check-11-v10.html')).read()
for key in results:
    uri = half_uri(results[key])
    pat = re.compile(r'("lava-lava-overlord-' + key + r'": ")[^"]+(")')
    for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
        s = open(path).read(); s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), s)
        if s2 != s:
            open(path, 'w').write(s2); print('assets', os.path.basename(path), key)
    act = mon['actions'][key]
    entry = json.dumps({"key": key, "label": act['name'], "frames": act['frames'],
                        "fw": results[key].width // act['frames'] // 2,
                        "dur": act['durationSec'], "src": uri}, ensure_ascii=False)
    html, n = re.subn(r'\{"key": "' + key + r'",.*?\}(?=, \{|\])', entry, html, flags=re.S)
    assert n == 1, (key, n)
outp = os.path.expanduser('~/workspace/your_files/lava-check-11-v11.html')
open(outp, 'w').write(html); print(outp, os.path.getsize(outp) // 1024, 'KB')
entries = re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"', html)
print('展示招數', len(entries))
for key, n, fw, b64 in entries:
    im = Image.open(io.BytesIO(base64.b64decode(b64))); im.load()
    assert im.width == int(n) * int(fw) and im.height == 192, (key, im.size)
print('展示逐支解碼切格驗證通過')
