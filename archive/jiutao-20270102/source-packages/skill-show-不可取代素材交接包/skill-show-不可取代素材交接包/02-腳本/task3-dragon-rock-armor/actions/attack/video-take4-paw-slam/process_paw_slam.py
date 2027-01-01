#!/usr/bin/env python3
"""岩甲地龍 attack take4 前爪拍擊後製。
選格 [0,8,16,24,32,38,44,49,54,60,67,74,80,86,91,95]，接觸格8=src49（爪掌首次拍平）。
scale 0.58（主體較小，接近 idle 內容寬326且邊距>=25）；x 依各格 bbox 中心70%補償漂移
（錨點345），y 平滑偏移避免底邊對齊跳動；洋紅key+despill、UnsharpMask r2/p150/t1 只套RGB。
生成檔案解析須經 run-sandboxed 執行本腳本。
"""
import csv, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
RAW = ROOT/'frames-source96'; FRAMES = ROOT/'frames'; ATLAS = ROOT/'atlas'; QC = ROOT/'qc'
for d in [FRAMES, ATLAS, QC]: d.mkdir(parents=True, exist_ok=True)
SELECTED = [0,8,16,24,32,38,44,49,54,60,67,74,80,86,91,95]
SCALE = 0.58; MS = 70; BASELINE = 374
Y_OFFSETS = [84,84,84,85,87,88,87,83,82,82,82,83,86,84,84,84]  # 平滑化底邊對齊
DEFECTS = {
 1:'待機四足踩穩，無明顯瑕疵',2:'待機，無明顯瑕疵',3:'待機壓低重心，無明顯瑕疵',
 4:'重心轉移、前爪將抬，無明顯瑕疵',
 5:'前爪抬起中，爪掌略朝鏡頭、前臂透視縮短',
 6:'爪舉至胸口高度，爪掌略朝鏡頭',
 7:'舉爪最高點約下巴高度（不過肩），爪掌朝鏡頭較明顯',
 8:'接觸格：爪掌拍平地面、身體下沉；與第7格間下拍過程（src46-48動態模糊）未選入，動作偏快切',
 9:'壓地回彈，身體偏右已對齊補償',10:'壓地，尾錘內收使內容寬變小',
 11:'壓地收勢，內容寬偏小',12:'收爪中，頭位略低',
 13:'收爪中主體略縮小/上漂，腳底略高於基準',
 14:'收爪回idle，姿勢漸復',15:'近idle，無明顯瑕疵',16:'idle收尾，無明顯瑕疵'}

def key_alpha(rgb):
    a = rgb.astype(np.int16); r,g,b = a[:,:,0],a[:,:,1],a[:,:,2]
    excess = (np.minimum(r,b)-g).astype(np.int32)
    alpha = np.clip((90-excess)*255//65,0,255).astype(np.uint8)
    out = rgb.astype(np.float32)
    spill = np.clip(excess-15,0,None).astype(np.float32)
    mask = alpha < 255
    out[:,:,0] = np.where(mask, np.maximum(0,out[:,:,0]-spill*0.75), out[:,:,0])
    out[:,:,2] = np.where(mask, np.maximum(0,out[:,:,2]-spill*0.75), out[:,:,2])
    rgba = np.dstack([out.astype(np.uint8),alpha]); rgba[alpha==0,0:3]=0
    return rgba

def bbox(alpha, thresh=10):
    ys,xs = np.where(alpha>thresh)
    if len(xs)==0: return None
    return [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]

paths = sorted(RAW.glob('frame_*.png')); n=len(paths)
all_rows=[]; W=H=None
for i,p in enumerate(paths):
    im=Image.open(p).convert('RGB'); W,H=im.size
    bb=bbox(key_alpha(np.array(im))[:,:,3])
    margins=[bb[0],bb[1],W-1-bb[2],H-1-bb[3]]
    all_rows.append(dict(frame=i,bbox=bb,margins=margins,touch=bool(min(margins)<=0)))
mins=[min(r['margins'][k] for r in all_rows) for k in range(4)]
touch=[r['frame'] for r in all_rows if r['touch']]
print('source',n,W,H,'min_margins_LTRB',mins,'touch',touch)
print('selected',SELECTED)

scaled=round(W*SCALE)
cells=[]; qc=[]; prev=None
for idx,src in enumerate(SELECTED,1):
    bb=all_rows[src]['bbox']; center=(bb[0]+bb[2])/2
    x_off=round(192-(0.7*center+0.3*345)*SCALE); y_off=Y_OFFSETS[idx-1]
    im=Image.open(paths[src]).convert('RGB')
    rgba=Image.fromarray(key_alpha(np.array(im)),'RGBA').resize((scaled,scaled),Image.LANCZOS)
    r,g,b,a=rgba.split()
    rgb=Image.merge('RGB',(r,g,b)).filter(ImageFilter.UnsharpMask(radius=2,percent=150,threshold=1))
    sharp=rgb.convert('RGBA'); sharp.putalpha(a)
    cell=Image.new('RGBA',(384,384),(0,0,0,0)); cell.paste(sharp,(x_off,y_off),sharp)
    cells.append(cell); cell.save(FRAMES/f'frame_{idx:02d}_source{src:03d}.png')
    alpha=np.array(cell)[:,:,3]; x0,y0,x1,y1=bbox(alpha)
    margins=[x0,y0,383-x1,383-y1]
    ys,xs=np.where(alpha>10); anchor=(float(xs.mean()),float(ys.mean()))
    step=None if prev is None else float(np.hypot(anchor[0]-prev[0],anchor[1]-prev[1])); prev=anchor
    qc.append(dict(atlas_frame=idx,source_frame=src,source_margins_LTRB=all_rows[src]['margins'],
        source_bbox=bb,source_touch_edge=all_rows[src]['touch'],atlas_margins_LTRB=margins,
        atlas_bbox=[x0,y0,x1,y1],content_width_px=x1-x0+1,content_height_px=y1-y0+1,
        content_centroid=[round(anchor[0],2),round(anchor[1],2)],x_offset=x_off,y_offset=y_off,
        centroid_step_px=None if step is None else round(step,2),known_defects=DEFECTS[idx]))
    print(idx,src,'margins',margins,'w',x1-x0+1,'h',y1-y0+1,'x_off',x_off,'y_off',y_off,'step',None if step is None else round(step,2))

atlas=Image.new('RGBA',(6144,384),(0,0,0,0))
for i,c in enumerate(cells): atlas.alpha_composite(c,(i*384,0))
atlas.save(ATLAS/'atlas-attack-paw-slam-take4-6144x384.png')
try: q=atlas.quantize(colors=256,method=Image.Quantize.FASTOCTREE)
except Exception: q=atlas.convert('P',palette=Image.Palette.ADAPTIVE,colors=256)
q.save(ATLAS/'atlas-attack-paw-slam-take4-6144x384-quantized.png')

gif=[]
for c in cells:
    bg=Image.new('RGBA',(384,384),(255,0,255,255)); bg.alpha_composite(c)
    gif.append(bg.convert('P',palette=Image.Palette.ADAPTIVE,colors=256))
gif[0].save(ATLAS/'preview-attack-paw-slam-take4-16f-70ms.gif',save_all=True,append_images=gif[1:],duration=MS,loop=0)

sheet=Image.new('RGB',(1440,1520),(255,0,255)); draw=ImageDraw.Draw(sheet)
for i,src in enumerate(SELECTED):
    im=Image.open(paths[src]).convert('RGB').resize((360,360),Image.LANCZOS)
    x=(i%4)*360; y=(i//4)*380; sheet.paste(im,(x,y+20))
    draw.rectangle([x,y,x+150,y+20],fill=(0,0,0)); draw.text((x+4,y+4),f'{i+1}/16 src {src}',fill=(255,255,255))
sheet.save(QC/'contact-sheet-selected16.jpg',quality=92)
prev_im=Image.new('RGBA',(6144,384),(40,40,40,255)); prev_im.alpha_composite(atlas)
prev_im.resize((3072,192),Image.LANCZOS).convert('RGB').save(QC/'atlas-preview-dark.jpg',quality=92)

with open(QC/'qc.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f)
    w.writerow(['圖集格號','來源格號','來源左邊距','來源上邊距','來源右邊距','來源下邊距','來源碰邊',
                '圖集左邊距','圖集上邊距','圖集右邊距','圖集下邊距','內容寬px','內容高px',
                '錨點(重心)x','錨點(重心)y','錨點步移px','已知瑕疵'])
    for r in qc:
        w.writerow([r['atlas_frame'],r['source_frame'],*r['source_margins_LTRB'],r['source_touch_edge'],
                    *r['atlas_margins_LTRB'],r['content_width_px'],r['content_height_px'],
                    *r['content_centroid'],r['centroid_step_px'],r['known_defects']])

atlas_mins=[min(r['atlas_margins_LTRB'][k] for r in qc) for k in range(4)]
widths=[r['content_width_px'] for r in qc]
summary=dict(character='岩甲地龍',action='attack-paw-slam-take4',contact_frame=8,contact_source_frame=49,
    video='source/rock-armor-dragon-attack-paw-slam-take4.mp4',source_frames=n,source_size=[W,H],
    source_fps=24,source_duration_s=4.0,all_source_min_margins_LTRB=mins,touch_frames=touch,empty_frames=[],
    selected_source_frames=SELECTED,selected_touch_frames=[s for s in SELECTED if all_rows[s]['touch']],
    scale=SCALE,baseline_y=BASELINE,
    alignment='x: bbox-center 70% drift compensation (anchor345); y: smoothed offsets, contact bottom ~377 (baseline374, bottom-margin exception)',
    atlas_size=[6144,384],cell_size=[384,384],frames=16,ms_per_frame=MS,total_ms=MS*16,loop=False,
    atlas16_min_margins_LTRB=atlas_mins,content_width_px=dict(min=min(widths),max=max(widths),avg=round(sum(widths)/16,1)),
    idle_content_width_px=326,content_width_vs_idle_pct=round((sum(widths)/16/326-1)*100,1),rows=qc)
(QC/'qc.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print('atlas16_min_margins',atlas_mins,'widths',widths,'avg',round(sum(widths)/16,1))
print('done')
