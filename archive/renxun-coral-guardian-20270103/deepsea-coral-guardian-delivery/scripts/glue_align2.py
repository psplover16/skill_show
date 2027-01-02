#!/usr/bin/env python3
"""非ASF膠水 align2（人勳裁示）：scale_frames.py 之後、glue_pack.py 之前執行。
平移 scaled/<set>/frames/*.png：本體16格均一(dx,dy)、特效各格中心對齊同一座標。
參數/量測見 pack_helpers.ALIGN2 與 COMPARE.md align2 段。重跑前須先還原
scaled/*-pre-align2（本腳本不冪等，平移會疊加）。"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
BASE = Path(__file__).resolve().parent.parent / 'source'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pack_helpers as P

for name in ["skill", "skill-effect", "racial", "racial-effect", "attack-effect"]:
    for i in range(1, 17):
        path = BASE.parent / "atlas" / "scaled" / name / "frames" / f"f{i:02d}.png"
        cell = np.asarray(Image.open(path).convert("RGBA")).astype(np.float32)
        dx, dy = P.align2_shift(name, i - 1, cell, "asf")
        if dx or dy:
            cell, cropped = P.shift_cell(cell, dx, dy)
            P.to_img(cell).save(path)
            print(f"align2 asf {name} f{i:02d} shift=({dx},{dy}) cropped_px={cropped}")
print("glue_align2 done")
