import base64, glob, io, json, os, re
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.expanduser('~/workspace/lava-content-wt'); BASE=os.path.join(ROOT,'families/lava/lava-overlord')
mon=json.load(open(os.path.join(BASE,'monster.json'))); act=mon['actions']['skill-charge']
assert act['frames']==8, act
atlas=Image.open(io.BytesIO(base64.b64decode(open(os.path.join(BASE,act['atlas']+'.b64')).read()))).convert('RGBA')
assert atlas.size==(3072,384)
order=[0,1,2,3,2,3,2,3,4,5,6,7]
fs=[atlas.crop((i*384,0,(i+1)*384,384)) for i in order]
out=Image.new('RGBA',(4608,384),(0,0,0,0))
for i,f in enumerate(fs): out.alpha_composite(f,(i*384,0))
q=out.quantize(colors=256,method=Image.FASTOCTREE); buf=io.BytesIO(); q.save(buf,'PNG',optimize=True)
new='atlas-skill-charge-4608x384.png'
open(os.path.join(BASE,new+'.b64'),'w').write(base64.b64encode(buf.getvalue()).decode())
os.remove(os.path.join(BASE,act['atlas']+'.b64'))
act.update(atlas=new,frames=12,durationSec=1.68,phases=[act['name']]*12,contactFrame=9,contactTimeSec=1.12)
mon['notes']+=' 2026-12-19 熔岩衝鋒格序改123434345678共12格,接觸格變第9格,秒數1.68。'
json.dump(mon,open(os.path.join(BASE,'monster.json'),'w'),ensure_ascii=False,indent=2)
prev=os.path.join(BASE,'preview'); os.makedirs(prev,exist_ok=True)
fs[0].save(os.path.join(prev,'skill-charge.gif'),save_all=True,append_images=fs[1:],duration=140,loop=0,disposal=2)
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',28)
tf=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',34)
sheet=Image.new('RGB',(384*4,60+440*3),(30,35,50)); d=ImageDraw.Draw(sheet)
d.text((16,10),'熔岩魔神 技能 熔岩衝鋒（格序123434345678，共12格）',font=tf,fill=(255,220,60))
for i,f in enumerate(fs):
 x,y=(i%4)*384,60+(i//4)*440; sheet.paste(f,(x,y),f)
 d.text((x+90,y+392),f'第{i+1}格（原第{order[i]+1}格）',font=font,fill=(255,220,60))
sp=os.path.expanduser('~/workspace/your_files/lava-overlord-charge-frames-v3.jpg'); sheet.save(sp,quality=90); print(sp,os.path.getsize(sp)//1024,'KB')
half=out.resize((2304,192),Image.LANCZOS); buf=io.BytesIO(); half.save(buf,'WEBP',quality=90)
uri='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
pat=re.compile(r'("lava-lava-overlord-skill-charge": ")[^"]+(")')
for path in sorted(glob.glob(os.path.join(ROOT,'assets/friend-lava-*.js'))):
 s=open(path).read(); s2=pat.sub(lambda m:m.group(1)+uri+m.group(2),s)
 if s2!=s: open(path,'w').write(s2); print('assets',os.path.basename(path))
html=open(os.path.expanduser('~/workspace/your_files/lava-check-11-v5.html')).read()
entry=json.dumps({"key":"skill-charge","label":act['name'],"frames":12,"fw":192,"dur":1.68,"src":uri},ensure_ascii=False)
html,n=re.subn(r'\{"key": "skill-charge",.*?\}(?=, \{|\])',entry,html,flags=re.S); assert n==1
outp=os.path.expanduser('~/workspace/your_files/lava-check-11-v6.html'); open(outp,'w').write(html); print(outp,os.path.getsize(outp)//1024,'KB')
entries=re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"',html)
print('招數',len(entries))
for k,n2,fw,b64 in entries:
 im=Image.open(io.BytesIO(base64.b64decode(b64))); im.load(); assert im.width==int(n2)*int(fw) and im.height==192,(k,im.size)
print('驗證通過')
