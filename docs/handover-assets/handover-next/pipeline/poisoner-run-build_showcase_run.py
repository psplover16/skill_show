import base64, io, os, shutil
from PIL import Image
root=os.path.expanduser('~/workspace/skill-show-poisoner-run')
out=os.path.expanduser('~/workspace/your_files/skill-show-goblin-poisoner-run-v1-20270101')
atlas=Image.open(f'{root}/out-final/atlas-move-3072x384.png').convert('RGBA')
# quantized embedded copy only (source atlas untouched)
q=atlas.quantize(colors=256,method=Image.FASTOCTREE)
buf=io.BytesIO(); q.save(buf,format='PNG',optimize=True)
b64=base64.b64encode(buf.getvalue()).decode()
print('embedded quantized png bytes',len(buf.getvalue()),'b64 chars',len(b64))
html=f'''<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>哥布林毒藥師 — 移動（跑步）</title>
<style>
body{{margin:0;background:#182030;color:#eef2f8;font-family:system-ui,"Noto Sans TC",sans-serif;display:flex;flex-direction:column;align-items:center;padding:20px;box-sizing:border-box}}
h1{{font-size:20px;margin:0 0 4px}} .sub{{color:#aebbd2;font-size:14px;margin-bottom:14px}}
.stage{{width:384px;max-width:100%;aspect-ratio:1/1;background:#24304a;border:1px solid #4a5d82;border-radius:8px;overflow:hidden}}
.sprite{{width:100%;height:100%;background-image:url(data:image/png;base64,{b64});background-size:800% 100%;background-repeat:no-repeat;image-rendering:auto}}
.controls{{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;align-items:center;margin-top:14px;max-width:560px}}
button{{background:#2c3c5e;color:#eef2f8;border:1px solid #5a6f99;border-radius:6px;padding:8px 14px;font-size:15px;cursor:pointer}}
button:hover{{background:#3a4f7a}}
.count{{font-size:16px;min-width:52px;text-align:center}}
label{{font-size:14px;color:#aebbd2}} input{{width:64px;padding:6px;border-radius:6px;border:1px solid #5a6f99;background:#101827;color:#eef2f8;font-size:15px}}
.note{{color:#8fa0bd;font-size:13px;margin-top:12px;text-align:center;line-height:1.6}}
</style></head><body>
<h1>哥布林毒藥師 — 移動（跑步）</h1>
<div class="sub">高等・遠程｜8 格循環｜跑步試做</div>
<div class="stage"><div class="sprite" id="sprite"></div></div>
<div class="controls">
<button id="prev" type="button">前一格</button>
<button id="toggle" type="button">暫停</button>
<button id="replay" type="button">重新播放</button>
<button id="next" type="button">後一格</button>
<span class="count" id="count">1/8</span>
</div>
<div class="controls">
<label for="ms">每格毫秒</label><input id="ms" type="number" min="30" max="1000" step="1" value="100">
<button id="copy" type="button">複製秒數</button>
</div>
<div class="note">按「前一格／後一格」會自動暫停。圖集 3072×384、每格 384×384 原尺寸。</div>
<script>
(function(){{
var total=8, frame=0, playing=true, timer=null;
var sprite=document.getElementById('sprite'), count=document.getElementById('count'),
toggle=document.getElementById('toggle'), ms=document.getElementById('ms');
function render(){{
  sprite.style.backgroundPosition=(frame*100/(total-1))+'% 0%';
  count.textContent=(frame+1)+'/'+total;
  toggle.textContent=playing?'暫停':'播放';
}}
function stop(){{ if(timer){{clearInterval(timer);timer=null;}} }}
function start(){{
  stop();
  var v=parseInt(ms.value,10); if(!(v>=30&&v<=1000)) v=100;
  timer=setInterval(function(){{ frame=(frame+1)%total; render(); }},v);
}}
function pause(){{ playing=false; stop(); render(); }}
document.getElementById('prev').addEventListener('click',function(){{ frame=(frame+total-1)%total; pause(); }});
document.getElementById('next').addEventListener('click',function(){{ frame=(frame+1)%total; pause(); }});
toggle.addEventListener('click',function(){{ playing=!playing; if(playing) start(); else stop(); render(); }});
document.getElementById('replay').addEventListener('click',function(){{ frame=0; playing=true; start(); render(); }});
ms.addEventListener('change',function(){{ if(playing) start(); }});
document.getElementById('copy').addEventListener('click',function(){{
  var v=parseInt(ms.value,10); if(!(v>=30&&v<=1000)) v=100;
  var text='哥布林毒藥師 移動（跑步）：'+(v/1000).toFixed(3)+' 秒/格，8 格總長 '+(v*8/1000).toFixed(3)+' 秒';
  if(navigator.clipboard&&navigator.clipboard.writeText) navigator.clipboard.writeText(text);
  this.textContent='已複製'; var btn=this; setTimeout(function(){{btn.textContent='複製秒數';}},1200);
}});
render(); start();
}})();
</script></body></html>'''
path=os.path.join(out,'哥布林毒藥師-跑步展示-v1-20270101.html')
open(path,'w',encoding='utf-8').write(html)
print(path,os.path.getsize(path))
# package deliverables with fresh names
shutil.copy(f'{root}/out-final/frames-labeled.png',os.path.join(out,'哥布林毒藥師-跑步逐格圖-v1-20270101.png'))
shutil.copy(f'{root}/out-final/move.gif',os.path.join(out,'哥布林毒藥師-跑步-v1-20270101.gif'))
shutil.copy(f'{root}/out-final/atlas-move-3072x384.png',os.path.join(out,'哥布林毒藥師-atlas-move-3072x384-v1-20270101.png'))
shutil.copy(f'{root}/../skill-show-poisoner-walk/work/poisoner-input-1024-magenta.png',os.path.join(out,'哥布林毒藥師-主圖輸入1024洋紅-v1-20270101.png'))
shutil.copy(f'{root}/work/video-prompt-run-v2.txt',os.path.join(out,'影片prompt-v1.txt'))
shutil.copy(f'{root}/out-final/qc.json',os.path.join(out,'qc-v1.json'))
