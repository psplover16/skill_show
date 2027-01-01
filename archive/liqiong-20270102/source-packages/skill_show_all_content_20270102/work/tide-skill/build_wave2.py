import pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
ROOT=pathlib.Path.home()/"workspace/skill_show_work/tide-skill"
from PIL import ImageFilter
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
FRAMES=[6,12,18,24,30,36,42,48,54,60,66,72,78,84,90,96]
frames=[]
for idx,n in enumerate(FRAMES):
    canvas=Image.new("RGBA",(384,384),(0,0,0,0))
    if 5<=idx<=14:
        src=chroma(ROOT/f"frames/f{n:03d}.png")
        arr=np.asarray(src).copy(); rgb=arr[:,:,:3].astype(int); alpha=arr[:,:,3]
        blue=((rgb[:,:,2]>70)&(rgb[:,:,2]>rgb[:,:,0]+25)|(rgb[:,:,2]>160)&(rgb[:,:,1]>140)&(rgb[:,:,2]>=rgb[:,:,0]))&(alpha>25)
        blue[:300,:]=False; blue[:,:380]=False
        lab,cnt=ndimage.label(blue)
        sizes=ndimage.sum(np.ones_like(lab),lab,range(1,cnt+1))
        k=int(np.argmax(sizes))+1
        mask=lab==k
        near=ndimage.binary_dilation(mask,iterations=10)&(alpha>25)
        near[:300,:]=False; near[:,:380]=False
        out=np.zeros_like(arr); out[near]=arr[near]
        wave=Image.fromarray(out,"RGBA")
        bbox=wave.split()[3].point(lambda v:255 if v>25 else 0).getbbox()
        crop=wave.crop(bbox)
        crop=crop.resize((round(crop.width*0.60),round(crop.height*0.60)),Image.LANCZOS)
        # soften only the occluded left tail edge (bottom half), never the crest
        ca=np.asarray(crop).copy(); h,w=ca.shape[:2]
        for x in range(min(18,w)):
            t=x/18.0
            ca[int(h*0.55):,x,3]=(ca[int(h*0.55):,x,3].astype(float)*(0.15+0.85*t)).astype(np.uint8)
        ca[:int(h*0.55),:24,3]=0
        # staff inpaint v2: neutral-gray thin staff line, fill from saturated wave neighbours (wave only)
        rgb=ca[:,:,:3].astype(int); mx=rgb.max(axis=2); mn=rgb.min(axis=2)
        dark=(ca[:,:,3]>25)&(((mx<175)&((mx-mn)<50))|(mx<115))
        dark=ndimage.binary_dilation(dark,iterations=1)&(ca[:,:,3]>25)
        orig=ca.copy()
        for yy,xx in zip(*np.where(dark)):
            filled=False
            for dy,dx in ((4,0),(7,0),(11,0),(-4,0),(0,-5),(0,5),(6,-4),(6,4)):
                sy,sx=yy+dy,xx+dx
                if 0<=sy<h and 0<=sx<w and orig[sy,sx,3]>25:
                    px=orig[sy,sx,:3].astype(int)
                    if px.max()-px.min()>=50 or px.max()>=175:
                        ca[yy,xx]=orig[sy,sx]; filled=True; break
            if not filled:
                ca[yy,xx,3]=0
        crop=Image.fromarray(ca,"RGBA")
        cx=115+(idx-5)*17
        canvas.alpha_composite(crop,(round(cx-crop.width/2),374-crop.height))
        print(idx+1,n,crop.size,"cx",cx)
    frames.append(sharpen(canvas))
out=ROOT/"out"
atlas=Image.new("RGBA",(6144,384),(0,0,0,0))
for i,fr in enumerate(frames): atlas.alpha_composite(fr,(i*384,0))
atlas.save(out/"atlas-skill-wave-6144x384.png")
sheet=Image.new("RGB",(384*4,384*4),(35,47,71))
for i,fr in enumerate(frames):
    bg=Image.new("RGB",(384,384),(35,47,71)); bg.paste(fr,(0,0),fr)
    dr=ImageDraw.Draw(bg); dr.rectangle([0,0,383,383],outline=(0,255,255)); dr.text((6,6),str(i+1),fill=(255,255,0))
    sheet.paste(bg,((i%4)*384,(i//4)*384))
sheet.save(out/"preview-atlas-skill-wave.png")
gif=[]
for fr in frames:
    bg=Image.new("RGB",(384,384),(35,47,71)); bg.paste(fr,(0,0),fr); gif.append(bg)
gif[0].save(out/"tide-skill-wave.gif",save_all=True,append_images=gif[1:],duration=105,loop=0)
