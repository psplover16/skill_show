#!/usr/bin/env python3
"""Integrate vampire family into index.html + assets, and build the
single-file Chinese showcase ~/workspace/your_files/vampire-showcase.html.
Only embedded copies are compressed; repo originals are never modified."""
import base64
import io
import json
import pathlib
import re

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
ORDER = ["vamp-servant", "vamp-bat", "vamp-newborn", "vamp-leech",
         "vamp-knight", "vamp-hunter", "vamp-mage", "vamp-priest",
         "vamp-countess", "vamp-beast", "vamp-king", "vamp-blood-aura"]
TIER_ZH = {"weak": "弱小怪物", "lesser": "中等怪物", "strong": "菁英怪物",
           "boss": "BOSS", "effect": "種族技能特效"}


def label(key, spec):
    if key == "idle":
        return "靜態"
    if key == "move-a":
        return "移動甲（暫定定版）"
    if key == "move-b":
        return "移動乙（未選）"
    if key == "move-c":
        return "移動丙（未選）"
    if key == "death":
        return "死亡"
    name = spec.get("name", key)
    if key.endswith("-combined"):
        return name + "（組合版・預覽）"
    if key.endswith("-projectile"):
        return name + "（投射物版）"
    if key.endswith("-effect"):
        return name + "（特效版）"
    return name


def load():
    entries = []
    for slug in ORDER:
        d = ROOT / "families/vampire" / slug
        meta = json.loads((d / "monster.json").read_text())
        keys = [k for k in meta["actions"] if k != "move"]
        keys.sort(key=lambda k: (k == "death",))
        actions = []
        for key in keys:
            spec = meta["actions"][key]
            actions.append({"key": key, "label": label(key, spec),
                            "spec": spec, "dir": d})
        entries.append({"slug": slug, "meta": meta, "actions": actions})
    return entries


def webp_b64(path, quality, flatten=False):
    im = Image.open(path).convert("RGBA")
    if flatten:  # showcase copy only: bake card background, drop alpha
        bg = Image.new("RGBA", im.size, (42, 24, 32, 255))
        bg.alpha_composite(im)
        im = bg.convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=quality, method=4)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def integrate_index(entries):
    out, atlases = [], {}
    for e in entries:
        meta, actions = e["meta"], []
        for a in e["actions"]:
            spec, key = a["spec"], a["key"]
            akey = f"vampire-{e['slug']}-{key}"
            atlases[akey] = webp_b64(a["dir"] / spec["atlas"], 82)
            actions.append({
                "key": key,
                "label": a["label"].replace("移動甲（暫定定版）", "移動A（定版）")
                                   .replace("移動乙（未選）", "移動B（未選）")
                                   .replace("移動丙（未選）", "移動C（未選）"),
                "atlas": akey, "frames": spec["frames"],
                "phases": spec.get("phases", []),
                "contactFrame": spec.get("contactFrame")
                or spec.get("releaseFrame"),
                "durationSec": spec.get("durationSec"),
            })
        out.append({"slug": e["slug"], "id": meta["id"], "name": meta["name"],
                    "family": "vampire", "role": meta.get("role", "effect"),
                    "tier": meta.get("tier", "effect"),
                    "notes": meta.get("notes", ""), "actions": actions})
    chunks, cur, size = [], {}, 0
    for k, v in atlases.items():
        if size + len(v) > 4_000_000 and cur:
            chunks.append(cur)
            cur, size = {}, 0
        cur[k] = v
        size += len(v)
    if cur:
        chunks.append(cur)
    chunk_files = []
    for i, chunk in enumerate(chunks, 1):
        fn = f"friend-vampire-{i}.js"
        (ROOT / "assets" / fn).write_text(
            "window.FRIEND_SHEET_ATLASES=Object.assign("
            "window.FRIEND_SHEET_ATLASES||{},"
            + json.dumps(chunk, ensure_ascii=False) + ");")
        chunk_files.append(f"assets/{fn}")
    html = (ROOT / "index.html").read_text()
    m = re.search(r"window\.FRIEND_NEW_ENTRIES=(\[.*?\]);</script>", html, re.S)
    old = [x for x in json.loads(m.group(1)) if x["family"] != "vampire"]
    new_entries = old + out
    html = html[:m.start(1)] + json.dumps(new_entries, ensure_ascii=False) \
        + html[m.end(1):]
    html = html.replace("elf:'墮落精靈（新版）'};",
                        "elf:'墮落精靈（新版）',vampire:'吸血鬼（新版）'};")
    html = html.replace("fam.id==='elf')", "fam.id==='elf'||fam.id==='vampire')")
    html = html.replace("'elf','elf-hd'];", "'elf','elf-hd','vampire','vampire-hd'];")
    lazy = "'vampire-new-sheet':" + json.dumps(chunk_files) + ","
    if "'vampire-new-sheet'" not in html:
        html = html.replace("'orc-hd':'assets/hd-orc.js',",
                            lazy + "'orc-hd':'assets/hd-orc.js',")
    else:
        html = re.sub(r"'vampire-new-sheet':\[.*?\],", lazy, html, count=1)
    (ROOT / "index.html").write_text(html)
    print("index entries", len(new_entries), "vampire", len(out),
          "chunks", chunk_files)


def single_file(entries, quality=25):
    cards_total = 0
    parts = ["""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>吸血鬼家族展示</title><style>
body{background:#1a1014;color:#eee;font-family:sans-serif;margin:16px}
h2{color:#ffb3c2}.tier{background:#7a1f2d;color:#ffd7de;border-radius:999px;padding:2px 12px;font-size:15px;vertical-align:middle}
.bar{position:sticky;top:0;background:#1a1014ee;padding:10px 0;z-index:9}
.bar button{background:#4a1f2a;color:#fff;border:1px solid #a66;border-radius:8px;padding:8px 14px;font-size:15px;cursor:pointer}
.grid{display:flex;flex-wrap:wrap;gap:10px}
.card{background:#2a1820;border-radius:10px;padding:8px;text-align:center;width:320px;max-width:92vw}
.card canvas{width:100%;height:auto}.card div{font-size:15px;margin-top:4px}
.sec{color:#e8b4bc;font-size:14px}
.pausebtn{background:#4a1f2a;color:#fff;border:1px solid #a66;border-radius:6px;padding:4px 10px;font-size:14px;cursor:pointer}
.secin{width:70px;background:#1a1014;color:#fff;border:1px solid #a66;border-radius:6px;padding:4px 6px;font-size:15px;text-align:center}
</style></head><body><h1>吸血鬼家族（新版）</h1>
<p>全部動畫原尺寸內嵌，標籤全中文。移動定版暫定甲版，乙、丙保留未選。每支動畫下方可改播放秒數。</p>
<div class="bar"><button id="copy">複製全部秒數</button><span id="copied"></span></div>"""]
    for e in entries:
        meta = e["meta"]
        tier = TIER_ZH.get(meta.get("tier", "effect"), "")
        badge = tier if meta.get("tier") == "effect" \
            else f"{tier}・{meta.get('points', 0)}點"
        parts.append(f'<h2>{meta["name"]} <span class="tier">{badge}</span></h2>'
                     '<div class="grid">')
        for a in e["actions"]:
            spec = a["spec"]
            im = Image.open(a["dir"] / spec["atlas"])
            fw = im.width // spec["frames"]
            sec = spec.get("durationSec", 1.4)
            parts.append(
                f'<div class="card"><canvas width="{fw}" height="384" '
                f'data-frames="{spec["frames"]}" data-ms="{int(sec * 1000)}">'
                f'</canvas><img class="strip" hidden '
                f'src="{webp_b64(a["dir"] / spec["atlas"], quality, flatten=True)}">'
                f'<div>{a["label"]}</div>'
                f'<div class="sec">播放秒數 <input class="secin" type="number" '
                f'inputmode="decimal" min="0.1" step="0.05" value="{sec:.2f}"> '
                f'秒 <button class="pausebtn" type="button">暫停</button>'
                f'</div></div>')
            cards_total += 1
        parts.append("</div>")
    parts.append("""<script>
let last=performance.now();
document.getElementById('copy').onclick=async()=>{
let out=['吸血鬼動畫播放秒數'];let monster='';
document.querySelectorAll('h2,.card').forEach(el=>{
if(el.tagName==='H2'){monster=el.textContent;out.push('',monster);}
else{const name=el.querySelector('div').textContent;const sec=el.querySelector('.secin').value;out.push(monster+'｜'+name+'：'+sec+' 秒');}});
const text=out.join('\\n');
try{await navigator.clipboard.writeText(text);}
catch(e){const t=document.createElement('textarea');t.value=text;document.body.appendChild(t);t.select();document.execCommand('copy');t.remove();}
document.getElementById('copied').textContent='已複製，整串貼給萬金油即可';};
const cards=[...document.querySelectorAll('.card')].map(c=>({cv:c.querySelector('canvas'),img:c.querySelector('img'),frames:+c.querySelector('canvas').dataset.frames,ms:+c.querySelector('canvas').dataset.ms,inp:c.querySelector('.secin'),btn:c.querySelector('.pausebtn'),paused:false,acc:0,vis:true}));
const io=new IntersectionObserver(es=>es.forEach(e=>{const c=cards.find(x=>x.cv===e.target);if(c)c.vis=e.isIntersecting;}),{rootMargin:'200px'});
cards.forEach(c=>{io.observe(c.cv);c.btn.onclick=()=>{c.paused=!c.paused;c.btn.textContent=c.paused?'播放':'暫停';};});
function tick(now){const dt=now-last;last=now;
for(const c of cards){if(!c.paused)c.acc+=dt;if(!c.vis||!c.img.complete)continue;const fw=c.cv.width,fh=c.cv.height;const ms=Math.max(100,(parseFloat(c.inp.value)||c.ms/1000)*1000);const idx=Math.floor(c.acc/(ms/c.frames))%c.frames;const ctx=c.cv.getContext('2d');ctx.clearRect(0,0,fw,fh);ctx.drawImage(c.img,idx*fw,0,fw,fh,0,0,fw,fh);}
requestAnimationFrame(tick);}requestAnimationFrame(tick);
</script></body></html>""")
    out = pathlib.Path.home() / "workspace/your_files/vampire-showcase.html"
    out.write_text("".join(parts))
    print("single file", out, out.stat().st_size, "cards", cards_total)


if __name__ == "__main__":
    entries = load()
    integrate_index(entries)
    single_file(entries)
