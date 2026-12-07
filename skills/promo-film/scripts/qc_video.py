#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""qc_video.py — 成片四项机检：抖动 / 黑场 / 响度 / 规格。

交付前必跑。rc=0 且打 ALL PASS 才算过；任何 WARN 都要给证据。

用法：
  python qc_video.py --video out.mp4
  python qc_video.py --video out.mp4 --audio mix.wav --lufs -16 -14
"""
import argparse, re, subprocess, sys, tempfile, json
from pathlib import Path

FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FP = r"C:\Tools\ffmpeg\bin\ffprobe.exe"


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    return p.stdout + p.stderr


def probe(v):
    out = run([FP, "-v", "error", "-show_streams", "-show_format", "-of", "json", v])
    m = re.search(r"\{.*\}", out, re.S)
    if not m:
        sys.exit("ffprobe 读不出：" + v)
    j = json.loads(m.group(0))
    vs = [s for s in j["streams"] if s["codec_type"] == "video"]
    as_ = [s for s in j["streams"] if s["codec_type"] == "audio"]
    v0 = vs[0] if vs else {}
    return {
        "w": int(v0.get("width", 0)), "h": int(v0.get("height", 0)),
        "fps": v0.get("r_frame_rate", "?"),
        "dur": float(j["format"].get("duration", 0)),
        "has_audio": bool(as_),
        "vcodec": v0.get("codec_name", "?"),
    }


def jitter(v, n=30, thresh=0.95):
    """相邻帧抖动：每个采样点各取连续 2 帧（间隔 1 帧）算梯度相关。
    必须用相邻帧——按 0.5s 间隔抽帧会把正常运镜误判成抖动。"""
    import numpy as np
    from PIL import Image
    tmp = Path(tempfile.mkdtemp())
    sp = probe(v)
    dur = sp["dur"]
    step = max(dur / (n + 1), 0.1)
    cs, cuts, skipped = [], 0, 0
    for i in range(n):
        t = step * (i + 1)
        pat = str(tmp / ("s%02d_%%02d.png" % i))
        run([FF, "-y", "-v", "error", "-ss", "%.3f" % t, "-i", v, "-frames:v", "2",
             "-vf", "scale=480:-1", pat])
        a_p, b_p = tmp / ("s%02d_01.png" % i), tmp / ("s%02d_02.png" % i)
        if not (a_p.exists() and b_p.exists()):
            skipped += 1
            continue
        a = np.asarray(Image.open(a_p).convert("L"), dtype=np.float32)
        b = np.asarray(Image.open(b_p).convert("L"), dtype=np.float32)
        if float(a.std()) < 0.6 or float(b.std()) < 0.6:
            skipped += 1      # 纯色/近黑帧梯度恒 0，相关无定义
            continue
        ga, gb = np.gradient(a), np.gradient(b)
        va = np.concatenate([ga[0].ravel(), ga[1].ravel()])
        vb = np.concatenate([gb[0].ravel(), gb[1].ravel()])
        c = float(np.corrcoef(va, vb)[0, 1])
        if c < 0.5:
            cuts += 1          # 正好落在切点上
            continue
        cs.append(round(c, 4))
    if not cs:
        return None, "抽帧全部落在切点/纯色帧上"
    mean = float(np.mean(cs))
    return {"mean": round(mean, 4), "min": round(min(cs), 4),
            "pass": mean >= thresh, "cuts_skipped": cuts,
            "flat_skipped": skipped, "series": cs}, None


def black(v):
    out = run([FF, "-v", "info", "-i", v, "-vf", "blackdetect=d=0.15:pix_th=0.06", "-f", "null", "-"])
    segs = re.findall(r"black_start:(\S+) black_end:(\S+) black_duration:(\S+)", out)
    total = sum(float(s[2]) for s in segs)
    return {"segments": [{"start": float(s[0]), "end": float(s[1]), "dur": float(s[2])} for s in segs],
            "total": round(total, 3), "pass": total < 0.5}


def loud(path, lo, hi):
    out = run([FF, "-v", "info", "-i", path, "-filter:a", "ebur128=peak=true", "-f", "null", "-"])
    i = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", out)
    pk = re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", out)
    lufs = float(i[-1]) if i else None
    peak = float(pk[-1]) if pk else None
    ok = lufs is not None and lo <= lufs <= hi and peak is not None and peak <= -1.0
    return {"lufs": lufs, "true_peak": peak, "pass": ok}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--audio", default="")
    ap.add_argument("--lufs", nargs=2, type=float, default=[-18.0, -14.0])
    ap.add_argument("--jit", type=float, default=0.95)
    ap.add_argument("-o", "--json", default="")
    a = ap.parse_args()

    p = Path(a.video)
    if not p.exists():
        sys.exit("找不到 " + a.video)

    spec = probe(str(p))
    j, err = jitter(str(p), thresh=a.jit)
    bl = black(str(p))
    if not a.audio and not spec["has_audio"]:
        au = {"lufs": None, "true_peak": None, "pass": True,
              "note": "无音轨（等混音后复检）"}
    else:
        au = loud(a.audio or str(p), a.lufs[0], a.lufs[1])

    res = {"video": str(p), "spec": spec, "jitter": j or {"error": err},
           "black": bl, "loudness": au}
    Path(a.json or "qc.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("规格   %dx%d  %.2ffps  %.2fs  %s" % (spec["w"], spec["h"], float(spec["fps"].split("/")[0]) / max(float(spec["fps"].split("/")[-1]), 1) if "/" in spec["fps"] else 0, spec["dur"], spec["vcodec"]))
    if j:
        print("抖动   帧内相关 均值 %.4f  最低 %.4f  跳过切点 %d  ->  %s" % (j["mean"], j["min"], j.get("cuts_skipped",0), "PASS" if j["pass"] else "FAIL (>%s)" % a.jit))
    else:
        print("抖动   FAIL  " + str(err))
    print("黑场   累计 %.2fs  段数 %d  ->  %s" % (bl["total"], len(bl["segments"]), "PASS" if bl["pass"] else "FAIL"))
    print("响度   %.1f LUFS  真峰 %s dBFS  ->  %s" % (au["lufs"] or 0, au["true_peak"], "PASS" if au["pass"] else "FAIL"))

    allpass = (j and j["pass"]) and bl["pass"] and au["pass"] and spec["w"] >= 1080 and spec["dur"] > 0
    print("\nALL PASS" if allpass else "\n有 FAIL，先修再交。报告 qc.json")
    sys.exit(0 if allpass else 2)


if __name__ == "__main__":
    main()



