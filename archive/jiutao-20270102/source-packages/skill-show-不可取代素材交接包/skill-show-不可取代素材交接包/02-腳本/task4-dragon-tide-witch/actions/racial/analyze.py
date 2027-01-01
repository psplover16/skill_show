#!/usr/bin/env python3
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parent
RAW=ROOT/'frames-source96'; QC=ROOT/'qc'; QC.mkdir(exist_ok=True)
def key_alpha(rgb):
    a=rgb.astype(np.int16); r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    excess=(np.minimum(r,b)-g).astype(np.int32)
    return np.clip((90-excess)*255//65,0,255).astype(np.uint8)
def bbox(alpha,thresh=10):
    ys,xs=np.where(alpha>thresh)
    return [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else None
paths=sorted(RAW.glob('frame_*.png'))
rows=[]
for i,p in enumerate(paths):
    im=Image.open(p).convert('RGB'); W,H=im.size
    bb=bbox(key_alpha(np.array(im)))
    margins=[bb[0],bb[1],W-1-bb[2],H-1-bb[3]]
    rows.append((i,bb,margins))
    print(i,bb,'marginsLTR B',margins,'w',bb[2]-bb[0]+1,'h',bb[3]-bb[1]+1)
mins=[min(r[2][k] for r in rows) for k in range(4)]
touch=[r[0] for r in rows if min(r[2])<=0]
print('n',len(paths),'min_margins_LTRB',mins,'touch',touch)
print('global_bbox',[min(r[1][0] for r in rows),min(r[1][1] for r in rows),max(r[1][2] for r in rows),max(r[1][3] for r in rows)])
# contact sheets: every 4 frames (24) + every 2 in middle
for name,sel,cols,thumb in [('contact-96-step4.jpg',list(range(0,96,4)),6,240),('contact-mid-step2.jpg',list(range(24,80,2)),7,200)]:
    rows_n=(len(sel)+cols-1)//cols
    sheet=Image.new('RGB',(cols*thumb,rows_n*(thumb+20)),(255,0,255)); d=ImageDraw.Draw(sheet)
    for i,src in enumerate(sel):
        im=Image.open(paths[src]).convert('RGB').resize((thumb,thumb),Image.LANCZOS)
        x=(i%cols)*thumb; y=(i//cols)*(thumb+20); sheet.paste(im,(x,y+20))
        d.rectangle([x,y,x+110,y+20],fill=(0,0,0)); d.text((x+4,y+4),f'src {src}',fill=(255,255,255))
    sheet.save(QC/name,quality=90); print(name,sheet.size,sel)
