#!/usr/bin/env python3
"""Phase3 黑曜騎士 SDD+TDD 質心對齊 (Tasks 3.0-3.5)。
規格:身體核心錨點=y260-340帶、x<260 alpha質心x(排除槍尖伸展),idle基準183;
與idle差<=5px、相鄰格位移<=3px、底y=374、邊距>=40(槍尖格例外見notes)。
紅燈(修正前):普攻錨點158-192(第5格-25);衝鋒163-193(第8/9格-20,第3/6格+10);
熔槍166-187(第5-7格-14~-17)。第5/7格衝鋒右側光點已清除不得復活。
實作:逐格水平平移不變形不縮放;熔槍組合預覽同步同dx。
取捨:普攻第5/6格槍尖右邊距33/32、熔槍第5/7格28/28,身體對齊優先(比照Phase1)。
一次性變換,重跑前需還原圖集。"""
import base64, glob, hashlib, io, json, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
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

def anchor(f):
    al = np.asarray(f).astype(float)[:, :, 3]
    band = al[260:340, :260]
    return float((band * np.arange(260)[None, :]).sum() / band.sum())

def bbox(f):
    return f.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()

def shift(f, dx):
    nf = Image.new('RGBA', f.size, (0, 0, 0, 0))
    nf.alpha_composite(f, (dx, 0))
    return nf

idle_fs = frames(load('idle'), 8)
target = float(np.median([anchor(f) for f in idle_fs]))
print('Task3.0 idle錨點中位 %.1f 高中位 %d' % (target,
      np.median([bbox(f)[3] - bbox(f)[1] for f in idle_fs])))
assert abs(target - 183) <= 1

PLAN = {}
for key in ['attack', 'skill-charge', 'skill-throw']:
    fs = frames(load(key), mon['actions'][key]['frames'])
    PLAN[key] = [int(round(target - anchor(f))) for f in fs]
    print(key, '紅燈錨點', [round(anchor(f)) for f in fs], 'dx', PLAN[key])
SYNC = {'skill-throw-combined': PLAN['skill-throw']}

results = {}
for key, plan in {**PLAN, **SYNC}.items():
    act = mon['actions'][key]
    old = frames(load(key), act['frames'])
    old_md5 = [hashlib.md5(f.tobytes()).hexdigest() for f in old]
    new = [shift(f, dx) if dx else f for f, dx in zip(old, plan)]
    for i, (f, dx) in enumerate(zip(new, plan), 1):
        if not dx:
            assert hashlib.md5(f.tobytes()).hexdigest() == old_md5[i - 1], (key, i)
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
            assert bb[3] in (374, 375) and bb[0] >= 40 and bb[1] >= 40
    atlas = Image.new('RGBA', (old[0].width * len(new), 384), (0, 0, 0, 0))
    for i, fr in enumerate(new):
        atlas.alpha_composite(fr, (i * old[0].width, 0))
    save(act['atlas'], atlas)
    results[key + '_atlas'] = atlas
print('綠燈:三支身體核心錨點對齊驗收通過')

if 'Phase3質心' not in mon.get('notes', ''):
    mon['notes'] += (' 2026-12-19 Phase3質心(SDD+TDD):身體核心錨點y260-340帶x<260 idle cx183;'
        '普攻/黑曜衝鋒/熔槍投擲逐格水平平移對齊,相鄰位移<=3,組合預覽同步;'
        '槍尖格右邊距普攻第5/6格33/32、熔槍第5/7格28/28,身體對齊優先取捨;'
        '衝鋒第5/7格光點清除狀態保留。')
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

prev = os.path.join(BASE, 'preview'); os.makedirs(prev, exist_ok=True)
for k, act in mon['actions'].items():
    fs = frames(load(k), act['frames'])
    dur = int(act['durationSec'] * 1000 / act['frames'])
    fs[0].save(os.path.join(prev, k + '.gif'), save_all=True,
               append_images=fs[1:], duration=dur, loop=0, disposal=2)

# Task3.1/3.3 衝鋒逐格圖(修正後,全中文,青線=錨點183)
font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 30)
title_f = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 36)
fs = frames(results['skill-charge_atlas'], 12)
sheet = Image.new('RGB', (384 * 4, 70 + 450 * 3), (35, 40, 55))
d = ImageDraw.Draw(sheet)
d.text((20, 15), '黑曜騎士 技能 黑曜衝鋒（質心對齊，青線＝身體錨點）', font=title_f, fill=(255, 220, 0))
for i, f in enumerate(fs):
    x, y = (i % 4) * 384, 70 + (i // 4) * 450
    sheet.paste(f, (x, y), f)
    d.line([(x + 183, y), (x + 183, y + 384)], fill=(0, 255, 255), width=2)
    d.text((x + 150, y + 395), '第%d格' % (i + 1), font=font, fill=(255, 220, 0))
out_sheet = os.path.expanduser('~/workspace/your_files/lava-knight-charge-frames-v3.jpg')
sheet.save(out_sheet, quality=90)
print(out_sheet, os.path.getsize(out_sheet) // 1024, 'KB')

def half_uri(atlas):
    half = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
    return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()

html = open(os.path.expanduser('~/workspace/your_files/lava-check-08-v3.html')).read()
for key in list(PLAN) + list(SYNC):
    uri = half_uri(results[key + '_atlas'])
    pat = re.compile(r'("lava-lava-obsidian-knight-' + key + r'": ")[^"]+(")')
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
outp = os.path.expanduser('~/workspace/your_files/lava-check-08-v4.html')
open(outp, 'w').write(html)
print(outp, os.path.getsize(outp) // 1024, 'KB')
entries = re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"', html)
print('展示招數', len(entries))
for key, n, fw, b64 in entries:
    im = Image.open(io.BytesIO(base64.b64decode(b64))); im.load()
    assert im.width == int(n) * int(fw) and im.height == 192, (key, im.size)
print('展示逐支解碼切格驗證通過')
