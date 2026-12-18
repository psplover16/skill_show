#!/usr/bin/env python3
"""衛士修正4: 投擲第4格拿第5格身體修復(身體像素與第5格左側完全一致,只抬前臂+錘)。"""
import base64, glob, io, json, os, re
from PIL import Image, ImageDraw, ImageFont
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
def hand_y(f):
 # 手+錘區 x>265 的 alpha 質心 y
 import numpy as np
 a=np.asarray(f)[:,:,3].astype(float); a[:,:220]=0; a[285:,:]=0
 ys=np.arange(384)[:,None]
 return float((a*ys).sum()/a.sum())
def fix_frame4(fs):
 f5=fs[4]; cutx=232
 base=f5.copy()  # 身體完整取第5格
 mask=Image.new('L',(384,384),0)
 ImageDraw.Draw(mask).polygon([(cutx,228),(384,228),(384,285),(cutx,272)],fill=255)
 base.paste(Image.new('RGBA',(384,384),(0,0,0,0)),(0,0),mask)  # 只擦前臂+錘,身體不動
 arm=Image.new('RGBA',(384,384),(0,0,0,0)); arm.paste(f5,(0,0),mask)
 base.alpha_composite(arm.rotate(15,center=(cutx,248),resample=Image.BICUBIC))
 return base
for key in ['attack','attack-combined']:
 a=mon['actions'][key]; fs,fw=frames(load(key),a['frames'])
 if fw==384:
  new4=fix_frame4(fs)
  print('手高質心 第3/新4/第5格',round(hand_y(fs[2]),1),round(hand_y(new4),1),round(hand_y(fs[4]),1))
  assert hand_y(fs[2])<hand_y(new4)<hand_y(fs[4])
  # 身體左側(x<232)與第5格逐像素一致
  import numpy as np; d=(np.asarray(new4)[:,:232]!=np.asarray(fs[4])[:,:232]).any(axis=2); print('身體區差異像素',int(d.sum()),'x範圍',np.where(d.any(axis=0))[0][[0,-1]] if d.any() else None); assert d[:,:220].sum()==0
  print('身體左側與第5格像素完全一致; bbox',new4.getchannel('A').getbbox())
  fs[3]=new4
 else:
  left=fix_frame4([f.crop((0,0,384,384)) for f in fs])
  fs[3].paste(Image.new('RGBA',(384,384),(0,0,0,0)),(0,0)); fs[3].alpha_composite(left,(0,0))
 save(a['atlas'],join(fs)); print(key,'第4格第5格身體修復')
mon['notes']=mon.get('notes','')+' 2026-12-19 Lin修正4:投擲第4格拿第5格身體修復(身體與第5格一致,只抬前臂+錘,手高介於3/5,錘一致)。'
json.dump(mon,open(os.path.join(BASE,'monster.json'),'w'),ensure_ascii=False,indent=2)
prev=os.path.join(BASE,'preview'); os.makedirs(prev,exist_ok=True)
for k,act in mon['actions'].items():
 fs,fw=frames(load(k),act['frames']); dur=int(act['durationSec']*1000/act['frames'])
 fs[0].save(os.path.join(prev,k+'.gif'),save_all=True,append_images=fs[1:],duration=dur,loop=0,disposal=2)
for key in ['attack','attack-combined']:
 im=load(key); half=im.resize((im.width//2,192),Image.LANCZOS); buf=io.BytesIO(); half.save(buf,'WEBP',quality=90)
 uri='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
 pat=re.compile(r'(\"lava-lava-guardian-'+key+r'\": \")[^\"]+(\")')
 for path in sorted(glob.glob(os.path.join(ROOT,'assets/friend-lava-*.js'))):
  s=open(path).read(); s2=pat.sub(lambda m:m.group(1)+uri+m.group(2),s)
  if s2!=s: open(path,'w').write(s2); print('assets',key,os.path.basename(path))
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',22)
font_t=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',26)
act=mon['actions']['attack']; fs,fw=frames(load('attack'),act['frames'])
sheet=Image.new('RGB',(4*384,50+2*424),(35,38,48)); d=ImageDraw.Draw(sheet)
d.text((16,10),act['name'],font=font_t,fill=(255,220,0))
for i,f in enumerate(fs):
 x,y=(i%4)*384,50+(i//4)*424; sheet.paste(f,(x,y),f); d.text((x+160,y+392),f'第{i+1}格',font=font,fill=(255,220,0))
outp=os.path.expanduser('~/workspace/your_files/lava-guardian-frames-v5-1.jpg'); sheet.save(outp,quality=90); print(outp)
actions=[]
for k,act in mon['actions'].items():
 atlas=load(k); img=atlas.resize((atlas.width//2,192),Image.LANCZOS); buf=io.BytesIO(); img.save(buf,'WEBP',quality=85)
 actions.append(dict(key=k,label=act['name'],frames=act['frames'],fw=img.width//act['frames'],dur=act['durationSec'],src='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()))
for act in actions:
 im=Image.open(io.BytesIO(base64.b64decode(act['src'].split(',',1)[1]))); im.load()
 assert im.width==act['fw']*act['frames'] and im.height==192,act['key']
print('展示驗證',len(actions),'招')
tmpl=open(os.path.expanduser('~/workspace/your_files/lava-check-05-v6.html')).read()
data=[dict(name=mon['name'],tier='中等',points=mon['points'],actions=actions)]
html=re.sub(r'const DATA=.*?;const app','const DATA='+json.dumps(data,ensure_ascii=False)+';const app',tmpl,flags=re.S)
outp=os.path.expanduser('~/workspace/your_files/lava-check-05-v7.html'); open(outp,'w').write(html)
print(outp,os.path.getsize(outp)//1024,'KB')
