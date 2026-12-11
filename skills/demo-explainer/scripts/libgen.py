# -*- coding: utf-8 -*-
"""素材库生成器（ComfyUI API 版）：按 manifest.json 出图，走本机 8190，显存由 ComfyUI 自己管。

为什么不用 diffusers 直跑：4070 Ti SUPER 16G 上单文件 SDXL 直跑会顶满显存、交换到共享内存，
实测单张从 8s 劣化到几分钟甚至卡死；ComfyUI 常驻管理显存，同机同权重稳定 8~10s/张。

约束（写死在流程里）：
  - kind=render 的图只能当环境/氛围，**不得做能力证据**；
  - 出图不带文字、不带 logo（负向提示词已包含）；
  - 已存在的不重出，除非 --force。

用法：
  python libgen.py --lib <library目录>
  python libgen.py --lib <library目录> --only hw-01,rack-02
  python libgen.py --lib <library目录> --steps 28 --force
"""
import argparse
import json
import os
import time
import urllib.parse
import urllib.request
import uuid

API = "http://127.0.0.1:8190"
CKPT = "RealVisXL_V4.0.fixed.safetensors"


def post(path, payload):
    req = urllib.request.Request(API + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=30).read())


def get(path):
    return json.loads(urllib.request.urlopen(API + path, timeout=30).read())


def workflow(it, steps, seed):
    return {
        "4": {"class_type": "CheckpointLoaderSimple",
              "inputs": {"ckpt_name": CKPT}},
        "5": {"class_type": "EmptyLatentImage",
              "inputs": {"width": it.get("w", 1024), "height": it.get("h", 1024), "batch_size": 1}},
        "6": {"class_type": "CLIPTextEncode",
              "inputs": {"text": it["prompt"], "clip": ["4", 1]}},
        "7": {"class_type": "CLIPTextEncode",
              "inputs": {"text": it.get("neg", ""), "clip": ["4", 1]}},
        "3": {"class_type": "KSampler",
              "inputs": {"seed": seed, "steps": steps, "cfg": 5.5,
                         "sampler_name": "dpmpp_2m", "scheduler": "karras",
                         "denoise": 1.0, "model": ["4", 0],
                         "positive": ["6", 0], "negative": ["7", 0],
                         "latent_image": ["5", 0]}},
        "8": {"class_type": "VAEDecode",
              "inputs": {"samples": ["3", 0], "vae": ["4", 2]}},
        "9": {"class_type": "SaveImage",
              "inputs": {"filename_prefix": "lib/" + it["id"], "images": ["8", 0]}},
    }


def wait_done(pid, timeout=900):
    t0 = time.time()
    while time.time() - t0 < timeout:
        h = get("/history/" + pid)
        if pid in h:
            return h[pid]
        time.sleep(1.5)
    raise TimeoutError(pid)


def fetch(image, dest):
    q = urllib.parse.urlencode({"filename": image["filename"],
                                "subfolder": image.get("subfolder", ""),
                                "type": image.get("type", "output")})
    data = urllib.request.urlopen(API + "/view?" + q, timeout=120).read()
    with open(dest, "wb") as f:
        f.write(data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lib", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--steps", type=int, default=28)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    with open(os.path.join(a.lib, "manifest.json"), encoding="utf-8") as f:
        items = json.load(f)["items"]
    if a.only:
        want = set(x.strip() for x in a.only.split(",") if x.strip())
        items = [i for i in items if i["id"] in want]

    todo, skip = [], 0
    for it in items:
        if a.force or not os.path.exists(os.path.join(a.lib, it["cat"], it["id"] + ".png")):
            todo.append(it)
        else:
            skip += 1
    print("todo %d of %d (skip %d)" % (len(todo), len(items), skip), flush=True)
    if not os.path.exists(os.path.join(a.lib, ".comfy_ok")):
        try:
            get("/system_stats")
        except Exception as e:
            print("ComfyUI 8190 不可用：", e, flush=True)
            return

    for n, it in enumerate(todo, 1):
        seed = abs(hash(it["id"])) % 999999
        t0 = time.time()
        pid = post("/prompt", {"prompt": workflow(it, a.steps, seed),
                               "client_id": uuid.uuid4().hex})["prompt_id"]
        res = wait_done(pid)
        imgs = [v for node in res.get("outputs", {}).values() for v in node.get("images", [])]
        if not imgs:
            print("FAIL %s 无输出" % it["id"], flush=True)
            continue
        outdir = os.path.join(a.lib, it["cat"])
        os.makedirs(outdir, exist_ok=True)
        dest = os.path.join(outdir, it["id"] + ".png")
        fetch(imgs[0], dest)
        print("%d/%d SAVED %s %dx%d %.1fs" % (n, len(todo), it["id"], it.get("w", 1024),
                                              it.get("h", 1024), time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
