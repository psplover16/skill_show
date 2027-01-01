import pathlib
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
ROOT=pathlib.Path.home()/"workspace/skill_show_work/tide-skill/out"
atlas=Image.open(ROOT/"atlas-skill-6144x384.png").convert("RGBA")
frames=[]
for i in range(16):
    fr=np.asarray(atlas.crop((i*384,0,(i+1)*384,384))).copy()
    rgb=fr[:,:,:3].astype(int); alpha=fr[:,:,3]
    blue=((rgb[:,:,2]>80)&(rgb[:,:,2]>rgb[:,:,0]+30)|(rgb[:,:,2]>170)&(rgb[:,:,1]>150)&(rgb[:,:,2]>=rgb[:,:,0]))&(alpha>25)
    blue[:180,:]=False; blue[:,:170]=False
    lab,n=ndimage.label(blue)
    canvas=Image.new("RGBA",(384,384),(0,0,0,0))
    if n:
        sizes=ndimage.sum(np.ones_like(lab),lab,range(1,n+1))
        k=int(np.argmax(sizes))+1
        if sizes[k-1]>2000:
            mask=lab==k
            near=ndimage.binary_dilation(mask,iterations=32)&(alpha>25)
            near[:180,:]=False; near[:,:170]=False
            # drop staff diagonal: dark thin pixels far above wave body
            ys,xs=np.where(mask)
            keep=near.copy()
            out=np.zeros_like(fr); out[keep]=fr[keep]
            wave=Image.fromarray(out,"RGBA")
            bbox=wave.split()[3].point(lambda v:255 if v>25 else 0).getbbox()
            crop=wave.crop(bbox)
            # taper left edge: wave tail was occluded by robe, avoid flat vertical cut
            ca=np.asarray(crop).copy()
            h,w=ca.shape[:2]
            for x in range(min(30,w)):
                t=x/30.0
                top=int(h*0.34*(1-t)**1.5)
                bot=int(h-(h*0.18)*(1-t)**1.5)
                ca[:top,x,3]=0; ca[bot:,x,3]=0
                ca[:,x,3]=(ca[:,x,3].astype(float)*(0.25+0.75*t)).astype(np.uint8)
            crop=Image.fromarray(ca,"RGBA")
            cx=115+(i-5)*17 if i>=5 else 115
            cx=min(cx,285)
            canvas.alpha_composite(crop,(round(cx-crop.width/2),374-crop.height))
            print(i+1,"wave",crop.size,"cx",cx)
        else:
            print(i+1,"small",int(sizes[k-1]))
    else:
        print(i+1,"empty")
    frames.append(canvas)
out_atlas=Image.new("RGBA",(6144,384),(0,0,0,0))
for i,fr in enumerate(frames): out_atlas.alpha_composite(fr,(i*384,0))
out_atlas.save(ROOT/"atlas-skill-wave-6144x384.png")
sheet=Image.new("RGB",(384*4,384*4),(35,47,71))
for i,fr in enumerate(frames):
    bg=Image.new("RGB",(384,384),(35,47,71)); bg.paste(fr,(0,0),fr)
    dr=ImageDraw.Draw(bg); dr.rectangle([0,0,383,383],outline=(0,255,255)); dr.text((6,6),str(i+1),fill=(255,255,0))
    sheet.paste(bg,((i%4)*384,(i//4)*384))
sheet.save(ROOT/"preview-atlas-skill-wave.png")
gif=[]
for fr in frames:
    bg=Image.new("RGB",(384,384),(35,47,71)); bg.paste(fr,(0,0),fr); gif.append(bg)
gif[0].save(ROOT/"tide-skill-wave.gif",save_all=True,append_images=gif[1:],duration=105,loop=0)
for i,fr in enumerate(frames,1):
    a=np.asarray(fr)[:,:,3]; ys,xs=np.where(a>25)
    print(i, (int(xs.min()),int(ys.min()),int(383-xs.max()),int(383-ys.max())) if len(xs) else "empty")
