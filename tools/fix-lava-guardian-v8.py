#!/usr/bin/env python3
"""岩盾格擋重生:盾放胸口前,盾面朝左盾背貼身體,側面只見盾側緣厚度不見盾面正臉。
流程原位>舉起>胸口>閃光>回原位,錘每格在。"""
import base64, io, json, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
G = ROOT / "families/lava/lava-guardian"
OUT = Path.home() / "workspace/your_files"
SHEET = G / "candidates/media-generation-create-a-12-frame-2d-game-spri-0-42002d23-e6bd-4067-9659-f585ef1f1e77.webp"

def load_b64(p):
    return Image.open(io.BytesIO(base64.b64decode(Path(p).read_text()))).convert("RGBA")

idle = load_b64(G / "atlas-idle-3072x384.png.b64").crop((0, 0, 384, 384))
ib = idle.getchannel("A").point(lambda a: 255 if a > 16 else 0).getbbox()
print("idle bbox", ib)

def key_magenta(im):
    a = np.asarray(im.convert("RGB")).astype(np.int32)
    d = np.sqrt((a[..., 0] - 255) ** 2 + a[..., 1] ** 2 + (a[..., 2] - 255) ** 2)
    alpha = np.clip((d - 60) / 90 * 255, 0, 255).astype(np.uint8)
    rgb = a.copy()
    spill = (rgb[..., 0] > 90) & (rgb[..., 2] > 90) & (rgb[..., 1] < rgb[..., 0] * 0.7)
    rgb[spill, 0] = rgb[spill, 1]; rgb[spill, 2] = rgb[spill, 1]
    return Image.fromarray(np.dstack([rgb.astype(np.uint8), alpha]), "RGBA")

im = key_magenta(Image.open(SHEET))
W, H = im.size; cw, ch = W // 6, H // 2
fr = []
for r in range(2):
    for c in range(6):
        cell = im.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
        bb = cell.getchannel("A").point(lambda a: 255 if a > 16 else 0).getbbox()
        fr.append(cell.crop(bb))
print("frame sizes", [(f.width, f.height) for f in fr])

target_h = ib[3] - ib[1]
g = min(target_h / max(f.height for f in fr), 304 / max(f.width for f in fr))
atlas = Image.new("RGBA", (384 * 12, 384), (0, 0, 0, 0))
cx = (ib[0] + ib[2]) / 2
stats = []
for i, f in enumerate(fr):
    s = f.resize((max(1, round(f.width * g)), max(1, round(f.height * g))), Image.LANCZOS)
    x = max(40, min(384 - 40 - s.width, round(cx - s.width / 2)))
    y = ib[3] - s.height
    atlas.alpha_composite(s, (i * 384 + x, y))
    stats.append((s.width, s.height, x, 384 - x - s.width, y, y + s.height))
print("g", round(g, 3), "minmargin", min(min(s[2], s[3]) for s in stats), "heights", [s[1] for s in stats], "bottoms", [s[5] for s in stats])

buf = io.BytesIO(); atlas.quantize(colors=256, method=Image.FASTOCTREE).save(buf, "PNG", optimize=True)
(G / "atlas-skill-block-4608x384.png.b64").write_text(base64.b64encode(buf.getvalue()).decode())

# monster.json notes
mp = G / "monster.json"; d = json.loads(mp.read_text())
d["notes"] += " 2026-12-19 Lin修正8:岩盾格擋重生,盾放胸口前盾面朝左盾背貼身體,側面只見盾側緣厚度不見盾面正臉,方向與身體一致;流程原位>舉起>胸口>閃光>回原位,錘每格都在,身體不移動。"
mp.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")

# assets sync: friend-lava-6.js 內 skill-block 半尺寸 webp
def webp_b64(a):
    half = a.resize((a.width // 2, 192), Image.LANCZOS)
    b = io.BytesIO(); half.save(b, "WEBP", quality=82)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()

src = webp_b64(atlas)
ap = ROOT / "assets/friend-lava-6.js"; txt = ap.read_text()
txt2, n = re.subn(r'("lava-lava-guardian-skill-block":\s*")data:image/[^"]+(")',
                  lambda m: m.group(1) + src + m.group(2), txt)
print("assets replaced", n)
if n == 1: ap.write_text(txt2)

# 逐格圖全中文
font = next((p for p in ["/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"] if Path(p).exists()), None)
F = lambda sz: ImageFont.truetype(font, sz) if font else ImageFont.load_default()
sheet = Image.new("RGB", (1152, 660), (34, 36, 44)); dr = ImageDraw.Draw(sheet)
dr.text((16, 10), "技能 岩盾格擋（盾面朝左・只見側緣）", fill=(255, 220, 80), font=F(30))
labels = ["盾原位","逐漸舉起","逐漸舉起","舉向胸口","盾在胸口前","盾在胸口前","盾閃光開始","盾閃光最亮","盾閃光消退","逐漸回原位","逐漸回原位","回原位"]
for i in range(12):
    f = atlas.crop((i * 384 + 96, 168, (i + 1) * 384 - 96, 384)).resize((192, 216))
    x, y = (i % 6) * 192, 60 + (i // 6) * 300
    sheet.paste(f, (x, y), f)
    dr.text((x + 58, y + 200), f"第{i+1}格", fill=(255, 220, 80), font=F(26))
    dr.text((x + 34, y + 232), labels[i], fill=(200, 210, 225), font=F(20))
sheet.save(OUT / "lava-guardian-block-frames-v9.jpg", quality=88)

# 展示頁 v12:以 v10 為底換格擋
html = (OUT / "lava-check-05-v10.html").read_text()
entry = json.dumps({"key": "skill-block", "label": "技能 岩盾格擋", "frames": 12,
                    "fw": 192, "dur": 1.68, "src": src}, ensure_ascii=False)
html2, n = re.subn(r'\{"key": "skill-block",.*?\}(?=, \{"key": "death")', entry, html, flags=re.S)
assert n == 1, n
(OUT / "lava-check-05-v12.html").write_text(html2)
print("showcase bytes", len(html2))
