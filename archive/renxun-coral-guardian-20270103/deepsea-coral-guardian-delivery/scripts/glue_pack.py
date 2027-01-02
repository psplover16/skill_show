#!/usr/bin/env python3
"""非ASF膠水: 合併clips manifest、atlas條/cells兩版/GIF/overview/compare/統計。
縮放對齊由ASF scale_frames.py完成(scaled/),clips/export由ASF工具完成。"""
import json,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
BASE=Path(__file__).resolve().parent.parent/'source'; OUT=BASE.parent/'atlas'
sys.path.insert(0,str(Path(__file__).resolve().parent)); import pack_helpers as P
SETS=[('idle',88,'cycle'),('move-a',70,'cycle'),('attack',70,'oneshot'),('skill',105,'oneshot'),
('racial',105,'oneshot'),('death',140,'oneshot'),('skill-effect',105,'oneshot'),
('racial-effect',105,'oneshot'),('attack-effect',70,'oneshot')]
# combined manifest
frames=[];clips={}
for name,ms,loop in SETS:
    idx=[]
    for i in range(1,17):
        frames.append({'name':f'{name}-f{i:02d}','file':f'scaled/{name}/frames/f{i:02d}.png'});idx.append(len(frames)-1)
    clips[name]={'frames':idx,'duration_ms':ms,'loop_policy':loop,'role':'fx' if 'effect' in name else 'enemy'}
man={'schema':'generate2dsprite.animation_clips.v2','frames':frames,'anchor_px':[192,374],
 'clips':clips,'states':{'idle':'idle','moving':'move-a'},'sampling':'linear','pixel_art':False,
 'art_source':'host_image','body_height_px':268}
(OUT/'clips.json').write_text(json.dumps(man,ensure_ascii=False,indent=2))
# cells/atlas/gif
(OUT/'cells').mkdir(exist_ok=True)
stats={}
for name,ms,loop in SETS:
    cells=[]
    for i in range(1,17):
        im=Image.open(OUT/f'scaled/{name}/frames/f{i:02d}.png').convert('RGBA');cells.append(im)
        im.save(OUT/f'cells/{name}-f{i:02d}.png')
        arr=np.asarray(im).astype(np.float32)
        Image.fromarray(np.clip(P.sharpen(arr),0,255).astype(np.uint8),'RGBA').save(OUT/f'cells/{name}-f{i:02d}-sharpened.png')
    for suffix,src in [('',cells),('-sharpened',[Image.open(OUT/f'cells/{name}-f{i:02d}-sharpened.png') for i in range(1,17)])]:
        atlas=Image.new('RGBA',(6144,384),(0,0,0,0))
        for i,c in enumerate(src): atlas.paste(c,(i*384,0))
        atlas.save(OUT/f'atlas-{name}-6144x384{suffix}.png')
        gif=[Image.new('RGB',(384,384),(10,31,60)) for _ in src]
        for g,c in zip(gif,src): g.paste(c,(0,0),c)
        gif[0].save(OUT/f'preview-{name}{suffix}.gif',save_all=True,append_images=gif[1:],duration=ms,loop=0)
    rows=[]
    for c in cells:
        a=np.asarray(c)[...,3];ys,xs=np.where(a>24)
        rows.append([int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1])
    stats[name]=rows
(OUT/'stats.json').write_text(json.dumps(stats,indent=1))
# overview 9 rows
ov=Image.new('RGB',(16*192,9*212),(10,31,60));d=ImageDraw.Draw(ov)
for r,(name,ms,loop) in enumerate(SETS):
    d.text((4,r*212+2),name,fill=(255,255,255))
    for i in range(16):
        c=Image.open(OUT/f'cells/{name}-f{i+1:02d}.png').resize((192,192),Image.LANCZOS)
        ov.paste(c,(i*192,r*212+20),c)
ov.save(OUT/'overview.png')
# compare attack/move/death old vs new
rows=[]
for name in ['attack','move-a','death']:
    for label,path in [('old',BASE/f'atlas/atlas-{name}-6144x384.png'),('asf',OUT/f'atlas-{name}-6144x384.png')]:
        rows.append((f'{name} {label}',Image.open(path).convert('RGBA')))
cmp=Image.new('RGB',(16*192,6*212),(10,31,60));d=ImageDraw.Draw(cmp)
for r,(label,atlas) in enumerate(rows):
    d.text((4,r*212+2),label,fill=(255,255,0))
    for i in range(16):
        c=atlas.crop((i*384,0,i*384+384,384)).resize((192,192),Image.LANCZOS)
        cmp.paste(c,(i*192,r*212+20),c)
cmp.save(OUT/'compare.png')
print('glue done')
for n,r in stats.items():
    print(n,'L',min(x[0] for x in r),'R',min(384-x[2] for x in r),'T',min(x[1] for x in r),
          'bot',min(x[3] for x in r),max(x[3] for x in r),'w',min(x[2]-x[0] for x in r),max(x[2]-x[0] for x in r),
          'h',min(x[3]-x[1] for x in r),max(x[3]-x[1] for x in r))
