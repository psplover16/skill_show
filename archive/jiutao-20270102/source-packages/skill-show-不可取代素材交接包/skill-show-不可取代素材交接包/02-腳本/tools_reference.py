import sys, base64, io, json
import numpy as np
from PIL import Image
# argv: b64file out_png frames
data=open(sys.argv[1],'rb').read()
try:
    raw=base64.b64decode(data)
    im=Image.open(io.BytesIO(raw)).convert('RGBA')
except Exception as e:
    print('decode fail',e); raise
im.save(sys.argv[2])
n=int(sys.argv[3]); fw=im.width//n
rows=[]
for i in range(n):
    cell=np.asarray(im.crop((i*fw,0,(i+1)*fw,im.height)))
    ys,xs=np.where(cell[...,3]>24)
    bb=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    rows.append({'frame':i+1,'bbox':bb,'w':bb[2]-bb[0]+1,'h':bb[3]-bb[1]+1,
                 'margins_LTRB':[bb[0],bb[1],fw-1-bb[2],im.height-1-bb[3]]})
print(json.dumps({'size':im.size,'frames':rows},ensure_ascii=False,indent=2))
