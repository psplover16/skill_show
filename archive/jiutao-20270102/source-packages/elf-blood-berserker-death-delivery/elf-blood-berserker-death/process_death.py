#!/usr/bin/env python3
import base64, csv, json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(sys.argv[1])
VIDEO = ROOT / 'source/elf-blood-berserker-death-take2-selected.mp4'
SRC96 = ROOT / 'frames/source96'
FRAMES = ROOT / 'frames/selected16'
ATLAS_DIR = ROOT / 'atlas'
QC_DIR = ROOT / 'qc'
for d in [SRC96, FRAMES, ATLAS_DIR, QC_DIR]:
    d.mkdir(parents=True, exist_ok=True)

subprocess.run(['ffmpeg','-y','-i',str(VIDEO),'-start_number','0',str(SRC96/'frame_%03d.png')],
               check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
paths = sorted(SRC96.glob('frame_*.png'))
print('source_frames', len(paths))

def key_alpha(rgb):
    a = rgb.astype(np.int16)
    r,g,b = a[:,:,0], a[:,:,1], a[:,:,2]
    magenta_excess = (np.minimum(r,b) - g).astype(np.int32)
    # alpha 0 when excess>=90, 255 when excess<=25, linear between
    alpha = np.clip((90 - magenta_excess) * 255 // 65, 0, 255).astype(np.uint8)
    # despill semi-transparent / magenta-tinted edge pixels
    out = rgb.astype(np.float32)
    spill = np.clip(magenta_excess - 15, 0, None).astype(np.float32)
    mask = alpha < 255
    out[:,:,0] = np.where(mask, np.maximum(0, out[:,:,0] - spill*0.75), out[:,:,0])
    out[:,:,2] = np.where(mask, np.maximum(0, out[:,:,2] - spill*0.75), out[:,:,2])
    rgba = np.dstack([out.astype(np.uint8), alpha])
    rgba[alpha==0,0:3] = 0
    return rgba

def bbox_alpha(alpha, thresh=10):
    ys,xs = np.where(alpha>thresh)
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())

all_rows=[]
alphas={}
for i,p in enumerate(paths):
    im = Image.open(p).convert('RGB')
    rgba = key_alpha(np.array(im))
    alphas[i]=rgba[:,:,3]
    x0,y0,x1,y1 = bbox_alpha(rgba[:,:,3])
    all_rows.append(dict(frame=i,width=im.width,height=im.height,bbox=[x0,y0,x1,y1],
                         margins=[x0,y0,im.width-1-x1,im.height-1-y1]))
mins=[min(r['margins'][k] for r in all_rows) for k in range(4)]
print('all96_min_margins_LTRB', mins)
print('all96_touch_frames', [r['frame'] for r in all_rows if min(r['margins'])==0])

selected=[round(i*95/15) for i in range(16)]
print('selected',selected)
sel_boxes=[all_rows[i]['bbox'] for i in selected]
gx0=min(b[0] for b in sel_boxes); gy0=min(b[1] for b in sel_boxes)
gx1=max(b[2] for b in sel_boxes); gy1=max(b[3] for b in sel_boxes)
print('selected_global_bbox',gx0,gy0,gx1,gy1,'size',gx1-gx0+1,gy1-gy0+1)
scale=0.49
# center global content horizontally; align each frame's ground-contact bottom to baseline y=374
x_off=round((384-(gx0+gx1)*scale)/2)
y_off=round(374-gy1*scale)
print('scale',scale,'x_offset',x_off,'final_y_offset',y_off)
scaled_w=round(720*scale); scaled_h=round(720*scale)

cells=[]; qc_rows=[]; prev_anchor=None
for idx,src_idx in enumerate(selected,1):
    im=Image.open(paths[src_idx]).convert('RGB')
    rgba=Image.fromarray(key_alpha(np.array(im)),'RGBA')
    resized=rgba.resize((scaled_w,scaled_h),Image.LANCZOS)
    # sharpen RGB only, preserve alpha
    r,g,b,a=resized.split()
    rgb=Image.merge('RGB',(r,g,b)).filter(ImageFilter.UnsharpMask(radius=2,percent=150,threshold=1))
    sharpened=rgb.convert('RGBA'); sharpened.putalpha(a)
    frame_y_off=round(374-all_rows[src_idx]['bbox'][3]*scale)
    cell=Image.new('RGBA',(384,384),(0,0,0,0))
    cell.alpha_composite(sharpened,(x_off,frame_y_off))
    cells.append(cell)
    cell.save(FRAMES/f'frame_{idx:02d}_source{src_idx:03d}.png')
    arr=np.array(cell); alpha=arr[:,:,3]
    x0,y0,x1,y1=bbox_alpha(alpha)
    margins=[x0,y0,383-x1,383-y1]
    ys,xs=np.where(alpha>10)
    anchor=(float(xs.mean()),float(ys.mean()))
    step=None if prev_anchor is None else float(np.hypot(anchor[0]-prev_anchor[0],anchor[1]-prev_anchor[1]))
    prev_anchor=anchor
    src=all_rows[src_idx]
    qc_rows.append(dict(atlas_frame=idx,source_frame=src_idx,
        source_margins_LTRB=src['margins'],source_bbox=src['bbox'],
        atlas_margins_LTRB=margins,atlas_bbox=[x0,y0,x1,y1],
        content_centroid=[round(anchor[0],2),round(anchor[1],2)],
        centroid_step_px=None if step is None else round(step,2),
        contact_or_release_frame='',known_defects=''))
    print(idx,src_idx,'src_margins',src['margins'],'atlas_margins',margins,'centroid_step',step)

atlas=Image.new('RGBA',(6144,384),(0,0,0,0))
for i,cell in enumerate(cells): atlas.alpha_composite(cell,(i*384,0))
atlas_path=ATLAS_DIR/'atlas-death-6144x384.png'
atlas.save(atlas_path)
# quantized version, original retained separately
try:
    q=atlas.quantize(colors=256,method=Image.Quantize.FASTOCTREE)
except Exception:
    q=atlas.convert('P',palette=Image.Palette.ADAPTIVE,colors=256)
q.save(ATLAS_DIR/'atlas-death-6144x384-quantized.png')
# GIF preview on magenta to match source checking, 140ms/frame
gif_frames=[]
for cell in cells:
    bg=Image.new('RGBA',(384,384),(255,0,255,255)); bg.alpha_composite(cell)
    gif_frames.append(bg.convert('P',palette=Image.Palette.ADAPTIVE,colors=256))
gif_frames[0].save(ATLAS_DIR/'preview-death-16f-140ms.gif',save_all=True,append_images=gif_frames[1:],duration=140,loop=0)
# contact sheet of selected source frames, 4x4, labeled
sheet=Image.new('RGB',(1440,1520),(255,0,255)); draw=ImageDraw.Draw(sheet)
for i,src_idx in enumerate(selected):
    im=Image.open(paths[src_idx]).convert('RGB').resize((360,360),Image.LANCZOS)
    x=(i%4)*360; y=(i//4)*380
    sheet.paste(im,(x,y+20)); draw.rectangle([x,y,x+150,y+20],fill=(0,0,0))
    draw.text((x+4,y+4),f'{i+1}/16 src {src_idx}',fill=(255,255,255))
sheet.save(QC_DIR/'contact-sheet-selected16.jpg',quality=92)
# atlas preview on checker-ish dark background, downscaled only for QC viewing (not delivery atlas)
prev=Image.new('RGBA',(6144,384),(40,40,40,255)); prev.alpha_composite(atlas)
prev.resize((3072,192),Image.LANCZOS).convert('RGB').save(QC_DIR/'atlas-preview-dark.jpg',quality=92)

with open(QC_DIR/'qc.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['圖集格號','來源格號','來源左邊距','來源上邊距','來源右邊距','來源下邊距','圖集左邊距','圖集上邊距','圖集右邊距','圖集下邊距','內容重心x','內容重心y','重心步移px','接觸/釋放格','已知瑕疵'])
    for r in qc_rows:
        w.writerow([r['atlas_frame'],r['source_frame'],*r['source_margins_LTRB'],*r['atlas_margins_LTRB'],*r['content_centroid'],r['centroid_step_px'],'','末格右側斧頭部分被頭/手臂遮住' if r['atlas_frame']>=15 else ''])
summary=dict(video='elf-blood-berserker-death-take2-selected.mp4',source_frames=len(paths),
  source_size=[720,720],fps=24,duration_sec=4.0,all96_min_margins_LTRB=mins,
  selected_source_frames=selected,selected_global_bbox=[gx0,gy0,gx1,gy1],
  scale=scale,offset=[x_off,y_off],baseline_y=374,atlas_size=[6144,384],frames=16,ms_per_frame=140,loop=False,
  rows=qc_rows)
(QC_DIR/'qc.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')

# single-file showcase, atlas embedded as original PNG base64
b64=base64.b64encode(atlas_path.read_bytes()).decode()
html=f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><title>血月狂戰士 death 16格展示</title>
<style>body{{font-family:sans-serif;background:#222;color:#eee;text-align:center}}#stage{{width:384px;height:384px;margin:20px auto;background:repeating-conic-gradient(#444 0 25%,#333 0 50%) 0 0/32px 32px;overflow:hidden}}#sprite{{width:6144px;height:384px;image-rendering:auto}}button{{margin:4px;padding:8px 14px}}</style></head>
<body><h1>血月狂戰士 death（16格，140ms/格，不循環）</h1><div id="stage"><img id="sprite" alt="血月狂戰士 death 圖集" src="data:image/png;base64,{b64}"></div>
<div id="label">1 / 16</div><button onclick="prev()">上一招</button><button onclick="play()">播放</button><button onclick="pause()">暫停</button><button onclick="replay()">重新播放</button><button onclick="next()">下一招</button>
<script>let f=0,timer=null;const img=document.getElementById('sprite'),label=document.getElementById('label');
function show(){{img.style.transform=`translateX(${{-f*384}}px)`;label.textContent=(f+1)+' / 16';}}
function pause(){{if(timer)clearInterval(timer);timer=null;}}
function play(){{pause();if(f>=15)f=0;show();timer=setInterval(()=>{{if(f>=15){{pause();return;}}f++;show();if(f>=15)pause();}},140);}}
function replay(){{f=0;show();play();}}function prev(){{pause();f=Math.max(0,f-1);show();}}function next(){{pause();f=Math.min(15,f+1);show();}}show();</script></body></html>'''
(ROOT/'showcase-elf-blood-berserker-death.html').write_text(html,encoding='utf-8')
print('done')
