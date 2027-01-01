#!/usr/bin/env python3
"""Undead atlas builder.

Usage: python3 tools/build-undead-v2.py <slug>
Reads families/undead/<slug>/monster.json and src/<action>-src.(webp|png)
magenta sprite sheets (2 rows: 8 frames = 4x2, 12 frames = 6x2).
Writes atlas-<action>-<W>x384.png + .b64 in the monster dir, and
preview/preview-<action>.png + preview/<action>.gif (not versioned).
Combined actions (spec.combined) are composited from the monster-action
atlas frames plus the projectile atlas frames, never generated separately.
Frame 384, baseline y=374, side/top margins >= 25px asserted per frame.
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
    a = np.asarray(im.convert("RGB")).astype(np.int32)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    magenta = np.minimum(r, b) - g
    alpha = np.clip((85 - magenta) / 45.0, 0, 1)
    spill = np.clip(magenta - 10, 0, 255)
    out = np.dstack([np.clip(r - spill, 0, 255), g,
                     np.clip(b - spill, 0, 255),
                     (alpha * 255).astype(np.int32)])
    img = Image.fromarray(out.astype(np.uint8), "RGBA")
    al = img.getchannel("A").filter(ImageFilter.MinFilter(3))
    al = al.point(lambda v: 0 if v < 90 else v)
    img.putalpha(al)
    return img


def frame_masks(img, cols):
    alpha = np.asarray(img.getchannel("A")) > 0
    lab, _ = ndimage.label(alpha, structure=np.ones((3, 3)))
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


def place(frame_img, scale, align="baseline"):
    bbox = frame_img.getchannel("A").getbbox()
    canvas = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
    if bbox is None:
        return canvas
    crop = frame_img.crop(bbox)
    small = crop.resize((max(1, round(crop.width * scale)),
                         max(1, round(crop.height * scale))), Image.LANCZOS)
    al = small.getchannel("A").point(lambda v: 0 if v < 25 else v)
    small.putalpha(al)
    left = max(25, min(60, (FRAME - small.width) // 2)) \
        if align == "baseline" else (FRAME - small.width) // 2
    top = BASELINE - small.height if align == "baseline" \
        else (FRAME - small.height) // 2
    canvas.alpha_composite(small, (left, top))
    return canvas


def fit_scale(frames, align="baseline"):
    scale = 0.88
    while scale > 0.3:
        ok = True
        for f in frames:
            bb = place(f, scale, align).getchannel("A").getbbox()
            if bb and (bb[0] < 25 or bb[1] < 25 or FRAME - bb[2] < 25
                       or (align == "center" and FRAME - bb[3] < 25)):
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


def gif_of(frames, duration_sec, path, loop=True):
    bg = Image.new("RGBA", frames[0].size, (23, 28, 43, 255))
    imgs = []
    for f in frames:
        im = bg.copy()
        im.alpha_composite(f)
        imgs.append(im.convert("RGB").quantize(colors=256))
    ms = max(40, round(duration_sec * 1000 / len(frames)))
    imgs[0].save(path, save_all=True, append_images=imgs[1:],
                 duration=ms, loop=0 if loop else 1)


def torso_anchor(frame):
    a = np.asarray(frame.getchannel("A")) > 25
    ys, xs = np.nonzero(a)
    if len(xs) == 0:
        return None
    y0, y1 = ys.min(), ys.max()
    band = a[int(y0 + (y1-y0)*0.3):int(y0 + (y1-y0)*0.7)]
    by, bx = np.nonzero(band)
    return float(bx.mean()) if len(bx) else float(xs.mean())

def align_anchors(placed, meta):
    char = [n for n in placed if not meta["actions"].get(n, {}).get("combined") and not meta["actions"].get(n, {}).get("effect")]
    anchors = [torso_anchor(f) for n in char for f in placed[n]]
    anchors = [a for a in anchors if a is not None]
    if not anchors:
        return {}
    target = float(np.median(anchors))
    report = {}
    for n in char:
        steps, vals = [], []
        for i, f in enumerate(placed[n]):
            a = torso_anchor(f)
            if a is None:
                vals.append(None); continue
            bb = f.getchannel("A").getbbox()
            dx = int(round(target - a))
            dx = max(dx, 25 - bb[0]); dx = min(dx, FRAME - 25 - bb[2])
            if dx:
                nf = Image.new("RGBA", f.size, (0,0,0,0))
                nf.alpha_composite(f, (dx, 0)); placed[n][i] = nf
            vals.append(round(a + dx, 1))
        seq = [v for v in vals if v is not None]
        steps = [abs(seq[i+1]-seq[i]) for i in range(len(seq)-1)]
        report[n] = {"anchors": vals, "maxStep": round(max(steps),2) if steps else 0}
        print(f"  anchor {n}: target={target:.1f} vals={vals} maxStep={report[n]['maxStep']}")
    return report


def main():
    only = None
    args = [a for a in sys.argv[1:] if not a.startswith("--only=")]
    for a in sys.argv[1:]:
        if a.startswith("--only="):
            only = a.split("=",1)[1].split(",")
    slug = args[0]
    out_dir = ROOT / "families/undead" / slug
    meta = json.loads((out_dir / "monster.json").read_text())
    (out_dir / "preview").mkdir(exist_ok=True)
    raw, placed = {}, {}
    for name, spec in meta["actions"].items():
        if spec.get("combined") or spec.get("derived"):
            continue
        if only and name not in only:
            continue
        src = next((out_dir / "src" / f"{name}-src.{ext}"
                    for ext in ("webp", "png", "jpg")
                    if (out_dir / "src" / f"{name}-src.{ext}").exists()), None)
        if src is None:
            print("MISSING SRC", name)
            continue
        cols = spec["frames"] // 2
        sheet = Image.open(src).convert("RGB")
        # 等比縮放：先洋紅補邊到 cols:2 比例，禁止非等比 resize（矮胖變形 bug）
        target_ratio = cols / 2
        if sheet.width / sheet.height < target_ratio:
            pad_w = round(sheet.height * target_ratio)
            padded = Image.new("RGB", (pad_w, sheet.height), (255, 0, 255))
            padded.paste(sheet, ((pad_w - sheet.width) // 2, 0))
            sheet = padded
        elif sheet.width / sheet.height > target_ratio:
            pad_h = round(sheet.width / target_ratio)
            padded = Image.new("RGB", (sheet.width, pad_h), (255, 0, 255))
            padded.paste(sheet, (0, (pad_h - sheet.height) // 2))
            sheet = padded
        sheet = sheet.resize((cols * FRAME, 2 * FRAME), Image.LANCZOS)
        raw[name] = frame_masks(chroma_key(sheet), cols)
    # one shared scale for all baseline (character) actions
    char = [n for n, s in meta["actions"].items()
            if n in raw and s.get("align", "baseline") == "baseline"]
    scale = min((fit_scale(raw[n]) for n in char), default=0.88)
    print("character scale", round(scale, 2))
    for name, frames in raw.items():
        align = meta["actions"][name].get("align", "baseline")
        s = scale if align == "baseline" else fit_scale(frames, align)
        placed[name] = [place(f, s, align) for f in frames]
    if "idle" in placed:
        placed["idle"][-1] = placed["idle"][0].copy()
        for name in placed:
            if name not in ("idle",) and not name.startswith("move") \
                    and meta["actions"][name].get("align", "baseline") == "baseline" \
                    and meta["actions"][name].get("idleFirst", True):
                placed[name][0] = placed["idle"][0].copy()
    for v in "abc":
        if f"move-{v}" in placed:
            placed[f"move-{v}"][-1] = placed[f"move-{v}"][0].copy()
    if "move" not in placed and "move-a" in placed:
        placed["move"] = placed["move-a"]
    qc = align_anchors(placed, meta)
    (out_dir / "preview").mkdir(exist_ok=True)
    (out_dir / "preview" / "anchor-qc.json").write_text(json.dumps(qc, ensure_ascii=False, indent=1))
    # derived actions: reorder frames of a built action (undead death/revive split)
    for name, spec in meta["actions"].items():
        der = spec.get("derived")
        if not der or der["from"] not in placed:
            continue
        src_frames = placed[der["from"]]
        placed[name] = [src_frames[i-1].copy() for i in der["order"]]
    # overlay combined: action frames + effect frames same index
    for name, spec in meta["actions"].items():
        comb = spec.get("combined")
        if not comb or comb.get("type") != "overlay":
            continue
        if comb["effect"] not in placed:
            print("SKIP overlay (missing parts)", name); continue
        if comb["action"] not in placed:
            # load existing atlas frames (already-built action)
            import io as _io
            spec_a = meta["actions"][comb["action"]]
            f = out_dir / (spec_a["atlas"] + ".b64")
            im = Image.open(_io.BytesIO(base64.b64decode(f.read_text()))).convert("RGBA")
            placed[comb["action"]] = [im.crop((i*FRAME,0,(i+1)*FRAME,FRAME)) for i in range(spec_a["frames"])]
        act, eff = placed[comb["action"]], placed[comb["effect"]]
        frames = []
        for i, f in enumerate(act):
            canvas = f.copy()
            canvas.alpha_composite(eff[min(i, len(eff)-1)], (0, 0))
            frames.append(canvas)
        placed[name] = frames
    # combined previews: monster action + projectile flying right
    for name, spec in meta["actions"].items():
        comb = spec.get("combined")
        if not comb or comb.get("type") == "overlay":
            continue
        if comb["action"] not in placed or comb["projectile"] not in placed:
            print("SKIP combined (missing parts)", name); continue
        act, proj = placed[comb["action"]], placed[comb["projectile"]]
        rel = comb["releaseFrame"] - 1
        spawn = comb.get("spawn", [280, 170])
        frames = []
        for i, f in enumerate(act):
            canvas = Image.new("RGBA", (FRAME * 2, FRAME), (0, 0, 0, 0))
            canvas.alpha_composite(f, (0, 0))
            if i > rel:
                step = i - rel
                p = proj[(step - 1) % len(proj)]
                # projectile frame is centred; offset so pivot starts at spawn
                x = spawn[0] - FRAME // 2 + step * 110
                y = spawn[1] - FRAME // 2 + comb.get("vy", 0) * step
                canvas.alpha_composite(p, (x, y))
            frames.append(canvas)
        placed[name] = frames
    for name, frames in placed.items():
        if only and name not in only:
            continue
        spec = meta["actions"].get(name, {})
        wide = frames[0].width
        atlas = Image.new("RGBA", (wide * len(frames), FRAME), (0, 0, 0, 0))
        for i, f in enumerate(frames):
            atlas.alpha_composite(f, (i * wide, 0))
        path = out_dir / f"atlas-{name}-{atlas.width}x384.png"
        atlas.quantize(colors=256, method=Image.FASTOCTREE).save(
            path, optimize=True)
        (out_dir / (path.name + ".b64")).write_bytes(
            base64.b64encode(path.read_bytes()))
        preview(atlas, 6 if len(frames) == 12 else 4,
                out_dir / "preview" / f"preview-{name}.png")
        gif_of(frames, spec.get("durationSec", len(frames) / 10),
               out_dir / "preview" / f"{name}.gif",
               loop=spec.get("loop", True))
        for i, f in enumerate(frames):
            bb = f.getchannel("A").getbbox()
            if bb is None:
                print(f"  {name} frame {i + 1}: EMPTY")
                continue
            margins = (bb[0], bb[1], f.width - bb[2], f.height - bb[3])
            print(f"  {name} frame {i + 1}: margins L/T/R/B={margins}")
            if not spec.get("combined"):
                assert margins[0] >= 25 and margins[1] >= 25 \
                    and margins[2] >= 25, f"{name} frame {i + 1} {margins}"
    print("done", slug)


if __name__ == "__main__":
    main()
