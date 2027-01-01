import os, sys, json
sys.path.insert(0,os.path.expanduser('~/workspace/skill-show-poisoner-walk/work'))
from keying import key_magenta
from PIL import Image, ImageFilter, ImageDraw
import numpy as np
root=os.path.expanduser('~/workspace/skill-show-hammer-walk')
samples=[34,40,46,52,58,64,70,76]
frames=[key_magenta(Image.open(f'{root}/work/frames-v1/f{s:03d}.png').convert('RGB')) for s in samples]
print('src bboxes',[f.getchannel('A').getbbox() for f in frames])
# torso template match, x100-460 y40-320 (basket+hood+torso, exclude flask arm)
def torso(rgba):
    a=np.asarray(rgba).astype(np.float32); alpha=a[:,:,3:4]/255.0
    return (a[:,:,:3]*alpha)[40:320,100:460]
ref=torso(frames[0]); shifts=[]
for fr in frames:
    t=torso(fr); best=None
    for dx in range(-8,9):
        d=np.abs(np.roll(t,dx,axis=1)[:,15:-15]-ref[:,15:-15]).mean()
        if best is None or d<best[0]: best=(d,dx)
    shifts.append(best[1])
print('anchor_shift_x_src',shifts)
crop_box=(60,10,650,690); scale=0.476
sw,sh=round((crop_box[2]-crop_box[0])*scale),round((crop_box[3]-crop_box[1])*scale)
max_bottom=max(f.getchannel('A').getbbox()[3] for f in frames)
paste_x=(384-sw)//2; paste_y=373-round((max_bottom-crop_box[1])*scale)
print('scale',scale,'scaled',sw,sh,'paste',paste_x,paste_y,'max_bottom_src',max_bottom)
def anchor_x(final):
    arr=np.asarray(final)[:,:,3].astype(np.float64)
    band=arr[60:240,60:300]; xs=np.arange(60,300)
    return float((band.sum(axis=0)*xs).sum()/band.sum())
canvases=[]
for fr,dx in zip(frames,shifts):
    shifted=Image.new('RGBA',fr.size,(0,0,0,0)); shifted.paste(fr,(dx,0))
    crop=shifted.crop(crop_box).resize((sw,sh),Image.LANCZOS)
    canvas=Image.new('RGBA',(384,384),(0,0,0,0)); canvas.alpha_composite(crop,(paste_x,paste_y))
    canvases.append(canvas)
anchors=[anchor_x(c) for c in canvases]; med=float(np.median(anchors))
print('anchors pre',[round(a,2) for a in anchors],'median',round(med,2))
out_frames=[]; qc=[]
for s,canvas,anc,dx in zip(samples,canvases,anchors,shifts):
    fx=int(round(med-anc))
    shifted=Image.new('RGBA',(384,384),(0,0,0,0)); shifted.alpha_composite(canvas,(fx,0))
    arr=np.asarray(shifted).copy()
    arr[:,:,3]=np.clip((arr[:,:,3].astype(np.float32)-35)/220*255,0,255).astype(np.uint8)
    shifted=Image.fromarray(arr,'RGBA')
    r,g,b,a=shifted.split()
    rgb=Image.merge('RGB',(r,g,b)).filter(ImageFilter.UnsharpMask(radius=2,percent=150,threshold=1))
    final=rgb.convert('RGBA'); final.putalpha(a)
    fx2=int(round(168.0-anchor_x(final)))
    if fx2:
        tmp=Image.new('RGBA',(384,384),(0,0,0,0)); tmp.alpha_composite(final,(fx2,0)); final=tmp
    out_frames.append(final)
    bb=final.getchannel('A').getbbox()
    qc.append(dict(src_frame=s,anchor_shift_x_src=dx,final_shift_x=fx,bbox=list(bb),char_w=bb[2]-bb[0],char_h=bb[3]-bb[1],
                   margin_l=bb[0],margin_r=384-bb[2],margin_t=bb[1],baseline_y=bb[3],anchor_x=round(anchor_x(final),2)))
    print(qc[-1])
steps=[abs(qc[(i+1)%8]['anchor_x']-qc[i]['anchor_x']) for i in range(8)]
print('anchor steps',[round(x,2) for x in steps],'max',round(max(steps),2))
os.makedirs(f'{root}/out-final',exist_ok=True)
atlas=Image.new('RGBA',(3072,384),(0,0,0,0))
for i,fr in enumerate(out_frames): atlas.alpha_composite(fr,(i*384,0))
atlas.save(f'{root}/out-final/atlas-move-3072x384.png')
sheet=Image.new('RGB',(3072,420),(24,32,48)); dr=ImageDraw.Draw(sheet)
for i,fr in enumerate(out_frames):
    sheet.paste(fr,(i*384,0),fr); dr.rectangle([i*384,0,(i+1)*384-1,383],outline=(120,140,170))
    dr.text((i*384+10,392),f'{i+1} (f{samples[i]})',fill=(255,255,255))
sheet.save(f'{root}/out-final/frames-labeled.png')
# zoom sheets: hands and feet/flasks
for name,box,zoom in [('zoom-hands',(200,80,384,300),2),('zoom-feet-flasks',(30,200,340,384),2)]:
    w,h=(box[2]-box[0])*zoom,(box[3]-box[1])*zoom
    zs=Image.new('RGB',(w*4,(h+24)*2),(24,32,48)); zd=ImageDraw.Draw(zs)
    for i,fr in enumerate(out_frames):
        crop=fr.crop(box).resize((w,h),Image.NEAREST)
        x=(i%4)*w; y=(i//4)*(h+24)
        zs.paste(crop,(x,y),crop); zd.text((x+8,y+h+5),f'{i+1} (f{samples[i]})',fill=(255,255,0))
    zs.save(f'{root}/out-final/{name}.png')
gif=[]
for fr in out_frames:
    bg=Image.new('RGBA',(384,384),(24,32,48,255)); bg.alpha_composite(fr)
    gif.append(bg.convert('P',palette=Image.ADAPTIVE,colors=256))
gif[0].save(f'{root}/out-final/move.gif',save_all=True,append_images=gif[1:],duration=146,loop=0)
json.dump(dict(samples=samples,period=48,scale=scale,crop=list(crop_box),anchor_steps=[round(x,2) for x in steps],frames=qc),
          open(f'{root}/out-final/qc.json','w'),ensure_ascii=False,indent=1)
print('saved out-final')
