#!/usr/bin/env python3
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parent; RAW=ROOT/'frames-source96'; QC=ROOT/'qc'
def alpha(rgb):
    a=rgb.astype(np.int16); excess=(np.minimum(a[:,:,0],a[:,:,2])-a[:,:,1]).astype(np.int32)
    return np.clip((90-excess)*255//65,0,255).astype(np.uint8)
paths=sorted(RAW.glob('frame_*.png'))
alphas=[alpha(np.array(Image.open(p).convert('RGB'))) for p in paths]
def iou(i,j):
    A=alphas[i]>10; B=alphas[j]>10; return round(float((A&B).sum()/(A|B).sum()),4)
cands={'A_step6_0-42':[0,6,12,18,24,30,36,42],'B_cycle42':[0,5,11,16,21,26,32,37],
'C_cycle42b':[42,47,53,58,63,68,74,79],'D_cycle48':[0,6,12,18,24,30,36,42]}
for name,sel in cands.items():
    steps=[iou(sel[i],sel[i+1]) for i in range(7)]+[iou(sel[-1],sel[0])]
    print(name,sel,'step_iou',steps)
for name,sel in [('B',[0,5,11,16,21,26,32,37]),('C',[42,47,53,58,63,68,74,79])]:
    sheet=Image.new('RGB',(1440,760),(255,0,255)); d=ImageDraw.Draw(sheet)
    for i,src in enumerate(sel):
        im=Image.open(paths[src]).convert('RGB').resize((360,360),Image.LANCZOS)
        x=(i%4)*360; y=(i//4)*380; sheet.paste(im,(x,y+20))
        d.rectangle([x,y,x+170,y+20],fill=(0,0,0)); d.text((x+4,y+4),f'{name}{i+1} src {src}',fill=(255,255,255))
    sheet.save(QC/f'contact-sheet-candidate-{name}.jpg',quality=92)
print('done')
