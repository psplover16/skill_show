#!/usr/bin/env python3
import base64, os
base = os.path.dirname(os.path.abspath(__file__))
def b64(p):
    with open(os.path.join(base, p), "rb") as f:
        return base64.b64encode(f.read()).decode()
atlas16 = b64("out-v7/atlas/atlas-idle-a3-6144x384-16f-quantized-v7.png")
atlas8 = b64("out/atlas/atlas-idle-a3-3072x384-quantized-v1.png")
html = """<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>潮汐龍巫 idle A3 展示</title>
<style>
body{font-family:system-ui,"Noto Sans TC",sans-serif;background:#14181f;color:#e8ecf2;margin:0;padding:24px;text-align:center}
h1{font-size:22px;margin:0 0 4px}.sub{color:#9aa7b8;font-size:14px;margin-bottom:16px}
.stage{display:inline-block;padding:12px;border-radius:12px;background:#1c222c}
#view{width:384px;height:384px;margin:0 auto;position:relative;overflow:hidden;background:#232a36}
#sprite{width:384px;height:384px;background-repeat:no-repeat;image-rendering:auto}
.controls{margin:14px 0;display:flex;gap:8px;justify-content:center;flex-wrap:wrap}
button{background:#2a3342;color:#e8ecf2;border:1px solid #3d4a5f;border-radius:8px;padding:8px 14px;font-size:15px;cursor:pointer}
button:hover{background:#35425a}button.on{background:#1f6f8b;border-color:#2a9ec4}
#info{font-size:15px;color:#c6d2e0;min-height:22px}
.strip{margin:22px auto 0;max-width:1560px;text-align:left}
.strip h2{font-size:16px;color:#9aa7b8}
.strip img{width:100%;background:#232a36;border-radius:8px}
</style></head><body>
<h1>潮汐龍巫 idle A3</h1>
<div class="sub">16 格定案版（v7 腳底固定版轉換）／可切換 8 格舊版對照　每格 384×384 原尺寸</div>
<div class="stage"><div id="view"><div id="sprite"></div></div></div>
<div class="controls">
<button id="ver16" class="on">16 格版</button><button id="ver8">8 格版</button>
<button id="prev">◀ 前一格</button><button id="play">暫停</button>
<button id="next">後一格 ▶</button><button id="replay">重新播放</button>
<button id="flip">向左看</button>
</div>
<div class="controls">
<button data-bg="#232a36" class="bg on">深色底</button>
<button data-bg="#f2f2f2" class="bg">白底</button>
<button data-bg="#ff00ff" class="bg">洋紅底</button>
<button data-bg="checker" class="bg">透明格紋</button>
<button id="zoom">放大 2 倍</button>
</div>
<div id="info"></div>
<div class="strip"><h2>16 格逐格（來源格號 0,9,16,21,26,31,37,44,51,58,63,67,72,77,82,88）</h2>
<img id="strip16" alt="16格逐格圖"></div>
<script>
const ATLAS={16:"data:image/png;base64,__ATLAS16__",8:"data:image/png;base64,__ATLAS8__"};
const SRC={16:[0,9,16,21,26,31,37,44,51,58,63,67,72,77,82,88],8:[0,16,26,37,51,63,72,82]};
let ver=16,frame=0,playing=true,flipped=false,zoom=1,timer=null;
const sprite=document.getElementById('sprite'),view=document.getElementById('view'),
info=document.getElementById('info'),playBtn=document.getElementById('play');
document.getElementById('strip16').src=ATLAS[16];
function ms(){return ver===16?88:175}
function draw(){
  sprite.style.backgroundImage=`url(${ATLAS[ver]})`;
  const cell=384*zoom;
  sprite.style.width=sprite.style.height=cell+'px';
  sprite.style.backgroundSize=`${cell*ver}px ${cell}px`;
  sprite.style.backgroundPosition=`${-cell*frame}px 0`;
  sprite.style.transform=`scaleX(${flipped?-1:1})`;
  info.textContent=`${ver} 格版　第 ${frame+1} / ${ver} 格（來源第 ${SRC[ver][frame]} 格）　${ms()}ms/格　全長 ${(ver*ms()/1000).toFixed(2)} 秒　${playing?'播放中':'已暫停'}`;
  playBtn.textContent=playing?'暫停':'播放';
}
function stop(){if(timer){clearInterval(timer);timer=null}}
function start(){stop();timer=setInterval(()=>{frame=(frame+1)%ver;draw()},ms())}
function pause(){playing=false;stop();draw()}
playBtn.onclick=()=>{playing=!playing;playing?start():stop();draw()};
document.getElementById('prev').onclick=()=>{pause();frame=(frame-1+ver)%ver;draw()};
document.getElementById('next').onclick=()=>{pause();frame=(frame+1)%ver;draw()};
document.getElementById('replay').onclick=()=>{frame=0;playing=true;start();draw()};
document.getElementById('flip').onclick=e=>{flipped=!flipped;e.target.textContent=flipped?'向右看':'向左看';draw()};
function setVer(v){ver=v;frame=0;
  document.getElementById('ver16').classList.toggle('on',v===16);
  document.getElementById('ver8').classList.toggle('on',v===8);
  if(playing)start();draw()}
document.getElementById('ver16').onclick=()=>setVer(16);
document.getElementById('ver8').onclick=()=>setVer(8);
document.querySelectorAll('.bg').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('.bg').forEach(x=>x.classList.remove('on'));b.classList.add('on');
  if(b.dataset.bg==='checker'){view.style.background='repeating-conic-gradient(#3a4353 0% 25%,#232a36 0% 50%) 0 0/24px 24px'}
  else view.style.background=b.dataset.bg;});
document.getElementById('zoom').onclick=e=>{zoom=zoom===1?2:1;
  view.style.width=view.style.height=(384*zoom)+'px';
  e.target.textContent=zoom===1?'放大 2 倍':'回原尺寸';draw()};
start();draw();
</script></body></html>"""
html = html.replace("__ATLAS16__", atlas16).replace("__ATLAS8__", atlas8)
out = os.path.join(base, "out-v7", "潮汐龍巫-idle-A3-展示-v7.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(html)
print(out, os.path.getsize(out))
