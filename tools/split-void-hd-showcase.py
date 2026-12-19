#!/usr/bin/env python3
"""Split per-monster void HD showcases into previewable pages.

Reads void-check-NN-v3-hd.html files, reuses their embedded native-384px
WebP data URIs verbatim (no recompression, no downscale), and packs each
monster's actions in original order into pages below the byte limit.
"""
import json
import pathlib
import re
import sys

LIMIT = 2_450_000  # safely below 2.5 MB
SRC_DIR = pathlib.Path.home() / "workspace/your_files"
OUT_DIR = SRC_DIR

TEMPLATE = """<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title><style>
body{background:#22242c;color:#eee;font-family:sans-serif;margin:16px}
.mon{border:1px solid #444;border-radius:10px;padding:12px;margin:14px 0}
.grid{display:flex;flex-wrap:wrap;gap:12px}.card{text-align:center;max-width:100%;min-width:0}
canvas{background:#2c2f38;border-radius:8px;width:384px;height:auto;aspect-ratio:1/1;max-width:100%;display:block;image-rendering:auto}input{width:64px}
.frame-count{font-variant-numeric:tabular-nums;margin:2px 6px;display:inline-block}
button{cursor:pointer}</style></head><body>
<h1>__TITLE__</h1><button id="copy">複製本頁秒數</button>
<div id="app"></div><script>
const DATA=__DATA__;
const app=document.getElementById('app');const timers=[];
DATA.forEach(m=>{
 const div=document.createElement('div');div.className='mon';
 div.innerHTML='<h2>'+m.name+'（'+m.tier+'・'+m.points+'點）</h2>';
 const grid=document.createElement('div');grid.className='grid';div.appendChild(grid);
 let fullRow=false;
 m.actions.forEach(a=>{
  if(a.label.includes('暗星領域（施法動作）'))fullRow=true;
  const card=document.createElement('div');card.className='card';if(fullRow)card.style.flexBasis='100%';
  const cv=document.createElement('canvas');cv.width=a.fw;cv.height=384;
  const img=new Image();img.src=a.src;
  let dur=a.dur,playing=true,start=performance.now();
  const label=document.createElement('div');label.textContent=a.label;
  const frameCount=document.createElement('div');frameCount.className='frame-count';
  frameCount.textContent='1/'+a.frames;let shownFrame=0;
  const inp=document.createElement('input');inp.type='number';inp.step='0.01';inp.value=dur;
  inp.dataset.name=m.name+' '+a.label;
  inp.onchange=()=>{dur=parseFloat(inp.value)||a.dur;start=performance.now();};
  const prev=document.createElement('button');prev.textContent='◀ 前一格';
  const next=document.createElement('button');next.textContent='後一格 ▶';
  const drawFrame=f=>{shownFrame=(f+a.frames)%a.frames;frameCount.textContent=(shownFrame+1)+'/'+a.frames;
   const ctx=cv.getContext('2d');ctx.clearRect(0,0,a.fw,384);
   ctx.drawImage(img,shownFrame*a.fw,0,a.fw,384,0,0,a.fw,384);};
  prev.onclick=()=>{playing=false;btn.textContent='播放';drawFrame(shownFrame-1);};
  next.onclick=()=>{playing=false;btn.textContent='播放';drawFrame(shownFrame+1);};
  const btn=document.createElement('button');btn.textContent='暫停';
  btn.onclick=()=>{playing=!playing;btn.textContent=playing?'暫停':'播放';start=performance.now();};
  const replay=document.createElement('button');replay.textContent='重新播放';
  replay.onclick=()=>{playing=true;btn.textContent='暫停';start=performance.now();};
  card.append(cv,label,prev,frameCount,next,inp,document.createTextNode(' 秒 '),btn,document.createTextNode(' '),replay);grid.appendChild(card);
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


def parse_data(html: str):
    marker = "const DATA="
    start = html.index(marker) + len(marker)
    data, _ = json.JSONDecoder().raw_decode(html[start:])
    return data


def render(monster, title):
    data = [monster]
    return (TEMPLATE.replace("__TITLE__", title)
            .replace("__DATA__", json.dumps(data, ensure_ascii=False)))


def main():
    sources = sorted(SRC_DIR.glob("void-check-*-v3-hd.html"))
    if len(sources) != 12:
        raise SystemExit(f"expected 12 source files, found {len(sources)}")
    manifest = []
    for src in sources:
        num = re.search(r"void-check-(\d+)-", src.name).group(1)
        monster = parse_data(src.read_text())[0]
        actions = monster["actions"]
        # Greedy sequential packing; rendered size is checked exactly.
        pages, current = [], []
        for action in actions:
            trial = dict(monster, actions=current + [action])
            size = len(render(trial, "虛空展示").encode())
            if current and size > LIMIT:
                pages.append(current)
                current = [action]
            else:
                current.append(action)
        if current:
            pages.append(current)
        for i, page_actions in enumerate(pages, 1):
            part = f"（第{i}/{len(pages)}頁）" if len(pages) > 1 else ""
            title = f"虛空展示・{monster['name']}{part}"
            html = render(dict(monster, actions=page_actions), title)
            suffix = f"-p{i}" if len(pages) > 1 else ""
            out = OUT_DIR / f"void-check-{num}-v4-hd{suffix}.html"
            out.write_text(html)
            size = out.stat().st_size
            assert size < 2_500_000, (out, size)
            manifest.append((out.name, monster["name"], len(page_actions), size))
            print(out.name, monster["name"], len(page_actions), "actions", size, "bytes")
    print("pages", len(manifest), "actions", sum(x[2] for x in manifest),
          "max_bytes", max(x[3] for x in manifest))


if __name__ == "__main__":
    main()
