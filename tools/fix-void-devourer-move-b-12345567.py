#!/usr/bin/env python3
"""吞噬者移動B(未選)2026-12-19 Lin:7格改順序12345567共8格(第5格重複一次),秒數1.26。"""
import base64,importlib.util,io,json,os
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.join(os.path.dirname(__file__),'..')
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
bv=load('bv',os.path.join(ROOT,'tools/build-void.py'))
split=load('split',os.path.join(ROOT,'tools/split-void-hd-showcase.py'))
D=os.path.join(ROOT,'families/void/void-devourer');YF=os.path.expanduser('~/workspace/your_files')
b64=open(os.path.join(D,'atlas-move-b-2688x384.png.b64')).read().strip()
atlas=Image.open(io.BytesIO(base64.b64decode(b64))).convert('RGBA')
assert atlas.size==(2688,384),atlas.size
src=[atlas.crop((i*384,0,(i+1)*384,384)) for i in range(7)]
order=[1,2,3,4,5,5,6,7]
frames=[src[i-1] for i in order]
new=Image.new('RGBA',(3072,384),(0,0,0,0))
for i,f in enumerate(frames):new.paste(f,(i*384,0))
buf=io.BytesIO();new.save(buf,'PNG')
open(os.path.join(D,'atlas-move-b-3072x384.png.b64'),'w').write(base64.b64encode(buf.getvalue()).decode())
os.makedirs(os.path.join(D,'preview'),exist_ok=True)
new.save(os.path.join(D,'preview','atlas-move-b-3072x384.png'))
old=os.path.join(D,'atlas-move-b-2688x384.png.b64')
if os.path.exists(old):os.remove(old)
bv.save_gif(frames,D,'move-b',1.26)
mj=json.load(open(os.path.join(D,'monster.json')));a=mj['actions']['move-b']
a['atlas']='atlas-move-b-3072x384.png';a['frames']=8;a['durationSec']=1.26
a['phases']=[a['name']]*8
note='移動B(未選)2026-12-19改順序12345567:7格版第5格重複一次共8格,秒數1.26。'
if '12345567' not in mj['notes']:mj['notes']+=note
json.dump(mj,open(os.path.join(D,'monster.json'),'w'),ensure_ascii=False,indent=2)
print('order',order,'heights',[f.split()[3].getbbox()[3]-f.split()[3].getbbox()[1] for f in frames])
print('margins',bv.margins(frames))
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',22)
sheet=Image.new('RGB',(4*384,2*424),(24,20,40));dr=ImageDraw.Draw(sheet)
for i,f in enumerate(frames):
 x,y=(i%4)*384,(i//4)*424;sheet.paste(f,(x,y+40),f)
 dr.text((x+10,y+6),f'移動B 第{i+1}格（原{order[i]}）',font=font,fill=(255,255,255))
sheet.save(f'{YF}/void-devourer-move-b-frames-v9.jpg',quality=88)
buf=io.BytesIO();new.save(buf,'WEBP',quality=34)
src64='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
for p in (1,2,3):
 html=open(f'{YF}/void-check-09-v13-hd-p{p}.html').read();monster=split.parse_data(html)[0];hit=0
 for act in monster['actions']:
  if act['label']==a['name']:act['src']=src64;act['frames']=8;act['dur']=1.26;hit+=1
 rendered=split.render(monster,f'虛空展示・虛空吞噬者 第{p}頁')
 path=f'{YF}/void-check-09-v14-hd-p{p}.html';open(path,'w').write(rendered)
 print(path,len(rendered.encode()),'replaced',hit)
