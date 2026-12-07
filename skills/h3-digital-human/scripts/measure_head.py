# -*- coding: utf-8 -*-
"""量头部动作（通用版）：给定一个帧目录，以首帧头部区域为模板做 matchTemplate，
得到逐帧位移占脸宽的百分比。判定口径：横移/纵移 ≤ 6% 才算"镜头锁死"。

用法（必须用 ComfyUI 的 .venv python，py311 的 cv2 5.x 缺 CascadeClassifier）：
  & $vpy measure_head.py --frames <帧目录>

与 head_motion.py 的区别：那个写死了 F:\\tmp\\mt\\ind\\mx 的 p1~p8 结构，
本脚本只吃一个目录，任何单镜都能量。
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
import cv2


def measure(frames, tpl_box=(0.30, 0.18, 0.70, 0.58), min_score=0.45, min_keep=8):
    files = sorted(glob.glob(os.path.join(frames, "*.png")))
    if len(files) < 3:
        return None
    base = cv2.imread(files[0], cv2.IMREAD_GRAYSCALE)
    h, w = base.shape
    tx0, tx1 = int(w * tpl_box[0]), int(w * tpl_box[2])
    ty0, ty1 = int(h * tpl_box[1]), int(h * tpl_box[3])
    tpl = base[ty0:ty1, tx0:tx1]
    dxs, dys, sc = [], [], []
    for f in files[1:]:
        img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
        r = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        dxs.append(loc[0] - tx0)
        dys.append(loc[1] - ty0)
        sc.append(mx)
    dxs = np.array(dxs, float)
    dys = np.array(dys, float)
    s = np.array(sc)
    keep = s > min_score
    if keep.sum() < min_keep:
        return None
    dx, dy = dxs[keep], dys[keep]
    fw = tx1 - tx0
    return dict(
        n=int(keep.sum()),
        dx_px=float(np.ptp(dx)), dy_px=float(np.ptp(dy)),
        dx_pct=float(np.ptp(dx) / fw * 100), dy_pct=float(np.ptp(dy) / fw * 100),
        jitter_px=float(np.abs(np.diff(dx)).mean() + np.abs(np.diff(dy)).mean()),
        score=float(s.mean()),
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    ap.add_argument("--json-out", default="")
    a = ap.parse_args()
    m = measure(a.frames)
    if not m:
        print("匹配失败（帧太少或头部区域无纹理）")
        return 1
    print("n=%d 横移 %.1fpx(脸宽 %.2f%%) 纵移 %.1fpx(脸宽 %.2f%%) 帧间抖 %.2fpx 匹配%.2f"
          % (m["n"], m["dx_px"], m["dx_pct"], m["dy_px"], m["dy_pct"], m["jitter_px"], m["score"]))
    ok = m["dx_pct"] <= 6.0 and m["dy_pct"] <= 6.0
    print("GATE", "PASS" if ok else "FAIL(>6%)——换种子重出")
    if a.json_out:
        json.dump(m, open(a.json_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
