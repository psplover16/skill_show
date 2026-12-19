#!/usr/bin/env python3
"""吞噬者移動B回復7格版(2026-12-19 Lin):猩猩式16格不採用,
回復c48f4fb刪第3格後7格原[1,2,4,5,6,7,8],秒數1.1。"""
import base64,importlib.util,io,json,os,subprocess
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.join(os.path.dirname(__file__),'..')
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
bv=load('bv',os.path.join(ROOT,'tools/build-void.py'))
split=load('split',os.path.join(ROOT,'tools/split-void-hd-showcase.py'))
D=os.path.join(ROOT,'families/void/void-devourer');YF=os.path.expanduser('~/workspace/your_files')
SRC='c48f4fb';REL='families/void/void-devourer/atlas-move-b-2688x384.png.b64'
b64=subprocess.check_output(['git','-C',ROOT,'show',f'{SRC}:{REL}']).decode().strip()
open(os.path.join(D,'atlas-move-b-2688x384.png.b64'),'w').write(b64)
atlas=Image.open(io.BytesIO(base64.b64decode(b64))).convert('RGBA')
assert atlas.size==(2688,384),atlas.size
frames=[atlas.crop((i*384,0,(i+1)*384,384)) for i in range(7)]
os.makedirs(os.path.join(D,'preview'),exist_ok=True)
atlas.save(os.path.join(D,'preview','atlas-move-b-2688x384.png'))
old16=os.path.join(D,'atlas-move-b-6144x384.png.b64')
if os.path.exists(old16):os.remove(old16)
bv.save_gif(frames,D,'move-b',1.1)
mj=json.load(open(os.path.join(D,'monster.json')));a=mj['actions']['move-b']
a['atlas']='atlas-move-b-2688x384.png';a['frames']=7;a['durationSec']=1.1
a['phases']=[a['name']]*7
note='移動B(未選)2026-12-19回復7格版:猩猩式16格不採用,回復刪第3格後7格原[1,2,4,5,6,7,8],秒數1.1。'
if '回復7格版' not in mj['notes']:mj['notes']+=note
json.dump(mj,open(os.path.join(D,'monster.json'),'w'),ensure_ascii=False,indent=2)
print('heights',[f.split()[3].getbbox()[3]-f.split()[3].getbbox()[1] for f in frames])
print('margins',bv.margins(frames))
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',22)
sheet=Image.new('RGB',(4*384,2*424),(24,20,40));dr=ImageDraw.Draw(sheet)
for i,f in enumerate(frames):
 x,y=(i%4)*384,(i//4)*424;sheet.paste(f,(x,y+40),f)
 dr.text((x+10,y+6),f'移動B（未選）回復7格版 第{i+1}格',font=font,fill=(255,255,255))
sheet.save(f'{YF}/void-devourer-move-b-frames-v8.jpg',quality=88)
buf=io.BytesIO();atlas.save(buf,'WEBP',quality=34)
src64='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
for p in (1,2,3):
 html=open(f'{YF}/void-check-09-v12-hd-p{p}.html').read();monster=split.parse_data(html)[0];hit=0
 for act in monster['actions']:
  if act['label']==a['name']:act['src']=src64;act['frames']=7;act['dur']=1.1;hit+=1
 rendered=split.render(monster,f'虛空展示・虛空吞噬者 第{p}頁')
 path=f'{YF}/void-check-09-v13-hd-p{p}.html';open(path,'w').write(rendered)
 print(path,len(rendered.encode()),'replaced',hit)
