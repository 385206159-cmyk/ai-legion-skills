"""
提交 MiniMax H3 音驱动数字人生成任务到本地 ComfyUI，并轮询到出片。

用法（Windows PowerShell）：
  & $py submit_h3.py --image shop_owner.png --audio vo1.mp3 --seed 771206 --length 90

关键点（都踩过坑，别改）：
  * 尺寸只给方图 768×768。1024 会让 H3 自己推镜成大特写。
  * 绝不能把方图塞竖版画布：H3 对 first_frame 走 _resize(...,"disabled")，
    注释原文 "geometry anchor: plain stretch to canvas"，直接拉伸铺满 = 横向压 43%。
  * 必须接 CreateVideo 再进 SaveVideo，否则报 return_type_mismatch。
  * 音轨不要用（audio VAE 会重建，与原声 r≈-0.017），只取画面。
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

sys.stdout.reconfigure(encoding="utf-8")

DEFAULT_MODELS = {
    "unet": "minimax_h3_ref2va_pruned_int8_convrot.safetensors",
    "lora": "minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors",
    "clip": "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
    "vae": "minimax_h3_video_vae_fp16.safetensors",
    "audio_vae": "minimax_h3_audio_vae_fp32.safetensors",
}


def build_prompt(a):
    m = DEFAULT_MODELS
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": a.unet, "weight_dtype": "default"}},
        "2": {"class_type": "LoraLoaderModelOnly",
              "inputs": {"model": ["1", 0], "lora_name": a.lora, "strength_model": 1.0}},
        "3": {"class_type": "CLIPLoader",
              "inputs": {"clip_name": a.clip, "type": "minimax", "device": "default"}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": a.vae}},
        "5": {"class_type": "VAELoader", "inputs": {"vae_name": a.audio_vae}},
        "6": {"class_type": "LoadImage", "inputs": {"image": a.image}},
        "7": {"class_type": "MiniMaxH3ImageToVideo",
              "inputs": {"clip": ["3", 0], "vae": ["4", 0], "prompt": a.prompt,
                         "width": a.size, "height": a.size,
                         "length": a.length, "first_frame": ["6", 0]}},
        "8": {"class_type": "LoadAudio", "inputs": {"audio": a.audio}},
        "9": {"class_type": "MiniMaxH3AddGuide",
              "inputs": {"positive": ["7", 0], "latent": ["7", 1], "frame_idx": 0,
                         "vae": ["4", 0], "audio_vae": ["5", 0], "audio": ["8", 0]}},
        "10": {"class_type": "RandomNoise", "inputs": {"noise_seed": a.seed}},
        "11": {"class_type": "BasicScheduler",
               "inputs": {"model": ["2", 0], "scheduler": "simple", "steps": a.steps, "denoise": 1.0}},
        "12": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "res_multistep"}},
        "13": {"class_type": "BasicGuider", "inputs": {"model": ["2", 0], "conditioning": ["9", 0]}},
        "14": {"class_type": "SamplerCustomAdvanced",
               "inputs": {"noise": ["10", 0], "guider": ["13", 0], "sampler": ["12", 0],
                          "sigmas": ["11", 0], "latent_image": ["7", 1]}},
        "15": {"class_type": "VAEDecode", "inputs": {"samples": ["14", 0], "vae": ["4", 0]}},
        "16": {"class_type": "CreateVideo", "inputs": {"images": ["15", 0], "fps": float(a.fps)}},
        "17": {"class_type": "SaveVideo",
               "inputs": {"video": ["16", 0], "filename_prefix": a.prefix,
                          "format": "auto", "codec": "auto"}},
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--image", required=True, help="input 目录里的图片文件名")
    p.add_argument("--audio", required=True, help="input 目录里的音频文件名")
    p.add_argument("--prompt-file", default="", help="提示词文本文件；不填用内置")
    p.add_argument("--prompt", default="", help="直接给提示词，优先级高于 prompt-file")
    p.add_argument("--seed", type=int, default=771206)
    p.add_argument("--length", type=int, default=90, help="帧数，走 17k+5 网格：90≈3.75s、124≈5s")
    p.add_argument("--size", type=int, default=768, help="方图边长，别改 1024")
    p.add_argument("--steps", type=int, default=8)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--prefix", default="h3dna/clip")
    p.add_argument("--port", type=int, default=8190)
    p.add_argument("--pid-file", default="", help="把 prompt_id 写到这里，方便后续查询")
    p.add_argument("--wait", action="store_true", help="阻塞轮询到出片")
    p.add_argument("--timeout", type=int, default=2400)
    for k, v in DEFAULT_MODELS.items():
        p.add_argument("--" + k.replace("_", "-"), default=v)
    a = p.parse_args()

    if a.size not in (768,):
        print(f"[警告] size={a.size}：1024 实测会触发 H3 自行推镜，首选 768", flush=True)

    if a.prompt:
        a.prompt = a.prompt
    elif a.prompt_file:
        with open(a.prompt_file, "r", encoding="utf-8") as f:
            a.prompt = f.read().strip()

    base = f"http://127.0.0.1:{a.port}"
    body = json.dumps({"prompt": build_prompt(a), "client_id": str(uuid.uuid4())},
                      ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(base + "/prompt", data=body,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            res = json.load(r)
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode("utf-8", "ignore")[:1600])
        return 1

    pid = res["prompt_id"]
    print("提交成功 pid =", pid)
    if a.pid_file:
        os.makedirs(os.path.dirname(a.pid_file) or ".", exist_ok=True)
        with open(a.pid_file, "w", encoding="utf-8") as f:
            f.write(pid)

    if not a.wait:
        return 0

    t0 = time.time()
    while time.time() - t0 < a.timeout:
        try:
            with urllib.request.urlopen(f"{base}/history/{pid}", timeout=10) as r:
                h = json.load(r)
        except Exception:
            h = {}
        if h.get(pid):
            out = h[pid].get("outputs") or {}
            for nid, o in out.items():
                for im in (o.get("images") or []):
                    if str(im.get("filename", "")).endswith((".mp4", ".webm", ".mkv")):
                        print("出片:", os.path.join(im.get("subfolder", ""), im["filename"]))
            print("耗时 %.1fs" % (time.time() - t0))
            return 0
        print(f"  等待 {int(time.time()-t0)}s", flush=True)
        time.sleep(20)
    print("超时未完成，用 --pid-file 里的 pid 去 /history 继续查")
    return 1


if __name__ == "__main__":
    sys.exit(main())
