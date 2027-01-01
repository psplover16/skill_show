#!/usr/bin/env python3
import base64, pathlib
home = pathlib.Path.home(); Y = home/"workspace/your_files"
def b64(name, mime):
    return f"data:{mime};base64," + base64.b64encode((Y/name).read_bytes()).decode()
secs = [
 ("idle 靜態", "已通過", "8格 3072×384 175ms/格 循環", "岩甲地龍-idle-預覽.gif", "岩甲地龍-idle-連續圖.jpg"),
 ("move-a 移動", "已通過", "8格 3072×384 140ms/格 循環", "岩甲地龍-move-a-預覽.gif", "岩甲地龍-move-a-連續圖.jpg"),
 ("attack 普攻（影片生成 take2）", "待九濤驗收（前足踐踏，接觸格9）", "16格 6144×384 70ms/格 · 來源720×720 24fps 96格無碰邊 · 圖集邊距 L28/T201/R28/B9", "岩甲地龍-attack-預覽.gif", "岩甲地龍-attack-連續圖.jpg"),
 ("skill 地裂踐踏 v3", "已定版（特效去黃色地面，留煙塵石子，接觸格10）", "16格 6144×384 105ms/格 本體+特效分開", "岩甲地龍-skill-預覽.gif", "岩甲地龍-skill-連續圖.jpg"),
 ("racial 種族施放（影片生成）", "待九濤驗收（挺胸抬頭→仰頭張口龍吼→收招；本體無特效，沿用 families/dragon/dragon-effects/ 共用特效）", "16格 6144×384 105ms/格 · 來源720×720 24fps 96格無碰邊 · 圖集邊距 L25/T168/R25/B9", "岩甲地龍-racial-預覽.gif", "岩甲地龍-racial-連續圖.jpg"),
 ("death 死亡", "已通過", "16格 6144×384 140ms/格 不循環", "岩甲地龍-death-預覽.gif", "岩甲地龍-death-連續圖.jpg"),
]
body = ""
for title, st, spec, gif, jpg in secs:
    body += f'<section><h2>{title} <span class="st">{st}</span></h2><p>{spec}</p>\n<img class="gif" src="{b64(gif,"image/gif")}">\n<img class="sheet" src="{b64(jpg,"image/jpeg")}"></section>\n'
html = f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<title>岩甲地龍 全套動作展示</title>
<style>body{{background:#17151a;color:#eee;font-family:sans-serif;margin:24px}}
section{{margin:0 0 40px}} .st{{color:#9fd69f;font-size:15px}} img{{display:block;margin:10px 0;max-width:100%}}
.gif{{width:384px;background:#f0f}} .sheet{{width:1100px}}</style></head><body>
<h1>岩甲地龍 全套動作展示</h1>
<p>A版定妝（厚重岩甲+尾錘），B版靜態保留。idle/move-a/death 已通過；skill v3 已定版（v4 未採納）；attack 與 racial 已用影片生成補做，待九濤驗收。</p>
{body}<section><h2>skill 震波特效單獨（v3，無黃色地面）</h2>
<img class="sheet" src="{b64("岩甲地龍-skill-震波特效連續圖.jpg","image/jpeg")}"></section>
</body></html>"""
for out in [Y/"岩甲地龍-全套動作展示.html", home/"workspace/skill-show-20270102/task3-dragon-rock-armor/showcase-岩甲地龍-全套動作.html"]:
    out.write_text(html); print(out, len(html))
