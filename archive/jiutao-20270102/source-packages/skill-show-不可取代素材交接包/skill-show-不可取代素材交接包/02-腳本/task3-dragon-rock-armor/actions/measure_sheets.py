#!/usr/bin/env python3
"""Measure panel bboxes in generated pose sheets (own code, run via run-sandboxed)."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

def bbox720(panel):
    im = panel.resize((720, 720), Image.LANCZOS).convert('RGB')
    a = np.asarray(im).astype(np.int16)
    excess = np.minimum(a[..., 0], a[..., 2]) - a[..., 1]
    mask = excess < 60
    lab, n = ndimage.label(mask)
    if n:
        sizes = ndimage.sum(mask, lab, range(1, n + 1))
        mask = lab == (1 + int(np.argmax(sizes)))
    ys, xs = np.where(mask)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

# args: path cols rows start_frame  (repeatable groups of 4)
args = sys.argv[1:]
for i in range(0, len(args), 4):
    path, cols, rows, start = args[i], int(args[i+1]), int(args[i+2]), int(args[i+3])
    im = Image.open(path).convert('RGB')
    cw, ch = im.width // cols, im.height // rows
    print(path.split('/')[-1], im.size, 'cell', cw, ch)
    for r in range(rows):
        for c in range(cols):
            panel = im.crop((c*cw, r*ch, (c+1)*cw, (r+1)*ch))
            bb = bbox720(panel)
            print(' frame', start + r*cols + c, 'bbox720', bb,
                  'margins', [bb[0], bb[1], 719-bb[2], 719-bb[3]],
                  'w', bb[2]-bb[0]+1, 'h', bb[3]-bb[1]+1,
                  'cx', round((bb[0]+bb[2])/2, 1))
