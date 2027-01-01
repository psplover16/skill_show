#!/usr/bin/env python3
"""Build atlas from extracted frames.
Usage: build_action.py <workdir> <outname> <scale> <gif_ms> (--period P | --samples a,b,c)
Loop mode (--period): search start for seam double threshold.
One-shot (--samples): use given frames, report adjacent/seam diffs only."""
import argparse, json, pathlib
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("work"); ap.add_argument("outname"); ap.add_argument("scale", type=float)
ap.add_argument("gif_ms", type=int)
ap.add_argument("--period", type=int); ap.add_argument("--samples")
ap.add_argument("--nframes", type=int, default=8)
ap.add_argument("--baseline", type=int, default=374)
ap.add_argument("--align-bottom", action="store_true")
ap.add_argument("--no-sharpen", action="store_true")
args = ap.parse_args()
work = pathlib.Path(args.work).expanduser()
small = np.load(work / "small.npy")
n = args.nframes

def diff(a, b):
    return float(np.abs(small[a] - small[b]).mean())

if args.period:
    period = args.period; best = None
    for start in range(8, len(small) - period - 2):
        samples = [start + round(i * period / n) for i in range(n)]
        adj = [diff(samples[i], samples[i + 1]) for i in range(n - 1)]
        seam = diff(samples[-1], samples[0])
        r_max = seam / max(adj); r_med = seam / float(np.median(adj))
        ok = r_max <= 1.15 and r_med >= 0.5
        score = abs(r_max - 0.9) + (0 if ok else 10)
        if best is None or score < best[0]:
            best = (score, start, samples, adj, seam, r_max, r_med, ok)
    _, start, samples, adj, seam, r_max, r_med, ok = best
    print("period", period, "start", start, "samples", samples,
          "adj", [round(x, 2) for x in adj], "seam", round(seam, 2),
          "r_max", round(r_max, 3), "r_med", round(r_med, 3), "ok", ok)
else:
    samples = [int(x) for x in args.samples.split(",")]
    adj = [diff(samples[i], samples[i + 1]) for i in range(len(samples) - 1)]
    seam = diff(samples[-1], samples[0])
    r_max = seam / max(adj); r_med = seam / float(np.median(adj)); ok = None
    print("samples", samples, "adj", [round(x, 2) for x in adj], "seam(return)", round(seam, 2))

def key(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    score = np.minimum(r, b) - g
    alpha = np.clip((95.0 - score) / 65.0, 0, 1) * 255.0
    excess = np.maximum(score, 0)
    out = np.dstack([np.clip(r - excess, 0, 255), g, np.clip(b - excess, 0, 255), alpha])
    return Image.fromarray(out.astype(np.uint8), "RGBA")

frames = [key(Image.open(work / f"frames/f{s+1:03d}.png")) for s in samples]
bbs = [f.getchannel("A").getbbox() for f in frames]
print("src bboxes", bbs)
ux0, uy0 = min(b[0] for b in bbs), min(b[1] for b in bbs)
ux1, uy1 = max(b[2] for b in bbs), max(b[3] for b in bbs)
W, H = frames[0].size
crop_box = (max(0, ux0 - 10), max(0, uy0 - 10), min(W, ux1 + 10), min(H, uy1 + 10))
scale = args.scale
sw, sh = round((crop_box[2] - crop_box[0]) * scale), round((crop_box[3] - crop_box[1]) * scale)
max_bottom = max(b[3] for b in bbs)
paste_x = (384 - sw) // 2
paste_y = args.baseline - round((max_bottom - crop_box[1]) * scale)
print("crop", crop_box, "scaled", sw, sh, "paste", paste_x, paste_y)

def anchor_x(final):
    arr = np.asarray(final)[:, :, 3].astype(np.float64)
    band = arr[60:320, 40:350]; xs = np.arange(40, 350)
    return float((band.sum(axis=0) * xs).sum() / band.sum())

canvases = []
for fr in frames:
    crop = fr.crop(crop_box).resize((sw, sh), Image.LANCZOS)
    canvas = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
    canvas.alpha_composite(crop, (paste_x, paste_y))
    canvases.append(canvas)
anchors = [anchor_x(c) for c in canvases]
med = float(np.median(anchors))
print("anchors pre", [round(a, 2) for a in anchors], "median", round(med, 2))

out_frames, qc = [], []
for s, canvas, anc in zip(samples, canvases, anchors):
    fx = int(round(med - anc))
    fy = 0
    if args.align_bottom:
        fy = args.baseline - canvas.getchannel("A").getbbox()[3]
    shifted = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
    shifted.alpha_composite(canvas, (fx, fy))
    arr = np.asarray(shifted).copy()
    arr[:, :, 3] = np.clip((arr[:, :, 3].astype(np.float32) - 35) / 220 * 255, 0, 255).astype(np.uint8)
    shifted = Image.fromarray(arr, "RGBA")
    r, g, b, a = shifted.split()
    rgb = Image.merge("RGB", (r, g, b))
    if not args.no_sharpen:
        rgb = rgb.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=1))
    final = rgb.convert("RGBA"); final.putalpha(a)
    out_frames.append(final)
    bb = final.getchannel("A").getbbox()
    qc.append(dict(src_frame=s, final_shift_x=fx, bbox=list(bb), char_w=bb[2] - bb[0], char_h=bb[3] - bb[1],
                   margin_l=bb[0], margin_r=384 - bb[2], margin_t=bb[1], baseline_y=bb[3],
                   anchor_x=round(anchor_x(final), 2)))
    print(qc[-1])
steps = [abs(qc[(i + 1) % len(qc)]["anchor_x"] - qc[i]["anchor_x"]) for i in range(len(qc))]
print("anchor steps", [round(x, 2) for x in steps], "max", round(max(steps), 2))

out = work / "out-final"; out.mkdir(exist_ok=True)
atlas = Image.new("RGBA", (384 * len(out_frames), 384), (0, 0, 0, 0))
for i, fr in enumerate(out_frames):
    atlas.alpha_composite(fr, (i * 384, 0))
atlas.save(out / f"atlas-{args.outname}-{384*len(out_frames)}x384.png")
sheet = Image.new("RGB", (384 * len(out_frames), 420), (24, 32, 48)); dr = ImageDraw.Draw(sheet)
for i, fr in enumerate(out_frames):
    sheet.paste(fr, (i * 384, 0), fr)
    dr.rectangle([i * 384, 0, (i + 1) * 384 - 1, 383], outline=(120, 140, 170))
    dr.text((i * 384 + 10, 392), f"{i+1} (f{samples[i]})", fill=(255, 255, 255))
sheet.save(out / f"frames-labeled-{args.outname}.png")
gif = []
for fr in out_frames:
    bg = Image.new("RGBA", (384, 384), (24, 32, 48, 255)); bg.alpha_composite(fr)
    gif.append(bg.convert("P", palette=Image.ADAPTIVE, colors=256))
gif[0].save(out / f"{args.outname}.gif", save_all=True, append_images=gif[1:], duration=args.gif_ms, loop=0)
json.dump(dict(samples=samples, period=args.period, scale=scale, crop=list(crop_box),
               adjacentDiffs=[round(x, 3) for x in adj], seamDiff=round(seam, 3),
               seamRatioMax=round(r_max, 3), seamRatioMedian=round(r_med, 3),
               anchorSteps=[round(x, 2) for x in steps], frames=qc),
          open(out / f"qc-{args.outname}.json", "w"), ensure_ascii=False, indent=1)
print("saved", out)
