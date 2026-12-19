#!/usr/bin/env python3
"""逐格圖：只畫 384 裁切邊界，不畫 40px 安全框。

安全框會讓貼近腳底基準的腳看起來像被裁切（Lin 2026-12-19 指正），
之後逐格圖一律只畫每格 384×384 的裁切邊界。
"""
import argparse, base64, io, math
from PIL import Image, ImageDraw, ImageFont

CELL = 384
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

def load_atlas(path):
    raw = open(path, "rb").read().strip()
    try:
        return Image.open(io.BytesIO(base64.b64decode(raw))).convert("RGBA")
    except Exception:
        return Image.open(path).convert("RGBA")

def checker(size, sq=48):
    img = Image.new("RGB", size, (52, 58, 66))
    d = ImageDraw.Draw(img)
    for y in range(0, size[1], sq):
        for x in range(0, size[0], sq):
            if (x // sq + y // sq) % 2:
                d.rectangle([x, y, x + sq - 1, y + sq - 1], fill=(38, 43, 50))
    return img

def sheet(atlas_path, title, cols, out):
    atlas = load_atlas(atlas_path)
    assert atlas.height == CELL and atlas.width % CELL == 0, atlas.size
    n = atlas.width // CELL
    rows = math.ceil(n / cols)
    title_h, label_h = 44, 36
    W, H = cols * CELL, title_h + rows * (label_h + CELL)
    img = Image.new("RGB", (W, H), (32, 37, 44))
    d = ImageDraw.Draw(img)
    d.text((10, 8), f"{title}（青線＝384裁切邊界）",
           font=ImageFont.truetype(FONT, 26), fill=(240, 240, 240))
    label_font = ImageFont.truetype(FONT, 26)
    bg = checker((CELL, CELL))
    for i in range(n):
        cx, cy = (i % cols) * CELL, title_h + (i // cols) * (label_h + CELL)
        d.text((cx + 6, cy + 3), f"第{i+1}格", font=label_font, fill=(255, 210, 60))
        frame = atlas.crop((i * CELL, 0, (i + 1) * CELL, CELL))
        cell = bg.copy()
        cell.paste(frame, (0, 0), frame)
        img.paste(cell, (cx, cy + label_h))
        # 只畫 384 裁切邊界，不畫 40px 安全框
        d.rectangle([cx, cy + label_h, cx + CELL - 1, cy + label_h + CELL - 1],
                    outline=(0, 220, 230), width=3)
    img.save(out, quality=92)
    print(out, img.size, f"{n}格")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("atlas"); p.add_argument("title")
    p.add_argument("cols", type=int); p.add_argument("out")
    a = p.parse_args()
    sheet(a.atlas, a.title, a.cols, a.out)
