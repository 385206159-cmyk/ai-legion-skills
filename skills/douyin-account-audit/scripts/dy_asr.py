#!/usr/bin/env python3
"""抖音视频批量转写：VAD 分句 + SenseVoice int8，长段自动切成 <=6s 小块，保证每个句子有时间点。

用法：
  python dy_asr.py <目录或单个mp4> <输出目录> [--max-seg 6] [--threads 4]

产物：
  <输出目录>/<aweme_id>/sentences.json   [{"start":, "end":, "text":}, ...]
  <输出目录>/<aweme_id>/transcript.txt   与 sentences.json 同源的 `秒 -- 秒: 文本`
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import tempfile
import wave

import numpy as np
import sherpa_onnx

MODEL = "sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17"
SR = 16000
ASR_DIR = pathlib.Path.home() / ".cache/zm-talk-visual/asr"
FFMPEG = "ffmpeg"


def read_wav(path: pathlib.Path) -> np.ndarray:
    with wave.open(str(path), "rb") as w:
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def vad_segments(samples: np.ndarray, threads: int):
    cfg = sherpa_onnx.VadModelConfig()
    cfg.silero_vad.model = str(ASR_DIR / "silero_vad.onnx")
    cfg.silero_vad.threshold = 0.5
    cfg.silero_vad.min_silence_duration = 0.25
    cfg.silero_vad.min_speech_duration = 0.2
    cfg.silero_vad.max_speech_duration = 6.0
    cfg.sample_rate = SR
    cfg.num_threads = threads
    vad = sherpa_onnx.VoiceActivityDetector(cfg, buffer_size_in_seconds=180)
    out = []
    chunk = SR
    for i in range(0, len(samples), chunk):
        vad.accept_waveform(samples[i:i + chunk])
        while not vad.empty():
            seg = vad.front
            out.append((seg.start / SR, (seg.start + len(seg.samples)) / SR, np.array(seg.samples)))
            vad.pop()
    vad.flush()
    while not vad.empty():
        seg = vad.front
        out.append((seg.start / SR, (seg.start + len(seg.samples)) / SR, np.array(seg.samples)))
        vad.pop()
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src", type=pathlib.Path, help="mp4 文件或包含 mp4 的目录")
    ap.add_argument("out", type=pathlib.Path)
    ap.add_argument("--max-seg", type=float, default=6.0, help="单句上限秒数，超长自动切")
    ap.add_argument("--threads", type=int, default=4)
    a = ap.parse_args()

    if not (ASR_DIR / MODEL / "model.int8.onnx").exists():
        raise SystemExit(f"未找到 ASR 模型：{ASR_DIR / MODEL}")

    videos = [a.src] if a.src.is_file() else sorted(a.src.glob("*.mp4"))
    if not videos:
        raise SystemExit("没有找到 mp4")

    rec = sherpa_onnx.OfflineRecognizer.from_sense_voice(
        model=str(ASR_DIR / MODEL / "model.int8.onnx"),
        tokens=str(ASR_DIR / MODEL / "tokens.txt"),
        num_threads=a.threads, use_itn=True, language="auto")

    for video in videos:
        dst = a.out / video.stem
        dst.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            wav = pathlib.Path(tmp) / "a.wav"
            r = subprocess.run([FFMPEG, "-loglevel", "error", "-y", "-i", str(video),
                                "-vn", "-ac", "1", "-ar", str(SR), str(wav)],
                               capture_output=True, text=True)
            if r.returncode != 0:
                print(f"[skip] {video.name} 提取音轨失败：{r.stderr[-200:]}")
                continue
            samples = read_wav(wav)

        segs = vad_segments(samples, a.threads)
        sents = []
        for st, en, seg in segs:
            # 长段强制切块，保住时间点精度
            dur = en - st
            if dur > a.max_seg:
                n = int(np.ceil(dur / a.max_seg))
                step = len(seg) // n
                pieces = [(st + i * step / SR, st + (i + 1) * step / SR, seg[i * step:(i + 1) * step])
                          for i in range(n)]
            else:
                pieces = [(st, en, seg)]
            for s0, s1, p in pieces:
                if len(p) < int(0.3 * SR):
                    continue
                stream = rec.create_stream()
                stream.accept_waveform(SR, p)
                rec.decode_stream(stream)
                txt = (stream.result.text or "").strip()
                if txt:
                    sents.append({"start": round(s0, 2), "end": round(s1, 2), "text": txt})

        (dst / "sentences.json").write_text(json.dumps(sents, ensure_ascii=False, indent=1), encoding="utf-8")
        (dst / "transcript.txt").write_text(
            "\n".join(f"{s['start']:.2f} -- {s['end']:.2f}: {s['text']}" for s in sents) + "\n",
            encoding="utf-8")
        print(f"[asr] {video.name} -> {len(sents)} 句")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
