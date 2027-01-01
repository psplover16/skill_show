#!/usr/bin/env python3
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
RAW = ROOT/'frames-source96'; QC = ROOT/'qc'; QC.mkdir(exist_ok=True)
paths = sorted(RAW.glob('frame_*.png'))

def key_alpha(rgb):
    a = rgb.astype(np.int16); r,g,b = a[:,:,0],a[:,:,1],a[:,:,2]
    excess = (np.minimum(r,b)-g).astype(np.int32)
    return np.clip((90-excess)*255//65,0,255).astype(np.uint8)

rows=[]
for i,p in enumerate(paths):
    im = Image.open(p).convert('RGB'); W,H = im.size
    alpha = key_alpha(np.array(im))
    ys,xs = np.where(alpha>10)
    bb=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    margins=[bb[0],bb[1],W-1-bb[2],H-1-bb[3]]
    # centroid + bottom-most x range (feet/paw)
    rows.append(dict(frame=i,bbox=bb,margins=margins,touch=bool(min(margins)<=0),
                     w=bb[2]-bb[0]+1,h=bb[3]-bb[1]+1,
                     cx=round(float(xs.mean()),1),cy=round(float(ys.mean()),1)))
mins=[min(r['margins'][k] for r in rows) for k in range(4)]
touch=[r['frame'] for r in rows if r['touch']]
print('n',len(rows),'size',W,H,'min_margins_LTRB',mins,'touch',touch)
for r in rows:
    print(r['frame'],'bbox',r['bbox'],'margins',r['margins'],'w',r['w'],'h',r['h'],'cx',r['cx'],'cy',r['cy'])
(QC/'source96-bbox.json').write_text(json.dumps(dict(n=len(rows),size=[W,H],min_margins_LTRB=mins,touch=touch,rows=rows),indent=1))

# candidate contact sheets: every 4 frames (24) and dense 20..80 every 2 (31) -> two sheets
def sheet(idxs, out, cols=6, cell=240):
    rows_n=(len(idxs)+cols-1)//cols
    S=Image.new('RGB',(cols*cell,rows_n*(cell+22)),(255,0,255)); d=ImageDraw.Draw(S)
    for j,i in enumerate(idxs):
        im=Image.open(paths[i]).convert('RGB').resize((cell,cell),Image.LANCZOS)
        x=(j%cols)*cell; y=(j//cols)*(cell+22)
        S.paste(im,(x,y+22)); d.rectangle([x,y,x+110,y+22],fill=(0,0,0))
        d.text((x+4,y+5),f'src {i}',fill=(255,255,255))
    S.save(out,quality=90); print(out,S.size)

sheet(list(range(0,96,4))+[95], QC/'candidate-every4.jpg')
sheet(list(range(16,84,2)), QC/'candidate-dense16-82.jpg')
