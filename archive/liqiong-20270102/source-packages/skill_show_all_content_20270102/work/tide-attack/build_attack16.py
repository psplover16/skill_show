#!/usr/bin/env python3
"""Tide maiden attack take5 -> 384 atlas x3 versions + QC. Work files only; repo copy is separate."""
import json, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = pathlib.Path.home() / "workspace/skill_show_work/tide-attack"
FRAMES = [12, 18, 23, 29, 34, 40, 46, 51, 57, 60, 68, 76, 82, 88, 92, 96]  # 16 frames, release frame 10 = source f62
SCALE = 0.54
BASELINE = 374  # content bottom edge
TARGET_ANCHOR_X = 144.0
FRAME_DX = {12: -1}
FRAME_ERASE = {5: (553, 215, 590, 255)}  # source px box: frame5 waterball remnant right of orb  # atlas px, fix anchor step f11->f12 1.04-><=1

def chroma(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int32)
    score = np.minimum(a[:, :, 0], a[:, :, 2]) - a[:, :, 1]
    alpha = np.clip((90 - score) / 70.0, 0, 1)
    rgb = a.astype(np.float32)
    excess = np.minimum(rgb[:, :, 0], rgb[:, :, 2]) - rgb[:, :, 1]
    mask = excess > 0
    for c in (0, 2):
        rgb[:, :, c] = np.where(mask, np.minimum(rgb[:, :, c], rgb[:, :, 1] + np.maximum(excess - 40, 0) * 0.3), rgb[:, :, c])
    rgba = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), (alpha * 255).astype(np.uint8)])
    im = Image.fromarray(rgba, "RGBA")
    im.putalpha(im.split()[3].filter(ImageFilter.MinFilter(3)))
    return im

def projectile_mask(im_rgba, frame_no):
    """Mask of the separate waterball (not staff orb). Bright cyan cluster, rightmost large one."""
    a = np.asarray(im_rgba).astype(int)
    alpha = a[:, :, 3]
    cyan = (a[:, :, 2] > 140) & (a[:, :, 1] > 90) & (a[:, :, 0] < 130) & (alpha > 40)
    lab, _ = ndimage.label(cyan)
    best = None
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        area = int((lab[sl] == i).sum())
        cx = (sl[1].start + sl[1].stop) / 2
        # waterball: large, right side; orb is smaller and left of it
        if area > 800 and cx > 430:
            if best is None or area > best[0]:
                best = (area, i, sl)
    if best is None:
        return np.zeros(alpha.shape, bool), None
    _, idx, sl = best
    core = lab == idx
    # grow to include splash/trail: dilate core, keep alpha pixels within grown region,
    # but stop before staff orb (x < core left - 70 excluded unless connected splash)
    grown = ndimage.binary_dilation(core, iterations=8)
    mask = grown & (alpha > 25)
    # remove far-left spill (staff/orb) : keep only x >= core_xmin-55
    mask[:, : max(0, sl[1].start - 25)] = False
    # keep components touching core
    lab2, _ = ndimage.label(mask)
    keep = np.unique(lab2[core])
    mask = np.isin(lab2, keep[keep > 0])
    ys, xs = np.where(mask)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    return mask, bbox

def anchor_x(im_rgba):
    """Torso/head alpha centroid, excluding staff/ball region x>=430 and robe hem y>=500."""
    a = np.asarray(im_rgba)[:, :, 3].astype(float)
    region = np.zeros_like(a)
    region[200:480, 150:380] = a[200:480, 150:380]
    ys, xs = np.mgrid[0:720, 0:720]
    return float((region * xs).sum() / region.sum())

def offset_for(body_src):
    alpha = np.asarray(body_src)[:, :, 3]
    ys, _ = np.where(alpha > 25)
    bottom_src = ys.max() + 1
    oy = round(BASELINE - bottom_src * SCALE)
    ox = round(TARGET_ANCHOR_X - anchor_x(body_src) * SCALE)
    return ox, oy

def place(im_rgba, ox, oy):
    size = round(720 * SCALE)
    scaled = im_rgba.resize((size, size), Image.LANCZOS)
    canvas = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
    canvas.alpha_composite(scaled, (ox, oy))
    return canvas

def sharpen(im):
    r, g, b, a = im.split()
    rgb = Image.merge("RGB", (r, g, b)).filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=1))
    out = rgb.convert("RGBA")
    out.putalpha(a)
    return out

def margins(im):
    alpha = np.asarray(im)[:, :, 3]
    ys, xs = np.where(alpha > 25)
    if len(xs) == 0:
        return None
    return dict(L=int(xs.min()), T=int(ys.min()), R=int(383 - xs.max()), B=int(383 - ys.max()),
                w=int(xs.max() - xs.min() + 1), h=int(ys.max() - ys.min() + 1))

def main():
    out = ROOT / "out16"
    out.mkdir(exist_ok=True)
    combined, body, proj = [], [], []
    qc = []
    anchors = []
    for idx, n in enumerate(FRAMES, 1):
        src = chroma(ROOT / f"frames-take5/f{n:03d}.png")
        pmask, pbbox = projectile_mask(src, n)
        # body: remove projectile only from release frame (5) onward
        body_src = src.copy()
        if idx >= 5:  # body: pure caster, remove waterball all frames
            arr = np.asarray(body_src).copy()
            arr[pmask, 3] = 0
            # remove leftover splash droplets right of the staff (small components, centroid x>500)
            lab, _ = ndimage.label(arr[:, :, 3] > 25)
            for i, sl in enumerate(ndimage.find_objects(lab), 1):
                area = int((lab[sl] == i).sum())
                cx = (sl[1].start + sl[1].stop) / 2
                if area < 300 and cx > 500:
                    arr[lab == i, 3] = 0
            if idx in FRAME_ERASE:
                x0,y0,x1,y1 = FRAME_ERASE[idx]
                arr[y0:y1, x0:x1, 3] = 0
            body_src = Image.fromarray(arr, "RGBA")
        # projectile: empty frames 1-2, ball from frame 3 (charging) onward
        proj_src = Image.new("RGBA", (720, 720), (0, 0, 0, 0))
        if idx >= 5 and pmask.any():
            arr = np.zeros((720, 720, 4), np.uint8)
            src_arr = np.asarray(src)
            arr[pmask] = src_arr[pmask]
            proj_src = Image.fromarray(arr, "RGBA")
        # anchor from body (projectile excluded region anyway)
        ax = anchor_x(body_src)
        anchors.append(ax)
        # first pass dx=0; anchor alignment is inherent via place() using body anchor,
        # but combined/proj must use same offset as body: place() recomputes anchor per image,
        # so pass dx correction = (body_anchor - this_anchor)*SCALE
        ox, oy = offset_for(body_src)
        ox += FRAME_DX.get(idx, 0)
        c_im = place(src, ox, oy)
        b_im = place(body_src, ox, oy)
        p_im = place(proj_src, ox, oy)
        combined.append(sharpen(c_im)); body.append(sharpen(b_im)); proj.append(sharpen(p_im))
        # source margins
        a = np.asarray(Image.open(ROOT / f"frames-take5/f{n:03d}.png").convert("RGB")).astype(int)
        m = (np.minimum(a[:, :, 0], a[:, :, 2]) - a[:, :, 1]) < 80
        ys, xs = np.where(m)
        qc.append(dict(atlas_frame=idx, source_frame=n,
                       source_margins=dict(L=int(xs.min()), T=int(ys.min()), R=int(719 - xs.max()), B=int(719 - ys.max())),
                       projectile_bbox_src=pbbox, anchor_src_x=round(ax, 2),
                       combined=margins(combined[-1]), body=margins(body[-1]), projectile=margins(proj[-1])))
    # projectile: horizontal left->right trajectory, constant height (user direction)
    def reposition_projectile(frames):
        out=[]
        for i,fr in enumerate(frames):
            a=np.asarray(fr)[:,:,3]
            ys,xs=np.where(a>25)
            if len(xs)==0:
                out.append(fr); continue
            crop=fr.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
            cx=72+(i-4)*(240/11)  # frame5 center72 -> frame16 center312
            cy=192
            canvas=Image.new("RGBA",(384,384),(0,0,0,0))
            canvas.alpha_composite(crop,(round(cx-crop.width/2),round(cy-crop.height/2)))
            out.append(canvas)
        return out
    proj=reposition_projectile(proj)
    # anchor step in atlas px (anchors aligned by construction; report residual from placement rounding)
    for name, frames in [("atlas-attack", combined), ("atlas-attack-combined", combined),
                         ("atlas-attack-body", body), ("atlas-projectile-waterball", proj)]:
        atlas = Image.new("RGBA", (6144, 384), (0, 0, 0, 0))
        for i, fr in enumerate(frames):
            atlas.alpha_composite(fr, (i * 384, 0))
        atlas.save(out / f"{name}-6144x384.png")
        # preview sheet on dark bg, cyan cell borders only
        sheet = Image.new("RGB", (384 * 4, 384 * 4), (35, 47, 71))
        for i, fr in enumerate(frames):
            bg = Image.new("RGB", (384, 384), (35, 47, 71))
            bg.paste(fr, (0, 0), fr)
            dr = ImageDraw.Draw(bg)
            dr.rectangle([0, 0, 383, 383], outline=(0, 255, 255))
            dr.text((6, 6), str(i + 1), fill=(255, 255, 0))
            sheet.paste(bg, ((i % 4) * 384, (i // 4) * 384))
        sheet.save(out / f"preview-{name}.png")
    # GIF combined 140ms/frame
    gif_frames = []
    for fr in combined:
        bg = Image.new("RGB", (384, 384), (35, 47, 71))
        bg.paste(fr, (0, 0), fr)
        gif_frames.append(bg)
    gif_frames[0].save(out / "tide-attack-combined.gif", save_all=True, append_images=gif_frames[1:], duration=70, loop=0)
    (out / "qc.json").write_text(json.dumps(dict(scale=SCALE, baseline=BASELINE, frames=qc), ensure_ascii=False, indent=2))
    print(json.dumps(qc, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
