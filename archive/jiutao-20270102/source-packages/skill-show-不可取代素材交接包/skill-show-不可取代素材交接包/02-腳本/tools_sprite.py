#!/usr/bin/env python3
"""Sprite pipeline: magenta key/despill, atlas build, QC metrics.
Own code; external/generated frames are parsed via run-sandboxed by caller.
"""
import sys, os, json, csv, math
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy import ndimage

def key_alpha(rgb):
    a = rgb.astype(np.int16)
    r, g, b = a[...,0], a[...,1], a[...,2]
    m = np.minimum(r, b)
    d = m - g  # magenta-ness
    # alpha 255 when d<=25, 0 when d>=110, linear between
    alpha = np.clip((110 - d) * 255.0 / 85.0, 0, 255)
    # also require magenta-ish brightness for full key: dark purple clothing has low m
    # if m < 90, keep mostly opaque unless very magenta
    dark = m < 90
    alpha = np.where(dark, np.maximum(alpha, 200), alpha)
    return alpha.astype(np.uint8), d

def despill(rgb, alpha):
    out = rgb.astype(np.float32).copy()
    af = alpha.astype(np.float32) / 255.0
    g = out[...,1]
    for c in (0, 2):
        excess = out[...,c] - g
        # pull R/B excess down proportionally to transparency
        out[...,c] = np.where(excess > 0, g + excess * (0.25 + 0.75*af), out[...,c])
    return np.clip(out, 0, 255).astype(np.uint8)

def clean_alpha(alpha, min_area=40):
    mask = alpha > 24
    lab, n = ndimage.label(mask)
    if n == 0:
        return alpha
    sizes = ndimage.sum(mask, lab, range(1, n+1))
    keep = np.zeros(n+1, bool)
    keep[1:] = sizes >= min_area
    out = np.where(keep[lab], alpha, 0).astype(np.uint8)
    return out

def load_keyed(path):
    im = Image.open(path).convert('RGB')
    rgb = np.asarray(im)
    alpha, d = key_alpha(rgb)
    alpha = clean_alpha(alpha)
    rgb2 = despill(rgb, alpha)
    rgba = np.dstack([rgb2, alpha])
    return Image.fromarray(rgba, 'RGBA'), alpha

def bbox_of(alpha, thr=24):
    ys, xs = np.where(alpha > thr)
    if len(xs) == 0:
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

def margins(bbox, w, h):
    return [bbox[0], bbox[1], w-1-bbox[2], h-1-bbox[3]]

def analyze(frames_dir, out_json):
    files = sorted(f for f in os.listdir(frames_dir) if f.lower().endswith('.png'))
    rows = []
    for i, f in enumerate(files, 1):
        im = Image.open(os.path.join(frames_dir, f)).convert('RGB')
        rgb = np.asarray(im)
        alpha, d = key_alpha(rgb)
        alpha = clean_alpha(alpha)
        bb = bbox_of(alpha)
        rows.append({'frame': i, 'file': f, 'size': list(im.size), 'bbox': bb,
                     'margins_LTRB': margins(bb, im.width, im.height) if bb else None,
                     'coverage': round(float((alpha>24).mean()), 4)})
    with open(out_json, 'w') as fh:
        json.dump(rows, fh, ensure_ascii=False, indent=2)
    for r in rows:
        print(r['frame'], r['bbox'], r['margins_LTRB'], r['coverage'])
    if rows:
        mins = [min(r['margins_LTRB'][k] for r in rows) for k in range(4)]
        print('MIN_MARGINS_LTRB', mins, 'frames', len(rows))

def build(frames_dir, selected, out_dir, scale=None, target_stand_h=300, baseline=374, prefix='death'):
    os.makedirs(out_dir, exist_ok=True)
    frames_out = os.path.join(out_dir, 'frames'); os.makedirs(frames_out, exist_ok=True)
    keyed = []
    for n in selected:
        # find file containing frame number
        cands = [f for f in sorted(os.listdir(frames_dir)) if f.lower().endswith('.png')]
        f = cands[n-1]
        im, alpha = load_keyed(os.path.join(frames_dir, f))
        keyed.append((n, f, im, alpha, bbox_of(alpha)))
    W, H = keyed[0][2].size
    union = [min(k[4][0] for k in keyed), min(k[4][1] for k in keyed),
             max(k[4][2] for k in keyed), max(k[4][3] for k in keyed)]
    stand_h = keyed[0][4][3] - keyed[0][4][1] + 1
    if scale is None:
        scale = target_stand_h / stand_h
        # fit union width into 384-50, union height above baseline into baseline-25
        scale = min(scale, 334.0/(union[2]-union[0]+1), (baseline-25.0)/max(1,(union[3]-union[1]+1)))
    # fixed mapping: source ground = max bottom among selected (ground line), map to baseline
    ground_y = union[3]
    # center union horizontally
    union_w_scaled = (union[2]-union[0]+1)*scale
    x_off = (384 - union_w_scaled)/2.0 - union[0]*scale
    y_off = baseline - ground_y*scale
    print(f'source {W}x{H} union={union} stand_h={stand_h} scale={scale:.4f} x_off={x_off:.2f} y_off={y_off:.2f} ground_y={ground_y}')
    atlas = Image.new('RGBA', (384*len(selected), 384), (0,0,0,0))
    rows = []
    prev_centroid = None
    gif_frames = []
    for idx, (n, f, im, alpha, bb) in enumerate(keyed):
        nw, nh = round(W*scale), round(H*scale)
        resized = im.resize((nw, nh), Image.LANCZOS)
        # sharpen RGB only, preserve alpha (v20)
        r,g,b,a = resized.split()
        rgb_sharp = Image.merge('RGB', (r,g,b)).filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=1))
        resized = rgb_sharp.convert('RGBA'); resized.putalpha(a)
        canvas = Image.new('RGBA', (384,384), (0,0,0,0))
        px, py = round(x_off), round(y_off)
        canvas.alpha_composite(resized, (px, py))
        # zero RGB where alpha 0
        arr = np.asarray(canvas).copy(); arr[arr[...,3]==0, :3] = 0
        canvas = Image.fromarray(arr, 'RGBA')
        canvas.save(os.path.join(frames_out, f'{prefix}-frame-{idx+1:02d}.png'))
        atlas.alpha_composite(canvas, (idx*384, 0))
        ab = bbox_of(arr[...,3])
        ys, xs = np.where(arr[...,3] > 24)
        wts = arr[...,3][arr[...,3]>24].astype(float)
        cx, cy = float((xs*wts).sum()/wts.sum()), float((ys*wts).sum()/wts.sum())
        step = None if prev_centroid is None else round(math.hypot(cx-prev_centroid[0], cy-prev_centroid[1]),2)
        prev_centroid = (cx, cy)
        rows.append({'atlas_frame': idx+1, 'source_frame': n, 'source_file': f,
                     'source_bbox': bb, 'source_margins_LTRB': margins(bb, W, H),
                     'source_touch_edge': bool(min(margins(bb,W,H))<=2),
                     'atlas_bbox': ab, 'atlas_margins_LTRB': margins(ab,384,384),
                     'centroid_xy': [round(cx,2), round(cy,2)], 'centroid_step_px': step,
                     'alpha_coverage': round(float((arr[...,3]>24).mean()),4),
                     'nonempty': bool(ab)})
        # gif frame on checker-neutral dark bg for preview readability + also transparent version handled by caller
        bg = Image.new('RGBA', (384,384), (40,40,48,255)); bg.alpha_composite(canvas)
        gif_frames.append(bg.convert('P', palette=Image.ADAPTIVE, colors=256))
    atlas_path = os.path.join(out_dir, f'atlas-{prefix}-{384*len(selected)}x384.png')
    atlas.save(atlas_path)
    # quantized
    q = atlas.quantize(colors=256, method=Image.FASTOCTREE)
    q_path = os.path.join(out_dir, f'atlas-{prefix}-{384*len(selected)}x384-quantized.png')
    q.save(q_path)
    gif_path = os.path.join(out_dir, f'{prefix}-preview-140ms.gif')
    gif_frames[0].save(gif_path, save_all=True, append_images=gif_frames[1:], duration=140, loop=1, disposal=2)
    # contact sheet checkerboard 4 cols
    cols = 4; rows_n = math.ceil(len(selected)/cols)
    sheet = Image.new('RGB', (cols*384, rows_n*384), (255,255,255))
    for idx in range(len(selected)):
        fr = Image.open(os.path.join(frames_out, f'{prefix}-frame-{idx+1:02d}.png'))
        cell = Image.new('RGB', (384,384), (200,200,200))
        d = ImageDraw.Draw(cell)
        for yy in range(0,384,24):
            for xx in range(0,384,24):
                if (xx//24+yy//24)%2==0: d.rectangle([xx,yy,xx+23,yy+23], fill=(240,240,240))
        cell.paste(fr, (0,0), fr)
        d.text((8,8), str(idx+1), fill=(255,0,0))
        sheet.paste(cell, ((idx%cols)*384, (idx//cols)*384))
    sheet.save(os.path.join(out_dir, f'{prefix}-contact-sheet.png'))
    meta = {'scale': round(scale,4), 'source_size':[W,H], 'union_bbox':union, 'ground_y':ground_y,
            'x_off':round(x_off,2),'y_off':round(y_off,2),'baseline':baseline,
            'atlas':atlas_path,'quantized':q_path,'gif':gif_path,'rows':rows}
    with open(os.path.join(out_dir,'qc-metrics.json'),'w') as fh: json.dump(meta,fh,ensure_ascii=False,indent=2)
    with open(os.path.join(out_dir,'qc-metrics.csv'),'w',newline='') as fh:
        w=csv.writer(fh); w.writerow(['atlas_frame','source_frame','source_margins_LTRB','source_touch_edge','atlas_margins_LTRB','centroid_step_px','alpha_coverage','nonempty'])
        for r in rows: w.writerow([r['atlas_frame'],r['source_frame'],'/'.join(map(str,r['source_margins_LTRB'])),r['source_touch_edge'],'/'.join(map(str,r['atlas_margins_LTRB'])),r['centroid_step_px'],r['alpha_coverage'],r['nonempty']])
    print(json.dumps(meta,ensure_ascii=False,indent=2))

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'analyze':
        analyze(sys.argv[2], sys.argv[3])
    elif cmd == 'build':
        frames_dir, out_dir = sys.argv[2], sys.argv[3]
        selected = [int(x) for x in sys.argv[4].split(',')]
        scale = float(sys.argv[5]) if len(sys.argv)>5 and sys.argv[5]!='auto' else None
        prefix = sys.argv[6] if len(sys.argv)>6 else 'death'
        build(frames_dir, selected, out_dir, scale=scale, prefix=prefix)
