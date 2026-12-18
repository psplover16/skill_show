#!/usr/bin/env python3
"""衛士修正3: 投擲第4格以第5格完整身體為底+手臂上旋; 岩盾格擋整支重生12格每格錘盾都在。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
ROOT=os.path.join(os.path.dirname(__file__),'..'); BASE=os.path.join(ROOT,'families/lava/lava-guardian')
mon=json.load(open(os.path.join(BASE,'monster.json')))
def load(k):
 a=mon['actions'][k]; return Image.open(io.BytesIO(base64.b64decode(open(os.path.join(BASE,a['atlas']+'.b64')).read()))).convert('RGBA')
def save(name,im):
 q=im.quantize(colors=256,method=Image.FASTOCTREE); buf=io.BytesIO(); q.save(buf,'PNG',optimize=True)
 open(os.path.join(BASE,name+'.b64'),'w').write(base64.b64encode(buf.getvalue()).decode())
def frames(im,n):
 fw=im.width//n; return [im.crop((i*fw,0,(i+1)*fw,384)) for i in range(n)],fw
def join(fs):
 out=Image.new('RGBA',(fs[0].width*len(fs),384),(0,0,0,0))
 for i,f in enumerate(fs): out.alpha_composite(f,(i*f.width,0))
 return out
# 1 投擲第4格: 第5格完整身體為底
def fix_frame4(fs):
 base=fs[4].copy()
 mask=Image.new('L',(384,384),0); ImageDraw.Draw(mask).polygon([(208,200),(384,195),(384,285),(212,272)],fill=255)
 base.paste(Image.new('RGBA',(384,384),(0,0,0,0)),(0,0),mask)
 arm=Image.new('RGBA',(384,384),(0,0,0,0)); arm.paste(fs[4],(0,0),mask)
 base.alpha_composite(arm.rotate(15,center=(208,240),resample=Image.BICUBIC)); return base
for key in ['attack','attack-combined']:
 a=mon['actions'][key]; fs,fw=frames(load(key),a['frames'])
 if fw==384: fs[3]=fix_frame4(fs)
 else:
  left=fix_frame4([f.crop((0,0,384,384)) for f in fs])
  fs[3].paste(Image.new('RGBA',(384,384),(0,0,0,0)),(0,0)); fs[3].alpha_composite(left,(0,0))
 save(a['atlas'],join(fs)); print(key,'第4格完整身體+手臂上旋15度')
# 2 格擋重生圖處理
src=Image.open('/tmp/guardian-block/media-generation-create-a-2d-game-sprite-sheet-0-04b661a4-c2b9-4c37-8c49-097df8b066a3.webp').convert('RGB')
arr=np.asarray(src).astype(np.int32)
dist=np.sqrt(((arr-np.array([255,0,255]))**2).sum(axis=2))
alpha=np.clip((dist-90)/70*255,0,255).astype(np.uint8)
rgb=np.asarray(src).astype(np.int32); g=rgb[:,:,1]
spill=(np.minimum(rgb[:,:,0],rgb[:,:,2])>g+25)
rgb[:,:,0]=np.where(spill,g+25,rgb[:,:,0]); rgb[:,:,2]=np.where(spill,g+25,rgb[:,:,2])
rgba=np.dstack([rgb,alpha]).astype(np.uint8)
lab,n=ndimage.label(alpha>40)
objs=ndimage.find_objects(lab); comps=[]
for i,sl in enumerate(objs,1):
 area=(lab[sl]==i).sum()
 if area<300: continue
 cy=(sl[0].start+sl[0].stop)/2; cx=(sl[1].start+sl[1].stop)/2
 comps.append((i,sl,area,cx,cy))
print('components',len(comps))
cells={}
for i,sl,area,cx,cy in comps:
 col=min(5,int(cx/(src.width/6))); row=min(1,int(cy/(src.height/2)))
 cells.setdefault((row,col),[]).append((i,sl))
assert len(cells)==12, cells.keys()
sprites=[]
for row in range(2):
 for col in range(6):
  parts=cells[(row,col)]
  y0=min(s[1][0].start for s in parts); y1=max(s[1][0].stop for s in parts)
  x0=min(s[1][1].start for s in parts); x1=max(s[1][1].stop for s in parts)
  crop=rgba[y0:y1,x0:x1].copy()
  keep=np.isin(lab[y0:y1,x0:x1],[s[0] for s in parts])
  crop[~keep,3]=0
  sprites.append((Image.fromarray(crop,'RGBA'),x0-col*src.width/6,y1-(row+1)*src.height/2))
hs=[s[0].height for s in sprites]; print('src heights',hs,'widths',[s[0].width for s in sprites])
scale=172/max(hs); print('scale',scale)
out=[]
for im,dx,db in sprites:
 nw,nh=round(im.width*scale),round(im.height*scale)
 r=im.resize((nw,nh),Image.LANCZOS)
 cell=Image.new('RGBA',(384,384),(0,0,0,0))
 # 身體錨點: 內容左緣對齊idle左145附近,底375; dx保留格內相對位移*scale
 x=253-nw; y=375-nh
 cell.alpha_composite(r,(x,y)); out.append(cell)
 print('bbox',cell.getchannel('A').getbbox())
a=mon['actions']['skill-block']
old=a['atlas']; a['atlas']='atlas-skill-block-4608x384.png'; a['frames']=12; a['durationSec']=1.68
a['phases']=['岩盾格擋']*12
if old!=a['atlas'] and os.path.exists(os.path.join(BASE,old+'.b64')): os.remove(os.path.join(BASE,old+'.b64'))
save(a['atlas'],join(out)); print('skill-block重生12格')
mon['notes']=mon.get('notes','')+' 2026-12-19 Lin修正3:投擲第4格身體缺陷修復(完整身體+手臂上旋,手高介於3/5,錘一致);岩盾格擋整支重生12格,每格盾錘都在,身體不移動質心對齊。'
json.dump(mon,open(os.path.join(BASE,'monster.json'),'w'),ensure_ascii=False,indent=2)
prev=os.path.join(BASE,'preview'); os.makedirs(prev,exist_ok=True)
for k,act in mon['actions'].items():
 fs,fw=frames(load(k),act['frames']); dur=int(act['durationSec']*1000/act['frames'])
 fs[0].save(os.path.join(prev,k+'.gif'),save_all=True,append_images=fs[1:],duration=dur,loop=0,disposal=2)
for key in ['attack','attack-combined','skill-block']:
 im=load(key); half=im.resize((im.width//2,192),Image.LANCZOS); buf=io.BytesIO(); half.save(buf,'WEBP',quality=90)
 uri='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
 pat=re.compile(r'(\"lava-lava-guardian-'+key+r'\": \")[^\"]+(\")')
 for path in sorted(glob.glob(os.path.join(ROOT,'assets/friend-lava-*.js'))):
  s=open(path).read(); s2=pat.sub(lambda m:m.group(1)+uri+m.group(2),s)
  if s2!=s: open(path,'w').write(s2); print('assets',key,os.path.basename(path))
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',22)
font_t=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',26)
for idx,key in [(1,'attack'),(4,'skill-block')]:
 act=mon['actions'][key]; fs,fw=frames(load(key),act['frames']); cols=4; rows=(len(fs)+cols-1)//cols
 sheet=Image.new('RGB',(cols*384,50+rows*424),(35,38,48)); d=ImageDraw.Draw(sheet)
 d.text((16,10),act['name'],font=font_t,fill=(255,220,0))
 for i,f in enumerate(fs):
  x,y=(i%cols)*384,50+(i//cols)*424; sheet.paste(f,(x,y),f); d.text((x+160,y+392),f'第{i+1}格',font=font,fill=(255,220,0))
 outp=os.path.expanduser(f'~/workspace/your_files/lava-guardian-frames-v4-{idx}.jpg'); sheet.save(outp,quality=90); print(outp)
actions=[]
for k,act in mon['actions'].items():
 atlas=load(k); img=atlas.resize((atlas.width//2,192),Image.LANCZOS); buf=io.BytesIO(); img.save(buf,'WEBP',quality=85)
 actions.append(dict(key=k,label=act['name'],frames=act['frames'],fw=img.width//act['frames'],dur=act['durationSec'],src='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()))
for act in actions:
 im=Image.open(io.BytesIO(base64.b64decode(act['src'].split(',',1)[1]))); im.load()
 assert im.width==act['fw']*act['frames'] and im.height==192,act['key']
print('展示驗證',len(actions),'招')
tmpl=open(os.path.expanduser('~/workspace/your_files/lava-check-05-v5.html')).read()
data=[dict(name=mon['name'],tier='中等',points=mon['points'],actions=actions)]
html=re.sub(r'const DATA=.*?;const app','const DATA='+json.dumps(data,ensure_ascii=False)+';const app',tmpl,flags=re.S)
outp=os.path.expanduser('~/workspace/your_files/lava-check-05-v6.html'); open(outp,'w').write(html)
print(outp,os.path.getsize(outp)//1024,'KB')
