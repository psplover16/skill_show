from PIL import Image
import numpy as np, glob, json, pathlib, base64
SS=2; W=H=384
rng=np.random.default_rng(20270102)
Y,X=np.mgrid[0:H*SS,0:W*SS].astype(np.float32); X/=SS; Y/=SS
ROOT=pathlib.Path.home()/'workspace/skill_show_work'

def layer(): return np.zeros((H*SS,W*SS,4),np.float32)
def add(L,rgb,alpha):
    a=np.clip(alpha,0,1)[...,None]
    L[:,:,:3]=np.array(rgb,np.float32)*a+L[:,:,:3]*(1-a)
    L[:,:,3:4]=a+L[:,:,3:4]*(1-a)
def finish(L):
    return Image.fromarray((np.clip(L,0,1)*255).astype(np.uint8),'RGBA').resize((W,H),Image.LANCZOS)

def glow(L,cx,cy,r,s,particles=0):
    d=np.sqrt((X-cx)**2+(Y-cy)**2)
    add(L,(0.20,0.80,0.35),s*0.50*np.exp(-(d/(r*1.15))**2))          # green outer
    add(L,(0.55,0.95,0.45),s*0.55*np.exp(-(d/(r*0.62))**2))          # bright green
    add(L,(1.00,0.85,0.45),s*0.65*np.exp(-(d/(r*0.34))**2))          # warm gold core (amber orb)
    add(L,(1.00,0.97,0.80),s*0.55*np.exp(-(d/(r*0.16))**2))
    for _ in range(particles):  # drifting leaf motes
        th=rng.uniform(0,2*np.pi); rr=r*rng.uniform(0.5,1.5)
        px,py=cx+rr*np.cos(th),cy+rr*np.sin(th)*0.85-rng.uniform(0,14)
        dd=np.sqrt((X-px)**2+(Y-py)**2)
        add(L,(0.65,1.0,0.55),s*0.7*np.exp(-(dd/rng.uniform(1.2,2.6))**2))

def leaf(L,cx,cy,length,width,angle,s,trail=0):
    glow(L,cx,cy,length*0.85,s*0.75)
    if trail>0:  # green particle trail behind (left)
        for _ in range(46):
            px=cx-rng.uniform(4,trail); py=cy+rng.normal(0,width*0.55)
            dd=np.sqrt((X-px)**2+(Y-py)**2)
            fade=1-(cx-px)/trail
            add(L,(0.45,0.95,0.45),s*0.65*fade*np.exp(-(dd/rng.uniform(1.2,3.0))**2))
    ca,sa=np.cos(angle),np.sin(angle)
    u=(X-cx)*ca+(Y-cy)*sa; v=-(X-cx)*sa+(Y-cy)*ca
    t=u/(length/2)  # -1..1, tip at +1
    half=width/2*np.clip(1-t**2,0,1)**0.55*(1-0.25*np.clip(t,0,1))
    inside=(np.abs(t)<1)&(np.abs(v)<half)
    edge=np.clip((half-np.abs(v))/2.2,0,1)
    grad=0.5+0.5*t
    body=np.where(inside,s*edge,0)
    # two-tone green by gradient: draw dark then light offset
    add(L,(0.08,0.45,0.16),body)
    add(L,(0.35,0.85,0.30),body*np.clip(grad,0,1)*0.85)
    add(L,(0.75,1.0,0.55),body*np.clip(1-np.abs(v)/(width*0.30),0,1)*0.7)  # vein highlight
    vein=np.where(inside&(np.abs(v)<1.1),s*0.9,0)
    add(L,(0.90,1.0,0.70),vein)
    # side veins
    for k in range(-3,4):
        if k==0: continue
        vv=v-np.sign(k)*(np.abs(u-k*length/9))*0.55
        m=inside&(np.abs(vv)<0.9)&(np.sign(v)==np.sign(k))
        add(L,(0.80,1.0,0.60),np.where(m,s*0.45,0))

def particles(L,cx,cy,s,n=30,spread=30):
    for _ in range(n):
        px=cx+rng.normal(0,spread); py=cy+rng.normal(0,spread*0.5)
        dd=np.sqrt((X-px)**2+(Y-py)**2)
        add(L,(0.55,0.98,0.50),s*0.7*np.exp(-(dd/rng.uniform(1.2,2.8))**2))

# ---- params (frame: tuple) ----
# attack aligned: charge glow at orb, release f9 leaf 24px below orb, horizontal
attack_orb={5:(290,125),6:(310,140),7:(330,135),8:(340,125)}
attack_fx={}
for i,(cx,cy) in attack_orb.items(): attack_fx[i]=('glow',cx,cy,16+7*(i-5),0.35+0.2*(i-5))
attack_fx[9]=('leaf',346,149,62,32,-0.5,1.0,40)
attack_fx[10]=('leaf',362,149,60,30,0.4,0.95,58)
attack_fx[11]=('leaf',376,149,54,27,1.3,0.8,56)
attack_fx[12]=('leaf',386,149,46,23,2.2,0.5,48)
attack_fx[13]=('particles',366,149,0.4)
# attack centered
attack_c={}
for i in range(5,9): attack_c[i]=('glow',60,192,16+7*(i-5),0.35+0.2*(i-5))
for i,(cx,ang,s) in {9:(96,-0.5,1.0),10:(146,0.4,0.98),11:(196,1.3,0.95),12:(244,2.2,0.92),13:(288,3.1,0.85),14:(328,4.0,0.6)}.items():
    attack_c[i]=('leaf',cx,192,66,34,ang,s,64)
attack_c[15]=('particles',330,192,0.35)
# skill aligned glow
skill_pts={5:(290,100,0.35),6:(300,100,0.50),7:(318,98,0.65),8:(332,92,0.80),
9:(338,85,1.0),10:(338,82,1.0),11:(333,88,0.85),12:(322,95,0.55),13:(305,102,0.30)}
skill_fx={i:('glowp',cx,cy,26+36*s,s) for i,(cx,cy,s) in skill_pts.items()}
skill_c={i:('glowp',192,192,26+36*s,s) for i,(cx,cy,s) in skill_pts.items()}
# racial glow curve f5 start, f11 peak, f12 decay, f15 normal
racial_pts={5:(288,72,0.18),6:(280,60,0.35),7:(275,55,0.55),8:(273,55,0.72),
9:(273,55,0.86),10:(273,60,0.96),11:(278,68,1.0),12:(280,80,0.78),
13:(284,92,0.52),14:(286,102,0.26)}
racial_fx={i:('glow',cx,cy,28+34*s,s) for i,(cx,cy,s) in racial_pts.items()}

def render(params):
    fx=[]
    for i in range(1,17):
        L=layer()
        if i in params:
            p=params[i]
            if p[0]=='glow': glow(L,p[1],p[2],p[3],p[4])
            elif p[0]=='glowp': glow(L,p[1],p[2],p[3],p[4],particles=int(34*p[4]))
            elif p[0]=='leaf': leaf(L,p[1],p[2],p[3],p[4],p[5],p[6],trail=p[7])
            elif p[0]=='particles': particles(L,p[1],p[2],p[3])
        fx.append(finish(L))
    return fx

def save_atlas(imgs,path):
    at=Image.new('RGBA',(6144,384),(0,0,0,0))
    for i,im in enumerate(imgs): at.paste(im,(i*384,0))
    at.save(path)
    at.quantize(colors=256,method=Image.FASTOCTREE).save(str(path).replace('.png','-quantized.png'))
    return path.name

def save_gif(imgs,path,ms):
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

def build(act,ms,fxname,params,centered=None,extra_qc=None):
    base=ROOT/f'forest-priestess-{act}'/'out'
    body=[Image.open(p).convert('RGBA') for p in sorted(glob.glob(str(base/'frames/*.png')))]
    assert len(body)==16, (act,len(body))
    fx=render(params)
    comp=[]
    for b,f in zip(body,fx):
        c=b.copy(); c.alpha_composite(f); comp.append(c)
    names={}
    names['body']=save_atlas(body,base/'atlas'/f'atlas-forest-priestess-{act}-body-6144x384-16f.png')
    names[fxname]=save_atlas(fx,base/'atlas'/f'atlas-forest-priestess-{act}-{fxname}-6144x384-16f.png')
    names['composite']=save_atlas(comp,base/'atlas'/f'atlas-forest-priestess-{act}-composite-6144x384-16f.png')
    for d,imgs in [(f'frames-{fxname}',fx),('frames-composite',comp)]:
        (base/d).mkdir(exist_ok=True)
        for i,im in enumerate(imgs,1): im.save(base/d/f'frame-{i:02d}.png')
    save_gif(comp,base/f'preview-forest-priestess-{act}-composite-16f-{ms}ms.gif',ms)
    contact(comp,base/'qc'/f'contact-composite-dark.jpg',(20,24,32))
    contact(comp,base/'qc'/f'contact-composite-white.jpg',(245,245,245))
    contact(fx,base/'qc'/f'contact-{fxname}-dark.jpg',(20,24,32))
    qc={'action':act,'ms_per_frame':ms,'atlases':names,
        'frames':{str(i):(list(params[i]) if i in params else None) for i in range(1,17)},
        'notes':'procedural PIL/numpy supersample2x, warm gold-green glow, soft edge; composite unquantized preferred (quantized alpha banding)'}
    if extra_qc: qc.update(extra_qc)
    if centered is not None:
        cfx=render(centered)
        names[fxname+'-centered']=save_atlas(cfx,base/'atlas'/f'atlas-forest-priestess-{act}-{fxname}-centered-6144x384-16f.png')
        (base/f'frames-{fxname}-centered').mkdir(exist_ok=True)
        for i,im in enumerate(cfx,1): im.save(base/f'frames-{fxname}-centered'/f'frame-{i:02d}.png')
        save_gif(cfx,base/f'preview-forest-priestess-{act}-{fxname}-centered-16f-{ms}ms.gif',ms)
        contact(cfx,base/'qc'/f'contact-{fxname}-centered-dark.jpg',(20,24,32))
        qc['atlases']=names
        qc['centered_frames']={str(i):(list(centered[i]) if i in centered else None) for i in range(1,17)}
    (base/'qc'/f'qc-{act}-effects.json').write_text(json.dumps(qc,ensure_ascii=False,indent=1))
    print(act,names)
    return names

build('attack',70,'projectile',attack_fx,centered=attack_c,
      extra_qc={'orb_centers':attack_orb,'launch_frame':9,'trajectory':'horizontal, 24px below orb (y=149)'})
build('skill',105,'effect',skill_fx,centered=skill_c,
      extra_qc={'glow_centers':{i:v[:2] for i,v in skill_pts.items()},'peak_frames':[9,10]})
build('racial',105,'glow',racial_fx,
      extra_qc={'glow_centers':{i:v[:2] for i,v in racial_pts.items()},
                'curve':'f5 start 0.18, f11 peak 1.0, f12 decay, f15 normal'})

# ---- showcase rebuild: one page, composite + centered effect rows ----
cards=[
 ('idle 待機（重生版）','雙腳不踏步，腳底 y=374 一條線。',88,[0,6,12,18,24,30,36,42,48,54,60,66,72,78,84,90],
  'forest-priestess-idle/out/atlas/atlas-forest-priestess-idle-regen-6144x384-16f.png'),
 ('move-a 移動（v2 定版）','去停頓加速版，已定版。',55,[8,13,17,22,26,31,35,40,44,49,53,58,62,67,71,76],
  'forest-priestess-move-a/out/atlas/atlas-forest-priestess-move-a-v2-6144x384-16f.png'),
 ('attack 攻擊（葉片投射物後製完成）','蓄力綠光聚集，第9格水平發射葉片、軌跡偏下24px。杖尖碰右緣格未納入，人物偏小，飛行距離受格寬限制。',70,[0,8,16,24,32,40,46,52,55,59,63,67,72,80,88,95],
  'forest-priestess-attack/out/atlas/atlas-forest-priestess-attack-composite-6144x384-16f.png'),
 ('attack 葉片投射物特效單獨版（置中・遊戲單獨用）','左中蓄力、水平飛至右側，旋轉葉片＋綠拖尾。',70,list(range(16)),
  'forest-priestess-attack/out/atlas/atlas-forest-priestess-attack-projectile-centered-6144x384-16f.png'),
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
parts.append('</style></head><body><h1>森語龍祭司 全動作展示</h1><p>6/6 本體完成；attack 葉片投射物、skill／racial 綠光暈後製完成，特效單獨版置中遊戲用。</p>')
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
