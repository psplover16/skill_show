import base64, pathlib
home=pathlib.Path.home()
def b64(p): return base64.b64encode(pathlib.Path(p).read_bytes()).decode()
a=b64(home/"workspace/your_files/岩甲地龍-定妝圖-A.png")
b=b64(home/"workspace/your_files/岩甲地龍-定妝圖-B.png")
html=f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>岩甲地龍 定妝圖展示</title>
<style>body{{font-family:system-ui,'Noto Sans TC',sans-serif;background:#16181d;color:#eee;margin:0;padding:24px}}h1{{margin:0 0 6px}}.sub{{color:#aaa;margin-bottom:20px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:20px}}.card{{background:#22252d;border:1px solid #3a3f4b;border-radius:14px;padding:16px}}.card img{{width:100%;height:auto;border-radius:8px;display:block}}.tag{{display:inline-block;background:#b7791f;color:#fff;border-radius:999px;padding:2px 12px;font-weight:700}}table{{border-collapse:collapse;width:100%;margin-top:8px}}td,th{{border:1px solid #3a3f4b;padding:8px;text-align:left}}th{{background:#2b2f39}}.note{{color:#f0c674}}</style></head><body>
<h1>岩甲地龍 定妝概念圖</h1><div class="sub">龍族高等任務2 第一隻試做 · 土屬性 · 技能「地裂踐踏」· 四足地龍、岩石背甲、無翼、體型橫向 · 請九濤確認造型（A / B 擇一，或指出要改的地方）</div>
<div class="grid">
<section class="card"><span class="tag">A 版</span><h2>厚重岩甲＋尾錘</h2><img src="data:image/png;base64,{a}" alt="岩甲地龍定妝圖A">
<p>低伏衝撞姿態、層疊板岩背甲、岩縫透琥珀光、尾端岩石重錘。踐踏／衝撞的重量感最強，剪影穩定好認。</p>
<p class="note">注意：岩縫橘光略帶熔岩感，可能與火屬性混淆；選 A 可把光改弱或改土黃。</p>
<p>1024×1024 · 純洋紅底 #FF00FF · 邊距 L66/T268/R67/B269</p></section>
<section class="card"><span class="tag">B 版</span><h2>修長岩晶背棘＋龍族青金</h2><img src="data:image/png;base64,{b}" alt="岩甲地龍定妝圖B">
<p>長頸昂首、鋸齒岩晶背棘、苔綠石鱗，頸腿帶龍族既有的青綠＋金邊配色，與龍語法師同家族感最強，動作延展性好。</p>
<p class="note">注意：頸部較高，做 death 倒地與 skill 踐踏時上方裁切要多留意。</p>
<p>1024×1024 · 純洋紅底 #FF00FF · 邊距 L54/T198/R55/B197</p></section>
</div>
<h2>自檢</h2><p>兩版皆：四足、無翼、岩石背甲、側面朝右、全身完整入畫不碰邊、身上無洋紅／粉紅、無地面陰影文字、無第二角色。</p>
<h2>確認造型後的全套動作（建議格數）</h2>
<table><tr><th>動作</th><th>格數</th><th>節奏</th><th>內容</th></tr>
<tr><td>idle 靜態</td><td>8 格</td><td>循環</td><td>呼吸擺幅、四足不動、接回第一格</td></tr>
<tr><td>move-a 移動</td><td>8 格</td><td>循環</td><td>原地四足步態，位移由程式處理</td></tr>
<tr><td>attack 普攻</td><td>16 格</td><td>70ms/格 · 1.12 秒</td><td>近戰踐踏／衝撞，標接觸格</td></tr>
<tr><td>skill 地裂踐踏</td><td>16 格</td><td>105ms/格 · 1.68 秒</td><td>本體踐踏動作；地面震波特效分開交付＋合成預覽</td></tr>
<tr><td>種族施放（龍鱗＋龍嘯）</td><td>16 格</td><td>比照 skill</td><td>只做本體施放動作，沿用共用特效不重做</td></tr>
<tr><td>death 死亡</td><td>16 格</td><td>140ms/格 · 2.24 秒</td><td>踉蹌→倒地靜止，不消散、末格不全空</td></tr></table>
<p>每格 384×384，圖集寬＝格數×384（8格 3072、16格 6144）。造型確認前不開始動作生成。</p>
</body></html>"""
out=home/"workspace/your_files/岩甲地龍-定妝圖展示.html"
out.write_text(html)
print(out, len(html))
