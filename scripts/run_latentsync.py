# -*- coding: utf-8 -*-
"""提交 LatentSync 1.6 工作流：静止/真人基底视频 + 中文配音 -> 口型对齐成片（不重绘背景）"""
import json, time, urllib.request, uuid, sys

BASE = "http://127.0.0.1:8188"
CLIENT = str(uuid.uuid4())

VIDEO = sys.argv[1] if len(sys.argv) > 1 else "ls_base.mp4"
AUDIO = sys.argv[2] if len(sys.argv) > 2 else "ls_vo.wav"
PREFIX = sys.argv[3] if len(sys.argv) > 3 else "ls_out"
FPS = float(sys.argv[4]) if len(sys.argv) > 4 else 24.0
STEPS = int(sys.argv[5]) if len(sys.argv) > 5 else 20

prompt = {
  "1": {"class_type": "VHS_LoadVideo", "inputs": {
        "video": VIDEO, "force_rate": FPS, "custom_width": 0, "custom_height": 0,
        "frame_load_cap": 0, "skip_first_frames": 0, "select_every_nth": 1, "format": "AnimateDiff"}},
  "2": {"class_type": "LoadAudio", "inputs": {"audio": AUDIO}},
  "3": {"class_type": "VideoLengthAdjuster", "inputs": {
        "images": ["1", 0], "audio": ["2", 0], "mode": "loop_to_audio",
        "fps": FPS, "silent_padding_sec": 0.5}},
  "4": {"class_type": "LatentSyncNode", "inputs": {
        "images": ["3", 0], "audio": ["3", 1], "seed": 1247,
        "lips_expression": 1.5, "inference_steps": STEPS}},
  "5": {"class_type": "VHS_VideoCombine", "inputs": {
        "images": ["4", 0], "audio": ["4", 1], "frame_rate": FPS,
        "loop_count": 0, "filename_prefix": PREFIX, "format": "video/h264-mp4",
        "pix_fmt": "yuv420p", "crf": 17, "save_metadata": True,
        "trim_to_audio": True, "pingpong": False, "save_output": True}},
}

def post(path, obj):
    req = urllib.request.Request(BASE + path, data=json.dumps(obj).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=30))

def get(path):
    return json.load(urllib.request.urlopen(BASE + path, timeout=30))

# 先卸载其他模型腾显存
try:
    post("/free", {"unload_models": True, "free_memory": True})
    print("[free] ok")
except Exception as e:
    print("[free] skip", e)
time.sleep(2)

r = post("/prompt", {"prompt": prompt, "client_id": CLIENT})
pid = r["prompt_id"]
print("[submit] prompt_id", pid, flush=True)

t0 = time.time()
last = -1
while True:
    time.sleep(5)
    h = get(f"/history/{pid}")
    if pid in h:
        st = h[pid].get("status", {})
        print("[done] status", json.dumps(st, ensure_ascii=False)[:400], flush=True)
        for nid, out in h[pid].get("outputs", {}).items():
            for k, v in out.items():
                if isinstance(v, list):
                    for it in v:
                        if isinstance(it, dict) and "filename" in it:
                            print("OUTFILE", it.get("subfolder", ""), it["filename"], flush=True)
        break
    el = int(time.time() - t0)
    if el // 20 != last:
        last = el // 20
        print(f"[wait] {el}s", flush=True)
    if el > 1200:
        print("[timeout] 20min", flush=True)
        break
