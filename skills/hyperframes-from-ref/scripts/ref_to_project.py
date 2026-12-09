# -*- coding: utf-8 -*-
"""
ref_to_project.py -- structure.json -> 可改 HyperFrames 工程
  * 碎切合并：< 0.5s 的镜头并入前一个
  * 六段骨架：边界吸附到真实镜头起点，不切在镜头中间
  * 角标：每个镜头起头一个 S 编号 + 起止秒
  * 段落卡：每段起点一张，写 段号/段名/时间/镜头数（三色：黑底红条黄字）
  * segments.json 落盘，段名改这里，重跑一遍即可
用法：
  python ref_to_project.py <structure.json> <outdir> [--segments segs.json]
"""
import json
import os
import shutil
import sys

SEG_NAMES = ["钩子", "清单", "实操一", "实操二", "踩坑", "收割"]
MIN_SHOT = 0.5
MIN_SEG = 15.0


def h(sec):
    return "%.3f" % sec


def merge_shots(shots):
    out = []
    for s in shots:
        st, en = float(s["start"]), float(s["end"])
        d = en - st
        if out and d < MIN_SHOT:
            out[-1]["end"] = en
            out[-1]["seconds"] = round(en - out[-1]["start"], 3)
        else:
            out.append({"start": st, "end": en, "seconds": round(d, 3)})
    return out


def build_segments(shots, dur, names):
    starts = [s["start"] for s in shots]
    n = len(names)
    bounds = [0.0]
    for i in range(1, n):
        t = dur * i / n
        cand = sorted(starts, key=lambda x: abs(x - t))
        picked = None
        for c in cand:
            if c - bounds[-1] >= MIN_SEG and dur - c >= MIN_SEG:
                picked = round(c, 3)
                break
        if picked and picked > bounds[-1]:
            bounds.append(picked)
    bounds.append(round(dur, 3))

    segs = []
    for i in range(len(bounds) - 1):
        a, b = bounds[i], bounds[i + 1]
        cnt = sum(1 for s in shots if a - 0.001 <= s["start"] < b - 0.001)
        segs.append({
            "index": i + 1,
            "start": a,
            "end": b,
            "seconds": round(b - a, 3),
            "shot_count": cnt,
            "name": names[i] if i < len(names) else "段%d" % (i + 1),
        })
    return segs


def main():
    sj = os.path.abspath(sys.argv[1])
    out = os.path.abspath(sys.argv[2])
    names = list(SEG_NAMES)
    if "--segments" in sys.argv:
        p = sys.argv[sys.argv.index("--segments") + 1]
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list) and data and isinstance(data[0], str):
            names = data
        elif isinstance(data, list):
            names = [d.get("name", "段%d" % (i + 1)) for i, d in enumerate(data)]

    with open(sj, encoding="utf-8") as f:
        s = json.load(f)
    video = s["video"]
    w, hgt, dur = s["width"], s["height"], float(s["duration"])
    fps = int(round(float(s["fps"])))
    shots = merge_shots(s["shots"] or [{"start": 0, "end": dur, "seconds": dur}])
    segs = build_segments(shots, dur, names)

    os.makedirs(os.path.join(out, "media"), exist_ok=True)
    fdir = os.path.join(out, "assets", "fonts")
    os.makedirs(fdir, exist_ok=True)
    fdst = os.path.join(fdir, "HFSC.ttf")
    if not os.path.exists(fdst):
        shutil.copy2(r"C:\Windows\Fonts\simhei.ttf", fdst)
    base = os.path.basename(video)
    dst = os.path.join(out, "media", base)
    if not os.path.exists(dst):
        shutil.copy2(video, dst)

    clips = []
    for i, sh in enumerate(shots, 1):
        clips.append(
            '<div class="clip mark" data-layout-allow-overlap data-start="%s" data-duration="1.5" '
            'data-track-index="1">S%02d &nbsp;%.2f-%.2f</div>' % (h(sh["start"]), i, sh["start"], sh["end"])
        )

    cards = []
    for sg in segs:
        cards.append(
            '<div class="clip seg" data-start="%s" data-duration="2.4" data-track-index="2">'
            '<i></i><b>%02d</b><span class="nm">%s</span>'
            '<span class="meta">%.2f-%.2fs · %d镜</span></div>'
            % (h(sg["start"]), sg["index"], sg["name"], sg["start"], sg["end"], sg["shot_count"])
        )

    html = """<!doctype html>
<html lang="zh">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=%d, height=%d" />
<style>
  @font-face { font-family:"HFSC"; src:url("assets/fonts/HFSC.ttf"); }
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body { width:%dpx; height:%dpx; overflow:hidden; background:#000; }
  .clip { position:absolute; }
  .mark {
    left:40px; top:36px;
    font:600 26px/1.2 "HFSC",sans-serif; color:#fff;
    background:rgba(0,0,0,.55); padding:8px 14px; border-radius:6px; letter-spacing:.5px;
  }
  .seg {
    right:40px; top:36px; display:flex; align-items:center; gap:14px;
    background:rgba(12,12,12,.78); padding:12px 20px 12px 0; border-radius:8px;
    font-family:"HFSC",sans-serif; color:#ffe45c;
  }
  .seg i { display:block; width:8px; align-self:stretch; background:#c8231f; border-radius:8px 0 0 8px; }
  .seg b { font:700 40px/1 "HFSC",sans-serif; color:#fff; padding-left:16px; }
  .seg .nm { font:700 34px/1 "HFSC",sans-serif; color:#ffe45c; }
  .seg .meta { font:500 22px/1 "HFSC",sans-serif; color:#d8d2c6; }
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-no-timeline data-start="0" data-duration="%s"
     data-width="%d" data-height="%d" data-fps="%d">
  <video id="a-roll" class="clip" src="media/%s" playsinline muted
         data-start="0" data-duration="%s" data-track-index="0"
         style="inset:0;width:100%%;height:100%%;object-fit:cover"></video>
%s
%s
</div>
<script>window.__timelines = window.__timelines || {};</script>
</body>
</html>
""" % (
        w, hgt, w, hgt, h(dur), w, hgt, fps,
        base.replace(" ", "%20"), h(dur),
        "\n  ".join(clips), "\n  ".join(cards),
    )

    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

    with open(os.path.join(out, "segments.json"), "w", encoding="utf-8") as f:
        json.dump({"names": names, "segments": segs}, f, ensure_ascii=False, indent=1)

    hm = {
        "version": "0.10.28",
        "composition": "index.html",
        "resolution": {"width": w, "height": hgt},
        "fps": fps,
        "source": "ref_to_project",
        "ref": base,
    }
    with open(os.path.join(out, "hyperframes.json"), "w", encoding="utf-8") as f:
        json.dump(hm, f, ensure_ascii=False, indent=1)

    print("PROJECT " + out)
    print("shots %d (from %d) / %dx%d %dfps %.2fs" % (
        len(shots), len(s["shots"] or []), w, hgt, fps, dur))
    for sg in segs:
        print("  SEG%02d %-6s %7.2f-%7.2f (%6.2fs) %2d shot" % (
            sg["index"], sg["name"], sg["start"], sg["end"], sg["seconds"], sg["shot_count"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
