#!/usr/bin/env python3
"""熔岩衛士質心對齊 (2026-12-19 Lin):
普攻投擲/連擲/熔岩牆施法/岩盾格擋身體被武器/盾伸展推走 (alpha 質量錨點假固定)。
修正: 以 idle 身體 (頭軀幹腿盾全區) 模板比對逐格量身體偏移 dx,
逐格平移回 idle 身體位置 (衛士不移動, 身體核心錨點固定 x=192 底 y=373);
對齊後連擲釋放格右伸展超出邊距40, 以最大伸展為基底整隻單一縮放
(全部動作同倍率, 身體大小一致不忽大忽小)。產單頁展示 v3。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-guardian')
mon = json.load(open(os.path.join(BASE, 'monster.json')))
ANCHOR_X, BOTTOM, MARGIN = 192, 373, 40
TARGETS = ['attack', 'skill-barrage', 'skill-wall', 'skill-block']

def load(key):
    a = mon['actions'][key]
    return Image.open(io.BytesIO(base64.b64decode(
        open(os.path.join(BASE, a['atlas'] + '.b64')).read()))).convert('RGBA')

def save(key, im):
    a = mon['actions'][key]
    q = im.quantize(colors=256, method=Image.FASTOCTREE)
    buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
    open(os.path.join(BASE, a['atlas'] + '.b64'), 'w').write(
        base64.b64encode(buf.getvalue()).decode())

def frame(im, i, n):
    fw = im.width // n
    return im.crop((i * fw, 0, (i + 1) * fw, 384)), fw

# idle 身體模板 (全區 x130-245 y140-374)
ia = np.array(frame(load('idle'), 0, 8)[0])[:, :, 3] > 16
tpl = ia[140:374, 130:245]

def body_dx(fr):
    a = np.array(fr)[:, :, 3] > 16
    best = None
    for dx in range(-70, 71):
        sub = a[140:374, 130 + dx:245 + dx]
        score = (sub & tpl).sum() - 0.5 * (sub ^ tpl).sum()
        if best is None or score > best[0]:
            best = (score, dx)
    return best[1]

# 量四支身體偏移與對齊後伸展
shifts, max_rel = {}, 0
for k in TARGETS:
    a = mon['actions'][k]; im = load(k); dxs = []
    for i in range(a['frames']):
        fr, fw = frame(im, i, a['frames'])
        dx = body_dx(fr); dxs.append(dx)
        ys, xs = np.where(np.array(fr)[:, :, 3] > 16)
        max_rel = max(max_rel, (xs.max() - dx) - ANCHOR_X,
                      ANCHOR_X - (xs.min() - dx))
    shifts[k] = dxs
    print(k, '身體偏移dx', dxs)
g = min(1.0, (ANCHOR_X - MARGIN) / max_rel)
print(f'對齊後最大錨點伸展={max_rel} 整隻單一縮放g={g:.4f}')

# 全部動作同倍率: 座標變換 p -> anchor + (p+shift-anchor)*g
changed = {}
for k, a in mon['actions'].items():
    im = load(k); n = a['frames']; fw = im.width // n
    base_k = re.sub(r'-(combined)$', '', k)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for i in range(n):
        fr, _ = frame(im, i, n)
        shift = -shifts[base_k][i] if base_k in shifts and i < len(shifts[base_k]) else 0
        small = fr.resize((max(1, round(fw * g)), max(1, round(384 * g))),
                          Image.LANCZOS)
        dx = round(ANCHOR_X + (shift - ANCHOR_X) * g)
        dy = round(BOTTOM - BOTTOM * g)
        out.alpha_composite(small, (i * fw + dx, dy))
    save(k, out); changed[k] = out

# 驗證: 四支身體偏移歸零 (模板換縮放後 idle), 邊距>=40, 底對齊
ia = np.array(frame(changed['idle'], 0, 8)[0])[:, :, 3] > 16
tpl = ia[140:374, 130:245]
print('--- 驗證 ---')
for k in TARGETS:
    a = mon['actions'][k]; im = changed[k]; dxs, margins, bots = [], [], []
    for i in range(a['frames']):
        fr, fw = frame(im, i, a['frames'])
        dxs.append(body_dx(fr))
        ys, xs = np.where(np.array(fr)[:, :, 3] > 16)
        margins.append(min(xs.min(), 383 - xs.max(), ys.min()))
        bots.append(int(ys.max()))
    print(k, '修正後身體dx', dxs, '最小邊距', min(margins), '底', min(bots), max(bots))
    assert max(abs(d) for d in dxs) <= 5, (k, dxs)
    assert min(margins) >= 40, (k, margins)

# assets 同步
for key, im in changed.items():
    half = im.resize((im.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
    uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    pat = re.compile(r'("lava-lava-guardian-' + key + r'": ")[^"]+(")')
    for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
        s = open(path).read(); s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), s)
        if s2 != s:
            open(path, 'w').write(s2); print('assets', key, os.path.basename(path))

mon['notes'] = mon.get('notes', '') + (
    f' 2026-12-19 質心對齊:普攻投擲/連擲/熔岩牆施法/岩盾格擋以idle身體模板'
    f'逐格平移回固定身體位置(衛士不移動,錨點x=192底y=373),'
    f'最大伸展基底整隻單一縮放g={g:.3f}邊距>=40,全部動作同倍率。')
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'),
          ensure_ascii=False, indent=2)

# 單頁展示 v3
actions = []
for k, act in mon['actions'].items():
    atlas = load(k); img = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, 'WEBP', quality=85)
    actions.append(dict(key=k, label=act['name'], frames=act['frames'],
                        fw=img.width // act['frames'], dur=act['durationSec'],
                        src='data:image/webp;base64,' +
                            base64.b64encode(buf.getvalue()).decode()))
for act in actions:
    im = Image.open(io.BytesIO(base64.b64decode(act['src'].split(',', 1)[1])))
    im.load()
    assert im.width == act['fw'] * act['frames'] and im.height == 192, act['key']
print(f"展示驗證: {len(actions)} 招全部可解碼切格正確")
tmpl = open(os.path.expanduser('~/workspace/your_files/lava-check-05-v2.html')).read()
data_js = [dict(name=mon['name'], tier='中等', points=mon['points'], actions=actions)]
html = re.sub(r'const DATA=.*?;const app',
              'const DATA=' + json.dumps(data_js, ensure_ascii=False) + ';const app',
              tmpl, flags=re.S)
out_html = os.path.expanduser('~/workspace/your_files/lava-check-05-v3.html')
open(out_html, 'w').write(html)
print(out_html, os.path.getsize(out_html) // 1024, 'KB')
