#!/usr/bin/env python3
import base64, os
base = os.path.dirname(os.path.abspath(__file__))
def b64(p):
    with open(os.path.join(base, p), "rb") as f:
        return base64.b64encode(f.read()).decode()
comp = b64("out/atlas/atlas-racial-a3-composite-6144x384-16f.png")
body = b64("out/atlas/atlas-racial-a3-body-6144x384-16f.png")
html = """<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>潮汐龍巫 racial A3 展示</title>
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
<h1>潮汐龍巫 racial A3（潮汐詠唱）</h1>
<div class="sub">take2 轉換版　16 格　105ms/格　每格 384×384 原尺寸　珍珠光暈後製（第5格起亮、第11格最亮、第15格回正常）</div>
<div class="stage"><div id="view"><div id="sprite"></div></div></div>
<div class="controls">
<button id="verComp" class="on">合成版（身體+光暈）</button><button id="verBody">身體版（無光暈）</button>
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
<div class="strip"><h2>16 格逐格（來源格號 0-based：0,3,6,10,18,26,34,40,46,52,58,66,74,82,89,94）</h2>
<img id="strip16" alt="16格逐格圖"></div>
<script>
const ATLAS={comp:"data:image/png;base64,__COMP__",body:"data:image/png;base64,__BODY__"};
const SRC=[0,3,6,10,18,26,34,40,46,52,58,66,74,82,89,94];
const PHASE=['蓄勢','蓄勢','蓄勢','蓄勢','舉杖上升','舉杖上升','舉杖上升','高峰','高峰','高峰','高峰','回落','回落','回落','回起始','回起始'];
let ver='comp',frame=0,playing=true,flipped=false,zoom=1,timer=null;
const sprite=document.getElementById('sprite'),view=document.getElementById('view'),
info=document.getElementById('info'),playBtn=document.getElementById('play');
document.getElementById('strip16').src=ATLAS.comp;
function draw(){
  sprite.style.backgroundImage=`url(${ATLAS[ver]})`;
  const cell=384*zoom;
  sprite.style.width=sprite.style.height=cell+'px';
  sprite.style.backgroundSize=`${cell*16}px ${cell}px`;
  sprite.style.backgroundPosition=`${-cell*frame}px 0`;
  sprite.style.transform=`scaleX(${flipped?-1:1})`;
  info.textContent=`${ver==='comp'?'合成版':'身體版'}　第 ${frame+1} / 16 格（${PHASE[frame]}，來源第 ${SRC[frame]} 格）　105ms/格　全長 1.68 秒　${playing?'播放中':'已暫停'}`;
  playBtn.textContent=playing?'暫停':'播放';
}
function stop(){if(timer){clearInterval(timer);timer=null}}
function start(){stop();timer=setInterval(()=>{frame=(frame+1)%16;draw()},105)}
function pause(){playing=false;stop();draw()}
playBtn.onclick=()=>{playing=!playing;playing?start():stop();draw()};
document.getElementById('prev').onclick=()=>{pause();frame=(frame-1+16)%16;draw()};
document.getElementById('next').onclick=()=>{pause();frame=(frame+1)%16;draw()};
document.getElementById('replay').onclick=()=>{frame=0;playing=true;start();draw()};
document.getElementById('flip').onclick=e=>{flipped=!flipped;e.target.textContent=flipped?'向右看':'向左看';draw()};
function setVer(v){ver=v;
  document.getElementById('verComp').classList.toggle('on',v==='comp');
  document.getElementById('verBody').classList.toggle('on',v==='body');
  document.getElementById('strip16').src=ATLAS[v];draw()}
document.getElementById('verComp').onclick=()=>setVer('comp');
document.getElementById('verBody').onclick=()=>setVer('body');
document.querySelectorAll('.bg').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('.bg').forEach(x=>x.classList.remove('on'));b.classList.add('on');
  if(b.dataset.bg==='checker'){view.style.background='repeating-conic-gradient(#3a4353 0% 25%,#232a36 0% 50%) 0 0/24px 24px'}
  else view.style.background=b.dataset.bg;});
document.getElementById('zoom').onclick=e=>{zoom=zoom===1?2:1;
  view.style.width=view.style.height=(384*zoom)+'px';
  e.target.textContent=zoom===1?'放大 2 倍':'回原尺寸';draw()};
start();draw();
</script></body></html>"""
html = html.replace("__COMP__", comp).replace("__BODY__", body)
out = os.path.join(base, "out", "潮汐龍巫-racial-A3-展示.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(html)
print(out, os.path.getsize(out))
