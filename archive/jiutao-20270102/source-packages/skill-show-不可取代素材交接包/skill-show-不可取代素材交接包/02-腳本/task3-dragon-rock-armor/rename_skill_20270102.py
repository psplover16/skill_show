#!/usr/bin/env python3
import base64, mimetypes, os, re, shutil, zipfile
from pathlib import Path

YF = Path.home() / "workspace/your_files"
ACT = Path.home() / "workspace/skill-show-20270102/task3-dragon-rock-armor/actions"
REV = ACT / "skill-revised"   # (改) -> (選擇)
V3 = ACT / "skill"            # v3 -> (備案)

# ---- 1. your_files new names (copy), archive old names into work dirs ----
pairs = [
    ("岩甲地龍-skill地裂踐踏改-預覽.gif", "岩甲地龍-skill地裂踐踏選擇-預覽.gif", REV),
    ("岩甲地龍-skill地裂踐踏改-連續圖.jpg", "岩甲地龍-skill地裂踐踏選擇-連續圖.jpg", REV),
    ("岩甲地龍-skill地裂踐踏改-特效連續圖.jpg", "岩甲地龍-skill地裂踐踏選擇-特效連續圖.jpg", REV),
    ("岩甲地龍-skill-預覽.gif", "岩甲地龍-skill地裂踐踏備案-預覽.gif", V3),
    ("岩甲地龍-skill-連續圖.jpg", "岩甲地龍-skill地裂踐踏備案-連續圖.jpg", V3),
    ("岩甲地龍-skill-震波特效連續圖.jpg", "岩甲地龍-skill地裂踐踏備案-特效連續圖.jpg", V3),
]
for old, new, work in pairs:
    shutil.copy2(YF / old, YF / new)
    arch = work / "intermediate" / "old-names-20270102"
    arch.mkdir(parents=True, exist_ok=True)
    shutil.move(str(YF / old), str(arch / old))
    print("renamed", old, "->", new, "| archived old name")

# ---- 2. 選擇版展示 HTML (from 改版展示, labels updated) ----
old_html = YF / "岩甲地龍-skill地裂踐踏改-展示.html"
s = old_html.read_text(encoding="utf-8")
repl = [
    ("skill 地裂踐踏(改) 展示", "skill 地裂踐踏(選擇) 展示"),
    ("岩甲地龍 — skill 地裂踐踏(改)", "岩甲地龍 — skill 地裂踐踏(選擇)"),
    ('<span class="badge wait">改版待驗收</span>', '<span class="badge keep">選擇版・已收錄（九濤判定更好）</span>'),
    ('<span class="badge keep">skill v3 定版保留</span>', '<span class="badge wait">skill 地裂踐踏(備案) 保留</span>'),
    ("底下添加 skill v3 震波特效", "底下添加震波特效（原 v3 特效）"),
    ("原 skill 地裂踐踏 v3 定版完整保留，未覆蓋。",
     "原 skill 地裂踐踏 v3 改名為「skill 地裂踐踏(備案)」完整保留；本版改名為「skill 地裂踐踏(選擇)」收錄。兩版都保留。"),
    ("skill 地裂踐踏(改) — 待驗收", "skill 地裂踐踏(選擇) — 已收錄"),
    ("skill 地裂踐踏 v3 — 定版保留", "skill 地裂踐踏(備案) — 保留（原 v3）"),
    ("<th>skill 地裂踐踏(改)</th><th>skill v3 定版</th>", "<th>skill 地裂踐踏(選擇)</th><th>skill 地裂踐踏(備案)</th>"),
    ("<td>v3 震波提前 1 格＋末格衰減尾", "<td>震波提前 1 格＋末格衰減尾"),
    ("<td>v3 震波原版</td>", "<td>震波原版</td>"),
    ("<td>待九濤驗收</td><td>定版保留</td>", "<td>已收錄（選擇）</td><td>備案保留</td>"),
    ("<h2>改版連續圖（合成）</h2>", "<h2>選擇版連續圖（合成）</h2>"),
    ("<h2>改版特效連續圖</h2>", "<h2>選擇版特效連續圖</h2>"),
    ("<h2>v3 定版連續圖（對照）</h2>", "<h2>備案版連續圖（對照，原 v3）</h2>"),
]
for a, b in repl:
    assert a in s, a
    s = s.replace(a, b)
new_html = YF / "岩甲地龍-skill地裂踐踏選擇-展示.html"
new_html.write_text(s, encoding="utf-8")
arch = REV / "intermediate" / "old-names-20270102"; arch.mkdir(parents=True, exist_ok=True)
shutil.move(str(old_html), str(arch / old_html.name))
print("showcase ->", new_html.name)

# ---- 3. README in work dirs ----
(REV / "README-收錄狀態.md").write_text(
    "# skill 地裂踐踏(選擇)\n\n"
    "- 原名「skill 地裂踐踏(改)」：attack 影片 take2 本體 + 震波特效（提前1格對齊第9格下踏）。\n"
    "- 2027-01-02 九濤判定：這版更好，收錄，改名為「skill 地裂踐踏(選擇)」為主版。\n"
    "- 16格 6144×384（本體/特效/合成+quantized）、105ms/格、接觸格第9格。\n"
    "- 舊檔名呈現檔存檔於 intermediate/old-names-20270102/，未刪除。\n", encoding="utf-8")
(V3 / "README-收錄狀態.md").write_text(
    "# skill 地裂踐踏(備案)\n\n"
    "- 原名「skill 地裂踐踏 v3」：姿勢表組裝本體 + 震波特效（煙塵石子、無黃色地面）。\n"
    "- 2027-01-02 九濤判定：也還行，改名為「skill 地裂踐踏(備案)」保留；主版為「skill 地裂踐踏(選擇)」。\n"
    "- 16格 6144×384（本體/特效+quantized）、105ms/格、接觸格第10格。\n"
    "- 舊檔名呈現檔存檔於 intermediate/old-names-20270102/，未刪除。\n", encoding="utf-8")
print("READMEs written")

# ---- 4. 全套展示 HTML rebuild (reuse embedded images) ----
full = YF / "岩甲地龍-全套動作展示.html"
fs = full.read_text(encoding="utf-8")
imgs = re.findall(r'src="(data:[^"]+)"', fs)
assert len(imgs) == 13, len(imgs)
# order: idle gif/sheet, move gif/sheet, attack gif/sheet, skill-v3 gif/sheet,
#        racial gif/sheet, death gif/sheet, v3 effect sheet
def datauri(p):
    mime = mimetypes.guess_type(p.name)[0]
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()
choice_gif = datauri(YF / "岩甲地龍-skill地裂踐踏選擇-預覽.gif")
choice_sheet = datauri(YF / "岩甲地龍-skill地裂踐踏選擇-連續圖.jpg")
choice_fx = datauri(YF / "岩甲地龍-skill地裂踐踏選擇-特效連續圖.jpg")

def sec(title, status, desc, *srcs):
    body = "".join(
        f'<img class="{"gif" if i == 0 else "sheet"}" src="{u}">' for i, u in enumerate(srcs))
    return (f'<section><h2>{title} <span class="st">{status}</span></h2>'
            f'<p>{desc}</p>{body}</section>')

html = f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<title>岩甲地龍 全套動作展示</title>
<style>body{{background:#17151a;color:#eee;font-family:sans-serif;margin:24px}}
section{{margin:0 0 40px}} .st{{color:#9fd69f;font-size:15px}} img{{display:block;margin:10px 0;max-width:100%}}
.gif{{width:384px;background:#f0f}} .sheet{{width:1100px}}</style></head><body>
<h1>岩甲地龍 全套動作展示</h1>
<p>A版定妝（厚重岩甲+尾錘），B版靜態保留。idle/move-a/death/racial 已通過；
skill 地裂踐踏(選擇) 已收錄為主版、skill 地裂踐踏(備案) 並列保留（v4 未採納）；
attack 普攻動作待討論、未定版（take2 本體已改作 skill 選擇版）。</p>
{sec("idle 靜態", "已通過", "8格 3072×384 175ms/格 循環", imgs[0], imgs[1])}
{sec("move-a 移動", "已通過", "8格 3072×384 140ms/格 循環", imgs[2], imgs[3])}
{sec("attack 普攻（影片生成 take2）", "待討論未定版（九濤判定不適合當普攻，動作之後再討論；本體已改作 skill 地裂踐踏(選擇)）",
     "16格 6144×384 70ms/格 · 來源720×720 24fps 96格無碰邊 · 圖集邊距 L28/T201/R28/B9", imgs[4], imgs[5])}
{sec("skill 地裂踐踏(選擇)", "已收錄・主版（九濤判定更好；attack take2 本體+震波特效，接觸格9）",
     "16格 6144×384 105ms/格 本體+特效+合成三版", choice_gif, choice_sheet, choice_fx)}
{sec("skill 地裂踐踏(備案)", "備案保留（原 v3，特效去黃色地面留煙塵石子，接觸格10）",
     "16格 6144×384 105ms/格 本體+特效分開", imgs[6], imgs[7], imgs[12])}
{sec("racial 種族施放（影片生成）", "已通過・可以接受（挺胸抬頭→仰頭張口龍吼→收招；本體無特效，沿用 families/dragon/dragon-effects/ 共用特效）",
     "16格 6144×384 105ms/格 · 來源720×720 24fps 96格無碰邊 · 圖集邊距 L25/T168/R25/B9", imgs[8], imgs[9])}
{sec("death 死亡", "已通過", "16格 6144×384 140ms/格 不循環", imgs[10], imgs[11])}
</body></html>"""
full.write_text(html, encoding="utf-8")
print("full showcase updated", len(html))

# ---- 5. 交付包 zip rebuild ----
zip_path = YF / "岩甲地龍-全套交付包.zip"
old = zipfile.ZipFile(zip_path)
keep = [(n, old.read(n)) for n in old.namelist()
        if not n.startswith("actions/skill/") and n != "showcase-岩甲地龍-全套動作.html"]
old.close()
tmp = YF / "岩甲地龍-全套交付包.tmp.zip"
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
    for n, data in keep:
        z.writestr(n, data)
    # 選擇版
    for sub in ["atlas", "frames", "qc", "prompt"]:
        for p in sorted((REV / sub).rglob("*")):
            if p.is_file():
                z.write(p, f"actions/skill地裂踐踏選擇/{sub}/{p.relative_to(REV/sub)}")
    z.write(REV / "build_skill_revised.py", "actions/skill地裂踐踏選擇/build_skill_revised.py")
    z.write(REV / "README-收錄狀態.md", "actions/skill地裂踐踏選擇/README-收錄狀態.md")
    # 備案版
    for sub in ["atlas", "frames", "qc", "prompt"]:
        for p in sorted((V3 / sub).rglob("*")):
            if p.is_file():
                z.write(p, f"actions/skill地裂踐踏備案/{sub}/{p.relative_to(V3/sub)}")
    z.write(V3 / "source/skill-720x720-24fps-96f.mp4",
            "actions/skill地裂踐踏備案/source/skill-720x720-24fps-96f.mp4")
    z.write(V3 / "README-收錄狀態.md", "actions/skill地裂踐踏備案/README-收錄狀態.md")
    z.write(full, "showcase-岩甲地龍-全套動作.html")
    z.writestr("README-命名說明.md",
               "# 岩甲地龍交付包命名說明（2027-01-02 九濤決定）\n\n"
               "- skill 地裂踐踏(選擇)：主版收錄，原「skill 地裂踐踏(改)」，見 actions/skill地裂踐踏選擇/\n"
               "- skill 地裂踐踏(備案)：備案保留，原「skill 地裂踐踏 v3」，見 actions/skill地裂踐踏備案/\n"
               "- attack 普攻待討論未定版；idle/move-a/death/racial 已通過。\n")
os.replace(tmp, zip_path)
z = zipfile.ZipFile(zip_path)
names = z.namelist()
print("zip entries", len(names))
print("選擇 entries", sum(n.startswith("actions/skill地裂踐踏選擇/") for n in names))
print("備案 entries", sum(n.startswith("actions/skill地裂踐踏備案/") for n in names))
print("old actions/skill entries", sum(n.startswith("actions/skill/") for n in names))
bad = z.testzip(); print("testzip", bad)
