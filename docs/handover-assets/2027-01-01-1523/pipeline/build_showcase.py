#!/usr/bin/env python3
"""Single-file showcase: 384px original, per-action controls, frame counter, seconds input.
Usage: build_showcase.py <out.html> <page-title> <spec.json>
spec: [{"title":..., "png": path or "b64file": path, "frames":8, "durationSec":0.8, "note":...}]
"""
import base64, json, pathlib, sys

out, title, spec_path = sys.argv[1], sys.argv[2], sys.argv[3]
spec = json.loads(pathlib.Path(spec_path).read_text())
items = []
for s in spec:
    if "png" in s:
        data = pathlib.Path(s["png"]).expanduser().read_bytes()
    else:
        data = base64.b64decode(pathlib.Path(s["b64file"]).expanduser().read_text())
    items.append({**s, "src": "data:image/png;base64," + base64.b64encode(data).decode()})
    items[-1].pop("png", None); items[-1].pop("b64file", None)

html = """<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title><style>
body{background:#141a26;color:#e8ecf4;font-family:sans-serif;margin:16px}
h1{font-size:20px}.grid{display:flex;flex-wrap:wrap;gap:16px}
.card{background:#1d2536;border-radius:10px;padding:12px;min-width:0}
.card h2{font-size:16px;margin:0 0 8px}
canvas{width:384px;height:auto;aspect-ratio:1/1;max-width:100%;background:#232f47;border-radius:6px}
.ctrl{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-top:8px;font-size:14px}
button{background:#2e3c5c;color:#fff;border:0;border-radius:6px;padding:6px 10px;cursor:pointer}
input{width:64px;background:#141a26;color:#fff;border:1px solid #445;border-radius:6px;padding:5px}
.note{color:#aeb9cf;font-size:13px;max-width:384px;line-height:1.5}
</style></head><body><h1>__TITLE__</h1>
<p><button id="copyAll">複製全部秒數</button></p><div class="grid" id="grid"></div>
<script>
const DATA=__DATA__;
const grid=document.getElementById('grid');const players=[];
DATA.forEach((d,idx)=>{
 const card=document.createElement('div');card.className='card';
 card.innerHTML=`<h2>${d.title}</h2><canvas width="384" height="384"></canvas>
 <div class="ctrl"><button data-a="prev">前一格</button><span class="fc">1/${d.frames}</span>
 <button data-a="next">後一格</button><button data-a="toggle">暫停</button>
 <button data-a="restart">重新播放</button>
 <label>秒數 <input type="number" step="0.01" min="0.05" value="${d.durationSec}"></label></div>
 ${d.note?`<p class="note">${d.note}</p>`:''}`;
 grid.appendChild(card);
 const cv=card.querySelector('canvas'),ctx=cv.getContext('2d'),fc=card.querySelector('.fc');
 const img=new Image();img.src=d.src;
 const p={d,frame:0,playing:true,last:0,img,ctx,fc,
   dur:()=>parseFloat(card.querySelector('input').value)||d.durationSec,
   draw(){const fw=img.naturalWidth/d.frames;ctx.clearRect(0,0,384,384);
     ctx.drawImage(img,p.frame*fw,0,fw,img.naturalHeight,0,0,384,384);
     fc.textContent=(p.frame+1)+'/'+d.frames;}};
 img.onload=()=>p.draw();players.push(p);
 card.querySelector('[data-a=prev]').onclick=()=>{p.playing=false;card.querySelector('[data-a=toggle]').textContent='播放';p.frame=(p.frame-1+d.frames)%d.frames;p.draw();};
 card.querySelector('[data-a=next]').onclick=()=>{p.playing=false;card.querySelector('[data-a=toggle]').textContent='播放';p.frame=(p.frame+1)%d.frames;p.draw();};
 card.querySelector('[data-a=toggle]').onclick=e=>{p.playing=!p.playing;e.target.textContent=p.playing?'暫停':'播放';};
 card.querySelector('[data-a=restart]').onclick=()=>{p.frame=0;p.playing=true;card.querySelector('[data-a=toggle]').textContent='暫停';p.last=performance.now();p.draw();};
});
function tick(t){players.forEach(p=>{if(p.playing&&p.img.complete){
 const step=p.dur()*1000/p.d.frames;
 if(t-p.last>=step){p.last=t;p.frame=(p.frame+1)%p.d.frames;p.draw();}}});
 requestAnimationFrame(tick);}
requestAnimationFrame(tick);
document.getElementById('copyAll').onclick=()=>{
 const txt=players.map(p=>p.d.title+' '+p.dur()+'秒').join('\\n');
 navigator.clipboard.writeText(txt);};
</script></body></html>"""
html = html.replace("__TITLE__", title).replace("__DATA__", json.dumps(items, ensure_ascii=False))
pathlib.Path(out).expanduser().write_text(html)
print(out, len(html))
