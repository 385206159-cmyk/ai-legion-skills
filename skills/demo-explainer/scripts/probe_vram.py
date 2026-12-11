# -*- coding: utf-8 -*-
"""真实显存实测：跑一个任务，同时每 0.4s 采 nvidia-smi，产出 vram_probe.csv。

为什么必须真采：片子里所有显存数字要能对上，编的数字一被观众追问就崩。

用法（两种）：
  1) 采任意命令（推荐）：
     python probe_vram.py --out work --cmd "python gen.py" --shot assets/probe_shot.png
  2) 不带 --cmd：默认用 SDXL 在本机出一张 1024 图当负载，顺带就是画面素材
     python probe_vram.py --out work

输出：<out>/vram_probe.csv，列 t,vram_mib,gpu_pct
"""
import argparse
import csv
import os
import subprocess
import threading
import time

SMI = r"C:\Windows\System32\nvidia-smi.exe"
CKPT = r"F:\Comfy-Desktop\ComfyUI-Shared\models\checkpoints\RealVisXL_V4.0.fixed.safetensors"

stop = threading.Event()
rows = []


def sampler():
    t0 = time.time()
    while not stop.is_set():
        try:
            r = subprocess.run([SMI, "--query-gpu=memory.used,utilization.gpu",
                                "--format=csv,noheader,nounits"],
                               capture_output=True, text=True, timeout=5)
            p = [x.strip() for x in r.stdout.strip().split(",")]
            rows.append((round(time.time() - t0, 2), int(p[0]), int(p[1])))
        except Exception:
            pass
        time.sleep(0.4)


def run_sdxl(shot):
    import torch
    from diffusers import StableDiffusionXLPipeline
    pipe = StableDiffusionXLPipeline.from_single_file(
        CKPT, torch_dtype=torch.float16, local_files_only=True, use_safetensors=True)
    pipe.to("cuda")
    if hasattr(pipe, "enable_vae_slicing"):
        pipe.enable_vae_slicing()
    g = torch.Generator(device="cpu").manual_seed(20261211)
    img = pipe(prompt="a graphics card with large heatsink on an anti static mat, "
                      "dark desk, warm lamp light, photorealistic, 35mm",
               negative_prompt="text, watermark, cartoon",
               width=1024, height=1024, num_inference_steps=30, guidance_scale=5.5,
               generator=g).images[0]
    if shot:
        os.makedirs(os.path.dirname(shot), exist_ok=True)
        img.save(shot)
        print("SAVED", shot, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="work")
    ap.add_argument("--cmd", default="")
    ap.add_argument("--shot", default="")
    a = ap.parse_args()

    os.makedirs(a.out, exist_ok=True)
    csvp = os.path.join(a.out, "vram_probe.csv")
    th = threading.Thread(target=sampler, daemon=True)
    th.start()

    if a.cmd:
        print("RUN", a.cmd, flush=True)
        subprocess.run(a.cmd, shell=True)
    else:
        run_sdxl(a.shot or os.path.join(a.out, "probe_shot.png"))
    time.sleep(1.2)
    stop.set()
    th.join(timeout=3)

    with open(csvp, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t", "vram_mib", "gpu_pct"])
        w.writerows(rows)
    vs = [r[1] for r in rows] or [0]
    print("SAVED", csvp, "samples", len(rows), "peak", max(vs), "MiB", "min", min(vs))


if __name__ == "__main__":
    main()
