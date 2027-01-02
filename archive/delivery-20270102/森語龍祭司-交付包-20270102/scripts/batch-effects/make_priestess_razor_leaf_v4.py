"""森語 attack 投射物 v4: 葉尖朝右不旋轉, 高速拉長變形+向後殘影+速度線; 單獨版空中靜態懸浮不飛走."""
from PIL import Image
import numpy as np, glob, json, pathlib, base64
SS=2; W=H=384
rng=np.random.default_rng(20270103)
Y,X=np.mgrid[0:H*SS,0:W*SS].astype(np.float32); X/=SS; Y/=SS
ROOT=pathlib.Path.home()/'workspace/skill_show_work'
BASE=ROOT/'forest-priestess-attack'/'out'

def layer(): return np.zeros((H*SS,W*SS,4),np.float32)
def add(L,rgb,alpha):
    a=np.clip(alpha,0,1)[...,None]
    L[:,:,:3]=np.array(rgb,np.float32)*a+L[:,:,:3]*(1-a)
    L[:,:,3:4]=a+L[:,:,3:4]*(1-a)
def finish(L):
    return Image.fromarray((np.clip(L,0,1)*255).astype(np.uint8),'RGBA').resize((W,H),Image.LANCZOS)

def glow(L,cx,cy,r,s):
    d=np.sqrt((X-cx)**2+(Y-cy)**2)
    add(L,(0.20,0.80,0.35),s*0.50*np.exp(-(d/(r*1.15))**2))
    add(L,(0.55,0.95,0.45),s*0.55*np.exp(-(d/(r*0.62))**2))
    add(L,(1.00,0.85,0.45),s*0.65*np.exp(-(d/(r*0.34))**2))
    add(L,(1.00,0.97,0.80),s*0.55*np.exp(-(d/(r*0.16))**2))

def sharp_leaf(L,cx,cy,length,width,angle,s):
    """銳利彎刀葉: 兩端尖, 微彎, 鋸齒邊, 亮綠刃緣+深綠身+亮葉脈"""
    ca,sa=np.cos(angle),np.sin(angle)
    u=(X-cx)*ca+(Y-cy)*sa; v=-(X-cx)*sa+(Y-cy)*ca
    t=u/(length/2)                       # -1..1 tip +1
    bend=0.30*width*np.clip(-t,0,1)**2-0.06*width*np.clip(t,0,1)**2  # tail swept back by speed
    vv=v-bend
    prof=np.clip(1-t**2,0,1)**np.where(t>0,0.95,0.55)  # sharp leading tip, fuller tail
    serr=1+0.07*np.sin(t*22+1.3)         # serrated edge
    half=width/2*prof*serr*(1-0.30*np.clip(t,0,1))  # flattened by speed
    inside=(np.abs(t)<1)&(np.abs(vv)<half)
    edge_d=half-np.abs(vv)               # distance to rim
    aa=np.clip(edge_d/1.6,0,1)
    body=np.where(inside,s*aa,0)
    grad=0.5+0.5*t
    add(L,(0.05,0.38,0.12),body)                                   # deep green shadow
    add(L,(0.09,0.55,0.17),body*np.clip(grad+0.25,0,1)*0.9)       # emerald body
    add(L,(0.28,0.82,0.26),body*np.clip(1-np.abs(vv)/(width*0.42),0,1)*0.70)
    rim=np.where(inside&(edge_d<1.5),s*aa,0)                       # bright sharp rim
    add(L,(0.55,0.95,0.40),rim*0.45)
    vein=np.where(inside&(np.abs(vv)<1.0),s*0.75,0)
    add(L,(0.92,1.0,0.72),vein)
    for k in range(-3,4):                                          # side veins
        if k==0: continue
        d2=vv-np.sign(k)*np.abs(u-k*length/9)*0.6
        m=inside&(np.abs(d2)<0.8)&(np.sign(vv)==np.sign(k))
        add(L,(0.82,1.0,0.60),np.where(m,s*0.5,0))

def curled_leaf(L,cx,cy,length,width,angle,s):
    """捲起葉: 筒狀/芽狀緊縮, 螺旋捲紋, 葉尖朝右微勾"""
    ca,sa=np.cos(angle),np.sin(angle)
    u=(X-cx)*ca+(Y-cy)*sa; v=-(X-cx)*sa+(Y-cy)*ca
    t=u/(length/2)
    # teardrop tube: fuller rear, tapered hooked front
    prof=np.clip(1-t**2,0,1)**np.where(t>0,0.65,0.42)
    bend=0.22*width*np.clip(t,0,1)**2  # tip hooks
    vv=v-bend
    half=width/2*prof
    inside=(np.abs(t)<1)&(np.abs(vv)<half)
    edge_d=half-np.abs(vv); aa=np.clip(edge_d/1.5,0,1)
    body=np.where(inside,s*aa,0)
    add(L,(0.04,0.32,0.10),body)
    add(L,(0.13,0.62,0.19),body*np.clip(0.75-0.5*np.abs(vv)/max(width/2,1),0,1))
    # spiral roll bands wrapping around tube
    bands=0.5+0.5*np.sin(u*0.62+vv*0.85+1.2)
    add(L,(0.03,0.26,0.08),body*np.clip(bands-0.55,0,1)*1.4)
    add(L,(0.55,0.98,0.42),body*np.clip(0.45-bands,0,1)*1.1)
    # central seam of the roll
    seam=np.where(inside&(np.abs(vv-0.18*width*np.sin(t*2.2))<1.1),s*0.9,0)
    add(L,(0.85,1.0,0.62),seam)
    rim=np.where(inside&(edge_d<1.4),s*aa,0)
    add(L,(0.70,1.0,0.48),rim*0.5)

def morph_leaf(L,cx,cy,length,angle,s,open_amt):
    """open 0=捲起筒狀, 1=完全展開拉長; 中間交叉漸變+尺寸生長"""
    o=float(np.clip(open_amt,0,1))
    clen=length*(0.52+0.20*o); cwid=length*0.34*(1-0.25*o)
    if o<0.98:
        curled_leaf(L,cx-length*0.10*(1-o),cy,clen,cwid,angle,s*(1-o*0.85))
    if o>0.02:
        olen=length*(0.62+0.38*o)
        sharp_leaf(L,cx,cy,olen,olen*0.30,angle,s*np.clip(o*1.25,0,1))

def speed_lines(L,cx,cy,s,n=7,spread=16):
    for _ in range(n):
        py=cy+rng.normal(0,spread); x1=cx-rng.uniform(14,30); x0=x1-rng.uniform(22,52)
        m=(X>=x0)&(X<=x1)&(np.abs(Y-py)<1.1)
        fade=np.clip((X-x0)/max(x1-x0,1),0,1)
        add(L,(0.60,1.0,0.55),np.where(m,s*0.32*fade,0))

def particles(L,cx,cy,s,n=34,spread=34):
    for _ in range(n):
        px=cx+rng.normal(0,spread); py=cy+rng.normal(0,spread*0.55)
        dd=np.sqrt((X-px)**2+(Y-py)**2)
        add(L,(0.55,0.98,0.50),s*0.7*np.exp(-(dd/rng.uniform(1.2,2.8))**2))

# 11 dense leaves: y-offset, x-offset, length, speed factor, fixed angle
LEAVES=[(-42,-20,50,0.86,-0.12),(-34,-6,58,0.96,-0.08),(-26,8,62,1.05,-0.05),
        (-17,-14,56,0.92,-0.03),(-9,14,66,1.14,-0.01),(0,20,68,1.18,0.0),
        (9,12,64,1.10,0.03),(17,-10,57,0.94,0.05),(26,6,61,1.03,0.08),
        (34,-8,55,0.90,0.11),(42,-18,49,0.84,0.14)]

def razor(L,cx,cy,step,spread,s,size_scale=1.0,open_amt=1.0):
    glow(L,cx+step,cy,30,s*0.22)
    for off,xoff,size,spd,ang in LEAVES:
        lx=cx+step*spd+xoff*spread; ly=cy+off*spread; size=size*size_scale
        if open_amt>0.55:
            speed_lines(L,lx-size*0.4,ly,s*(open_amt-0.4),n=4,spread=size*0.14)
            for dx,ga,st in [(-20,0.09,1.22),(-10,0.20,1.10)]:
                sharp_leaf(L,lx+dx*size_scale,ly,size*st,size*0.25,ang,s*ga*open_amt)
        morph_leaf(L,lx,ly,size,ang,s,open_amt)

def curled_bundle(L,cx,cy,s,scale=1.0):
    """蓄力: 捲葉小團在杖尖聚集"""
    for k,(off,xoff,size,spd,ang) in enumerate(LEAVES):
        lx=cx+xoff*0.48*scale; ly=cy+off*0.52*scale
        curled_leaf(L,lx,ly,size*0.52*scale,size*0.20*scale,ang*1.6,s*(0.75+0.25*((k%3)/2)))

def render(mode):
    fx=[]; qc={}
    orb={5:(290,125),6:(310,140),7:(330,135),8:(340,125)}
    for i in range(1,17):
        L=layer(); info=None
        if mode=='aligned':
            if i in orb:
                cx,cy=orb[i]; glow(L,cx,cy,16+7*(i-5),0.35+0.2*(i-5))
                curled_bundle(L,cx,cy+8,0.42+0.13*(i-5),scale=0.62+0.10*(i-5))
                info={'type':'charge_glow_curled_bundle','center':[cx,cy],'leaf_count':11,'state':'curled'}
            elif i in (9,10,11,12):
                step={9:-6,10:6,11:18,12:30}[i]
                spread={9:0.30,10:0.62,11:0.90,12:1.08}[i]
                s={9:1.0,10:0.97,11:0.88,12:0.55}[i]
                open_amt={9:0.05,10:0.45,11:0.82,12:1.0}[i]
                razor(L,332,149,step,spread,s,size_scale=0.68,open_amt=open_amt)
                info={'type':'razor_leaf_x11','launch':[336,149],'step':step,'spread':spread,'strength':s,'open_amt':open_amt,
                      'state':{9:'curled just emerged from staff',10:'half-open unfolding',11:'mostly open',12:'fully open fast fly-out'}[i]}
            elif i==13:
                particles(L,368,149,0.4); info={'type':'particles','center':[368,149]}
        else:  # centered static hover: leaves fixed in mid-air, rotate+bob only
            glow(L,192,192,66,0.30)
            hover=[(-78,-62,78,-0.10,0.72),(-18,-78,86,-0.05,0.78),(48,-66,80,-0.02,0.72),
                   (84,-18,88,0.02,0.78),(-84,28,76,0.06,0.72),(-28,74,84,0.10,0.78),(44,70,82,0.12,0.72),
                   (-52,-28,94,-0.06,1.0),(8,-34,102,-0.01,1.0),(66,22,96,0.05,1.0),(-6,28,100,0.08,1.0)]
            for k,(hx,hy,size,ang0,la) in enumerate(hover):
                ph=2*np.pi*(i-1)/16
                bob=3*np.sin(ph+k*1.1)
                lx,ly=192+hx,192+hy+bob
                ang=ang0+0.02*np.sin(ph*2+k)          # slight tremble, no rotation
                stretch=1+0.03*np.sin(ph+k*0.7)        # speed deformation pulse
                speed_lines(L,lx-size*0.45,ly,0.55*la,n=4,spread=size*0.13)
                for dx,ga,st in [(-26,0.10,1.28),(-13,0.22,1.14)]:
                    sharp_leaf(L,lx+dx,ly,size*st*stretch,size*0.25,ang,ga*la*(0.8+0.2*np.sin(ph+k)))
                sharp_leaf(L,lx,ly,size*stretch,size*0.29,ang,la)
            particles(L,192,192,0.25,n=16,spread=95)
            info={'type':'razor_leaf_x11_dense_static_hover_open','center':[192,192],
                  'leaf_positions':[[192+hx,192+hy] for hx,hy,_,_,_ in hover],'leaf_angles_rad':[a for _,_,_,a,_ in hover],
                  'motion':'positions fixed mid-air, tips pointing right, no rotation; slight bob/tremble/afterimage pulse, seamless loop'}
        fx.append(finish(L)); qc[str(i)]=info
    return fx,qc

def save_atlas(imgs,path):
    at=Image.new('RGBA',(6144,384),(0,0,0,0))
    for i,im in enumerate(imgs): at.paste(im,(i*384,0))
    at.save(path)
    at.quantize(colors=256,method=Image.FASTOCTREE).save(str(path).replace('.png','-quantized.png'))
    return path.name
def save_gif(imgs,path,ms=70):
    gif=[]
    for c in imgs:
        bg=Image.new('RGBA',(384,384),(20,24,32,255)); bg.alpha_composite(c); gif.append(bg.convert('RGB'))
    gif[0].save(path,save_all=True,append_images=gif[1:],duration=ms,loop=0)
def contact(imgs,path,bgc):
    sheet=Image.new('RGB',(1536,1536),bgc)
    for i,c in enumerate(imgs):
        bg=Image.new('RGBA',(384,384),bgc+(255,)); bg.alpha_composite(c)
        sheet.paste(bg.convert('RGB'),((i%4)*384,(i//4)*384))
    sheet.resize((1024,1024)).save(path,quality=92)

body=[Image.open(p).convert('RGBA') for p in sorted(glob.glob(str(BASE/'frames/*.png')))]
assert len(body)==16
fx,qc_a=render('aligned'); cfx,qc_c=render('centered')
comp=[]
for b,f in zip(body,fx):
    c=b.copy(); c.alpha_composite(f); comp.append(c)
names={}
names['projectile-v4']=save_atlas(fx,BASE/'atlas/atlas-forest-priestess-attack-projectile-v4-6144x384-16f.png')
names['composite-v4']=save_atlas(comp,BASE/'atlas/atlas-forest-priestess-attack-composite-v4-6144x384-16f.png')
names['projectile-centered-v4']=save_atlas(cfx,BASE/'atlas/atlas-forest-priestess-attack-projectile-centered-v4-6144x384-16f.png')
for d,imgs in [('frames-projectile-v4',fx),('frames-composite-v4',comp),('frames-projectile-centered-v4',cfx)]:
    (BASE/d).mkdir(exist_ok=True)
    for i,im in enumerate(imgs,1): im.save(BASE/d/f'frame-{i:02d}.png')
save_gif(comp,BASE/'preview-forest-priestess-attack-composite-v4-16f-70ms.gif')
save_gif(cfx,BASE/'preview-forest-priestess-attack-projectile-centered-v4-16f-70ms.gif')
contact(comp,BASE/'qc/contact-composite-v4-dark.jpg',(20,24,32))
contact(comp,BASE/'qc/contact-composite-v4-white.jpg',(245,245,245))
contact(fx,BASE/'qc/contact-projectile-v4-dark.jpg',(20,24,32))
contact(cfx,BASE/'qc/contact-projectile-centered-v4-dark.jpg',(20,24,32))
qc={'action':'attack','version':'v4 dense razor-leaf x11, curled at staff then unfolding in flight, tips forward no rotation (original drawing)',
    'ms_per_frame':70,'atlases':names,'leaf_count':11,
    'leaves':[{'y_offset':o,'x_offset':xo,'length':sz,'speed_factor':sp,'fixed_angle_rad':ph}
              for o,xo,sz,sp,ph in LEAVES],
    'frames':qc_a,'centered_frames':qc_c,
    'notes':'11 dense sharp leaves, curled bundle at staff f5-9, half-open f10, mostly open f11, fully open f12, tips forward, no rotation scatter horizontal, trajectory 24px below orb y=149 aligned / y=192 centered; speed afterimages trailing behind + speed lines; leaves elongated/flattened, tail swept back; composite unquantized preferred'}
(BASE/'qc/qc-attack-effects-v4.json').write_text(json.dumps(qc,ensure_ascii=False,indent=1))
print(names)

# ---- showcase rebuild (attack -> v2) ----
cards=[
 ('idle 待機（重生版）','雙腳不踏步，腳底 y=374 一條線。',88,[0,6,12,18,24,30,36,42,48,54,60,66,72,78,84,90],
  'forest-priestess-idle/out/atlas/atlas-forest-priestess-idle-regen-6144x384-16f.png'),
 ('move-a 移動（v2 定版）','去停頓加速版，已定版。',55,[8,13,17,22,26,31,35,40,44,49,53,58,62,67,71,76],
  'forest-priestess-move-a/out/atlas/atlas-forest-priestess-move-a-v2-6144x384-16f.png'),
 ('attack 攻擊（飛葉快刀 v4 密集捲葉展開）','蓄力捲葉小團在杖尖聚集，第9格11片捲起狀態剛從法杖出現，第10格半開、第11格大半展開、第12格完全展開高速飛出；葉尖朝右不旋轉、密集葉群，軌跡偏下24px。人物偏小，合成版飛行距離受格寬限制。',70,[0,8,16,24,32,40,46,52,55,59,63,67,72,80,88,95],
  'forest-priestess-attack/out/atlas/atlas-forest-priestess-attack-composite-v4-6144x384-16f.png'),
 ('attack 飛葉快刀特效單獨版（空中靜態・遊戲單獨用 v4）','11片已展開葉子密集懸浮格子中央空中，葉尖朝右、位置固定不真的飛走，高速變形殘影呈現快速飛過感，16格只有輕微浮動/微顫，可當持續存在的投射物貼圖循環用。',70,list(range(16)),
  'forest-priestess-attack/out/atlas/atlas-forest-priestess-attack-projectile-centered-v4-6144x384-16f.png'),
 ('skill 森語祝福（綠光暈後製完成）','琥珀珠暖金綠光暈漸強、第9-10格最亮後衰減，附葉片粒子。',105,[0,8,16,24,32,40,46,52,58,64,70,76,82,88,92,95],
  'forest-priestess-skill/out/atlas/atlas-forest-priestess-skill-composite-6144x384-16f.png'),
 ('skill 綠光暈特效單獨版（置中・遊戲單獨用）','置中暖金綠光暈＋葉片粒子。',105,list(range(16)),
  'forest-priestess-skill/out/atlas/atlas-forest-priestess-skill-effect-centered-6144x384-16f.png'),
 ('racial 詠唱（綠光暈後製完成）','光暈第5格起、第11格最亮、第15格回正常；腳底 y=374 每格相同；人物偏小。',105,[0,6,12,18,26,34,42,48,54,60,66,72,78,84,90,95],
  'forest-priestess-racial/out/atlas/atlas-forest-priestess-racial-composite-6144x384-16f.png'),
 ('death 死亡','v2 納入倒下中段，完整倒下無跳格；邊距吃緊約10px，來源尾尖/杖頭貼邊少許裁切；人物偏小。',140,[0,10,20,30,38,44,48,52,56,60,64,68,71,76,84,92],
  'forest-priestess-death/out/atlas/atlas-forest-priestess-death-v2-6144x384-16f.png'),
]
css='body{background:#14181f;color:#e8ecf2;font-family:system-ui,sans-serif;padding:20px}.card{margin-bottom:36px}button{margin:2px;padding:6px 12px;cursor:pointer}.stage{width:384px;height:384px;background:#181c24}.spr{width:384px;height:384px;background-size:6144px 384px;background-repeat:no-repeat}.flip{transform:scaleX(-1)}.strip{display:flex;flex-wrap:wrap;margin-top:8px}.thumb{width:96px;height:96px;padding:0;background-size:1536px 96px;background-repeat:no-repeat;background-color:#181c24;border:1px solid #333}'
parts=['<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><title>森語龍祭司 全動作展示</title><style>'+css]
meta=[]
for idx,(title,desc,ms,sel,rel) in enumerate(cards):
    b64=base64.b64encode((ROOT/rel).read_bytes()).decode()
    parts.append(f'.c{idx} .spr,.c{idx} .thumb{{background-image:url(data:image/png;base64,{b64})}}')
    meta.append({'ms':ms,'sel':sel})
parts.append('</style></head><body><h1>森語龍祭司 全動作展示</h1><p>6/6 本體完成；attack 飛葉快刀 v4 密集捲葉展開、skill／racial 綠光暈後製完成，特效單獨版置中遊戲用。</p>')
for idx,(title,desc,ms,sel,rel) in enumerate(cards):
    thumbs=''.join(f'<button class="thumb" style="background-position:{-i*96}px 0" onclick="jump({idx},{i})" title="第{i+1}格 src{sel[i]}"></button>' for i in range(16))
    parts.append(f'<section class="card c{idx}"><h2>{title}</h2><p>{desc} 16格 {ms}ms/格</p>'
      f'<div class="stage" id="stage{idx}"><div class="spr" id="spr{idx}"></div></div><p id="info{idx}"></p>'
      f'<button onclick="step({idx},-1)">前一格</button><button onclick="step({idx},1)">後一格</button>'
      f'<button id="play{idx}" onclick="toggle({idx})">暫停</button><button onclick="replay({idx})">重播</button>'
      f'<button onclick="document.getElementById(\'spr{idx}\').classList.toggle(\'flip\')">左右看</button>'
      f'<button onclick="cycleBg({idx})">背景切換</button><div class="strip">{thumbs}</div></section>')
parts.append('<script>\nconst meta='+json.dumps(meta)+';const st=meta.map(()=>({f:0,playing:true,timer:null,bgi:0}));\n'
 "const bgs=['#181c24','#ffffff','#ff00ff','repeating-conic-gradient(#888 0% 25%,#ccc 0% 50%) 0 0/24px 24px'];\n"
 "function show(c){const s=st[c];document.getElementById('spr'+c).style.backgroundPosition=(-s.f*384)+'px 0';"
 "document.getElementById('info'+c).textContent='第 '+(s.f+1)+' / 16 格，來源格 src'+meta[c].sel[s.f]+'，'+meta[c].ms+'ms/格';}\n"
 "function play(c){const s=st[c];clearInterval(s.timer);s.timer=setInterval(()=>{s.f=(s.f+1)%16;show(c);},meta[c].ms);s.playing=true;document.getElementById('play'+c).textContent='暫停';}\n"
 "function pause(c){const s=st[c];clearInterval(s.timer);s.playing=false;document.getElementById('play'+c).textContent='播放';}\n"
 "function toggle(c){st[c].playing?pause(c):play(c);}\n"
 "function step(c,d){pause(c);st[c].f=(st[c].f+d+16)%16;show(c);}\n"
 "function jump(c,i){pause(c);st[c].f=i;show(c);}\n"
 "function replay(c){st[c].f=0;show(c);if(!st[c].playing)play(c);}\n"
 "function cycleBg(c){const s=st[c];s.bgi=(s.bgi+1)%bgs.length;document.getElementById('stage'+c).style.background=bgs[s.bgi];}\n"
 "meta.forEach((_,c)=>{show(c);play(c);});\n</script></body></html>")
out=ROOT/'森語龍祭司-全動作展示.html'
out.write_text(''.join(parts))
print('showcase',out.stat().st_size)
