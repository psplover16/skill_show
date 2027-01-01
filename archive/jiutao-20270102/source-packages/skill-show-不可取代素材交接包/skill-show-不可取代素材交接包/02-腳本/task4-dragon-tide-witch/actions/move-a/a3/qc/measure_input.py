#!/usr/bin/env python3
import sys
import numpy as np
from PIL import Image
p = sys.argv[1]
im = Image.open(p).convert('RGB')
a = np.array(im).astype(np.int16)
r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
excess = np.minimum(r, b) - g
mask = excess < 90
ys, xs = np.where(mask)
print('size', im.size)
print('bbox', int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
print('content_w_h', int(xs.max()-xs.min()+1), int(ys.max()-ys.min()+1))
print('margins_LTRB', int(xs.min()), int(ys.min()), im.size[0]-1-int(xs.max()), im.size[1]-1-int(ys.max()))
