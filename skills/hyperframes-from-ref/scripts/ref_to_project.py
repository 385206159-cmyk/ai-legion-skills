# -*- coding: utf-8 -*-
"""
ref_to_project.py -- 读 structure.json，自动生成一个可改的 HyperFrames 工程
  * a-roll 铺原片
  * 每个镜头起头打时间码角标（S01 0.00-2.23）
  * 每 30 秒一个段落卡占位（改字即可变成自己的）
用法：python ref_to_project.py <structure.json> <输出工程目录>
"""
import json
import os
import shutil
import sys


def h(sec):
    return "%.3f" % sec


def main():
    sj = os.path.abspath(sys.argv[1])
    out = os.path.abspath(sys.argv[2])
    with open(sj, encoding="utf-8") as f:
        s = json.load(f)
    video = s["video"]
    w, hgt, fps, dur = s["width"], s["height"], int(round(float(s["fps"]))), float(s["duration"])
    shots = s["shots"] or [{"start": 0, "end": dur, "seconds": dur}]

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
        st = float(sh["start"])
        clips.append(
            '<div class="clip mark" data-layout-allow-overlap data-start="%s" data-duration="1.5" data-track-index="1" '
            'style="left:40px;top:36px">S%02d &nbsp;%.2f-%.2f</div>' % (h(st), i, st, float(sh["end"]))
        )

    seg_cards = []
    seg = 30.0
    n = 1
    while seg < dur - 2:
        seg_cards.append(
            '<div class="clip seg" data-start="%s" data-duration="2.0" data-track-index="2">'
            'SEG %d</div>' % (h(seg), n)
        )
        seg += 30.0
        n += 1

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
    font:600 26px/1.2 "HFSC",sans-serif; color:#fff;
    background:rgba(0,0,0,.55); padding:8px 14px; border-radius:6px; letter-spacing:.5px;
  }
  .seg {
    left:50%%; top:50%%; transform:translate(-50%%,-50%%);
    font:700 64px/1 "HFSC",sans-serif; color:#fff;
    background:rgba(0,0,0,.45); padding:18px 36px; border-radius:12px;
  }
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
        base.replace(" ", "%20"),
        h(dur),
        "\n  ".join(clips),
        "\n  ".join(seg_cards),
    )

    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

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
    print("clips %d marks / %d seg cards / %dx%d %dfps %.2fs" % (len(clips), len(seg_cards), w, hgt, fps, dur))
    return 0


if __name__ == "__main__":
    sys.exit(main())
