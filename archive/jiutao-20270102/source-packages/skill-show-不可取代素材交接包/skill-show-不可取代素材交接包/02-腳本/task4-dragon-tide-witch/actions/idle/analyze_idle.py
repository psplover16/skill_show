#!/usr/bin/env python3
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
RAW = ROOT/'frames-source96'; QC = ROOT/'qc'; QC.mkdir(parents=True, exist_ok=True)

def key_alpha(rgb):
    a = rgb.astype(np.int16); r,g,b = a[:,:,0],a[:,:,1],a[:,:,2]
    excess = (np.minimum(r,b)-g).astype(np.int32)
    alpha = np.clip((90-excess)*255//65,0,255).astype(np.uint8)
    return alpha

paths = sorted(RAW.glob('frame_*.png'))
rows=[]; alphas=[]; rgbs=[]
for i,p in enumerate(paths):
    im = Image.open(p).convert('RGB'); W,H = im.size
    arr = np.array(im); alpha = key_alpha(arr)
    ys,xs = np.where(alpha>10)
    bb=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    margins=[bb[0],bb[1],W-1-bb[2],H-1-bb[3]]
    rows.append(dict(frame=i,bbox=bb,margins=margins,w=bb[2]-bb[0]+1,h=bb[3]-bb[1]+1,
                     cx=round(float(xs.mean()),2),cy=round(float(ys.mean()),2),
                     area=int((alpha>10).sum())))
    alphas.append(alpha); rgbs.append(arr)

def diff(i,j):
    m = (alphas[i]>10)|(alphas[j]>10)
    d = np.abs(rgbs[i].astype(np.int16)-rgbs[j].astype(np.int16)).mean(axis=2)
    return round(float(d[m].mean()),2), round(float(np.abs(alphas[i].astype(np.int16)-alphas[j].astype(np.int16))[m].mean()),2)

for i in range(len(rows)):
    rows[i]['diff_prev'] = None if i==0 else diff(i,i-1)[0]
    rows[i]['diff_f0'] = diff(i,0)[0]
    rows[i]['adiff_f0'] = diff(i,0)[1]

mins=[min(r['margins'][k] for r in rows) for k in range(4)]
touch=[r['frame'] for r in rows if min(r['margins'])<=0]
print('n',len(rows),'size',W,H,'min_margins_LTRB',mins,'touch',touch)
print('w range',min(r['w'] for r in rows),max(r['w'] for r in rows),'h range',min(r['h'] for r in rows),max(r['h'] for r in rows))
print('cx range',min(r['cx'] for r in rows),max(r['cx'] for r in rows),'cy range',min(r['cy'] for r in rows),max(r['cy'] for r in rows))
print('bbox global',[min(r['bbox'][0] for r in rows),min(r['bbox'][1] for r in rows),max(r['bbox'][2] for r in rows),max(r['bbox'][3] for r in rows)])
for r in rows:
    print(r['frame'],'bb',r['bbox'],'m',r['margins'],'wh',r['w'],r['h'],'c',r['cx'],r['cy'],'dprev',r['diff_prev'],'df0',r['diff_f0'])
# best matches to frame0 excluding first 8
cand=sorted(rows[8:],key=lambda r:r['diff_f0'])[:12]
print('closest to f0 (from 8):',[(r['frame'],r['diff_f0']) for r in cand])
# largest prev diffs
cand2=sorted(rows[1:],key=lambda r:-r['diff_prev'])[:12]
print('largest diff_prev:',[(r['frame'],r['diff_prev']) for r in cand2])
(QC/'analysis96.json').write_text(json.dumps(dict(min_margins_LTRB=mins,touch=touch,rows=rows),ensure_ascii=False,indent=1),encoding='utf-8')

# contact sheet 96: 12 cols x 8 rows, thumb 180
cols,rows_n,tw,th=12,8,180,200
sheet=Image.new('RGB',(cols*tw,rows_n*th),(255,0,255)); d=ImageDraw.Draw(sheet)
for i,p in enumerate(paths):
    im=Image.open(p).convert('RGB').resize((tw,tw),Image.LANCZOS)
    x=(i%cols)*tw; y=(i//cols)*th
    sheet.paste(im,(x,y+20)); d.rectangle([x,y,x+90,y+20],fill=(0,0,0)); d.text((x+4,y+4),f'src {i}',fill=(255,255,255))
sheet.save(QC/'contact-sheet-96.jpg',quality=90)
# every 4 frames larger: 24 imgs 6x4 thumb 360
sel=list(range(0,96,4)); cols=6; tw=360; th=380
sheet=Image.new('RGB',(cols*tw,4*th),(255,0,255)); d=ImageDraw.Draw(sheet)
for k,i in enumerate(sel):
    im=Image.open(paths[i]).convert('RGB').resize((tw,tw),Image.LANCZOS)
    x=(k%cols)*tw; y=(k//cols)*th
    sheet.paste(im,(x,y+20)); d.rectangle([x,y,x+90,y+20],fill=(0,0,0)); d.text((x+4,y+4),f'src {i}',fill=(255,255,255))
sheet.save(QC/'contact-sheet-every4.jpg',quality=92)
print('sheets done')
