from PIL import Image
import numpy as np, json, pathlib
SS=2; W=H=384
rng=np.random.default_rng(20270103)
Y,X=np.mgrid[0:H*SS,0:W*SS].astype(np.float32); X/=SS; Y/=SS
def layer(): return np.zeros((H*SS,W*SS,4),np.float32)
def add(L,rgb,alpha):
    a=np.clip(alpha,0,1)[...,None]
    L[:,:,:3]=rgb*a+L[:,:,:3]*(1-a); L[:,:,3:4]=a+L[:,:,3:4]*(1-a)
def finish(L):
    L=np.clip(L,0,1); L[L[:,:,3]<0.03]=0
    return Image.fromarray((L*255).astype(np.uint8),'RGBA').resize((W,H),Image.LANCZOS)

def orb(L,cx,cy,r,s,trail=0):
    d=np.sqrt((X-cx)**2+(Y-cy)**2)
    add(L,np.array([0.25,0.75,0.95],np.float32),s*0.55*np.exp(-(d/(r*1.9))**2))
    if trail>0:  # horizontal trail to the left
        u=X-cx; v=Y-cy; m=(u<0)&(u>-trail)
        width=r*(0.85+u/trail*0.75)
        a=np.where(m,s*0.75*np.exp(-(v/np.maximum(width,1))**2)*(1+u/trail)**1.2,0)
        add(L,np.array([0.35,0.8,0.98],np.float32),a)
    e=np.sqrt(((X-cx)/(r*1.25))**2+((Y-cy)/r)**2)
    add(L,np.array([0.05,0.45,0.95],np.float32),np.clip(s*np.clip(1.15-e,0,1)**1.4*1.25,0,1))
    core=np.sqrt(((X-(cx-r*0.3))/(r*0.55))**2+((Y-(cy-r*0.3))/(r*0.45))**2)
    add(L,np.array([0.85,0.98,1.0],np.float32),s*np.clip(1-core,0,1)**1.5*0.95)
    for _ in range(int(r*1.6)):
        px,py=cx+rng.normal(0,r*0.55),cy+rng.normal(0,r*0.45)
        dd=np.sqrt((X-px)**2+(Y-py)**2)
        add(L,np.array([0.95,1,1],np.float32),s*0.5*np.exp(-(dd/1.8)**2))
    for _ in range(10):
        th=rng.uniform(0,2*np.pi); rr=r*rng.uniform(1.15,1.9)
        px,py=cx+rr*np.cos(th),cy+rr*np.sin(th)*0.8
        dd=np.sqrt((X-px)**2+(Y-py)**2)
        add(L,np.array([0.6,0.92,1],np.float32),s*0.65*np.exp(-(dd/rng.uniform(1.2,2.6))**2))

def column(L,x0,x1,cy,s,half):
    u=X-x0; v=Y-cy; length=x1-x0
    widen=half*(1+np.clip(u,0,length)/260)
    core=np.exp(-(v/np.maximum(widen*0.38,1))**2)
    body=np.exp(-(v/np.maximum(widen,1))**2)
    left=np.clip(u/22,0,1)**0.7; right=np.clip((x1-X)/34,0,1)**0.7
    along=left*right
    add(L,np.array([0.15,0.6,0.92],np.float32),s*0.95*body*along)
    add(L,np.array([0.8,0.97,1.0],np.float32),s*0.9*core*along)
    d=np.sqrt((X-x0)**2+(Y-cy)**2)  # source splash at left end
    add(L,np.array([0.5,0.9,1],np.float32),s*0.55*np.exp(-(d/(half*1.5))**2))
    for _ in range(180):
        px=rng.uniform(x0,x1); spread=half*(1+(px-x0)/260)
        py=cy+rng.normal(0,spread*0.75)
        dd=np.sqrt((X-px)**2+(Y-py)**2)
        fade=np.clip((px-x0)/22,0,1)*np.clip((x1-px)/34,0,1)
        add(L,np.array([0.95,1,1],np.float32),s*0.55*fade*np.exp(-(dd/rng.uniform(1.0,2.4))**2))

def droplets(L,cx,cy,s,n=26,spread=26):
    for _ in range(n):
        px=cx+rng.normal(0,spread); py=cy+rng.normal(0,spread*0.55)+abs(rng.normal(0,7))
        dd=np.sqrt((X-px)**2+(Y-py)**2)
        add(L,np.array([0.6,0.92,1],np.float32),s*0.7*np.exp(-(dd/rng.uniform(1.2,2.8))**2))

# attack: charge at (60,192) f5-7, launch f8, fly to x=330 f13, residue f14-15
attack={5:('orb',60,192,10,0.55,0),6:('orb',60,192,14,0.75,0),7:('orb',60,192,17,0.95,0),
8:('orb',92,192,20,1.0,42),9:('orb',140,192,19,1.0,64),10:('orb',190,192,18,0.97,72),
11:('orb',240,192,17,0.92,72),12:('orb',286,192,15,0.82,64),13:('orb',330,192,12,0.62,52),
14:('drop',318,194,0,0.5,0),15:('drop',312,198,0,0.28,0)}
# skill: charge orb at (52,192) f3-8, column f9-11 x40->300/344/320, residue f12
skill={3:('orb',60,192,9,0.45,0),4:('orb',60,192,12,0.6,0),5:('orb',60,192,14,0.7,0),
6:('orb',60,192,15,0.8,0),7:('orb',60,192,16,0.9,0),8:('orb',60,192,18,1.0,0),
9:('col',48,300,192,0.95,13),10:('col',48,344,192,1.0,18),11:('col',48,320,192,0.75,11),
12:('drop',190,194,0,0.55,0)}

def build(act,params,ms,fxname):
    base=pathlib.Path.home()/f'workspace/skill_show_work/tide-witch-{act}/out'
    fx=[]
    for i in range(1,17):
        L=layer()
        if i in params:
            p=params[i]
            if p[0]=='orb': orb(L,p[1],p[2],p[3],p[4],p[5])
            elif p[0]=='col': column(L,p[1],p[2],p[3],p[4],p[5])
            else: droplets(L,p[1],p[2],p[4],spread=60 if act=='skill' else 26)
        fx.append(finish(L))
    at=Image.new('RGBA',(6144,384),(0,0,0,0))
    for i,im in enumerate(fx): at.paste(im,(i*384,0))
    name=f'atlas-tide-witch-{act}-{fxname}-centered-6144x384-16f.png'
    at.save(base/'atlas'/name)
    at.quantize(colors=256,method=Image.FASTOCTREE).save(base/'atlas'/name.replace('.png','-quantized.png'))
    d=base/f'frames-{fxname}-centered'; d.mkdir(exist_ok=True)
    for i,im in enumerate(fx,1): im.save(d/f'frame-{i:02d}.png')
    gif=[]
    for f in fx:
        bg=Image.new('RGBA',(384,384),(20,24,32,255)); bg.alpha_composite(f); gif.append(bg.convert('RGB'))
    gif[0].save(base/f'preview-tide-witch-{act}-{fxname}-centered-16f-{ms}ms.gif',save_all=True,append_images=gif[1:],duration=ms,loop=0)
    for bgc,tag in [((20,24,32),'dark'),((245,245,245),'white')]:
        sheet=Image.new('RGB',(384*4,384*4),bgc)
        for i,f in enumerate(fx):
            bg=Image.new('RGBA',(384,384),bgc+(255,)); bg.alpha_composite(f)
            sheet.paste(bg.convert('RGB'),((i%4)*384,(i//4)*384))
        sheet.resize((1024,1024)).save(base/'qc'/f'contact-{fxname}-centered-{tag}.jpg',quality=92)
    frames={}
    for i in range(1,17):
        if i not in params: frames[str(i)]=None; continue
        p=params[i]
        if p[0]=='orb': frames[str(i)]={'kind':'orb','center':[p[1],p[2]],'radius':p[3],'strength':p[4],'trail':p[5]}
        elif p[0]=='col': frames[str(i)]={'kind':'column','x_range':[p[1],p[2]],'center_y':p[3],'strength':p[4],'half_height':p[5]}
        else: frames[str(i)]={'kind':'droplets','center':[p[1],p[2]],'strength':p[4]}
    qc={'action':act,'variant':'centered standalone game effect','ms_per_frame':ms,'atlas':name,
        'cell':[384,384],'frames':frames,
        'notes':'centered y=192, full flight/column length, soft edges both ends, unquantized preferred'}
    (base/'qc'/f'qc-{act}-effects-centered.json').write_text(json.dumps(qc,ensure_ascii=False,indent=1))
    # alpha bbox check per frame (edge touch)
    for i,f in enumerate(fx,1):
        bb=f.getchannel('A').getbbox()
        print(act,i,bb)
    print(act,name)

build('attack',attack,70,'projectile')
build('skill',skill,105,'effect')
