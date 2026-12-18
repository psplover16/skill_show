#!/usr/bin/env python3
"""衛士修正5: 岩盾格擋照流程重生(盾原位>逐漸舉起>胸口>閃光>回原位);
熔核連擲改普攻熔岩塊投擲高速連發三次(普攻8格x3=24格,總秒數同普攻1.26)。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
ROOT=os.path.join(os.path.dirname(__file__),'..'); BASE=os.path.join(ROOT,'families/lava/lava-guardian')
mon=json.load(open(os.path.join(BASE,'monster.json')))
SRC='/tmp/lava-guardian-block/media-generation-create-one-sprite-sheet-image-0-3fd6a2a5-278a-45e8-97c5-a9d7147e22b3.webp'
def load(k):
 a=mon['actions'][k]; return Image.open(io.BytesIO(base64.b64decode(open(os.path.join(BASE,a['atlas']+'.b64')).read()))).convert('RGBA')
def save(name,im):
 q=im.quantize(colors=256,method=Image.FASTOCTREE); buf=io.BytesIO(); q.save(buf,'PNG',optimize=True)
 open(os.path.join(BASE,name+'.b64'),'w').write(base64.b64encode(buf.getvalue()).decode())
def frames(im,n):
 fw=im.width//n; return [im.crop((i*fw,0,(i+1)*fw,im.height)) for i in range(n)],fw
def join(fs):
 out=Image.new('RGBA',(fs[0].width*len(fs),fs[0].height),(0,0,0,0))
 for i,f in enumerate(fs): out.alpha_composite(f,(i*f.width,0))
 return out

# --- 岩盾格擋: 洋紅去背 + 連通元件歸格 ---
im=Image.open(SRC).convert('RGB'); W,H=im.size; arr=np.asarray(im).astype(np.int32)
dist=np.sqrt(((arr-np.array([255,0,255]))**2).sum(axis=2))
alpha=np.clip((dist-90)/70*255,0,255).astype(np.uint8)  # int32/float,避免int16溢位
rgb=np.asarray(im).astype(np.int32)
# 去洋紅邊: R/B 同時高於 G 的像素壓低 R/B
excess=np.minimum(rgb[:,:,0],rgb[:,:,2])-rgb[:,:,1]
spill=np.clip(excess-20,0,None)
rgb[:,:,0]-=spill; rgb[:,:,2]-=spill
rgba=np.dstack([np.clip(rgb,0,255),alpha]).astype(np.uint8)
mask=alpha>16
lab,n=ndimage.label(mask)
objs=ndimage.find_objects(lab)
cells={}
for i,sl in enumerate(objs,1):
 area=int((lab[sl]==i).sum())
 if area<500: continue
 cy=(sl[0].start+sl[0].stop)/2; cx=(sl[1].start+sl[1].stop)/2
 col=min(5,int(cx/(W/6))); row=min(1,int(cy/(H/2))); idx=row*6+col
 cells.setdefault(idx,[]).append(i)
assert len(cells)==12, sorted(cells)
raw=[]
for idx in range(12):
 m=np.isin(lab,cells[idx])
 ys,xs=np.where(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
 crop=rgba[y0:y1,x0:x1].copy(); crop[~m[y0:y1,x0:x1],3]=0
 raw.append(Image.fromarray(crop,'RGBA'))
 print('格',idx+1,'原始尺寸',crop.shape[1],'x',crop.shape[0])
idle1=frames(load('idle'),8)[0][0]; ib=idle1.getchannel('A').getbbox()
target_h=ib[3]-ib[1]; right_x=ib[2]; bottom_y=ib[3]
med_h=float(np.median([f.height for f in raw])); scale=target_h/med_h
print('idle bbox',ib,'目標高',target_h,'中位高',med_h,'共用倍率',round(scale,4))
block=[]
for f in raw:
 nf=f.resize((max(1,round(f.width*scale)),max(1,round(f.height*scale))),Image.LANCZOS)
 canvas=Image.new('RGBA',(384,384),(0,0,0,0))
 canvas.alpha_composite(nf,(right_x-nf.width,bottom_y-nf.height))  # 錘右緣+底對齊idle,身體不移動
 block.append(canvas)
for i,f in enumerate(block):
 b=f.getchannel('A').getbbox(); margins=(b[0],384-b[2],b[1],384-b[3])
 print('格',i+1,'bbox',b,'邊距',margins); assert min(margins[0],margins[1],margins[2])>=40 and b[3]==376
save(mon['actions']['skill-block']['atlas'],join(block))

# --- 熔核連擲: 普攻動作連發三次 ---
for key,src in [('skill-barrage','attack'),('skill-barrage-combined','attack-combined')]:
 a=mon['actions'][key]; sfs,fw=frames(load(src),mon['actions'][src]['frames'])
 new=sfs*3; old=a['atlas']
 a['frames']=len(new); a['durationSec']=mon['actions'][src]['durationSec']
 a['atlas']=re.sub(r'-\d+x384\.png',f"-{fw*len(new)}x384.png",old)
 a['phases']=[f"熔核連擲第{r+1}發" for r in range(3) for _ in sfs]
 save(a['atlas'],join(new))
 if a['atlas']!=old and os.path.exists(os.path.join(BASE,old+'.b64')):
  os.remove(os.path.join(BASE,old+'.b64')); print('移除舊圖集',old)
 print(key,'普攻連發三次',len(new),'格',a['durationSec'],'秒',a['atlas'])
mon['actions']['skill-barrage']['name']='技能 熔核連擲（普攻高速連發三次）'
mon['actions']['skill-barrage-combined']['name']='技能 熔核連擲（組合預覽，普攻連發三次）'
if 'Lin修正5' not in mon.get('notes',''):
 mon['notes']=mon.get('notes','')+' 2026-12-19 Lin修正5:岩盾格擋照流程重生(盾原位>逐漸舉起>舉到胸口>盾閃光>閃光消失盾逐漸回原位,錘每格都在,身體不移動質心對齊);熔核連擲改普攻熔岩塊投擲高速連發三次(8格x3=24格,總1.26秒)。'
json.dump(mon,open(os.path.join(BASE,'monster.json'),'w'),ensure_ascii=False,indent=2)

# GIF + assets
prev=os.path.join(BASE,'preview'); os.makedirs(prev,exist_ok=True)
for k,act in mon['actions'].items():
 fs,fw=frames(load(k),act['frames']); dur=int(act['durationSec']*1000/act['frames'])
 fs[0].save(os.path.join(prev,k+'.gif'),save_all=True,append_images=fs[1:],duration=dur,loop=0,disposal=2)
for key in ['skill-block','skill-barrage','skill-barrage-combined']:
 im2=load(key); half=im2.resize((im2.width//2,192),Image.LANCZOS); buf=io.BytesIO(); half.save(buf,'WEBP',quality=90)
 uri='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
 pat=re.compile(r'("lava-lava-guardian-'+key+r'": ")[^"]+(")')
 for path in sorted(glob.glob(os.path.join(ROOT,'assets/friend-lava-*.js'))):
  s=open(path).read(); s2=pat.sub(lambda m:m.group(1)+uri+m.group(2),s)
  if s2!=s: open(path,'w').write(s2); print('assets',key,os.path.basename(path))

# 逐格圖(格擋+連擲首發示意全24格太寬,連擲給12格抽樣標發次)
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',22)
font_t=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',26)
def sheet(fs,title,outp,cols=4):
 rows=(len(fs)+cols-1)//cols
 sh=Image.new('RGB',(cols*384,50+rows*424),(35,38,48)); d=ImageDraw.Draw(sh)
 d.text((16,10),title,font=font_t,fill=(255,220,0))
 for i,f in enumerate(fs):
  x,y=(i%cols)*384,50+(i//cols)*424; sh.paste(f,(x,y),f); d.text((x+160,y+392),f'第{i+1}格',font=font,fill=(255,220,0))
 sh.save(outp,quality=90); print(outp)
sheet(block,'技能 岩盾格擋（盾原位→舉到胸口→閃光→回原位）',os.path.expanduser('~/workspace/your_files/lava-guardian-block-frames-v6.jpg'))
bfs,_=frames(load('skill-barrage'),24)
sheet(bfs,'技能 熔核連擲（普攻高速連發三次，共24格）',os.path.expanduser('~/workspace/your_files/lava-guardian-barrage-frames-v6.jpg'),cols=6)

# 單頁展示 v8
actions=[]
for k,act in mon['actions'].items():
 atlas=load(k); img=atlas.resize((atlas.width//2,192),Image.LANCZOS); buf=io.BytesIO(); img.save(buf,'WEBP',quality=85)
 actions.append(dict(key=k,label=act['name'],frames=act['frames'],fw=img.width//act['frames'],dur=act['durationSec'],src='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()))
for act in actions:
 im3=Image.open(io.BytesIO(base64.b64decode(act['src'].split(',',1)[1]))); im3.load()
 assert im3.width==act['fw']*act['frames'] and im3.height==192,act['key']
print('展示驗證',len(actions),'招')
tmpl=open(os.path.expanduser('~/workspace/your_files/lava-check-05-v7.html')).read()
data=[dict(name=mon['name'],tier='中等',points=mon['points'],actions=actions)]
html=re.sub(r'const DATA=.*?;const app','const DATA='+json.dumps(data,ensure_ascii=False)+';const app',tmpl,flags=re.S)
outp=os.path.expanduser('~/workspace/your_files/lava-check-05-v8.html'); open(outp,'w').write(html)
print(outp,os.path.getsize(outp)//1024,'KB')
