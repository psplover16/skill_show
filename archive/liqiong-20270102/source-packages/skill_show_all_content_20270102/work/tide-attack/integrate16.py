import base64, io, json, pathlib, re
from PIL import Image
work=pathlib.Path.home()/"workspace/skill_show_work/tide-attack/out16"
repo=pathlib.Path.home()/"workspace/skill_show"
fam=repo/"families/elf/elf-tide-maiden"
names=["atlas-attack-6144x384","atlas-attack-body-6144x384","atlas-projectile-waterball-6144x384","atlas-attack-combined-6144x384"]
quant={}
for name in names:
    im=Image.open(work/f"{name}.png").convert("RGBA")
    q=im.quantize(colors=256, method=Image.FASTOCTREE)
    buf=io.BytesIO(); q.save(buf,format="PNG",optimize=True)
    quant[name]=buf.getvalue()
    (fam/f"{name}.png.b64").write_bytes(base64.b64encode(quant[name]))
    print(name, im.size, len(quant[name]))
# remove old 8-frame attack atlases
for old in ["atlas-attack-3072x384","atlas-attack-body-3072x384","atlas-projectile-waterball-3072x384","atlas-attack-combined-3072x384"]:
    p=fam/f"{old}.png.b64"
    if p.exists(): p.unlink(); print("removed",old)
mp=fam/"monster.json"; m=json.loads(mp.read_text())
a=m["actions"]["attack"]
a.update(atlas="atlas-attack-6144x384.png", frames=16, durationSec=1.12, releaseFrame=10,
  notes="2027-01-01 普攻水球重生 take5同影片改抽16格(來源格12/18/23/29/34/40/46/51/57/60/68/76/82/88/92/96) scale0.54(720源) 70ms/格 總長1.12秒 釋放格10 銳化v20 基準y=374 邊距L/T/R>=25 錨點步移<=0.94px(第12格左移1px微調) 文兵確認影片不重生")
a["projectile"].update(atlas="atlas-projectile-waterball-6144x384.png", frames=16,
  bodyAtlas="atlas-attack-body-6144x384.png", combinedAtlas="atlas-attack-combined-6144x384.png", releaseFrame=10,
  notes="水球三版16格:本體(釋放格10後去水球)/投射物(1-4格空,5-9蓄力,10-16飛行完整一顆)/合成預覽;杖端寶珠保留")
mp.write_text(json.dumps(m,ensure_ascii=False,indent=2)+"\n")
sp=repo/"docs/showcase-20270101/elf-tide-maiden.html"; s=sp.read_text()
match=re.search(r"const DATA=(\[.*?\]);\nconst grid",s,re.S); data=json.loads(match.group(1))
notes={"潮月巫女 普攻":("atlas-attack-6144x384","2027-01-01 重生take5同影片16格 釋放格10 scale0.54 70ms/格 總長1.12秒"),
"潮月巫女 投射物水球":("atlas-projectile-waterball-6144x384","水球投射物16格:由左往右水平飛行 y=192"),
"潮月巫女 普攻本體":("atlas-attack-body-6144x384","普攻本體16格:純巫女施法 全格無水球"),
"潮月巫女 普攻合成預覽":("atlas-attack-combined-6144x384","合成預覽16格=本體+水球")}
for d in data:
    if d["title"] in notes:
        name,note=notes[d["title"]]
        d["src"]="data:image/png;base64,"+base64.b64encode(quant[name]).decode()
        d["note"]=note; d["frames"]=16; d["durationSec"]=1.12
new=s[:match.start(1)]+json.dumps(data,ensure_ascii=False)+s[match.end(1):]
sp.write_text(new)
(work/"elf-tide-maiden-showcase-16f.html").write_text(new)
print("showcase bytes",len(new),[(d["title"],d["frames"]) for d in data])
