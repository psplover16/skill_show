#!/usr/bin/env python3
"""潮汐龍巫 idle A3: 96格洋紅底 -> 16格 384 atlas, 依使用者 2027-01-02 指定方法."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC, OUT = sys.argv[1], sys.argv[2]
for d in ["frames", "atlas", "qc"]:
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

def key_magenta(rgb):
    a = np.asarray(rgb).astype(np.float32)
    r, g, b = a[...,0], a[...,1], a[...,2]
    excess = np.minimum(r, b) - g
    alpha = np.clip((90 - excess) / (90 - 25), 0, 1) * 255
    alpha = np.where(np.minimum(r, b) < 90, np.maximum(alpha, 200), alpha)
    f = 0.25 + 0.75 * alpha / 255.0
    r2 = np.where(r > g, g + (r - g) * f, r)
    b2 = np.where(b > g, g + (b - g) * f, b)
    # 清雜點: alpha 小島 <40px
    mask = alpha > 24
    lab, n = ndimage.label(mask)
    if n:
        sizes = ndimage.sum(mask, lab, range(1, n+1))
        small = np.isin(lab, np.where(sizes < 40)[0] + 1)
        alpha = np.where(small, 0, alpha)
    out = np.dstack([r2, g, b2, alpha])
    out[alpha == 0, :3] = 0  # 透明區 RGB 歸零
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")

frames = [key_magenta(Image.open(os.path.join(SRC, f"{i+1:03d}.png")).convert("RGB"))
          for i in range(96)]

def bbox(im, thr=12):
    a = np.asarray(im)[...,3]
    ys, xs = np.where(a > thr)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

bboxes = [bbox(f) for f in frames]
margins = [[b[0], b[1], 719-b[2], 719-b[3]] for b in bboxes]
touch = [i for i, m in enumerate(margins) if min(m) <= 0]
min_margins = [min(m[k] for m in margins) for k in range(4)]

# 等弧長不等距選 16 格 (含回捲)
small = [np.asarray(f.resize((180,180)))[...,:3].astype(np.float32) for f in frames]
diffs = [float(np.abs(small[i] - small[(i+1) % 96]).mean()) for i in range(96)]
cum = np.cumsum([0] + diffs); total = cum[-1]
selected = [max(0, min(95, int(np.searchsorted(cum, total*k/16) - 1))) for k in range(16)]
for k in range(1, 16):
    if selected[k] <= selected[k-1]:
        selected[k] = selected[k-1] + 1

heights = [bboxes[i][3]-bboxes[i][1]+1 for i in selected]
scale = 340.0 / max(heights)
cxs = [(bboxes[i][0]+bboxes[i][2])/2 for i in selected]
bots = [bboxes[i][3] for i in selected]
mean_cx, mean_bot = sum(cxs)/16, sum(bots)/16
x_offs = [192 - mean_cx*scale - 0.65*(cx-mean_cx)*scale for cx in cxs]
y_raw = [374 - mean_bot*scale - 0.6*(bot-mean_bot)*scale for bot in bots]
y_offs = [0.25*y_raw[(i-1) % 16] + 0.5*y_raw[i] + 0.25*y_raw[(i+1) % 16] for i in range(16)]

atlas = Image.new("RGBA", (6144, 384), (0,0,0,0))
cells, rows = [], []
for n, i in enumerate(selected):
    nw = nh = round(720*scale)
    resized = frames[i].resize((nw, nh), Image.LANCZOS)
    rgb = resized.convert("RGB").filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=1))
    arr = np.asarray(Image.merge("RGBA", (*rgb.split(), resized.split()[3]))).copy()
    arr[arr[...,3] == 0, :3] = 0
    resized = Image.fromarray(arr, "RGBA")
    cell = Image.new("RGBA", (384,384), (0,0,0,0))
    cell.alpha_composite(resized, (round(x_offs[n]), round(y_offs[n])))
    cells.append(cell)
    atlas.alpha_composite(cell, (n*384, 0))
    cell.save(os.path.join(OUT, "frames", f"idle-a3-16f-{n+1:02d}-v4.png"))
    cb = bbox(cell)
    a = np.asarray(cell)[...,3].astype(np.float64)
    ys, xs = np.mgrid[0:384, 0:384]
    cen = [float((xs*a).sum()/a.sum()), float((ys*a).sum()/a.sum())]
    rows.append({"atlas_frame": n+1, "source_frame": i, "source_bbox": bboxes[i],
                 "source_margins_LTRB": margins[i], "source_touch_edge": i in touch,
                 "atlas_bbox": cb,
                 "atlas_margins_LTRB": [cb[0], cb[1], 383-cb[2], 383-cb[3]],
                 "content_width_px": cb[2]-cb[0]+1, "content_height_px": cb[3]-cb[1]+1,
                 "content_centroid": [round(cen[0],2), round(cen[1],2)],
                 "x_offset": round(x_offs[n]), "y_offset": round(y_offs[n]),
                 "bottom_y": cb[3], "known_defects": "待使用者驗收"})
for n in range(16):
    c0, c1 = rows[n]["content_centroid"], rows[(n+1) % 16]["content_centroid"]
    rows[n]["centroid_step_to_next_px"] = round(math.hypot(c1[0]-c0[0], c1[1]-c0[1]), 2)

atlas.save(os.path.join(OUT, "atlas", "atlas-idle-a3-6144x384-16f-v4.png"))
atlas.quantize(colors=256, method=Image.FASTOCTREE).save(
    os.path.join(OUT, "atlas", "atlas-idle-a3-6144x384-16f-quantized-v4.png"))

def on_bg(cell, color=(24,28,38)):
    bg = Image.new("RGBA", cell.size, color+(255,)); bg.alpha_composite(cell)
    return bg.convert("RGB")

gif = [on_bg(c) for c in cells]
gif[0].save(os.path.join(OUT, "preview-idle-a3-16f-88ms-v4.gif"), save_all=True,
            append_images=gif[1:], duration=[88]*16, loop=0)
sheet = Image.new("RGB", (1536, 1536), (24,28,38))
for n, c in enumerate(cells):
    sheet.paste(on_bg(c), ((n % 4)*384, (n//4)*384))
sheet.save(os.path.join(OUT, "qc", "contact-sheet-selected16-v4.jpg"), quality=92)
# 邊緣放大查光暈: 第1格頭部/髮絲區 x2
crop = on_bg(cells[0]).crop((60, 20, 340, 200)).resize((560, 360), Image.NEAREST)
crop.save(os.path.join(OUT, "qc", "edge-zoom-frame01-v4.png"))

qc = {"character": "潮汐龍巫", "action": "idle", "version": "A3 16f v4",
      "method": "軟性key excess<=25不透明/>=90透明, 暗色保護min(R,B)<90 alpha>=200, "
                "despill g+excess*(0.25+0.75*alpha/255), 連通域<40px清雜點, "
                "720原尺寸去背後LANCZOS縮放, 銳化只套RGB r2/p150/t1, 透明區RGB歸零, "
                "x bbox中心65%補償, y平滑偏移",
      "source_frames": 96, "source_size": [720,720], "source_fps": 24,
      "all_source_min_margins_LTRB": min_margins, "touch_frames": touch,
      "selected_source_frames": selected, "scale": round(scale,4), "baseline_y": 374,
      "atlas_size": [6144,384], "cell_size": [384,384], "frames": 16,
      "ms_per_frame": 88, "loop": True,
      "atlas_min_margins_LTRB": [min(r["atlas_margins_LTRB"][k] for r in rows) for k in range(4)],
      "content_height_px": {"min": min(r["content_height_px"] for r in rows),
                            "max": max(r["content_height_px"] for r in rows)},
      "content_width_px": {"min": min(r["content_width_px"] for r in rows),
                           "max": max(r["content_width_px"] for r in rows)},
      "centroid_steps_px": [r["centroid_step_to_next_px"] for r in rows],
      "rows": rows}
with open(os.path.join(OUT, "qc", "qc-16f-v4.json"), "w", encoding="utf-8") as fh:
    json.dump(qc, fh, ensure_ascii=False, indent=2)
print(json.dumps({k: qc[k] for k in ["all_source_min_margins_LTRB","touch_frames",
      "selected_source_frames","scale","atlas_min_margins_LTRB","content_height_px",
      "content_width_px","centroid_steps_px"]}, ensure_ascii=False))
