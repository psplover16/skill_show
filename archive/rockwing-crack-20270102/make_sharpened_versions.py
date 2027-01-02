#!/usr/bin/env python3
"""岩翼龍刺-裂地突襲: build unsharpened + sharpened delivery package.

Unsharpened = byte-for-byte copies of the version already delivered to 萬金油.
Sharpened   = same images + UnsharpMask(radius=2, percent=90, threshold=2),
              the same parameters agreed for the coral-guardian atlas.
Near-magenta background pixels (max channel diff <= 40 from #FF00FF; the
generated background is a noisy near-magenta, not pure) are restored to their
original values after sharpening, so only the subject is sharpened and
chroma-keying is not hurt by amplified background noise.
Originals in delivery/ are never modified.
"""
import hashlib
import shutil
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = Path.home() / "workspace/rockwing/output/delivery"
OUT = Path.home() / "workspace/rockwing/output/rockwing-sharpened-unsharpened-20270102"
ZIP = Path.home() / "workspace/rockwing/output/rockwing-sharpened-unsharpened-20270102.zip"
MAGENTA = np.array([255, 0, 255], dtype=np.int16)


def sharpen_magenta_safe(im: Image.Image) -> Image.Image:
    rgb = im.convert("RGB")
    sharp = rgb.filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=2))
    a = np.asarray(rgb).astype(np.int16)
    # background = near-pure magenta (exact key colour, allowing tiny noise)
    bg = (np.abs(a - MAGENTA).max(axis=2) <= 40)
    out = np.asarray(sharp).copy()
    out[bg] = np.asarray(rgb)[bg]  # background byte-identical to original
    return Image.fromarray(out, "RGB")


def sharpen_rgba(im: Image.Image) -> Image.Image:
    rgba = im.convert("RGBA")
    rgb = rgba.convert("RGB").filter(
        ImageFilter.UnsharpMask(radius=2, percent=90, threshold=2))
    out = rgb.convert("RGBA")
    out.putalpha(rgba.getchannel("A"))
    return out


def contact_sheet(frame_paths, labels, cols, cell=420, label_h=36):
    rows = (len(frame_paths) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * (cell + label_h)), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    for i, (p, lab) in enumerate(zip(frame_paths, labels)):
        im = Image.open(p).convert("RGB")
        # key magenta to dark bg for readability
        arr = np.asarray(im).astype(np.int16)
        bg = (np.abs(arr - MAGENTA).max(axis=2) <= 40)
        arr2 = np.asarray(im).copy()
        arr2[bg] = [24, 24, 28]
        thumb = Image.fromarray(arr2).resize((cell, cell), Image.LANCZOS)
        x, y = (i % cols) * cell, (i // cols) * (cell + label_h)
        sheet.paste(thumb, (x, y))
        d.text((x + 10, y + cell + 8), lab, fill=(255, 255, 255))
    return sheet


def preview_gif(frame_paths, out_path, size=480, duration=105):
    frames = []
    for p in frame_paths:
        im = Image.open(p).convert("RGB")
        arr = np.asarray(im).astype(np.int16)
        bg = (np.abs(arr - MAGENTA).max(axis=2) <= 40)
        arr2 = np.asarray(im).copy()
        arr2[bg] = [24, 24, 28]
        frames.append(Image.fromarray(arr2).resize((size, size), Image.LANCZOS))
    frames[0].save(out_path, save_all=True, append_images=frames[1:],
                   duration=duration, loop=0)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    frames = [f"F{i:02d}.png" for i in range(1, 17)]
    fxs = [f"FX{i}.png" for i in range(1, 4)]

    for version in ("unsharpened", "sharpened"):
        for sub in ("frames16", "fx", "master"):
            (OUT / version / sub).mkdir(parents=True, exist_ok=True)
        for name in frames:
            src, dst = SRC / "frames16" / name, OUT / version / "frames16" / name
            if version == "unsharpened":
                shutil.copy2(src, dst)
            else:
                sharpen_magenta_safe(Image.open(src)).save(dst)
        for name in fxs:
            src, dst = SRC / "fx" / name, OUT / version / "fx" / name
            if version == "unsharpened":
                shutil.copy2(src, dst)
            else:
                sharpen_magenta_safe(Image.open(src)).save(dst)
        # master
        for name in ("master.png", "master_rgba.png", "source.png",
                     "master.json", "spec.json"):
            src, dst = SRC / "master" / name, OUT / version / "master" / name
            if version == "sharpened" and name == "master.png":
                sharpen_magenta_safe(Image.open(src)).save(dst)
            elif version == "sharpened" and name == "master_rgba.png":
                sharpen_rgba(Image.open(src)).save(dst)
            else:
                shutil.copy2(src, dst)
        # contact sheets + preview, regenerated identically for both versions
        fp = [OUT / version / "frames16" / n for n in frames]
        contact_sheet(fp, frames, cols=4).save(OUT / version / "frames16-contact.png")
        xp = [OUT / version / "fx" / n for n in fxs]
        contact_sheet(xp, fxs, cols=3).save(OUT / version / "fx-contact.png")
        preview_gif(fp, OUT / version / "rockwing-preview.gif")

    # side-by-side comparison crop (F13, 100% crop, labelled)
    crop_box = (850, 150, 1350, 650)
    crops = []
    for version in ("unsharpened", "sharpened"):
        im = Image.open(OUT / version / "frames16" / "F13.png").convert("RGB")
        crops.append(im.crop(crop_box))
    comp = Image.new("RGB", (1000, 540), (24, 24, 28))
    comp.paste(crops[0], (0, 40))
    comp.paste(crops[1], (500, 40))
    d = ImageDraw.Draw(comp)
    d.text((10, 12), "UNSHARPENED  F13 crop 100%", fill=(255, 255, 255))
    d.text((510, 12), "SHARPENED  Unsharp r2 / 90% / t2", fill=(255, 255, 255))
    comp.save(OUT / "comparison-F13-crop.png")

    (OUT / "README.md").write_text(README, encoding="utf-8")
    shutil.copy2(Path(__file__), OUT / "make_sharpened_versions.py")

    # sha256 manifest (everything except the manifest itself)
    lines = []
    for p in sorted(OUT.rglob("*")):
        if p.is_file():
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            lines.append(f"{h}  {p.relative_to(OUT)}")
    (OUT / "sha256-manifest.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(OUT.parent))
    print(f"package: {OUT}")
    print(f"zip: {ZIP} ({ZIP.stat().st_size/1e6:.1f} MB, {len(lines)+1} files)")


README = """# 岩翼龍刺-裂地突襲 銳化版 / 未銳化版 交付說明

人勳指示:在先前已交付萬金油的版本基礎上,同時出銳化版與未銳化版,兩版都交付,由遊戲端選用。

## 兩版差異(只有銳化,其餘完全相同)
- `unsharpened/`:未銳化版。F01-F16、FX1-FX3、母圖皆為先前交付版的原檔逐位元複製,未做任何處理。
- `sharpened/`:銳化版。同一批圖加 UnsharpMask(radius=2, percent=90, threshold=2),
  與珊瑚守衛 atlas 約定的銳化參數相同。近洋紅背景像素(與 #FF00FF 最大通道差 <=40;
  原圖背景為帶噪點的近洋紅、非純色)在銳化後還原為原值,只有角色本體被銳化,
  去背色鍵不受背景噪點放大影響;母圖 master_rgba.png 保留原 alpha。
- 兩版各含 frames16-contact.png、fx-contact.png、rockwing-preview.gif(以各自版本圖格重製,版式相同)。
- `comparison-F13-crop.png`:F13 同位置 100% 裁切左右對照(左未銳化、右銳化)。
- `make_sharpened_versions.py`:可重跑腳本,銳化參數在檔頭說明;`sha256-manifest.txt`:全包校驗清單。

## 動作分段(同先前交付版,未更動)
- F01-03 蓄勢 / F04-06 突進(左手全程在身後;塵土用 fx 特效版拼)
- F07-08 消失(半透明溶解) / F09-10 身後出現、舉爪
- F11 舉高交叉(起手) / F12 揮下解開 / F13 往外撕裂(手掌朝外、手臂收窄)
- F14-16 收勢 / FX1-FX3 裂地煙塵特效單獨版(置中,遊戲端拼接)

## 使用注意(同先前交付版)
- 紅線:不是撕咬、不持武器、無白色刀光。每格 1600x1600 洋紅底,尖端完整入鏡無裁切。
- 逐格大小與基線尚未完全統一(F09 偏小偏低、F10 偏大),進遊戲前建議做 384 cell atlas
  縮放與基線對齊(baseline y=374、邊距至少 25px)。若 atlas 階段再銳化,請勿與銳化版疊加二次銳化。
"""

if __name__ == "__main__":
    main()
