from PIL import Image
import numpy as np, glob, json, pathlib
SS=2; W=H=384
rng=np.random.default_rng(20270102)
Y,X=np.mgrid[0:H*SS,0:W*SS].astype(np.float32)
X/=SS; Y/=SS

def layer(): return np.zeros((H*SS,W*SS,4),np.float32)
def add(L,rgb,alpha):
    a=np.clip(alpha,0,1)[...,None]
    L[:,:,:3]=rgb*a+L[:,:,:3]*(1-a)
    L[:,:,3:4]=a+L[:,:,3:4]*(1-a)
def finish(L):
    im=Image.fromarray((np.clip(L,0,1)*255).astype(np.uint8),'RGBA')
    return im.resize((W,H),Image.LANCZOS)

def orb(L,cx,cy,r,strength,trail=0.0,angle=-0.25):
    # soft glow
    d=np.sqrt((X-cx)**2+(Y-cy)**2)
    add(L,np.array([0.25,0.75,0.95],np.float32),strength*0.55*np.exp(-(d/(r*1.9))**2))
    # trail: tapered streak behind (to lower-left)
    if trail>0:
        ca,sa=np.cos(angle),np.sin(angle)
        u=(X-cx)*ca+(Y-cy)*sa; v=-(X-cx)*sa+(Y-cy)*ca
        m=(u<0)&(u>-trail)
        width=r*(0.85+u/trail*0.75)
        a=np.where(m,strength*0.75*np.exp(-(v/np.maximum(width,1))**2)*(1+u/trail)**1.2,0)
        add(L,np.array([0.35,0.8,0.98],np.float32),a)
    # water body: elliptical, brighter core offset upper-left
    ca,sa=np.cos(angle),np.sin(angle)
    u=(X-cx)*ca+(Y-cy)*sa; v=-(X-cx)*sa+(Y-cy)*ca
    e=np.sqrt((u/(r*1.25))**2+(v/r)**2)
    body=strength*np.clip(1.15-e,0,1)**1.4
    add(L,np.array([0.05,0.45,0.95],np.float32),np.clip(body*1.25,0,1))
    core=np.sqrt(((X-(cx-r*0.3))/(r*0.55))**2+((Y-(cy-r*0.3))/(r*0.45))**2)
    add(L,np.array([0.85,0.98,1.0],np.float32),strength*np.clip(1-core,0,1)**1.5*0.95)
    # foam speckles inside
    for _ in range(int(r*1.6)):
        px,py=cx+rng.normal(0,r*0.55),cy+rng.normal(0,r*0.45)
        dd=np.sqrt((X-px)**2+(Y-py)**2)
        add(L,np.array([0.95,1,1],np.float32),strength*0.5*np.exp(-(dd/1.8)**2))
    # droplets around
    for _ in range(10):
        th=rng.uniform(0,2*np.pi); rr=r*rng.uniform(1.15,1.9)
        px,py=cx+rr*np.cos(th),cy+rr*np.sin(th)*0.8
        dd=np.sqrt((X-px)**2+(Y-py)**2)
        add(L,np.array([0.6,0.92,1],np.float32),strength*0.65*np.exp(-(dd/rng.uniform(1.2,2.6))**2))

def column(L,cx,cy,strength,half):
    # horizontal column to right edge, soft fade at edge
    v=Y-cy; u=X-cx
    widen=half*(1+np.clip(u,0,200)/220)
    core=np.exp(-(v/np.maximum(widen*0.38,1))**2)
    body=np.exp(-(v/np.maximum(widen,1))**2)
    along=np.where(u>-6,1.0,np.exp(u/6))
    edge=np.clip((384-X)/26,0,1)**0.7  # fade before edge, no hard cut
    add(L,np.array([0.15,0.6,0.92],np.float32),strength*0.95*body*along*edge)
    add(L,np.array([0.8,0.97,1.0],np.float32),strength*0.9*core*along*edge)
    # source splash orb
    d=np.sqrt((X-cx)**2+(Y-cy)**2)
    add(L,np.array([0.5,0.9,1],np.float32),strength*0.55*np.exp(-(d/(half*1.5))**2))
    # foam particles along column
    for _ in range(160):
        px=cx+rng.uniform(0,384-cx); spread=half*(1+(px-cx)/220)
        py=cy+rng.normal(0,spread*0.75)
        dd=np.sqrt((X-px)**2+(Y-py)**2)
        fade=np.clip((384-px)/26,0,1)
        add(L,np.array([0.95,1,1],np.float32),strength*0.55*fade*np.exp(-(dd/rng.uniform(1.0,2.4))**2))

def droplets(L,cx,cy,strength,n=26,spread=26):
    for _ in range(n):
        px=cx+rng.normal(0,spread); py=cy+rng.normal(0,spread*0.55)+abs(rng.normal(0,7))
        dd=np.sqrt((X-px)**2+(Y-py)**2)
        add(L,np.array([0.6,0.92,1],np.float32),strength*0.7*np.exp(-(dd/rng.uniform(1.2,2.8))**2))

# frame params: (kind, cx, cy, r/half, strength, trail)
attack={5:('orb',92,120,10,0.55,0),6:('orb',160,86,14,0.75,0),7:('orb',330,80,17,0.95,0),
8:('orb',346,80,20,1.0,34),9:('orb',362,74,18,0.95,56),10:('orb',374,68,15,0.85,60),
11:('orb',382,64,11,0.6,52),12:('drop',366,72,0,0.55,0),13:('drop',350,78,0,0.3,0)}
skill={3:('orb',266,94,9,0.45,0),4:('orb',318,88,12,0.6,0),5:('orb',338,104,14,0.7,0),
6:('orb',338,104,15,0.8,0),7:('orb',338,104,16,0.9,0),8:('orb',338,104,18,1.0,0),
9:('col',336,104,13,0.95,0),10:('col',332,103,18,1.0,0),11:('col',324,92,11,0.75,0),
12:('drop',340,100,0,0.6,0)}

def build(act,params,ms,fxname):
    base=pathlib.Path.home()/f'workspace/skill_show_work/tide-witch-{act}/out'
    frames=sorted(glob.glob(str(base/'frames/*.png')))
    body=[Image.open(p).convert('RGBA') for p in frames]
    fx=[]
    for i in range(1,17):
        L=layer()
        if i in params:
            kind,cx,cy,r,s,tr=params[i]
            if kind=='orb': orb(L,cx,cy,r,s,tr)
            elif kind=='col': column(L,cx,cy,s,r)
            else: droplets(L,cx,cy,s)
        fx.append(finish(L))
    comp=[]
    for b,f in zip(body,fx):
        c=b.copy(); c.alpha_composite(f); comp.append(c)
    def atlas(imgs,name):
        at=Image.new('RGBA',(6144,384),(0,0,0,0))
        for i,im in enumerate(imgs): at.paste(im,(i*384,0))
        at.save(base/'atlas'/name)
        q=at.quantize(colors=256,method=Image.FASTOCTREE)
        q.save(base/'atlas'/name.replace('.png','-quantized.png'))
        return name
    names={}
    names['body']=atlas(body,f'atlas-tide-witch-{act}-body-6144x384-16f.png')
    names[fxname]=atlas(fx,f'atlas-tide-witch-{act}-{fxname}-6144x384-16f.png')
    names['composite']=atlas(comp,f'atlas-tide-witch-{act}-composite-6144x384-16f.png')
    # per-frame fx/composite
    for d,imgs in [(f'frames-{fxname}',fx),('frames-composite',comp)]:
        (base/d).mkdir(exist_ok=True)
        for i,im in enumerate(imgs,1): im.save(base/d/f'frame-{i:02d}.png')
    # gif composite on dark
    gif=[]
    for c in comp:
        bg=Image.new('RGBA',(384,384),(20,24,32,255)); bg.alpha_composite(c); gif.append(bg.convert('RGB'))
    gif[0].save(base/f'preview-tide-witch-{act}-composite-16f-{ms}ms.gif',save_all=True,append_images=gif[1:],duration=ms,loop=0)
    # contact sheets dark + white
    for bgc,tag in [((20,24,32),'dark'),((245,245,245),'white')]:
        sheet=Image.new('RGB',(384*4,384*4),bgc)
        for i,c in enumerate(comp):
            bg=Image.new('RGBA',(384,384),bgc+(255,)); bg.alpha_composite(c)
            sheet.paste(bg.convert('RGB'),((i%4)*384,(i//4)*384))
        sheet.resize((1024,1024)).save(base/'qc'/f'contact-composite-{tag}.jpg',quality=92)
    qc={'action':act,'ms_per_frame':ms,'atlases':names,
        'launch_frame':8 if act=='attack' else 9,
        'frames':{str(i):{'kind':params[i][0],'center':params[i][1:3],'radius_or_halfheight':params[i][3],'strength':params[i][4],'trail':params[i][5]} if i in params else None for i in range(1,17)},
        'notes':'procedural PIL/numpy, supersample2x, soft edge, composite unquantized preferred (quantized alpha banding)'}
    (base/'qc'/f'qc-{act}-effects.json').write_text(json.dumps(qc,ensure_ascii=False,indent=1))
    print(act,names)

build('attack',attack,70,'projectile')
build('skill',skill,105,'effect')
