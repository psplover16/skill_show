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
def report(sel,label=''):
    ds=[diff(sel[k],sel[(k+1)%8]) for k in range(8)]
    steps=[float(np.hypot(*(cents[sel[(k+1)%8]]-cents[sel[k]]))) for k in range(8)]
    print(label,sel,'diffs',[round(x,1) for x in ds],'cent_steps_src',[round(x,2) for x in steps],
          'maxdiff',round(max(ds),1),'loopdiff',round(ds[-1],1))
# wrap uniform step
best=[]
for s in (10,11,12):
    for a in range(96):
        sel=[(a+k*s)%96 for k in range(8)]
        ds=[diff(sel[k],sel[(k+1)%8]) for k in range(8)]
        steps=[float(np.hypot(*(cents[sel[(k+1)%8]]-cents[sel[k]]))) for k in range(8)]
        best.append((max(ds),np.std(ds),a,s,sel,[round(x,1) for x in ds],[round(x,2) for x in steps]))
best.sort()
print('wrap uniform, best by max step diff:')
for b in best[:15]: print('max %.1f std %.1f a %d step %d sel %s diffs %s cents %s'%b)
# cumulative arc length (dprev), including wrap 95->0
dprev=[diff(i,i-1) for i in range(1,96)]; wrap=diff(0,95)
cum=np.concatenate([[0],np.cumsum(dprev)]); total=cum[-1]+wrap
print('total arc',round(total,1),'wrap diff 95->0',round(wrap,1),'cum at 12/24/36/48/60/72/84',[round(float(cum[i]),1) for i in (12,24,36,48,60,72,84)])
for start in (0,4,6,8,12):
    # rotate cum starting at start
    sel=[]
    for k in range(8):
        target=cum[start]+k*total/8
        if target<=cum[-1]: idx=int(np.argmin(np.abs(cum-target)))
        else: idx=int(np.argmin(np.abs(cum+total-target)))  # wraps to early frames
        sel.append(idx)
    report(sel,f'arc start{start}')
report([0,12,24,36,48,60,72,84],'uniform0')
report([6,18,30,42,54,66,78,90],'uniform6')
report([4,16,28,40,52,64,76,88],'uniform4')
report([8,20,32,44,56,68,80,92],'uniform8')
