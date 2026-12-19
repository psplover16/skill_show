#!/usr/bin/env python3
"""吞噬者移動B(未選)刪第3格試試(2026-12-19 Lin):8->7格,原[1,2,4,5,6,7,8],
每格秒數不變總秒數1.26->1.1。不重生圖。一次性變換,重跑前需還原圖集。"""
import base64,importlib.util,io,json,os
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.join(os.path.dirname(__file__),'..')
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
bv=load('bv',os.path.join(ROOT,'tools/build-void.py'))
split=load('split',os.path.join(ROOT,'tools/split-void-hd-showcase.py'))
D=os.path.join(ROOT,'families/void/void-devourer');YF=os.path.expanduser('~/workspace/your_files')
mj=json.load(open(os.path.join(D,'monster.json')))
a=mj['actions']['move-b'];assert a['frames']==8,a
im=Image.open(io.BytesIO(base64.b64decode(open(os.path.join(D,a['atlas']+'.b64')).read()))).convert('RGBA')
fw=im.width//8;assert fw==384 and im.height==384,im.size
fs=[im.crop((i*fw,0,(i+1)*fw,384)) for i in range(8)]
keep=[0,1,3,4,5,6,7];out=[fs[i] for i in keep]
old=a['atlas']
png=bv.save_atlas(out,D,'move-b');bv.save_gif(out,D,'move-b',1.1)
if png!=old and os.path.exists(os.path.join(D,old+'.b64')):os.remove(os.path.join(D,old+'.b64'))
a['atlas']=png;a['frames']=7;a['durationSec']=1.1;a['phases']=a['phases'][:7]
note='移動B(未選)2026-12-19刪第3格試試:8->7格原[1,2,4,5,6,7,8],秒數1.26->1.1。'
if '刪第3格試試' not in mj['notes']:mj['notes']+=note
json.dump(mj,open(os.path.join(D,'monster.json'),'w'),ensure_ascii=False,indent=2)
print('atlas',old,'->',png,'frames 8->7')
# 逐格圖 v2:標原格號->新格號
font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',22)
sheet=Image.new('RGB',(4*384,2*424),(24,20,40));dr=ImageDraw.Draw(sheet)
for i,(orig,f) in enumerate(zip(keep,out)):
 x,y=(i%4)*384,(i//4)*424;sheet.paste(f,(x,y+40),f)
 dr.text((x+10,y+6),f"移動B（未選）原第{orig+1}格→新第{i+1}格",font=font,fill=(255,255,255))
sheet.save(f'{YF}/void-devourer-move-b-frames-v2.jpg',quality=88)
# 高清 v7:解析 v6 只換移動B內嵌圖/格數/秒數(不做全檔文字替換)
atlas=Image.new('RGBA',(384*7,384))
for i,f in enumerate(out):atlas.alpha_composite(f,(i*384,0))
buf=io.BytesIO();atlas.save(buf,'WEBP',quality=78)
src='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
for p in (1,2,3):
 html=open(f'{YF}/void-check-09-v6-hd-p{p}.html').read();monster=split.parse_data(html)[0];hit=0
 for act in monster['actions']:
  if act['label']==a['name']:
   act['src']=src;act['frames']=7;act['dur']=1.1;hit+=1
 rendered=split.render(monster,f'虛空展示・虛空吞噬者 第{p}頁')
 path=f'{YF}/void-check-09-v7-hd-p{p}.html';open(path,'w').write(rendered)
 print(path,len(rendered.encode()),'replaced',hit)
