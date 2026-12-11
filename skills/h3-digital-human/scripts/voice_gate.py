# -*- coding: utf-8 -*-
"""voice_gate.py — H3 数字人口播成片"念得对不对"回听闸（P0-1）。

薄封装，不重复造轮子：ASR（faster-whisper large-v3, CPU int8）与逐句比对全部复用
现役产线 `voice_check.py`；本脚本只做命令转发、结果判读与返回码归一。
不在 H3 skill 内 import faster_whisper，识别依赖隔离在专用 ASR venv。

用法：
  & <本脚本 python> voice_gate.py --video 成片.mp4 --script shots.json|say.txt [--out res.json]

返回码：0 PASS（逐句命中）/ 1 FAIL（有漏念/念错，需重出坏段）/ 2 环境或输入错误。
判据：逐句滑动窗口最佳相似度，HIT 0.80 / FAIL 0.72；明细写 --out JSON。
"""
import argparse
import json
import os
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

VP_TOOLS = os.environ.get(
    "VP_TOOLS", r"F:\cc\products\_dsh_home\video_pipeline\tools")
VOICE_CHECK = os.environ.get(
    "VOICE_CHECK", os.path.join(VP_TOOLS, "voice_check.py"))
PY_ASR = os.environ.get(
    "PY_ASR",
    r"F:\cc\products\_dsh_home\tools\MoneyPrinterTurbo\.venv\Scripts\python.exe")

NO_WIN = 0x08000000 if os.name == "nt" else 0


def parse_verdict(text):
    """从混着日志的输出里抠出带 verdict 的顶层 JSON（与 make_video.json_tail 同思路）。"""
    dec = json.JSONDecoder()
    pos, hit = 0, None
    while True:
        i = text.find("{", pos)
        if i < 0:
            return hit
        try:
            obj, end = dec.raw_decode(text, i)
            if isinstance(obj, dict) and "verdict" in obj:
                hit = obj
            pos = end
        except Exception:
            pos = i + 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True, help="成片 mp4/mkv 或音频 wav/mp3")
    ap.add_argument("--script", required=True, help="台词稿：shots.json / {sentences} / txt 逐行")
    ap.add_argument("--out", default="", help="结果 JSON 落盘路径")
    ap.add_argument("--timeout", type=int, default=900)
    a = ap.parse_args()

    if not os.path.exists(a.video):
        print("[voice_gate] 成片不存在:", a.video)
        return 2
    if not os.path.exists(a.script):
        print("[voice_gate] 稿子不存在:", a.script)
        return 2
    if not os.path.exists(VOICE_CHECK):
        print("[voice_gate] 现役 voice_check.py 不存在:", VOICE_CHECK)
        return 2
    if not os.path.exists(PY_ASR):
        print("[voice_gate] ASR venv python 不存在:", PY_ASR)
        return 2

    cmd = [PY_ASR, VOICE_CHECK, "check", a.video, "--script", a.script]
    if a.out:
        cmd += ["--out", a.out]

    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                       errors="ignore", timeout=a.timeout, creationflags=NO_WIN)
    out = (p.stdout or "") + (p.stderr or "")
    print(out.strip()[:2000])

    rep = parse_verdict(out)
    verdict = rep.get("verdict") if rep else None
    if verdict == "PASS":
        n = rep.get("counts", {})
        print("[voice_gate] PASS 念稿关通过（命中 %s/%s）" % (n.get("hit"), n.get("total")))
        return 0
    if verdict == "FAIL":
        print("[voice_gate] FAIL 念稿关没过：有漏念/念错，重出对应坏段后再来。")
        return 1

    # 没解析到 verdict：以子进程返回码兜底
    if p.returncode == 0:
        print("[voice_gate] 未解析到 verdict，按 rc=0 放行（请核对上方输出）")
        return 0
    print("[voice_gate] FAIL（rc=%d，明细见上方输出）" % p.returncode)
    return 1


if __name__ == "__main__":
    sys.exit(main())
