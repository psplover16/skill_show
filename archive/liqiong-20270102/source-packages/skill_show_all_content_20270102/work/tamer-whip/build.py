import json, pathlib, base64, io, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT=pathlib.Path.home()/"workspace/skill_show_work/tamer-whip"
REPO=pathlib.Path.home()/"workspace/skill_show"
FRAMES=[1,9,17,25,33,41,49,54,58,61,65,70,76,83,90,96]
SCALE=0.58; OX=-28; OY=-28; MS=60; SIZE=round(720*SCALE)
def chroma(path):
    a=np.asarray(Image.open(path).convert("RGB")).astype(np.int32)
    score=np.minimum(a[:,:,0],a[:,:,2])-a[:,:,1]
    alpha=np.clip((90-score)/70.0,0,1)
    rgb=a.astype(np.float32)
    excess=np.minimum(rgb[:,:,0],rgb[:,:,2])-rgb[:,:,1]
    mask=excess>0
    for c in (0,2):
        rgb[:,:,c]=np.where(mask,np.minimum(rgb[:,:,c],rgb[:,:,1]+np.maximum(excess-40,0)*0.3),rgb[:,:,c])
    rgba=np.dstack([np.clip(rgb,0,255).astype(np.uint8),(alpha*255).astype(np.uint8)])
    im=Image.fromarray(rgba,"RGBA")
    im.putalpha(im.split()[3].filter(ImageFilter.MinFilter(3)))
    return im
def sharpen(im):
    r,g,b,a=im.split()
    rgb=Image.merge("RGB",(r,g,b)).filter(ImageFilter.UnsharpMask(radius=2,percent=150,threshold=1))
    rgb.putalpha(a); return rgb
frames=[]; qc=[]
for idx,n in enumerate(FRAMES,1):
    a=np.asarray(Image.open(ROOT/f"frames/f{n:03d}.png").convert("RGB")).astype(int)
    score=np.minimum(a[:,:,0],a[:,:,2])-a[:,:,1]
    ys,xs=np.where(score<120)
    src_m=[int(xs.min()),int(ys.min()),int(719-xs.max()),int(719-ys.max())]
    src=chroma(ROOT/f"frames/f{n:03d}.png")
    canvas=Image.new("RGBA",(384,384),(0,0,0,0))
    canvas.alpha_composite(src.resize((SIZE,SIZE),Image.LANCZOS),(OX,OY))
    fr=sharpen(canvas); frames.append(fr)
    al=np.asarray(fr)[:,:,3]; ys,xs=np.where(al>25)
    qc.append({"frame":idx,"source":n,"srcMargins":src_m,"atlasMargins":[int(xs.min()),int(ys.min()),int(383-xs.max()),int(383-ys.max())]})
out=ROOT/"out"; out.mkdir(exist_ok=True)
atlas=Image.new("RGBA",(6144,384),(0,0,0,0))
for i,fr in enumerate(frames): atlas.alpha_composite(fr,(i*384,0))
atlas.save(out/"atlas-attack-6144x384.png")
sheet=Image.new("RGB",(384*4,384*4),(35,47,71))
for i,fr in enumerate(frames):
    bg=Image.new("RGB",(384,384),(35,47,71)); bg.paste(fr,(0,0),fr)
    dr=ImageDraw.Draw(bg); dr.rectangle([0,0,383,383],outline=(0,255,255)); dr.text((6,6),str(i+1),fill=(255,255,0))
    sheet.paste(bg,((i%4)*384,(i//4)*384))
sheet.save(out/"preview-atlas-attack.png")
gif=[]
for fr in frames:
    bg=Image.new("RGB",(384,384),(35,47,71)); bg.paste(fr,(0,0),fr); gif.append(bg)
gif[0].save(out/"tamer-whip.gif",save_all=True,append_images=gif[1:],duration=MS,loop=0)
(out/"qc.json").write_text(json.dumps(qc,ensure_ascii=False,indent=1))
for r in qc: print(r)
print("worst atlas L/T/R",min(r["atlasMargins"][0] for r in qc),min(r["atlasMargins"][1] for r in qc),min(r["atlasMargins"][2] for r in qc))
q=atlas.quantize(colors=256,method=Image.FASTOCTREE)
buf=io.BytesIO(); q.save(buf,format="PNG",optimize=True)
b64=base64.b64encode(buf.getvalue()).decode()
(REPO/"families/elf/elf-panther-tamer/atlas-attack-6144x384.png.b64").write_text(b64)
print("b64",len(b64))
mp=REPO/"families/elf/elf-panther-tamer/monster.json"
mj=json.loads(mp.read_text())
mj["actions"]["attack"]={"name":"attack","atlas":"atlas-attack-6144x384.png","frames":16,"durationSec":0.96,"loop":False,"contactFrame":10,
 "notes":"2027-01-02 普攻短鞭抽擊(中距範圍100)take3抽16格(來源格"+"/".join(map(str,FRAMES))+") scale0.58(720源) 60ms/格 總長0.96秒 接觸格10鞭梢命中最伸展 銳化v20 基準y=374 圖集邊距L/T/R>=25 無彎刀無投射物 取代舊彎刀版"}
mp.write_text(json.dumps(mj,ensure_ascii=False,indent=2)+"\n")
sp=REPO/"docs/showcase-20270101/elf-panther-tamer.html"
s2=sp.read_text(); m=re.search(r'const DATA=(\[.*?\]);',s2,re.S)
data=json.loads(m.group(1))
card={"title":"影豹馴獸師 普攻短鞭","frames":16,"durationSec":0.96,"src":"data:image/png;base64,"+b64,
 "note":"2027-01-02 短鞭抽擊16格 中距100 接觸格10鞭梢命中 60ms/格 總長0.96秒"}
data=[d for d in data if "普攻" not in d.get("title","")]+[card]
s2=s2[:m.start(1)]+json.dumps(data,ensure_ascii=False)+s2[m.end(1):]
sp.write_text(s2); (out/"elf-panther-tamer-showcase.html").write_text(s2)
print("showcase bytes",len(s2),"cards",len(data),[d.get("title") for d in data])
