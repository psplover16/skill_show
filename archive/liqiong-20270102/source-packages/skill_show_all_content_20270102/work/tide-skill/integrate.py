import base64, io, json, pathlib, re
from PIL import Image
work=pathlib.Path.home()/"workspace/skill_show_work/tide-skill/out"
repo=pathlib.Path.home()/"workspace/skill_show"
fam=repo/"families/elf/elf-tide-maiden"
im=Image.open(work/"atlas-skill-6144x384.png").convert("RGBA")
q=im.quantize(colors=256,method=Image.FASTOCTREE)
buf=io.BytesIO(); q.save(buf,format="PNG",optimize=True); data=buf.getvalue()
(fam/"atlas-skill-6144x384.png.b64").write_bytes(base64.b64encode(data))
old=fam/"atlas-skill-4608x384.png.b64"
if old.exists(): old.unlink(); print("removed old skill 4608")
print("skill atlas",im.size,len(data))
mp=fam/"monster.json"; m=json.loads(mp.read_text())
m["actions"]["skill"].update(atlas="atlas-skill-6144x384.png",frames=16,durationSec=1.68,
 notes="2027-01-01 技能潮汐衝擊重生 take2抽16格(來源格6/12/18/24/30/36/42/48/54/60/66/72/78/84/90/96) scale0.60(720源) 105ms/格 總長1.68秒 銳化v20 基準y=374 邊距L/T/R>=28 錨點步移<=0.77px 水浪含本體未拆分")
mp.write_text(json.dumps(m,ensure_ascii=False,indent=2)+"\n")
sp=repo/"docs/showcase-20270101/elf-tide-maiden.html"; s=sp.read_text()
match=re.search(r"const DATA=(\[.*?\]);\nconst grid",s,re.S); d=json.loads(match.group(1))
for c in d:
    if c["title"]=="潮月巫女 主動技能":
        c["src"]="data:image/png;base64,"+base64.b64encode(data).decode()
        c["note"]="2027-01-01 潮汐衝擊重生16格 scale0.60 105ms/格 總長1.68秒 水浪向右推進"
        c["frames"]=16; c["durationSec"]=1.68
new=s[:match.start(1)]+json.dumps(d,ensure_ascii=False)+s[match.end(1):]
sp.write_text(new)
(work/"elf-tide-maiden-showcase-skill16.html").write_text(new)
print("showcase bytes",len(new),[(c["title"],c["frames"]) for c in d])
