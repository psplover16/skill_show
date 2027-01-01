#!/usr/bin/env python3
import base64, csv, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
SRC96 = ROOT/'frames/source96'; FRAMES = ROOT/'frames/selected16'
ATLAS_DIR = ROOT/'atlas'; QC_DIR = ROOT/'qc'
for d in [FRAMES, ATLAS_DIR, QC_DIR]: d.mkdir(parents=True, exist_ok=True)
paths = sorted(SRC96.glob('frame_*.png'))
assert len(paths)==96, len(paths)

def key_alpha(rgb):
    a=rgb.astype(np.int16); r,g,b=a[:,:,0],a[:,:,1],a[:,:,2]
    excess=(np.minimum(r,b)-g).astype(np.int32)
    alpha=np.clip((90-excess)*255//65,0,255).astype(np.uint8)
    out=rgb.astype(np.float32); spill=np.clip(excess-15,0,None).astype(np.float32); mask=alpha<255
    out[:,:,0]=np.where(mask,np.maximum(0,out[:,:,0]-spill*0.75),out[:,:,0])
    out[:,:,2]=np.where(mask,np.maximum(0,out[:,:,2]-spill*0.75),out[:,:,2])
    rgba=np.dstack([out.astype(np.uint8),alpha]); rgba[alpha==0,0:3]=0
    return rgba

def bbox(alpha,thresh=10):
    ys,xs=np.where(alpha>thresh); return int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())

all_rows=[]
for i,p in enumerate(paths):
    im=Image.open(p).convert('RGB'); rgba=key_alpha(np.array(im))
    x0,y0,x1,y1=bbox(rgba[:,:,3])
    all_rows.append(dict(frame=i,bbox=[x0,y0,x1,y1],margins=[x0,y0,719-x1,719-y1]))
mins=[min(r['margins'][k] for r in all_rows) for k in range(4)]
print('all96_min_margins_LTRB',mins,'touch',[r['frame'] for r in all_rows if min(r['margins'])==0])

selected=[round(i*95/15) for i in range(16)]
sel=[all_rows[i]['bbox'] for i in selected]
gx0=min(b[0] for b in sel); gy0=min(b[1] for b in sel); gx1=max(b[2] for b in sel); gy1=max(b[3] for b in sel)
scale=0.50; baseline=374
x_off=round((384-(gx0+gx1)*scale)/2)
print('selected',selected,'global_bbox',gx0,gy0,gx1,gy1,'scale',scale,'x_off',x_off)
scaled=round(720*scale)
cells=[]; qc=[]; prev=None
for idx,src_idx in enumerate(selected,1):
    im=Image.open(paths[src_idx]).convert('RGB')
    rgba=Image.fromarray(key_alpha(np.array(im)),'RGBA').resize((scaled,scaled),Image.LANCZOS)
    r,g,b,a=rgba.split()
    rgb=Image.merge('RGB',(r,g,b)).filter(ImageFilter.UnsharpMask(radius=2,percent=150,threshold=1))
    sharp=rgb.convert('RGBA'); sharp.putalpha(a)
    y_off=round(baseline-all_rows[src_idx]['bbox'][3]*scale)
    cell=Image.new('RGBA',(384,384),(0,0,0,0)); cell.alpha_composite(sharp,(x_off,y_off)); cells.append(cell)
    cell.save(FRAMES/f'frame_{idx:02d}_source{src_idx:03d}.png')
    alpha=np.array(cell)[:,:,3]; x0,y0,x1,y1=bbox(alpha); margins=[x0,y0,383-x1,383-y1]
    ys,xs=np.where(alpha>10); anchor=(float(xs.mean()),float(ys.mean()))
    step=None if prev is None else float(np.hypot(anchor[0]-prev[0],anchor[1]-prev[1])); prev=anchor
    qc.append(dict(atlas_frame=idx,source_frame=src_idx,source_margins_LTRB=all_rows[src_idx]['margins'],
        source_bbox=all_rows[src_idx]['bbox'],atlas_margins_LTRB=margins,atlas_bbox=[x0,y0,x1,y1],
        content_height_px=y1-y0+1,content_width_px=x1-x0+1,
        content_centroid=[round(anchor[0],2),round(anchor[1],2)],
        centroid_step_px=None if step is None else round(step,2)))
    print(idx,src_idx,'atlas_margins',margins,'h',y1-y0+1,'w',x1-x0+1,'step',step)

atlas=Image.new('RGBA',(6144,384),(0,0,0,0))
for i,c in enumerate(cells): atlas.alpha_composite(c,(i*384,0))
atlas_path=ATLAS_DIR/'atlas-death-6144x384.png'; atlas.save(atlas_path)
try: q=atlas.quantize(colors=256,method=Image.Quantize.FASTOCTREE)
except Exception: q=atlas.convert('P',palette=Image.Palette.ADAPTIVE,colors=256)
q.save(ATLAS_DIR/'atlas-death-6144x384-quantized.png')

gif=[]
for c in cells:
    bg=Image.new('RGBA',(384,384),(255,0,255,255)); bg.alpha_composite(c)
    gif.append(bg.convert('P',palette=Image.Palette.ADAPTIVE,colors=256))
gif_path=ATLAS_DIR/'preview-death-16f-140ms.gif'
gif[0].save(gif_path,save_all=True,append_images=gif[1:],duration=140,loop=0)

sheet=Image.new('RGB',(1440,1520),(255,0,255)); draw=ImageDraw.Draw(sheet)
for i,src_idx in enumerate(selected):
    im=Image.open(paths[src_idx]).convert('RGB').resize((360,360),Image.LANCZOS)
    x=(i%4)*360; y=(i//4)*380; sheet.paste(im,(x,y+20))
    draw.rectangle([x,y,x+150,y+20],fill=(0,0,0)); draw.text((x+4,y+4),f'{i+1}/16 src {src_idx}',fill=(255,255,255))
sheet_path=QC_DIR/'contact-sheet-selected16.jpg'; sheet.save(sheet_path,quality=92)
prev=Image.new('RGBA',(6144,384),(40,40,40,255)); prev.alpha_composite(atlas)
prev.resize((3072,192),Image.LANCZOS).convert('RGB').save(QC_DIR/'atlas-preview-dark.jpg',quality=92)

with open(QC_DIR/'qc.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['圖集格號','來源格號','來源左邊距','來源上邊距','來源右邊距','來源下邊距','圖集左邊距','圖集上邊距','圖集右邊距','圖集下邊距','內容寬px','內容高px','內容重心x','內容重心y','重心步移px'])
    for r in qc: w.writerow([r['atlas_frame'],r['source_frame'],*r['source_margins_LTRB'],*r['atlas_margins_LTRB'],r['content_width_px'],r['content_height_px'],*r['content_centroid'],r['centroid_step_px']])
atlas_mins=[min(r['atlas_margins_LTRB'][k] for r in qc) for k in range(4)]
summary=dict(character='影豹馴獸師',action='death 短刀版',video='source/elf-panther-tamer-death-take1-selected.mp4',
 source_frames=96,source_size=[720,720],fps=24,duration_sec=4.0,audio=None,
 all96_min_margins_LTRB=mins,selected_source_frames=selected,selected_global_bbox=[gx0,gy0,gx1,gy1],
 scale=scale,x_offset=x_off,baseline_y=baseline,atlas_size=[6144,384],cell_size=[384,384],frames=16,
 ms_per_frame=140,total_ms=2240,loop=False,atlas16_min_margins_LTRB=atlas_mins,rows=qc)
(QC_DIR/'qc.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print('atlas16_min_margins',atlas_mins)

atlas_b64=base64.b64encode(atlas_path.read_bytes()).decode()
sheet_b64=base64.b64encode(sheet_path.read_bytes()).decode()
gif_b64=base64.b64encode(gif_path.read_bytes()).decode()
html=f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>影豹馴獸師 death 短刀版 16格展示</title>
<style>body{{font-family:system-ui,sans-serif;background:#1d1d22;color:#eee;text-align:center;margin:24px}}
#stage{{width:min(88vw,512px);aspect-ratio:1;margin:16px auto;overflow:hidden;position:relative;background:repeating-conic-gradient(#45454d 0 25%,#33333a 0 50%) 0 0/32px 32px;border:1px solid #555}}
#sprite{{position:absolute;left:0;top:0;height:100%;width:1600%;max-width:none}}
button{{margin:4px;padding:8px 14px;border-radius:8px;border:1px solid #777;background:#2c2c33;color:#eee;cursor:pointer}}
img.wide{{max-width:min(96vw,1100px);width:100%}} .spec{{color:#cfcfd6;line-height:1.7}}</style></head>
<body><h1>影豹馴獸師 death 短刀版</h1>
<p class="spec">16格 · 140ms/格 · 總長2.24秒 · 圖集6144×384（每格384×384）· 不循環，停在第16格<br>
踉蹌捂胸 → 短刀掉落留地（不換手）→ 向右倒地俯臥靜止，不消散</p>
<div id="stage"><img id="sprite" alt="影豹馴獸師 death 圖集" src="data:image/png;base64,{atlas_b64}"></div>
<div id="label">1 / 16</div>
<div><button onclick="prev()">上一格</button><button onclick="play()">播放</button><button onclick="pause()">暫停</button>
<button onclick="replay()">重新播放</button><button onclick="next()">下一格</button></div>
<div><button onclick="bg('checker')">棋盤底</button><button onclick="bg('magenta')">洋紅底</button><button onclick="bg('dark')">深色底</button></div>
<h2>GIF 預覽（140ms/格）</h2><img alt="death GIF 預覽" style="width:min(88vw,384px)" src="data:image/gif;base64,{gif_b64}">
<h2>16格連續圖</h2><img class="wide" alt="16格連續圖" src="data:image/jpeg;base64,{sheet_b64}">
<p class="spec">QC：來源96格最小邊距 左{mins[0]} / 上{mins[1]} / 右{mins[2]} / 下{mins[3]} px，無碰邊；
圖集16格最小邊距 左{atlas_mins[0]} / 上{atlas_mins[1]} / 右{atlas_mins[2]} / 下{atlas_mins[3]} px（下邊距為地面基準線設計值）。</p>
<script>let f=0,timer=null;const img=document.getElementById('sprite'),label=document.getElementById('label'),stage=document.getElementById('stage');
function show(){{img.style.transform=`translateX(${{-f*6.25}}%)`;label.textContent=(f+1)+' / 16';}}
function pause(){{if(timer)clearInterval(timer);timer=null;}}
function play(){{pause();if(f>=15)f=0;show();timer=setInterval(()=>{{if(f>=15){{pause();return;}}f++;show();if(f>=15)pause();}},140);}}
function replay(){{f=0;show();play();}}function prev(){{pause();f=Math.max(0,f-1);show();}}function next(){{pause();f=Math.min(15,f+1);show();}}
function bg(m){{stage.style.background=m==='magenta'?'#ff00ff':m==='dark'?'#28282e':'repeating-conic-gradient(#45454d 0 25%,#33333a 0 50%) 0 0/32px 32px';}}
show();play();</script></body></html>'''
(ROOT/'showcase-elf-panther-tamer-death.html').write_text(html,encoding='utf-8')
print('done')
