#!/usr/bin/env python3
"""射手後跳射擊格序右移一格(12->1,取消13)；騎士衝鋒第5/7格右側光點清除。"""
import base64, io, json, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
OUT = Path.home() / "workspace/your_files"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FW = 384

def load(p):
    return Image.open(io.BytesIO(base64.b64decode(Path(p).read_text()))).convert("RGBA")

def save_b64(im, p):
    q = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
    buf = io.BytesIO(); q.save(buf, "PNG", optimize=True)
    Path(p).write_text(base64.b64encode(buf.getvalue()).decode())

def half_webp_uri(im):
    h = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    buf = io.BytesIO(); h.save(buf, "WEBP", quality=80)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()

def frames(im):
    return [im.crop((i * FW, 0, (i + 1) * FW, FW)) for i in range(im.width // FW)]

def join(fs):
    im = Image.new("RGBA", (FW * len(fs), FW), (0, 0, 0, 0))
    for i, f in enumerate(fs): im.paste(f, (i * FW, 0))
    return im

def sheet(im, title, path):
    fs = frames(im); cols = 4; rows = (len(fs) + cols - 1) // cols
    W, H = cols * 384, 70 + rows * 440
    c = Image.new("RGB", (W, H), (38, 42, 56)); d = ImageDraw.Draw(c)
    ft = ImageFont.truetype(FONT, 34); fl = ImageFont.truetype(FONT, 30)
    d.text((18, 14), title, font=ft, fill=(255, 220, 60))
    for i, f in enumerate(fs):
        x, y = (i % cols) * 384, 70 + (i // cols) * 440
        c.paste(f, (x, y), f)
        t = f"第{i+1}格"; tw = d.textlength(t, font=fl)
        d.text((x + (384 - tw) / 2, y + 392), t, font=fl, fill=(255, 220, 60))
    c.save(path, quality=88)

def replace_asset(asset, key, uri):
    p = ROOT / "assets" / asset; s = p.read_text()
    s2, n = re.subn(r'("' + re.escape(key) + r'":\s*")[^"]+(")',
                    lambda m: m.group(1) + uri + m.group(2), s, count=1)
    assert n == 1, (asset, key); p.write_text(s2)

def showcase(old, new, key, uri):
    s = (OUT / old).read_text()
    s2, n = re.subn(r'("key":\s*"' + re.escape(key) + r'".*?"src":\s*")[^"]+(")',
                    lambda m: m.group(1) + uri + m.group(2), s, count=1, flags=re.S)
    assert n == 1, key; (OUT / new).write_text(s2)

# --- 1. 射手後跳射擊：照順序 全體向後移 -> 12變1 -> 取消13 ---
ap = ROOT / "families/lava/lava-archer/atlas-skill-backjump-4608x384.png.b64"
old = frames(load(ap)); assert len(old) == 12
shifted = [None] + old          # 全體向後移一格：第1格變第2格...第12格變第13格
shifted[0] = old[11]            # 第12格變成第1格
new_fs = shifted[:12]           # 取消第13格
archer = join(new_fs)
save_b64(archer, ap)
uri = half_webp_uri(archer)
replace_asset("friend-lava-8.js", "lava-lava-archer-skill-backjump", uri)
showcase("lava-check-07-v2.html", "lava-check-07-v3.html", "skill-backjump", uri)
sheet(archer, "熔火射手 技能 後跳射擊（格序修正）", OUT / "lava-archer-backjump-frames-v2.jpg")
mp = ROOT / "families/lava/lava-archer/monster.json"
d = json.loads(mp.read_text()); a = d["actions"]["skill-backjump"]
a["releaseFrame"] = 6; a["releaseTimeSec"] = 0.7
d["notes"] += " 2026-12-19 後跳射擊格序:全體向後移一格,第12格變第1格,取消第13格,仍12格,釋放格5->6。"
mp.write_text(json.dumps(d, ensure_ascii=False, indent=2))

# --- 2. 騎士黑曜衝鋒第5/7格右側不明光點清除 ---
kp = ROOT / "families/lava/lava-obsidian-knight/atlas-skill-charge-4608x384.png.b64"
kfs = frames(load(kp)); removed = []
for idx in (4, 6):  # 第5、7格
    arr = np.array(kfs[idx]); alpha = arr[:, :, 3] > 16
    lab, n = ndimage.label(alpha)
    sizes = ndimage.sum(alpha, lab, range(1, n + 1))
    main = int(np.argmax(sizes)) + 1
    for j in range(1, n + 1):
        if j == main: continue
        ys, xs = np.where(lab == j)
        # 右側小光點：中心在右半部且面積小
        if xs.mean() > 260 and len(xs) < 80:
            arr[lab == j] = 0; removed.append((idx + 1, len(xs), int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())))
    kfs[idx] = Image.fromarray(arr)
knight = join(kfs)
save_b64(knight, kp)
uri = half_webp_uri(knight)
replace_asset("friend-lava-9.js", "lava-lava-obsidian-knight-skill-charge", uri)
showcase("lava-check-08-v2.html", "lava-check-08-v3.html", "skill-charge", uri)
sheet(knight, "黑曜騎士 技能 黑曜衝鋒（光點清除）", OUT / "lava-knight-charge-frames-v2.jpg")
mp = ROOT / "families/lava/lava-obsidian-knight/monster.json"
d = json.loads(mp.read_text())
d["notes"] += " 2026-12-19 黑曜衝鋒第5/7格右側不明光點清除。"
mp.write_text(json.dumps(d, ensure_ascii=False, indent=2))
print("removed spots:", removed)
print("archer order: [12,1,2,...,11] frames=12")
