"""
人声音轨清洗：把配音（真人 or TTS）洗成"有房间感、不发闷、不刺、电平到位"的口播音轨。

用法：
  & $py voice_clean.py --in vo1.mp3 --out vo_clean.wav --mode room
  & $py voice_clean.py --in vo1.mp3 --out vo_clean.wav --mode clean     # 只要干净，不加房间声

mode:
  clean = 去嗡/去齿音/轻压缩/提亮/归一。用于真人录音。
  room  = clean + 房间底噪 + 早期反射。用于 TTS 或干声，压掉"绝对零"的数字感。

判定素材是否为 TTS：见 SKILL.md「TTS 判定法」——静音段样本精确等于 0.000000 就是 TTS，
后处理只能改造听感，改不掉韵律，根治要换真人录音或做声音克隆。
"""
import argparse
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

FFMPEG = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"

# 声音层 v1（干净）：来自 varchar viral_mix.py 声音层 v2 实测链
CLEAN = (
    "aresample=48000,"
    "highpass=85,lowpass=12500,"
    "deesser=i=0.4:m=0.5:f=0.5,"
    "acompressor=threshold=-18dB:ratio=2.0:attack=15:release=250:makeup=2.0"
)

# 声音层 v2（房间感）：在 clean 之后混入棕噪声底噪 + 三段早期反射 + 频段微调
ROOM = (
    CLEAN +
    ",equalizer=f=180:t=1.0:w=1.2:g=+1.0,"
    "equalizer=f=3000:t=1.3:w=1.5:g=+1.2,"
    "loudnorm=I=-16:TP=-1.8:LRA=9"
)
NOISE = "anoisesrc=color=brown:amplitude=0.0065:sample_rate=48000"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-1500:])
        raise SystemExit(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=["clean", "room"], default="room")
    ap.add_argument("--noise-amp", type=float, default=0.0065, help="底噪振幅，越小越干净")
    a = ap.parse_args()

    if not os.path.exists(a.inp):
        print("输入不存在:", a.inp); return 1

    if a.mode == "clean":
        cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", a.inp,
               "-af", CLEAN + ",loudnorm=I=-16:TP=-1.8:LRA=9",
               "-ar", "48000", "-ac", "1", a.out]
        run(cmd)
        print("clean ->", a.out)
        return 0

    noise = NOISE.replace("amplitude=0.0065", f"amplitude={a.noise_amp}")
    fc = (f"[0:a]{CLEAN}[a0];"
          f"[a0][1:a]amix=inputs=2:weights=1 0.14:duration=first,"
          f"aecho=0.86:0.5:9|19|31:0.20|0.12|0.06,"
          f"equalizer=f=180:t=1.0:w=1.2:g=+1.0,"
          f"equalizer=f=3000:t=1.3:w=1.5:g=+1.2,"
          f"loudnorm=I=-16:TP=-1.8:LRA=9[out]")
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
           "-i", a.inp, "-f", "lavfi", "-i", noise + f":d=30",
           "-filter_complex", fc, "-map", "[out]", "-ar", "48000", "-ac", "1", a.out]
    run(cmd)
    print("room ->", a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
