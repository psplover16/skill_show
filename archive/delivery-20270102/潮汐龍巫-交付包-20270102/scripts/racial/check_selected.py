#!/usr/bin/env python3
import os
import numpy as np
from PIL import Image, ImageDraw
SRC = os.path.expanduser("~/workspace/video-projects/463aa9ae-a8a3-5018-bd73-7ff8dd35b2a0/frames-take2")
OUT = os.path.expanduser("~/workspace/skill_show_work/tide-witch-racial-a3-take2/out")
os.makedirs(OUT, exist_ok=True)
sel = [0,3,6,10,18,26,34,40,46,52,58,66,74,82,89,94]
sheet = Image.new("RGB",(1440,1440),(255,0,255))
for n,i in enumerate(sel):
    im = Image.open(os.path.join(SRC,f"frame_{i+1:03d}.png")).convert("RGB").resize((360,360))
    d = ImageDraw.Draw(im); d.rectangle([0,0,90,28],fill=(0,0,0)); d.text((6,6),f"#{n+1} src{i}",fill=(255,255,0))
    sheet.paste(im,((n%4)*360,(n//4)*360))
sheet.save(os.path.join(OUT,"source-selected16-check.jpg"),quality=90)
# sharpness: laplacian variance on grayscale, selected vs neighbors
def sharp(i):
    a = np.asarray(Image.open(os.path.join(SRC,f"frame_{i+1:03d}.png")).convert("L")).astype(np.float32)
    lap = -4*a[1:-1,1:-1]+a[:-2,1:-1]+a[2:,1:-1]+a[1:-1,:-2]+a[1:-1,2:]
    return float(lap.var())
for i in sel:
    print(i, [round(sharp(j)) for j in (max(0,i-1),i,min(95,i+1))])
# loop diff 94->0 and 95->0, 89->94
def small(i): return np.asarray(Image.open(os.path.join(SRC,f"frame_{i+1:03d}.png")).convert("RGB").resize((180,180))).astype(np.float32)
for a,b in [(89,94),(94,0),(95,0),(0,3)]:
    print("diff",a,b,round(float(np.abs(small(a)-small(b)).mean()),2))
