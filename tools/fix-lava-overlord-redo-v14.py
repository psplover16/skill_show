#!/usr/bin/env python3
"""魔神四支重做:還原99e47a4未逐格縮放版,逐格比對身體寬高/裙襬/披風。
結論:原版軀幹核心穩定,抖動來自後續逐格縮放+alpha質心平移。
只做:底對齊374、軀幹核心右緣小幅平移(相鄰dx差<=2)、領域第6格等比0.96
(光環/披風偏大)第7格0.99。脫殼普攻不用alpha質心。"""
import subprocess
import numpy as np
src=open('tools/fix-lava-overlord-height-centroid.py').read()
exec(src.split("o = Mon('lava-overlord')")[0])
o=Mon('lava-overlord'); results={}
def git_frames(key):
    a=o.mon['actions'][key]
    raw=subprocess.check_output(['git','show',f"99e47a4:families/lava/lava-overlord/{a['atlas']}.b64"])
    im=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGBA')
    n=a['frames']; fw=im.width//n
    return [im.crop((i*fw,0,(i+1)*fw,384)) for i in range(n)]
def core_right(f):
    a=alpha(f); occ=a[185:345].sum(0); cx=np.where(occ>90)[0]
    cx=cx[(cx>=70)&(cx<=240)]; return int(cx.max())
def bottom(f):
    return int(np.where(alpha(f).sum(1)>0)[0].max())
def metrics(fs):
    out=[]
    for f in fs:
        a=alpha(f); ys,xs=np.where(a)
        occ=a[185:345].sum(0); cx=np.where(occ>90)[0]; cx=cx[(cx>=70)&(cx<=240)]
        top=int(np.where(a[:,150:235].sum(1)>1)[0].min())
        skirt=int(np.where(a[335:368,:245].sum(0)>2)[0].min())
        out.append((int(xs.min()),int(xs.max()),top,int(ys.max()),int(cx.min()),int(cx.max()),skirt,int(a.sum())))
    return out
def xform(f,s,dx,dy):
    fw=f.width
    sc=f.resize((round(fw*s),round(384*s)),Image.LANCZOS) if abs(s-1)>1e-9 else f
    nf=Image.new('RGBA',(fw,384),(0,0,0,0))
    nf.alpha_composite(sc,(dx,round(374-374*s)+dy)); return nf
SPECIAL={'skill-domain':{5:0.96,6:0.99}}
TRANS={}
for key in ['skill-domain','skill-summon','skill-core','form-attack']:
    fs=git_frames(key)
    print(key,'還原版逐格 bbox/頂/底/核心/裙襬左/面積')
    for i,m in enumerate(metrics(fs),1): print(' ',i,m)
    rights=np.array([core_right(f) for f in fs],float)
    target=float(np.median(rights[(rights>200)&(rights<225)]))
    scales=[SPECIAL.get(key,{}).get(i,1.0) for i in range(len(fs))]
    dxs=[int(np.clip(round(target-r*s),-6,6)) for r,s in zip(rights,scales)]
    # 平滑:相鄰dx差<=2,避免量測噪聲造成抖動
    for i in range(1,len(dxs)): dxs[i]=int(np.clip(dxs[i],dxs[i-1]-2,dxs[i-1]+2))
    dys=[int(np.clip(374-bottom(f),-2,2)) for f in fs]
    TRANS[key]=list(zip(scales,dxs,dys))
    print(key,'核心右緣目標',target,'倍率',scales,'dx',dxs,'dy',dys)
SYNC={'skill-domain-effect':'skill-domain','skill-domain-combined':'skill-domain','skill-core-combined':'skill-core'}
for key in ['skill-domain','skill-summon','skill-core','form-attack']+list(SYNC):
    fs=git_frames(key); trans=TRANS[SYNC.get(key,key)]
    new=[xform(f,s,dx,dy) for f,(s,dx,dy) in zip(fs,trans)]
    if key not in SYNC:
        print(key,'綠燈逐格')
        for i,m in enumerate(metrics(new),1): print(' ',i,m)
        sheet(o.mon['actions'][key]['name'],new,f'~/workspace/your_files/lava-overlord-{key}-frames-v4.jpg')
    for i,f in enumerate(new,1):
        bb=bbox(f); assert bb[0]>=25 and f.width-bb[2]>=25 and bb[1]>=25,(key,i,bb)
    results[key]=o.save(key,new)
o.finish(' 2026-12-19 魔神四支重做v14:還原99e47a4未逐格縮放版(逐格比對身體寬高裙襬披風,'
         '原版軀幹核心穩定,抖動來自後續逐格縮放與alpha質心平移);只做底對齊374、'
         '軀幹核心右緣小幅平移(相鄰dx差<=2),領域第6格0.96第7格0.99校正光環披風偏大;'
         '脫殼普攻不用alpha質心;領域特效/組合與熔核炮組合同步還原版。',
         results,'~/workspace/your_files/lava-check-11-v13.html',
         '~/workspace/your_files/lava-check-11-v14.html')
print('DONE')
