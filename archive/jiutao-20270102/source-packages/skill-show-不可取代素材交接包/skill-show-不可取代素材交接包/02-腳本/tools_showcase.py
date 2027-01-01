import sys, base64, html
# argv: atlas_png out_html title subtitle frames ms
atlas, out, title, subtitle = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
frames, ms = int(sys.argv[5]), int(sys.argv[6])
b64 = base64.b64encode(open(atlas,'rb').read()).decode()
doc = f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
body{{font-family:sans-serif;background:#1c1c22;color:#eee;text-align:center;margin:24px}}
.stage{{width:384px;height:384px;margin:16px auto;background:repeating-conic-gradient(#333 0% 25%,#444 0% 50%) 0 0/48px 48px;position:relative}}
#spr{{width:384px;height:384px;background-image:url(data:image/png;base64,{b64});background-repeat:no-repeat;background-size:{384*frames}px 384px;image-rendering:auto}}
button{{font-size:16px;margin:4px;padding:8px 16px;cursor:pointer}}
#counter{{font-size:20px;margin:8px}}
.note{{color:#bbb;max-width:640px;margin:12px auto;text-align:left;line-height:1.6}}
</style></head><body>
<h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p>
<div class="stage"><div id="spr"></div></div>
<div id="counter">1 / {frames}</div>
<div>
<button id="prevAction" disabled>上一招</button>
<button id="prevFrame">上一格</button>
<button id="play">播放</button>
<button id="pause">暫停</button>
<button id="replay">重新播放</button>
<button id="nextFrame">下一格</button>
<button id="nextAction" disabled>下一招</button>
</div>
<p class="note">規格：{frames} 格、每格 384×384、{ms}ms/格、總長 {frames*ms/1000:.2f} 秒、不循環（播完停在末格）。本頁僅含本次交付動作，故「上一招／下一招」停用。圖集以原尺寸 384px 播放，未縮小。</p>
<script>
const FRAMES={frames}, MS={ms}; let f=0, timer=null;
const spr=document.getElementById('spr'), counter=document.getElementById('counter');
function show(){{spr.style.backgroundPosition=(-f*384)+'px 0';counter.textContent=(f+1)+' / '+FRAMES;}}
function stop(){{if(timer){{clearInterval(timer);timer=null;}}}}
function play(){{stop(); if(f>=FRAMES-1) f=0; show();
 timer=setInterval(()=>{{ if(f>=FRAMES-1){{stop();return;}} f++; show(); if(f>=FRAMES-1) stop(); }},MS);}}
document.getElementById('play').onclick=play;
document.getElementById('pause').onclick=stop;
document.getElementById('replay').onclick=()=>{{f=0;show();play();}};
document.getElementById('prevFrame').onclick=()=>{{stop();f=Math.max(0,f-1);show();}};
document.getElementById('nextFrame').onclick=()=>{{stop();f=Math.min(FRAMES-1,f+1);show();}};
show();
</script></body></html>"""
open(out,'w',encoding='utf-8').write(doc)
print(out, len(doc))
