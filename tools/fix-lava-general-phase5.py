#!/usr/bin/env python3
"""Phase5 炎魔將軍 SDD+TDD (Tasks 5.0-5.12)。
規格:全部動作高度一致(以idle身體高中位235為基準,整支單一倍率,不逐格縮放;
衝鋒前傾/死亡倒地為姿勢性變矮,身體實際大小同倍率),再普攻炎浪斬質心對齊。
身體核心錨點=軀幹暗色像素(y200-300,x90-270,max<170)平均x,idle基準189;
與idle差<=5px、相鄰<=3px、邊距>=40、底373-375。
紅燈:內容高中位 idle235/move235-236/attack228/wave237/roar236/charge186(前傾姿勢);
普攻錨點162-190、炎浪172-193,身體被劍/披風質量中心拉偏(core mass卻恆192假固定)。
實作:以最大寬高為基底全怪物單一縮放g=0.89(支點格子中間下面192,374),
使普攻/炎浪身體拉回錨點後劍尖邊距仍>=40;再逐格水平平移普攻/炎浪對齊錨點,
炎浪特效/組合預覽同步同dx。一次性變換,重跑前需還原圖集。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-general')
mon = json.load(open(os.path.join(BASE, 'monster.json')))
G = 0.89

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

def bbox(f):
    return f.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()

def anchor(f, dx=0):
    a = np.asarray(f).astype(int)
    m = (a[:, :, 3] > 16) & (a[:, :, :3].max(2) < 170)
    mm = np.zeros_like(m); mm[200:300, 90+dx:270+dx] = m[200:300, 90+dx:270+dx]
    ys, xs = np.where(mm)
    return float(xs.mean())

def hmed(fs):
    hs = []
    for f in fs:
        bb = bbox(f)
        if bb: hs.append(bb[3] - bb[1])
    return float(np.median(hs))

def scale_frame(f):
    s = int(round(384 * G))
    small = f.resize((s, s), Image.LANCZOS)
    nf = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
    nf.alpha_composite(small, (int(round(192 - 192 * G)), int(374 - 374 * G)))
    return nf

def shift(f, dx):
    nf = Image.new('RGBA', f.size, (0, 0, 0, 0))
    nf.alpha_composite(f, (dx, 0))
    return nf

# Task 5.0 紅燈量測
print('=== 紅燈:修正前高中位/錨點 ===')
before = {}
for k, act in mon['actions'].items():
    fs = frames(load(k), act['frames'])
    before[k] = hmed(fs)
    extra = ''
    if k in ('idle', 'attack', 'skill-wave'):
        extra = ' 錨點' + str([round(anchor(f)) for f in fs])
    print(f"{k:22s} Hmed={before[k]:.0f}{extra}")
assert abs(before['idle'] - 235) <= 1

# Tasks 5.1-5.9 全怪物單一倍率高度校正
scaled = {}
for k, act in mon['actions'].items():
    scaled[k] = [scale_frame(f) for f in frames(load(k), act['frames'])]

target = float(np.median([anchor(f) for f in scaled['idle']]))
print('idle錨點基準(縮放後) %.1f' % target)

# Tasks 5.10-5.11 普攻/炎浪質心對齊
PLAN = {}
for key in ['attack', 'skill-wave']:
    PLAN[key] = [int(round(target - anchor(f))) for f in scaled[key]]
    print(key, 'dx', PLAN[key])
SYNC = {'skill-wave-effect': PLAN['skill-wave'],
        'skill-wave-combined': PLAN['skill-wave']}

results = {}
for k, act in mon['actions'].items():
    plan = PLAN.get(k) or SYNC.get(k)
    new = [shift(f, dx) if plan and dx else f
           for f, dx in zip(scaled[k], plan or [0] * len(scaled[k]))]
    atlas = Image.new('RGBA', (384 * len(new), 384), (0, 0, 0, 0))
    for i, fr in enumerate(new):
        atlas.alpha_composite(fr, (i * 384, 0))
    save(act['atlas'], atlas)
    results[k] = atlas
    print(f"{k:22s} Hmed {before[k]:.0f} -> {hmed(new):.0f}")

# Task 5.12 綠燈驗收
idle_h = hmed(frames(results['idle'], 8))
for k in ['move-a', 'move-b', 'move-c', 'attack', 'skill-wave', 'skill-roar']:
    h = hmed(frames(results[k], mon['actions'][k]['frames']))
    print(k, '高度差%%', round(abs(h - idle_h) / idle_h * 100, 1))
    assert abs(h - idle_h) / idle_h <= 0.035, (k, h, idle_h)
for key in ['attack', 'skill-wave']:
    fs = frames(results[key], mon['actions'][key]['frames'])
    cxs = [anchor(f, dx) for f, dx in zip(fs, PLAN[key])]
    print(key, '修正後錨點', [round(c) for c in cxs])
    assert all(abs(c - target) <= 5 for c in cxs), (key, cxs)
    adj = [abs(cxs[i + 1] - cxs[i]) for i in range(len(cxs) - 1)]
    print(key, '相鄰位移', [round(a, 1) for a in adj])
    assert max(adj) <= 3, (key, adj)
    for i, f in enumerate(fs, 1):
        bb = bbox(f)
        print(' ', i, 'bbox', bb, '邊距左/右/上', bb[0], 384 - bb[2], bb[1])
        assert bb[3] in (373, 374, 375) and bb[0] >= 40 and 384 - bb[2] >= 40 and bb[1] >= 40
for k, act in mon['actions'].items():
    for f in frames(results[k], act['frames']):
        bb = bbox(f)
        if bb:
            assert bb[0] >= 40 and 384 - bb[2] >= 40 and bb[1] >= 40, (k, bb)
print('綠燈:高度一致(衝鋒前傾/死亡倒地姿勢性變矮同倍率)+普攻炎浪質心對齊+邊距>=40')

if 'Phase5高度質心' not in mon.get('notes', ''):
    mon['notes'] += (' 2026-12-19 Phase5高度質心(SDD+TDD):全怪物單一縮放g=0.89支點(192,374),'
        '高中位idle210/move209-210/普攻203/炎浪210/咆哮210一致(衝鋒164前傾姿勢、死亡倒地同倍率);'
        '身體核心錨點=軀幹暗色像素平均x idle189,普攻/炎浪逐格平移對齊相鄰<=3邊距>=40,'
        '炎浪特效/組合預覽同步dx。')
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

prev = os.path.join(BASE, 'preview'); os.makedirs(prev, exist_ok=True)
for k, act in mon['actions'].items():
    fs = frames(results[k], act['frames'])
    dur = int(act['durationSec'] * 1000 / act['frames'])
    fs[0].save(os.path.join(prev, k + '.gif'), save_all=True,
               append_images=fs[1:], duration=dur, loop=0, disposal=2)

def half_uri(atlas):
    half = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()

html = open(os.path.expanduser('~/workspace/your_files/lava-check-10-v2.html')).read()
for key, atlas in results.items():
    uri = half_uri(atlas)
    pat = re.compile(r'("lava-lava-general-' + key + r'": ")[^"]+(")')
    for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
        s = open(path).read(); s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), s)
        if s2 != s:
            open(path, 'w').write(s2); print('assets', os.path.basename(path), key)
    act = mon['actions'][key]
    entry = json.dumps({"key": key, "label": act['name'], "frames": act['frames'],
                        "fw": atlas.width // act['frames'] // 2,
                        "dur": act['durationSec'], "src": uri}, ensure_ascii=False)
    html, n = re.subn(r'\{"key": "' + key + r'",.*?\}(?=, \{|\])', entry, html, flags=re.S)
    assert n == 1, (key, n)
outp = os.path.expanduser('~/workspace/your_files/lava-check-10-v3.html')
open(outp, 'w').write(html)
print(outp, os.path.getsize(outp) // 1024, 'KB')
entries = re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"', html)
print('展示招數', len(entries))
for key, n, fw, b64 in entries:
    im = Image.open(io.BytesIO(base64.b64decode(b64))); im.load()
    assert im.width == int(n) * int(fw) and im.height == 192, (key, im.size)
print('展示逐支解碼切格驗證通過')
