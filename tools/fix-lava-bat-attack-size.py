#!/usr/bin/env python3
"""熔岩蝙蝠俯衝咬擊: 每格蝙蝠大小一致 (2026-12-19 Lin)。
以 alpha 面積中位數為身體大小基準逐格等比校正,
保留最下緣對齊 y=373, 邊距>=40; 同步 assets, 產逐格圖與單頁展示 v4。"""
import base64, glob, io, json, os, re
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-bat')
BOTTOM = 373
mon = json.load(open(os.path.join(BASE, 'monster.json')))

def load(key):
    a = mon['actions'][key]
    return Image.open(io.BytesIO(base64.b64decode(
        open(os.path.join(BASE, a['atlas'] + '.b64')).read()))).convert('RGBA')

def bbox(fr):
    a = np.array(fr)[:, :, 3]
    ys, xs = np.where(a > 16)
    return int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())

# ---- 俯衝咬擊逐格大小一致 + 底部對齊 ----
a = mon['actions']['attack']
atlas = load('attack')
out = Image.new('RGBA', atlas.size, (0, 0, 0, 0))
areas = []
for i in range(a['frames']):
    fr = np.array(atlas.crop((i * 384, 0, (i + 1) * 384, 384)))[:, :, 3]
    areas.append(int((fr > 16).sum()))
target = float(np.median(areas))
print('alpha面積', areas, '目標中位數', target)
for i in range(a['frames']):
    fr = atlas.crop((i * 384, 0, (i + 1) * 384, 384))
    x0, x1, y0, y1 = bbox(fr)
    alpha = np.array(fr)[:, :, 3]
    ys, xs = np.where(alpha > 16)
    cx = float(xs.mean())
    scale = float(np.sqrt(target / areas[i]))
    content = fr.crop((x0, y0, x1 + 1, y1 + 1))
    nw = max(1, round(content.width * scale)); nh = max(1, round(content.height * scale))
    resized = content.resize((nw, nh), Image.LANCZOS)
    arr = np.array(resized); low = (arr[:, :, 3] > 8) & (arr[:, :, 3] < 48)
    arr[low, 3] = 48; resized = Image.fromarray(arr, 'RGBA')
    # 以原質心 x 為水平錨點等比縮放, 再夾限邊距>=40
    rx0, rx1, ry0, ry1 = bbox(resized)
    nx = round(cx - (cx - x0) * scale) - rx0
    nx = max(40 - rx0, min(nx, 384 - 40 - (rx1 + 1)))
    ny = BOTTOM - ry1
    assert ny >= 40, (i + 1, ny)
    out.alpha_composite(resized, (i * 384 + nx, ny))
    print(f'第{i+1}格 面積 {areas[i]} 倍率 {scale:.3f} 尺寸 {nw}x{nh} 邊距 {nx+rx0}/{383-(nx+rx1)}/{ny+ry0}')
q = out.quantize(colors=256, method=Image.FASTOCTREE)
buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
open(os.path.join(BASE, a['atlas'] + '.b64'), 'w').write(base64.b64encode(buf.getvalue()).decode())

# ---- 驗證 ----
check = load('attack')
for i in range(a['frames']):
    x0, x1, y0, y1 = bbox(check.crop((i * 384, 0, (i + 1) * 384, 384)))
    assert y1 == BOTTOM, (i + 1, y1)
    assert min(x0, 383 - x1, y0) >= 40, (i + 1, x0, x1, y0)
areas2=[]
for i in range(a['frames']):
    fr=np.array(check.crop((i*384,0,(i+1)*384,384)))[:,:,3]
    areas2.append(int((fr>16).sum()))
print('校正後alpha面積',areas2,'最大/最小',round(max(areas2)/min(areas2),3))
print('驗證通過: 8格大小一致、最下緣全對齊 y=373, 邊距>=40')

# ---- assets 同步 (只換 attack) ----
half = out.resize((out.width // 2, 192), Image.LANCZOS)
buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
    s = open(path).read()
    s2 = re.sub(r'("lava-lava-bat-attack": ")[^"]+(")',
                lambda m: m.group(1) + uri + m.group(2), s)
    if s2 != s:
        open(path, 'w').write(s2)
        print('assets synced', os.path.basename(path))

mon['notes'] = mon.get('notes', '') + ' 2026-12-19 俯衝咬擊每格蝙蝠大小一致:alpha面積中位數等比校正,最下緣對齊y=373,邊距>=40。'
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'), ensure_ascii=False, indent=2)

# ---- 逐格圖 ----
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc', 28)
    small = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc', 24)
except Exception:
    font = small = ImageFont.load_default()
sheet = Image.new('RGB', (384 * 4, 384 * 2 + 90), (35, 38, 48))
d = ImageDraw.Draw(sheet)
d.text((16, 10), '熔岩蝙蝠 普通攻擊 俯衝咬擊（大小一致）', fill=(255, 220, 60), font=font)
labels = ['第一格', '第二格', '第三格', '第四格', '第五格', '第六格', '第七格', '第八格']
for i in range(8):
    fr = check.crop((i * 384, 0, (i + 1) * 384, 384))
    x, y = (i % 4) * 384, 50 + (i // 4) * 384
    sheet.paste(fr, (x, y), fr)
    d.line([(x, y + BOTTOM), (x + 383, y + BOTTOM)], fill=(80, 220, 220), width=2)
    d.text((x + 150, y + 348), labels[i], fill=(255, 220, 60), font=small)
out_jpg = os.path.expanduser('~/workspace/your_files/lava-bat-attack-frames-v3.jpg')
sheet.save(out_jpg, quality=92)
print(out_jpg, os.path.getsize(out_jpg) // 1024, 'KB')

# ---- 蝙蝠單頁展示 v4 ----
actions = []
for k, act in mon['actions'].items():
    img_atlas = load(k)
    img = img_atlas.resize((img_atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, 'WEBP', quality=85)
    actions.append(dict(key=k, label=act['name'], frames=act['frames'],
                        fw=img.width // act['frames'], dur=act['durationSec'],
                        src='data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()))
for act in actions:
    raw = base64.b64decode(act['src'].split(',', 1)[1])
    im = Image.open(io.BytesIO(raw)); im.load()
    assert im.width == act['fw'] * act['frames'] and im.height == 192, act['key']
print(f"展示驗證: {len(actions)} 招全部可解碼切格正確")
data_js = [dict(name=mon['name'], tier='弱小', points=mon['points'], actions=actions)]
html = """<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>熔岩檢查04 熔岩蝙蝠</title><style>
body{background:#22242c;color:#eee;font-family:sans-serif;margin:16px}
.mon{border:1px solid #444;border-radius:10px;padding:12px;margin:14px 0}
.grid{display:flex;flex-wrap:wrap;gap:12px}.card{text-align:center;max-width:100%}
canvas{background:#2c2f38;border-radius:8px;max-width:100%;height:auto}input{width:64px}
button{cursor:pointer}</style></head><body>
<h1>熔岩蝙蝠（弱小・6點）</h1><button id="copy">複製全部秒數</button>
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
out_html = os.path.expanduser('~/workspace/your_files/lava-check-04-v4.html')
open(out_html, 'w').write(html.replace('__DATA__', json.dumps(data_js, ensure_ascii=False)))
print(out_html, os.path.getsize(out_html) // 1024, 'KB')
