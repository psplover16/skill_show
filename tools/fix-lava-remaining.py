#!/usr/bin/env python3
"""熔岩其餘怪物標準修正 (2026-12-19 Lin: 先修):
step1 高度統一: 每支角色動作整支等比歸一 (身體高中位對齊 idle,
  衝鋒/滑翔等姿勢性變矮設上限豁免),
  再以最大寬高為基底單一縮放, 邊距>=40 (計算目標42)。
step2 質心: 身體核心錨點 (alpha 質量 5%-95% 區間中心, 不被武器/特效伸展推走)
  對齊格子中間下面 x=192, 底 y=373 (飛行蝙蝠保留懸停底高)。
投射物/特效跟隨對應角色動作倍率; 組合預覽跟隨角色倍率不裁切 (寬畫布例外);
死亡用 idle 倍率、內容框置中。
用法: fix-lava-remaining.py <slug> <展示編號>
"""
import base64, io, json, math, os, re, statistics, sys
from PIL import Image
import numpy as np

ROOT = os.path.join(os.path.dirname(__file__), '..')
MARGIN, ANCHOR_X, BOTTOM = 42, 192, 373
slug, check_no = sys.argv[1], sys.argv[2]
BASE = os.path.join(ROOT, 'families/lava', slug)
mon = json.load(open(os.path.join(BASE, 'monster.json')))

def load(key):
    a = mon['actions'][key]
    return Image.open(io.BytesIO(base64.b64decode(
        open(os.path.join(BASE, a['atlas'] + '.b64')).read()))).convert('RGBA')

def frames(im, n):
    fw = im.width // n
    return [im.crop((i * fw, 0, (i + 1) * fw, 384)) for i in range(n)], fw

def stats(fr):
    a = np.array(fr)[:, :, 3]
    ys, xs = np.where(a > 16)
    if len(xs) == 0:
        return None
    w = a[ys, xs].astype(float)
    order = np.argsort(xs); xs_s = xs[order]
    cw = np.cumsum(w[order]); cw = cw / cw[-1]
    p5 = float(xs_s[np.searchsorted(cw, 0.05)])
    p95 = float(xs_s[np.searchsorted(cw, 0.95)])
    return dict(x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()), y1=int(ys.max()),
                w=int(xs.max() - xs.min() + 1), h=int(ys.max() - ys.min() + 1),
                area=int((a > 16).sum()), anchor=(p5 + p95) / 2)

def save(key, frs, fw=384):
    a = mon['actions'][key]
    atlas = Image.new('RGBA', (fw * len(frs), 384), (0, 0, 0, 0))
    for i, fr in enumerate(frs):
        atlas.alpha_composite(fr, (i * fw, 0))
    q = atlas.quantize(colors=256, method=Image.FASTOCTREE)
    buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
    open(os.path.join(BASE, a['atlas'] + '.b64'), 'w').write(
        base64.b64encode(buf.getvalue()).decode())
    return atlas

def is_char(k):
    return not any(s in k for s in ['projectile', 'effect', 'combined', 'warning', 'debris']) \
        and k not in ('death', 'form-death', 'move')

# ---- 載入 ----
data = {}
for k, a in mon['actions'].items():
    frs, fw = frames(load(k), a['frames'])
    data[k] = dict(frs=frs, fw=fw, sts=[stats(f) for f in frs])

if slug == 'lava-effects':
    factor = {}
    for k in mon['actions']:
        sts = [s for s in data[k]['sts'] if s]
        max_ext = max(max(s['anchor'] - s['x0'], s['x1'] - s['anchor']) for s in sts)
        med_bot = statistics.median([s['y1'] for s in sts])
        target_bot = BOTTOM if med_bot > 350 else med_bot
        max_h = max(s['h'] + (target_bot - med_bot) + (s['y1'] - med_bot) for s in sts)
        factor[k] = min(1.0, (ANCHOR_X - MARGIN) / max_ext, (target_bot - MARGIN) / max_h)
        print(k, '特效倍率', round(factor[k], 3))
    g = 1.0
else:
    char = [k for k in mon['actions'] if is_char(k)]
    idle_h = statistics.median([s['h'] for s in data['idle']['sts'] if s])
    idle_a = statistics.median([s['area'] for s in data['idle']['sts'] if s])
    norm = {}
    for k in char:
        sts = [s for s in data[k]['sts'] if s]
        med_h = statistics.median([s['h'] for s in sts])
        med_a = statistics.median([s['area'] for s in sts])
        f = idle_h / med_h
        cap = 1.22
        if 'charge' in k or k in ('move-b',) and slug == 'lava-bat':
            cap = 1.15
        if slug == 'lava-bat' and k == 'move-b':
            f = 1.0  # 滑翔姿勢性變矮豁免, 翼展已滿
        if k == 'skill-push':
            cap = 1.20
        norm[k] = min(max(f, 0.90), cap)
        print(f'{k:22s} medH={med_h:5.0f} 高度歸一倍率={norm[k]:.3f}')
    # 最大寬高基底: 以錨點左右伸展與高度定單一縮放
    max_ext = max(max(s['anchor'] - s['x0'], s['x1'] - s['anchor']) * norm[k]
                  for k in char for s in data[k]['sts'] if s)
    max_h = max(s['h'] * norm[k] for k in char for s in data[k]['sts'] if s)
    g = min((ANCHOR_X - MARGIN) / max_ext, (BOTTOM - MARGIN) / max_h, 1.0)
    print(f'歸一後最大錨點伸展={max_ext:.1f} 最大高={max_h:.1f} 基底單一縮放g={g:.4f} 最終idle高約{idle_h*g:.0f}')
    factor = {k: norm[k] * g for k in char}
    for k in mon['actions']:
        if k in factor:
            continue
        if k in ('death', 'form-death', 'move'):
            factor[k] = factor['idle'] if k != 'move' else factor['move-a']
            continue
        # 投射物/特效/組合: 對應角色動作 (去後綴, 找不到用 idle)
        base_k = re.sub(r'-(projectile|effect|combined|warning|debris)$', '', k)
        if base_k not in factor:
            base_k = 'idle'
        factor[k] = factor[base_k]

# 蝙蝠懸停底高: idle 底中位
idle_bot = statistics.median([s['y1'] for s in data['idle']['sts'] if s]) if 'idle' in data else BOTTOM
for k in mon['actions']:
    if 'combined' in k:
        sts = [s for s in data[k]['sts'] if s]
        fw = data[k]['fw']
        cap = min((fw - 20) / max(s['w'] for s in sts), (384 - 20) / max(s['h'] for s in sts))
        factor[k] = min(factor[k], cap)
results = {}
for k, a in mon['actions'].items():
    if k == 'move':
        continue
    frs, fw, sts = data[k]['frs'], data[k]['fw'], data[k]['sts']
    f = factor[k]
    med_bot = statistics.median([s['y1'] for s in sts if s]) if any(sts) else BOTTOM
    out = []
    for fr, st in zip(frs, sts):
        canvas = Image.new('RGBA', (fw, 384), (0, 0, 0, 0))
        if st is None:
            out.append(canvas); continue
        small = fr.resize((max(1, round(fw * f)), max(1, round(384 * f))), Image.LANCZOS)
        if 'combined' in k:
            # 以首格角色錨點對齊 192 (後續格錨點被投射物軌跡拉偏不可用)
            dx = round(ANCHOR_X - sts[0]['anchor'] * f)
            dy = round((idle_bot + (st['y1'] - med_bot)) - st['y1'] * f)
            # 若右側裁切, 左移; 若左側裁切, 右移 (寬畫布邊距例外, 只求不裁)
            dx = min(dx, fw - 1 - round(st['x1'] * f))
            dx = max(dx, -round(st['x0'] * f))
        elif 'projectile' in k:
            # 投射物以原內容中心縮放, 中心對齊 (192, 原中心y)
            dx = round(ANCHOR_X - (st['x0'] + st['x1']) / 2 * f)
            dy = round((st['y0'] + st['y1']) / 2 - (st['y0'] + st['y1']) / 2 * f)
        elif k in ('death', 'form-death'):
            dx = round(ANCHOR_X - (st['x0'] + st['x1']) / 2 * f)
            dy = round(BOTTOM - st['y1'] * f)
        elif slug == 'lava-bat':
            dx = round(ANCHOR_X - st['anchor'] * f)
            dy = round(idle_bot - med_bot * f + (med_bot - st['y1']) * f) \
                if False else round((idle_bot + (st['y1'] - med_bot)) - st['y1'] * f)
        elif 'effect' in k or 'warning' in k or 'debris' in k or slug == 'lava-effects':
            dx = round(ANCHOR_X - (st['x0'] + st['x1']) / 2 * f)
            target_bot = BOTTOM if med_bot > 350 else med_bot
            dy = round(target_bot - st['y1'] * f)
        else:
            dx = round(ANCHOR_X - st['anchor'] * f)
            dy = round(BOTTOM - st['y1'] * f)
        canvas.alpha_composite(small, (dx, dy))
        out.append(canvas)
    results[k] = save(k, out, fw)
if 'move' in mon['actions']:
    frs, _ = frames(results['move-a'], mon['actions']['move-a']['frames'])
    results['move'] = save('move', frs)

# ---- 驗證 ----
print('--- 驗證 ---')
ok = True
for k, atlas in results.items():
    a = mon['actions'][k]
    frs, fw = frames(atlas, a['frames'])
    sts = [stats(f) for f in frs]
    sts_n = [s for s in sts if s]
    if not sts_n:
        print(k, '全空'); continue
    hs = [s['h'] for s in sts_n]
    margins = [min(s['x0'], fw - 1 - s['x1'], s['y0']) for s in sts_n]
    anchors = [s['anchor'] for s in sts_n]
    bots = [s['y1'] for s in sts_n]
    print(f"{k:28s} medH={statistics.median(hs):6.1f} minMargin={min(margins):3d} "
          f"anchor={statistics.median(anchors):6.1f} anchorRange={max(anchors)-min(anchors):5.1f} bot={min(bots)}-{max(bots)}")
    if 'combined' in k:
        if min(margins) < 0:
            ok = False
    elif min(margins) < 40:
        # 特效/投射物若邊距不足也算不通過
        print('  !! 邊距不足', k, min(margins)); ok = False
print('邊距>=40 (組合預覽寬畫布例外):', '通過' if ok else '不通過')
assert ok

# ---- assets 同步 ----
for path in sorted(__import__('glob').glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
    s = open(path).read()
    if f'"lava-{slug}-' not in s:
        continue
    for k, atlas in results.items():
        half = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
        buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
        uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
        s2 = re.sub(r'("lava-' + re.escape(slug) + '-' + re.escape(k) + r'": ")[^"]+(")',
                    lambda m: m.group(1) + uri + m.group(2), s)
        if s2 != s:
            s = s2
    open(path, 'w').write(s)
    print('assets synced', os.path.basename(path))

mon['notes'] = (mon.get('notes', '') +
    f" 2026-12-19 標準修正:先高度統一(整支歸一idle高,姿勢性變矮豁免上限),"
    f"最大寬高基底單一縮放g={g:.3f}邊距>=40,再質心身體核心錨點"
    f"(alpha質量5-95%中心)對齊格子中間下面x=192底y=373。")
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

# ---- 單頁展示 ----
TIER = {'weak': '弱小', 'medium': '中等', 'strong': '菁英', 'boss': 'BOSS', 'effect': '特效'}
actions = []
for k, a in mon['actions'].items():
    atlas = results[k]
    img = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, 'WEBP', quality=35 if len(mon['actions']) > 20 else 85)
    actions.append(dict(key=k, label=a['name'], frames=a['frames'],
                        fw=img.width // a['frames'], dur=a['durationSec'],
                        src='data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()))
for a in actions:
    raw = base64.b64decode(a['src'].split(',', 1)[1])
    im = Image.open(io.BytesIO(raw)); im.load()
    assert im.width == a['fw'] * a['frames'] and im.height == 192, a['key']
print(f"展示驗證: {len(actions)} 招全部可解碼切格正確")
name = mon['name']; tier = TIER.get(mon.get('tier'), mon.get('tier')); points = mon.get('points')
data_js = [dict(name=name, tier=tier, points=points, actions=actions)]
html = f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>熔岩檢查{check_no} {name}</title><style>
body{{background:#22242c;color:#eee;font-family:sans-serif;margin:16px}}
.mon{{border:1px solid #444;border-radius:10px;padding:12px;margin:14px 0}}
.grid{{display:flex;flex-wrap:wrap;gap:12px}}.card{{text-align:center;max-width:100%}}
canvas{{background:#2c2f38;border-radius:8px;max-width:100%;height:auto}}input{{width:64px}}
button{{cursor:pointer}}</style></head><body>
<h1>{name}（{tier}・{points}點）</h1><button id="copy">複製全部秒數</button>
<div id="app"></div><script>
const DATA=__DATA__;const app=document.getElementById('app');const timers=[];
DATA.forEach(m=>{{const div=document.createElement('div');div.className='mon';
div.innerHTML='<h2>'+m.name+'（'+m.tier+'・'+m.points+'點）</h2>';
const grid=document.createElement('div');grid.className='grid';div.appendChild(grid);
m.actions.forEach(a=>{{const card=document.createElement('div');card.className='card';
const cv=document.createElement('canvas');cv.width=a.fw*2;cv.height=384;
const img=new Image();img.src=a.src;let dur=a.dur,playing=true,start=performance.now();
const label=document.createElement('div');label.textContent=a.label;
const inp=document.createElement('input');inp.type='number';inp.step='0.01';inp.value=dur;
inp.dataset.name=m.name+' '+a.label;
inp.onchange=()=>{{dur=parseFloat(inp.value)||a.dur;start=performance.now();}};
const btn=document.createElement('button');btn.textContent='暫停';
btn.onclick=()=>{{playing=!playing;btn.textContent=playing?'暫停':'播放';start=performance.now();}};
card.append(cv,label,inp,document.createTextNode(' 秒 '),btn);grid.appendChild(card);
timers.push(()=>{{if(!playing||!img.complete||!img.naturalWidth)return;
const t=((performance.now()-start)/1000)%dur;
const f=Math.min(a.frames-1,Math.floor(t/dur*a.frames));
const ctx=cv.getContext('2d');ctx.clearRect(0,0,cv.width,cv.height);
ctx.drawImage(img,f*a.fw,0,a.fw,192,0,0,cv.width,cv.height);}});}});
app.appendChild(div);}});
(function loop(){{timers.forEach(f=>f());requestAnimationFrame(loop);}})();
document.getElementById('copy').onclick=()=>{{
const lines=[...document.querySelectorAll('input')].map(i=>i.dataset.name+' '+i.value+'秒');
navigator.clipboard.writeText(lines.join('\\n'));}};
</script></body></html>"""
out = os.path.expanduser(f'~/workspace/your_files/lava-check-{check_no}-v2.html')
open(out, 'w').write(html.replace('__DATA__', json.dumps(data_js, ensure_ascii=False)))
print(out, os.path.getsize(out) // 1024, 'KB')
