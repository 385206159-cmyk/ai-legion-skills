# -*- coding: utf-8 -*-
"""sfxlib —— 程序化音效库（不依赖任何外部音频素材，全部 numpy 合成）
思路抄自 MotionGit 包的 native_audiolib：给"每一个动作"配一个声音，而不是给整片配一首 BGM。
"""
import numpy as np

SR = 48000
rng = np.random.default_rng(20261210)


def T(d):
    return np.arange(int(SR * d)) / SR


def _lp(x, fc, k=127):
    n = np.arange(k) - k // 2
    h = np.sinc(2 * fc / SR * n) * np.hamming(k)
    h /= h.sum()
    L = len(x) + k - 1
    F = 1 << (L - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, F) * np.fft.rfft(h, F), F)[:len(x)]


def _hp(x, fc):
    return x - _lp(x, fc)


def _bp(x, lo, hi):
    return _lp(_hp(x, lo), hi)


def _env(n, a, d, k=4.0):
    t = np.arange(n) / SR
    e = np.clip(t / max(a, 1e-4), 0, 1)
    return e * np.exp(-np.clip(t - a, 0, None) * k)


def tick(g=1.0):
    """纸面上的短促点击（文字逐行落下）"""
    t = T(0.055)
    x = _bp(rng.standard_normal(len(t)), 2200, 9000) * np.exp(-t * 95)
    return x * 0.5 * g


def hit(g=1.0):
    """低频落点（一句开头/一个结论砸下）"""
    t = T(0.42)
    f = 92 + 70 * np.exp(-t * 26)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)
    x += 0.18 * _lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 30)
    return x * 0.55 * g


def whoosh(g=1.0, dur=0.42):
    """转场/滑入（带高频扫过）"""
    t = T(dur)
    n = rng.standard_normal(len(t))
    x = _bp(n, 400, 7000) * (np.sin(np.pi * t / dur) ** 1.6)
    return x * 0.22 * g


def slide(g=1.0, dur=0.34):
    """纸张/卡片滑动贴上"""
    t = T(dur)
    n = rng.standard_normal(len(t))
    am = (np.sin(np.pi * t / dur) ** 0.7) * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t))
    x = _bp(n, 900, 5200) * am
    x += 0.25 * _lp(n, 500) * am
    return x * 0.20 * g


def stamp(g=1.0):
    """盖章：低频闷响 + 纸面爆点"""
    t = T(0.30)
    f = 58 + 90 * np.exp(-t * 34)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    body += 0.35 * _bp(rng.standard_normal(len(t)), 300, 3800) * np.exp(-t * 42)
    return body * 0.75 * g


def peel(g=1.0):
    """撕胶带：短促颗粒串"""
    d = 0.26
    t = T(d)
    n = _bp(rng.standard_normal(len(t)), 1400, 8000)
    e = np.zeros(len(t))
    for k in range(7):
        i0 = int(len(t) * (k / 7) ** 1.2)
        seg = np.arange(len(t) - i0) / SR
        e[i0:] += np.exp(-seg * 70) * (0.5 + 0.5 * rng.random())
    return n * np.clip(e, 0, 1) * 0.22 * g


def squeak(g=1.0, dur=0.30):
    """荧光笔划过纸面：窄带正弦带颤音"""
    t = T(dur)
    f = 1250 + 260 * np.sin(2 * np.pi * 3.1 * t) + 120 * t / dur
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    x = x * (np.sin(np.pi * t / dur) ** 0.5)
    x += 0.25 * _bp(rng.standard_normal(len(t)), 1800, 6000)
    return x * 0.10 * g


def buzz(g=1.0):
    """报错：方波 + 噪声，短两拍"""
    t = T(0.34)
    sq = np.sign(np.sin(2 * np.pi * 118 * t))
    x = 0.45 * sq + 0.35 * _bp(rng.standard_normal(len(t)), 200, 2600)
    gate = (t < 0.13) | ((t > 0.17) & (t < 0.30))
    return x * gate * 0.16 * g


def chime(g=1.0):
    """成功提示：两声金属钟"""
    out = np.zeros(int(SR * 0.9))
    for i, (f0, dt) in enumerate([(880, 0.0), (1318, 0.13)]):
        t = T(0.55)
        x = 0.6 * np.sin(2 * np.pi * f0 * t) + 0.25 * np.sin(2 * np.pi * f0 * 2.01 * t)
        x += 0.12 * np.sin(2 * np.pi * f0 * 3.02 * t)
        x *= np.exp(-t * 5.5)
        i0 = int(dt * SR)
        out[i0:i0 + len(x)] += x[:len(out) - i0] * (0.5 if i == 0 else 0.35)
    return out * 0.55 * g


def pen(g=1.0):
    """红笔写字：细碎高频"""
    t = T(0.55)
    n = _bp(rng.standard_normal(len(t)), 2600, 9000)
    am = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 7.5 * t))
    x = n * am * np.sin(np.pi * t / 0.55)
    return x * 0.13 * g


def roll(dur, g=1.0):
    """数字滚动：一串越来越密的点击"""
    out = np.zeros(int(SR * (dur + 0.1)))
    n = 14
    for i in range(n):
        frac = (i / n) ** 1.6
        t0 = frac * dur
        x = tick(0.45 + 0.55 * (1 - i / n))
        i0 = int(t0 * SR)
        out[i0:i0 + len(x)] += x[:len(out) - i0]
    return out * g


SFX = {
    "tick": tick, "hit": hit, "whoosh": whoosh, "slide": slide, "stamp": stamp,
    "peel": peel, "squeak": squeak, "buzz": buzz, "chime": chime, "pen": pen,
}


def render_events(events, total):
    """events: [(t秒, 名称, 增益, 声像-1..1)] → 立体声 float32 (n,2)"""
    n = int(total * SR)
    buf = np.zeros((n, 2), np.float64)
    for t, name, g, p in events:
        if name == "roll":
            x = roll(g=g) if False else roll(0.9, g=g)
        else:
            fn = SFX.get(name)
            if fn is None:
                continue
            x = fn(g=g)
        i0 = int(t * SR)
        if i0 >= n:
            continue
        x = x[:n - i0]
        pl = np.sqrt((1 - p) / 2)
        pr = np.sqrt((1 + p) / 2)
        buf[i0:i0 + len(x), 0] += x * pl
        buf[i0:i0 + len(x), 1] += x * pr
    return buf
