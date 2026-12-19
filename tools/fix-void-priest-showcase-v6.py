#!/usr/bin/env python3
"""星界祭司展示 v6：修 v5 三頁顯示問題。

根源（已實測證明）：v5 由 v4 全檔文字替換 "v4"->"v5" 產生，
連內嵌 WebP base64 裡偶然出現的 "v4" 字串一起改成 "v5"，
19 張圖全部損壞（PIL 解碼全失敗），所以三頁都顯示不出來。

修法：以完好的 v4 三頁為底，圖片資料原封不動（逐字元相同），
只改 <script> 之前的標題/頁首說明（共19招分3頁），
並修 canvas CSS 長寬比（窄螢幕不再橫向壓扁）。
絕對不可對整檔做文字替換。
"""
import re
from pathlib import Path

OUT = Path.home() / "workspace/your_files"
NOTE = ('<div style="border:1px solid #666;border-radius:10px;padding:12px;margin:12px 0">'
        '<b>星界祭司共19招，分3頁（高清384）</b><br>'
        '第1頁：靜態、移動A（定版）、移動B（未選）、移動C（未選）、普通攻擊 星光彈（動作版）、'
        '普通攻擊 星光彈（投射物版）、種族例外技能 星光回響（施法動作）、'
        '種族例外技能 星光回響（特效）、技能 群星治癒（施法動作）<br>'
        '第2頁：技能 群星治癒（特效）、技能 星界護盾（施法動作）、技能 星界護盾（特效）、'
        '技能 隕星審判（動作版）、技能 隕星審判（投射物版）、技能 隕星審判（預警框）、死亡 消散<br>'
        '第3頁：普通攻擊 星光彈（組合預覽）、技能 隕星審判（組合預覽）、移動（暫定A）</div>')
COUNTS = {1: 9, 2: 7, 3: 3}

for p in (1, 2, 3):
    src = OUT / f"void-check-06-v4-hd-p{p}.html"
    html = src.read_text(encoding="utf-8")
    head, sep, rest = html.partition("<script>")
    assert sep
    # 只動 script 之前的部分
    head = head.replace(f"（第{p}/3頁）", f"（第{p}/3頁・本頁{COUNTS[p]}招／共19招）")
    head = head.replace(
        "canvas{background:#2c2f38;border-radius:8px;height:384px;width:auto;max-width:100%;image-rendering:auto}",
        "canvas{background:#2c2f38;border-radius:8px;height:auto;width:auto;max-width:100%;image-rendering:auto}")
    head = head.replace('<div id="app"></div>', NOTE + '<div id="app"></div>')
    out = OUT / f"void-check-06-v6-hd-p{p}.html"
    out.write_text(head + sep + rest, encoding="utf-8")
    print(out.name, out.stat().st_size, "bytes")
