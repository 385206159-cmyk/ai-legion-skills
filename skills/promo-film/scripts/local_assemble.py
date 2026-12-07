#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""local_assemble.py — 本机零积分合成：多镜头 xfade 拼接 + 多轨混音 + 响度归一。

不依赖 Remotion，只依赖 ffmpeg。适合门店/产品片、H3 数字人 + 实拍素材的混合剪辑。

用法：
  python local_assemble.py --board storyboard.json --out film.mp4
  python local_assemble.py --board b.json --bgm bgm.mp3 --vo vo.wav --sfx boom.wav --out film.mp4

storyboard.json:
{
  "fps": 24, "size": "1080x1920", "fade": 0.30,
  "shots": [
    {"type": "video", "src": "a.mp4", "dur": 4.0},
    {"type": "frames", "src": "dir/f_%04d.png", "dur": 3.0},
    {"type": "color", "color": "0x0F1A24", "dur": 0.4}
  ]
}
给 --board 只出画面（无音轨）；给 --bgm/--vo/--sfx 再混音。
"""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path

FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FP = r"C:\Tools\ffmpeg\bin\ffprobe.exe"


def run(cmd, tail=0):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if p.returncode != 0:
        sys.stderr.write((p.stderr or "")[-4000:])
        sys.exit("ffmpeg 失败：%s" % " ".join(cmd[:8]))
    return p


def one_shot(s, i, W, H, fps, outdir):
    out = outdir / ("s%02d.mp4" % i)
    dur = float(s["dur"])
    vf = ("scale=%d:%d:force_original_aspect_ratio=decrease,"
          "pad=%d:%d:(ow-iw)/2:(oh-ih)/2:color=black,"
          "fps=%s,setsar=1,format=yuv420p" % (W, H, W, H, fps))
    if s.get("grade"):
        vf = s["grade"] + "," + vf
    base = [FF, "-y", "-v", "error"]
    if s["type"] == "video":
        cmd = base + ["-t", "%.3f" % dur, "-i", s["src"]]
    elif s["type"] == "frames":
        cmd = base + ["-framerate", str(fps), "-t", "%.3f" % dur, "-i", s["src"]]
    elif s["type"] == "color":
        cmd = base + ["-f", "lavfi", "-t", "%.3f" % dur,
                      "-i", "color=c=%s:s=%dx%d:r=%s" % (s.get("color", "black"), W, H, fps)]
    else:
        sys.exit("不认识的 shot type: " + str(s.get("type")))
    cmd += ["-vf", vf, "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium", str(out)]
    run(cmd)
    return out, dur


def join(parts, fade, outdir, W, H, fps, out):
    if len(parts) == 1:
        run([FF, "-y", "-v", "error", "-i", str(parts[0][0]), "-c", "copy", str(out)])
        return
    inputs, filt, off = [], [], 0.0
    for k, (p, _d) in enumerate(parts):
        inputs += ["-i", str(p)]
    cur = "[0:v]"
    for k in range(1, len(parts)):
        off += parts[k - 1][1] - fade
        tag = "[x%d]" % k if k < len(parts) - 1 else "[vout]"
        filt.append("%s[%d:v]xfade=transition=fade:duration=%.3f:offset=%.3f%s"
                    % (cur, k, fade, off, tag))
        cur = tag
    
    
    cmd = [FF, "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(filt), "-map", "[vout]", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
          "-r", str(fps), str(out)]
    run(cmd)


def mix(video, bgm, vo, sfx, out):
    """五轨电平里的三条（人声/BGM/拟音）；输入序号必须自己数，不能用 len(ins)。"""
    ins, filt = ["-i", str(video)], []
    tags, idx = [], 1
    if vo:
        ins += ["-i", str(vo)]
        filt.append("[%d:a]aresample=48000,volume=1.0,adelay=0|0[a_vo]" % idx)
        tags.append("a_vo"); idx += 1
    if bgm:
        ins += ["-i", str(bgm)]
        filt.append("[%d:a]aresample=48000,volume=0.28,aloop=loop=-1:size=2e9[a_bgm]" % idx)
        tags.append("a_bgm"); idx += 1
    if sfx:
        ins += ["-i", str(sfx)]
        filt.append("[%d:a]aresample=48000,volume=0.75,adelay=300|300[a_sfx]" % idx)
        tags.append("a_sfx"); idx += 1
    if not tags:
        sys.exit("没给任何音轨")
    # amix 取最长轨，再 apad 到画面时长，避免人声比成片短时把视频截断
    filt.append("%s amix=inputs=%d:duration=longest:normalize=0,"
                "volume=3.0dB,alimiter=limit=0.76:level=false,aresample=48000,apad[aout]"
                % ("".join("[%s]" % t for t in tags), len(tags)))
    p = subprocess.run([FP, "-v", "error",
                        "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                       capture_output=True, text=True)
    try:
        vdur = float(p.stdout.strip().splitlines()[0])
    except Exception:
        vdur = 0
    cmd = ([FF, "-y", "-v", "error"] + ins +
           ["-filter_complex", ";".join(filt), "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k"])
    if vdur > 0:
        cmd += ["-t", "%.3f" % vdur]
    run(cmd + [str(out)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--board", required=True)
    ap.add_argument("--out", default="film.mp4")
    ap.add_argument("--bgm", default="")
    ap.add_argument("--vo", default="")
    ap.add_argument("--sfx", default="")
    ap.add_argument("--mixaudio", default="", help="已混好的音轨，直接用")
    a = ap.parse_args()

    b = json.loads(Path(a.board).read_text(encoding="utf-8"))
    fps = b.get("fps", 24)
    W, H = [int(x) for x in str(b.get("size", "1080x1920")).split("x")]
    fade = float(b.get("fade", 0.30))
    shots = b.get("shots") or []
    if not shots:
        sys.exit("storyboard 里没有 shots")

    outdir = Path(tempfile.mkdtemp())
    parts = []
    for i, s in enumerate(shots):
        parts.append(one_shot(s, i, W, H, fps, outdir))
        label = Path(str(s.get("src", s.get("color", "")))).name[:40]
        print("  shot %02d  %-6s  %.2fs  %s" % (i, s["type"], float(s["dur"]), label))

    silent = outdir / "silent.mp4"
    join(parts, fade, outdir, W, H, fps, silent)
    total = sum(d for _, d in parts) - fade * (len(parts) - 1)
    print("拼接完成  %.2fs  %dx%d" % (total, W, H))

    if a.mixaudio:
        mix(silent, None, None, None, a.out) if False else run(
            [FF, "-y", "-v", "error", "-i", str(silent), "-i", a.mixaudio,
             "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-shortest", a.out])
    elif a.bgm or a.vo or a.sfx:
        mix(silent, a.bgm, a.vo, a.sfx, a.out)
    else:
        run([FF, "-y", "-v", "error", "-i", str(silent), "-c", "copy", a.out])
    print("出片 " + a.out)


if __name__ == "__main__":
    main()



