#!/usr/bin/env python3
"""Measure non-magenta bbox of input image (own code, run via run-sandboxed)."""
import sys
import numpy as np
from PIL import Image

im = Image.open(sys.argv[1]).convert('RGB')
a = np.asarray(im).astype(np.int16)
d = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]
mask = d < 60
ys, xs = np.where(mask)
print('size', im.size)
print('bbox', int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
print('w_h', int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1))
print('margins_LTRB', int(xs.min()), int(ys.min()),
      im.width - 1 - int(xs.max()), im.height - 1 - int(ys.max()))
