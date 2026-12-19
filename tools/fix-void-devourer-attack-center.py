#!/usr/bin/env python3
"""吞噬者普攻調回中間:整支10格統一左移31px還原靠右試版前位置
(左腳錨點271->240,邊距全>=40)。另出巨口吞噬逐格格線圖。
一次性變換,重跑前需還原圖集。"""
import base64, io, json, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
MON = ROOT / "families/void/void-devourer"
OUT = pathlib.Path.home() / "workspace/your_files"
DX = -31

def load(p):
    return Image.open(io.BytesIO(base64.b64decode(p.read_text()))).convert("RGBA")

def sheet(frames, title, fname, cols=5):
    font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 30)
    font_s = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 24)
    W, H, TOP, LAB = 384, 384, 56, 44
    rows = (len(frames) + cols - 1) // cols
    img = Image.new("RGB", (W * cols, TOP + (H + LAB) * rows), (34, 36, 44))
    dr = ImageDraw.Draw(img)
    dr.text((12, 12), title, font=font_s, fill=(255, 255, 255))
    for i, f in enumerate(frames):
        cx, cy = (i % cols) * W, TOP + (i // cols) * (H + LAB)
        dr.text((cx + 8, cy + 6), f"第{i+1}格", font=font, fill=(255, 220, 80))
        oy = cy + LAB
        for yy in range(0, H, 48):
            for xx in range(0, W, 48):
                if (xx // 48 + yy // 48) % 2:
                    dr.rectangle([cx + xx, oy + yy, cx + xx + 47, oy + yy + 47], fill=(58, 60, 70))
        img.paste(f, (cx, oy), f)
        dr = ImageDraw.Draw(img)
        dr.rectangle([cx + 1, oy + 1, cx + W - 2, oy + H - 2], outline=(0, 220, 230), width=3)
        for t in range(40, W - 40, 14):
            dr.line([cx + t, oy + 40, cx + t + 8, oy + 40], fill=(255, 220, 80), width=2)
            dr.line([cx + t, oy + H - 40, cx + t + 8, oy + H - 40], fill=(255, 220, 80), width=2)
            dr.line([cx + 40, oy + t, cx + 40, oy + t + 8], fill=(255, 220, 80), width=2)
            dr.line([cx + W - 40, oy + t, cx + W - 40, oy + t + 8], fill=(255, 220, 80), width=2)
    img.save(OUT / fname, quality=90)
    print("sheet", fname, img.size)

# attack back to center
p = MON / "atlas-attack-3840x384.png.b64"
im = load(p); assert im.size == (3840, 384)
frames = []
for i in range(10):
    f = im.crop((i * 384, 0, (i + 1) * 384, 384))
    canvas = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
    canvas.alpha_composite(f, (DX, 0))
    frames.append(canvas)
for i, f in enumerate(frames, 1):
    a = np.array(f)[:, :, 3] > 16
    ys, xs = np.where(a)
    m = (int(xs.min()), int(383 - xs.max()), int(ys.min()), int(383 - ys.max()))
    print("attack", i, "margins LRTB", m)
    assert min(m) >= 40, (i, m)
atlas = Image.new("RGBA", (3840, 384), (0, 0, 0, 0))
for i, f in enumerate(frames):
    atlas.alpha_composite(f, (i * 384, 0))
buf = io.BytesIO(); atlas.save(buf, "PNG", optimize=True)
p.write_text(base64.b64encode(buf.getvalue()).decode())
atlas.save(MON / "preview/atlas-attack-3840x384.png")
frames[0].save(MON / "preview/attack.gif", save_all=True, append_images=frames[1:],
               duration=126, loop=0, disposal=2)
sheet(frames, "虛空吞噬者 普通攻擊 巨爪橫掃 逐格圖 調回中間版（青線=384裁切邊界，黃虛線=40px邊距）",
      "void-devourer-attack-frames-v6-grid.jpg")

mj = MON / "monster.json"
d = json.loads(mj.read_text())
d["notes"] += "普攻2026-12-19靠右試版不採用調回中間:整支左移31px還原,左腳錨點271->240,邊距全>=40。"
mj.write_text(json.dumps(d, ensure_ascii=False, indent=1))

# devour frame sheet with grid (16 frames)
dim = load(MON / "atlas-skill-devour-6144x384.png.b64")
assert dim.size == (6144, 384), dim.size
dframes = [dim.crop((i * 384, 0, (i + 1) * 384, 384)) for i in range(16)]
for i, f in enumerate(dframes, 1):
    a = np.array(f)[:, :, 3] > 16
    if a.any():
        ys, xs = np.where(a)
        print("devour", i, "margins LRTB",
              (int(xs.min()), int(383 - xs.max()), int(ys.min()), int(383 - ys.max())))
    else:
        print("devour", i, "EMPTY")
sheet(dframes, "虛空吞噬者 技能 巨口吞噬 逐格圖（青線=384裁切邊界，黃虛線=40px邊距）",
      "void-devourer-devour-frames-v2-grid.jpg", cols=4)

# HD showcase v19 from v18, replace attack src only
import importlib.util
spec = importlib.util.spec_from_file_location("split", ROOT / "tools/split-void-hd-showcase.py")
split = importlib.util.module_from_spec(spec); spec.loader.exec_module(split)
webp = io.BytesIO(); atlas.save(webp, "WEBP", quality=90, method=4)
src = "data:image/webp;base64," + base64.b64encode(webp.getvalue()).decode()
total = 0
for pg in (1, 2, 3):
    html = (OUT / f"void-check-09-v18-hd-p{pg}.html").read_text()
    monster = split.parse_data(html)[0]
    for a in monster["actions"]:
        if "巨爪橫掃" in a["label"]:
            a["src"] = src; print("replaced attack on page", pg)
    total += len(monster["actions"])
    out = split.render(monster, f"虛空吞噬者 高清展示 v19 第{pg}頁")
    (OUT / f"void-check-09-v19-hd-p{pg}.html").write_text(out)
    print(pg, len(monster["actions"]), "actions", len(out.encode()), "bytes")
print("total actions", total)
