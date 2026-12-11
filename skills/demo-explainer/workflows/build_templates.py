# -*- coding: utf-8 -*-
"""
ComfyUI 工作流模板库：定义 -> 校验 -> 导出 API 格式 JSON。

设计约定
--------
* 模板本体用 Python 字典描述，节点 id 用字符串，连线写成 ["$节点id", slot]。
* 参数位写成 "@名字"，运行时由 run_wf.py --set 名字=值 覆盖。
* 校验直接对本机 /object_info 快照做：节点存在、输入名合法、连线目标与 slot 合法、
  COMBO 取值在真实选项内。宁可导不出，也不导出一个跑不起来的图。

用法
----
    & $py build_templates.py --check          # 只校验，报告问题
    & $py build_templates.py --export         # 校验通过后写 *.api.json + index.json
    & $py build_templates.py --export --ui    # 额外导出 *（仅 UI 兜底，参数以 API 为准）
"""
import argparse
import io
import json
import os
import sys
from collections import OrderedDict

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OBJECT_INFO = r"C:\Users\李宜晋\Doubao\chats\2026-12-11\new-chat-68\object_info.json"

# ---------------------------------------------------------------- 模型常量
H3_UNET = "minimax_h3_ref2va_pruned_int8_convrot.safetensors"
H3_UNET_FL2V = "minimax_h3_fl2va_pruned_int8_convrot.safetensors"
H3_LORA = "minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors"
H3_CLIP = "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors"
H3_VAE = "minimax_h3_video_vae_fp16.safetensors"
H3_AVAE = "minimax_h3_audio_vae_fp32.safetensors"
SDXL = "RealVisXL_V4.0.fixed.safetensors"
ESRGAN = "RealESRGAN_x4.pth"
WAN_UNET = "wan2.1_i2v_480p_14B_fp8_scaled.safetensors"
WAN_T5 = "umt5_xxl_bf16_fixed.safetensors"
WAN_VAE = "Wan2_1_VAE_bf16.safetensors"
QWEN_UNET = "qwen_image_edit_fp8_e4m3fn.safetensors"
QWEN_CLIP = "qwen_2.5_vl_7b_fp8_scaled.safetensors"
QWEN_VAE = "qwen_image_vae.safetensors"
FLUX_UNET = "flux1-dev-kontext_fp8_scaled.safetensors"
FLUX_T5 = "t5xxl_fp8_e4m3fn.safetensors"
FLUX_CLIP_L = "clip_l.safetensors"
FLUX_VAE = "ae.safetensors"


def N(cls, **inputs):
    return {"class_type": cls, "inputs": inputs}


# ---------------------------------------------------------------- 模板定义
TEMPLATES = [
    # ============================ 静态图线 ============================
    dict(
        id="t01_sdxl_t2i",
        title="SDXL 文生图（素材/背景板）",
        tier="verified",
        use="素材库批量出图、背景板、插画、示意图底图。单张 1024² 约 8~11s。",
        params=OrderedDict([
            ("prompt", "一张干净的深色工作室背景板，微弱轮廓光，无文字"),
            ("negative", "text, watermark, logo, low quality, cartoon, oversaturated"),
            ("width", 1024), ("height", 1024), ("seed", 771206),
            ("steps", 28), ("cfg", 5.0), ("prefix", "wf/t01"),
        ]),
        nodes=OrderedDict([
            ("1", N("CheckpointLoaderSimple", ckpt_name=SDXL)),
            ("2", N("CLIPTextEncode", text="@prompt", clip=["$1", 1])),
            ("3", N("CLIPTextEncode", text="@negative", clip=["$1", 1])),
            ("4", N("EmptyLatentImage", width="@width", height="@height", batch_size=1)),
            ("5", N("KSampler", model=["$1", 0], seed="@seed", steps="@steps", cfg="@cfg",
                    sampler_name="dpmpp_2m", scheduler="karras",
                    positive=["$2", 0], negative=["$3", 0], latent_image=["$4", 0], denoise=1.0)),
            ("6", N("VAEDecode", samples=["$5", 0], vae=["$1", 2])),
            ("7", N("SaveImage", images=["$6", 0], filename_prefix="@prefix")),
        ]),
    ),
    dict(
        id="t02_sdxl_i2i",
        title="SDXL 图生图（同风格变体 / 角色一致）",
        tier="runnable",
        use="同一张定妆照换光线/换场景/姿势细节，denoise 0.45~0.6 保脸，0.7+ 就换人。节点校验通过，未单独出样。",
        params=OrderedDict([
            ("image", "@image"),
            ("prompt", "同一个人物，深色机房背景，冷调侧光，纪实摄影"),
            ("negative", "text, watermark, deformed hand, extra fingers, low quality"),
            ("denoise", 0.55), ("seed", 771206), ("steps", 28), ("cfg", 5.0),
            ("prefix", "wf/t02"),
        ]),
        nodes=OrderedDict([
            ("1", N("CheckpointLoaderSimple", ckpt_name=SDXL)),
            ("2", N("LoadImage", image="@image")),
            ("3", N("VAEEncode", pixels=["$2", 0], vae=["$1", 2])),
            ("4", N("CLIPTextEncode", text="@prompt", clip=["$1", 1])),
            ("5", N("CLIPTextEncode", text="@negative", clip=["$1", 1])),
            ("6", N("KSampler", model=["$1", 0], seed="@seed", steps="@steps", cfg="@cfg",
                    sampler_name="dpmpp_2m", scheduler="karras",
                    positive=["$4", 0], negative=["$5", 0], latent_image=["$3", 0],
                    denoise="@denoise")),
            ("7", N("VAEDecode", samples=["$6", 0], vae=["$1", 2])),
            ("8", N("SaveImage", images=["$7", 0], filename_prefix="@prefix")),
        ]),
    ),
    dict(
        id="t03_img_upscale",
        title="图像超分（RealESRGAN x4）",
        tier="verified",
        use="把 1024 素材拉到 4096，出片时再 lanczos 降到目标尺寸，锐度比直接放大高 4 倍。",
        params=OrderedDict([("image", "@image"), ("prefix", "wf/t03")]),
        nodes=OrderedDict([
            ("1", N("LoadImage", image="@image")),
            ("2", N("UpscaleModelLoader", model_name=ESRGAN)),
            ("3", N("ImageUpscaleWithModel", upscale_model=["$2", 0], image=["$1", 0])),
            ("4", N("SaveImage", images=["$3", 0], filename_prefix="@prefix")),
        ]),
    ),
    dict(
        id="t04_birefnet_matte",
        title="BiRefNet 抠图（出透明 PNG）",
        tier="verified",
        use="人物/产品去背做叠层、贴图、版式压字。输出 RGBA。",
        params=OrderedDict([("image", "@image"), ("prefix", "wf/t04")]),
        nodes=OrderedDict([
            ("1", N("LoadImage", image="@image")),
            ("2", N("BiRefNet", image=["$1", 0], device="auto")),
            ("3", N("JoinImageWithAlpha", image=["$1", 0], alpha=["$2", 0])),
            ("4", N("SaveImage", images=["$3", 0], filename_prefix="@prefix")),
        ]),
    ),
    dict(
        id="t12_sdxl_t2i_hd",
        title="SDXL 文生图 + 超分（一条龙出高清素材）",
        tier="runnable",
        use="素材库补图主力：直出 4096 长边，省一次人工超分。实测 768²→3072² 用时 30s，显存无异常。",
        params=OrderedDict([
            ("prompt", "工业机房特写，服务器指示灯，浅景深，真实质感"),
            ("negative", "text, watermark, logo, low quality"),
            ("width", 1024), ("height", 1024), ("seed", 771206),
            ("steps", 28), ("cfg", 5.0), ("prefix", "wf/t12"),
        ]),
        nodes=OrderedDict([
            ("1", N("CheckpointLoaderSimple", ckpt_name=SDXL)),
            ("2", N("CLIPTextEncode", text="@prompt", clip=["$1", 1])),
            ("3", N("CLIPTextEncode", text="@negative", clip=["$1", 1])),
            ("4", N("EmptyLatentImage", width="@width", height="@height", batch_size=1)),
            ("5", N("KSampler", model=["$1", 0], seed="@seed", steps="@steps", cfg="@cfg",
                    sampler_name="dpmpp_2m", scheduler="karras",
                    positive=["$2", 0], negative=["$3", 0], latent_image=["$4", 0], denoise=1.0)),
            ("6", N("VAEDecode", samples=["$5", 0], vae=["$1", 2])),
            ("7", N("UpscaleModelLoader", model_name=ESRGAN)),
            ("8", N("ImageUpscaleWithModel", upscale_model=["$7", 0], image=["$6", 0])),
            ("9", N("SaveImage", images=["$8", 0], filename_prefix="@prefix")),
        ]),
    ),
    # ============================ 人物 / 口播线 ============================
    dict(
        id="t05_h3_lipsync_shot",
        title="H3 音驱动数字人单镜（口播主力）",
        tier="verified",
        use="一张定妆照 + 一段干声 → 说话镜头。768²、length 走 17k+5 网格（90≈3.75s、124≈5s）。"
            "出片无音轨（audio VAE 会重建，别用）。1024 会自行推镜，禁用。",
        params=OrderedDict([
            ("image", "@image"), ("audio", "@audio"),
            ("prompt", "三十多岁的中国男性，深色衬衫，坐在机房前，正面镜头，自然说话，口型清晰，光线稳定"),
            ("seed", 771206), ("length", 124), ("steps", 8), ("fps", 24),
            ("prefix", "wf/t05"),
        ]),
        nodes=OrderedDict([
            ("1", N("UNETLoader", unet_name=H3_UNET, weight_dtype="default")),
            ("2", N("LoraLoaderModelOnly", model=["$1", 0], lora_name=H3_LORA, strength_model=1.0)),
            ("3", N("CLIPLoader", clip_name=H3_CLIP, type="minimax", device="default")),
            ("4", N("VAELoader", vae_name=H3_VAE)),
            ("5", N("VAELoader", vae_name=H3_AVAE)),
            ("6", N("LoadImage", image="@image")),
            ("7", N("MiniMaxH3ImageToVideo", clip=["$3", 0], vae=["$4", 0], prompt="@prompt",
                    width=768, height=768, length="@length", first_frame=["$6", 0])),
            ("8", N("LoadAudio", audio="@audio")),
            ("9", N("MiniMaxH3AddGuide", positive=["$7", 0], latent=["$7", 1], frame_idx=0,
                    vae=["$4", 0], audio_vae=["$5", 0], audio=["$8", 0])),
            ("10", N("RandomNoise", noise_seed="@seed")),
            ("11", N("BasicScheduler", model=["$2", 0], scheduler="simple", steps="@steps", denoise=1.0)),
            ("12", N("KSamplerSelect", sampler_name="res_multistep")),
            ("13", N("BasicGuider", model=["$2", 0], conditioning=["$9", 0])),
            ("14", N("SamplerCustomAdvanced", noise=["$10", 0], guider=["$13", 0], sampler=["$12", 0],
                     sigmas=["$11", 0], latent_image=["$7", 1])),
            ("15", N("VAEDecode", samples=["$14", 0], vae=["$4", 0])),
            ("16", N("CreateVideo", images=["$15", 0], fps="@fps")),
            ("17", N("SaveVideo", video=["$16", 0], filename_prefix="@prefix",
                     format="auto", codec="auto")),
        ]),
    ),
    # ============================ 视频生成线 ============================
    dict(
        id="t06_wan_flf",
        title="Wan 首尾帧视频（转场 / 动作承接）",
        tier="runnable",
        use="给起点图和终点图，让模型补中间过程。做「关掉→打开」「空房间→装满机器」这类转场。"
            "480p 81 帧，4070TiS 预计 6~9 分钟（节点校验通过，待出样）。",
        params=OrderedDict([
            ("start_image", "@start_image"), ("end_image", "@end_image"),
            ("prompt", "镜头缓慢推进，机房灯光依次亮起，尘埃在光柱中浮动，写实"),
            ("negative", "模糊，变形，闪烁，文字，水印"),
            ("width", 832), ("height", 480), ("frames", 81),
            ("steps", 20), ("cfg", 6.0), ("seed", 771206), ("prefix", "wf/t06"),
        ]),
        nodes=OrderedDict([
            ("1", N("WanVideoModelLoader", model=WAN_UNET, base_precision="bf16",
                    quantization="fp8_e4m3fn_scaled", load_device="main_device")),
            ("2", N("LoadWanVideoT5TextEncoder", model_name=WAN_T5, precision="bf16",
                    load_device="offload_device")),
            ("3", N("WanVideoTextEncode", positive_prompt="@prompt", negative_prompt="@negative",
                    t5=["$2", 0], force_offload=True)),
            ("4", N("WanVideoVAELoader", model_name=WAN_VAE, precision="bf16")),
            ("5", N("LoadImage", image="@start_image")),
            ("6", N("LoadImage", image="@end_image")),
            ("7", N("WanVideoImageToVideoEncode", width="@width", height="@height",
                    num_frames="@frames", noise_aug_strength=0.0, start_latent_strength=1.0,
                    end_latent_strength=1.0, force_offload=True, vae=["$4", 0],
                    start_image=["$5", 0], end_image=["$6", 0])),
            ("8", N("WanVideoSampler", model=["$1", 0], image_embeds=["$7", 0],
                    steps="@steps", cfg="@cfg", shift=5.0, seed="@seed", force_offload=True,
                    scheduler="unipc", riflex_freq_index=0, text_embeds=["$3", 0])),
            ("9", N("WanVideoDecode", vae=["$4", 0], samples=["$8", 0], enable_vae_tiling=True,
                    tile_x=272, tile_y=272, tile_stride_x=144, tile_stride_y=128)),
            ("10", N("CreateVideo", images=["$9", 0], fps=16.0)),
            ("11", N("SaveVideo", video=["$10", 0], filename_prefix="@prefix",
                     format="auto", codec="auto")),
        ]),
    ),
    dict(
        id="t07_wan_i2v",
        title="Wan 图生视频（通用 B-roll 镜头）",
        tier="draft",
        use="一张图出一段运镜。做空镜、机器运转、走廊推进等不需要人说话的镜头。",
        params=OrderedDict([
            ("image", "@image"),
            ("prompt", "缓慢横移镜头，服务器风扇转动，指示灯闪烁，浅景深，写实纪录片质感"),
            ("negative", "模糊，变形，闪烁，文字，水印"),
            ("width", 832), ("height", 480), ("frames", 81),
            ("steps", 20), ("cfg", 6.0), ("seed", 771206), ("prefix", "wf/t07"),
        ]),
        nodes=OrderedDict([
            ("1", N("WanVideoModelLoader", model=WAN_UNET, base_precision="bf16",
                    quantization="fp8_e4m3fn_scaled", load_device="main_device")),
            ("2", N("LoadWanVideoT5TextEncoder", model_name=WAN_T5, precision="bf16",
                    load_device="offload_device")),
            ("3", N("WanVideoTextEncode", positive_prompt="@prompt", negative_prompt="@negative",
                    t5=["$2", 0], force_offload=True)),
            ("4", N("WanVideoVAELoader", model_name=WAN_VAE, precision="bf16")),
            ("5", N("LoadImage", image="@image")),
            ("6", N("WanVideoImageToVideoEncode", width="@width", height="@height",
                    num_frames="@frames", noise_aug_strength=0.0, start_latent_strength=1.0,
                    end_latent_strength=1.0, force_offload=True, vae=["$4", 0],
                    start_image=["$5", 0])),
            ("7", N("WanVideoSampler", model=["$1", 0], image_embeds=["$6", 0],
                    steps="@steps", cfg="@cfg", shift=5.0, seed="@seed", force_offload=True,
                    scheduler="unipc", riflex_freq_index=0, text_embeds=["$3", 0])),
            ("8", N("WanVideoDecode", vae=["$4", 0], samples=["$7", 0], enable_vae_tiling=True,
                    tile_x=272, tile_y=272, tile_stride_x=144, tile_stride_y=128)),
            ("9", N("CreateVideo", images=["$8", 0], fps=16.0)),
            ("10", N("SaveVideo", video=["$9", 0], filename_prefix="@prefix",
                     format="auto", codec="auto")),
        ]),
    ),
    # ============================ 图像编辑线 ============================
    dict(
        id="t08_qwen_edit",
        title="Qwen-Image-Edit 指令改图（换衣/换景/留人脸）",
        tier="runnable",
        use="一句话改图，【实测 003 钩子帧】版式与中文文字保留率极高（几乎原样），适合改背景/去物件/改局部；"
            "但「换衣服」不生效（只改质感不换款）、人脸会磨皮变塑料。1024² 约 135s（含首次加载）。"
            "必须配 --fit 按原图比例出图，否则会被裁成方图。",
        params=OrderedDict([
            ("image", "@image"),
            ("prompt", "把人物的衬衫换成深灰色圆领T恤，保留脸和发型不变，背景不变"),
            ("negative", ""),
            ("width", 1024), ("height", 1024), ("seed", 771206),
            ("steps", 20), ("cfg", 3.0), ("prefix", "wf/t08"),
        ]),
        nodes=OrderedDict([
            ("1", N("UNETLoader", unet_name=QWEN_UNET, weight_dtype="default")),
            ("2", N("CLIPLoader", clip_name=QWEN_CLIP, type="qwen_image", device="default")),
            ("3", N("VAELoader", vae_name=QWEN_VAE)),
            ("4", N("LoadImage", image="@image")),
            ("5", N("TextEncodeQwenImageEditPlus", clip=["$2", 0], prompt="@prompt",
                    vae=["$3", 0], image1=["$4", 0])),
            ("6", N("CLIPTextEncode", text="@negative", clip=["$2", 0])),
            ("7", N("EmptySD3LatentImage", width="@width", height="@height", batch_size=1)),
            ("8", N("ModelSamplingAuraFlow", model=["$1", 0], shift=3.0)),
            ("9", N("KSampler", model=["$8", 0], seed="@seed", steps="@steps", cfg="@cfg",
                    sampler_name="euler", scheduler="simple",
                    positive=["$5", 0], negative=["$6", 0], latent_image=["$7", 0], denoise=1.0)),
            ("10", N("VAEDecode", samples=["$9", 0], vae=["$3", 0])),
            ("11", N("SaveImage", images=["$10", 0], filename_prefix="@prefix")),
        ]),
    ),
    dict(
        id="t09_flux_kontext",
        title="Flux Kontext 指令改图（改文字/改局部/扩图）",
        tier="runnable",
        use="【实测 003 钩子帧】构图与比例保得住、局部改动强；但中文文字会被改成乱码（实测出现「骈54唷能3人呜」），"
            "所以只能用于画面无可读中文的场景，文字一律事后用 PIL 打。1024 长边约 180s（含首次加载）。",
        params=OrderedDict([
            ("image", "@image"),
            ("prompt", "把画面底部那行字改成「16G 能跑吗」，字体保持原样"),
            ("negative", ""),
            ("seed", 771206), ("steps", 20), ("guidance", 3.5), ("prefix", "wf/t09"),
        ]),
        nodes=OrderedDict([
            ("1", N("UNETLoader", unet_name=FLUX_UNET, weight_dtype="fp8_e4m3fn")),
            ("2", N("DualCLIPLoader", clip_name1=FLUX_T5, clip_name2=FLUX_CLIP_L,
                    type="flux", device="default")),
            ("3", N("VAELoader", vae_name=FLUX_VAE)),
            ("4", N("LoadImage", image="@image")),
            ("5", N("FluxKontextImageScale", image=["$4", 0])),
            ("6", N("VAEEncode", pixels=["$5", 0], vae=["$3", 0])),
            ("7", N("CLIPTextEncode", text="@prompt", clip=["$2", 0])),
            ("8", N("FluxGuidance", conditioning=["$7", 0], guidance="@guidance")),
            ("9", N("ReferenceLatent", conditioning=["$8", 0], latent=["$6", 0])),
            ("10", N("CLIPTextEncode", text="@negative", clip=["$2", 0])),
            ("11", N("KSampler", model=["$1", 0], seed="@seed", steps="@steps", cfg=1.0,
                     sampler_name="euler", scheduler="simple",
                     positive=["$9", 0], negative=["$10", 0], latent_image=["$6", 0], denoise=1.0)),
            ("12", N("VAEDecode", samples=["$11", 0], vae=["$3", 0])),
            ("13", N("SaveImage", images=["$12", 0], filename_prefix="@prefix")),
        ]),
    ),
    # ============================ 视频处理线 ============================
    dict(
        id="t10_vhs_extract",
        title="视频抽帧（反拆 / 截图 / 评测取帧）",
        tier="verified",
        use="把成片或别人的爆款按固定帧率抽出静帧，给 deconstruct.py 做版式反推。",
        params=OrderedDict([("video", "@video"), ("frames", 48),
                            ("every", 1), ("prefix", "wf/t10")]),
        nodes=OrderedDict([
            ("1", N("VHS_LoadVideo", video="@video", force_rate=0, custom_width=0,
                    custom_height=0, frame_load_cap="@frames", skip_first_frames=0,
                    select_every_nth="@every")),
            ("2", N("SaveImage", images=["$1", 0], filename_prefix="@prefix")),
        ]),
    ),
    dict(
        id="t11_vhs_reencode",
        title="视频重封装 / 合音（h264 统一出口）",
        tier="verified",
        use="把各段镜头统一成 h264 mp4 并带宽/高音轨，或改帧率。成片前最后一道。",
        params=OrderedDict([("video", "@video"), ("fps", 24), ("prefix", "wf/t11")]),
        nodes=OrderedDict([
            ("1", N("VHS_LoadVideo", video="@video", force_rate="@fps", custom_width=0,
                    custom_height=0, frame_load_cap=0, skip_first_frames=0, select_every_nth=1)),
            ("2", N("VHS_VideoCombine", images=["$1", 0], frame_rate="@fps", loop_count=0,
                    filename_prefix="@prefix", format="video/h264-mp4",
                    pingpong=False, save_output=True, audio=["$1", 2])),
        ]),
    ),
]


# ---------------------------------------------------------------- 校验
def load_object_info(path):
    with io.open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def combo_options(spec):
    """返回该输入的合法枚举值列表；非枚举返回 None。"""
    if not isinstance(spec, list) or len(spec) < 1:
        return None
    t = spec[0]
    if isinstance(t, list):
        return t
    if t == "COMBO" and len(spec) > 1 and isinstance(spec[1], dict):
        return spec[1].get("options")
    return None


def validate(tpl, oi):
    """返回问题列表。空列表=可导出。"""
    errs, warns = [], []
    tpl_id = tpl["id"]
    nodes = tpl["nodes"]
    declared = set(tpl["params"].keys())
    used_params = set()

    for nid, node in nodes.items():
        cls = node["class_type"]
        info = oi.get(cls)
        if not info:
            errs.append("%s 节点%s：class_type 不存在 %s" % (tpl_id, nid, cls))
            continue
        req = info["input"].get("required", {})
        opt = info["input"].get("optional", {})
        outs = info.get("output_name") or []
        for k, v in node["inputs"].items():
            if k not in req and k not in opt:
                errs.append("%s 节点%s(%s)：非法输入名 %s" % (tpl_id, nid, cls, k))
                continue
            spec = (req.get(k) or opt.get(k))
            # 参数位
            if isinstance(v, str) and v.startswith("@"):
                used_params.add(v[1:])
                if v[1:] not in declared:
                    errs.append("%s 节点%s：参数位 %s 未在 params 里声明" % (tpl_id, nid, v))
                continue
            # 连线
            if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str):
                if not v[0].startswith("$"):
                    errs.append("%s 节点%s.%s：连线写法应为 ['$id', slot]" % (tpl_id, nid, k))
                    continue
                src = v[0][1:]
                if src not in nodes:
                    errs.append("%s 节点%s.%s → 指向不存在的节点 %s" % (tpl_id, nid, k, src))
                    continue
                src_cls = nodes[src]["class_type"]
                src_outs = (oi.get(src_cls) or {}).get("output_name") or []
                if not (0 <= v[1] < len(src_outs)):
                    errs.append("%s 节点%s.%s → %s 没有 slot %d（共 %d 个输出）"
                                % (tpl_id, nid, k, src_cls, v[1], len(src_outs)))
                continue
            # 字面量：枚举值必须在选项内
            opts = combo_options(spec)
            if opts and v not in opts:
                errs.append("%s 节点%s(%s).%s：值 %r 不在可选项内 %s"
                            % (tpl_id, nid, cls, k, v, opts[:8]))
        # required 未给值（且无默认）提醒
        for k in req:
            if k not in node["inputs"]:
                warns.append("%s 节点%s(%s)：required 输入 %s 未赋值，将用节点默认" % (tpl_id, nid, cls, k))

    missing = declared - used_params
    if missing:
        warns.append("%s：params 声明但模板未使用 %s" % (tpl_id, sorted(missing)))
    return errs, warns


# ---------------------------------------------------------------- 导出
def to_api(tpl):
    out = OrderedDict()
    for nid, node in tpl["nodes"].items():
        inputs = OrderedDict()
        for k, v in node["inputs"].items():
            if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and v[0].startswith("$"):
                inputs[k] = [v[0][1:], v[1]]
            else:
                inputs[k] = v
        out[nid] = OrderedDict([("class_type", node["class_type"]), ("inputs", inputs),
                                ("_meta", {"title": node["class_type"]})])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--object-info", default=DEFAULT_OBJECT_INFO)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--only", default="")
    a = ap.parse_args()

    if not (a.check or a.export):
        ap.print_help()
        return 1

    oi = load_object_info(a.object_info)
    print("object_info 节点数 %d" % len(oi))

    sel = [t for t in TEMPLATES if not a.only or t["id"].startswith(a.only)]
    bad = 0
    for tpl in sel:
        errs, warns = validate(tpl, oi)
        tag = "OK  " if not errs else "FAIL"
        print("[%s] %s  %s  (%d 节点)" % (tag, tpl["id"], tpl["title"], len(tpl["nodes"])))
        for e in errs:
            print("   ! " + e)
        for w in warns:
            print("   · " + w)
        bad += 1 if errs else 0

    if a.check:
        print("\n问题模板 %d / %d" % (bad, len(sel)))
        return 0 if bad == 0 else 2

    if bad:
        print("\n存在校验错误，拒绝导出。先修模板。")
        return 2

    idx = []
    for tpl in sel:
        api = to_api(tpl)
        path = os.path.join(HERE, tpl["id"] + ".api.json")
        with io.open(path, "w", encoding="utf-8") as f:
            json.dump(api, f, ensure_ascii=False, indent=1)
        idx.append(OrderedDict([
            ("id", tpl["id"]), ("title", tpl["title"]), ("tier", tpl["tier"]),
            ("use", tpl["use"]), ("file", tpl["id"] + ".api.json"),
            ("nodes", len(tpl["nodes"])),
            ("params", OrderedDict((k, v) for k, v in tpl["params"].items())),
        ]))
        print("写出 " + path)
    with io.open(os.path.join(HERE, "index.json"), "w", encoding="utf-8") as f:
        json.dump(OrderedDict([("count", len(idx)), ("templates", idx)]), f,
                  ensure_ascii=False, indent=1)
    print("写出 index.json（%d 条）" % len(idx))
    return 0


if __name__ == "__main__":
    sys.exit(main())
