# -*- coding: utf-8 -*-
"""量头部动作：以首帧头部区域为模板做 matchTemplate，得到逐帧位移（无需任何模型下载）"""
import os, glob, sys, json
import numpy as np
import cv2

ROOT = r"F:\tmp\mt\ind\mx"
FID = sys.argv[1] if len(sys.argv) > 1 else "b02v2_mp_canyin"


def run(k):
    fr = sorted(glob.glob(os.path.join(ROOT, FID, "raw", "p%d" % k, "*.png")))
    if not fr:
        return None
    base = cv2.imread(fr[0], cv2.IMREAD_GRAYSCALE)
    h, w = base.shape
    # 头部模板：上中部，避开边缘
    tx0, tx1 = int(w * .30), int(w * .70)
    ty0, ty1 = int(h * .18), int(h * .58)
    tpl = base[ty0:ty1, tx0:tx1]
    if tpl.size < 100:
        return None
    dxs, dys, scores = [], [], []
    for f in fr[1:]:
        img = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
        r = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        dxs.append(loc[0] - tx0); dys.append(loc[1] - ty0); scores.append(mx)
    dxs = np.array(dxs, float); dys = np.array(dys, float); sc = np.array(scores)
    # 只保留匹配可信的帧
    keep = sc > 0.45
    if keep.sum() < 8:
        return None
    dx, dy = dxs[keep], dys[keep]
    face_w = tx1 - tx0
    return dict(n=int(keep.sum()),
                dx=float(dx.max() - dx.min()), dy=float(dy.max() - dy.min()),
                dx_pct=float((dx.max() - dx.min()) / face_w * 100),
                dy_pct=float((dy.max() - dy.min()) / face_w * 100),
                jitter=float(np.abs(np.diff(dx)).mean() + np.abs(np.diff(dy)).mean()),
                score=float(sc.mean()))


rows = []
for k in range(1, 9):
    m = run(k)
    if not m:
        print("p%d 匹配失败" % k); continue
    rows.append((k, m))
    print("p%d 横移 %.1fpx(脸宽%.1f%%) 纵移 %.1fpx(脸宽%.1f%%) 帧间抖 %.2fpx 匹配%.2f" % (
        k, m["dx"], m["dx_pct"], m["dy"], m["dy_pct"], m["jitter"], m["score"]))
if rows:
    print("AVG 横移 %.1f%% 纵移 %.1f%% 抖 %.2fpx" % (
        np.mean([r[1]["dx_pct"] for r in rows]), np.mean([r[1]["dy_pct"] for r in rows]),
        np.mean([r[1]["jitter"] for r in rows])))
    json.dump({str(k): m for k, m in rows}, open(os.path.join(ROOT, FID, "head_motion.json"), "w"),
              ensure_ascii=False, indent=1)
