#!/usr/bin/env python3
"""Single-file Chinese showcase builder for lava (deepsea pattern, fixed
combined frame width: canvas/draw slice width = atlas width / frames, so
768-wide combined previews display correctly instead of being cut at 192).

Usage: build-void-showcase.py [family] [output.html]
Reads families/<family>/*/monster.json, embeds native 384px WebP copies (HD, no downscale) of the
atlases (repo originals untouched), per-animation seconds input + pause/play,
copy-all-seconds button, move buttons labelled 移動A/B/C（定版/未選）.
"""
import base64, io, json, pathlib, sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
family = "void"
out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else \
    ROOT / "showcase" / f"{family}.html"

monsters = []
ORDER=["void-larva","void-beholder","void-shadow-bug","void-jellyfish","void-walker","void-priest","void-guardian","void-archer","void-devourer","void-knight","void-sovereign","void-effects"]
if len(sys.argv)>1 and sys.argv[1] in ORDER: ORDER=[sys.argv[1]]
for mj in [ROOT/"families"/family/o/"monster.json" for o in ORDER]:
    m = json.loads(mj.read_text())
    actions = []
    for key, a in m["actions"].items():
        p = mj.parent / (a["atlas"] + ".b64")
        if not p.exists():
            continue
        img = Image.open(io.BytesIO(base64.b64decode(p.read_text()))).convert("RGBA")
        if img.height != 384:
            continue
        fw0=img.width//a["frames"]  # native 384 height, no resize
        buf = io.BytesIO(); img.save(buf, format="WEBP", quality=78)
        label = a["name"]
        if key.startswith("move-"):
            letter = key[-1].upper()
            selected = m.get("selectedMove", {}).get("key", "A")
            label = f"移動{letter}（{'定版' if letter == selected else '未選'}）"
        actions.append({"key": key, "label": label, "frames": a["frames"],
                        "fw": img.width // a["frames"],
                        "dur": a["durationSec"], "loop": a.get("loop", False),
                        "src": "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()})
    tier_zh = {"weak": "弱小", "lesser": "中等", "medium": "中等", "strong": "菁英",
               "elite": "菁英", "boss": "BOSS", "effect": "特效"}.get(m.get("tier"), m.get("tier"))
    monsters.append({"name": m["name"], "tier": tier_zh, "points": m.get("points", 0),
                     "actions": actions})

html = """<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<title>__TITLE__</title><style>
body{background:#22242c;color:#eee;font-family:sans-serif;margin:16px}
.mon{border:1px solid #444;border-radius:10px;padding:12px;margin:14px 0}
.grid{display:flex;flex-wrap:wrap;gap:12px}.card{text-align:center}
canvas{background:#2c2f38;border-radius:8px;height:384px;width:auto;image-rendering:auto}input{width:64px}
.frame-count{font-variant-numeric:tabular-nums;margin:2px 0}
button{cursor:pointer}</style></head><body>
<h1>__TITLE__</h1><button id="copy">複製全部秒數</button>
<div id="app"></div><script>
const DATA=__DATA__;
const app=document.getElementById('app');const timers=[];
DATA.forEach(m=>{
 const div=document.createElement('div');div.className='mon';
 div.innerHTML='<h2>'+m.name+'（'+m.tier+'・'+m.points+'點）</h2>';
 const grid=document.createElement('div');grid.className='grid';div.appendChild(grid);
 m.actions.forEach(a=>{
  const card=document.createElement('div');card.className='card';
  const cv=document.createElement('canvas');cv.width=a.fw;cv.height=384;
  const img=new Image();img.src=a.src;
  let dur=a.dur,playing=true,start=performance.now();
  const label=document.createElement('div');label.textContent=a.label;
  const frameCount=document.createElement('div');frameCount.className='frame-count';
  frameCount.textContent='1/'+a.frames;let shownFrame=0;
  const inp=document.createElement('input');inp.type='number';inp.step='0.01';inp.value=dur;
  inp.dataset.name=m.name+' '+a.label;
  inp.onchange=()=>{dur=parseFloat(inp.value)||a.dur;start=performance.now();};
  const btn=document.createElement('button');btn.textContent='暫停';
  btn.onclick=()=>{playing=!playing;btn.textContent=playing?'暫停':'播放';start=performance.now();};
  const replay=document.createElement('button');replay.textContent='重新播放';
  replay.onclick=()=>{playing=true;btn.textContent='暫停';start=performance.now();};
  card.append(cv,label,frameCount,inp,document.createTextNode(' 秒 '),btn,document.createTextNode(' '),replay);grid.appendChild(card);
  timers.push(()=>{if(!playing||!img.complete)return;
   const t=((performance.now()-start)/1000)%dur;
   const f=Math.min(a.frames-1,Math.floor(t/dur*a.frames));
   if(f!==shownFrame){shownFrame=f;frameCount.textContent=(f+1)+'/'+a.frames;}
   const ctx=cv.getContext('2d');ctx.clearRect(0,0,a.fw,384);
   ctx.drawImage(img,f*a.fw,0,a.fw,384,0,0,a.fw,384);});
 });
 app.appendChild(div);
});
(function loop(){timers.forEach(f=>f());requestAnimationFrame(loop);})();
document.getElementById('copy').onclick=()=>{
 const lines=[...document.querySelectorAll('input')].map(i=>i.dataset.name+' '+i.value+'秒');
 navigator.clipboard.writeText(lines.join('\\n'));};
</script></body></html>"""
title = "虛空展示"
html = html.replace("__TITLE__", title).replace("__DATA__", json.dumps(monsters, ensure_ascii=False))
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html)
print(out, len(html), "monsters", len(monsters),
      "actions", sum(len(m["actions"]) for m in monsters))
