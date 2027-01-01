#!/usr/bin/env python3
"""潮汐龍巫 racial 後製：16格、6144x384、105ms/格、baseline y=374、scale 0.5444（720->392，已對齊idle內容高平均340.1px；來源選格內容高平均625px，392/720使圖集平均340.4px）。舊scale0.5未對齊版存 intermediate/。
選格 [0,6,12,18,24,29,34,40,46,52,57,63,70,77,86,95]；龍吼峰值第8-11格(src40/46/52/57)。
固定 x/y offset 錨點對齊（來源腳底 bbox bottom 全程673、法杖位置穩定，髮尾擴張為自然動作不補償）。
洋紅key+despill、UnsharpMask r2/p150/t1 只套RGB保留alpha。本體無特效，沿用共用特效（見README）。
生成檔案解析須經 run-sandboxed 執行本腳本。
"""
import csv, json, shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
RAW = ROOT/'frames-source96'; FRAMES = ROOT/'frames'; ATLAS = ROOT/'atlas'; QC = ROOT/'qc'
YOUR = ROOT.parents[3]/'your_files'
for d in [FRAMES, ATLAS, QC, YOUR]: d.mkdir(parents=True, exist_ok=True)
SELECTED = [0,6,12,18,24,29,34,40,46,52,57,63,70,77,86,95]
SCALE = 392/720; MS = 105; BASELINE = 374
X_OFF = 0; Y_OFF = 8  # bottom: 8+673*392/720=374.4; global bbox center x353.5*392/720=192.5 -> cell center
DEFECTS = {
 1:'站姿起始、閉口，法杖右手持握，無明顯瑕疵',2:'站姿微動、閉口，無明顯瑕疵',
 3:'蓄勢初期、頭微抬，無明顯瑕疵',4:'挺胸抬頭蓄勢中，無明顯瑕疵',
 5:'蓄勢完成、下巴抬起、仍閉口',6:'仰頭開始、口微張',
 7:'仰頭張口龍吼形成中',8:'龍吼峰值：仰頭大張口、胸擴張',
 9:'龍吼峰值維持：仰頭大張口',10:'龍吼峰值維持：仰頭大張口、髮流向後',
 11:'龍吼峰值末段：仍大張口',12:'收招初期：頭仍仰、口仍張',
 13:'收招：頭漸降、口漸閉',14:'收招：近閉口、頭近水平',
 15:'近站姿、閉口',16:'回站姿收尾、閉口，法杖右手持握'}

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
global_bb=[min(r['bbox'][0] for r in all_rows),min(r['bbox'][1] for r in all_rows),
           max(r['bbox'][2] for r in all_rows),max(r['bbox'][3] for r in all_rows)]
print('source',n,W,H,'min_margins_LTRB',mins,'touch',touch,'global_bbox',global_bb)
print('selected',SELECTED)

scaled=round(W*SCALE)
cells=[]; qc=[]; prev=None
for idx,src in enumerate(SELECTED,1):
    im=Image.open(paths[src]).convert('RGB')
    rgba=Image.fromarray(key_alpha(np.array(im)),'RGBA').resize((scaled,scaled),Image.LANCZOS)
    r,g,b,a=rgba.split()
    rgb=Image.merge('RGB',(r,g,b)).filter(ImageFilter.UnsharpMask(radius=2,percent=150,threshold=1))
    sharp=rgb.convert('RGBA'); sharp.putalpha(a)
    cell=Image.new('RGBA',(384,384),(0,0,0,0)); cell.paste(sharp,(X_OFF,Y_OFF),sharp)
    cells.append(cell); cell.save(FRAMES/f'frame_{idx:02d}_source{src:03d}.png')
    alpha=np.array(cell)[:,:,3]; x0,y0,x1,y1=bbox(alpha)
    margins=[x0,y0,383-x1,383-y1]
    ys,xs=np.where(alpha>10); anchor=(float(xs.mean()),float(ys.mean()))
    step=None if prev is None else float(np.hypot(anchor[0]-prev[0],anchor[1]-prev[1])); prev=anchor
    qc.append(dict(atlas_frame=idx,source_frame=src,source_margins_LTRB=all_rows[src]['margins'],
        source_bbox=all_rows[src]['bbox'],source_touch_edge=all_rows[src]['touch'],
        atlas_margins_LTRB=margins,atlas_bbox=[x0,y0,x1,y1],
        content_width_px=x1-x0+1,content_height_px=y1-y0+1,
        content_centroid=[round(anchor[0],2),round(anchor[1],2)],x_offset=X_OFF,y_offset=Y_OFF,
        centroid_step_px=None if step is None else round(step,2),known_defects=DEFECTS[idx]+'（已對齊idle大小：scale0.5444，內容高平均≈340px）'))
    print(idx,src,'margins',margins,'w',x1-x0+1,'h',y1-y0+1,'step',None if step is None else round(step,2))

atlas=Image.new('RGBA',(6144,384),(0,0,0,0))
for i,c in enumerate(cells): atlas.alpha_composite(c,(i*384,0))
atlas.save(ATLAS/'atlas-racial-6144x384.png')
try: q=atlas.quantize(colors=256,method=Image.Quantize.FASTOCTREE)
except Exception: q=atlas.convert('P',palette=Image.Palette.ADAPTIVE,colors=256)
q.save(ATLAS/'atlas-racial-6144x384-quantized.png')

gif=[]
for c in cells:
    bg=Image.new('RGBA',(384,384),(255,0,255,255)); bg.alpha_composite(c)
    gif.append(bg.convert('P',palette=Image.Palette.ADAPTIVE,colors=256))
gif_path=ATLAS/'preview-racial-16f-105ms.gif'
gif[0].save(gif_path,save_all=True,append_images=gif[1:],duration=MS,loop=0)
shutil.copyfile(gif_path, YOUR/'潮汐龍巫-racial-預覽.gif')

sheet=Image.new('RGB',(1440,1520),(255,0,255)); draw=ImageDraw.Draw(sheet)
for i,(c,src) in enumerate(zip(cells,SELECTED)):
    bg=Image.new('RGBA',(384,384),(255,0,255,255)); bg.alpha_composite(c)
    im=bg.convert('RGB').resize((360,360),Image.LANCZOS)
    x=(i%4)*360; y=(i//4)*380; sheet.paste(im,(x,y+20))
    draw.rectangle([x,y,x+150,y+20],fill=(0,0,0)); draw.text((x+4,y+4),f'{i+1}/16 src {src}',fill=(255,255,255))
sheet.save(QC/'contact-sheet-selected16.jpg',quality=92)
sheet.save(YOUR/'潮汐龍巫-racial-連續圖.jpg',quality=92)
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
widths=[r['content_width_px'] for r in qc]; heights=[r['content_height_px'] for r in qc]
summary=dict(character='潮汐龍巫',action='racial',
    roar_peak_atlas_frames=[8,9,10,11],roar_peak_source_frames=[40,46,52,57],
    roar_source_range='mouth opens ~src29-34, peak src40-57, closing src63-77, closed by src86',
    video='source/tide-witch-racial.mp4',source_frames=n,source_size=[W,H],
    source_fps=24,source_duration_s=4.0,source_audio=None,
    all_source_min_margins_LTRB=mins,touch_frames=touch,empty_frames=[],
    selected_source_frames=SELECTED,selected_touch_frames=[s for s in SELECTED if all_rows[s]['touch']],
    selected_global_bbox=global_bb,
    scale=SCALE,x_offset=X_OFF,y_offset=Y_OFF,baseline_y=BASELINE,
    alignment='fixed offset anchor (source bottom bbox y=673 all frames, staff/feet stationary; hair expansion uncompensated)',
    keying='magenta key + despill (excess=min(R,B)-G)',sharpen='UnsharpMask radius2 percent150 threshold1 RGB only, alpha preserved',
    effects='body has NO baked effects; reuse shared families/dragon/dragon-effects/ dragon-scale golden light + dragon-roar sound-wave rings',
    atlas_size=[6144,384],cell_size=[384,384],frames=16,ms_per_frame=MS,total_ms=MS*16,loop=False,
    atlas16_min_margins_LTRB=atlas_mins,
    content_width_px=dict(min=min(widths),max=max(widths),avg=round(sum(widths)/16,1)),
    content_height_px=dict(min=min(heights),max=max(heights),avg=round(sum(heights)/16,1)),
    idle_note='已對齊idle：idle scale0.54內容高339-341平均340.1px；本動作scale0.5444(720->392)內容高339-341平均340.4px（龍吼姿勢逐格變化保留）；舊scale0.5未對齊版（平均312.5px）保留於 intermediate/scale0.5-未對齊idle版/',
    rows=qc)
(QC/'qc.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print('atlas16_min_margins',atlas_mins,'widths',widths,'heights',heights)
print('done')
