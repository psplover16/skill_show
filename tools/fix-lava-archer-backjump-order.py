#!/usr/bin/env python3
"""重做射手後跳射擊格序（照順序操作）：
1. 全體格數向後移一格（1變2、2變3…11變12、12變13）
2. 第12格（原第11格）變成第1格
3. 取消第13格（原第12格）
結果：原[11,1,2,3,4,5,6,7,8,9,10]，共11格。
原圖集取自格序修正前 commit 3b8a2f7，避免在錯誤版本上疊加。"""
import base64, io, json, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = Path.home() / "workspace/your_files"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FW = 384

def frames(im):
    return [im.crop((i * FW, 0, (i + 1) * FW, FW)) for i in range(im.width // FW)]

def join(fs):
    im = Image.new("RGBA", (FW * len(fs), FW), (0, 0, 0, 0))
    for i, f in enumerate(fs): im.paste(f, (i * FW, 0))
    return im

# 原始12格（修正前版本）
rel = "families/lava/lava-archer/atlas-skill-backjump-4608x384.png.b64"
raw = subprocess.check_output(["git", "-C", str(ROOT), "show", f"3b8a2f7:{rel}"])
old = frames(Image.open(io.BytesIO(base64.b64decode(raw))).convert("RGBA"))
assert len(old) == 12, len(old)

# 照順序操作
shifted = [None] + old          # 1. 全體向後移：第1格變第2格…第12格變第13格
shifted[0] = shifted[11]        # 2. 第12格（原第11格）變成第1格
del shifted[11]                 #    原第12格位置移除（已移到第1格）
new_fs = shifted[:11]           # 3. 取消第13格（原第12格）
assert len(new_fs) == 11
# 驗證順序 = 原[11,1,2,...,10]
expect = [old[10]] + old[:10]
for a, b in zip(new_fs, expect):
    assert list(a.getdata()) == list(b.getdata())

archer = join(new_fs)
assert archer.size == (4224, 384)
new_rel = ROOT / "families/lava/lava-archer/atlas-skill-backjump-4224x384.png.b64"
q = archer.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
buf = io.BytesIO(); q.save(buf, "PNG", optimize=True)
new_rel.write_text(base64.b64encode(buf.getvalue()).decode())
(ROOT / rel).unlink()

# 半尺寸 webp uri
h = archer.resize((archer.width // 2, archer.height // 2), Image.LANCZOS)
buf = io.BytesIO(); h.save(buf, "WEBP", quality=80)
uri = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()

# assets 同步
p = ROOT / "assets/friend-lava-8.js"; s = p.read_text()
s2, n = re.subn(r'("lava-lava-archer-skill-backjump":\s*")[^"]+(")',
                lambda m: m.group(1) + uri + m.group(2), s, count=1)
assert n == 1; p.write_text(s2)

# 展示頁 v3 -> v4：換圖、格數12->11、秒數1.68->1.54
s = (OUT / "lava-check-07-v3.html").read_text()
s2, n = re.subn(r'("key":\s*"skill-backjump",\s*"label":\s*"[^"]+",\s*"frames":\s*)12(,\s*"fw":\s*192,\s*"dur":\s*)1\.68(,\s*"src":\s*")[^"]+(")',
                lambda m: m.group(1) + "11" + m.group(2) + "1.54" + m.group(3) + uri + m.group(4),
                s, count=1)
assert n == 1, "showcase backjump entry"
(OUT / "lava-check-07-v4.html").write_text(s2)

# monster.json
mp = ROOT / "families/lava/lava-archer/monster.json"
d = json.loads(mp.read_text()); a = d["actions"]["skill-backjump"]
a["atlas"] = "atlas-skill-backjump-4224x384.png"
a["frames"] = 11
a["durationSec"] = 1.54
a["phases"] = a["phases"][:11]
a["releaseFrame"] = 6        # 原第5格在新序第6格
a["releaseTimeSec"] = 0.7
d["notes"] += " 2026-12-19 後跳射擊格序重做(照順序:全體向後移,第12格即原11變第1格,取消第13格即原12),結果原[11,1,2,3,4,5,6,7,8,9,10]共11格,釋放格原5->新6。"
mp.write_text(json.dumps(d, ensure_ascii=False, indent=2))

# 逐格圖（全中文，新檔名）
fs = new_fs; cols = 4; rows = (len(fs) + cols - 1) // cols
c = Image.new("RGB", (cols * 384, 70 + rows * 440), (38, 42, 56))
dr = ImageDraw.Draw(c)
ft = ImageFont.truetype(FONT, 34); fl = ImageFont.truetype(FONT, 30)
dr.text((18, 14), "熔火射手 技能 後跳射擊（格序重做）", font=ft, fill=(255, 220, 60))
for i, f in enumerate(fs):
    x, y = (i % cols) * 384, 70 + (i // cols) * 440
    c.paste(f, (x, y), f)
    t = f"第{i+1}格"; tw = dr.textlength(t, font=fl)
    dr.text((x + (384 - tw) / 2, y + 392), t, font=fl, fill=(255, 220, 60))
c.save(OUT / "lava-archer-backjump-frames-v3.jpg", quality=88)
print("order: 原[11,1,2,3,4,5,6,7,8,9,10] frames=11 atlas=4224x384 release=6")
