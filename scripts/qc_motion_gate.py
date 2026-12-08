# -*- coding: utf-8 -*-
"""
数字人/口播片「像不像真人」机检门禁（抖动、闪烁、帧率顿挫）

用法：
  python qc_motion_gate.py --frames <成片帧目录> [--fps 24]
  python qc_motion_gate.py --video <成片.mp4> --frames <抽出来的帧目录>

判据（来自 2026-12 实测基线，任一不过即不许交付）：
  1. 重复帧率 dup_pct        ≤ 3%     （24fps 素材塞 30fps 时间轴 → 19% 重复，肉眼就是顿挫）
  2. 锐度波动 sharp_cv_pct   ≤ 12%    （逐帧 unsharp 0.55 会把 6% 放大到 24%，脸上"忽清忽糊"）
  3. 纹理沸腾 boil_center    ≤ 8.0    （相邻帧结构相关；超过 8 灰阶就是每帧重塑皮肤）
  4. 头部高频位移 resid_dy   ≤ 7px    （去线性趋势后的上下摆动幅度，1080 下 >7px 像在点穴）
  5. 帧间梯度相关 corr_mean  ≥ 0.45
"""
import os, sys, glob, json, argparse
import numpy as np, cv2


def load(d, limit=200):
    fs = sorted(glob.glob(os.path.join(d, "*.jpg")) + glob.glob(os.path.join(d, "*.png")))
    out = []
    for f in fs[:limit]:
        im = cv2.imread(f, cv2.IMREAD_COLOR)
        if im is not None:
            out.append(im)
    return out


def metrics(fr):
    g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in fr]
    h, w = g[0].shape

    # 1) 重复帧
    diffs = [float(np.mean(np.abs(g[i + 1].astype(np.int16) - g[i].astype(np.int16)))) for i in range(len(g) - 1)]
    dup = float(np.mean(np.array(diffs) < 0.35)) if diffs else 0.0

    # 2) 锐度波动（人脸 ROI）
    lap = [float(cv2.Laplacian(g[i][int(h * .12):int(h * .55), int(w * .30):int(w * .70)], cv2.CV_64F).var())
           for i in range(len(g))]
    lap = np.array(lap)
    sharp_cv = float(lap.std() / max(lap.mean(), 1e-6) * 100)

    # 3) 纹理沸腾
    stack = np.stack([x.astype(np.float32) for x in g[:min(60, len(g))]], 0)
    boil = float(stack.std(0)[int(h * .15):int(h * .85), int(w * .25):int(w * .75)].mean())

    # 4) 头部高频位移（第一帧人脸块模板匹配）
    tpl = g[0][int(h * .12):int(h * .55), int(w * .30):int(w * .70)]
    dx, dy = [], []
    for x in g:
        r = cv2.matchTemplate(x, tpl, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        dx.append(loc[0] - int(w * .30)); dy.append(loc[1] - int(h * .12))
    dy = np.array(dy, float); t = np.arange(len(dy))
    resid_dy = float((dy - np.polyval(np.polyfit(t, dy, 1), t)).std())

    # 5) 帧间梯度相关
    corrs = []
    for i in range(len(g) - 1):
        a = cv2.Sobel(g[i], cv2.CV_32F, 1, 1, ksize=3); b = cv2.Sobel(g[i + 1], cv2.CV_32F, 1, 1, ksize=3)
        a -= a.mean(); b -= b.mean()
        d = np.sqrt((a * a).sum()) * np.sqrt((b * b).sum())
        corrs.append(float((a * b).sum() / d) if d > 1e-9 else 0.0)
    return {
        "dup_pct": round(dup * 100, 2),
        "sharp_cv_pct": round(sharp_cv, 2),
        "boil_center": round(boil, 2),
        "resid_dy_px": round(resid_dy, 2),
        "corr_mean": round(float(np.mean(corrs)), 4),
    }


TH = {"dup_pct": (3.0, "<="), "sharp_cv_pct": (12.0, "<="),
      "boil_center": (8.0, "<="), "resid_dy_px": (7.0, "<="), "corr_mean": (0.45, ">=")}


def judge(m):
    fails = []
    for k, (lim, op) in TH.items():
        v = m[k]
        bad = (v > lim) if op == "<=" else (v < lim)
        if bad:
            fails.append("%s=%s（阈值 %s %s）" % (k, v, op, lim))
    return fails


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    a = ap.parse_args()
    fr = load(a.frames)
    if len(fr) < 8:
        print(json.dumps({"ok": False, "err": "frames<8", "n": len(fr)})); sys.exit(1)
    m = metrics(fr)
    fails = judge(m)
    res = {"ok": not fails, "n": len(fr), "metrics": m, "fails": fails}
    print(json.dumps(res, ensure_ascii=False, indent=1))
    sys.exit(0 if not fails else 2)


if __name__ == "__main__":
    main()
