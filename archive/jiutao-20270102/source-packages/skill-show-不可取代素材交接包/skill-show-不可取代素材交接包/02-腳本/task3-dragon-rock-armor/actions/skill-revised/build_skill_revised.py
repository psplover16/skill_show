#!/usr/bin/env python3
"""skill 地裂踐踏(改): attack take2 body + skill v3 shockwave effect,
effect timeline shifted 1 frame earlier (burst at frame 9 contact),
spatially calibrated to take2 feet. v3 originals untouched."""
import json, os
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

ROOT = os.path.expanduser('~/workspace/skill-show-20270102/task3-dragon-rock-armor/actions')
OUT = os.path.join(ROOT, 'skill-revised')
YF = os.path.expanduser('~/workspace/your_files')
SRC = ['000','006','013','019','025','032','038','044','051','057','063','070','076','082','089','095']
for d in ('atlas','frames','qc','prompt'):
    os.makedirs(os.path.join(OUT,d), exist_ok=True)

body = [Image.open(f'{ROOT}/attack/frames/frame_{i+1:02d}_source{SRC[i]}.png').convert('RGBA') for i in range(16)]
eff_old = [Image.open(f'{ROOT}/skill/frames/skill-effect-frame-{i+1:02d}.png').convert('RGBA') for i in range(16)]

# --- effect time shift: new[i] = old[i+1] (burst old10 -> new9); frame16 = decayed old16
def calibrate(im):
    """scale 0.97, paste so alpha centroid x 198.6->202.6 (take2 contact foot centroid 203),
    effect bottom 379 -> 374 baseline."""
    small = im.resize((373,373), Image.LANCZOS)
    canvas = Image.new('RGBA',(384,384),(0,0,0,0))
    canvas.alpha_composite(small,(10,4))
    return canvas

eff = []
for i in range(15):
    eff.append(calibrate(eff_old[i+1]))
tail = np.array(calibrate(eff_old[15])).astype(np.float32)
tail[:,:,3] *= 0.6
tail_im = Image.fromarray(tail.astype(np.uint8),'RGBA').filter(ImageFilter.GaussianBlur(0.8))
eff.append(tail_im)

comp = []
for b,e in zip(body,eff):
    c = b.copy(); c.alpha_composite(e); comp.append(c)

def save_frames(frames, prefix):
    for i,f in enumerate(frames):
        f.save(f'{OUT}/frames/{prefix}-frame-{i+1:02d}.png')
save_frames(body,'body'); save_frames(eff,'effect'); save_frames(comp,'composite')

def atlas(frames, name):
    a = Image.new('RGBA',(6144,384),(0,0,0,0))
    for i,f in enumerate(frames): a.alpha_composite(f,(i*384,0))
    a.save(f'{OUT}/atlas/{name}.png')
    q = a.quantize(colors=256, method=Image.FASTOCTREE)
    q.save(f'{OUT}/atlas/{name}-quantized.png', optimize=True)
    return a
atlas(body,'atlas-skill-revised-body-6144x384')
atlas(eff,'atlas-skill-revised-effect-6144x384')
atlas(comp,'atlas-skill-revised-composite-6144x384')

# --- previews on magenta (composite) / dark (effect), 4x4 contact sheets with labels
def contact(frames, bg, path, contact_idx):
    sheet = Image.new('RGB',(1536,1536),bg)
    d = ImageDraw.Draw(sheet)
    for i,f in enumerate(frames):
        x,y = (i%4)*384,(i//4)*384
        sheet.paste(f,(x,y),f)
        label = f'{i+1}/16' + (' CONTACT' if i+1==contact_idx else '')
        d.rectangle([x,y,x+190,y+28],fill=(0,0,0))
        d.text((x+8,y+6),label,fill=(255,255,255))
    sheet.save(path,quality=90)

contact(comp,(255,0,255),f'{OUT}/qc/skill-revised-composite-contact-sheet.jpg',9)
contact(eff,(24,22,28),f'{OUT}/qc/skill-revised-effect-contact-sheet.jpg',9)
contact(comp,(255,0,255),f'{YF}/岩甲地龍-skill地裂踐踏改-連續圖.jpg',9)
contact(eff,(24,22,28),f'{YF}/岩甲地龍-skill地裂踐踏改-特效連續圖.jpg',9)

def gif(frames, path):
    rgb=[]
    for f in frames:
        bg=Image.new('RGBA',(384,384),(255,0,255,255)); bg.alpha_composite(f)
        rgb.append(bg.convert('RGB'))
    rgb[0].save(path,save_all=True,append_images=rgb[1:],duration=100,loop=0)  # GIF centiseconds; spec 105ms
gif(comp,f'{YF}/岩甲地龍-skill地裂踐踏改-預覽.gif')
gif(comp,f'{OUT}/atlas/skill-revised-composite-preview-105ms.gif')
gif(eff,f'{OUT}/atlas/skill-revised-effect-preview-105ms.gif')

# --- QC
def margins(frames):
    L=T=R=B=999; per=[]
    for f in frames:
        a=np.array(f)[:,:,3]; ys,xs=np.where(a>10)
        if len(xs)==0: per.append(None); continue
        m=[int(xs.min()),int(ys.min()),int(383-xs.max()),int(383-ys.max())]
        per.append(m); L,T,R,B=min(L,m[0]),min(T,m[1]),min(R,m[2]),min(B,m[3])
    return [L,T,R,B],per

qc={'name':'skill 地裂踐踏(改)','body_source':'attack video take2 frames (not adopted as attack; attack action TBD)',
    'effect_source':'skill v3 effect frames, timeline shifted -1 frame (burst frame10->9), frame16 = old16 alpha x0.6 + blur0.8 decay tail',
    'spatial':'effect scale 0.97, paste offset (10,4): centroid x->~202.6 aligning take2 contact foot centroid 203, bottom->374 baseline',
    'spec':'16 frames, 6144x384 atlases (body/effect/composite + quantized), 105ms/frame (GIF stored 100ms), contact frame 9, baseline y=374',
    'v3_status':'skill v3 final version preserved untouched; this revised version pending acceptance'}
for name,frames in (('body',body),('effect',eff),('composite',comp)):
    m,per=margins(frames); qc[name+'_min_margins_LTRB']=m; qc[name+'_per_frame_margins']=per
# saturated yellow check on effect (no yellow ground)
yel=0
for f in eff:
    a=np.array(f).astype(int)
    yel+=int(((a[:,:,0]>180)&(a[:,:,1]>150)&(a[:,:,2]<90)&(a[:,:,3]>10)).sum())
qc['effect_saturated_yellow_px']=yel
with open(f'{OUT}/qc/qc.json','w') as fh: json.dump(qc,fh,ensure_ascii=False,indent=1)
print(json.dumps({k:v for k,v in qc.items() if 'per_frame' not in k},ensure_ascii=False,indent=1))
