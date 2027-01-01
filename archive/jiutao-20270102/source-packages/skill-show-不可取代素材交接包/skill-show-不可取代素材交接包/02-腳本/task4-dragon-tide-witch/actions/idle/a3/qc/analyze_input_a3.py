#!/usr/bin/env python3
import sys, json
import numpy as np
from PIL import Image
p=sys.argv[1]
im=Image.open(p).convert('RGB'); W,H=im.size
a=np.array(im).astype(np.int16)
excess=np.minimum(a[:,:,0],a[:,:,2])-a[:,:,1]
mask=excess<90
ys,xs=np.where(mask)
bb=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
print(json.dumps({"size":[W,H],"bbox":bb,"content_wh":[bb[2]-bb[0]+1,bb[3]-bb[1]+1],
 "margins_LTRB":[bb[0],bb[1],W-1-bb[2],H-1-bb[3]]},ensure_ascii=False))
