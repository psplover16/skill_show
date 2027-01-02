#!/usr/bin/env python3
import os
import numpy as np
from PIL import Image
from scipy import ndimage

SRC = os.path.expanduser("~/workspace/video-projects/463aa9ae-a8a3-5018-bd73-7ff8dd35b2a0/frames-take2")

def key_alpha(rgb):
    a = np.asarray(rgb).astype(np.float32)
    r, g, b = a[...,0], a[...,1], a[...,2]
    excess = np.minimum(r, b) - g
    alpha = np.clip((90 - excess) / 65, 0, 1) * 255
    alpha = np.where(np.minimum(r, b) < 90, np.maximum(alpha, 200), alpha)
    mask = alpha > 24
    lab, n = ndimage.label(mask)
    if n:
        sizes = ndimage.sum(mask, lab, range(1, n+1))
        small = np.isin(lab, np.where(sizes < 40)[0] + 1)
        alpha = np.where(small, 0, alpha)
    return alpha

rows = []
smalls = []
for i in range(96):
    im = Image.open(os.path.join(SRC, f"frame_{i+1:03d}.png")).convert("RGB")
    alpha = key_alpha(im)
    ys, xs = np.where(alpha > 12)
    bb = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    # feet: bottom-most alpha in lower body columns x in [bb0+40%w, bb0+75%w]? print bottom profile overall
    # pearl candidates: bright low-saturation pixels (min channel high, channel spread small), upper half
    a = np.asarray(im).astype(np.int16)
    bright = (a.min(axis=2) > 185) & ((a.max(axis=2) - a.min(axis=2)) < 70) & (alpha > 200)
    bright[360:, :] = False
    lab, n = ndimage.label(bright)
    comps = []
    if n:
        for k in range(1, n+1):
            yy, xx = np.where(lab == k)
            if len(xx) >= 8:
                comps.append((len(xx), round(float(xx.mean()),1), round(float(yy.mean()),1),
                              int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())))
    comps.sort(reverse=True)
    cen = [float((np.arange(720)[None,:]*alpha).sum()/alpha.sum()),
           float((np.arange(720)[:,None]*alpha).sum()/alpha.sum())]
    rows.append((i, bb, bb[2]-bb[0]+1, bb[3]-bb[1]+1, cen, comps[:3]))
    smalls.append(np.asarray(im.resize((180,180))).astype(np.float32))

diffs = [float(np.abs(smalls[i]-smalls[(i+1)%96]).mean()) for i in range(96)]
for i, bb, w, h, cen, comps in rows:
    if i % 2 == 0 or i in (95,):
        print(f"f{i:02d} bbox{bb} w{w} h{h} cen({cen[0]:.0f},{cen[1]:.0f}) diff_next{diffs[i]:.2f} bright{comps}")
print("max w", max(r[2] for r in rows), "max h", max(r[3] for r in rows))
print("min margins LTRB", [min(r[1][0] for r in rows), min(r[1][1] for r in rows),
      719-max(r[1][2] for r in rows), 719-max(r[1][3] for r in rows)])
print("bottom range", min(r[1][3] for r in rows), max(r[1][3] for r in rows))
print("top range", min(r[1][1] for r in rows), max(r[1][1] for r in rows))
print("diffs", [round(d,2) for d in diffs])
