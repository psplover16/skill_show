#!/usr/bin/env python3
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parent
RAW=ROOT/'frames-source96'; QC=ROOT/'qc'; QC.mkdir(exist_ok=True)
def key_alpha(rgb):
    a=rgb.astype(np.int16); r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    excess=(np.minimum(r,b)-g).astype(np.int32)
    return np.clip((90-excess)*255//65,0,255).astype(np.uint8)
paths=sorted(RAW.glob('frame_*.png'))
rows=[]; alphas=[]
for i,p in enumerate(paths):
    im=Image.open(p).convert('RGB'); al=key_alpha(np.array(im)); alphas.append(al)
    ys,xs=np.where(al>10)
    bb=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    m=[bb[0],bb[1],719-bb[2],719-bb[3]]
    rows.append(dict(frame=i,bbox=bb,margins=m,w=bb[2]-bb[0]+1,h=bb[3]-bb[1]+1,
                     centroid=[round(float(xs.mean()),1),round(float(ys.mean()),1)]))
mins=[min(r['margins'][k] for r in rows) for k in range(4)]
print('n',len(paths),'min_margins_LTRB',mins,'touch',[r['frame'] for r in rows if min(r['margins'])<=0])
print('w range',min(r['w'] for r in rows),max(r['w'] for r in rows),'h range',min(r['h'] for r in rows),max(r['h'] for r in rows))
for i in range(0,96,6): print(rows[i])
# alpha IoU / diff for loop candidates
def iou(i,j):
    A=alphas[i]>10; B=alphas[j]>10
    return round(float((A&B).sum()/(A|B).sum()),4)
for pair in [(0,48),(0,95),(0,47),(42,48),(42,0),(90,0),(42,47),(6,54),(0,24)]:
    print('iou',pair,iou(*pair))
# contact sheet every 6
sel=list(range(0,96,6))
sheet=Image.new('RGB',(1440,1520),(255,0,255)); d=ImageDraw.Draw(sheet)
for i,src in enumerate(sel):
    im=Image.open(paths[src]).convert('RGB').resize((360,360),Image.LANCZOS)
    x=(i%4)*360; y=(i//4)*380; sheet.paste(im,(x,y+20))
    d.rectangle([x,y,x+150,y+20],fill=(0,0,0)); d.text((x+4,y+4),f'src {src}',fill=(255,255,255))
sheet.save(QC/'contact-sheet-every6.jpg',quality=92)
# lower-body crop sheet candidate 0..42 step6 enlarged
sel2=[0,6,12,18,24,30,36,42]
sheet2=Image.new('RGB',(1440,760),(255,0,255)); d=ImageDraw.Draw(sheet2)
for i,src in enumerate(sel2):
    im=Image.open(paths[src]).convert('RGB').crop((100,350,620,720)).resize((360,256),Image.LANCZOS)
    x=(i%4)*360; y=(i//4)*380; sheet2.paste(im,(x,y+20))
    d.rectangle([x,y,x+150,y+20],fill=(0,0,0)); d.text((x+4,y+4),f'candidate src {src}',fill=(255,255,255))
sheet2.save(QC/'contact-sheet-candidate-lower.jpg',quality=92)
(QC/'source96-bbox.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf-8')
print('done')
