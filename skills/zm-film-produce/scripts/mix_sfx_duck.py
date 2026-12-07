# -*- coding: utf-8 -*-
"""终版音频：音效对齐切点帧、音效加厚、同步点让音乐 duck。输出 mix2.wav / sfx2.wav。"""
import json
import os
import wave

import numpy as np

BASE = r'C:\Users\李宜晋\zm-work\zm-promo-freedom\films\youxin_ai_site'
SFX = os.path.join(BASE, 'audio', 'sfx')
OUT = os.path.join(BASE, 'video', 'public')
SR = 48000
FPS = 30

# 切点在 90/240/330/480/660/840 帧 → 3.000/8.000/11.000/16.000/22.000/28.000 s
# 音效提前 1 帧起手更自然：-1/30
CUTS = [90, 240, 330, 480, 660, 840]
LEAD = -1 / FPS


def read_wav(p):
    w = wave.open(p, 'rb')
    n, ch, sw = w.getnframes(), w.getnchannels(), w.getsampwidth()
    raw = w.readframes(n)
    w.close()
    x = np.frombuffer(raw, '<i2').astype(np.float32) / 32768
    return x.reshape(-1, ch).mean(1) if ch > 1 else x


def write(p, y):
    w = wave.open(p, 'wb')
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((y * 32767).astype('<i2').tobytes())
    w.close()


def t_of(frame):
    return frame / FPS + LEAD


CUES = [
    (0.10, 'fly_big.wav', 0.75, '片头推入', False),
    (t_of(90), 'fly_long.wav', 1.15, '钩子→痛点 甩切', True),
    (5.00, 'count_01.wav', 0.55, '痛点 02 点亮', False),
    (6.67, 'count_02.wav', 0.55, '痛点 03 点亮', False),
    (t_of(240), 'drop.wav', 1.25, '转折 不是你不努力', True),
    (t_of(330), 'fly_big.wav', 1.30, '官网窗飞入', True),
    (13.90, 'click.wav', 0.65, '官网滚动到位', False),
    (t_of(480), 'drop_s.wav', 1.20, '能力段开场', True),
    (17.00, 'count_03.wav', 0.60, '能力 01 点亮', False),
    (18.00, 'count_04.wav', 0.60, '能力 02 点亮', False),
    (19.00, 'count_05.wav', 0.65, '能力 03 点亮', False),
    (t_of(660), 'drop_s.wav', 1.20, '数字段开场', True),
    (23.25, 'end.wav', 0.50, '891 定住', False),
    (24.90, 'rise.wav', 0.40, '翻滚前铺垫', False),
    (26.55, 'drop.wav', 1.30, '10,775 定住', True),
    (t_of(840), 'drop.wav', 1.20, '落版品牌出现', True),
]

bed = read_wav(os.path.join(OUT, 'bed_norm.wav'))
n = len(bed)
sfx = np.zeros(n, np.float32)
for t, fn, gain, label, _ in CUES:
    x = read_wav(os.path.join(SFX, fn))
    i0 = max(0, int(t * SR))
    seg = x[: n - i0]
    if len(seg):
        sfx[i0:i0 + len(seg)] += seg * gain

# 同步点让音乐让开：±0.32s 内 BGM 压 5.5dB，用余弦形包络
duck = np.ones(n, np.float32)
dep = 10 ** (-5.5 / 20)
half = int(0.32 * SR)
ramp = int(0.10 * SR)
for t, fn, gain, label, sync in CUES:
    if not sync:
        continue
    c = int(t * SR)
    lo, hi = max(0, c - half), min(n, c + half)
    for i in range(lo, hi):
        d = abs(i - c)
        if d > half - ramp:
            k = (half - d) / ramp
        else:
            k = 1.0
        k = 0.5 - 0.5 * np.cos(np.pi * max(0.0, min(1.0, k)))
        duck[i] = min(duck[i], 1 - (1 - dep) * k)

raw = bed * duck + sfx
peak = float(np.abs(raw).max())
scale = 0.89 / peak if peak > 0.89 else 1.0
mix = raw * scale
write(os.path.join(OUT, 'mix2.wav'), mix)
write(os.path.join(OUT, 'sfx2.wav'), sfx * scale)

cues = {'音效': [
    {'时间': round(t, 3), '音效': fn, '画面': label, '同步点': sync, '增益': gain}
    for t, fn, gain, label, sync in CUES
]}
json.dump(cues, open(os.path.join(BASE, 'out', 'cues2.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)

print('peak', round(peak, 3), 'scale', round(scale, 3), 'sync', sum(1 for c in CUES if c[4]))
print('sync times', [round(t_of(f), 3) for f in CUTS])
