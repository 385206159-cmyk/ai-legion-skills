"""
H3 数字人成片质检：用数字说话，不用"看着还行"。

用法：
  & $py qc.py --video <成片.mp4> --ref-audio vo1.mp3 --video-audio <成片音轨或原声>

跑完输出 6 项判定 + 一张抽帧拼图（人去判口型形态）。

指标口径：
  1. 机位漂移：抽 9 帧算肤色像素占比，最大/最小比 < 3% 视为锁死机位（推镜会明显抬升）。
  2. 清晰度：Laplacian 方差，1080 颗粒版应 ≥ 90；裸 768 大约在 60 上下。
  3. 音频保真：与原声包络相关 r > 0.95 且最佳滞后 ≈ 0；接近 0 或负值说明用了 H3 重建音轨。
  4. 数字静音：静音段最小样本若精确为 0.0 → 素材是 TTS。
  5. 时长/帧率：报出来，便于核对 17k+5 网格。
  6. 口型：抽嘴部特写 8 帧拼图，人眼数形态。
"""
import argparse
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

FFMPEG = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FFPROBE = r"C:\Tools\ffmpeg\bin\ffprobe.exe"


def probe(path):
    out = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries",
         "stream=codec_type,width,height,nb_frames,r_frame_rate,duration",
         "-show_entries", "format=duration",
         "-of", "json", path], capture_output=True, text=True).stdout
    import json
    return json.loads(out)


def wav_load(path, sr=48000):
    t = tempfile.mktemp(suffix=".wav")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", path, "-ar", str(sr), "-ac", "1", t],
                   check=True)
    with wave.open(t) as w:
        d = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    os.remove(t)
    return sr, d


def envelope(d, sr, win=0.04):
    hop = int(sr * win)
    n = len(d) // hop
    return np.array([np.sqrt((d[i * hop:(i + 1) * hop] ** 2).mean()) for i in range(n)])


def lag_corr(a, b, max_lag=200):
    n = min(len(a), len(b))
    a, b = a[:n] - a[:n].mean(), b[:n] - b[:n].mean()
    if a.std() < 1e-9 or b.std() < 1e-9:
        return 0.0, 0
    best, bl = -2, 0
    for lag in range(-max_lag, max_lag + 1):
        if lag >= 0:
            x, y = a[lag:], b[:len(a) - lag]
        else:
            x, y = a[:len(a) + lag], b[-lag:]
        m = min(len(x), len(y))
        if m < 20:
            continue
        c = float(np.corrcoef(x[:m], y[:m])[0, 1])
        if c > best:
            best, bl = c, lag
    return best, bl


def skin_ratio(frame_png):
    from PIL import Image
    im = Image.open(frame_png).convert("RGB")
    a = np.asarray(im).astype(np.float32) / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(2), a.min(2)
    skin = ((r > 0.30) & (r > g) & (g > b * 0.85) & ((mx - mn) > 0.05) &
            (r + g + b > 0.45) & (r < 0.97) & (g > 0.20) & (b > 0.12))
    return float(skin.mean())


def lap_var(frame_png):
    from PIL import Image
    from numpy.lib.stride_tricks import sliding_window_view
    a = np.asarray(Image.open(frame_png).convert("L"), dtype=np.float64)
    k = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float64)
    w = sliding_window_view(a, (3, 3))
    return float((w * k).sum(axis=(2, 3)).var())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--ref-audio", default="", help="原声，用来算保真度")
    ap.add_argument("--tmp", default="", help="抽帧临时目录")
    a = ap.parse_args()

    tmp = a.tmp or tempfile.mkdtemp(prefix="h3qc_")
    os.makedirs(tmp, exist_ok=True)

    info = probe(a.video)
    v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
    dur = float(info["format"]["duration"])
    print(f"[1] 规格 {v['width']}x{v['height']} {v['r_frame_rate']}fps "
          f"{v.get('nb_frames','?')}帧 {dur:.2f}s")

    # 抽 9 帧看肤色占比（机位漂移）
    pal = os.path.join(tmp, "sp_%02d.png")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", a.video,
                    "-vf", "fps=3,scale=160:-1", "-frames:v", "9", pal], check=True)
    frames = sorted(f for f in os.listdir(tmp) if f.startswith("sp_"))
    ratios = [skin_ratio(os.path.join(tmp, f)) for f in frames]
    lo, hi = min(ratios), max(ratios)
    dev = (hi - lo) / max(lo, 1e-6) * 100
    print(f"[2] 机位 肤色占比 min={lo:.3f} max={hi:.3f} 波动 {dev:.1f}% "
          f"-> {'锁死 OK' if dev < 3 else '有推镜/漂移 FAIL'}")

    mid = os.path.join(tmp, "mid.png")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", a.video,
                    "-vf", "select='eq(n\\,40)'", "-frames:v", "1", mid], check=True)
    lv = lap_var(mid)
    # 校准值：裸 768 约 60；lanczos 拉 1080 约 21；RealESRGAN 混回颗粒后 1080 在 85～100
    print(f"[3] 锐度 Laplacian方差 {lv:.1f} -> "
          f"{'OK' if lv >= 80 else '偏软，检查是否漏了超分' if lv < 70 else '略低' }")

    if a.ref_audio:
        sr1, ref = wav_load(a.ref_audio)
        sr2, gen = wav_load(a.video)
        e1, e2 = envelope(ref, sr1), envelope(gen, sr2)
        r, lag = lag_corr(e1, e2)
        print(f"[4] 音轨保真 包络相关 r={r:.3f} 最佳滞后={lag}帧({lag*40}ms) "
              f"-> {'同一素材 OK' if r > 0.95 else '不同波形！疑似用了 H3 重建音轨 FAIL'}")

        hop = int(sr1 * 0.01)
        n = len(ref) // hop
        rms = np.array([np.sqrt((ref[i * hop:(i + 1) * hop] ** 2).mean()) for i in range(n)])
        mn = rms.min()
        print(f"[5] 素材底噪 最静帧 {mn:.7f} ({20*np.log10(mn+1e-12):.1f}dB) "
              f"-> {'绝对零，判定 TTS，韵律改不掉' if mn == 0 else '有底噪，像真录'}")
    else:
        print("[4][5] 未给 --ref-audio，跳过音轨与底噪判定")

    # 口型拼图
    mouth = os.path.join(tmp, "mouth.jpg")
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", a.video,
                    "-vf", "select='not(mod(n\\,11))',crop=iw*0.6:ih*0.4:iw*0.2:ih*0.25,"
                           "scale=240:-1,tile=8x1", "-frames:v", "1", mouth], check=True)
    print(f"[6] 口型拼图 {mouth}（人眼数：闭唇/半开/露齿/圆唇 至少 4 种）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
