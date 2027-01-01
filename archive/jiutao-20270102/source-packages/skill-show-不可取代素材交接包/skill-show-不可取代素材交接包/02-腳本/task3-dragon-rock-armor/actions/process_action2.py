#!/usr/bin/env python3
"""岩甲地龍單一動作後處理（泛化自 task2 process_death.py）。
用法（生成檔案解析須經 run-sandboxed）:
  run-sandboxed --input <mp4> --input process_action.py --output <action_dir>/ \
    -- python3 process_action.py --action racial --ms 105 --mp4 <mp4> [--start 0 --end 95] [--selected 0,6,...] [--defects defects.json]
規格: 每格384x384, 基準線y=374, scale固定0.50 (720->360), 洋紅key+despill,
UnsharpMask r2/p150/t1 只套RGB保留alpha, 圖集6144x384 原圖+quantized, GIF, contact sheet, QC csv+json。
"""
import argparse, csv, json, shutil, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ap = argparse.ArgumentParser()
ap.add_argument('--action', required=True)          # racial / death
ap.add_argument('--ms', type=int, required=True)    # 105 / 140
ap.add_argument('--mp4', required=True)
ap.add_argument('--start', type=int, default=None)   # 連續段起訖（來源格號，含）
ap.add_argument('--end', type=int, default=None)
ap.add_argument('--selected', default=None)          # 明確指定16個來源格號，逗號分隔
ap.add_argument('--defects', default=None)
ap.add_argument('--frames', type=int, default=16)
ap.add_argument('--loop', type=int, default=0)
args = ap.parse_args()

ROOT = Path(__file__).resolve().parent / args.action
SRC = ROOT/'source'; FRAMES = ROOT/'frames'; ATLAS = ROOT/'atlas'; QC = ROOT/'qc'
RAW = ROOT/'frames-source96'
for d in [SRC, FRAMES, ATLAS, QC, RAW]: d.mkdir(parents=True, exist_ok=True)

mp4 = Path(args.mp4)
dest_mp4 = SRC/mp4.name
if mp4.resolve() != dest_mp4.resolve() if dest_mp4.exists() else True:
    try: shutil.copyfile(mp4, dest_mp4)
    except Exception as e: print('mp4 copy note:', e)

# 抽格（來源影片解析）
if not list(RAW.glob('frame_*.png')):
    subprocess.run(['ffmpeg','-y','-i',str(mp4),'-fps_mode','passthrough',str(RAW/'frame_%03d.png')],
                   check=True, capture_output=True)
paths = sorted(RAW.glob('frame_*.png'))
n = len(paths)
print('source_frames', n)
probe = subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
                        'stream=width,height,r_frame_rate,nb_frames','-of','json',str(mp4)],
                       capture_output=True, text=True)
print('probe', probe.stdout.strip())
if n == 0: sys.exit('no frames extracted')

def key_alpha(rgb):
    a = rgb.astype(np.int16); r, g, b = a[:,:,0], a[:,:,1], a[:,:,2]
    excess = (np.minimum(r, b) - g).astype(np.int32)
    alpha = np.clip((90 - excess) * 255 // 65, 0, 255).astype(np.uint8)
    out = rgb.astype(np.float32)
    spill = np.clip(excess - 15, 0, None).astype(np.float32)
    mask = alpha < 255
    out[:,:,0] = np.where(mask, np.maximum(0, out[:,:,0] - spill*0.75), out[:,:,0])
    out[:,:,2] = np.where(mask, np.maximum(0, out[:,:,2] - spill*0.75), out[:,:,2])
    rgba = np.dstack([out.astype(np.uint8), alpha]); rgba[alpha == 0, 0:3] = 0
    return rgba

def bbox(alpha, thresh=10):
    ys, xs = np.where(alpha > thresh)
    if len(xs) == 0: return None
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]

W = H = None
all_rows = []
for i, p in enumerate(paths):
    im = Image.open(p).convert('RGB'); W, H = im.size
    bb = bbox(key_alpha(np.array(im))[:,:,3])
    margins = None if bb is None else [bb[0], bb[1], W-1-bb[2], H-1-bb[3]]
    all_rows.append(dict(frame=i, bbox=bb, margins=margins,
                         touch=bool(margins is not None and min(margins) <= 0)))
touch = [r['frame'] for r in all_rows if r['touch']]
empty = [r['frame'] for r in all_rows if r['bbox'] is None]
valid = [r for r in all_rows if r['margins']]
mins = [min(r['margins'][k] for r in valid) for k in range(4)] if valid else None
print('source_size', W, H, 'all_min_margins_LTRB', mins, 'touch_frames', touch, 'empty_frames', empty)

# 選格：明確指定 > 連續段均勻 > 全段均勻
if args.selected:
    selected = [int(x) for x in args.selected.split(',')]
    assert len(selected) == args.frames, selected
else:
    s = 0 if args.start is None else args.start
    e = (n-1) if args.end is None else args.end
    selected = [round(s + i*(e-s)/(args.frames-1)) for i in range(args.frames)]
sel_touch = [i for i in selected if all_rows[i]['touch']]
print('selected', selected, 'selected_touch', sel_touch)
if sel_touch:
    print('WARNING: 選格含碰邊來源格，依規格應重生或改選完整未碰邊連續段，禁止置中掩蓋。')

sel_bb = [all_rows[i]['bbox'] for i in selected]
gx0 = min(b[0] for b in sel_bb); gy0 = min(b[1] for b in sel_bb)
gx1 = max(b[2] for b in sel_bb); gy1 = max(b[3] for b in sel_bb)
scale = 0.50; baseline = 374
x_off = round((384 - (gx0+gx1)*scale)/2)
print('global_bbox', gx0, gy0, gx1, gy1, 'scale', scale, 'x_off', x_off)
scaled_w, scaled_h = round(W*scale), round(H*scale)

defects = {}
if args.defects:
    defects = {int(k): v for k, v in json.loads(Path(args.defects).read_text(encoding='utf-8')).items()}

cells, qc, prev = [], [], None
for idx, src_idx in enumerate(selected, 1):
    im = Image.open(paths[src_idx]).convert('RGB')
    rgba = Image.fromarray(key_alpha(np.array(im)), 'RGBA').resize((scaled_w, scaled_h), Image.LANCZOS)
    r, g, b, a = rgba.split()
    rgb = Image.merge('RGB', (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=1))
    sharp = rgb.convert('RGBA'); sharp.putalpha(a)
    y_off = round(baseline - all_rows[src_idx]['bbox'][3]*scale)
    cell = Image.new('RGBA', (384, 384), (0, 0, 0, 0))
    cell.alpha_composite(sharp, (x_off, y_off)); cells.append(cell)
    cell.save(FRAMES/f'frame_{idx:02d}_source{src_idx:03d}.png')
    alpha = np.array(cell)[:,:,3]; x0, y0, x1, y1 = bbox(alpha)
    margins = [x0, y0, 383-x1, 383-y1]
    ys, xs = np.where(alpha > 10); anchor = (float(xs.mean()), float(ys.mean()))
    step = None if prev is None else float(np.hypot(anchor[0]-prev[0], anchor[1]-prev[1])); prev = anchor
    qc.append(dict(atlas_frame=idx, source_frame=src_idx,
                   source_margins_LTRB=all_rows[src_idx]['margins'],
                   source_bbox=all_rows[src_idx]['bbox'],
                   source_touch_edge=all_rows[src_idx]['touch'],
                   atlas_margins_LTRB=margins, atlas_bbox=[x0, y0, x1, y1],
                   content_width_px=x1-x0+1, content_height_px=y1-y0+1,
                   content_centroid=[round(anchor[0], 2), round(anchor[1], 2)],
                   centroid_step_px=None if step is None else round(step, 2),
                   known_defects=defects.get(idx, '待目視自檢')))
    print(idx, src_idx, 'atlas_margins', margins, 'h', y1-y0+1, 'w', x1-x0+1, 'step', step)

AW=args.frames*384
atlas = Image.new('RGBA', (AW, 384), (0, 0, 0, 0))
for i, c in enumerate(cells): atlas.alpha_composite(c, (i*384, 0))
atlas_path = ATLAS/f'atlas-{args.action}-{AW}x384.png'; atlas.save(atlas_path)
try: q = atlas.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
except Exception: q = atlas.convert('P', palette=Image.Palette.ADAPTIVE, colors=256)
q.save(ATLAS/f'atlas-{args.action}-{AW}x384-quantized.png')

gif = []
for c in cells:
    bg = Image.new('RGBA', (384, 384), (255, 0, 255, 255)); bg.alpha_composite(c)
    gif.append(bg.convert('P', palette=Image.Palette.ADAPTIVE, colors=256))
gif_path = ATLAS/f'preview-{args.action}-{args.frames}f-{args.ms}ms.gif'
gif[0].save(gif_path, save_all=True, append_images=gif[1:], duration=args.ms, loop=0)

rows=(args.frames+3)//4
sheet = Image.new('RGB', (1440, rows*380), (255, 0, 255)); draw = ImageDraw.Draw(sheet)
for i, src_idx in enumerate(selected):
    im = Image.open(paths[src_idx]).convert('RGB').resize((360, 360), Image.LANCZOS)
    x = (i % 4)*360; y = (i//4)*380; sheet.paste(im, (x, y+20))
    draw.rectangle([x, y, x+150, y+20], fill=(0, 0, 0))
    draw.text((x+4, y+4), f'{i+1}/{args.frames} src {src_idx}', fill=(255, 255, 255))
sheet_path = QC/f'contact-sheet-selected{args.frames}.jpg'; sheet.save(sheet_path, quality=92)
prev_im = Image.new('RGBA', (AW, 384), (40, 40, 40, 255)); prev_im.alpha_composite(atlas)
prev_im.resize((AW//2, 192), Image.LANCZOS).convert('RGB').save(QC/'atlas-preview-dark.jpg', quality=92)

with open(QC/'qc.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['圖集格號','來源格號','來源左邊距','來源上邊距','來源右邊距','來源下邊距','來源碰邊',
                '圖集左邊距','圖集上邊距','圖集右邊距','圖集下邊距','內容寬px','內容高px',
                '錨點(重心)x','錨點(重心)y','錨點步移px','已知瑕疵'])
    for r in qc:
        w.writerow([r['atlas_frame'], r['source_frame'], *r['source_margins_LTRB'], r['source_touch_edge'],
                    *r['atlas_margins_LTRB'], r['content_width_px'], r['content_height_px'],
                    *r['content_centroid'], r['centroid_step_px'], r['known_defects']])

atlas_mins = [min(r['atlas_margins_LTRB'][k] for r in qc) for k in range(4)]
summary = dict(character='岩甲地龍', action=args.action, video=f'source/{dest_mp4.name}',
               source_frames=n, source_size=[W, H], all_source_min_margins_LTRB=mins,
               touch_frames=touch, empty_frames=empty,
               selected_source_frames=selected, selected_touch_frames=sel_touch,
               selected_global_bbox=[gx0, gy0, gx1, gy1], scale=scale, x_offset=x_off,
               baseline_y=baseline, atlas_size=[AW, 384], cell_size=[384, 384], frames=args.frames,
               ms_per_frame=args.ms, total_ms=args.ms*args.frames, loop=bool(args.loop),
               atlas16_min_margins_LTRB=atlas_mins, rows=qc)
(QC/'qc.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
print('atlas16_min_margins', atlas_mins)
print('done', atlas_path, gif_path, sheet_path)
