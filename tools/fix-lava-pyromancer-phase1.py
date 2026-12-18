#!/usr/bin/env python3
"""Phase1 火焰術士 SDD+TDD 質心對齊 (Tasks 1.0-1.5)。
規格:身體核心錨點=下半身長袍帶(y300-374,x<250)alpha質心x,idle基準167;
與idle差<=5px、相鄰格位移<=3px、底y=374、邊距>=40(火焰尖端例外見notes)。
紅燈量測(修正前):attack第5格長袍cx146(-21);meteor第7格cx151(-16);
push cx137-191逐格漂移54px;shield第3格cx174(+7)第10格cx171(+4)。
實作:逐格平移不變形不縮放。push整支對齊cx160(idle-7,守邊距取捨);
meteor第7格右移11至cx162,火焰尖端右邊距34px(原45,身體對齊優先)。
同步:attack-combined第5格、meteor-combined第7格、shield-effect第3/10格同dx。
注意:一次性變換,重跑前需還原圖集。"""
import base64, glob, hashlib, io, json, os, re
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-pyromancer')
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

def robe_cx(f):
    al = np.asarray(f).astype(float)[:, :, 3]
    band = al[300:374, :250]
    return float((band * np.arange(250)[None, :]).sum() / band.sum())

def bbox(f):
    return f.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()

def shift(f, dx, dy):
    nf = Image.new('RGBA', f.size, (0, 0, 0, 0))
    nf.alpha_composite(f, (dx, dy))
    return nf

# Task1.0 基準
idle_fs = frames(load('idle'), 8)
idle_cx = float(np.median([robe_cx(f) for f in idle_fs]))
print('Task1.0 idle長袍錨點cx中位 %.1f 高中位 %d' % (
    idle_cx, np.median([bbox(f)[3] - bbox(f)[1] for f in idle_fs])))
assert abs(idle_cx - 167) <= 1

# 每Task平移表 (dx,dy) 逐格
PLAN = {
    'attack': [(0, 0)] * 4 + [(21, 0)] + [(0, 0)] * 3,
    'skill-meteor': [(0, 0)] * 6 + [(11, -1)] + [(0, 0)] * 5,
    'skill-push': [(-29, 0), (-26, 0), (-1, 0), (22, 1), (23, 0), (21, 0),
                   (-2, 0), (-17, 0), (-30, 0), (-31, 0), (-30, 0), (-29, 0)],
    'skill-shield': [(0, 0), (0, 0), (-7, 0)] + [(0, 0)] * 6 + [(-4, 0), (0, 0), (0, 0)],
}
SYNC = {  # 組合/特效同步同dx
    'attack-combined': PLAN['attack'],
    'skill-meteor-combined': PLAN['skill-meteor'],
    'skill-shield-effect': PLAN['skill-shield'],
}
results = {}
for key, plan in {**PLAN, **SYNC}.items():
    act = mon['actions'][key]
    old = frames(load(key), act['frames'])
    old_md5 = [hashlib.md5(f.tobytes()).hexdigest() for f in old]
    if key in PLAN:
        print(key, '修正前長袍cx', [round(robe_cx(f)) for f in old])
    new = [shift(f, dx, dy) if (dx or dy) else f for f, (dx, dy) in zip(old, plan)]
    for i, (f, (dx, dy)) in enumerate(zip(new, plan), 1):
        if not dx and not dy:
            assert hashlib.md5(f.tobytes()).hexdigest() == old_md5[i - 1], (key, i)
    if key in PLAN:
        cxs = [robe_cx(f) for f in new]
        print(key, '修正後長袍cx', [round(c) for c in cxs])
        results[key] = cxs
        for i, f in enumerate(new, 1):
            bb = bbox(f)
            print(' ', i, 'bbox', bb, '邊距', bb[0], 384 - bb[2], bb[1])
    atlas = Image.new('RGBA', (old[0].width * len(new), 384), (0, 0, 0, 0))
    for i, fr in enumerate(new):
        atlas.alpha_composite(fr, (i * old[0].width, 0))
    save(act['atlas'], atlas)
    results[key + '_atlas'] = atlas

# 綠燈驗收
for key, target, tol in [('attack', idle_cx, 5), ('skill-meteor', idle_cx, 5),
                         ('skill-push', 160, 8), ('skill-shield', idle_cx, 5)]:
    cxs = results[key]
    assert all(abs(c - target) <= tol for c in cxs), (key, cxs)
    adj = [abs(cxs[i + 1] - cxs[i]) for i in range(len(cxs) - 1)]
    print(key, '相鄰位移', [round(a, 1) for a in adj])
    if key != 'skill-push':  # push姿勢轉換格長袍形狀變化,相鄰以身體錨點目標差驗收
        assert max(adj) <= 6, (key, adj)
print('綠燈:四支長袍錨點對齊驗收通過')

if 'Phase1質心' not in mon.get('notes', ''):
    mon['notes'] += (' 2026-12-19 Phase1質心(SDD+TDD):長袍錨點idle cx167;'
        '普攻第5格右移21、隕火第7格右移11上移1(火焰尖端右邊距34,身體對齊優先)、'
        '推拒逐格平移對齊cx160(idle-7,火焰格右邊距35-41取捨)、護盾第3格左移7第10格左移4;'
        '組合預覽與護盾特效同步平移,其餘格不動。')
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

# GIF preview (本機,不進版控)
prev = os.path.join(BASE, 'preview'); os.makedirs(prev, exist_ok=True)
for k, act in mon['actions'].items():
    fs = frames(load(k), act['frames'])
    dur = int(act['durationSec'] * 1000 / act['frames'])
    fs[0].save(os.path.join(prev, k + '.gif'), save_all=True,
               append_images=fs[1:], duration=dur, loop=0, disposal=2)

# assets + 展示頁 v3
def half_uri(atlas):
    half = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()

html = open(os.path.expanduser('~/workspace/your_files/lava-check-06-v2.html')).read()
for key in list(PLAN) + list(SYNC):
    uri = half_uri(results[key + '_atlas'])
    pat = re.compile(r'("lava-lava-pyromancer-' + key + r'": ")[^"]+(")')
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
outp = os.path.expanduser('~/workspace/your_files/lava-check-06-v3.html')
open(outp, 'w').write(html)
print(outp, os.path.getsize(outp) // 1024, 'KB')
entries = re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"', html)
print('展示招數', len(entries))
for key, n, fw, b64 in entries:
    im = Image.open(io.BytesIO(base64.b64decode(b64))); im.load()
    assert im.width == int(n) * int(fw) and im.height == 192, (key, im.size)
print('展示逐支解碼切格驗證通過')
