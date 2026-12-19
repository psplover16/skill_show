#!/usr/bin/env python3
"""吞噬者移動B(未選)雙拳猩猩式16格重作v2照Lin完整prompt(2026-12-19 Lin):手撐地輔助移動,
每格頭/巨口/腳尖朝畫面右側,逐格完整prompt生成4x4連續圖。
整支單一倍率(中位高212對齊其他動作),身體核心錨點x=192,底374。"""
import base64,importlib.util,io,json,os,statistics
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage
ROOT=os.path.join(os.path.dirname(__file__),'..')
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
bv=load('bv',os.path.join(ROOT,'tools/build-void.py'))
split=load('split',os.path.join(ROOT,'tools/split-void-hd-showcase.py'))
D=os.path.join(ROOT,'families/void/void-devourer');YF=os.path.expanduser('~/workspace/your_files')
GEN=os.path.expanduser('~/workspace/imagine_media/media-generation-use-the-first-image-as-the-exa-0-f99cefd0-0b06-47b7-ab4e-abde6e6b6502.webp')
img=bv.chroma(GEN);W,H=img.size;cols=rows=4;cw,ch=W/cols,H/rows
alpha=np.asarray(img)[...,3];lab,cnt=ndimage.label(alpha>30);comps=[]
for i in range(1,cnt+1):
 ys,xs=np.where(lab==i)
 if len(xs)<60:continue
 comps.append(dict(id=i,area=len(xs),cx=xs.mean(),cy=ys.mean()))
def cell_of(c):return min(rows-1,int(c['cy']//ch))*cols+min(cols-1,max(0,int(c['cx']//cw)))
arr=np.asarray(img).copy();raw=[]
for idx in range(16):
 ids=[c['id'] for c in comps if cell_of(c)==idx]
 assert ids,idx
 mask=np.isin(lab,ids);ys,xs=np.where(mask)
 x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
 crop=arr[y0:y1,x0:x1].copy();crop[~mask[y0:y1,x0:x1],3]=0
 raw.append(Image.fromarray(crop,'RGBA'))
hs=[f.height for f in raw];ws=[f.width for f in raw]
scale=212/statistics.median(hs)
# 邊距>=40:最大寬縮放後須<=304,必要時整支再縮
scale=min(scale,304/max(ws))
out=[bv.place(f,scale,'ground') for f in raw]
# 寬格(舉拳)邊距<40整格左移補足,不縮放
for i,f in enumerate(out):
 bb=f.split()[3].getbbox();right=384-bb[2]
 if right<40:
  dx=right-40;c=Image.new('RGBA',(384,384));c.alpha_composite(f,(dx,0));out[i]=c;print('shift',i+1,dx)
print('raw h',hs,'w',ws,'scale',round(scale,4))
print('placed heights',[f.split()[3].getbbox()[3]-f.split()[3].getbbox()[1] for f in out])
print('margins',bv.margins(out))
assert min(bv.margins(out))>=25
mj=json.load(open(os.path.join(D,'monster.json')));a=mj['actions']['move-b']
old=a['atlas'];png=bv.save_atlas(out,D,'move-b');bv.save_gif(out,D,'move-b',1.6)
if png!=old and os.path.exists(os.path.join(D,old+'.b64')):os.remove(os.path.join(D,old+'.b64'))
a['atlas']=png;a['frames']=16;a['durationSec']=1.6;a['phases']=[a['name']]*16
note='移動B(未選)2026-12-19雙拳猩猩式16格重作v2照Lin完整prompt:雙手握拳拳頭指節撐地輔助移動,每格頭/巨口/腳尖朝畫面右側,整支單一倍率中位高212,身體錨點x=192底374,秒數1.6。'
if '雙拳猩猩式16格重作v2照Lin完整prompt' not in mj['notes']:mj['notes']+=note
json.dump(mj,open(os.path.join(D,'monster.json'),'w'),ensure_ascii=False,indent=2)
print('atlas',old,'->',png)
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',22)
sheet=Image.new('RGB',(4*384,4*424),(24,20,40));dr=ImageDraw.Draw(sheet)
for i,f in enumerate(out):
 x,y=(i%4)*384,(i//4)*424;sheet.paste(f,(x,y+40),f)
 dr.text((x+10,y+6),f'移動B（未選）雙拳猩猩式 第{i+1}格',font=font,fill=(255,255,255))
sheet.save(f'{YF}/void-devourer-move-b-frames-v6.jpg',quality=88)
atlas=Image.new('RGBA',(384*16,384))
for i,f in enumerate(out):atlas.alpha_composite(f,(i*384,0))
buf=io.BytesIO();atlas.save(buf,'WEBP',quality=42)
src64='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
for p in (1,2,3):
 html=open(f'{YF}/void-check-09-v10-hd-p{p}.html').read();monster=split.parse_data(html)[0];hit=0
 for act in monster['actions']:
  if act['label']==a['name']:act['src']=src64;act['frames']=16;act['dur']=1.6;hit+=1
 rendered=split.render(monster,f'虛空展示・虛空吞噬者 第{p}頁')
 path=f'{YF}/void-check-09-v11-hd-p{p}.html';open(path,'w').write(rendered)
 print(path,len(rendered.encode()),'replaced',hit)
