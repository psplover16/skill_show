#!/usr/bin/env python3
"""潮汐龍巫 idle 後製。
來源 idle.mp4 720x720 24fps 96格，單一呼吸/搖曳循環（非 prompt 的兩次）。
選格採等弧長（累積逐格影像差均分，含 95->0 回捲差）：[0,25,36,46,56,64,72,83]，
使每步姿勢變化量均勻、末格接首格變化量與其他步相近不跳。
scale 0.54（內容高約340，頂邊距約33>=25）；x 固定基準置中平均 bbox 中心，
再以重心偏差 60% 補償漂移；y 底邊對齊基準 374 再加同法補償（底邊 373-375）。
洋紅 key+despill、UnsharpMask r2/p150/t1 只套 RGB 保留 alpha。
GIF 以 170/180ms 交替近似 175ms/格（百分秒限制），總長 1400ms。
生成檔案解析須經 run-sandboxed 執行本腳本。
"""
import csv, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
RAW = ROOT/'frames-source96'; FRAMES = ROOT/'frames'; ATLAS = ROOT/'atlas'; QC = ROOT/'qc'
YOUR = ROOT/'../../../../your_files'
for d in [FRAMES, ATLAS, QC]: d.mkdir(parents=True, exist_ok=True)
SELECTED = [0,25,36,46,56,64,72,83]
SCALE = 0.54; MS = 175; BASELINE = 374; COMP = 0.6
DEFECTS = {
 1:'起始姿勢（近定妝圖），法杖右手直立，無明顯瑕疵',
 2:'髮絲/袍擺右搖，細節輕微形變（morph），無明顯瑕疵',
 3:'袍身收窄、尾鰭漸顯，髮絲形變',
 4:'搖曳近右下極值，頭胸略沉，尾鰭變大、袍紋形變',
 5:'回搖中，尾鰭橫展較明顯，袍側開衩露腿',
 6:'髮絲左掃，尾鰭偏大，袍紋/髮絲形變',
 7:'搖曳左上極值，袍身最窄，尾鰭偏大',
 8:'回近起始姿勢，髮量回復；接首格變化量與其他步相近'}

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
all_rows=[]; W=H=None; rgbs=[]; alphas=[]
for i,p in enumerate(paths):
    im=Image.open(p).convert('RGB'); W,H=im.size
    arr=np.array(im); rgba=key_alpha(arr); alpha=rgba[:,:,3]
    bb=bbox(alpha); margins=[bb[0],bb[1],W-1-bb[2],H-1-bb[3]]
    ys,xs=np.where(alpha>10)
    all_rows.append(dict(frame=i,bbox=bb,margins=margins,touch=bool(min(margins)<=0),
                         centroid=[float(xs.mean()),float(ys.mean())]))
    rgbs.append(arr.astype(np.int16)); alphas.append(alpha)
mins=[min(r['margins'][k] for r in all_rows) for k in range(4)]
touch=[r['frame'] for r in all_rows if r['touch']]
print('source',n,W,H,'min_margins_LTRB',mins,'touch',touch)

def diff(i,j):
    m=(alphas[i]>10)|(alphas[j]>10)
    return round(float(np.abs(rgbs[i]-rgbs[j]).mean(axis=2)[m].mean()),2)
step_diffs=[diff(SELECTED[k],SELECTED[(k+1)%8]) for k in range(8)]
print('selected',SELECTED,'step_diffs_incl_loop',step_diffs)

mean_cx=float(np.mean([all_rows[s]['centroid'][0] for s in SELECTED]))
mean_cy=float(np.mean([all_rows[s]['centroid'][1] for s in SELECTED]))
mean_bcx=float(np.mean([(all_rows[s]['bbox'][0]+all_rows[s]['bbox'][2])/2 for s in SELECTED]))
x_base=round(192-mean_bcx*SCALE)
y_base=BASELINE-round(677*SCALE)+1  # 來源底邊全格 y=677；+1 校正縮放後 alpha 底邊
print('mean_centroid',round(mean_cx,2),round(mean_cy,2),'mean_bbox_cx',round(mean_bcx,2),'x_base',x_base,'y_base',y_base)

scaled=round(W*SCALE)
cells=[]; qc=[]; prev=None; first_anchor=None
for idx,src in enumerate(SELECTED,1):
    cx,cy=all_rows[src]['centroid']
    x_off=x_base-round(COMP*(cx-mean_cx)*SCALE)
    y_off=y_base-round(COMP*(cy-mean_cy)*SCALE)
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
    if first_anchor is None: first_anchor=anchor
    step=None if prev is None else float(np.hypot(anchor[0]-prev[0],anchor[1]-prev[1])); prev=anchor
    qc.append(dict(atlas_frame=idx,source_frame=src,source_margins_LTRB=all_rows[src]['margins'],
        source_bbox=all_rows[src]['bbox'],source_touch_edge=all_rows[src]['touch'],
        atlas_margins_LTRB=margins,atlas_bbox=[x0,y0,x1,y1],
        content_width_px=x1-x0+1,content_height_px=y1-y0+1,
        content_centroid=[round(anchor[0],2),round(anchor[1],2)],x_offset=x_off,y_offset=y_off,
        centroid_step_px=None if step is None else round(step,2),
        pose_diff_to_next=step_diffs[idx-1],known_defects=DEFECTS[idx]))
    print(idx,src,'margins',margins,'w',x1-x0+1,'h',y1-y0+1,'x_off',x_off,'y_off',y_off,
          'bottom',y1,'step',None if step is None else round(step,2))
loop_step=round(float(np.hypot(first_anchor[0]-prev[0],first_anchor[1]-prev[1])),2)
print('loop_centroid_step_px',loop_step)

atlas=Image.new('RGBA',(3072,384),(0,0,0,0))
for i,c in enumerate(cells): atlas.alpha_composite(c,(i*384,0))
atlas.save(ATLAS/'atlas-idle-3072x384.png')
try: q=atlas.quantize(colors=256,method=Image.Quantize.FASTOCTREE)
except Exception: q=atlas.convert('P',palette=Image.Palette.ADAPTIVE,colors=256)
q.save(ATLAS/'atlas-idle-3072x384-quantized.png')

gif=[]
for c in cells:
    bg=Image.new('RGBA',(384,384),(255,0,255,255)); bg.alpha_composite(c)
    gif.append(bg.convert('P',palette=Image.Palette.ADAPTIVE,colors=256))
durations=[170,180]*4
for dest in [ATLAS/'preview-idle-8f-175ms.gif', YOUR/'潮汐龍巫-idle-預覽.gif']:
    gif[0].save(dest,save_all=True,append_images=gif[1:],duration=durations,loop=0)

sheet=Image.new('RGB',(1440,760),(255,0,255)); draw=ImageDraw.Draw(sheet)
for i,src in enumerate(SELECTED):
    im=Image.open(paths[src]).convert('RGB').resize((360,360),Image.LANCZOS)
    x=(i%4)*360; y=(i//4)*380; sheet.paste(im,(x,y+20))
    draw.rectangle([x,y,x+150,y+20],fill=(0,0,0)); draw.text((x+4,y+4),f'{i+1}/8 src {src}',fill=(255,255,255))
sheet.save(QC/'contact-sheet-selected8.jpg',quality=92)
sheet.save(YOUR/'潮汐龍巫-idle-連續圖.jpg',quality=92)
prev_im=Image.new('RGBA',(3072,384),(40,40,40,255)); prev_im.alpha_composite(atlas)
prev_im.resize((1536,192),Image.LANCZOS).convert('RGB').save(QC/'atlas-preview-dark.jpg',quality=92)

with open(QC/'qc.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f)
    w.writerow(['圖集格號','來源格號','來源左邊距','來源上邊距','來源右邊距','來源下邊距','來源碰邊',
                '圖集左邊距','圖集上邊距','圖集右邊距','圖集下邊距','內容寬px','內容高px',
                '錨點(重心)x','錨點(重心)y','錨點步移px','至下一格姿勢差','已知瑕疵'])
    for r in qc:
        w.writerow([r['atlas_frame'],r['source_frame'],*r['source_margins_LTRB'],r['source_touch_edge'],
                    *r['atlas_margins_LTRB'],r['content_width_px'],r['content_height_px'],
                    *r['content_centroid'],r['centroid_step_px'],r['pose_diff_to_next'],r['known_defects']])

atlas_mins=[min(r['atlas_margins_LTRB'][k] for r in qc) for k in range(4)]
widths=[r['content_width_px'] for r in qc]; heights=[r['content_height_px'] for r in qc]
steps=[r['centroid_step_px'] for r in qc[1:]]+[loop_step]
summary=dict(character='潮汐龍巫',action='idle',video='source/idle.mp4',source_frames=n,source_size=[W,H],
    source_fps=24,source_duration_s=4.0,all_source_min_margins_LTRB=mins,touch_frames=touch,empty_frames=[],
    selected_source_frames=SELECTED,selected_touch_frames=[s for s in SELECTED if all_rows[s]['touch']],
    selection='等弧長選格: 累積逐格影像差(含95->0回捲)均分8段, 每步姿勢差均勻, 末格接首格不跳',
    pose_step_diffs_incl_loop=step_diffs,
    scale=SCALE,baseline_y=BASELINE,
    alignment='x: 平均bbox中心置中 + 重心偏差60%補償; y: 來源底邊677對齊基準374 + 重心偏差60%補償',
    atlas_size=[3072,384],cell_size=[384,384],frames=8,ms_per_frame=MS,total_ms=MS*8,loop=True,
    gif_durations_ms=durations,
    atlas_min_margins_LTRB=atlas_mins,
    content_width_px=dict(min=min(widths),max=max(widths),avg=round(sum(widths)/8,1)),
    content_height_px=dict(min=min(heights),max=max(heights),avg=round(sum(heights)/8,1)),
    centroid_steps_px_incl_loop=steps,loop_centroid_step_px=loop_step,
    bottom_y=[r['atlas_bbox'][3] for r in qc],rows=qc)
(QC/'qc.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print('atlas_min_margins',atlas_mins,'widths',widths,'heights',heights)
print('steps_incl_loop',steps)
print('done')
