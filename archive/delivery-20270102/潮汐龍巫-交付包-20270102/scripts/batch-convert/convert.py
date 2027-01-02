import pathlib, json, base64
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
root=pathlib.Path.home()/"workspace/skill_show_work"
jobs={
 "tide-witch-move-a":dict(ms=70,sel=list(range(0,96,6)),title="潮汐龍巫 move-a",note=""),
 "tide-witch-attack":dict(dy=2,ms=70,sel=[0,8,16,22,28,34,40,48,54,60,66,72,78,84,90,95],title="潮汐龍巫 attack（本體版，投射物後製未加）",note="本體版：水投射物後製未加。整體下移保上緣。"),
 "tide-witch-skill":dict(dy=1,ms=105,sel=[0,8,16,24,32,40,46,52,58,64,70,76,82,88,92,95],title="潮汐龍巫 skill（本體版，水柱後製未加）",note="本體版：水柱/投射物後製未加。"),
 "tide-witch-death":dict(dy=-17,ms=140,sel=[0,8,16,24,32,38,44,50,56,62,68,74,79,89,93,95],title="潮汐龍巫 death",note="來源左右碰邊，見QC。"),
 "forest-priestess-idle":dict(dy=1,ms=88,sel=list(range(0,96,6)),title="森語龍祭司 idle",note=""),
 "forest-priestess-move-a":dict(ms=70,sel=list(range(0,96,6)),title="森語龍祭司 move-a",note=""),
}
def key_rgba(rgb):
    a=rgb.astype(np.int16); r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    excess=(np.minimum(r,b)-g).astype(np.int32)
    alpha=np.clip((90-excess)*255//65,0,255)
    alpha=np.where(np.minimum(r,b)<90,np.maximum(alpha,200),alpha).astype(np.uint8)
    # despill
    out=rgb.astype(np.float32).copy(); af=alpha.astype(np.float32)/255; gg=out[...,1]
    for c in (0,2):
        ex=out[...,c]-gg
        out[...,c]=np.where(ex>0,gg+ex*(0.25+0.75*af),out[...,c])
    out=np.clip(out,0,255).astype(np.uint8)
    # clean islands
    mask=alpha>24; lab,n=ndimage.label(mask)
    if n:
        sizes=ndimage.sum(mask,lab,range(1,n+1)); keep=np.zeros(n+1,bool); keep[1:]=sizes>=40
        alpha=np.where(keep[lab],alpha,0).astype(np.uint8)
    rgba=np.dstack([out,alpha]); rgba[alpha==0,0:3]=0
    return rgba
for name,job in jobs.items():
    d=root/name; frames=sorted((d/"frames-source96").glob("*.png"))
    stats=json.loads((d/"analyze96.json").read_text()); sel=job["sel"]
    sels=[stats[i] for i in sel]
    minx=min(s['x0'] for s in sels); maxx=max(s['x1'] for s in sels); miny=min(s['y0'] for s in sels)
    feetY=float(np.median([stats[i]['y1'] for i in sel[:3]]))
    typTop=float(np.median([stats[i]['y0'] for i in sel[:3]]))
    scale=min(340/(feetY-typTop), 334/(maxx-minx+1), 349/(feetY-miny))
    # attack: extra shrink margin safety for top (user: shift down / avoid top crop)
    offx=(384-(maxx-minx+1)*scale)/2-minx*scale
    offy=374-feetY*scale+job.get("dy",0)
    cells=[]; qc=[]
    for idx,si in enumerate(sel):
        rgb=np.array(Image.open(frames[si]).convert("RGB"))
        rgba=Image.fromarray(key_rgba(rgb),"RGBA")
        nw,nh=round(720*scale),round(720*scale)
        small=rgba.resize((nw,nh),Image.LANCZOS)
        r,g,b,al=small.split()
        rgb2=Image.merge("RGB",(r,g,b)).filter(ImageFilter.UnsharpMask(radius=2,percent=150,threshold=1))
        sharp=rgb2.convert("RGBA"); sharp.putalpha(al)
        arr=np.array(sharp); arr[arr[:,:,3]==0,0:3]=0; sharp=Image.fromarray(arr,"RGBA")
        cell=Image.new("RGBA",(384,384),(0,0,0,0))
        cell.paste(sharp,(round(offx),round(offy)),sharp)
        cells.append(cell)
        aa=np.array(cell)[:,:,3]; ys,xs=np.where(aa>24)
        # feet bottom: alpha in lower region near feet x-range approx: use max y of alpha>128 in bottom half excluding robe? report bbox bottom
        qc.append(dict(frame=idx+1,src=si,srcMargins=[stats[si]['x0'],stats[si]['y0'],719-stats[si]['x1'],719-stats[si]['y1']],
            srcTouch=bool(stats[si]['x0']==0 or stats[si]['y0']==0 or stats[si]['x1']==719 or stats[si]['y1']==719),
            atlasMargins=[int(xs.min()),int(ys.min()),int(383-xs.max()),int(383-ys.max())],
            contentW=int(xs.max()-xs.min()+1),contentH=int(ys.max()-ys.min()+1),bboxBottom=int(ys.max())))
    out=d/"out"; (out/"frames").mkdir(parents=True,exist_ok=True); (out/"atlas").mkdir(exist_ok=True); (out/"qc").mkdir(exist_ok=True)
    atlas=Image.new("RGBA",(6144,384),(0,0,0,0))
    for i,c in enumerate(cells):
        atlas.paste(c,(i*384,0),c); c.save(out/"frames"/f"frame-{i+1:02d}-src{sel[i]}.png")
    atlas.save(out/"atlas"/f"atlas-{name}-6144x384-16f.png")
    atlas.quantize(colors=256,method=Image.FASTOCTREE).save(out/"atlas"/f"atlas-{name}-6144x384-16f-quantized.png")
    # gif on dark bg
    gif=[Image.alpha_composite(Image.new("RGBA",(384,384),(24,28,36,255)),c).convert("RGB") for c in cells]
    gif[0].save(out/f"preview-{name}-16f-{job['ms']}ms.gif",save_all=True,append_images=gif[1:],duration=job['ms'],loop=0)
    # contact sheet dark + magenta
    for bg,tag in [((24,28,36),"dark"),((255,0,255),"magenta")]:
        sheet=Image.new("RGB",(384*4,384*4),bg)
        for i,c in enumerate(cells):
            sheet.paste(Image.alpha_composite(Image.new("RGBA",(384,384),bg+(255,)),c).convert("RGB"),((i%4)*384,(i//4)*384))
        sheet.resize((1024,1024)).save(out/"qc"/f"contact-16f-{tag}.jpg",quality=88)
    minm=[min(q['atlasMargins'][k] for q in qc) for k in range(4)]
    defects=[]
    if name=="tide-witch-death": defects.append(f"來源碰邊格(全96): {[s['i'] for s in stats if s['x0']==0 or s['x1']==719]}；選格中碰邊: {[q['src'] for q in qc if q['srcTouch']]}；躺下後內容寬接近/達格寬，左右邊距不足25，內容可能被來源裁切")
    if name=="tide-witch-attack": defects.append("來源上緣最小2px；轉換整體下移並縮scale保上緣>=25，腳底374")
    if job["note"]: defects.append(job["note"])
    qcdoc=dict(action=name,msPerFrame=job["ms"],selected=sel,scale=round(scale,4),offset=[round(offx,1),round(offy,1)],
        feetBaselineY=374,sourceFeetY=feetY,atlasMinMargins=minm,frames=qc,knownDefects=defects)
    (out/"qc"/f"qc-{name}-16f.json").write_text(json.dumps(qcdoc,ensure_ascii=False,indent=1))
    # showcase
    b64=base64.b64encode((out/"atlas"/f"atlas-{name}-6144x384-16f.png").read_bytes()).decode()
    html=f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><title>{job['title']} 展示</title>
<style>body{{background:#14181f;color:#e8ecf2;font-family:system-ui,sans-serif;padding:20px}}button{{margin:2px;padding:6px 12px}}
#stage{{width:384px;height:384px;background:#181c24;position:relative}}#spr{{width:384px;height:384px;background-image:url(data:image/png;base64,{b64});background-size:6144px 384px;background-repeat:no-repeat;image-rendering:auto}}
.flip{{transform:scaleX(-1)}}</style></head><body><h1>{job['title']}</h1><p>{job['note']} 16格 {job['ms']}ms/格</p>
<div id="stage"><div id="spr"></div></div>
<p id="info"></p>
<button onclick="step(-1)">前一格</button><button onclick="step(1)">後一格</button>
<button id="playBtn" onclick="toggle()">暫停</button><button onclick="replay()">重播</button>
<button onclick="document.getElementById('spr').classList.toggle('flip')">左右看</button>
<button onclick="cycleBg()">背景切換</button>
<script>
const sel={sel},ms={job['ms']};let f=0,playing=true,timer=null,bgi=0;
const bgs=['#181c24','#ffffff','#ff00ff','repeating-conic-gradient(#888 0% 25%,#ccc 0% 50%) 0 0/24px 24px'];
function show(){{document.getElementById('spr').style.backgroundPosition=(-f*384)+'px 0';
document.getElementById('info').textContent='第 '+(f+1)+' / 16 格，來源格 src'+sel[f]+'，'+ms+'ms/格';}}
function tick(){{f=(f+1)%16;show();}}
function play(){{timer=setInterval(tick,ms);playing=true;document.getElementById('playBtn').textContent='暫停';}}
function pause(){{clearInterval(timer);playing=false;document.getElementById('playBtn').textContent='播放';}}
function toggle(){{playing?pause():play();}}
function step(d){{pause();f=(f+d+16)%16;show();}}
function replay(){{f=0;show();if(!playing)play();}}
function cycleBg(){{bgi=(bgi+1)%bgs.length;document.getElementById('stage').style.background=bgs[bgi];}}
show();play();
</script></body></html>"""
    (out/f"{job['title'].split('（')[0]}-展示.html").write_text(html,encoding="utf-8")
    print(name,"sel",sel,"scale",round(scale,4),"off",round(offx,1),round(offy,1),"minMargins",minm,
          "contentH",min(q['contentH'] for q in qc),max(q['contentH'] for q in qc),"bboxBottom",[q['bboxBottom'] for q in qc])
