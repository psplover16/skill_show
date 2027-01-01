#!/usr/bin/env python3
"""潮汐龍巫 move-a 後製。步態週期約42格（src42≈84≈0姿勢），取第二週期8格
[42,47,53,58,63,68,74,79]（間隔5-6格，末格接首格等同79->84）。
scale 0.5417（720->390，已對齊 idle：idle scale0.54 內容高339-341平均340.1；
來源選格內容高平均626.9px，390/720 使圖集平均339.4px。最高格src42法杖直立
限制上邊距≥25，故不取391px/340.4px版）。舊 scale0.5 未對齊版存 intermediate/。
單一 offset 錨點對齊保留原地步態 bob，baseline y=374。
洋紅key+despill、UnsharpMask r2/p150/t1 只套RGB保留alpha。
生成檔案解析須經 run-sandboxed 執行本腳本。"""
import csv, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
RAW = ROOT/'frames-source96'; FRAMES = ROOT/'frames'; ATLAS = ROOT/'atlas'; QC = ROOT/'qc'
YOUR = ROOT.parents[3]/'your_files'
for d in [FRAMES, ATLAS, QC, YOUR]: d.mkdir(parents=True, exist_ok=True)
SELECTED = [42,47,53,58,63,68,74,79]
SCALE = 390/720; MS = 140; BASELINE = 374; X_OFF = 0; Y_OFF = 10  # center x:354.5*390/720=192.0; bottom max 675*390/720+10=375.6
DEFECTS = {
 1:'雙腳併攏起始相位，法杖直立右手，無明顯瑕疵',
 2:'前腳前跨落地，法杖直立，無明顯瑕疵',
 3:'前腳承重、後腳跟進，法杖直立，無明顯瑕疵',
 4:'後腿抬起屈膝前擺，法杖直立；裙襬遮擋部分腿部',
 5:'雙腳交會相位；法杖開始斜傾（杖尖降低、杖身斜向左下）',
 6:'另一腳大幅前跨；法杖明顯斜傾，杖尾近地面',
 7:'前腳承重、後腳跟進；法杖斜傾最明顯，杖尾貼近腳邊',
 8:'後腿抬起前擺；法杖仍斜傾，接首格時法杖回正（來源週期內變化）'}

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
cells=[]; qc=[]; prev=None; centroids=[]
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
    ys,xs=np.where(alpha>10); anchor=(float(xs.mean()),float(ys.mean())); centroids.append(anchor)
    step=None if prev is None else float(np.hypot(anchor[0]-prev[0],anchor[1]-prev[1])); prev=anchor
    qc.append(dict(atlas_frame=idx,source_frame=src,source_margins_LTRB=all_rows[src]['margins'],
        source_bbox=all_rows[src]['bbox'],source_touch_edge=all_rows[src]['touch'],
        atlas_margins_LTRB=margins,atlas_bbox=[x0,y0,x1,y1],
        content_width_px=x1-x0+1,content_height_px=y1-y0+1,
        content_centroid=[round(anchor[0],2),round(anchor[1],2)],x_offset=X_OFF,y_offset=Y_OFF,
        centroid_step_px=None if step is None else round(step,2),known_defects=DEFECTS[idx]+'（已對齊idle大小：scale0.5417，內容高平均≈340px）'))
    print(idx,src,'margins',margins,'w',x1-x0+1,'h',y1-y0+1,'step',None if step is None else round(step,2))
loop_step=float(np.hypot(centroids[0][0]-centroids[-1][0],centroids[0][1]-centroids[-1][1]))
print('loop_centroid_step',round(loop_step,2))

atlas=Image.new('RGBA',(3072,384),(0,0,0,0))
for i,c in enumerate(cells): atlas.alpha_composite(c,(i*384,0))
atlas.save(ATLAS/'atlas-move-a-3072x384.png')
try: q=atlas.quantize(colors=256,method=Image.Quantize.FASTOCTREE)
except Exception: q=atlas.convert('P',palette=Image.Palette.ADAPTIVE,colors=256)
q.save(ATLAS/'atlas-move-a-3072x384-quantized.png')

gif=[]
for c in cells:
    bg=Image.new('RGBA',(384,384),(255,0,255,255)); bg.alpha_composite(c)
    gif.append(bg.convert('P',palette=Image.Palette.ADAPTIVE,colors=256))
gif[0].save(YOUR/'潮汐龍巫-move-a-預覽.gif',save_all=True,append_images=gif[1:],duration=MS,loop=0)
gif[0].save(ATLAS/'preview-move-a-8f-140ms.gif',save_all=True,append_images=gif[1:],duration=MS,loop=0)

# 連續圖：最終格洋紅底 4x2
sheet=Image.new('RGB',(1440,760),(255,0,255)); draw=ImageDraw.Draw(sheet)
for i,(c,src) in enumerate(zip(cells,SELECTED)):
    bg=Image.new('RGBA',(384,384),(255,0,255,255)); bg.alpha_composite(c)
    im=bg.convert('RGB').resize((360,360),Image.LANCZOS)
    x=(i%4)*360; y=(i//4)*380; sheet.paste(im,(x,y+20))
    draw.rectangle([x,y,x+150,y+20],fill=(0,0,0)); draw.text((x+4,y+4),f'{i+1}/8 src {src}',fill=(255,255,255))
sheet.save(YOUR/'潮汐龍巫-move-a-連續圖.jpg',quality=92)
sheet.save(QC/'contact-sheet-selected8.jpg',quality=92)
prev_im=Image.new('RGBA',(3072,384),(40,40,40,255)); prev_im.alpha_composite(atlas)
prev_im.resize((1536,192),Image.LANCZOS).convert('RGB').save(QC/'atlas-preview-dark.jpg',quality=92)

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
sel_bb=[min(all_rows[s]['bbox'][0] for s in SELECTED),min(all_rows[s]['bbox'][1] for s in SELECTED),
        max(all_rows[s]['bbox'][2] for s in SELECTED),max(all_rows[s]['bbox'][3] for s in SELECTED)]
summary=dict(character='潮汐龍巫',action='move-a',
    video='source/dragon-tide-witch-move-a-take1.mp4',source_frames=n,source_size=[W,H],
    source_fps=24,source_duration_s=4.0,source_audio=False,
    all_source_min_margins_LTRB=mins,touch_frames=touch,empty_frames=[],
    gait_cycle_source_frames=42,gait_note='src42/84/0為同相位；取第二週期42-79，末格接首格等同79->84間隔5格',
    selected_source_frames=SELECTED,selected_touch_frames=[s for s in SELECTED if all_rows[s]['touch']],
    selected_global_bbox=sel_bb,scale=SCALE,x_offset=X_OFF,y_offset=Y_OFF,baseline_y=BASELINE,
    alignment='single offset anchor (preserve in-place bob/drift); bottom max ~375 (baseline y=374, same as idle bottom margin 8)',
    idle_qc_available=True,
    idle_size_note='已對齊idle：idle scale0.54內容高339-341平均340.1px；本動作scale0.5417(720->390)內容高331-350平均339.4px（步態bob逐格變化保留，最高格src42上邊距26px為限制）；舊scale0.5未對齊版（平均313.4px）保留於 intermediate/scale0.5-未對齊idle版/',
    atlas_size=[3072,384],cell_size=[384,384],frames=8,ms_per_frame=MS,total_ms=MS*8,loop=True,
    atlas_min_margins_LTRB=atlas_mins,
    content_width_px=dict(min=min(widths),max=max(widths),avg=round(sum(widths)/8,1)),
    content_height_px=dict(min=min(heights),max=max(heights),avg=round(sum(heights)/8,1)),
    loop_centroid_step_px=round(loop_step,2),rows=qc)
(QC/'qc.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print('atlas_min_margins',atlas_mins,'widths',widths,'heights',heights)
print('done')
