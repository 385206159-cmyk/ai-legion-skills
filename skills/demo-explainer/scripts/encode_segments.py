# -*- coding: utf-8 -*-
"""分段编码主流程：帧渲染 → rawvideo 直喂 ffmpeg → 合音 → concat。

段表 segs.json（放项目目录根下）：
[
  {"name":"0_hook","type":"person","dur":5.88,"tts":"hook","frames":"work/v2/h3hook",
   "hold":"work/v2/h3hook/f_0060.png",
   "ch":"00","title":"14B / 16G 能跑吗","keys":["点开就真跑","实测不猜","一次装好"],
   "tag":"钩子 / HOOK","cap":"..."},
  {"name":"1_fail","type":"seg","fn":"seg_fail","dur":8.9,"tts":"fail"}
]

铁律：
  - rawvideo 直喂 ffmpeg，不要先落 PNG 再编码（慢 5 倍、还占盘）；
  - 段时长 ≥ 该句旁白 + 0.2s；人物段时长由 H3 帧数决定（24fps），不是随便填；
  - 成片最后 concat 用 -c copy，各段分辨率/帧率/像素格式必须一致。

用法：
  python encode_segments.py --ep <目录> cards    # 只出卡片段
  python encode_segments.py --ep <目录> person   # 只出人物段（需先有 H3 帧）
  python encode_segments.py --ep <目录> all
  python encode_segments.py --ep <目录> concat --out 成片.mp4
"""
import argparse
import json
import os
import subprocess

import render_skin as R

FF = R.FF
W, H, FPS = R.W, R.H, R.FPS
_BG = None
_ORIG_BG = R.bg_canvas


def bg():
    global _BG
    if _BG is None:
        _BG = _ORIG_BG()
    return _BG.copy()


R.bg_canvas = bg


def encode(ep, name, fn, dur, audio=None, frames=None, hold=None, fast=False):
    v2 = os.path.join(ep, "work", "v2")
    os.makedirs(v2, exist_ok=True)
    silent = os.path.join(v2, name + ("_fast_silent.mp4" if fast else "_silent.mp4"))
    n = int(round(dur * (24 if fast else FPS)))
    enc = (["-vf", "scale=960:540", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30"]
           if fast else ["-c:v", "libx264", "-preset", "medium", "-crf", "18"])
    proc = subprocess.Popen(
        [FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", "%dx%d" % (W, H), "-r", str(24 if fast else FPS), "-i", "-"] + enc +
        ["-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    fr = 24 if fast else FPS
    for i in range(n):
        t = i / fr
        if frames:
            fp = os.path.join(ep, frames, "f_%04d.png" % (i + 1))
            if not os.path.exists(fp):
                fp = os.path.join(ep, hold) if hold else fp
            img = fn(t, dur, fp)
        else:
            img = fn(t, dur)
        proc.stdin.write(img.convert("RGB").tobytes())
    proc.stdin.close()
    proc.wait()
    print("encoded", name, n, "frames", flush=True)
    if not audio:
        return silent
    out = os.path.join(v2, name + ("_fast.mp4" if fast else ".mp4"))
    af = "aresample=48000,apad=pad_dur=%.3f,atrim=0:%.3f" % (dur, dur)
    subprocess.run([FF, "-y", "-v", "error", "-i", silent, "-i", audio, "-filter_complex",
                    "[1:a]%s[a]" % af, "-map", "0:v", "-map", "[a]", "-t", "%.3f" % dur,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-ac", "2", out], check=True)
    print("muxed", out, flush=True)
    return out


def build(ep, seg, fast=False):
    tts = os.path.join(ep, "work", "tts", (seg.get("tts") or "") + ".mp3")
    audio = tts if seg.get("tts") and os.path.exists(tts) else None
    if seg.get("tts") and not audio:
        print("WARN 缺旁白 %s（该段会无声，成片必查音轨）" % tts, flush=True)
    if seg["type"] == "person":
        keys = seg.get("keys", [])
        title = seg.get("title", "")
        tag = seg.get("tag", "")
        cap = seg.get("cap", "")
        ch = seg.get("ch", "00")

        def fn(t, dur, fp):
            return R.seg_person(t, dur, fp, title, keys, tag, cap, ch)
        return encode(ep, seg["name"], fn, seg["dur"], audio, seg.get("frames"), seg.get("hold"), fast)
    if seg["type"] == "cta_card":
        rows = [tuple(r) for r in seg.get("rows", [])] or None

        def fn(t, dur):
            return R.seg_cta_card(t, dur, seg.get("title", "16G / 24G"),
                                  seg.get("sub", "都能跑多大"), seg.get("cap"),
                                  seg.get("tag", "收尾 / 对照表"), rows,
                                  seg.get("cta_word", "「显存」"))
        return encode(ep, seg["name"], fn, seg["dur"], audio, fast=fast)
    if seg["type"] == "plate":
        path = seg["path"]
        if not os.path.isabs(path):
            path = os.path.join(ep, path)

        def fn(t, dur):
            return R.seg_plate(t, dur, path, seg.get("title", ""), seg.get("keys", []),
                               seg.get("tag", "场景"), seg.get("ch", "00"),
                               seg.get("cap"), seg.get("side", "left"))
        return encode(ep, seg["name"], fn, seg["dur"], audio, fast=fast)
    fn = getattr(R, seg["fn"])
    if seg["fn"] == "seg_probe" and (seg.get("title") or seg.get("cap")):
        kw = {k: seg[k] for k in ("title", "sub", "cap", "tag", "full") if seg.get(k)}

        def fn(t, dur):
            return R.seg_probe(t, dur, **kw)
    return encode(ep, seg["name"], fn, seg["dur"], audio, fast=fast)


def concat(ep, segs, outname):
    v2 = os.path.join(ep, "work", "v2")
    have = [s["name"] for s in segs if os.path.exists(os.path.join(v2, s["name"] + ".mp4"))]
    lst = os.path.join(v2, "list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for n in have:
            f.write("file '%s'\n" % os.path.join(v2, n + ".mp4").replace("\\", "/"))
    out = os.path.join(ep, outname)
    subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", out], check=True)
    print("FINAL", out, have)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", required=True)
    ap.add_argument("mode", choices=["cards", "person", "all", "concat"])
    ap.add_argument("--out", default="成片.mp4")
    ap.add_argument("--fast", action="store_true",
                    help="960x540/24fps/crf30，只用来测钩子和方向，成片必须重跑全量")
    ap.add_argument("--only", default="", help="逗号分隔段名，只跑这几段（分级试错用）")
    a = ap.parse_args()
    only = [x for x in a.only.split(",") if x]
    with open(os.path.join(a.ep, "segs.json"), encoding="utf-8") as f:
        segs = json.load(f)
    if a.mode == "concat":
        concat(a.ep, segs, a.out)
        return
    for s in segs:
        if a.mode == "cards" and s["type"] not in ("seg", "plate", "cta_card"):
            continue
        if a.mode == "person" and s["type"] != "person":
            continue
        if only and s["name"] not in only:
            continue
        build(a.ep, s, a.fast)


if __name__ == "__main__":
    main()
