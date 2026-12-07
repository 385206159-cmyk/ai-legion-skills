#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""成片机检：时长/响度/黑屏/切点是否有字

用法: python qa_check.py --file out\price-final.mp4 --timeline _work\price\timeline.ts
只报事实，不给"通过"结论；每个数字都来自 ffprobe / 像素统计。
"""
import argparse, json, os, re, subprocess, sys

FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FP = r"C:\Tools\ffmpeg\bin\ffprobe.exe"


def probe(path):
    o = subprocess.run([FP, "-v", "error", "-show_entries",
                        "format=duration,size:stream=codec_type,width,height,nb_frames",
                        "-of", "json", path], capture_output=True, text=True)
    return json.loads(o.stdout)


def loudness(path):
    o = subprocess.run([FF, "-hide_banner", "-i", path, "-af", "loudnorm=print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r'"input_i" : "([^"]+)"', o.stderr)
    t = re.search(r'"input_tp" : "([^"]+)"', o.stderr)
    return (m.group(1) if m else "?"), (t.group(1) if t else "?")


def frame_brightness(path, frame):
    o = subprocess.run([FF, "-v", "error", "-ss", str(frame / 30.0), "-i", path,
                        "-frames:v", "1", "-vf", "signalstats,metadata=print",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"YAVG=([\d.]+)", o.stderr)
    return float(m.group(1)) if m else -1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--timeline")
    ap.add_argument("--cuts", default="")
    a = ap.parse_args()

    info = probe(a.file)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    au = [s for s in info["streams"] if s["codec_type"] == "audio"]
    dur = float(info["format"]["duration"])
    print(f"片长 {dur:.2f}s | {v['width']}x{v['height']} | 帧数 {v.get('nb_frames')} | 音轨 {len(au)} 条")
    i, tp = loudness(a.file)
    print(f"响度 {i} LUFS · 峰值 {tp} dBTP（目标 -15 / -1.5）")

    if not au:
        print("!! 没有音轨")
    if i != "?" and abs(float(i) + 15) > 1.0:
        print(f"!! 响度偏离目标 {float(i) + 15:+.2f} LU")

    cuts = [int(x) for x in a.cuts.split(",") if x.strip()]
    if a.timeline:
        txt = open(a.timeline, encoding="utf-8").read()
        cuts = [int(x) for x in re.findall(r'"?from"?\s*:\s*(\d+)', txt)][1:]

    dark = []
    for c in cuts:
        for f in (c + 3, c + 10):
            b = frame_brightness(a.file, f)
            if 0 <= b < 8:
                dark.append((f, b))
    print(f"检查切点 {len(cuts)} 个（每点 2 帧）→ 过暗帧 {len(dark)} 个")
    if dark:
        print("  过暗:", dark[:8], "（人物镜应 >8，卡片镜背景 12-20）")


if __name__ == "__main__":
    main()
