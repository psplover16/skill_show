#!/usr/bin/env python3
"""潮汐龍巫 racial A3 take2: 96格洋紅底 -> 16格 384 atlas x3 (body/glow/composite).
管線沿用 idle v7 (使用者 2027-01-02 指定方法), 固定 offset, 腳底 y=374."""
import json, math, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.expanduser("~/workspace/video-projects/463aa9ae-a8a3-5018-bd73-7ff8dd35b2a0/frames-take2")
OUT = os.path.join(BASE, "out")
for d in ["frames", "atlas", "qc"]:
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

SELECTED = [0,3,6,10,18,26,34,40,46,52,58,66,74,82,89,94]  # 0-based
SCALE = 0.585
SRC_FEET_Y = 687          # 來源站立腳底 (bbox bottom 687-689, 站立格 687)
BASELINE = 374
X_OFF = round(192 - (74 + 623) / 2 * SCALE)   # 全96格內容跨度置中, 固定
Y_OFF = round(BASELINE - SRC_FEET_Y * SCALE)  # 固定
# 光暈強度: 第1-4格無, 5起漸亮, 11最亮, 12起衰減, 15回正常
GLOW = [0,0,0,0, .18,.35,.55,.72,.86,.96,1.0,.78,.52,.26,0,0]

def key_magenta(rgb):
    a = np.asarray(rgb).astype(np.float32)
    r, g, b = a[...,0], a[...,1], a[...,2]
    excess = np.minimum(r, b) - g
    alpha = np.clip((90 - excess) / 65, 0, 1) * 255
    alpha = np.where(np.minimum(r, b) < 90, np.maximum(alpha, 200), alpha)
    f = 0.25 + 0.75 * alpha / 255.0
    r2 = np.where(r > g, g + (r - g) * f, r)
    b2 = np.where(b > g, g + (b - g) * f, b)
    mask = alpha > 24
    lab, n = ndimage.label(mask)
    if n:
        sizes = ndimage.sum(mask, lab, range(1, n+1))
        small = np.isin(lab, np.where(sizes < 40)[0] + 1)
        alpha = np.where(small, 0, alpha)
    out = np.dstack([r2, g, b2, alpha])
    out[alpha == 0, :3] = 0
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA"), alpha

def bbox_alpha(alpha, thr=12):
    ys, xs = np.where(alpha > thr)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

def pearl_center(rgb, alpha):
    """杖尖珍珠 = 上半部最大亮低飽和連通域質心 (來源座標)."""
    a = np.asarray(rgb).astype(np.int16)
    bright = (a.min(axis=2) > 185) & ((a.max(axis=2) - a.min(axis=2)) < 70) & (alpha > 200)
    bright[360:, :] = False
    lab, n = ndimage.label(bright)
    best, bestn = None, 0
    for k in range(1, n+1):
        yy, xx = np.where(lab == k)
        if len(xx) > bestn:
            bestn, best = len(xx), (float(xx.mean()), float(yy.mean()))
    return best

# 全96格邊距 (只算 alpha, 不留圖)
all_margins, touch = [], []
sel_data = {}
for i in range(96):
    rgb = Image.open(os.path.join(SRC, f"frame_{i+1:03d}.png")).convert("RGB")
    if i in SELECTED:
        keyed, alpha = key_magenta(rgb)
        sel_data[i] = (rgb, keyed, alpha, pearl_center(rgb, alpha))
    else:
        _, alpha = key_magenta(rgb)
    bb = bbox_alpha(alpha)
    m = [bb[0], bb[1], 719-bb[2], 719-bb[3]]
    all_margins.append(m)
    if min(m) <= 0:
        touch.append(i)
min_margins = [min(m[k] for m in all_margins) for k in range(4)]

def glow_cell(center, intensity):
    """暖白淡金放射光暈, 透明底, 半徑受格邊限制避免硬邊裁切."""
    cell = np.zeros((384, 384, 4), np.float32)
    if intensity <= 0:
        return Image.fromarray(cell.astype(np.uint8), "RGBA"), 0
    cx, cy = center
    edge = min(cx, cy, 383-cx, 383-cy)
    radius = min(34 + 28*intensity, edge - 3)
    ys, xs = np.mgrid[0:384, 0:384]
    d = np.hypot(xs-cx, ys-cy) / radius
    fall = np.clip(1-d, 0, 1) ** 2.2
    core = np.exp(-(d*3.2)**2)
    alpha = np.clip((fall*0.55 + core*0.75) * intensity, 0, 1) * 235
    cell[...,0], cell[...,1], cell[...,2] = 255, 238, 196
    cell[...,3] = alpha
    cell[alpha == 0, :3] = 0
    return Image.fromarray(np.clip(cell,0,255).astype(np.uint8), "RGBA"), round(float(radius),1)

atlases = {k: Image.new("RGBA", (6144,384), (0,0,0,0)) for k in ("body","glow","composite")}
cells_body, cells_comp, rows = [], [], []
nw = round(720*SCALE)
for n, i in enumerate(SELECTED):
    rgb, keyed, alpha, pearl_src = sel_data[i]
    resized = keyed.resize((nw, nw), Image.LANCZOS)
    rgb_s = resized.convert("RGB").filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=1))
    arr = np.asarray(Image.merge("RGBA", (*rgb_s.split(), resized.split()[3]))).copy()
    arr[arr[...,3] == 0, :3] = 0
    resized = Image.fromarray(arr, "RGBA")
    body = Image.new("RGBA", (384,384), (0,0,0,0))
    body.alpha_composite(resized, (X_OFF, Y_OFF))
    pearl_cell = (pearl_src[0]*SCALE + X_OFF, pearl_src[1]*SCALE + Y_OFF)
    glow, radius = glow_cell(pearl_cell, GLOW[n])
    comp = glow.copy(); comp.alpha_composite(body)
    for name, cell in (("body",body),("glow",glow),("composite",comp)):
        atlases[name].alpha_composite(cell, (n*384, 0))
    body.save(os.path.join(OUT,"frames",f"racial-a3-body-{n+1:02d}.png"))
    comp.save(os.path.join(OUT,"frames",f"racial-a3-composite-{n+1:02d}.png"))
    cells_body.append(body); cells_comp.append(comp)
    ba = np.asarray(body)[...,3].astype(np.float64)
    cb = bbox_alpha(ba)
    ys, xs = np.mgrid[0:384,384] if False else np.mgrid[0:384,0:384]
    cen = [float((xs*ba).sum()/ba.sum()), float((ys*ba).sum()/ba.sum())]
    # 腳底: 身體下半部中央欄 x 150-260 的最低 alpha (腳/袍底), 與 bbox bottom 並列
    sub = ba[:, 150:261]
    fy = int(np.where(sub > 12)[0].max())
    sb = bbox_alpha(alpha)
    rows.append({"atlas_frame": n+1, "source_frame_0based": i, "source_file": f"frame_{i+1:03d}.png",
        "phase": ["蓄勢"]*4+["舉杖上升"]*3+["高峰"]*4+["回落"]*3+["回起始"]*2,
        "source_bbox": sb, "source_margins_LTRB": all_margins[i],
        "atlas_bbox": cb, "atlas_margins_LTRB": [cb[0],cb[1],383-cb[2],383-cb[3]],
        "content_width_px": cb[2]-cb[0]+1, "content_height_px": cb[3]-cb[1]+1,
        "feet_bottom_y": fy, "bbox_bottom_y": cb[3],
        "content_centroid": [round(cen[0],2), round(cen[1],2)],
        "pearl_center_source": [round(pearl_src[0],1), round(pearl_src[1],1)],
        "pearl_center_cell": [round(pearl_cell[0],1), round(pearl_cell[1],1)],
        "glow_intensity": GLOW[n], "glow_radius_px": radius,
        "x_offset": X_OFF, "y_offset": Y_OFF})
    rows[-1]["phase"] = rows[-1]["phase"][n]
for n in range(16):
    c0, c1 = rows[n]["content_centroid"], rows[(n+1)%16]["content_centroid"]
    rows[n]["centroid_step_to_next_px"] = round(math.hypot(c1[0]-c0[0], c1[1]-c0[1]), 2)

for name, atlas in atlases.items():
    atlas.save(os.path.join(OUT,"atlas",f"atlas-racial-a3-{name}-6144x384-16f.png"))
    atlas.quantize(colors=256, method=Image.FASTOCTREE).save(
        os.path.join(OUT,"atlas",f"atlas-racial-a3-{name}-6144x384-16f-quantized.png"))

def on_bg(cell, color=(24,28,38)):
    bg = Image.new("RGBA", cell.size, color+(255,)); bg.alpha_composite(cell)
    return bg.convert("RGB")

for tag, cells in (("body",cells_body),("composite",cells_comp)):
    gif = [on_bg(c) for c in cells]
    gif[0].save(os.path.join(OUT,f"preview-racial-a3-{tag}-16f-105ms.gif"), save_all=True,
                append_images=gif[1:], duration=[105]*16, loop=0)
    sheet = Image.new("RGB",(1536,1536),(24,28,38))
    for n,c in enumerate(cells):
        sheet.paste(on_bg(c),((n%4)*384,(n//4)*384))
    sheet.save(os.path.join(OUT,"qc",f"contact-sheet-{tag}-16f.jpg"),quality=92)
# 白底查洋紅邊 + 光暈放大 (第11格)
sheet_w = Image.new("RGB",(1536,768),(242,242,242))
for n,c in enumerate(cells_comp[:8]):
    sheet_w.paste(on_bg(c,(242,242,242)),((n%4)*384,(n//4)*384))
sheet_w.save(os.path.join(OUT,"qc","contact-sheet-composite-white.jpg"),quality=92)
crop = on_bg(cells_comp[10]).crop((170,0,384,190)).resize((642,570),Image.NEAREST)
crop.save(os.path.join(OUT,"qc","glow-zoom-frame11.png"))

qc = {"character":"潮汐龍巫","action":"racial","version":"A3 take2 16f",
  "source_mp4":"tide-dragon-witch-racial-a3-take2.mp4","source_frames":96,
  "source_size":[720,720],"source_fps":24,
  "method":"軟性key excess<=25不透明/>=90透明, 暗色保護min(R,B)<90 alpha>=200, "
           "despill g+excess*(0.25+0.75*alpha/255), 連通域<40px清雜點, "
           "720原尺寸去背後LANCZOS縮放, 銳化只套RGB r2/p150/t1, 透明區RGB歸零, "
           "固定x/y offset不逐格補償, 腳底對齊y=374",
  "all_source_min_margins_LTRB":min_margins,"touch_frames":touch,
  "selected_source_frames_0based":SELECTED,"scale":SCALE,
  "x_offset":X_OFF,"y_offset":Y_OFF,"baseline_y":BASELINE,
  "atlas_size":[6144,384],"cell_size":[384,384],"frames":16,"ms_per_frame":105,"loop":True,
  "atlas_min_margins_LTRB":[min(r["atlas_margins_LTRB"][k] for r in rows) for k in range(4)],
  "content_height_px":{"min":min(r["content_height_px"] for r in rows),
                       "max":max(r["content_height_px"] for r in rows),
                       "standing_frames_1_4":[r["content_height_px"] for r in rows[:4]]},
  "content_width_px":{"min":min(r["content_width_px"] for r in rows),
                      "max":max(r["content_width_px"] for r in rows)},
  "feet_bottom_y_range":[min(r["feet_bottom_y"] for r in rows),max(r["feet_bottom_y"] for r in rows)],
  "centroid_steps_px":[r["centroid_step_to_next_px"] for r in rows],
  "glow_curve":GLOW,
  "known_defects":[
    "take2人物偏小: 站立內容高約282px, idle為337-341px, 約小17%; 高峰含舉杖內容高約348px",
    "姿勢為後仰斜舉法杖(戲劇化), 非原設計垂直舉杖寧靜詠唱; 使用者2027-01-02決定用take2不重生",
    "首尾銜接: 第16格髮絲/袍擺仍飄動, 與第1格不完全一致, loop會有輕微跳動",
    "髮絲邊緣可能有輕微洋紅色偏(軟性key殘留), 白底較明顯",
    "quantized版光暈alpha被壓成少數階層, 深底會出現可見圓盤邊; 合成/光暈版建議用未量化原圖或引擎additive混合, 展示頁已改用未量化圖集"],
  "rows":rows}
with open(os.path.join(OUT,"qc","qc-racial-16f.json"),"w",encoding="utf-8") as fh:
    json.dump(qc,fh,ensure_ascii=False,indent=2)
print(json.dumps({k:qc[k] for k in ["all_source_min_margins_LTRB","touch_frames","scale",
  "x_offset","y_offset","atlas_min_margins_LTRB","content_height_px","content_width_px",
  "feet_bottom_y_range","centroid_steps_px"]},ensure_ascii=False))
for r in rows:
    print(r["atlas_frame"], "src",r["source_frame_0based"], r["phase"],
          "wh",r["content_width_px"],r["content_height_px"],
          "margins",r["atlas_margins_LTRB"],"feetY",r["feet_bottom_y"],
          "pearl",r["pearl_center_cell"],"glow",r["glow_intensity"],r["glow_radius_px"])
