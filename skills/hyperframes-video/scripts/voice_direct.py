# -*- coding: utf-8 -*-
"""四层导演指令配音引擎（底色 / 情绪 / 气口 / 重音）。

不把整段话直接丢给 TTS，而是先写导演指令，再按「块 + 重读词」切开逐块合成，
最后按气口静默时长拼回整条旁白。同一句台词换一组参数，听感就换一个人。

输入 JSON（推荐结构）：
{
  "lead": 0.10, "gap": 0.12,
  "lines": [{
     "index": 0, "text": "整句原文",
     "voice": "zh-CN-YunjianNeural",           // 底色：声线
     "rate": "+2%", "pitch": "-4Hz", "volume": "+6%",  // 情绪落到 prosody 的数值
     "emotion": "笃定，带一点提醒",              // 导演备注，只入日志不参与合成
     "chunks": [
        {"text": "同一个面料，", "pause": 0.26, "stress": []},
        {"text": "采购三秒，", "pause": 0.22, "stress": ["三秒"]}
     ]
  }]
}

重音词会被单独切出来，用 STRESS_* 参数慢读抬音再拼回；纯标点片段自动并回相邻块。
产物：<Out>.wav（48k 立体声）、voice_direct_map.json（逐行/逐块时长与参数）、<Out 同名>.srt。
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

def _resolve_edge() -> Path:
    """edge-tts 可执行文件：环境变量 → 常见 pip 安装位置。沙箱路径会随 bases 版本号失效，故不写死。"""
    import os
    cands = [os.environ.get("EDGE_TTS_EXE", ""),
             r"E:\py311\Scripts\edge-tts.exe",
             r"C:\Users\李宜晋\AppData\Local\Doubao\User Data\sandbox_runtime\bases\fa694f517e5995233c80a9a8db5212c2\python\Scripts\edge-tts.exe"]
    for c in cands:
        if c and Path(c).exists():
            return Path(c)
    raise RuntimeError("edge-tts.exe not found; set EDGE_TTS_EXE or pip install edge-tts")


EDGE = _resolve_edge()
FFMPEG = Path(r"C:\Tools\ffmpeg\bin\ffmpeg.exe")
FFPROBE = Path(r"C:\Tools\ffmpeg\bin\ffprobe.exe")
SR = "48000"

STRESS_RATE = "-12%"
STRESS_PITCH = "+3Hz"
STRESS_VOLUME = "+6%"
STRESS_GAP = 0.04


def probe(path: Path) -> float:
    out = subprocess.run(
        [str(FFPROBE), "-v", "error", "-show_entries", "format=duration", "-of",
         "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def tts(text: str, voice: str, rate: str, pitch: str, volume: str, out_mp3: Path,
        timeout: float = 60.0) -> None:
    """合成一个片段。每次调用必须带超时：edge-tts 偶发网络挂死，会一直不返回。"""
    last = ""
    for _ in range(3):
        cmd = [str(EDGE), "-v", voice, f"--rate={rate}", f"--pitch={pitch}",
               f"--volume={volume}", "--no-progress", "-t", text,
               "--write-media", str(out_mp3)]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            last = f"timeout after {timeout}s"
            out_mp3.unlink(missing_ok=True)
            continue
        last = p.stderr
        if p.returncode == 0 and out_mp3.exists() and out_mp3.stat().st_size > 120:
            return
        out_mp3.unlink(missing_ok=True)
    raise RuntimeError(f"TTS failed for [{text}]: {last}")


TRIM = ("silenceremove=start_periods=1:start_silence=0.02:start_threshold=-45dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_silence=0.02:start_threshold=-45dB,"
        "areverse")


def to_wav(mp3: Path, wav: Path) -> None:
    """转 wav 并削掉每块首尾静音。

    edge-tts 每段自带约 0.6—1.0s 首尾静默；按块切开后不清掉，静默会乘以块数，
    整条旁白会被拖长两三倍（实测 10 句 132s）。这里只保留 ≤20ms 的边。
    """
    subprocess.run([str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y", "-i", str(mp3),
                    "-af", TRIM, "-ar", SR, "-ac", "2", "-c:a", "pcm_s16le", str(wav)], check=True)


def silence(seconds: float, out_wav: Path) -> None:
    subprocess.run([str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                    "-i", f"anullsrc=r={SR}:cl=stereo", "-t", f"{seconds:.3f}",
                    "-c:a", "pcm_s16le", str(out_wav)], check=True)


def _gap(work: Path, tag: str, seconds: float) -> Path:
    p = work / f"{tag}.wav"
    if not p.exists():
        silence(seconds, p)
    return p


def _has_words(text: str) -> bool:
    return any(ch.isalnum() or "\u4e00" <= ch <= "\u9fff" for ch in text)


def bump_rate(rate: str, delta: int) -> str:
    """把 "+2%" / "-4%" 这类字符串整体加上 delta 个百分点。"""
    if not delta:
        return rate
    try:
        base = int(str(rate).replace("%", "").replace("+", ""))
    except ValueError:
        base = 0
    return f"{max(-40, min(40, base + delta)):+d}%"


def split_stress(text: str, words: list[str]) -> list[tuple[str, bool]]:
    """按重音词切开块，返回 [(片段, 是否重读)]；纯标点片段并回相邻块。"""
    if not words:
        return [(text, False)]
    for w in words:
        if w and w in text:
            i = text.index(w)
            parts: list[tuple[str, bool]] = []
            if text[:i].strip():
                parts.append((text[:i], False))
            parts.append((w, True))
            if text[i + len(w):].strip():
                parts.append((text[i + len(w):], False))
            merged: list[list] = []
            for frag, hot in parts:
                if not _has_words(frag):
                    if merged:
                        merged[-1][0] += frag
                    else:
                        merged.append([frag, hot])
                else:
                    merged.append([frag, hot])
            result = [(f, h) for f, h in merged if _has_words(f)]
            if len(result) == 1:
                result = [(text, False)]
            return result
    return [(text, False)]


def render_piece(text: str, d: dict, tag: str, work: Path, emphasise: bool = False,
                 rate_bump: int = 0) -> Path:
    mp3 = work / f"{tag}.mp3"
    wav = work / f"{tag}.wav"
    if emphasise:
        tts(text, d["voice"], bump_rate(STRESS_RATE, rate_bump), STRESS_PITCH, STRESS_VOLUME, mp3)
    else:
        tts(text, d["voice"], bump_rate(d["rate"], rate_bump), d["pitch"], d["volume"], mp3)
    to_wav(mp3, wav)
    return wav


def concat(items: list[Path], out: Path) -> Path:
    lst = out.with_suffix(".txt")
    lst.write_text("\n".join(f"file '{x.as_posix()}'" for x in items), encoding="utf-8")
    subprocess.run([str(FFMPEG), "-hide_banner", "-loglevel", "error", "-y", "-f", "concat",
                    "-safe", "0", "-i", str(lst), "-ar", SR, "-ac", "2",
                    "-c:a", "pcm_s16le", str(out)], check=True)
    return out


def fmt_ts(sec: float) -> str:
    sec = max(0.0, sec)
    h, m = int(sec // 3600), int((sec % 3600) // 60)
    s, ms = int(sec % 60), int(round((sec - int(sec)) * 1000))
    if ms == 1000:
        ms, s = 0, s + 1
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_line(line: dict, work: Path, rate_bump: int = 0,
               pause_scale: float = 1.0) -> tuple[Path, list[dict]]:
    idx = line["index"]
    pieces: list[Path] = []
    detail: list[dict] = []
    for ci, chunk in enumerate(line["chunks"]):
        segs = split_stress(chunk["text"], chunk.get("stress", []))
        for si, (frag, hot) in enumerate(segs):
            wav = render_piece(frag, line, f"l{idx:02d}_c{ci}_s{si}", work,
                               emphasise=hot, rate_bump=rate_bump)
            dur = probe(wav)
            pieces.append(wav)
            detail.append({"chunk": ci, "text": frag, "stress": bool(hot),
                           "duration": round(dur, 3)})
            if si < len(segs) - 1:
                g = STRESS_GAP * pause_scale
                pieces.append(_gap(work, f"l{idx:02d}_c{ci}_s{si}_g{g:.2f}", g))
                detail.append({"chunk": ci, "text": "[气口]", "stress": False,
                               "duration": round(g, 3)})
        pause = float(chunk.get("pause", 0.12)) * pause_scale
        if pause > 0:
            pieces.append(_gap(work, f"l{idx:02d}_c{ci}_p{pause:.2f}", pause))
    out = concat(pieces, work / f"line_{idx:02d}.wav")
    return out, detail


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("-Spec", required=True, help="导演指令 JSON 路径")
    ap.add_argument("-Out", required=True, help="输出整条旁白 wav 路径")
    ap.add_argument("-Limit", type=int, default=999, help="只跑前 N 行，调试用")
    ap.add_argument("-PauseScale", type=float, default=1.0, help="气口时长整体缩放，控总时长")
    ap.add_argument("-RateBump", type=int, default=0, help="整体速率加几个百分点，控总时长")
    args = ap.parse_args()

    spec_path = Path(args.Spec).resolve()
    out_wav = Path(args.Out).resolve()
    plan = json.loads(spec_path.read_text(encoding="utf-8"))
    lead = float(plan.get("lead", 0.10))
    gap = float(plan.get("gap", 0.12))
    work = out_wav.parent / "parts"
    work.mkdir(parents=True, exist_ok=True)

    segments: list[dict] = []
    details: list[dict] = []
    for line in plan["lines"][: args.Limit]:
        wav, detail = build_line(line, work, rate_bump=args.RateBump,
                                 pause_scale=args.PauseScale)
        dur = probe(wav)
        segments.append({"index": line["index"], "text": line["text"],
                         "duration": round(dur, 3), "file": str(wav),
                         "voice": line["voice"], "rate": bump_rate(line["rate"], args.RateBump),
                         "pitch": line["pitch"], "volume": line["volume"],
                         "emotion": line.get("emotion", "")})
        details.append({"index": line["index"], "pieces": detail})

    items: list[Path] = [_gap(work, "lead", lead)]
    for i, seg in enumerate(segments):
        items.append(Path(seg["file"]))
        if i < len(segments) - 1:
            items.append(_gap(work, "gap", gap))
    nar = concat(items, out_wav)

    cur = lead
    offsets: list[float] = []
    blocks: list[str] = []
    for seg in segments:
        offsets.append(round(cur, 3))
        blocks.append(f"{seg['index'] + 1}\n{fmt_ts(cur)} --> {fmt_ts(cur + seg['duration'])}\n{seg['text']}\n")
        cur += seg["duration"] + gap
    total = round(probe(nar), 3)

    vm = {"audio": str(nar), "total_duration": total,
          "lead": lead, "gap": gap, "segments": segments,
          "offsets": offsets, "pieces": details}
    (out_wav.parent / "voice_direct_map.json").write_text(
        json.dumps(vm, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_wav.with_suffix(".srt")).write_text("\n".join(blocks), encoding="utf-8")
    print(json.dumps({"total": total, "lines": len(segments), "offsets": offsets},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
