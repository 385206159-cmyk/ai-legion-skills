#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
check_head.py —— 头动量测门禁（移植自 h3-digital-human/scripts/head_motion.py，源 commit 3a908f9 @legion4）

原版只吃「抽好的 png 序列 + 写死 ROOT」；本版直接吃 mp4，抽帧到临时目录后同法量测，
供 geo-drama-pipeline 在提交/收购素材后逐段过闸。

判据（与 legion4 的 6% 脸宽门禁一致）：
    dx_pct > 6  或  dy_pct > 6  -> FAIL（头动了，人物会飘出机位）
    jitter > 2.5 px              -> WARN（帧间抖，多半是 H3 去抖参数没调好）

用法：
    python check_head.py <mp4> [--fps 8] [--width 384] [--json out.json]
退出码：0=PASS/WARN，1=FAIL，2=读不了
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

import cv2
import numpy as np

FFMPEG = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
THRESH_PCT = 6.0
THRESH_JITTER = 2.5
# cv2.imread 在 Windows 上读不了含中文的路径（%TEMP% 常落在「李宜晋」下），统一用 imdecode
TMPROOT = r"F:\cc\products\_work\drama\_head_tmp"


def imread_gray(path):
    buf = np.fromfile(path, dtype=np.uint8)
    if buf.size == 0:
        return None
    return cv2.imdecode(buf, cv2.IMREAD_GRAYSCALE)


def extract(mp4, fps, width, outdir):
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", mp4,
           "-vf", "fps=%d,scale=%d:-2" % (fps, width), os.path.join(outdir, "%04d.png")]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if p.returncode != 0:
        sys.stderr.write("抽帧失败: %s\n" % (p.stderr or "")[:400])
        return 0
    return len(glob.glob(os.path.join(outdir, "*.png")))


def measure(frames):
    base = imread_gray(frames[0])
    if base is None:
        return None
    h, w = base.shape
    tx0, tx1 = int(w * .30), int(w * .70)
    ty0, ty1 = int(h * .18), int(h * .58)
    tpl = base[ty0:ty1, tx0:tx1]
    dxs, dys, scores = [], [], []
    for f in frames[1:]:
        img = imread_gray(f)
        r = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        dxs.append(loc[0] - tx0)
        dys.append(loc[1] - ty0)
        scores.append(mx)
    dxs, dys, sc = np.array(dxs, float), np.array(dys, float), np.array(scores)
    keep = sc > 0.45
    if keep.sum() < 6:
        return None
    dx, dy = dxs[keep], dys[keep]
    face_w = float(tx1 - tx0)
    return dict(frames=int(keep.sum()),
                dx_px=round(float(dx.max() - dx.min()), 2),
                dy_px=round(float(dy.max() - dy.min()), 2),
                dx_pct=round(float((dx.max() - dx.min()) / face_w * 100), 2),
                dy_pct=round(float((dy.max() - dy.min()) / face_w * 100), 2),
                jitter=round(float(np.abs(np.diff(dx)).mean() + np.abs(np.diff(dy)).mean()), 2),
                score=round(float(sc.mean()), 3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mp4")
    ap.add_argument("--fps", type=int, default=8)
    ap.add_argument("--width", type=int, default=384)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()

    if not os.path.exists(a.mp4):
        print("NOT FOUND: %s" % a.mp4)
        return 2

    os.makedirs(TMPROOT, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="head_", dir=TMPROOT)
    try:
        n = extract(a.mp4, a.fps, a.width, tmp)
        if n < 6:
            print("FAIL 抽帧不足（%d 帧），无法量测" % n)
            return 2
        frames = sorted(glob.glob(os.path.join(tmp, "*.png")))
        m = measure(frames)
        if not m:
            print("WARN 匹配可信帧不足，判不了（素材太糊或人脸不在上中部）")
            return 0
        m["file"] = os.path.basename(a.mp4)
        verdict = "PASS"
        if m["dx_pct"] > THRESH_PCT or m["dy_pct"] > THRESH_PCT:
            verdict = "FAIL"
        elif m["jitter"] > THRESH_JITTER:
            verdict = "WARN"
        m["verdict"] = verdict
        print("%s %s | 横移 %.1fpx(%.2f%%脸宽) 纵移 %.1fpx(%.2f%%脸宽) 帧间抖 %.2fpx 匹配%.2f" % (
            verdict, m["file"], m["dx_px"], m["dx_pct"], m["dy_px"], m["dy_pct"],
            m["jitter"], m["score"]))
        if a.json:
            with open(a.json, "w", encoding="utf-8") as f:
                json.dump(m, f, ensure_ascii=False, indent=1)
        return 1 if verdict == "FAIL" else 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())

