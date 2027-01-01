import sys
import numpy as np
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]
im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(int)
r,g,b=a[...,0],a[...,1],a[...,2]
# magenta-family background: high R&B, low G, R close to B (covers FF00FF and darker inner rectangle)
mask=(r>120)&(b>120)&(g<110)&(np.abs(r-b)<70)&((np.minimum(r,b)-g)>80)
out=np.asarray(im).copy(); out[mask]=[255,0,255]
Image.fromarray(out).save(dst)
print('normalized pixels',int(mask.sum()),'of',mask.size, 'size',im.size)
