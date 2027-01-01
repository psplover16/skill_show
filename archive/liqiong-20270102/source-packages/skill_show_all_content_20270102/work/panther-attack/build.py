import json, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT=pathlib.Path.home()/"workspace/skill_show_work/panther-attack"
FRAMES=[6,14,22,29,34,44,49,57,60,67,71,75,81,86,91,96]
SCALE=0.48; OX=19; OY=42
def chroma_panther(path):
    a=np.asarray(Image.open(path).convert("RGB")).astype(np.int32)
    score=np.minimum(a[:,:,0],a[:,:,2])-a[:,:,1]
    alpha=np.clip((170-score)/80.0,0,1)
    rgb=a.astype(np.float32)
    excess=np.minimum(rgb[:,:,0],rgb[:,:,2])-rgb[:,:,1]
    mask=excess>60
    for c in (0,2):
        rgb[:,:,c]=np.where(mask,np.minimum(rgb[:,:,c],rgb[:,:,1]+np.maximum(excess-60,0)*0.5),rgb[:,:,c])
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
    src=chroma_panther(ROOT/f"frames/f{n:03d}.png")
    canvas=Image.new("RGBA",(384,384),(0,0,0,0))
    canvas.alpha_composite(src.resize((346,346),Image.LANCZOS),(OX,OY))
    fr=sharpen(canvas); frames.append(fr)
    a=np.asarray(fr)[:,:,3]; ys,xs=np.where(a>25)
    qc.append((idx,n,int(xs.min()),int(ys.min()),int(383-xs.max()),int(383-ys.max())))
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
gif[0].save(out/"panther-attack.gif",save_all=True,append_images=gif[1:],duration=70,loop=0)
for r in qc: print(r)
print("worst L/T/R",min(r[2] for r in qc),min(r[3] for r in qc),min(r[4] for r in qc))
