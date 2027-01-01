import os
from PIL import Image, ImageDraw
import numpy as np
d=os.path.expanduser('~/workspace/skill-show-poisoner-walk/work/frames-v1')
files=sorted(os.listdir(d))
frames=[Image.open(os.path.join(d,f)).convert('RGB') for f in files]
small=np.stack([np.asarray(im.resize((180,180))).astype(np.float32) for im in frames])
for lag in [34]:
    pairs=[(np.abs(small[s]-small[s+lag]).mean(),s+1) for s in range(0,96-lag)]
    print('lag',lag,'best starts',sorted(pairs)[:15])
# contact sheet every 4 frames, 6x4, 240px each + label
sheet=Image.new('RGB',(6*240,4*264),(30,30,40)); dr=ImageDraw.Draw(sheet)
for k,i in enumerate(range(0,96,4)):
    x=(k%6)*240; y=(k//6)*264
    sheet.paste(frames[i].resize((240,240)),(x,y))
    dr.text((x+6,y+244),f'f{i+1}',fill=(255,255,0))
sheet.save(os.path.expanduser('~/workspace/skill-show-poisoner-walk/work/contact-every4.png'))
print('sheet saved')
