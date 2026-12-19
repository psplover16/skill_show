#!/usr/bin/env python3
"""吞噬者普攻圖案改靠格子右邊:整支10格統一右移31px(不逐格移、不縮放,
相對動作與左腳質心關係不變,左腳錨點240->271),最右爪尖x341->372,
右邊距最小11px,腳爪完整不裁切。一次性變換,重跑前需還原圖集。"""
import base64, io, json, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
MON = ROOT / "families/void/void-devourer"
OUT = pathlib.Path.home() / "workspace/your_files"
DX = 31

p = MON / "atlas-attack-3840x384.png.b64"
im = Image.open(io.BytesIO(base64.b64decode(p.read_text()))).convert("RGBA")
assert im.size == (3840, 384)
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
    print(i, "bbox x", int(xs.min()), int(xs.max()), "margins LRTB", m)
    assert xs.max() < 384 and xs.min() > 0, (i, m)  # 不裁切

atlas = Image.new("RGBA", (3840, 384), (0, 0, 0, 0))
for i, f in enumerate(frames):
    atlas.alpha_composite(f, (i * 384, 0))
buf = io.BytesIO(); atlas.save(buf, "PNG", optimize=True)
p.write_text(base64.b64encode(buf.getvalue()).decode())
atlas.save(MON / "preview/atlas-attack-3840x384.png")
frames[0].save(MON / "preview/attack.gif", save_all=True, append_images=frames[1:],
               duration=126, loop=0, disposal=2)

mj = MON / "monster.json"
d = json.loads(mj.read_text())
d["notes"] += "普攻圖案2026-12-19改靠格子右邊試版:整支10格統一右移31px不逐格移不縮放,左腳錨點240->271,最右爪尖x372右邊距最小11px腳爪不裁切。"
mj.write_text(json.dumps(d, ensure_ascii=False, indent=1))

# frame sheet with grid
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 30)
font_s = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 24)
W, H, TOP, LAB = 384, 384, 56, 44
sheet = Image.new("RGB", (W * 5, TOP + (H + LAB) * 2), (34, 36, 44))
dr = ImageDraw.Draw(sheet)
dr.text((12, 12), "虛空吞噬者 普通攻擊 巨爪橫掃 逐格圖 靠右版（青線=384裁切邊界，黃虛線=40px邊距）",
        font=font_s, fill=(255, 255, 255))
for i, f in enumerate(frames):
    cx, cy = (i % 5) * W, TOP + (i // 5) * (H + LAB)
    dr.text((cx + 8, cy + 6), f"第{i+1}格", font=font, fill=(255, 220, 80))
    oy = cy + LAB
    for yy in range(0, H, 48):
        for xx in range(0, W, 48):
            if (xx // 48 + yy // 48) % 2:
                dr.rectangle([cx + xx, oy + yy, cx + xx + 47, oy + yy + 47], fill=(58, 60, 70))
    sheet.paste(f, (cx, oy), f)
    dr = ImageDraw.Draw(sheet)
    dr.rectangle([cx + 1, oy + 1, cx + W - 2, oy + H - 2], outline=(0, 220, 230), width=3)
    for t in range(40, W - 40, 14):
        dr.line([cx + t, oy + 40, cx + t + 8, oy + 40], fill=(255, 220, 80), width=2)
        dr.line([cx + t, oy + H - 40, cx + t + 8, oy + H - 40], fill=(255, 220, 80), width=2)
        dr.line([cx + 40, oy + t, cx + 40, oy + t + 8], fill=(255, 220, 80), width=2)
        dr.line([cx + W - 40, oy + t, cx + W - 40, oy + t + 8], fill=(255, 220, 80), width=2)
sheet.save(OUT / "void-devourer-attack-frames-v5-grid.jpg", quality=90)

# HD showcase v18 from v17, replace attack src only
import importlib.util
spec = importlib.util.spec_from_file_location("split", ROOT / "tools/split-void-hd-showcase.py")
split = importlib.util.module_from_spec(spec); spec.loader.exec_module(split)
webp = io.BytesIO(); atlas.save(webp, "WEBP", quality=90, method=4)
src = "data:image/webp;base64," + base64.b64encode(webp.getvalue()).decode()
total = 0
for pg in (1, 2, 3):
    html = (OUT / f"void-check-09-v17-hd-p{pg}.html").read_text()
    monster = split.parse_data(html)[0]
    for a in monster["actions"]:
        if "巨爪橫掃" in a["label"]:
            a["src"] = src; print("replaced attack on page", pg)
    total += len(monster["actions"])
    out = split.render(monster, f"虛空吞噬者 高清展示 v18 第{pg}頁")
    (OUT / f"void-check-09-v18-hd-p{pg}.html").write_text(out)
    print(pg, len(monster["actions"]), "actions", len(out.encode()), "bytes")
print("total actions", total)
