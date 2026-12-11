# -*- coding: utf-8 -*-
"""量 002 两段 H3 人像的视觉/语音滞后（起声点法 + 互相关法双测）。
输出 work2/lag.json: {"hook": N, "end": M}  N>0 表示嘴比声晚 N 帧（画面要前移 N 帧）
"""
import os, subprocess, json
import numpy as np

FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
WK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work2")


def frames(p, size=768):
    raw = subprocess.run([FF, "-v", "error", "-i", p, "-vf", f"scale={size}:{size}",
                          "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    n = len(raw) // (size * size)
    return np.frombuffer(raw[:n * size * size], np.uint8).reshape(n, size, size).astype(np.float32)


def audio_env(p, fps=24, sr=16000):
    raw = subprocess.run([FF, "-v", "error", "-i", p, "-ac", "1", "-ar", str(sr),
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    hop = sr // fps
    n = len(x) // hop
    return np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-9)


def mouth(f):
    h, w = f.shape[1:]
    reg = f[:, int(h * 0.55):int(h * 0.75), int(w * 0.36):int(w * 0.64)]
    return np.abs(np.diff(reg, axis=0)).mean(axis=(1, 2))


def onset(s, frac=0.12):
    thr = s.min() + (s.max() - s.min()) * frac
    for i in range(len(s) - 2):
        if s[i] > thr and s[i + 1] > thr:
            return i
    return 0


def xcorr_lag(a, b, maxlag=12):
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
    return bl, best


res = {}
for clip, ref, key in [("hook.mp4", "hook_ch.wav", "hook"), ("end.mp4", "end_ch.wav", "end")]:
    mv = mouth(frames(os.path.join(WK, clip)))
    ae = audio_env(os.path.join(WK, ref))
    om, oa = onset(mv), onset(ae)
    L, c = xcorr_lag(mv, ae)
    res[key] = int(max(0, oa - om))
    print(f"{key}: 嘴动起帧={om} 语音起帧={oa} 起声点滞后={oa-om}帧 | 互相关最优点 lag={L} corr={c:.3f}")
json.dump(res, open(os.path.join(WK, "lag.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("lag.json", res)
