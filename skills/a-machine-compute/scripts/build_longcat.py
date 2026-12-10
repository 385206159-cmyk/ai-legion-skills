# -*- coding: utf-8 -*-
"""A 机 LongCat 单窗口工作流（参数化），用于快速验证与正式出片。

用法：
  python build_longcat_a2.py --w 240 --h 416 --frames 49 --audio-seconds 3.5 --prefix v2 --submit
"""
import argparse, json, sys, urllib.request, urllib.error

BASE = "http://192.168.3.100:8188"

POS = ("A young Chinese man sits facing the camera in a softly lit tea room, "
       "speaking calmly to the lens. Locked-off static camera, no zoom, no push-in, "
       "no dolly. Only lips, jaw and eyes move; head completely still. "
       "Photorealistic, 85mm portrait lens, natural window light, shallow depth of field.")
NEG = ("static, blurred, subtitles, worst quality, low quality, JPEG artifacts, "
       "deformed face, disfigured, extra fingers, distorted mouth, flicker, "
       "overexposed, bright tones, camera movement, zoom, dolly, head shake, nodding")


def build(a):
    wf = {
        "1": {"class_type": "LoadImage", "inputs": {"image": a.image}},
        "2": {"class_type": "ImageResizeKJv2", "inputs": {
            "image": ["1", 0], "width": a.w, "height": a.h,
            "upscale_method": "lanczos", "keep_proportion": "crop",
            "pad_color": "0, 0, 0", "crop_position": "center",
            "divisible_by": 16, "device": "cpu"}},
        "3": {"class_type": "WanVideoVAELoader", "inputs": {
            "model_name": "Wan2_1_VAE_bf16.safetensors", "precision": "bf16",
            "use_cpu_cache": False, "verbose": False}},
        "4": {"class_type": "WanVideoEncode", "inputs": {
            "vae": ["3", 0], "image": ["2", 0], "enable_vae_tiling": False,
            "tile_x": 272, "tile_y": 272, "tile_stride_x": 144, "tile_stride_y": 128}},
        "5": {"class_type": "WanVideoTextEncodeCached", "inputs": {
            "model_name": "umt5-xxl-enc-fp8_e4m3fn.safetensors", "precision": "bf16",
            "positive_prompt": POS, "negative_prompt": NEG,
            "quantization": "fp8_e4m3fn", "use_disk_cache": True, "device": "gpu"}},
        "6": {"class_type": "WanVideoBlockSwap", "inputs": {
            "blocks_to_swap": a.swap, "offload_img_emb": False, "offload_txt_emb": False,
            "use_non_blocking": False, "prefetch_blocks": 1, "block_swap_debug": False}},
        "7": {"class_type": "WanVideoLoraSelect", "inputs": {
            "lora": "LongCat\\LongCat_distill_lora_rank128_bf16.safetensors",
            "strength": a.lora_strength, "low_mem_load": False, "merge_loras": False}},
        "8": {"class_type": "WanVideoModelLoader", "inputs": {
            "model": a.model, "base_precision": "bf16", "quantization": a.quant,
            "load_device": "offload_device", "attention_mode": "sdpa",
            "block_swap_args": ["6", 0], "lora": ["7", 0],
            "rms_norm_function": "default"}},
        "9": {"class_type": "Wav2VecModelLoader", "inputs": {
            "model": "wav2vec2-chinese-base_fp16.safetensors",
            "base_precision": "fp16", "load_device": "main_device"}},
        "10": {"class_type": "LoadAudio", "inputs": {"audio": a.audio}},
        "11": {"class_type": "TrimAudioDuration", "inputs": {
            "audio": ["10", 0], "start_index": a.audio_start, "duration": a.audio_seconds}},
        "12": {"class_type": "MultiTalkWav2VecEmbeds", "inputs": {
            "wav2vec_model": ["9", 0], "audio_1": ["11", 0],
            "normalize_loudness": True, "num_frames": a.embeds_frames, "fps": 32.0,
            "audio_scale": a.audio_scale, "audio_cfg_scale": a.audio_cfg,
            "multi_audio_type": "para",
            "add_noise_floor": True, "smooth_transients": True}},
        "13": {"class_type": "WanVideoLongCatAvatarExtendEmbeds", "inputs": {
            "prev_latents": ["4", 0], "audio_embeds": ["12", 0],
            "num_frames": a.frames, "overlap": a.overlap, "frames_processed": 0,
            "if_not_enough_audio": "pad_with_start", "ref_frame_index": a.ref_idx,
            "ref_mask_frame_range": a.ref_mask, "ref_latent": ["4", 0]}},
        "14": {"class_type": "WanVideoSchedulerv2", "inputs": {
            "scheduler": a.scheduler, "steps": a.steps, "shift": a.shift,
            "start_step": 0, "end_step": -1}},
        "15": {"class_type": "WanVideoSamplerv2", "inputs": {
            "model": ["8", 0], "image_embeds": ["13", 0], "cfg": a.cfg,
            "seed": a.seed, "force_offload": True, "scheduler": ["14", 0],
            "text_embeds": ["5", 0]}},
        "16": {"class_type": "WanVideoDecode", "inputs": {
            "vae": ["3", 0], "samples": ["15", 0], "enable_vae_tiling": False,
            "tile_x": 272, "tile_y": 272, "tile_stride_x": 144, "tile_stride_y": 128}},
        "17": {"class_type": "VHS_VideoCombine", "inputs": {
            "images": ["16", 0], "frame_rate": 16, "loop_count": 0,
            "filename_prefix": a.prefix, "format": "video/h264-mp4",
            "pix_fmt": "yuv420p", "crf": 19, "save_metadata": True,
            "trim_to_audio": False, "pingpong": False, "save_output": True,
            "audio": ["11", 0]}},
    }
    return wf


p = argparse.ArgumentParser()
p.add_argument("--w", type=int, default=240)
p.add_argument("--h", type=int, default=416)
p.add_argument("--frames", type=int, default=49)
p.add_argument("--embeds-frames", type=int, default=1000, dest="embeds_frames")
p.add_argument("--audio", default="healer_19s.wav")
p.add_argument("--audio-start", type=float, default=0.0, dest="audio_start")
p.add_argument("--audio-seconds", type=float, default=3.5, dest="audio_seconds")
p.add_argument("--image", default="tearoom_gaze_bust.png")
p.add_argument("--model", default="LongCat-Avatar-Single_comfy-Q3_K_M.gguf")
p.add_argument("--quant", default="disabled")
p.add_argument("--swap", type=int, default=25)
p.add_argument("--lora-strength", type=float, default=0.9, dest="lora_strength")
p.add_argument("--scheduler", default="longcat_distill_euler")
p.add_argument("--steps", type=int, default=12)
p.add_argument("--shift", type=float, default=12.0)
p.add_argument("--cfg", type=float, default=1.0)
p.add_argument("--seed", type=int, default=771206)
p.add_argument("--audio-scale", type=float, default=1.0, dest="audio_scale")
p.add_argument("--audio-cfg", type=float, default=2.0, dest="audio_cfg")
p.add_argument("--overlap", type=int, default=1)
p.add_argument("--ref-idx", type=int, default=10, dest="ref_idx")
p.add_argument("--ref-mask", type=int, default=3, dest="ref_mask")
p.add_argument("--prefix", default="LongCatA_v2")
p.add_argument("--out", default=r"C:\Users\李宜晋\Doubao\chats\2026-09-26\new-chat-3\wf_longcat_a_v2.json")
p.add_argument("--submit", action="store_true")
a = p.parse_args()

wf = build(a)
with open(a.out, "w", encoding="utf-8") as f:
    json.dump(wf, f, ensure_ascii=False, indent=1)
print("workflow:", a.out, f"{a.w}x{a.h} frames={a.frames} embeds_frames={a.embeds_frames} "
      f"steps={a.steps} lora={a.lora_strength} model={a.model} quant={a.quant}")

if a.submit:
    payload = json.dumps({"prompt": wf, "client_id": "b_machine_bridge"}).encode()
    req = urllib.request.Request(BASE + "/prompt", data=payload,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            res = json.load(r)
        print("SUBMITTED prompt_id =", res.get("prompt_id"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        print("HTTP", e.code)
        try:
            j = json.loads(body)
            print("error:", json.dumps(j.get("error", {}), ensure_ascii=False))
            for nid, err in (j.get("node_errors") or {}).items():
                print(f"  node {nid}: {json.dumps(err, ensure_ascii=False)[:600]}")
        except Exception:
            print(body[:1500])
