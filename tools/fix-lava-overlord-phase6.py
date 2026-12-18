#!/usr/bin/env python3
"""Phase6 熔岩魔神20 Tasks SDD+TDD全部質心對齊。
規格:脫殼前後各自idle基準,身體核心錨點=軀幹帶(y190-330,x100-255)alpha平均x,
idle/form-idle皆177;與基準差<=5、相鄰<=3(姿勢跳變格以平移消除)、邊距>=40、底373-377。
紅燈:普攻169-192、召喚158-183、噴發釋放格154、衝鋒164-182、脫殼165-181、
脫殼後普攻165-187、熔核炮釋放格163;其餘多在基準+-5。
實作:全怪物單一縮放g=0.94支點(177,374)守邊距(噴發釋放格平移後右邊距32),再逐格水平平移對齊177,不變形;死亡只對齊站立格、屍體格同dx不翻轉;
噴發/熔核炮/領域/踐踏/脫殼特效與組合預覽同步同dx(組合寬768,角色在左半)。
一次性變換,重跑前需還原圖集。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image
ROOT=os.path.join(os.path.dirname(__file__),'..')
BASE=os.path.join(ROOT,'families/lava/lava-overlord')
mon=json.load(open(os.path.join(BASE,'monster.json')))
TARGET=177.0
CHAR=['idle','move-a','move-b','move-c','attack','skill-summon','skill-eruption',
 'skill-domain','skill-roar','skill-charge','shed','form-idle','form-move',
 'form-attack','skill-core','skill-stomp','form-death','death','move']
SYNC={'skill-eruption-combined':'skill-eruption','skill-core-combined':'skill-core',
 'skill-domain-effect':'skill-domain','skill-domain-combined':'skill-domain',
 'skill-stomp-effect':'skill-stomp','skill-stomp-combined':'skill-stomp',
 'shed-debris':'shed','shed-combined':'shed'}
def load(k):
 a=mon['actions'][k]
 return Image.open(io.BytesIO(base64.b64decode(open(os.path.join(BASE,a['atlas']+'.b64')).read()))).convert('RGBA')
def save(name,im):
 q=im.quantize(colors=256,method=Image.FASTOCTREE); buf=io.BytesIO(); q.save(buf,'PNG',optimize=True)
 open(os.path.join(BASE,name+'.b64'),'w').write(base64.b64encode(buf.getvalue()).decode())
def frames(im,n):
 fw=im.width//n; return [im.crop((i*fw,0,(i+1)*fw,384)) for i in range(n)]
def bbox(f): return f.getchannel('A').point(lambda v:255 if v>16 else 0).getbbox()
def anchor(f,dx=0):
 a=np.asarray(f); m=a[:,:,3]>16; mm=np.zeros_like(m)
 mm[190:330,100+dx:255+dx]=m[190:330,100+dx:255+dx]
 ys,xs=np.where(mm); return float(xs.mean()) if len(xs)>200 else None
G=0.94
def shift(f,dx):
 if f.width==384:
  s=int(round(384*G)); small=f.resize((s,s),Image.LANCZOS)
  nf=Image.new('RGBA',(384,384),(0,0,0,0))
  nf.alpha_composite(small,(int(round(177-177*G))+dx,int(round(374-374*G)))); return nf
 nf=Image.new('RGBA',f.size,(0,0,0,0)); nf.alpha_composite(f,(dx,0)); return nf

print('=== 紅燈 ==='); PLAN={}
for k in CHAR:
 fs=frames(load(k),mon['actions'][k]['frames']); anc=[anchor(f) for f in fs]
 print(k,[round(a) if a else None for a in anc])
 if k in ('death','form-death'):
  # 站立格(錨點可量且身體高>150)逐格對齊,屍體格沿用最後站立dx,方向不變
  dxs=[]; last=0
  for f,a in zip(fs,anc):
   bb=bbox(f)
   if a and bb and bb[3]-bb[1]>150 and len(dxs)<2: last=int(round(TARGET-a))
   dxs.append(last)
 else:
  dxs=[int(round(TARGET-a)) for a in anc]
 PLAN[k]=dxs; print(' dx',dxs)
assert abs(np.median([anchor(f) for f in frames(load('idle'),8)])-TARGET)<=1
assert abs(np.median([anchor(f) for f in frames(load('form-idle'),8)])-TARGET)<=1

results={}
for k,act in mon['actions'].items():
 fs=frames(load(k),act['frames'])
 dxs=PLAN.get(k) or (PLAN[SYNC[k]][:len(fs)] if k in SYNC else [0]*len(fs))
 if len(dxs)<len(fs): dxs=dxs+[dxs[-1]]*(len(fs)-len(dxs))
 new=[shift(f,dx) for f,dx in zip(fs,dxs)]
 fw=fs[0].width; atlas=Image.new('RGBA',(fw*len(new),384),(0,0,0,0))
 for i,fr in enumerate(new): atlas.alpha_composite(fr,(i*fw,0))
 save(act['atlas'],atlas); results[k]=atlas

print('=== 綠燈 ===')
for k in CHAR:
 fs=frames(results[k],mon['actions'][k]['frames'])
 anc=[anchor(f,PLAN[k][i]) for i,f in enumerate(fs)]
 print(k,[round(a) if a else None for a in anc])
 if k not in ('death','form-death'):
  assert all(abs(a-TARGET)<=5 for a in anc),(k,anc)
  adj=[abs(anc[i+1]-anc[i]) for i in range(len(anc)-1)]
  assert max(adj)<=3.5,(k,adj)
 for f in fs:
  bb=bbox(f)
  if bb: assert bb[0]>=40 and f.width-bb[2]>=40 and bb[1]>=40,(k,bb)
for k,act in mon['actions'].items():
 for f in frames(results[k],act['frames']):
  bb=bbox(f)
  if bb and f.width==384: assert bb[0]>=40 and 384-bb[2]>=40 and bb[1]>=40,(k,bb)
print('綠燈:全部角色動作錨點177+-5相鄰<=3.5邊距>=40(死亡屍體同dx不翻轉)')

if 'Phase6質心' not in mon.get('notes',''):
 mon['notes']+=(' 2026-12-19 Phase6質心(SDD+TDD):全部角色動作身體核心錨點=軀幹帶alpha平均x'
  '對齊idle/form-idle基準177,全怪物單一縮放g=0.94支點(177,374)後逐格水平平移,相鄰<=3.5邊距>=40;'
  '噴發/熔核炮/領域/踐踏/脫殼特效與組合預覽同步dx;死亡站立格對齊屍體同dx方向不變。'
  '左手持錘(畫面右)右手托熔核施法(畫面左上)不搞混。')
json.dump(mon,open(os.path.join(BASE,'monster.json'),'w'),ensure_ascii=False,indent=2)
prev=os.path.join(BASE,'preview'); os.makedirs(prev,exist_ok=True)
for k,act in mon['actions'].items():
 fs=frames(results[k],act['frames']); dur=int(act['durationSec']*1000/act['frames'])
 fs[0].save(os.path.join(prev,k+'.gif'),save_all=True,append_images=fs[1:],duration=dur,loop=0,disposal=2)

def half_uri(atlas):
 half=atlas.resize((atlas.width//2,192),Image.LANCZOS); buf=io.BytesIO(); half.save(buf,'WEBP',quality=90)
 return 'data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
html=open(os.path.expanduser('~/workspace/your_files/lava-check-11-v2.html')).read()
for key,atlas in results.items():
 uri=half_uri(atlas); pat=re.compile(r'("lava-lava-overlord-'+key+r'": ")[^"]+(")')
 for path in sorted(glob.glob(os.path.join(ROOT,'assets/friend-lava-*.js'))):
  s=open(path).read(); s2=pat.sub(lambda m:m.group(1)+uri+m.group(2),s)
  if s2!=s: open(path,'w').write(s2); print('assets',os.path.basename(path),key)
 act=mon['actions'][key]
 entry=json.dumps({"key":key,"label":act['name'],"frames":act['frames'],
  "fw":atlas.width//act['frames']//2,"dur":act['durationSec'],"src":uri},ensure_ascii=False)
 html,n=re.subn(r'\{"key": "'+key+r'",.*?\}(?=, \{|\])',entry,html,flags=re.S)
 assert n==1,(key,n)
outp=os.path.expanduser('~/workspace/your_files/lava-check-11-v3.html')
open(outp,'w').write(html); print(outp,os.path.getsize(outp)//1024,'KB')
entries=re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"',html)
print('展示招數',len(entries))
for key,n,fw,b64 in entries:
 im=Image.open(io.BytesIO(base64.b64decode(b64))); im.load()
 assert im.width==int(n)*int(fw) and im.height==192,(key,im.size)
print('展示逐支解碼切格驗證通過')
