#!/usr/bin/env python3
"""魔神v15:領域/召喚整支重生(身體同大小,單一倍率,核心錨點對齊idle);
熔核炮/脫殼普攻質心改身體核心(下襬核心帶cx)對齊form-idle,消除偏移。"""
import numpy as np
from scipy import ndimage
src=open('tools/fix-lava-overlord-height-centroid.py').read()
exec(src.split("o = Mon('lava-overlord')")[0])
o=Mon('lava-overlord'); results={}

def core_cx(f):
    a=alpha(f); yy,xx=np.where(a[260:350,140:245]); return xx.mean()+140
def hem_cx(f):
    a=alpha(f); yy,xx=np.where(a[330:375,150:245]); return xx.mean()+150

IDLE_CORE=float(np.median([core_cx(f) for f in o.frames('idle')]))
FORM_HEM=float(np.median([hem_cx(f) for f in o.frames('form-idle')]))
print('idle core',IDLE_CORE,'form hem',FORM_HEM)

def key_sheet(path):
    im=Image.open(path).convert('RGB'); arr=np.asarray(im).astype(np.int32)
    dist=np.sqrt((arr[:,:,0]-255)**2+arr[:,:,1]**2+(arr[:,:,2]-255)**2)
    a=np.clip((dist-70)/60,0,1)
    rgba=np.dstack([np.asarray(im), (a*255).astype(np.uint8)]).astype(np.int32)
    # kill magenta/pink fringe and glow spill (orange has high green)
    pink=(rgba[:,:,2]>70)&(rgba[:,:,2]>rgba[:,:,1]+25)&(rgba[:,:,1]<170)
    rgba[pink,3]=0
    m=(rgba[:,:,2]>rgba[:,:,1]+10)&(rgba[:,:,3]>0)
    rgba[m,2]=rgba[m,1]
    rgba=np.clip(rgba,0,255).astype(np.uint8)
    img=Image.fromarray(rgba,'RGBA')
    mask=np.asarray(img)[:,:,3]>16
    lab,n=ndimage.label(mask)
    frames=[Image.new('RGBA',(512,512),(0,0,0,0)) for _ in range(12)]
    for i in range(1,n+1):
        ys,xs=np.where(lab==i)
        if len(xs)<80: continue
        cx,cy=xs.mean(),ys.mean()
        col=min(5,int(cx//512)); row=min(1,int(cy//512)); idx=row*6+col
        comp=np.zeros_like(mask); comp[lab==i]=True
        piece=np.asarray(img).copy(); piece[~comp,3]=0
        p=Image.fromarray(piece,'RGBA').crop((col*512,row*512,(col+1)*512,(row+1)*512))
        frames[idx].alpha_composite(p)
    return frames

def build(path):
    fs=key_sheet(path)
    heights=[]; cores=[]
    for f in fs:
        bb=bbox(f); heights.append(bb[3]-bb[1])
        a=alpha(f); yy,xx=np.where(a[260:350,140:245]); cores.append(xx.mean()+140)
    print(path,'src bbox h',heights,'core', [round(c) for c in cores])
    # single scale: median content height -> idle bbox height ~213
    s=213/float(np.median(heights))
    # ensure width fits with margin>=28 around anchor
    for f in fs:
        bb=bbox(f)
        # core in source coords approx: scale core offset; use bbox extents vs core
        pass
    out=[]
    for f in fs:
        sc=f.resize((round(512*s),round(512*s)),Image.LANCZOS)
        # anchor: torso dense-column peak (excludes worm/flame at bottom-right)
        a=alpha(sc); h=sc.height
        occ=a[int(h*0.45):int(h*0.82)].sum(0).astype(float)
        sm=np.convolve(occ,np.ones(15)/15,'same')
        core_scaled=int(np.argmax(sm))+7  # peak col -> idle core offset approx
        core_scaled=core_scaled+ (IDLE_CORE-182)
        bb=bbox(sc)
        dx=round(IDLE_CORE-core_scaled)
        # clamp margins >=28
        dx=max(dx,28-bb[0]); dx=min(dx,384-28-bb[2])
        dy=374-bb[3]
        nf=Image.new('RGBA',(384,384),(0,0,0,0)); nf.alpha_composite(sc,(dx,dy))
        out.append(nf)
    print('scale',round(s,3),'new core',[round(core_cx(f),1) for f in out],
          'bbox h',[bbox(f)[3]-bbox(f)[1] for f in out],
          'margins',[(bbox(f)[0],384-bbox(f)[2]) for f in out])
    return out

DOMAIN='/tmp/ovl/media-generation-create-a-12-frame-2d-game-spri-0-766ef9c9-b277-4a80-989b-36d855755791.webp'
SUMMON='/tmp/ovl/media-generation-create-a-12-frame-2d-game-spri-0-bf966038-9a0f-45a4-9469-c4ca74ca8c91.webp'
new_domain=build(DOMAIN); new_summon=build(SUMMON)
sheet('技能 熔岩領域（施法動作）',new_domain,'~/workspace/your_files/lava-overlord-skill-domain-frames-v5.jpg')
sheet('技能 熔岩眷屬召喚',new_summon,'~/workspace/your_files/lava-overlord-skill-summon-frames-v5.jpg')
results['skill-domain']=o.save('skill-domain',new_domain)
results['skill-summon']=o.save('skill-summon',new_summon)
# domain combined = ground effect under new domain
eff=o.frames('skill-domain-effect')
comb=[]
for d,e in zip(new_domain,eff):
    c=Image.new('RGBA',(384,384),(0,0,0,0)); c.alpha_composite(e); c.alpha_composite(d); comb.append(c)
results['skill-domain-combined']=o.save('skill-domain-combined',comb)

# core / form-attack: body-core (hem) anchor shift only
for key in ['skill-core','form-attack']:
    fs=o.frames(key)
    # body core: torso band cx (260-350) target form-idle; hem only sanity, cap dx
    FORM_CORE=float(np.median([core_cx(f) for f in o.frames('form-idle')]))
    dxs=[int(np.clip(round(FORM_CORE-core_cx(f)),-3,3)) for f in fs]
    for i in range(1,len(dxs)): dxs[i]=int(np.clip(dxs[i],dxs[i-1]-2,dxs[i-1]+2))
    print(key,'hem',[round(hem_cx(f),1) for f in fs],'dx',dxs)
    new=[]
    for f,dx in zip(fs,dxs):
        nf=Image.new('RGBA',(384,384),(0,0,0,0)); nf.alpha_composite(f,(dx,0)); new.append(nf)
    print(key,'new hem',[round(hem_cx(f),1) for f in new])
    sheet(o.mon['actions'][key]['name'],new,f'~/workspace/your_files/lava-overlord-{key}-frames-v5.jpg')
    results[key]=o.save(key,new)
    if key=='skill-core':
        cfs=o.frames('skill-core-combined'); cnew=[]
        for f,dx in zip(cfs,dxs):
            nf=Image.new('RGBA',(768,384),(0,0,0,0)); nf.alpha_composite(f,(dx,0)); cnew.append(nf)
        results['skill-core-combined']=o.save('skill-core-combined',cnew)

for key in results:
    for i,f in enumerate(o.frames(key),1):
        bb=bbox(f); assert bb[0]>=25 and f.width-bb[2]>=25 and bb[1]>=20,(key,i,bb)
o.finish(' 2026-12-19 魔神v15:領域/召喚整支重生(身體同大小,整支單一倍率,身體核心錨點對齊idle,'
         '領域組合以地面特效+新施法重組);熔核炮/脫殼普攻質心改身體核心(下襬核心帶)對齊form-idle逐格平移,'
         '熔核炮組合同步dx。',
         results,'~/workspace/your_files/lava-check-11-v14.html',
         '~/workspace/your_files/lava-check-11-v15.html')
print('DONE')
