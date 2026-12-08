# -*- coding: utf-8 -*-
"""
数字人帧序列后处理：轨迹稳定(去抖) + 光流去闪(去纹理沸腾) + 无逐帧锐化放大到 1080
用法：
  python stabilize_deflicker.py --src <raw帧目录> --out <输出目录> --stab 1 --deflick 1 --final 1080
"""
import os, sys, glob, json, argparse
import numpy as np, cv2
from scipy.ndimage import gaussian_filter1d


def load_frames(d, ext=("*.jpg", "*.png")):
    fs = []
    for e in ext:
        fs += glob.glob(os.path.join(d, e))
    fs = sorted(set(fs))
    out = []
    for f in fs:
        im = cv2.imread(f, cv2.IMREAD_COLOR)
        if im is not None:
            out.append(im)
    return out


def affine_chain(gray):
    """返回每帧到第0帧的累积 3x3 变换（用 LK + 部分仿射）"""
    lk = dict(winSize=(21, 21), maxLevel=3,
              criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01))
    M = [np.eye(3, dtype=np.float64)]
    pts = cv2.goodFeaturesToTrack(gray[0], maxCorners=500, qualityLevel=0.02, minDistance=10)
    for i in range(len(gray) - 1):
        nxt, st, _ = cv2.calcOpticalFlowPyrLK(gray[i], gray[i + 1], pts, None, **lk)
        good = st.reshape(-1) == 1
        if good.sum() < 25:
            M.append(M[-1].copy())
            pts = cv2.goodFeaturesToTrack(gray[i + 1], maxCorners=500, qualityLevel=0.02, minDistance=10)
            continue
        A, _ = cv2.estimateAffinePartial2D(pts[good], nxt[good], method=cv2.LMEDS)
        if A is None:
            M.append(M[-1].copy())
        else:
            H = np.vstack([A, [0, 0, 1]])
            M.append(H @ M[-1])
        pts = nxt[good].reshape(-1, 1, 2)
        if len(pts) < 40:
            pts = cv2.goodFeaturesToTrack(gray[i + 1], maxCorners=500, qualityLevel=0.02, minDistance=10)
    return np.array(M)


def smooth_traj(M, win=11, protect=1.0):
    """把累积轨迹做低通，返回每帧的补偿变换（原始 ∘ 补偿 = 平滑）"""
    t = np.arange(len(M))
    tx, ty, sc, rot = M[:, 0, 2], M[:, 1, 2], np.hypot(M[:, 0, 0], M[:, 1, 0]), np.arctan2(M[:, 1, 0], M[:, 0, 0])
    sx = gaussian_filter1d(tx, win); sy = gaussian_filter1d(ty, win)
    ssc = gaussian_filter1d(sc, win); srot = gaussian_filter1d(rot, win)
    comp = []
    for i in range(len(M)):
        # 把原始反变换后、按平滑位姿重新放回去：C = S * inv(M)
        S = np.array([[ssc[i] * np.cos(srot[i]), -ssc[i] * np.sin(srot[i]), sx[i]],
                      [ssc[i] * np.sin(srot[i]), ssc[i] * np.cos(srot[i]), sy[i]],
                      [0, 0, 1]])
        C = S @ np.linalg.inv(M[i])
        comp.append(C[:2])
    return comp


def warp(img, A, out_size=None):
    if out_size is None:
        out_size = (img.shape[1], img.shape[0])
    return cv2.warpAffine(img, A, out_size, flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP,
                          borderMode=cv2.BORDER_REFLECT)


def deflicker(frames, thr=8.0, strength=0.85):
    """运动补偿时域平滑：只有邻帧对齐后差异小的像素才被平均（差异大=真动作，保留）"""
    out = []
    n = len(frames)
    f32 = [f.astype(np.float32) for f in frames]
    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
    p = dict(pyr_scale=0.5, levels=3, winsize=15, iterations=3, poly_n=5, poly_sigma=1.2, flags=0)
    for i in range(n):
        if i == 0 or i == n - 1:
            out.append(frames[i]); continue
        # 前向：i -> i-1 的流，把 i-1 拉到 i
        f_back = cv2.calcOpticalFlowFarneback(grays[i], grays[i - 1], None, **p)
        f_fwd = cv2.calcOpticalFlowFarneback(grays[i], grays[i + 1], None, **p)
        h, w = grays[i].shape
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
        prev = cv2.remap(f32[i - 1], xs + f_back[..., 0], ys + f_back[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        nxt = cv2.remap(f32[i + 1], xs + f_fwd[..., 0], ys + f_fwd[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        d1 = np.abs(f32[i] - prev).mean(2)
        d2 = np.abs(f32[i] - nxt).mean(2)
        delta = np.maximum(d1, d2)[..., None]
        wgt = strength / (1.0 + (delta / thr) ** 2)
        out.append(np.clip((1 - wgt) * f32[i] + wgt * (prev + nxt) / 2, 0, 255).astype(np.uint8))
    return out


def unsharp(img, amount=0.25, sigma=1.0):
    blur = cv2.GaussianBlur(img, (0, 0), sigma)
    return cv2.addWeighted(img, 1 + amount, blur, -amount, 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stab", type=int, default=1)
    ap.add_argument("--deflick", type=int, default=1)
    ap.add_argument("--final", type=int, default=1080)
    ap.add_argument("--sharpen", type=float, default=0.25)
    ap.add_argument("--adaptive", type=int, default=0, help="按帧把锐度归一到中位数（治'忽清忽糊'）")
    ap.add_argument("--thr", type=float, default=8.0)
    ap.add_argument("--strength", type=float, default=0.85)
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    fr = load_frames(a.src)
    if len(fr) < 3:
        print(json.dumps({"ok": False, "err": "frames<3"})); return
    gray = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in fr]

    if a.stab:
        M = affine_chain(gray)
        comp = smooth_traj(M, win=11)
        fr = [warp(f, comp[i]) for i, f in enumerate(fr)]
        gray = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in fr]

    if a.deflick:
        fr = deflicker(fr, thr=a.thr, strength=a.strength)

    # 放大
    if a.final:
        fr = [cv2.resize(f, (a.final, int(f.shape[0] * a.final / f.shape[1])), interpolation=cv2.INTER_LANCZOS4)
              if f.shape[1] != a.final else f for f in fr]

    # 锐化：固定量 or 逐帧归一（后者抹掉"忽清忽糊"的闪烁，是 V0 抖动的主因）
    if a.adaptive:
        lap = []
        for f in fr:
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            h, w = g.shape
            ro = g[int(h*0.12):int(h*0.55), int(w*0.30):int(w*0.70)]
            lap.append(float(cv2.Laplacian(ro, cv2.CV_64F).var()))
        target = float(np.median(lap))
        for i, f in enumerate(fr):
            amt = a.sharpen * np.clip(target / max(lap[i], 1e-3), 0.4, 2.0) ** 0.6
            fr[i] = unsharp(f, float(np.clip(amt, 0.05, 0.9)), 1.0)
    elif a.sharpen:
        fr = [unsharp(f, a.sharpen, 1.0) for f in fr]

    for i, f in enumerate(fr):
        cv2.imwrite(os.path.join(a.out, "%04d.jpg" % i), f, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(json.dumps({"ok": True, "n": len(fr), "out": a.out,
                      "stab": a.stab, "deflick": a.deflick, "sharpen": a.sharpen, "size": a.final}, ensure_ascii=False))


if __name__ == "__main__":
    main()
