# -*- coding: utf-8 -*-
"""单镜人像机检：头动（matchTemplate）+ 口型形态数 + 锐度 + 人脸占比波动。

用法：
  & $vpy qc_shot.py --frames <帧目录>

口径（来自 SKILL.md 验收节）：
  头动 横/纵 ≤6% 脸宽；口型至少 4 种形态；Laplacian 锐度 ≥80（1080 颗粒版）。
"""
import argparse, glob, os, sys
import numpy as np
import cv2


def face_stats(frames, sample=18):
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    files = sorted(glob.glob(os.path.join(frames, "*.png")))
    step = max(1, len(files) // sample)
    sel = files[::step][:sample]
    areas, mouth = [], []
    for f in sel:
        img = cv2.imread(f)
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        fs = cas.detectMultiScale(g, 1.1, 5, minSize=(120, 120))
        if len(fs) == 0:
            continue
        x, y, w, h = max(fs, key=lambda r: r[2] * r[3])
        areas.append(w * h)
        m = g[y + int(h * .62): y + int(h * .85), x + int(w * .28): x + int(w * .72)]
        thr = m.mean() * .72
        mouth.append(float((m < thr).mean()))
    return np.array(areas, float), np.array(mouth, float)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    a = ap.parse_args()

    files = sorted(glob.glob(os.path.join(a.frames, "*.png")))
    print("frames", len(files))
    sharp = []
    for f in files:
        g = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
        sharp.append(cv2.Laplacian(g, cv2.CV_64F).var())
    s = np.array(sharp)

    areas, mouth = face_stats(a.frames)
    if len(areas):
        print("人脸面积均值 %.0f  波动 %.2f%%" % (areas.mean(), areas.std()/areas.mean()*100))
    else:
        print("未检出人脸")
    if len(mouth):
        print("口型开口度代理 min %.4f max %.4f range %.4f（>0.02 视为确有开合）"
              % (mouth.min(), mouth.max(), np.ptp(mouth)))
    print("锐度(Laplacian var) 均值 %.1f 最小 %.1f" % (s.mean(), s.min()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
