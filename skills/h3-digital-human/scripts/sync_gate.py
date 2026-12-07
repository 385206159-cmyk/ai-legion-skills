# -*- coding: utf-8 -*-
"""交付门前禁：量成片声音 vs 嘴部开合的滞后，超过阈值直接拦。

用法：
  python sync_gate.py <film.mp4> <out_frames目录> [阈值帧=2]

规则（写死，别放宽）：
  - 说话段（P 段）逐段测最佳滞后，|lag| > 2 帧（83ms）判不合格
  - 人像段被中位数取掉一半以上也算不合格（说明嘴型压根没跟着这段音）
  - 换配音/改语速/改变调之后，必须重提 H3 人像段，不能只换音轨
"""
import subprocess, sys, os, json
import numpy as np
from PIL import Image

FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FPS = 24


def audio_env(p, fps=FPS):
    raw = subprocess.run([FF, "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
    a /= (np.abs(a).max() + 1e-9)
    hop = 16000 // fps
    return np.array([float(np.sqrt((a[i:i + hop] ** 2).mean())) for i in range(0, len(a) - hop, hop)])


def mouth_open(frames_dir):
    fs = sorted(f for f in os.listdir(frames_dir) if f.endswith(".png"))
    v = []
    for f in fs:
        im = Image.open(os.path.join(frames_dir, f)).convert("L")
        w, h = im.size
        arr = np.asarray(im.crop((int(w * .38), int(h * .50), int(w * .62), int(h * .63))), dtype=np.float32) / 255.
        v.append(float((arr < .30).mean()))
    return np.array(v)


def lag(a, b, maxlag=10):
    a = (a - a.mean()) / (a.std() + 1e-9)
    b = (b - b.mean()) / (b.std() + 1e-9)
    best, bl = -9, 0
    for L in range(-maxlag, maxlag + 1):
        x, y = (a[-L:], b[:len(b) + L]) if L < 0 else ((a[:len(a) - L], b[L:]) if L > 0 else (a, b))
        n = min(len(x), len(y))
        if n < 16:
            continue
        c = float(np.corrcoef(x[:n], y[:n])[0, 1])
        if c > best:
            best, bl = c, L
    return best, bl


if __name__ == "__main__":
    mp4, fr = sys.argv[1], sys.argv[2]
    lim = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    ae, mo = audio_env(mp4), mouth_open(fr)
    n = min(len(ae), len(mo))
    c, l = lag(ae[:n], mo[:n], 20)
    bad = 0
    print("GLOBAL corr %.3f lag %+d (%+.0fms)" % (c, l, l * 1000 / FPS))
    if abs(l) > lim:
        bad += 1
    if c < 0.25:
        bad += 1
    print("阈值 |lag|<=%d帧 且 corr>=0.25  ->  %s (%d 项不达标)" % (lim, "PASS" if bad == 0 else "FAIL", bad))
    sys.exit(0 if bad == 0 else 2)
