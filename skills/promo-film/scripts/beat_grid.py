#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""beat_grid.py — 从 BGM 测 BPM / 拍点 / 小节线，出卡点表。

先分析节奏，再分镜。时间线用拍号写，别用"感觉差不多"。

用法：
  python beat_grid.py --audio bgm.mp3 --out beat.json --dur 15
  python beat_grid.py --audio bgm.mp3 --fps 30 --beats-per-bar 4

需要 numpy（ComfyUI 的 python 自带）：
  F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\.venv\Scripts\python.exe beat_grid.py ...
"""
import argparse, json, subprocess, sys, tempfile, wave
from pathlib import Path

FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
SR = 8000
HOP = 80          # 10ms 一帧
FRAME = 256


def decode(audio, dur=None):
    tmp = Path(tempfile.mkdtemp()) / "b.wav"
    cmd = [FF, "-y", "-v", "error"]
    if dur:
        cmd += ["-t", str(dur)]
    cmd += ["-i", audio, "-ac", "1", "-ar", str(SR), "-f", "wav", str(tmp)]
    subprocess.run(cmd, check=True)
    with wave.open(str(tmp)) as w:
        n = w.getnframes()
        raw = w.readframes(n)
    import numpy as np
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return x


def envelope(x):
    import numpy as np
    n = (len(x) - FRAME) // HOP
    if n < 10:
        sys.exit("音频太短")
    e = np.empty(n, dtype=np.float32)
    for i in range(n):
        seg = x[i * HOP: i * HOP + FRAME]
        e[i] = float(np.sqrt((seg * seg).mean()))
    # 一阶差分只留上升沿 = onset 强度
    d = np.maximum(0.0, np.diff(e))
    d = np.concatenate([[0.0], d])
    # 归一化
    if d.max() > 0:
        d /= d.max()
    return e, d


def bpm_by_autocorr(d):
    import numpy as np
    best, blag = -1.0, 0
    lo, hi = int(60 / 220 * 100), int(60 / 40 * 100)   # 220bpm→27帧, 40bpm→150帧
    for lag in range(lo, hi + 1):
        if lag >= len(d):
            break
        a = d[:-lag]
        b = d[lag:]
        c = float((a * b).sum() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
        if c > best:
            best, blag = c, lag
    if blag == 0:
        sys.exit("测不出节奏，可能是纯环境音/无鼓点，换 BGM 或手填拍点")
    bpm = 60.0 / (blag / 100.0)
    return bpm, blag, best


def snap(peaks, idx, win=3):
    import numpy as np
    lo, hi = max(0, idx - win), min(len(peaks) - 1, idx + win)
    k = lo + int(np.argmax(peaks[lo:hi + 1]))
    return k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", default="beat.json")
    ap.add_argument("--dur", type=float, default=0)
    ap.add_argument("--fps", type=float, default=24)
    ap.add_argument("--beats-per-bar", type=int, default=4)
    ap.add_argument("--max-slam", type=int, default=3)
    a = ap.parse_args()

    x = decode(a.audio, a.dur or None)
    e, d = envelope(x)
    bpm, lag, conf = bpm_by_autocorr(d)

    # 相位锚点：取"最早的显著瞬态"（>=35% 最大），而不是全局最强峰
    # 全局最强峰常常在片尾重音上，从那里往后铺只剩两三拍
    import numpy as np
    thr = 0.35 * float(d.max())
    cand = np.where(d >= thr)[0]
    if len(cand) == 0:
        sys.exit("没有显著瞬态，换 BGM 或手填拍点")
    first = int(cand[0])
    # 从锚点往前补拍，铺满整条时长
    while first - lag >= 0:
        first -= lag

    beats = []
    k = 0
    while True:
        idx = first + int(round(k * lag))
        if idx < 0:
            k += 1
            continue
        if idx >= len(d):
            break
        beats.append(snap(d, idx))
        k += 1

    total = len(d) / 100.0
    bars = a.beats_per_bar
    beat_t = [round(b / 100.0, 3) for b in beats]
    down = [beat_t[i] for i in range(len(beat_t)) if i % bars == 0]

    # 给剪辑的落地建议：60% downbeat / 30% backbeat / 10% 其他
    fade_off = []
    for i, t in enumerate(beat_t):
        if len(fade_off) >= 12:
            break
        fade_off.append({"t": t, "kind": "downbeat" if i % bars == 0 else "backbeat"})

    data = {
        "audio": str(Path(a.audio)),
        "duration_s": round(total, 3),
        "bpm": round(bpm, 2),
        "period_s": round(lag / 100.0, 4),
        "confidence": round(conf, 3),
        "fps": a.fps,
        "beat_frames_formula": "beatF(n) = round(n * period_s * fps)",
        "first_beat_s": round(first / 100.0, 3),
        "beats": beat_t,
        "downbeats": down,
        "cut_suggestion": fade_off,
        "rules": [
            "卡拍管时机不管幅度：整画面/相机层冲击全片 <= %d 处" % a.max_slam,
            "60%% 剪辑点踩 downbeat，30%% 踩 backbeat，别全踩",
            "渲后抽音轨回测切点，误差 <= 3 帧才算过",
        ],
    }
    Path(a.out).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("BPM %.2f  period %.3fs  置信度 %.3f  拍点数 %d  时长 %.2fs" % (bpm, lag / 100.0, conf, len(beat_t), total))
    print("第一个拍 %.3fs，小节线 %d 条" % (first / 100.0, len(down)))
    print("已写入 %s" % a.out)
    if conf < 0.25:
        print("警告：自相关置信度低，BGM 可能没有明确鼓点 —— 建议手填拍点或换曲。")


if __name__ == "__main__":
    main()
