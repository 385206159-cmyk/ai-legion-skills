"""dh-explainer 主流水线：故事片（无人声）→ 数字人讲解版（全屏开场 → 圆形 PIP 常驻）。

一条命令跑完全部阶段，也可单跑某一段。所有路径来自项目根的 film.json。

用法：
  python dh_pipeline.py <film.json> --stage vo|clean|anchor|clips|hd|copy|ts|mix|render|mux|qc|all
  例：python dh_pipeline.py film.json --stage all
       python dh_pipeline.py film.json --stage clips --only 3,4

阶段含义：
  vo      逐句 TTS（edge-tts）→ 单句 wav + timeline.json + 拼整轨 vo_full.wav
  clean   去 AI 味链（调 h3-digital-human/scripts/voice_clean.py --mode room）→ vo_clean.wav
  anchor  ComfyUI 出 768 方图锚图（数字人首帧）
  clips   逐句提交 H3 数字人片段（同 seed，锁机位），存入 digital/clip_XX.mp4
  hd      指定片段超分到 1080（只给全屏/PIP 大窗用），存入 video/public/dh/
  copy    把片段拷进 Remotion public/dh/，底层主片拷成 public/base.mp4
  ts      按 timeline.json 生成 src/film/<Comp>.tsx（SEGS 帧号自动算，无需手改）
  mix     底层主片音轨压到 0.30 + 人声 → loudnorm -15 → audio/mix.wav
  render  Remotion 渲染无声画面 → out/picture.mp4
  mux     画面 + 混音 → 成片 out/<out_name>
  qc      机检门：时长/帧数/响度/真峰/语音频带相关（<0.90 直接判失败）+ 抽帧
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import shutil
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")


def load_cfg(path: str) -> dict:
    with open(path, encoding="utf-8-sig") as f:
        cfg = json.load(f)
    cfg.setdefault("fps", 24)
    cfg.setdefault("rate", "+2%")
    cfg.setdefault("pitch", "-3Hz")
    cfg.setdefault("seed", 771206)
    cfg.setdefault("hd_clips", [1])
    cfg.setdefault("comp", "DhExplain")
    cfg.setdefault("tts_lines_dir", "audio/vo")
    cfg.setdefault("digital_dir", "digital")
    cfg.setdefault("public_dh", "video/public/dh")
    cfg.setdefault("public_base", "video/public/base.mp4")
    cfg.setdefault("picture", "out/picture.mp4")
    cfg.setdefault("mix", "audio/mix.wav")
    cfg.setdefault("qc_frames", [0.3, 3.0, 7.2, 7.5, 12.0, 20.0, 27.0, 29.6])
    return cfg


def P(cfg: dict, rel: str) -> str:
    if os.path.isabs(rel):
        return rel
    return os.path.join(cfg["root"], rel)


def run(cmd, quiet=True, check=True):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if check and r.returncode != 0:
        print(" ".join(str(c) for c in cmd)[:400])
        print(r.stderr[-900:])
        raise SystemExit(1)
    return r


def dur_of(ffprobe, path):
    r = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", path], capture_output=True, text=True)
    return float(r.stdout.strip())


# ───────────────────────── stage: vo ─────────────────────────
def stage_vo(cfg):
    ff = cfg["ffmpeg"]
    out_dir = P(cfg, cfg["tts_lines_dir"])
    os.makedirs(out_dir, exist_ok=True)
    grid = [17 * k + 5 for k in range(2, 20)]
    grid = [g for g in grid if g <= int(cfg["fps"] * cfg.get("max_shot_sec", 5.0))]
    segs, t = [], 0.0
    for i, text in enumerate(cfg["lines"], 1):
        mp3 = os.path.join(out_dir, f"line_{i:02d}.mp3")
        wav = os.path.join(out_dir, f"line_{i:02d}.wav")

        async def _tts():
            import edge_tts
            await edge_tts.Communicate(text, cfg["voice"], rate=cfg["rate"],
                                       pitch=cfg["pitch"]).save(mp3)
        asyncio.run(_tts())
        run([ff, "-y", "-v", "error", "-i", mp3, "-ac", "1", "-ar", "48000",
             "-af", "highpass=70,lowpass=14000", wav])
        d = dur_of(cfg["ffprobe"], wav)
        need = int(d * cfg["fps"]) + 3
        length = next((g for g in grid if g >= need), None)
        if length is None:
            raise SystemExit(f"第 {i} 句 {d:.2f}s 超过单镜上限，请先改短文案（当前网格上限 {grid[-1]} 帧）")
        segs.append({"i": i, "text": text, "dur": round(d, 3), "length": length,
                     "start": round(t, 3), "sec": round(length / cfg["fps"], 3),
                     "from": int(round(t * cfg["fps"])), "to": int(round(t * cfg["fps"])) + length})
        t += length / cfg["fps"]

    frames = int(round(t * cfg["fps"]))
    total_frames = int(cfg.get("total_frames") or cfg.get("total_sec", 30) * cfg["fps"])
    if frames > total_frames:
        raise SystemExit(f"口播 {frames} 帧 > 成片 {total_frames} 帧，先压文案/提语速")
    meta = {"voice": cfg["voice"], "fps": cfg["fps"], "total": round(t, 3),
            "frames": frames, "film_frames": total_frames, "segs": segs}
    with open(os.path.join(out_dir, "timeline.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print(json.dumps(segs, ensure_ascii=False, indent=1))
    print(f"口播 {t:.3f}s = {frames} 帧 / 成片 {total_frames} 帧")

    args, filters = [ff, "-y", "-v", "error"], []
    for k, s in enumerate(segs):
        args += ["-i", os.path.join(out_dir, f"line_{s['i']:02d}.wav")]
        pad = max(0.0, (s["sec"] - s["dur"]) / 2.0)
        filters.append(f"[{k}:a]adelay={int(pad*1000)}|{int(pad*1000)},"
                       f"apad=pad_dur={s['sec']:.3f},atrim=0:{s['sec']:.3f}[a{k}]")
    filters.append("".join(f"[a{k}]" for k in range(len(segs))) +
                   f"concat=n={len(segs)}:v=0:a=1[out]")
    vo_full = os.path.join(out_dir, "vo_full.wav")
    run(args + ["-filter_complex", ";".join(filters), "-map", "[out]",
                "-ar", "48000", "-ac", "1", vo_full])
    print("整轨:", vo_full, "%.3fs" % dur_of(cfg["ffprobe"], vo_full))


# ───────────────────────── stage: clean ─────────────────────────
def stage_clean(cfg):
    h3 = cfg["h3_skill"]
    src = os.path.join(P(cfg, cfg["tts_lines_dir"]), "vo_full.wav")
    dst = os.path.join(P(cfg, cfg["tts_lines_dir"]), "vo_clean.wav")
    run([cfg["py"], os.path.join(h3, "scripts", "voice_clean.py"),
         "--in", src, "--out", dst, "--mode", "room"])
    print("voice_clean ->", dst, os.path.getsize(dst))


# ───────────────────────── stage: anchor ─────────────────────────
def stage_anchor(cfg):
    import time
    import urllib.request
    import uuid
    base, ckpt = cfg["comfy"], cfg["ckpt"]
    prefix = cfg.get("anchor_prefix", "anchor/dh")
    wf = {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": cfg["anchor_prompt"], "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": cfg.get("anchor_negative", ""), "clip": ["1", 1]}},
        "4": {"class_type": "EmptyLatentImage", "inputs": {"width": 768, "height": 768, "batch_size": 2}},
        "5": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0],
                                                   "latent_image": ["4", 0], "seed": cfg["anchor_seed"],
                                                   "steps": 30, "cfg": 5.5, "sampler_name": "dpmpp_2m",
                                                   "scheduler": "karras", "denoise": 1.0}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": prefix}},
    }
    req = urllib.request.Request(base + "/prompt",
                                data=json.dumps({"prompt": wf, "client_id": str(uuid.uuid4())}).encode(),
                                headers={"Content-Type": "application/json"})
    pid = json.load(urllib.request.urlopen(req, timeout=60))["prompt_id"]
    print("anchor pid", pid, flush=True)
    t0 = time.time()
    while time.time() - t0 < 900:
        try:
            h = json.load(urllib.request.urlopen(f"{base}/history/{pid}", timeout=10))
        except Exception:
            h = {}
        if h.get(pid):
            print(json.dumps(h[pid]["outputs"], ensure_ascii=False))
            return
        time.sleep(6)
    raise SystemExit("anchor 超时")


# ───────────────────────── stage: clips ─────────────────────────
def stage_clips(cfg, only=None):
    import time
    import urllib.request
    tl = json.load(open(os.path.join(P(cfg, cfg["tts_lines_dir"]), "timeline.json"), encoding="utf-8"))
    h3 = cfg["h3_skill"]
    comfy_in, comfy_out = cfg["comfy_input"], cfg["comfy_output"]
    dest = P(cfg, cfg["digital_dir"])
    os.makedirs(dest, exist_ok=True)
    os.makedirs(os.path.join(comfy_in, "anchor"), exist_ok=True)

    anchor_src = os.path.join(comfy_out, "anchor", cfg["anchor_file"])
    if not os.path.isfile(anchor_src):
        raise SystemExit("找不到锚图: " + anchor_src)
    shutil.copy2(anchor_src, os.path.join(comfy_in, cfg["anchor_file_in"]))
    for s in tl["segs"]:
        shutil.copy2(os.path.join(P(cfg, cfg["tts_lines_dir"]), f"line_{s['i']:02d}.wav"),
                     os.path.join(comfy_in, f"vo_{s['i']:02d}.wav"))

    try:
        urllib.request.urlopen(urllib.request.Request(
            cfg["comfy"] + "/free",
            data=json.dumps({"unload_models": True, "free_memory": True}).encode(),
            headers={"Content-Type": "application/json"}), timeout=30).read()
        print("[free] ok")
    except Exception as e:
        print("[free] skip:", e)

    ids = only or [s["i"] for s in tl["segs"]]
    for s in tl["segs"]:
        if s["i"] not in ids:
            continue
        print(f"=== clip {s['i']:02d} length={s['length']} sec={s['sec']} {s['text']}", flush=True)
        prefix = f"dh/clip{s['i']:02d}"
        cmd = [cfg["py"], os.path.join(h3, "scripts", "submit_h3.py"),
               "--image", cfg["anchor_file_in"], "--audio", f"vo_{s['i']:02d}.wav",
               "--prompt", cfg["h3_prompt"], "--seed", str(cfg["seed"]),
               "--length", str(s["length"]), "--prefix", prefix,
               "--wait", "--timeout", "1800",
               "--pid-file", os.path.join(dest, f"pid_{s['i']:02d}.txt")]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
        print(r.stdout[-600:])
        if r.returncode != 0:
            print("[err]", r.stderr[-600:])
            raise SystemExit(1)
        cand = []
        for root, _, files in os.walk(os.path.join(comfy_out, "dh")):
            for f in files:
                if f.lower().endswith(".mp4") and f"clip{s['i']:02d}" in f:
                    p = os.path.join(root, f)
                    cand.append((os.path.getmtime(p), p))
        if not cand:
            raise SystemExit(f"clip {s['i']:02d} 没有产出 mp4")
        src = sorted(cand)[-1][1]
        dst = os.path.join(dest, f"clip_{s['i']:02d}.mp4")
        shutil.copy2(src, dst)
        print(f"[clip {s['i']:02d}] {dst} {os.path.getsize(dst)}B")


# ───────────────────────── stage: hd ─────────────────────────
def stage_hd(cfg, only=None):
    ff = cfg["ffmpeg"]
    d = P(cfg, cfg["digital_dir"])
    pubb = P(cfg, cfg["public_dh"])
    os.makedirs(pubb, exist_ok=True)
    ids = only or cfg["hd_clips"] or []
    for i in ids:
        src = os.path.join(d, f"clip_{i:02d}.mp4")
        raw = os.path.join(d, f"raw_{i:02d}")
        hd = os.path.join(d, f"hd_{i:02d}")
        for p in (raw, hd):
            shutil.rmtree(p, ignore_errors=True)
            os.makedirs(p)
        run([ff, "-y", "-v", "error", "-i", src, "-fps_mode", "passthrough",
             os.path.join(raw, "f_%04d.png")])
        run([cfg["py"], os.path.join(cfg["h3_skill"], "scripts", "upscale_realesrgan.py"),
             "--frames", raw, "--out", hd, "--final", str(cfg.get("hd_final", 1080))])
        dst = os.path.join(pubb, f"clip_{i:02d}.mp4")
        fc = ("[1:v]scale=1080:1080:flags=lanczos[pl];"
              "[0:v][pl]blend=all_expr='A*0.78+B*0.22',"
              "noise=alls=3:allf=t,unsharp=5:5:0.35:5:5:0.0,format=yuv420p[v]")
        run([ff, "-y", "-v", "error", "-framerate", "24", "-i", os.path.join(hd, "f_%04d.png"),
             "-framerate", "24", "-i", os.path.join(raw, "f_%04d.png"),
             "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-crf", "16",
             "-preset", "slow", dst])
        print(f"clip {i:02d} -> {dst} {os.path.getsize(dst)}B")


# ───────────────────────── stage: copy ─────────────────────────
def stage_copy(cfg):
    d = P(cfg, cfg["digital_dir"])
    pubb = P(cfg, cfg["public_dh"])
    os.makedirs(pubb, exist_ok=True)
    tl = json.load(open(os.path.join(P(cfg, cfg["tts_lines_dir"]), "timeline.json"), encoding="utf-8"))
    for s in tl["segs"]:
        i = s["i"]
        hd = os.path.join(pubb, f"clip_{i:02d}.mp4")
        if not os.path.isfile(hd):
            shutil.copy2(os.path.join(d, f"clip_{i:02d}.mp4"), hd)
    shutil.copy2(P(cfg, cfg["base"]), P(cfg, cfg["public_base"]))
    print("public/dh:", sorted(os.listdir(pubb)))
    print("public/base:", cfg["public_base"])


# ───────────────────────── stage: ts ─────────────────────────
def stage_ts(cfg):
    tl = json.load(open(os.path.join(P(cfg, cfg["tts_lines_dir"]), "timeline.json"), encoding="utf-8"))
    tpl = open(P(cfg, cfg["template"]), encoding="utf-8").read()
    rows = []
    keys = cfg.get("line_keys") or []
    fps = tl.get("fps") or cfg["fps"]
    for idx, s in enumerate(tl["segs"]):
        s.setdefault("from", int(round(s["start"] * fps)))
        s.setdefault("to", s["from"] + int(s["length"]))
        txt = s["text"].replace("'", "\\'")
        key = (keys[idx] if idx < len(keys) else (s.get("key") or txt[:4])).replace("'", "\\'")
        rows.append(f"  {{i: {s['i']}, text: '{txt}', key: '{key}', "
                    f"from: {s['from']}, to: {s['to']}, full: {str(s['i'] == 1).lower()}}},")
    body = "\n".join(rows)
    # 全屏开场覆盖前 intro_seg 句；PIP 从下一句起（默认第 3 句，即约 7.5s）
    n_intro = int(cfg.get("intro_seg", 2))
    intro_end = (tl["segs"][n_intro]["from"] if len(tl["segs"]) > n_intro
                 else int(cfg["total_sec"] * fps))
    film_frames = tl.get("film_frames") or int(cfg.get("total_sec", 30) * fps)
    out = (tpl.replace("__SEGS__", body)
              .replace("__FPS__", str(fps))
              .replace("__DURATION__", str(film_frames))
              .replace("__COMP__", cfg["comp"])
              .replace("__INTRO_END__", str(intro_end))
              .replace("__PIP_D__", str(cfg.get("pip_d", 256)))
              .replace("__KICKER__", cfg.get("kicker", ""))
              .replace("__TITLE_L1__", cfg.get("title_l1", ""))
              .replace("__TITLE_L2__", cfg.get("title_l2", ""))
              .replace("__SUB__", cfg.get("sub", ""))
              .replace("__BASE_SRC__", os.path.basename(cfg["public_base"])))
    dst = P(cfg, cfg.get("ts_out", "video/src/film/DhExplain.tsx"))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(out)
    print("ts ->", dst, len(out), "B")


# ───────────────────────── stage: mix ─────────────────────────
def stage_mix(cfg):
    total = cfg.get("total_sec", 30)
    fc = (f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume={cfg.get('bed_gain', 0.30)}[bed];"
          "[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.0,apad=whole_dur=%.1f[vo];"
          "[bed][vo]amix=inputs=2:duration=first:weights=1 1:normalize=0,"
          "alimiter=limit=0.90:level=false,loudnorm=I=-15:TP=-1.8:LRA=9[out]" % total)
    out = P(cfg, cfg["mix"])
    run([cfg["ffmpeg"], "-y", "-hide_banner", "-loglevel", "error",
         "-i", P(cfg, cfg["base"]),
         "-i", os.path.join(P(cfg, cfg["tts_lines_dir"]), "vo_clean.wav"),
         "-filter_complex", fc, "-map", "[out]", "-t", str(total), "-ar", "48000", "-ac", "2", out])
    print("mix ->", out, os.path.getsize(out))
    print("注意：人声轨必须作为 amix 的独立输入。用 sidechaincompress 把同一路 vo 同时接到"
          "main 和 sidechain 会让人声整轨消失（实测相关 r=-0.04），q c 阶段会拦住。")


# ───────────────────────── stage: render ─────────────────────────
def stage_render(cfg):
    proj = P(cfg, cfg["remotion_project"])
    pic = P(cfg, cfg["picture"])
    log = P(cfg, "out/render_dh.log")
    with open(log, "w", encoding="utf-8") as lf:
        r = subprocess.run(["npx", "remotion", "render", cfg["comp"], pic,
                            "--concurrency=4", "--crf=16", "--codec=h264",
                            "--pixel-format=yuv420p", "--log=error"],
                           cwd=proj, capture_output=True, text=True, encoding="utf-8",
                           errors="ignore", shell=True)
        lf.write((r.stdout or "") + "\n" + (r.stderr or ""))
    if r.returncode != 0:
        print("render 失败，日志:", log)
        print((r.stderr or "")[-800:])
        raise SystemExit(1)
    print("picture ->", pic, os.path.getsize(pic))


# ───────────────────────── stage: mux ─────────────────────────
def stage_mux(cfg):
    pic, mix = P(cfg, cfg["picture"]), P(cfg, cfg["mix"])
    out = P(cfg, cfg["out"])
    run([cfg["ffmpeg"], "-y", "-v", "error", "-i", pic, "-i", mix,
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         "-shortest", "-movflags", "+faststart", out])
    print("film ->", out, os.path.getsize(out))


# ───────────────────────── stage: qc ─────────────────────────
def stage_qc(cfg):
    import numpy as np
    film = P(cfg, cfg["out"])
    vo = os.path.join(P(cfg, cfg["tts_lines_dir"]), "vo_clean.wav")
    ff, ffp = cfg["ffmpeg"], cfg["ffprobe"]
    info = run([ffp, "-v", "error", "-show_entries",
                "format=duration:stream=width,height,r_frame_rate,nb_frames,codec_name",
                "-of", "json", film]).stdout
    j = json.loads(info)
    dur = float(j["format"]["duration"])
    vs = next(s for s in j["streams"] if s.get("codec_name") in ("h264", "hevc"))
    print(f"时长 {dur:.3f}s  画面 {vs['width']}x{vs['height']}  {vs['r_frame_rate']}  "
          f"帧数 {vs.get('nb_frames')}  体积 {os.path.getsize(film)}B")

    def band(p):
        r = subprocess.run([ff, "-v", "error", "-i", p, "-af", "highpass=300,lowpass=3000",
                            "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True)
        return np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768.0

    def env(x, hop=400):
        n = len(x) // hop
        return np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1))

    ea, eb = env(band(film)), env(band(vo))
    n = min(len(ea), len(eb))
    r = float(np.corrcoef(ea[:n], eb[:n])[0, 1])
    print(f"语音频带人声相关 r = {r:.3f}  （<0.90 判人声没进片）")
    if r < 0.90:
        raise SystemExit("QC FAIL: 人声未进入成片")

    loud = run([ff, "-hide_banner", "-i", film, "-af", "ebur128=peak=true", "-f", "null", "-"],
               check=False).stderr
    m = re.findall(r"I:\s+(-?\d+\.?\d*) LUFS", loud)
    tp = re.findall(r"Peak:\s+(-?\d+\.?\d*) dBFS", loud)
    i_lufs = float(m[-1]) if m else float("nan")
    peak = float(tp[-1]) if tp else float("nan")
    print(f"响度 I={i_lufs:.1f} LUFS  真峰 {peak:.1f} dBFS")
    if not (-17.0 <= i_lufs <= -14.0) or peak > -1.0:
        raise SystemExit("QC FAIL: 响度/真峰越界")

    qc = P(cfg, "out/qc")
    os.makedirs(qc, exist_ok=True)
    for t in cfg["qc_frames"]:
        run([ff, "-y", "-v", "error", "-ss", str(t), "-i", film, "-frames:v", "1",
             "-vf", "scale=960:-1", os.path.join(qc, f"f_{t}.png")])
    print("抽帧 ->", qc)
    print("QC PASS")


STAGES = {"vo": stage_vo, "clean": stage_clean, "anchor": stage_anchor,
          "clips": stage_clips, "hd": stage_hd, "copy": stage_copy,
          "ts": stage_ts, "mix": stage_mix, "render": stage_render,
          "mux": stage_mux, "qc": stage_qc}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--stage", default="all", choices=list(STAGES) + ["all"])
    ap.add_argument("--only", default="", help="clips/hd 只跑指定编号，逗号分隔")
    a = ap.parse_args()
    cfg = load_cfg(a.config)
    only = [int(x) for x in a.only.split(",")] if a.only else None

    order = ["vo", "clean", "anchor", "clips", "hd", "copy", "ts", "mix", "render", "mux", "qc"]
    stages = order if a.stage == "all" else [a.stage]
    for st in stages:
        print(f"\n===== stage {st} =====", flush=True)
        if st in ("clips", "hd"):
            STAGES[st](cfg, only)
        else:
            STAGES[st](cfg)


if __name__ == "__main__":
    main()
