#!/usr/bin/env python3
"""岩盾格擋三版候選:去洋紅、切格、身體對齊idle、邊距>=40。未定版不覆蓋正式版。"""
import base64, io, json, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CAND = ROOT / "families/lava/lava-guardian/candidates"
OUT = Path.home() / "workspace/your_files"
SHEETS = {
    1: "media-generation-create-a-12-frame-2d-game-spri-0-4cc8eaa5-198d-4946-9796-77bcbfd355f2.webp",
    2: "media-generation-12-frame-2d-sprite-sheet-6-col-0-31251b64-8fa6-4474-98e2-dd0d002e693b.webp",
    3: "media-generation-exactly-12-frames-in-6-columns-0-894883ff-119a-41b3-9e93-3f50f3acd54b.webp",
}

def load_b64(p):
    return Image.open(io.BytesIO(base64.b64decode(Path(p).read_text()))).convert("RGBA")

idle = load_b64(ROOT / "families/lava/lava-guardian/atlas-idle-3072x384.png.b64").crop((0, 0, 384, 384))
ib = idle.getchannel("A").point(lambda a: 255 if a > 16 else 0).getbbox()
print("idle bbox", ib, "h", ib[3] - ib[1])

def key_magenta(im):
    a = np.asarray(im.convert("RGB")).astype(np.int32)
    d = np.sqrt((a[..., 0] - 255) ** 2 + a[..., 1] ** 2 + (a[..., 2] - 255) ** 2)
    alpha = np.clip((d - 60) / 90 * 255, 0, 255).astype(np.uint8)
    # 去洋紅溢色
    rgb = a.copy()
    spill = (rgb[..., 0] > 90) & (rgb[..., 2] > 90) & (rgb[..., 1] < rgb[..., 0] * 0.7)
    rgb[spill, 0] = rgb[spill, 1]
    rgb[spill, 2] = rgb[spill, 1]
    out = np.dstack([rgb.astype(np.uint8), alpha])
    return Image.fromarray(out, "RGBA")

def frames_of(sheet):
    im = key_magenta(Image.open(CAND / sheet))
    W, H = im.size
    cw, ch = W // 6, H // 2
    fr = []
    for r in range(2):
        for c in range(6):
            cell = im.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
            bb = cell.getchannel("A").point(lambda a: 255 if a > 16 else 0).getbbox()
            fr.append(cell.crop(bb) if bb else cell)
    return fr

def build(fr):
    # 單一倍率:高度對齊idle,同時最大寬<=304(邊距40)
    target_h = ib[3] - ib[1]
    maxh = max(f.height for f in fr); maxw = max(f.width for f in fr)
    g = min(target_h / maxh, 304 / maxw, 334 / maxh)
    atlas = Image.new("RGBA", (384 * 12, 384), (0, 0, 0, 0))
    stats = []
    for i, f in enumerate(fr):
        s = f.resize((max(1, round(f.width * g)), max(1, round(f.height * g))), Image.LANCZOS)
        # 身體不移動:底對齊idle底,水平以內容中心對齊idle中心
        cx = (ib[0] + ib[2]) / 2
        x = round(cx - s.width / 2); y = ib[3] - s.height
        x = max(40, min(384 - 40 - s.width, x))
        atlas.alpha_composite(s, (i * 384 + x, y))
        stats.append((s.width, s.height, x, 384 - x - s.width, y))
    return atlas, g, stats

font_paths = ["/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
              "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"]
font = next((p for p in font_paths if Path(p).exists()), None)
def F(sz):
    return ImageFont.truetype(font, sz) if font else ImageFont.load_default()

atlases = {}
for v, sheet in SHEETS.items():
    atlas, g, stats = build(frames_of(sheet))
    atlases[v] = atlas
    print(f"v{v} g={g:.3f} minmargin={min(min(s[2], s[3]) for s in stats)} heights={[s[1] for s in stats]}")
    buf = io.BytesIO(); atlas.quantize(colors=256, method=Image.FASTOCTREE).save(buf, "PNG", optimize=True)
    (CAND / f"atlas-skill-block-candidate-v{v}-4608x384.png.b64").write_text(base64.b64encode(buf.getvalue()).decode())
    # 逐格圖全中文
    sheet_im = Image.new("RGB", (384 * 6 // 2, 300 * 2 + 60), (34, 36, 44))
    d = ImageDraw.Draw(sheet_im)
    d.text((16, 10), f"岩盾格擋 第{v}版（候選）", fill=(255, 220, 80), font=F(30))
    for i in range(12):
        fr = atlas.crop((i * 384 + 96, 168, (i + 1) * 384 - 96, 384)).resize((192, 216))
        x, y = (i % 6) * 192, 60 + (i // 6) * 300
        sheet_im.paste(fr, (x, y), fr)
        d.text((x + 70, y + 200), f"第{i+1}格", fill=(255, 220, 80), font=F(26))
    sheet_im.save(OUT / f"lava-guardian-block-candidate-v{v}.jpg", quality=88)

# 展示頁:以v10為底,格擋換三版候選
html = (OUT / "lava-check-05-v10.html").read_text()
def webp_b64(atlas):
    half = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); half.save(buf, "WEBP", quality=82)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()

entries = ",".join(
    json.dumps({"key": f"skill-block-v{v}", "label": f"技能 岩盾格擋（第{v}版候選）",
                "frames": 12, "fw": 192, "dur": 1.68, "src": webp_b64(atlases[v])}, ensure_ascii=False)
    for v in (1, 2, 3))
html2, n = re.subn(r'\{"key": "skill-block",.*?\}(?=, \{"key": "death")', entries, html, flags=re.S)
assert n == 1, n
(OUT / "lava-check-05-v11.html").write_text(html2)
print("showcase", len(html2))
