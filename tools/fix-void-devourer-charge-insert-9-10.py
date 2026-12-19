#!/usr/bin/env python3
"""吞噬者裂隙衝撞9/10中間動作(2026-12-19 Lin生成看看)。
完整prompt:生成一張連續圖，共1格，純洋紅色背景#FF00FF，無地面、無陰影、無文字、無格線。
完整虛空吞噬者，全身不裁切，四邊留足邊距，身體大小與參考圖一致、質心穩定、腳底基準線一致。
特別強調頭部、軀幹巨口、雙腳腳尖全部朝畫面右側，不朝左、不朝觀眾、不轉身。
定妝一致:近黑靛紫星雲身體、銀白星光、白紫裂隙光紋、軀幹巨口尖牙、巨爪雙臂、粗壯雙腿、
背部觸鬚，左右以怪物自身立場，左爪前側、右爪後側，不交換不消失，樣式配色與參考圖完全一致。
動作:第9格收招站立與第10格蓄力下蹲之間，身體半蹲前傾一半，膝蓋微彎，雙臂下垂一半向後收，
巨口微張，頭部低一半，介於站立與蓄力之間。參考第9、10格生成。
插入新第10格，原第10格變第11格；每格秒數不變。一次性變換，重跑前需還原圖集與v33展示頁。"""
import base64, hashlib, importlib.util, io, json, os
import numpy as np
from PIL import Image
ROOT=os.path.join(os.path.dirname(__file__),'..')
def load(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
bv=load('bv',os.path.join(ROOT,'tools/build-void.py'))
split=load('split',os.path.join(ROOT,'tools/split-void-hd-showcase.py'))
frame_sheet=load('frame_sheet',os.path.join(ROOT,'tools/frame-sheet-384-boundary.py'))
D=os.path.join(ROOT,'families/void/void-devourer');YF=os.path.expanduser('~/workspace/your_files')
GEN=os.path.join(D,'src/media-generation-9-10-1-ff00ff-9-10-0-37eae9a4-4c07-4717-8d1e-5161852d5f15.webp')
mj=json.load(open(os.path.join(D,'monster.json')));a=mj['actions']['skill-charge']
assert a['frames']==10 and a['durationSec']==1.05,a
im=Image.open(io.BytesIO(base64.b64decode(open(os.path.join(D,a['atlas']+'.b64')).read()))).convert('RGBA')
assert im.size==(3840,384),im.size
fs=[im.crop((i*384,0,(i+1)*384,384)) for i in range(10)]
hashes=[hashlib.md5(f.tobytes()).hexdigest() for f in fs]
def key(im):
 arr=np.asarray(im).astype(np.float32)
 d=np.sqrt(((arr-np.array([255,0,255]))**2).sum(2))
 alpha=np.clip((d-55)/110,0,1)
 r,g,b=arr[...,0],arr[...,1],arr[...,2]
 excess=np.clip(np.minimum(r,b)-g,0,None)*0.78
 out=np.dstack([np.clip(r-excess,0,255),g,np.clip(b-excess*0.32,0,255),alpha*255]).astype(np.uint8)
 return Image.fromarray(out,'RGBA')
def recolor(im):
 arr=np.asarray(im).astype(np.float32);al=arr[...,3]
 hsv=np.asarray(Image.fromarray(arr[...,:3].astype(np.uint8)).convert('HSV')).astype(np.float32)
 h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
 # 生成圖偏洋紫，往鄰格近黑靛紫校正；保留銀白高光
 h=np.where((h>170)&(h<230),h-14,h);s=s*0.78;v=v*0.88
 out=np.asarray(Image.fromarray(np.dstack([h%256,s,v]).astype(np.uint8),'HSV').convert('RGB')).astype(np.float32)
 return Image.fromarray(np.dstack([out,al]).astype(np.uint8),'RGBA')
def fit(h,target_h,center_x):
 bb=h.getchannel('A').getbbox();c=h.crop(bb);s=target_h/c.height
 c=c.resize((round(c.width*s),target_h),Image.LANCZOS)
 canvas=Image.new('RGBA',(384,384));canvas.alpha_composite(c,(round(center_x-c.width/2),374-target_h));return canvas
# 鄰格：第9格高212、中心x190；第10格高198、中心x199。中間格取高205、中心x195。
mid=recolor(fit(key(Image.open(GEN).convert('RGB')),205,195))
print('mid bbox',mid.getchannel('A').getbbox())
out=fs[:9]+[mid,fs[9]]
for i in range(9): assert hashlib.md5(out[i].tobytes()).hexdigest()==hashes[i]
assert hashlib.md5(out[10].tobytes()).hexdigest()==hashes[9]
old=a['atlas'];dur=round(a['durationSec']/10*11,4)
png=bv.save_atlas(out,D,'skill-charge');bv.save_gif(out,D,'skill-charge',dur)
if png!=old and os.path.exists(os.path.join(D,old+'.b64')):os.remove(os.path.join(D,old+'.b64'))
a['atlas']=png;a['frames']=11;a['durationSec']=dur;a['phases']=[a['name']]*11
note='裂隙衝撞2026-12-19於原9/10間插入生成中間動作:10->11格,新第10格半蹲前傾過渡,原第10格變第11格,每格秒數不變總秒數1.155。'
if '原9/10間插入生成中間動作' not in mj['notes']:mj['notes']+=note
json.dump(mj,open(os.path.join(D,'monster.json'),'w'),ensure_ascii=False,indent=1)
print('atlas',old,'->',png,'frames 10->11 duration',dur)
sheet_path=f'{YF}/void-devourer-charge-frames-v8-grid.jpg'
frame_sheet.sheet(os.path.join(D,png+'.b64'),'虛空吞噬者 技能 裂隙衝撞（9/10插入中間動作，11格）',6,sheet_path)
atlas=Image.new('RGBA',(384*11,384))
for i,f in enumerate(out):atlas.alpha_composite(f,(i*384,0))
buf=io.BytesIO();atlas.save(buf,'WEBP',quality=78)
src='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
for p in (1,2,3):
 html=open(f'{YF}/void-check-09-v33-hd-p{p}.html').read();monster=split.parse_data(html)[0];hit=0
 for act in monster['actions']:
  if act['label']==a['name']:act['src']=src;act['frames']=11;act['dur']=dur;hit+=1
 rendered=split.render(monster,f'虛空吞噬者 高清展示 v34 第{p}頁')
 path=f'{YF}/void-check-09-v34-hd-p{p}.html';open(path,'w').write(rendered)
 print(path,len(rendered.encode()),'actions',len(monster['actions']),'replaced',hit)
