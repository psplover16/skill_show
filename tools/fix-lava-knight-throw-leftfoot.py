#!/usr/bin/env python3
"""騎士熔槍投擲 SDD+TDD:先大小一致(逐格alpha面積歸一中位,倍率0.97-1.03,
支點左腳/底),再左腳質心對齊idle基準211.5(左腳=畫面右側前腳掌中心)。
紅燈:面積13414-15157差13%;左腳215-224(idle211.5)。組合同步。一次性變換。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-obsidian-knight')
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
    c = [x for x in cl if len(x) > 8][-1]
    return (c[0] + c[-1]) / 2

def bbox(f):
    return f.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()

def area(f):
    return int((np.asarray(f)[:, :, 3] > 16).sum())

target = float(np.median([leftfoot(f) for f in frames(load('idle'), 8)]))
print('idle左腳基準', target)
old = frames(load('skill-throw'), 12)
areas = [area(f) for f in old]
med = float(np.median(areas))
scales = [float(np.sqrt(med / a)) for a in areas]
print('紅燈面積', areas, '中位', med, '倍率', [round(s, 3) for s in scales])
print('紅燈左腳', [leftfoot(f) for f in old])

def transform(f, s, fw):
    # scale about (leftfoot,374), then shift leftfoot to target (scaled coords for combined)
    lf = leftfoot(f) if fw == 384 else leftfoot(f.crop((0, 0, 384, 384)))
    nw, nh = round(fw * s), round(384 * s)
    sc = f.resize((nw, nh), Image.LANCZOS)
    nf = Image.new('RGBA', (fw, 384), (0, 0, 0, 0))
    dx = round(target - lf * s)
    dy = round(374 - 374 * s)
    nf.alpha_composite(sc, (dx, dy))
    return nf

results = {}
for key in ['skill-throw', 'skill-throw-combined']:
    act = mon['actions'][key]
    ofs = frames(load(key), act['frames'])
    fw = ofs[0].width
    new = [transform(f, s, fw) for f, s in zip(ofs, scales)]
    if key == 'skill-throw':
        xs = [leftfoot(f) for f in new]
        ars = [area(f) for f in new]
        print('綠燈左腳', xs)
        print('綠燈面積', ars, '最大/最小', round(max(ars) / min(ars), 3))
        assert all(abs(x - target) <= 1.5 for x in xs)
        assert max(ars) / min(ars) <= 1.06
        for i, f in enumerate(new, 1):
            bb = bbox(f)
            print(i, 'bbox', bb, '邊距左/右/上', bb[0], 384 - bb[2], bb[1])
            assert bb[3] >= 373 and bb[0] >= 40 and bb[1] >= 40
    atlas = Image.new('RGBA', (fw * len(new), 384), (0, 0, 0, 0))
    for i, fr in enumerate(new):
        atlas.alpha_composite(fr, (i * fw, 0))
    save(act['atlas'], atlas); results[key] = atlas

if '熔槍左腳質心' not in mon.get('notes', ''):
    mon['notes'] += (' 2026-12-19 熔槍左腳質心(SDD+TDD):先逐格面積歸一大小一致(倍率0.97-1.03),'
        '再左腳(畫面右側前腳掌)對齊idle基準211.5,組合同步。')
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

html = open(os.path.expanduser('~/workspace/your_files/lava-check-08-v4.html')).read()
for key in results:
    uri = half_uri(results[key])
    pat = re.compile(r'("lava-lava-obsidian-knight-' + key + r'": ")[^"]+(")')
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
outp = os.path.expanduser('~/workspace/your_files/lava-check-08-v5.html')
open(outp, 'w').write(html); print(outp, os.path.getsize(outp) // 1024, 'KB')
entries = re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"', html)
print('展示招數', len(entries))
for key, n, fw, b64 in entries:
    im = Image.open(io.BytesIO(base64.b64decode(b64))); im.load()
    assert im.width == int(n) * int(fw) and im.height == 192, (key, im.size)
print('展示逐支解碼切格驗證通過')
