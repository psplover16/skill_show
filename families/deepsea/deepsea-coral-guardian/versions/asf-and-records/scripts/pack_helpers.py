#!/usr/bin/env python3
"""Keying/alignment helpers extracted for ASF glue scripts.
Old per-frame normalization packer intentionally NOT included (deprecated by owner decision)."""
import ast
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = Path(__file__).resolve().parent.parent / 'source'
BASELINE_Y = 374
BG_GIF = (10, 31, 60)  # #0A1F3C
UNSHARP = dict(radius=2, percent=90, threshold=2)

# name -> (來源目錄, key 色, ms, 對齊方式)
# 對齊: ("body",) 高300/寬上限330/底374; ("death",) 寬320/高上限300/底374;
#       ("widths", [16個目標寬], (cx, cy)) bbox 寬逐格、中心對齊
SETS = {
    "idle":          ("frames/idle/source",        (0, 0, 255),   88,  ("body",)),
    "move-a":        ("frames/move-a/source",      (0, 0, 255),   70,  ("body",)),
    "attack":        ("frames/attack/source",      (0, 0, 255),   70,  ("body",)),
    "skill":         ("frames/skill/source",       (0, 0, 255),   105, ("body",)),
    "racial":        ("frames/racial/source",      (0, 0, 255),   105, ("body",)),
    "death":         ("frames/death/source",       (0, 0, 255),   140, ("death",)),
    # skill-effect 原規格中心(192,285)與寬度目標互斥（粒子高，高度被 cap 174、
    # 環寬剩 ~190 且進程亂序）；改 bbox 底對齊 y=372（環貼地面、近腳底 374），
    # 水平置中，高度上限 360（上邊距>=12）。
    "skill-effect":  ("effects/skill-effect/source",  (0, 0, 255), 105,
                      ("widths-bottom", [150, 200, 240, 270, 300, 300, 310, 325,
                                         330, 320, 305, 290, 270, 240, 200, 160], 372)),
    "racial-effect": ("effects/racial-effect/source", (255, 0, 255), 105,
                      ("widths", [64, 96, 128, 168, 210, 240, 268, 280,
                                  288, 288, 288, 280, 244, 204, 160, 88], (192, 192))),
    # attack-effect 對齊拳接觸點：f10 拳底中心量測 x=206（舊版），爆發中心對齊拳位、
    # 環底貼地面 y=374（widths-bottom 第4參數=cx）
    "attack-effect": ("effects/attack-effect/source", (0, 0, 255), 70,
                      ("widths-bottom", [130, 150, 160, 170, 180, 190, 200, 220,
                                  270, 325, 332, 322, 302, 282, 262, 242], 374, 206)),
}

M = "media-generation-coral-guardian-death-"
DEATH = [
    M + "f01-v2-0-1aa6eeaf-9c9a-4ff6-bf79-1efeef8fccdb.png",
    M + "f02-v2b-0-3da01b25-24a4-432c-85d5-7b65f5d66467.png",
    M + "f03-v2-0-b707f4d0-5aa8-4122-979d-cfc1910ca71b.png",
    M + "f04-0-f8e88e46-6ef4-4350-82d9-ac8109944d58.png",
    M + "f05-v3-0-2cad1f0e-aef8-49ab-857c-ed2831b62101.png",
    M + "f06-v3-0-aee5a00f-a442-4566-a57e-461afc22f7a1.png",
    M + "f07-v4-0-4cef9695-84a5-4aad-8873-d41f4009b444.png",
    M + "f08-0-a8c5dba9-a778-41b3-b54b-1a2a55e50eee.png",
    M + "f09-0-347c50bf-cbd8-499d-a17e-ce0c06d91589.png",
    M + "f10-0-d2e4c255-2158-43e1-acd0-53e360d185dd.png",
    M + "f11-0-d78607e7-2b9c-4db6-a5d4-4fc204dbf0d8.png",
    M + "f12-0-e39ea6d6-9754-402e-a227-436ad1c95dd5.png",
    M + "f13-v3-0-b7afe92e-489e-4ba5-90ae-527c7460fe15.png",
    M + "f14-0-93ab9e02-76ca-43dd-8070-3f6f9a93856e.png",
    M + "f15-v4-0-7183f47f-2b69-4ddd-a5aa-a9340fb4e15c.png",
    "f16-key.png",
]


def adopted_lists():
    """本體清單從 make_contacts_repair.py 的 ADOPTED 抽取（不執行其主體）。"""
    src = (Path(__file__).parent / "make_contacts_repair.py").read_text()
    tree = ast.parse(src)
    lists = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "ADOPTED":
            env = {"M": "media-generation-coral-guardian-"}
            lists = eval(compile(ast.Expression(node.value), "<adopted>", "eval"), env)
    lists["death"] = DEATH
    for name, fn in [("skill-effect", "effects/skill-effect/adopted.txt"),
                     ("attack-effect", "effects/attack-effect/adopted.txt"),
                     ("racial-effect", "effects/racial-effect/adopted-map.txt")]:
        rows = [ln.split() for ln in (BASE / fn).read_text().splitlines() if ln.strip()]
        lists[name] = [r[1] for r in sorted(rows)]
    for name, files in lists.items():
        assert len(files) == 16, (name, len(files))
    return lists


def key_out(path, key):
    """距離 key 色 -> alpha；unmix 去除邊緣 key 色溢出。回傳 float RGBA (H,W,4) 0..255。"""
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    k = np.array(key, dtype=np.float32)
    dist = np.sqrt(((im - k) ** 2).sum(axis=2))
    # 近 key 全透明、遠全不透明；藏青身體距藍 key ~170、粉珊瑚/青光更遠，不會被吃
    alpha = np.clip((dist - 28.0) / (105.0 - 28.0), 0.0, 1.0)
    if key == (255, 0, 255):
        # 泡泡內部是半透明透出洋紅底，距離法會判不透明殘留洋紅；
        # 改以洋紅 spill 量 min(R,B)-G 推 alpha（青白泡殼 spill<=0 不受影響）
        spill = np.minimum(im[..., 0], im[..., 2]) - im[..., 1]
        alpha = np.minimum(alpha, np.clip(1.0 - spill / 170.0, 0.0, 1.0))
    # unmix: observed = a*fg + (1-a)*key -> fg；只對半透明邊緣有實質作用
    a = np.maximum(alpha, 0.04)[..., None]
    fg = np.clip((im - (1.0 - alpha[..., None]) * k) / a, 0, 255)
    if key == (255, 0, 255):
        # unmix 後內部易偏綠，spill 區把色調拉回青：壓 R、抬 B（泡殼高光不受影響）
        spill = np.minimum(im[..., 0], im[..., 2]) - im[..., 1]
        m = spill > 10
        fg[..., 0] = np.where(m, np.minimum(fg[..., 0], 0.65 * fg[..., 1]), fg[..., 0])
        fg[..., 2] = np.where(m, np.maximum(fg[..., 2],
                                            np.minimum(255, 1.15 * fg[..., 1])), fg[..., 2])
    fg[alpha <= 0.004] = 0
    return np.dstack([fg, alpha * 255.0])


def alpha_bbox(rgba, thresh=24):
    ys, xs = np.where(rgba[..., 3] > thresh)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def resize_premult(rgba, size):
    """預乘 alpha Lanczos 縮放，避免邊緣色暈。rgba float32 0..255。"""
    a = rgba[..., 3:4] / 255.0
    prem = np.dstack([rgba[..., :3] * a, rgba[..., 3]])
    im = Image.fromarray(np.clip(prem, 0, 255).astype(np.uint8), "RGBA")
    im = im.resize(size, Image.LANCZOS)
    arr = np.asarray(im).astype(np.float32)
    aa = np.maximum(arr[..., 3:4] / 255.0, 1e-4)
    arr[..., :3] = np.clip(arr[..., :3] / aa, 0, 255)
    arr[arr[..., 3] <= 2, :3] = 0
    return arr


def sharpen(cell):
    """UnsharpMask r2/90%/t2 只作用 RGB、alpha 不變；透明區先以 alpha 加權模糊填色避免黑邊。"""
    a = cell[..., 3:4] / 255.0
    prem = np.dstack([cell[..., :3] * a, cell[..., 3]])
    blur = np.asarray(
        Image.fromarray(np.clip(prem, 0, 255).astype(np.uint8), "RGBA")
        .filter(ImageFilter.GaussianBlur(6))).astype(np.float32)
    ba = np.maximum(blur[..., 3:4] / 255.0, 1e-3)
    filled = np.where(a > 0.98, cell[..., :3], np.clip(blur[..., :3] / ba, 0, 255))
    rgb = Image.fromarray(np.clip(filled, 0, 255).astype(np.uint8), "RGB")
    rgb = rgb.filter(ImageFilter.UnsharpMask(**UNSHARP))
    out = np.dstack([np.asarray(rgb).astype(np.float32), cell[..., 3]])
    out[out[..., 3] <= 2, :3] = 0
    return out


# --- align2（人勳裁示 2027-01-02）：特效中心對齊 ---
# 原則：本體位移 16 格均一 (dx,dy)，Y 軸全程不變；特效各格中心同一座標。
# 量測（384 格）：skill 圓環 f08 中心 舊版(192,332)/ASF(192,335)，本體腳底374
#   -> 本體均一上移使腳落在圓心：舊 dy=-42、ASF dy=-39。
# racial 泡泡中心 舊版(192,192)/ASF(192,206)，本體 f09 bbox 中心 舊(192,239)/ASF(192,254)
#   -> 本體均一上移對齊球心：舊 dy=-47、ASF dy=-48，dx=0（bbox 中心 x 已同為192）。
# attack 特效爆發/裂紋盤中心目標 y=358（地面374上方、橢圓中心），x=拳接觸 舊206/ASF187；
#   各格中心目測量測值 ATTACK_FX_CENTER_Y，dy=358-該值（f10 環心295->+63，環底裁~11px、
#   裂紋尖裁~52px，地面透視可接受，QC 記錄裁切量）。
ATTACK_FX_CENTER_Y = [333, 333, 333, 333, 333, 333, 333, 328,
                      323, 295, 335, 330, 340, 340, 335, 330]
ALIGN2 = {
    "old": {"skill_body": (0, -42), "racial_body": (0, -47),
            "attack_fx": (206, 358), "skill_ring_bottom": 360,
            "bubble_center": (192, 192)},
    "asf": {"skill_body": (0, -39), "racial_body": (0, -48),
            "attack_fx": (187, 358), "skill_ring_bottom": 358,
            "bubble_center": (192, 206)},
}


def shift_cell(cell, dx, dy):
    """整格平移 (dx,dy)，超出格界裁掉。回傳 (新格, 裁切像素數 alpha>24)。"""
    out = np.zeros_like(cell)
    sx0, sy0 = max(0, -dx), max(0, -dy)
    dx0, dy0 = max(0, dx), max(0, dy)
    w = min(CELL - sx0, CELL - dx0)
    h = min(CELL - sy0, CELL - dy0)
    out[dy0:dy0 + h, dx0:dx0 + w] = cell[sy0:sy0 + h, sx0:sx0 + w]
    cropped = int((cell[..., 3] > 24).sum() - (out[..., 3] > 24).sum())
    return out, cropped


def ring_anchor(cell):
    """skill 特效圓環錨點：亮青像素最寬列的中心 x 與環底 y（寬>150 的最低列）。
    淡格（f15/f16）退回 bbox 底/中心。"""
    a = cell.astype(np.int32)
    m = (a[..., 3] > 100) & (a[..., 1] > 140) & (a[..., 2] > 140) & (a[..., 0] < 140)
    best = None
    bottom = None
    for y in range(CELL):
        xs = np.where(m[y])[0]
        if len(xs) and xs.max() - xs.min() > 150:
            bottom = y
            if best is None or xs.max() - xs.min() > best[0]:
                best = (xs.max() - xs.min(), (xs.min() + xs.max()) / 2)
    if best is None:
        bb = alpha_bbox(cell, 64)
        return (bb[0] + bb[2]) / 2, bb[3] - 1
    return best[1], bottom


def align2_shift(name, idx, cell, pack):
    """回傳該格 align2 平移 (dx,dy)；無調整回 (0,0)。pack='old'|'asf'。"""
    p = ALIGN2[pack]
    if name == "skill":
        return p["skill_body"]
    if name == "racial":
        return p["racial_body"]
    if name == "attack-effect":
        cx, cy = p["attack_fx"]
        bb = alpha_bbox(cell, 64)
        cur_cx = (bb[0] + bb[2]) / 2 if bb else CELL / 2
        return round(cx - cur_cx), cy - ATTACK_FX_CENTER_Y[idx]
    if name == "skill-effect":
        ax, ay = ring_anchor(cell)
        return round(CELL / 2 - ax), round(p["skill_ring_bottom"] - ay)
    if name == "racial-effect":
        bb = alpha_bbox(cell, 64)
        cx, cy = p["bubble_center"]
        return (round(cx - (bb[0] + bb[2]) / 2),
                round(cy - (bb[1] + bb[3]) / 2))
    return (0, 0)


def to_img(cell):
    return Image.fromarray(np.clip(cell, 0, 255).astype(np.uint8), "RGBA")


