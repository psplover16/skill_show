#!/usr/bin/env python3
"""吞噬者普攻腳爪裁切修正:整支單一倍率0.97繞左腳錨點(240,374)縮放+上移30,
使腳/爪全進40px邊距框(底374->344,爪尖右邊距38->>=40)。一次性變換,重跑前需還原圖集。"""
import base64, io, json, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
MON = ROOT / "families/void/void-devourer"
OUT = pathlib.Path.home() / "workspace/your_files"
ANCHOR_X, BASE_Y, SCALE, DY = 240, 374, 0.97, -30

p = MON / "atlas-attack-3840x384.png.b64"
im = Image.open(io.BytesIO(base64.b64decode(p.read_text()))).convert("RGBA")
assert im.size == (3840, 384)
frames = []
for i in range(10):
    f = im.crop((i * 384, 0, (i + 1) * 384, 384))
    box = f.getbbox()
    crop = f.crop(box)
    nw, nh = round(crop.width * SCALE), round(crop.height * SCALE)
    small = crop.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
    x = round(ANCHOR_X + (box[0] - ANCHOR_X) * SCALE)
    y = round(BASE_Y + (box[1] - BASE_Y) * SCALE) + DY
    canvas.alpha_composite(small, (x, y))
    frames.append(canvas)

# verify margins >=40 all sides
for i, f in enumerate(frames, 1):
    a = np.array(f)[:, :, 3] > 16
    ys, xs = np.where(a)
    m = (xs.min(), 383 - xs.max(), ys.min(), 383 - ys.max())
    print(i, "margins LRTB", m)
    assert min(m) >= 40, (i, m)

atlas = Image.new("RGBA", (3840, 384), (0, 0, 0, 0))
for i, f in enumerate(frames):
    atlas.alpha_composite(f, (i * 384, 0))
buf = io.BytesIO(); atlas.save(buf, "PNG", optimize=True)
p.write_text(base64.b64encode(buf.getvalue()).decode())
atlas.save(MON / "preview/atlas-attack-3840x384.png")
frames[0].save(MON / "preview/attack.gif", save_all=True, append_images=frames[1:],
               duration=126, loop=0, disposal=2)

# monster.json notes
mj = MON / "monster.json"
d = json.loads(mj.read_text())
d["notes"] += "普攻腳爪裁切2026-12-19修正:整支單一倍率0.97繞左腳錨點縮放+上移30,腳爪全進40px邊距框(底344,最小邊距>=40),左腳x錨點不變,高度212->206。"
mj.write_text(json.dumps(d, ensure_ascii=False, indent=1))

# frame sheet with grid
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 30)
font_s = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 24)
W, H, TOP, LAB = 384, 384, 56, 44
sheet = Image.new("RGB", (W * 5, TOP + (H + LAB) * 2), (34, 36, 44))
dr = ImageDraw.Draw(sheet)
dr.text((12, 12), "虛空吞噬者 普通攻擊 巨爪橫掃 逐格圖（青線=384裁切邊界，黃虛線=40px邊距，腳爪全在框內）",
        font=font_s, fill=(255, 255, 255))
for i, f in enumerate(frames):
    cx, cy = (i % 5) * W, TOP + (i // 5) * (H + LAB)
    dr.text((cx + 8, cy + 6), f"第{i+1}格", font=font, fill=(255, 220, 80))
    oy = cy + LAB
    # checkerboard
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
sheet.save(OUT / "void-devourer-attack-frames-v4-grid.jpg", quality=90)

# HD showcase v16: parse v15 DATA, replace attack src, render via split template
import importlib.util
spec = importlib.util.spec_from_file_location("split", ROOT / "tools/split-void-hd-showcase.py")
split = importlib.util.module_from_spec(spec); spec.loader.exec_module(split)
webp = io.BytesIO(); atlas.save(webp, "WEBP", quality=90, method=4)
src = "data:image/webp;base64," + base64.b64encode(webp.getvalue()).decode()
total = 0
for pg in (1, 2, 3):
    html = (OUT / f"void-check-09-v15-hd-p{pg}.html").read_text()
    monster = split.parse_data(html)[0]
    for a in monster["actions"]:
        if "巨爪橫掃" in a["label"]:
            a["src"] = src; print("replaced attack on page", pg)
    total += len(monster["actions"])
    title = f"虛空吞噬者 高清展示 v16 第{pg}頁"
    out = split.render(monster, title)
    (OUT / f"void-check-09-v16-hd-p{pg}.html").write_text(out)
    print(pg, len(monster["actions"]), "actions", len(out.encode()), "bytes")
print("total actions", total)
