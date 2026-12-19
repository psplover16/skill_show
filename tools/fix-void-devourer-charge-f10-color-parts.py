#!/usr/bin/env python3
"""吞噬者裂隙衝撞第10格多部位x多色層分別配色(2026-12-19 Lin)。

Lin指出上一版全域色階對齊後仍有色差,怪物顏色多層次,要對身體多個部位
分別配色。本版把第10格拆成4個部位(頭部/背刺、軀幹/巨口、雙臂/巨爪、
雙腿,軟性遮罩平滑過渡)x6個色層(暗部、主色低、主色高、亮靛、銀白中、
銀白亮/尖牙星光),每一組分別以第9+11格同部位同色層像素做色階對齊
(量化色階用CDF中點映射,避免大量同值像素被映射到色階最低端),樣本不足
250px的組退回該色層全域參照。之後再依色層微調增益:暗部/主色略抬、
亮靛略壓、銀白略抬,補第10格生成陰影偏多、巨口銀白偏暗的落差。
alpha、形狀、位置、其他10格完全不動,不重生圖。
一次性變換,重跑前需還原圖集與v35展示頁。PREVIEW_ONLY=1只產/tmp比對圖。
"""
import base64, hashlib, importlib.util, io, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(__file__), '..')

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

bv = load('bv', os.path.join(ROOT, 'tools/build-void.py'))
split = load('split', os.path.join(ROOT, 'tools/split-void-hd-showcase.py'))
frame_sheet = load('frame_sheet', os.path.join(ROOT, 'tools/frame-sheet-384-boundary.py'))
D = os.path.join(ROOT, 'families/void/void-devourer')
YF = os.path.expanduser('~/workspace/your_files')

LAYER_NAMES = ['暗部', '主色低', '主色高', '亮靛', '銀白中', '銀白亮', '其他']
PART_NAMES = ['頭部/背刺', '軀幹/巨口', '雙臂/巨爪', '雙腿']
GAINS = np.array([1.03, 1.05, 1.00, 0.97, 1.05, 1.03, 1.0])
PART_GAINS = np.array([1.02, 0.95, 1.09, 1.07])  # 頭部/軀幹/雙臂/雙腿

def hsv(arr):
    return np.asarray(Image.fromarray(arr[..., :3].astype(np.uint8)).convert('HSV')).astype(float)

def sig(x):
    return 1 / (1 + np.exp(-x))

def blur_norm(w, radius):
    out = []
    for i in range(w.shape[-1]):
        out.append(np.asarray(Image.fromarray((w[..., i] * 255).astype(np.uint8))
                              .filter(ImageFilter.GaussianBlur(radius))).astype(float) / 255)
    w = np.stack(out, -1)
    return w / w.sum(-1, keepdims=True)

def layer_weights(arr):
    h = hsv(arr); V, S = h[..., 2], h[..., 1]
    bright_silver = sig((V - 160) / 3) * sig((95 - S) / 3)
    mid_silver = sig((V - 88) / 3) * sig((168 - V) / 3) * sig((72 - S) / 2) * (1 - bright_silver)
    bright = sig((V - 105) / 2) * sig((S - 66) / 2)
    main_hi = sig((V - 76) / 2) * sig((110 - V) / 2) * sig((S - 74) / 2)
    main_lo = sig((V - 50) / 1.5) * sig((80 - V) / 2) * sig((S - 74) / 2)
    dark = sig((54 - V) / 1.5)
    resid = np.full_like(V, .001)
    return blur_norm(np.stack([dark, main_lo, main_hi, bright, mid_silver, bright_silver, resid], -1), .7)

def hard_layers(arr):
    h = hsv(arr); V, S = h[..., 2], h[..., 1]; m = arr[..., 3] > 200
    masks = [m & (V < 52),
             m & (V >= 52) & (V < 78) & (S >= 80),
             m & (V >= 78) & (V < 108) & (S >= 80),
             m & (V >= 108) & (S >= 70),
             m & (V >= 90) & (V < 165) & (S < 70),
             m & (V >= 165) & (S < 95)]
    used = np.zeros_like(m)
    for x in masks:
        used |= x
    masks.append(m & ~used)
    return masks

def part_weights(arr):
    m = arr[..., 3] > 200
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    yy, xx = np.mgrid[0:384, 0:384]
    yr = (yy - y0) / (y1 - y0); xr = (xx - x0) / (x1 - x0)
    head = sig((.40 - yr) / .06)
    torso = sig((yr - .30) / .06) * sig((.74 - yr) / .06) * sig((xr - .30) / .08)
    arms = sig((yr - .28) / .06) * sig((.88 - yr) / .06) * (sig((.36 - xr) / .07) + sig((xr - .84) / .07))
    legs = sig((yr - .66) / .06)
    return blur_norm(np.stack([head, torso, arms, legs], -1), 3)

def hard_parts(arr):
    idx = np.argmax(part_weights(arr), -1); m = arr[..., 3] > 200
    return [m & (idx == i) for i in range(4)]

def lut(src_vals, ref_vals):
    """量化色階對齊:同值像素用CDF中點分位,避免映射到色階最低端。"""
    u, counts = np.unique(src_vals, return_counts=True)
    cdf = (np.cumsum(counts) - 0.5 * counts) / counts.sum() * 100
    r = np.percentile(ref_vals, cdf)
    return lambda x: np.interp(x, u, r)

def transform(src, src_mask, ref_rgb):
    out = src.copy()
    for c in range(3):
        out[..., c] = lut(src[..., c][src_mask], ref_rgb[:, c])(src[..., c])
    return out

def stats(frame_arr):
    m = frame_arr[..., 3] > 200
    return (frame_arr[..., :3][m].mean(0), np.median(frame_arr[..., :3][m], 0),
            np.median(hsv(frame_arr)[m], 0))

mj = json.load(open(os.path.join(D, 'monster.json')))
a = mj['actions']['skill-charge']
assert a['frames'] == 11 and a['durationSec'] == 1.155, a
im = Image.open(io.BytesIO(base64.b64decode(
    open(os.path.join(D, a['atlas'] + '.b64')).read()))).convert('RGBA')
assert im.size == (4224, 384), im.size
fs = [im.crop((i * 384, 0, (i + 1) * 384, 384)) for i in range(11)]
hashes = [hashlib.md5(f.tobytes()).hexdigest() for f in fs]
arrs = [np.asarray(f).astype(float) for f in fs]
src, refs = arrs[9], [arrs[8], arrs[10]]
sm, rm = hard_layers(src), [hard_layers(r) for r in refs]
sp, rp = hard_parts(src), [hard_parts(r) for r in refs]
lw, pw = layer_weights(src), part_weights(src)

result = np.zeros_like(src[..., :3])
for pi in range(4):
    part_out = np.zeros_like(src[..., :3])
    for li in range(7):
        smask = sp[pi] & sm[li]
        ref = np.vstack([refs[j][..., :3][rp[j][pi] & rm[j][li]] for j in range(2)])
        if smask.sum() < 250 or len(ref) < 250:
            smask = sm[li]
            ref = np.vstack([refs[j][..., :3][rm[j][li]] for j in range(2)])
        t = transform(src, smask, ref) if smask.sum() and len(ref) else src
        part_out += t[..., :3] * lw[..., li:li + 1]
        print(PART_NAMES[pi], LAYER_NAMES[li], 'src_px', int((sp[pi] & sm[li]).sum()),
              'ref_px', int(sum((rp[j][pi] & rm[j][li]).sum() for j in range(2))))
    result += part_out * pw[..., pi:pi + 1]

gain_map = (lw * GAINS).sum(-1, keepdims=True)
result = np.clip(result * gain_map * (pw * PART_GAINS).sum(-1, keepdims=True), 0, 255)
out_arr = src.copy()
out_arr[..., :3] = result
out_arr[src[..., 3] == 0, :3] = 0
new10 = Image.fromarray(out_arr.astype(np.uint8), 'RGBA')
assert np.array_equal(np.asarray(new10)[..., 3], np.asarray(fs[9])[..., 3])

out = fs[:9] + [new10, fs[10]]
for i in list(range(9)) + [10]:
    assert hashlib.md5(out[i].tobytes()).hexdigest() == hashes[i], i

for label, arr in [('frame9', arrs[8]), ('frame10 before', src),
                   ('frame10 after', np.asarray(new10).astype(float)), ('frame11', arrs[10])]:
    mean, median, hsv_med = stats(arr)
    print(label, 'rgb_mean', mean.round(1), 'rgb_median', median, 'hsv_median', hsv_med)
for pi in range(4):
    for label, arr, parts in [('f9', arrs[8], rp[0]), ('f10after', np.asarray(new10).astype(float), sp),
                              ('f11', arrs[10], rp[1])]:
        b = parts[pi]
        print(PART_NAMES[pi], label, 'rgb_mean', arr[..., :3][b].mean(0).round(1),
              'rgb_median', np.median(arr[..., :3][b], 0))

if os.environ.get('PREVIEW_ONLY'):
    sheet = Image.new('RGB', (384 * 4, 430), (35, 38, 45))
    d = ImageDraw.Draw(sheet)
    for i, (label, fr) in enumerate([('frame9 ref', fs[8]), ('frame10 before', fs[9]),
                                     ('frame10 parts', new10), ('frame11 ref', fs[10])]):
        bg = Image.new('RGBA', (384, 384), (45, 50, 58, 255))
        bd = ImageDraw.Draw(bg)
        for y in range(0, 384, 32):
            for x in range(0, 384, 32):
                if (x // 32 + y // 32) % 2:
                    bd.rectangle([x, y, x + 31, y + 31], fill=(58, 64, 72, 255))
        bg.alpha_composite(fr)
        sheet.paste(bg.convert('RGB'), (i * 384, 40))
        d.text((i * 384 + 10, 8), label, fill=(255, 220, 80))
    sheet.save('/tmp/f10-parts-preview.jpg', quality=92)
    print('preview /tmp/f10-parts-preview.jpg')
    raise SystemExit

old = a['atlas']
# 只量化第10格再貼回舊圖集,避免全圖集重新量化連帶改變其他10格色階/alpha
atlas_img = im.copy()
q10 = new10.quantize(colors=256, method=Image.FASTOCTREE).convert('RGBA')
q10.putalpha(new10.getchannel('A'))  # alpha逐像素不變
atlas_img.paste(q10, (9 * 384, 0))
png = 'atlas-skill-charge-4224x384.png'
os.makedirs(os.path.join(D, 'preview'), exist_ok=True)
atlas_img.save(os.path.join(D, 'preview', png))
buf = io.BytesIO(); atlas_img.save(buf, 'PNG', optimize=True)
open(os.path.join(D, png + '.b64'), 'w').write(base64.b64encode(buf.getvalue()).decode())
print('b64 bytes', len(buf.getvalue()))
bv.save_gif(out, D, 'skill-charge', a['durationSec'])
if png != old and os.path.exists(os.path.join(D, old + '.b64')):
    os.remove(os.path.join(D, old + '.b64'))
a['atlas'] = png
note = ('裂隙衝撞第10格2026-12-19多部位(頭部/背刺、軀幹/巨口、雙臂/巨爪、雙腿)'
        'x多色層(暗部、主色低/高、亮靛、銀白中/亮)分別以第9/11格同部位同色層色階對齊'
        '加分層增益修正色差,alpha與其他格不變。')
if '多部位(頭部/背刺' not in mj['notes']:
    mj['notes'] += note
json.dump(mj, open(os.path.join(D, 'monster.json'), 'w'), ensure_ascii=False, indent=1)
print('atlas', old, '->', png)

sheet_path = f'{YF}/void-devourer-charge-frames-v10-grid.jpg'
frame_sheet.sheet(os.path.join(D, png + '.b64'),
                  '虛空吞噬者 技能 裂隙衝撞（第10格多部位分別配色，11格）', 6, sheet_path)
print('sheet', sheet_path)

atlas = Image.new('RGBA', (384 * 11, 384))
for i, f in enumerate(out):
    atlas.alpha_composite(f, (i * 384, 0))
buf = io.BytesIO()
atlas.save(buf, 'WEBP', quality=78)
src_uri = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
for p in (1, 2, 3):
    html = open(f'{YF}/void-check-09-v35-hd-p{p}.html').read()
    monster = split.parse_data(html)[0]
    hit = 0
    for act in monster['actions']:
        if act['label'] == a['name']:
            act['src'] = src_uri
            act['frames'] = 11
            act['dur'] = a['durationSec']
            hit += 1
    rendered = split.render(monster, f'虛空吞噬者 高清展示 v36 第{p}頁')
    path = f'{YF}/void-check-09-v36-hd-p{p}.html'
    open(path, 'w').write(rendered)
    print(path, len(rendered.encode()), 'actions', len(monster['actions']), 'replaced', hit)
