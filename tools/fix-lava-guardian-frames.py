#!/usr/bin/env python3
"""熔岩衛士逐格修正 (2026-12-19 Lin):
1. 投擲第4格整條手臂+錘繞肩旋轉抬高30度,手高介於第3(最高)/5(最低)之間。
2. 連擲刪第12格->11格 (組合預覽同步)。
3. 熔岩牆刪第9/10格->10格 (特效同步)。
4. 格擋第12格移第1格、刪原9/10格->10格。
更新 monster.json/GIF/assets/逐格圖/單頁展示 v4。"""
import base64, glob, io, json, os, re
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), '..')
BASE = os.path.join(ROOT, 'families/lava/lava-guardian')
mon = json.load(open(os.path.join(BASE, 'monster.json')))

def load(key):
    a = mon['actions'][key]
    return Image.open(io.BytesIO(base64.b64decode(
        open(os.path.join(BASE, a['atlas'] + '.b64')).read()))).convert('RGBA')

def save_atlas(name, im):
    q = im.quantize(colors=256, method=Image.FASTOCTREE)
    buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
    open(os.path.join(BASE, name + '.b64'), 'w').write(
        base64.b64encode(buf.getvalue()).decode())

def frames_of(im, n):
    fw = im.width // n
    return [im.crop((i * fw, 0, (i + 1) * fw, 384)) for i in range(n)], fw

def join(fs):
    out = Image.new('RGBA', (fs[0].width * len(fs), 384), (0, 0, 0, 0))
    for i, f in enumerate(fs):
        out.alpha_composite(f, (i * f.width, 0))
    return out

def reorder(key, order, new_name=None):
    """order: 0-based 原格序; 回傳新圖集並更新 monster.json"""
    a = mon['actions'][key]; old_n = a['frames']
    fs, fw = frames_of(load(key), old_n)
    out = join([fs[i] for i in order])
    if new_name and new_name != a['atlas']:
        os.remove(os.path.join(BASE, a['atlas'] + '.b64'))
        a['atlas'] = new_name
    save_atlas(a['atlas'], out)
    a['frames'] = len(order)
    a['phases'] = [a['phases'][i] for i in order]
    a['durationSec'] = round(a['durationSec'] * len(order) / old_n, 3)
    print(key, old_n, '->', len(order), a['atlas'], a['durationSec'])
    return out

# 1. 投擲第4格手臂抬高 (動作版+組合版左半同法)
def raise_arm(fr):
    mask = Image.new('L', (384, 384), 0); d = ImageDraw.Draw(mask)
    d.polygon([(200, 250), (384, 180), (384, 330), (240, 330), (215, 300)], fill=255)
    arm = Image.new('RGBA', (384, 384), (0, 0, 0, 0)); arm.paste(fr, (0, 0), mask)
    base = fr.copy(); base.paste(Image.new('RGBA', (384, 384), (0, 0, 0, 0)), (0, 0), mask)
    base.alpha_composite(arm.rotate(30, center=(208, 268), resample=Image.BICUBIC))
    return base

for key in ['attack', 'attack-combined']:
    a = mon['actions'][key]; fs, fw = frames_of(load(key), a['frames'])
    if fw == 384:
        fs[3] = raise_arm(fs[3])
    else:  # 組合版 768 寬, 角色在左半
        left = raise_arm(fs[3].crop((0, 0, 384, 384)))
        fs[3].paste(Image.new('RGBA', (384, 384), (0, 0, 0, 0)), (0, 0))
        fs[3].alpha_composite(left, (0, 0))
    save_atlas(a['atlas'], join(fs)); print(key, '第4格手臂抬高30度')

# 2-4. 刪格/移格
reorder('skill-barrage', list(range(11)), 'atlas-skill-barrage-4224x384.png')
reorder('skill-barrage-combined', list(range(11)), 'atlas-skill-barrage-combined-8448x384.png')
reorder('skill-wall', [0, 1, 2, 3, 4, 5, 6, 7, 10, 11], 'atlas-skill-wall-3840x384.png')
reorder('skill-wall-effect', [0, 1, 2, 3, 4, 5, 6, 7, 10, 11], 'atlas-skill-wall-effect-3840x384.png')
reorder('skill-block', [11, 0, 1, 2, 3, 4, 5, 6, 7, 10], 'atlas-skill-block-3840x384.png')

mon['notes'] = mon.get('notes', '') + (
    ' 2026-12-19 Lin逐格修正:投擲第4格手臂抬高介於第3/5格之間;'
    '連擲刪第12格改11格;熔岩牆刪第9/10格改10格(特效同步);'
    '格擋第12格移第1格刪原9/10格改10格。')
json.dump(mon, open(os.path.join(BASE, 'monster.json'), 'w'),
          ensure_ascii=False, indent=2)

# GIF (preview/ 不進版控, 本機同步)
prev = os.path.join(BASE, 'preview'); os.makedirs(prev, exist_ok=True)
for k, act in mon['actions'].items():
    fs, fw = frames_of(load(k), act['frames'])
    dur = int(act['durationSec'] * 1000 / act['frames'])
    fs[0].save(os.path.join(prev, k + '.gif'), save_all=True,
               append_images=fs[1:], duration=dur, loop=0, disposal=2)
print('GIF 同步', len(mon['actions']), '支')

# assets 同步 (改動的 7 支)
for key in ['attack', 'attack-combined', 'skill-barrage', 'skill-barrage-combined',
            'skill-wall', 'skill-wall-effect', 'skill-block']:
    im = load(key); half = im.resize((im.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
    uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
    pat = re.compile(r'("lava-lava-guardian-' + key + r'": ")[^"]+(")')
    for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
        s = open(path).read(); s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), s)
        if s2 != s:
            open(path, 'w').write(s2); print('assets', key, os.path.basename(path))

# 逐格圖 (新檔名)
try:
    font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 22)
    font_t = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 26)
except Exception:
    font = font_t = ImageFont.load_default()
for idx, key in enumerate(['attack', 'skill-barrage', 'skill-wall', 'skill-block'], 1):
    act = mon['actions'][key]; fs, fw = frames_of(load(key), act['frames'])
    cols = 4; rows = (len(fs) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 384, 50 + rows * 424), (35, 38, 48))
    d = ImageDraw.Draw(sheet); d.text((16, 10), act['name'], font=font_t, fill=(255, 220, 0))
    for i, f in enumerate(fs):
        x, y = (i % cols) * 384, 50 + (i // cols) * 424
        sheet.paste(f, (x, y), f)
        d.text((x + 160, y + 392), f'第{i+1}格', font=font, fill=(255, 220, 0))
    out = os.path.expanduser(f'~/workspace/your_files/lava-guardian-frames-v2-{idx}.jpg')
    sheet.save(out, quality=90); print(out)

# 單頁展示 v4
actions = []
for k, act in mon['actions'].items():
    atlas = load(k); img = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, 'WEBP', quality=85)
    actions.append(dict(key=k, label=act['name'], frames=act['frames'],
                        fw=img.width // act['frames'], dur=act['durationSec'],
                        src='data:image/webp;base64,' +
                            base64.b64encode(buf.getvalue()).decode()))
for act in actions:
    im = Image.open(io.BytesIO(base64.b64decode(act['src'].split(',', 1)[1]))); im.load()
    assert im.width == act['fw'] * act['frames'] and im.height == 192, act['key']
print(f"展示驗證: {len(actions)} 招全部可解碼切格正確")
tmpl = open(os.path.expanduser('~/workspace/your_files/lava-check-05-v3.html')).read()
data_js = [dict(name=mon['name'], tier='中等', points=mon['points'], actions=actions)]
html = re.sub(r'const DATA=.*?;const app',
              'const DATA=' + json.dumps(data_js, ensure_ascii=False) + ';const app',
              tmpl, flags=re.S)
out_html = os.path.expanduser('~/workspace/your_files/lava-check-05-v4.html')
open(out_html, 'w').write(html)
print(out_html, os.path.getsize(out_html) // 1024, 'KB')
