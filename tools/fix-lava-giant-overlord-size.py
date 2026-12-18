#!/usr/bin/env python3
"""SDD+TDD 2026-12-19:
1) 巨人擲岩第5格怪物右手(畫面左側垂臂)消失:以第9格垂臂+肩(x<175,
   右緣羽化)合成補回,組合預覽同步同格。
2) 魔神領域/召喚/脫殼後普攻/熔核炮圖案大小一致消除抖動:
   上一版只縮偏大格造成大小階梯;本版逐格以裙襬底寬(底帶x<270寬,
   脫殼形態以底帶第一簇裙襬寬)歸一到idle/form-idle中位,放大縮小
   都校正,再以指定錨點對齊(領域右側槌子右緣278/召喚左下裙襬104/
   脫殼普攻右手球體144.4/熔核炮左手鎚頭中心250.25),底374。
   領域特效只同步位移,組合預覽同倍率同位移。一次性變換。"""
import base64, glob, io, json, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(__file__), '..')
FONT = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 26)
FONT_S = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 22)

class Mon:
    def __init__(self, name):
        self.base = os.path.join(ROOT, 'families/lava', name)
        self.name = name
        self.mon = json.load(open(os.path.join(self.base, 'monster.json')))
    def load(self, k):
        a = self.mon['actions'][k]
        return Image.open(io.BytesIO(base64.b64decode(
            open(os.path.join(self.base, a['atlas'] + '.b64')).read()))).convert('RGBA')
    def frames(self, k):
        im = self.load(k); n = self.mon['actions'][k]['frames']; fw = im.width // n
        return [im.crop((i * fw, 0, (i + 1) * fw, 384)) for i in range(n)]
    def save(self, k, fs):
        fw = fs[0].width
        atlas = Image.new('RGBA', (fw * len(fs), 384), (0, 0, 0, 0))
        for i, f in enumerate(fs): atlas.alpha_composite(f, (i * fw, 0))
        q = atlas.quantize(colors=256, method=Image.FASTOCTREE)
        buf = io.BytesIO(); q.save(buf, 'PNG', optimize=True)
        open(os.path.join(self.base, self.mon['actions'][k]['atlas'] + '.b64'), 'w').write(
            base64.b64encode(buf.getvalue()).decode())
        return atlas
    def finish(self, note, results, html_in, html_out):
        if note.split(':')[0] not in self.mon.get('notes', ''):
            self.mon['notes'] += note
        json.dump(self.mon, open(os.path.join(self.base, 'monster.json'), 'w'),
                  ensure_ascii=False, indent=2)
        prev = os.path.join(self.base, 'preview'); os.makedirs(prev, exist_ok=True)
        for k, act in self.mon['actions'].items():
            fs = self.frames(k)
            dur = int(act['durationSec'] * 1000 / act['frames'])
            fs[0].save(os.path.join(prev, k + '.gif'), save_all=True,
                       append_images=fs[1:], duration=dur, loop=0, disposal=2)
        html = open(os.path.expanduser(html_in)).read()
        for key, atlas in results.items():
            half = atlas.resize((atlas.width // 2, 192), Image.LANCZOS)
            buf = io.BytesIO(); half.save(buf, 'WEBP', quality=90)
            uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
            pat = re.compile(r'("lava-' + self.name + '-' + key + r'": ")[^"]+(")')
            for path in sorted(glob.glob(os.path.join(ROOT, 'assets/friend-lava-*.js'))):
                s = open(path).read(); s2 = pat.sub(lambda m: m.group(1) + uri + m.group(2), s)
                if s2 != s: open(path, 'w').write(s2); print('assets', os.path.basename(path), key)
            act = self.mon['actions'][key]
            entry = json.dumps({"key": key, "label": act['name'], "frames": act['frames'],
                                "fw": atlas.width // act['frames'] // 2,
                                "dur": act['durationSec'], "src": uri}, ensure_ascii=False)
            html, n = re.subn(r'\{"key": "' + key + r'",.*?\}(?=, \{|\])', entry, html, flags=re.S)
            assert n == 1, (key, n)
        outp = os.path.expanduser(html_out); open(outp, 'w').write(html)
        print(outp, os.path.getsize(outp) // 1024, 'KB')
        entries = re.findall(r'\{"key": "([^"]+)".*?"frames": (\d+), "fw": (\d+).*?"src": "data:image/[^;]+;base64,([^"]+)"', html)
        for key, n, fw, b64 in entries:
            im = Image.open(io.BytesIO(base64.b64decode(b64))); im.load()
            assert im.width == int(n) * int(fw) and im.height == 192, (key, im.size)
        print('展示', len(entries), '招逐支解碼切格驗證通過')

def alpha(f): return np.asarray(f)[:, :, 3] > 16
def bbox(f): return f.getchannel('A').point(lambda v: 255 if v > 16 else 0).getbbox()
def botw(f):  # 裙襬底寬:底帶 x<270 內容寬
    cols = np.where(alpha(f)[340:375, :270].sum(0) > 2)[0]
    return cols.max() - cols.min() + 1
def robe_w(f):  # 脫殼形態裙襬寬:底帶第一簇
    cols = np.where(alpha(f)[335:375].sum(0) > 2)[0]; cl = []
    for c in cols:
        if cl and c - cl[-1][-1] <= 3: cl[-1].append(c)
        else: cl.append([c])
    cl = [x for x in cl if len(x) > 4]
    return cl[0][-1] - cl[0][0] + 1
def hammer_right(f):
    return np.where(alpha(f)[335:375].sum(0) > 2)[0].max()
def skirt_left(f):
    return np.where(alpha(f)[320:375].sum(0) > 2)[0].min()
def hammer_center(f):
    cols = np.where(alpha(f)[335:375].sum(0) > 2)[0]; cl = []
    for c in cols:
        if cl and c - cl[-1][-1] <= 3: cl[-1].append(c)
        else: cl.append([c])
    last = [x for x in cl if len(x) > 4][-1]
    return (last[0] + last[-1]) / 2
def ball_x(f):
    a = np.asarray(f); al = a[:, :, 3] > 16
    bright = (a[:, :, 0].astype(int) > 200) & (a[:, :, 1].astype(int) > 120) & al
    bright[210:, :] = False; bright[:, 175:] = False
    seen = np.zeros_like(bright); best = None
    for y0, x0 in zip(*np.where(bright)):
        if seen[y0, x0]: continue
        stack = [(y0, x0)]; seen[y0, x0] = True; pts = []
        while stack:
            y, x = stack.pop(); pts.append((y, x))
            for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                ny, nx = y+dy, x+dx
                if 0 <= ny < 384 and 0 <= nx < 384 and bright[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True; stack.append((ny, nx))
        if len(pts) < 15: continue
        cy = np.mean([p[0] for p in pts]); cx = np.mean([p[1] for p in pts])
        d = (cx-140)**2 + (cy-182)**2
        if best is None or d < best[0]: best = (d, cx)
    return best[1]

def sheet(title, fs, path, cols=4):
    rows = (len(fs) + cols - 1) // cols
    W, H = cols * 384, 56 + rows * 430
    im = Image.new('RGB', (W, H), (20, 24, 40)); d = ImageDraw.Draw(im)
    d.text((16, 12), title, font=FONT, fill=(255, 220, 0))
    for i, f in enumerate(fs):
        x, y = (i % cols) * 384, 56 + (i // cols) * 430
        im.paste(f, (x, y), f)
        t = f'第{i+1}格'; tw = d.textlength(t, font=FONT_S)
        d.text((x + (384 - tw) / 2, y + 392), t, font=FONT_S, fill=(255, 220, 0))
    im.save(os.path.expanduser(path), quality=92)
    print(path)

# ---------- 巨人擲岩第5格補右手 ----------
g = Mon('lava-giant')
fs = g.frames('skill-throw')
print('巨人擲岩紅燈 第5格bbox', bbox(fs[4]), '其餘格左緣', [bbox(f)[0] for f in fs])
arm = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
arm.alpha_composite(fs[8].crop((0, 165, 175, 365)), (0, 165))
arr = np.array(arm).astype(float)
for x in range(150, 175): arr[:, x, 3] *= (175 - x) / 25
arm = Image.fromarray(arr.astype('uint8'))
fixed = fs[4].copy(); fixed.alpha_composite(arm)
print('巨人擲岩綠燈 第5格bbox', bbox(fixed))
assert bbox(fixed)[0] <= 95  # 右手垂臂補回,左緣與其他格一致
fs[4] = fixed
gres = {'skill-throw': g.save('skill-throw', fs)}
cfs = g.frames('skill-throw-combined')
cfixed = cfs[4].copy(); cfixed.alpha_composite(arm)
cfs[4] = cfixed
gres['skill-throw-combined'] = g.save('skill-throw-combined', cfs)
sheet('熔岩巨人 技能 擲岩（動作版）', fs, '~/workspace/your_files/lava-giant-throw-frames-v2.jpg')
g.finish(' 2026-12-19 擲岩第5格怪物右手(畫面左側垂臂)消失修復:以第9格垂臂+肩合成補回,組合預覽同步。',
         gres, '~/workspace/your_files/lava-check-09-v4.html',
         '~/workspace/your_files/lava-check-09-v5.html')

# ---------- 魔神四支大小一致 ----------
o = Mon('lava-overlord')
idle, form = o.frames('idle'), o.frames('form-idle')
T_BOT = float(np.median([botw(f) for f in idle]))
T_ROBE = float(np.median([robe_w(f) for f in form]))
print('基準 裙襬底寬', T_BOT, '脫殼裙襬寬', T_ROBE)
def bandw(f):
    cols = np.where(alpha(f)[300:340, :260].sum(0) > 2)[0]
    return cols.max() - cols.min() + 1
def body_h(f):
    return 374 - bbox(f)[1]
SPEC = {  # key: (anchor_fn, anchor_target, band_target, height_target)
    'skill-domain': (hammer_right, 278, 156, 215),
    'skill-summon': (skirt_left, 104, 156, 215),
    'form-attack':  (ball_x, 144.4, None, 213),
    'skill-core':   (hammer_center, 250.25, 156, 213),
}
SYNC = {'skill-domain-effect': ('skill-domain', False),
        'skill-domain-combined': ('skill-domain', True),
        'skill-core-combined': ('skill-core', True)}
TRANS = {}
for key, (afn, atgt, btgt, htgt) in SPEC.items():
    ofs = o.frames(key)
    bands = [bandw(f) for f in ofs]; heights = [body_h(f) for f in ofs]
    scales = []
    for b, h in zip(bands, heights):
        hs = htgt / h if h < 235 else 1.0  # 頂部為舉起特效/錘時不用高度
        s = hs if btgt is None else (btgt / b * hs) ** 0.5
        scales.append(min(1.05, max(0.95, s)))
    anchors = [afn(f) for f in ofs]
    TRANS[key] = (scales, anchors, atgt)
    print(key, '紅燈帶寬', bands, '紅燈身高', heights,
          '倍率', [round(s, 3) for s in scales], '紅燈錨點', [round(a, 1) for a in anchors])

ores = {}
for key in list(SPEC) + list(SYNC):
    ofs = o.frames(key); fw = ofs[0].width
    src, do_scale = SYNC.get(key, (key, True))
    scales, anchors, atgt = TRANS[src]
    new = []
    for i, f in enumerate(ofs):
        s = scales[i] if do_scale else 1.0
        dx = round(atgt - anchors[i] * scales[i])
        sc = f.resize((round(fw * s), round(384 * s)), Image.LANCZOS) if s != 1.0 else f
        nf = Image.new('RGBA', (fw, 384), (0, 0, 0, 0))
        nf.alpha_composite(sc, (dx, round(374 - 374 * s)))
        new.append(nf)
    if key in SPEC:
        afn = SPEC[key][0]
        got_s = [bandw(f) for f in new]; got_h = [body_h(f) for f in new]
        got_a = [afn(f) for f in new]
        print(key, '綠燈帶寬', got_s, '綠燈身高', got_h, '綠燈錨點', [round(a, 1) for a in got_a])
        assert all(abs(a - atgt) <= 3.5 for a in got_a), (key, got_a)
        for i, f in enumerate(new, 1):
            bb = bbox(f)
            print(key, i, '邊距左/右/上', bb[0], fw - bb[2], bb[1], '底', bb[3])
            assert bb[0] >= 25 and bb[1] >= 25 and bb[3] >= 372, (key, i, bb)
        sheet(o.mon['actions'][key]['name'], new,
              f'~/workspace/your_files/lava-overlord-{key}-frames-v2.jpg')
    ores[key] = o.save(key, new)
o.finish(' 2026-12-19 領域/召喚/脫殼後普攻/熔核炮大小一致(SDD+TDD):逐格裙襬底寬歸一idle/form-idle中位'
         '(放大縮小都校正,消除只縮偏大格的大小階梯抖動),再指定錨點對齊;領域特效同步位移、組合預覽同倍率同步。',
         ores, '~/workspace/your_files/lava-check-11-v11.html',
         '~/workspace/your_files/lava-check-11-v12.html')
