#!/usr/bin/env python3
"""Build undead skeleton swordsman atlases at 384px/frame.

Sources are magenta-background sprite sheets in
families/undead/undead-skeleton-swordsman/src/:
  idle-src.webp   4x2, 8 frames
  move-src.webp   4x2, 8 frames, walking cycle
  attack-src.webp 4x2, 8 frames, contact frame 6
  racial-src.webp 6x2, 12 frames, self-resurrection

Character lock (v3 redesign, 2026-12-16): sturdy skeleton, cracked
skull with rusted iron jaw guard, teal soul-flame eyes, tattered
dark-teal hood scarf, ribcage crossed by dark leather straps, one
spiked rusted pauldron on the back shoulder, short tattered dark-teal
waist cloth, dark-purple sash, exactly ONE rusted shin guard on the
front leg only (back leg always bare bone), empty bone-claw back hand,
front hand always grips the same broad rusted notched sword. No shield
or cape. Move is the user-selected variant C: shambling undead drag,
designed by the assistant (not from the user's earlier gait breakdown).

Cleanup notes: move sheet second shin guard removed so only the front
leg wears one; racial frame 3 second shin guard likewise removed.
Idle frame 8, move frame 8,
attack frames 1/8 and racial frames 1/12 are replaced with the first
frame of their cycle / idle frame 1 for a clean loop.
"""
import argparse
import pathlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "families/undead/undead-skeleton-swordsman"
FRAME = 384
SCALE = 0.88
BASELINE = 374  # feet/pile bottom, matching goblin baseline (y=374)

# Left edge placement of each frame's content bbox inside the 384 cell.
# Chosen per pose so the body origin stays stable while the sword, slash
# arc and collapsed pile keep >=25px side margins.
LEFT = {
    "idle": [35] * 8,
    "move": [35] * 8,
    "attack": [35] * 8,
    "racial": [35] * 12,
}
COLS = {"idle": 4, "move": 4, "attack": 4, "racial": 6}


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
    """Split a sheet into per-frame images by connected components.

    Each component is assigned to the nominal grid cell whose centre is
    nearest its centroid, so poses that cross a nominal cell boundary
    (lying sword, slash sparks, floating bones) stay whole and no
    neighbour bleed is carried over.
    """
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


def place(frame_img, left):
    bbox = frame_img.getchannel("A").getbbox()
    crop = frame_img.crop(bbox)
    small = crop.resize((round(crop.width * SCALE),
                         round(crop.height * SCALE)), Image.LANCZOS)
    al = small.getchannel("A").point(lambda v: 0 if v < 25 else v)
    small.putalpha(al)
    canvas = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
    canvas.alpha_composite(small, (left, BASELINE - small.height))
    return canvas


def atlas_of(frames):
    atlas = Image.new("RGBA", (FRAME * len(frames), FRAME), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        atlas.alpha_composite(f, (i * FRAME, 0))
    return atlas


def preview(atlas, cols, cell, path):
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
    print("preview", path.name, prev.size)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src-dir", default=str(OUT / "src"))
    args = ap.parse_args()
    src = pathlib.Path(args.src_dir)
    OUT.mkdir(parents=True, exist_ok=True)

    sheets = {}
    placed = {}
    for name, cols in COLS.items():
        sheet = chroma_key(Image.open(src / f"{name}-src.webp"))
        sheets[name] = sheet
        frames = frame_masks(sheet, cols)
        placed[name] = [place(f, LEFT[name][i])
                        for i, f in enumerate(frames)]

    # Clean loop / return to stance.
    placed["idle"][7] = placed["idle"][0].copy()
    placed["move"][7] = placed["move"][0].copy()
    placed["attack"][0] = placed["idle"][0].copy()
    placed["attack"][7] = placed["idle"][0].copy()
    placed["racial"][0] = placed["idle"][0].copy()
    placed["racial"][11] = placed["idle"][0].copy()

    for name, frames in placed.items():
        atlas = atlas_of(frames)
        path = OUT / f"atlas-{name}-{atlas.width}x384.png"
        atlas.save(path)
        print("atlas", path.name, atlas.size, path.stat().st_size, "bytes")
        preview(atlas, 4 if name != "racial" else 6, 256,
                OUT / f"preview-{name}.png")
        for i, f in enumerate(frames):
            bb = f.getchannel("A").getbbox()
            margins = (bb[0], bb[1], FRAME - bb[2], FRAME - bb[3])
            print(f"  {name} frame {i + 1}: bbox={bb} "
                  f"margins L/T/R/B={margins}")
            assert margins[0] >= 25 and margins[2] >= 25, \
                f"{name} frame {i + 1} side margin < 25: {margins}"
            assert margins[1] >= 25, \
                f"{name} frame {i + 1} top margin < 25: {margins}"


if __name__ == "__main__":
    main()
