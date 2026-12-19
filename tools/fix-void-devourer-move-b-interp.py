#!/usr/bin/env python3
"""吞噬者移動B(未選)5/6/7中間插過渡格(2026-12-19 Lin):不完整重作,
只生成5->6、6->7兩張中間姿勢穿插,7->9格,總秒數維持1.1。
生成源圖偏紫,去背後色調校正貼近鄰格靛紫。一次性變換,重跑前需還原圖集。"""
import base64,importlib.util,io,json,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.join(os.path.dirname(__file__),'..')
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
bv=load('bv',os.path.join(ROOT,'tools/build-void.py'))
split=load('split',os.path.join(ROOT,'tools/split-void-hd-showcase.py'))
D=os.path.join(ROOT,'families/void/void-devourer');YF=os.path.expanduser('~/workspace/your_files')
GEN=os.path.expanduser('~/workspace/imagine_media/media-generation-the-reference-image-shows-thre-0-3fe0598b-7b6e-4fe2-b0f9-1722621f335b.webp')
mj=json.load(open(os.path.join(D,'monster.json')));a=mj['actions']['move-b'];assert a['frames']==7,a
im=Image.open(io.BytesIO(base64.b64decode(open(os.path.join(D,a['atlas']+'.b64')).read()))).convert('RGBA')
fs=[im.crop((i*384,0,(i+1)*384,384)) for i in range(7)]
def key(im):
 arr=np.asarray(im).astype(np.float32)
 d=np.sqrt(((arr-np.array([255,0,255]))**2).sum(2))
 alpha=np.clip((d-60)/120,0,1)
 r,g,b=arr[...,0],arr[...,1],arr[...,2]
 excess=np.clip(np.minimum(r,b)-g,0,None)*0.7
 out=np.dstack([np.clip(r-excess,0,255),g,np.clip(b-excess*0.35,0,255),alpha*255]).astype(np.uint8)
 return Image.fromarray(out,'RGBA')
def recolor(im):
 arr=np.asarray(im).astype(np.float32);al=arr[...,3]
 hsv=np.asarray(Image.fromarray(arr[...,:3].astype(np.uint8)).convert('HSV')).astype(np.float32)
 h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
 h=np.where((h>175)&(h<225),h-13,h);s=s*0.72;v=v*0.78
 out=np.asarray(Image.fromarray(np.dstack([h%256,s,v]).astype(np.uint8),'HSV').convert('RGB')).astype(np.float32)
 return Image.fromarray(np.dstack([out,al]).astype(np.uint8),'RGBA')
def fit(h,target_h,center_x):
 bb=h.getchannel('A').getbbox();c=h.crop(bb);s=target_h/c.height
 c=c.resize((round(c.width*s),target_h),Image.LANCZOS)
 canvas=Image.new('RGBA',(384,384));canvas.alpha_composite(c,(round(center_x-c.width/2),374-target_h));return canvas
src=Image.open(GEN).convert('RGB')
t1=recolor(fit(key(src.crop((0,0,768,768))),206,200))
t2=recolor(fit(key(src.crop((768,0,1536,768))),211,191))
labels=['原第1格','原第2格','原第3格','原第4格','原第5格','新增5→6過渡','原第6格','新增6→7過渡','原第7格']
out=[fs[0],fs[1],fs[2],fs[3],fs[4],t1,fs[5],t2,fs[6]]
old=a['atlas'];png=bv.save_atlas(out,D,'move-b');bv.save_gif(out,D,'move-b',1.1)
if png!=old and os.path.exists(os.path.join(D,old+'.b64')):os.remove(os.path.join(D,old+'.b64'))
a['atlas']=png;a['frames']=9;a['durationSec']=1.1;a['phases']=[a['name']]*9
note='移動B(未選)2026-12-19於5/6/7中間插2張生成過渡格:7->9格[1,2,3,4,5,5→6,6,6→7,7],總秒數維持1.1,不完整重作。'
if '插2張生成過渡格' not in mj['notes']:mj['notes']+=note
json.dump(mj,open(os.path.join(D,'monster.json'),'w'),ensure_ascii=False,indent=2)
print('atlas',old,'->',png,'frames 7->9')
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',22)
sheet=Image.new('RGB',(5*384,2*424),(24,20,40));dr=ImageDraw.Draw(sheet)
for i,(lab,f) in enumerate(zip(labels,out)):
 x,y=(i%5)*384,(i//5)*424;sheet.paste(f,(x,y+40),f)
 dr.text((x+10,y+6),f"移動B（未選）{lab}→新第{i+1}格",font=font,fill=(255,255,0) if '新增' in lab else (255,255,255))
sheet.save(f'{YF}/void-devourer-move-b-frames-v3.jpg',quality=88)
atlas=Image.new('RGBA',(384*9,384))
for i,f in enumerate(out):atlas.alpha_composite(f,(i*384,0))
buf=io.BytesIO();atlas.save(buf,'WEBP',quality=78)
src64='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
for p in (1,2,3):
 html=open(f'{YF}/void-check-09-v7-hd-p{p}.html').read();monster=split.parse_data(html)[0];hit=0
 for act in monster['actions']:
  if act['label']==a['name']:act['src']=src64;act['frames']=9;act['dur']=1.1;hit+=1
 rendered=split.render(monster,f'虛空展示・虛空吞噬者 第{p}頁')
 path=f'{YF}/void-check-09-v8-hd-p{p}.html';open(path,'w').write(rendered)
 print(path,len(rendered.encode()),'replaced',hit)
