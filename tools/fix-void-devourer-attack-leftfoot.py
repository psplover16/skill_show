#!/usr/bin/env python3
"""吞噬者普攻巨爪橫掃質心改怪物左腳(2026-12-19 Lin):朝畫面右,左腳=前腳(畫面右),
y>=355腳掌區間中心對齊idle中位240,逐格水平平移不縮放。一次性變換。"""
import base64,importlib.util,io,json,os,statistics
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.join(os.path.dirname(__file__),'..')
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
bv=load('bv',os.path.join(ROOT,'tools/build-void.py'))
split=load('split',os.path.join(ROOT,'tools/split-void-hd-showcase.py'))
D=os.path.join(ROOT,'families/void/void-devourer');YF=os.path.expanduser('~/workspace/your_files')
mj=json.load(open(os.path.join(D,'monster.json')))
def frames(key):
 a=mj['actions'][key];im=Image.open(io.BytesIO(base64.b64decode(open(os.path.join(D,a['atlas']+'.b64')).read()))).convert('RGBA')
 fw=im.width//a['frames'];return a,[im.crop((i*fw,0,(i+1)*fw,384)) for i in range(a['frames'])]
def leftfoot(f):
 al=np.array(f)[:,:,3]>16;cols=np.where(al[355:,:].any(0))[0];iv=[];s=p=cols[0]
 for c in cols[1:]:
  if c>p+3:iv.append((int(s),int(p)));s=c
  p=c
 iv.append((int(s),int(p)));iv=[x for x in iv if x[1]-x[0]>20]
 return sum(iv[-1])/2  # 最右大區間=前腳(怪物左腳)
_,idle=frames('idle');base=statistics.median([leftfoot(f) for f in idle])
a,fs=frames('attack');print('idle leftfoot base',base)
out=[];dxs=[]
for i,f in enumerate(fs):
 dx=round(base-leftfoot(f));dxs.append(dx)
 o=Image.new('RGBA',(384,384));o.alpha_composite(f,(dx,0));out.append(o)
 print(i+1,'foot',leftfoot(f),'dx',dx,'->',leftfoot(o),'bbox',o.split()[3].getbbox())
bv.save_atlas(out,D,'attack');bv.save_gif(out,D,'attack',a['durationSec'])
note='普攻質心2026-12-19改怪物左腳(前腳,y>=355腳掌中心對齊idle中位%.0f,逐格平移dx%s)。'%(base,dxs)
if '普攻質心2026-12-19' not in mj['notes']:mj['notes']+=note
json.dump(mj,open(os.path.join(D,'monster.json'),'w'),ensure_ascii=False,indent=2)
# 逐格圖 v2 青線=左腳基準
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',22)
sheet=Image.new('RGB',(4*384,3*424),(24,20,40));dr=ImageDraw.Draw(sheet)
for i,f in enumerate(out):
 x,y=(i%4)*384,(i//4)*424;sheet.paste(f,(x,y+40),f)
 dr.line([(x+base,y+40),(x+base,y+424)],fill=(0,255,255),width=2)
 dr.text((x+10,y+6),f"普通攻擊 巨爪橫掃 第{i+1}格",font=font,fill=(255,255,255))
sheet.save(f'{YF}/void-devourer-attack-frames-v2.jpg',quality=88)
# 高清 v6:解析 v5 只換普攻內嵌圖(不做全檔文字替換)
atlas=Image.new('RGBA',(384*len(out),384))
for i,f in enumerate(out):atlas.alpha_composite(f,(i*384,0))
buf=io.BytesIO();atlas.save(buf,'WEBP',quality=78)
src='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
for p in (1,2,3):
 html=open(f'{YF}/void-check-09-v5-hd-p{p}.html').read();monster=split.parse_data(html)[0];hit=0
 for act in monster['actions']:
  if act['label']==a['name']:act['src']=src;hit+=1
 rendered=split.render(monster,f'虛空展示・虛空吞噬者 第{p}頁')
 path=f'{YF}/void-check-09-v6-hd-p{p}.html';open(path,'w').write(rendered)
 print(path,len(rendered.encode()),'replaced',hit)
