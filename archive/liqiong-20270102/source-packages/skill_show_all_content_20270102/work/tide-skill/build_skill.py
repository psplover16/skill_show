import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path.home()/"workspace/skill_show_work/tide-attack"))
# reuse chroma/anchor/sharpen/margins by exec of definitions (avoid main)
src_text = (pathlib.Path.home()/"workspace/skill_show_work/tide-attack/build_attack16.py").read_text()
defs = src_text.split("def main()")[0]
g = {}
exec(defs, g)
chroma, sharpen, margins = g["chroma"], g["sharpen"], g["margins"]
def anchor_x(im):
    a=np.asarray(im)[:,:,3].astype(float)
    region=np.zeros_like(a); region[220:460,180:360]=a[220:460,180:360]
    ys,xs=np.mgrid[0:720,0:720]
    return float((region*xs).sum()/region.sum())
import numpy as np
from PIL import Image, ImageDraw
ROOT = pathlib.Path.home()/"workspace/skill_show_work/tide-skill"
FRAMES = [6,12,18,24,30,36,42,48,54,60,66,72,78,84,90,96]
SCALE = 0.60; BASELINE = 374; TARGET = 125.0
frames=[]; qc=[]
for idx,n in enumerate(FRAMES,1):
    src = chroma(ROOT/f"frames/f{n:03d}.png")
    alpha = np.asarray(src)[:,:,3]
    ys,xs = np.where(alpha>25)
    oy = round(BASELINE-(ys.max()+1)*SCALE)
    ox = round(TARGET-anchor_x(src)*SCALE)
    size=round(720*SCALE)
    canvas=Image.new("RGBA",(384,384),(0,0,0,0))
    canvas.alpha_composite(src.resize((size,size),Image.LANCZOS),(ox,oy))
    fr=sharpen(canvas); frames.append(fr)
    a=np.asarray(Image.open(ROOT/f"frames/f{n:03d}.png").convert("RGB")).astype(int)
    m=(np.minimum(a[:,:,0],a[:,:,2])-a[:,:,1])<80
    yy,xx=np.where(m)
    qc.append(dict(atlas_frame=idx,source_frame=n,
      source_margins=dict(L=int(xx.min()),T=int(yy.min()),R=int(719-xx.max()),B=int(719-yy.max())),
      atlas=margins(fr)))
out=ROOT/"out"; out.mkdir(exist_ok=True)
atlas=Image.new("RGBA",(6144,384),(0,0,0,0))
for i,fr in enumerate(frames): atlas.alpha_composite(fr,(i*384,0))
atlas.save(out/"atlas-skill-6144x384.png")
sheet=Image.new("RGB",(384*4,384*4),(35,47,71))
for i,fr in enumerate(frames):
    bg=Image.new("RGB",(384,384),(35,47,71)); bg.paste(fr,(0,0),fr)
    dr=ImageDraw.Draw(bg); dr.rectangle([0,0,383,383],outline=(0,255,255)); dr.text((6,6),str(i+1),fill=(255,255,0))
    sheet.paste(bg,((i%4)*384,(i//4)*384))
sheet.save(out/"preview-atlas-skill.png")
gif=[Image.new("RGB",(384,384),(35,47,71)) for _ in frames]
for bg,fr in zip(gif,frames): bg.paste(fr,(0,0),fr)
gif[0].save(out/"tide-skill.gif",save_all=True,append_images=gif[1:],duration=105,loop=0)
(out/"qc.json").write_text(json.dumps(dict(scale=SCALE,baseline=BASELINE,frames=qc),ensure_ascii=False,indent=2))
for r in qc: print(r["atlas_frame"],"src",r["source_frame"],"srcM",r["source_margins"],"atlas",r["atlas"])
print("worst L/T/R",min(r["atlas"]["L"] for r in qc),min(r["atlas"]["T"] for r in qc),min(r["atlas"]["R"] for r in qc))
# anchor steps
anchors=[]
for fr in frames:
    a=np.asarray(fr)[:,:,3].astype(float)
    region=np.zeros_like(a); region[125:270,70:180]=a[125:270,70:180]
    ys,xs=np.mgrid[0:384,0:384]
    anchors.append(round(float((region*xs).sum()/region.sum()),2))
print("anchor",anchors,"max step",max(abs(anchors[i+1]-anchors[i]) for i in range(15)))
