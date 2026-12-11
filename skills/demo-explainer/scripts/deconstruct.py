# -*- coding: utf-8 -*-
"""爆款反拆：把一个跑量的视频拆成"骨架表"，用来沉淀新模板（抄结构，不抄内容）。

拆出来三样：
  1) 镜头切点与每镜时长（ffmpeg 场景检测）→ 节奏网格
  2) 每镜首帧缩略图 → 看构图/信息密度
  3) skeleton.md：镜头表 + 时长分布 + 可直接填进 segs.json 的段骨架

用法：
  python deconstruct.py --in <视频> --out <输出目录> [--thr 0.25]

产出：<out>/shots/*.jpg、<out>/skeleton.md、<out>/cut_points.json
"""
import argparse
import json
import os
import re
import subprocess

FF = r"C:\Tools\ffmpeg\bin\ffmpeg.exe"
FP = r"C:\Tools\ffmpeg\bin\ffprobe.exe"


def duration(path):
    r = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def cuts(path, thr):
    r = subprocess.run([FF, "-i", path, "-filter:v",
                        "select='gt(scene,%.2f)',metadata=print" % thr,
                        "-an", "-f", "null", "-"], capture_output=True, text=True, errors="ignore")
    ts = sorted(float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr))
    return [0.0] + ts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--thr", type=float, default=0.25)
    a = ap.parse_args()

    os.makedirs(os.path.join(a.out, "shots"), exist_ok=True)
    dur = duration(a.inp)
    # 自适应阈值：固定皮肤的片子（元素换、底不动）scene 分低，硬编码 0.25 只能拆出两段。
    # 从 0.30 往下试，取第一个能切出 >=6 镜的阈值；都不行就用 0.05 的结果并提示"底版太静态"。
    thr, pts = a.thr, []
    for t in ([a.thr] if a.thr != 0.25 else [0.30, 0.22, 0.16, 0.12, 0.08, 0.05]):
        cand = [0.0] + [p for p in cuts(a.inp, t) if p < dur - 0.05]
        if len(cand) >= 6:
            thr, pts = t, cand
            break
        thr, pts = t, cand
    print("threshold", thr, "cuts", len(pts))
    if len(pts) < 6:
        print("WARN 只切出 %d 段：底版太静态，改按段长均匀切，仅供看构图" % len(pts))
        step = dur / 8.0
        pts = [round(i * step, 2) for i in range(8)]
    segs = []
    for i, st in enumerate(pts):
        en = pts[i + 1] if i + 1 < len(pts) else dur
        if en - st < 0.35:
            continue
        segs.append({"i": i + 1, "start": round(st, 2), "end": round(en, 2),
                     "dur": round(en - st, 2)})

    for s in segs:
        shot = os.path.join(a.out, "shots", "shot_%02d.jpg" % s["i"])
        subprocess.run([FF, "-y", "-v", "error", "-ss", "%.2f" % (s["start"] + 0.15),
                        "-i", a.inp, "-frames:v", "1", "-vf", "scale=480:-2", "-q:v", "3", shot],
                       check=False)

    with open(os.path.join(a.out, "cut_points.json"), "w", encoding="utf-8") as f:
        json.dump({"source": a.inp, "duration": dur, "segments": segs}, f,
                  ensure_ascii=False, indent=2)

    lines = ["# 爆款骨架拆解", "", "源：`%s`" % a.inp, "总时长：%.2fs，镜头数：%d" % (dur, len(segs)), "",
             "| # | 起 | 止 | 时长 | 首帧 |", "|---|---|---|---|---|"]
    for s in segs:
        lines.append("| %d | %.2f | %.2f | %.2fs | shots/shot_%02d.jpg |"
                     % (s["i"], s["start"], s["end"], s["dur"], s["i"]))
    avg = sum(s["dur"] for s in segs) / max(1, len(segs))
    lines += ["", "## 节奏判断", "",
              "- 平均镜长 %.2fs；%s" % (avg, "偏快，观众留不住慢镜" if avg < 2 else
                                     ("中等" if avg < 4 else "偏慢，靠信息密度撑")),
              "- 最短 %.2fs / 最长 %.2fs；首镜 %.2fs %s" %
              (min(s["dur"] for s in segs), max(s["dur"] for s in segs), segs[0]["dur"],
               "（3 秒内必须给钩子）" if segs[0]["dur"] > 3 else ""),
              "", "## 填进 segs.json 的骨架", "", "```json"]
    for s in segs:
        lines.append('  {"name": "%d_seg", "type": "seg", "fn": "seg_%s", "dur": %.2f, "tts": "%d"}'
                     % (s["i"], "??", s["dur"], s["i"]))
    lines += ["```", "", "> 段函数按镜头信息密度选：数据/曲线 → seg_probe，报错/命令 → seg_fail，",
              "> 算式 → seg_calc，左右对比 → seg_vs；都不是就新写一个段函数，再登记进 registry.json。"]

    out_md = os.path.join(a.out, "skeleton.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("SAVED", out_md, "segments", len(segs), "avg", round(avg, 2))


if __name__ == "__main__":
    main()
