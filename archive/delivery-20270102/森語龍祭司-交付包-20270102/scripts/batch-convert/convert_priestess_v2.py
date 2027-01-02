import pathlib, json
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
root=pathlib.Path.home()/"workspace/skill_show_work"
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

def make_cells(name, rgbs, scale, off):
    cells=[]
    for rgb in rgbs:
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
    return cells

def save(name,action,cells,sel,ms,scale,off,method,defects):
    d=root/name; out=d/"out"
    (out/"frames-v2").mkdir(parents=True,exist_ok=True)
    atlas=Image.new("RGBA",(6144,384),(0,0,0,0)); qc=[]
    for i,c in enumerate(cells):
        atlas.paste(c,(i*384,0),c); c.save(out/"frames-v2"/f"frame-{i+1:02d}-src{sel[i]}.png")
        aa=np.array(c)[:,:,3]; ys,xs=np.where(aa>24)
        # feet: bottom of alpha in x 150-300 lower half
        sub=aa[300:,150:300]; fys=np.where(sub>128)[0]
        qc.append(dict(frame=i+1,src=sel[i],atlasMargins=[int(xs.min()),int(ys.min()),int(383-xs.max()),int(383-ys.max())],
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
    minm=[min(q['atlasMargins'][k] for q in qc) for k in range(4)]
    doc=dict(action=name,version="v2 程式修正版（未重生影片）",msPerFrame=ms,selected=sel,scale=scale,offset=off,
        feetBaselineY=374,atlasMinMargins=minm,method=method,frames=qc,knownDefects=defects)
    (out/"qc"/f"qc-{name}-v2-16f.json").write_text(json.dumps(doc,ensure_ascii=False,indent=1))
    print(name,"ms",ms,"sel",sel,"minMargins",minm,"feet",[q['feetBottom'] for q in qc],"bboxBottom",[q['bboxBottom'] for q in qc])
    return doc

# --- idle composite ---
name="forest-priestess-idle"; d=root/name
qc1=json.loads((d/"out/qc/qc-forest-priestess-idle-16f.json").read_text())
frames=sorted((d/"frames-source96").glob("*.png"))
sel=list(range(0,96,6))
base=np.array(Image.open(frames[0]).convert("RGB")).astype(np.float32)
base[430:,535:600]=[255,0,255]  # erase fixed staff lower part; staff comes from each frame
rgbs=[]
Y0,Y1=430,475  # feather zone at robe waist
for si in sel:
    im=np.array(Image.open(frames[si]).convert("RGB")).astype(np.float32)
    out=im.copy()
    out[Y1:]=base[Y1:]
    w=((np.arange(Y0,Y1)-Y0)/(Y1-Y0)).reshape(-1,1,1)
    out[Y0:Y1]=im[Y0:Y1]*(1-w)+base[Y0:Y1]*w
    # staff region (right side) always from original frame so staff stays connected
    wx=(np.arange(720)>=535).astype(np.float32).reshape(1,-1,1)
    out=out*(1-wx)+im*wx
    rgbs.append(np.clip(out,0,255).astype(np.uint8))
cells=make_cells(name,rgbs,qc1["scale"],qc1["offset"])
save(name,"idle",cells,sel,88,qc1["scale"],qc1["offset"],
 "合成：96格腿部差異分析顯示中段(約8-87格)腿持續移動、僅頭尾靜止，無足夠靜止段；故下半身(y>=475，含腿腳尾巴根部)固定用src0最佳站姿，上半身用各選格呼吸，y430-475袍腰羽化融合",
 ["下半身完全靜止（含尾巴與袍擺下段），只有上半身呼吸/髮辮動","接縫在袍腰羽化區，逐格檢查見contact-v2"])

# --- move-a de-pause + speed ---
name="forest-priestess-move-a"; d=root/name
qc1=json.loads((d/"out/qc/qc-forest-priestess-move-a-16f.json").read_text())
frames=sorted((d/"frames-source96").glob("*.png"))
sel=[8,13,17,22,26,31,35,40,44,49,53,58,62,67,71,76]
rgbs=[np.array(Image.open(frames[si]).convert("RGB")) for si in sel]
cells=make_cells(name,rgbs,qc1["scale"],qc1["offset"])
save(name,"move-a",cells,sel,55,qc1["scale"],qc1["offset"],
 "去停頓+加速：96格步態分析停頓在頭段(0-7)與尾段(77-95)；選格只取8-76連續移動相位不等距取16格，播放70ms改55ms/格",
 ["來源是走路步態，程式只能去停頓+加速，無法變成真正跑步騰空步態；要真跑需重生MP4","循環接點src76->src8相位接近但非完全一致"])
