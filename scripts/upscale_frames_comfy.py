# -*- coding: utf-8 -*-
"""用本机 ComfyUI(GPU) 对帧序列做 RealESRGAN x4 超分，输出 1080"""
import os, sys, glob, json, time, shutil, urllib.request, urllib.parse

COMFY = "http://127.0.0.1:8188"
INP = r"F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\input"
OUTP = r"F:\Comfy-Desktop\ComfyUI-Installs\comfyui\ComfyUI\output"


def post(path, obj):
    req = urllib.request.Request(COMFY + path, data=json.dumps(obj).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read().decode())


def get(path):
    return json.loads(urllib.request.urlopen(COMFY + path, timeout=60).read().decode())


def wait(pid, timeout=90):
    t0 = time.time()
    while time.time() - t0 < timeout:
        h = get("/history/" + pid)
        if pid in h:
            return h[pid]
        time.sleep(0.6)
    return None


def main(src, dst, prefix, width=1080):
    os.makedirs(dst, exist_ok=True)
    fs = sorted(glob.glob(os.path.join(src, "*.jpg")) + glob.glob(os.path.join(src, "*.png")))
    print("frames", len(fs))
    ok = 0
    for i, f in enumerate(fs):
        name = "up_%s_%03d%s" % (prefix, i, os.path.splitext(f)[1])
        shutil.copyfile(f, os.path.join(INP, name))
        wf = {
            "1": {"class_type": "LoadImage", "inputs": {"image": name, "upload": "image"}},
            "2": {"class_type": "UpscaleModelLoader", "inputs": {"model_name": "RealESRGAN_x4.pth"}},
            "3": {"class_type": "ImageUpscaleWithModel", "inputs": {"upscale_model": ["2", 0], "image": ["1", 0]}},
            "4": {"class_type": "ImageScale", "inputs": {"image": ["3", 0], "upscale_method": "lanczos",
                                                         "width": width, "height": width, "crop": "disabled"}},
            "5": {"class_type": "SaveImage", "inputs": {"images": ["4", 0], "filename_prefix": "up_%s_%03d" % (prefix, i)}},
        }
        r = post("/prompt", {"prompt": wf})
        pid = r["prompt_id"]
        h = wait(pid)
        if not h:
            print("TIMEOUT", i); continue
        outs = h.get("outputs", {})
        for node in outs.values():
            for im in node.get("images", []):
                srcp = os.path.join(OUTP, im.get("subfolder", ""), im["filename"])
                if os.path.exists(srcp):
                    shutil.copyfile(srcp, os.path.join(dst, "%04d.png" % i))
                    ok += 1
        if i % 10 == 0:
            print("done", i, flush=True)
    print(json.dumps({"ok": ok, "src": len(fs), "dst": dst}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1080)
