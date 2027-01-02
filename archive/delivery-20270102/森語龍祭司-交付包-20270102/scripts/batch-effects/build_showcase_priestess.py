from PIL import Image
import json,pathlib,base64
ROOT=pathlib.Path.home()/'workspace/skill_show_work'
name='atlas-forest-priestess-attack-razor-leaf-appear-ready-6144x384-16f.png'
cards=[
 ('idle 待機（重生版）','雙腳不踏步，腳底 y=374 一條線。',88,[0,6,12,18,24,30,36,42,48,54,60,66,72,78,84,90],
  'forest-priestess-idle/out/atlas/atlas-forest-priestess-idle-regen-6144x384-16f.png'),
 ('move-a 移動（v2 定版）','去停頓加速版，已定版。',55,[8,13,17,22,26,31,35,40,44,49,53,58,62,67,71,76],
  'forest-priestess-move-a/out/atlas/atlas-forest-priestess-move-a-v2-6144x384-16f.png'),
 ('attack 本體（乾淨）','乾淨人物動作圖，沒有飛葉快刀、沒有蓄力光；特效在下一列，自行拼接。人物偏小。',70,[0,8,16,24,32,40,46,52,55,59,63,67,72,80,88,95],
  'forest-priestess-attack/out/atlas/atlas-forest-priestess-attack-body-6144x384-16f.png'),
 ('attack 飛葉快刀特效單獨版(前)','原特效第1-9格：捲葉小團出現聚集→逐漸展開→第9格完全展開。置中透明背景，與 attack 本體自行拼接。',70,list(range(9)),
  'forest-priestess-attack/out/atlas/atlas-forest-priestess-attack-razor-leaf-front-3456x384-9f.png'),
 ('attack 飛葉快刀特效單獨版(中)','原特效第10-16格：完全展開密集11片葉群→準備發射懸浮微顫不飛走。置中透明背景，與 attack 本體自行拼接。',70,list(range(9,16)),
  'forest-priestess-attack/out/atlas/atlas-forest-priestess-attack-razor-leaf-middle-2688x384-7f.png'),
 ('skill 森語祝福（綠光暈後製完成）','琥珀珠暖金綠光暈漸強、第9-10格最亮後衰減，附葉片粒子。',105,[0,8,16,24,32,40,46,52,58,64,70,76,82,88,92,95],
  'forest-priestess-skill/out/atlas/atlas-forest-priestess-skill-composite-6144x384-16f.png'),
 ('skill 綠光暈特效單獨版（置中・遊戲單獨用）','置中暖金綠光暈＋葉片粒子。',105,list(range(16)),
  'forest-priestess-skill/out/atlas/atlas-forest-priestess-skill-effect-centered-6144x384-16f.png'),
 ('racial 詠唱（綠光暈後製完成）','光暈第5格起、第11格最亮、第15格回正常；腳底 y=374 每格相同；人物偏小。',105,[0,6,12,18,26,34,42,48,54,60,66,72,78,84,90,95],
  'forest-priestess-racial/out/atlas/atlas-forest-priestess-racial-composite-6144x384-16f.png'),
 ('death 死亡','v2 納入倒下中段，完整倒下無跳格；邊距吃緊約10px，來源尾尖/杖頭貼邊少許裁切；人物偏小。',140,[0,10,20,30,38,44,48,52,56,60,64,68,71,76,84,92],
  'forest-priestess-death/out/atlas/atlas-forest-priestess-death-v2-6144x384-16f.png'),
]
css='body{background:#14181f;color:#e8ecf2;font-family:system-ui,sans-serif;padding:20px}.card{margin-bottom:36px}button{margin:2px;padding:6px 12px;cursor:pointer}.stage{width:384px;height:384px;background:#181c24}.spr{width:384px;height:384px;background-repeat:no-repeat}.flip{transform:scaleX(-1)}.strip{display:flex;flex-wrap:wrap;margin-top:8px}.thumb{width:96px;height:96px;padding:0;background-repeat:no-repeat;background-color:#181c24;border:1px solid #333}'
parts=['<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><title>森語龍祭司 全動作展示</title><style>'+css]
meta=[]
for idx,(title,desc,ms,sel,rel) in enumerate(cards):
    b64=base64.b64encode((ROOT/rel).read_bytes()).decode()
    n=len(sel);parts.append(f'.c{idx} .spr{{background-image:url(data:image/png;base64,{b64});background-size:{n*384}px 384px}}.c{idx} .thumb{{background-image:url(data:image/png;base64,{b64});background-size:{n*96}px 96px}}')
    meta.append({'ms':ms,'sel':sel,'n':len(sel)})
parts.append('</style></head><body><h1>森語龍祭司 全動作展示</h1><p>6/6 本體完成；attack 本體乾淨無特效，飛葉快刀特效單獨版拆(前)9格、(中)7格兩列置中透明背景，自行拼接；skill／racial 綠光暈後製完成。</p>')
for idx,(title,desc,ms,sel,rel) in enumerate(cards):
    thumbs=''.join(f'<button class="thumb" style="background-position:{-i*96}px 0" onclick="jump({idx},{i})" title="第{i+1}格 src{sel[i]}"></button>' for i in range(len(sel)))
    parts.append(f'<section class="card c{idx}"><h2>{title}</h2><p>{desc} {len(sel)}格 {ms}ms/格</p>'
      f'<div class="stage" id="stage{idx}"><div class="spr" id="spr{idx}"></div></div><p id="info{idx}"></p>'
      f'<button onclick="step({idx},-1)">前一格</button><button onclick="step({idx},1)">後一格</button>'
      f'<button id="play{idx}" onclick="toggle({idx})">暫停</button><button onclick="replay({idx})">重播</button>'
      f'<button onclick="document.getElementById(\'spr{idx}\').classList.toggle(\'flip\')">左右看</button>'
      f'<button onclick="cycleBg({idx})">背景切換</button><div class="strip">{thumbs}</div></section>')
parts.append('<script>\nconst meta='+json.dumps(meta)+';const st=meta.map(()=>({f:0,playing:true,timer:null,bgi:0}));\n'
 "const bgs=['#181c24','#ffffff','#ff00ff','repeating-conic-gradient(#888 0% 25%,#ccc 0% 50%) 0 0/24px 24px'];\n"
 "function show(c){const s=st[c];document.getElementById('spr'+c).style.backgroundPosition=(-s.f*384)+'px 0';"
 "document.getElementById('info'+c).textContent='第 '+(s.f+1)+' / '+meta[c].n+' 格，來源格 src'+meta[c].sel[s.f]+'，'+meta[c].ms+'ms/格';}\n"
 "function play(c){const s=st[c];clearInterval(s.timer);s.timer=setInterval(()=>{s.f=(s.f+1)%meta[c].n;show(c);},meta[c].ms);s.playing=true;document.getElementById('play'+c).textContent='暫停';}\n"
 "function pause(c){const s=st[c];clearInterval(s.timer);s.playing=false;document.getElementById('play'+c).textContent='播放';}\n"
 "function toggle(c){st[c].playing?pause(c):play(c);}\n"
 "function step(c,d){pause(c);st[c].f=(st[c].f+d+meta[c].n)%meta[c].n;show(c);}\n"
 "function jump(c,i){pause(c);st[c].f=i;show(c);}\n"
 "function replay(c){st[c].f=0;show(c);if(!st[c].playing)play(c);}\n"
 "function cycleBg(c){const s=st[c];s.bgi=(s.bgi+1)%bgs.length;document.getElementById('stage'+c).style.background=bgs[s.bgi];}\n"
 "meta.forEach((_,c)=>{show(c);play(c);});\n</script></body></html>")
out=ROOT/'森語龍祭司-全動作展示.html'
out.write_text(''.join(parts))
print('showcase',out.stat().st_size)
