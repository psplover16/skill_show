import pathlib, json, base64, re
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

root = pathlib.Path.home() / "workspace/skill_show_work"
sd = root / "forest-priestess-death"
frames = sorted((sd / "frames-source96").glob("*.png"))
stats = json.loads((sd / "analyze96.json").read_text())

# 完整倒下過程:站立踉蹌 -> 法杖脫手 -> 倒下中段(44-71) -> 躺下不動
sel = [0, 10, 20, 30, 38, 44, 48, 52, 56, 60, 64, 68, 71, 76, 84, 92]
feetY = 713  # 躺下底來源 y,對齊 374
# 最寬格內容貼滿 720;縮到邊距約10px吃緊但不裁切
scale = 364 / 720
offx = (384 - 720 * scale) / 2
offy = 374 - feetY * scale
print("scale", round(scale, 4), "off", round(offx, 1), round(offy, 1))

def key_rgba(rgb):
    a = rgb.astype(np.int16); r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    excess = (np.minimum(r, b) - g).astype(np.int32)
    alpha = np.clip((90 - excess) * 255 // 65, 0, 255)
    alpha = np.where(np.minimum(r, b) < 90, np.maximum(alpha, 200), alpha).astype(np.uint8)
    out = rgb.astype(np.float32).copy(); af = alpha.astype(np.float32) / 255; gg = out[..., 1]
    for c in (0, 2):
        ex = out[..., c] - gg
        out[..., c] = np.where(ex > 0, gg + ex * (0.25 + 0.75 * af), out[..., c])
    out = np.clip(out, 0, 255).astype(np.uint8)
    mask = alpha > 24; lab, n = ndimage.label(mask)
    if n:
        sizes = ndimage.sum(mask, lab, range(1, n + 1)); keep = np.zeros(n + 1, bool); keep[1:] = sizes >= 40
        alpha = np.where(keep[lab], alpha, 0).astype(np.uint8)
    rgba = np.dstack([out, alpha]); rgba[alpha == 0, 0:3] = 0
    return rgba

def edge_cols(si):
    a = np.array(Image.open(frames[si]).convert("RGB")).astype(int)
    ex = np.minimum(a[:, :, 0], a[:, :, 2]) - a[:, :, 1]
    m = ex < 60
    return int(m[:, 0].sum()), int(m[:, 719].sum())

cells = []; qc = []
for idx, si in enumerate(sel):
    rgb = np.array(Image.open(frames[si]).convert("RGB"))
    rgba = Image.fromarray(key_rgba(rgb), "RGBA")
    nw = nh = round(720 * scale)
    small = rgba.resize((nw, nh), Image.LANCZOS)
    r, g, b, al = small.split()
    rgb2 = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=1))
    sharp = rgb2.convert("RGBA"); sharp.putalpha(al)
    arr = np.array(sharp); arr[arr[:, :, 3] == 0, 0:3] = 0; sharp = Image.fromarray(arr, "RGBA")
    cell = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
    cell.paste(sharp, (round(offx), round(offy)), sharp)
    cells.append(cell)
    aa = np.array(cell)[:, :, 3]; ys, xs = np.where(aa > 24)
    lc, rc = edge_cols(si)
    qc.append(dict(frame=idx + 1, src=si,
        srcMargins=[stats[si]['x0'], stats[si]['y0'], 719 - stats[si]['x1'], 719 - stats[si]['y1']],
        srcEdgeColPx=[lc, rc],
        atlasMargins=[int(xs.min()), int(ys.min()), int(383 - xs.max()), int(383 - ys.max())],
        contentW=int(xs.max() - xs.min() + 1), contentH=int(ys.max() - ys.min() + 1),
        bboxBottom=int(ys.max())))

out = sd / "out"
fdir = out / "frames-v2"
for d in (fdir, out / "atlas", out / "qc"): d.mkdir(parents=True, exist_ok=True)
atlas = Image.new("RGBA", (6144, 384), (0, 0, 0, 0))
for i, c in enumerate(cells):
    atlas.paste(c, (i * 384, 0), c); c.save(fdir / f"frame-{i+1:02d}-src{sel[i]}.png")
aname = "atlas-forest-priestess-death-v2-6144x384-16f.png"
atlas.save(out / "atlas" / aname)
atlas.quantize(colors=256, method=Image.FASTOCTREE).save(out / "atlas" / aname.replace(".png", "-quantized.png"))
gif = [Image.alpha_composite(Image.new("RGBA", (384, 384), (24, 28, 36, 255)), c).convert("RGB") for c in cells]
gif[0].save(out / "preview-forest-priestess-death-v2-16f-140ms.gif", save_all=True, append_images=gif[1:], duration=140, loop=0)
for bg, tag in [((24, 28, 36), "dark"), ((255, 0, 255), "magenta"), ((255, 255, 255), "white")]:
    sheet = Image.new("RGB", (1536, 1536), bg)
    for i, c in enumerate(cells):
        sheet.paste(Image.alpha_composite(Image.new("RGBA", (384, 384), bg + (255,)), c).convert("RGB"), ((i % 4) * 384, (i // 4) * 384))
    sheet.resize((1024, 1024)).save(out / "qc" / f"contact-death-v2-16f-{tag}.jpg", quality=88)

minm = [min(q['atlasMargins'][k] for q in qc) for k in range(4)]
defects = [
 "v2納入倒下中段44-71，完整站立->踉蹌捂胸->法杖脫手->倒下->躺下，無跳格",
 "scale由最寬格(內容貼滿720)決定，邊距吃緊約10px，轉換不裁切內容",
 "來源實況：倒下中段尾尖貼左緣、杖頭貼右緣，來源本身已裁掉尖端少許(src52/56/60/64左緣10-22px高、右緣6-12px高)，縮小無法還原",
 "躺下底y713對齊374；站立內容高約329px，人物仍比idle(約365)小",
 "倒下中段來源較模糊(sharp值低)，屬動態模糊無法修復",
]
qcdoc = dict(action="death", version="v2", msPerFrame=140, selected=sel, scale=round(scale, 4),
    offset=[round(offx, 1), round(offy, 1)], feetBaselineY=374, sourceFeetY=feetY,
    atlasMinMargins=minm, frames=qc, knownDefects=defects)
(out / "qc" / "qc-forest-priestess-death-v2-16f.json").write_text(json.dumps(qcdoc, ensure_ascii=False, indent=1))
print("sel", sel, "minMargins", minm)
for q in qc: print(q)

# 更新展示頁 death(c5) 用 v2:只換該卡 base64、sel、說明文字
html_path = root / "森語龍祭司-全動作展示.html"
html = html_path.read_text(encoding="utf-8")
b64 = base64.b64encode((out / "atlas" / aname).read_bytes()).decode()
html, n1 = re.subn(r"(\.c5 \.spr,\.c5 \.thumb\{background-image:url\(data:image/png;base64,)[A-Za-z0-9+/=]+(\)\})",
                   lambda m: m.group(1) + b64 + m.group(2), html)
html, n2 = re.subn(r'"sel": \[0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 43, 72, 74, 75, 76\]',
                   '"sel": ' + json.dumps(sel), html)
html, n3 = re.subn(r"被裁切格未納入，倒下中段缺失（src43 跳 src72）；人物偏小。",
                   "v2 納入倒下中段，完整倒下無跳格；邊距吃緊約10px，來源尾尖/杖頭貼邊少許裁切；人物偏小。", html)
# 小圖 title src 同步
sec = re.search(r'<section class="card c5">.*?</section>', html, re.S)
if sec:
    s = sec.group(0)
    for i, si in enumerate(sel):
        s = re.sub(rf'(title="第{i+1}格 src)\d+(")', rf'\g<1>{si}\g<2>', s)
    html = html[:sec.start()] + s + html[sec.end():]
assert n1 == 1 and n2 == 1, (n1, n2, n3)
html_path.write_text(html, encoding="utf-8")
print("showcase updated", n1, n2, n3, len(html))
