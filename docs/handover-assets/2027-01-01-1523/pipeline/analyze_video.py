#!/usr/bin/env python3
"""Extract frames, key magenta, lag autocorrelation period + bbox stats.
Usage: analyze_video.py <mp4> <workdir>"""
import pathlib, subprocess, sys
import numpy as np
from PIL import Image

mp4, work = sys.argv[1], pathlib.Path(sys.argv[2])
frames_dir = work / "frames"; frames_dir.mkdir(parents=True, exist_ok=True)
if not list(frames_dir.glob("f*.png")):
    subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, str(frames_dir / "f%03d.png")], check=True)
files = sorted(frames_dir.glob("f*.png"))
print("frames", len(files))

def key(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    score = np.minimum(r, b) - g
    alpha = np.clip((95.0 - score) / 65.0, 0, 1) * 255.0
    excess = np.maximum(score, 0)
    out = np.dstack([np.clip(r - excess, 0, 255), g, np.clip(b - excess, 0, 255), alpha])
    return out.astype(np.uint8)

arrs, small, bboxes = [], [], []
for f in files:
    k = key(Image.open(f))
    arrs.append(k)
    alpha = k[:, :, 3] > 40
    ys, xs = np.where(alpha)
    bboxes.append((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))
    s = np.asarray(Image.fromarray(k).resize((96, 96))).astype(np.float32)
    small.append(s[:, :, :3] * (s[:, :, 3:4] / 255.0))
small = np.array(small)
n = len(files)
print("bbox x range", min(b[0] for b in bboxes), max(b[2] for b in bboxes),
      "y", min(b[1] for b in bboxes), max(b[3] for b in bboxes),
      "w max", max(b[2] - b[0] for b in bboxes), "h max", max(b[3] - b[1] for b in bboxes))
# lag autocorrelation (mean abs diff) for lags 8..64
diffs = []
for lag in range(8, min(65, n - 8)):
    d = np.abs(small[lag:] - small[:-lag]).mean()
    diffs.append((float(d), lag))
diffs.sort()
print("best lags", [(lag, round(d, 2)) for d, lag in diffs[:10]])
# adjacent diffs
adj = [float(np.abs(small[i + 1] - small[i]).mean()) for i in range(n - 1)]
print("adj diff min/med/max", round(min(adj), 2), round(float(np.median(adj)), 2), round(max(adj), 2))
np.save(work / "small.npy", small)
import json
json.dump({"bboxes": bboxes, "best_lags": diffs[:10], "adj": adj}, open(work / "analyze.json", "w"))
