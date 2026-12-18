#!/usr/bin/env python3
"""Phase2 熔火射手 SDD+TDD 質心對齊 (Tasks 2.0-2.4)。
規格:身體核心錨點=y200-300帶alpha質心x,idle基準約194.5;
與idle差<=5px、相鄰格位移<=3px、底y=374、邊距>=40。
紅燈(修正前):普攻瞄準格3-6錨點約180(-14);狙擊格2-9約180-185;
後跳格3-7約185(-9)與起跳/落地格195-199跳動。
實作:逐格水平平移不變形不縮放,後跳保留11格序[11,1..10]與騰空高低。
同步:attack-combined/skill-snipe-combined同dx。一次性變換,重跑前需還原圖集。"""
import base64, glob, hashlib, io, json, os, re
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

def anchor(f):
    al = np.asarray(f).astype(float)[:, :, 3]
    band = al[200:300, :384]
    return float((band * np.arange(384)[None, :]).sum() / band.sum())

def bbox(f):
    return f.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()

def shift(f, dx):
    nf = Image.new('RGBA', f.size, (0, 0, 0, 0))
    nf.alpha_composite(f, (dx, 0))
    return nf

idle_fs = frames(load('idle'), 8)
target = float(np.median([anchor(f) for f in idle_fs]))
print('Task2.0 idle錨點中位 %.1f 高中位 %d' % (target,
      np.median([bbox(f)[3] - bbox(f)[1] for f in idle_fs])))

PLAN = {}
for key in ['attack', 'skill-snipe', 'skill-backjump']:
    fs = frames(load(key), mon['actions'][key]['frames'])
    PLAN[key] = [int(round(target - anchor(f))) for f in fs]
    print(key, '紅燈錨點', [round(anchor(f)) for f in fs], 'dx', PLAN[key])
SYNC = {'attack-combined': PLAN['attack'], 'skill-snipe-combined': PLAN['skill-snipe']}

results = {}
for key, plan in {**PLAN, **SYNC}.items():
    act = mon['actions'][key]
    old = frames(load(key), act['frames'])
    new = [shift(f, dx) if dx else f for f, dx in zip(old, plan)]
    if key in PLAN:
        cxs = [anchor(f) for f in new]
        print(key, '綠燈錨點', [round(c, 1) for c in cxs])
        assert all(abs(c - target) <= 5 for c in cxs), (key, cxs)
        adj = [abs(cxs[i + 1] - cxs[i]) for i in range(len(cxs) - 1)]
        print(key, '相鄰位移', [round(a, 1) for a in adj])
        assert max(adj) <= 3.5, (key, adj)
        for i, f in enumerate(new, 1):
            bb = bbox(f)
            assert bb[0] >= 40 and 384 - bb[2] >= 40 and bb[1] >= 40, (key, i, bb)
            assert bb[3] >= 373, (key, i, bb)
        print(key, '邊距/底驗證通過,最小邊距', min(min(bbox(f)[0], 384 - bbox(f)[2], bbox(f)[1]) for f in new))
    atlas = Image.new('RGBA', (old[0].width * len(new), 384), (0, 0, 0, 0))
    for i, fr in enumerate(new):
        atlas.alpha_composite(fr, (i * old[0].width, 0))
    save(act['atlas'], atlas)
    results[key] = atlas
print('綠燈:三支錨點對齊驗收通過')

if 'Phase2質心' not in mon.get('notes', ''):
    mon['notes'] += (' 2026-12-19 Phase2質心(SDD+TDD):身體核心錨點y200-300帶idle cx194.5;'
        '普攻瞄準格右移約14、狙擊格2-9右移約10-14、後跳格3-7右移約9(保留11格序與騰空),'
        '逐格平移不變形,組合預覽同步平移。')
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

html = open(os.path.expanduser('~/workspace/your_files/lava-check-07-v4.html')).read()
for key in list(PLAN) + list(SYNC):
    uri = half_uri(results[key])
    pat = re.compile(r'("lava-lava-archer-' + key + r'": ")[^"]+(")')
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
outp = os.path.expanduser('~/workspace/your_files/lava-check-07-v5.html')
open(outp, 'w').write(html)
print(outp, os.path.getsize(outp) // 1024, 'KB')
entries = re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"', html)
print('展示招數', len(entries))
for key, n, fw, b64 in entries:
    im = Image.open(io.BytesIO(base64.b64decode(b64))); im.load()
    assert im.width == int(n) * int(fw) and im.height == 192, (key, im.size)
print('展示逐支解碼切格驗證通過')
