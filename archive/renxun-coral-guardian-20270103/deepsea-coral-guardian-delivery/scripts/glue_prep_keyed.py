#!/usr/bin/env python3
"""非ASF膠水: 只去背(重用pack_helpers.key_out)產全解析度RGBA中間格,不縮放對齊。
例外:idle f01母圖為1024 approve版,等比放大至idle中位高1264置入1600畫布(cx800,底1475),
使全集共用同一source canvas/scale(記錄於COMPARE.md)。"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
BASE=Path(__file__).resolve().parent.parent/'source'
sys.path.insert(0,str(Path(__file__).resolve().parent))
import pack_helpers as P
OUT=BASE.parent/'atlas'/'keyed'
lists=P.adopted_lists()
for name,(d,key,ms,align) in P.SETS.items():
    od=OUT/name; od.mkdir(parents=True,exist_ok=True)
    for i,f in enumerate(lists[name],1):
        rgba=P.key_out(BASE/d/f,key)
        if name=='idle' and i==1:
            bb=P.alpha_bbox(rgba); crop=rgba[bb[1]:bb[3],bb[0]:bb[2]]
            s=1264/(bb[3]-bb[1]); nw,nh=round((bb[2]-bb[0])*s),1264
            small=P.resize_premult(crop,(nw,nh))
            canvas=np.zeros((1600,1600,4),np.float32)
            x,y=round(800-nw/2),1475-nh
            canvas[y:y+nh,x:x+nw]=small; rgba=canvas
        Image.fromarray(np.clip(rgba,0,255).astype(np.uint8),'RGBA').save(od/f'f{i:02d}.png')
    print(name,'done')
