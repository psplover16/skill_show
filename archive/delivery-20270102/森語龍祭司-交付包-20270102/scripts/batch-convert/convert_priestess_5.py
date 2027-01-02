import pathlib, json, base64
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
root=pathlib.Path.home()/"workspace/skill_show_work"
# srcdir, outdir, tag, ms, sel, feet_src (source y aligned to 374), defects
jobs={
 "idle":dict(src="forest-priestess-idle-regen",out="forest-priestess-idle",tag="idle-regen",ms=88,
   sel=list(range(0,96,6)),feet=651,defects=["重生版idle：雙腳不踏步，腳底來源y651全程固定"]),
 "attack":dict(src="forest-priestess-attack",out="forest-priestess-attack",tag="attack",ms=70,
   sel=[0,8,16,24,32,40,46,52,55,59,63,67,72,80,88,95],feet=683,
   defects=["杖尖碰右緣格56,57,58,60,64,65,66未納入選格；釋放段用碰邊前後最接近清晰格55,59,63,67",
            "釋放姿勢內容寬約710px，scale受寬限制，人物比idle小"]),
 "skill":dict(src="forest-priestess-skill",out="forest-priestess-skill",tag="skill",ms=105,
   sel=[0,8,16,24,32,40,46,52,58,64,70,76,82,88,92,95],feet=617,
   defects=["本體版：綠光暈/葉片特效後製未加"]),
 "racial":dict(src="forest-priestess-racial",out="forest-priestess-racial",tag="racial",ms=105,
   sel=[0,6,12,18,26,34,42,48,54,60,66,72,78,84,90,95],feet=617,
   defects=["人物放下面一點：固定offset，腳底來源y617對齊374，每格腳底Y相同",
            "來源人物偏小、舉杖上邊距僅4px；scale受總高限制，站立高度比idle小",
            "本體版：綠光暈後製未加，琥珀珠未自發光"]),
 "death":dict(src="forest-priestess-death",out="forest-priestess-death",tag="death",ms=140,
   sel=[0,4,8,12,16,20,24,28,32,36,40,43,72,74,75,76],feet=713,
   defects=["被裁切格未納入：左碰邊44-71,77-95、右碰邊50-69全數避開，選格零碰邊",
            "倒下過程格全被裁切，選格由src43直接跳src72已躺下，倒下中段缺失",
            "躺下內容寬約710px，scale受寬限制人物偏小；以躺下底y713對齊374，站立腳底約360"]),
}
def key_rgba(rgb):
    a=rgb.astype(np.int16); r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    excess=(np.minimum(r,b)-g).astype(np.int32)
    alpha=np.clip((90-excess)*255//65,0,255)
    alpha=np.where(np.minimum(r,b)<90,np.maximum(alpha,200),alpha).astype(np.uint8)
    out=rgb.astype(np.float32).copy(); af=alpha.astype(np.float32)/255; gg=out[...,1]
    for c in (0,2):
        ex=out[...,c]-gg
        out[...,c]=np.where(ex>0,gg+ex*(0.25+0.75*af),out[...,c])
    out=np.clip(out,0,255).astype(np.uint8)
    mask=alpha>24; lab,n=ndimage.label(mask)
    if n:
        sizes=ndimage.sum(mask,lab,range(1,n+1)); keep=np.zeros(n+1,bool); keep[1:]=sizes>=40
        alpha=np.where(keep[lab],alpha,0).astype(np.uint8)
    rgba=np.dstack([out,alpha]); rgba[alpha==0,0:3]=0
    return rgba

results={}
for action,job in jobs.items():
    sd=root/job["src"]; frames=sorted((sd/"frames-source96").glob("*.png"))
    stats=json.loads((sd/"analyze96.json").read_text()); sel=job["sel"]
    assert all(not (stats[i]['x0']==0 or stats[i]['y0']==0 or stats[i]['x1']==719 or stats[i]['y1']==719) for i in sel), action
    sels=[stats[i] for i in sel]
    minx=min(s['x0'] for s in sels); maxx=max(s['x1'] for s in sels); miny=min(s['y0'] for s in sels)
    feetY=job["feet"]
    scale=min(334/(maxx-minx+1), 349/(feetY-miny))
    offx=(384-(maxx-minx+1)*scale)/2-minx*scale
    offy=374-feetY*scale
    cells=[]; qc=[]
    for idx,si in enumerate(sel):
        rgb=np.array(Image.open(frames[si]).convert("RGB"))
        rgba=Image.fromarray(key_rgba(rgb),"RGBA")
        nw=nh=round(720*scale)
        small=rgba.resize((nw,nh),Image.LANCZOS)
        r,g,b,al=small.split()
        rgb2=Image.merge("RGB",(r,g,b)).filter(ImageFilter.UnsharpMask(radius=2,percent=150,threshold=1))
        sharp=rgb2.convert("RGBA"); sharp.putalpha(al)
        arr=np.array(sharp); arr[arr[:,:,3]==0,0:3]=0; sharp=Image.fromarray(arr,"RGBA")
        cell=Image.new("RGBA",(384,384),(0,0,0,0))
        cell.paste(sharp,(round(offx),round(offy)),sharp)
        cells.append(cell)
        aa=np.array(cell)[:,:,3]; ys,xs=np.where(aa>24)
        qc.append(dict(frame=idx+1,src=si,srcMargins=[stats[si]['x0'],stats[si]['y0'],719-stats[si]['x1'],719-stats[si]['y1']],
            srcTouch=False,atlasMargins=[int(xs.min()),int(ys.min()),int(383-xs.max()),int(383-ys.max())],
            contentW=int(xs.max()-xs.min()+1),contentH=int(ys.max()-ys.min()+1),bboxBottom=int(ys.max())))
    out=root/job["out"]/"out"
    fdir=out/("frames-regen" if action=="idle" else "frames")
    for d in (fdir,out/"atlas",out/"qc"): d.mkdir(parents=True,exist_ok=True)
    atlas=Image.new("RGBA",(6144,384),(0,0,0,0))
    for i,c in enumerate(cells):
        atlas.paste(c,(i*384,0),c); c.save(fdir/f"frame-{i+1:02d}-src{sel[i]}.png")
    aname=f"atlas-forest-priestess-{job['tag']}-6144x384-16f.png"
    atlas.save(out/"atlas"/aname)
    atlas.quantize(colors=256,method=Image.FASTOCTREE).save(out/"atlas"/aname.replace(".png","-quantized.png"))
    gif=[Image.alpha_composite(Image.new("RGBA",(384,384),(24,28,36,255)),c).convert("RGB") for c in cells]
    gif[0].save(out/f"preview-forest-priestess-{job['tag']}-16f-{job['ms']}ms.gif",save_all=True,append_images=gif[1:],duration=job['ms'],loop=0)
    for bg,tag in [((24,28,36),"dark"),((255,0,255),"magenta"),((255,255,255),"white")]:
        sheet=Image.new("RGB",(1536,1536),bg)
        for i,c in enumerate(cells):
            sheet.paste(Image.alpha_composite(Image.new("RGBA",(384,384),bg+(255,)),c).convert("RGB"),((i%4)*384,(i//4)*384))
        sheet.resize((1024,1024)).save(out/"qc"/f"contact-{job['tag']}-16f-{tag}.jpg",quality=88)
    minm=[min(q['atlasMargins'][k] for q in qc) for k in range(4)]
    qcdoc=dict(action=action,msPerFrame=job["ms"],selected=sel,scale=round(scale,4),offset=[round(offx,1),round(offy,1)],
        feetBaselineY=374,sourceFeetY=feetY,atlasMinMargins=minm,frames=qc,knownDefects=job["defects"])
    (out/"qc"/f"qc-forest-priestess-{job['tag']}-16f.json").write_text(json.dumps(qcdoc,ensure_ascii=False,indent=1))
    results[action]=dict(sel=sel,scale=round(scale,4),minm=minm,atlas=str(out/"atlas"/aname),
        bottoms=[q['bboxBottom'] for q in qc],contentH=[q['contentH'] for q in qc])
    print(action,"sel",sel,"scale",round(scale,4),"off",round(offx,1),round(offy,1),"minMargins",minm,"bottoms",results[action]["bottoms"])

# showcase: six actions
cards=[
 ("idle 待機（重生版）",results["idle"]["atlas"],88,results["idle"]["sel"],"雙腳不踏步，腳底 y=374 一條線。"),
 ("move-a 移動（v2 定版）",str(root/"forest-priestess-move-a/out/atlas/atlas-forest-priestess-move-a-v2-6144x384-16f.png"),55,
   json.loads((root/"forest-priestess-move-a/out/qc/qc-forest-priestess-move-a-v2-16f.json").read_text())["selected"],"去停頓加速版，已定版。"),
 ("attack 攻擊（本體）",results["attack"]["atlas"],70,results["attack"]["sel"],"杖尖碰右緣格未納入；葉片投射物後製未加。"),
 ("skill 森語祝福（本體）",results["skill"]["atlas"],105,results["skill"]["sel"],"綠光暈後製未加。"),
 ("racial 詠唱（本體）",results["racial"]["atlas"],105,results["racial"]["sel"],"人物放下面一點，腳底 y=374 每格相同；人物偏小；綠光暈後製未加。"),
 ("death 死亡",results["death"]["atlas"],140,results["death"]["sel"],"被裁切格未納入，倒下中段缺失（src43 跳 src72）；人物偏小。"),
]
cardhtml=""; stylehtml=""
for ci,(title,path,ms,sel,note) in enumerate(cards):
    b64=base64.b64encode(pathlib.Path(path).read_bytes()).decode()
    thumbs="".join(f'<button class="thumb" style="background-position:{-i*96}px 0" onclick="jump({ci},{i})" title="第{i+1}格 src{sel[i]}"></button>' for i in range(16))
    stylehtml+=f".c{ci} .spr,.c{ci} .thumb{{background-image:url(data:image/png;base64,{b64})}}"
    cardhtml+=f"""<section class="card c{ci}"><h2>{title}</h2><p>{note} 16格 {ms}ms/格</p>
<div class="stage" id="stage{ci}"><div class="spr" id="spr{ci}"></div></div>
<p id="info{ci}"></p>
<button onclick="step({ci},-1)">前一格</button><button onclick="step({ci},1)">後一格</button>
<button id="play{ci}" onclick="toggle({ci})">暫停</button><button onclick="replay({ci})">重播</button>
<button onclick="document.getElementById('spr{ci}').classList.toggle('flip')">左右看</button>
<button onclick="cycleBg({ci})">背景切換</button>
<div class="strip">{thumbs}</div></section>"""
meta=json.dumps([dict(ms=c[2],sel=c[3]) for c in cards])
html=f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><title>森語龍祭司 全動作展示</title>
<style>body{{background:#14181f;color:#e8ecf2;font-family:system-ui,sans-serif;padding:20px}}
.card{{margin-bottom:36px}}button{{margin:2px;padding:6px 12px;cursor:pointer}}
.stage{{width:384px;height:384px;background:#181c24}}
.spr{{width:384px;height:384px;background-size:6144px 384px;background-repeat:no-repeat}}
.flip{{transform:scaleX(-1)}}
.strip{{display:flex;flex-wrap:wrap;margin-top:8px}}
.thumb{{width:96px;height:96px;padding:0;background-size:1536px 96px;background-repeat:no-repeat;background-color:#181c24;border:1px solid #333}}
{stylehtml}</style></head><body><h1>森語龍祭司 全動作展示</h1>
<p>進度 6/6 本體（move-a v2 定版）；attack 葉片投射物、skill/racial 綠光暈後製未加。</p>
{cardhtml}
<script>
const meta={meta};const st=meta.map(()=>({{f:0,playing:true,timer:null,bgi:0}}));
const bgs=['#181c24','#ffffff','#ff00ff','repeating-conic-gradient(#888 0% 25%,#ccc 0% 50%) 0 0/24px 24px'];
function show(c){{const s=st[c];document.getElementById('spr'+c).style.backgroundPosition=(-s.f*384)+'px 0';
document.getElementById('info'+c).textContent='第 '+(s.f+1)+' / 16 格，來源格 src'+meta[c].sel[s.f]+'，'+meta[c].ms+'ms/格';}}
function play(c){{const s=st[c];clearInterval(s.timer);s.timer=setInterval(()=>{{s.f=(s.f+1)%16;show(c);}},meta[c].ms);
s.playing=true;document.getElementById('play'+c).textContent='暫停';}}
function pause(c){{const s=st[c];clearInterval(s.timer);s.playing=false;document.getElementById('play'+c).textContent='播放';}}
function toggle(c){{st[c].playing?pause(c):play(c);}}
function step(c,d){{pause(c);st[c].f=(st[c].f+d+16)%16;show(c);}}
function jump(c,i){{pause(c);st[c].f=i;show(c);}}
function replay(c){{st[c].f=0;show(c);if(!st[c].playing)play(c);}}
function cycleBg(c){{const s=st[c];s.bgi=(s.bgi+1)%bgs.length;document.getElementById('stage'+c).style.background=bgs[s.bgi];}}
meta.forEach((_,c)=>{{show(c);play(c);}});
</script></body></html>"""
(root/"森語龍祭司-全動作展示.html").write_text(html,encoding="utf-8")
print("showcase done",len(html))
