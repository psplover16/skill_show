#!/usr/bin/env python3
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parent; RAW=ROOT/'frames-source96'
def alpha(rgb):
    a=rgb.astype(np.int16); excess=(np.minimum(a[:,:,0],a[:,:,2])-a[:,:,1]).astype(np.int32)
    return np.clip((90-excess)*255//65,0,255).astype(np.uint8)
paths=sorted(RAW.glob('frame_*.png')); rgbs=[]; alphas=[]; cents=[]
for p in paths:
    arr=np.array(Image.open(p).convert('RGB')); al=alpha(arr)
    ys,xs=np.where(al>10); cents.append((xs.mean(),ys.mean()))
    rgbs.append(arr.astype(np.int16)); alphas.append(al)
cents=np.array(cents)
def diff(i,j):
    m=(alphas[i]>10)|(alphas[j]>10)
    return float(np.abs(rgbs[i]-rgbs[j]).mean(axis=2)[m].mean())
# candidate loops: start a, length L (multiple of 8), 8 frames step L/8
cands=[]
for L in range(40,97,8):
    step=L//8
    for a in range(0,96-L+1):
        sel=[a+k*step for k in range(8)]
        ds=[diff(sel[k],sel[k+1]) for k in range(7)]
        loop=diff(sel[-1],sel[0])  # includes one step phase + return; if pose(a+L)=pose(a), loop~step diff
        cands.append((loop,a,L,sel,[round(x,1) for x in ds],round(diff(a,a+L) if a+L<96 else diff(a,95),1)))
cands.sort()
print('best by loop diff (last->first):')
for c in cands[:20]: print('loop %.1f a %d L %d sel %s stepdiffs %s pose_a_vs_a+L %s'%c)
print()
for sel in ([0,12,24,36,48,60,72,84],[0,11,23,34,46,57,69,80],[6,18,30,42,54,66,78,90],[0,12,24,36,48,60,72,84]):
    ds=[round(diff(sel[k],sel[k+1]),1) for k in range(7)]; loop=round(diff(sel[-1],sel[0]),1)
    steps=[round(float(np.hypot(*(cents[sel[k+1]]-cents[sel[k]]))),2) for k in range(7)]
    lstep=round(float(np.hypot(*(cents[sel[0]]-cents[sel[-1]]))),2)
    print(sel,'diffs',ds,'loopdiff',loop,'centroid steps src',steps,'loopstep',lstep)
print('centroid mean',cents.mean(axis=0).round(2))
