#!/usr/bin/env python3
"""重建墮落精靈高等五隻展示頁（docs/showcase-20270101/elf-*.html）。

原則：只讀 families/elf/<monster>/monster.json 與 atlas-*.png.b64，
把圖集原 bytes 內嵌（不裁切、不縮放、不重新壓縮、不量化），
顯示 384px 原尺寸、全中文標籤、格數顯示、前後格、暫停/播放、重新播放、秒數可調。
用法：python3 tools/build-elf-high-showcase-20270102.py
"""
import base64, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONSTERS = ['elf-blood-berserker', 'elf-tree-watcher', 'elf-panther-tamer',
            'elf-tide-maiden', 'elf-shadow-panther']

def flatten(actions):
    out = []
    for key, a in actions.items():
        out.append((key, a))
        p = a.get('projectile')
        if p:
            out.append((key + '-body', {'label': p.get('bodyLabel', key + ' 本體'),
                        'atlas': p['bodyAtlas'], 'frames': p['frames'],
                        'durationSec': a['durationSec'], 'loop': a.get('loop', False)}))
            out.append((key + '-projectile', {'label': p.get('label', key + ' 投射物'),
                        'atlas': p['atlas'], 'frames': p['frames'],
                        'durationSec': a['durationSec'], 'loop': a.get('loop', False)}))
            out.append((key + '-combined', {'label': p.get('combinedLabel', key + ' 合成'),
                        'atlas': p['combinedAtlas'], 'frames': p['frames'],
                        'durationSec': a['durationSec'], 'loop': a.get('loop', False)}))
        w = a.get('wave')
        if w:
            out.append((key + '-wave', {'label': w.get('label', key + ' 海浪'),
                        'atlas': w['atlas'], 'frames': w['frames'],
                        'durationSec': a['durationSec'], 'loop': False}))
            for sk, seg in w.get('segments', {}).items():
                out.append((key + '-wave-' + sk,
                            {'label': seg.get('label', '海浪' + sk),
                             'atlas': seg['atlas'], 'frames': seg['frames'],
                             'durationSec': a['durationSec'] * seg['frames'] / w['frames'],
                             'loop': False}))
    return out

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
body{font-family:system-ui,"Noto Sans TC",sans-serif;background:#181820;color:#eee;margin:16px}
h1{font-size:20px}.grid{display:flex;flex-wrap:wrap;gap:16px}
.card{background:#23232e;border:1px solid #3a3a4a;border-radius:10px;padding:10px;width:404px;max-width:100%;box-sizing:border-box}
.view{width:384px;height:384px;max-width:100%;aspect-ratio:1;background:repeating-conic-gradient(#2c2c38 0 25%,#24242f 0 50%) 0 0/32px 32px;overflow:hidden}
.view img{height:100%;max-width:none;image-rendering:auto}
.label{font-weight:700;margin:8px 0 4px}.meta{color:#bdbdc9;font-size:13px;white-space:pre-wrap;word-break:break-all}
button,input{font-size:14px;margin:2px}
</style></head><body>
<h1>__TITLE__（共 __COUNT__ 招，384px 原尺寸）</h1>
<p>圖集原圖內嵌，未裁切、未縮放、未重新壓縮。窄螢幕等比縮小顯示，不裁切。</p>
<div class="grid" id="grid"></div>
<script>
const DATA=__DATA__;
const grid=document.getElementById('grid');
DATA.forEach(d=>{
  const card=document.createElement('div');card.className='card';
  card.innerHTML=`<div class="view"><img alt=""></div>
  <div class="label">${d.label}</div>
  <div class="meta">${d.atlas}｜${d.frames}格｜<span class="fc">1/${d.frames}</span></div>
  <div><button class="prev">前一格</button><button class="play">暫停</button>
  <button class="replay">重新播放</button><button class="next">下一格</button>
  <label>秒數 <input type="number" step="0.01" min="0.05" value="${d.durationSec}"></label></div>
  <div class="meta">${d.notes||''}</div>`;
  grid.appendChild(card);
  const img=card.querySelector('img'),fc=card.querySelector('.fc'),
        playBtn=card.querySelector('.play'),sec=card.querySelector('input');
  img.src=d.src;let frame=0,playing=true,timer=null;
  function show(){const w=card.querySelector('.view').clientWidth;
    img.style.width=(w*d.frames)+'px';
    img.style.transform=`translateX(${-frame*w}px)`;
    fc.textContent=(frame+1)+'/'+d.frames;}
  function tick(){frame++;if(frame>=d.frames){if(d.loop){frame=0}else{frame=d.frames-1;pause();}}show();}
  function start(){clearInterval(timer);timer=setInterval(tick,Math.max(10,parseFloat(sec.value)*1000/d.frames));}
  function pause(){playing=false;playBtn.textContent='播放';clearInterval(timer);}
  playBtn.onclick=()=>{if(playing){pause()}else{playing=true;playBtn.textContent='暫停';start();}};
  card.querySelector('.replay').onclick=()=>{frame=0;show();playing=true;playBtn.textContent='暫停';start();};
  card.querySelector('.prev').onclick=()=>{pause();frame=(frame-1+d.frames)%d.frames;show();};
  card.querySelector('.next').onclick=()=>{pause();frame=(frame+1)%d.frames;show();};
  sec.onchange=()=>{if(playing)start();};
  img.onload=show;show();start();
});
</script></body></html>
"""

for slug in MONSTERS:
    mdir = os.path.join(ROOT, 'families', 'elf', slug)
    with open(os.path.join(mdir, 'monster.json'), encoding='utf-8') as f:
        monster = json.load(f)
    data = []
    for key, a in flatten(monster['actions']):
        b64path = os.path.join(mdir, a['atlas'] + '.b64')
        with open(b64path, encoding='utf-8') as f:
            b64 = f.read().strip()
        raw = base64.b64decode(b64)
        assert raw[:8] == b'\x89PNG\r\n\x1a\n', b64path
        data.append({'key': key, 'label': a.get('label', key), 'atlas': a['atlas'],
                     'frames': a['frames'], 'durationSec': a['durationSec'],
                     'loop': bool(a.get('loop')), 'notes': a.get('notes', ''),
                     'src': 'data:image/png;base64,' + b64})
    html = (TEMPLATE.replace('__TITLE__', monster.get('displayName', slug))
            .replace('__COUNT__', str(len(data)))
            .replace('__DATA__', json.dumps(data, ensure_ascii=False)))
    out = os.path.join(ROOT, 'docs', 'showcase-20270101', slug + '.html')
    with open(out, 'w', encoding='utf-8') as f:
        f.write(html)
    print(slug, len(data), 'actions', os.path.getsize(out), 'bytes')
