# -*- coding: utf-8 -*-
"""生成 30s 无版权节奏轨（120BPM）：kick / hat / bass pad / riser。

为什么自己合成：项目不带音乐，作者要求不得私自使用无授权歌曲。
这段轨是纯合成（正弦+噪声+包络），无任何第三方素材，可商用。
"""
import numpy as np
import wave
import struct
import sys

SR = 48000
BPM = 120
BEAT = 60.0 / BPM          # 0.5s
TOTAL = 30.0
N = int(SR * TOTAL)
buf = np.zeros(N, dtype=np.float64)


def add(sig, at, gain=1.0):
    i = int(at * SR)
    if i >= N:
        return
    m = min(len(sig), N - i)
    buf[i:i + m] += sig[:m] * gain


def kick(dur=0.26):
    t = np.arange(int(SR * dur)) / SR
    f = 110 * np.exp(-t * 26) + 46
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.exp(-t * 13)
    return np.sin(ph) * env


def hat(dur=0.055):
    t = np.arange(int(SR * dur)) / SR
    rng = np.random.default_rng(7)
    n = rng.standard_normal(len(t))
    n = np.diff(np.concatenate([[0], n]))          # 粗高通，去掉低频
    return n * np.exp(-t * 70) * 0.32


def sub_note(freq, dur):
    t = np.arange(int(SR * dur)) / SR
    env = np.minimum(1, t / 0.02) * np.exp(-t * 1.6)
    return (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 2 * t)) * env


def riser(dur=0.9):
    t = np.arange(int(SR * dur)) / SR
    rng = np.random.default_rng(11)
    n = rng.standard_normal(len(t))
    # 极简带通：一阶差分 + 平滑
    n = np.diff(np.concatenate([[0], n]))
    k = np.ones(24) / 24
    n = np.convolve(n, k, mode="same")
    env = (t / dur) ** 2.4
    return n * env * 0.55


# ── 打击：每拍 kick（第 0 拍起），8 分音符 hat ──
beats = int(TOTAL / BEAT)
for b in range(beats):
    t = b * BEAT
    # 14–22s 是全开段，kick 加倍（八分）
    heavy = 14.0 <= t < 22.0
    add(kick(), t, 0.92)
    if heavy:
        add(kick(0.18), t + BEAT / 2, 0.55)
    # hat：8s 之后进，22s 之后减半
    if t >= 8.0:
        add(hat(), t, 0.5)
        add(hat(), t + BEAT / 2, 0.34)
    if heavy:
        add(hat(0.04), t + BEAT / 4, 0.22)
        add(hat(0.04), t + BEAT * 3 / 4, 0.22)

# ── 低音垫：按小节走根音，14s 起加重 ──
roots = [55.0, 55.0, 65.41, 55.0, 49.0, 55.0, 65.41, 73.42]
bars = int(TOTAL / 2.0)
for i in range(bars):
    t = i * 2.0
    f = roots[i % len(roots)]
    g = 0.30 if t < 8 else (0.42 if t < 22 else 0.26)
    add(sub_note(f, 2.0), t, g)

# ── 转场 riser：7.4–8.0、13.4–14.0、21.4–22.0、26.6–27.4 ──
for t0, d in [(7.4, 0.6), (13.4, 0.6), (21.4, 0.6), (26.6, 0.8)]:
    add(riser(d), t0, 0.5)

# ── 尾部收干净：最后 1.2s 淡出 ──
tail = int(SR * 1.2)
buf[-tail:] *= np.linspace(1, 0, tail) ** 1.5

# 归一化到 -1.5dBFS 峰值
peak = np.max(np.abs(buf))
buf = buf / peak * 0.84
# 软限幅，防削顶
buf = np.tanh(buf * 1.05) * 0.92

out = sys.argv[1] if len(sys.argv) > 1 else "bed.wav"
with wave.open(out, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x)) * 32767)) for x in buf))
print(f"{out}  {TOTAL}s  {BPM}BPM  peak={np.max(np.abs(buf)):.3f}")
