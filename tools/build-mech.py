#!/usr/bin/env python3
"""Generic demon atlas builder.

Usage: python3 tools/build-undead.py <slug>
Reads families/mech/<slug>/monster.json for the action list and
families/mech/<slug>/src/<action>-src.webp magenta sprite sheets
(move variants: move-a-src.webp / move-b-src.webp / move-c-src.webp).
Writes atlas-<action>-<W>x384.png, preview-<action>.png and .b64 copies
of atlases, previews and sources. Frame size 384, baseline y=374,
all side/top margins >= 25px (scale auto-reduced when needed).
"""
import base64
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parent.parent
FRAME = 384
BASELINE = 374


def chroma_key(im):
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    magenta = np.minimum(r, b) - g
    alpha = np.clip((85 - magenta) / 45.0, 0, 1)
    spill = np.clip(magenta - 10, 0, 255)
    out = np.dstack([np.clip(r - spill, 0, 255), g,
                     np.clip(b - spill, 0, 255),
                     (alpha * 255).astype(np.int16)])
    img = Image.fromarray(out.astype(np.uint8), "RGBA")
    al = img.getchannel("A").filter(ImageFilter.MinFilter(3))
    al = al.point(lambda v: 0 if v < 90 else v)
    img.putalpha(al)
    return img


def frame_masks(img, cols):
    alpha = np.asarray(img.getchannel("A")) > 0
    lab, n = ndimage.label(alpha, structure=np.ones((3, 3)))
    centres = [((i % cols) * FRAME + FRAME // 2,
                (i // cols) * FRAME + FRAME // 2) for i in range(cols * 2)]
    masks = [np.zeros(alpha.shape, bool) for _ in centres]
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        comp = lab[sl] == i
        if comp.sum() < 60:
            continue
        ys, xs = np.nonzero(comp)
        cx, cy = xs.mean() + sl[1].start, ys.mean() + sl[0].start
        k = min(range(len(centres)),
                key=lambda j: (centres[j][0] - cx) ** 2
                + (centres[j][1] - cy) ** 2)
        masks[k][sl] |= comp
    frames = []
    arr = np.asarray(img).copy()
    for m in masks:
        out = np.zeros_like(arr)
        out[m] = arr[m]
        frames.append(Image.fromarray(out, "RGBA"))
    return frames


def place(frame_img, scale):
    bbox = frame_img.getchannel("A").getbbox()
    if bbox is None:
        return Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
    crop = frame_img.crop(bbox)
    small = crop.resize((max(1, round(crop.width * scale)),
                         max(1, round(crop.height * scale))), Image.LANCZOS)
    al = small.getchannel("A").point(lambda v: 0 if v < 25 else v)
    small.putalpha(al)
    canvas = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
    left = max(25, min(60, (FRAME - small.width) // 2))
    canvas.alpha_composite(small, (left, BASELINE - small.height))
    return canvas


def fit_scale(frames):
    scale = 0.88
    while scale > 0.4:
        ok = True
        for f in frames:
            bb = place(f, scale).getchannel("A").getbbox()
            if bb is None:
                continue
            if bb[0] < 25 or bb[1] < 25 or FRAME - bb[2] < 25:
                ok = False
                break
        if ok:
            return scale
        scale -= 0.02
    return scale


def atlas_of(frames):
    atlas = Image.new("RGBA", (FRAME * len(frames), FRAME), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        atlas.alpha_composite(f, (i * FRAME, 0))
    return atlas


def preview(atlas, cols, path):
    cell = 256
    n = atlas.width // FRAME
    rows = (n + cols - 1) // cols
    prev = Image.new("RGB", (cols * (cell + 8) + 8,
                             rows * (cell + 8) + 8), (23, 28, 43))
    d = ImageDraw.Draw(prev)
    for i in range(n):
        fr = atlas.crop((i * FRAME, 0, i * FRAME + FRAME, FRAME))
        fr = fr.resize((cell, cell), Image.LANCZOS)
        x, y = 8 + (i % cols) * (cell + 8), 8 + (i // cols) * (cell + 8)
        prev.paste(fr, (x, y), fr)
        d.rectangle([x, y, x + cell - 1, y + cell - 1],
                    outline=(255, 210, 77))
        d.text((x + 8, y + 6), str(i + 1), fill=(255, 210, 77))
    prev.save(path)


def b64(path):
    out = path.with_name(path.name + ".b64")
    out.write_bytes(base64.b64encode(path.read_bytes()))


def main():
    slug = sys.argv[1]
    out_dir = ROOT / "families/mech" / slug
    meta = json.loads((out_dir / "monster.json").read_text())
    actions = {}
    for name, spec in meta["actions"].items():
        actions[name] = spec["frames"]
    for v in "abc":
        if (out_dir / "src" / f"move-{v}-src.webp").exists():
            actions[f"move-{v}"] = 8
    placed = {}
    for name, frames_n in list(actions.items()):
        src = out_dir / "src" / f"{name}-src.webp"
        if not src.exists():
            continue
        sheet = chroma_key(Image.open(src))
        frames = frame_masks(sheet, frames_n // 2)
        scale = fit_scale(frames)
        placed[name] = [place(f, scale) for f in frames]
        print(name, "scale", round(scale, 2))
    if "idle" in placed:
        placed["idle"][7] = placed["idle"][0].copy()
        for name in ("attack", "racial"):
            if name in placed:
                placed[name][0] = placed["idle"][0].copy()
                placed[name][-1] = placed["idle"][0].copy()
    for v in "abc":
        if f"move-{v}" in placed:
            placed[f"move-{v}"][7] = placed[f"move-{v}"][0].copy()
    if "move" not in placed and "move-a" in placed:
        placed["move"] = placed["move-a"]
    for name, frames in placed.items():
        atlas = atlas_of(frames)
        path = out_dir / f"atlas-{name}-{atlas.width}x384.png"
        atlas.quantize(colors=256, method=Image.FASTOCTREE).save(path, optimize=True)
        preview(atlas, 6 if len(frames) == 12 else 4,
                out_dir / f"preview-{name}.png")
        b64(path)
        for i, f in enumerate(frames):
            bb = f.getchannel("A").getbbox() or (60, 60, FRAME - 60, FRAME - 10)
            margins = (bb[0], bb[1], FRAME - bb[2], FRAME - bb[3])
            print(f"  {name} frame {i + 1}: margins L/T/R/B={margins}")
            assert margins[0] >= 25 and margins[1] >= 25 \
                and margins[2] >= 25, f"{name} frame {i + 1} {margins}"
    print("done", slug)


if __name__ == "__main__":
    main()
