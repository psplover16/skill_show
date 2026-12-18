#!/usr/bin/env python3
"""SDD+TDD 2026-12-19 魔神高度/質心修正(一次性變換):
- 熔岩領域第6格明顯較矮:身體高(374-頭環頂x130-200)195,等比放大到207
  (鄰格第5格215/第7格199之間,彎腰施法姿勢保留不硬拉到站立高),
  右側槌子右緣錨點278不變;地面特效/組合預覽同步同倍率位移。
- 熔岩眷屬召喚:逐格等比校正身體高統一213(頭環頂161),誤差<=2px,
  左下裙襬邊緣錨點104不變。
- 熔核炮:逐格等比校正身體高統一210(頭環頂164,排除舉高熔核),
  誤差<=2px,左手鎚頭中心錨點250.25不變;組合預覽同步。
- 脫殼後普攻:質心改以整個身體判斷=全圖alpha質心x對齊脫殼靜態
  中位180.5,逐格水平平移不縮放不變形。
底基準374,邊距>=25。"""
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
def body_top(f):
    ys = np.where(alpha(f)[:, 130:200].sum(1) > 1)[0]
    return int(ys.min())
def body_h(f): return 374 - body_top(f)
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
def centroid_x(f):
    ys, xs = np.where(alpha(f)); return xs.mean()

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
    im.save(os.path.expanduser(path), quality=92); print(path)

def transform(f, s, dx):
    fw = f.width
    sc = f.resize((round(fw * s), round(384 * s)), Image.LANCZOS) if abs(s - 1) > 1e-9 else f
    nf = Image.new('RGBA', (fw, 384), (0, 0, 0, 0))
    nf.alpha_composite(sc, (dx, round(374 - 374 * s)))
    return nf

o = Mon('lava-overlord')
results = {}
TRANS = {}  # key -> list of (scale, dx)

# 高度歸一:逐格搜尋倍率使身體高命中目標(誤差<=2,盡量0)
HEIGHT_SPEC = {  # key: (target_h, anchor_fn, anchor_target, only_frames or None)
    'skill-domain': (207, hammer_right, 278, {5}),       # 只修第6格(0-index 5)
    'skill-summon': (213, skirt_left, 104, None),
    'skill-core':   (210, hammer_center, 250.25, None),
}
for key, (th, afn, atgt, only) in HEIGHT_SPEC.items():
    ofs = o.frames(key)
    print(key, '紅燈身體高', [body_h(f) for f in ofs], '目標', th)
    trans = []
    for i, f in enumerate(ofs):
        if only is not None and i not in only:
            trans.append((1.0, 0)); continue
        base_s = th / body_h(f)
        best = None
        for ds in np.arange(-0.02, 0.0201, 0.001):
            s = base_s + ds
            cand = transform(f, s, round(atgt - afn(f) * s))
            err = abs(body_h(cand) - th)
            if best is None or err < best[0]:
                best = (err, s, round(atgt - afn(f) * s))
            if err == 0: break
        trans.append((best[1], best[2]))
    TRANS[key] = trans
    print(key, '倍率', [round(s, 3) for s, _ in trans], 'dx', [dx for _, dx in trans])

# 脫殼後普攻:全圖alpha質心對齊脫殼靜態中位
form = o.frames('form-idle')
T_CX = float(np.median([centroid_x(f) for f in form]))
ofs = o.frames('form-attack')
print('form-attack 紅燈全圖質心x', [round(centroid_x(f), 1) for f in ofs], '目標', round(T_CX, 1))
TRANS['form-attack'] = [(1.0, round(T_CX - centroid_x(f))) for f in ofs]
print('form-attack dx', [dx for _, dx in TRANS['form-attack']])

SYNC = {'skill-domain-effect': 'skill-domain',
        'skill-domain-combined': 'skill-domain',
        'skill-core-combined': 'skill-core'}
for key in list(HEIGHT_SPEC) + ['form-attack'] + list(SYNC):
    ofs = o.frames(key)
    trans = TRANS[SYNC.get(key, key)]
    new = [transform(f, s, dx) for f, (s, dx) in zip(ofs, trans)]
    if key in HEIGHT_SPEC:
        th, afn, atgt, only = HEIGHT_SPEC[key]
        hs = [body_h(f) for f in new]
        print(key, '綠燈身體高', hs)
        idx = sorted(only) if only else range(len(new))
        for i in idx:
            assert abs(hs[i] - th) <= 2, (key, i + 1, hs[i], th)
        if only is None:
            assert max(hs) - min(hs) <= 2, (key, hs)
        print(key, '綠燈錨點', [round(afn(f), 1) for f in new])
        sheet(o.mon['actions'][key]['name'], new,
              f'~/workspace/your_files/lava-overlord-{key}-frames-v3.jpg')
    if key == 'form-attack':
        cxs = [centroid_x(f) for f in new]
        print(key, '綠燈全圖質心x', [round(c, 1) for c in cxs])
        assert all(abs(c - T_CX) <= 1.0 for c in cxs), cxs
        sheet(o.mon['actions'][key]['name'], new,
              '~/workspace/your_files/lava-overlord-form-attack-frames-v3.jpg')
    for i, f in enumerate(new, 1):
        bb = bbox(f); fw = f.width
        assert bb[0] >= 25 and fw - bb[2] >= 25 and bb[1] >= 25 and bb[3] >= 372, (key, i, bb, fw)
    results[key] = o.save(key, new)

o.finish(' 2026-12-19 領域第6格修高/召喚熔核炮高度誤差2px/脫殼普攻全身體質心(SDD+TDD):'
         '領域第6格身體高195等比放大到207(鄰格之間,彎腰姿勢保留)槌子錨點278;'
         '召喚逐格身體高統一213、熔核炮統一210(頭環頂量測,排除舉高熔核),誤差<=2px,指定錨點不變;'
         '脫殼後普攻質心改整個身體判斷=全圖alpha質心x對齊脫殼靜態中位180.5逐格平移;'
         '領域特效/組合與熔核炮組合同步。',
         results, '~/workspace/your_files/lava-check-11-v12.html',
         '~/workspace/your_files/lava-check-11-v13.html')
print('DONE')
