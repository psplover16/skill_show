"""森語 attack 分離版: 飛葉快刀出現->準備發射 特效連續圖 (置中, 透明背景, 供自行拼接人物)."""
from PIL import Image
import numpy as np, json, pathlib, base64
# reuse drawing primitives from v4 (definitions only, before its render())
src=(pathlib.Path(__file__).parent/'make_priestess_razor_leaf_v4.py').read_text()
exec(src.split("def render(mode):")[0])

HOVER=[(-78,-62,78,-0.10,0.72),(-18,-78,86,-0.05,0.78),(48,-66,80,-0.02,0.72),
       (84,-18,88,0.02,0.78),(-84,28,76,0.06,0.72),(-28,74,84,0.10,0.78),(44,70,82,0.12,0.72),
       (-52,-28,94,-0.06,1.0),(8,-34,102,-0.01,1.0),(66,22,96,0.05,1.0),(-6,28,100,0.08,1.0)]

# frame: (stage, open_amt, spread 0=cluster..1=hover, center_x, glow_strength, scale)
PLAN=[
 ('appear_curled',0.00,0.10,148,0.55,0.55),
 ('appear_curled',0.02,0.16,150,0.70,0.68),
 ('appear_curled',0.05,0.22,152,0.85,0.80),
 ('appear_curled',0.10,0.30,155,1.00,0.90),
 ('unfolding',0.28,0.42,160,0.85,0.94),
 ('unfolding',0.48,0.58,166,0.70,0.98),
 ('unfolding',0.68,0.74,174,0.55,1.00),
 ('unfolding',0.86,0.88,182,0.42,1.00),
 ('fully_open',1.00,0.96,188,0.34,1.00),
 ('fully_open',1.00,1.00,192,0.30,1.00),
 ('fully_open',1.00,1.00,192,0.30,1.00),
 ('fully_open',1.00,1.00,192,0.30,1.00),
 ('ready_to_launch',1.00,1.00,192,0.34,1.00),
 ('ready_to_launch',1.00,1.00,192,0.30,1.00),
 ('ready_to_launch',1.00,1.00,192,0.36,1.00),
 ('ready_to_launch',1.00,1.00,192,0.30,1.00),
]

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

fx=[]; qc_frames={}
for i,(stage,open_amt,spread,cx,gs,scale) in enumerate(PLAN,1):
    L=layer()
    glow(L,cx,192,34+34*spread,gs*0.55)
    for k,(hx,hy,size,ang0,la) in enumerate(HOVER):
        # interpolate cluster (center-left) -> hover layout
        lx=cx+hx*spread; ly=192+hy*spread
        if i>=13:  # ready: hover tremble / bob, do not fly away
            ph=2*np.pi*(i-13)/4
            ly+=3*np.sin(ph+k*1.1); lx+=1.5*np.sin(ph*1.3+k)
            ang=ang0+0.02*np.sin(ph*2+k)
            stretch=1+0.035*np.sin(ph+k*0.7)
            pulse=0.85+0.25*np.sin(ph+k)
        elif i>=9:
            ph=2*np.pi*(i-9)/4
            ly+=2*np.sin(ph+k*1.1); ang=ang0+0.015*np.sin(ph*2+k)
            stretch=1+0.025*np.sin(ph+k*0.7); pulse=0.9+0.15*np.sin(ph+k)
        else:
            ang=ang0*1.6; stretch=1.0; pulse=1.0
        sz=size*scale
        if open_amt>0.55:
            speed_lines(L,lx-sz*0.45,ly,0.55*la*open_amt,n=4,spread=sz*0.13)
            for dx,ga,st in [(-26,0.10,1.28),(-13,0.22,1.14)]:
                sharp_leaf(L,lx+dx,ly,sz*st*stretch,sz*0.25,ang,ga*la*pulse*open_amt)
        morph_leaf(L,lx,ly,sz*stretch,ang,la,open_amt)
    if open_amt>0.3:
        particles(L,cx,192,0.22*open_amt,n=14,spread=40+55*spread)
    fx.append(finish(L))
    qc_frames[str(i)]={'stage':stage,'open_amt':open_amt,'spread':spread,'center':[cx,192],
                       'leaf_count':11,'glow_strength':gs,'scale':scale}

name='atlas-forest-priestess-attack-razor-leaf-appear-ready-6144x384-16f.png'
save_atlas(fx,BASE/'atlas'/name)
d=BASE/'frames-razor-leaf-appear-ready'; d.mkdir(exist_ok=True)
for i,im in enumerate(fx,1): im.save(d/f'frame-{i:02d}.png')
save_gif(fx,BASE/'preview-forest-priestess-attack-razor-leaf-appear-ready-16f-70ms.gif')
contact(fx,BASE/'qc/contact-razor-leaf-appear-ready-dark.jpg',(20,24,32))
contact(fx,BASE/'qc/contact-razor-leaf-appear-ready-white.jpg',(245,245,245))
# alpha bbox per frame
bboxes=[]
for im in fx:
    a=np.array(im)[:,:,3]; ys,xs=np.where(a>8)
    bboxes.append([int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else None)
qc={'action':'attack razor-leaf appear->ready-to-launch (standalone effect, centered, transparent bg, for user to composite with clean body)',
    'ms_per_frame':70,'frames_count':16,'cell':384,'atlas':name,'leaf_count':11,
    'stages':{'1-4':'curled bundle appears/gathers center-left','5-8':'unfolding half to mostly open',
              '9-12':'fully open dense 11-leaf group, tips right, no rotation, speed-stretched afterimages',
              '13-16':'ready-to-launch hover tremble, does not fly away'},
    'frames':qc_frames,'alpha_bboxes':bboxes,
    'notes':'body attack stays clean without effect; composite unquantized preferred, quantized glow may band'}
(BASE/'qc/qc-attack-razor-leaf-appear-ready.json').write_text(json.dumps(qc,ensure_ascii=False,indent=1))
print(name); print(bboxes)

# ---- showcase rebuild: attack clean body + appear-ready effect ----
cards=[
 ('idle 待機（重生版）','雙腳不踏步，腳底 y=374 一條線。',88,[0,6,12,18,24,30,36,42,48,54,60,66,72,78,84,90],
  'forest-priestess-idle/out/atlas/atlas-forest-priestess-idle-regen-6144x384-16f.png'),
 ('move-a 移動（v2 定版）','去停頓加速版，已定版。',55,[8,13,17,22,26,31,35,40,44,49,53,58,62,67,71,76],
  'forest-priestess-move-a/out/atlas/atlas-forest-priestess-move-a-v2-6144x384-16f.png'),
 ('attack 本體（乾淨）','乾淨人物動作圖，沒有飛葉快刀、沒有蓄力光；特效在下一列，自行拼接。人物偏小。',70,[0,8,16,24,32,40,46,52,55,59,63,67,72,80,88,95],
  'forest-priestess-attack/out/atlas/atlas-forest-priestess-attack-body-6144x384-16f.png'),
 ('attack 飛葉快刀特效單獨版（出現→準備發射・遊戲單獨用）','置中透明背景：第1-4格捲葉小團中央偏左出現聚集，第5-8格逐漸展開，第9-12格完全展開成密集11片葉群（葉尖朝右不旋轉、高速變形殘影），第13-16格準備發射懸浮微顫不飛走。與上一列 attack 本體自行拼接。',70,list(range(16)),
  'forest-priestess-attack/out/atlas/'+name),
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
parts.append('</style></head><body><h1>森語龍祭司 全動作展示</h1><p>6/6 本體完成；attack 本體乾淨無特效，飛葉快刀出現→準備發射特效單獨一列置中透明背景，自行拼接；skill／racial 綠光暈後製完成。</p>')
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
