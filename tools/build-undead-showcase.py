#!/usr/bin/env python3
"""Single-file undead showcase pages (384px, split <2.5MB, frame counter,
seconds input, replay, copy-all-seconds). Usage: build-undead-showcase.py slug [slug...]
Reads families/undead/<slug>/monster.json + atlas .b64 (or .png), writes
showcase/undead-<slug>-v2-p<N>.html. Only embeds compressed copies; repo
originals untouched."""
import base64
import io
import json
import pathlib
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent

CSS = """body{background:#171c2b;color:#eee;font-family:sans-serif;margin:16px}
.card{display:inline-block;vertical-align:top;margin:8px;padding:10px;background:#232a3f;border-radius:8px;min-width:0}
canvas{width:384px;height:auto;aspect-ratio:1/1;max-width:100%;background:#2c3550}
h3{margin:4px 0}.frame{color:#ffd24d}input{width:64px}button{margin:2px}"""

JS = """const DATA=__DATA__;
document.querySelectorAll('.card').forEach(card=>{
 const a=DATA[card.dataset.key];const cv=card.querySelector('canvas');const ctx=cv.getContext('2d');
 const img=new Image();img.src=a.data;let frame=0,playing=true,last=0;
 const label=card.querySelector('.frame');const sec=card.querySelector('input');
 function draw(){const cw=img.width/a.frames;ctx.clearRect(0,0,384,384);
  ctx.drawImage(img,frame*cw,0,cw,img.height,0,0,384,384);
  label.textContent=(frame+1)+'/'+a.frames;}
 function tick(t){if(playing&&img.complete&&img.width){const ms=(parseFloat(sec.value)||1.4)*1000/a.frames;
   if(t-last>=ms){frame=(frame+1)%a.frames;last=t;draw();}}requestAnimationFrame(tick);}
 img.onload=draw;requestAnimationFrame(tick);
 card.querySelector('.pause').onclick=e=>{playing=!playing;e.target.textContent=playing?'暫停':'播放';};
 card.querySelector('.replay').onclick=()=>{frame=0;playing=true;last=performance.now();draw();};
});
document.getElementById('copy').onclick=()=>{
 const lines=[...document.querySelectorAll('.card')].map(c=>c.dataset.name+' '+c.querySelector('input').value+'秒');
 navigator.clipboard.writeText(lines.join('\\n'));};"""


def atlas_data(d, spec):
    f = d / spec["atlas"]
    if not f.exists() and (d / (spec["atlas"] + ".b64")).exists():
        raw = base64.b64decode((d / (spec["atlas"] + ".b64")).read_text())
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
    elif f.exists():
        im = Image.open(f).convert("RGBA")
    else:
        return None
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=82, method=4)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def main():
    for slug in sys.argv[1:]:
        d = ROOT / "families/undead" / slug
        meta = json.loads((d / "monster.json").read_text())
        items = []
        for key, spec in meta["actions"].items():
            if spec.get("unselected"):
                continue
            data = atlas_data(d, spec)
            if data is None:
                print("SKIP missing atlas", slug, key)
                continue
            items.append((key, spec, data))
        # split pages by embedded size budget 2.2MB
        pages, cur, size = [], [], 0
        for it in items:
            if cur and size + len(it[2]) > 2_200_000:
                pages.append(cur); cur, size = [], 0
            cur.append(it); size += len(it[2])
        if cur:
            pages.append(cur)
        for pi, page in enumerate(pages, 1):
            data = {k: {"data": v, "frames": s["frames"]} for k, s, v in page}
            cards = ""
            for k, s, v in page:
                name = s.get("name", k)
                cards += (f'<div class="card" data-key="{k}" data-name="{name}">'
                          f'<h3>{name}</h3><div class="frame">1/{s["frames"]}</div>'
                          f'<canvas width="384" height="384"></canvas><br>'
                          f'<label>秒數 <input type="number" step="0.1" value="{s.get("durationSec", 1.4)}"></label>'
                          f'<button class="pause">暫停</button>'
                          f'<button class="replay">重新播放</button></div>')
            links = " ".join(
                f'<a href="undead-{slug}-v2-p{i}.html">第{i}頁</a>'
                for i in range(1, len(pages) + 1))
            html = (f'<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">'
                    f'<title>{meta["name"]} 展示</title><style>{CSS}</style></head><body>'
                    f'<h1>{meta["name"]}（{meta.get("tier","")}・{meta.get("points","")}點）'
                    f'共{len(items)}招・第{pi}/{len(pages)}頁</h1><p>{links}</p>'
                    f'<button id="copy">複製全部秒數</button><br>{cards}'
                    f'<script>{JS.replace("__DATA__", json.dumps(data))}</script>'
                    f'</body></html>')
            out = ROOT / "showcase" / f"undead-{slug}-v2-p{pi}.html"
            out.write_text(html)
            print(out.name, round(out.stat().st_size / 1e6, 2), "MB", len(page), "actions")


if __name__ == "__main__":
    main()
