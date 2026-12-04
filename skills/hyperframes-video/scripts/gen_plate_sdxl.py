# -*- coding: utf-8 -*-
"""本地 SDXL 出素材（ComfyUI 起不来时的等价通道，GPU 直出，零云端积分）。

用法：
  python gen_plate_sdxl.py --prompt "dark textile mill, steel looms, warm side light" ^
      --neg "text, watermark, people" --w 832 --h 1216 --steps 30 --cfg 5.5 ^
      --out F:\out\plate.png --seed 20261203

要点：
- 必须用带 CUDA 的 Python（本机 F:\cc\vp\models\acestep_venv\Scripts\python.exe，torch 2.6+cu124）
- 单文件权重要有 diffusers 配置；国内直连 HF 会失败，先设 HF_ENDPOINT=https://hf-mirror.com
- SDXL 竖版安全尺寸 832x1216；出 1080x1920 片用 object-fit: cover 铺满即可
- ComfyUI Desktop 的 standalone-env 目前没有 torch，不要用它跑
"""
import argparse
import os
import torch
from diffusers import StableDiffusionXLPipeline

DEFAULT_CKPT = r"F:\Comfy-Desktop\ComfyUI-Shared\models\checkpoints\RealVisXL_V4.0.fixed.safetensors"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--neg", default="text, watermark, logo, letters, people, hands, lowres, blurry, "
                                     "cartoon, illustration, oversaturated, deformed")
    ap.add_argument("--w", type=int, default=832)
    ap.add_argument("--h", type=int, default=1216)
    ap.add_argument("--steps", type=int, default=30)
    ap.add_argument("--cfg", type=float, default=5.5)
    ap.add_argument("--seed", type=int, default=20261203)
    ap.add_argument("--ckpt", default=DEFAULT_CKPT)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    pipe = StableDiffusionXLPipeline.from_single_file(
        a.ckpt, torch_dtype=torch.float16, local_files_only=True, use_safetensors=True
    )
    pipe.to("cuda")
    pipe.enable_vae_slicing()
    g = torch.Generator(device="cpu").manual_seed(a.seed)
    img = pipe(prompt=a.prompt, negative_prompt=a.neg, width=a.w, height=a.h,
               num_inference_steps=a.steps, guidance_scale=a.cfg, generator=g).images[0]
    img.save(a.out)
    print("SAVED", a.out, os.path.getsize(a.out))


if __name__ == "__main__":
    main()
