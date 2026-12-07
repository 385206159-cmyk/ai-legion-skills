# -*- coding: utf-8 -*-
"""硬锁机位：逐帧求头部偏移，再用"固定取景窗"把每帧平移回来，输出近似零漂移的帧序列。

和 vidstab 的区别：vidstab 只压抖动（高频），压不住慢漂；这里是绝对补偿，
把每一帧的头部位置都钉回第 1 帧的位置。代价是四周裁掉 max(|dx|,|dy|) 的边，
再缩放回原尺寸（约 3% 放大，后面还要超分，看不出损失）。

用法：
  & $vpy lock_camera.py --in <帧目录> --out <输出帧目录> [--size 768]
"""
import argparse, glob, os, sys
import numpy as np
import cv2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", type=int, default=768)
    a = ap.parse_args()

    files = sorted(glob.glob(os.path.join(a.inp, "*.png")))
    if len(files) < 3:
        print("帧不足"); return 1
    os.makedirs(a.out, exist_ok=True)

    base = cv2.imread(files[0])
    h, w = base.shape[:2]
    g0 = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY)
    tx0, tx1 = int(w * .30), int(w * .70)
    ty0, ty1 = int(h * .18), int(h * .58)
    tpl = g0[ty0:ty1, tx0:tx1]

    dxs, dys = [], []
    for f in files:
        g = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2GRAY)
        r = cv2.matchTemplate(g, tpl, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        dxs.append(loc[0] - tx0)
        dys.append(loc[1] - ty0)
    dxs = np.array(dxs, int); dys = np.array(dys, int)
    print("原始漂移 横 %d..%d px 纵 %d..%d px" % (dxs.min(), dxs.max(), dys.min(), dys.max()))

    # 取景窗：正方形（禁止非等比裁切，会把脸横向压窄），四周各留 max 偏移
    pad_x = max(abs(dxs.min()), abs(dxs.max())) + 2
    pad_y = max(abs(dys.min()), abs(dys.max())) + 2
    side = min(w - 2 * pad_x, h - 2 * pad_y)
    print("取景窗 %dx%d 正方形（裁掉约 %.1f%%）" % (side, side, (1 - side / w) * 100))

    for f, dx, dy in zip(files, dxs, dys):
        img = cv2.imread(f)
        x0 = int((w - side) / 2) + dx
        y0 = int((h - side) / 2) + dy
        x0 = max(0, min(w - side, x0))
        y0 = max(0, min(h - side, y0))
        crop = img[y0:y0 + side, x0:x0 + side]
        out = cv2.resize(crop, (a.size, a.size), interpolation=cv2.INTER_LANCZOS4)
        cv2.imwrite(os.path.join(a.out, os.path.basename(f)), out, [cv2.IMWRITE_PNG_COMPRESSION, 3])
    print("done", len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
