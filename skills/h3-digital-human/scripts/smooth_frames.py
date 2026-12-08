# -*- coding: utf-8 -*-
"""时域平滑：把 H3 逐帧重绘造成的脸部微抖压下去（不动背景、不缩放，只做三帧加权）。

out_i = 0.22*prev + 0.56*cur + 0.22*next
只对人镜的 1080 方图序列做，背景是静止的，所以除了嘴唇几乎无损。
"""
import argparse, glob, os
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--frames", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()

fs = sorted(glob.glob(os.path.join(a.frames, "*.png")))
if not fs:
    raise SystemExit("no frames " + a.frames)
os.makedirs(a.out, exist_ok=True)

prev = None
cur = None
for i, p in enumerate(fs):
    nxt = np.asarray(Image.open(fs[i + 1]).convert("RGB"), dtype=np.float32) if i + 1 < len(fs) else None
    now = np.asarray(Image.open(p).convert("RGB"), dtype=np.float32)
    if prev is None:
        prev = now
    if nxt is None:
        nxt = now
    out = 0.22 * prev + 0.56 * now + 0.22 * nxt
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(
        os.path.join(a.out, "f_%04d.png" % (i + 1)))
    prev = now

print("smoothed", len(fs), a.out)
