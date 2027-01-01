#!/usr/bin/env python3
import base64, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
YF = Path('/home/hatch/workspace/your_files')
html_in = YF/'岩甲地龍-全套動作展示.html'
gif = YF/'岩甲地龍-attack-預覽.gif'; jpg = YF/'岩甲地龍-attack-連續圖.jpg'
html_out = ROOT/'qc'/'showcase-updated.html'
zip_in = YF/'岩甲地龍-全套交付包.zip'; zip_out = ROOT/'qc'/'delivery-updated.zip'

h = html_in.read_text(encoding='utf-8')
h = h.replace('attack 普攻已改前爪拍擊（take3 影片生成）待驗收；take2 本體已改作 skill 選擇版。',
              'attack 普攻前爪拍擊 take4（舉爪至胸口/下巴高度後垂直拍落，取代 take3 斜揮）待驗收；take2 本體已改作 skill 選擇版。')
assert 'take4（舉爪' in h
# replace attack section (heading..</section>)
pat = re.compile(r'<section><h2>attack.*?</section>', re.S)
assert pat.search(h)
def b64(p, mime): return f'data:{mime};base64,' + base64.b64encode(p.read_bytes()).decode()
section = ('<section><h2>attack 普攻・前爪拍擊（影片生成 take4） '
  '<span class="st">待九濤驗收（前爪舉至胸口/下巴高度後垂直向下拍落，接觸格8，無特效）</span></h2>'
  '<p>16格 6144×384 70ms/格 · 接觸格第8格 · 來源720×720 24fps 96格無碰邊 · 圖集邊距 L26/T198/R26/B6</p>'
  f'<img class="gif" src="{b64(gif,"image/gif")}"><img class="sheet" src="{b64(jpg,"image/jpeg")}"></section>')
h = pat.sub(lambda m: section, h, count=1)
html_out.write_text(h, encoding='utf-8')
print('html', len(h))

# zip rebuild
add = []  # (arcname, path)
for sub in ['atlas','frames','qc','prompt','source']:
    for p in sorted((ROOT/sub).rglob('*')):
        if p.is_file() and p.name not in ('showcase-updated.html','delivery-updated.zip',
                                          'candidate-crop-frontleg.jpg','candidate-keyframes.jpg'):
            add.append((f'actions/attack/{sub}/{p.relative_to(ROOT/sub)}', p))
add.append(('actions/attack/process_paw_slam.py', ROOT/'process_paw_slam.py'))
print('attack entries', len(add))

zin = zipfile.ZipFile(zip_in)
with zipfile.ZipFile(zip_out, 'w', zipfile.ZIP_DEFLATED) as zout:
    kept = 0
    for item in zin.infolist():
        n = item.filename
        if n.startswith('actions/attack/') or n == 'showcase-岩甲地龍-全套動作.html':
            continue
        data = zin.read(n)
        if n == 'README-命名說明.md':
            t = data.decode('utf-8')
            t = t.replace('attack 普攻：前爪拍擊 take3 影片生成，待九濤驗收，見 actions/attack/（接觸格8，16格70ms/格）',
                          'attack 普攻：前爪拍擊 take4 影片生成（舉爪至胸口/下巴高度後垂直拍落，取代 take3 斜揮），待九濤驗收，見 actions/attack/（接觸格8，16格70ms/格）')
            assert 'take4' in t; data = t.encode('utf-8')
        zout.writestr(item, data); kept += 1
    for arc, p in add: zout.write(p, arc)
    zout.write(html_out, 'showcase-岩甲地龍-全套動作.html')
print('kept', kept)
z = zipfile.ZipFile(zip_out)
bad = z.testzip(); print('testzip bad=', bad, 'entries', len(z.namelist()))
for n in z.namelist():
    if 'attack' in n: print(n)
