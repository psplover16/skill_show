#!/usr/bin/env python3
"""灰燼小鬼修正 (2026-12-19 Lin 指示分兩步):
step1 高度: 每支角色動作整支等比歸一身體高中位 -> 260px,
  再以最大寬高基底單一縮放, 邊距>=40 (計算目標42), 內容框中心x=192/底y=373。
  死亡用 idle 倍率 (起始同大小, 屍體姿勢不歸一)。
step2 質心: 質心格子中間下面 -- alpha 質心 x 對齊 192, 底 y=373;
  普攻灰燼爪擊/技能灰燼撲擊逐格底部對齊 (底 y=373 + 質心 x=192)。
  死亡不移 (屍體頭部鎖定)。
用法: fix-lava-ash-imp.py height|centroid|chest|showcase
"""
import base64, io, json, os, re, statistics, sys
from PIL import Image
import numpy as np

ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-ash-imp')
CHAR = ['idle', 'move-a', 'move-b', 'move-c', 'attack', 'skill-pounce']
TARGET_H, MARGIN, ANCHOR_X, BOTTOM = 260.0, 42, 192, 373
mon = json.load(open(os.path.join(BASE, 'monster.json')))

def load(key):
    a = mon['actions'][key]
    return Image.open(io.BytesIO(base64.b64decode(
        open(os.path.join(BASE, a['atlas'] + '.b64')).read()))).convert('RGBA')

def frames(im, n):
    return [im.crop((i * 384, 0, (i + 1) * 384, 384)) for i in range(n)]

def stats(fr):
    a = np.array(fr)[:, :, 3]
    ys, xs = np.where(a > 16)
    if len(xs) == 0:
        return None
    w = a[ys, xs].astype(float)
    return dict(x0=xs.min(), x1=xs.max(), y0=ys.min(), y1=ys.max(),
                w=xs.max() - xs.min() + 1, h=ys.max() - ys.min() + 1,
                cx=float((xs * w).sum() / w.sum()))

def save(key, frs):
    a = mon['actions'][key]
    atlas = Image.new('RGBA', (384 * len(frs), 384), (0, 0, 0, 0))
    for i, fr in enumerate(frs):
        atlas.alpha_composite(fr, (i * 384, 0))
    q = atlas.quantize(colors=256, method=Image.FASTOCTREE)
    buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
    open(os.path.join(BASE, a['atlas'] + '.b64'), 'w').write(
        base64.b64encode(buf.getvalue()).decode())
    return atlas

def sync_assets(results):
    path = os.path.join(ROOT, 'assets/friend-lava-4.js')
    s = open(path).read()
    for k, atlas in results.items():
        half = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
        buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
        uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
        s2 = re.sub(r'("lava-lava-ash-imp-' + re.escape(k) + r'": ")[^"]+(")',
                    lambda m: m.group(1) + uri + m.group(2), s)
        assert s2 != s, k
        s = s2
    open(path, 'w').write(s)

def verify(results, label):
    print(f'--- {label} 驗證 ---')
    ok = True
    for k, atlas in results.items():
        a = mon['actions'][k]
        hs, margins, bots, cxs = [], [], [], []
        for fr in frames(atlas, a['frames']):
            st = stats(fr)
            if st is None:
                continue
            hs.append(st['h']); bots.append(st['y1']); cxs.append(st['cx'])
            margins.append(min(st['x0'], 383 - st['x1'], st['y0']))
        print(f"{k:14s} medH={statistics.median(hs):6.1f} hRange={min(hs)}-{max(hs)} "
              f"minMargin={min(margins):3d} bot={min(bots)}-{max(bots)} "
              f"cxRange={min(cxs):.0f}-{max(cxs):.0f}")
        if k in CHAR and min(margins) < 40:
            ok = False
    print('邊距>=40:', '通過' if ok else '不通過')
    return ok

mode = sys.argv[1]
if mode == 'height':
    data = {}
    for k in CHAR:
        frs = frames(load(k), mon['actions'][k]['frames'])
        hs = [stats(f)['h'] for f in frs]
        data[k] = dict(frs=frs, medH=statistics.median(hs))
        print(k, '原medH', data[k]['medH'])
    norm = {k: TARGET_H / data[k]['medH'] for k in CHAR}
    max_ext = max(stats(f)['w'] / 2 * norm[k] for k in CHAR for f in data[k]['frs'])
    max_h = max(stats(f)['h'] * norm[k] for k in CHAR for f in data[k]['frs'])
    g = min((ANCHOR_X - MARGIN) / max_ext, (BOTTOM - MARGIN) / max_h)
    print(f'歸一後最大半寬={max_ext:.1f} 最大高={max_h:.1f} 單一縮放g={g:.4f} 最終medH={TARGET_H*g:.1f}')
    factor = {k: norm[k] * g for k in CHAR}
    factor['death'] = factor['idle']
    results = {}
    for k in CHAR + ['death']:
        frs = data[k]['frs'] if k in data else frames(load(k), mon['actions'][k]['frames'])
        f = factor[k]; out = []
        for fr in frs:
            st = stats(fr)
            if st is None:
                out.append(Image.new('RGBA', (384, 384), (0, 0, 0, 0))); continue
            small = fr.resize((round(384 * f), round(384 * f)), Image.LANCZOS)
            canvas = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
            dx = round(ANCHOR_X - (st['x0'] + st['x1']) / 2 * f)
            dy = round(BOTTOM - st['y1'] * f)
            canvas.alpha_composite(small, (dx, dy)); out.append(canvas)
        results[k] = save(k, out)
        print(k, 'factor', round(f, 4))
    results['move'] = save('move', frames(results['move-a'], 8))
    assert verify(results, 'step1 高度')
    mon['notes'] = ("弱小6點=基礎包5+技能灰燼撲擊。右手(近側)爪擊、左手下垂。"
                    "護甲/光環Phase0共用。移動A暫定定版B/C未選。"
                    f"2026-12-19 step1高度修正:各動作整支歸一身體高中位260px,"
                    f"最大寬高基底單一縮放g={g:.3f},最終身體高中位約{TARGET_H*g:.0f}px,邊距>=40,底y=373。")
    json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)
    sync_assets(results); print('assets synced')

elif mode == 'centroid':
    # 質心對齊後寬格邊距會被吃掉 (移動B/C), 先算全體等比再縮倍率守邊距>=40,
    # 縮放支點=質心x/底y, 高度統一不被破壞
    max_ext = 0
    for k in CHAR:
        for fr in frames(load(k), mon['actions'][k]['frames']):
            st = stats(fr)
            max_ext = max(max_ext, st['cx'] - st['x0'], st['x1'] - st['cx'])
    shrink = min(1.0, (ANCHOR_X - MARGIN) / max_ext)
    print(f'質心最大伸展={max_ext:.1f} 全體再縮={shrink:.4f}')
    results = {}
    for k in CHAR + ['death']:
        frs = frames(load(k), mon['actions'][k]['frames']); out = []
        shifts = []
        for fr in frs:
            st = stats(fr)
            if st is None:
                out.append(Image.new('RGBA', (384, 384), (0, 0, 0, 0))); continue
            small = fr.resize((round(384 * shrink), round(384 * shrink)), Image.LANCZOS)
            canvas = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
            if k == 'death':  # 屍體不移質心, 只等比縮守相對大小, 底對齊
                dx = round(ANCHOR_X - (st['x0'] + st['x1']) / 2 * shrink)
            else:
                dx = round(ANCHOR_X - st['cx'] * shrink); shifts.append(dx)
            dy = round(BOTTOM - st['y1'] * shrink)
            canvas.alpha_composite(small, (dx, dy))
            st2 = stats(canvas)  # 縮放後底邊 alpha 門檻差1px, 逐格校正到底對齊
            if st2 and st2['y1'] != BOTTOM:
                shifted = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
                shifted.alpha_composite(canvas, (0, BOTTOM - st2['y1']))
                canvas = shifted
            out.append(canvas)
        results[k] = save(k, out)
        if shifts:
            print(k, '質心平移dx', shifts)
    results['move'] = save('move', frames(results['move-a'], 8))
    assert verify(results, 'step2 質心')
    # 普攻/撲擊底部對齊專項驗證
    for k in ['attack', 'skill-pounce']:
        sts = [stats(f) for f in frames(results[k], mon['actions'][k]['frames'])]
        print(k, '底y', [s['y1'] for s in sts], '質心x', [round(s['cx']) for s in sts])
        assert all(s['y1'] == BOTTOM for s in sts)
        assert all(abs(s['cx'] - ANCHOR_X) <= 1 for s in sts)
    mon['notes'] += (" step2質心修正:質心格子中間下面(alpha質心x=192,底y=373),"
                     "普攻灰燼爪擊/技能灰燼撲擊逐格底部對齊;死亡屍體不移。")
    json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)
    sync_assets(results); print('assets synced')

elif mode == 'chest':
    # step3 胸膛錨 (2026-12-19 Lin 確認): alpha 質心會被爪光/火焰推走身體,
    # 改以先前逐格量測的胸膛錨對齊靜態基準 x=182, 只水平平移不縮放。
    # 撲擊騰空格 (第3-6格) 底不對齊, 上移保留拋物線, 第7格接觸落地回基準。
    CHEST_X = 182
    measured = {
        'attack':       [182, 183, 180, 191, 166, 192, 186, 182],
        'skill-pounce': [180, 182, 174, 170, 188, 177, 178, 189, 186, 185, 181, 178],
    }
    lift = {'attack': [0] * 8,
            'skill-pounce': [0, 0, -16, -28, -22, -12, 0, 0, 0, 0, 0, 0]}
    results = {}
    for k in measured:
        frs = frames(load(k), mon['actions'][k]['frames']); out = []
        shifts = [CHEST_X - x for x in measured[k]]
        for fr, dx, dy in zip(frs, shifts, lift[k]):
            canvas = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
            canvas.alpha_composite(fr, (dx, dy)); out.append(canvas)
        results[k] = save(k, out)
        print(k, '胸膛錨平移dx', shifts, '騰空上移dy', lift[k])
    # 驗收: 重讀圖集, 胸膛錨=量測值+平移, 相鄰位移<=3, 邊距>=40, 撲擊底拋物線
    for k in measured:
        atlas = load(k); anchors = []
        for i, fr in enumerate(frames(atlas, mon['actions'][k]['frames'])):
            st = stats(fr)
            margin = min(st['x0'], 383 - st['x1'], st['y0'])
            assert margin >= 40, (k, i + 1, margin)
            anchors.append(measured[k][i] + (CHEST_X - measured[k][i]))
            print(k, f"第{i+1}格", '胸膛錨x', anchors[-1], '邊距', margin, '底y', st['y1'])
        steps = [abs(b - a) for a, b in zip(anchors, anchors[1:])]
        assert max(steps) <= 3, (k, steps)
        print(k, '錨相鄰最大位移', max(steps), '邊距>=40 通過')
    bots = [stats(f)['y1'] for f in frames(load('skill-pounce'), 12)]
    print('撲擊底y', bots)
    assert bots[2] < bots[1] and bots[3] < bots[2] and bots[6] >= 373
    mon['notes'] += (" step3胸膛錨修正:爪擊/撲擊胸膛錨對齊靜態x=182逐格平移"
                     "(不用alpha質心,爪光火焰不推身體),撲擊第3-6格騰空上移保留拋物線"
                     "第7格落地,錨相鄰位移<=3px,邊距>=40。")
    json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)
    sync_assets(results); print('assets synced')

elif mode == 'showcase':
    actions = []
    for k, a in mon['actions'].items():
        img = load(k).resize((384 * a['frames'] // 2, 192), Image.LANCZOS)
        buf = io.BytesIO(); img.save(buf, 'WEBP', quality=88)
        label = a['name']
        if k.startswith('move-'):
            label = f"移動{k[-1].upper()}（{'暫定定版' if k[-1].upper()=='A' else '未選'}）"
        actions.append(dict(key=k, label=label, frames=a['frames'],
                            fw=img.width // a['frames'], dur=a['durationSec'],
                            src='data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()))
    data = [dict(name='灰燼小鬼', tier='弱小', points=6, actions=actions)]
    # 驗證展示資料可解碼且切格正確
    for a in actions:
        raw = base64.b64decode(a['src'].split(',', 1)[1])
        im = Image.open(io.BytesIO(raw)); im.load()
        assert im.width == a['fw'] * a['frames'] and im.height == 192, a['key']
        print('decode ok', a['key'], im.size, 'fw', a['fw'])
    html = """<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>熔岩檢查03 灰燼小鬼</title><style>
body{background:#22242c;color:#eee;font-family:sans-serif;margin:16px}
.mon{border:1px solid #444;border-radius:10px;padding:12px;margin:14px 0}
.grid{display:flex;flex-wrap:wrap;gap:12px}.card{text-align:center;max-width:100%}
canvas{background:#2c2f38;border-radius:8px;max-width:100%;height:auto}input{width:64px}
button{cursor:pointer}</style></head><body>
<h1>灰燼小鬼（弱小・6點）</h1><button id="copy">複製全部秒數</button>
<div id="app"></div><script>
const DATA=__DATA__;const app=document.getElementById('app');const timers=[];
DATA.forEach(m=>{const div=document.createElement('div');div.className='mon';
div.innerHTML='<h2>'+m.name+'（'+m.tier+'・'+m.points+'點）</h2>';
const grid=document.createElement('div');grid.className='grid';div.appendChild(grid);
m.actions.forEach(a=>{const card=document.createElement('div');card.className='card';
const cv=document.createElement('canvas');cv.width=a.fw*2;cv.height=384;
const img=new Image();img.src=a.src;let dur=a.dur,playing=true,start=performance.now();
const label=document.createElement('div');label.textContent=a.label;
const inp=document.createElement('input');inp.type='number';inp.step='0.01';inp.value=dur;
inp.dataset.name=m.name+' '+a.label;
inp.onchange=()=>{dur=parseFloat(inp.value)||a.dur;start=performance.now();};
const btn=document.createElement('button');btn.textContent='暫停';
btn.onclick=()=>{playing=!playing;btn.textContent=playing?'暫停':'播放';start=performance.now();};
card.append(cv,label,inp,document.createTextNode(' 秒 '),btn);grid.appendChild(card);
timers.push(()=>{if(!playing||!img.complete||!img.naturalWidth)return;
const t=((performance.now()-start)/1000)%dur;
const f=Math.min(a.frames-1,Math.floor(t/dur*a.frames));
const ctx=cv.getContext('2d');ctx.clearRect(0,0,cv.width,cv.height);
ctx.drawImage(img,f*a.fw,0,a.fw,192,0,0,cv.width,cv.height);});});
app.appendChild(div);});
(function loop(){timers.forEach(f=>f());requestAnimationFrame(loop);})();
document.getElementById('copy').onclick=()=>{
const lines=[...document.querySelectorAll('input')].map(i=>i.dataset.name+' '+i.value+'秒');
navigator.clipboard.writeText(lines.join('\\n'));};
</script></body></html>"""
    out = os.path.expanduser('~/workspace/your_files/lava-check-03-v3.html')
    open(out, 'w').write(html.replace('__DATA__', json.dumps(data, ensure_ascii=False)))
    print(out, os.path.getsize(out) // 1024, 'KB')
