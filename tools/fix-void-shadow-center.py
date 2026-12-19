#!/usr/bin/env python3
"""影子蟲: unify size across actions (whole-action single scale to idle median
bbox width 245) and place every frame's pattern bbox centre at cell centre
(192,192) per Lin instruction. Death scaled by first frame, empty frames kept.
One-time transform: restore atlases before rerun."""
import base64, io, json, pathlib, statistics
from PIL import Image
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parent.parent
D=ROOT/'families/void/void-shadow-bug'
m=json.loads((D/'monster.json').read_text())
TARGET_W=245
def load(a):
    return Image.open(io.BytesIO(base64.b64decode((D/(a['atlas']+'.b64')).read_text()))).convert('RGBA')
def bbox(fr):
    arr=np.array(fr)[:,:,3]>16; ys,xs=np.where(arr)
    if len(xs)==0: return None
    return xs.min(),ys.min(),xs.max(),ys.max()
for key,a in m['actions'].items():
    im=load(a); fw=im.width//a['frames']
    frames=[im.crop((i*fw,0,(i+1)*fw,384)) for i in range(a['frames'])]
    boxes=[bbox(f) for f in frames]
    widths=[b[2]-b[0]+1 for b in boxes if b]
    ref=widths[0] if key=='death' else statistics.median(widths)
    s=TARGET_W/ref
    out=Image.new('RGBA',(im.width,384),(0,0,0,0))
    for i,(f,b) in enumerate(zip(frames,boxes)):
        if b is None: continue
        crop=f.crop((b[0],b[1],b[2]+1,b[3]+1))
        nw,nh=max(1,round(crop.width*s)),max(1,round(crop.height*s))
        crop=crop.resize((nw,nh),Image.LANCZOS)
        out.alpha_composite(crop,(i*fw+192-nw//2,192-nh//2))
    buf=io.BytesIO(); out.save(buf,format='PNG',optimize=True)
    (D/(a['atlas']+'.b64')).write_text(base64.b64encode(buf.getvalue()).decode())
    print(key,'scale',round(s,3),'medianW',ref)
m['notes']+=' 2026-12-19 Lin指示:圖案放格子正中間,全動作統一大小(整支單一倍率對齊靜態寬245),每格圖案中心=(192,192),不再貼底y374。'
(D/'monster.json').write_text(json.dumps(m,ensure_ascii=False,indent=1))
print('done')
