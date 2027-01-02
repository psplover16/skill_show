#!/usr/bin/env python3
import json, math, os, sys
import numpy as np
from PIL import Image, ImageFilter

SRC = sys.argv[1]
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(OUT, "frames"), exist_ok=True)
os.makedirs(os.path.join(OUT, "atlas"), exist_ok=True)
os.makedirs(os.path.join(OUT, "qc"), exist_ok=True)

def key_magenta(rgb):
    a = np.asarray(rgb).astype(np.int16)
    r, g, b = a[...,0], a[...,1], a[...,2]
    m = np.minimum(r, b) - g  # magenta-ness
    # alpha: m<=35 fully opaque, m>=170 fully transparent
    alpha = np.clip((170 - m) / (170 - 35), 0, 1)
    # despill: pull R,B down toward G where magenta-ness is high
    spill = np.clip((m - 35) / 135, 0, 1)
    r2 = r - (r - g) * spill * 0.85
    b2 = b - (b - g) * spill * 0.85
    out = np.dstack([np.clip(r2,0,255), g, np.clip(b2,0,255),
                     (alpha*255)]).astype(np.uint8)
    return Image.fromarray(out, "RGBA"), m

frames = []
for i in range(96):
    im = Image.open(os.path.join(SRC, f"{i+1:03d}.png")).convert("RGB")
    rgba, _ = key_magenta(im)
    frames.append(rgba)

def bbox(im):
    a = np.asarray(im)[...,3]
    ys, xs = np.where(a > 12)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

bboxes = [bbox(f) for f in frames]
margins = [[b[0], b[1], 719-b[2], 719-b[3]] for b in bboxes]
touch = [i for i, mg in enumerate(margins) if min(mg) <= 0]
min_margins = [min(mg[k] for mg in margins) for k in range(4)]

# equal arc-length selection over 96 frames incl. loop wrap
small = [np.asarray(f.resize((180,180)))[...,:3].astype(np.float32) for f in frames]
diffs = []
for i in range(96):
    d = np.abs(small[i] - small[(i+1) % 96]).mean()
    diffs.append(float(d))
cum = np.cumsum([0] + diffs)
total = cum[-1]
selected = []
N=int(os.environ.get("NFRAMES","8"))
for k in range(N):
    target = total * k / N
    idx = int(np.searchsorted(cum, target) - 1)
    selected.append(max(0, min(95, idx)))
# ensure strictly increasing
for k in range(1, N):
    if selected[k] <= selected[k-1]:
        selected[k] = selected[k-1] + 1

heights = [bboxes[i][3]-bboxes[i][1]+1 for i in selected]
scale = 340.0 / max(heights)
# common transform from mean bbox center/bottom of selected
cx = sum((bboxes[i][0]+bboxes[i][2])/2 for i in selected)/N
bottom = sum(bboxes[i][3] for i in selected)/N

atlas = Image.new("RGBA", (384*N, 384), (0,0,0,0))
rows = []
cells = []
for n, i in enumerate(selected):
    f = frames[i]
    nw, nh = round(720*scale), round(720*scale)
    resized = f.resize((nw, nh), Image.LANCZOS)
    rgb = resized.convert("RGB").filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=1))
    resized = Image.merge("RGBA", (*rgb.split(), resized.split()[3]))
    cell = Image.new("RGBA", (384,384), (0,0,0,0))
    x_off = round(192 - cx*scale)
    y_off = round(374 - bottom*scale)
    cell.alpha_composite(resized, (x_off, y_off))
    cells.append(cell)
    atlas.alpha_composite(cell, (n*384, 0))
    cell.save(os.path.join(OUT, "frames", f"idle-a3-{n+1:02d}.png"))
    cb = bbox(cell)
    a = np.asarray(cell)[...,3].astype(np.float64)
    ys, xs = np.mgrid[0:384, 0:384]
    cen = [float((xs*a).sum()/a.sum()), float((ys*a).sum()/a.sum())]
    rows.append({
        "atlas_frame": n+1, "source_frame": i,
        "source_bbox": bboxes[i],
        "source_margins_LTRB": margins[i],
        "atlas_bbox": cb,
        "atlas_margins_LTRB": [cb[0], cb[1], 383-cb[2], 383-cb[3]],
        "content_width_px": cb[2]-cb[0]+1,
        "content_height_px": cb[3]-cb[1]+1,
        "content_centroid": [round(cen[0],2), round(cen[1],2)],
        "bottom_y": cb[3],
    })

for n in range(N):
    c0 = rows[n]["content_centroid"]; c1 = rows[(n+1)%N]["content_centroid"]
    rows[n]["centroid_step_to_next_px"] = round(math.hypot(c1[0]-c0[0], c1[1]-c0[1]), 2)

atlas.save(os.path.join(OUT, "atlas", f"atlas-idle-a3-{384*N}x384-v2-16f.png"))
q = atlas.quantize(colors=256, method=Image.FASTOCTREE)
q.save(os.path.join(OUT, "atlas", f"atlas-idle-a3-{384*N}x384-quantized-v2-16f.png"))

# previews: gif on dark bg, contact sheet selected on dark, atlas strip on dark
def on_bg(cell, color=(24,28,38)):
    bg = Image.new("RGBA", cell.size, color+(255,))
    bg.alpha_composite(cell)
    return bg.convert("RGB")

gif_frames = [on_bg(c) for c in cells]
gif_frames[0].save(os.path.join(OUT, "preview-idle-a3-16f-88ms-v2.gif"),
                   save_all=True, append_images=gif_frames[1:],
                   duration=[88]*N, loop=0)
sheet = Image.new("RGB", (384*4, 384*((N+3)//4)), (24,28,38))
for n, c in enumerate(cells):
    sheet.paste(on_bg(c), ((n%4)*384, (n//4)*384))
sheet.save(os.path.join(OUT, "qc", "contact-sheet-selected16-v2.jpg"), quality=92)
strip = Image.new("RGBA", (384*N,384), (24,28,38,255))
strip.alpha_composite(atlas)
strip.convert("RGB").save(os.path.join(OUT, "qc", "atlas-preview-dark-v2-16f.jpg"), quality=92)

qc = {
    "character": "潮汐龍巫", "action": "idle", "version": "A3 v1",
    "source_frames": 96, "source_size": [720,720], "source_fps": 24,
    "all_source_min_margins_LTRB": min_margins,
    "touch_frames": touch,
    "selected_source_frames": selected,
    "selection": "等弧長選格: 累積逐格影像差(含95->0回捲)均分8段",
    "scale": round(scale,4), "baseline_y": 374,
    "atlas_size": [384*N,384], "cell_size": [384,384],
    "frames": N, "ms_per_frame": round(1400/N), "loop": True,
    "atlas_min_margins_LTRB": [min(r["atlas_margins_LTRB"][k] for r in rows) for k in range(4)],
    "content_height_px": {"min": min(r["content_height_px"] for r in rows),
                          "max": max(r["content_height_px"] for r in rows)},
    "content_width_px": {"min": min(r["content_width_px"] for r in rows),
                         "max": max(r["content_width_px"] for r in rows)},
    "rows": rows,
}
with open(os.path.join(OUT, "qc", "qc-v2-16f.json"), "w", encoding="utf-8") as fh:
    json.dump(qc, fh, ensure_ascii=False, indent=2)
print(json.dumps({k: qc[k] for k in ["all_source_min_margins_LTRB","touch_frames",
    "selected_source_frames","scale","atlas_min_margins_LTRB",
    "content_height_px","content_width_px"]}, ensure_ascii=False))
for r in rows:
    print(r["atlas_frame"], "src", r["source_frame"], "bbox", r["atlas_bbox"],
          "margins", r["atlas_margins_LTRB"], "centroid_step", r["centroid_step_to_next_px"])
