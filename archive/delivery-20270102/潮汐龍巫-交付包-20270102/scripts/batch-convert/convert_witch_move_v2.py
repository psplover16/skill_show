import pathlib, json
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
root=pathlib.Path.home()/"workspace/skill_show_work"
name="tide-witch-move-a"; d=root/name; out=d/"out"
sel=[42,45,47,50,52,55,57,60,62,65,68,70,73,75,78,80]
ms=70
qc1=json.loads((out/"qc/qc-tide-witch-move-a-16f.json").read_text())
scale,off=qc1["scale"],qc1["offset"]
frames=sorted((d/"frames-source96").glob("*.png"))
stats=json.loads((d/"analyze96.json").read_text())

def key_rgba(rgb):
    a=rgb.astype(np.int16); r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    excess=(np.minimum(r,b)-g).astype(np.int32)
    alpha=np.clip((90-excess)*255//65,0,255)
    alpha=np.where(np.minimum(r,b)<90,np.maximum(alpha,200),alpha).astype(np.uint8)
    outc=rgb.astype(np.float32).copy(); af=alpha.astype(np.float32)/255; gg=outc[...,1]
    for c in (0,2):
        ex=outc[...,c]-gg
        outc[...,c]=np.where(ex>0,gg+ex*(0.25+0.75*af),outc[...,c])
    outc=np.clip(outc,0,255).astype(np.uint8)
    mask=alpha>24; lab,n=ndimage.label(mask)
    if n:
        sizes=ndimage.sum(mask,lab,range(1,n+1)); keep=np.zeros(n+1,bool); keep[1:]=sizes>=40
        alpha=np.where(keep[lab],alpha,0).astype(np.uint8)
    rgba=np.dstack([outc,alpha]); rgba[alpha==0,0:3]=0
    return rgba

cells=[]
for si in sel:
    rgb=np.array(Image.open(frames[si]).convert("RGB"))
    rgba=Image.fromarray(key_rgba(rgb),"RGBA")
    nw=round(720*scale)
    small=rgba.resize((nw,nw),Image.LANCZOS)
    r,g,b,al=small.split()
    rgb2=Image.merge("RGB",(r,g,b)).filter(ImageFilter.UnsharpMask(radius=2,percent=150,threshold=1))
    sharp=rgb2.convert("RGBA"); sharp.putalpha(al)
    arr=np.array(sharp); arr[arr[:,:,3]==0,0:3]=0; sharp=Image.fromarray(arr,"RGBA")
    cell=Image.new("RGBA",(384,384),(0,0,0,0))
    cell.paste(sharp,(round(off[0]),round(off[1])),sharp)
    cells.append(cell)

(out/"frames-v2").mkdir(parents=True,exist_ok=True)
atlas=Image.new("RGBA",(6144,384),(0,0,0,0)); qc=[]
for i,c in enumerate(cells):
    atlas.paste(c,(i*384,0),c); c.save(out/"frames-v2"/f"frame-{i+1:02d}-src{sel[i]}.png")
    aa=np.array(c)[:,:,3]; ys,xs=np.where(aa>24)
    sub=aa[300:,150:300]; fys=np.where(sub>128)[0]
    qc.append(dict(frame=i+1,src=sel[i],
        srcMargins=[stats[sel[i]]['x0'],stats[sel[i]]['y0'],719-stats[sel[i]]['x1'],719-stats[sel[i]]['y1']],
        atlasMargins=[int(xs.min()),int(ys.min()),int(383-xs.max()),int(383-ys.max())],
        contentW=int(xs.max()-xs.min()+1),contentH=int(ys.max()-ys.min()+1),bboxBottom=int(ys.max()),
        feetBottom=int(fys.max()+300) if len(fys) else None))
atlas.save(out/"atlas"/f"atlas-{name}-v2-6144x384-16f.png")
atlas.quantize(colors=256,method=Image.FASTOCTREE).save(out/"atlas"/f"atlas-{name}-v2-6144x384-16f-quantized.png")
gif=[Image.alpha_composite(Image.new("RGBA",(384,384),(24,28,36,255)),c).convert("RGB") for c in cells]
gif[0].save(out/f"preview-{name}-v2-16f-{ms}ms.gif",save_all=True,append_images=gif[1:],duration=ms,loop=0)
for bg,tag in [((24,28,36),"dark"),((255,0,255),"magenta"),((255,255,255),"white")]:
    sheet=Image.new("RGB",(1536,1536),bg)
    for i,c in enumerate(cells):
        sheet.paste(Image.alpha_composite(Image.new("RGBA",(384,384),bg+(255,)),c).convert("RGB"),((i%4)*384,(i//4)*384))
    sheet.resize((1024,1024)).save(out/"qc"/f"contact-v2-16f-{tag}.jpg",quality=88)

# phase / loop measurement on source leg region
masks=[]
for f in frames:
    a=np.array(Image.open(f).convert("RGB")).astype(int)
    masks.append(np.minimum(a[:,:,0],a[:,:,2])-a[:,:,1]<60)
leg=np.array(masks)[:,500:655,250:580]
def xor(i,j): return int((leg[i]^leg[j]).sum())
steps=[xor(sel[i],sel[(i+1)%16]) for i in range(16)]
v1sel=list(range(0,96,6)); v1steps=[xor(v1sel[i],v1sel[(i+1)%16]) for i in range(16)]
minm=[min(q['atlasMargins'][k] for q in qc) for k in range(4)]
doc=dict(action=name,version="v2 循環修正版（未重生影片，walk版保留）",msPerFrame=ms,selected=sel,scale=scale,offset=off,
  feetBaselineY=374,atlasMinMargins=minm,
  method="96格步態相位分析：頭段0-4近靜止、尾段93-95靜止且92->93跳格；腿部區域(y500-655,x250-580)遮罩自相關週期約41-42格。取完整步態週期 start=42、週期長41格，16格等相位間距(41/16=2.5625格)選格，避開頭尾停頓段，使16->1與其他格同一步幅。",
  phaseAnalysis=dict(cycleStart=42,cycleLength=41,phaseStep=41/16,
    legMaskXorSteps=steps,avgStep=round(float(np.mean(steps)),1),wrapStep16to1=steps[-1],
    wrapVsAvgPct=round(float((steps[-1]/np.mean(steps)-1)*100),1),
    stepCV=round(float(np.std(steps)/np.mean(steps)),3),
    samePhaseXor42vs83=xor(42,83),
    v1=dict(selected=v1sel,legMaskXorSteps=v1steps,avgStep=round(float(np.mean(v1steps)),1),
            wrapStep16to1=v1steps[-1],stepCV=round(float(np.std(v1steps)/np.mean(v1steps)),3))),
  frames=qc,
  knownDefects=["來源為walk步態（使用者定案保留，RUN後續另出）","長袍遮腿，步態主要靠露出的腿與袍擺判讀",
                "循環接點以腿部遮罩量測與平均步幅差異見phaseAnalysis；髮絲/袍擺相位不保證與腿完全同週期"])
(out/"qc"/f"qc-{name}-v2-16f.json").write_text(json.dumps(doc,ensure_ascii=False,indent=1))
print("sel",sel,"minMargins",minm,"feet",[q['feetBottom'] for q in qc],"bboxBottom",[q['bboxBottom'] for q in qc])
print("steps",steps,"avg",np.mean(steps),"wrap",steps[-1],"cv",np.std(steps)/np.mean(steps))
print("v1 steps",v1steps,"avg",np.mean(v1steps),"wrap",v1steps[-1])
