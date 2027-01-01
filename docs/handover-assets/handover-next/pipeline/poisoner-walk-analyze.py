import os, sys
sys.path.insert(0,os.path.expanduser('~/workspace/skill-show-poisoner-walk/work'))
from keying import key_magenta
from PIL import Image
import numpy as np
d=os.path.expanduser('~/workspace/skill-show-poisoner-walk/work/frames-v1')
files=sorted(os.listdir(d))
frames=[Image.open(os.path.join(d,f)).convert('RGB') for f in files]
small=np.stack([np.asarray(im.resize((180,180))).astype(np.float32) for im in frames])
print('frames',len(frames),frames[0].size)
lags=[]
for lag in range(8,81):
    diff=np.abs(small[:-lag]-small[lag:]).mean()
    lags.append((diff,lag))
for diff,lag in sorted(lags)[:12]:
    print(f'lag {lag} diff {diff:.3f} sec {lag/24:.3f}')
print('--- bbox every 4 ---')
for i in range(0,96,4):
    rgba=key_magenta(frames[i]); bb=rgba.getchannel('A').getbbox()
    print(i+1,bb,'w',bb[2]-bb[0],'h',bb[3]-bb[1])
