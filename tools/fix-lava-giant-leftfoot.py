#!/usr/bin/env python3
"""巨人普攻/擲岩 SDD+TDD:先大小一致(逐格雙腳掌總寬歸一idle中位100.5,
不受拳/岩球面積影響),再左腳(怪物左腳=畫面右側前腳)質心對齊idle222。
紅燈:普攻腳寬109-117左腳193.5-236.5;擲岩105-108左腳208-224。組合同步。一次性。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image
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

def feet(f):
    al = np.asarray(f)[:, :, 3] > 16
    cols = np.where(al[355:375, :].sum(0) > 2)[0]
    cl = []
    for c in cols:
        if cl and c - cl[-1][-1] <= 3: cl[-1].append(c)
        else: cl.append([c])
    cl = [x for x in cl if len(x) > 8][:2]
    assert len(cl) == 2, cl
    widths = [x[-1] - x[0] + 1 for x in cl]
    left_center = (cl[1][0] + cl[1][-1]) / 2  # 怪物左腳=畫面右側
    return sum(widths), left_center

def bbox(f):
    return f.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()

idle = [feet(f) for f in frames(load('idle'), 8)]
target_w = float(np.median([w for w, _ in idle]))
target_x = float(np.median([x for _, x in idle]))
print('idle腳寬中位', target_w, '左腳基準', target_x)

results = {}
for key in ['attack', 'skill-throw', 'skill-throw-combined']:
    act = mon['actions'][key]
    ofs = frames(load(key), act['frames'])
    fw = ofs[0].width
    # combined以動作版同格倍率/位移同步
    ref = frames(load('skill-throw' if 'combined' in key else key),
                 mon['actions']['skill-throw' if 'combined' in key else key]['frames'])
    scales, lefts = [], []
    for f in ref:
        w, x = feet(f); scales.append(target_w / w); lefts.append(x)
    print(key, '紅燈腳寬', [round(target_w / s) for s in scales],
          '倍率', [round(s, 3) for s in scales], '紅燈左腳', lefts)
    new = []
    for f, s, lf in zip(ofs, scales, lefts):
        nw, nh = round(fw * s), round(384 * s)
        sc = f.resize((nw, nh), Image.LANCZOS)
        nf = Image.new('RGBA', (fw, 384), (0, 0, 0, 0))
        nf.alpha_composite(sc, (round(target_x - lf * s), round(374 - 374 * s)))
        new.append(nf)
    if 'combined' not in key:
        ws = [feet(f)[0] for f in new]; xs = [feet(f)[1] for f in new]
        print(key, '綠燈腳寬', ws, '綠燈左腳', xs)
        assert all(abs(x - target_x) <= 1.5 for x in xs)
        assert max(ws) - min(ws) <= 3
        for i, f in enumerate(new, 1):
            bb = bbox(f)
            print(key, i, 'bbox', bb, '邊距左/右/上', bb[0], 384 - bb[2], bb[1])
            assert bb[3] >= 372 and bb[0] >= 40 and bb[1] >= 40
    atlas = Image.new('RGBA', (fw * len(new), 384), (0, 0, 0, 0))
    for i, fr in enumerate(new):
        atlas.alpha_composite(fr, (i * fw, 0))
    save(act['atlas'], atlas); results[key] = atlas

if '左腳質心' not in mon.get('notes', ''):
    mon['notes'] += (' 2026-12-19 普攻擲岩左腳質心(SDD+TDD):先逐格雙腳掌總寬歸一idle100.5大小一致'
        '(普攻倍率0.86-0.92/擲岩0.93-0.96),再怪物左腳(畫面右側)對齊idle基準222,擲岩組合同步、投射物不動;'
        '拳/岩球伸展格右邊距低於40,左腳對齊優先取捨。')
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

html = open(os.path.expanduser('~/workspace/your_files/lava-check-09-v3.html')).read()
for key in results:
    uri = half_uri(results[key])
    pat = re.compile(r'("lava-lava-giant-' + key + r'": ")[^"]+(")')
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
outp = os.path.expanduser('~/workspace/your_files/lava-check-09-v4.html')
open(outp, 'w').write(html); print(outp, os.path.getsize(outp) // 1024, 'KB')
entries = re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"', html)
print('展示招數', len(entries))
for key, n, fw, b64 in entries:
    im = Image.open(io.BytesIO(base64.b64decode(b64))); im.load()
    assert im.width == int(n) * int(fw) and im.height == 192, (key, im.size)
print('展示逐支解碼切格驗證通過')
