# -*- coding: utf-8 -*-
"""给《698》整片垫一层极低的现场底噪 + 若有若无的低频氛围，压掉"无声空白"的塑料感。

人声不动，只叠 bed：房间底噪 -34dBFS 左右，低频氛围随时间缓入缓出；整轨不吃人声动态。
"""
import os
import numpy as np
import soundfile as sf

SR = 48000
B = r"F:\cc\products\_dsh_home\out\duanju_s1\film"
import sys
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(B, "master2.wav")
dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(B, "master3.wav")

vo, sr = sf.read(src, dtype="float32")
assert sr == SR
n = len(vo)
t = np.arange(n) / SR
rng = np.random.default_rng(20261208)

# 1) 房间底噪：布朗噪声 + 一阶低通，做得像"有人待着的屋子"
white = rng.normal(0, 1, n)
brown = np.cumsum(white)
brown -= brown.mean()
brown /= (np.abs(brown).max() + 1e-9)
k = 0.02
lp = np.zeros(n)
acc = 0.0
for i in range(n):
    acc = acc * (1 - k) + brown[i] * k
    lp[i] = acc
lp -= lp.mean()
lp /= (np.abs(lp).max() + 1e-9)
lp = lp.astype(np.float32) * 10 ** (-27 / 20)

# 2) 低频氛围：55Hz + 82.5Hz，极缓呼吸，片子两头淡入淡出
env = 0.5 - 0.5 * np.cos(2 * np.pi * 0.06 * t)
drone = (np.sin(2 * np.pi * 55 * t) * 0.65 + np.sin(2 * np.pi * 82.5 * t) * 0.35) * env
drone = drone.astype(np.float32) * 10 ** (-29 / 20)
fade = np.minimum(1.0, np.minimum(t / 1.2, (t[-1] - t) / 1.2))
drone *= fade

bed = lp + drone
mix = vo + bed
peak = np.abs(mix).max()
if peak > 0.985:
    mix = mix / peak * 0.985
sf.write(dst, mix, SR)
print("bed done", len(mix) / SR, "s  rms_vo=%.1f dB bed=%.1f dB" % (
    20 * np.log10(np.sqrt((vo ** 2).mean()) + 1e-9),
    20 * np.log10(np.sqrt((bed ** 2).mean()) + 1e-9)))


