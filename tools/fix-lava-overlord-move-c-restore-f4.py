import base64, glob, io, json, os, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT=os.path.expanduser('~/workspace/lava-content-wt'); BASE=os.path.join(ROOT,'families/lava/lava-overlord')
mon=json.load(open(os.path.join(BASE,'monster.json'))); act=mon['actions']['move-c']
assert act['frames']==7 and act['atlas']=='atlas-move-c-2688x384.png', act
# 原8格圖集在刪格前commit fe0820b
b64=subprocess.check_output(['git','show','fe0820b:families/lava/lava-overlord/atlas-move-c-3072x384.png.b64'],cwd=ROOT).decode()
atlas=Image.open(io.BytesIO(base64.b64decode(b64))).convert('RGBA')
assert atlas.size==(3072,384), atlas.size
fs=[atlas.crop((i*384,0,(i+1)*384,384)) for i in range(8)]
# 第4格衣服披風改與第3格一樣:披風區多邊形內像素換成第3格同座標,羽化接縫
# 保留第4格頭/熔核/軀幹/腿/錘
f3=np.array(fs[2]).astype(np.float32); f4=np.array(fs[3]).astype(np.float32)
mask=Image.new('L',(384,384),0)
ImageDraw.Draw(mask).polygon([(0,225),(175,225),(240,384),(0,384)],fill=255)
m=np.array(mask.filter(ImageFilter.GaussianBlur(3))).astype(np.float32)/255
fs[3]=Image.fromarray((f4*(1-m[...,None])+f3*m[...,None]).astype(np.uint8))
out=Image.new('RGBA',(3072,384),(0,0,0,0))
for i,f in enumerate(fs): out.alpha_composite(f,(i*384,0))
q=out.quantize(colors=256,method=Image.FASTOCTREE); buf=io.BytesIO(); q.save(buf,'PNG',optimize=True)
new='atlas-move-c-3072x384.png'
open(os.path.join(BASE,new+'.b64'),'w').write(base64.b64encode(buf.getvalue()).decode())
os.remove(os.path.join(BASE,act['atlas']+'.b64'))
act.update(atlas=new,frames=8,durationSec=1.26,phases=[act['name']]*8)
mon['notes']+=' 2026-12-19 移動C疾行原第4格加回共8格,第4格衣服披風改與第3格一樣(披風區換第3格同座標像素,保留第4格頭/熔核/軀幹/腿/錘),秒數1.26。'
json.dump(mon,open(os.path.join(BASE,'monster.json'),'w'),ensure_ascii=False,indent=2)
prev=os.path.join(BASE,'preview'); os.makedirs(prev,exist_ok=True)
fs[0].save(os.path.join(prev,'move-c.gif'),save_all=True,append_images=fs[1:],duration=158,loop=0,disposal=2)
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',28)
tf=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',34)
sheet=Image.new('RGB',(384*4,60+440*2),(30,35,50)); d=ImageDraw.Draw(sheet)
d.text((16,10),'熔岩魔神 移動C 疾行（未選，第4格加回，披風同第3格，共8格）',font=tf,fill=(255,220,60))
for i,f in enumerate(fs):
 x,y=(i%4)*384,60+(i//4)*440; sheet.paste(f,(x,y),f)
 d.text((x+150,y+392),f'第{i+1}格',font=font,fill=(255,220,60))
sp=os.path.expanduser('~/workspace/your_files/lava-overlord-move-c-frames-v3.jpg'); sheet.save(sp,quality=90); print(sp,os.path.getsize(sp)//1024,'KB')
half=out.resize((1536,192),Image.LANCZOS); buf=io.BytesIO(); half.save(buf,'WEBP',quality=90)
uri='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
pat=re.compile(r'("lava-lava-overlord-move-c": ")[^"]+(")')
for path in sorted(glob.glob(os.path.join(ROOT,'assets/friend-lava-*.js'))):
 s=open(path).read(); s2=pat.sub(lambda m:m.group(1)+uri+m.group(2),s)
 if s2!=s: open(path,'w').write(s2); print('assets',os.path.basename(path))
html=open(os.path.expanduser('~/workspace/your_files/lava-check-11-v7.html')).read()
entry=json.dumps({"key":"move-c","label":act['name'],"frames":8,"fw":192,"dur":1.26,"src":uri},ensure_ascii=False)
html,n=re.subn(r'\{"key": "move-c",.*?\}(?=, \{|\])',entry,html,flags=re.S); assert n==1
outp=os.path.expanduser('~/workspace/your_files/lava-check-11-v8.html'); open(outp,'w').write(html); print(outp,os.path.getsize(outp)//1024,'KB')
entries=re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"',html)
print('招數',len(entries))
for k,n2,fw,b64s in entries:
 im=Image.open(io.BytesIO(base64.b64decode(b64s))); im.load(); assert im.width==int(n2)*int(fw) and im.height==192,(k,im.size)
print('驗證通過')
