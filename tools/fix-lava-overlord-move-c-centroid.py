#!/usr/bin/env python3
"""魔神移動C質心調整:身體核心錨點=軀幹帶(y190-330,x100-255)alpha平均x,
對齊idle基準177(Phase6同規格),逐格水平平移不變形。
紅燈:錨點[176.0,175.9,175.8,180.1,175.9,175.5,175.8,176.1],第4格右偏約4px。
一次性變換,重跑前需還原圖集。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.expanduser('~/workspace/lava-content-wt'); BASE=os.path.join(ROOT,'families/lava/lava-overlord')
mon=json.load(open(os.path.join(BASE,'monster.json'))); act=mon['actions']['move-c']
assert act['frames']==8 and act['atlas']=='atlas-move-c-3072x384.png', act
atlas=Image.open(io.BytesIO(base64.b64decode(open(os.path.join(BASE,act['atlas']+'.b64')).read()))).convert('RGBA')
fs=[atlas.crop((i*384,0,(i+1)*384,384)) for i in range(8)]
def anchor(f):
 a=np.asarray(f); m=a[:,:,3]>16; mm=np.zeros_like(m)
 mm[190:330,100:255]=m[190:330,100:255]
 ys,xs=np.where(mm); return float(xs.mean())
def bbox(f): return f.getchannel('A').point(lambda v:255 if v>16 else 0).getbbox()
print('紅燈錨點',[round(anchor(f),1) for f in fs])
out_fs=[]
for f in fs:
 dx=int(round(177-anchor(f)))
 nf=Image.new('RGBA',(384,384),(0,0,0,0)); nf.alpha_composite(f,(dx,0)); out_fs.append(nf)
 print('dx',dx)
anc=[anchor(f) for f in out_fs]
print('綠燈錨點',[round(a,1) for a in anc])
assert all(abs(a-177)<=1.5 for a in anc)
assert max(abs(anc[i+1]-anc[i]) for i in range(7))<=1.5
for f in out_fs:
 b=bbox(f); assert b[0]>=40 and 384-b[2]>=40 and b[1]>=40 and 373<=b[3]<=377, b
out=Image.new('RGBA',(3072,384),(0,0,0,0))
for i,f in enumerate(out_fs): out.alpha_composite(f,(i*384,0))
q=out.quantize(colors=256,method=Image.FASTOCTREE); buf=io.BytesIO(); q.save(buf,'PNG',optimize=True)
open(os.path.join(BASE,act['atlas']+'.b64'),'w').write(base64.b64encode(buf.getvalue()).decode())
mon['notes']+=' 2026-12-19 移動C疾行質心調整:身體核心錨點(軀幹帶alpha平均x)逐格平移對齊idle基準177,第4格原180.1右偏約4px已拉回,其餘格微調+1~2px,不變形邊距>=40。'
json.dump(mon,open(os.path.join(BASE,'monster.json'),'w'),ensure_ascii=False,indent=2)
prev=os.path.join(BASE,'preview'); os.makedirs(prev,exist_ok=True)
out_fs[0].save(os.path.join(prev,'move-c.gif'),save_all=True,append_images=out_fs[1:],duration=158,loop=0,disposal=2)
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',28)
tf=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',34)
sheet=Image.new('RGB',(384*4,60+440*2),(30,35,50)); d=ImageDraw.Draw(sheet)
d.text((16,10),'熔岩魔神 移動C 疾行（未選，質心對齊，共8格，青線=錨點177）',font=tf,fill=(255,220,60))
for i,f in enumerate(out_fs):
 x,y=(i%4)*384,60+(i//4)*440; sheet.paste(f,(x,y),f)
 d.line([(x+177,y),(x+177,y+384)],fill=(0,220,220),width=2)
 d.text((x+150,y+392),f'第{i+1}格',font=font,fill=(255,220,60))
sp=os.path.expanduser('~/workspace/your_files/lava-overlord-move-c-frames-v4.jpg'); sheet.save(sp,quality=90); print(sp,os.path.getsize(sp)//1024,'KB')
half=out.resize((1536,192),Image.LANCZOS); buf=io.BytesIO(); half.save(buf,'WEBP',quality=90)
uri='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
pat=re.compile(r'("lava-lava-overlord-move-c": ")[^"]+(")')
for path in sorted(glob.glob(os.path.join(ROOT,'assets/friend-lava-*.js'))):
 s=open(path).read(); s2=pat.sub(lambda m:m.group(1)+uri+m.group(2),s)
 if s2!=s: open(path,'w').write(s2); print('assets',os.path.basename(path))
html=open(os.path.expanduser('~/workspace/your_files/lava-check-11-v8.html')).read()
entry=json.dumps({"key":"move-c","label":act['name'],"frames":8,"fw":192,"dur":1.26,"src":uri},ensure_ascii=False)
html,n=re.subn(r'\{"key": "move-c",.*?\}(?=, \{|\])',entry,html,flags=re.S); assert n==1
outp=os.path.expanduser('~/workspace/your_files/lava-check-11-v9.html'); open(outp,'w').write(html); print(outp,os.path.getsize(outp)//1024,'KB')
entries=re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"',html)
print('招數',len(entries))
for k,n2,fw,b64s in entries:
 im=Image.open(io.BytesIO(base64.b64decode(b64s))); im.load(); assert im.width==int(n2)*int(fw) and im.height==192,(k,im.size)
print('驗證通過')
