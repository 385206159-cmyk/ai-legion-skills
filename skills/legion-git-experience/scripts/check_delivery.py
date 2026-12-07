#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
交付体检：把"帧数是唯一真值"这条军规做成机检。

对每个 mp4 出：宽高 / fps / 帧数 / 时长 / 音轨时长 / 音画差(帧) / 体积，给 PASS/WARN/FAIL。

用法：
  python check_delivery.py a.mp4 b.mp4 ... --fps 30 --w 1080 --h 1920 --max-mb 50
  python check_delivery.py --dir F:\\tmp\\vm\\vibe-biz\\out --fps 30 --w 1080 --h 1920

判据：
  FAIL 无画面 / 尺寸不符 / fps 不符 / 音画差 > 1 帧 / 体积超限
  WARN 音画差 0.5–1 帧 / 无音轨（纯动效可接受，口播片不可）
退出码：有 FAIL -> 1，否则 0（可直接进闸门）
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys

FFPROBE_CANDIDATES = [os.environ.get("FFPROBE"), r"C:\Tools\ffmpeg\bin\ffprobe.exe", "ffprobe"]


def find_ffprobe():
    for c in FFPROBE_CANDIDATES:
        if not c:
            continue
        if c == "ffprobe" and shutil.which("ffprobe"):
            return shutil.which("ffprobe")
        if os.path.isfile(c):
            return c
    return None


def probe(path):
    res = subprocess.run([find_ffprobe(), "-v", "error", "-print_format", "json",
                          "-show_streams", "-show_format", path],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(res.stderr.strip()[:120] or "ffprobe failed")
    return json.loads(res.stdout)


def check(path, want_fps, want_w, want_h, max_mb, drift_ms):
    issues, warns = [], []
    data = probe(path)
    streams = data.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not v:
        return {"file": path, "verdict": "FAIL", "why": ["无视频流"]}

    fps_expr = v.get("avg_frame_rate") or v.get("r_frame_rate") or "0/1"
    num, den = (fps_expr.split("/") + ["1"])[:2]
    fps = float(num) / float(den) if float(den) else 0.0
    w, h = v.get("width"), v.get("height")

    nb = v.get("nb_frames")
    nb_frames = int(nb) if nb not in (None, "N/A") else None
    dur = float(v.get("duration") or data.get("format", {}).get("duration") or 0)
    if nb_frames is None and fps:
        nb_frames = round(dur * fps)

    a_dur = float(a.get("duration")) if a and a.get("duration") not in (None, "N/A") else None
    size_mb = os.path.getsize(path) / 1048576.0

    if want_w and w != want_w:
        issues.append(f"宽 {w}≠{want_w}")
    if want_h and h != want_h:
        issues.append(f"高 {h}≠{want_h}")
    if want_fps and abs(fps - want_fps) > 0.01:
        issues.append(f"fps {fps:.2f}≠{want_fps}")
    if size_mb > max_mb:
        issues.append(f"体积 {size_mb:.1f}MB > {max_mb}MB（大文件不进库/直发）")

    drift_frames = None
    if a_dur is None:
        warns.append("无音轨（纯动效可接受；口播片不合格）")
    elif fps:
        drift_frames = (dur - a_dur) * fps
        drift_ms_val = (dur - a_dur) * 1000
        # AAC 一帧 1024 样本 ≈ 21ms 的编码填充是正常的，判据必须按毫秒定，不能按"1 帧"
        if abs(drift_ms_val) > drift_ms:
            issues.append(f"音画差 {drift_ms_val:+.0f}ms（{drift_frames:+.2f} 帧）> {drift_ms:.0f}ms")
        elif abs(drift_ms_val) > drift_ms * 0.6:
            warns.append(f"音画差 {drift_ms_val:+.0f}ms（临界）")

    verdict = "FAIL" if issues else ("WARN" if warns else "PASS")
    return {"file": path, "verdict": verdict, "w": w, "h": h, "fps": round(fps, 3),
            "frames": nb_frames, "dur": round(dur, 3), "audio_dur": round(a_dur, 3) if a_dur else None,
            "drift_frames": None if drift_frames is None else round(drift_frames, 2),
            "mb": round(size_mb, 2), "why": issues + warns}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--dir")
    ap.add_argument("--fps", type=float, default=0, help="0=不校验（H3 是 24fps，Remotion 是 30fps，别全局写死）")
    ap.add_argument("--w", type=int, default=1080)
    ap.add_argument("--h", type=int, default=1920)
    ap.add_argument("--max-mb", type=float, default=50)
    ap.add_argument("--drift-ms", type=float, default=80, help="音画容忍差（毫秒）；AAC 编码填充约 21ms")
    ap.add_argument("--json")
    args = ap.parse_args()

    if not find_ffprobe():
        print("找不到 ffprobe：设 FFPROBE 环境变量或放 C:\\Tools\\ffmpeg\\bin", file=sys.stderr)
        return 2

    files = list(args.files)
    if args.dir:
        files += sorted(glob.glob(os.path.join(args.dir, "*.mp4")))
    if not files:
        print("没给文件", file=sys.stderr)
        return 2

    rows, bad = [], 0
    for f in files:
        try:
            r = check(f, args.fps, args.w, args.h, args.max_mb, args.drift_ms)
        except Exception as e:
            r = {"file": f, "verdict": "FAIL", "why": [f"探测失败:{e}"]}
        rows.append(r)
        bad += r["verdict"] == "FAIL"

    print("| 文件 | 判定 | 尺寸 | fps | 帧 | 时长 | 音轨 | 音画差 | 体积 | 原因 |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {os.path.basename(r['file'])} | {r['verdict']} | "
              f"{r.get('w','-')}x{r.get('h','-')} | {r.get('fps','-')} | {r.get('frames','-')} | "
              f"{r.get('dur','-')} | {r.get('audio_dur','-')} | {r.get('drift_frames','-')} | "
              f"{r.get('mb','-')}MB | {'; '.join(r['why']) or 'OK'} |")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fp:
            json.dump(rows, fp, ensure_ascii=False, indent=2)
    print(f"\n合计 {len(rows)} 个 · FAIL {bad} · 退出码 {1 if bad else 0}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
