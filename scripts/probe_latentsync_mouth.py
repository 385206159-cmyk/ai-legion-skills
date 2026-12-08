# -*- coding: utf-8 -*-
"""检测 LatentSync 成片里"嘴部是否真的在动"，以及全帧静止程度。"""
import os, glob, numpy as np, cv2, json, sys

d = sys.argv[1] if len(sys.argv) > 1 else r"F:\cc\products\_dsh_home\out\screen\ls_g01_frames"
files = sorted(glob.glob(os.path.join(d, "*.jpg")))
H = W = None
prev = None
prev_face = None
mouth_d = []
full_d = []
for f in files:
    im = cv2.imread(f)
    if im is None:
        continue
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    if H is None:
        H, W = g.shape
        # 下半脸大致区域（768 方图，人脸居中偏上）：嘴部约在 y 0.55H-0.80H, x 0.32W-0.68W
        fy0, fy1 = int(0.55 * H), int(0.82 * H)
        fx0, fx1 = int(0.30 * W), int(0.70 * W)
    face = g[fy0:fy1, fx0:fx1].astype(np.float32)
    if prev is not None:
        full_d.append(float(np.abs(g.astype(np.float32) - prev).mean()))
        mouth_d.append(float(np.abs(face - prev_face).mean()))
    prev = g
    prev_face = face

res = {
    "n": len(mouth_d) + 1,
    "mouth_mae_mean": round(float(np.mean(mouth_d)), 3),
    "mouth_mae_max": round(float(np.max(mouth_d)), 3),
    "mouth_active_frames": int(sum(1 for v in mouth_d if v > 1.0)),
    "full_mae_mean": round(float(np.mean(full_d)), 3),
    "full_mae_max": round(float(np.max(full_d)), 3),
    "roi": [fx0, fy0, fx1, fy1],
}
print(json.dumps(res, ensure_ascii=False, indent=1))
