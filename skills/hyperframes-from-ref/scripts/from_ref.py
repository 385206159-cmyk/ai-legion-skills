# -*- coding: utf-8 -*-
"""
from_ref.py -- 参考视频 -> 可编辑工程 的结构数据入口
用 HyperFrames 官方 measure 家族做物理层拆解：
  probe   尺寸/帧率/时长/音轨
  cuts    硬切与镜头分段（不是模糊的"场景分"，是帧差硬切）
  events  屏幕事件地图（切/闪/出现/消失/变化/保持）+ 声音落点
  look    亮度/对比/饱和/黑白占比/色温
  frames  事件窗口抽帧图，供人/多模态模型读版式
输出：out/ref/<视频名>/structure.json + frames/
用法：python from_ref.py <视频绝对路径>
"""
import json
import os
import subprocess
import sys
import time

NODE = r"F:\cc\products\_dsh_home\tools\node-v22.23.2-win-x64\node.exe"
CLI = r"F:\cc\products\_dsh_home\hf\node_modules\hyperframes\bin\hyperframes.mjs"
BROWSER = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ROOT = r"F:\cc\products\_dsh_home\out\ref"


def run(args, timeout=600):
    env = dict(os.environ)
    env["HYPERFRAMES_BROWSER_PATH"] = BROWSER
    try:
        p = subprocess.run(
            [NODE, CLI] + args,
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            env=env, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "timeout %ds" % timeout, "cmd": args[0]}
    out = (p.stdout or "").strip()
    i, j = out.find("{"), out.rfind("}")
    if i >= 0 and j > i:
        try:
            return json.loads(out[i:j + 1])
        except Exception:
            pass
    return {"ok": False, "error": (p.stderr or out)[:1500], "cmd": args[0]}


def main():
    if len(sys.argv) < 2:
        print("usage: python from_ref.py <video_path>")
        return 2
    video = os.path.abspath(sys.argv[1])
    if not os.path.exists(video):
        print("MISSING: " + video)
        return 2
    name = os.path.splitext(os.path.basename(video))[0]
    od = os.path.join(ROOT, name)
    os.makedirs(od, exist_ok=True)

    res = {"video": video, "measured_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    res["probe"] = run(["measure", "probe", video], 180)
    res["cuts"] = run(["measure", "cuts", video], 600)
    res["look"] = run(["measure", "look", video], 600)
    res["events"] = run(["measure", "events", video, "--map"], 900)
    res["frames"] = run(["measure", "frames", video, "--events",
                         "--out", os.path.join(od, "frames")], 900)

    probe = res["probe"]
    shots = (res["cuts"] or {}).get("shots") or []
    ev = res["events"] or {}
    structure = {
        "video": video,
        "name": name,
        "width": probe.get("width"),
        "height": probe.get("height"),
        "fps": probe.get("fps"),
        "duration": probe.get("duration"),
        "frames_total": probe.get("frames"),
        "has_audio": probe.get("audio"),
        "codec": probe.get("codec"),
        "cut_count": len(shots) - 1 if shots else 0,
        "shot_count": len(shots),
        "shots": shots,
        "look": {k: res["look"].get(k) for k in ("luma", "contrast", "saturation", "bw_share", "warmth")},
        "event_counts": ev.get("counts") or ev.get("summary") or {},
        "windows": ev.get("windows") or [],
        "audio_hits": ev.get("audio") or ev.get("hits") or [],
        "frames_dir": os.path.join(od, "frames"),
        "raw_files": {k: os.path.join(od, "raw_%s.json" % k) for k in ("probe", "cuts", "events", "look", "frames")},
    }
    for k in ("probe", "cuts", "events", "look", "frames"):
        with open(structure["raw_files"][k], "w", encoding="utf-8") as f:
            json.dump(res[k], f, ensure_ascii=False, indent=1)
    sp = os.path.join(od, "structure.json")
    with open(sp, "w", encoding="utf-8") as f:
        json.dump(structure, f, ensure_ascii=False, indent=1)

    print("OK structure.json -> " + sp)
    print("canvas %sx%s fps=%s dur=%s audio=%s" % (
        structure["width"], structure["height"], structure["fps"], structure["duration"], structure["has_audio"]))
    print("shots=%d cuts=%d" % (structure["shot_count"], structure["cut_count"]))
    for s in shots[:12]:
        print("  shot %.2f-%.2f (%.2fs)" % (s.get("start", 0), s.get("end", 0), s.get("seconds", 0)))
    print("look=" + json.dumps(structure["look"], ensure_ascii=False))
    print("events_ok=%s frames_ok=%s" % (
        (res["events"] or {}).get("ok"), (res["frames"] or {}).get("ok")))
    if not (res["probe"] or {}).get("ok"):
        print("PROBE_FAIL: " + str(res["probe"])[:400])
    return 0


if __name__ == "__main__":
    sys.exit(main())
