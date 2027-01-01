import os,sys
sys.path.insert(0,os.path.expanduser('~/workspace/skill-show-poisoner-walk/work'))
from keying import key_magenta
from PIL import Image,ImageDraw
import numpy as np
d=os.path.expanduser('~/workspace/skill-show-poisoner-run/work/frames-v2')
files=sorted(os.listdir(d)); frames=[Image.open(os.path.join(d,f)).convert('RGB') for f in files]
small=np.stack([np.asarray(im.resize((180,180))).astype(np.float32) for im in frames])
lags=sorted((np.abs(small[:-lag]-small[lag:]).mean(),lag) for lag in range(8,81))
print('best lags',[(lag,round(float(diff),3)) for diff,lag in lags[:8]])
for i in range(0,96,4):
    bb=key_magenta(frames[i]).getchannel('A').getbbox(); print(i+1,bb,'w',bb[2]-bb[0],'h',bb[3]-bb[1])
sheet=Image.new('RGB',(6*240,4*264),(30,30,40)); dr=ImageDraw.Draw(sheet)
for k,i in enumerate(range(0,96,4)):
    x=(k%6)*240; y=(k//6)*264
    sheet.paste(frames[i].resize((240,240)),(x,y)); dr.text((x+6,y+244),f'f{i+1}',fill=(255,255,0))
sheet.save(os.path.expanduser('~/workspace/skill-show-poisoner-run/work/contact-v2-every4.png'))
