# -*- coding: utf-8 -*-
"""旁白批量合成：读 lines.json → 出 mp3 + 时长表。

lines.json 格式（放项目目录根下）：
[
  {"id": "hook",  "text": "十一 G 跑十四 B？我这台十六 G，开给你看。", "rate": "+8%"},
  {"id": "fail",  "text": "...", "rate": "+7%"}
]

铁律：音轨先行。旁白定稿并测出时长后，才去提 H3 出人物镜；改一句就要重出该镜。

用法：
  python tts_lines.py --ep <项目目录> [--voice zh-CN-YunjianNeural] [--pitch -4Hz]

输出：<ep>/work/tts/<id>.mp3 与 <ep>/work/tts/dur.json
"""
import argparse
import asyncio
import json
import os
import subprocess

import edge_tts

FP = r"C:\Tools\ffmpeg\bin\ffprobe.exe"


async def synth(lines, outdir, voice, pitch):
    os.makedirs(outdir, exist_ok=True)
    dur = {}
    for it in lines:
        mp3 = os.path.join(outdir, it["id"] + ".mp3")
        for _ in range(3):
            try:
                await edge_tts.Communicate(it["text"], it.get("voice", voice),
                                           rate=it.get("rate", "+5%"),
                                           pitch=it.get("pitch", pitch)).save(mp3)
                break
            except Exception as e:
                print("retry", it["id"], e, flush=True)
        r = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", mp3], capture_output=True, text=True)
        try:
            dur[it["id"]] = round(float(r.stdout.strip()), 3)
        except ValueError:
            dur[it["id"]] = 0.0
        print("OK", it["id"], os.path.getsize(mp3), "dur", dur[it["id"]], flush=True)
    with open(os.path.join(outdir, "dur.json"), "w", encoding="utf-8") as f:
        json.dump(dur, f, ensure_ascii=False, indent=2)
    print("SAVED", os.path.join(outdir, "dur.json"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", required=True)
    ap.add_argument("--voice", default="zh-CN-YunjianNeural")
    ap.add_argument("--pitch", default="-4Hz")
    a = ap.parse_args()
    with open(os.path.join(a.ep, "lines.json"), encoding="utf-8") as f:
        lines = json.load(f)
    asyncio.run(synth(lines, os.path.join(a.ep, "work", "tts"), a.voice, a.pitch))


if __name__ == "__main__":
    main()
