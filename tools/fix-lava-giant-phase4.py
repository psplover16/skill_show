#!/usr/bin/env python3
"""Phase4 熔岩巨人 SDD+TDD 質心對齊 (Tasks 4.0-4.3)。
規格:身體核心錨點=胸口熔核最大亮斑cx,idle基準205.5;與idle差<=5px、相鄰<=3px、底373-375。
紅燈:普攻熔核195-224(第3格+18、第5格-10);擲岩174-227(第7格-31、第9/10格+21)。
實作:逐格水平平移不變形不縮放;擲岩組合預覽同步同dx,投射物版不動。
取捨:擲岩第7格釋放格身體拉回錨點後岩球右邊距9px(原40),身體對齊優先;
普攻第6格右邊距40守住。一次性變換,重跑前需還原圖集。"""
import base64, glob, hashlib, io, json, os, re
import numpy as np
from PIL import Image
from scipy import ndimage
ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-giant')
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

def anchor(f):
    a = np.asarray(f).astype(int)
    r, g, b, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    m = (r > 220) & (g > 170) & (b < 110) & (al > 16)
    m[:150, :] = False; m[300:, :] = False; m[:, :100] = False; m[:, 280:] = False
    lab, num = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, num + 1))
    ys, xs = np.where(lab == int(np.argmax(sizes)) + 1)
    return float(xs.mean())

def bbox(f):
    return f.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()

def shift(f, dx):
    nf = Image.new('RGBA', f.size, (0, 0, 0, 0))
    nf.alpha_composite(f, (dx, 0))
    return nf

idle_fs = frames(load('idle'), 8)
target = float(np.median([anchor(f) for f in idle_fs]))
print('Task4.0 idle熔核錨點中位 %.1f 高中位 %d' % (target,
      np.median([bbox(f)[3] - bbox(f)[1] for f in idle_fs])))
assert abs(target - 205.5) <= 1

PLAN = {}
for key in ['attack', 'skill-throw']:
    fs = frames(load(key), mon['actions'][key]['frames'])
    PLAN[key] = [int(round(target - anchor(f))) for f in fs]
    print(key, '紅燈錨點', [round(anchor(f)) for f in fs], 'dx', PLAN[key])
SYNC = {'skill-throw-combined': PLAN['skill-throw']}

results = {}
for key, plan in {**PLAN, **SYNC}.items():
    act = mon['actions'][key]
    old = frames(load(key), act['frames'])
    new = [shift(f, dx) if dx else f for f, dx in zip(old, plan)]
    if key in PLAN:
        cxs = [anchor(f) for f in new]
        print(key, '修正後錨點', [round(c) for c in cxs])
        assert all(abs(c - target) <= 5 for c in cxs), (key, cxs)
        adj = [abs(cxs[i + 1] - cxs[i]) for i in range(len(cxs) - 1)]
        print(key, '相鄰位移', [round(a, 1) for a in adj])
        assert max(adj) <= 3, (key, adj)
        for i, f in enumerate(new, 1):
            bb = bbox(f)
            print(' ', i, 'bbox', bb, '邊距左/右/上', bb[0], 384 - bb[2], bb[1])
            assert bb[3] in (373, 374, 375) and bb[0] >= 40 and bb[1] >= 40
    atlas = Image.new('RGBA', (old[0].width * len(new), 384), (0, 0, 0, 0))
    for i, fr in enumerate(new):
        atlas.alpha_composite(fr, (i * old[0].width, 0))
    save(act['atlas'], atlas)
    results[key + '_atlas'] = atlas
print('綠燈:兩支身體核心錨點對齊驗收通過')

if 'Phase4質心' not in mon.get('notes', ''):
    mon['notes'] += (' 2026-12-19 Phase4質心(SDD+TDD):身體核心錨點=胸口熔核亮斑cx idle205.5;'
        '普攻熔岩重拳/擲岩逐格水平平移對齊,相鄰位移<=3,擲岩組合預覽同步、投射物版不動;'
        '擲岩第7格釋放格身體拉回後岩球右邊距9px,身體對齊優先取捨。')
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

prev = os.path.join(BASE, 'preview'); os.makedirs(prev, exist_ok=True)
for k, act in mon['actions'].items():
    fs = frames(load(k), act['frames'])
    dur = int(act['durationSec'] * 1000 / act['frames'])
    fs[0].save(os.path.join(prev, k + '.gif'), save_all=True,
               append_images=fs[1:], duration=dur, loop=0, disposal=2)

def half_uri(atlas):
    half = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()

html = open(os.path.expanduser('~/workspace/your_files/lava-check-09-v2.html')).read()
for key in list(PLAN) + list(SYNC):
    uri = half_uri(results[key + '_atlas'])
    pat = re.compile(r'("lava-lava-giant-' + key + r'": ")[^"]+(")')
    for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
        s = open(path).read(); s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), s)
        if s2 != s:
            open(path, 'w').write(s2); print('assets', os.path.basename(path), key)
    act = mon['actions'][key]
    entry = json.dumps({"key": key, "label": act['name'], "frames": act['frames'],
                        "fw": results[key + '_atlas'].width // act['frames'] // 2,
                        "dur": act['durationSec'], "src": uri}, ensure_ascii=False)
    html, n = re.subn(r'\{"key": "' + key + r'",.*?\}(?=, \{|\])', entry, html, flags=re.S)
    assert n == 1, (key, n)
outp = os.path.expanduser('~/workspace/your_files/lava-check-09-v3.html')
open(outp, 'w').write(html)
print(outp, os.path.getsize(outp) // 1024, 'KB')
entries = re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"', html)
print('展示招數', len(entries))
for key, n, fw, b64 in entries:
    im = Image.open(io.BytesIO(base64.b64decode(b64))); im.load()
    assert im.width == int(n) * int(fw) and im.height == 192, (key, im.size)
print('展示逐支解碼切格驗證通過')
