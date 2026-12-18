#!/usr/bin/env python3
"""熔岩內容錯誤版: 從fa7a67b原builder排版,只套內容錯誤6支,質心/高度不動。
重生sheet: 術士普攻/魔神普攻/踐踏(src/*-fix.webp); 清游離元件: 巨人擲岩f8/噴發f7-8/推拒f5-6。"""
import importlib.util, os
import numpy as np
from PIL import Image
from scipy import ndimage
def load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(__file__), fn))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
weak = load('weak','build-lava-weak.py'); mid = load('mid','build-lava-mid.py'); elite = load('elite','build-lava-elite.py')
CLEAN = {('lava-giant','skill-throw'):[8,9],('lava-overlord','skill-eruption'):[7,8],('lava-pyromancer','skill-push'):[5,6]}
def clean_frame(frame):
    if frame is None: return frame
    a = np.asarray(frame).copy(); alpha = a[...,3]
    lab, cnt = ndimage.label(alpha > 30)
    if cnt <= 1: return frame
    comps=[]
    for i in range(1,cnt+1):
        ys,xs=np.where(lab==i); comps.append((len(xs),i,xs.min(),xs.max()))
    comps.sort(reverse=True); main=comps[0]; keep=[main[1]]
    for area,i,x0,x1 in comps[1:]:
        if x1 < main[2]-4 or area < 0.03*main[0]: continue
        keep.append(i)
    mask=np.isin(lab,keep); a[~mask,3]=0
    ys,xs=np.where(mask)
    return Image.fromarray(a[ys.min():ys.max()+1,xs.min():xs.max()+1],'RGBA')
orig = weak.extract_frames
def patched(path, n):
    fix = path[:-5]+'-fix.webp'
    frames = orig(fix if os.path.exists(fix) else path, n)
    parts = path.replace('\\','/').split('/')
    slug, key = parts[-3], parts[-1][:-5]
    for fi in CLEAN.get((slug,key),[]):
        frames[fi-1] = clean_frame(frames[fi-1]); print('clean',slug,key,fi)
    return frames
weak.extract_frames = patched; mid.extract_frames = patched; elite.extract_frames = patched
report=[]
mid.build_monster('lava-pyromancer', mid.MONSTERS['lava-pyromancer'], report)
elite.build_monster('lava-giant', elite.MONSTERS['lava-giant'], report)
elite.build_monster('lava-overlord', elite.MONSTERS['lava-overlord'], report)
print('\n'.join(report)); print('done')
