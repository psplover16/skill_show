#!/usr/bin/env python3
"""射手左腳質心 SDD+TDD:左腳=畫面右側前腳(y345-375最右腳掌群中心),
idle基準225.25;普攻/狙擊逐格水平平移對齊,不變形不縮放,組合同步。
紅燈:普攻瞄準格左腳218.5(-6.8);狙擊格6左腳196.5(-28.8)。一次性變換。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-archer')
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

def leftfoot(f):
    al = np.asarray(f)[:, :, 3] > 16
    cols = np.where(al[345:375, :].sum(0) > 2)[0]
    cl = []
    for c in cols:
        if cl and c - cl[-1][-1] <= 3: cl[-1].append(c)
        else: cl.append([c])
    c = [x for x in cl if len(x) > 2][-1]
    return (c[0] + c[-1]) / 2

def bbox(f):
    return f.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()

def shift(f, dx):
    nf = Image.new('RGBA', f.size, (0, 0, 0, 0))
    nf.alpha_composite(f, (dx, 0)); return nf

target = float(np.median([leftfoot(f) for f in frames(load('idle'), 8)]))
print('idle左腳基準', target)
PLAN = {}
for key in ['attack', 'skill-snipe']:
    fs = frames(load(key), mon['actions'][key]['frames'])
    PLAN[key] = [int(round(target - leftfoot(f))) for f in fs]
    print(key, '紅燈左腳', [leftfoot(f) for f in fs], 'dx', PLAN[key])
SYNC = {'attack-combined': PLAN['attack'], 'skill-snipe-combined': PLAN['skill-snipe']}
results = {}
for key, plan in {**PLAN, **SYNC}.items():
    act = mon['actions'][key]
    old = frames(load(key), act['frames'])
    new = [shift(f, dx) if dx else f for f, dx in zip(old, plan)]
    if key in PLAN:
        xs = [leftfoot(f) for f in new]
        print(key, '綠燈左腳', xs)
        assert all(abs(x - target) <= 1 for x in xs)
        assert max(abs(xs[i+1]-xs[i]) for i in range(len(xs)-1)) <= 1
        for i, f in enumerate(new, 1):
            bb = bbox(f)
            assert bb[0] >= 40 and 384 - bb[2] >= 40 and bb[1] >= 40 and bb[3] >= 373, (key, i, bb)
        print(key, '邊距最小', min(min(bbox(f)[0], 384-bbox(f)[2], bbox(f)[1]) for f in new))
    atlas = Image.new('RGBA', (old[0].width * len(new), 384), (0, 0, 0, 0))
    for i, fr in enumerate(new): atlas.alpha_composite(fr, (i * old[0].width, 0))
    save(act['atlas'], atlas); results[key] = atlas

if '左腳質心' not in mon.get('notes', ''):
    mon['notes'] += (' 2026-12-19 左腳質心(SDD+TDD):左腳=畫面右側前腳掌中心idle基準225.25;'
        '普攻逐格平移-1~+7、狙擊-3~+29(格6後座左偏拉回),組合同步,不變形不縮放。')
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)
prev = os.path.join(BASE, 'preview'); os.makedirs(prev, exist_ok=True)
for k, act in mon['actions'].items():
    fs = frames(load(k), act['frames'])
    dur = int(act['durationSec'] * 1000 / act['frames'])
    fs[0].save(os.path.join(prev, k + '.gif'), save_all=True, append_images=fs[1:], duration=dur, loop=0, disposal=2)

def half_uri(atlas):
    half = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()

html = open(os.path.expanduser('~/workspace/your_files/lava-check-07-v5.html')).read()
for key in list(PLAN) + list(SYNC):
    uri = half_uri(results[key])
    pat = re.compile(r'("lava-lava-archer-' + key + r'": ")[^"]+(")')
    for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
        s = open(path).read(); s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), s)
        if s2 != s: open(path, 'w').write(s2); print('assets', os.path.basename(path), key)
    act = mon['actions'][key]
    entry = json.dumps({"key": key, "label": act['name'], "frames": act['frames'],
                        "fw": results[key].width // act['frames'] // 2,
                        "dur": act['durationSec'], "src": uri}, ensure_ascii=False)
    html, n = re.subn(r'\{"key": "' + key + r'",.*?\}(?=, \{|\])', entry, html, flags=re.S)
    assert n == 1, (key, n)
outp = os.path.expanduser('~/workspace/your_files/lava-check-07-v6.html')
open(outp, 'w').write(html); print(outp, os.path.getsize(outp) // 1024, 'KB')
entries = re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"', html)
print('展示招數', len(entries))
for key, n, fw, b64 in entries:
    im = Image.open(io.BytesIO(base64.b64decode(b64))); im.load()
    assert im.width == int(n) * int(fw) and im.height == 192, (key, im.size)
print('展示逐支解碼切格驗證通過')
