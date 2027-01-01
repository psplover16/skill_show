import sys, json
from PIL import Image
import numpy as np
out={}
for src,dst in [(sys.argv[1],sys.argv[2]),(sys.argv[3],sys.argv[4])]:
    im=Image.open(src).convert('RGB')
    im.save(dst, optimize=False)
    a=np.asarray(im).astype(int)
    # non-magenta mask: magenta FF00FF, allow tolerance
    dist=np.abs(a-np.array([255,0,255])).sum(axis=2)
    mask=dist>90
    ys,xs=np.where(mask)
    out[dst]={'size':im.size,'bbox_nonmagenta':[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],
              'margins_LTRB':[int(xs.min()),int(ys.min()),int(im.width-1-xs.max()),int(im.height-1-ys.max())],
              'corners':[im.getpixel((0,0)),im.getpixel((im.width-1,0)),im.getpixel((0,im.height-1)),im.getpixel((im.width-1,im.height-1))]}
print(json.dumps(out,ensure_ascii=False,indent=2))
