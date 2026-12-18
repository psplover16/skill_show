#!/usr/bin/env python3
"""熔岩衛士逐格修正2 (2026-12-19 Lin):
1. 熔岩牆現第10格變第11格,第10格複製第1格(共11格,特效同步)。
2. 岩盾格擋刪第2格(共9格)。
3. 投擲第4格:以第5格整條手臂+石錘繞肩上旋15度取代火焰鐮刀臂,
   手高介於第3(最高)/5(最低)之間,錘造型與第5/6格一致(組合版同步)。"""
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
def reorder(key,order,new_name):
 a=mon['actions'][key]; old=a['frames']; fs,fw=frames(load(key),old)
 out=join([fs[i] for i in order])
 if new_name!=a['atlas']: os.remove(os.path.join(BASE,a['atlas']+'.b64')); a['atlas']=new_name
 save(a['atlas'],out); a['frames']=len(order); a['phases']=[a['phases'][i] for i in order]
 a['durationSec']=round(a['durationSec']*len(order)/old,3)
 print(key,old,'->',len(order),a['atlas'],a['durationSec'])
# 3. 投擲第4格
def fix_frame4(fs):
 f4=fs[3].copy()
 mask=Image.new('L',(384,384),0); ImageDraw.Draw(mask).polygon([(212,205),(384,180),(384,340),(225,330),(205,285)],fill=255)
 f4.paste(Image.new('RGBA',(384,384),(0,0,0,0)),(0,0),mask)
 m2=Image.new('L',(384,384),0); ImageDraw.Draw(m2).polygon([(198,218),(384,205),(384,275),(205,268)],fill=255)
 arm=Image.new('RGBA',(384,384),(0,0,0,0)); arm.paste(fs[4],(0,0),m2)
 f4.alpha_composite(arm.rotate(15,center=(205,242),resample=Image.BICUBIC)); return f4
for key in ['attack','attack-combined']:
 a=mon['actions'][key]; fs,fw=frames(load(key),a['frames'])
 if fw==384: fs[3]=fix_frame4(fs)
 else:
  left=fix_frame4([f.crop((0,0,384,384)) for f in fs])
  fs[3].paste(Image.new('RGBA',(384,384),(0,0,0,0)),(0,0)); fs[3].alpha_composite(left,(0,0))
 save(a['atlas'],join(fs)); print(key,'第4格整條手臂上旋15度+石錘')
# 1,2 插格/刪格
reorder('skill-wall',[0,1,2,3,4,5,6,7,8,0,9],'atlas-skill-wall-4224x384.png')
reorder('skill-wall-effect',[0,1,2,3,4,5,6,7,8,0,9],'atlas-skill-wall-effect-4224x384.png')
reorder('skill-block',[0,2,3,4,5,6,7,8,9],'atlas-skill-block-3456x384.png')
mon['notes']=mon.get('notes','')+' 2026-12-19 Lin逐格修正2:熔岩牆第10格複製第1格、原第10格變第11格共11格(特效同步);格擋刪第2格共9格;投擲第4格整條手臂抬高介於第3/5格之間且錘造型一致。'
json.dump(mon,open(os.path.join(BASE,'monster.json'),'w'),ensure_ascii=False,indent=2)
prev=os.path.join(BASE,'preview'); os.makedirs(prev,exist_ok=True)
for k,act in mon['actions'].items():
 fs,fw=frames(load(k),act['frames']); dur=int(act['durationSec']*1000/act['frames'])
 fs[0].save(os.path.join(prev,k+'.gif'),save_all=True,append_images=fs[1:],duration=dur,loop=0,disposal=2)
print('GIF同步',len(mon['actions']),'支')
for key in ['attack','attack-combined','skill-wall','skill-wall-effect','skill-block']:
 im=load(key); half=im.resize((im.width//2,192),Image.LANCZOS); buf=io.BytesIO(); half.save(buf,'WEBP',quality=90)
 uri='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()
 pat=re.compile(r'("lava-lava-guardian-'+key+r'": ")[^"]+(")')
 for path in sorted(glob.glob(os.path.join(ROOT,'assets/friend-lava-*.js'))):
  s=open(path).read(); s2=pat.sub(lambda m:m.group(1)+uri+m.group(2),s)
  if s2!=s: open(path,'w').write(s2); print('assets',key,os.path.basename(path))
try:
 font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',22)
 font_t=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',26)
except Exception: font=font_t=ImageFont.load_default()
for idx,key in enumerate(['attack','skill-barrage','skill-wall','skill-block'],1):
 act=mon['actions'][key]; fs,fw=frames(load(key),act['frames']); cols=4; rows=(len(fs)+cols-1)//cols
 sheet=Image.new('RGB',(cols*384,50+rows*424),(35,38,48)); d=ImageDraw.Draw(sheet)
 d.text((16,10),act['name'],font=font_t,fill=(255,220,0))
 for i,f in enumerate(fs):
  x,y=(i%cols)*384,50+(i//cols)*424; sheet.paste(f,(x,y),f); d.text((x+160,y+392),f'第{i+1}格',font=font,fill=(255,220,0))
 out=os.path.expanduser(f'~/workspace/your_files/lava-guardian-frames-v3-{idx}.jpg'); sheet.save(out,quality=90); print(out)
actions=[]
for k,act in mon['actions'].items():
 atlas=load(k); img=atlas.resize((atlas.width//2,192),Image.LANCZOS); buf=io.BytesIO(); img.save(buf,'WEBP',quality=85)
 actions.append(dict(key=k,label=act['name'],frames=act['frames'],fw=img.width//act['frames'],dur=act['durationSec'],src='data:image/webp;base64,'+base64.b64encode(buf.getvalue()).decode()))
for act in actions:
 im=Image.open(io.BytesIO(base64.b64decode(act['src'].split(',',1)[1]))); im.load()
 assert im.width==act['fw']*act['frames'] and im.height==192,act['key']
print('展示驗證',len(actions),'招可解碼切格正確')
tmpl=open(os.path.expanduser('~/workspace/your_files/lava-check-05-v4.html')).read()
data=[dict(name=mon['name'],tier='中等',points=mon['points'],actions=actions)]
html=re.sub(r'const DATA=.*?;const app','const DATA='+json.dumps(data,ensure_ascii=False)+';const app',tmpl,flags=re.S)
out=os.path.expanduser('~/workspace/your_files/lava-check-05-v5.html'); open(out,'w').write(html)
print(out,os.path.getsize(out)//1024,'KB')
