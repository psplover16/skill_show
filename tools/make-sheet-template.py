#!/usr/bin/env python3
"""Build 哥布林小賊 2D 連續圖 atlases at 384px/frame, showcase only.

Unified goblin appearance: stocky, green, pointy ears, 3/4 face right,
brown leather vest+belt, no cape/sleeveless/no pauldron/no bracer, whole
green arm exposed; left (far) waist horn curved 30deg, tip down when
hanging, bell up when blowing; right hand reverse-grips dagger always.
Action1 walk 8f, action2 dagger top-down slash 8f,
action3 rally 12f (dagger not stowed, left hand horn).
"""
import base64
import io
import os

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(__file__), "..")
SRC_DIR = os.path.join(ROOT, "assets-src/goblin-knife-sheet")
OUT_DIR = SRC_DIR
YOUR = os.path.join(ROOT, "..", "your_files", "roguelike-game")
ART_JS = os.path.join(ROOT, "src/goblin-knife-sheet-art.js")
FRAME = 384
SOURCES = {
    "idle": ("media-generation-2d-sprite-sheet-8-frames-in-4x-0-"
             "ffd34dfc-a3f8-4b5c-abe2-171831e1cf25.webp", 4),
    "attack": ("media-generation-2d-sprite-sheet-8-frames-in-4x-0-"
               "59eec4c9-dee5-4feb-ae5b-116d741b464e.webp", 4),
    "rally": ("media-generation-2d-sprite-sheet-12-frames-in-6-0-"
              "4f5d601e-103a-4374-83ce-670451b0a07f.webp", 6),
}


def chroma_key(im):
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    magenta = np.minimum(r, b) - g
    # tighter key + stronger despill: no pink fringe halo behind body
    alpha = np.clip((85 - magenta) / 45.0, 0, 1)
    spill = np.clip(magenta - 10, 0, 255)
    out = np.dstack([np.clip(r - spill, 0, 255), g,
                     np.clip(b - spill, 0, 255),
                     (alpha * 255).astype(np.int16)])
    img = Image.fromarray(out.astype(np.uint8), "RGBA")
    # erode alpha by 1px to shave the noisy edge ring
    from PIL import ImageFilter
    al = img.getchannel("A").filter(ImageFilter.MinFilter(3))
    # kill remaining semi-transparent fringe
    al = al.point(lambda v: 0 if v < 90 else v)
    img.putalpha(al)
    return img


def clear(img, x0, x1, y0, y1):
    a = np.asarray(img).copy()
    a[y0:y1, x0:x1, 3] = 0
    return Image.fromarray(a, "RGBA")


def frames_of(name):
    fname, cols = SOURCES[name]
    sheet = chroma_key(Image.open(os.path.join(SRC_DIR, fname)))
    frames = []
    for i in range(cols * 2):
        cx, cy = (i % cols) * FRAME, (i // cols) * FRAME
        crop = sheet.crop((cx, cy, cx + FRAME, cy + FRAME))
        small = crop.resize((round(FRAME * 0.84), round(FRAME * 0.84)),
                            Image.LANCZOS)
        canvas = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
        canvas.alpha_composite(small, ((FRAME - small.width) // 2, FRAME - small.height))
        canvas = clear(canvas, 0, FRAME, 374, FRAME)
        if i >= cols:
            # bottom row: remove isolated top neighbor-bleed components
            _a = np.asarray(canvas).copy()
            _seen = np.zeros(_a.shape[:2], bool)
            for _y in range(110):
                for _x in range(FRAME):
                    if _a[_y, _x, 3] > 30 and not _seen[_y, _x]:
                        _stack, _pts, _touch = [(_y, _x)], [], False
                        _seen[_y, _x] = True
                        while _stack:
                            _cy, _cx = _stack.pop(); _pts.append((_cy, _cx))
                            if _cy >= 100: _touch = True
                            for _dy, _dx in ((1,0),(-1,0),(0,1),(0,-1)):
                                _ny, _nx = _cy+_dy, _cx+_dx
                                if 0 <= _ny < 130 and 0 <= _nx < FRAME and not _seen[_ny, _nx] and _a[_ny, _nx, 3] > 30:
                                    _seen[_ny, _nx] = True; _stack.append((_ny, _nx))
                        if not _touch:
                            for _py, _px in _pts: _a[_py, _px, 3] = 0
            canvas = Image.fromarray(_a, "RGBA")
        # neighbor-cell bleed fragments at frame edges (body x>=50)
        canvas = clear(canvas, 0, 18, 0, FRAME)
        canvas = clear(canvas, 366, FRAME, 0, FRAME)
        # rally sound waves fade pink; recolor pinkish wave px to cream
        a = np.asarray(canvas).copy()
        r, g, b, al = (a[:, :, 0].astype(int), a[:, :, 1].astype(int),
                       a[:, :, 2].astype(int), a[:, :, 3])
        wave = np.zeros(al.shape, bool); wave[:220, 240:] = True
        pink = wave & (al > 30) & (r > 140) & (b > 90) & (g < r - 25)
        a[pink, 0] = 245; a[pink, 1] = 228; a[pink, 2] = 195
        frames.append(Image.fromarray(a, "RGBA"))
    return frames


def atlas_of(frames):
    atlas = Image.new("RGBA", (FRAME * len(frames), FRAME), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        atlas.alpha_composite(f, (i * FRAME, 0))
    return atlas


def preview(atlas, cols, cell, path):
    n = atlas.width // FRAME
    rows = (n + cols - 1) // cols
    prev = Image.new("RGB", (cols * (cell + 10) + 10,
                             rows * (cell + 10) + 10), (23, 28, 43))
    d = ImageDraw.Draw(prev)
    for i in range(n):
        fr = atlas.crop((i * FRAME, 0, i * FRAME + FRAME, FRAME)).resize(
            (cell, cell), Image.LANCZOS)
        x = 10 + (i % cols) * (cell + 10)
        y = 10 + (i // cols) * (cell + 10)
        prev.paste(fr, (x, y), fr)
        d.rectangle([x, y, x + cell - 1, y + cell - 1],
                    outline=(255, 210, 77))
        d.text((x + 8, y + 6), str(i + 1), fill=(255, 210, 77))
    prev.save(path)
    print("preview", path, prev.size)


def b64_png(img):
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def main():
    idle = frames_of("idle")
    idle[7] = idle[0].copy()
    attack = frames_of("attack")
    rally = frames_of("rally")
    attack[0] = idle[0].copy()
    attack[7] = idle[0].copy()
    rally[11] = idle[0].copy()
    atlases = {"idle": atlas_of(idle), "attack": atlas_of(attack),
               "rally": atlas_of(rally)}
    labels = {"idle": "靜態待機", "attack": "攻擊揮砍", "rally": "吹號角群起"}
    for name, atlas in atlases.items():
        p = os.path.join(OUT_DIR, f"atlas-{name}-{atlas.width}x384.png")
        atlas.save(p)
        print("atlas", p, atlas.size, os.path.getsize(p), "bytes")
        atlas.save(os.path.join(
            YOUR, f"哥布林刀手-{labels[name]}圖集{atlas.width}x384.png"))
        preview(atlas, 4 if name != "rally" else 6,
                288 if name != "rally" else 240,
                os.path.join(YOUR, f"哥布林刀手-{labels[name]}對照384.png"))

    js = """// 哥布林刀手 2D 連續圖 (384px/frame), showcase only.
// Unified goblin appearance; right hand sling with stone, waist stone
// pouch, left far-waist horn tip-down hanging / bell-up blowing.
// Idle sway 8f / sling attack 8f / rally 12f.
// Built by tools/make-goblin-knife-sheet.py.
(function(){
var FRAME_W=384;
var SHEETS={
 'gob-knife-static':{frames:8,atlasW:3072,atlasH:384,
   src:'data:image/png;base64,__IDLE_B64__',
   phases:['基準站姿','身體微下沉','下沉最低','開始回升',
    '回到基準','身體微上提','開始下沉','接近基準・循環']},
 'gob-knife-attack':{frames:8,atlasW:3072,atlasH:384,
   src:'data:image/png;base64,__ATTACK_B64__',
   phases:['肩扛寬刃大刀・右手握柄','右手握緊下壓蓄力','右手把大刀從肩上舉起','右手高舉大刀過頭','右手由上至下揮砍・刀光','砍到底・接觸格','右手收刀','大刀放回右肩']},
 'gob-knife-rally':{frames:12,atlasW:4608,atlasH:384,
   src:'data:image/png;base64,__RALLY_B64__',
   phases:['肩扛寬刃大刀站姿','左手取左腰號角','舉號角湊嘴・開口朝上',
    '吹響號角！音波擴散','吹響號角！音波擴大','音波向外擴大',
    '音波淡出・收尾','放下號角','號角掛回左腰','左手垂放',
    '恢復站姿','回到靜態']}
};
Object.keys(SHEETS).forEach(function(k){
  var im=new Image();im.src=SHEETS[k].src;SHEETS[k].img=im;});
function sheetFor(kind){return SHEETS[kind]||SHEETS['gob-knife-static'];}
function frameAt(kind,t,dur){
  var s=sheetFor(kind);
  var pr=Math.max(0,Math.min(0.9999,t/(dur||2.4)));
  return Math.floor(pr*s.frames);
}
function phaseFor(kind,pr){
  var s=sheetFor(kind),f=Math.min(s.frames-1,Math.floor(pr*s.frames));
  return '第 '+(f+1)+' / '+s.frames+' 格 · '+s.phases[f];
}
function drawFrame(ctx,kind,frame,cx,gy,size,face){
  var s=sheetFor(kind),img=s.img;
  if(!img.complete||!img.naturalWidth)return false;
  ctx.save();ctx.translate(cx,gy);ctx.scale(face,1);
  ctx.drawImage(img,frame*FRAME_W,0,FRAME_W,FRAME_W,-size/2,-size,size,size);
  ctx.restore();return true;
}
function thumb(ctx){
  ctx.clearRect(0,0,84,84);
  drawFrame(ctx,'gob-knife-static',0,52,82,80,1);
}
function draw(o){
  var ctx=o.ctx,face=o.faceDir,gy=486;
  var dur=o.action.dur||2.4;
  var kind=o.action.kind,frame=frameAt(kind,o.t,dur);
  var pr=Math.min(0.9999,o.t/dur);
  ctx.fillStyle='#ffe9a8';ctx.font='bold 17px sans-serif';ctx.textAlign='right';
  ctx.fillText('2D連續圖384 · 哥布林刀手（展示討論）',934,36);ctx.textAlign='left';
  o.drawPlayer(480+face*150,gy,face,0,false,0);
  drawFrame(ctx,kind,frame,480-face*168,gy,384,face);
  ctx.fillStyle='#fff';ctx.font='bold 24px sans-serif';ctx.textAlign='left';
  ctx.fillText(o.entry.name+' · '+o.action.name,26,42);
  ctx.fillStyle='#c7d0e8';ctx.font='bold 18px sans-serif';
  ctx.fillText(phaseFor(kind,pr),26,72);
  return true;
}
window.GoblinKnifeSheetArt={draw:draw,thumb:thumb,frameAt:frameAt,
  phaseFor:phaseFor,sheets:SHEETS,frameW:FRAME_W};
})();
"""
    js = js.replace("__IDLE_B64__", b64_png(atlases["idle"]))
    js = js.replace("__ATTACK_B64__", b64_png(atlases["attack"]))
    js = js.replace("__RALLY_B64__", b64_png(atlases["rally"]))
    with open(ART_JS, "w", encoding="utf-8") as fh:
        fh.write(js)
    print("art js", ART_JS, len(js), "bytes")


if __name__ == "__main__":
    main()
